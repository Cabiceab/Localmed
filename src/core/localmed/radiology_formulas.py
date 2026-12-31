"""Fórmulas de escalas de imagen y reglas de decisión radiológica.

Los umbrales se tomaron de las publicaciones citadas en cada JSON del módulo.
Si falta un dato, la escala queda incompleta. Pendiente de revisión médica.
"""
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


def _need(inputs: dict[str, Any], keys: list[str]) -> list[str]:
    return [k for k in keys if inputs.get(k) in (None, "")]


def canadian_ct_head(inputs: dict[str, Any]):
    missing = _need(inputs, ["age", "gcs"])
    if missing:
        return None, [], missing
    age = _num(inputs.get("age"))
    gcs = _num(inputs.get("gcs"))
    details = []
    reasons = []
    if age is not None and age < 16:
        return "no_aplicable", [{"label": "La regla canadiense no aplica a menores de 16 años.", "points": 0, "matched": True}], []
    if gcs is not None and gcs < 13:
        return "no_aplicable", [{"label": "La regla canadiense no aplica si el Glasgow es menor de 13.", "points": 0, "matched": True}], []
    if _truthy(inputs.get("anticoagulant_or_bleeding")):
        reasons.append("anticoagulación o coagulopatía: la regla original no aplica")
    if _truthy(inputs.get("obvious_open_fracture")):
        reasons.append("fractura abierta evidente: la regla no aplica")
    if reasons:
        return "no_aplicable", [{"label": "; ".join(reasons), "points": 0, "matched": True}], []
    high = []
    if gcs is not None and gcs < 15:
        high.append("Glasgow < 15 a las 2 horas")
    if _truthy(inputs.get("suspected_open_or_depressed_fracture")):
        high.append("sospecha de fractura abierta o deprimida")
    if _truthy(inputs.get("basal_skull_fracture_sign")):
        high.append("signo de fractura de base de cráneo")
    if _truthy(inputs.get("vomiting_two_or_more")):
        high.append("vómito en 2 o más ocasiones")
    if age is not None and age >= 65:
        high.append("edad ≥ 65 años")
    medium = []
    if _truthy(inputs.get("amnesia_before_impact_30min")):
        medium.append("amnesia retrógrada ≥ 30 minutos")
    if _truthy(inputs.get("dangerous_mechanism")):
        medium.append("mecanismo peligroso")
    if high:
        details.append({"label": "Alto riesgo: " + "; ".join(high), "points": len(high), "matched": True})
        return "tc_indicada_alto_riesgo", details, []
    if medium:
        details.append({"label": "Riesgo medio: " + "; ".join(medium), "points": len(medium), "matched": True})
        return "tc_indicada_riesgo_medio", details, []
    details.append({"label": "Sin criterios de alto ni de medio riesgo de la regla canadiense.", "points": 0, "matched": True})
    return "tc_no_indicada_por_regla", details, []


def pecarn_head(inputs: dict[str, Any]):
    missing = _need(inputs, ["age_years"])
    if missing:
        return None, [], missing
    age = _num(inputs.get("age_years"))
    if age is None or age >= 18:
        return "no_aplicable", [{"label": "PECARN se derivó en menores de 18 años.", "points": 0, "matched": True}], []
    gcs = _num(inputs.get("gcs"))
    if gcs is not None and gcs < 14:
        return "no_aplicable", [{"label": "PECARN aplica a Glasgow 14–15.", "points": 0, "matched": True}], []
    high = []
    if _truthy(inputs.get("altered_mental_status")) or (gcs is not None and gcs <= 14):
        high.append("alteración del estado mental o Glasgow ≤ 14")
    if age < 2 and _truthy(inputs.get("palpable_skull_fracture")):
        high.append("fractura de cráneo palpable")
    if age >= 2 and _truthy(inputs.get("basilar_skull_fracture_sign")):
        high.append("signos de fractura de base de cráneo")
    if high:
        return "riesgo_alto_tc", [{"label": "Alto riesgo PECARN: " + "; ".join(high), "points": len(high), "matched": True}], []
    mid = []
    if age < 2:
        if _truthy(inputs.get("nonfrontal_scalp_hematoma")):
            mid.append("hematoma occipital, parietal o temporal")
        if _truthy(inputs.get("loc_5s_or_more")):
            mid.append("pérdida de conciencia ≥ 5 segundos")
        if _truthy(inputs.get("not_acting_normally")):
            mid.append("no actúa normalmente según el cuidador")
        if _truthy(inputs.get("severe_mechanism")):
            mid.append("mecanismo grave")
    else:
        if _truthy(inputs.get("any_loc")):
            mid.append("cualquier pérdida de conciencia")
        if _truthy(inputs.get("vomiting")):
            mid.append("vómito")
        if _truthy(inputs.get("severe_headache")):
            mid.append("cefalea intensa")
        if _truthy(inputs.get("severe_mechanism")):
            mid.append("mecanismo grave")
    if mid:
        return "riesgo_intermedio", [{"label": "Riesgo intermedio PECARN: " + "; ".join(mid) + ". Observación frente a TC según evolución y preferencia.", "points": len(mid), "matched": True}], []
    return "riesgo_muy_bajo", [{"label": "Ningún predictor PECARN: riesgo muy bajo de lesión cerebral clínicamente importante.", "points": 0, "matched": True}], []


