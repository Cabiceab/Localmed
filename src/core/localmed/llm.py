from __future__ import annotations

import json
import logging
import os
import re
import shutil
import socket
import subprocess
import time
from pathlib import Path
from typing import Any, Iterator

import httpx

from localmed.paths import data_dir, model_search_dirs, repo_root


class LLMError(Exception):
    pass


def validate_gguf(path: Path) -> dict[str, Any]:
    """Valida cabecera GGUF (magic + versión) sin cargar los pesos."""
    path = Path(path)
    if not path.is_file():
        raise LLMError("Archivo GGUF no encontrado")
    size = path.stat().st_size
    if size < 24:
        raise LLMError("El archivo es demasiado pequeño para ser un GGUF válido")
    with path.open("rb") as handle:
        magic = handle.read(4)
        if magic != b"GGUF":
            raise LLMError("El archivo no tiene la firma GGUF")
        version = struct_unpack_u32(handle.read(4))
        if version not in {1, 2, 3}:
            raise LLMError(f"Versión GGUF no soportada: {version}")
        tensor_count = struct_unpack_u64(handle.read(8))
        kv_count = struct_unpack_u64(handle.read(8))
    return {
        "path": str(path),
        "bytes": size,
        "version": version,
        "tensor_count": tensor_count,
        "metadata_kv_count": kv_count,
    }


def struct_unpack_u32(raw: bytes) -> int:
    import struct

    return int(struct.unpack("<I", raw)[0])


def struct_unpack_u64(raw: bytes) -> int:
    import struct

    return int(struct.unpack("<Q", raw)[0])


def find_llama_server() -> Path | None:
    env = os.environ.get("LOCALMED_LLAMA_SERVER")
    if env and Path(env).is_file():
        return Path(env)
    candidates = [
        repo_root() / "vendor" / "llama" / "llama-server",
        repo_root() / "vendor" / "llama" / "llama-server.exe",
        # Instalación de escritorio: llama.cpp va como recurso junto a la app.
        repo_root() / "llama" / "llama-server",
        repo_root() / "llama" / "llama-server.exe",
        repo_root() / "src" / "desktop" / "src-tauri" / "binaries" / "llama-server",
    ]
    which = shutil.which("llama-server")
    if which:
        candidates.append(Path(which))
    for vendor in (repo_root() / "vendor" / "llama", repo_root() / "llama"):
        if vendor.is_dir():
            for path in sorted(vendor.rglob("llama-server*")):
                if path.is_file() and (os.name == "nt" or os.access(path, os.X_OK)):
                    candidates.append(path)
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    return None


VISION_NAME_TAGS = ("vl", "vision", "llava", "smolvlm", "moondream", "qwen2-vl", "qwen2.5-vl")


def _is_vision_weight(path: Path) -> bool:
    name = path.name.lower()
    return "mmproj" in name or any(tag in name for tag in VISION_NAME_TAGS)


def find_gguf_model() -> Path | None:
    env = os.environ.get("LOCALMED_MODEL_PATH")
    if env and Path(env).is_file():
        return Path(env)
    active = data_dir() / "active_model.json"
    if active.is_file():
        try:
            record = json.loads(active.read_text(encoding="utf-8"))
            path = Path(record.get("path") or "")
            if path.is_file():
                return path
        except (OSError, json.JSONDecodeError, TypeError):
            pass
    ggufs: list[Path] = []
    for models in model_search_dirs():
        if models.is_dir():
            ggufs.extend(sorted(models.glob("*.gguf")) + sorted(models.rglob("*.gguf")))
    # Prefer text models over mmproj / VLM weights
    text = [p for p in ggufs if not _is_vision_weight(p) and "embed" not in p.name.lower()]
    # Deduplicate while preserving order
    seen: set[Path] = set()
    unique = []
    for path in text:
        resolved = path.resolve()
        if resolved not in seen:
            seen.add(resolved)
            unique.append(path)
    try:
        from localmed.catalog import catalog_filenames_evaluation_only

        blocked = catalog_filenames_evaluation_only()
    except Exception:
        blocked = set()
    commercial = [path for path in unique if path.name.lower() not in blocked]
    if commercial:
        return commercial[0]
    return unique[0] if unique else None


