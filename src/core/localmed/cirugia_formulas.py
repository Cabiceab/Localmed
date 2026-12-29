"""Fórmulas de escalas de Cirugía General. Borrador pendiente de revisión médica."""
from __future__ import annotations

from typing import Any


def _num(value: Any) -> float | None:
    if value in (None, ""):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _truthy(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    if value in (None, ""):
        return False
    return str(value).strip().lower() in {"1", "true", "si", "sí", "yes", "on"}


def lrinec(inputs: dict[str, Any]):
    needed = ["crp_mg_l", "wbc_10e9", "hemoglobin_g_dl", "sodium_mmol_l", "creatinine_mg_dl", "glucose_mg_dl"]
    missing = [k for k in needed if inputs.get(k) in (None, "")]
    if missing:
        return None, [], missing
    crp, wbc, hb, na, cr, glu = (_num(inputs[k]) for k in needed)
    if None in (crp, wbc, hb, na, cr, glu):
        return None, [], needed
    # Wong 2004: PCR ≥150 = 4 en la tabla publicada (el texto dice >150). Se usa ≥150.
    parts = [
        ("PCR ≥ 150 mg/L", 4 if crp >= 150 else 0),
        ("Leucocitos", 0 if wbc < 15 else 1 if wbc <= 25 else 2),
        ("Hemoglobina", 0 if hb > 13.5 else 1 if hb >= 11 else 2),
        ("Sodio < 135 mmol/L", 2 if na < 135 else 0),
        ("Creatinina > 1,6 mg/dL", 2 if cr > 1.6 else 0),
        ("Glucosa > 180 mg/dL", 1 if glu > 180 else 0),
    ]
    details = [{"label": a, "points": b, "matched": b > 0} for a, b in parts]
    return float(sum(b for _, b in parts)), details, []


def rcri(inputs: dict[str, Any]):
    keys = [
        "high_risk_surgery",
        "ischemic_heart_disease",
        "heart_failure",
        "cerebrovascular_disease",
        "insulin_diabetes",
        "creatinine_gt_2",
    ]
    details = [{"label": k, "points": int(_truthy(inputs.get(k))), "matched": _truthy(inputs.get(k))} for k in keys]
    return float(sum(item["points"] for item in details)), details, []


def pas(inputs: dict[str, Any]):
    # Samuel 2002. Cada ítem 1 punto salvo los dos signos físicos, que valen 2.
    items = [
        ("cough_percussion_hop", 2, "Dolor en FID al toser, percutir o saltar"),
        ("anorexia", 1, "Anorexia"),
        ("fever", 1, "Fiebre"),
        ("nausea_vomiting", 1, "Náuseas o vómito"),
        ("rlq_tenderness", 2, "Dolor a la palpación en FID"),
        ("leukocytosis", 1, "Leucocitos > 10 000"),
        ("neutrophilia", 1, "Neutrófilos absolutos > 7 500"),
        ("migration", 1, "Migración del dolor a FID"),
    ]
    details = []
    total = 0
    for key, points, label in items:
        hit = _truthy(inputs.get(key))
        total += points if hit else 0
        details.append({"label": label, "points": points if hit else 0, "matched": hit})
    return float(total), details, []


def aas(inputs: dict[str, Any]):
    needed = ["sex", "age", "wbc", "neutrophils_pct", "crp", "symptom_hours"]
    missing = [k for k in needed if inputs.get(k) in (None, "")]
    if missing:
        return None, [], missing
    sex = str(inputs.get("sex") or "").upper()
    age, wbc, neut, crp, hours = (_num(inputs[k]) for k in ("age", "wbc", "neutrophils_pct", "crp", "symptom_hours"))
    if sex not in {"M", "F"} or None in (age, wbc, neut, crp, hours):
        return None, [], needed
    score = 0.0
    details = []

    def add(label: str, points: float, hit: bool) -> None:
        nonlocal score
        if hit:
            score += points
        details.append({"label": label, "points": points if hit else 0, "matched": hit})

    add("Dolor en FID", 2, _truthy(inputs.get("rlq_pain")))
    add("Migración del dolor", 2, _truthy(inputs.get("pain_relocation")))
    # Sammalkorpi 2014: dolor a la palpación en FID 3 en hombres y mujeres ≥50; 1 en mujeres de 16–49.
    tender_pts = 1 if sex == "F" and 16 <= age <= 49 else 3
    add("Dolor a la palpación en FID", tender_pts, _truthy(inputs.get("rlq_tenderness")))
    guarding = str(inputs.get("guarding") or "none").lower()
    add("Defensa leve", 2, guarding == "mild")
    add("Defensa moderada o intensa", 4, guarding in {"moderate", "severe"})
    add("Leucocitos ≥ 7,2 y < 10,9", 1, 7.2 <= wbc < 10.9)
    add("Leucocitos ≥ 10,9 y < 14,0", 2, 10.9 <= wbc < 14.0)
    add("Leucocitos ≥ 14,0", 3, wbc >= 14.0)
    add("Neutrófilos ≥ 62 y < 75 %", 2, 62 <= neut < 75)
    add("Neutrófilos ≥ 75 y < 83 %", 3, 75 <= neut < 83)
    add("Neutrófilos ≥ 83 %", 4, neut >= 83)
    if hours < 24:
        add("PCR ≥ 4 y < 11 (síntomas < 24 h)", 2, 4 <= crp < 11)
        add("PCR ≥ 11 y < 25 (síntomas < 24 h)", 3, 11 <= crp < 25)
        add("PCR ≥ 25 y < 83 (síntomas < 24 h)", 5, 25 <= crp < 83)
        add("PCR ≥ 83 (síntomas < 24 h)", 1, crp >= 83)
    else:
        add("PCR ≥ 12 y < 152 (síntomas ≥ 24 h)", 2, 12 <= crp < 152)
        add("PCR ≥ 152 (síntomas ≥ 24 h)", 1, crp >= 152)
    return score, details, []


def oakland(inputs: dict[str, Any]):
    needed = ["age", "sex", "heart_rate", "systolic_bp", "hemoglobin_g_l"]
    missing = [k for k in needed if inputs.get(k) in (None, "")]
    if missing:
        return None, [], missing
    age, hr, sbp, hb = (_num(inputs[k]) for k in ("age", "heart_rate", "systolic_bp", "hemoglobin_g_l"))
    sex = str(inputs.get("sex") or "").upper()
    if None in (age, hr, sbp, hb) or sex not in {"M", "F"}:
        return None, [], needed
    age_pts = 0 if age < 40 else 1 if age < 70 else 2
    hr_pts = 0 if hr < 70 else 1 if hr < 90 else 2 if hr < 110 else 3
    sbp_pts = 5 if sbp < 90 else 4 if sbp < 120 else 3 if sbp < 130 else 2 if sbp < 160 else 0
    hb_pts = 22 if hb < 70 else 17 if hb < 90 else 13 if hb < 110 else 8 if hb < 130 else 4 if hb < 160 else 0
    parts = [
        ("Edad", age_pts),
        ("Sexo masculino", 1 if sex == "M" else 0),
        ("Ingreso previo por hemorragia digestiva baja", 1 if _truthy(inputs.get("previous_lgib")) else 0),
        ("Sangre al tacto rectal", 1 if _truthy(inputs.get("dre_blood")) else 0),
        ("Frecuencia cardíaca", hr_pts),
        ("Presión sistólica", sbp_pts),
        ("Hemoglobina", hb_pts),
    ]
    return float(sum(p for _, p in parts)), [{"label": a, "points": b, "matched": b > 0} for a, b in parts], []


def burn_fluids(inputs: dict[str, Any]):
    needed = ["weight_kg", "tbsa_pct"]
    missing = [k for k in needed if inputs.get(k) in (None, "")]
    if missing:
        return None, [], missing
    weight, tbsa = _num(inputs["weight_kg"]), _num(inputs["tbsa_pct"])
    if weight is None or tbsa is None or weight <= 0 or tbsa < 0:
        return None, [], needed
    # ABA 2023: iniciar 2 mL/kg/%TBSA en adultos con ≥ 20 % SCQ. Parkland 4 mL queda como referencia histórica.
    start = 2.0 * weight * tbsa
    parkland = 4.0 * weight * tbsa
    details = [
        {"label": "Inicio ABA 2 mL/kg/% SCQ en 24 h (mL)", "points": round(start), "matched": True},
        {"label": "Mitad en las primeras 8 h desde la quemadura (mL)", "points": round(start / 2), "matched": True},
        {"label": "Parkland histórico 4 mL/kg/% SCQ (mL), no es el inicio recomendado por ABA 2023", "points": round(parkland), "matched": False},
    ]
    return float(round(start)), details, []


def shock_index(inputs: dict[str, Any]):
    needed = ["heart_rate", "systolic_bp"]
    missing = [k for k in needed if inputs.get(k) in (None, "")]
    if missing:
        return None, [], missing
    hr, sbp = _num(inputs["heart_rate"]), _num(inputs["systolic_bp"])
    if hr is None or sbp is None or sbp <= 0:
        return None, [], needed
    value = round(hr / sbp, 2)
    return value, [{"label": "FC / PAS", "points": value, "matched": True}], []


def _grade_formula(field: str, allowed: set[str]):
    def formula(inputs: dict[str, Any]):
        value = str(inputs.get(field) or "").strip().upper().replace(" ", "")
        if value not in allowed:
            return None, [], [field]
        return value, [{"label": value, "points": 0, "matched": True}], []

    return formula


CIRUGIA_FORMULAS = {
    "lrinec": lrinec,
    "rcri": rcri,
    "pas": pas,
    "aas": aas,
    "oakland": oakland,
    "burn_fluids": burn_fluids,
    "shock_index": shock_index,
    "hinchey": _grade_formula("stage", {"I", "II", "III", "IV"}),
    "atlanta": _grade_formula("severity", {"LEVE", "MODERADA", "GRAVE"}),
    "rutherford": _grade_formula("grade", {"I", "IIA", "IIB", "III"}),
}