def nexus_cspine(inputs: dict[str, Any]):
    keys = ["midline_tenderness", "focal_deficit", "altered_alertness", "intoxication", "distracting_injury"]
    missing = _need(inputs, keys)
    if missing:
        return None, [], missing
    failed = [k for k in keys if _truthy(inputs.get(k))]
    if failed:
        return "imagen_indicada", [{"label": "No cumple los 5 criterios NEXUS de bajo riesgo.", "points": len(failed), "matched": True}], []
    return "bajo_riesgo_sin_imagen", [{"label": "Cumple los 5 criterios NEXUS: imagen cervical no necesaria por la regla.", "points": 0, "matched": True}], []


def canadian_cspine(inputs: dict[str, Any]):
    missing = _need(inputs, ["age", "gcs"])
    if missing:
        return None, [], missing
    age = _num(inputs.get("age"))
    gcs = _num(inputs.get("gcs"))
    if gcs is not None and gcs < 15:
        return "no_aplicable", [{"label": "La regla canadiense de columna exige Glasgow 15.", "points": 0, "matched": True}], []
    if age is not None and age < 16:
        return "no_aplicable", [{"label": "La regla canadiense de columna no aplica a menores de 16 años.", "points": 0, "matched": True}], []
    high = []
    if age is not None and age >= 65:
        high.append("edad ≥ 65 años")
    if _truthy(inputs.get("dangerous_mechanism")):
        high.append("mecanismo peligroso")
    if _truthy(inputs.get("extremity_paresthesias")):
        high.append("parestesias en extremidades")
    if high:
        return "imagen_indicada", [{"label": "Factor de alto riesgo: " + "; ".join(high), "points": len(high), "matched": True}], []
    low = any(_truthy(inputs.get(k)) for k in (
        "simple_rear_end_mvc", "sitting_in_ed", "ambulatory_any_time", "delayed_neck_pain", "no_midline_tenderness",
    ))
    if not low:
        return "imagen_indicada", [{"label": "Sin factor de bajo riesgo que permita valorar la rotación.", "points": 0, "matched": True}], []
    if inputs.get("rotates_45_both_sides") in (None, ""):
        return None, [], ["rotates_45_both_sides"]
    if _truthy(inputs.get("rotates_45_both_sides")):
        return "sin_imagen", [{"label": "Rota 45° a ambos lados: radiografía no indicada por la regla.", "points": 0, "matched": True}], []
    return "imagen_indicada", [{"label": "No rota 45° a ambos lados: imagen indicada.", "points": 1, "matched": True}], []


def ottawa_ankle(inputs: dict[str, Any]):
    ankle = False
    foot = False
    details = []
    if _truthy(inputs.get("malleolar_zone_pain")) and (
        _truthy(inputs.get("lateral_malleolus_tenderness"))
        or _truthy(inputs.get("medial_malleolus_tenderness"))
        or _truthy(inputs.get("cannot_bear_weight_four_steps"))
    ):
        ankle = True
        details.append({"label": "Criterio de Ottawa para serie de tobillo.", "points": 1, "matched": True})
    if _truthy(inputs.get("midfoot_zone_pain")) and (
        _truthy(inputs.get("base_fifth_metatarsal_tenderness"))
        or _truthy(inputs.get("navicular_tenderness"))
        or _truthy(inputs.get("cannot_bear_weight_four_steps"))
    ):
        foot = True
        details.append({"label": "Criterio de Ottawa para serie de pie.", "points": 1, "matched": True})
    if not details:
        details.append({"label": "No cumple criterios de Ottawa para radiografía de tobillo ni de pie.", "points": 0, "matched": True})
        return "sin_radiografia", details, []
    if ankle and foot:
        return "rx_tobillo_y_pie", details, []
    if ankle:
        return "rx_tobillo", details, []
    return "rx_pie", details, []


