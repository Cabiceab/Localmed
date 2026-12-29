"""Evaluación de las viñetas nuevas de Medicina Interna."""
from __future__ import annotations

import json
from pathlib import Path

from localmed.clinical_nlp import normalize
from localmed.clinical_reasoner import load_catalog, reason

EVAL_PATH = Path(__file__).resolve().parents[3] / "knowledge-base" / "clinical" / "eval_vignettes_medicina_interna.json"


def _contains(names, needle):
    token = normalize(needle)
    return any(token in name or name in token for name in names)


def test_overlay_adds_internal_medicine_complaints():
    load_catalog.cache_clear()
    ids = {item["id"] for item in load_catalog()["complaints"]}
    assert {"hipoglucemia", "sospecha_dengue", "sospecha_malaria", "sospecha_leptospirosis", "sepsis_adulto", "anafilaxia"} <= ids
    assert len(ids) >= 60


def test_new_mi_vignettes_metrics():
    cases = json.loads(EVAL_PATH.read_text(encoding="utf-8"))["cases"]
    assert len(cases) >= 60
    top5_hits = 0
    forbidden_hits = 0
    flag_hits = 0
    flag_total = 0
    failures = []
    for case in cases:
        result = reason(case["input"], case["module"])
        names = [normalize(item["name"]) for item in result["differentials"][:5]]
        missing = [item for item in case.get("must_include") or [] if not _contains(names, item)]
        banned = [item for item in case.get("must_not_include") or [] if _contains(names, item)]
        if not missing and not banned:
            top5_hits += 1
        if banned:
            forbidden_hits += 1
        expected = case.get("must_flags") or []
        if expected:
            flag_total += 1
            blob = normalize(" ".join(flag.get("label", "") + " " + flag.get("reason", "") for flag in result.get("red_flags") or []))
            if all(normalize(token) in blob for token in expected):
                flag_hits += 1
            else:
                failures.append({"id": case["id"], "flags": expected, "got": blob})
        if missing or banned:
            failures.append({"id": case["id"], "missing": missing, "banned": banned, "got": names})
    metrics = {
        "cases": len(cases),
        "top5_relevance": round(top5_hits / len(cases), 3),
        "forbidden_rate": round(forbidden_hits / len(cases), 3),
        "red_flag_recall": round(flag_hits / flag_total, 3) if flag_total else 1,
    }
    print(metrics)
    assert metrics["top5_relevance"] >= 0.85, failures[:12]
    assert metrics["forbidden_rate"] <= 0.05, failures[:12]
    assert metrics["red_flag_recall"] >= 0.8, failures[:12]
