from __future__ import annotations

import hashlib
import json
import logging
import os
import re
import secrets
import threading
import uuid
from pathlib import Path
from typing import Any, Literal

import numpy as np

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import FileResponse, JSONResponse, Response, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from localmed import __version__
from localmed import ask as ask_engine
from localmed import chat as chat_engine
from localmed import learning, urgency
from localmed.clinical_nlp import affirmed, canon
from localmed.constants import API_PREFIX, APP_NAME
from localmed.db import audit, connect, row_to_dict, utcnow
from localmed.embeddings import Embedder
from localmed.export import export_result
from localmed.hardware import detect_hardware
from localmed.licensing import LicenseError, activate_license, license_status, module_enabled
from localmed.crypto import CryptoError, decrypt_json, decrypt_text, encrypt_json, encrypt_text, encryption_status, set_passphrase, unlock_with_passphrase
from localmed.llm import LlamaServer, LocalGGUFLLM, find_gguf_model, find_llama_server, find_vlm
from localmed.model_manager import (
    activate_model,
    cancel_download,
    delete_model,
    get_job,
    import_gguf,
    list_models,
    start_download,
)
from localmed.modules import discover_modules
from localmed.orchestrator import Orchestrator, new_case_id, persist_case, validate_against
from localmed.paths import data_dir, repo_root
from localmed.radiology import (
    DicomCodecError,
    deidentify_dicom,
    dicom_codecs,
    load_image,
    load_pixels,
    new_study_id,
    pixel_stats,
    quality_check,
    render_window_png,
    save_pixels,
    save_upload,
    sha256_file,
    to_preview_png,
)
from localmed.vision_onnx import classify_chest, find_chest_onnx
from localmed.alerts import evaluate_alerts
from localmed.checklists import checklist_status, get_checklist, load_checklists
from localmed.export import render_text
from localmed.rag import build_index, ensure_index
from localmed.scales import compute_scale, load_scale_defs, public_scale


class AnalyzeBody(BaseModel):
    module_id: str
    input: dict[str, Any]
    case_id: str | None = None


class ExportBody(BaseModel):
    format: str = "pdf"


class ScaleComputeBody(BaseModel):
    scale_id: str
    inputs: dict[str, Any] = Field(default_factory=dict)


class EncounterBody(BaseModel):
    module_id: str | None = None
    input: dict[str, Any] | None = None
    step: str | None = None
    scales: dict[str, Any] = Field(default_factory=dict)
    checklists: dict[str, Any] = Field(default_factory=dict)
    inserted_notes: list[str] = Field(default_factory=list)


class AlertBody(BaseModel):
    module_id: str
    input: dict[str, Any] = Field(default_factory=dict)
    scales: dict[str, Any] = Field(default_factory=dict)
    checklists: dict[str, Any] = Field(default_factory=dict)


class ValidateBody(BaseModel):
    edited: dict[str, Any] | None = None
    notes: str | None = None
    physician_name: str = "Médico tratante"
    urgent_flags_acknowledged: bool = False
    critical_communication_log: dict[str, Any] | None = None


class AskBody(BaseModel):
    question: str = Field(min_length=3, max_length=600)


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=8000)


class ChatBody(BaseModel):
    messages: list[ChatMessage] = Field(min_length=1, max_length=60)


class LearningBody(BaseModel):
    enabled: bool


class CriticalCommunicationBody(BaseModel):
    notified_physician: str = ""
    channel: str = "telefono"
    notified_at: str | None = None
    read_back_confirmed: bool = False
    notes: str = ""
    required: bool | None = None


class SettingsState:
    def __init__(self) -> None:
        self.token = os.environ.get("LOCALMED_API_TOKEN") or secrets.token_urlsafe(24)
        self.mock = os.environ.get("LOCALMED_MOCK_LLM", "").lower() in {"1", "true", "yes"}
        self.conn = connect()
        learning.reload(self.conn)
        self.modules = discover_modules()
        self.embedder = urgency.use(Embedder())
        self.llama = LocalGGUFLLM()
        self.vision = LlamaServer()
        self.llama_started = False
        self.llama_starting = False
        self.vision_started = False
        for module_id in self.modules:
            try:
                ensure_index(module_id, embedder=self.embedder)
            except Exception:
                pass
        self.orchestrator = Orchestrator(self.modules, self.llama, mock=True, vision_runtime=None)
        self.library_status = "preparando"
        threading.Thread(target=self._build_library, name="localmed-library", daemon=True).start()
        if not self.mock:
            # No bloquear /health ni /session: en un portátil con GGUF, llama-server
            # puede tardar más que el tiempo de espera de la interfaz (sobre todo
            # en el primer arranque, con Defender revisando las DLL).
            self.llama_starting = True
            self.mock = True
            threading.Thread(target=self._boot_llm, name="localmed-llm-boot", daemon=True).start()

    def _build_library(self) -> None:
        """La biblioteca es grande: se indexa aparte para no demorar el arranque."""
        self.library_status = "preparando"
        try:
            self.library_status = "lista" if ensure_index(ask_engine.LIBRARY, embedder=self.embedder)["chunk_count"] else "ausente"
        except Exception:  # noqa: BLE001 - sin biblioteca, las preguntas usan las fuentes de cada especialidad.
            logging.getLogger("localmed").exception("No se pudo indexar la biblioteca general")
            self.library_status = "error"

    def _boot_llm(self) -> None:
        try:
            started = self.llama.start()
            self.llama_started = started
            if started:
                self.mock = False
                self.orchestrator = Orchestrator(
                    self.modules,
                    self.llama,
                    mock=False,
                    vision_runtime=self.orchestrator.vision_runtime,
                )
            else:
                self.mock = True
        except Exception as exc:  # noqa: BLE001
            self.llama_started = False
            self.mock = True
            self.llama.last_error = str(exc)
        finally:
            self.llama_starting = False

    def reload_llm(self) -> dict[str, Any]:
        self.llama.stop()
        forced_mock = os.environ.get("LOCALMED_MOCK_LLM", "").lower() in {"1", "true", "yes"}
        self.mock = forced_mock
        self.llama_started = False
        if not self.mock:
            self.llama_started = self.llama.start()
            if not self.llama_started:
                self.mock = True
        self.orchestrator = Orchestrator(self.modules, self.llama, mock=self.mock, vision_runtime=self.orchestrator.vision_runtime)
        return {
            "mock_llm": self.mock,
            "started": self.llama_started,
            "model_path": str(self.llama.model_path) if self.llama.model_path else None,
            "error": self.llama.last_error,
        }

    def reload_embedder(self) -> None:
        self.embedder = urgency.use(Embedder())
        for module_id in self.modules:
            try:
                ensure_index(module_id, embedder=self.embedder)
            except Exception:
                pass
        self._build_library()

    def ensure_vision(self) -> bool:
        if self.vision_started and self.vision.base_url:
            return True
        if os.environ.get("LOCALMED_MOCK_LLM", "").lower() in {"1", "true", "yes"}:
            return False
        vlm, mmproj = find_vlm()
        if not (vlm and mmproj):
            self.vision.last_error = "No hay modelo de visión GGUF + mmproj en models/"
            return False
        self.vision_started = self.vision.start(
            model_path=vlm,
            mmproj=mmproj,
            extra_args=["-c", os.environ.get("LOCALMED_VLM_CTX", "4096")],
        )
        if self.vision_started:
            self.orchestrator.vision_runtime = self.vision
        return self.vision_started


ALLOWED_ORIGINS = [
    "tauri://localhost",
    "http://tauri.localhost",
    "https://tauri.localhost",
    "http://localhost:1420",
    "http://127.0.0.1:1420",
    "http://localhost:8765",
    "http://127.0.0.1:8765",
]
ALLOWED_HOSTS = ["127.0.0.1", "localhost", "[::1]", "testserver"]

STATE: SettingsState | None = None


def get_state() -> SettingsState:
    global STATE
    if STATE is None:
        STATE = SettingsState()
    return STATE


