from __future__ import annotations

import json
import uuid
from pathlib import Path
from typing import Any, Iterator

from jsonschema import Draft202012Validator

from localmed import urgency
from localmed.constants import AI_DRAFT_BANNER, RADIOLOGY_DRAFT_BANNER, VISION_REQUIRED_NOTICE
from localmed.db import audit, utcnow
from localmed.llm import LLMError, MockLLM, extract_json
from localmed.modules import ClinicalModule
from localmed.rag import citations_from_hits, search
from localmed.rules import evaluate_rules


def new_case_id() -> str:
    return "CASO-" + uuid.uuid4().hex[:10].upper()


def validate_against(schema: dict[str, Any], payload: dict[str, Any]) -> list[str]:
    validator = Draft202012Validator(schema)
    return [f"{'/'.join(str(p) for p in err.path)}: {err.message}" for err in validator.iter_errors(payload)]


def case_query(module_id: str, case: dict[str, Any]) -> str:
    parts = [
        module_id,
        str(case.get("chief_complaint") or case.get("motivo_consulta") or ""),
        str(case.get("history_present_illness") or case.get("enfermedad_actual") or ""),
        str(case.get("pregnancy_status") or ""),
        str(case.get("gestational_age_weeks") or ""),
        str(case.get("obstetric_formula") or ""),
        str(case.get("physical_exam") or ""),
        str(case.get("labs") or ""),
        str(case.get("imaging") or ""),
        str(case.get("fase") or ""),
        str(case.get("clinical_suspicion") or ""),
        str((case.get("clinical_context") or {}).get("chief_complaint") or ""),
        str((case.get("clinical_context") or {}).get("clinical_suspicion") or ""),
        str(case.get("study_type") or ""),
        str(case.get("body_region") or ""),
        str(case.get("age_days") or ""),
        str(case.get("age_months") or ""),
        str(case.get("weight_kg") or ""),
        str(case.get("physical_exam") or ""),
        str(case.get("capillary_refill_sec") or (case.get("vitals") or {}).get("capillary_refill_sec") or ""),
        json.dumps(case.get("vision_findings") or [], ensure_ascii=False),
    ]
    return " ".join(p for p in parts if p).strip() or module_id


def build_messages(module: ClinicalModule, case: dict[str, Any], hits: list[dict[str, Any]],
                   rules: dict[str, Any]) -> list[dict[str, str]]:
    system = module.prompt("system")
    consult = module.prompt("consulta") or module.prompt("analyze")
    context_blocks = []
    for hit in hits:
        context_blocks.append(
            f"[{hit['chunk_id']} | {hit['title']} § {hit['section']}]\n{hit['text'][:1200]}"
        )
    context = "\n\n".join(context_blocks) if context_blocks else (
        "No se recuperaron fragmentos relevantes de la base local. No inventes citas."
    )
    reasoned = {}
    if module.id != "radiologia":
        from localmed.clinical_reasoner import reason

        reasoned = reason(case, module.id)
    user = (
        f"{consult}\n\n"
        f"CASO:\n{json.dumps(case, ensure_ascii=False, indent=2)}\n\n"
        f"REGLAS DETERMINISTAS YA EVALUADAS:\n{json.dumps(rules, ensure_ascii=False, indent=2)}\n\n"
        f"RAZONAMIENTO POR MOTIVO DE CONSULTA (úselo como base; no agregue diferenciales ajenos al motivo):\n"
        f"{json.dumps({k: reasoned.get(k) for k in ('complaints', 'differentials', 'red_flags', 'suggested_questions', 'plan_now', 'plan_refer')}, ensure_ascii=False)}\n\n"
        f"FRAGMENTOS RAG (solo para citar; no copie fragmentos crudos al plan):\n{context}\n\n"
        "Devuelve solo JSON válido según el esquema del módulo. "
        "Cita únicamente chunk_id presentes en los fragmentos. "
        "Las escalas no llenadas no deben usarse. "
        "Toda salida es un borrador para revisión médica."
    )
    return [
        {"role": "system", "content": system or "Eres un asistente clínico local. Responde en español con JSON."},
        {"role": "user", "content": user},
    ]


