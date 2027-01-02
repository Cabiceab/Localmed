"""Fórmulas deterministas de Medicina Interna. Borrador pendiente de revisión médica."""
from __future__ import annotations

import math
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


def _need(inputs: dict[str, Any], keys: list[str]) -> list[str]:
    return [key for key in keys if inputs.get(key) in (None, "")]


def anion_gap(inputs: dict[str, Any]):
    missing = _need(inputs, ["sodium", "chloride", "bicarbonate"])
    if missing:
        return None, [], missing
    na, cl, hco3 = _num(inputs["sodium"]), _num(inputs["chloride"]), _num(inputs["bicarbonate"])
    if None in (na, cl, hco3):
        return None, [], ["sodium", "chloride", "bicarbonate"]
    gap = na - (cl + hco3)
    albumin = _num(inputs.get("albumin_g_dl"))
    details = [{"label": "Brecha aniónica Na-(Cl+HCO3)", "points": round(gap, 1), "matched": True}]
    if albumin is not None:
        corrected = gap + 2.5 * (4.0 - albumin)
        details.append({"label": "Brecha corregida por albúmina", "points": round(corrected, 1), "matched": True})
        gap = corrected
    return round(gap, 1), details, []


def corrected_sodium(inputs: dict[str, Any]):
    missing = _need(inputs, ["sodium", "glucose_mg_dl"])
    if missing:
        return None, [], missing
    na, glucose = _num(inputs["sodium"]), _num(inputs["glucose_mg_dl"])
    if None in (na, glucose):
        return None, [], ["sodium", "glucose_mg_dl"]
    # Katz: +1.6 mEq/L por cada 100 mg/dL de glucosa por encima de 100.
    corrected = na + 1.6 * ((glucose - 100.0) / 100.0)
    return round(corrected, 1), [{"label": "Sodio corregido (Katz 1.6)", "points": round(corrected, 1), "matched": True}], []


def corrected_calcium(inputs: dict[str, Any]):
    missing = _need(inputs, ["calcium_mg_dl", "albumin_g_dl"])
    if missing:
        return None, [], missing
    ca, alb = _num(inputs["calcium_mg_dl"]), _num(inputs["albumin_g_dl"])
    if None in (ca, alb):
        return None, [], ["calcium_mg_dl", "albumin_g_dl"]
    corrected = ca + 0.8 * (4.0 - alb)
    return round(corrected, 2), [{"label": "Calcio corregido", "points": round(corrected, 2), "matched": True}], []


def fena(inputs: dict[str, Any]):
    missing = _need(inputs, ["urine_na", "plasma_na", "urine_cr", "plasma_cr"])
    if missing:
        return None, [], missing
    una, pna, ucr, pcr = (_num(inputs[k]) for k in ("urine_na", "plasma_na", "urine_cr", "plasma_cr"))
    if None in (una, pna, ucr, pcr) or pna == 0 or ucr == 0:
        return None, [], ["datos incompletos o denominador cero"]
    value = (una * pcr) / (pna * ucr) * 100.0
    return round(value, 2), [{"label": "FENa %", "points": round(value, 2), "matched": True}], []


def fib4(inputs: dict[str, Any]):
    missing = _need(inputs, ["age", "ast", "alt", "platelets"])
    if missing:
        return None, [], missing
    age, ast, alt, platelets = (_num(inputs[k]) for k in ("age", "ast", "alt", "platelets"))
    if None in (age, ast, alt, platelets) or alt <= 0 or platelets <= 0:
        return None, [], ["datos incompletos"]
    # Plaquetas en 10^9/L.
    value = (age * ast) / (platelets * math.sqrt(alt))
    return round(value, 2), [{"label": "FIB-4", "points": round(value, 2), "matched": True}], []


