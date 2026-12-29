"""Evaluación del razonamiento por motivo de consulta."""
from __future__ import annotations

import json
from pathlib import Path

from localmed.clinical_nlp import extract_findings, normalize
from localmed.clinical_reasoner import load_catalog, reason, suggest_scales
from localmed.llm import MockLLM
from localmed.rules import evaluate_rules
from localmed.modules import load_module
from localmed.paths import modules_dir

EVAL_PATH = Path(__file__).resolve().parents[3] / "knowledge-base" / "clinical" / "eval_vignettes.json"


def _vignettes():
    return json.loads(EVAL_PATH.read_text(encoding="utf-8"))["cases"]


def _top_names(result):
    return [normalize(item["name"]) for item in result["differentials"][:5]]


def _contains(names, needle):
    token = normalize(needle)
    return any(token in name or name in token for name in names)


def test_catalog_covers_required_complaints():
    ids = {item["id"] for item in load_catalog()["complaints"]}
    required = {
        "cefalea", "dolor_toracico", "disnea", "dolor_abdominal", "fiebre_adulto", "fiebre_nino",
        "fiebre_neonato", "tos", "vomito_diarrea", "sincope", "mareo_vertigo", "alteracion_conciencia",
        "convulsiones", "dolor_lumbar", "disuria", "sangrado_vaginal", "sangrado_embarazo", "dolor_pelvico",
        "ictericia", "hemorragia_digestiva", "edema", "palpitaciones", "deficit_focal", "erupcion",
        "dolor_articular", "trauma", "intoxicacion", "hipertension", "hiperglucemia", "anemia",
        "odinofagia", "otalgia", "ojo_rojo", "dificultad_respiratoria_pediatrica", "deshidratacion",
        "ictericia_neonatal",
    }
    assert required <= ids
    assert len(ids) >= 36
    sources = {src["nombre"] for item in load_catalog()["complaints"] for src in item.get("sources") or []}
    assert len(sources) >= 30


def test_negation_niega_fiebre():
    findings = extract_findings("dolor de cabeza, niega fiebre, sin rigidez de nuca")
    assert findings.get("fiebre") == "negado"
    assert findings.get("rigidez_nuca") == "negado"
    assert findings.get("cefalea") == "presente"


def test_negation_cues_match_whole_words_only():
    findings = extract_findings("sindrome nefrotico, orina poco, hipertension, sangre en la orina")
    assert findings.get("oliguria") == "presente"
    assert findings.get("hipertension") == "presente"
    assert findings.get("hematuria") == "presente"
    denied = extract_findings("sindrome nefrotico, sin fiebre, niega disnea")
    assert denied.get("fiebre") == "negado"
    assert denied.get("disnea") == "negado"
    # "sincope" no debe tratarse como la negación "sin".
    syncope = extract_findings("sincope, dolor de pecho")
    assert syncope.get("sincope") == "presente"
    assert syncope.get("dolor_toracico") == "presente"


def test_headache_does_not_suggest_nyha_or_heart():
    case = {"age": 34, "sex": "F", "chief_complaint": "dolor de cabeza y vomito", "history_present_illness": "niega dolor de pecho"}
    scales = {item["id"] for item in suggest_scales(case, "medicina-interna")}
    assert "nyha" not in scales
    assert "heart" not in scales
    assert "wells_pe" not in scales
    result = reason(case, "medicina-interna")
    names = _top_names(result)
    assert _contains(names, "Migraña")
    assert _contains(names, "Hemorragia subaracnoidea") or _contains(names, "Meningitis")
    blob = " ".join(names)
    assert "nyha" not in blob
    assert "insuficiencia cardiaca" not in blob


def test_unfilled_scales_do_not_change_differentials():
    case = {"age": 60, "sex": "M", "chief_complaint": "dolor toracico opresivo", "history_present_illness": "diaforesis"}
    base = [item["name"] for item in reason(case, "medicina-interna")["differentials"][:5]]
    with_empty = dict(case)
    with_empty["scales"] = {"heart": {}, "timi": {"age": ""}}
    again = [item["name"] for item in reason(with_empty, "medicina-interna")["differentials"][:5]]
    assert base == again


