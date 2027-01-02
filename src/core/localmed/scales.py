"""Escalas clínicas deterministas cargadas desde modules/<especialidad>/scales/*.json."""
from __future__ import annotations

import json
import math
from typing import Any

from localmed.imaging_scales import acr_birads, acr_lung_rads, acr_tirads, bosniak_2019, ranson
from localmed.obgyn_formulas import OBGYN_FORMULAS
from localmed.radiology_formulas import RADIOLOGY_FORMULAS
from localmed.paths import modules_dir

DISCLAIMER = (
    "Herramienta de apoyo a la decisión clínica. El puntaje no sustituye el juicio "
    "del médico ni constituye una orden o un diagnóstico autónomo."
)


def load_scale_defs(module_id: str | None = None) -> list[dict[str, Any]]:
    roots = [modules_dir() / module_id] if module_id else sorted(p for p in modules_dir().iterdir() if p.is_dir())
    found: list[dict[str, Any]] = []
    for root in roots:
        folder = root / "scales"
        if not folder.is_dir():
            continue
        for path in sorted(folder.glob("*.json")):
            data = json.loads(path.read_text(encoding="utf-8"))
            data.setdefault("module_id", root.name)
            found.append(data)
    return found


def get_scale(scale_id: str) -> dict[str, Any] | None:
    for item in load_scale_defs():
        if item.get("id") == scale_id:
            return item
    return None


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


def _match(rule: dict[str, Any], inputs: dict[str, Any]) -> bool:
    if "all" in rule:
        return all(_match(item, inputs) for item in rule["all"])
    if "any" in rule:
        return any(_match(item, inputs) for item in rule["any"])
    field = rule.get("field")
    actual = inputs.get(field) if field else None
    op = rule.get("op", "eq")
    expected = rule.get("value")
    if op == "truthy":
        return _truthy(actual)
    if op == "not_true":
        return not _truthy(actual)
    if actual in (None, ""):
        return False
    if op in {"eq", "neq"}:
        result = str(actual).lower() == str(expected).lower()
        return result if op == "eq" else not result
    left, right = _num(actual), _num(expected)
    if left is None or right is None:
        return False
    return {"gt": left > right, "gte": left >= right, "lt": left < right, "lte": left <= right}.get(op, False)


def _missing(defn: dict[str, Any], inputs: dict[str, Any]) -> list[str]:
    missing = []
    for group in defn.get("required_any") or []:
        if not any(inputs.get(key) not in (None, "") for key in group.get("fields") or []):
            missing.append(group.get("label") or ", ".join(group.get("fields") or []))
    for field in defn.get("inputs") or []:
        if field.get("required") and inputs.get(field["id"]) in (None, ""):
            missing.append(field.get("label") or field["id"])
    return missing


def _band(defn: dict[str, Any], score: Any) -> dict[str, Any]:
    if isinstance(score, str):
        key = score.replace(" E", "")
        if defn.get("formula") == "clavien_dindo":
            key = key.rstrip("d")
        if defn.get("formula") == "acr_lung_rads" and key.endswith("S") and key != "S":
            key = key[:-1]
        if defn.get("formula") == "ranson" and str(score).startswith("ingreso"):
            for band in defn.get("bands") or []:
                if str(band.get("id")) == "admission":
                    return band
        for band in defn.get("bands") or []:
            if str(band.get("id")) == key or key == str(band.get("label")):
                return band
        return {}
    if score is None:
        return {}
    value = float(score)
    for band in defn.get("bands") or []:
        low, high = band.get("min"), band.get("max")
        if low is not None and value < float(low):
            continue
        if high is not None and value > float(high):
            continue
        return band
    return {}


def _sum_score(defn: dict[str, Any], inputs: dict[str, Any]) -> tuple[float, list[dict[str, Any]]]:
    total = 0.0
    details = []
    for rule in defn.get("rules") or []:
        hit = _match(rule.get("when") or rule, inputs)
        points = float(rule.get("points") or 0)
        if hit:
            total += points
        details.append({"id": rule.get("id"), "label": rule.get("label"), "points": points if hit else 0, "matched": hit})
    return total, details


