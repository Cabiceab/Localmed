#!/usr/bin/env python3
"""Viñetas de evaluación de Ginecología y Obstetricia. Casos ficticios."""
from __future__ import annotations

import json
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "knowledge-base" / "clinical" / "eval_vignettes_ginecologia.json"

NOT = ["Migraña", "Insuficiencia cardíaca"]
SCALES = ["nyha", "heart", "wells_pe", "curb65"]


def case(id_, complaint, hpi, must, flags=None, extra=None, must_not=None):
    payload = {"age": 28, "sex": "F", "chief_complaint": complaint, "history_present_illness": hpi}
    if extra:
        payload.update(extra)
    return {
        "id": id_,
        "module": "ginecologia_obstetricia",
        "input": payload,
        "must_include": must,
        "must_not_include": must_not or NOT,
        "must_not_scales": SCALES,
        "must_flags": flags or [],
    }


CASES = [
    case("GO-01", "sangrado vaginal", "no esta embarazada, reglas abundantes, empapa toallas", ["Sangrado uterino anormal"]),
    case("GO-02", "sangrado vaginal", "atraso menstrual, dolor pelvico, mareo", ["Embarazo ectópico"], ["ectópico"]),
    case("GO-03", "hemorragia posparto", "utero blando, sangrado abundante, sangrado despues del parto", ["Atonía"], extra={"pregnancy_status": "posparto"}),
    case("GO-04", "sangrado en el embarazo", "6 semanas, dolor pelvico de un solo lado", ["Embarazo ectópico"], extra={"pregnancy_status": "embarazada", "gestational_age_weeks": 6}),
    case("GO-05", "sangrado en el embarazo", "8 semanas, colico y sangrado, sin mareo", ["Amenaza de aborto", "Embarazo ectópico"], extra={"pregnancy_status": "embarazada"}),
    case("GO-06", "sangrado en el embarazo", "32 semanas, sangrado rojo rutilante, sangrado indoloro", ["Placenta previa"], ["segunda mitad"], extra={"pregnancy_status": "embarazada", "gestational_age_weeks": 32}),
    case("GO-07", "sangrado en el embarazo", "34 semanas, dolor abdominal, utero lenoso, sangrado vaginal", ["Desprendimiento"], ["desprendimiento"], extra={"pregnancy_status": "embarazada"}),
    case("GO-08", "sangrado despues de la menopausia", "sangrado escaso, sin dolor", ["Cáncer de endometrio"], ["posmenopáusico"], extra={"age": 58, "menopause_status": "posmenopausica"}),
    case("GO-09", "dolor pelvico", "flujo amarillo y fiebre, dolor al tener relaciones", ["Enfermedad pélvica inflamatoria"]),
    case("GO-10", "dolor pelvico", "dolor subito, vomito, masa anexial", ["Torsión"], ["súbito"]),
    case("GO-11", "dolor en bajo vientre", "dolor con la regla, sin fiebre", ["Dismenorrea"]),
    case("GO-12", "dolor pelvico", "atraso menstrual, sincope, presion baja", ["Embarazo ectópico"], ["ectópico"], extra={"vitals": {"bp_sys": 82, "hr": 124}}),
    case("GO-13", "presion alta en el embarazo", "34 semanas, presion alta, sin sintomas", ["Hipertensión gestacional", "Preeclampsia"], extra={"pregnancy_status": "embarazada", "vitals": {"bp_sys": 148, "bp_dia": 94}}),
    case("GO-14", "presion alta en el embarazo", "36 semanas, ve luces, cefalea intensa, presion alta", ["Preeclampsia con criterios de severidad"], ["severa"], extra={"pregnancy_status": "embarazada", "vitals": {"bp_sys": 168, "bp_dia": 112}}),
    case("GO-15", "preeclampsia", "convulsion, embarazada de 35 semanas", ["Eclampsia"], ["eclampsia"], extra={"pregnancy_status": "embarazada"}),
    case("GO-16", "presion alta en el embarazo", "dolor en boca del estomago, epigastralgia, presion alta", ["HELLP", "Preeclampsia"], extra={"pregnancy_status": "embarazada", "vitals": {"bp_sys": 150, "bp_dia": 96}}),
    case("GO-17", "hemorragia posparto", "utero blando, sangrado abundante, mareo", ["Atonía"], ["posparto"], extra={"pregnancy_status": "posparto", "nivel_atencion": 1}),
    case("GO-18", "hemorragia posparto", "utero contraido, sangrado abundante, desgarro visible", ["Desgarro"], extra={"pregnancy_status": "posparto", "nivel_atencion": 4}),
    case("GO-19", "hemorragia posparto", "no sale la placenta, sangrado posparto", ["Retención"], extra={"pregnancy_status": "posparto"}),
    case("GO-20", "hemorragia posparto", "sangrado posparto, choque, piel fria", ["Atonía"], ["Choque"], extra={"pregnancy_status": "posparto", "vitals": {"bp_sys": 78, "hr": 130}}),
    case("GO-21", "trabajo de parto", "39 semanas, contracciones regulares", ["Trabajo de parto de término"], extra={"pregnancy_status": "embarazada", "gestational_age_weeks": 39}),
    case("GO-22", "contracciones", "32 semanas, contracciones cada 5 minutos", ["pretérmino"], extra={"pregnancy_status": "embarazada", "gestational_age_weeks": 32, "nivel_atencion": 1}),
    case("GO-23", "trabajo de parto", "cordon palpable, bradicardia fetal", ["Prolapso"], ["cordón"], extra={"pregnancy_status": "embarazada"}),
    case("GO-24", "contracciones", "dolor continuo, utero lenoso, sangrado vaginal", ["Desprendimiento"], extra={"pregnancy_status": "embarazada"}),
    case("GO-25", "salida de liquido", "38 semanas, liquido claro, sin fiebre", ["término"], extra={"pregnancy_status": "embarazada", "gestational_age_weeks": 38}),
    case("GO-26", "rompi fuente", "30 semanas, salida de liquido", ["pretérmino"], ["membranas"], extra={"pregnancy_status": "embarazada", "gestational_age_weeks": 30, "nivel_atencion": 1}),
    case("GO-27", "ruptura de membranas", "fiebre, liquido fetido, dolor uterino", ["Infección intraamniótica"], ["fétido"], extra={"pregnancy_status": "embarazada"}),
    case("GO-28", "salida de liquido", "humedad, flujo vaginal, no esta segura si es liquido", ["Flujo vaginal"], extra={"pregnancy_status": "embarazada"}),
    case("GO-29", "no siente al bebe", "32 semanas, dejo de sentir movimientos", ["Compromiso fetal"], ["ausentes"], extra={"pregnancy_status": "embarazada"}),
    case("GO-30", "movimientos disminuidos", "menos movimientos, presion alta, cefalea", ["Preeclampsia"], extra={"pregnancy_status": "embarazada", "vitals": {"bp_sys": 146, "bp_dia": 92}}),
    case("GO-31", "el bebe no se mueve", "salida de liquido y bradicardia fetal", ["Compromiso fetal", "Rotura"], ["anormal"], extra={"pregnancy_status": "embarazada"}),
    case("GO-32", "nauseas en el embarazo", "8 semanas, nauseas, tolera liquidos", ["Náuseas y vómito del embarazo"], extra={"pregnancy_status": "embarazada"}),
    case("GO-33", "vomito en el embarazo", "no tolera liquidos, bajo de peso, ojos hundidos", ["Hiperémesis"], ["deshidratación"], extra={"pregnancy_status": "embarazada", "nivel_atencion": 1}),
    case("GO-34", "hiperemesis", "vomito intenso, sangrado vaginal, presion alta temprana", ["trofoblástica"], extra={"pregnancy_status": "embarazada"}),
    case("GO-35", "vomito en el embarazo", "disuria, fiebre, dolor lumbar", ["Infección urinaria"], extra={"pregnancy_status": "embarazada"}),
    case("GO-36", "fiebre despues del parto", "loquios fetidos, utero doloroso, fiebre", ["Endometritis"], ["endometritis"], extra={"pregnancy_status": "posparto"}),
    case("GO-37", "fiebre posparto", "fiebre, presion baja, confusion", ["Sepsis"], ["hipotensión"], extra={"pregnancy_status": "posparto", "vitals": {"bp_sys": 84, "temp": 39.1}}),
    case("GO-38", "fiebre en el embarazo", "disuria, dolor lumbar, fiebre", ["Pielonefritis"], extra={"pregnancy_status": "embarazada"}),
    case("GO-39", "fiebre despues del parto", "mama roja, dolor en la mama, fiebre", ["Mastitis"], extra={"pregnancy_status": "posparto"}),
    case("GO-40", "flujo vaginal", "flujo gris, olor a pescado", ["Vaginosis"]),
    case("GO-41", "flujo vaginal", "prurito vulvar, flujo grumoso", ["Candidiasis"]),
    case("GO-42", "flujo", "flujo amarillo, prurito", ["Tricomoniasis"]),
    case("GO-43", "flujo vaginal", "flujo y dolor pelvico, fiebre", ["Enfermedad pélvica inflamatoria"], ["fiebre"]),
    case("GO-44", "no me llega la regla", "atraso menstrual, nauseas", ["Embarazo"], ["embarazo"]),
    case("GO-45", "amenorrea", "reglas irregulares, hirsutismo, acne", ["ovario poliquístico"]),
    case("GO-46", "no menstrua", "galactorrea, amenorrea, prueba de embarazo negativa", ["prolactinemia", "tiroideo"]),
    case("GO-47", "amenorrea", "sofocos, no menstrua, tiene 32 anos", ["Insuficiencia ovárica"], extra={"age": 32}),
    case("GO-48", "masa anexial", "hallazgo de quiste, sin dolor", ["Quiste funcional"]),
    case("GO-49", "quiste en el ovario", "dolor subito y vomito", ["Torsión"], ["súbito"]),
    case("GO-50", "masa anexial", "ascitis, perdida de peso, posmenopausia", ["Cáncer de ovario"], ["ascitis"], extra={"age": 62}),
    case("GO-51", "masa en el ovario", "fiebre, dolor pelvico, flujo", ["Absceso"], extra={"vitals": {"temp": 38.6}}),
    case("GO-52", "bolita en el seno", "nodulo movil, sin cambios de piel, 24 anos", ["Fibroadenoma"], extra={"age": 24}),
    case("GO-53", "nodulo en el seno", "nodulo duro, piel de naranja, 56 anos", ["Cáncer de mama"], ["cáncer"], extra={"age": 56}),
    case("GO-54", "masa en la mama", "mama roja, fiebre, esta lactando", ["Mastitis"], ["fiebre"]),
    case("GO-55", "sofocos", "calores, ultima regla hace 14 meses, sin sangrado", ["Síndrome vasomotor"], extra={"age": 52}),
    case("GO-56", "menopausia", "sofocos y sangrado vaginal", ["Sangrado posmenopáusico"], ["menopausia"], extra={"age": 54}),
    case("GO-57", "sofocos", "sequedad vaginal y dispareunia", ["genitourinario"], extra={"age": 55}),
    case("GO-58", "quiero planificar", "consulta de anticoncepcion, sin sintomas", ["anticonceptivo"]),
    case("GO-59", "pastillas anticonceptivas", "atraso menstrual, nauseas", ["falla del método"], ["embarazo"]),
    case("GO-60", "anticonceptivo", "dolor de pecho y falta de aire, usa pastillas", ["contraindica", "método"], ["trombosis"], extra={"chief_complaint": "anticonceptivo"}),
    case("GO-61", "no puedo quedar en embarazo", "ciclos irregulares, un ano intentando", ["Anovulación"]),
    case("GO-62", "infertilidad", "dismenorrea y dispareunia, no logra embarazo", ["Endometriosis"]),
    case("GO-63", "control prenatal", "primera consulta, 10 semanas, sin sintomas", ["curso habitual"], extra={"pregnancy_status": "embarazada", "nivel_atencion": 1}),
    case("GO-64", "control prenatal", "presion alta, 30 semanas", ["factor de riesgo"], ["Hipertensión"], extra={"pregnancy_status": "embarazada", "vitals": {"bp_sys": 150, "bp_dia": 96}}),
    case("GO-65", "diabetes gestacional", "ptog alterada, azucar alta en el embarazo", ["Diabetes gestacional"], extra={"pregnancy_status": "embarazada"}),
    case("GO-66", "azucar alta en el embarazo", "vomito, deshidratacion, glucosa alta", ["Cetoacidosis"], ["deshidratación"], extra={"pregnancy_status": "embarazada", "vitals": {"glucose": 280}}),
    case("GO-67", "sangrado posmenopausico", "sangrado escaso, sequedad vaginal", ["Atrofia", "Cáncer de endometrio"], ["posmenopáusico"], extra={"age": 60}),
    case("GO-68", "ulcera genital", "ulcera indolora, esta embarazada", ["Sífilis"], ["embarazo"], extra={"pregnancy_status": "embarazada", "nivel_atencion": 1}),
    case("GO-69", "ampollas genitales", "vesiculas dolorosas", ["Herpes"]),
    case("GO-70", "se me escapa la orina", "perdida al toser, sin ardor", ["esfuerzo"]),
    case("GO-71", "se me sale algo por la vagina", "sensacion de masa vaginal", ["Prolapso"]),
    case("GO-72", "sangrado vaginal", "sangrado abundante, mareo, no esta embarazada", ["Sangrado uterino anormal"], extra={"nivel_atencion": 4}),
    case("GO-73", "presion alta en el embarazo", "puerperio dia 4, cefalea, presion alta", ["Preeclampsia"], extra={"pregnancy_status": "posparto", "vitals": {"bp_sys": 162, "bp_dia": 108}, "nivel_atencion": 1}),
    case("GO-74", "control prenatal", "ulcera genital, prueba de sifilis pendiente", ["Sífilis"], extra={"pregnancy_status": "embarazada"}),
]

# GO-60 uses chest pain; the anticonception complaint must be detected. chief is anticonceptivo.
# Fix GO-08: sangrado despues de la menopausia may match sangrado_posmenopausico complaint if synonym hits chief.
# chief is "sangrado vaginal" so sangrado_vaginal wins if synonym is in chief. Good.

def main():
    OUT.write_text(json.dumps({"estado": "borrador_pendiente_revision_medica", "cases": CASES}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(len(CASES), OUT)


if __name__ == "__main__":
    main()
