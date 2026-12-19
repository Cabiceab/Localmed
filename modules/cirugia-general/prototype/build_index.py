#!/usr/bin/env python3
"""Construye un índice local 100% offline (SQLite + FTS5/BM25) a partir de chunks.jsonl."""
import argparse
import json
import sqlite3
from pathlib import Path

DEFAULT_CHUNKS = Path(__file__).resolve().parents[3] / "knowledge-base/sources/cirugia-general/chunks.jsonl"
DEFAULT_DB = Path(__file__).resolve().parent / "cirugia_general_rag.sqlite"


def build_index(chunks_path: Path, db_path: Path) -> int:
    if db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(str(db_path))
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE chunks (
            chunk_id TEXT PRIMARY KEY,
            source_id TEXT NOT NULL,
            especialidad TEXT NOT NULL,
            sindrome TEXT NOT NULL,
            fase TEXT NOT NULL,
            procedimiento TEXT NOT NULL,
            urgencia TEXT NOT NULL,
            tipo_contenido TEXT NOT NULL,
            poblacion TEXT NOT NULL,
            fuente TEXT NOT NULL,
            anio INTEGER NOT NULL,
            seccion TEXT NOT NULL,
            pagina TEXT NOT NULL,
            vigencia TEXT NOT NULL,
            license TEXT NOT NULL,
            url TEXT NOT NULL,
            escalas_criterios TEXT NOT NULL,
            text TEXT NOT NULL
        )
    """)
    cur.execute("""
        CREATE VIRTUAL TABLE chunks_fts USING fts5(
            chunk_id UNINDEXED,
            sindrome,
            fase,
            procedimiento,
            tipo_contenido,
            seccion,
            escalas_criterios,
            text,
            tokenize = 'unicode61 remove_diacritics 2'
        )
    """)
    count = 0
    with chunks_path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            c = json.loads(line)
            escalas_str = ", ".join(c.get("escalas_criterios", []))
            cur.execute(
                """INSERT INTO chunks VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (
                    c["chunk_id"], c["source_id"], c["especialidad"], c["sindrome"],
                    c["fase"], c["procedimiento"], c["urgencia"], c["tipo_contenido"],
                    c["poblacion"], c["fuente"], int(c["anio"]), c["seccion"],
                    c["pagina"], c["vigencia"], c["license"], c["url"], escalas_str, c["text"],
                ),
            )
            cur.execute(
                """INSERT INTO chunks_fts VALUES (?,?,?,?,?,?,?,?)""",
                (
                    c["chunk_id"], c["sindrome"], c["fase"], c["procedimiento"],
                    c["tipo_contenido"], c["seccion"], escalas_str, c["text"],
                ),
            )
            count += 1
    conn.commit()
    conn.close()
    return count


def main():
    p = argparse.ArgumentParser(description="Construir índice SQLite FTS5/BM25 para Cirugía General")
    p.add_argument("--chunks", type=Path, default=DEFAULT_CHUNKS)
    p.add_argument("--db", type=Path, default=DEFAULT_DB)
    args = p.parse_args()
    n = build_index(args.chunks, args.db)
    print(f"Índice construido en {args.db} con {n} fragmentos.")


if __name__ == "__main__":
    main()
