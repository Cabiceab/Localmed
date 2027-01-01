"""Entrena el detector de posibles urgencias escritas en lenguaje común.

Usa el modelo local de embeddings y una regresión logística. Los grupos 2 y 4 de
knowledge-base/clinical/eval_urgencias_comunes_*.json no se usan para entrenar: el 2 sirve
para elegir el umbral y el 4 para medir.

Uso: python tools/train_urgency.py [--check]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src" / "core"))

from localmed import urgency  # noqa: E402
from localmed.clinical_reasoner import reason  # noqa: E402
from localmed.embeddings import Embedder  # noqa: E402

CLINICAL = ROOT / "knowledge-base" / "clinical"


def cases(name: str) -> list[dict]:
    found = json.loads((CLINICAL / name).read_text(encoding="utf-8"))["cases"]
    return [case for case in found if case["red_flag"] is not None]


def fit(x: np.ndarray, y: np.ndarray, penalty: float = 10.0) -> tuple[np.ndarray, np.ndarray]:
    """Regresión logística con el mismo peso total para urgencias y consultas benignas."""
    mean = x.mean(0)
    z = np.c_[(x - mean) * urgency.SCALE, np.ones(len(x))]
    weight = np.where(y > 0, 0.5 / y.mean(), 0.5 / (1 - y.mean()))
    ridge = np.eye(z.shape[1]) * penalty
    ridge[-1, -1] = 1e-6
    beta = np.zeros(z.shape[1])
    for _ in range(30):
        p = 1 / (1 + np.exp(-z @ beta))
        grad = z.T @ (weight * (p - y)) + ridge @ beta
        beta -= np.linalg.solve((z * (weight * p * (1 - p))[:, None]).T @ z + ridge, grad)
    return mean, beta


def report(name: str, embedder: Embedder, threshold: float | None = None, verbose: bool = False) -> None:
    group = cases(name)
    wanted = np.array([case["red_flag"] for case in group])
    rules = np.array([bool(reason(case["input"], case["module"])["red_flags"]) for case in group])
    scores = np.array(urgency.scores([urgency.case_text(case["input"]) for case in group], embedder))
    limit = urgency.load()["threshold"] if threshold is None else threshold
    both = rules | (scores >= limit)
    print(f"{name}: urgencias {both[wanted].sum()}/{wanted.sum()} (solo reglas {rules[wanted].sum()}), "
          f"falsas alarmas {both[~wanted].sum()}/{(~wanted).sum()} (solo reglas {rules[~wanted].sum()}), umbral {limit}")
    if verbose:
        for case, score, got, want in zip(group, scores, both, wanted):
            if got != want:
                print(f"   {'FALTA' if want else 'DE MÁS'} {score:.2f} {urgency.case_text(case['input'])}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="solo medir con el detector ya entrenado")
    parser.add_argument("--final", action="store_true", help="medir también el grupo 4")
    args = parser.parse_args()
    embedder = Embedder()
    if not embedder.semantic:
        raise SystemExit("Falta el modelo de embeddings.")
    if not args.check:
        phrases = json.loads((CLINICAL / "entrenamiento_urgencias.json").read_text(encoding="utf-8"))
        data = [(text, 1.0) for text in phrases["urgencias"]] + [(text, 0.0) for text in phrases["benignas"]]
        data += [(urgency.case_text(case["input"]), float(case["red_flag"]))
                 for name in ("eval_lenguaje_real.json", "eval_urgencias_comunes.json", "eval_urgencias_comunes_3.json") for case in cases(name)]
        x = np.asarray(urgency.encode([text for text, _ in data], embedder))
        y = np.array([label for _, label in data])
        # Validación cruzada: cada quinta parte se mide con un detector que no la vio.
        order, held = np.random.default_rng(0).permutation(len(y)), np.zeros(len(y))
        for part in np.array_split(order, 5):
            rest = np.setdiff1d(order, part)
            mean, beta = fit(x[rest], y[rest])
            held[part] = 1 / (1 + np.exp(-np.c_[(x[part] - mean) * urgency.SCALE, np.ones(len(part))] @ beta))
        for limit in (0.4, 0.5, 0.6, 0.7):
            print(f"validación cruzada, umbral {limit}: detecta {(held[y > 0] >= limit).mean():.1%}, falsas alarmas {(held[y < 1] >= limit).mean():.1%}")
        mean, beta = fit(x, y)
        urgency.save(mean, beta, threshold=0.6, examples=len(y))
        for limit in (0.4, 0.5, 0.6, 0.7):
            report("eval_urgencias_comunes_2.json", embedder, limit)
    report("eval_urgencias_comunes_2.json", embedder, verbose=True)
    if args.final:
        report("eval_urgencias_comunes_4.json", embedder, verbose=True)


if __name__ == "__main__":
    main()