def find_vlm() -> tuple[Path | None, Path | None]:
    ggufs: list[Path] = []
    for models in model_search_dirs():
        if models.is_dir():
            ggufs.extend(models.rglob("*.gguf"))
    mmproj = next((p for p in ggufs if "mmproj" in p.name.lower()), None)
    vlm = next((p for p in ggufs if "mmproj" not in p.name.lower() and any(tag in p.name.lower() for tag in VISION_NAME_TAGS)), None)
    return vlm, mmproj


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def compute_args(gpu_available: bool) -> list[list[str]]:
    """Opciones de cómputo por orden de preferencia: GPU dedicada si la hay y, si falla, procesador.

    Con GPU, llama.cpp decide cuántas capas caben en la memoria de video libre.
    """
    layers = os.environ.get("LOCALMED_NGL")
    if layers is not None:
        return [["-ngl", layers]]
    cpu = ["--device", "none"]
    return [[], cpu] if gpu_available else [cpu]


class LlamaServer:
    def __init__(self) -> None:
        self.proc: subprocess.Popen | None = None
        self.port: int | None = None
        self.model_path: Path | None = None
        self.binary: Path | None = None
        self.last_error: str | None = None

    @property
    def base_url(self) -> str | None:
        if self.port:
            return f"http://127.0.0.1:{self.port}"
        return None

    def start(self, model_path: Path | None = None, extra_args: list[str] | None = None,
              mmproj: Path | None = None) -> bool:
        self.binary = find_llama_server()
        self.model_path = model_path or find_gguf_model()
        if not self.binary:
            self.last_error = "No se encontró el binario llama-server"
            return False
        if not self.model_path:
            self.last_error = "No se encontró un modelo GGUF en models/"
            return False
        hardware = {}
        try:
            from localmed.hardware import detect_hardware

            hardware = detect_hardware()
        except Exception:
            hardware = {}
        threads = os.environ.get("LOCALMED_THREADS") or str(hardware.get("recommended_threads") or max(1, (os.cpu_count() or 2) - 0))
        base = [
            str(self.binary),
            "-m", str(Path(self.model_path).resolve()),  # El proceso arranca en otra carpeta.
            "--host", "127.0.0.1",
            "-c", os.environ.get("LOCALMED_CTX", "4096"),
            "-t", str(threads),
            "--jinja",
        ]
        if mmproj:
            base.extend(["--mmproj", str(mmproj)])
        if extra_args:
            base.extend(extra_args)
        attempts = compute_args(bool(hardware.get("gpu_available")))
        for number, compute in enumerate(attempts, 1):
            self.port = free_port()
            try:
                self.proc = subprocess.Popen(
                    [*base, "--port", str(self.port), *compute],
                    # Sin PIPE: nadie lee esa salida y, al llenarse, el servidor se congela a mitad de una respuesta.
                    stdin=subprocess.DEVNULL,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    cwd=str(self.binary.parent),
                )
            except OSError as exc:
                self.last_error = str(exc)
                self.port = None
                return False
            self.last_error = None
            if self._wait_ready(timeout=120):
                return True
            self.last_error = self.last_error or "llama-server no respondió a tiempo"
            self.stop()
            if number < len(attempts):
                logging.getLogger("localmed").warning("El modelo no arrancó con la GPU; se usa el procesador.")
        return False

    def _wait_ready(self, timeout: int) -> bool:
        deadline = time.time() + timeout
        url = f"{self.base_url}/health"
        while time.time() < deadline:
            if self.proc and self.proc.poll() is not None:
                self.last_error = "llama-server terminó durante el arranque"
                return False
            try:
                response = httpx.get(url, timeout=1.5)
                # Mientras carga los pesos responde 503.
                if response.status_code < 500:
                    return True
            except httpx.HTTPError:
                pass
            time.sleep(0.4)
        return False

    def stop(self) -> None:
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=8)
            except subprocess.TimeoutExpired:
                self.proc.kill()
        self.proc = None
        self.port = None

    def chat(self, messages: list[dict[str, Any]], schema: dict[str, Any] | None = None,
             temperature: float = 0.2, max_tokens: int = 1800) -> str:
        if not self.base_url:
            raise LLMError("llama-server no está iniciado")
        payload: dict[str, Any] = {
            "model": "localmed",
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": False,
        }
        attempts = []
        if schema:
            attempts.append({
                **payload,
                "response_format": {
                    "type": "json_schema",
                    "json_schema": {"name": "localmed_output", "schema": schema, "strict": False},
                },
            })
            attempts.append({**payload, "response_format": {"type": "json_object"}})
        attempts.append({
            **payload,
            "messages": messages + [{
                "role": "system",
                "content": "Responde únicamente con un objeto JSON válido, sin markdown ni texto adicional.",
            }],
        })
        last_error = None
        for attempt in attempts:
            try:
                response = httpx.post(f"{self.base_url}/v1/chat/completions", json=attempt, timeout=300)
                if response.status_code >= 400:
                    last_error = response.text
                    continue
                content = response.json()["choices"][0]["message"]["content"]
                if content and content.strip():
                    return content
            except (httpx.HTTPError, KeyError, IndexError) as exc:
                last_error = str(exc)
        raise LLMError(f"Error llamando a llama-server: {last_error}")

    def chat_vision(self, prompt: str, image_paths: list[Path], schema: dict[str, Any] | None = None,
                    max_tokens: int = 1800) -> str:
        import base64

        content: list[dict[str, Any]] = [{"type": "text", "text": prompt}]
        for path in image_paths[:4]:
            raw = path.read_bytes()
            mime = "image/png" if path.suffix.lower() == ".png" else "image/jpeg"
            content.append({
                "type": "image_url",
                "image_url": {"url": f"data:{mime};base64,{base64.b64encode(raw).decode('ascii')}"},
            })
        return self.chat([{"role": "user", "content": content}], schema=schema, max_tokens=max_tokens)

    def stream_chat(self, messages: list[dict[str, Any]], temperature: float = 0.2,
                    max_tokens: int = 1800) -> Iterator[str]:
        if not self.base_url:
            raise LLMError("llama-server no está iniciado")
        payload = {
            "model": "localmed",
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": True,
        }
        with httpx.stream("POST", f"{self.base_url}/v1/chat/completions", json=payload, timeout=300) as response:
            response.raise_for_status()
            for line in response.iter_lines():
                if not line:
                    continue
                if line.startswith("data: "):
                    data = line[6:]
                    if data.strip() == "[DONE]":
                        break
                    try:
                        chunk = json.loads(data)
                        delta = chunk["choices"][0].get("delta", {}).get("content")
                        if delta:
                            yield delta
                    except (json.JSONDecodeError, KeyError, IndexError):
                        continue


