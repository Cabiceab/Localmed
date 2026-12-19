import io
import json

import numpy as np
from PIL import Image


def _stream_result(client, module_id, payload):
    created = client.post("/api/v1/cases", json={"module_id": module_id, "input": payload})
    case_id = created.json()["id"]
    with client.stream(
        "POST",
        f"/api/v1/cases/{case_id}/analyze",
        json={"module_id": module_id, "input": payload},
    ) as response:
        body = "".join(response.iter_text())
    stored = client.get(f"/api/v1/cases/{case_id}").json()
    return stored["output"], body


def test_internal_medicine_draft_has_reasoning_and_plan(client):
    output, body = _stream_result(
        client,
        "medicina-interna",
        {
            "age": 62,
            "sex": "M",
            "chief_complaint": "Dolor torácico opresivo",
            "history_present_illness": "Irradiado a brazo izquierdo, diaforesis, 45 minutos",
            "vitals": {"bp_sys": 105, "bp_dia": 68, "hr": 98, "spo2": 96},
            "ecg": "Elevación del ST de 3 mm en V1-V4",
        },
    )
    assert "result" in body
    assert output["differentials"]
    assert any(item.get("supports") for item in output["differentials"])
    assert output["suggested_workup"]
    assert output.get("suggested_plan")
    assert output["citations"]
    assert output["red_flags"]


def test_cirugia_draft_has_phase_and_citations(client):
    output, _ = _stream_result(
        client,
        "cirugia-general",
        {
            "age": 26,
            "sex": "M",
            "chief_complaint": "Dolor abdominal en fosa iliaca derecha de 18 horas",
            "history_present_illness": "Dolor periumbilical que migró a fosa iliaca derecha, anorexia y náuseas",
            "physical_exam": "Sensibilidad en punto de McBurney con rebote localizado",
            "fase": "preoperatoria",
            "vitals": {"bp_sys": 122, "hr": 94, "temp": 37.9, "spo2": 98},
        },
    )
    assert output["fase"] == "preoperatoria"
    assert output["urgencia"]
    assert output["differentials"]
    assert output["citations"]
    assert output.get("preparacion_preoperatoria") is not None
    assert output["conducta_detalle"]


def test_radiology_pixels_and_honest_notice(client):
    buf = io.BytesIO()
    Image.fromarray(np.linspace(10, 240, 320 * 320, dtype=np.uint8).reshape(320, 320), mode="L").save(buf, format="PNG")
    ingest = client.post(
        "/api/v1/radiology/ingest",
        files=[("files", ("torax.png", buf.getvalue(), "image/png"))],
    )
    study_id = ingest.json()["study_id"]
    image_id = ingest.json()["images"][0]["image_id"]
    pixels = client.get(f"/api/v1/radiology/pixels/{study_id}/{image_id}")
    assert pixels.status_code == 200
    data = pixels.json()
    assert data["rows"] == 320
    assert data["columns"] == 320
    assert data["pixels_b64"]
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
    result = analyze.json()
    assert result["vision_notice"]
    assert result["model_metadata"]["image_was_read"] is False
    assert "no fue leída" in result["report_draft"]["findings"].lower() or "no se leyó" in result["report_draft"]["findings"].lower()
    assert result["citations"]
    edited = dict(result)
    edited["report_draft"] = {**result["report_draft"], "findings": "Hallazgo corregido por el médico de prueba."}
    saved = client.post("/api/v1/radiology/report/draft", json={"study_id": study_id, "report_draft": edited["report_draft"]})
    assert saved.status_code == 200
    signed = client.put(
        f"/api/v1/radiology/report/{study_id}/validate",
        json={"physician_name": "Dra. Prueba", "urgent_flags_acknowledged": True, "edited": edited},
    )
    assert signed.status_code == 200
    again = client.put(
        f"/api/v1/radiology/report/{study_id}/validate",
        json={"physician_name": "Dra. Prueba", "urgent_flags_acknowledged": True, "edited": edited},
    )
    assert again.status_code == 409
    amend = client.post(
        f"/api/v1/radiology/report/{study_id}/amend",
        json={"amendment_reason": "Corrección de prueba", "report_draft": edited["report_draft"]},
    )
    assert amend.status_code == 200
    versions = client.get(f"/api/v1/radiology/studies/{study_id}").json().get("report_versions") or []
    assert any(item["version_number"] == 0 for item in versions)
    raw = client.get(f"/api/v1/radiology/images/{image_id}/pixels?frame=0")
    assert raw.status_code == 200
    assert raw.headers["content-type"].startswith("application/octet-stream")
    export = client.post(f"/api/v1/radiology/export/{study_id}", json={"format": "txt"})
    assert export.status_code == 200
    audit = client.get("/api/v1/audit/export").json()["entries"]
    assert any(entry["action"] == "radiology.analyze" for entry in audit)
    assert any(entry["action"] == "radiology.validate" for entry in audit)
