"""Detector de posibles urgencias por el significado del texto.

Las reglas solo reconocen frases previstas. Este detector compara lo escrito con ejemplos de
urgencias y de consultas benignas mediante el modelo local de embeddings, y avisa cuando las
reglas no encontraron nada. Es una señal para revisar al paciente, no un diagnóstico.
Se entrena con tools/train_urgency.py.
"""
from __future__ import annotations

import json
from functools import lru_cache
from typing import Any

import numpy as np

from localmed.paths import repo_root

SCALE = 20.0  # Los vectores varían muy poco entre frases; sin escala la penalización los anula.
FLAG_ID = "RF-SIGNIFICADO"
EMBEDDER: Any | None = None  # Lo asigna la API al iniciar; sin modelo local solo actúan las reglas.


def _path():
    return repo_root() / "knowledge-base" / "clinical" / "detector_urgencias.json"


def case_text(case: dict[str, Any]) -> str:
    parts = [case.get("chief_complaint") or case.get("motivo_consulta"), case.get("history_present_illness") or case.get("enfermedad_actual")]
    return ". ".join(str(part).strip().rstrip(".") for part in parts if part)


def encode(texts: list[str], embedder: Any) -> np.ndarray:
    return np.asarray(embedder.encode(texts, kind="query"), dtype=np.float32)


@lru_cache(maxsize=1)
def load() -> dict[str, Any] | None:
    try:
        data = json.loads(_path().read_text(encoding="utf-8"))
        return {**data, "mean": np.array(data["mean"], dtype=np.float32), "beta": np.array(data["beta"], dtype=np.float32)}
    except (OSError, ValueError, KeyError):
        return None


def save(mean: np.ndarray, beta: np.ndarray, threshold: float, examples: int) -> None:
    data = {"aviso": "Generado por tools/train_urgency.py. Ejemplos sin validación médica.", "embeddings": "multilingual-e5-small",
            "examples": examples, "threshold": threshold, "mean": [round(float(v), 6) for v in mean], "beta": [round(float(v), 5) for v in beta]}
    _path().write_bytes((json.dumps(data, ensure_ascii=False) + "\n").encode("utf-8"))
    load.cache_clear()


def scores(texts: list[str], embedder: Any) -> list[float]:
    model = load()
    x = encode(texts, embedder)
    z = np.c_[(x - model["mean"]) * SCALE, np.ones(len(x))] @ model["beta"]
    return [float(value) for value in 1 / (1 + np.exp(-z))]


@lru_cache(maxsize=256)
def _score(text: str) -> float:
    return scores([text], EMBEDDER)[0]


def use(embedder: Any) -> Any:
    """Registra el modelo de embeddings que ya cargó la API, para no cargarlo dos veces."""
    global EMBEDDER
    EMBEDDER = embedder
    _score.cache_clear()
    return embedder


def add_flag(reasoned: dict[str, Any], case: dict[str, Any]) -> dict[str, Any]:
    """Agrega un aviso si el texto se parece a una urgencia y ninguna regla la reconoció."""
    text = case_text(case)
    model = load()
    if reasoned.get("red_flags") or not text or model is None or EMBEDDER is None or not EMBEDDER.semantic:
        return reasoned
    if _score(text) < model["threshold"]:
        return reasoned
    reason = "Lo descrito se parece a cuadros urgentes, aunque no coincide con una regla concreta. Puede ser una falsa alarma."
    action = "Tome signos vitales, examine al paciente y descarte una urgencia antes de continuar."
    flag = {"id": FLAG_ID, "rule_id": FLAG_ID, "label": "Posible urgencia: revise al paciente", "reason": reason, "severity": "alta",
            "source": "semantico", "immediate_action": action, "suggested_action": action}
    return {**reasoned, "red_flags": [flag]}
