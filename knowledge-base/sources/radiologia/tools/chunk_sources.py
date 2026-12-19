#!/usr/bin/env python3
"""
Genera el corpus troceado (JSONL) para RAG local del módulo de Radiología (MedLocal).

Rutas por defecto (relativas a este script):
- Entrada:  knowledge-base/sources/radiologia/[0-9][0-9]_*.md
- Salida:   knowledge-base/indexes/radiologia/radiologia_chunks.jsonl

Sin dependencias externas (solo biblioteca estándar de Python 3).
"""

from __future__ import annotations

import argparse
import json
import re
import unicodedata
from pathlib import Path
from typing import Any

# Stopwords básicas en español para extracción de keywords
SPANISH_STOPWORDS = {
    "de", "la", "el", "en", "y", "a", "los", "las", "del", "se", "por", "con", "un", "una",
    "para", "al", "lo", "como", "mas", "o", "pero", "sus", "le", "ha", "me", "si", "sin",
    "sobre", "este", "ya", "entre", "cuando", "todo", "esta", "ser", "son", "dos", "tambien",
    "fue", "habia", "era", "muy", "anos", "hasta", "desde", "esta", "mi", "porque", "que",
    "es", "su", "no", "si", "puede", "pueden", "debe", "deben", "ante", "tras", "bajo",
    "cual", "cuales", "donde", "unos", "unas", "ese", "esa", "estos", "estas", "cada",
    "solo", "sino", "asi", "bien", "parte", "tipo", "caso", "casos", "uso", "forma",
    "nivel", "mayor", "menor", "alto", "bajo", "alta", "baja", "mas", "menos", "otra", "otro",
}


def strip_accents(text: str) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFD", text) if unicodedata.category(c) != "Mn"
    )


def estimate_tokens(text: str) -> int:
    """Estimación conservadora de tokens para texto médico en español (~1.33x palabras)."""
    words = re.findall(r"\S+", text)
    return max(1, int(round(len(words) * 1.33)))


def parse_simple_yaml_front_matter(raw_text: str) -> tuple[dict[str, Any], str]:
    """Parsea front matter YAML simple (escalares y listas con '- ') sin requerir PyYAML."""
    if not raw_text.startswith("---\n"):
        raise ValueError("El documento no inicia con front matter YAML ('---').")
    end_idx = raw_text.find("\n---\n", 4)
    if end_idx == -1:
        raise ValueError("No se encontró cierre del front matter YAML ('---').")

    yaml_block = raw_text[4:end_idx]
    body = raw_text[end_idx + 5 :].strip()

    meta: dict[str, Any] = {}
    current_list_key: str | None = None

    for line in yaml_block.splitlines():
        if not line.strip() or line.strip().startswith("#"):
            continue
        if line.startswith("  - ") or line.startswith("- "):
            if current_list_key is None:
                continue
            val = line.split("- ", 1)[1].strip().strip('"').strip("'")
            meta[current_list_key].append(val)
        elif ":" in line:
            key, val = line.split(":", 1)
            key = key.strip()
            val = val.strip()
            if val == "":
                meta[key] = []
                current_list_key = key
            else:
                meta[key] = val.strip('"').strip("'")
                current_list_key = None

    return meta, body


def split_into_sections(body: str, doc_title: str) -> list[dict[str, str]]:
    """Divide el cuerpo Markdown por encabezados ## y ### conservando la ruta jerárquica."""
    lines = body.splitlines()
    sections: list[dict[str, str]] = []

    h2 = ""
    h3 = ""
    buf: list[str] = []

    def flush() -> None:
        text = "\n".join(buf).strip()
        if not text:
            return
        # Ignorar nota de alcance introductoria previa al primer encabezado ## (ya reflejada en metadatos)
        if not h2:
            return
        sec_title = h3 or h2 or "Introducción"
        parts = [doc_title]
        if h2:
            parts.append(h2)
        if h3:
            parts.append(h3)
        sections.append(
            {
                "h2": h2,
                "section": sec_title,
                "section_path": " > ".join(parts),
                "text": text,
            }
        )

    for line in lines:
        if line.startswith("# ") and not line.startswith("## "):
            # H1 ya está en title; no iniciar sección vacía
            continue
        elif line.startswith("## "):
            flush()
            buf = []
            h2 = line[3:].strip()
            h3 = ""
        elif line.startswith("### "):
            flush()
            buf = []
            h3 = line[4:].strip()
        else:
            buf.append(line)

    flush()
    return sections


def merge_small_sections(
    sections: list[dict[str, str]], min_tokens: int = 260, max_tokens: int = 580
) -> list[dict[str, str]]:
    """Agrupa subsecciones cortas consecutivas dentro del mismo encabezado H2 para acercarse a 300-600 tokens."""
    if not sections:
        return []
    merged: list[dict[str, str]] = []
    cur = dict(sections[0])

    for nxt in sections[1:]:
        cur_tok = estimate_tokens(cur["text"])
        nxt_tok = estimate_tokens(nxt["text"])
        same_h2 = cur["h2"] and (cur["h2"] == nxt["h2"])
        if same_h2 and (cur_tok < min_tokens or nxt_tok < 160) and (cur_tok + nxt_tok) <= max_tokens:
            cur["text"] = f"{cur['text']}\n\n### {nxt['section']}\n{nxt['text']}"
            if nxt["section"] not in cur["section"]:
                cur["section"] = f"{cur['h2']}"
                cur["section_path"] = f"{cur['section_path'].split(' > ')[0]} > {cur['h2']}"
        else:
            merged.append(cur)
            cur = dict(nxt)

    merged.append(cur)
    return merged


