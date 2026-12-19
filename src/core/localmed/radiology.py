from __future__ import annotations

import hashlib
import io
import uuid
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from localmed.paths import data_dir

PHI_TAGS = [
    "PatientName", "PatientID", "PatientBirthDate", "PatientBirthTime", "PatientSex",
    "OtherPatientIDs", "OtherPatientNames", "PatientAddress", "PatientTelephoneNumbers",
    "EthnicGroup", "Occupation", "AdditionalPatientHistory", "PatientComments",
    "InstitutionName", "InstitutionAddress", "ReferringPhysicianName", "PerformingPhysicianName",
    "OperatorsName", "PhysiciansOfRecord", "NameOfPhysiciansReadingStudy",
    "StudyID", "AccessionNumber", "IssuerOfPatientID",
]


def studies_dir() -> Path:
    path = data_dir() / "studies"
    path.mkdir(parents=True, exist_ok=True)
    return path


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_image(path: Path) -> tuple[np.ndarray, dict[str, Any], str]:
    suffix = path.suffix.lower()
    if suffix in {".dcm", ".dicom"} or _looks_like_dicom(path):
        return _load_dicom(path)
    if suffix in {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff"}:
        image = Image.open(path)
        array = np.array(image.convert("L"))
        meta = {
            "source_type": "raster",
            "format": suffix.lstrip("."),
            "rows": int(array.shape[0]),
            "columns": int(array.shape[1]),
            "mode": image.mode,
            "warning": "Imagen no DICOM: posible pérdida de rango dinámico o metadatos",
        }
        return array, meta, "raster"
    raise ValueError(f"Formato no soportado: {path.name}")


def _looks_like_dicom(path: Path) -> bool:
    try:
        with path.open("rb") as handle:
            preamble = handle.read(132)
        return len(preamble) >= 132 and preamble[128:132] == b"DICM"
    except OSError:
        return False


def _load_dicom(path: Path) -> tuple[np.ndarray, dict[str, Any], str]:
    import pydicom
    from pydicom.pixel_data_handlers.util import apply_modality_lut, apply_voi_lut

    ds = pydicom.dcmread(str(path), force=True)
    pixels = ds.pixel_array
    try:
        pixels = apply_modality_lut(pixels, ds)
    except Exception:
        pass
    try:
        pixels = apply_voi_lut(pixels, ds, index=0)
    except Exception:
        pass
    array = np.asarray(pixels, dtype=np.float32)
    if array.ndim == 3:
        array = array[0]
    meta = {
        "source_type": "dicom",
        "modality": str(getattr(ds, "Modality", "") or ""),
        "study_date": str(getattr(ds, "StudyDate", "") or ""),
        "study_time": str(getattr(ds, "StudyTime", "") or ""),
        "view_position": str(getattr(ds, "ViewPosition", "") or ""),
        "laterality": str(getattr(ds, "ImageLaterality", getattr(ds, "Laterality", "")) or ""),
        "body_part": str(getattr(ds, "BodyPartExamined", "") or ""),
        "rows": int(getattr(ds, "Rows", array.shape[0])),
        "columns": int(getattr(ds, "Columns", array.shape[1])),
        "photometric": str(getattr(ds, "PhotometricInterpretation", "") or ""),
        "window_center": _first_number(getattr(ds, "WindowCenter", None)),
        "window_width": _first_number(getattr(ds, "WindowWidth", None)),
        "bits_stored": int(getattr(ds, "BitsStored", 0) or 0),
        "patient_id_present": bool(getattr(ds, "PatientID", None)),
        "patient_name_present": bool(str(getattr(ds, "PatientName", "") or "")),
    }
    return array, meta, "dicom"


def _first_number(value: Any) -> float | None:
    if value is None:
        return None
    if isinstance(value, (list, tuple)):
        value = value[0]
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def quality_check(array: np.ndarray, meta: dict[str, Any]) -> dict[str, Any]:
    notes: list[str] = []
    adequate = True
    rows, cols = array.shape[:2]
    if rows < 256 or cols < 256:
        adequate = False
        notes.append(f"Resolución baja ({cols}x{rows}); se recomienda imagen de al menos 256 px por lado.")
    finite = array[np.isfinite(array)]
    if finite.size == 0:
        return {"adequate": False, "notes": ["La imagen no contiene píxeles válidos."], "metrics": {}}
    vmin, vmax = float(finite.min()), float(finite.max())
    mean = float(finite.mean())
    std = float(finite.std())
    if std < 1.0:
        adequate = False
        notes.append("Imagen casi uniforme (posible imagen en blanco, negra o corrupta).")
    # normalized extremes
    norm = (finite - vmin) / ((vmax - vmin) or 1.0)
    dark_ratio = float((norm < 0.02).mean())
    bright_ratio = float((norm > 0.98).mean())
    if dark_ratio > 0.92:
        adequate = False
        notes.append("Imagen extremadamente oscura o subexpuesta.")
    if bright_ratio > 0.92:
        adequate = False
        notes.append("Imagen extremadamente clara o sobreexpuesta.")
    if meta.get("source_type") == "raster":
        notes.append(meta.get("warning") or "Imagen no DICOM.")
    if not notes:
        notes.append("Calidad técnica básica aceptable para revisión preliminar.")
    if not adequate:
        notes.append("Estudio técnicamente limitado / Hallazgo no concluyente; se requiere valoración directa y eventual repetición o proyección complementaria.")
    return {
        "adequate": adequate,
        "notes": notes,
        "metrics": {
            "rows": rows,
            "columns": cols,
            "min": vmin,
            "max": vmax,
            "mean": mean,
            "std": std,
            "dark_ratio": dark_ratio,
            "bright_ratio": bright_ratio,
        },
    }


def to_preview_png(array: np.ndarray, dest: Path) -> Path:
    finite = array[np.isfinite(array)]
    vmin, vmax = float(finite.min()), float(finite.max())
    scaled = (array - vmin) / ((vmax - vmin) or 1.0)
    image = Image.fromarray(np.clip(scaled * 255, 0, 255).astype(np.uint8), mode="L")
    dest.parent.mkdir(parents=True, exist_ok=True)
    image.save(dest, format="PNG")
    return dest


def deidentify_dicom(src: Path, dest: Path) -> dict[str, Any]:
    import pydicom

    ds = pydicom.dcmread(str(src), force=True)
    removed = []
    for tag in PHI_TAGS:
        if hasattr(ds, tag):
            removed.append(tag)
            if tag == "PatientSex":
                continue
            try:
                setattr(ds, tag, "ANON" if tag in {"PatientName", "PatientID"} else "")
            except Exception:
                pass
    ds.PatientIdentityRemoved = "YES"
    ds.DeidentificationMethod = "Localmed MVP basic tag scrub"
    dest.parent.mkdir(parents=True, exist_ok=True)
    ds.save_as(str(dest), write_like_original=False)
    return {"removed_tags": removed, "output": str(dest)}


def save_upload(study_id: str, filename: str, content: bytes) -> Path:
    folder = studies_dir() / study_id / "original"
    folder.mkdir(parents=True, exist_ok=True)
    safe = Path(filename).name
    path = folder / safe
    path.write_bytes(content)
    return path


def new_study_id() -> str:
    return "EST-" + uuid.uuid4().hex[:10].upper()


def preview_bytes(path: Path) -> bytes:
    return path.read_bytes()
