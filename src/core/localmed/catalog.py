from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from localmed.hardware import detect_hardware, recommend_tier
from localmed.paths import repo_root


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


def recommended_llm(hardware: dict[str, Any] | None = None) -> dict[str, Any] | None:
    hw = hardware or detect_hardware()
    tier = hw.get("recommended_tier") or recommend_tier(hw.get("ram_gb"), hw.get("gpu_available"))
    ram = float(hw.get("ram_gb") or 0)
    ranked = []
    for item in llm_entries():
        required = float(item.get("ram_required_gb") or 0)
        if ram and required and ram + 0.4 < required:
            continue
        score = 0
        if item.get("tier") == tier:
            score += 10
        if item.get("quantization") == "Q4_K_M":
            score += 2
        if "qwen2.5" in str(item.get("family")):
            score += 1
        ranked.append((score, float(item.get("ram_recommended_gb") or 0), item))
    if not ranked:
        entries = llm_entries()
        return entries[0] if entries else None
    ranked.sort(key=lambda row: (row[0], row[1]), reverse=True)
    # Prefer the strongest model that still fits the recommended tier.
    tier_matches = [row for row in ranked if row[2].get("tier") == tier]
    pool = tier_matches or ranked
    pool.sort(key=lambda row: (row[0], row[1]), reverse=True)
    return pool[0][2]