def merge_rules(output: dict[str, Any], rules: dict[str, Any], radiology: bool = False) -> dict[str, Any]:
    key = "red_flags" if radiology else "red_flags"
    existing = output.get(key) or output.get("urgent_flags") or []
    merged = []
    seen = set()
    for flag in (rules.get("red_flags") or []) + existing:
        label = flag.get("label") if isinstance(flag, dict) else str(flag)
        if label in seen:
            continue
        seen.add(label)
        if isinstance(flag, dict):
            flag = {**flag, "source": flag.get("source") or "model"}
            if radiology:
                flag.setdefault("rule_id", flag.get("id") or "RF-MODEL")
                flag.setdefault("severity", "alta" if str(flag.get("severity")) not in {"critica", "critical"} else "critica")
                if flag.get("severity") in {"critical", "high"}:
                    flag["severity"] = "critica" if flag.get("severity") == "critical" else "alta"
                flag.setdefault("requires_immediate_communication", bool(flag.get("requires_immediate_communication")))
                flag.setdefault("reason", flag.get("label"))
        merged.append(flag)
    output[key] = merged
    if radiology:
        output["urgent_flags"] = merged
    missing = list(output.get("missing_information") or [])
    for item in rules.get("missing_information") or []:
        if item not in missing:
            missing.append(item)
    if not radiology:
        output["missing_information"] = missing
    return output


def attach_radiology_citations(output: dict[str, Any], hits: list[dict[str, Any]]) -> dict[str, Any]:
    citations = []
    for hit in hits:
        meta = hit.get("metadata") or {}
        citations.append(
            {
                "chunk_id": hit["chunk_id"],
                "doc_id": hit.get("doc_id") or meta.get("doc_id") or hit.get("source_id"),
                "section": hit["section"],
                "source_ids": meta.get("source_ids") or [],
            }
        )
    output["citations"] = citations
    return output


def attach_cg_citations(output: dict[str, Any], hits: list[dict[str, Any]]) -> dict[str, Any]:
    citations = []
    for hit in hits:
        meta = hit.get("metadata") or {}
        citations.append(
            {
                "chunk_id": hit["chunk_id"],
                "source_id": meta.get("source_id") or hit.get("doc_id"),
                "fuente": meta.get("fuente") or hit.get("title"),
                "anio": int(meta.get("anio") or 2020),
                "seccion": meta.get("seccion") or hit.get("section") or "",
                "license": meta.get("license") or "CC BY 4.0",
            }
        )
    output["citations"] = citations
    return output


def normalize_cg_output(output: dict[str, Any], case: dict[str, Any], rules: dict[str, Any], hits: list[dict[str, Any]]) -> dict[str, Any]:
    from datetime import datetime, timezone

    flags = []
    for flag in output.get("red_flags") or []:
        if not isinstance(flag, dict):
            continue
        severity = flag.get("severity")
        if severity not in {"emergente", "urgente"}:
            severity = "emergente" if str(severity) in {"critica", "critical", "high"} else "urgente"
        flags.append(
            {
                "id": flag.get("id") or "RF_MODEL",
                "label": flag.get("label") or "Bandera",
                "severity": severity,
                "source": flag.get("source") if flag.get("source") in {"rule", "model"} else "rule",
                "immediate_action": flag.get("immediate_action") or flag.get("reason") or flag.get("label"),
                "source_id": flag.get("source_id") or flag.get("source_ref") or "local-rule",
            }
        )
    diffs = []
    for item in output.get("differentials") or []:
        if isinstance(item, dict) and item.get("diagnostico"):
            diffs.append(item)
        elif isinstance(item, dict):
            diffs.append(
                {
                    "diagnostico": item.get("name") or item.get("diagnostico") or item.get("title") or "Diferencial",
                    "supports": item.get("supports") or ([item["description"]] if item.get("description") else []),
                    "against": item.get("against") or [],
                    "suggested_test": item.get("suggested_test") or "Correlacionar con valoración presencial",
                }
            )
    missing = output.get("missing_information") or []
    structured_missing = []
    for item in missing:
        if isinstance(item, dict) and item.get("field"):
            structured_missing.append(item)
        else:
            structured_missing.append({"field": "dato_clinico", "reason": str(item), "source_id": "local-rule"})
    seen_missing = {item.get("reason") for item in structured_missing}
    structured_missing = [item for item in structured_missing if item.get("field") != "dato_clinico" or item.get("reason") not in {x.get("reason") for x in (rules.get("missing_information_structured") or [])}]
    seen_missing = {item.get("reason") for item in structured_missing}
    for item in rules.get("missing_information_structured") or []:
        if item.get("reason") not in seen_missing:
            structured_missing.append(item)
            seen_missing.add(item.get("reason"))
    output.update(
        {
            "case_id": case.get("case_id") or output.get("case_id") or "CASO",
            "fase": case.get("fase") or output.get("fase") or "preoperatoria",
            "sindrome": output.get("sindrome") or "sindrome_no_clasificado",
            "urgencia": output.get("urgencia") or case.get("urgencia_estimada") or "urgente",
            "conducta_sugerida": output.get("conducta_sugerida") or "requiere_valoracion_medica",
            "conducta_detalle": output.get("conducta_detalle") or "Requiere valoración quirúrgica presencial; este texto es un borrador.",
            "red_flags": flags,
            "differentials": diffs or [{"diagnostico": "Cuadro por caracterizar", "supports": [], "against": [], "suggested_test": "Valoración presencial"}],
            "suggested_workup": [
                item if isinstance(item, str) else (item.get("title") or item.get("description") or str(item))
                for item in (output.get("suggested_workup") or ["Valoración quirúrgica presencial"])
            ],
            "module": "cirugia-general",
            "missing_information": structured_missing,
            "escalas": output.get("escalas") or [{"nombre": "No calculada", "calculable": False, "valor": None, "interpretacion": "Datos insuficientes", "datos_faltantes": []}],
            "model_metadata": {
                "engine": (output.get("model_metadata") or {}).get("model_id") or "localmed",
                "mode": "local_llm_rag" if (output.get("model_metadata") or {}).get("mode") == "llama-server" else "rules_and_rag_draft",
                "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
                "rag_chunks_retrieved": len(hits),
            },
        }
    )
    return output