def aspects_score(inputs: dict[str, Any]):
    regions = ["caudate", "lentiform", "internal_capsule", "insula", "m1", "m2", "m3", "m4", "m5", "m6"]
    missing = _need(inputs, regions)
    if missing:
        return None, [], missing
    involved = [r for r in regions if _truthy(inputs.get(r))]
    score = 10 - len(involved)
    details = [{"label": f"Regiones con cambio isquémico temprano: {len(involved)}. ASPECTS = 10 − regiones afectadas.", "points": score, "matched": True}]
    return score, details, []


def fleischner_2017(inputs: dict[str, Any]):
    missing = _need(inputs, ["nodule_type", "mean_diameter_mm", "risk"])
    if missing:
        return None, [], missing
    if _truthy(inputs.get("screening")) or _truthy(inputs.get("immunocompromised")) or _truthy(inputs.get("known_cancer")):
        return "no_aplicable", [{"label": "Fleischner 2017 no aplica a cribado, inmunosupresión ni cáncer conocido.", "points": 0, "matched": True}], []
    ntype = str(inputs.get("nodule_type") or "").strip().lower()
    size = _num(inputs.get("mean_diameter_mm"))
    risk = str(inputs.get("risk") or "").strip().lower()
    multiple = _truthy(inputs.get("multiple"))
    if size is None or ntype not in {"solid", "ground_glass", "part_solid"} or risk not in {"low", "high"}:
        return None, [], ["Tipo de nódulo, diámetro o riesgo"]
    if ntype == "solid":
        if size < 6:
            rec = "Sin seguimiento rutinario" if risk == "low" else "Seguimiento opcional a los 12 meses si morfología sospechosa o lóbulo superior"
            if multiple and risk == "high":
                rec = "Seguimiento opcional a los 12 meses"
            return "bajo" if risk == "low" and not multiple else "opcional", [{"label": rec, "points": 0, "matched": True}], []
        if size <= 8:
            rec = "TC a los 6–12 meses" + ("; si es múltiple, TC a los 3–6 meses" if multiple else "")
            if risk == "high" or multiple:
                rec += ", luego considerar TC a los 18–24 meses"
            return "seguimiento", [{"label": rec, "points": 0, "matched": True}], []
        rec = "Considerar TC a los 3 meses, PET/TC o muestreo tisular" if not multiple else "TC a los 3–6 meses, luego considerar 18–24 meses"
        return "estudio", [{"label": rec, "points": 0, "matched": True}], []
    # subsolid
    if size < 6:
        rec = "Sin seguimiento rutinario" if not multiple else "TC a los 3–6 meses; si estable, considerar a los 2 y 4 años"
        return "bajo" if not multiple else "seguimiento", [{"label": rec, "points": 0, "matched": True}], []
    if ntype == "ground_glass":
        return "seguimiento", [{"label": "TC a los 6–12 meses para confirmar persistencia; luego cada 2 años hasta 5 años.", "points": 0, "matched": True}], []
    return "seguimiento", [{"label": "TC a los 3–6 meses. Si persiste y el componente sólido sigue < 6 mm, TC anual durante 5 años.", "points": 0, "matched": True}], []


