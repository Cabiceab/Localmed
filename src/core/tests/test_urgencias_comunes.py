"""Urgencias contadas en palabras del paciente: la alerta no puede depender de términos médicos."""
import json
from pathlib import Path

import numpy as np
import pytest

from localmed import urgency
from localmed.clinical_nlp import extract_findings
from localmed.clinical_reasoner import reason

CLINICAL = Path(__file__).resolve().parents[3] / "knowledge-base" / "clinical"


def case(chief, history="", age=40, sex="F", module="medicina-interna"):
    return reason({"age": age, "sex": sex, "chief_complaint": chief, "history_present_illness": history}, module)


def flags(result):
    return {flag["id"] for flag in result["red_flags"]}


@pytest.mark.parametrize("name", ["eval_urgencias_comunes.json", "eval_urgencias_comunes_2.json"])
def test_common_language_emergencies_raise_a_flag(name):
    group = json.loads((CLINICAL / name).read_text(encoding="utf-8"))["cases"]
    missed = [c["id"] for c in group if c["red_flag"] and not reason(c["input"], c["module"])["red_flags"]]
    false = [c["id"] for c in group if c["red_flag"] is False and reason(c["input"], c["module"])["red_flags"]]
    assert len(missed) <= 1, missed
    assert len(false) <= 2, false


@pytest.mark.parametrize("chief,history,flag", [
    ("me salió un brote después de la amoxicilina", "labios hinchados, se me cierra el pecho", "RF-G-ANAFILAXIA"),
    ("siento que no vale la pena vivir", "ya regalé mis cosas", "RF-G-SUICIDIO"),
    ("cuando me acuesto me falta el aire", "", "RF-G-ORTOPNEA"),
    ("me tomé un frasco entero de acetaminofén", "", "RF-G-INGESTA"),
    ("dolor en la quijada", "estoy sudando", "RF-G-SCA"),
])
def test_dangerous_phrases_are_fixed_rules(chief, history, flag):
    assert flag in flags(case(chief, history))


def test_first_person_denial_is_understood():
    found = extract_findings("tengo agriera, no tengo dolor de pecho")
    assert found.get("dolor_toracico") == "negado"
    # Pero una queja nueva tras la "y" no se niega.
    assert extract_findings("no tengo apetito y dolor abdominal")["dolor_abdominal"] == "presente"


@pytest.mark.parametrize("text,finding", [("fiebre alta", "fiebre"), ("disnea progresiva", "disnea"), ("dolor torácico súbito", "dolor_toracico"),
                                          ("convulsionó", "convulsion")])
def test_qualified_symptom_is_still_the_symptom(text, finding):
    assert extract_findings(text).get(finding) == "presente"


def test_words_with_two_meanings():
    assert "exposicion_co" not in extract_findings("no puedo botar gases")
    assert "angioedema" not in extract_findings("tengo la lengua blanca")


def test_normal_prenatal_visit_is_not_preeclampsia():
    result = reason({"age": 28, "sex": "F", "chief_complaint": "vengo al control del embarazo", "history_present_illness": "todo bien",
                     "pregnancy_status": "embarazada"}, "ginecologia_obstetricia")
    assert not result["red_flags"]


class FakeEmbedder:
    semantic = True

    def __init__(self, direction):
        self.direction = direction

    def encode(self, texts, kind="query"):
        model = urgency.load()
        return np.array([model["mean"] + self.direction * model["beta"][:-1] for _ in texts])


@pytest.fixture
def embedder():
    yield urgency.use
    urgency.use(None)


def test_semantic_flag_only_fills_the_gap(embedder):
    embedder(FakeEmbedder(+1))
    assert flags(case("me siento raro")) == {urgency.FLAG_ID}
    assert urgency.FLAG_ID not in flags(case("vomité sangre"))  # Ya hay una regla concreta.
    embedder(FakeEmbedder(-1))
    assert not flags(case("me siento raro"))


def test_final_exam_phrases_are_not_in_training():
    phrases = json.loads((CLINICAL / "entrenamiento_urgencias.json").read_text(encoding="utf-8"))
    known = {text.lower() for text in phrases["urgencias"] + phrases["benignas"]}
    for name in ("eval_urgencias_comunes_2.json", "eval_urgencias_comunes_3.json"):
        for item in json.loads((CLINICAL / name).read_text(encoding="utf-8"))["cases"]:
            assert urgency.case_text(item["input"]).lower() not in known


def test_same_alert_is_not_shown_twice():
    labels = [flag["label"] for flag in case("siento que no vale la pena vivir")["red_flags"]]
    assert labels and len(labels) == len(set(labels))