def test_pneumonia_hypoxia_is_not_heart_failure():
    case = {
        "age": 67,
        "sex": "M",
        "chief_complaint": "tos y fiebre",
        "history_present_illness": "tos productiva, disnea, crepitantes en base derecha",
        "vitals": {"spo2": 88, "temp": 38.7, "rr": 28},
    }
    names = _top_names(reason(case, "medicina-interna"))
    assert _contains(names, "Neumonía")
    assert names[0].startswith("neumonia") or "neumonia" in names[0]


def test_thunderclap_red_flag():
    case = {
        "age": 49,
        "sex": "F",
        "chief_complaint": "dolor de cabeza",
        "history_present_illness": "peor dolor de su vida, inicio subito, vomito",
    }
    result = reason(case, "medicina-interna")
    labels = " ".join(flag["label"] for flag in result["red_flags"]).lower()
    assert "trueno" in labels or "subaracnoidea" in labels
    assert _contains(_top_names(result), "Hemorragia subaracnoidea")


def test_eval_set_has_150_and_metrics():
    cases = _vignettes()
    assert len(cases) >= 150
    top5_hits = 0
    top5_total = 0
    forbidden_hits = 0
    flag_hits = 0
    flag_total = 0
    failures = []
    for case in cases:
        result = reason(case["input"], case["module"])
        names = _top_names(result)
        missing = [item for item in case.get("must_include") or [] if not _contains(names, item)]
        banned = [item for item in case.get("must_not_include") or [] if _contains(names, item)]
        scale_ids = {item["id"] for item in result.get("suggested_scales") or []}
        banned_scales = [item for item in case.get("must_not_scales") or [] if item in scale_ids]
        top5_total += 1
        if not missing and not banned and not banned_scales:
            top5_hits += 1
        else:
            failures.append({"id": case["id"], "missing": missing, "banned": banned, "banned_scales": banned_scales, "got": names})
        if banned or banned_scales:
            forbidden_hits += 1
        expected_flags = case.get("must_flags") or []
        if expected_flags:
            flag_total += 1
            blob = normalize(" ".join(flag.get("label", "") + " " + flag.get("reason", "") for flag in result.get("red_flags") or []))
            if all(normalize(token) in blob for token in expected_flags):
                flag_hits += 1
            else:
                failures.append({"id": case["id"], "flags_missing": expected_flags, "got_flags": blob})
        plan_blob = " ".join(result.get("plan_now") or []) + " " + " ".join(result.get("suggested_workup") or [])
        assert "Respaldo RAG" not in plan_blob
        assert not plan_blob.strip().startswith("{")
    metrics = {
        "cases": len(cases),
        "top5_relevance": round(top5_hits / top5_total, 3),
        "forbidden_rate": round(forbidden_hits / len(cases), 3),
        "red_flag_recall": round(flag_hits / flag_total, 3) if flag_total else 1,
        "failures": len(failures),
    }
    print(metrics)
    assert metrics["top5_relevance"] >= 0.85, failures[:12]
    assert metrics["forbidden_rate"] <= 0.05, failures[:12]
    assert metrics["red_flag_recall"] >= 0.8, failures[:12]


def test_mock_draft_headache_is_relevant():
    module = load_module(modules_dir() / "medicina-interna")
    case = {"age": 28, "sex": "F", "chief_complaint": "dolor de cabeza y vomito", "history_present_illness": "fotofobia"}
    rules = evaluate_rules(module.rules, case)
    output = MockLLM().chat_json("medicina-interna", case, [], rules)
    from localmed.clinical_reasoner import apply_to_output, reason

    output = apply_to_output(output, reason(case, "medicina-interna"), "medicina-interna")
    names = [normalize(item["name"]) for item in output["differentials"][:5]]
    assert any("migr" in name for name in names)
    plan = " ".join(output.get("suggested_plan") or [])
    assert "NYHA" not in plan
    assert "Respaldo RAG" not in plan
    assert output.get("que_hacer_ahora")
    assert output.get("cuando_y_como_remitir")
