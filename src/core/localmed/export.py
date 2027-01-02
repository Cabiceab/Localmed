from __future__ import annotations

import html
import json
import re
from pathlib import Path
from typing import Any

from localmed import BETA_NOTICE
from localmed.constants import AI_DRAFT_BANNER, RADIOLOGY_DRAFT_BANNER
from localmed.paths import data_dir

LABELS = {"indication": "Indicación", "technique": "Técnica", "comparison": "Comparación", "findings": "Hallazgos", "findings_text": "Hallazgos", "impression": "Impresión", "recommendations": "Recomendaciones"}


def export_dir() -> Path:
    path = data_dir() / "exports"
    path.mkdir(parents=True, exist_ok=True)
    return path


def plain_text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, list):
        return "\n".join(plain_text(item) for item in value if plain_text(item))
    if isinstance(value, dict):
        for key in ("diagnostico", "name", "title", "label", "finding", "reason", "description"):
            if value.get(key):
                return plain_text(value.get(key))
        return "; ".join(f"{k}: {plain_text(v)}" for k, v in value.items() if plain_text(v))
    text = str(value)
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"`([^`]+)`", r"\1", text)
    text = re.sub(r"^#{1,6}\s*", "", text, flags=re.MULTILINE)
    return text.strip()


def render_document(payload: dict[str, Any], banner: str, markdown: bool = False) -> str:
    def heading(text: str) -> str:
        return f"## {text}" if markdown else text
    lines = [banner, ""]
    if payload.get("case_summary"):
        lines += [heading("Resumen"), plain_text(payload["case_summary"]), ""]
    if payload.get("differentials"):
        lines.append(heading("Diagnósticos diferenciales"))
        for i, item in enumerate(payload["differentials"], 1):
            lines.append(f"{i}. {plain_text(item)}")
        lines.append("")
    flags = payload.get("alerts") or payload.get("red_flags") or payload.get("urgent_flags") or []
    if flags:
        lines.append(heading("Alertas"))
        for flag in flags:
            if isinstance(flag, dict):
                lines.append(f"- [{flag.get('severity')}] {plain_text(flag.get('title') or flag.get('label'))}: {plain_text(flag.get('reason'))}")
                if flag.get("communication_protocol"):
                    lines.append(f"  Comunicación: {plain_text(flag.get('communication_protocol'))}")
            else:
                lines.append(f"- {plain_text(flag)}")
        lines.append("")
    if payload.get("scale_results"):
        lines.append(heading("Escalas"))
        for item in payload["scale_results"]:
            lines.append(f"- {item.get('name')}: {item.get('score')}. {plain_text(item.get('interpretation'))}")
            if item.get("citation"):
                lines.append(f"  Fuente: {plain_text(item.get('citation'))}")
        lines.append("")
    if payload.get("checklist_results"):
        lines.append(heading("Listas de verificación"))
        for item in payload["checklist_results"]:
            lines.append(f"- {item.get('name')}: {item.get('done')}/{item.get('total')}")
        lines.append("")
    report = payload.get("report_draft")
    if isinstance(report, dict):
        lines.append(heading("Informe"))
        for key in ("indication", "technique", "comparison", "findings", "findings_text", "impression", "recommendations"):
            if report.get(key) not in (None, "", []):
                lines += [LABELS.get(key, key), plain_text(report[key]), ""]
    for key, title in (
        ("suggested_plan", "Plan"),
        ("suggested_workup", "Plan sugerido"),
        ("weight_based_dosing_notes", "Orientación ponderal"),
        ("age_vitals_interpretation", "Signos vitales según la edad"),
        ("caregiver_warning_signs", "Signos de alarma para el cuidador"),
        ("missing_information", "Información faltante"),
    ):
        if payload.get(key):
            lines.append(heading(title))
            for item in payload[key]:
                lines.append(f"- {plain_text(item)}")
            lines.append("")
    comm = payload.get("critical_communication_log")
    if isinstance(comm, dict) and (comm.get("required") or comm.get("notified_physician") or comm.get("notes")):
        lines.append(heading("Registro de comunicación crítica"))
        lines.append(f"Requerido: {'sí' if comm.get('required') else 'no'}")
        if comm.get("notified_physician"):
            lines.append(f"Médico notificado: {plain_text(comm.get('notified_physician'))}")
        if comm.get("channel"):
            lines.append(f"Medio: {plain_text(comm.get('channel'))}")
        if comm.get("notified_at"):
            lines.append(f"Hora: {plain_text(comm.get('notified_at'))}")
        lines.append(f"Confirmación de lectura (read-back): {'sí' if comm.get('read_back_confirmed') else 'no'}")
        if comm.get("notes"):
            lines.append(f"Notas: {plain_text(comm.get('notes'))}")
        lines.append("")
    if payload.get("citations"):
        lines.append(heading("Citas"))
        for cite in payload["citations"]:
            lines.append(f"- {plain_text(cite.get('title') or cite.get('fuente') or cite.get('doc_id') or cite.get('source_id'))} / {plain_text(cite.get('section') or cite.get('seccion'))} [{cite.get('chunk_id')}]")
        lines.append("")
    lines.append("Documento de apoyo. El médico tratante debe revisar y firmar el contenido clínico.")
    return "\n".join(lines).strip() + "\n"


def render_text(payload, banner):
    return render_document(payload, banner, False)


def export_result(entity_id: str, payload: dict[str, Any], fmt: str, radiology: bool = False) -> Path:
    fmt = fmt.lower()
    banner = RADIOLOGY_DRAFT_BANNER if radiology else AI_DRAFT_BANNER
    if payload.get("status") in {"validated", "validated_by_physician"}:
        banner = "Documento validado por el médico — conservar trazabilidad del borrador IA original"
    banner = f"{BETA_NOTICE}\n{banner}"
    text = render_text(payload, banner)
    dest = export_dir() / entity_id
    if fmt == "json":
        path = dest.with_suffix(".json")
        path.write_text(json.dumps({"aviso_beta": BETA_NOTICE, **payload}, ensure_ascii=False, indent=2), encoding="utf-8")
        return path
    if fmt == "txt":
        path = dest.with_suffix(".txt")
        path.write_text(text, encoding="utf-8")
        return path
    if fmt in {"md", "markdown"}:
        path = dest.with_suffix(".md")
        path.write_text(render_document(payload, banner, True), encoding="utf-8")
        return path
    if fmt in {"html", "htm"}:
        path = dest.with_suffix(".html")
        path.write_text("<!doctype html><html lang='es'><meta charset='utf-8'><body style='white-space:pre-wrap;font-family:sans-serif'>" + html.escape(text) + "</body></html>", encoding="utf-8")
        return path
    if fmt == "docx":
        from docx import Document
        doc = Document()
        doc.add_heading("Localmed", 1)
        for line in text.splitlines():
            doc.add_paragraph(line)
        path = dest.with_suffix(".docx")
        doc.save(str(path))
        return path
    if fmt == "pdf":
        from reportlab.lib.pagesizes import letter
        from reportlab.pdfgen import canvas
        path = dest.with_suffix(".pdf")
        pdf = canvas.Canvas(str(path), pagesize=letter)
        _, height = letter
        y = height - 50
        pdf.setFont("Times-Roman", 10)
        for raw in text.splitlines():
            line = raw
            while line:
                chunk, line = line[:110], line[110:]
                if y < 50:
                    pdf.showPage()
                    pdf.setFont("Times-Roman", 10)
                    y = height - 50
                pdf.drawString(40, y, chunk)
                y -= 14
        pdf.save()
        return path
    raise ValueError(f"Formato no soportado: {fmt}")
