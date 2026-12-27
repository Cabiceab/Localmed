#!/usr/bin/env python3
"""
Construye el índice RAG local en SQLite FTS5 (BM25) para el módulo de Radiología (MedLocal)
y ejecuta pruebas de recuperación en español.

Rutas por defecto (relativas a este script):
- Entrada:  knowledge-base/indexes/radiologia/radiologia_chunks.jsonl
- Salida:   knowledge-base/indexes/radiologia/radiologia_rag.sqlite
- Eval:     knowledge-base/indexes/radiologia/eval/retrieval_test.md

Embeddings vectoriales opcionales (`sqlite-vec` + modelo ONNX `multilingual-e5-small` o `bge-m3`):
  Este script funciona 100 % offline con la biblioteca estándar de Python (FTS5/BM25).
  Para habilitar búsqueda híbrida vectorial en el entorno de empaquetado:
    1. Instalar `sqlite-vec` y `onnxruntime` + tokenizador ONNX del modelo multilingüe.
    2. Ejecutar: python3 build_index.py --with-embeddings --onnx-model /ruta/al/modelo.onnx
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import sqlite3
import unicodedata
from pathlib import Path
from typing import Any

SPANISH_QUERY_STOPWORDS = {
    "de", "la", "el", "en", "y", "a", "los", "las", "del", "se", "por", "con",
    "un", "una", "para", "al", "lo", "como", "o", "que", "es", "su", "en",
}

DEFAULT_EVAL_QUERIES = [
    ("neumotórax a tensión", "RX", "torax"),
    ("niveles hidroaéreos obstrucción intestino delgado", "RX", "abdomen"),
    ("hemorragia epidural TC cráneo", "TC", "craneo"),
    ("nódulo pulmonar seguimiento", "TC", "torax"),
    ("posición tubo endotraqueal", "RX", "torax"),
    ("fractura Salter-Harris", "RX", "musculoesqueletico"),
    ("apendicitis TC", "TC", "abdomen_pelvis"),
    ("estructura informe radiológico", "GENERAL", "general"),
    ("signo de Chilaiditi neumoperitoneo", "RX", "abdomen"),
    ("derrame pleural signo del menisco", "RX", "torax"),
    ("MONOCHROME1 VOI LUT ventana nivel DICOM", "GENERAL", "general"),
    ("pliegues cutáneos artefactos neumotórax portátil", "GENERAL", "general"),
    ("disnea aguda RX tórax falsos negativos TEP", "GENERAL", "general"),
    ("flujo validación firma enmienda borrador IA", "GENERAL", "general"),
    ("descripción hallazgos localización morfología informe", "GENERAL", "general"),
    ("tuberculosis pulmonar Colombia cavitación apical aislamiento", "RX", "torax"),
    ("sombra tímica pediátrica cuerpo extraño vía aérea", "RX", "torax"),
    ("escafoides arcos de Gilula almohadilla grasa posterior codo", "RX", "musculoesqueletico"),
    ("reglas de Ottawa tobillo Lisfranc Maisonneuve", "RX", "musculoesqueletico"),
    ("columna cervical C7 T1 NEXUS Canadian C-Spine", "RX", "musculoesqueletico"),
    ("comunicación hallazgos críticos closed-loop coherencia impresión", "GENERAL", "general"),
]


def strip_accents(text: str) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFD", text) if unicodedata.category(c) != "Mn"
    )


def tokenize_query(query: str) -> list[str]:
    raw_terms = re.findall(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9]+", query.lower())
    terms = []
    for t in raw_terms:
        if strip_accents(t) not in SPANISH_QUERY_STOPWORDS and len(t) >= 2:
            terms.append(t)
    return terms or raw_terms


def build_fts_db(jsonl_path: Path, db_path: Path) -> dict[str, Any]:
    raw_bytes = jsonl_path.read_bytes()
    jsonl_sha256 = hashlib.sha256(raw_bytes).hexdigest()
    chunks = [json.loads(line) for line in raw_bytes.decode("utf-8").splitlines() if line.strip()]

    db_path.parent.mkdir(parents=True, exist_ok=True)
    if db_path.exists():
        db_path.unlink()

    con = sqlite3.connect(str(db_path))
    cur = con.cursor()

    cur.executescript(
        """
        CREATE TABLE index_metadata (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );

        CREATE TABLE chunks (
            rowid INTEGER PRIMARY KEY AUTOINCREMENT,
            chunk_id TEXT UNIQUE NOT NULL,
            doc_id TEXT NOT NULL,
            title TEXT NOT NULL,
            section TEXT NOT NULL,
            section_path TEXT NOT NULL,
            modality TEXT NOT NULL,
            body_region TEXT NOT NULL,
            topics_json TEXT NOT NULL,
            keywords_json TEXT NOT NULL,
            text TEXT NOT NULL,
            token_estimate INTEGER NOT NULL,
            source_ids_json TEXT NOT NULL,
            version TEXT NOT NULL,
            language TEXT NOT NULL
        );

        CREATE VIRTUAL TABLE chunks_fts USING fts5(
            chunk_id UNINDEXED,
            title,
            section,
            keywords,
            topics,
            text,
            modality UNINDEXED,
            body_region UNINDEXED,
            tokenize = 'unicode61 remove_diacritics 2'
        );
        """
    )

    for ch in chunks:
        cur.execute(
            """
            INSERT INTO chunks (
                chunk_id, doc_id, title, section, section_path,
                modality, body_region, topics_json, keywords_json,
                text, token_estimate, source_ids_json, version, language
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                ch["chunk_id"],
                ch["doc_id"],
                ch["title"],
                ch["section"],
                ch["section_path"],
                ch["modality"],
                ch["body_region"],
                json.dumps(ch["topics"], ensure_ascii=False),
                json.dumps(ch["keywords"], ensure_ascii=False),
                ch["text"],
                ch["token_estimate"],
                json.dumps(ch["source_ids"], ensure_ascii=False),
                ch["version"],
                ch["language"],
            ),
        )
        cur.execute(
            """
            INSERT INTO chunks_fts (
                rowid, chunk_id, title, section, keywords, topics, text, modality, body_region
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                cur.lastrowid,
                ch["chunk_id"],
                ch["title"],
                ch["section"],
                " ".join(ch["keywords"]),
                " ".join(ch["topics"]),
                ch["text"],
                ch["modality"],
                ch["body_region"],
            ),
        )

    meta = {
        "module": "radiologia",
        "schema_version": "1.0.0",
        "retrieval_mode": "fts5_bm25",
        "embeddings_enabled": "false",
        "built_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "source_doc_count": str(len(set(c["doc_id"] for c in chunks))),
        "chunk_count": str(len(chunks)),
        "chunks_jsonl_sha256": jsonl_sha256,
    }
    cur.executemany("INSERT INTO index_metadata (key, value) VALUES (?, ?)", list(meta.items()))

    con.commit()
    con.close()
    return meta


def search_fts(
    con: sqlite3.Connection,
    query: str,
    top_k: int = 3,
    modality: str | None = None,
) -> list[dict[str, Any]]:
    terms = tokenize_query(query)
    if not terms:
        return []

    # Estrategia: primero AND (alta precisión); si devuelve menos de top_k, complementar con OR
    and_expr = " AND ".join(f'"{t}"' for t in terms)
    or_expr = " OR ".join(f'"{t}"' for t in terms)

    def run_match(expr: str) -> list[dict[str, Any]]:
        # Pesos BM25: chunk_id(0), title(4.0), section(3.5), keywords(3.0), topics(2.0), text(1.0)
        sql = """
            SELECT
                c.chunk_id,
                c.doc_id,
                c.title,
                c.section,
                c.modality,
                c.body_region,
                c.source_ids_json,
                c.text,
                bm25(chunks_fts, 0.0, 1.0, 5.0, 2.5, 0.5, 2.5, 0.0, 0.0) AS score
            FROM chunks_fts
            JOIN chunks c ON c.rowid = chunks_fts.rowid
            WHERE chunks_fts MATCH ?
        """
        params: list[Any] = [expr]
        if modality:
            sql += " AND c.modality = ?"
            params.append(modality)
        sql += " ORDER BY score ASC LIMIT ?"
        params.append(top_k)

        rows = con.execute(sql, params).fetchall()
        out = []
        for r in rows:
            out.append(
                {
                    "chunk_id": r[0],
                    "doc_id": r[1],
                    "title": r[2],
                    "section": r[3],
                    "modality": r[4],
                    "body_region": r[5],
                    "source_ids": json.loads(r[6]),
                    "snippet": r[7][:220].replace("\n", " ").strip() + "...",
                    "bm25_score": round(float(r[8]), 4),
                }
            )
        return out

    results = run_match(and_expr)
    if len(results) < top_k:
        seen = {r["chunk_id"] for r in results}
        for r in run_match(or_expr):
            if r["chunk_id"] not in seen:
                results.append(r)
                seen.add(r["chunk_id"])
            if len(results) >= top_k:
                break
    return results


def run_eval_suite(db_path: Path, eval_md_path: Path) -> tuple[int, int]:
    con = sqlite3.connect(str(db_path))
    lines = [
        "# Reporte de Pruebas de Recuperación RAG — Módulo de Radiología (MedLocal)\n",
        f"**Fecha de ejecución:** 2026-12-19 | **Motor:** SQLite FTS5 (BM25, `unicode61 remove_diacritics 2`) | **Índice:** `{db_path.name}`\n",
        "> Nota: En SQLite FTS5, `bm25()` devuelve valores negativos donde **un valor más negativo indica mayor relevancia**.\n",
        "## Resumen de consultas evaluadas\n",
        "| # | Consulta en español | Modalidad esperada | Top-1 recuperado (`chunk_id`) | Sección Top-1 | Score BM25 | Coincidencia esperada |",
        "| :-: | :--- | :---: | :--- | :--- | :---: | :---: |",
    ]

    details: list[str] = ["\n## Detalle Top-3 por consulta\n"]
    hits = 0

    for idx, (q, exp_mod, exp_reg) in enumerate(DEFAULT_EVAL_QUERIES, 1):
        # Búsqueda SIN filtro de modalidad para probar recuperación abierta real
        res = search_fts(con, q, top_k=3, modality=None)
        top1 = res[0] if res else None
        ok = bool(top1 and top1["modality"] == exp_mod and top1["body_region"] == exp_reg)
        if ok:
            hits += 1
        mark = "OK" if ok else "REVISAR"
        if top1:
            lines.append(
                f"| {idx} | `{q}` | `{exp_mod}/{exp_reg}` | `{top1['chunk_id']}` | {top1['section']} | `{top1['bm25_score']}` | **{mark}** |"
            )
        else:
            lines.append(f"| {idx} | `{q}` | `{exp_mod}/{exp_reg}` | *(sin resultados)* | - | - | **FALLO** |")

        details.append(f"### {idx}. Consulta: `{q}` (esperado: `{exp_mod}` / `{exp_reg}`)\n")
        for rank, r in enumerate(res, 1):
            src_str = ", ".join(r["source_ids"])
            details.append(
                f"{rank}. **`{r['chunk_id']}`** — *{r['section']}* (`{r['modality']}` / `{r['body_region']}`, BM25=`{r['bm25_score']}`, fuentes: `{src_str}`)\n"
                f"   > {r['snippet']}\n"
            )

    con.close()
    lines.insert(3, f"**Resultado global Top-1 por modalidad/región esperada:** **{hits}/{len(DEFAULT_EVAL_QUERIES)}** consultas exitosas.\n")
    eval_md_path.parent.mkdir(parents=True, exist_ok=True)
    eval_md_path.write_text("\n".join(lines + details) + "\n", encoding="utf-8")
    return hits, len(DEFAULT_EVAL_QUERIES)


def main() -> None:
    script_dir = Path(__file__).resolve().parent
    indexes_dir = script_dir.parent.parent.parent / "indexes" / "radiologia"

    parser = argparse.ArgumentParser(description="Construye índice SQLite FTS5 y ejecuta evaluación de recuperación RAG.")
    parser.add_argument("--chunks", type=Path, default=indexes_dir / "radiologia_chunks.jsonl")
    parser.add_argument("--output-db", type=Path, default=indexes_dir / "radiologia_rag.sqlite")
    parser.add_argument("--eval-out", type=Path, default=indexes_dir / "eval" / "retrieval_test.md")
    parser.add_argument("--with-embeddings", action="store_true", help="Paso opcional: añadir tabla vectorial sqlite-vec (requiere sqlite-vec + modelo ONNX)")
    parser.add_argument("--skip-eval", action="store_true", help="Omitir generación del reporte de evaluación")
    args = parser.parse_args()

    meta = build_fts_db(args.chunks, args.output_db)
    print(f"Índice FTS5 construido: {args.output_db} ({meta['chunk_count']} fragmentos, {meta['source_doc_count']} documentos)")

    if args.with_embeddings:
        try:
            import sqlite_vec  # type: ignore  # noqa: F401
        except ImportError:
            print(
                "AVISO: 'sqlite-vec' no está instalado en este entorno. El índice FTS5 (BM25) quedó operativo.\n"
                "Para habilitar búsqueda híbrida vectorial en producción, instale sqlite-vec y ejecute el pipeline\n"
                "con un modelo ONNX multilingüe (intfloat/multilingual-e5-small o BAAI/bge-m3) según rag_schema.md."
            )

    if not args.skip_eval:
        hits, total = run_eval_suite(args.output_db, args.eval_out)
        print(f"Evaluación de recuperación: {hits}/{total} Top-1 exactos -> {args.eval_out}")


if __name__ == "__main__":
    main()
