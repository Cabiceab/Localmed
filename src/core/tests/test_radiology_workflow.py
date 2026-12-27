import io

import numpy as np
from PIL import Image

from localmed.export import render_text


def _png_bytes(frames_hint: int = 1) -> bytes:
    buf = io.BytesIO()
    Image.fromarray(np.linspace(20, 220, 320 * 320, dtype=np.uint8).reshape(320, 320), mode="L").save(buf, format="PNG")
    return buf.getvalue()


def test_worklist_status_and_open(client):
    ingest = client.post("/api/v1/radiology/ingest", files=[("files", ("torax.png", _png_bytes(), "image/png"))])
    assert ingest.status_code == 200
    study_id = ingest.json()["study_id"]
    listing = client.get("/api/v1/radiology/studies").json()["studies"]
    row = next(item for item in listing if item["id"] == study_id)
    assert row["status_label"] == "borrador"
    opened = client.get(f"/api/v1/radiology/studies/{study_id}")
    assert opened.status_code == 200
    assert opened.json()["images"]
    analyze = client.post("/api/v1/radiology/analyze", json={
        "study_id": study_id, "study_type": "RX_TORAX",
        "clinical_context": {"age_years": 62, "sex": "M", "chief_complaint": "Tos y fiebre", "clinical_suspicion": "Neumonía"},
    })
    assert analyze.status_code == 200
    listing = client.get("/api/v1/radiology/studies?status=pendiente de firma").json()["studies"]
    assert any(item["id"] == study_id and item["status_label"] == "pendiente de firma" for item in listing)


def test_critical_communication_log_persists_and_exports(client):
    ingest = client.post("/api/v1/radiology/ingest", files=[("files", ("torax.png", _png_bytes(), "image/png"))])
    study_id = ingest.json()["study_id"]
    analyze = client.post("/api/v1/radiology/analyze", json={
        "study_id": study_id, "study_type": "RX_TORAX",
        "viewer_findings": [{"label": "neumotorax a tension", "description": "Sospecha de neumotórax a tensión", "origin": "medico"}],
        "clinical_context": {"age_years": 40, "sex": "M", "chief_complaint": "Disnea súbita", "clinical_suspicion": "neumotorax a tension"},
    })
    assert analyze.status_code == 200
    data = analyze.json()
    flags = data.get("red_flags") or []
    log = {
        "required": True,
        "notified_physician": "Dra. López",
        "channel": "telefono",
        "notified_at": "2026-12-27T21:00:00",
        "read_back_confirmed": True,
        "notes": "Read-back correcto",
    }
    saved = client.put(f"/api/v1/radiology/studies/{study_id}/critical-communication", json=log)
    assert saved.status_code == 200
    stored = client.get(f"/api/v1/radiology/studies/{study_id}").json()
    assert stored["critical_communication_log"]["notified_physician"] == "Dra. López"
    if any(str(flag.get("severity")) in {"critica", "critical"} or flag.get("requires_immediate_communication") for flag in flags):
        blocked = client.put(f"/api/v1/radiology/report/{study_id}/validate", json={"physician_name": "Dr. Ruiz", "urgent_flags_acknowledged": True, "edited": data})
        assert blocked.status_code == 400
        signed = client.put(
            f"/api/v1/radiology/report/{study_id}/validate",
            json={"physician_name": "Dr. Ruiz", "urgent_flags_acknowledged": True, "edited": {**data, "critical_communication_log": log}, "critical_communication_log": log},
        )
        assert signed.status_code == 200
    for fmt in ("txt", "md", "html", "json", "pdf", "docx"):
        exported = client.post(f"/api/v1/radiology/export/{study_id}", json={"format": fmt})
        assert exported.status_code == 200
        if fmt in {"txt", "md", "html", "json"}:
            body = exported.content.decode("utf-8", errors="ignore")
            assert "Dra. López" in body or "comunicacion" in body.lower() or "comunicación" in body.lower() or "critical_communication_log" in body
    text = render_text({"critical_communication_log": log, "report_draft": {"impression": ["Control"]}}, "BORRADOR")
    assert "Dra. López" in text
    assert "read-back" in text.lower() or "lectura" in text.lower()


def test_annotations_roundtrip(client):
    ingest = client.post("/api/v1/radiology/ingest", files=[("files", ("torax.png", _png_bytes(), "image/png"))])
    study_id = ingest.json()["study_id"]
    image_id = ingest.json()["images"][0]["image_id"]
    saved = client.post(f"/api/v1/radiology/studies/{study_id}/annotations", json={
        "image_id": image_id, "kind": "angle", "geometry": {"points": [{"x": 1, "y": 1}, {"x": 2, "y": 2}, {"x": 3, "y": 1}]},
        "measurement_value": 90, "measurement_unit": "deg", "label": "Ángulo 90°",
    })
    assert saved.status_code == 200
    listed = client.get(f"/api/v1/radiology/studies/{study_id}/annotations").json()["annotations"]
    assert listed and listed[0]["kind"] == "angle"
