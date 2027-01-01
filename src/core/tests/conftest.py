from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
CORE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CORE))

os.environ["LOCALMED_ROOT"] = str(ROOT)
os.environ["LOCALMED_MOCK_LLM"] = "1"
os.environ["LOCALMED_EMBEDDER"] = "hashed"
os.environ.setdefault("LOCALMED_DATA", str(ROOT / "data" / f"test-run-{os.environ.get('PYTEST_XDIST_WORKER', 'main')}"))


@pytest.fixture(scope="session")
def repo_root() -> Path:
    return ROOT


@pytest.fixture()
def client(request, tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALMED_DATA", str(tmp_path / "data"))
    monkeypatch.setenv("LOCALMED_MOCK_LLM", "1")
    monkeypatch.setenv("LOCALMED_ROOT", str(ROOT))
    from localmed import api as api_mod

    api_mod.STATE = None
    if "library" not in request.fixturenames:
        # Indexar los miles de fragmentos en cada prueba la haría lentísima; ver test_ask.library.
        monkeypatch.setattr(api_mod.SettingsState, "_build_library", lambda self: None)
    from localmed.crypto import reset_runtime_key

    reset_runtime_key()
    from fastapi.testclient import TestClient

    with TestClient(api_mod.create_app()) as test_client:
        token = test_client.get("/api/v1/session").json()["token"]
        test_client.headers.update({"X-Localmed-Token": token})
        license_path = ROOT / "tools" / "license-issuer" / "samples" / "trial.lic"
        if license_path.is_file():
            test_client.post("/api/v1/license/activate", content=license_path.read_bytes())
        yield test_client
    api_mod.STATE = None
