"""Evalúa el razonador con todas las viñetas de knowledge-base/clinical.

Uso: python tools/eval_clinical.py [--verbose]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src" / "core"))

from localmed.clinical_nlp import normalize  # noqa: E402
from localmed.clinical_reasoner import reason  # noqa: E402


def contains(names: list[str], needle: str) -> bool:
    token = normalize(needle)
    return any(token in name or name in token for name in names)


def evaluate(path: Path) -> dict:
    cases = json.loads(path.read_text(encoding="utf-8"))["cases"]
    hits = forbidden = flags_ok = flags_total = 0
    failures = []
    for case in cases:
        result = reason(case["input"], case["module"])
        names = [normalize(item["name"]) for item in result["differentials"][:5]]
        scales = {item["id"] for item in result["suggested_scales"]}
        missing = [x for x in case.get("must_include") or [] if not contains(names, x)]
        banned = [x for x in case.get("must_not_include") or [] if contains(names, x)]
        banned += [x for x in case.get("must_not_scales") or [] if x in scales]
        hits += not missing and not banned
        forbidden += bool(banned)
        blob = normalize(" ".join(f"{f.get('label', '')} {f.get('reason', '')}" for f in result["red_flags"]))
        lost = [x for x in case.get("must_flags") or [] if normalize(x) not in blob]
        if case.get("must_flags"):
            flags_total += 1
            flags_ok += not lost
        if missing or banned or lost:
            failures.append({"id": case["id"], "missing": missing, "banned": banned, "flags_missing": lost,
                             "motivos": [c["id"] for c in result["complaints"]], "got": names})
    total = len(cases)
    return {"set": path.name, "cases": total, "top5": round(hits / total, 3), "forbidden": round(forbidden / total, 3),
            "red_flags": round(flags_ok / flags_total, 3) if flags_total else 1.0, "failures": failures}


def evaluate_real_language(path: Path) -> dict:
    """Casos escritos en lenguaje cotidiano: diagnóstico mostrado y bandera roja correcta."""
    cases = json.loads(path.read_text(encoding="utf-8"))["cases"]
    failures = []
    dx_ok = flags_ok = 0
    for case in cases:
        result = reason(case["input"], case["module"])
        names = [normalize(item["name"]) for item in result["differentials"]]
        dx = any(normalize(x) in name for x in case["expected_any"] for name in names)
        flags = case["red_flag"] is None or bool(result["red_flags"]) is case["red_flag"]
        dx_ok += dx
        flags_ok += flags
        if not dx or not flags:
            failures.append({"id": case["id"], "dx": dx, "flags": flags, "motivo": case["input"]["chief_complaint"],
                             "motivos": [c["id"] for c in result["complaints"]], "got": names[:6],
                             "banderas": [f["label"] for f in result["red_flags"]]})
    return {"set": path.name, "cases": len(cases), "dx_shown": round(dx_ok / len(cases), 3),
            "red_flags": round(flags_ok / len(cases), 3), "failures": failures}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()
    results = []
    for path in sorted((ROOT / "knowledge-base" / "clinical").rglob("*vignettes*.json")):
        results.append(evaluate(path))
    results.append(evaluate_real_language(ROOT / "knowledge-base" / "clinical" / "eval_lenguaje_real.json"))
    for result in results:
        failures = result.pop("failures")
        print(json.dumps({**result, "failures": len(failures)}, ensure_ascii=False))
        if args.verbose:
            for failure in failures:
                print("   ", json.dumps(failure, ensure_ascii=False))


if __name__ == "__main__":
    main()