def _news2(inputs: dict[str, Any]):
    needed = ["respiratory_rate", "spo2", "systolic_bp", "pulse", "temperature_c", "consciousness"]
    missing = [key for key in needed if inputs.get(key) in (None, "")]
    if missing:
        return None, [], missing
    rr, spo2, sbp, pulse, temp = (_num(inputs[k]) for k in ("respiratory_rate", "spo2", "systolic_bp", "pulse", "temperature_c"))
    if None in (rr, spo2, sbp, pulse, temp):
        return None, [], needed
    scale2 = _truthy(inputs.get("spo2_scale2"))
    on_oxygen = _truthy(inputs.get("on_oxygen"))
    consciousness = str(inputs.get("consciousness") or "").strip().lower()

    def band(value, cuts):
        for pred, pts in cuts:
            if pred(value):
                return pts
        return 0

    rr_pts = band(rr, [(lambda v: v <= 8, 3), (lambda v: v <= 11, 1), (lambda v: v <= 20, 0), (lambda v: v <= 24, 2), (lambda v: True, 3)])
    if scale2:
        if spo2 <= 83:
            spo2_pts = 3
        elif spo2 <= 85:
            spo2_pts = 2
        elif spo2 <= 87:
            spo2_pts = 1
        elif spo2 <= 92 or not on_oxygen:
            spo2_pts = 0
        elif spo2 <= 94:
            spo2_pts = 1
        elif spo2 <= 96:
            spo2_pts = 2
        else:
            spo2_pts = 3
    else:
        spo2_pts = band(spo2, [(lambda v: v <= 91, 3), (lambda v: v <= 93, 2), (lambda v: v <= 95, 1), (lambda v: True, 0)])
    parts = [
        ("Frecuencia respiratoria", rr_pts),
        ("SpO2", spo2_pts),
        ("Aire u oxígeno", 2 if on_oxygen else 0),
        ("Presión sistólica", band(sbp, [(lambda v: v <= 90, 3), (lambda v: v <= 100, 2), (lambda v: v <= 110, 1), (lambda v: v <= 219, 0), (lambda v: True, 3)])),
        ("Pulso", band(pulse, [(lambda v: v <= 40, 3), (lambda v: v <= 50, 1), (lambda v: v <= 90, 0), (lambda v: v <= 110, 1), (lambda v: v <= 130, 2), (lambda v: True, 3)])),
        ("Conciencia", 0 if consciousness in {"alerta", "alert", "a"} else 3),
        ("Temperatura", band(temp, [(lambda v: v <= 35.0, 3), (lambda v: v <= 36.0, 1), (lambda v: v <= 38.0, 0), (lambda v: v <= 39.0, 1), (lambda v: True, 2)])),
    ]
    details = [{"label": label, "points": pts, "matched": pts > 0} for label, pts in parts]
    score = float(sum(pts for _, pts in parts))
    details.append({"label": "Parámetro único en 3", "points": 0, "matched": any(pts == 3 for label, pts in parts if label != "Aire u oxígeno"), "single_three": any(pts == 3 for label, pts in parts if label != "Aire u oxígeno")})
    return score, details, []


def _gbs(inputs):
    missing = [label for key, label in (("bun_mg_dl", "BUN"), ("hemoglobin_g_dl", "Hemoglobina"), ("sex", "Sexo"), ("systolic_bp", "PA sistólica"), ("pulse", "Pulso")) if inputs.get(key) in (None, "")]
    if missing:
        return None, [], missing
    bun, hb, sbp, pulse = _num(inputs["bun_mg_dl"]), _num(inputs["hemoglobin_g_dl"]), _num(inputs["systolic_bp"]), _num(inputs["pulse"])
    sex = str(inputs.get("sex") or "").upper()
    if None in (bun, hb, sbp, pulse) or sex not in {"M", "F"}:
        return None, [], ["datos incompletos"]
    bun_pts = 0 if bun < 18.2 else 2 if bun < 22.4 else 3 if bun < 28 else 4 if bun < 70 else 6
    hb_pts = (0 if hb >= 13 else 1 if hb >= 12 else 3 if hb >= 10 else 6) if sex == "M" else (0 if hb >= 12 else 1 if hb >= 10 else 6)
    sbp_pts = 0 if sbp >= 110 else 1 if sbp >= 100 else 2 if sbp >= 90 else 3
    extras = [("BUN", bun_pts), ("Hemoglobina", hb_pts), ("PA sistólica", sbp_pts), ("Pulso ≥ 100", 1 if pulse >= 100 else 0), ("Melena", 1 if _truthy(inputs.get("melena")) else 0), ("Síncope", 2 if _truthy(inputs.get("syncope")) else 0), ("Hepatopatía", 2 if _truthy(inputs.get("liver_disease")) else 0), ("Insuficiencia cardíaca", 2 if _truthy(inputs.get("heart_failure")) else 0)]
    return float(sum(p for _, p in extras)), [{"label": a, "points": b, "matched": b > 0} for a, b in extras], []


