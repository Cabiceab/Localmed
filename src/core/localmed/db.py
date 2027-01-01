from __future__ import annotations

import hashlib
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from localmed.paths import data_dir


SCHEMA = """
CREATE TABLE IF NOT EXISTS licenses (
  id INTEGER PRIMARY KEY CHECK (id = 1),
  payload_json TEXT NOT NULL,
  activated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS cases (
  id TEXT PRIMARY KEY,
  module_id TEXT NOT NULL,
  title TEXT,
  status TEXT NOT NULL,
  input_json TEXT NOT NULL,
  output_json TEXT,
  edited_json TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS studies (
  id TEXT PRIMARY KEY,
  status TEXT NOT NULL,
  input_json TEXT NOT NULL,
  output_json TEXT,
  report_json TEXT,
  validated_json TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS study_images (
  id TEXT PRIMARY KEY,
  study_id TEXT NOT NULL,
  filename TEXT NOT NULL,
  stored_path TEXT NOT NULL,
  preview_path TEXT,
  source_type TEXT NOT NULL,
  metadata_json TEXT,
  quality_json TEXT
);
CREATE TABLE IF NOT EXISTS audit_log (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ts TEXT NOT NULL,
  actor TEXT NOT NULL,
  action TEXT NOT NULL,
  entity_type TEXT,
  entity_id TEXT,
  detail_json TEXT,
  prev_hash TEXT,
  entry_hash TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS settings (
  key TEXT PRIMARY KEY,
  value TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS learned_motives (
  case_id TEXT PRIMARY KEY,
  module_id TEXT NOT NULL,
  data_json TEXT NOT NULL,
  created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS study_annotations (
  id TEXT PRIMARY KEY,
  study_id TEXT NOT NULL,
  image_id TEXT NOT NULL,
  frame_index INTEGER NOT NULL DEFAULT 0,
  kind TEXT NOT NULL,
  geometry_json TEXT NOT NULL,
  measurement_value REAL,
  measurement_unit TEXT,
  label TEXT,
  created_by TEXT NOT NULL,
  created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS report_versions (
  id TEXT PRIMARY KEY,
  study_id TEXT NOT NULL,
  version_number INTEGER NOT NULL,
  parent_version_id TEXT,
  status TEXT NOT NULL,
  source TEXT NOT NULL,
  report_json TEXT NOT NULL,
  amendment_reason TEXT,
  urgent_flags_acknowledged INTEGER NOT NULL DEFAULT 0,
  physician_name TEXT,
  physician_license TEXT,
  content_sha256 TEXT NOT NULL,
  created_at TEXT NOT NULL,
  validated_at TEXT,
  UNIQUE (study_id, version_number)
);
"""


def utcnow() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def connect(db_path: Path | None = None) -> sqlite3.Connection:
    path = db_path or (data_dir() / "localmed.db")
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    conn.executescript(SCHEMA)
    for table in ("cases", "studies"):
        cols = {row[1] for row in conn.execute(f"PRAGMA table_info({table})")}
        if "encounter_json" not in cols:
            conn.execute(f"ALTER TABLE {table} ADD COLUMN encounter_json TEXT")
    conn.commit()
    return conn


def audit(conn: sqlite3.Connection, action: str, entity_type: str | None = None,
          entity_id: str | None = None, detail: dict | None = None, actor: str = "local-physician") -> None:
    prev = conn.execute("SELECT entry_hash FROM audit_log ORDER BY id DESC LIMIT 1").fetchone()
    prev_hash = prev["entry_hash"] if prev else "genesis"
    ts = utcnow()
    payload = json.dumps(
        {"ts": ts, "actor": actor, "action": action, "entity_type": entity_type,
         "entity_id": entity_id, "detail": detail or {}, "prev_hash": prev_hash},
        ensure_ascii=False, sort_keys=True,
    )
    entry_hash = hashlib.sha256(payload.encode("utf-8")).hexdigest()
    conn.execute(
        """INSERT INTO audit_log (ts, actor, action, entity_type, entity_id, detail_json, prev_hash, entry_hash)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (ts, actor, action, entity_type, entity_id, json.dumps(detail or {}, ensure_ascii=False), prev_hash, entry_hash),
    )
    conn.commit()


def row_to_dict(row: sqlite3.Row | None) -> dict[str, Any] | None:
    if row is None:
        return None
    return {k: row[k] for k in row.keys()}