def li_rads_ct_mri(inputs: dict[str, Any]):
    if _truthy(inputs.get("tumor_in_vein")):
        return "LR-TIV", [{"label": "Tumor definido en vena: LR-TIV.", "points": 0, "matched": True}], []
    if _truthy(inputs.get("definitely_benign")):
        return "LR-1", [{"label": "Definitivamente benigno: LR-1.", "points": 0, "matched": True}], []
    if _truthy(inputs.get("probably_benign")):
        return "LR-2", [{"label": "Probablemente benigno: LR-2.", "points": 0, "matched": True}], []
    if _truthy(inputs.get("targetoid_or_not_hcc_specific")):
        return "LR-M", [{"label": "Maligno probable o definido, no específico de HCC: LR-M.", "points": 0, "matched": True}], []
    missing = _need(inputs, ["size_mm", "aphe"])
    if missing:
        return None, [], missing
    size = _num(inputs.get("size_mm"))
    aphe = str(inputs.get("aphe") or "").strip().lower()
    if size is None or aphe not in {"none", "nonrim"}:
        return None, [], ["Tamaño o hiperrealce arterial"]
    features = sum(_truthy(inputs.get(k)) for k in ("washout", "capsule", "threshold_growth"))
    if aphe == "none":
        if size < 20:
            cat = "LR-3" if features <= 1 else "LR-4"
        else:
            cat = "LR-3" if features == 0 else "LR-4"
    else:
        if size < 10:
            cat = "LR-3" if features == 0 else "LR-4"
        elif size < 20:
            if features == 0:
                cat = "LR-3"
            elif features >= 2:
                cat = "LR-5"
            elif _truthy(inputs.get("capsule")) and not _truthy(inputs.get("washout")) and not _truthy(inputs.get("threshold_growth")):
                cat = "LR-4"
            else:
                cat = "LR-5"
        else:
            cat = "LR-4" if features == 0 else "LR-5"
    return cat, [{"label": f"Tabla diagnóstica LI-RADS CT/MRI v2018: {cat}.", "points": 0, "matched": True}], []


def orads_us_category(inputs: dict[str, Any]):
    """Asigna categoría O-RADS US v2022 a partir de descriptores ya caracterizados por el médico."""
    if _truthy(inputs.get("incomplete")):
        return "0", [{"label": "Evaluación incompleta: O-RADS 0.", "points": 0, "matched": True}], []
    if _truthy(inputs.get("normal_ovary")):
        return "1", [{"label": "Ovario normal o quiste fisiológico ≤ 3 cm: O-RADS 1.", "points": 0, "matched": True}], []
    if _truthy(inputs.get("ascites_or_peritoneal_nodules")) or _truthy(inputs.get("irregular_solid")) or _truthy(inputs.get("four_or_more_papillary")):
        return "5", [{"label": "Rasgos de alto riesgo O-RADS 5 (≥ 50 %).", "points": 0, "matched": True}], []
    if _truthy(inputs.get("solid_component")) or _truthy(inputs.get("irregular_multilocular")) or str(inputs.get("color_score") or "") == "4":
        return "4", [{"label": "Riesgo intermedio O-RADS 4 (10 a < 50 %).", "points": 0, "matched": True}], []
    if _truthy(inputs.get("unilocular_irregular")) or (_num(inputs.get("size_cm")) or 0) >= 10:
        return "3", [{"label": "Riesgo bajo O-RADS 3 (1 a < 10 %).", "points": 0, "matched": True}], []
    if _truthy(inputs.get("simple_cyst")) or _truthy(inputs.get("classic_benign")):
        return "2", [{"label": "Casi ciertamente benigno O-RADS 2 (< 1 %).", "points": 0, "matched": True}], []
    return None, [], ["Descriptores O-RADS"]


def contrast_egfr_risk(inputs: dict[str, Any]):
    missing = _need(inputs, ["egfr"])
    if missing:
        return None, [], missing
    egfr = _num(inputs.get("egfr"))
    if egfr is None:
        return None, [], ["eGFR"]
    if _truthy(inputs.get("aki")) or egfr < 30:
        return "alto_riesgo", [{"label": "IRA o eGFR < 30: el contraste yodado intravenoso es una contraindicación relativa. Valorar alternativa y profilaxis con suero si el beneficio supera el riesgo.", "points": 0, "matched": True}], []
    if egfr < 45:
        return "riesgo_limítrofe", [{"label": "eGFR 30–44: el riesgo de lesión renal por contraste intravenoso es incierto. Individualizar.", "points": 0, "matched": True}], []
    return "riesgo_bajo", [{"label": "eGFR ≥ 45 estable: el contraste yodado intravenoso no se considera factor nefrotóxico independiente en la evidencia citada por el manual ACR.", "points": 0, "matched": True}], []


RADIOLOGY_FORMULAS = {
    "canadian_ct_head": canadian_ct_head,
    "pecarn_head": pecarn_head,
    "nexus_cspine": nexus_cspine,
    "canadian_cspine": canadian_cspine,
    "ottawa_ankle": ottawa_ankle,
    "aspects_score": aspects_score,
    "fleischner_2017": fleischner_2017,
    "li_rads_ct_mri": li_rads_ct_mri,
    "orads_us_category": orads_us_category,
    "contrast_egfr_risk": contrast_egfr_risk,
}