def apri(inputs: dict[str, Any]):
    missing = _need(inputs, ["ast", "platelets"])
    if missing:
        return None, [], missing
    ast, platelets = _num(inputs["ast"]), _num(inputs["platelets"])
    uln = _num(inputs.get("ast_uln")) or 40.0
    if None in (ast, platelets) or platelets <= 0 or uln <= 0:
        return None, [], ["datos incompletos"]
    value = ((ast / uln) / platelets) * 100.0
    return round(value, 2), [{"label": "APRI", "points": round(value, 2), "matched": True}], []


def maddrey(inputs: dict[str, Any]):
    missing = _need(inputs, ["pt_patient", "pt_control", "bilirubin_mg_dl"])
    if missing:
        return None, [], missing
    pt, control, bili = (_num(inputs[k]) for k in ("pt_patient", "pt_control", "bilirubin_mg_dl"))
    if None in (pt, control, bili):
        return None, [], ["datos incompletos"]
    value = 4.6 * (pt - control) + bili
    return round(value, 1), [{"label": "Función discriminante de Maddrey", "points": round(value, 1), "matched": True}], []


def cockcroft_gault(inputs: dict[str, Any]):
    missing = _need(inputs, ["age", "weight_kg", "creatinine_mg_dl", "sex"])
    if missing:
        return None, [], missing
    age, weight, scr = _num(inputs["age"]), _num(inputs["weight_kg"]), _num(inputs["creatinine_mg_dl"])
    sex = str(inputs.get("sex") or "").upper()
    if None in (age, weight, scr) or scr <= 0 or sex not in {"M", "F"}:
        return None, [], ["datos incompletos"]
    value = ((140.0 - age) * weight) / (72.0 * scr)
    if sex == "F":
        value *= 0.85
    return round(value, 1), [{"label": "Depuración Cockcroft-Gault mL/min", "points": round(value, 1), "matched": True}], []


def winter(inputs: dict[str, Any]):
    missing = _need(inputs, ["bicarbonate"])
    if missing:
        return None, [], missing
    hco3 = _num(inputs["bicarbonate"])
    if hco3 is None:
        return None, [], ["bicarbonate"]
    expected = 1.5 * hco3 + 8.0
    details = [
        {"label": "PaCO2 esperada", "points": round(expected, 1), "matched": True},
        {"label": "Límite inferior", "points": round(expected - 2.0, 1), "matched": True},
        {"label": "Límite superior", "points": round(expected + 2.0, 1), "matched": True},
    ]
    measured = _num(inputs.get("paco2"))
    if measured is not None:
        details.append({"label": "PaCO2 medida", "points": measured, "matched": True})
    return round(expected, 1), details, []


def kdigo_aki(inputs: dict[str, Any]):
    """Estadio KDIGO 2012. El borrador AKI/AKD 2026-2027 no se usa como criterio final."""
    scr = _num(inputs.get("creatinine_mg_dl"))
    baseline = _num(inputs.get("baseline_creatinine_mg_dl"))
    rise48 = _num(inputs.get("creatinine_rise_48h"))
    urine = _num(inputs.get("urine_ml_kg_h"))
    urine_hours = _num(inputs.get("oliguria_hours"))
    if scr is None and rise48 is None and urine is None:
        return None, [], ["creatinina o diuresis"]
    stage = 0
    details = []
    if rise48 is not None and rise48 >= 0.3:
        stage = max(stage, 1)
        details.append({"label": "Aumento ≥ 0.3 mg/dL en 48 h", "points": 1, "matched": True})
    if scr is not None and baseline is not None and baseline > 0:
        ratio = scr / baseline
        details.append({"label": "Razón creatinina/basal", "points": round(ratio, 2), "matched": ratio >= 1.5})
        if ratio >= 3.0 or scr >= 4.0:
            stage = max(stage, 3)
        elif ratio >= 2.0:
            stage = max(stage, 2)
        elif ratio >= 1.5:
            stage = max(stage, 1)
    if _truthy(inputs.get("kidney_replacement")):
        stage = 3
        details.append({"label": "Terapia de reemplazo renal", "points": 3, "matched": True})
    if urine is not None and urine_hours is not None:
        if urine < 0.3 and urine_hours >= 24:
            stage = max(stage, 3)
        elif urine < 0.5 and urine_hours >= 12:
            stage = max(stage, 2)
        elif urine < 0.5 and urine_hours >= 6:
            stage = max(stage, 1)
        details.append({"label": "Diuresis mL/kg/h", "points": urine, "matched": urine < 0.5})
    if stage == 0 and scr is None and urine is None:
        return None, [], ["datos insuficientes para estadificar"]
    return float(stage), details or [{"label": "Sin criterio de LRA", "points": 0, "matched": False}], []


