"""Regresiones de seguridad del motor clínico y de la ampliación general."""
from __future__ import annotations

import json
import re

import pytest
from fastapi.testclient import TestClient
from localmed.clinical_nlp import extract_findings
from localmed.clinical_reasoner import hypotension_threshold, list_complaints, load_catalog, reason
from localmed.paths import repo_root

CLINICAL = repo_root() / "knowledge-base" / "clinical"
REAL = json.loads((CLINICAL / "eval_lenguaje_real.json").read_text(encoding="utf-8"))["cases"]
GENERAL = json.loads((CLINICAL / "overlays" / "general.json").read_text(encoding="utf-8"))


def names(case, module="medicina-interna"):
    return [item["name"].lower() for item in reason(case, module)["differentials"]]


def test_real_language_accuracy_floor():
    dx = flags = 0
    from localmed.clinical_nlp import normalize

    for case in REAL:
        result = reason(case["input"], case["module"])
        shown = [normalize(item["name"]) for item in result["differentials"]]
        dx += any(normalize(x) in name for x in case["expected_any"] for name in shown)
        flags += case["red_flag"] is None or bool(result["red_flags"]) is case["red_flag"]
    assert dx / len(REAL) >= 0.95
    assert flags / len(REAL) >= 0.95


@pytest.mark.parametrize("text, key, expected", [
    ("niega fiebre. dolor torácico opresivo", "dolor_toracico", "presente"),
    ("niega fiebre", "fiebre", "negado"),
    ("sin fiebre ni vómito", "vomito", "negado"),
    ("no fiebre", "fiebre", "negado"),
    ("niega ideas suicidas", "ideacion_suicida", "negado"),
])
def test_negation(text, key, expected):
    value = extract_findings(text).get(key)
    assert (value == "presente") is (expected == "presente")


def test_male_never_gets_pregnancy_diagnoses():
    pattern = re.compile("embaraz|ectóp|ectop|eclampsia|ovári|ovari|uterin")
    for complaint in list_complaints("medicina-interna"):
        shown = names({"age": 30, "sex": "M", "chief_complaint": "x", "motivo_id": complaint["id"]})
        bad = [n for n in shown if pattern.search(n) and "testicular" not in n]
        assert not bad, (complaint["id"], bad)


def test_physician_choice_wins():
    result = reason({"age": 40, "sex": "M", "chief_complaint": "frase irreconocible", "motivo_id": "accidente_ofidico"}, "medicina-interna")
    assert result["complaints"][0]["id"] == "accidente_ofidico"


def test_unknown_choice_is_ignored():
    result = reason({"age": 40, "sex": "M", "chief_complaint": "dolor de cabeza", "motivo_id": "no-existe"}, "medicina-interna")
    assert result["complaints"][0]["id"] == "cefalea"


@pytest.mark.parametrize("years, days, limit", [(0, 10, 60), (0, 200, 70), (4, None, 78), (40, None, 90)])
def test_age_adjusted_hypotension(years, days, limit):
    assert hypotension_threshold(years, days) == limit


def test_general_content_is_complete_and_has_no_doses():
    dose = re.compile(r"\d+\s*(mg|mcg|µg|ml|ui)\b(?!/dl)", re.IGNORECASE)
    ids = {item["id"] for item in load_catalog()["complaints"]}
    for item in GENERAL["complaints"]:
        assert item["id"] in ids
        assert len(item["differentials"]) >= 3 and item["red_flags"] and item["questions"] and item["sources"]
        assert any(diff["kind"] == "cant_miss" for diff in item["differentials"])
        assert item["management"]["now"] and item["management"]["refer"]
        assert not dose.search(json.dumps(item["management"], ensure_ascii=False)), item["id"]
    assert set(GENERAL["deepen"]) <= ids


def test_foreign_origin_gets_no_token_access():
    from localmed.api import app

    client = TestClient(app, base_url="http://127.0.0.1")
    reply = client.get("/api/v1/session", headers={"Origin": "https://sitio-malicioso.example"})
    assert "access-control-allow-origin" not in {key.lower() for key in reply.headers}
