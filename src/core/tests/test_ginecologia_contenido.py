"""Escalas nuevas y viñetas de Ginecología y Obstetricia."""
from __future__ import annotations

import json
from pathlib import Path

from localmed.clinical_nlp import normalize
from localmed.clinical_reasoner import load_catalog, reason
from localmed.scales import compute_scale, load_scale_defs

EVAL = Path(__file__).resolve().parents[3] / "knowledge-base" / "clinical" / "eval_vignettes_ginecologia.json"


def test_new_obgyn_scales_have_unit_checks():
    ids = {item["id"] for item in load_scale_defs("ginecologia_obstetricia")}
    assert {
        "obgyn_puqe", "obgyn_amsel", "obgyn_apgar", "obgyn_hellp", "obgyn_iadpsg",
        "obgyn_ferriman", "obgyn_rotterdam", "obgyn_vte_rcog", "obgyn_naegele", "obgyn_iota",
    } <= ids

    puqe = compute_scale("obgyn_puqe", {"nausea_hours": "4", "vomits": "3", "retching": "2"})
    assert puqe["score"] == 9
    assert puqe["severity"] == "moderate"
    assert compute_scale("obgyn_puqe", {"nausea_hours": "5", "vomits": "5", "retching": "5"})["score"] == 15

    assert compute_scale("obgyn_amsel", {"discharge": True, "ph": True, "whiff": True, "clue": False})["score"] == 3
    assert compute_scale("obgyn_amsel", {"discharge": True, "ph": False, "whiff": False, "clue": False})["severity"] == "low"

    assert compute_scale("obgyn_apgar", {"appearance": "2", "pulse": "2", "grimace": "2", "activity": "2", "respiration": "2"})["score"] == 10
    assert compute_scale("obgyn_apgar", {"appearance": "0", "pulse": "1", "grimace": "0", "activity": "0", "respiration": "1"})["severity"] == "critical"

    assert compute_scale("obgyn_hellp", {"hemolysis": True, "elevated_liver": True, "low_platelets": True})["severity"] == "critical"
    assert compute_scale("obgyn_hellp", {"hemolysis": False, "elevated_liver": True, "low_platelets": True})["score"] == 2

    gdm = compute_scale("obgyn_iadpsg", {"fasting": 91, "hour1": 179, "hour2": 152})
    assert gdm["score"] == 0
    assert compute_scale("obgyn_iadpsg", {"fasting": 92, "hour1": 100, "hour2": 100})["score"] == 1
    assert compute_scale("obgyn_iadpsg", {"fasting": 80, "hour1": 180, "hour2": 153})["score"] == 2

    fg = {key: "0" for key in ("lip", "chin", "chest", "upper_abd", "lower_abd", "arms", "thighs", "upper_back", "lower_back")}
    fg["lip"] = "2"
    fg["chin"] = "2"
    assert compute_scale("obgyn_ferriman", fg)["score"] == 4

    assert compute_scale("obgyn_rotterdam", {"oligo": True, "hyperandrogen": True, "pcom": False})["score"] == 2

    vte = {key: False for key in (
        "prev_vte", "prev_vte_surgery", "high_thrombophilia", "comorbidity", "family_vte",
        "low_thrombophilia", "age_35", "bmi_30", "bmi_40", "bmi_50", "parity_3", "smoker",
        "varicose", "preeclampsia", "multiple",
    )}
    vte["prev_vte"] = True
    assert compute_scale("obgyn_vte_rcog", vte)["score"] == 4
    vte["prev_vte"] = False
    vte["age_35"] = True
    vte["bmi_40"] = True
    assert compute_scale("obgyn_vte_rcog", vte)["score"] == 3

    naegele = compute_scale("obgyn_naegele", {"fum": "2026-01-01", "fecha_consulta": "2026-03-12"})
    assert naegele["score"] == 70
    assert any("2026-10-08" in str(item.get("label")) for item in naegele["details"])

    iota_inputs = {key: False for key in ("b1", "b2", "b3", "b4", "b5", "m1", "m2", "m3", "m4", "m5")}
    iota_inputs["b1"] = True
    assert compute_scale("obgyn_iota", iota_inputs)["score"] == "benigna"
    iota_inputs["m2"] = True
    assert compute_scale("obgyn_iota", iota_inputs)["score"] == "no_concluyente"
    iota_inputs["b1"] = False
    assert compute_scale("obgyn_iota", iota_inputs)["score"] == "maligna"


def test_ginecologia_catalog_and_vignettes():
    load_catalog.cache_clear()
    ids = {item["id"] for item in load_catalog()["complaints"]}
    assert {"hipertension_embarazo", "hemorragia_posparto", "flujo_vaginal", "control_prenatal"} <= ids
    cases = json.loads(EVAL.read_text(encoding="utf-8"))["cases"]
    assert len(cases) >= 60
    top5 = forbidden = flag_hits = flag_total = 0
    failures = []
    for case in cases:
        result = reason(case["input"], case["module"])
        names = [normalize(item["name"]) for item in result["differentials"][:5]]

        def contains(needle: str) -> bool:
            token = normalize(needle)
            return any(token in name or name in token for name in names)

        missing = [item for item in case.get("must_include") or [] if not contains(item)]
        banned = [item for item in case.get("must_not_include") or [] if contains(item)]
        if not missing and not banned:
            top5 += 1
        else:
            failures.append({"id": case["id"], "missing": missing, "banned": banned, "got": names})
        if banned:
            forbidden += 1
        expected = case.get("must_flags") or []
        if expected:
            flag_total += 1
            blob = normalize(" ".join(flag.get("label", "") + " " + flag.get("reason", "") for flag in result.get("red_flags") or []))
            if all(normalize(token) in blob for token in expected):
                flag_hits += 1
            else:
                failures.append({"id": case["id"], "flags": expected, "got": blob})
    assert top5 / len(cases) >= 0.85, failures[:8]
    assert forbidden / len(cases) <= 0.05, failures[:8]
    assert flag_hits / flag_total >= 0.8, failures[:8]
