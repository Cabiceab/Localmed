from __future__ import annotations

import os
import platform
import shutil
from pathlib import Path


def detect_hardware() -> dict:
    ram_gb = None
    try:
        page = os.sysconf("SC_PAGE_SIZE")
        pages = os.sysconf("SC_PHYS_PAGES")
        ram_gb = round((page * pages) / (1024**3), 1)
    except (ValueError, OSError, AttributeError):
        ram_gb = None

    gpu = "no detectada"
    nvidia = shutil.which("nvidia-smi")
    if nvidia:
        gpu = "NVIDIA (nvidia-smi disponible)"
    elif platform.system() == "Darwin" and platform.machine() in {"arm64", "aarch64"}:
        gpu = "Apple Silicon (Metal)"

    profile = "basico"
    if ram_gb and ram_gb >= 30:
        profile = "recomendado"
    if gpu != "no detectada":
        profile = "gpu"

    return {
        "os": platform.system(),
        "os_release": platform.release(),
        "arch": platform.machine(),
        "cpu_count": os.cpu_count(),
        "ram_gb": ram_gb,
        "gpu": gpu,
        "profile": profile,
        "python": platform.python_version(),
        "disk_free_gb": _disk_free_gb(),
    }


def _disk_free_gb() -> float | None:
    try:
        usage = shutil.disk_usage(Path.cwd())
        return round(usage.free / (1024**3), 1)
    except OSError:
        return None
