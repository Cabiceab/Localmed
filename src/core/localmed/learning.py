"""Aprendizaje local a partir de los casos que el médico firma.

Cuando el médico elige a mano el motivo y firma el caso, se recuerda cómo estaba
escrito. Si varios casos firmados coinciden, la próxima vez ese motivo se propone solo.

Límites deliberados:
- Todo queda cifrado en este equipo; nada se envía ni se comparte.
- Solo aprende de elecciones explícitas en casos firmados, nunca de su propia salida.
- Solo agrega motivos. No quita los que reconoce el catálogo ni toca alertas, escalas o dosis.
"""
from __future__ import annotations

import logging
import re
import sqlite3
from collections import Counter
from typing import Any

from localmed.clinical_nlp import affirmed, canon
from localmed.db import utcnow

# Un solo caso puede ser un error de selección: se exigen dos casos distintos.
MIN_CASES = 2
MAX_WORDS = 12
SETTING = "learning_enabled"

# No describen el síntoma y harían cada frase irrepetible.
_NOISE = set(
    "hace desde dia dias hora horas semana semanas mes meses ano anos ayer hoy anoche paciente refiere consulta "
    "presenta manifiesta acude viene por que con y e".split()
)
_NEGATIONS = {"no", "ni", "sin", "niega", "niegan", "niego", "nunca", "tampoco", "nada", "ausencia"}
_DEFAULT_TEXT = {"quirurgica"}  # Motivo por defecto de Cirugía ("Consulta quirúrgica").

# Copia descifrada en memoria: (módulo, frase, motivo). Se reemplaza completa en cada cambio.
_examples: tuple[tuple[str, str, str], ...] = ()


def phrase_key(case: dict[str, Any]) -> str:
    """Palabras clave del motivo escrito, sin números, fechas ni palabras vacías."""
    text = canon(str(case.get("chief_complaint") or case.get("motivo_consulta") or ""))
    words = [w for w in re.findall(r"\w+", text) if w not in _NOISE and not any(c.isdigit() for c in w)]
    key = " ".join(words)
    return "" if len(words) > MAX_WORDS or key in _DEFAULT_TEXT else key


def _matches(phrase: str, key: str, chief: str) -> bool:
    if phrase == key:
        return True
    words = phrase.split()
    # Con una sola palabra o una negación de por medio solo vale la coincidencia exacta.
    if len(words) < 2 or _NEGATIONS & {*words, *re.findall(r"\w+", chief)}:
        return False
    return affirmed(chief, "+".join(words))


def suggest(case: dict[str, Any], module_id: str | None) -> str | None:
    """Motivo aprendido para este texto, si lo respaldan suficientes casos y la mayoría coincide."""
    if not _examples or not module_id:
        return None
    key = phrase_key(case)
    if not key:
        return None
    chief = canon(str(case.get("chief_complaint") or case.get("motivo_consulta") or ""))
    votes = Counter(complaint for module, phrase, complaint in _examples if module == module_id and _matches(phrase, key, chief))
    if not votes:
        return None
    complaint_id, count = votes.most_common(1)[0]
    return complaint_id if count >= MIN_CASES and count * 2 > sum(votes.values()) else None


def is_enabled(conn: sqlite3.Connection) -> bool:
    row = conn.execute("SELECT value FROM settings WHERE key = ?", (SETTING,)).fetchone()
    return row is None or row["value"] == "1"


def set_enabled(conn: sqlite3.Connection, enabled: bool) -> None:
    conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (SETTING, "1" if enabled else "0"))
    conn.commit()
    reload(conn)


def _rows(conn: sqlite3.Connection) -> list[dict[str, Any]]:
    from localmed.crypto import CryptoError, decrypt_json  # Diferido: el razonador no necesita cifrado.

    out = []
    for row in conn.execute("SELECT * FROM learned_motives ORDER BY created_at DESC, case_id").fetchall():
        try:
            data = decrypt_json(row["data_json"]) or {}
        except CryptoError:
            continue  # Historial bloqueado o cifrado con otra clave: no se usa.
        out.append({"case_id": row["case_id"], "module_id": row["module_id"], "created_at": row["created_at"], **data})
    return out


def reload(conn: sqlite3.Connection) -> None:
    global _examples
    _examples = tuple((r["module_id"], r["phrase"], r["complaint_id"]) for r in _rows(conn)) if is_enabled(conn) else ()


def clear_memory() -> None:
    global _examples
    _examples = ()


def learn(conn: sqlite3.Connection, case_id: str, module_id: str, case: dict[str, Any]) -> bool:
    """Registra un caso firmado. Un caso cuenta una sola vez aunque se firme de nuevo."""
    from localmed.clinical_reasoner import list_complaints
    from localmed.crypto import encrypt_json

    complaint_id = str(case.get("motivo_id") or "")
    phrase = phrase_key(case)
    if not is_enabled(conn) or not phrase or complaint_id not in {item["id"] for item in list_complaints(module_id)}:
        return False
    conn.execute(
        "INSERT OR REPLACE INTO learned_motives (case_id, module_id, data_json, created_at) VALUES (?, ?, ?, ?)",
        (case_id, module_id, encrypt_json({"phrase": phrase, "complaint_id": complaint_id}), utcnow()),
    )
    conn.commit()
    reload(conn)
    return True


def learn_safely(conn: sqlite3.Connection, case_id: str, module_id: str, case: dict[str, Any]) -> bool:
    """Aprender es accesorio: un fallo aquí no puede impedir la firma del caso."""
    from localmed.crypto import CryptoError

    try:
        return learn(conn, case_id, module_id, case)
    except (CryptoError, sqlite3.Error):
        logging.getLogger("localmed").exception("No se pudo aprender del caso %s", case_id)
        return False


def forget(conn: sqlite3.Connection, case_id: str) -> bool:
    deleted = conn.execute("DELETE FROM learned_motives WHERE case_id = ?", (case_id,)).rowcount
    conn.commit()
    reload(conn)
    return bool(deleted)


def status(conn: sqlite3.Connection) -> dict[str, Any]:
    from localmed.clinical_reasoner import list_complaints

    labels: dict[str, dict[str, str]] = {}
    items = []
    for row in _rows(conn):
        module_id = row["module_id"]
        if module_id not in labels:
            labels[module_id] = {item["id"]: item["label"] for item in list_complaints(module_id)}
        items.append({
            **row,
            "label": labels[module_id].get(row["complaint_id"], row["complaint_id"]),
            "active": suggest({"chief_complaint": row["phrase"]}, module_id) == row["complaint_id"],
        })
    return {"enabled": is_enabled(conn), "min_cases": MIN_CASES, "items": items}
