from __future__ import annotations

import hashlib
import json
import os
import shutil
import struct
import threading
import time
import uuid
from pathlib import Path
from typing import Any
from urllib.request import Request, urlopen

from localmed.catalog import (
    display_name_for,
    embedding_entries,
    find_entry,
    is_commercially_usable,
    llama_offered,
    llm_entries,
    load_catalog,
    recommended_llm,
)
from localmed.hardware import detect_hardware
from localmed.llm import find_gguf_model, find_llama_server, validate_gguf
from localmed.paths import data_dir, models_dir

_JOBS: dict[str, dict[str, Any]] = {}
_JOBS_LOCK = threading.Lock()
_ACTIVE_FILE = "active_model.json"


def sha256_file(path: Path, chunk: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while True:
            block = handle.read(chunk)
            if not block:
                break
            digest.update(block)
    return digest.hexdigest()


def active_model_record() -> dict[str, Any]:
    path = data_dir() / _ACTIVE_FILE
    if path.is_file():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return {}
    return {}


def set_active_model(model_id: str | None, filename: str | None, path: str | None) -> dict[str, Any]:
    record = {"id": model_id, "filename": filename, "path": path, "updated_at": time.time()}
    dest = data_dir() / _ACTIVE_FILE
    dest.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    if path:
        os.environ["LOCALMED_MODEL_PATH"] = path
    return record


def installed_gguf_files() -> list[Path]:
    found: list[Path] = []
    seen: set[Path] = set()
    roots = [models_dir()]
    for root in roots:
        if not root.is_dir():
            continue
        for path in sorted(root.glob("*.gguf")) + sorted(root.rglob("*.gguf")):
            resolved = path.resolve()
            if resolved in seen:
                continue
            seen.add(resolved)
            found.append(path)
    return found


def embeddings_dir() -> Path:
    return models_dir() / "embeddings" / "multilingual-e5-small"


def embeddings_installed() -> bool:
    folder = embeddings_dir()
    onnx = (folder / "model.onnx").is_file() or (folder / "model_quantized.onnx").is_file()
    return onnx and (folder / "tokenizer.json").is_file()


def list_models() -> dict[str, Any]:
    hardware = detect_hardware()
    catalog = load_catalog()
    recommended = recommended_llm(hardware)
    active = active_model_record()
    active_path = Path(active["path"]) if active.get("path") and Path(active["path"]).is_file() else None
    installed_names = {path.name.lower(): path for path in installed_gguf_files()}
    items = []
    for entry in llm_entries():
        filename = entry["filename"]
        path = installed_names.get(filename.lower())
        items.append(_public_llm(entry, path, active_path, recommended))
    extras = []
    catalog_names = {entry["filename"].lower() for entry in llm_entries()}
    for path in installed_gguf_files():
        if path.name.lower() in catalog_names:
            continue
        extras.append(
            {
                "id": f"local:{path.name}",
                "kind": "llm",
                "name": path.name,
                "display_name": path.name,
                "filename": path.name,
                "tier": "imported",
                "installed": True,
                "imported": True,
                "path": str(path),
                "disk_bytes": path.stat().st_size,
                "active": bool(active_path and path.resolve() == Path(active_path).resolve()),
                "sha256": None,
                "commercial_ok": None,
                "evaluation_only": False,
            }
        )
    embed_items = []
    for entry in embedding_entries():
        embed_items.append(
            {
                **{k: entry[k] for k in entry if k != "files"},
                "display_name": display_name_for(entry),
                "commercial_ok": is_commercially_usable(entry),
                "installed": embeddings_installed(),
                "path": str(embeddings_dir()) if embeddings_installed() else None,
            }
        )
    return {
        "hardware": hardware,
        "recommended_tier": hardware.get("recommended_tier"),
        "recommended_model_id": (recommended or {}).get("id"),
        "recommended_display_name": display_name_for(recommended),
        "llama_attribution_required": llama_offered(),
        "built_with_llama": "Built with Llama" if llama_offered() else None,
        "catalog_version": catalog.get("version"),
        "catalog_notes": catalog.get("notes"),
        "llama_server": str(find_llama_server()) if find_llama_server() else None,
        "active": {
            "id": active.get("id"),
            "filename": Path(active_path).name if active_path else None,
            "path": str(active_path) if active_path else None,
        },
        "llm": items + extras,
        "embeddings": embed_items,
        "downloads": list_jobs(),
    }


def _public_llm(entry: dict[str, Any], path: Path | None, active_path: Path | None, recommended: dict[str, Any] | None) -> dict[str, Any]:
    return {
        "id": entry["id"],
        "kind": "llm",
        "name": entry["name"],
        "display_name": display_name_for(entry),
        "filename": entry["filename"],
        "tier": entry["tier"],
        "parameters": entry.get("parameters"),
        "quantization": entry.get("quantization"),
        "ram_required_gb": entry.get("ram_required_gb"),
        "ram_recommended_gb": entry.get("ram_recommended_gb"),
        "disk_bytes": entry.get("disk_bytes"),
        "disk_gb": entry.get("disk_gb"),
        "sha256": entry.get("sha256"),
        "license": entry.get("license"),
        "license_id": entry.get("license_id"),
        "license_url": entry.get("license_url"),
        "license_file": entry.get("license_file"),
        "commercial_ok": is_commercially_usable(entry),
        "evaluation_only": bool(entry.get("evaluation_only") or not is_commercially_usable(entry)),
        "usage_label": entry.get("usage_label"),
        "attribution": entry.get("attribution"),
        "built_with_llama": bool(entry.get("built_with_llama")),
        "clinical_notes": entry.get("clinical_notes"),
        "languages": entry.get("languages"),
        "source": entry.get("source"),
        "installed": bool(path),
        "path": str(path) if path else None,
        "active": bool(path and active_path and path.resolve() == Path(active_path).resolve()),
        "recommended": bool(recommended and recommended.get("id") == entry["id"]),
    }


def import_gguf(source: Path, original_name: str | None = None) -> dict[str, Any]:
    source = Path(source)
    if not source.is_file():
        raise FileNotFoundError("No se encontró el archivo GGUF")
    name = Path(original_name or source.name).name
    if not name.lower().endswith(".gguf"):
        raise ValueError("El archivo debe tener extensión .gguf")
    info = validate_gguf(source)
    dest = models_dir() / name
    dest.parent.mkdir(parents=True, exist_ok=True)
    if source.resolve() != dest.resolve():
        shutil.copy2(source, dest)
    digest = sha256_file(dest)
    expected = None
    for entry in llm_entries():
        if entry["filename"].lower() == name.lower():
            expected = entry.get("sha256")
            break
    if expected and digest != expected:
        dest.unlink(missing_ok=True)
        raise ValueError("El SHA-256 del archivo no coincide con el catálogo")
    return {
        "filename": dest.name,
        "path": str(dest),
        "sha256": digest,
        "gguf": info,
        "checksum_matched": bool(expected),
    }


def delete_model(model_id: str) -> dict[str, Any]:
    path = resolve_installed_path(model_id)
    if not path or not path.is_file():
        raise FileNotFoundError("Modelo no instalado")
    active = active_model_record()
    path.unlink()
    if active.get("path") and Path(active["path"]).resolve() == path.resolve():
        set_active_model(None, None, None)
        os.environ.pop("LOCALMED_MODEL_PATH", None)
    return {"deleted": model_id, "path": str(path)}


def resolve_installed_path(model_id: str) -> Path | None:
    if model_id.startswith("local:"):
        name = model_id.split(":", 1)[1]
        path = models_dir() / name
        return path if path.is_file() else None
    entry = find_entry(model_id)
    if not entry:
        return None
    if entry.get("kind") == "embeddings":
        return embeddings_dir() if embeddings_installed() else None
    # Igual que list_models: también en subcarpetas.
    return next((path for path in installed_gguf_files() if path.name.lower() == entry["filename"].lower()), None)


def activate_model(model_id: str) -> dict[str, Any]:
    path = resolve_installed_path(model_id)
    if not path or not path.is_file():
        raise FileNotFoundError("Instale o importe el modelo antes de activarlo")
    validate_gguf(path)
    entry = find_entry(model_id)
    record = set_active_model(model_id, path.name, str(path))
    return {"active": record, "entry": entry}


def start_download(model_id: str) -> dict[str, Any]:
    entry = find_entry(model_id)
    if not entry:
        raise KeyError(f"Modelo desconocido: {model_id}")
    job_id = uuid.uuid4().hex[:12]
    job = {
        "id": job_id,
        "model_id": model_id,
        "status": "queued",
        "progress": 0.0,
        "bytes_done": 0,
        "bytes_total": int(entry.get("disk_bytes") or 0),
        "error": None,
        "cancel": False,
        "sha256": None,
        "path": None,
    }
    with _JOBS_LOCK:
        _JOBS[job_id] = job
    thread = threading.Thread(target=_run_download, args=(job_id, entry), daemon=True)
    thread.start()
    return public_job(job)


def cancel_download(job_id: str) -> dict[str, Any]:
    with _JOBS_LOCK:
        job = _JOBS.get(job_id)
        if not job:
            raise KeyError("Descarga no encontrada")
        job["cancel"] = True
        if job["status"] in {"queued", "downloading"}:
            job["status"] = "cancelling"
    return public_job(job)


def get_job(job_id: str) -> dict[str, Any]:
    with _JOBS_LOCK:
        job = _JOBS.get(job_id)
        if not job:
            raise KeyError("Descarga no encontrada")
        return public_job(job)


def list_jobs() -> list[dict[str, Any]]:
    with _JOBS_LOCK:
        return [public_job(job) for job in _JOBS.values()]


def public_job(job: dict[str, Any]) -> dict[str, Any]:
    return {k: job[k] for k in job if k != "cancel"}


def _run_download(job_id: str, entry: dict[str, Any]) -> None:
    job = _JOBS[job_id]
    try:
        job["status"] = "downloading"
        if entry.get("kind") == "embeddings":
            _download_embeddings(job, entry)
        else:
            dest = models_dir() / entry["filename"]
            _download_file(job, entry["source"]["url"], dest, entry.get("sha256"), int(entry.get("disk_bytes") or 0))
            job["path"] = str(dest)
            job["sha256"] = sha256_file(dest)
        if job.get("cancel"):
            job["status"] = "cancelled"
            return
        job["status"] = "completed"
        job["progress"] = 1.0
    except Exception as exc:
        if job.get("cancel"):
            job["status"] = "cancelled"
            job["error"] = "cancelado"
        else:
            job["status"] = "error"
            job["error"] = str(exc)


def _download_embeddings(job: dict[str, Any], entry: dict[str, Any]) -> None:
    folder = embeddings_dir()
    folder.mkdir(parents=True, exist_ok=True)
    files = entry.get("files") or []
    total = sum(int(item.get("disk_bytes") or 0) for item in files) or 1
    done_before = 0
    for item in files:
        dest = folder / item["filename"]
        _download_file(job, item["url"], dest, item.get("sha256"), int(item.get("disk_bytes") or 0), base_done=done_before, grand_total=total)
        done_before += int(item.get("disk_bytes") or dest.stat().st_size)
    job["path"] = str(folder)


def _download_file(
    job: dict[str, Any],
    url: str,
    dest: Path,
    expected_sha: str | None,
    expected_size: int,
    base_done: int = 0,
    grand_total: int | None = None,
) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    partial = dest.with_suffix(dest.suffix + ".partial")
    req = Request(url, headers={"User-Agent": "Localmed-ModelManager/1.0"})
    digest = hashlib.sha256()
    downloaded = 0
    with urlopen(req, timeout=60) as response, partial.open("wb") as handle:
        total = int(response.headers.get("Content-Length") or expected_size or 0)
        job["bytes_total"] = grand_total or total
        while True:
            if job.get("cancel"):
                handle.close()
                partial.unlink(missing_ok=True)
                raise RuntimeError("cancelado")
            chunk = response.read(1024 * 256)
            if not chunk:
                break
            handle.write(chunk)
            digest.update(chunk)
            downloaded += len(chunk)
            job["bytes_done"] = base_done + downloaded
            denom = grand_total or total or 1
            job["progress"] = min(0.99, job["bytes_done"] / denom)
    sha = digest.hexdigest()
    if expected_sha and sha != expected_sha:
        partial.unlink(missing_ok=True)
        raise ValueError(f"SHA-256 no coincide para {dest.name}")
    partial.replace(dest)
    job["sha256"] = sha
