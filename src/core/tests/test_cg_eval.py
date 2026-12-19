import json

from localmed.modules import load_module
from localmed.paths import modules_dir
from localmed.rag import build_index, search
from localmed.rules import evaluate_rules


def test_cg_seed_cases_mandatory_flags_and_missing():
    module = load_module(modules_dir() / "cirugia-general")
    path = modules_dir() / "cirugia-general" / "eval" / "casos_semilla.jsonl"
    cases = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert len(cases) == 18
    failures = []
    for case in cases:
        result = evaluate_rules(module.rules, case["input"])
        got_flags = {flag.get("id") for flag in result["red_flags"]}
        expected_flags = set(case.get("expected", {}).get("mandatory_red_flags") or [])
        got_missing = set(result.get("missing_data_alerts") or [])
        expected_missing = set(case.get("expected", {}).get("mandatory_missing_data") or [])
        if expected_flags - got_flags or expected_missing - got_missing:
            failures.append(
                {
                    "case_id": case["case_id"],
                    "missing_flags": sorted(expected_flags - got_flags),
                    "got_flags": sorted(got_flags),
                    "missing_md": sorted(expected_missing - got_missing),
                    "got_md": sorted(got_missing),
                }
            )
    assert not failures, failures


def test_cg_rag_from_specialist_chunks():
    info = build_index("cirugia-general")
    assert info["chunk_count"] == 101
    hits = search("cirugia-general", "apendicitis aguda escala AIR Alvarado", limit=6)
    assert hits
    assert any("apen" in hit["chunk_id"] or "apendic" in hit["text"].lower() for hit in hits)