def create_app() -> FastAPI:
    app = FastAPI(title=APP_NAME, version=__version__)
    app.add_middleware(
        CORSMiddleware,
        # Solo la app de escritorio (Tauri) y el servidor de desarrollo. Con "*", cualquier
        # página abierta en el navegador podría pedir el token y leer historias clínicas.
        allow_origins=ALLOWED_ORIGINS,
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
        # La app empaquetada (Tauri/WebView2) llama al núcleo en otro origen.
        # Sin expose_headers el visor no puede leer X-Rows/X-Cols y createImageData(0,0) tumba la UI.
        expose_headers=[
            "X-Rows",
            "X-Cols",
            "X-Dtype",
            "X-Min",
            "X-Max",
            "X-Photometric",
            "X-Window-Center",
            "X-Window-Width",
            "X-Frames",
            "X-Frame",
            "X-Source-Type",
            "X-Pixel-Spacing-Row",
            "X-Pixel-Spacing-Col",
        ],
    )

    # Evita el "DNS rebinding": un dominio ajeno que resuelve a 127.0.0.1.
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=ALLOWED_HOSTS)

    @app.middleware("http")
    async def auth_middleware(request: Request, call_next):
        path = request.url.path
        public = {f"{API_PREFIX}/health", f"{API_PREFIX}/session"}
        is_preflight = request.method == "OPTIONS"
        if (
            path.startswith("/api/")
            and not is_preflight
            and path not in public
            and "/radiology/preview/" not in path
        ):
            state = get_state()
            token = request.headers.get("X-Localmed-Token") or request.headers.get("Authorization", "").removeprefix("Bearer ").strip()
            if token != state.token:
                return JSONResponse({"detail": "Token de sesión inválido"}, status_code=401)
        return await call_next(request)

    @app.on_event("startup")
    def _startup() -> None:
        get_state()

    @app.on_event("shutdown")
    def _shutdown() -> None:
        state = get_state()
        state.llama.stop()
        state.vision.stop()
        state.conn.close()
        learning.clear_memory()

    @app.get(f"{API_PREFIX}/health")
    def health() -> dict[str, Any]:
        state = get_state()
        vlm, mmproj = find_vlm()
        return {
            "status": "ok",
            "app": APP_NAME,
            "offline": True,
            "mock_llm": state.mock,
            "llm_starting": bool(getattr(state, "llama_starting", False)),
            "llm_backend": "demo" if state.mock else "gguf-local",
            "llm_badge": (
                "Modo demostración (sin modelo GGUF instalado)"
                if state.mock
                else "GGUF local"
            ),
            "llm_adapter": getattr(state.llama, "adapter_name", None),
            "llama_server": bool(state.llama.base_url),
            "llama_error": state.llama.last_error,
            "model_path": str(find_gguf_model()) if find_gguf_model() else None,
            "llama_binary": str(find_llama_server()) if find_llama_server() else None,
            "embedding_backend": state.embedder.backend,
            "retrieval_mode": state.embedder.retrieval_mode,
            "encryption": encryption_status(),
            "vision_model": str(vlm) if vlm else None,
            "vision_mmproj": str(mmproj) if mmproj else None,
            "vision_ready": bool(state.vision_started and state.vision.base_url),
            "vision_available": bool(vlm and mmproj),
            "vision_error": state.vision.last_error,
            "hardware": detect_hardware(),
            "modules_loaded": list(state.modules),
            "built_with_llama": "Built with Llama",
        }

    @app.get(f"{API_PREFIX}/session")
    def session(request: Request) -> dict[str, Any]:
        host = request.client.host if request.client else ""
        if host not in {"127.0.0.1", "::1", "localhost", "testclient"}:
            raise HTTPException(403, "La sesión solo se entrega en localhost")
        return {"token": get_state().token}

    @app.get(f"{API_PREFIX}/license")
    def get_license() -> dict[str, Any]:
        return license_status(get_state().conn)

    @app.post(f"{API_PREFIX}/license/trial")
    def activate_trial() -> dict[str, Any]:
        candidates = [
            repo_root() / "tools" / "license-issuer" / "samples" / "trial.lic",
            repo_root() / "licenses" / "trial.lic",
            repo_root() / "trial.lic",
        ]
        path = next((item for item in candidates if item.is_file()), None)
        if not path:
            raise HTTPException(404, "No se encontró la licencia de prueba del prototipo")
        try:
            return activate_license(get_state().conn, path.read_bytes())
        except (LicenseError, json.JSONDecodeError) as exc:
            raise HTTPException(400, str(exc)) from exc

    @app.post(f"{API_PREFIX}/license/activate")
    async def activate(request: Request) -> dict[str, Any]:
        raw = await request.body()
        try:
            return activate_license(get_state().conn, raw)
        except (LicenseError, json.JSONDecodeError) as exc:
            raise HTTPException(400, str(exc)) from exc

    @app.get(f"{API_PREFIX}/modules")
    def list_modules() -> dict[str, Any]:
        state = get_state()
        license_info = license_status(state.conn)
        items = []
        for module in state.modules.values():
            items.append(
                {
                    "id": module.id,
                    "name": module.name,
                    "version": module.manifest.get("version"),
                    "description": module.manifest.get("description"),
                    "requires_images": module.manifest.get("requires_images", False),
                    "enabled": module_enabled(state.conn, module.id) if license_info.get("valid") else False,
                    "modes": module.manifest.get("modes", []),
                }
            )
        return {"license": license_info, "modules": items}

    @app.get(f"{API_PREFIX}/modules/{{module_id}}")
    def get_module(module_id: str) -> dict[str, Any]:
        module = _module(module_id)
        return {
            "id": module.id,
            "manifest": module.manifest,
            "input_schema": module.input_schema,
            "output_schema": module.output_schema,
            "templates": list(module.templates),
            "template_texts": module.templates,
            "lexicon": module.lexicon,
        }

    @app.post(f"{API_PREFIX}/cases")
    def create_case(body: AnalyzeBody) -> dict[str, Any]:
        _require_module(body.module_id)
        case_id = body.case_id or new_case_id()
        persist_case(get_state().conn, case_id, body.module_id, body.input, None, "created")
        return {"id": case_id, "module_id": body.module_id, "status": "created"}

    @app.get(f"{API_PREFIX}/cases")
    def list_cases() -> dict[str, Any]:
        rows = get_state().conn.execute("SELECT id, module_id, title, status, created_at, updated_at FROM cases ORDER BY updated_at DESC LIMIT 50").fetchall()
        items = []
        for row in rows:
            item = row_to_dict(row) or {}
            item["title"] = decrypt_text(item.get("title"))
            items.append(item)
        return {"cases": items}

    @app.get(f"{API_PREFIX}/cases/{{case_id}}")
    def get_case(case_id: str) -> dict[str, Any]:
        row = get_state().conn.execute("SELECT * FROM cases WHERE id = ?", (case_id,)).fetchone()
        if not row:
            raise HTTPException(404, "Caso no encontrado")
        data = row_to_dict(row)
        data["title"] = decrypt_text(data.get("title"))
        data["input"] = decrypt_json(data.pop("input_json"))
        data["output"] = decrypt_json(data["output_json"]) if data.get("output_json") else None
        data["edited"] = decrypt_json(data["edited_json"]) if data.get("edited_json") else None
        if data.get("encounter_json"):
            data["encounter"] = decrypt_json(data.get("encounter_json"))
        return data

    @app.post(f"{API_PREFIX}/cases/{{case_id}}/analyze")
    def analyze_case(case_id: str, body: AnalyzeBody) -> StreamingResponse:
        module = _require_module(body.module_id)
        case_input = body.input
        if body.module_id == "cirugia-general":
            case_input = _normalize_cg_input(case_input, case_id)
        elif body.module_id in {"medicina-interna", "pediatria", "ginecologia_obstetricia"}:
            case_input = _sanitize_vitals(case_input)
            if body.module_id == "ginecologia_obstetricia":
                case_input = _sanitize_obgyn_numbers(case_input)
        persist_case(get_state().conn, case_id, body.module_id, case_input, None, "analyzing")

        def events():
            output = None
            failed = False
            try:
                for event in get_state().orchestrator.analyze_text(module, case_input):
                    if event.get("event") == "result":
                        output = event["data"]
                    if event.get("event") == "error":
                        failed = True
                    yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"
            except Exception as exc:  # noqa: BLE001 - la interfaz debe enterarse; si no, queda esperando.
                logging.getLogger("localmed").exception("Falló el análisis del caso %s", case_id)
                failed, output = True, None
                event = {"event": "error", "message": f"El análisis falló: {type(exc).__name__}. El caso quedó guardado."}
                yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"
            if output:
                persist_case(get_state().conn, case_id, body.module_id, case_input, output, "draft")
            elif failed:
                persist_case(get_state().conn, case_id, body.module_id, case_input, None, "error")

        return StreamingResponse(events(), media_type="text/event-stream")

    @app.post(f"{API_PREFIX}/analyze")
    def analyze_now(body: AnalyzeBody) -> StreamingResponse:
        case_id = body.case_id or new_case_id()
        return analyze_case(case_id, body)

    @app.put(f"{API_PREFIX}/cases/{{case_id}}/validate")
    def validate_case(case_id: str, body: ValidateBody) -> dict[str, Any]:
        row = get_state().conn.execute("SELECT * FROM cases WHERE id = ?", (case_id,)).fetchone()
        if not row:
            raise HTTPException(404, "Caso no encontrado")
        edited = body.edited or (decrypt_json(row["output_json"]) if row["output_json"] else {})
        edited["status"] = "validated"
        edited["validated_by"] = body.physician_name
        edited["validated_at"] = utcnow()
        get_state().conn.execute(
            "UPDATE cases SET status=?, edited_json=?, updated_at=? WHERE id=?",
            ("validated", encrypt_json(edited), utcnow(), case_id),
        )
        get_state().conn.commit()
        audit(get_state().conn, "case.validate", "case", case_id, {"physician": body.physician_name})
        learned = learning.learn_safely(get_state().conn, case_id, row["module_id"], decrypt_json(row["input_json"]) or {})
        if learned:
            audit(get_state().conn, "learning.add", "case", case_id)
        return {"id": case_id, "status": "validated", "edited": edited, "learned": learned}

    @app.get(f"{API_PREFIX}/ask")
    def ask_status() -> dict[str, Any]:
        state = get_state()
        return {"library": state.library_status, "llm_ready": not state.mock, "llm_starting": state.llama_starting,
                "model": Path(state.llama.model_path).name if not state.mock and state.llama.model_path else None}

    def searchable_modules(state: SettingsState) -> list[str]:
        modules = [module_id for module_id in state.modules if module_enabled(state.conn, module_id)]
        if not modules:
            raise HTTPException(402, "Licencia ausente o vencida")
        if state.library_status == "lista":
            modules.append(ask_engine.LIBRARY)
        return modules

    def event_stream(source: Any, failure: str) -> StreamingResponse:
        def events():
            try:
                for event in source:
                    yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"
            except Exception as exc:  # noqa: BLE001
                logging.getLogger("localmed").error("%s: %s", failure, type(exc).__name__)
                event = {"event": "error", "message": f"No se pudo responder: {type(exc).__name__}."}
                yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"

        return StreamingResponse(events(), media_type="text/event-stream")

    @app.post(f"{API_PREFIX}/ask")
    def ask(body: AskBody) -> StreamingResponse:
        state = get_state()
        modules = searchable_modules(state)
        # Se registra que hubo una consulta, no su texto: puede traer datos del paciente.
        audit(state.conn, "ask", "ask", None, {"model": not state.mock})
        return event_stream(
            ask_engine.answer(body.question.strip(), modules, state.embedder, None if state.mock else state.llama),
            "Falló una pregunta libre",
        )

    @app.post(f"{API_PREFIX}/chat")
    def chat(body: ChatBody) -> StreamingResponse:
        state = get_state()
        modules = searchable_modules(state)
        messages = [{"role": m.role, "content": m.content} for m in body.messages]
        last = messages[-1]
        if last["role"] != "user" or not last["content"].strip():
            raise HTTPException(422, "El último mensaje debe ser una pregunta")
        if len(last["content"]) > 2000:
            raise HTTPException(422, "La pregunta es demasiado larga: máximo 2000 caracteres")
        if state.mock:
            raise HTTPException(503, "El modelo local está arrancando" if state.llama_starting else "No hay un modelo local activo")
        audit(state.conn, "chat", "ask", None, {"turns": len(messages)})
        return event_stream(chat_engine.reply(messages, modules, state.embedder, state.llama), "Falló el chat con la IA")

    @app.get(f"{API_PREFIX}/learning")
    def learning_status() -> dict[str, Any]:
        return learning.status(get_state().conn)

    @app.put(f"{API_PREFIX}/learning")
    def learning_toggle(body: LearningBody) -> dict[str, Any]:
        learning.set_enabled(get_state().conn, body.enabled)
        audit(get_state().conn, "learning.toggle", "settings", None, {"enabled": body.enabled})
        return learning.status(get_state().conn)

    @app.delete(f"{API_PREFIX}/learning/{{case_id}}")
    def learning_forget(case_id: str) -> dict[str, Any]:
        if not learning.forget(get_state().conn, case_id):
            raise HTTPException(404, "Ese aprendizaje ya no existe")
        audit(get_state().conn, "learning.forget", "case", case_id)
        return learning.status(get_state().conn)

    @app.post(f"{API_PREFIX}/cases/{{case_id}}/export")
    def export_case(case_id: str, body: ExportBody) -> FileResponse:
        row = get_state().conn.execute("SELECT * FROM cases WHERE id = ?", (case_id,)).fetchone()
        if not row:
            raise HTTPException(404, "Caso no encontrado")
        payload = _with_encounter(decrypt_json(row["edited_json"] or row["output_json"] or "") or {}, row)
        path = export_result(case_id, payload, body.format, radiology=row["module_id"] == "radiologia")
        return FileResponse(path, filename=path.name)

    @app.get(f"{API_PREFIX}/cases/{{case_id}}/note")
    def case_note(case_id: str) -> dict[str, Any]:
        row = get_state().conn.execute("SELECT * FROM cases WHERE id = ?", (case_id,)).fetchone()
        if not row:
            raise HTTPException(404, "Caso no encontrado")
        payload = _with_encounter(decrypt_json(row["edited_json"] or row["output_json"] or "") or {}, row)
        return {"case_id": case_id, "text": render_text(payload, "BORRADOR GENERADO POR IA — PENDIENTE DE REVISIÓN MÉDICA")}

    @app.get(f"{API_PREFIX}/sources")
    def sources() -> dict[str, Any]:
        from localmed.paths import sources_dir

        items = []
        cg_sources = sources_dir() / "cirugia-general" / "sources.json"
        if cg_sources.is_file():
            data = json.loads(cg_sources.read_text(encoding="utf-8"))
            for src in data.get("sources") or []:
                items.append({
                    "module": "cirugia-general",
                    "source_id": src.get("source_id"),
                    "title": src.get("title"),
                    "year": src.get("year"),
                    "license": src.get("license"),
                    "url": src.get("url"),
                    "attribution": f"{src.get('title')} ({src.get('year')}). {src.get('license')}. {src.get('url')}",
                })
        rad_catalog = sources_dir() / "radiologia" / "sources_catalog.json"
        if rad_catalog.is_file():
            data = json.loads(rad_catalog.read_text(encoding="utf-8"))
            for src in data.get("sources") or []:
                items.append({
                    "module": "radiologia",
                    "source_id": src.get("source_id"),
                    "title": src.get("title"),
                    "year": src.get("year"),
                    "license": src.get("license"),
                    "url": src.get("url"),
                    "redistribution": src.get("redistribution_in_software"),
                })
        obgyn_sources = sources_dir() / "ginecologia_obstetricia" / "sources.json"
        if obgyn_sources.is_file():
            data = json.loads(obgyn_sources.read_text(encoding="utf-8"))
            for src in data.get("sources") or []:
                items.append({
                    "module": "ginecologia_obstetricia",
                    "source_id": src.get("source_id"),
                    "title": src.get("title"),
                    "year": src.get("year"),
                    "license": src.get("license"),
                    "url": src.get("url"),
                    "attribution": f"{src.get('title')} ({src.get('year')}). {src.get('license')}. {src.get('url')}",
                })
        items.extend(_catalog_sources("medicina-interna", sources_dir() / "medicina-interna" / "catalogo-fuentes-y-licencias.md"))
        items.extend(_catalog_sources("pediatria", sources_dir() / "pediatria" / "catalogo-fuentes-y-licencias.md"))
        library_path = sources_dir() / ask_engine.LIBRARY / "sources.json"
        library = json.loads(library_path.read_text(encoding="utf-8")).get("sources") or [] if library_path.is_file() else []
        return {
            "library": library,
            "library_note": "Biblioteca general: cortesía de MedlinePlus de la National Library of Medicine; fichas de medicamentos de openFDA (CC0), no validadas para uso clínico por la FDA; guías con licencia CC BY, extractadas y divididas en fragmentos.",
            "attribution_note": "Las fuentes de Cirugía General incluidas en el RAG son CC BY 4.0 (y una CC BY 2.0 según el especialista) y requieren atribución. Radiología, Medicina Interna, Pediatría y Ginecología y Obstetricia usan síntesis originales; los catálogos indican qué fuentes son solo referencia.",
            "sources": items,
        }

    @app.get(f"{API_PREFIX}/settings")
    def settings() -> dict[str, Any]:
        health_data = health()
        health_data["license"] = license_status(get_state().conn)
        health_data["data_dir"] = str(data_dir())
        health_data["root"] = str(repo_root())
        return health_data

    @app.post(f"{API_PREFIX}/rag/rebuild")
    def rebuild_rag() -> dict[str, Any]:
        state = get_state()
        results = [build_index(module_id, embedder=state.embedder) for module_id in state.modules]
        audit(state.conn, "rag.rebuild", "rag", None, {"modules": list(state.modules)})
        return {"indexes": results}

    @app.get(f"{API_PREFIX}/radiology/health")
    def radiology_health() -> dict[str, Any]:
        data = health()
        data["radiology"] = True
        onnx = find_chest_onnx()
        data["vision_available"] = bool(onnx)
        data["vision_model"] = str(onnx) if onnx else None
        data["vision_supported_modalities"] = ["RX_TORAX"]
        data["dicom_codecs"] = dicom_codecs()
        data["dicom_codec_note"] = (
            "JPEG 2000 usa pylibjpeg-openjpeg (MIT/BSD). pylibjpeg-libjpeg es GPLv3 y no se empaqueta; "
            "si falta un códec, la carga informa el error sin cerrar la aplicación."
        )
        return data

    @app.post(f"{API_PREFIX}/radiology/ingest")
    async def radiology_ingest(
        files: list[UploadFile] = File(...),
        study_id: str | None = Form(None),
        anonymize: bool = Form(True),
    ) -> dict[str, Any]:
        _require_module("radiologia")
        study_id = study_id or new_study_id()
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", study_id):
            raise HTTPException(400, "Identificador de estudio inválido")
        images = []
        for upload in files:
            content = await upload.read()
            stored = save_upload(study_id, upload.filename or "image.bin", content)
            working = stored
            deid_info = None
            suffix = stored.suffix.lower()
            if anonymize and suffix in {".dcm", ".dicom"}:
                deid_path = stored.parent.parent / "deid" / stored.name
                try:
                    deid_info = deidentify_dicom(stored, deid_path)
                    working = deid_path
                except Exception as exc:
                    deid_info = {"error": str(exc)}
            try:
                array, meta, source_type = load_image(working if working.exists() else stored)
            except DicomCodecError as exc:
                images.append({"filename": stored.name, "error": str(exc), "status": 422})
                continue
            except Exception as exc:
                images.append({
                    "filename": stored.name,
                    "error": f"No se pudo leer la imagen ({stored.name}): {exc}",
                    "status": 422,
                })
                continue
            frames = meta.pop("_frames", None)
            try:
                quality = quality_check(array, meta)
                preview = stored.parent.parent / "preview" / (stored.stem + ".png")
                pixels_path = stored.parent.parent / "pixels" / (stored.stem + ".f32")
                to_preview_png(array, preview, meta)
                save_pixels(array, pixels_path)
                if frames is not None:
                    for idx in range(int(frames.shape[0])):
                        frame_arr = np.asarray(frames[idx], dtype=np.float32)
                        if frame_arr.ndim == 3 and frame_arr.shape[-1] in {3, 4}:
                            rgb = frame_arr[..., :3]
                            frame_arr = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
                        save_pixels(np.asarray(frame_arr, dtype=np.float32), stored.parent.parent / "pixels" / f"{stored.stem}.f{idx}.f32")
                stats = pixel_stats(array)
                meta = {
                    **meta,
                    "pixel_path": str(pixels_path),
                    "pixel_min": stats["min"],
                    "pixel_max": stats["max"],
                    "num_frames": int(meta.get("num_frames") or 1),
                    "rows": int(meta.get("rows") or array.shape[0]),
                    "columns": int(meta.get("columns") or array.shape[1]),
                }
            except Exception as exc:
                images.append({
                    "filename": stored.name,
                    "error": f"No se pudo preparar la vista previa de {stored.name}: {exc}",
                    "status": 422,
                })
                continue
            image_id = stored.stem + "-" + sha256_file(stored)[:8]
            get_state().conn.execute(
                """INSERT OR REPLACE INTO study_images
                   (id, study_id, filename, stored_path, preview_path, source_type, metadata_json, quality_json)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (image_id, study_id, stored.name, str(working), str(preview), source_type,
                 json.dumps(_json_safe(meta), ensure_ascii=False), json.dumps(_json_safe(quality), ensure_ascii=False)),
            )
            images.append(
                {
                    "image_id": image_id,
                    "filename": stored.name,
                    "source_type": source_type,
                    "metadata": _json_safe(meta),
                    "quality": _json_safe(quality),
                    "preview_url": f"{API_PREFIX}/radiology/preview/{study_id}/{preview.name}",
                    "pixels_url": f"{API_PREFIX}/radiology/images/{image_id}/pixels?frame=0",
                    "num_frames": meta.get("num_frames") or 1,
                    "window_center": meta.get("window_center"),
                    "window_width": meta.get("window_width"),
                    "series_uid": meta.get("series_uid"),
                    "deidentification": deid_info,
                    "sha256": sha256_file(stored),
                }
            )
        get_state().conn.commit()
        now = utcnow()
        get_state().conn.execute(
            """INSERT OR REPLACE INTO studies (id, status, input_json, created_at, updated_at)
               VALUES (?, ?, ?, COALESCE((SELECT created_at FROM studies WHERE id = ?), ?), ?)""",
            (study_id, "ingested", encrypt_json({"images": images}), study_id, now, now),
        )
        get_state().conn.commit()
        audit(get_state().conn, "radiology.ingest", "study", study_id, {"n_images": len(images)})
        return {"study_id": study_id, "images": images}

    @app.get(f"{API_PREFIX}/radiology/preview/{{study_id}}/{{filename}}")
    def radiology_preview(study_id: str, filename: str) -> FileResponse:
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", study_id):
            raise HTTPException(404, "Vista previa no encontrada")
        path = data_dir() / "studies" / study_id / "preview" / Path(filename).name
        if not path.is_file():
            raise HTTPException(404, "Vista previa no encontrada")
        return FileResponse(path)

    @app.get(f"{API_PREFIX}/radiology/images/{{image_id}}/pixels")
    def radiology_image_pixels(image_id: str, frame: int = 0) -> Response:
        _require_module("radiologia")
        row = get_state().conn.execute("SELECT * FROM study_images WHERE id = ?", (image_id,)).fetchone()
        if not row:
            raise HTTPException(404, "Imagen no encontrada")
        meta = json.loads(row["metadata_json"] or "{}")
        frames = int(meta.get("num_frames") or 1)
        if frame < 0 or frame >= frames:
            raise HTTPException(404, f"Frame {frame} fuera de rango (0..{frames - 1})")
        pixel_path = Path(meta.get("pixel_path") or "")
        if frame > 0:
            alt = pixel_path.parent / f"{pixel_path.stem.split('.')[0]}.f{frame}.f32"
            # stored as stem.f32 so parent / f"{stem_without}.fN.f32"
            stem = Path(row["filename"]).stem
            alt = data_dir() / "studies" / row["study_id"] / "pixels" / f"{stem}.f{frame}.f32"
            pixel_path = alt if alt.is_file() else pixel_path
        if not pixel_path.is_file():
            raise HTTPException(404, "Píxeles originales no encontrados")
        raw = pixel_path.read_bytes()
        rows = int(meta.get("rows") or 0)
        cols = int(meta.get("columns") or 0)
        if rows <= 0 or cols <= 0:
            count = len(raw) // 4
            if rows <= 0 and cols > 0 and count % cols == 0:
                rows = count // cols
            elif cols <= 0 and rows > 0 and count % rows == 0:
                cols = count // rows
        headers = {
            "X-Rows": str(rows),
            "X-Cols": str(cols),
            "X-Dtype": "float32-le",
            "X-Min": str(meta.get("pixel_min") or 0),
            "X-Max": str(meta.get("pixel_max") or 0),
            "X-Photometric": str(meta.get("photometric") or "MONOCHROME2"),
            "X-Window-Center": str(meta.get("window_center") or ""),
            "X-Window-Width": str(meta.get("window_width") or ""),
            "X-Frames": str(frames),
            "X-Frame": str(frame),
            "X-Source-Type": row["source_type"],
            "X-Pixel-Spacing-Row": str((meta.get("pixel_spacing") or [None, None])[0] or ""),
            "X-Pixel-Spacing-Col": str((meta.get("pixel_spacing") or [None, None])[1] or ""),
        }
        return Response(content=raw, media_type="application/octet-stream", headers=headers)

    @app.get(f"{API_PREFIX}/radiology/pixels/{{study_id}}/{{image_id}}")
    def radiology_pixels(study_id: str, image_id: str) -> JSONResponse:
        _require_module("radiologia")
        row = get_state().conn.execute(
            "SELECT * FROM study_images WHERE study_id = ? AND id = ?",
            (study_id, image_id),
        ).fetchone()
        if not row:
            raise HTTPException(404, "Imagen no encontrada")
        meta = json.loads(row["metadata_json"] or "{}")
        pixel_path = Path(meta.get("pixel_path") or "")
        if not pixel_path.is_file():
            raise HTTPException(404, "Píxeles originales no encontrados")
        import base64

        raw = pixel_path.read_bytes()
        return JSONResponse(
            {
                "image_id": image_id,
                "study_id": study_id,
                "rows": int(meta.get("rows") or 0),
                "columns": int(meta.get("columns") or 0),
                "dtype": "float32-le",
                "photometric": meta.get("photometric") or "MONOCHROME2",
                "window_center": meta.get("window_center"),
                "window_width": meta.get("window_width"),
                "pixel_min": meta.get("pixel_min"),
                "pixel_max": meta.get("pixel_max"),
                "series_uid": meta.get("series_uid"),
                "source_type": row["source_type"],
                "pixels_b64": base64.b64encode(raw).decode("ascii"),
            }
        )

    @app.post(f"{API_PREFIX}/radiology/analyze")
    async def radiology_analyze(request: Request) -> dict[str, Any]:
        module = _require_module("radiologia")
        payload = await request.json()
        study_id = payload.get("study_id") or new_study_id()
        payload["study_id"] = study_id
        images = get_state().conn.execute("SELECT * FROM study_images WHERE study_id = ?", (study_id,)).fetchall()
        quality_notes = []
        adequate = True
        image_items = []
        for row in images:
            quality = json.loads(row["quality_json"] or "{}")
            quality_notes.extend(quality.get("notes") or [])
            adequate = adequate and bool(quality.get("adequate", True))
            fmt = "DICOM" if row["source_type"] == "dicom" else ("PNG" if str(row["filename"]).lower().endswith(".png") else "JPG")
            image_items.append({"image_id": row["id"], "format": fmt})
        payload = _normalize_radiology_input(payload, image_items)
        payload["image_quality"] = {"adequate": adequate if images else False, "notes": quality_notes or ["No hay imágenes cargadas"]}
        onnx_findings = []
        onnx_model = find_chest_onnx()
        study_type_now = str(payload.get("study_type") or "")
        if onnx_model and study_type_now in {"RX_TORAX", "rx_torax"} and images:
            meta0 = json.loads(images[0]["metadata_json"] or "{}")
            pixel_path = Path(meta0.get("pixel_path") or "")
            if pixel_path.is_file():
                array = load_pixels(pixel_path, int(meta0.get("rows") or 0), int(meta0.get("columns") or 0))
                classified = classify_chest(array, meta0.get("photometric"))
                if classified:
                    onnx_findings = classified.get("findings") or []
                    payload["onnx_findings"] = onnx_findings
                    payload["vision_attribution"] = classified.get("attribution")
        viewer_findings = payload.get("viewer_findings") or []
        if onnx_findings and viewer_findings:
            payload["vision_source"] = "hybrid_onnx_and_physician"
        elif onnx_findings:
            payload["vision_source"] = "onnx_chest"
        elif viewer_findings:
            payload["vision_source"] = "physician_viewer_only"
        else:
            payload["vision_source"] = "metadata_and_clinical_only"
        vision_ready = bool(onnx_findings) or get_state().ensure_vision()
        payload["vision_available"] = bool(onnx_findings) or vision_ready
        vision_pngs = []
        if vision_ready:
            for row in images:
                meta = json.loads(row["metadata_json"] or "{}")
                pixel_path = Path(meta.get("pixel_path") or "")
                if not pixel_path.is_file():
                    continue
                from localmed.radiology import load_pixels

                array = load_pixels(pixel_path, int(meta.get("rows") or 0), int(meta.get("columns") or 0))
                png = data_dir() / "studies" / study_id / "vlm" / (row["id"] + ".png")
                render_window_png(array, png, meta)
                vision_pngs.append(str(png))
        payload["vision_pngs"] = vision_pngs
        if str(payload.get("study_type", "")).startswith("TC"):
            raise HTTPException(400, "La TC está preparada para una fase posterior y no forma parte del flujo MVP.")
        errors = validate_against(module.input_schema, payload)
        if errors:
            raise HTTPException(400, {"message": "Entrada inválida", "details": errors})
        output = None
        events = []
        for event in get_state().orchestrator.analyze_radiology(module, payload):
            events.append(event)
            if event.get("event") == "result":
                output = event["data"]
        now = utcnow()
        get_state().conn.execute(
            """INSERT OR REPLACE INTO studies (id, status, input_json, output_json, report_json, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, COALESCE((SELECT created_at FROM studies WHERE id = ?), ?), ?)""",
            (study_id, "draft_ready", encrypt_json(payload),
             encrypt_json(output), encrypt_json((output or {}).get("report_draft")),
             study_id, now, now),
        )
        get_state().conn.commit()
        if output is not None:
            output["vision_source"] = payload.get("vision_source")
            if onnx_findings:
                output["onnx_findings"] = onnx_findings
                output["vision_attribution"] = payload.get("vision_attribution")
            if payload.get("vision_source") == "metadata_and_clinical_only":
                output["vision_notice"] = (
                    "Modelo de visión local no instalado (o no aplicable a esta modalidad). "
                    "Las sugerencias de IA se basan en metadatos técnicos, contexto clínico y los hallazgos que usted marque en el visor."
                )
            _save_report_version(study_id, 0, output.get("report_draft") or {}, "ai_draft", "ai_initial")
        persist_case(get_state().conn, study_id, "radiologia", payload, output, "draft")
        audit(
            get_state().conn,
            "radiology.analyze",
            "study",
            study_id,
            {"vision": payload["vision_available"], "vision_source": payload.get("vision_source"), "ai_draft_sha256": _content_hash(output)},
        )
        return output or {"study_id": study_id, "status": "error", "events": events}

    @app.post(f"{API_PREFIX}/radiology/report/draft")
    async def radiology_redraft(request: Request) -> dict[str, Any]:
        payload = await request.json()
        study_id = payload.get("study_id")
        row = get_state().conn.execute("SELECT * FROM studies WHERE id = ?", (study_id,)).fetchone()
        if not row:
            raise HTTPException(404, "Estudio no encontrado")
        if row["status"] in {"validated_by_physician", "exported"}:
            raise HTTPException(409, "El informe firmado es inmutable; cree una enmienda")
        output = decrypt_json(row["output_json"]) or {}
        if payload.get("report_draft"):
            output["report_draft"] = payload["report_draft"]
        if payload.get("findings"):
            output["findings"] = payload["findings"]
        get_state().conn.execute(
            "UPDATE studies SET output_json=?, report_json=?, updated_at=? WHERE id=?",
            (encrypt_json(output), encrypt_json(output.get("report_draft")), utcnow(), study_id),
        )
        get_state().conn.commit()
        return output

    @app.put(f"{API_PREFIX}/radiology/report/{{study_id}}/validate")
    def radiology_validate(study_id: str, body: ValidateBody) -> dict[str, Any]:
        row = get_state().conn.execute("SELECT * FROM studies WHERE id = ?", (study_id,)).fetchone()
        if not row:
            raise HTTPException(404, "Estudio no encontrado")
        if row["status"] in {"validated_by_physician", "exported"}:
            raise HTTPException(409, "El informe firmado es inmutable; cree una enmienda")
        output = decrypt_json(row["output_json"]) or {}
        flags = output.get("red_flags") or output.get("urgent_flags") or []
        if flags and not body.urgent_flags_acknowledged:
            raise HTTPException(400, "Debe confirmar la lectura de las banderas de urgencia antes de firmar")
        validated = body.edited or output
        comm = body.critical_communication_log or validated.get("critical_communication_log") or output.get("critical_communication_log") or {}
        if _critical_communication_required(flags) and not _critical_communication_complete(comm):
            raise HTTPException(400, "Hay un hallazgo crítico: registre la comunicación cerrada (médico notificado, medio, hora y read-back) antes de firmar")
        if comm:
            validated["critical_communication_log"] = {**comm, "required": _critical_communication_required(flags) or bool(comm.get("required"))}
        validated["status"] = "validated_by_physician"
        validated["ai_draft_banner"] = output.get("ai_draft_banner")
        validated["status"] = "validated_by_physician"
        validated["validated_by"] = body.physician_name
        validated["validated_at"] = utcnow()
        get_state().conn.execute(
            "UPDATE studies SET status=?, validated_json=?, updated_at=? WHERE id=?",
            ("validated_by_physician", encrypt_json(validated), utcnow(), study_id),
        )
        get_state().conn.commit()
        next_version = _next_report_version(study_id)
        _save_report_version(
            study_id,
            max(next_version, 1),
            validated.get("report_draft") or validated,
            "validated_by_physician",
            "physician_edit",
            physician_name=body.physician_name,
            acknowledged=body.urgent_flags_acknowledged,
        )
        audit(
            get_state().conn,
            "radiology.validate",
            "study",
            study_id,
            {
                "physician": body.physician_name,
                "flag_ids": [flag.get("id") or flag.get("rule_id") for flag in flags if isinstance(flag, dict)],
                "ai_draft_sha256": _content_hash(output),
                "signed_sha256": _content_hash(validated),
                "critical_communication_complete": _critical_communication_complete(comm),
            },
        )
        return validated

    @app.post(f"{API_PREFIX}/radiology/report/{{study_id}}/amend")
    async def radiology_amend(study_id: str, request: Request) -> dict[str, Any]:
        payload = await request.json()
        reason = (payload.get("amendment_reason") or "").strip()
        if not reason:
            raise HTTPException(400, "La enmienda requiere amendment_reason")
        row = get_state().conn.execute("SELECT * FROM studies WHERE id = ?", (study_id,)).fetchone()
        if not row:
            raise HTTPException(404, "Estudio no encontrado")
        if row["status"] not in {"validated_by_physician", "exported"}:
            raise HTTPException(409, "Solo se enmienda un informe ya firmado")
        output = decrypt_json(row["validated_json"] or row["output_json"]) or {}
        if payload.get("report_draft"):
            output["report_draft"] = payload["report_draft"]
        output["status"] = "amended_draft"
        version = _next_report_version(study_id)
        _save_report_version(study_id, version, output.get("report_draft") or {}, "amended_draft", "physician_amendment", amendment_reason=reason)
        get_state().conn.execute(
            "UPDATE studies SET status=?, output_json=?, updated_at=? WHERE id=?",
            ("amended_draft", encrypt_json(output), utcnow(), study_id),
        )
        get_state().conn.commit()
        audit(get_state().conn, "radiology.amend", "study", study_id, {"version": version, "reason": reason})
        return {"study_id": study_id, "status": "amended_draft", "version": version, "output": output}

    @app.get(f"{API_PREFIX}/radiology/studies")
    def radiology_studies(q: str | None = None, status: str | None = None, modality: str | None = None) -> dict[str, Any]:
        rows = get_state().conn.execute("SELECT * FROM studies ORDER BY updated_at DESC LIMIT 200").fetchall()
        items = [_worklist_item(row) for row in rows]
        if q:
            needle = q.strip().lower()
            items = [item for item in items if needle in " ".join(str(item.get(k) or "") for k in ("id", "study_type", "modality", "chief_complaint", "status_label")).lower()]
        if status:
            items = [item for item in items if item.get("status_label") == status or item.get("status") == status]
        if modality:
            items = [item for item in items if str(item.get("study_type") or item.get("modality") or "") == modality]
        items.sort(key=lambda item: (0 if item.get("priority") == "critica" else 1 if item.get("red_flag") else 2, item.get("updated_at") or ""), reverse=False)
        items.sort(key=lambda item: (0 if item.get("unsigned_critical") else 1, 0 if item.get("red_flag") else 1))
        return {"studies": items}

    @app.put(f"{API_PREFIX}/radiology/studies/{{study_id}}/critical-communication")
    async def radiology_critical_communication(study_id: str, body: CriticalCommunicationBody) -> dict[str, Any]:
        row = get_state().conn.execute("SELECT * FROM studies WHERE id = ?", (study_id,)).fetchone()
        if not row:
            raise HTTPException(404, "Estudio no encontrado")
        payload = decrypt_json(row["validated_json"] or row["output_json"]) or {}
        flags = payload.get("red_flags") or payload.get("urgent_flags") or []
        log = {
            "required": body.required if body.required is not None else _critical_communication_required(flags),
            "notified_physician": body.notified_physician.strip(),
            "channel": body.channel,
            "notified_at": body.notified_at or utcnow(),
            "read_back_confirmed": bool(body.read_back_confirmed),
            "notes": body.notes,
        }
        payload["critical_communication_log"] = log
        field = "validated_json" if row["validated_json"] else "output_json"
        get_state().conn.execute(
            f"UPDATE studies SET {field}=?, updated_at=? WHERE id=?",
            (encrypt_json(payload), utcnow(), study_id),
        )
        get_state().conn.commit()
        audit(get_state().conn, "radiology.critical_communication", "study", study_id, log)
        return {"study_id": study_id, "critical_communication_log": log}

    @app.get(f"{API_PREFIX}/radiology/studies/{{study_id}}/annotations")
    def radiology_list_annotations(study_id: str) -> dict[str, Any]:
        rows = get_state().conn.execute(
            "SELECT * FROM study_annotations WHERE study_id = ? ORDER BY created_at",
            (study_id,),
        ).fetchall()
        items = []
        for row in rows:
            item = row_to_dict(row)
            item["geometry"] = json.loads(item.pop("geometry_json") or "{}")
            items.append(item)
        return {"annotations": items}

    @app.post(f"{API_PREFIX}/radiology/studies/{{study_id}}/annotations")
    async def radiology_annotations(study_id: str, request: Request) -> dict[str, Any]:
        payload = await request.json()
        annotation_id = payload.get("id") or ("ANN-" + uuid.uuid4().hex[:10].upper())
        get_state().conn.execute(
            """INSERT OR REPLACE INTO study_annotations
               (id, study_id, image_id, frame_index, kind, geometry_json, measurement_value, measurement_unit, label, created_by, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                annotation_id, study_id, payload.get("image_id") or "", int(payload.get("frame_index") or 0),
                payload.get("kind") or "arrow", json.dumps(payload.get("geometry") or {}, ensure_ascii=False),
                payload.get("measurement_value"), payload.get("measurement_unit"), payload.get("label"),
                "local-physician", utcnow(),
            ),
        )
        get_state().conn.commit()
        return {"id": annotation_id, "study_id": study_id}

    @app.get(f"{API_PREFIX}/radiology/studies/{{study_id}}")
    def radiology_study(study_id: str) -> dict[str, Any]:
        row = get_state().conn.execute("SELECT * FROM studies WHERE id = ?", (study_id,)).fetchone()
        if not row:
            raise HTTPException(404, "Estudio no encontrado")
        data = row_to_dict(row)
        for key in ("input_json", "output_json", "report_json", "validated_json"):
            if data.get(key):
                data[key.replace("_json", "")] = decrypt_json(data[key])
        images = get_state().conn.execute("SELECT * FROM study_images WHERE study_id = ?", (study_id,)).fetchall()
        parsed_images = []
        for img in images:
            item = row_to_dict(img) or {}
            if item.get("metadata_json"):
                item["metadata"] = json.loads(item["metadata_json"])
            if item.get("quality_json"):
                item["quality"] = json.loads(item["quality_json"])
            item["image_id"] = item.get("id")
            parsed_images.append(item)
        data["images"] = parsed_images
        payload = data.get("validated") or data.get("output") or {}
        data["critical_communication_log"] = payload.get("critical_communication_log")
        data["worklist"] = _worklist_item(row)
        data["share_status"] = "validated_by_physician" if data.get("status") == "validated_by_physician" else "draft"
        versions = get_state().conn.execute(
            "SELECT version_number, status, source, created_at, validated_at FROM report_versions WHERE study_id = ? ORDER BY version_number",
            (study_id,),
        ).fetchall()
        data["report_versions"] = [row_to_dict(item) for item in versions]
        return data

    @app.post(f"{API_PREFIX}/radiology/export/{{study_id}}")
    def radiology_export(study_id: str, body: ExportBody) -> FileResponse:
        row = get_state().conn.execute("SELECT * FROM studies WHERE id = ?", (study_id,)).fetchone()
        if not row:
            raise HTTPException(404, "Estudio no encontrado")
        payload = decrypt_json(row["validated_json"] or row["output_json"]) or {}
        if "encounter_json" in row.keys() and row["encounter_json"]:
            enc = decrypt_json(row["encounter_json"]) or {}
            payload["scale_results"] = enc.get("scale_results") or []
            payload["checklist_results"] = enc.get("checklist_results") or []
            payload["alerts"] = enc.get("alerts") or payload.get("red_flags")
            if enc.get("critical_communication_log") and not payload.get("critical_communication_log"):
                payload["critical_communication_log"] = enc["critical_communication_log"]
        path = export_result(study_id, payload, body.format, radiology=True)
        return FileResponse(path, filename=path.name)

    @app.get(f"{API_PREFIX}/modules/{{module_id}}/scales")
    def module_scales(module_id: str) -> dict[str, Any]:
        _module(module_id)
        return {"scales": [public_scale(item) for item in load_scale_defs(module_id)]}

    @app.get(f"{API_PREFIX}/modules/{{module_id}}/complaints")
    def module_complaints(module_id: str) -> dict[str, Any]:
        from localmed.clinical_reasoner import list_complaints

        _module(module_id)
        return {"complaints": list_complaints(module_id)}

    @app.post(f"{API_PREFIX}/clinical/context")
    def clinical_context(body: AlertBody) -> dict[str, Any]:
        from localmed.clinical_reasoner import contextual_fields, detect_complaints, reason, suggest_scales
        from localmed.scales import get_scale

        _module(body.module_id)
        payload = dict(body.input or {})
        if body.module_id == "cirugia-general":
            payload = _normalize_cg_input(payload, payload.get("case_id") or "CONTEXTO")
        reasoned = reason(payload, body.module_id)
        scales = []
        for item in reasoned.get("suggested_scales") or []:
            defn = get_scale(item["id"])
            if not defn:
                continue
            public = public_scale(defn)
            public["suggestion_reason"] = item.get("reason")
            public["optional"] = True
            scales.append(public)
        return {
            "complaints": reasoned.get("complaints") or detect_complaints(payload, body.module_id),
            "fields": reasoned.get("contextual_fields") or contextual_fields(payload, body.module_id),
            "scales": scales,
            "questions": reasoned.get("suggested_questions") or [],
            "red_flags": reasoned.get("red_flags") or [],
            "care_level": reasoned.get("care_level"),
            "disclaimer": "Las escalas son sugerencias opcionales. Si no se llenan, el análisis no las usa.",
        }

    @app.post(f"{API_PREFIX}/scales/compute")
    def scales_compute(body: ScaleComputeBody) -> dict[str, Any]:
        try:
            return compute_scale(body.scale_id, body.inputs)
        except KeyError as exc:
            raise HTTPException(404, str(exc)) from exc

    @app.get(f"{API_PREFIX}/modules/{{module_id}}/checklists")
    def module_checklists(module_id: str, study_type: str | None = None) -> dict[str, Any]:
        _module(module_id)
        items = load_checklists(module_id)
        if study_type:
            items = [item for item in items if not item.get("study_types") or study_type in item.get("study_types")]
        return {"checklists": items}

    @app.post(f"{API_PREFIX}/alerts/evaluate")
    def alerts_evaluate(body: AlertBody) -> dict[str, Any]:
        module = _module(body.module_id)
        payload = dict(body.input or {})
        if body.module_id == "cirugia-general":
            payload = _normalize_cg_input(payload, payload.get("case_id") or "ALERTA")
        results = []
        for scale_id, inputs in (body.scales or {}).items():
            # Una escala vacía o incompleta no genera alerta ni bloquea el flujo.
            if not isinstance(inputs, dict) or not any(value not in (None, "", False) for value in inputs.values()):
                continue
            try:
                computed = compute_scale(scale_id, inputs)
            except KeyError:
                continue
            if computed.get("complete"):
                results.append(computed)
        return evaluate_alerts(body.module_id, payload, module.rules, results, body.checklists)

    @app.put(f"{API_PREFIX}/cases/{{case_id}}/encounter")
    def save_encounter(case_id: str, body: EncounterBody) -> dict[str, Any]:
        module_id = body.module_id or "medicina-interna"
        _require_module(module_id)
        module = get_state().modules[module_id]
        scale_results = []
        for scale_id, inputs in (body.scales or {}).items():
            try:
                scale_results.append(compute_scale(scale_id, inputs if isinstance(inputs, dict) else {}))
            except KeyError:
                continue
        checklist_results = []
        for checklist_id, checked in (body.checklists or {}).items():
            defn = get_checklist(checklist_id)
            if defn:
                checklist_results.append(checklist_status(defn, checked if isinstance(checked, dict) else {}))
        alert_data = evaluate_alerts(module_id, body.input or {}, module.rules, scale_results, body.checklists)
        encounter = {"module_id": module_id, "step": body.step, "scales": body.scales, "checklists": body.checklists, "inserted_notes": body.inserted_notes, "scale_results": scale_results, "checklist_results": checklist_results, "alerts": alert_data["alerts"]}
        row = get_state().conn.execute("SELECT id FROM cases WHERE id = ?", (case_id,)).fetchone()
        if not row:
            persist_case(get_state().conn, case_id, module_id, body.input or {}, None, "created")
        get_state().conn.execute("UPDATE cases SET encounter_json=?, updated_at=? WHERE id=?", (encrypt_json(encounter), utcnow(), case_id))
        if module_id == "radiologia":
            get_state().conn.execute("UPDATE studies SET encounter_json=?, updated_at=? WHERE id=?", (encrypt_json(encounter), utcnow(), case_id))
        get_state().conn.commit()
        return encounter

    @app.get(f"{API_PREFIX}/cases/{{case_id}}/encounter")
    def get_encounter(case_id: str) -> dict[str, Any]:
        row = get_state().conn.execute("SELECT encounter_json FROM cases WHERE id = ?", (case_id,)).fetchone()
        if not row:
            raise HTTPException(404, "Caso no encontrado")
        return decrypt_json(row["encounter_json"]) if row["encounter_json"] else {"scale_results": [], "checklist_results": [], "alerts": []}

    @app.get(f"{API_PREFIX}/audit/export")
    def audit_export() -> dict[str, Any]:
        rows = get_state().conn.execute("SELECT * FROM audit_log ORDER BY id ASC").fetchall()
        return {"entries": [row_to_dict(row) for row in rows]}

    @app.get(f"{API_PREFIX}/models")
    def models_catalog() -> dict[str, Any]:
        state = get_state()
        payload = list_models()
        payload["llm_backend"] = "demo" if state.mock else "gguf-local"
        payload["llm_badge"] = (
            "Modo demostración (sin modelo GGUF instalado)" if state.mock else "GGUF local"
        )
        payload["retrieval_mode"] = state.embedder.retrieval_mode
        payload["embedding_backend"] = state.embedder.backend
        payload["llama_error"] = state.llama.last_error
        return payload

    @app.get(f"{API_PREFIX}/models/hardware")
    def models_hardware() -> dict[str, Any]:
        return detect_hardware()

    @app.post(f"{API_PREFIX}/models/download")
    async def models_download(request: Request) -> dict[str, Any]:
        body = await request.json()
        model_id = body.get("id") or body.get("model_id")
        if not model_id:
            raise HTTPException(400, "Indique id del modelo")
        try:
            return start_download(model_id)
        except KeyError as exc:
            raise HTTPException(404, str(exc)) from exc

    @app.get(f"{API_PREFIX}/models/downloads/{{job_id}}")
    def models_download_status(job_id: str) -> dict[str, Any]:
        try:
            return get_job(job_id)
        except KeyError as exc:
            raise HTTPException(404, str(exc)) from exc

    @app.post(f"{API_PREFIX}/models/downloads/{{job_id}}/cancel")
    def models_download_cancel(job_id: str) -> dict[str, Any]:
        try:
            return cancel_download(job_id)
        except KeyError as exc:
            raise HTTPException(404, str(exc)) from exc

    @app.post(f"{API_PREFIX}/models/import")
    async def models_import(file: UploadFile = File(...)) -> dict[str, Any]:
        suffix = Path(file.filename or "modelo.gguf").suffix.lower()
        if suffix != ".gguf":
            raise HTTPException(400, "Importe un archivo .gguf")
        tmp = data_dir() / "imports"
        tmp.mkdir(parents=True, exist_ok=True)
        dest = tmp / Path(file.filename or "modelo.gguf").name
        # Por bloques: un GGUF pesa varios GB y no cabe en la RAM de un portátil.
        with dest.open("wb") as handle:
            while chunk := await file.read(8 * 1024 * 1024):
                handle.write(chunk)
        try:
            result = import_gguf(dest, original_name=file.filename)
            dest.unlink(missing_ok=True)
        except (ValueError, FileNotFoundError) as exc:
            dest.unlink(missing_ok=True)
            raise HTTPException(400, str(exc)) from exc
        except Exception as exc:
            dest.unlink(missing_ok=True)
            raise HTTPException(400, str(exc)) from exc
        audit(get_state().conn, "models.import", "model", result.get("filename"), {"sha256": result.get("sha256")})
        return result

    @app.post(f"{API_PREFIX}/models/{{model_id}}/activate")
    def models_activate(model_id: str) -> dict[str, Any]:
        try:
            activated = activate_model(model_id)
        except FileNotFoundError as exc:
            raise HTTPException(404, str(exc)) from exc
        reload = get_state().reload_llm()
        if model_id == "multilingual-e5-small-onnx":
            get_state().reload_embedder()
        audit(get_state().conn, "models.activate", "model", model_id, reload)
        return {**activated, "runtime": reload}

    @app.delete(f"{API_PREFIX}/models/{{model_id}}")
    def models_delete(model_id: str) -> dict[str, Any]:
        try:
            deleted = delete_model(model_id)
        except FileNotFoundError as exc:
            raise HTTPException(404, str(exc)) from exc
        get_state().reload_llm()
        audit(get_state().conn, "models.delete", "model", model_id, deleted)
        return deleted

    @app.post(f"{API_PREFIX}/models/probe")
    def models_probe() -> dict[str, Any]:
        state = get_state()
        if state.mock:
            return {
                "ok": True,
                "mode": "demo",
                "badge": "Modo demostración (sin modelo GGUF instalado)",
                "message": "No hay un GGUF activo. El núcleo responde con reglas deterministas y RAG local.",
                "retrieval_mode": state.embedder.retrieval_mode,
            }
        try:
            result = state.llama.probe()
            result["mode"] = "gguf-local"
            result["badge"] = "GGUF local"
            result["retrieval_mode"] = state.embedder.retrieval_mode
            return result
        except Exception as exc:
            raise HTTPException(500, f"La prueba de inferencia local falló: {exc}") from exc

    @app.get(f"{API_PREFIX}/security")
    def security_status() -> dict[str, Any]:
        return encryption_status()

    @app.post(f"{API_PREFIX}/security/passphrase")
    async def security_passphrase(request: Request) -> dict[str, Any]:
        body = await request.json()
        try:
            return set_passphrase(str(body.get("passphrase") or ""))
        except CryptoError as exc:
            raise HTTPException(400, str(exc)) from exc

    @app.post(f"{API_PREFIX}/security/unlock")
    async def security_unlock(request: Request) -> dict[str, Any]:
        body = await request.json()
        try:
            status = unlock_with_passphrase(str(body.get("passphrase") or ""))
            learning.reload(get_state().conn)
            return status
        except CryptoError as exc:
            raise HTTPException(400, str(exc)) from exc

    ui_dist = repo_root() / "src" / "desktop" / "dist"
    if ui_dist.is_dir():
        app.mount("/", StaticFiles(directory=str(ui_dist), html=True), name="ui")

    return app


