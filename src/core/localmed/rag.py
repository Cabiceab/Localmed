from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import sqlite3
import time
import uuid
from pathlib import Path
from typing import Any

import numpy as np
import yaml

from localmed.embeddings import EMBED_DIM, Embedder
from localmed.paths import bundled_indexes_dir, indexes_dir, modules_dir, sources_dir

FRONT_MATTER = re.compile(r"^---\n(.*?)\n---\n(.*)$", re.DOTALL)
HEADING = re.compile(r"^(#{1,3})\s+(.*)$")


def parse_markdown(path: Path) -> tuple[dict[str, Any], str]:
    text = path.read_text(encoding="utf-8")
    match = FRONT_MATTER.match(text)
    if not match:
        return {}, text
    meta = yaml.safe_load(match.group(1)) or {}
    return meta, match.group(2)


def estimate_tokens(text: str) -> int:
    return max(1, int(len(text.split()) * 1.33))


def chunk_markdown(path: Path, module_id: str) -> list[dict[str, Any]]:
    meta, body = parse_markdown(path)
    doc_id = str(meta.get("id") or meta.get("doc_id") or path.stem)
    title = str(meta.get("title") or "")
    if not title:
        for line in body.splitlines():
            if line.startswith("# "):
                title = line[2:].strip()
                break
        title = title or path.stem
    sections: list[tuple[str, str]] = []
    current_heading = title
    buf: list[str] = []
    for line in body.splitlines():
        heading = HEADING.match(line)
        if heading and heading.group(1) in {"##", "###"}:
            if buf:
                sections.append((current_heading, "\n".join(buf).strip()))
            current_heading = heading.group(2).strip()
            buf = [line]
        else:
            buf.append(line)
    if buf:
        sections.append((current_heading, "\n".join(buf).strip()))

    chunks: list[dict[str, Any]] = []
    pending_heading = ""
    pending_text = ""
    index = 1

    def flush(section: str, text: str) -> None:
        nonlocal index
        text = text.strip()
        if not text:
            return
        pieces = _split_long(text)
        for piece in pieces:
            chunk_id = f"{doc_id}__c{index:03d}"
            chunks.append(
                {
                    "chunk_id": chunk_id,
                    "doc_id": doc_id,
                    "module_id": module_id,
                    "title": title,
                    "section": section,
                    "text": f"{title}\n{section}\n{piece}".strip(),
                    "source_path": str(path),
                    "metadata": meta,
                    "modality": meta.get("modality"),
                    "body_region": meta.get("body_region"),
                    "clinical_phase": meta.get("clinical_phase"),
                    "token_estimate": estimate_tokens(piece),
                }
            )
            index += 1

    for section, text in sections:
        if estimate_tokens(text) < 80 and pending_text:
            pending_text += "\n\n" + text
            continue
        if pending_text:
            flush(pending_heading, pending_text)
        pending_heading, pending_text = section, text
        if estimate_tokens(pending_text) >= 300:
            flush(pending_heading, pending_text)
            pending_heading, pending_text = "", ""
    if pending_text:
        flush(pending_heading or title, pending_text)
    return chunks


def _split_long(text: str, max_tokens: int = 600) -> list[str]:
    if estimate_tokens(text) <= max_tokens:
        return [text]
    blocks = _blocks_keeping_tables(text)
    pieces: list[str] = []
    current: list[str] = []
    for block in blocks:
        trial = "\n\n".join(current + [block])
        if current and estimate_tokens(trial) > max_tokens and not _is_table(block):
            pieces.append("\n\n".join(current))
            overlap = current[-1:] if current and not _is_table(current[-1]) else []
            current = overlap + [block]
        else:
            current.append(block)
    if current:
        pieces.append("\n\n".join(current))
    return pieces or [text]


def _is_table(block: str) -> bool:
    lines = [line for line in block.splitlines() if line.strip()]
    return bool(lines) and all(line.strip().startswith("|") or set(line.strip()) <= {"|", "-", ":", " "} for line in lines)


