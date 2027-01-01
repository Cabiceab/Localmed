from __future__ import annotations

import json

import pytest

from localmed import ask

SOURCES = [{"n": 1, "title": "Ficha", "section": "Dosis", "text": "Dar 10-20 mg cada 8 horas. Máximo 1,000 mg/día. Bolo de 0.5 mcg/kg."}]


class FakeLLM:
    def __init__(self, reply: str) -> None:
        self.reply, self.messages = reply, None

    def stream_chat(self, messages, temperature, max_tokens):
        self.messages = messages
        yield from (self.reply[i : i + 9] for i in range(0, len(self.reply), 9))


def post(client, question: str) -> list[dict]:
    response = client.post("/api/v1/ask", json={"question": question})
    assert response.status_code == 200, response.text
    return [json.loads(line[6:]) for line in response.text.splitlines() if line.startswith("data: ")]


@pytest.mark.parametrize("text", ["Dar 10 mg [1].", "Entre 10 y 20 mg cada 8 h [1].", "Máximo 1000 mg [1].", "Bolo de 0,5 µg/kg [1]."])
def test_supported_figures_pass(text):
    assert ask.check_answer(text, SOURCES) == []


@pytest.mark.parametrize("text, expected", [
    ("Dar 100 mg [1].", "100 mg"),
    ("Dar 10 g [1].", "10 g"),
    ("Dar 10 mg.", "no cita"),
    ("Dar 10 mg [1].\nBeber cloro diluido [?]", "[?]"),
])
def test_unsupported_answers_are_flagged(text, expected):
    assert expected in " ".join(ask.check_answer(text, SOURCES))


def test_without_model_returns_relevant_passages(client):
    events = post(client, "sulfato de magnesio en preeclampsia severa")
    sources = next(e for e in events if e["event"] == "sources")["sources"]
    assert any("magnesio" in s["text"].lower() for s in sources)
    assert events[-1]["mode"] == "fragmentos" and events[-1]["covered"]


def test_out_of_scope_question_is_not_answered(client):
    events = post(client, "quién ganó el mundial de fútbol en Argentina")
    assert events[-1]["covered"] is False and events[-1]["answer"] == ask.NOT_COVERED


def test_model_answer_uses_sources_and_is_checked(client):
    from localmed import api

    original = api.STATE.llama
    api.STATE.llama, api.STATE.mock = FakeLLM("La preeclampsia es hipertensión en el embarazo.\nDar 987 mg [1]."), False
    try:
        events = post(client, "qué es la preeclampsia")
        literal = post(client, "dosis de sulfato de magnesio en preeclampsia severa")
    finally:
        fake, api.STATE.mock = api.STATE.llama, True
        api.STATE.llama = original
    assert "FUENTES" in fake.messages[1]["content"] and "[1]" in fake.messages[1]["content"]
    assert literal[-1]["mode"] == "fragmentos" and literal[-1]["note"] == ask.LITERAL_NOTE and literal[-1]["covered"]
    assert events[-1]["mode"] == "modelo" and "987 mg" in " ".join(events[-1]["warnings"])


def test_question_text_is_not_stored(client):
    from localmed import api

    post(client, "preeclampsia de la paciente Zutanita")
    assert "Zutanita" not in str([tuple(r) for r in api.STATE.conn.execute("SELECT * FROM audit_log")])


def test_requires_license(client):
    from localmed import api

    api.STATE.conn.execute("DELETE FROM licenses")
    api.STATE.conn.commit()
    assert client.post("/api/v1/ask", json={"question": "dolor torácico"}).status_code == 402


def test_citations_are_assigned_by_content_not_by_the_model():
    sources = [
        {"n": 1, "title": "Dengue", "section": "Alarma", "text": "Signos de alarma: dolor abdominal intenso y vómitos persistentes."},
        {"n": 2, "title": "Malaria", "section": "Manejo", "text": "Pida gota gruesa ante fiebre en zona endémica."},
    ]
    lines = ask.cite("Resumen:\n- Dolor abdominal intenso [2]\n- Gota gruesa si hay fiebre\n- Tomar cloro diluido diario [1]", sources).splitlines()
    assert lines == ["Resumen:", "- Dolor abdominal intenso [1]", "- Gota gruesa si hay fiebre [2]", "- Tomar cloro diluido diario [?]"]


@pytest.fixture()
def library(client):
    import time

    for _ in range(300):
        if client.get("/api/v1/ask").json()["library"] != "preparando":
            break
        time.sleep(0.1)
    assert client.get("/api/v1/ask").json()["library"] == "lista"
    return client


