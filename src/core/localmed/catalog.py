from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from localmed.hardware import detect_hardware, recommend_tier
from localmed.paths import repo_root

COMMERCIAL_LICENSE_IDS = {"apache-2.0", "mit", "llama3.2"}
NON_COMMERCIAL_LICENSE_MARKERS = (
    "research",
    "non-commercial",
    "noncommercial",
    "no comercial",
    "qwen-research",
)


def catalog_path() -> Path:
    candidates = [
        repo_root() / "models_catalog.json",
        Path(__file__).resolve().parent / "models_catalog.json",
        repo_root() / "src" / "core" / "localmed" / "models_catalog.json",
    ]
    for path in candidates:
        if path.is_file():
            return path
    return candidates[0]


def load_catalog() -> dict[str, Any]:
    path = catalog_path()
    if not path.is_file():
        return {"version": "0", "tiers": [], "llm": [], "embeddings": []}
    return json.loads(path.read_text(encoding="utf-8"))


def llm_entries() -> list[dict[str, Any]]:
    return list(load_catalog().get("llm") or [])


def embedding_entries() -> list[dict[str, Any]]:
    return list(load_catalog().get("embeddings") or [])


def find_entry(model_id: str) -> dict[str, Any] | None:
    for item in llm_entries() + embedding_entries():
        if item.get("id") == model_id:
            return item
    return None


def is_commercially_usable(item: dict[str, Any] | None) -> bool:
    if not item:
        return False
    if item.get("evaluation_only") is True:
        return False
    if item.get("commercial_ok") is False:
        return False
    license_id = str(item.get("license_id") or "").strip().lower()
    license_name = str(item.get("license") or "").strip().lower()
    if license_id and license_id not in COMMERCIAL_LICENSE_IDS:
        return False
    if any(marker in license_name or marker in license_id for marker in NON_COMMERCIAL_LICENSE_MARKERS):
        return False
    return bool(item.get("commercial_ok", True))


def display_name_for(item: dict[str, Any] | None) -> str:
    if not item:
        return ""
    return str(item.get("display_name") or item.get("name") or item.get("id") or "")


def catalog_filenames_evaluation_only() -> set[str]:
    names: set[str] = set()
    for item in llm_entries():
        if not is_commercially_usable(item):
            filename = str(item.get("filename") or "").lower()
            if filename:
                names.add(filename)
    return names


def llama_offered() -> bool:
    return any(item.get("built_with_llama") or "llama" in str(item.get("family") or "").lower() for item in llm_entries())


def recommended_llm(hardware: dict[str, Any] | None = None) -> dict[str, Any] | None:
    hw = hardware or detect_hardware()
    tier = hw.get("recommended_tier") or recommend_tier(hw.get("ram_gb"), hw.get("gpu_available"))
    ram = float(hw.get("ram_gb") or 0)
    ranked: list[tuple[int, float, int, dict[str, Any]]] = []
    for item in llm_entries():
        if not is_commercially_usable(item) or item.get("recommend") is False:
            continue
        required = float(item.get("ram_required_gb") or 0)
        if ram and required and ram + 0.4 < required:
            continue
        tier_match = 1 if item.get("tier") == tier else 0
        q4 = 1 if item.get("quantization") == "Q4_K_M" else 0
        ranked.append((tier_match, float(item.get("ram_recommended_gb") or 0), q4, item))
    if not ranked:
        commercial = [item for item in llm_entries() if is_commercially_usable(item)]
        return commercial[0] if commercial else None
    ranked.sort(key=lambda row: (row[0], row[1], row[2]), reverse=True)
    return ranked[0][3]