def _blocks_keeping_tables(text: str) -> list[str]:
    blocks: list[str] = []
    buf: list[str] = []
    table: list[str] = []

    def flush_buf() -> None:
        if buf:
            chunk = "\n".join(buf).strip()
            if chunk:
                blocks.append(chunk)
            buf.clear()

    def flush_table() -> None:
        if table:
            blocks.append("\n".join(table).strip())
            table.clear()

    for line in text.splitlines():
        if line.strip().startswith("|"):
            flush_buf()
            table.append(line)
        else:
            flush_table()
            if line.strip() == "":
                flush_buf()
            else:
                buf.append(line)
    flush_table()
    flush_buf()
    return blocks or [text]


def _chunks_from_jsonl(path: Path, module_id: str) -> list[dict[str, Any]]:
    chunks = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        item = json.loads(line)
        chunks.append(
            {
                "chunk_id": item["chunk_id"],
                "doc_id": item.get("source_id") or item["chunk_id"],
                "module_id": module_id,
                "title": item.get("fuente") or item.get("source_id"),
                "section": item.get("seccion") or "",
                "text": item.get("text") or "",
                "source_path": str(path),
                "metadata": item,
                "token_estimate": estimate_tokens(item.get("text") or ""),
            }
        )
    return chunks


def _chunks_from_radiology_jsonl(path: Path) -> list[dict[str, Any]]:
    chunks = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        item = json.loads(line)
        chunks.append(
            {
                "chunk_id": item["chunk_id"],
                "doc_id": item.get("doc_id") or item["chunk_id"],
                "module_id": "radiologia",
                "title": item.get("title") or item.get("doc_id"),
                "section": item.get("section") or item.get("section_path") or "",
                "text": item.get("text") or "",
                "source_path": str(path),
                "metadata": item,
                "token_estimate": item.get("token_estimate") or estimate_tokens(item.get("text") or ""),
            }
        )
    return chunks


def module_source_dir(module_id: str) -> Path:
    return sources_dir() / module_id


def index_path(module_id: str) -> Path:
    folder = indexes_dir() / module_id
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{module_id}.sqlite"
    bundled = bundled_indexes_dir() / module_id
    if not path.is_file() and bundled.resolve() != folder.resolve():
        # Reutiliza el índice preconstruido incluido en el instalador, si existe.
        src = bundled / f"{module_id}.sqlite"
        if src.is_file():
            try:
                shutil.copy2(src, path)
            except OSError:
                pass
    return path


