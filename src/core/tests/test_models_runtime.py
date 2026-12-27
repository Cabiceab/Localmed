from __future__ import annotations

import json
import struct
from pathlib import Path

from localmed.catalog import find_entry, load_catalog, recommended_llm
from localmed.hardware import detect_hardware, recommend_tier
from localmed.llm import LocalGGUFLLM, validate_gguf
from localmed.model_manager import import_gguf, list_models


def _write_minimal_gguf(path: Path) -> Path:
    path.write_bytes(b"GGUF" + struct.pack("<I", 3) + struct.pack("<Q", 0) + struct.pack("<Q", 0) + b"\x00" * 32)
    return path


def test_hardware_detects_cpu_ram_and_tier():
    hw = detect_hardware()
    assert hw["cpu_count"] >= 1
    assert hw["ram_gb"] is None or hw["ram_gb"] > 0
    assert hw["recommended_tier"] in {"lightweight", "recommended", "high-precision"}
    assert recommend_tier(6) == "lightweight"
    assert recommend_tier(16) == "recommended"
    assert recommend_tier(32) == "high-precision"
    assert "gpu_backend" in hw
    assert "cuda" in hw and "metal" in hw


def test_catalog_has_spanish_tiers_and_checksums():
    catalog = load_catalog()
    assert catalog["llm"]
    tiers = {item["tier"] for item in catalog["llm"]}
    assert {"lightweight", "recommended", "high-precision"} <= tiers
    for item in catalog["llm"]:
        assert item["filename"].endswith(".gguf")
        assert item["sha256"] and len(item["sha256"]) == 64
        assert item["disk_bytes"] > 1_000_000
        assert item["ram_required_gb"] >= 4
        assert item["source"]["url"].startswith("https://")
        assert "es" in item["languages"]
    embed = catalog["embeddings"][0]
    assert embed["id"] == "multilingual-e5-small-onnx"
    rec = recommended_llm({"ram_gb": 16, "recommended_tier": "recommended", "gpu_available": False})
    assert rec and rec["tier"] == "recommended"
    assert find_entry("qwen2.5-7b-instruct-q4_k_m")


def test_local_gguf_import_and_validation(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALMED_DATA", str(tmp_path / "data"))
    monkeypatch.setenv("LOCALMED_MODELS", str(tmp_path / "models"))
    bad = tmp_path / "falso.gguf"
    bad.write_bytes(b"NOTG" + b"\x00" * 40)
    try:
        validate_gguf(bad)
        assert False, "debía rechazar un archivo sin firma GGUF"
    except Exception as exc:
        assert "GGUF" in str(exc)
    good = _write_minimal_gguf(tmp_path / "consulta-local.gguf")
    info = validate_gguf(good)
    assert info["version"] == 3
    imported = import_gguf(good)
    assert imported["filename"] == "consulta-local.gguf"
    assert Path(imported["path"]).is_file()
    listed = list_models()
    names = {item["filename"] for item in listed["llm"]}
    assert "consulta-local.gguf" in names


def test_local_gguf_runtime_falls_back_without_weights(monkeypatch):
    monkeypatch.delenv("LOCALMED_MODEL_PATH", raising=False)
    runtime = LocalGGUFLLM()
    started = runtime.start(model_path=Path("/tmp/no-existe-localmed.gguf"))
    assert started is False
    assert runtime.ready is False
