import io

import numpy as np
from PIL import Image


def test_health_and_modules(client):
    health = client.get("/api/v1/health")
    assert health.status_code == 200
    assert health.json()["offline"] is True
    modules = client.get("/api/v1/modules").json()["modules"]
    ids = {item["id"] for item in modules}
    assert ids >= {"medicina-interna", "cirugia-general", "radiologia", "pediatria", "ginecologia_obstetricia"}
    assert all(item["enabled"] for item in modules)
    sources = client.get("/api/v1/sources").json()["sources"]
    assert any(item.get("module") == "ginecologia_obstetricia" for item in sources)


def test_analyze_internal_medicine_streams_citations(client):
    created = client.post(
        "/api/v1/cases",
        json={
            "module_id": "medicina-interna",
            "input": {
                "age": 62,
                "sex": "M",
                "chief_complaint": "Dolor torácico opresivo",
                "history_present_illness": "Irradiado a brazo, diaforesis",
                "vitals": {"bp_sys": 148, "hr": 100, "spo2": 96},
            },
        },
    )
    case_id = created.json()["id"]
    with client.stream(
        "POST",
        f"/api/v1/cases/{case_id}/analyze",
        json={
            "module_id": "medicina-interna",
            "input": {
                "age": 62,
                "sex": "M",
                "chief_complaint": "Dolor torácico opresivo",
                "history_present_illness": "Irradiado a brazo, diaforesis",
                "vitals": {"bp_sys": 148, "hr": 100, "spo2": 96},
            },
        },
    ) as response:
        assert response.status_code == 200
        body = "".join(response.iter_text())
    assert "result" in body
    stored = client.get(f"/api/v1/cases/{case_id}").json()
    assert stored["output"]["citations"]
    assert stored["output"]["ai_draft_banner"]
    export = client.post(f"/api/v1/cases/{case_id}/export", json={"format": "txt"})
    assert export.status_code == 200


def test_radiology_ingest_and_analyze(client):
    buf = io.BytesIO()
    Image.fromarray(np.full((300, 300), 90, dtype=np.uint8), mode="L").save(buf, format="PNG")
    buf.seek(0)
    ingest = client.post(
        "/api/v1/radiology/ingest",
        files=[("files", ("torax.png", buf.getvalue(), "image/png"))],
    )
    assert ingest.status_code == 200
    study_id = ingest.json()["study_id"]
    analyze = client.post(
        "/api/v1/radiology/analyze",
        json={
            "study_id": study_id,
            "study_type": "RX_TORAX",
            "clinical_context": {
                "age_years": 62,
                "sex": "M",
                "chief_complaint": "Tos y fiebre",
                "clinical_suspicion": "Neumonía",
            },
        },
    )
    assert analyze.status_code == 200
    data = analyze.json()
    assert "PENDIENTE DE REVISIÓN" in data["ai_draft_banner"]
    assert data["report_draft"]["impression"]
    assert data["module"] == "radiologia"
    assert data["citations"]
    signed = client.put(
        f"/api/v1/radiology/report/{study_id}/validate",
        json={"physician_name": "Dra. Prueba", "urgent_flags_acknowledged": True, "edited": data},
    )
    assert signed.status_code == 200
    assert signed.json()["status"] == "validated_by_physician"