def _connect_index(path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    try:
        import sqlite_vec

        conn.enable_load_extension(True)
        sqlite_vec.load(conn)
        conn.enable_load_extension(False)
        conn.execute("SELECT 1 FROM sqlite_master WHERE name = 'vec_version()' OR 1")
    except Exception:
        pass
    return conn


SKIP_MD = {
    "rag_schema.md",
    "readme.md",
    "catalogo-fuentes-y-licencias.md",
    "sources_catalog.md",
    "sources.md",
    "revision_clinica.md",
}
SKIP_DIR_NAMES = {"raw", "eval", "tools", "prompts", "templates", "schemas", "prototype", "lexicon"}


def _skip_source_path(path: Path) -> bool:
    parts = {part.lower() for part in path.parts}
    if parts & SKIP_DIR_NAMES:
        return True
    name = path.name.lower()
    if name in SKIP_MD or name.startswith("readme"):
        return True
    if name.endswith("_prompt.txt") or name.endswith(".prompt.md"):
        return True
    return False


def source_fingerprint(module_id: str, embedder: Embedder | None = None) -> str:
    digest = hashlib.sha256()
    roots = [module_source_dir(module_id), modules_dir() / module_id, bundled_indexes_dir() / module_id]
    for root in roots:
        if not root.exists():
            continue
        for path in sorted(root.rglob("*")):
            if not path.is_file() or path.suffix.lower() not in {".md", ".json", ".jsonl", ".yaml", ".yml"}:
                continue
            if _skip_source_path(path):
                continue
            # Ruta relativa: con la absoluta, el índice incluido en el instalador siempre
            # parecía desactualizado y se reconstruía en el primer arranque.
            digest.update(path.relative_to(root).as_posix().encode())
            digest.update(path.read_bytes())
    embedder = embedder or Embedder()  # Crear uno nuevo carga el modelo completo.
    digest.update(embedder.backend.encode())
    digest.update(embedder.retrieval_mode.encode())
    return digest.hexdigest()


def _bundled_vectors(source: Path, count: int, embedder: Embedder) -> np.ndarray | None:
    """Vectores ya calculados de una fuente grande; ahorra minutos en el primer arranque."""
    path = source / "vectors_e5.npz"
    if embedder.backend != "multilingual-e5-small-onnx" or not path.is_file():
        return None
    try:
        with np.load(path, allow_pickle=False) as data:
            if str(data["sha256"]) != hashlib.sha256((source / "chunks.jsonl").read_bytes()).hexdigest() or len(data["vectors"]) != count:
                return None
            vectors = data["vectors"].astype(np.float32)
    except (OSError, KeyError, ValueError):
        return None
    return vectors / np.maximum(np.linalg.norm(vectors, axis=1, keepdims=True), 1e-9)


def build_index(module_id: str, embedder: Embedder | None = None) -> dict[str, Any]:
    source = module_source_dir(module_id)
    chunks: list[dict[str, Any]] = []
    jsonl = source / "chunks.jsonl"
    specialist_jsonl = bundled_indexes_dir() / module_id / f"{module_id}_chunks.jsonl"
    if jsonl.is_file():
        chunks.extend(_chunks_from_jsonl(jsonl, module_id))
    elif module_id == "radiologia" and specialist_jsonl.is_file():
        chunks.extend(_chunks_from_radiology_jsonl(specialist_jsonl))
    if source.is_dir():
        for path in sorted(source.rglob("*.md")):
            if _skip_source_path(path):
                continue
            chunks.extend(chunk_markdown(path, module_id))
    module_root = modules_dir() / module_id
    if module_root.is_dir() and module_id != "radiologia":
        for path in sorted(module_root.rglob("*.md")):
            if _skip_source_path(path):
                continue
            # Plantillas, prompts y README no son conocimiento clínico citabile;
            # indexarlos mete placeholders {{fr}} y títulos técnicos en el borrador.
            if path.name.lower() == "readme.md" or "templates" in path.parts or "prompts" in path.parts:
                continue
            chunks.extend(chunk_markdown(path, module_id))
    seen = set()
    unique = []
    for chunk in chunks:
        if chunk["chunk_id"] in seen:
            continue
        seen.add(chunk["chunk_id"])
        unique.append(chunk)
    chunks = unique
    embedder = embedder or Embedder()
    final_path = index_path(module_id)
    # Se construye aparte y se reemplaza al final: si algo falla, el índice anterior sigue sirviendo.
    db_path = final_path.with_name(f"{final_path.stem}.{uuid.uuid4().hex[:8]}.tmp")
    conn = _connect_index(db_path)
    conn.executescript(
        """
        CREATE TABLE chunks (
          chunk_id TEXT PRIMARY KEY,
          doc_id TEXT,
          module_id TEXT,
          title TEXT,
          section TEXT,
          text TEXT,
          source_path TEXT,
          metadata_json TEXT,
          embedding BLOB
        );
        CREATE VIRTUAL TABLE chunks_fts USING fts5(
          chunk_id UNINDEXED,
          title,
          section,
          text,
          tokenize = 'unicode61 remove_diacritics 2'
        );
        CREATE TABLE index_metadata (
          key TEXT PRIMARY KEY,
          value TEXT
        );
        """
    )
    vectors = _bundled_vectors(source, len(chunks), embedder)
    if vectors is None:
        vectors = embedder.encode([c["text"] for c in chunks], kind="passage") if chunks else np.zeros((0, EMBED_DIM), dtype=np.float32)
    vec_ok = False
    try:
        conn.execute(f"CREATE VIRTUAL TABLE chunks_vec USING vec0(chunk_id TEXT PRIMARY KEY, embedding float[{EMBED_DIM}])")
        vec_ok = True
    except sqlite3.Error:
        vec_ok = False

    for chunk, vector in zip(chunks, vectors):
        blob = vector.astype(np.float32).tobytes()
        conn.execute(
            """INSERT INTO chunks (chunk_id, doc_id, module_id, title, section, text, source_path, metadata_json, embedding)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                chunk["chunk_id"], chunk["doc_id"], module_id, chunk["title"], chunk["section"],
                chunk["text"], chunk["source_path"], json.dumps(chunk["metadata"], ensure_ascii=False), blob,
            ),
        )
        conn.execute(
            "INSERT INTO chunks_fts (chunk_id, title, section, text) VALUES (?, ?, ?, ?)",
            (chunk["chunk_id"], chunk["title"], chunk["section"], chunk["text"]),
        )
        if vec_ok:
            try:
                conn.execute("INSERT INTO chunks_vec (chunk_id, embedding) VALUES (?, ?)", (chunk["chunk_id"], blob))
            except sqlite3.Error:
                vec_ok = False

    digest = hashlib.sha256(json.dumps([c["chunk_id"] for c in chunks]).encode()).hexdigest()
    meta = {
        "module_id": module_id,
        "chunk_count": str(len(chunks)),
        "source_doc_count": str(len({c["doc_id"] for c in chunks})),
        "embedding_backend": embedder.backend,
        "retrieval_mode": embedder.retrieval_mode,
        "sqlite_vec": "1" if vec_ok else "0",
        "sha256": digest,
        "source_fingerprint": source_fingerprint(module_id, embedder),
    }
    for key, value in meta.items():
        conn.execute("INSERT INTO index_metadata (key, value) VALUES (?, ?)", (key, value))
    conn.commit()
    conn.close()
    _replace_index(db_path, final_path)
    _write_jsonl(module_id, chunks)
    return {**meta, "chunk_count": len(chunks), "path": str(final_path)}


def _replace_index(new: Path, final: Path) -> None:
    """Windows no permite reemplazar un archivo que otra consulta tiene abierto: reintenta."""
    for attempt in range(20):
        try:
            os.replace(new, final)
            return
        except PermissionError:
            if attempt == 19:
                new.unlink(missing_ok=True)
                raise
            time.sleep(0.1)


def _write_jsonl(module_id: str, chunks: list[dict[str, Any]]) -> None:
    # No sobrescribir el JSONL del especialista de Radiología.
    if module_id == "radiologia" and (bundled_indexes_dir() / "radiologia" / "radiologia_chunks.jsonl").is_file():
        return
    path = indexes_dir() / module_id / f"{module_id}_chunks.jsonl"
    with path.open("w", encoding="utf-8") as handle:
        for chunk in chunks:
            handle.write(json.dumps({k: chunk[k] for k in chunk if k != "metadata"}, ensure_ascii=False) + "\n")


def ensure_index(module_id: str, embedder: Embedder | None = None) -> dict[str, Any]:
    path = index_path(module_id)
    embedder = embedder or Embedder()
    fingerprint = source_fingerprint(module_id, embedder)
    if path.is_file():
        conn = sqlite3.connect(str(path))
        try:
            row = conn.execute("SELECT value FROM index_metadata WHERE key = 'source_fingerprint'").fetchone()
            backend_row = conn.execute("SELECT value FROM index_metadata WHERE key = 'embedding_backend'").fetchone()
            count = conn.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]
        except sqlite3.Error:
            row, count, backend_row = None, 0, None
        conn.close()
        current_backend = embedder.backend
        if row and row[0] == fingerprint and backend_row and backend_row[0] == current_backend:
            return {"module_id": module_id, "chunk_count": count, "path": str(path), "rebuilt": False}
    result = build_index(module_id, embedder=embedder)
    result["rebuilt"] = True
    return result


def _fts_query(text: str) -> str:
    tokens = re.findall(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9]{3,}", text.lower())
    stop = {"para", "como", "este", "esta", "desde", "sobre", "entre", "cuando", "donde", "porque", "paciente"}
    kept = [t for t in tokens if t not in stop][:18]
    if not kept:
        kept = tokens[:8] or ["clinica"]
    return " OR ".join(kept)


def search(module_id: str, query: str, limit: int = 6, embedder: Embedder | None = None,
           per_doc: int = 2) -> list[dict[str, Any]]:
    embedder = embedder or Embedder()
    ensure_index(module_id, embedder=embedder)
    path = index_path(module_id)
    conn = _connect_index(path)
    fts_hits: list[str] = []
    try:
        rows = conn.execute(
            "SELECT chunk_id FROM chunks_fts WHERE chunks_fts MATCH ? ORDER BY bm25(chunks_fts) LIMIT 20",
            (_fts_query(query),),
        ).fetchall()
        fts_hits = [row["chunk_id"] for row in rows]
    except sqlite3.Error:
        fts_hits = []

    vec_hits: list[str] = []
    query_vec = embedder.encode([query], kind="query")[0]
    try:
        rows = conn.execute(
            "SELECT chunk_id FROM chunks_vec WHERE embedding MATCH ? ORDER BY distance LIMIT 20",
            (query_vec.astype(np.float32).tobytes(),),
        ).fetchall()
        vec_hits = [row["chunk_id"] for row in rows]
    except sqlite3.Error:
        rows = conn.execute("SELECT chunk_id, embedding FROM chunks").fetchall()
        scored = []
        for row in rows:
            vec = np.frombuffer(row["embedding"], dtype=np.float32)
            denom = (np.linalg.norm(query_vec) * np.linalg.norm(vec)) or 1.0
            scored.append((float(np.dot(query_vec, vec) / denom), row["chunk_id"]))
        scored.sort(reverse=True)
        vec_hits = [chunk_id for _, chunk_id in scored[:20]]

    fused = _hybrid_scores(conn, query, query_vec, fts_hits, vec_hits, embedder)
    results = []
    seen_docs: dict[str, int] = {}
    for chunk_id, score in fused:
        row = conn.execute("SELECT * FROM chunks WHERE chunk_id = ?", (chunk_id,)).fetchone()
        if not row:
            continue
        doc_id = row["doc_id"]
        # Evita inundar el contexto con muchos fragmentos del mismo documento no relacionado.
        if seen_docs.get(doc_id, 0) >= per_doc:
            continue
        if results and score < (results[0]["score"] * 0.42) and not _lexical_overlap(query, row["title"] + " " + row["text"]):
            continue
        seen_docs[doc_id] = seen_docs.get(doc_id, 0) + 1
        meta = json.loads(row["metadata_json"] or "{}")
        results.append(
            {
                "chunk_id": row["chunk_id"],
                "doc_id": row["doc_id"],
                "source_id": row["doc_id"],
                "title": row["title"],
                "section": row["section"],
                "text": row["text"],
                "excerpt": row["text"][:400],
                "score": score,
                "semantic": float(np.dot(query_vec, np.frombuffer(row["embedding"], dtype=np.float32))),
                "retrieval_mode": embedder.retrieval_mode,
                "metadata": meta,
            }
        )
        if len(results) >= limit:
            break
    conn.close()
    return results


def _lexical_overlap(query: str, text: str) -> bool:
    q = set(re.findall(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9]{4,}", (query or "").lower()))
    t = set(re.findall(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9]{4,}", (text or "").lower()))
    return bool(q & t)


def _hybrid_scores(
    conn: sqlite3.Connection,
    query: str,
    query_vec: np.ndarray,
    fts_hits: list[str],
    vec_hits: list[str],
    embedder: Embedder,
) -> list[tuple[str, float]]:
    bm25_scores: dict[str, float] = {}
    try:
        rows = conn.execute(
            "SELECT chunk_id, bm25(chunks_fts) AS rank FROM chunks_fts WHERE chunks_fts MATCH ? ORDER BY rank LIMIT 30",
            (_fts_query(query),),
        ).fetchall()
        raw = [float(row["rank"]) for row in rows]
        # bm25() de SQLite es más bajo (más negativo) cuando hay mejor coincidencia.
        if raw:
            best = min(raw)
            worst = max(raw)
            span = (worst - best) or 1.0
            for row in rows:
                bm25_scores[row["chunk_id"]] = 1.0 - ((float(row["rank"]) - best) / span)
    except sqlite3.Error:
        for rank, chunk_id in enumerate(fts_hits, start=1):
            bm25_scores[chunk_id] = 1.0 / rank

    cosine_scores: dict[str, float] = {}
    candidate_ids = list(dict.fromkeys(fts_hits + vec_hits))
    if not candidate_ids:
        rows = conn.execute("SELECT chunk_id, embedding FROM chunks").fetchall()
    else:
        placeholders = ",".join("?" for _ in candidate_ids)
        rows = conn.execute(f"SELECT chunk_id, embedding FROM chunks WHERE chunk_id IN ({placeholders})", candidate_ids).fetchall()
        # Completa con el resto si el conjunto candidato es pequeño.
        if len(rows) < 12:
            extra = conn.execute("SELECT chunk_id, embedding FROM chunks").fetchall()
            seen = {row["chunk_id"] for row in rows}
            rows = list(rows) + [row for row in extra if row["chunk_id"] not in seen]
    qn = np.linalg.norm(query_vec) or 1.0
    for row in rows:
        vec = np.frombuffer(row["embedding"], dtype=np.float32)
        denom = (qn * (np.linalg.norm(vec) or 1.0))
        cosine_scores[row["chunk_id"]] = float(np.dot(query_vec, vec) / denom)

    semantic_weight = 0.62 if embedder.semantic else 0.28
    lexical_weight = 1.0 - semantic_weight
    fused: dict[str, float] = {}
    for chunk_id in set(bm25_scores) | set(cosine_scores) | set(fts_hits) | set(vec_hits):
        lexical = bm25_scores.get(chunk_id, 0.0)
        semantic = max(0.0, cosine_scores.get(chunk_id, 0.0))
        fused[chunk_id] = lexical_weight * lexical + semantic_weight * semantic
    rrf = dict(_rrf([fts_hits, vec_hits]))
    for chunk_id, score in rrf.items():
        fused[chunk_id] = fused.get(chunk_id, 0.0) + 0.15 * score
    return sorted(fused.items(), key=lambda item: item[1], reverse=True)


def _rrf(rankings: list[list[str]], k: int = 60) -> list[tuple[str, float]]:
    scores: dict[str, float] = {}
    for ranking in rankings:
        for rank, chunk_id in enumerate(ranking, start=1):
            scores[chunk_id] = scores.get(chunk_id, 0.0) + 1.0 / (k + rank)
    return sorted(scores.items(), key=lambda item: item[1], reverse=True)


def citations_from_hits(hits: list[dict[str, Any]]) -> list[dict[str, Any]]:
    citations = []
    for hit in hits:
        citations.append(
            {
                "source_id": hit["source_id"],
                "title": hit["title"],
                "section": hit["section"],
                "chunk_id": hit["chunk_id"],
                "excerpt": hit.get("excerpt"),
            }
        )
    return citations
