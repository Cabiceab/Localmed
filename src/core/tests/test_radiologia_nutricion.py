"""Evaluación de radiología: escalas nuevas y viñetas por motivo de consulta."""
from __future__ import annotations

import json
from pathlib import Path

from localmed.clinical_nlp import normalize
from localmed.clinical_reasoner import load_catalog, reason
from localmed.scales import compute_scale, load_scale_defs

EVAL = Path(__file__).resolve().parents[3] / "knowledge-base" / "clinical" / "eval_vignettes_radiologia.json"


def test_radiology_scales_are_registered():
    ids = {item["id"] for item in load_scale_defs("radiologia")}
    assert {
        "canadian_ct_head", "pecarn_head", "nexus_cspine", "canadian_cspine", "ottawa_ankle",
        "aspects", "fleischner_2017", "li_rads", "orads_us", "contrast_egfr",
    } <= ids


def test_canadian_ct_head_high_risk_and_exclusions():
    high = compute_scale("canadian_ct_head", {"age": 70, "gcs": 15, "vomiting_two_or_more": True})
    assert high["score"] == "tc_indicada_alto_riesgo"
    child = compute_scale("canadian_ct_head", {"age": 12, "gcs": 15})
    assert child["score"] == "no_aplicable"
    anticoag = compute_scale("canadian_ct_head", {"age": 40, "gcs": 15, "anticoagulant_or_bleeding": True})
    assert anticoag["score"] == "no_aplicable"
    clear = compute_scale("canadian_ct_head", {"age": 30, "gcs": 15})
    assert clear["score"] == "tc_no_indicada_por_regla"


def test_pecarn_nexus_canadian_cspine_and_ottawa():
    low = compute_scale("pecarn_head", {"age_years": 4, "gcs": 15})
    assert low["score"] == "riesgo_muy_bajo"
    high = compute_scale("pecarn_head", {"age_years": 1, "gcs": 15, "palpable_skull_fracture": True})
    assert high["score"] == "riesgo_alto_tc"
    nexus = compute_scale("nexus_cspine", {
        "midline_tenderness": False, "focal_deficit": False, "altered_alertness": False,
        "intoxication": False, "distracting_injury": False,
    })
    assert nexus["score"] == "bajo_riesgo_sin_imagen"
    cspine = compute_scale("canadian_cspine", {
        "age": 30, "gcs": 15, "simple_rear_end_mvc": True, "rotates_45_both_sides": True,
    })
    assert cspine["score"] == "sin_imagen"
    ottawa = compute_scale("ottawa_ankle", {
        "malleolar_zone_pain": True, "lateral_malleolus_tenderness": True,
    })
    assert ottawa["score"] == "rx_tobillo"
    ottawa_neg = compute_scale("ottawa_ankle", {"malleolar_zone_pain": True})
    assert ottawa_neg["score"] == "sin_radiografia"


def test_aspects_fleischner_lirads_orads_and_egfr():
    aspects = compute_scale("aspects", {k: False for k in (
        "caudate", "lentiform", "internal_capsule", "insula", "m1", "m2", "m3", "m4", "m5", "m6"
    )} | {"insula": True, "m2": True})
    assert aspects["score"] == 8
    fleischner = compute_scale("fleischner_2017", {
        "nodule_type": "solid", "mean_diameter_mm": 7, "risk": "low",
    })
    assert fleischner["score"] == "seguimiento"
    lirads = compute_scale("li_rads", {"size_mm": 22, "aphe": "nonrim", "washout": True})
    assert lirads["score"] == "LR-5"
    orads = compute_scale("orads_us", {"simple_cyst": True, "size_cm": 4})
    assert orads["score"] == "2"
    egfr = compute_scale("contrast_egfr", {"egfr": 24})
    assert egfr["score"] == "alto_riesgo"


def test_radiology_catalog_and_vignettes():
    ids = {item["id"] for item in load_catalog()["complaints"] if "radiologia" in (item.get("modules") or [])}
    assert len(ids) >= 19
    cases = json.loads(EVAL.read_text(encoding="utf-8"))["cases"]
    assert len(cases) >= 60
    top5_hits = 0
    forbidden = 0
    flag_hits = 0
    flag_total = 0
    failures = []
    for case in cases:
        result = reason(case["input"], "radiologia")
        names = [normalize(item["name"]) for item in result["differentials"][:5]]
        missing = [item for item in case.get("must_include") or [] if not any(normalize(item) in name or name in normalize(item) for name in names)]
        banned = [item for item in case.get("must_not_include") or [] if any(normalize(item) in name or name in normalize(item) for name in names)]
        if not missing and not banned:
            top5_hits += 1
        else:
            failures.append({"id": case["id"], "missing": missing, "banned": banned, "got": names})
        if banned:
            forbidden += 1
        expected = case.get("must_flags") or []
        if expected:
            flag_total += 1
            blob = normalize(" ".join((flag.get("label") or "") + " " + (flag.get("reason") or "") for flag in result.get("red_flags") or []))
            if all(normalize(token) in blob for token in expected):
                flag_hits += 1
            else:
                failures.append({"id": case["id"], "flags": expected, "got": blob})
    metrics = {
        "top5_relevance": top5_hits / len(cases),
        "forbidden_rate": forbidden / len(cases),
        "red_flag_recall": flag_hits / flag_total,
    }
    assert metrics["top5_relevance"] >= 0.85, failures[:8]
    assert metrics["forbidden_rate"] <= 0.05, failures[:8]
    assert metrics["red_flag_recall"] >= 0.8, failures[:8]
