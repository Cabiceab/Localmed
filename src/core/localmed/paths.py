from __future__ import annotations

import os
import sys
from pathlib import Path


def _frozen_root() -> Path | None:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return None


def repo_root() -> Path:
    env = os.environ.get("LOCALMED_ROOT")
    if env:
        return Path(env).expanduser().resolve()
    frozen = _frozen_root()
    if frozen:
        # PyInstaller onedir: resources live next to the binary, in _internal
        # (PyInstaller >= 6) or one level up.
        meipass = getattr(sys, "_MEIPASS", None)
        candidates = [frozen, frozen / "_internal", frozen.parent, frozen / "resources"]
        if meipass:
            candidates.insert(1, Path(meipass))
        for candidate in candidates:
            if (candidate / "modules").is_dir():
                return candidate
        return frozen
    # src/core/localmed/paths.py -> repo root
    return Path(__file__).resolve().parents[3]


def data_dir() -> Path:
    env = os.environ.get("LOCALMED_DATA")
    if env:
        path = Path(env).expanduser().resolve()
    else:
        path = repo_root() / "data"
    path.mkdir(parents=True, exist_ok=True)
    return path


def modules_dir() -> Path:
    return repo_root() / "modules"


def sources_dir() -> Path:
    return repo_root() / "knowledge-base" / "sources"


def indexes_dir() -> Path:
    env = os.environ.get("LOCALMED_INDEXES")
    if env:
        path = Path(env).expanduser().resolve()
    elif os.environ.get("LOCALMED_DATA"):
        # Con datos de usuario explícitos, los índices se escriben ahí para no
        # depender de que la carpeta de instalación sea escribible.
        path = data_dir() / "indexes"
    else:
        path = repo_root() / "knowledge-base" / "indexes"
    path.mkdir(parents=True, exist_ok=True)
    return path


def bundled_indexes_dir() -> Path:
    return repo_root() / "knowledge-base" / "indexes"


def models_dir() -> Path:
    env = os.environ.get("LOCALMED_MODELS")
    if env:
        path = Path(env).expanduser().resolve()
    elif os.environ.get("LOCALMED_DATA"):
        path = data_dir() / "models"
    else:
        path = repo_root() / "models"
    try:
        path.mkdir(parents=True, exist_ok=True)
    except OSError:
        pass
    return path


def model_search_dirs() -> list[Path]:
    """Carpetas donde buscar modelos: la de escritura y la de recursos instalados."""
    dirs: list[Path] = []
    for candidate in (models_dir(), repo_root() / "models"):
        if candidate not in dirs:
            dirs.append(candidate)
    return dirs


def public_key_path() -> Path:
    env = os.environ.get("LOCALMED_PUBLIC_KEY")
    if env:
        return Path(env).expanduser().resolve()
    candidates = [
        repo_root() / "src" / "core" / "localmed" / "keys" / "public.pem",
        Path(__file__).resolve().parent / "keys" / "public.pem",
        repo_root() / "keys" / "public.pem",
        # PyInstaller: la clave se copia a _internal/keys (datas -> "keys").
        *([Path(sys._MEIPASS) / "keys" / "public.pem"] if getattr(sys, "_MEIPASS", None) else []),
        *([_frozen_root() / "_internal" / "keys" / "public.pem"] if _frozen_root() else []),
    ]
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    return candidates[0]
