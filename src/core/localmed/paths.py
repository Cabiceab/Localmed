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
        # PyInstaller onedir: resources live next to the binary or one level up.
        for candidate in (frozen, frozen.parent, frozen / "resources"):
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
    path = repo_root() / "knowledge-base" / "indexes"
    path.mkdir(parents=True, exist_ok=True)
    return path


def models_dir() -> Path:
    env = os.environ.get("LOCALMED_MODELS")
    if env:
        path = Path(env).expanduser().resolve()
    else:
        path = repo_root() / "models"
    path.mkdir(parents=True, exist_ok=True)
    return path


def public_key_path() -> Path:
    env = os.environ.get("LOCALMED_PUBLIC_KEY")
    if env:
        return Path(env).expanduser().resolve()
    candidates = [
        repo_root() / "src" / "core" / "localmed" / "keys" / "public.pem",
        Path(__file__).resolve().parent / "keys" / "public.pem",
        repo_root() / "keys" / "public.pem",
    ]
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    return candidates[0]
