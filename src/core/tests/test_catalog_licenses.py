from __future__ import annotations

from localmed.catalog import (
    embedding_entries,
    is_commercially_usable,
    llm_entries,
    load_catalog,
    recommended_llm,
)
from localmed.hardware import recommend_tier
from localmed.llm import find_gguf_model
from localmed.model_manager import list_models


COMMERCIAL_IDS = {"apache-2.0", "mit", "llama3.2"}


def test_every_catalog_model_has_verified_license_fields():
    catalog = load_catalog()
    entries = list(catalog["llm"]) + list(catalog["embeddings"])
    assert entries
    for item in entries:
        assert item.get("display_name"), item["id"]
        assert item.get("license"), item["id"]
        assert item.get("license_id"), item["id"]
        assert item.get("license_url", "").startswith("https://"), item["id"]
        assert "commercial_ok" in item
        assert "evaluation_only" in item


def test_qwen_3b_is_research_only_and_not_apache():
    item = next(entry for entry in llm_entries() if entry["id"] == "qwen2.5-3b-instruct-q4_k_m")
    assert item["license"] == "Qwen RESEARCH LICENSE AGREEMENT"
    assert item["license_id"] == "qwen-research"
    assert item["commercial_ok"] is False
    assert item["evaluation_only"] is True
    assert "apache" not in item["license"].lower()
    assert is_commercially_usable(item) is False
    assert "no comercial" in (item.get("usage_label") or "")


def test_recommended_and_default_models_are_commercial():
    hardware_profiles = [
        {"ram_gb": 4.0, "gpu_available": False},
        {"ram_gb": 7.8, "gpu_available": True, "cpu_count": 8},
        {"ram_gb": 8.0, "gpu_available": False},
        {"ram_gb": 16.0, "gpu_available": False},
        {"ram_gb": 32.0, "gpu_available": True},
    ]
    for profile in hardware_profiles:
        profile = {**profile, "recommended_tier": recommend_tier(profile["ram_gb"], profile.get("gpu_available"))}
        rec = recommended_llm(profile)
        assert rec, profile
        assert rec.get("commercial_ok") is True, rec["id"]
        assert rec.get("evaluation_only") is False, rec["id"]
        assert rec.get("license_id") in COMMERCIAL_IDS, rec["id"]
        assert is_commercially_usable(rec)
        assert rec["id"] != "qwen2.5-3b-instruct-q4_k_m"

    laptop = recommended_llm({"ram_gb": 7.8, "recommended_tier": "lightweight", "gpu_available": True})
    # Consultorio (Llama 3.2 3B) inventó una indicación de insulina en las pruebas; ver docs/EVALUACION_CLINICA.md.
    assert laptop["id"] == "qwen2.5-1.5b-instruct-q4_k_m"
    assert laptop["display_name"] == "Localmed Ligero"

    tiny = recommended_llm({"ram_gb": 4.0, "recommended_tier": "lightweight", "gpu_available": False})
    assert tiny["id"] == "qwen2.5-1.5b-instruct-q4_k_m"

    clinic = recommended_llm({"ram_gb": 16.0, "recommended_tier": "recommended", "gpu_available": False})
    assert clinic["id"] == "qwen2.5-7b-instruct-q4_k_m"

    station = recommended_llm({"ram_gb": 32.0, "recommended_tier": "high-precision", "gpu_available": True})
    assert station["id"] == "qwen2.5-14b-instruct-q4_k_m"


def test_embeddings_are_commercial_mit():
    embed = embedding_entries()[0]
    assert embed["license"] == "MIT"
    assert embed["commercial_ok"] is True
    assert is_commercially_usable(embed)


def test_models_api_exposes_friendly_names_and_llama_notice(client):
    payload = client.get("/api/v1/models").json()
    names = {item["display_name"] for item in payload["llm"]}
    assert "Localmed Ligero" in names
    assert "Localmed Consultorio" in names
    assert "Localmed Estándar" in names
    assert "Localmed Pro" in names
    eval_item = next(item for item in payload["llm"] if item["id"] == "qwen2.5-3b-instruct-q4_k_m")
    assert eval_item["evaluation_only"] is True
    assert eval_item["recommended"] is False
    recommended = next(item for item in payload["llm"] if item["recommended"])
    assert recommended["commercial_ok"] is True
    assert payload["built_with_llama"] == "Built with Llama"
    listed = list_models()
    assert listed["recommended_model_id"] != "qwen2.5-3b-instruct-q4_k_m"


def test_autodetect_skips_evaluation_only_gguf(tmp_path, monkeypatch):
    models = tmp_path / "models"
    models.mkdir()
    eval_path = models / "qwen2.5-3b-instruct-q4_k_m.gguf"
    commercial = models / "qwen2.5-1.5b-instruct-q4_k_m.gguf"
    header = b"GGUF" + b"\x00" * 20
    eval_path.write_bytes(header)
    commercial.write_bytes(header)
    monkeypatch.setenv("LOCALMED_MODELS", str(models))
    monkeypatch.delenv("LOCALMED_MODEL_PATH", raising=False)
    monkeypatch.setenv("LOCALMED_DATA", str(tmp_path / "data"))
    found = find_gguf_model()
    assert found is not None
    assert found.name == "qwen2.5-1.5b-instruct-q4_k_m.gguf"
