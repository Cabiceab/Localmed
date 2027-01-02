from __future__ import annotations

import sqlite3
import struct
from pathlib import Path

from localmed.crypto import decrypt_json, encrypt_json, encrypt_text, decrypt_text
from localmed.paths import data_dir


def test_encryption_roundtrip_and_ciphertext_on_disk(client, tmp_path):
    created = client.post(
        "/api/v1/cases",
        json={
            "module_id": "medicina-interna",
            "input": {
                "age": 54,
                "sex": "F",
                "chief_complaint": "Dolor torácico opresivo",
                "history_present_illness": "Nota clínica confidencial de prueba",
                "vitals": {"bp_sys": 150, "hr": 98},
            },
        },
    )
    assert created.status_code == 200
    case_id = created.json()["id"]
    stored = client.get(f"/api/v1/cases/{case_id}").json()
    assert stored["input"]["chief_complaint"] == "Dolor torácico opresivo"
    db = data_dir() / "localmed.db"
    conn = sqlite3.connect(str(db))
    row = conn.execute("SELECT title, input_json FROM cases WHERE id = ?", (case_id,)).fetchone()
    conn.close()
    assert row[0].startswith("enc:v1:")
    assert row[1].startswith("enc:v1:")
    assert "confidencial" not in row[1]
    status = client.get("/api/v1/security").json()
    assert status["enabled"] is True
    plain = encrypt_text("historia clínica")
    assert decrypt_text(plain) == "historia clínica"
    sealed = encrypt_json({"nota": "secreto"})
    assert decrypt_json(sealed)["nota"] == "secreto"


def test_models_endpoints_and_health_modes(client, tmp_path):
    health = client.get("/api/v1/health").json()
    assert health["retrieval_mode"] in {"hybrid-semantic-onnx", "lexical-fallback"}
    assert health["llm_badge"]
    if health["mock_llm"]:
        assert "demostración" in health["llm_badge"].lower()
    catalog = client.get("/api/v1/models").json()
    assert catalog["hardware"]["cpu_count"] >= 1
    assert catalog["llm"]
    assert catalog["embeddings"]
    assert catalog["retrieval_mode"] in {"hybrid-semantic-onnx", "lexical-fallback"}
    probe = client.post("/api/v1/models/probe")
    assert probe.status_code == 200
    assert probe.json()["ok"] is True

    gguf = tmp_path / "usb-airgap.gguf"
    gguf.write_bytes(b"GGUF" + struct.pack("<I", 3) + struct.pack("<Q", 1) + struct.pack("<Q", 0) + b"\x00" * 64)
    with gguf.open("rb") as handle:
        imported = client.post("/api/v1/models/import", files={"file": ("usb-airgap.gguf", handle, "application/octet-stream")})
    assert imported.status_code == 200, imported.text
    listed = client.get("/api/v1/models").json()
    ids = {item["id"] for item in listed["llm"]}
    assert "local:usb-airgap.gguf" in ids
    deleted = client.delete("/api/v1/models/local:usb-airgap.gguf")
    assert deleted.status_code == 200


def test_reject_non_gguf_import(client, tmp_path):
    fake = tmp_path / "nota.txt"
    fake.write_text("no es un modelo", encoding="utf-8")
    with fake.open("rb") as handle:
        response = client.post("/api/v1/models/import", files={"file": ("nota.txt", handle, "text/plain")})
    assert response.status_code == 400


def test_passphrase_keeps_previous_cases_readable(client):
    from localmed.crypto import reset_runtime_key, set_passphrase, unlock_with_passphrase

    payload = {"module_id": "medicina-interna", "input": {"age": 54, "sex": "F", "chief_complaint": "Cefalea previa a la frase"}}
    case_id = client.post("/api/v1/cases", json=payload).json()["id"]

    def complaint():
        response = client.get(f"/api/v1/cases/{case_id}")
        assert response.status_code == 200, response.text
        return response.json()["input"]["chief_complaint"]

    # Poner la frase y después cambiarla: el caso anterior debe seguir abriendo, también tras reiniciar.
    for phrase in ("frase segura uno", "frase segura dos"):
        set_passphrase(phrase)
        assert complaint() == "Cefalea previa a la frase"
        reset_runtime_key()
        unlock_with_passphrase(phrase)
        assert complaint() == "Cefalea previa a la frase"