def attach_citations(output: dict[str, Any], hits: list[dict[str, Any]]) -> dict[str, Any]:
    allowed = {hit["chunk_id"] for hit in hits}
    citations = []
    for cite in output.get("citations") or []:
        if isinstance(cite, dict) and cite.get("chunk_id") in allowed:
            citations.append(cite)
    if not citations:
        citations = citations_from_hits(hits)
    output["citations"] = citations
    if not hits:
        output.setdefault("notes", "")
        note = "No se encontró respaldo específico en la base de conocimiento local; no se inventan fuentes."
        if note not in str(output.get("notes")):
            output["notes"] = (str(output.get("notes") or "") + " " + note).strip()
    return output


class Orchestrator:
    def __init__(self, modules: dict[str, ClinicalModule], llm_runtime: Any, mock: bool,
                 vision_runtime: Any | None = None) -> None:
        self.modules = modules
        self.llm_runtime = llm_runtime
        self.vision_runtime = vision_runtime
        self.mock = mock
        self.mock_llm = MockLLM()

    def analyze_text(self, module: ClinicalModule, case: dict[str, Any]) -> Iterator[dict[str, Any]]:
        yield {"event": "status", "message": "Validando entrada"}
        errors = validate_against(module.input_schema, case)
        if errors:
            yield {"event": "error", "message": "Entrada inválida", "details": errors}
            return
        yield {"event": "status", "message": "Evaluando reglas deterministas"}
        rules = evaluate_rules(module.rules, case)
        yield {"event": "rules", "data": rules}
        yield {"event": "status", "message": "Consultando base de conocimiento local"}
        hits = search(module.id, case_query(module.id, case), embedder=urgency.EMBEDDER)
        yield {"event": "rag", "data": citations_from_hits(hits)}
        yield {"event": "status", "message": "Generando borrador"}
        output = self._generate(module, case, hits, rules, radiology=False)
        output["ai_draft_banner"] = AI_DRAFT_BANNER
        output["status"] = "draft"
        output = merge_rules(output, rules, radiology=False)
        if module.id != "radiologia":
            from localmed.clinical_reasoner import apply_to_output, reason

            output = apply_to_output(output, reason(case, module.id), module.id)
            output = merge_rules(output, rules, radiology=False)
        if module.id == "cirugia-general":
            if not output.get("citations"):
                output = attach_cg_citations(output, hits)
            output = normalize_cg_output(output, case, rules, hits)
            output.pop("_keep_citations", None)
            from localmed.clinical_reasoner import apply_to_output, reason

            output = apply_to_output(output, reason(case, module.id), module.id)
            detalle = output.get("conducta_detalle") or ""
            if "Respaldo RAG" in detalle or detalle.strip().startswith("{") or "__c" in detalle:
                output["conducta_detalle"] = " ".join(output.get("que_hacer_ahora") or ["Requiere valoración quirúrgica presencial."])
        else:
            output = attach_citations(output, hits)
        schema_errors = validate_against(module.output_schema, output)
        if schema_errors:
            kind = "cirugia" if module.id == "cirugia-general" else "text"
            output = self.mock_llm.chat_json(module.id, case, hits, rules, schema_kind=kind)
            output = merge_rules(output, rules, radiology=False)
            if module.id == "cirugia-general":
                if not output.get("citations"):
                    output = attach_cg_citations(output, hits)
                output = normalize_cg_output(output, case, rules, hits)
                output.pop("_keep_citations", None)
            else:
                output = attach_citations(output, hits)
            output["notes"] = (output.get("notes") or "") + " Se aplicó reparación de esquema."
            if module.id != "radiologia":
                from localmed.clinical_reasoner import apply_to_output, reason

                output = apply_to_output(output, reason(case, module.id), module.id)
        yield {"event": "token", "text": output.get("case_summary", "")}
        yield {"event": "result", "data": output}

    def analyze_radiology(self, module: ClinicalModule, case: dict[str, Any]) -> Iterator[dict[str, Any]]:
        yield {"event": "status", "message": "Evaluando reglas y calidad"}
        rules = evaluate_rules(module.rules, case)
        hits = search(module.id, case_query(module.id, case), embedder=urgency.EMBEDDER)
        yield {"event": "rag", "data": citations_from_hits(hits)}
        vision_output = None
        if case.get("vision_available") and getattr(self, "vision_runtime", None) and getattr(self.vision_runtime, "base_url", None):
            vision_output = self._generate_vision(module, case, hits, rules)
            if vision_output:
                case = {**case, "_vision_output": vision_output, "vision_available": True}
            else:
                case = {**case, "vision_available": False}
        output = self._generate(module, case, hits, rules, radiology=True)
        if vision_output:
            from localmed.drafts import draft_radiology

            merged = draft_radiology(case, hits, rules, vision_output=vision_output)
            for key in ("suspicious_findings", "structured_description", "report_draft", "clinical_correlation"):
                if vision_output.get(key):
                    merged[key] = vision_output[key]
            merged["model_metadata"] = {**(merged.get("model_metadata") or {}), **(vision_output.get("model_metadata") or {})}
            merged["model_metadata"]["image_was_read"] = True
            merged["vision_notice"] = None
            output = merged
        output["ai_draft_banner"] = RADIOLOGY_DRAFT_BANNER
        output["status"] = "draft"
        output["module"] = "radiologia"
        if not case.get("vision_available"):
            output["vision_notice"] = VISION_REQUIRED_NOTICE
            output.setdefault("model_metadata", {})["image_was_read"] = False
        output = merge_rules(output, rules, radiology=True)
        flags = output.get("red_flags") or output.get("urgent_flags") or []
        log = dict(output.get("critical_communication_log") or {})
        log["required"] = any(
            isinstance(flag, dict) and (str(flag.get("severity")) in {"critica", "critical"} or flag.get("requires_immediate_communication"))
            for flag in flags
        )
        output["critical_communication_log"] = log
        output = attach_radiology_citations(output, hits)
        schema_errors = validate_against(module.output_schema, output)
        if schema_errors:
            repaired = self.mock_llm.chat_json(module.id, case, hits, rules, schema_kind="radiology")
            repaired = merge_rules(repaired, rules, radiology=True)
            repaired = attach_radiology_citations(repaired, hits)
            repaired["missing_information"] = list(repaired.get("missing_information") or []) + [
                "La salida del modelo se reparó para cumplir el esquema del módulo."
            ]
            output = repaired
        yield {"event": "result", "data": output}

    def _generate(self, module: ClinicalModule, case: dict[str, Any], hits: list[dict[str, Any]],
                  rules: dict[str, Any], radiology: bool) -> dict[str, Any]:
        kind = "radiology" if radiology else "text"
        runtime_ready = bool(getattr(self.llm_runtime, "ready", None) or getattr(self.llm_runtime, "base_url", None))
        if self.mock or not runtime_ready:
            return self.mock_llm.chat_json(module.id, case, hits, rules, schema_kind=kind)
        messages = build_messages(module, case, hits, rules)
        try:
            raw = self.llm_runtime.chat(messages, schema=module.output_schema)
            parsed = extract_json(raw)
            parsed.setdefault("model_metadata", {})
            parsed["model_metadata"].update(
                {
                    "model_id": str(getattr(self.llm_runtime, "model_path", "gguf")),
                    "module_version": module.manifest.get("version", "0.1.0"),
                    "processed_offline": True,
                    "mode": "llama-server",
                }
            )
            parsed.setdefault("module", module.id)
            return parsed
        except (LLMError, json.JSONDecodeError, KeyError, TypeError):
            fallback = self.mock_llm.chat_json(module.id, case, hits, rules, schema_kind=kind)
            fallback["notes"] = "El modelo local no devolvió JSON válido; se entrega un borrador de respaldo para revisión."
            fallback["model_metadata"]["mode"] = "fallback"
            return fallback

    def _generate_vision(self, module: ClinicalModule, case: dict[str, Any], hits: list[dict[str, Any]],
                         rules: dict[str, Any]) -> dict[str, Any] | None:
        from localmed.llm import LLMError, extract_json

        image_paths = [Path(p) for p in (case.get("vision_pngs") or []) if p]
        if not image_paths:
            return None
        context_blocks = []
        for hit in hits:
            context_blocks.append(f"[{hit['chunk_id']} | {hit['title']} § {hit['section']}]\n{hit['text'][:900]}")
        prompt = (
            f"{module.prompt('system')}\n\n"
            "Lee las imágenes adjuntas. No inventes hallazgos que no veas. "
            "Si la calidad no permite concluir, dilo. Devuelve solo JSON del esquema de Radiología.\n\n"
            f"CASO:\n{json.dumps({k: v for k, v in case.items() if k not in {'vision_pngs', '_vision_output', 'image_paths'}}, ensure_ascii=False)}\n\n"
            f"REGLAS:\n{json.dumps(rules, ensure_ascii=False)}\n\n"
            f"FRAGMENTOS RAG:\n{chr(10).join(context_blocks) or 'Sin fragmentos.'}\n"
        )
        try:
            raw = self.vision_runtime.chat_vision(prompt, image_paths, schema=module.output_schema)
            parsed = extract_json(raw)
            parsed.setdefault("model_metadata", {})
            parsed["model_metadata"].update(
                {
                    "model_id": str(getattr(self.vision_runtime, "model_path", "vlm")),
                    "vision_model_id": str(getattr(self.vision_runtime, "model_path", "vlm")),
                    "module_version": module.manifest.get("version", "0.1.0"),
                    "processed_offline": True,
                    "mode": "vlm",
                    "image_was_read": True,
                }
            )
            return parsed
        except (LLMError, json.JSONDecodeError, KeyError, TypeError, OSError):
            return None


def persist_case(conn, case_id: str, module_id: str, case_input: dict[str, Any], output: dict[str, Any] | None, status: str) -> None:
    from localmed.crypto import encrypt_json, encrypt_text

    now = utcnow()
    existing = conn.execute("SELECT id FROM cases WHERE id = ?", (case_id,)).fetchone()
    title = case_input.get("chief_complaint") or case_input.get("study_type") or module_id
    sealed_title = encrypt_text(str(title) if title else "")
    sealed_input = encrypt_json(case_input)
    sealed_output = encrypt_json(output) if output else None
    if existing:
        conn.execute(
            "UPDATE cases SET status=?, title=?, input_json=?, output_json=?, updated_at=? WHERE id=?",
            (status, sealed_title, sealed_input, sealed_output, now, case_id),
        )
    else:
        conn.execute(
            """INSERT INTO cases (id, module_id, title, status, input_json, output_json, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (case_id, module_id, sealed_title, status, sealed_input, sealed_output, now, now),
        )
    conn.commit()
    audit(conn, "case.save", "case", case_id, {"module_id": module_id, "status": status})