class LlamaCppPythonAdapter:
    """Adaptador opcional in-process si llama-cpp-python está instalado."""

    def __init__(self) -> None:
        self.llm = None
        self.model_path: Path | None = None
        self.last_error: str | None = None
        self.base_url = "llama-cpp-python://local"

    def start(self, model_path: Path | None = None, extra_args: list[str] | None = None, mmproj: Path | None = None) -> bool:
        try:
            from llama_cpp import Llama
        except ImportError:
            self.last_error = "llama-cpp-python no está instalado"
            return False
        self.model_path = model_path or find_gguf_model()
        if not self.model_path:
            self.last_error = "No se encontró un modelo GGUF en models/"
            return False
        try:
            from localmed.hardware import detect_hardware

            hw = detect_hardware()
            n_threads = int(os.environ.get("LOCALMED_THREADS") or hw.get("recommended_threads") or 4)
            n_gpu_layers = int(os.environ.get("LOCALMED_NGL") or hw.get("recommended_gpu_layers") or 0)
            self.llm = Llama(
                model_path=str(self.model_path),
                n_ctx=int(os.environ.get("LOCALMED_CTX", "4096")),
                n_threads=n_threads,
                n_gpu_layers=n_gpu_layers,
                verbose=False,
            )
            return True
        except Exception as exc:
            self.last_error = str(exc)
            self.llm = None
            return False

    def stop(self) -> None:
        self.llm = None

    def chat(self, messages: list[dict[str, Any]], schema: dict[str, Any] | None = None,
             temperature: float = 0.2, max_tokens: int = 1800) -> str:
        if not self.llm:
            raise LLMError("llama-cpp-python no está iniciado")
        kwargs: dict[str, Any] = {
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        if schema:
            kwargs["response_format"] = {"type": "json_object"}
        result = self.llm.create_chat_completion(**kwargs)
        content = result["choices"][0]["message"]["content"]
        if not content:
            raise LLMError("llama-cpp-python no devolvió contenido")
        return content


class LocalGGUFLLM:
    """Runtime GGUF 100 % local: sidecar llama-server o llama-cpp-python."""

    def __init__(self) -> None:
        preferred = (os.environ.get("LOCALMED_LLM_ADAPTER") or "llama-server").strip().lower()
        self.adapter_name = preferred
        self.server = LlamaServer()
        self.cpp = LlamaCppPythonAdapter()
        self.runtime: LlamaServer | LlamaCppPythonAdapter = self.server
        self.model_path: Path | None = None
        self.last_error: str | None = None
        self.backend_label = "GGUF local"

    @property
    def base_url(self) -> str | None:
        return getattr(self.runtime, "base_url", None)

    @property
    def ready(self) -> bool:
        if isinstance(self.runtime, LlamaCppPythonAdapter):
            return bool(self.runtime.llm)
        return bool(self.server.base_url)

    def start(self, model_path: Path | None = None, extra_args: list[str] | None = None,
              mmproj: Path | None = None) -> bool:
        self.model_path = model_path or find_gguf_model()
        if self.model_path:
            try:
                validate_gguf(self.model_path)
            except LLMError as exc:
                self.last_error = str(exc)
                return False
        use_cpp = self.adapter_name in {"llama-cpp-python", "llama_cpp", "cpp"}
        if use_cpp:
            ok = self.cpp.start(model_path=self.model_path, extra_args=extra_args, mmproj=mmproj)
            if ok:
                self.runtime = self.cpp
                self.last_error = None
                return True
            self.last_error = self.cpp.last_error
        ok = self.server.start(model_path=self.model_path, extra_args=extra_args, mmproj=mmproj)
        self.runtime = self.server
        self.model_path = self.server.model_path
        self.last_error = None if ok else (self.server.last_error or self.last_error)
        if ok:
            self.adapter_name = "llama-server"
        return ok

    def stop(self) -> None:
        self.server.stop()
        self.cpp.stop()

    def chat(self, messages: list[dict[str, Any]], schema: dict[str, Any] | None = None,
             temperature: float = 0.2, max_tokens: int = 1800) -> str:
        return self.runtime.chat(messages, schema=schema, temperature=temperature, max_tokens=max_tokens)

    def stream_chat(self, messages: list[dict[str, Any]], temperature: float = 0.2, max_tokens: int = 1800) -> Iterator[str]:
        if isinstance(self.runtime, LlamaServer):
            yield from self.runtime.stream_chat(messages, temperature=temperature, max_tokens=max_tokens)
        else:
            yield self.runtime.chat(messages, temperature=temperature, max_tokens=max_tokens)

    def chat_vision(self, prompt: str, image_paths: list[Path], schema: dict[str, Any] | None = None,
                    max_tokens: int = 1800) -> str:
        if isinstance(self.runtime, LlamaServer):
            return self.runtime.chat_vision(prompt, image_paths, schema=schema, max_tokens=max_tokens)
        raise LLMError("La visión local requiere el sidecar llama-server")

    def probe(self) -> dict[str, Any]:
        if not self.ready:
            raise LLMError(self.last_error or "No hay runtime GGUF activo")
        raw = self.chat(
            [
                {"role": "system", "content": "Responde solo JSON."},
                {"role": "user", "content": 'Devuelve exactamente {"ok": true, "engine": "gguf-local"}'},
            ],
            temperature=0.0,
            max_tokens=64,
        )
        parsed = extract_json(raw)
        return {"ok": True, "engine": self.adapter_name, "model_path": str(self.model_path), "sample": parsed}


def _clinical_differentials(complaint: str, hits: list[dict[str, Any]]) -> list[dict[str, Any]]:
    text = (complaint or "").lower()
    catalog = [
        (["torac", "precordial", "opres"], ["Síndrome coronario agudo", "Disección aórtica", "Tromboembolismo pulmonar", "Pericarditis"]),
        (["disnea", "ahogo"], ["Insuficiencia cardíaca", "Neumonía", "TEP", "EPOC exacerbado"]),
        (["fiebre"], ["Sepsis", "Neumonía", "Infección urinaria", "Dengue u otra infección tropical"]),
    ]
    names: list[str] = []
    for keys, options in catalog:
        if any(key in text for key in keys):
            names = options
            break
    if not names:
        names = ["Cuadro clínico por caracterizar", "Causa grave a descartar según el motivo de consulta"]
    differentials = []
    for name in names:
        support = hits[0]["title"] if hits else complaint
        differentials.append({
            "name": name,
            "supports": [f"Motivo: {complaint}", f"Respaldo RAG: {support}"],
            "against": ["Requiere examen físico, estudios y revisión médica"],
            "likelihood": "por correlacionar",
        })
    return differentials


def _infer_cg_syndrome(case: dict[str, Any], hits: list[dict[str, Any]]) -> str:
    text = " ".join(
        str(x) for x in [
            case.get("motivo_consulta"),
            case.get("enfermedad_actual"),
            (case.get("examen_fisico") or {}).get("hallazgos_texto"),
        ] if x
    ).lower()
    mapping = [
        ("apendic", "apendicitis_aguda"),
        ("fosa iliaca", "apendicitis_aguda"),
        ("colang", "colangitis_aguda"),
        ("ictericia", "colangitis_aguda"),
        ("perfora", "ulcera_peptica_perforada"),
        ("isquem", "isquemia_mesenterica"),
        ("aneurisma", "aneurisma_aorta_roto"),
        ("obstruc", "obstruccion_intestinal"),
        ("hernia", "hernia_complicada"),
    ]
    for needle, syndrome in mapping:
        if needle in text:
            return syndrome
    if hits:
        return (hits[0].get("metadata") or {}).get("sindrome") or "sindrome_no_clasificado"
    return "sindrome_no_clasificado"


class MockLLM:
    """Genera JSON clínico plausible a partir del caso, reglas y fragmentos RAG."""

    def chat_json(self, module_id: str, case: dict[str, Any], hits: list[dict[str, Any]],
                  rules: dict[str, Any], schema_kind: str = "text") -> dict[str, Any]:
        from localmed.drafts import draft_cirugia, draft_ginecologia, draft_internal_medicine, draft_pediatria, draft_radiology

        if schema_kind == "radiology":
            return draft_radiology(case, hits, rules, vision_output=case.get("_vision_output"))
        if schema_kind == "cirugia" or module_id == "cirugia-general":
            return draft_cirugia(case, hits, rules)
        if module_id == "ginecologia_obstetricia":
            return draft_ginecologia(case, hits, rules)
        if module_id == "pediatria":
            return draft_pediatria(case, hits, rules)
        return draft_internal_medicine(case, hits, rules)

    def _text(self, module_id: str, case: dict[str, Any], hits: list[dict[str, Any]], rules: dict[str, Any]) -> dict[str, Any]:
        complaint = case.get("chief_complaint") or case.get("motivo") or "consulta clínica"
        age = case.get("age", "?")
        sex = case.get("sex", "?")
        summary = (
            f"Paciente {sex} de {str(age).removesuffix(".0")} años. Motivo: {complaint}. "
            f"Enfermedad actual: {case.get('history_present_illness') or 'no detallada'}."
        )
        differentials = _clinical_differentials(complaint, hits)
        if not differentials:
            differentials = [{
                "name": "Cuadro clínico por caracterizar",
                "supports": [str(complaint)],
                "against": ["Información insuficiente"],
                "likelihood": "indeterminada",
            }]
        citations = [
            {"source_id": h["source_id"], "title": h["title"], "section": h["section"], "chunk_id": h["chunk_id"]}
            for h in hits
        ]
        workup = ["Completar anamnesis y examen físico dirigido", "Revisar signos vitales y paraclínicos disponibles"]
        if hits:
            workup.append(f"Contrastar el caso con: {hits[0]['title']}")
        return {
            "module": module_id,
            "status": "draft",
            "ai_draft_banner": "BORRADOR GENERADO POR IA — PENDIENTE DE REVISIÓN MÉDICA",
            "case_summary": summary,
            "differentials": differentials,
            "red_flags": rules.get("red_flags") or [],
            "suggested_workup": workup,
            "suggested_questions": [
                "¿Hay signos de inestabilidad o deterioro agudo?",
                "¿Qué datos críticos faltan para descartar emergencias?",
            ],
            "missing_information": rules.get("missing_information") or [],
            "citations": citations,
            "notes": "Modo demostración (sin modelo GGUF instalado). El médico debe revisar cada punto.",
            "model_metadata": {
                "model_id": "mock-llm",
                "module_version": "0.1.0",
                "processed_offline": True,
                "mode": "mock",
            },
        }

    def _cirugia(self, case: dict[str, Any], hits: list[dict[str, Any]], rules: dict[str, Any]) -> dict[str, Any]:
        from datetime import datetime, timezone

        demo = case.get("demografia") or {}
        citations = []
        for hit in hits:
            meta = hit.get("metadata") or {}
            citations.append({
                "chunk_id": hit["chunk_id"],
                "source_id": meta.get("source_id") or hit.get("doc_id"),
                "fuente": meta.get("fuente") or hit.get("title"),
                "anio": int(meta.get("anio") or 2020),
                "seccion": meta.get("seccion") or hit.get("section") or "",
                "license": meta.get("license") or "CC BY 4.0",
            })
        flags = []
        for flag in rules.get("red_flags") or []:
            flags.append({
                "id": flag.get("id"),
                "label": flag.get("label"),
                "severity": flag.get("severity") if flag.get("severity") in {"emergente", "urgente"} else "urgente",
                "source": "rule",
                "immediate_action": flag.get("immediate_action") or flag.get("reason"),
                "source_id": flag.get("source_id") or "local-rule",
            })
        syndrome = _infer_cg_syndrome(case, hits)
        syndrome_diffs = {
            "apendicitis_aguda": ["Apendicitis aguda", "Adenitis mesentérica", "Cólico ureteral derecho", "Patología ginecológica si aplica"],
            "colangitis_aguda": ["Colangitis aguda", "Colecistitis aguda", "Pancreatitis biliar"],
            "obstruccion_intestinal": ["Obstrucción intestinal", "Íleo", "Hernia complicada"],
        }
        diffs = []
        for name in syndrome_diffs.get(syndrome, ["Cuadro quirúrgico por caracterizar", "Causa grave a descartar"]):
            diffs.append({
                "diagnostico": name,
                "supports": [case.get("motivo_consulta") or "", case.get("enfermedad_actual") or ""],
                "against": ["Requiere examen físico completo y valoración presencial"],
                "suggested_test": "Valoración quirúrgica y estudios dirigidos",
            })
        missing = rules.get("missing_information_structured") or [
            {"field": "dato_clinico", "reason": msg, "source_id": "local-rule"}
            for msg in (rules.get("missing_information") or [])
        ]
        return {
            "status": "draft",
            "ai_draft_banner": "BORRADOR GENERADO POR IA — PENDIENTE DE REVISIÓN MÉDICA",
            "case_id": case.get("case_id") or "CASO",
            "fase": case.get("fase") or "preoperatoria",
            "sindrome": _infer_cg_syndrome(case, hits),
            "urgencia": case.get("urgencia_estimada") or "urgente",
            "conducta_sugerida": "quirurgico_urgente" if flags else "requiere_valoracion_medica",
            "conducta_detalle": "Borrador de apoyo: el cirujano debe confirmar la conducta en valoración presencial.",
            "case_summary": (
                f"Paciente {demo.get('sexo', '?')} de {demo.get('edad', '?')} años. "
                f"{case.get('motivo_consulta', '')}. {case.get('enfermedad_actual') or ''} "
                f"{(case.get('examen_fisico') or {}).get('hallazgos_texto') or ''}"
            ).strip(),
            "red_flags": flags,
            "differentials": diffs or [{"diagnostico": "Cuadro por caracterizar", "supports": [], "against": [], "suggested_test": "Valoración presencial"}],
            "suggested_workup": ["Completar examen físico y paraclínicos dirigidos", "Correlacionar con fragmentos RAG citados"],
            "missing_information": missing,
            "escalas": [{"nombre": "No calculada automáticamente", "calculable": False, "valor": None, "interpretacion": "El médico debe calcular escalas con datos completos", "datos_faltantes": []}],
            "citations": citations,
            "model_metadata": {
                "engine": "mock-llm",
                "mode": "rules_and_rag_draft",
                "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
                "rag_chunks_retrieved": len(hits),
            },
        }

    def _radiology(self, case: dict[str, Any], hits: list[dict[str, Any]], rules: dict[str, Any]) -> dict[str, Any]:
        ctx = case.get("clinical_context") or {}
        study_type = case.get("study_type") or "RX_TORAX"
        vision = bool(case.get("vision_available") or case.get("vision_findings"))
        notice = None if case.get("vision_available") else (
            "La interpretación automática de píxeles requiere un modelo de visión local. "
            "Este borrador usa metadatos, calidad, contexto clínico y, si existen, hallazgos preliminares aportados."
        )
        quality = case.get("image_quality") or {}
        non_dicom = any((img.get("format") or "").upper() in {"PNG", "JPG", "JPEG"} for img in case.get("images") or [])
        limitations = list(quality.get("notes") or [])
        if notice:
            limitations.append(notice)
        suspicious = []
        for item in case.get("vision_findings") or []:
            suspicious.append({
                "finding": item.get("label"),
                "location": item.get("location") or "no especificada",
                "severity_descriptor": item.get("notes") or "hallazgo preliminar aportado",
                "confidence": item.get("confidence_band") or "baja",
                "confidence_reason": "Hallazgo preliminar; requiere lectura médica directa de la imagen.",
            })
        if not suspicious:
            suspicious.append({
                "finding": "Lectura de imagen pendiente de modelo de visión o del médico",
                "location": case.get("body_region") or "estudio",
                "severity_descriptor": "no concluyente",
                "confidence": "baja",
                "confidence_reason": notice or "Sin hallazgos preliminares de visión.",
            })
        citations = []
        for hit in hits:
            meta = hit.get("metadata") or {}
            citations.append({
                "chunk_id": hit["chunk_id"],
                "doc_id": hit.get("doc_id") or meta.get("doc_id") or hit.get("source_id"),
                "section": hit["section"],
                "source_ids": meta.get("source_ids") or [],
            })
        red_flags = []
        for flag in rules.get("red_flags") or []:
            red_flags.append({
                "rule_id": flag.get("rule_id") or flag.get("id") or "RF-LOCAL",
                "label": flag.get("label"),
                "severity": "critica" if str(flag.get("severity")) in {"critica", "critical"} else "alta",
                "source": "rule",
                "reason": flag.get("reason"),
                "requires_immediate_communication": bool(flag.get("requires_immediate_communication")),
                "suggested_action": flag.get("suggested_action") or flag.get("reason"),
            })
        suspicion = ctx.get("clinical_suspicion") or "sospecha no especificada"
        age = ctx.get("age_years", ctx.get("age", "?"))
        return {
            "module": "radiologia",
            "study_id": case.get("study_id"),
            "status": "draft",
            "ai_draft_banner": "BORRADOR GENERADO POR IA — PENDIENTE DE REVISIÓN Y FIRMA MÉDICA",
            "vision_notice": notice,
            "technical_quality": {
                "adequacy": "adecuada" if quality.get("adequate", True) else "suboptima",
                "non_dicom_warning": non_dicom,
                "limitations": limitations or ["Sin limitaciones técnicas registradas."],
            },
            "structured_description": {
                "tecnica": f"Estudio {study_type}. Proyecciones: {', '.join(case.get('projections') or []) or 'no especificadas'}.",
                "hallazgos": "Descripción automática limitada sin modelo de visión; el médico debe leer la imagen.",
            },
            "suspicious_findings": suspicious,
            "red_flags": red_flags,
            "clinical_correlation": {
                "concordance_with_suspicion": "parcial",
                "summary": (
                    f"Paciente {ctx.get('sex', '?')} de {age} años. "
                    f"Motivo: {ctx.get('chief_complaint', '')}. Sospecha: {suspicion}. {notice or ''}"
                ).strip(),
                "differentials": [
                    {"name": suspicion, "supports": ["Contexto clínico referido"], "against": ["Falta lectura directa de la imagen"]},
                    {"name": "Hallazgos inespecíficos", "supports": ["Calidad y metadatos disponibles"], "against": ["Sin interpretación visual automática"]},
                ],
                "suggested_next_steps": [
                    "Se sugiere correlacionar con la lectura directa de la imagen y el examen físico.",
                    "Considerar proyecciones faltantes si la calidad es subóptima.",
                ],
            },
            "report_draft": {
                "indication": f"{ctx.get('sex', '')} de {age} años. {ctx.get('chief_complaint', '')}. Sospecha: {suspicion}.",
                "technique": f"{study_type}. {'; '.join(limitations[:3])}",
                "comparison": ctx.get("prior_report_text") or case.get("prior_report") or "No se dispone de estudios previos para comparación.",
                "findings": "Pendiente de lectura médica directa. " + (notice or ""),
                "impression": [
                    f"Correlación preliminar con la sospecha de {suspicion}.",
                    "Hallazgos de imagen no confirmados de forma autónoma.",
                ],
                "recommendations": "Borrador para revisión y firma médica. Correlacionar con la clínica.",
            },
            "anti_omission_checklist": {
                "technical_quality_checked": True,
                "devices_checked": True,
                "clinical_question_answered": True,
                "pertinent_negatives_included": False,
                "red_flags_screened": True,
                "citations_verified": bool(citations),
            },
            "citations": citations,
            "missing_information": (rules.get("missing_information") or []) + (
                ["No hay modelo de visión local: la interpretación de píxeles queda a cargo del médico."] if notice else []
            ),
            "model_metadata": {
                "model_id": "mock-llm",
                "vision_model_id": "none",
                "module_version": "0.1.0",
                "rag_index_version": "local",
                "processed_offline": True,
            },
            "urgent_flags": red_flags,
            "findings": suspicious,
            "image_quality": quality,
        }


JSON_BLOCK = re.compile(r"\{.*\}", re.DOTALL)


def extract_json(text: str) -> dict[str, Any]:
    text = (text or "").strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?", "", text).strip()
        text = re.sub(r"```$", "", text).strip()
    try:
        parsed = json.loads(text)
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError:
        pass
    match = JSON_BLOCK.search(text)
    if not match:
        raise LLMError("El modelo no devolvió JSON")
    parsed = json.loads(match.group(0))
    if not isinstance(parsed, dict):
        raise LLMError("El modelo no devolvió un objeto JSON")
    return parsed
