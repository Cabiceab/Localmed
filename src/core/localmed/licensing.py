from __future__ import annotations

import base64
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from cryptography.hazmat.primitives.serialization import load_pem_public_key

from localmed.db import audit, utcnow
from localmed.paths import public_key_path


class LicenseError(Exception):
    pass


def canonical_payload(payload: dict[str, Any]) -> bytes:
    return json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def load_public_key(path: Path | None = None) -> Ed25519PublicKey:
    pem = (path or public_key_path()).read_bytes()
    key = load_pem_public_key(pem)
    if not isinstance(key, Ed25519PublicKey):
        raise LicenseError("La clave pública no es Ed25519")
    return key


def parse_license_file(raw: str | bytes) -> dict[str, Any]:
    if isinstance(raw, bytes):
        raw = raw.decode("utf-8")
    data = json.loads(raw)
    if "payload" not in data or "signature" not in data:
        raise LicenseError("El archivo de licencia debe contener payload y signature")
    return data


def verify_license(license_obj: dict[str, Any], public_key: Ed25519PublicKey | None = None) -> dict[str, Any]:
    key = public_key or load_public_key()
    payload = license_obj["payload"]
    signature = base64.b64decode(license_obj["signature"])
    try:
        key.verify(signature, canonical_payload(payload))
    except (InvalidSignature, ValueError) as exc:
        raise LicenseError("Firma de licencia inválida") from exc

    expires = payload.get("expires_at")
    if expires:
        exp = datetime.fromisoformat(expires.replace("Z", "+00:00"))
        if exp.tzinfo is None:
            exp = exp.replace(tzinfo=timezone.utc)
        if datetime.now(timezone.utc) > exp:
            raise LicenseError("La licencia está vencida")

    modules = payload.get("modules") or []
    if not isinstance(modules, list) or not modules:
        raise LicenseError("La licencia no habilita ningún módulo")
    return payload


def license_status(conn) -> dict[str, Any]:
    row = conn.execute("SELECT payload_json, activated_at FROM licenses WHERE id = 1").fetchone()
    if not row:
        return {"activated": False, "valid": False, "reason": "Sin licencia activada", "modules": []}
    payload = json.loads(row["payload_json"])
    try:
        verify_license({"payload": payload, "signature": _stored_signature(conn)})
        valid = True
        reason = "ok"
    except LicenseError as exc:
        valid = False
        reason = str(exc)
    return {
        "activated": True,
        "valid": valid,
        "reason": reason,
        "activated_at": row["activated_at"],
        "license_id": payload.get("license_id"),
        "holder": payload.get("holder"),
        "plan": payload.get("plan"),
        "trial": bool(payload.get("trial")),
        "expires_at": payload.get("expires_at"),
        "modules": payload.get("modules") or [],
        "seats": payload.get("seats", 1),
    }


def _stored_signature(conn) -> str:
    row = conn.execute("SELECT value FROM settings WHERE key = 'license_signature'").fetchone()
    return row["value"] if row else ""


def activate_license(conn, raw: str | bytes) -> dict[str, Any]:
    license_obj = parse_license_file(raw)
    payload = verify_license(license_obj)
    conn.execute(
        "INSERT OR REPLACE INTO licenses (id, payload_json, activated_at) VALUES (1, ?, ?)",
        (json.dumps(payload, ensure_ascii=False), utcnow()),
    )
    conn.execute(
        "INSERT OR REPLACE INTO settings (key, value) VALUES ('license_signature', ?)",
        (license_obj["signature"],),
    )
    conn.commit()
    audit(conn, "license.activate", "license", payload.get("license_id"), {"plan": payload.get("plan"), "modules": payload.get("modules")})
    return license_status(conn)


def module_enabled(conn, module_id: str) -> bool:
    status = license_status(conn)
    if not status.get("valid"):
        return False
    enabled = set(status.get("modules") or [])
    aliases = {module_id, module_id.replace("-", "_"), module_id.replace("_", "-")}
    if "suite" in enabled or "*" in enabled:
        return True
    return bool(enabled & aliases)
