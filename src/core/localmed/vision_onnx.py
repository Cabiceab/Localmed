"""Clasificador ONNX opcional de RX de tórax frontal.

Modelo: torchxrayvision densenet121-res224-nih exportado a ONNX (Apache-2.0).
No se usa la variante -all. Las bandas se calculan respecto a los op_threshs
publicados, no con cortes fijos 0.70/0.45.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np

from localmed.paths import model_search_dirs

NIH_LABELS = [
    "Atelectasis",
    "Consolidation",
    "Infiltration",
    "Pneumothorax",
    "Edema",
    "Emphysema",
    "Fibrosis",
    "Effusion",
    "Pneumonia",
    "Pleural_Thickening",
    "Cardiomegaly",
    "Nodule",
    "Mass",
    "Hernia",
]
# op_threshs publicados por TorchXRayVision para densenet121-res224-nih
NIH_OP_THRESHS = [
    0.039117552,
    0.0034529066,
    0.11396341,
    0.0057298196,
    0.00045666535,
    0.0018880932,
    0.012037827,
    0.038744126,
    0.0037213727,
    0.014730946,
    0.016149804,
    0.054241467,
    0.037198864,
    0.0004403434,
]
LABELS_ES = {
    "Atelectasis": "Atelectasia",
    "Consolidation": "Consolidación",
    "Infiltration": "Infiltrado",
    "Pneumothorax": "Neumotórax",
    "Edema": "Edema pulmonar",
    "Emphysema": "Enfisema",
    "Fibrosis": "Fibrosis",
    "Effusion": "Derrame pleural",
    "Pneumonia": "Neumonía",
    "Pleural_Thickening": "Engrosamiento pleural",
    "Cardiomegaly": "Cardiomegalia",
    "Nodule": "Nódulo",
    "Mass": "Masa",
    "Hernia": "Hernia",
}
ATTRIBUTION = (
    "Clasificador densenet121-res224-nih (TorchXRayVision, Apache-2.0), entrenado sobre NIH ChestX-ray14. "
    "Datos: NIH Clinical Center, https://nihcc.app.box.com/v/ChestXray-NIHCC. "
    "Cita: Wang et al., ChestX-ray8, IEEE CVPR 2017."
)


def find_chest_onnx() -> Path | None:
    names = (
        "densenet121-res224-nih.onnx",
        "torchxrayvision-densenet121-res224-nih.onnx",
    )
    for base in model_search_dirs():
        for folder in (base, base / "vision", base / "onnx"):
            for name in names:
                candidate = folder / name
                if candidate.is_file():
                    return candidate
    return None


def _band(prob: float, thresh: float) -> str | None:
    if prob < thresh:
        return None
    # claramente por encima: al menos 1.5x el umbral operativo y no pegado a él
    if prob >= max(thresh * 1.5, thresh + 0.01):
        return "alta"
    return "moderada"


def preprocess(array: np.ndarray, photometric: str | None = None) -> np.ndarray:
    img = np.asarray(array, dtype=np.float32)
    if str(photometric or "").upper() == "MONOCHROME1":
        img = img.max() - img
    finite = img[np.isfinite(img)]
    lo, hi = float(finite.min()), float(finite.max())
    img = (img - lo) / ((hi - lo) or 1.0)
    # TorchXRayVision normalize to [-1024, 1024] after 0-255 style scaling
    img = img * 255.0
    img = (img / 255.0) * 2048.0 - 1024.0
    h, w = img.shape[:2]
    side = min(h, w)
    top = (h - side) // 2
    left = (w - side) // 2
    crop = img[top : top + side, left : left + side]
    # nearest/bilinear via numpy: resize with PIL for stability
    from PIL import Image

    pil = Image.fromarray(crop.astype(np.float32), mode="F").resize((224, 224), Image.BILINEAR)
    out = np.asarray(pil, dtype=np.float32)[None, None, :, :]
    return out


def classify_chest(array: np.ndarray, photometric: str | None = None) -> dict[str, Any] | None:
    model = find_chest_onnx()
    if not model:
        return None
    import onnxruntime as ort

    session = ort.InferenceSession(str(model), providers=["CPUExecutionProvider"])
    tensor = preprocess(array, photometric)
    input_name = session.get_inputs()[0].name
    raw = session.run(None, {input_name: tensor})[0]
    scores = np.asarray(raw).reshape(-1)
    # El export puede devolver logits, sigmoid o ya op_norm. Usamos sigmoid si el rango lo sugiere.
    if scores.min() < 0 or scores.max() > 1.5:
        scores = 1.0 / (1.0 + np.exp(-scores))
    findings = []
    for idx, label in enumerate(NIH_LABELS):
        if idx >= len(scores):
            break
        prob = float(scores[idx])
        thresh = NIH_OP_THRESHS[idx]
        band = _band(prob, thresh)
        if not band:
            continue
        findings.append(
            {
                "label": label,
                "finding": LABELS_ES.get(label, label),
                "probability": round(prob, 5),
                "op_thresh": thresh,
                "confidence_band": band,
                "source": "onnx",
            }
        )
    findings.sort(key=lambda item: item["probability"] / max(item["op_thresh"], 1e-6), reverse=True)
    return {
        "model": str(model),
        "attribution": ATTRIBUTION,
        "findings": findings,
    }