def split_large_section(
    sec: dict[str, str], max_tokens: int = 600, overlap_tokens: int = 65
) -> list[dict[str, str]]:
    """Divide secciones > max_tokens por párrafos con solapamiento aproximado."""
    if estimate_tokens(sec["text"]) <= max_tokens:
        return [sec]

    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", sec["text"]) if p.strip()]
    pieces: list[dict[str, str]] = []
    cur_paras: list[str] = []

    def cur_tokens() -> int:
        return estimate_tokens("\n\n".join(cur_paras))

    for p in paragraphs:
        if cur_paras and (cur_tokens() + estimate_tokens(p) > max_tokens):
            pieces.append(
                {
                    "section": sec["section"],
                    "section_path": sec["section_path"],
                    "text": "\n\n".join(cur_paras),
                }
            )
            # Construir overlap tomando párrafos finales hasta ~overlap_tokens
            overlap: list[str] = []
            for prev_p in reversed(cur_paras):
                overlap.insert(0, prev_p)
                if estimate_tokens("\n\n".join(overlap)) >= overlap_tokens:
                    break
            cur_paras = overlap + [p]
        else:
            cur_paras.append(p)

    if cur_paras:
        pieces.append(
            {
                "section": sec["section"],
                "section_path": sec["section_path"],
                "text": "\n\n".join(cur_paras),
            }
        )

    if len(pieces) > 1:
        for i, pc in enumerate(pieces, 1):
            pc["section"] = f"{sec['section']} (parte {i}/{len(pieces)})"
    return pieces


def extract_keywords(section: str, topics: list[str], text: str, limit: int = 12) -> list[str]:
    """Extrae keywords clínicas limpias a partir de temas, encabezado y términos frecuentes."""
    kws: list[str] = []
    seen: set[str] = set()

    def add_kw(term: str) -> None:
        clean = term.strip().lower()
        norm = strip_accents(clean)
        if len(norm) < 3 or norm in SPANISH_STOPWORDS or norm in seen:
            return
        seen.add(norm)
        kws.append(clean)

    # Primero palabras del encabezado específico de la sección
    for w in re.findall(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9/\-]{3,}", section):
        add_kw(w)

    # Términos en negrita del texto del fragmento (signos y criterios clave de esta sección)
    for bold in re.findall(r"\*\*([^*]{3,45})\*\*", text):
        if len(bold.split()) <= 4:
            add_kw(bold.rstrip(":.,;"))
            if len(kws) >= limit:
                return kws[:limit]

    # Palabras del encabezado de sección
    for w in re.findall(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9/\-]{3,}", section):
        add_kw(w)
        if len(kws) >= limit:
            break

    return kws[:limit]


def process_documents(sources_dir: Path, output_jsonl: Path) -> list[dict[str, Any]]:
    md_files = sorted(sources_dir.glob("[0-9][0-9]_*.md"))
    if not md_files:
        raise FileNotFoundError(f"No se encontraron archivos [0-9][0-9]_*.md en {sources_dir}")

    all_chunks: list[dict[str, Any]] = []

    for md_path in md_files:
        raw = md_path.read_text(encoding="utf-8")
        meta, body = parse_simple_yaml_front_matter(raw)

        doc_id = meta["doc_id"]
        title = meta["title"]
        modality = meta["modality"]
        body_region = meta["body_region"]
        topics = meta.get("topics", [])
        source_ids = meta.get("source_ids", [])
        version = meta.get("version", "1.0.0")

        sections = split_into_sections(body, title)
        merged = merge_small_sections(sections, min_tokens=260, max_tokens=580)

        doc_chunks: list[dict[str, str]] = []
        for sec in merged:
            doc_chunks.extend(split_large_section(sec, max_tokens=600, overlap_tokens=65))

        for idx, ch in enumerate(doc_chunks, 1):
            chunk_id = f"{doc_id}__c{idx:03d}"
            text_clean = ch["text"].strip()
            record = {
                "chunk_id": chunk_id,
                "doc_id": doc_id,
                "title": title,
                "section": ch["section"],
                "section_path": ch["section_path"],
                "modality": modality,
                "body_region": body_region,
                "topics": topics,
                "keywords": extract_keywords(ch["section"], topics, text_clean),
                "text": text_clean,
                "token_estimate": estimate_tokens(text_clean),
                "source_ids": source_ids,
                "version": version,
                "language": "es",
            }
            all_chunks.append(record)

    output_jsonl.parent.mkdir(parents=True, exist_ok=True)
    with output_jsonl.open("w", encoding="utf-8") as f:
        for rec in all_chunks:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    return all_chunks


def main() -> None:
    script_dir = Path(__file__).resolve().parent
    default_sources = script_dir.parent
    # knowledge-base/sources/radiologia -> knowledge-base/indexes/radiologia
    default_output = default_sources.parent.parent / "indexes" / "radiologia" / "radiologia_chunks.jsonl"

    parser = argparse.ArgumentParser(description="Trocea documentos Markdown de Radiología a JSONL para RAG local.")
    parser.add_argument("--sources-dir", type=Path, default=default_sources, help="Carpeta con archivos Markdown fuente")
    parser.add_argument("--output", type=Path, default=default_output, help="Ruta del archivo JSONL de salida")
    args = parser.parse_args()

    chunks = process_documents(args.sources_dir, args.output)
    tokens = [c["token_estimate"] for c in chunks]
    print(f"Documentos procesados: {len(set(c['doc_id'] for c in chunks))}")
    print(f"Fragmentos generados:  {len(chunks)}")
    print(f"Tokens estimados:      min={min(tokens)}, prom={sum(tokens)//len(tokens)}, max={max(tokens)}")
    print(f"Archivo generado:      {args.output}")


if __name__ == "__main__":
    main()