STUDY_TYPE_MAP = {
    "rx_torax": ("RX_TORAX", "torax"),
    "RX_TORAX": ("RX_TORAX", "torax"),
    "rx_abdomen": ("RX_ABDOMEN_SIMPLE", "abdomen"),
    "rx_abdomen_simple": ("RX_ABDOMEN_SIMPLE", "abdomen"),
    "RX_ABDOMEN_SIMPLE": ("RX_ABDOMEN_SIMPLE", "abdomen"),
    "rx_osea": ("RX_OSEA_BASICA", "musculoesqueletico"),
    "RX_OSEA_BASICA": ("RX_OSEA_BASICA", "musculoesqueletico"),
}


def _normalize_radiology_input(payload: dict[str, Any], image_items: list[dict[str, Any]]) -> dict[str, Any]:
    data = dict(payload)
    study_type, region = STUDY_TYPE_MAP.get(str(data.get("study_type") or "RX_TORAX"), (data.get("study_type"), data.get("body_region") or "torax"))
    data["study_type"] = study_type
    data["body_region"] = data.get("body_region") or region
    if image_items:
        data["images"] = data.get("images") or image_items
    ctx = dict(data.get("clinical_context") or {})
    if "age_years" not in ctx and ctx.get("age") is not None:
        ctx["age_years"] = ctx.get("age")
    if not ctx.get("clinical_suspicion"):
        ctx["clinical_suspicion"] = ctx.get("chief_complaint") or "sospecha no especificada"
    history = ctx.get("relevant_history")
    if history is None and ctx.get("history"):
        raw = ctx.get("history")
        ctx["relevant_history"] = raw if isinstance(raw, list) else [str(raw)]
    if data.get("prior_report") and not ctx.get("prior_report_text"):
        ctx["prior_report_text"] = data.get("prior_report")
    data["clinical_context"] = ctx
    data.setdefault("laterality", "no_aplica")
    data.setdefault("projections", [])
    return data


