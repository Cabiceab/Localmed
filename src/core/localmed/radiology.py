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
    if suffix in {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".webp"}:
        try:
            with Image.open(path) as image:
                gray = image.convert("L")
                array = np.array(gray)
                mode = image.mode
        except Exception as exc:
            raise ValueError(f"No se pudo abrir la imagen {path.name}: {exc}") from exc
        if array.ndim != 2 or array.size == 0:
            raise ValueError(f"La imagen {path.name} no tiene un mapa de píxeles 2D válido")
        meta = {
            "source_type": "raster",
            "format": suffix.lstrip("."),
            "rows": int(array.shape[0]),
            "columns": int(array.shape[1]),
            "mode": mode,
            "photometric": "MONOCHROME2",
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


class DicomCodecError(RuntimeError):
    """DICOM comprimido que no se puede decodificar con los códecs instalados."""


def dicom_codecs() -> dict[str, bool]:
    available = {"pylibjpeg": False, "openjpeg": False, "libjpeg": False, "rle": True}
    try:
        import pylibjpeg  # noqa: F401

        available["pylibjpeg"] = True
    except Exception:
        pass
    try:
        import openjpeg  # noqa: F401

        available["openjpeg"] = True
    except Exception:
        pass
    try:
        import libjpeg  # noqa: F401

        available["libjpeg"] = True
    except Exception:
        pass
    return available


def _load_dicom(path: Path) -> tuple[np.ndarray, dict[str, Any], str]:
    import pydicom
    from pydicom.pixel_data_handlers.util import apply_modality_lut

    ds = pydicom.dcmread(str(path), force=True)
    try:
        pixels = ds.pixel_array
    except Exception as exc:
        syntax = str(getattr(getattr(ds, "file_meta", None), "TransferSyntaxUID", "") or "desconocida")
        codecs = dicom_codecs()
        raise DicomCodecError(
            f"No se pudo decodificar el DICOM (Transfer Syntax {syntax}). "
            f"Códecs: pylibjpeg={codecs['pylibjpeg']}, JPEG2000/openjpeg={codecs['openjpeg']}, "
            f"JPEG/libjpeg={codecs['libjpeg']}. {exc}"
        ) from exc
    try:
        # Solo Modality LUT (rescale). La ventana/nivel la aplica el visor.
        pixels = apply_modality_lut(pixels, ds)
    except Exception:
        pass
    volume = np.asarray(pixels, dtype=np.float32)
    frames = 1
    if volume.ndim == 2:
        array = volume
    elif volume.ndim == 3 and volume.shape[-1] in {3, 4}:
        rgb = volume[..., :3]
        array = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
    elif volume.ndim == 3:
        frames = int(volume.shape[0])
        first = volume[0]
        if first.ndim == 3 and first.shape[-1] in {3, 4}:
            rgb = first[..., :3]
            array = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
        else:
            array = first
    elif volume.ndim == 4 and volume.shape[-1] in {3, 4}:
        frames = int(volume.shape[0])
        rgb = volume[0][..., :3]
        array = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
    else:
        array = np.squeeze(volume)
        if array.ndim != 2:
            raise ValueError(f"El DICOM tiene una forma de píxeles no soportada: {tuple(volume.shape)}")
    array = np.asarray(array, dtype=np.float32)
    if array.ndim != 2 or array.size == 0:
        raise ValueError("El DICOM no contiene un fotograma 2D válido")
    spacing = getattr(ds, "PixelSpacing", None) or getattr(ds, "ImagerPixelSpacing", None)
    meta = {
        "source_type": "dicom",
        "modality": str(getattr(ds, "Modality", "") or ""),
        "study_date": str(getattr(ds, "StudyDate", "") or ""),
        "study_time": str(getattr(ds, "StudyTime", "") or ""),
        "view_position": str(getattr(ds, "ViewPosition", "") or ""),
        "laterality": str(getattr(ds, "ImageLaterality", getattr(ds, "Laterality", "")) or ""),
        "body_part": str(getattr(ds, "BodyPartExamined", "") or ""),
        "rows": int(array.shape[0]),
        "columns": int(array.shape[1]),
        "photometric": str(getattr(ds, "PhotometricInterpretation", "") or ""),
        "window_center": _first_number(getattr(ds, "WindowCenter", None)),
        "window_width": _first_number(getattr(ds, "WindowWidth", None)),
        "bits_stored": int(getattr(ds, "BitsStored", 0) or 0),
        "bits_allocated": int(getattr(ds, "BitsAllocated", 0) or 0),
        "series_uid": str(getattr(ds, "SeriesInstanceUID", "") or ""),
        "series_number": str(getattr(ds, "SeriesNumber", "") or ""),
        "instance_number": str(getattr(ds, "InstanceNumber", "") or ""),
        "sop_instance_uid": str(getattr(ds, "SOPInstanceUID", "") or ""),
        "rescale_slope": _first_number(getattr(ds, "RescaleSlope", None)),
        "rescale_intercept": _first_number(getattr(ds, "RescaleIntercept", None)),
        "pixel_spacing": [float(x) for x in spacing] if spacing is not None else None,
        "num_frames": int(getattr(ds, "NumberOfFrames", frames) or frames),
        "transfer_syntax": str(getattr(getattr(ds, "file_meta", None), "TransferSyntaxUID", "") or ""),
        "modality_lut_applied": True,
        "voi_lut_applied": False,
        "patient_id_present": bool(getattr(ds, "PatientID", None)),
        "patient_name_present": bool(str(getattr(ds, "PatientName", "") or "")),
        "_frames": volume if frames > 1 else None,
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


def pixel_stats(array: np.ndarray) -> dict[str, float]:
    finite = array[np.isfinite(array)]
    if finite.size == 0:
        return {"min": 0.0, "max": 1.0, "mean": 0.0}
    return {"min": float(finite.min()), "max": float(finite.max()), "mean": float(finite.mean())}


def save_pixels(array: np.ndarray, dest: Path) -> Path:
    """Guarda los píxeles originales como float32 little-endian para windowing real."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    payload = np.asarray(array, dtype="<f4")
    dest.write_bytes(payload.tobytes(order="C"))
    return dest


def load_pixels(path: Path, rows: int, cols: int) -> np.ndarray:
    raw = np.frombuffer(path.read_bytes(), dtype="<f4")
    expected = int(rows) * int(cols)
    if raw.size < expected:
        raise ValueError("El archivo de píxeles está incompleto")
    return raw[:expected].reshape((int(rows), int(cols)))


def apply_window(array: np.ndarray, center: float, width: float, invert: bool = False) -> np.ndarray:
    width = max(float(width) if np.isfinite(width) else 1.0, 1.0)
    center = float(center) if np.isfinite(center) else 0.0
    low = center - width / 2.0
    scaled = (array.astype(np.float32) - low) / width
    scaled = np.nan_to_num(scaled, nan=0.0, posinf=1.0, neginf=0.0)
    scaled = np.clip(scaled, 0.0, 1.0)
    if invert:
        scaled = 1.0 - scaled
    return (scaled * 255.0).astype(np.uint8)


def default_window(array: np.ndarray, meta: dict[str, Any]) -> tuple[float, float]:
    center = meta.get("window_center")
    width = meta.get("window_width")
    if center is not None and width not in (None, 0, 0.0):
        try:
            center_f, width_f = float(center), float(width)
            if np.isfinite(center_f) and np.isfinite(width_f) and width_f > 0:
                return center_f, width_f
        except (TypeError, ValueError):
            pass
    finite = array[np.isfinite(array)]
    if finite.size == 0:
        return 128.0, 256.0
    p2, p50, p98 = np.percentile(finite, [2, 50, 98])
    width = max(float(p98 - p2), 1.0)
    center = float(p50) if meta.get("source_type") == "dicom" else float((p2 + p98) / 2.0)
    return center, width


def render_window_png(array: np.ndarray, dest: Path, meta: dict[str, Any] | None = None,
                      max_side: int = 1024) -> Path:
    meta = meta or {}
    center, width = default_window(array, meta)
    invert = str(meta.get("photometric") or "").upper() == "MONOCHROME1"
    image = Image.fromarray(apply_window(array, center, width, invert=invert), mode="L")
    if max(image.size) > max_side:
        image.thumbnail((max_side, max_side))
    dest.parent.mkdir(parents=True, exist_ok=True)
    image.save(dest, format="PNG")
    return dest


def to_preview_png(array: np.ndarray, dest: Path, meta: dict[str, Any] | None = None) -> Path:
    meta = meta or {}
    center, width = default_window(array, meta)
    invert = str(meta.get("photometric") or "").upper() == "MONOCHROME1"
    image = Image.fromarray(apply_window(array, center, width, invert=invert), mode="L")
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
