import yaml

from localmed.modules import load_module
from localmed.paths import modules_dir
from localmed.rules import evaluate_rules


def test_mi_eval_cases_rules_and_guards():
    module = load_module(modules_dir() / "medicina-interna")
    cases = yaml.safe_load((modules_dir() / "medicina-interna" / "eval" / "casos-prueba-mvp.yaml").read_text(encoding="utf-8"))
    assert len(cases["cases"]) == 20
    failures = []
    for case in cases["cases"]:
        payload = {
            "chief_complaint": case["title"],
            "history_present_illness": case["patient_fictitious"],
            "expected_syndrome": case.get("expected_syndrome"),
            "patient_fictitious": case["patient_fictitious"],
        }
        result = evaluate_rules(module.rules, payload)
        got_flags = {flag.get("id") for flag in result["red_flags"]}
        expected_flags = set(case.get("expected_red_flags") or [])
        missing_flags = expected_flags - got_flags
        expected_guards = set(case.get("expected_missing_data_alerts") or [])
        got_guards = set(result.get("missing_data_alerts") or [])
        missing_guards = expected_guards - got_guards
        if missing_flags or missing_guards:
            failures.append(
                {
                    "case_id": case["case_id"],
                    "missing_flags": sorted(missing_flags),
                    "got_flags": sorted(got_flags),
                    "missing_guards": sorted(missing_guards),
                    "got_guards": sorted(got_guards),
                }
            )
    assert not failures, failures
