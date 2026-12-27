from __future__ import annotations

import os
import platform
import shutil
import subprocess
from pathlib import Path


def detect_hardware() -> dict:
    ram_gb = _ram_gb()
    cpu_count = os.cpu_count() or 1
    gpu_info = _detect_gpu()
    disk_free = _disk_free_gb()
    tier = recommend_tier(ram_gb, gpu_info.get("available"))
    ngl = recommend_gpu_layers(gpu_info)
    threads = max(1, min(cpu_count, 8 if (ram_gb or 0) < 12 else cpu_count))
    return {
        "os": platform.system(),
        "os_release": platform.release(),
        "arch": platform.machine(),
        "cpu_count": cpu_count,
        "cpu_brand": _cpu_brand(),
        "ram_gb": ram_gb,
        "gpu": gpu_info.get("label") or "no detectada",
        "gpu_available": bool(gpu_info.get("available")),
        "gpu_backend": gpu_info.get("backend"),
        "gpu_name": gpu_info.get("name"),
        "vram_gb": gpu_info.get("vram_gb"),
        "cuda": gpu_info.get("backend") == "cuda",
        "metal": gpu_info.get("backend") == "metal",
        "profile": "gpu" if gpu_info.get("available") else ("recomendado" if (ram_gb or 0) >= 16 else "basico"),
        "recommended_tier": tier,
        "recommended_threads": threads,
        "recommended_gpu_layers": ngl,
        "python": platform.python_version(),
        "disk_free_gb": disk_free,
    }


def recommend_tier(ram_gb: float | None, gpu_available: bool = False) -> str:
    ram = float(ram_gb or 0)
    if ram >= 28 or (gpu_available and ram >= 24):
        return "high-precision"
    if ram >= 12:
        return "recommended"
    return "lightweight"


def recommend_gpu_layers(gpu_info: dict | None = None) -> int:
    info = gpu_info or _detect_gpu()
    if not info.get("available"):
        return 0
    vram = info.get("vram_gb")
    if info.get("backend") == "metal":
        return 99
    if vram and vram >= 10:
        return 99
    if vram and vram >= 6:
        return 32
    return 20


def _ram_gb() -> float | None:
    try:
        page = os.sysconf("SC_PAGE_SIZE")
        pages = os.sysconf("SC_PHYS_PAGES")
        return round((page * pages) / (1024**3), 1)
    except (ValueError, OSError, AttributeError):
        pass
    if os.name == "nt":
        try:
            import ctypes

            class MEMORYSTATUSEX(ctypes.Structure):
                _fields_ = [
                    ("dwLength", ctypes.c_ulong),
                    ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong),
                    ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong),
                    ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong),
                    ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
                ]

            stat = MEMORYSTATUSEX()
            stat.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat))
            return round(stat.ullTotalPhys / (1024**3), 1)
        except Exception:
            return None
    return None


def _cpu_brand() -> str:
    system = platform.system()
    try:
        if system == "Linux":
            text = Path("/proc/cpuinfo").read_text(encoding="utf-8", errors="ignore")
            for line in text.splitlines():
                if line.lower().startswith("model name"):
                    return line.split(":", 1)[1].strip()
        if system == "Darwin":
            out = subprocess.check_output(["sysctl", "-n", "machdep.cpu.brand_string"], text=True, timeout=2)
            return out.strip()
        if system == "Windows":
            return platform.processor() or "CPU"
    except Exception:
        pass
    return platform.processor() or platform.machine() or "CPU"


def _detect_gpu() -> dict:
    nvidia = shutil.which("nvidia-smi")
    if nvidia:
        name = "NVIDIA"
        vram_gb = None
        try:
            out = subprocess.check_output(
                [nvidia, "--query-gpu=name,memory.total", "--format=csv,noheader,nounits"],
                text=True,
                timeout=3,
            )
            first = (out.strip().splitlines() or [""])[0]
            parts = [p.strip() for p in first.split(",")]
            if parts and parts[0]:
                name = parts[0]
            if len(parts) > 1:
                vram_gb = round(float(parts[1]) / 1024, 1)
        except Exception:
            pass
        return {
            "available": True,
            "backend": "cuda",
            "name": name,
            "vram_gb": vram_gb,
            "label": f"NVIDIA CUDA · {name}" + (f" · {vram_gb} GB" if vram_gb else ""),
        }
    if platform.system() == "Darwin" and platform.machine() in {"arm64", "aarch64"}:
        return {
            "available": True,
            "backend": "metal",
            "name": "Apple Silicon",
            "vram_gb": None,
            "label": "Apple Silicon (Metal)",
        }
    return {
        "available": False,
        "backend": None,
        "name": None,
        "vram_gb": None,
        "label": "no detectada",
    }


def _disk_free_gb() -> float | None:
    try:
        usage = shutil.disk_usage(Path.cwd())
        return round(usage.free / (1024**3), 1)
    except OSError:
        return None