def test_library_answers_from_drug_label_and_own_catalog(library):
    def titles(question):
        return [s["title"] for s in next(e for e in post(library, question) if e["event"] == "sources")["sources"]]

    assert any(t.startswith("Amoxicilina (amoxicillin)") for t in titles("dosis de amoxicilina en niños")[:2])
    assert any(t.startswith("Warfarina") for t in titles("interacciones de la warfarina"))
    assert any("serpiente" in t for t in titles("mordedura de serpiente"))


def test_library_sources_are_redistributable_and_attributed(library):
    data = library.get("/api/v1/sources").json()
    allowed = {"Dominio público (EE. UU.)", "CC0 1.0 (openFDA)", "CC BY", "Contenido original del proyecto"}
    assert {s["license"] for s in data["library"]} == allowed
    guides = [s for s in data["library"] if s["license"] == "CC BY"]
    assert guides and all(s["authors"] and s["license_url"] and s["url"] for s in guides)
    assert "National Library of Medicine" in data["library_note"]


@pytest.mark.parametrize("question, literal", [
    ("¿Se puede usar losartán en el embarazo?", True), ("dosis máxima de acetaminofén al día", True),
    ("¿Qué antibiótico uso en neumonía?", True), ("contraindicaciones de la metformina", True),
    ("signos de alarma del dengue", True), ("tratamiento de la cetoacidosis", True), ("¿Qué hago ante una mordedura de serpiente?", True),
    ("síntomas de la psoriasis", False), ("antihipertensivos en el embarazo", True), ("eclampsia", True),
    ("¿Cómo se diagnostica el glaucoma?", False),
])
def test_drug_questions_never_reach_the_model(question, literal):
    assert ask.needs_literal(question, [{"kind": "guia"}]) is literal


def test_question_answered_by_drug_label_is_literal():
    assert ask.needs_literal("losartán", [{"kind": "ficha"}])


def _hit(title, text, semantic):
    return {"title": title, "section": "Resumen", "text": text, "semantic": semantic, "score": semantic + 0.1}


def test_passage_with_the_answer_beats_one_that_only_mentions_the_topic():
    import numpy as np

    class FakeEmbedder:
        semantic = True

        def encode(self, texts, kind="passage"):
            return np.array([[1.0, 0.0] if kind == "query" else [0.95 if "hepatomegalia" in t else 0.85, 0.0] for t in texts])

    mention = _hit("Dengue", "Busque signos de alarma, sobre todo al caer la fiebre.", 0.90)
    mixed = _hit("Dengue", "Use paracetamol para el dolor o la fiebre. Signos de alarma: letargo, hepatomegalia y sangrado.", 0.89)
    assert ask._rerank("signos de alarma del dengue", [mention, mixed], FakeEmbedder())[0] is mixed


def test_heading_only_passages_are_ignored():
    stub = "Anafilaxia\n# Anafilaxia\n\n> Borrador de apoyo a la decisión clínica, pendiente de revisión médica."
    assert not ask._has_content(_hit("Anafilaxia", stub, 0.9))
    assert ask._has_content(_hit("Anafilaxia", stub + "\nAdrenalina intramuscular en el muslo de inmediato.", 0.9))


def test_treatment_question_prefers_the_treatment_section():
    assert ask._intent_bonus("tratamiento de la cetoacidosis", "4. Estudios iniciales y principios de manejo") > 0
    assert ask._intent_bonus("tratamiento de la cetoacidosis", "Diagnósticos diferenciales") == 0
    assert ask._intent_bonus("¿Cómo se diagnostica el glaucoma?", "Criterios diagnósticos") > 0


def test_common_language_is_also_searched_with_clinical_terms():
    assert ask.variants("signos de preeclampsia") == ["signos de preeclampsia"]
    assert "cefalea" in ask.variants("dolor de cabeza señales de peligro")[1]
    assert "acetaminofén" in ask.variants("sobredosis de paracetamol")[1]


def test_plan_b_is_not_confused_with_plan_c():
    assert ask.coverage("deshidratación plan B", "Deshidratación. Plan B: sales") > ask.coverage("deshidratación plan B", "Deshidratación. Plan C: venosa")
    assert ask._intent_bonus("deshidratación plan B", "5. Plan B: alguna deshidratación") > ask._intent_bonus("deshidratación plan B", "6. Plan C")


def test_highlight_for_plan_b_is_never_plan_c():
    import numpy as np

    class SameEmbedder:
        semantic = True

        def encode(self, texts, kind="passage"):
            return np.array([[1.0, 0.0] if kind == "query" else [0.9, 0.0] for _ in texts])

    hit = _hit("Diarrea", "Plan C: líquidos venosos de inmediato.\nPlan B: suero oral durante cuatro horas.", 0.9)
    assert ask._rerank("deshidratación plan B", [hit], SameEmbedder())[0]["key"].startswith("Plan B")


