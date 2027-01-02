from __future__ import annotations

import base64
import json
import os
import stat
from pathlib import Path
from typing import Any

from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

from localmed.paths import data_dir

PREFIX = "enc:v1:"
SERVICE = "localmed-desktop"
ACCOUNT = "data-at-rest"


class CryptoError(Exception):
    pass


def encryption_status() -> dict[str, Any]:
    key, backend = _load_or_create_key()
    return {
        "enabled": True,
        "algorithm": "Fernet-AES128-CBC+HMAC (cryptography)",
        "backend": backend,
        "passphrase_protected": backend == "passphrase",
        "key_present": bool(key),
    }


def encrypt_text(plain: str | None) -> str | None:
    if plain is None:
        return None
    if plain.startswith(PREFIX):
        return plain
    token = _fernet().encrypt(plain.encode("utf-8")).decode("ascii")
    return PREFIX + token


def decrypt_text(value: str | None) -> str | None:
    if value is None:
        return None
    if not value.startswith(PREFIX):
        return value
    try:
        return _fernet().decrypt(value[len(PREFIX) :].encode("ascii")).decode("utf-8")
    except InvalidToken as exc:
        raise CryptoError("No se pudo descifrar el historial local. Revise la frase de cifrado.") from exc


def encrypt_json(payload: Any) -> str | None:
    if payload is None:
        return None
    return encrypt_text(json.dumps(payload, ensure_ascii=False))


def decrypt_json(value: str | None) -> Any:
    text = decrypt_text(value)
    if not text:
        return None
    return json.loads(text)


def set_passphrase(passphrase: str) -> dict[str, Any]:
    phrase = (passphrase or "").strip()
    if len(phrase) < 8:
        raise CryptoError("La frase de cifrado debe tener al menos 8 caracteres")
    # La frase protege la clave que ya cifra el historial. Crear otra dejaría ilegibles
    # todos los casos guardados antes.
    dek, _backend = _load_or_create_key()
    salt = os.urandom(16)
    wrapping = _fernet_from_passphrase(phrase, salt)
    blob = {
        "salt": base64.b64encode(salt).decode("ascii"),
        "wrapped_dek": wrapping.encrypt(dek).decode("ascii"),
        "kdf": "pbkdf2-sha256",
        "iterations": 390000,
    }
    path = _passphrase_path()
    path.write_text(json.dumps(blob), encoding="utf-8")
    _chmod_private(path)
    _write_runtime_key(dek, backend="passphrase")
    _unlock_cache(dek)
    return encryption_status()


def unlock_with_passphrase(passphrase: str) -> dict[str, Any]:
    path = _passphrase_path()
    if not path.is_file():
        raise CryptoError("No hay una frase de cifrado configurada")
    blob = json.loads(path.read_text(encoding="utf-8"))
    salt = base64.b64decode(blob["salt"])
    wrapping = _fernet_from_passphrase(passphrase, salt)
    try:
        dek = wrapping.decrypt(blob["wrapped_dek"].encode("ascii"))
    except InvalidToken as exc:
        raise CryptoError("Frase de cifrado incorrecta") from exc
    _unlock_cache(dek)
    return encryption_status()


_RUNTIME_KEY: bytes | None = None
_RUNTIME_BACKEND: str | None = None
_RUNTIME_SCOPE: str | None = None


def reset_runtime_key() -> None:
    global _RUNTIME_KEY, _RUNTIME_BACKEND, _RUNTIME_SCOPE
    _RUNTIME_KEY = None
    _RUNTIME_BACKEND = None
    _RUNTIME_SCOPE = None


def _unlock_cache(key: bytes) -> None:
    global _RUNTIME_KEY, _RUNTIME_BACKEND, _RUNTIME_SCOPE
    _RUNTIME_KEY = key
    _RUNTIME_BACKEND = "passphrase"
    _RUNTIME_SCOPE = str(data_dir())


def _fernet() -> Fernet:
    key, _backend = _load_or_create_key()
    return Fernet(key)


def _load_or_create_key() -> tuple[bytes, str]:
    global _RUNTIME_KEY, _RUNTIME_BACKEND
    env_key = os.environ.get("LOCALMED_DATA_KEY")
    if env_key:
        key = env_key.encode("ascii") if not env_key.startswith("gAAAA") else env_key.encode("ascii")
        try:
            Fernet(key)
            return key, "environment"
        except Exception:
            digest_key = base64.urlsafe_b64encode(env_key.encode("utf-8").ljust(32, b"0")[:32])
            Fernet(digest_key)
            return digest_key, "environment"
    if _RUNTIME_KEY and _RUNTIME_SCOPE == str(data_dir()):
        return _RUNTIME_KEY, _RUNTIME_BACKEND or "memory"
    if _passphrase_path().is_file() and not _RUNTIME_KEY:
        # Passphrase wrap exists but the process has not unlocked yet: keep a
        # machine key only if we previously stored one for unattended start.
        stored = _read_file_key()
        if stored:
            return stored, "file"
        raise CryptoError("El historial está protegido con frase. Desbloquee el cifrado en Ajustes.")
    keychain = _read_keychain()
    if keychain:
        return keychain, "os-keychain"
    stored = _read_file_key()
    if stored:
        _write_keychain(stored)
        return stored, "file" if not _read_keychain() else "os-keychain"
    generated = Fernet.generate_key()
    if _write_keychain(generated):
        _write_file_key(generated)
        return generated, "os-keychain"
    _write_file_key(generated)
    return generated, "file"


def _fernet_from_passphrase(passphrase: str, salt: bytes) -> Fernet:
    kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=390000)
    key = base64.urlsafe_b64encode(kdf.derive(passphrase.encode("utf-8")))
    return Fernet(key)


def _key_path() -> Path:
    return data_dir() / "keys" / "data-at-rest.key"


def _passphrase_path() -> Path:
    return data_dir() / "keys" / "data-at-rest.passphrase.json"


def _read_file_key() -> bytes | None:
    path = _key_path()
    if not path.is_file():
        return None
    raw = path.read_bytes().strip()
    try:
        Fernet(raw)
        return raw
    except Exception:
        return None


def _write_file_key(key: bytes) -> None:
    path = _key_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(key)
    _chmod_private(path)


def _write_runtime_key(key: bytes, backend: str) -> None:
    _write_file_key(key)
    _write_keychain(key)
    global _RUNTIME_BACKEND
    _RUNTIME_BACKEND = backend


def _chmod_private(path: Path) -> None:
    try:
        path.chmod(stat.S_IRUSR | stat.S_IWUSR)
    except OSError:
        pass


def _read_keychain() -> bytes | None:
    try:
        import keyring  # type: ignore

        value = keyring.get_password(SERVICE, ACCOUNT)
        if not value:
            return None
        raw = value.encode("ascii")
        Fernet(raw)
        return raw
    except Exception:
        return None


def _write_keychain(key: bytes) -> bool:
    try:
        import keyring  # type: ignore

        keyring.set_password(SERVICE, ACCOUNT, key.decode("ascii"))
        return True
    except Exception:
        return False
