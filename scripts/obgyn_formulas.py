"""Fórmulas deterministas del módulo Ginecología y Obstetricia para integrar en src/core/localmed/scales.py.

Uso en Cabiceab/Localmed:
    Importar OBGYN_FORMULAS y registrarlas en FORMULAS dentro de src/core/localmed/scales.py:
        FORMULAS.update(OBGYN_FORMULAS)
"""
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


OBGYN_FORMULAS = {
    "obgyn_shock_index": obgyn_shock_index,
    "obgyn_rmi1": obgyn_rmi1,
}
