import json

from localmed.modules import load_module
from localmed.paths import modules_dir
from localmed.rag import build_index, search
from localmed.rules import evaluate_rules


def test_radiology_eval_red_flags():
    module = load_module(modules_dir() / "radiologia")
    path = modules_dir() / "radiologia" / "eval" / "casos_prueba.jsonl"
    cases = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert len(cases) >= 14
    failures = []
    for case in cases:
        result = evaluate_rules(module.rules, case["input"])
        got = {flag.get("rule_id") or flag.get("id") for flag in result["red_flags"]}
        expected_block = case.get("expected_output") or case
        expected = set(expected_block.get("expected_red_flags") or [])
        if expected - got:
            failures.append({"case_id": case["case_id"], "missing": sorted(expected - got), "got": sorted(got)})
    assert not failures, failures


def test_radiology_rag_retrieves_pneumothorax():
    build_index("radiologia")
    hits = search("radiologia", "neumotórax a tensión desviación contralateral", limit=6)
    assert hits
    blob = " ".join((hit.get("doc_id") or "") + " " + hit["text"] for hit in hits).lower()
    assert "neumotor" in blob or "neumotór" in blob