def light_criteria(inputs: dict[str, Any]):
    missing = _need(inputs, ["pleural_protein", "serum_protein", "pleural_ldh", "serum_ldh"])
    if missing:
        return None, [], missing
    pp, sp, pldh, sldh = (_num(inputs[k]) for k in ("pleural_protein", "serum_protein", "pleural_ldh", "serum_ldh"))
    uln = _num(inputs.get("serum_ldh_uln")) or sldh
    if None in (pp, sp, pldh, sldh) or sp == 0 or sldh == 0:
        return None, [], ["datos incompletos"]
    exudate = (pp / sp) > 0.5 or (pldh / sldh) > 0.6 or (uln is not None and pldh > (2.0 / 3.0) * uln)
    label = "exudado" if exudate else "trasudado"
    details = [
        {"label": "Proteína pleural/sérica", "points": round(pp / sp, 2), "matched": (pp / sp) > 0.5},
        {"label": "LDH pleural/sérica", "points": round(pldh / sldh, 2), "matched": (pldh / sldh) > 0.6},
        {"label": label, "points": 1 if exudate else 0, "matched": exudate},
    ]
    return label, details, []


def sofa(inputs: dict[str, Any]):
    needed = ["pao2_fio2", "platelets", "bilirubin_mg_dl", "map_mmhg", "glasgow", "creatinine_mg_dl"]
    missing = _need(inputs, needed)
    if missing:
        return None, [], missing
    pf, plt, bili, mapa, gcs, scr = (_num(inputs[k]) for k in needed)
    if None in (pf, plt, bili, mapa, gcs, scr):
        return None, [], needed
    resp = 0 if pf >= 400 else 1 if pf >= 300 else 2 if pf >= 200 else 3 if pf >= 100 else 4
    coag = 0 if plt >= 150 else 1 if plt >= 100 else 2 if plt >= 50 else 3 if plt >= 20 else 4
    liver = 0 if bili < 1.2 else 1 if bili < 2.0 else 2 if bili < 6.0 else 3 if bili < 12.0 else 4
    if _truthy(inputs.get("high_vasopressor")):
        cv = 4
    elif _truthy(inputs.get("low_vasopressor")):
        cv = 3
    elif _truthy(inputs.get("dopamine_or_dobutamine")):
        cv = 2
    elif mapa < 70:
        cv = 1
    else:
        cv = 0
    cns = 0 if gcs >= 15 else 1 if gcs >= 13 else 2 if gcs >= 10 else 3 if gcs >= 6 else 4
    renal = 0 if scr < 1.2 else 1 if scr < 2.0 else 2 if scr < 3.5 else 3 if scr < 5.0 else 4
    parts = [("Respiratorio", resp), ("Coagulación", coag), ("Hígado", liver), ("Cardiovascular", cv), ("SNC", cns), ("Renal", renal)]
    score = float(sum(p for _, p in parts))
    return score, [{"label": a, "points": b, "matched": b > 0} for a, b in parts], []


MI_FORMULAS = {
    "anion_gap": anion_gap,
    "corrected_sodium": corrected_sodium,
    "corrected_calcium": corrected_calcium,
    "fena": fena,
    "fib4": fib4,
    "apri": apri,
    "maddrey": maddrey,
    "cockcroft_gault": cockcroft_gault,
    "winter": winter,
    "kdigo_aki": kdigo_aki,
    "light_criteria": light_criteria,
    "sofa": sofa,
}
