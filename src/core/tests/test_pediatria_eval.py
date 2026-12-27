import yaml

from localmed.alerts import evaluate_alerts
from localmed.checklists import checklist_status, get_checklist, load_checklists
from localmed.export import render_text
from localmed.llm import MockLLM
from localmed.modules import load_module
from localmed.paths import modules_dir
from localmed.rag import build_index, search
from localmed.rules import evaluate_rules
from localmed.scales import compute_scale, load_scale_defs


def _cases():
    module = load_module(modules_dir() / "pediatria")
    doc = yaml.safe_load((modules_dir() / "pediatria" / "eval" / "casos-prueba-mvp.yaml").read_text(encoding="utf-8"))
    return module, doc


def test_pediatria_eval_cases_rules_and_guards():
    module, doc = _cases()
    assert len(doc["cases"]) == 15
    failures = []
    for case in doc["cases"]:
        narrative = {
            "chief_complaint": case["title"],
            "history_present_illness": case["patient_fictitious"],
            "patient_fictitious": case["patient_fictitious"],
        }
        for mode, payload in (("estructurado", dict(case["input"])), ("narrativo", narrative)):
            result = evaluate_rules(module.rules, payload)
            got = {flag.get("id") for flag in result["red_flags"]}
            miss = set(case.get("expected_red_flags") or []) - got
            missing_guards = set(case.get("expected_missing_data_alerts") or []) - set(result.get("missing_data_alerts") or [])
            if miss or missing_guards:
                failures.append(
                    {
                        "case": case["case_id"],
                        "modo": mode,
                        "faltan_flags": sorted(miss),
                        "faltan_guardas": sorted(missing_guards),
                        "obtenidas": sorted(got),
                    }
                )
    assert not failures, failures


def test_pediatria_scales_compute():
    ids = {item["id"] for item in load_scale_defs("pediatria")}
    assert ids >= {"ped_westley_croup", "ped_wood_downes_ferres", "ped_cds_deshidratacion", "ped_apgar"}
    westley = compute_scale(
        "ped_westley_croup",
        {"consciousness": "0", "cyanosis": "0", "stridor": "2", "air_entry": "1", "retractions": "2"},
    )
    assert westley["complete"] is True
    assert westley["score"] == 5
    wood = compute_scale(
        "ped_wood_downes_ferres",
        {
            "wheezing": "2",
            "retractions": "1",
            "respiratory_rate": "1",
            "heart_rate": "1",
            "air_entry": "1",
            "cyanosis": "0",
        },
    )
    assert wood["complete"] is True
    assert wood["score"] == 6
    cds = compute_scale(
        "ped_cds_deshidratacion",
        {"general_appearance": "2", "eyes": "2", "mucous_membranes": "2", "tears": "2"},
    )
    assert cds["complete"] is True
    assert cds["score"] == 8
    apgar = compute_scale(
        "ped_apgar",
        {"heart_rate": "2", "respiration": "2", "muscle_tone": "2", "reflex": "2", "color": "2"},
    )
    assert apgar["complete"] is True
    assert apgar["score"] == 10


def test_pediatria_checklists_alerts_and_no_adult_vitals():
    lists = {item["id"] for item in load_checklists("pediatria")}
    assert lists >= {"ped_triangulo_evaluacion_pediatrica", "ped_control_crecimiento_pai"}
    tep = get_checklist("ped_triangulo_evaluacion_pediatrica")
    status = checklist_status(tep, {"tep_apariencia": True})
    assert status["missing_critical"]
    module = load_module(modules_dir() / "pediatria")
    infant = {
        "age": 0,
        "age_months": 10,
        "age_days": 305,
        "weight_kg": 8,
        "sex": "F",
        "chief_complaint": "Decaimiento",
        "history_present_illness": "Extremidades frías, llenado capilar 5 s, pulsos débiles.",
        "capillary_refill_sec": 5,
        "vitals": {"bp_sys": 80, "hr": 150, "rr": 40, "spo2": 96, "temp": 37.2, "capillary_refill_sec": 5},
    }
    alerts = evaluate_alerts("pediatria", infant, module.rules, [], {})
    titles = " ".join(alert["title"] for alert in alerts["alerts"])
    assert "PA sistólica < 90" not in titles
    assert "FR > 30" not in titles
    assert any(alert.get("id") == "rf-ped-choque-perfusion" or "Choque" in (alert.get("title") or "") for alert in alerts["alerts"])
    adult = evaluate_alerts("medicina-interna", {"vitals": {"bp_sys": 80, "rr": 40}}, {"rules": []}, [], {})
    adult_titles = " ".join(alert["title"] for alert in adult["alerts"])
    assert "PA sistólica < 90" in adult_titles
    assert "FR > 30" in adult_titles


