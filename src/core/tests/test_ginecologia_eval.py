import json

import sqlite3

from localmed.checklists import get_checklist, load_checklists
from localmed.modules import load_module
from localmed.paths import indexes_dir, modules_dir
from localmed.rag import build_index, search
from localmed.rules import evaluate_rules
from localmed.scales import compute_scale, load_scale_defs


def _cases():
    path = modules_dir() / "ginecologia_obstetricia" / "eval" / "eval_cases.json"
    return json.loads(path.read_text(encoding="utf-8"))["cases"]


def test_obgyn_eval_cases_rules_and_guards():
    module = load_module(modules_dir() / "ginecologia_obstetricia")
    cases = _cases()
    assert len(cases) == 19
    failures = []
    for case in cases:
        result = evaluate_rules(module.rules, dict(case["input"]))
        got_flags = {flag.get("id") for flag in result["red_flags"]}
        expected_flags = set(case.get("expected_red_flags") or [])
        got_guards = set(result.get("missing_data_alerts") or [])
        expected_guards = set(case.get("expected_missing_data_alerts") or [])
        missing_flags = expected_flags - got_flags
        extra_flags = got_flags - expected_flags
        missing_guards = expected_guards - got_guards
        if missing_flags or extra_flags or missing_guards:
            failures.append(
                {
                    "case_id": case["case_id"],
                    "missing_flags": sorted(missing_flags),
                    "extra_flags": sorted(extra_flags),
                    "got_flags": sorted(got_flags),
                    "missing_guards": sorted(missing_guards),
                    "got_guards": sorted(got_guards),
                }
            )
    assert not failures, failures


def test_obgyn_five_deterministic_scales():
    ids = {item["id"] for item in load_scale_defs("ginecologia_obstetricia")}
    assert ids >= {
        "obgyn_bishop",
        "obgyn_preeclampsia_severidad",
        "obgyn_meows",
        "obgyn_shock_index",
        "obgyn_rmi1",
    }
    failures = []
    checked = set()
    for case in _cases():
        for item in case.get("expected_scale_checks") or []:
            checked.add(item["scale_id"])
            out = compute_scale(item["scale_id"], item["inputs"])
            if (
                not out["complete"]
                or out["score"] != item["expected_score"]
                or out["severity"] != item["expected_severity"]
            ):
                failures.append(
                    {
                        "case_id": case["case_id"],
                        "scale_id": item["scale_id"],
                        "got": {"score": out["score"], "severity": out["severity"], "missing": out["missing"]},
                        "expected": {"score": item["expected_score"], "severity": item["expected_severity"]},
                    }
                )
    assert checked >= {
        "obgyn_bishop",
        "obgyn_preeclampsia_severidad",
        "obgyn_meows",
        "obgyn_shock_index",
        "obgyn_rmi1",
    }
    assert not failures, failures
    shock = compute_scale("obgyn_shock_index", {"hr": 126, "bp_sys": 84})
    assert shock["score"] == 1.5
    rmi = compute_scale(
        "obgyn_rmi1",
        {"ultrasound_features_count": "2", "menopausal_status": "postmenopausal", "ca125_u_ml": 180},
    )
    assert rmi["score"] == 1620


def test_obgyn_three_checklists():
    lists = load_checklists("ginecologia_obstetricia")
    ids = {item["id"] for item in lists}
    assert ids >= {
        "obgyn_control_prenatal_3280",
        "obgyn_codigo_rojo_hpp",
        "obgyn_evaluacion_ginecologica_tamizaje",
    }
    for checklist_id in ids:
        defn = get_checklist(checklist_id)
        assert defn and defn.get("sections")


