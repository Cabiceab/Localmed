from __future__ import annotations

import json
import os
import secrets
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from localmed.constants import API_PREFIX, APP_NAME
from localmed.db import audit, connect, row_to_dict, utcnow
from localmed.embeddings import Embedder
from localmed.export import export_result
from localmed.hardware import detect_hardware
from localmed.licensing import LicenseError, activate_license, license_status, module_enabled
from localmed.llm import LlamaServer, find_gguf_model, find_llama_server, find_vlm
from localmed.modules import discover_modules
from localmed.orchestrator import Orchestrator, new_case_id, persist_case, validate_against
from localmed.paths import data_dir, repo_root
from localmed.radiology import (
    deidentify_dicom,
    load_image,
    new_study_id,
    quality_check,
    save_upload,
    sha256_file,
    to_preview_png,
)
from localmed.rag import build_index, ensure_index


class AnalyzeBody(BaseModel):
    module_id: str
    input: dict[str, Any]
    case_id: str | None = None


class ExportBody(BaseModel):
    format: str = "pdf"


class ValidateBody(BaseModel):
    edited: dict[str, Any] | None = None
    notes: str | None = None
    physician_name: str = "Médico tratante"
    urgent_flags_acknowledged: bool = False


class SettingsState:
    def __init__(self) -> None:
        self.token = os.environ.get("LOCALMED_API_TOKEN") or secrets.token_urlsafe(24)
        self.mock = os.environ.get("LOCALMED_MOCK_LLM", "").lower() in {"1", "true", "yes"}
        self.conn = connect()
        self.modules = discover_modules()
        self.embedder = Embedder()
        self.llama = LlamaServer()
        self.llama_started = False
        if not self.mock:
            self.llama_started = self.llama.start()
            if not self.llama_started:
                # Keep serving with mock fallback so the prototype remains usable.
                self.mock = True
        for module_id in self.modules:
            try:
                ensure_index(module_id, embedder=self.embedder)
            except Exception:
                pass
        self.orchestrator = Orchestrator(self.modules, self.llama, mock=self.mock)


STATE: SettingsState | None = None


def get_state() -> SettingsState:
    global STATE
    if STATE is None:
        STATE = SettingsState()
    return STATE


