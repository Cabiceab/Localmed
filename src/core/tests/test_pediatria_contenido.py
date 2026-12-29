"""Escalas y viñetas nuevas del módulo de Pediatría."""
from __future__ import annotations

import json
from pathlib import Path

from localmed.clinical_nlp import normalize
from localmed.clinical_reasoner import load_catalog, reason
from localmed.scales import compute_scale, load_scale_defs

EVAL = Path(__file__).resolve().parents[3] / "knowledge-base" / "clinical" / "eval_vignettes_pediatria.json"


def test_new_pediatric_scales_have_expected_scores():
    ids = {item["id"] for item in load_scale_defs("pediatria")}
    assert ids >= {
        "ped_pram", "ped_silverman", "ped_flacc", "ped_pas",
        "ped_kocher", "ped_gcs", "ped_phoenix", "ped_muac_oms",
    }
    pram = compute_scale("ped_pram", {
        "spo2": "2", "suprasternal": "2", "scalene": "0", "air_entry": "2", "wheezing": "2",
    })
    assert pram["score"] == 8
    silverman = compute_scale("ped_silverman", {
        "upper_chest": "2", "lower_chest": "2", "xiphoid": "1", "nasal_flaring": "1", "grunting": "2",
    })
    assert silverman["score"] == 8
    flacc = compute_scale("ped_flacc", {
        "face": "1", "legs": "1", "activity": "0", "cry": "2", "consolability": "1",
    })
    assert flacc["score"] == 5
    pas = compute_scale("ped_pas", {
        "cough_hop": True, "anorexia": True, "fever": True, "nausea_vomiting": True,
        "rlq_tenderness": True, "leukocytosis": False, "neutrophilia": False, "migration": True,
    })
    assert pas["score"] == 8
    kocher = compute_scale("ped_kocher", {
        "fever": True, "non_weight_bearing": True, "esr_ge_40": True, "wbc_gt_12000": False,
    })
    assert kocher["score"] == 3
    gcs = compute_scale("ped_gcs", {"eye": "4", "verbal": "5", "motor": "6"})
    assert gcs["score"] == 15
    phoenix = compute_scale("ped_phoenix", {
        "respiratory": "1", "vasoactive": "0", "lactate": "1", "map": "0", "coagulation": "0", "neuro": "0",
    })
    assert phoenix["score"] == 2
    muac = compute_scale("ped_muac_oms", {"classification": "2"})
    assert muac["score"] == 2
    incomplete = compute_scale("ped_pram", {"spo2": "0"})
    assert incomplete["score"] is None


def test_pediatric_catalog_and_vignettes():
    ids = {item["id"] for item in load_catalog()["complaints"]}
    assert "bronquiolitis" in ids
    assert "cetoacidosis_pediatrica" in ids
    assert "maltrato_infantil" in ids
    cases = json.loads(EVAL.read_text(encoding="utf-8"))["cases"]
    assert len(cases) >= 60
    top = 0
    forbidden = 0
    flag_hits = 0
    flag_total = 0
    for case in cases:
        result = reason(case["input"], "pediatria")
        names = [normalize(item["name"]) for item in result["differentials"][:5]]

        def contains(needle: str) -> bool:
            token = normalize(needle)
            return any(token in name or name in token for name in names)

        missing = [item for item in case["must_include"] if not contains(item)]
        banned = [item for item in case["must_not_include"] if contains(item)]
        if not missing and not banned:
            top += 1
        if banned:
            forbidden += 1
        flags = case.get("must_flags") or []
        if flags:
            flag_total += 1
            blob = normalize(" ".join((flag.get("label") or "") + " " + (flag.get("reason") or "") for flag in result.get("red_flags") or []))
            if all(normalize(token) in blob for token in flags):
                flag_hits += 1
    assert top / len(cases) >= 0.85
    assert forbidden / len(cases) <= 0.05
    assert flag_hits / flag_total >= 0.8