def test_obgyn_red_flag_alerts_api(client):
    payload = {
        "age": 29,
        "sex": "F",
        "chief_complaint": "Cefalea intensa y visión con fosfenos",
        "pregnancy_status": "embarazada",
        "pregnancy_test_result": "positiva",
        "gestational_age_weeks": 34,
        "obstetric_formula": "G2P1C0A0V1",
        "history_present_illness": "Gestante de 34 semanas con cefalea intensa, fosfenos y epigastralgia de 6 horas.",
        "allergies": "Ninguna",
        "medications": "Hierro y calcio",
        "vitals": {"bp_sys": 168, "bp_dia": 112, "hr": 96, "rr": 18, "spo2": 98, "temp": 36.7},
    }
    result = client.post(
        "/api/v1/alerts/evaluate",
        json={"module_id": "ginecologia_obstetricia", "input": payload},
    )
    assert result.status_code == 200
    titles = " ".join(alert.get("title") or "" for alert in result.json()["alerts"]).lower()
    ids = {alert.get("id") for alert in result.json()["alerts"]}
    assert "rf-obgyn-preeclampsia-severa-pa" in ids or "preeclampsia" in titles


def test_obgyn_rag_excludes_templates_and_retrieves_preeclampsia():
    info = build_index("ginecologia_obstetricia")
    assert info["chunk_count"] > 0
    hits = search("ginecologia_obstetricia", "preeclampsia con criterios de severidad sulfato de magnesio", limit=6)
    assert hits
    blob = " ".join((hit.get("title") or "") + " " + (hit.get("text") or "") for hit in hits).lower()
    assert "preeclampsia" in blob or "hipertens" in blob
    for hit in hits:
        assert "{{" not in (hit.get("text") or "")
    db = indexes_dir() / "ginecologia_obstetricia" / "ginecologia_obstetricia.sqlite"
    conn = sqlite3.connect(str(db))
    paths = [row[0] for row in conn.execute("SELECT DISTINCT source_path FROM chunks")]
    texts = [row[0] for row in conn.execute("SELECT text FROM chunks")]
    conn.close()
    joined_paths = " ".join(paths).replace("\\", "/")
    assert "/templates/" not in joined_paths
    assert "/prompts/" not in joined_paths
    assert not any(path.replace("\\", "/").endswith("/README.md") or path.replace("\\", "/").endswith("README.md") for path in paths)
    assert all("{{" not in (text or "") for text in texts)
    clinical_docs = {
        path.replace("\\", "/").split("/")[-1]
        for path in paths
        if path.replace("\\", "/").endswith(".md")
    }
    assert len(clinical_docs) >= 11
    assert "trastornos-hipertensivos-y-diabetes-gestacional.md" in clinical_docs


def test_obgyn_analyze_and_markdown_export(client):
    payload = {
        "age": 31,
        "sex": "F",
        "chief_complaint": "Hemorragia posparto abundante",
        "pregnancy_status": "posparto",
        "postpartum_days": 0,
        "obstetric_formula": "G3P3C0A0V3",
        "estimated_blood_loss_ml": 1200,
        "history_present_illness": "Puérpera con sangrado masivo y atonía uterina a los 40 minutos del alumbramiento.",
        "allergies": "Ninguna",
        "medications": "Oxitocina profiláctica previa",
        "vitals": {"bp_sys": 84, "bp_dia": 52, "hr": 126, "rr": 26, "spo2": 95, "temp": 36.4},
    }
    created = client.post("/api/v1/cases", json={"module_id": "ginecologia_obstetricia", "input": payload})
    assert created.status_code == 200
    case_id = created.json()["id"]
    with client.stream(
        "POST",
        f"/api/v1/cases/{case_id}/analyze",
        json={"module_id": "ginecologia_obstetricia", "input": payload},
    ) as response:
        assert response.status_code == 200
        body = "".join(response.iter_text())
    assert "result" in body
    stored = client.get(f"/api/v1/cases/{case_id}").json()
    output = stored["output"]
    assert output["module"] == "ginecologia_obstetricia"
    assert output["ai_draft_banner"]
    assert output["citations"]
    assert output["red_flags"]
    dumped = json.dumps(output, ensure_ascii=False)
    assert "{{" not in dumped
    export = client.post(f"/api/v1/cases/{case_id}/export", json={"format": "md"})
    assert export.status_code == 200
    markdown = export.content.decode("utf-8")
    assert "Citas" in markdown or "citas" in markdown.lower() or output["citations"][0]["chunk_id"] in markdown
    assert "{{" not in markdown