def create_app() -> FastAPI:
    app = FastAPI(title=APP_NAME, version="0.1.0")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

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

    @app.get(f"{API_PREFIX}/health")
    def health() -> dict[str, Any]:
        state = get_state()
        vlm, mmproj = find_vlm()
        return {
            "status": "ok",
            "app": APP_NAME,
            "offline": True,
            "mock_llm": state.mock,
            "llama_server": bool(state.llama.base_url),
            "llama_error": state.llama.last_error,
            "model_path": str(find_gguf_model()) if find_gguf_model() else None,
            "llama_binary": str(find_llama_server()) if find_llama_server() else None,
            "embedding_backend": state.embedder.backend,
            "vision_model": str(vlm) if vlm else None,
            "vision_mmproj": str(mmproj) if mmproj else None,
            "hardware": detect_hardware(),
            "modules_loaded": list(state.modules),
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
        return {"cases": [row_to_dict(row) for row in rows]}

    @app.get(f"{API_PREFIX}/cases/{{case_id}}")
    def get_case(case_id: str) -> dict[str, Any]:
        row = get_state().conn.execute("SELECT * FROM cases WHERE id = ?", (case_id,)).fetchone()
        if not row:
            raise HTTPException(404, "Caso no encontrado")
        data = row_to_dict(row)
        data["input"] = json.loads(data.pop("input_json"))
        data["output"] = json.loads(data["output_json"]) if data.get("output_json") else None
        data["edited"] = json.loads(data["edited_json"]) if data.get("edited_json") else None
        return data

    @app.post(f"{API_PREFIX}/cases/{{case_id}}/analyze")
    def analyze_case(case_id: str, body: AnalyzeBody) -> StreamingResponse:
        module = _require_module(body.module_id)
        case_input = body.input
        if body.module_id == "cirugia-general":
            case_input = _normalize_cg_input(case_input, case_id)
        elif body.module_id == "medicina-interna":
            case_input = _sanitize_vitals(case_input)
        persist_case(get_state().conn, case_id, body.module_id, case_input, None, "analyzing")

        def events():
            output = None
            failed = False
            for event in get_state().orchestrator.analyze_text(module, case_input):
                if event.get("event") == "result":
                    output = event["data"]
                if event.get("event") == "error":
                    failed = True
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
        edited = body.edited or (json.loads(row["output_json"]) if row["output_json"] else {})
        edited["status"] = "validated"
        edited["validated_by"] = body.physician_name
        edited["validated_at"] = utcnow()
        get_state().conn.execute(
            "UPDATE cases SET status=?, edited_json=?, updated_at=? WHERE id=?",
            ("validated", json.dumps(edited, ensure_ascii=False), utcnow(), case_id),
        )
        get_state().conn.commit()
        audit(get_state().conn, "case.validate", "case", case_id, {"physician": body.physician_name})
        return {"id": case_id, "status": "validated", "edited": edited}

    @app.post(f"{API_PREFIX}/cases/{{case_id}}/export")
    def export_case(case_id: str, body: ExportBody) -> FileResponse:
        row = get_state().conn.execute("SELECT * FROM cases WHERE id = ?", (case_id,)).fetchone()
        if not row:
            raise HTTPException(404, "Caso no encontrado")
        payload = json.loads(row["edited_json"] or row["output_json"] or "{}")
        path = export_result(case_id, payload, body.format, radiology=row["module_id"] == "radiologia")
        return FileResponse(path, filename=path.name)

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
        return {
            "attribution_note": "Las fuentes de Cirugía General incluidas en el RAG son CC BY 4.0 (y una CC BY 2.0 según el especialista) y requieren atribución. Radiología usa síntesis originales; el catálogo indica qué fuentes son solo referencia.",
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
        data["vision_available"] = bool(data.get("vision_model"))
        return data

    @app.post(f"{API_PREFIX}/radiology/ingest")
    async def radiology_ingest(
        files: list[UploadFile] = File(...),
        study_id: str | None = Form(None),
        anonymize: bool = Form(True),
    ) -> dict[str, Any]:
        _require_module("radiologia")
        study_id = study_id or new_study_id()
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
            array, meta, source_type = load_image(working if working.exists() else stored)
            quality = quality_check(array, meta)
            preview = stored.parent.parent / "preview" / (stored.stem + ".png")
            to_preview_png(array, preview)
            image_id = stored.stem + "-" + sha256_file(stored)[:8]
            get_state().conn.execute(
                """INSERT OR REPLACE INTO study_images
                   (id, study_id, filename, stored_path, preview_path, source_type, metadata_json, quality_json)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (image_id, study_id, stored.name, str(working), str(preview), source_type,
                 json.dumps(meta, ensure_ascii=False), json.dumps(quality, ensure_ascii=False)),
            )
            images.append(
                {
                    "image_id": image_id,
                    "filename": stored.name,
                    "source_type": source_type,
                    "metadata": meta,
                    "quality": quality,
                    "preview_url": f"{API_PREFIX}/radiology/preview/{study_id}/{preview.name}",
                    "deidentification": deid_info,
                    "sha256": sha256_file(stored),
                }
            )
        get_state().conn.commit()
        now = utcnow()
        get_state().conn.execute(
            """INSERT OR REPLACE INTO studies (id, status, input_json, created_at, updated_at)
               VALUES (?, ?, ?, COALESCE((SELECT created_at FROM studies WHERE id = ?), ?), ?)""",
            (study_id, "ingested", json.dumps({"images": images}, ensure_ascii=False), study_id, now, now),
        )
        get_state().conn.commit()
        audit(get_state().conn, "radiology.ingest", "study", study_id, {"n_images": len(images)})
        return {"study_id": study_id, "images": images}

    @app.get(f"{API_PREFIX}/radiology/preview/{{study_id}}/{{filename}}")
    def radiology_preview(study_id: str, filename: str) -> FileResponse:
        path = data_dir() / "studies" / study_id / "preview" / Path(filename).name
        if not path.is_file():
            raise HTTPException(404, "Vista previa no encontrada")
        return FileResponse(path)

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
        vlm, _ = find_vlm()
        payload["vision_available"] = bool(vlm) and not get_state().mock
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
            (study_id, "draft_ready", json.dumps(payload, ensure_ascii=False),
             json.dumps(output, ensure_ascii=False), json.dumps((output or {}).get("report_draft"), ensure_ascii=False),
             study_id, now, now),
        )
        get_state().conn.commit()
        persist_case(get_state().conn, study_id, "radiologia", payload, output, "draft")
        audit(get_state().conn, "radiology.analyze", "study", study_id, {"vision": payload["vision_available"]})
        return output or {"study_id": study_id, "status": "error", "events": events}

    @app.post(f"{API_PREFIX}/radiology/report/draft")
    async def radiology_redraft(request: Request) -> dict[str, Any]:
        payload = await request.json()
        study_id = payload.get("study_id")
        row = get_state().conn.execute("SELECT * FROM studies WHERE id = ?", (study_id,)).fetchone()
        if not row:
            raise HTTPException(404, "Estudio no encontrado")
        output = json.loads(row["output_json"] or "{}")
        if payload.get("report_draft"):
            output["report_draft"] = payload["report_draft"]
        if payload.get("findings"):
            output["findings"] = payload["findings"]
        get_state().conn.execute(
            "UPDATE studies SET output_json=?, report_json=?, updated_at=? WHERE id=?",
            (json.dumps(output, ensure_ascii=False), json.dumps(output.get("report_draft"), ensure_ascii=False), utcnow(), study_id),
        )
        get_state().conn.commit()
        return output

    @app.put(f"{API_PREFIX}/radiology/report/{{study_id}}/validate")
    def radiology_validate(study_id: str, body: ValidateBody) -> dict[str, Any]:
        row = get_state().conn.execute("SELECT * FROM studies WHERE id = ?", (study_id,)).fetchone()
        if not row:
            raise HTTPException(404, "Estudio no encontrado")
        output = json.loads(row["output_json"] or "{}")
        flags = output.get("red_flags") or output.get("urgent_flags") or []
        if flags and not body.urgent_flags_acknowledged:
            raise HTTPException(400, "Debe confirmar la lectura de las banderas de urgencia antes de firmar")
        validated = body.edited or output
        validated["status"] = "validated_by_physician"
        validated["ai_draft_banner"] = output.get("ai_draft_banner")
        validated["status"] = "validated_by_physician"
        validated["validated_by"] = body.physician_name
        validated["validated_at"] = utcnow()
        get_state().conn.execute(
            "UPDATE studies SET status=?, validated_json=?, updated_at=? WHERE id=?",
            ("validated_by_physician", json.dumps(validated, ensure_ascii=False), utcnow(), study_id),
        )
        get_state().conn.commit()
        audit(get_state().conn, "radiology.validate", "study", study_id, {"physician": body.physician_name, "flags": flags})
        return validated

    @app.get(f"{API_PREFIX}/radiology/studies/{{study_id}}")
    def radiology_study(study_id: str) -> dict[str, Any]:
        row = get_state().conn.execute("SELECT * FROM studies WHERE id = ?", (study_id,)).fetchone()
        if not row:
            raise HTTPException(404, "Estudio no encontrado")
        data = row_to_dict(row)
        for key in ("input_json", "output_json", "report_json", "validated_json"):
            if data.get(key):
                data[key.replace("_json", "")] = json.loads(data[key])
        images = get_state().conn.execute("SELECT * FROM study_images WHERE study_id = ?", (study_id,)).fetchall()
        data["images"] = [row_to_dict(img) for img in images]
        data["share_status"] = "validated_by_physician" if data.get("status") == "validated_by_physician" else "draft"
        return data

    @app.post(f"{API_PREFIX}/radiology/export/{{study_id}}")
    def radiology_export(study_id: str, body: ExportBody) -> FileResponse:
        row = get_state().conn.execute("SELECT * FROM studies WHERE id = ?", (study_id,)).fetchone()
        if not row:
            raise HTTPException(404, "Estudio no encontrado")
        payload = json.loads(row["validated_json"] or row["output_json"] or "{}")
        path = export_result(study_id, payload, body.format, radiology=True)
        return FileResponse(path, filename=path.name)

    @app.get(f"{API_PREFIX}/audit/export")
    def audit_export() -> dict[str, Any]:
        rows = get_state().conn.execute("SELECT * FROM audit_log ORDER BY id ASC").fetchall()
        return {"entries": [row_to_dict(row) for row in rows]}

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
    return data


def _normalize_cg_input(payload: dict[str, Any], case_id: str) -> dict[str, Any]:
    if payload.get("demografia") and payload.get("motivo_consulta") and payload.get("signos_vitales") is not None and payload.get("fase"):
        data = dict(payload)
        data.setdefault("case_id", case_id)
        vitals = dict(data.get("signos_vitales") or {})
        data["signos_vitales"] = {k: v for k, v in vitals.items() if v not in (None, "")}
        return data
    vitals = payload.get("vitals") or {}
    sex = payload.get("sex") if payload.get("sex") in {"M", "F"} else "M"
    age = int(payload.get("age") or 40)
    if age < 18:
        age = 18
    history = payload.get("surgical_history") or ""
    data = {
        "case_id": payload.get("case_id") or case_id,
        "fase": payload.get("fase") or "preoperatoria",
        "urgencia_estimada": payload.get("urgencia_estimada") or "urgente",
        "demografia": {"edad": age, "sexo": sex},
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
            }.items()
            if value not in (None, "")
        },
        "examen_fisico": {"hallazgos_texto": payload.get("physical_exam") or ""},
        "paraclinicos": {},
    }
    if payload.get("allergies"):
        data["alergias"] = [payload["allergies"]] if isinstance(payload["allergies"], str) else payload["allergies"]
    if payload.get("medications"):
        data["medicamentos"] = {"lista": [payload["medications"]] if isinstance(payload["medications"], str) else payload["medications"]}
    # Infer a few exam flags from free text so deterministic rules can fire from the UI form.
    exam_text = (payload.get("physical_exam") or "").lower()
    exam = data["examen_fisico"]
    if "tabla" in exam_text:
        exam["abdomen_en_tabla"] = True
    if "defensa" in exam_text:
        exam["defensa_involuntaria"] = True
    if "rebote" in exam_text and "general" in exam_text:
        exam["rebote_generalizado"] = True
    if "desproporcion" in exam_text:
        exam["dolor_desproporcionado"] = True
    return data


def _module(module_id: str):
    module = get_state().modules.get(module_id)
    if not module:
        raise HTTPException(404, f"Módulo no encontrado: {module_id}")
    return module


def _require_module(module_id: str):
    module = _module(module_id)
    if not module_enabled(get_state().conn, module_id):
        raise HTTPException(402, "Licencia ausente, vencida o sin este módulo")
    return module


app = create_app()