def _child_pugh(inputs):
    needed = ["bilirubin_mg_dl", "albumin_g_dl", "inr", "ascites", "encephalopathy"]
    missing = [k for k in needed if inputs.get(k) in (None, "")]
    if missing:
        return None, [], missing
    bili, alb, inr = _num(inputs["bilirubin_mg_dl"]), _num(inputs["albumin_g_dl"]), _num(inputs["inr"])
    if None in (bili, alb, inr):
        return None, [], needed
    pts = [
        1 if bili < 2 else 2 if bili <= 3 else 3,
        1 if alb > 3.5 else 2 if alb >= 2.8 else 3,
        1 if inr < 1.7 else 2 if inr <= 2.3 else 3,
        1 if str(inputs["ascites"]).lower() in {"none", "ausente", "no"} else 2 if str(inputs["ascites"]).lower() in {"mild", "leve"} else 3,
        1 if str(inputs["encephalopathy"]).lower() in {"none", "ausente", "0", "no"} else 2 if str(inputs["encephalopathy"]).lower() in {"1-2", "1", "2", "leve"} else 3,
    ]
    labels = ["Bilirrubina", "Albúmina", "INR", "Ascitis", "Encefalopatía"]
    return float(sum(pts)), [{"label": a, "points": b, "matched": True} for a, b in zip(labels, pts)], []


def _meld_na(inputs):
    needed = ["bilirubin_mg_dl", "inr", "creatinine_mg_dl", "sodium_meq_l"]
    missing = [k for k in needed if inputs.get(k) in (None, "")]
    if missing:
        return None, [], missing
    bili, inr, creat, sodium = (_num(inputs[k]) for k in needed)
    if None in (bili, inr, creat, sodium):
        return None, [], needed
    dialysis = _truthy(inputs.get("dialysis_twice_week"))
    bili, inr = max(bili, 1.0), max(inr, 1.0)
    creat = 4.0 if dialysis or creat > 4 else max(creat, 1.0)
    meld_i = round(0.957 * math.log(creat) + 0.378 * math.log(bili) + 1.120 * math.log(inr) + 0.643, 1) * 10
    meld_i = max(6.0, min(40.0, meld_i))
    sodium_c = min(137.0, max(125.0, sodium))
    meld = meld_i + 1.32 * (137 - sodium_c) - (0.033 * meld_i * (137 - sodium_c)) if meld_i > 11 else meld_i
    meld = max(6.0, min(40.0, round(meld)))
    return float(meld), [{"label": "MELD inicial", "points": meld_i, "matched": True}], []


def _ckd_epi(inputs):
    needed = ["creatinine_mg_dl", "age", "sex"]
    missing = [k for k in needed if inputs.get(k) in (None, "")]
    if missing:
        return None, [], missing
    scr, age, sex = _num(inputs["creatinine_mg_dl"]), _num(inputs["age"]), str(inputs.get("sex") or "").upper()
    if scr is None or age is None or sex not in {"M", "F"} or scr <= 0:
        return None, [], needed
    kappa, alpha = (0.7, -0.241) if sex == "F" else (0.9, -0.302)
    ratio = scr / kappa
    egfr = 142 * (min(ratio, 1) ** alpha) * (max(ratio, 1) ** -1.200) * (0.9938 ** age)
    if sex == "F":
        egfr *= 1.012
    egfr = round(egfr, 1)
    return egfr, [{"label": "TFGe CKD-EPI 2021", "points": egfr, "matched": True}], []


def _gcs(inputs):
    needed = ["eye", "verbal", "motor"]
    missing = [k for k in needed if inputs.get(k) in (None, "")]
    if missing:
        return None, [], missing
    eye, verbal, motor = _num(inputs["eye"]), _num(inputs["verbal"]), _num(inputs["motor"])
    if None in (eye, verbal, motor) or not (1 <= eye <= 4 and 1 <= verbal <= 5 and 1 <= motor <= 6):
        return None, [], ["Componentes de Glasgow fuera de rango"]
    return float(eye + verbal + motor), [{"label": "Ocular", "points": eye, "matched": True}, {"label": "Verbal", "points": verbal, "matched": True}, {"label": "Motora", "points": motor, "matched": True}], []


def _tg18_cholangitis(inputs):
    grade3 = ["vasopressors", "altered_consciousness", "respiratory_dysfunction", "creatinine_gt_2", "inr_gt_1_5", "platelets_lt_100k"]
    grade2 = ["wbc_abnormal", "fever_ge_39", "age_ge_75", "bilirubin_ge_5", "hypoalbuminemia"]
    details = [{"label": k, "points": int(_truthy(inputs.get(k))), "matched": _truthy(inputs.get(k))} for k in grade3 + grade2]
    if any(_truthy(inputs.get(k)) for k in grade3):
        return "III", details, []
    if sum(_truthy(inputs.get(k)) for k in grade2) >= 2:
        return "II", details, []
    return "I", details, []