def test_overdose_shows_warnings_not_the_usual_dose(library):
    sources = next(e for e in post(library, "sobredosis de paracetamol") if e["event"] == "sources")["sources"]
    label = [s["section"] for s in sources if s["title"].startswith("Acetaminofén")]
    assert label == ["Advertencias"]


def test_sources_are_shown_without_markup_and_without_losing_data():
    text = ("Título\n## 3. Dosis\n\n> Borrador\n\n- **Menores:** 30 mL/kg; *luego* `70` mL/kg..\n- pH < 7.3, K+ > 5.5, 5 * 3 mg\n\n"
            "| Ítem | 0 | 1 |\n| :--- | :--- | :--- |\n| Ojos | Normales | Hundidos |")
    assert ask.plain_text(text, "Título", "Dosis") == (
        "3. Dosis\n\nBorrador\n\n• Menores: 30 mL/kg; luego 70 mL/kg.\n• pH < 7.3, K+ > 5.5, 5 * 3 mg\n\n• Ojos: 0: Normales; 1: Hundidos")


def test_cleaning_keeps_every_number_of_the_installed_guides():
    import re
    from pathlib import Path

    root = Path(__file__).resolve().parents[3] / "knowledge-base" / "sources"
    assert ask.plain_text("> 2 mm es anormal") == "> 2 mm es anormal"
    checked = 0
    for path in root.rglob("*.md"):
        body = re.sub(r"^(?:#+|>(?= \d+\. )) +", "", path.read_text(encoding="utf-8"), flags=re.M)
        clean = ask.plain_text(body)
        numbers = re.findall(r"[<>≤≥]?\s?\d+(?:[.,]\d+)*", re.sub(r"[*`|]", " ", body))
        # Las columnas repiten su encabezado, así que puede haber más cifras, nunca menos.
        for number in set(numbers):
            assert number.strip() in clean, (path.name, number)
        checked += 1
    assert checked > 100


def test_looping_model_answer_is_discarded(client):
    from localmed import api

    original = api.STATE.llama
    api.STATE.llama, api.STATE.mock = FakeLLM("Resumen de la enfermedad\n" + "- La presión sube en el embarazo\n" * 40), False
    try:
        events = post(client, "qué es la preeclampsia")
    finally:
        api.STATE.llama, api.STATE.mock = original, True
    assert events[-1]["mode"] == "fragmentos" and events[-1]["answer"] == "" and events[-1]["note"] == ask.LOOP_NOTE
    assert sum(e["event"] == "token" for e in events) < 30


def test_population_in_the_question_decides_between_guides():
    adult = {"title": "Crisis hipertensiva", "section": "Manejo"}
    question = "crisis hipertensiva en el embarazo"
    assert ask._population_bonus(question, adult, "ginecologia_obstetricia") > 0 > ask._population_bonus(question, adult, "medicina-interna")
    assert ask._population_bonus("crisis hipertensiva", adult, "medicina-interna") == 0


def test_internal_catalog_names_are_not_shown():
    shown = ask.plain_text("Estudios. workup lab: Hemograma workup imaging: Ecografía level1: En primer nivel: remita")
    assert shown == "Estudios. Laboratorio: Hemograma Imágenes: Ecografía En primer nivel: remita"


def test_model_answer_without_any_source_is_discarded(client):
    from localmed import api

    original = api.STATE.llama
    api.STATE.llama, api.STATE.mock = FakeLLM("Los unicornios galopan por praderas lejanas"), False
    try:
        events = post(client, "qué es la preeclampsia")
    finally:
        api.STATE.llama, api.STATE.mock = original, True
    assert events[-1]["answer"] == "" and events[-1]["note"] == ask.UNCITED_NOTE


@pytest.mark.parametrize("text,piece,expected", [
    ("• Labetalol IV (ej. evitar en asma severa).\n• Otro", "• Labetalol IV (ej.", "• Labetalol IV (ej. evitar en asma severa)."),
    ("Parto a las 37 semanas; con severidad a las 34. Vigile.", "Parto a las 37 semanas;", "Parto a las 37 semanas; con severidad a las 34."),
    ("Dar oxígeno. Remitir hoy.", "Dar oxígeno.", "Dar oxígeno."),
    ("Uno: texto. • Dos: texto", "Uno: texto.", "Uno: texto."),
])
def test_highlight_never_cuts_a_warning(text, piece, expected):
    assert ask._whole(text, piece) == expected