def test_pediatria_mock_draft_export_rag_and_api(client):
    module, doc = _cases()
    case = doc["cases"][0]
    hits = []
    rules = evaluate_rules(module.rules, case["input"])
    draft = MockLLM().chat_json("pediatria", case["input"], hits, rules)
    assert draft["module"] == "pediatria"
    assert "años" not in draft["case_summary"] or "días" in draft["case_summary"]
    assert draft["weight_based_dosing_notes"]
    built = build_index("pediatria")
    assert built["chunk_count"] > 0
    rag_hits = search("pediatria", "fiebre recién nacido sepsis neonatal", limit=5)
    assert rag_hits
    blob = " ".join(hit["title"] + " " + hit["text"] for hit in rag_hits).lower()
    assert "neonat" in blob or "fiebre" in blob or "sepsis" in blob

    modules = client.get("/api/v1/modules").json()["modules"]
    ped = next(item for item in modules if item["id"] == "pediatria")
    assert ped["enabled"] is True
    sources = client.get("/api/v1/sources").json()["sources"]
    source_modules = {item["module"] for item in sources}
    assert "pediatria" in source_modules
    assert "medicina-interna" in source_modules
    scales = client.get("/api/v1/modules/pediatria/scales").json()["scales"]
    assert {item["id"] for item in scales} >= {"ped_westley_croup", "ped_apgar"}
    lists = client.get("/api/v1/modules/pediatria/checklists").json()["checklists"]
    assert {item["id"] for item in lists} >= {"ped_triangulo_evaluacion_pediatrica"}

    created = client.post("/api/v1/cases", json={"module_id": "pediatria", "input": case["input"]})
    assert created.status_code == 200
    case_id = created.json()["id"]
    with client.stream(
        "POST",
        f"/api/v1/cases/{case_id}/analyze",
        json={"module_id": "pediatria", "input": {**case["input"], "vitals": {**case["input"]["vitals"], "bp_sys": ""}}},
    ) as response:
        assert response.status_code == 200
        body = "".join(response.iter_text())
    assert "result" in body
    stored = client.get(f"/api/v1/cases/{case_id}").json()
    assert stored["output"]["module"] == "pediatria"
    assert stored["output"]["citations"]
    encounter = client.put(
        f"/api/v1/cases/{case_id}/encounter",
        json={
            "module_id": "pediatria",
            "input": case["input"],
            "scales": {"ped_apgar": {"heart_rate": "2", "respiration": "2", "muscle_tone": "2", "reflex": "2", "color": "2"}},
            "checklists": {"ped_triangulo_evaluacion_pediatrica": {}},
        },
    )
    assert encounter.status_code == 200
    assert encounter.json()["scale_results"][0]["score"] == 10
    export = client.post(f"/api/v1/cases/{case_id}/export", json={"format": "md"})
    assert export.status_code == 200
    note = client.get(f"/api/v1/cases/{case_id}/note").json()["text"]
    assert "BORRADOR" in note or "Resumen" in note
    text = render_text(stored["output"], "BORRADOR")
    assert "pediatria" in text.lower() or "días" in text or "Pediatrico" in text or "Pediátrico" in text or "Resumen" in text