def _tg18_cholecystitis(inputs):
    grade3 = ["cv_dysfunction", "neuro_dysfunction", "resp_dysfunction", "renal_dysfunction", "hepatic_dysfunction", "heme_dysfunction"]
    grade2 = ["wbc_gt_18k", "ruq_mass", "duration_gt_72h", "marked_local_inflammation"]
    details = [{"label": k, "points": int(_truthy(inputs.get(k))), "matched": _truthy(inputs.get(k))} for k in grade3 + grade2]
    if any(_truthy(inputs.get(k)) for k in grade3):
        return "III", details, []
    if any(_truthy(inputs.get(k)) for k in grade2):
        return "II", details, []
    return "I", details, []


def _asa(inputs):
    klass = str(inputs.get("asa_class") or "").strip().upper().replace("ASA", "").strip()
    roman = {"1": "I", "2": "II", "3": "III", "4": "IV", "5": "V", "6": "VI"}.get(klass, klass)
    if roman not in {"I", "II", "III", "IV", "V", "VI"}:
        return None, [], ["Clase ASA"]
    label = f"ASA {roman}" + (" E" if _truthy(inputs.get("emergency")) else "")
    return label, [{"label": label, "points": 0, "matched": True}], []


def _clavien(inputs):
    grade = str(inputs.get("grade") or "").strip().upper()
    if grade not in {"I", "II", "IIIA", "IIIB", "IVA", "IVB", "V"}:
        return None, [], ["Grado Clavien-Dindo"]
    label = grade + ("d" if _truthy(inputs.get("disability_at_discharge")) and grade != "V" else "")
    return label, [{"label": label, "points": 0, "matched": True}], []


FORMULAS = {
    "news2": _news2, "glasgow_blatchford": _gbs, "child_pugh": _child_pugh, "meld_na": _meld_na,
    "ckd_epi_2021": _ckd_epi, "glasgow_coma": _gcs, "tg18_cholangitis": _tg18_cholangitis,
    "tg18_cholecystitis": _tg18_cholecystitis, "asa": _asa, "clavien_dindo": _clavien,
    "acr_tirads": acr_tirads, "acr_birads": acr_birads, "acr_lung_rads": acr_lung_rads,
    "bosniak_2019": bosniak_2019, "ranson": ranson,
}
FORMULAS.update(OBGYN_FORMULAS)
try:
    from localmed.mi_formulas import MI_FORMULAS

    FORMULAS.update(MI_FORMULAS)
except ImportError:
    pass
try:
    from localmed.cirugia_formulas import CIRUGIA_FORMULAS

    FORMULAS.update(CIRUGIA_FORMULAS)
except ImportError:
    pass
FORMULAS.update(RADIOLOGY_FORMULAS)


def compute_scale(scale_id: str, inputs: dict[str, Any] | None = None) -> dict[str, Any]:
    defn = get_scale(scale_id)
    if not defn:
        raise KeyError(f"Escala no encontrada: {scale_id}")
    inputs = dict(inputs or {})
    missing = _missing(defn, inputs)
    details: list[dict[str, Any]] = []
    score: Any = None
    kind = defn.get("kind") or "sum"
    if kind == "sum" and not missing:
        score, details = _sum_score(defn, inputs)
    elif kind == "formula":
        formula = FORMULAS.get(defn.get("formula") or "")
        if not formula:
            raise ValueError(f"Fórmula no soportada: {defn.get('formula')}")
        score, details, formula_missing = formula(inputs)
        missing = list(dict.fromkeys(missing + formula_missing))
        if missing:
            score = None
    band = _band(defn, score) if score is not None else {}
    interpretation = band.get("interpretation") or ("Datos incompletos: no se emite puntaje." if missing else "")
    action = band.get("action") or ""
    severity = band.get("severity") or ("incomplete" if missing else "info")
    if defn.get("formula") == "news2" and isinstance(score, (int, float)) and any(item.get("single_three") for item in details) and score < 5:
        interpretation = (interpretation + " Un parámetro aislado en 3 exige revisión urgente aunque el total sea menor de 5.").strip()
        severity = "high"
    extra = ""
    if defn.get("formula") == "acr_tirads":
        rec = next((item.get("recommendation") for item in details if item.get("recommendation")), "")
        if rec:
            extra = rec
            action = rec
    insert = f"{defn.get('name')}: datos incompletos. {DISCLAIMER}" if score is None else f"{defn.get('name')}: {score}. {interpretation} {action} {extra} Fuente: {defn.get('citation')}. {DISCLAIMER}"
    return {
        "scale_id": defn["id"], "name": defn.get("name"), "module_id": defn.get("module_id"),
        "score": score, "complete": not missing and score is not None, "missing": missing, "details": details,
        "interpretation": interpretation, "action": action, "severity": severity,
        "citation": defn.get("citation"), "source_refs": defn.get("source_refs") or [],
        "disclaimer": defn.get("disclaimer") or DISCLAIMER, "insert_text": insert.strip(),
    }


def public_scale(defn: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in defn.items() if not str(k).startswith("_")}
