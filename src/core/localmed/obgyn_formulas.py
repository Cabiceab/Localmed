"""Fórmulas deterministas del módulo Ginecología y Obstetricia."""
from __future__ import annotations

from typing import Any


def _to_float(value: Any) -> float | None:
    if value in (None, ""):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def obgyn_shock_index(inputs: dict[str, Any]) -> tuple[float | None, list[dict[str, Any]], list[str]]:
    """Índice de Choque Obstétrico = FC / PAS (Nathan et al., BJOG 2015; FIGO PPH 2022)."""
    hr = _to_float(inputs.get("hr"))
    bp_sys = _to_float(inputs.get("bp_sys"))
    missing: list[str] = []
    if hr is None or hr <= 0:
        missing.append("Frecuencia cardíaca materna (lpm)")
    if bp_sys is None or bp_sys <= 0:
        missing.append("Presión arterial sistólica (mmHg)")
    if missing:
        return None, [], missing
    assert hr is not None and bp_sys is not None
    score = round(hr / bp_sys, 2)
    details = [
        {"label": "Frecuencia cardíaca materna (lpm)", "points": hr, "matched": True},
        {"label": "Presión arterial sistólica (mmHg)", "points": bp_sys, "matched": True},
        {"label": "Índice de Choque Obstétrico (FC / PAS)", "points": score, "matched": score >= 0.9},
    ]
    return score, details, []


def obgyn_rmi1(inputs: dict[str, Any]) -> tuple[float | None, list[dict[str, Any]], list[str]]:
    """Índice de Riesgo de Malignidad ovárica RMI 1 = U * M * CA-125 (Jacobs 1990; RCOG GTG 34)."""
    us_raw = _to_float(inputs.get("ultrasound_features_count"))
    meno = str(inputs.get("menopausal_status") or "").strip().lower()
    ca125 = _to_float(inputs.get("ca125_u_ml"))
    missing: list[str] = []
    if us_raw is None or us_raw < 0:
        missing.append("Número de hallazgos ecográficos sospechosos")
    if meno not in {"premenopausal", "postmenopausal", "premenopausica", "posmenopausica"}:
        missing.append("Estado menopáusico")
    if ca125 is None or ca125 < 0:
        missing.append("CA-125 sérico (U/mL)")
    if missing:
        return None, [], missing
    assert us_raw is not None and ca125 is not None
    u_score = 0 if us_raw == 0 else (1 if us_raw == 1 else 3)
    m_score = 3 if meno in {"postmenopausal", "posmenopausica"} else 1
    score = round(float(u_score * m_score) * ca125, 1)
    details = [
        {"label": f"Puntaje ecográfico U ({int(us_raw)} hallazgos)", "points": u_score, "matched": u_score > 0},
        {"label": f"Estado menopáusico M ({meno})", "points": m_score, "matched": m_score == 3},
        {"label": "CA-125 sérico (U/mL)", "points": ca125, "matched": ca125 >= 35},
        {"label": "RMI 1 (U × M × CA-125)", "points": score, "matched": score >= 200},
    ]
    return score, details, []


def obgyn_naegele(inputs: dict[str, Any]) -> tuple[float | None, list[dict[str, Any]], list[str]]:
    """Edad gestacional por regla de Naegele: FPP = FUM + 7 días − 3 meses + 1 año.

    Devuelve días de gestación en la fecha de consulta. La FUM solo es fiable si los
    ciclos son regulares; la ecografía del primer trimestre prevalece si hay discordancia
    (ACOG Committee Opinion 700, 2017, reafirmada).
    """
    from datetime import date, timedelta

    fum_raw = str(inputs.get("fum") or "").strip()
    consulta_raw = str(inputs.get("fecha_consulta") or "").strip()
    missing: list[str] = []
    try:
        fum = date.fromisoformat(fum_raw)
    except ValueError:
        fum = None
        missing.append("Fecha de última menstruación (AAAA-MM-DD)")
    try:
        consulta = date.fromisoformat(consulta_raw) if consulta_raw else date.today()
    except ValueError:
        consulta = None
        missing.append("Fecha de consulta (AAAA-MM-DD)")
    if missing or fum is None or consulta is None:
        return None, [], missing
    if consulta < fum:
        return None, [], ["La fecha de consulta es anterior a la FUM"]
    # Regla de Naegele: FPP = FUM + 7 días, mes − 3, año + 1.
    month = fum.month - 3
    year = fum.year
    if month <= 0:
        month += 12
        year -= 1
    year += 1
    day = fum.day
    # Ajuste si el día no existe en el mes destino (p. ej. 31).
    while True:
        try:
            fpp = date(year, month, day) + timedelta(days=7)
            break
        except ValueError:
            day -= 1
    dias = (consulta - fum).days
    semanas = dias // 7
    resto = dias % 7
    details = [
        {"label": "Días desde la FUM", "points": dias, "matched": True},
        {"label": f"Edad gestacional {semanas}+{resto} semanas", "points": semanas, "matched": True},
        {"label": f"Fecha probable de parto (Naegele): {fpp.isoformat()}", "points": 0, "matched": True},
    ]
    return float(dias), details, []


def obgyn_iota_simple(inputs: dict[str, Any]) -> tuple[str | None, list[dict[str, Any]], list[str]]:
    """Reglas simples IOTA (Timmerman 2008): benigna, maligna o no concluyente.

    B1-B5 sugieren benignidad; M1-M5 sugieren malignidad.
    Solo reglas B → benigna. Solo reglas M → maligna. Ambas o ninguna → no concluyente.
    """
    benign_keys = ["b1", "b2", "b3", "b4", "b5"]
    malign_keys = ["m1", "m2", "m3", "m4", "m5"]
    labels = {
        "b1": "B1 lesión unilocular",
        "b2": "B2 componente sólido < 7 mm",
        "b3": "B3 sombra acústica",
        "b4": "B4 tumor multilocular liso < 100 mm",
        "b5": "B5 sin flujo Doppler",
        "m1": "M1 tumor sólido irregular",
        "m2": "M2 ascitis",
        "m3": "M3 ≥ 4 estructuras papilares",
        "m4": "M4 tumor multilocular sólido irregular ≥ 100 mm",
        "m5": "M5 flujo Doppler muy intenso",
    }

    def truthy(value: Any) -> bool:
        if isinstance(value, bool):
            return value
        return str(value or "").strip().lower() in {"1", "true", "si", "sí", "yes", "on"}

    # Al menos una regla debe estar respondida; si todas faltan, no se clasifica.
    answered = [key for key in benign_keys + malign_keys if inputs.get(key) not in (None, "")]
    if not answered:
        return None, [], ["Reglas ecográficas IOTA (B1–B5 y M1–M5)"]
    b_hits = [key for key in benign_keys if truthy(inputs.get(key))]
    m_hits = [key for key in malign_keys if truthy(inputs.get(key))]
    details = [{"label": labels[key], "points": 1, "matched": True} for key in b_hits + m_hits]
    if b_hits and not m_hits:
        result = "benigna"
    elif m_hits and not b_hits:
        result = "maligna"
    else:
        result = "no_concluyente"
    details.append({"label": f"Clasificación IOTA: {result}", "points": 0, "matched": True})
    return result, details, []


OBGYN_FORMULAS = {
    "obgyn_shock_index": obgyn_shock_index,
    "obgyn_rmi1": obgyn_rmi1,
    "obgyn_naegele": obgyn_naegele,
    "obgyn_iota_simple": obgyn_iota_simple,
}