def _sanitize_vitals(payload: dict[str, Any]) -> dict[str, Any]:
    data = dict(payload)
    vitals = dict(data.get("vitals") or {})
    cleaned = {}
    for key, value in vitals.items():
        if value in ("", None):
            cleaned[key] = None
        else:
            try:
                cleaned[key] = float(value)
            except (TypeError, ValueError):
                cleaned[key] = None
    data["vitals"] = cleaned
    for key in ("age", "age_days", "age_months", "weight_kg", "height_cm", "gestational_age_weeks", "capillary_refill_sec", "convulsion_duration_min"):
        if key not in data:
            continue
        value = data.get(key)
        if value in ("", None):
            data[key] = None
        else:
            try:
                data[key] = float(value)
            except (TypeError, ValueError):
                data[key] = None
    if data.get("age") is None:
        # Con solo meses o días de vida, los años cumplidos se deducen.
        if data.get("age_months") is not None:
            data["age"] = float(int(data["age_months"] // 12))
        elif data.get("age_days") is not None:
            data["age"] = float(int(data["age_days"] // 365))
    if data.get("capillary_refill_sec") is None and cleaned.get("capillary_refill_sec") is not None:
        data["capillary_refill_sec"] = cleaned.get("capillary_refill_sec")
    if cleaned.get("capillary_refill_sec") is None and data.get("capillary_refill_sec") is not None:
        cleaned["capillary_refill_sec"] = data.get("capillary_refill_sec")
        data["vitals"] = cleaned
    return data


def _sanitize_obgyn_numbers(payload: dict[str, Any]) -> dict[str, Any]:
    data = dict(payload)
    for key in (
        "age",
        "gestational_age_weeks",
        "postpartum_days",
        "estimated_blood_loss_ml",
        "fetal_heart_rate_bpm",
    ):
        value = data.get(key)
        if value in ("", None):
            if key != "age":
                data[key] = None
            continue
        try:
            data[key] = float(value)
        except (TypeError, ValueError):
            data[key] = None if key != "age" else data.get(key)
    return data


def _catalog_sources(module_id: str, path: Path) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    if not path.is_file():
        return items
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|"):
            continue
        cols = [col.strip() for col in line.strip().strip("|").split("|")]
        if len(cols) < 6:
            continue
        source_id = cols[0]
        if source_id in {"ID", ":---"} or set(source_id) <= {":", "-", " "}:
            continue
        year_raw = cols[3]
        year = None
        digits = "".join(ch for ch in year_raw if ch.isdigit())
        if len(digits) >= 4:
            year = int(digits[:4])
        items.append({
            "module": module_id,
            "source_id": source_id,
            "title": cols[1],
            "year": year,
            "license": cols[5],
            "url": cols[4],
            "attribution": f"{cols[1]} ({year_raw}). {cols[5]}. {cols[4]}",
        })
    return items


def _normalize_cg_input(payload: dict[str, Any], case_id: str) -> dict[str, Any]:
    if payload.get("demografia") and payload.get("motivo_consulta") and payload.get("signos_vitales") is not None and payload.get("fase"):
        data = dict(payload)
        data.setdefault("case_id", case_id)
        vitals = dict(data.get("signos_vitales") or {})
        data["signos_vitales"] = {k: v for k, v in vitals.items() if v not in (None, "")}
        return data
    vitals = payload.get("vitals") or {}
    # Edad y sexo no se inventan: si faltan, se omiten y el análisis lo advierte.
    demografia: dict[str, Any] = {}
    if payload.get("sex") in {"M", "F"}:
        demografia["sexo"] = payload["sex"]
    try:
        demografia["edad"] = int(float(payload["age"]))
    except (KeyError, TypeError, ValueError):
        pass
    history = payload.get("surgical_history") or ""
    data = {
        "case_id": payload.get("case_id") or case_id,
        "fase": payload.get("fase") or "preoperatoria",
        "urgencia_estimada": payload.get("urgencia_estimada") or "urgente",
        "demografia": demografia,
        "motivo_consulta": payload.get("chief_complaint") or payload.get("motivo_consulta") or "Consulta quirúrgica",
        "enfermedad_actual": payload.get("history_present_illness") or "",
        "antecedentes_quirurgicos": [history] if history else [],
        "signos_vitales": {
            key: value
            for key, value in {
                "tas_mmhg": vitals.get("bp_sys"),
                "tad_mmhg": vitals.get("bp_dia"),
                "fc_lpm": vitals.get("hr"),
                "fr_rpm": vitals.get("rr"),
                "temperatura_c": vitals.get("temp"),
                "spo2_pct": vitals.get("spo2"),
                "glasgow": vitals.get("gcs"),
                "glucometria_mg_dl": vitals.get("glucose"),
            }.items()
            if value not in (None, "")
        },
        "examen_fisico": {"hallazgos_texto": payload.get("physical_exam") or ""},
        "paraclinicos": {},
    }
    for key in ("nivel_atencion", "recursos", "hallazgos_contexto", "past_history", "labs", "imaging", "pregnancy_status", "motivo_id"):
        if payload.get(key) not in (None, "", {}):
            data[key] = payload[key]
    if payload.get("allergies"):
        data["alergias"] = [payload["allergies"]] if isinstance(payload["allergies"], str) else payload["allergies"]
    if payload.get("medications"):
        data["medicamentos"] = {"lista": [payload["medications"]] if isinstance(payload["medications"], str) else payload["medications"]}
    # Infer a few exam flags from free text so deterministic rules can fire from the UI form.
    exam_text = canon(payload.get("physical_exam") or "")
    exam = data["examen_fisico"]
    if affirmed(exam_text, "abdomen en tabla"):
        exam["abdomen_en_tabla"] = True
    if any(affirmed(exam_text, phrase) for phrase in ("defensa", "defensa involuntaria", "defensa muscular")):
        exam["defensa_involuntaria"] = True
    if affirmed(exam_text, "rebote generalizado"):
        exam["rebote_generalizado"] = True
    if any(affirmed(exam_text, phrase) for phrase in ("dolor desproporcionado", "desproporcionado")):
        exam["dolor_desproporcionado"] = True
    blob = canon(" . ".join(
        str(x) for x in [data.get("motivo_consulta"), data.get("enfermedad_actual"), exam.get("hallazgos_texto")] if x
    ))
    if any(affirmed(blob, phrase) for phrase in ("ictericia", "icterico", "piel amarilla", "ojos amarillos")):
        exam["ictericia"] = True
    if any(affirmed(blob, phrase) for phrase in ("confusion", "confuso", "confusa", "desorientado", "desorientada", "somnoliento", "somnolienta", "somnolencia")):
        exam["alteracion_conciencia"] = True
    return data


def _content_hash(value: Any) -> str:
    """Huella para la auditoría. El contenido clínico se guarda cifrado en su propia tabla."""
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, default=str).encode("utf-8")).hexdigest()


def _next_report_version(study_id: str) -> int:
    row = get_state().conn.execute(
        "SELECT MAX(version_number) AS n FROM report_versions WHERE study_id = ?",
        (study_id,),
    ).fetchone()
    current = row["n"] if row and row["n"] is not None else -1
    return int(current) + 1


def _save_report_version(
    study_id: str,
    version: int,
    report: dict[str, Any],
    status: str,
    source: str,
    physician_name: str | None = None,
    acknowledged: bool = False,
    amendment_reason: str | None = None,
) -> None:
    blob = json.dumps(report, ensure_ascii=False, sort_keys=True)
    sealed = encrypt_text(blob)
    get_state().conn.execute(
        """INSERT OR REPLACE INTO report_versions
           (id, study_id, version_number, parent_version_id, status, source, report_json, amendment_reason,
            urgent_flags_acknowledged, physician_name, physician_license, content_sha256, created_at, validated_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            f"{study_id}-v{version}",
            study_id,
            version,
            f"{study_id}-v{version - 1}" if version else None,
            status,
            source,
            sealed,
            amendment_reason,
            1 if acknowledged else 0,
            physician_name,
            None,
            hashlib.sha256(blob.encode("utf-8")).hexdigest(),
            utcnow(),
            utcnow() if status == "validated_by_physician" else None,
        ),
    )
    get_state().conn.commit()


def _with_encounter(payload: dict[str, Any], row: Any) -> dict[str, Any]:
    data = dict(payload or {})
    raw = row["encounter_json"] if "encounter_json" in row.keys() else None
    if not raw:
        return data
    enc = decrypt_json(raw) or {}
    data["scale_results"] = enc.get("scale_results") or []
    data["checklist_results"] = enc.get("checklist_results") or []
    if enc.get("alerts"):
        data["alerts"] = enc["alerts"]
    if enc.get("inserted_notes"):
        data["suggested_plan"] = list(data.get("suggested_plan") or []) + list(enc["inserted_notes"])
    return data


STATUS_LABELS = {
    "ingested": "borrador",
    "draft_ready": "pendiente de firma",
    "draft": "pendiente de firma",
    "validated_by_physician": "firmado",
    "exported": "firmado",
    "amended_draft": "enmendado",
}


def _critical_communication_required(flags: list[Any]) -> bool:
    for flag in flags or []:
        if not isinstance(flag, dict):
            continue
        if str(flag.get("severity")) in {"critica", "critical"} or flag.get("requires_immediate_communication"):
            return True
    return False


def _critical_communication_complete(log: dict[str, Any] | None) -> bool:
    if not isinstance(log, dict):
        return False
    return bool(str(log.get("notified_physician") or "").strip() and str(log.get("channel") or "").strip() and str(log.get("notified_at") or "").strip() and log.get("read_back_confirmed"))


def _worklist_item(row: Any) -> dict[str, Any]:
    data = row_to_dict(row) or {}
    payload = {}
    for key in ("validated_json", "output_json", "input_json"):
        if data.get(key):
            try:
                payload = decrypt_json(data[key]) or {}
                break
            except Exception:
                payload = {}
    inp = {}
    if data.get("input_json"):
        try:
            inp = decrypt_json(data["input_json"]) or {}
        except Exception:
            inp = {}
    flags = payload.get("red_flags") or payload.get("urgent_flags") or []
    ctx = inp.get("clinical_context") or {}
    status = data.get("status") or ""
    unsigned_critical = _critical_communication_required(flags) and status not in {"validated_by_physician", "exported"}
    images = []
    if isinstance(inp.get("images"), list):
        images = inp["images"]
    modality = None
    if images and isinstance(images[0], dict):
        modality = (images[0].get("metadata") or {}).get("modality") or images[0].get("source_type")
    return {
        "id": data.get("id"),
        "status": status,
        "status_label": STATUS_LABELS.get(status, status or "borrador"),
        "study_type": inp.get("study_type") or payload.get("study_type") or "",
        "modality": modality or inp.get("study_type") or "",
        "chief_complaint": ctx.get("chief_complaint") or "",
        "red_flags": flags,
        "red_flag": bool(flags),
        "priority": "critica" if unsigned_critical else ("alta" if flags else "rutinaria"),
        "unsigned_critical": unsigned_critical,
        "critical_communication_log": payload.get("critical_communication_log"),
        "created_at": data.get("created_at"),
        "updated_at": data.get("updated_at"),
    }


def _module(module_id: str):
    module = get_state().modules.get(module_id)
    if not module:
        raise HTTPException(404, f"Módulo no encontrado: {module_id}")
    return module


def _json_safe(value: Any) -> Any:
    if isinstance(value, dict):
        return {str(key): _json_safe(item) for key, item in value.items() if not str(key).startswith("_")}
    if isinstance(value, (list, tuple)):
        return [_json_safe(item) for item in value]
    if isinstance(value, np.ndarray):
        return _json_safe(value.tolist())
    if isinstance(value, (np.floating,)):
        number = float(value)
        return number if np.isfinite(number) else None
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.bool_,)):
        return bool(value)
    if isinstance(value, float) and not np.isfinite(value):
        return None
    return value


def _require_module(module_id: str):
    module = _module(module_id)
    if not module_enabled(get_state().conn, module_id):
        raise HTTPException(402, "Licencia ausente, vencida o sin este módulo")
    return module


app = create_app()
