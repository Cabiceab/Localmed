from localmed.alerts import evaluate_alerts
from localmed.checklists import checklist_status, get_checklist, load_checklists
from localmed.export import render_text


def test_checklists_and_alerts():
    assert get_checklist("who_seguridad_quirurgica")
    status = checklist_status(get_checklist("who_seguridad_quirurgica"), {"si_identidad": True})
    assert status["missing_critical"]
    result = evaluate_alerts("cirugia-general", {"vitals": {"bp_sys": 82, "spo2": 88}}, {"rules": []}, [{"scale_id": "qsofa", "name": "qSOFA", "complete": True, "score": 2, "severity": "high", "interpretation": "alto", "action": "x"}], {"who_seguridad_quirurgica": {}})
    titles = " ".join(a["title"] for a in result["alerts"])
    assert "PA sistólica" in titles and "Lista incompleta" in titles


def test_export_text():
    text = render_text({"report_draft": {"impression": ["Neumonía probable"], "recommendations": "**Correlacionar** con la clínica."}, "scale_results": [{"name": "CURB-65", "score": 2, "interpretation": "intermedio"}], "citations": [{"title": "Fuente", "section": "A", "chunk_id": "c1"}]}, "BORRADOR")
    assert "['Neumonía" not in text
    assert "Impresión" in text and "Neumonía probable" in text
    assert "**" not in text
    assert "CURB-65" in text and "Fuente" in text


def test_api_flow(client):
    assert client.get("/api/v1/modules/medicina-interna/scales").status_code == 200
    created = client.post("/api/v1/cases", json={"module_id": "medicina-interna", "input": {"chief_complaint": "Neumonía"}})
    case_id = created.json()["id"]
    saved = client.put(f"/api/v1/cases/{case_id}/encounter", json={"module_id": "medicina-interna", "input": {"vitals": {"bp_sys": 85}}, "scales": {"curb65": {"confusion": True, "urea_mg_dl": 50, "respiratory_rate": 32, "systolic_bp": 85, "diastolic_bp": 50, "age": 70}}, "checklists": {"consulta_medicina_interna": {}}})
    assert saved.json()["scale_results"][0]["score"] == 5
    assert client.post(f"/api/v1/cases/{case_id}/export", json={"format": "md"}).status_code == 200
    assert client.get(f"/api/v1/cases/{case_id}/note").status_code == 200
