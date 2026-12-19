from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from localmed.constants import AI_DRAFT_BANNER, RADIOLOGY_DRAFT_BANNER
from localmed.paths import data_dir


def export_dir() -> Path:
    path = data_dir() / "exports"
    path.mkdir(parents=True, exist_ok=True)
    return path


def render_text(payload: dict[str, Any], banner: str) -> str:
    lines = [banner, ""]
    if payload.get("case_summary"):
        lines += ["Resumen", payload["case_summary"], ""]
    if payload.get("differentials"):
        lines.append("Diagnósticos diferenciales")
        for idx, item in enumerate(payload["differentials"], start=1):
            if isinstance(item, dict):
                name = item.get("diagnostico") or item.get("name") or item.get("title") or str(item)
            else:
                name = str(item)
            lines.append(f"{idx}. {name}")
        lines.append("")
    if payload.get("red_flags") or payload.get("urgent_flags"):
        lines.append("Banderas / alertas")
        for flag in payload.get("red_flags") or payload.get("urgent_flags") or []:
            label = flag.get("label") if isinstance(flag, dict) else str(flag)
            reason = (flag.get("reason") or flag.get("immediate_action") or "") if isinstance(flag, dict) else ""
            lines.append(f"- {label}: {reason}")
        lines.append("")
    report = payload.get("report_draft")
    if isinstance(report, dict):
        lines.append("Informe")
        for key in ("indication", "technique", "comparison", "findings", "findings_text", "impression", "recommendations"):
            if report.get(key):
                value = report[key]
                if isinstance(value, list):
                    value = "\n".join(str(item) for item in value)
                lines += [key, str(value), ""]
    if payload.get("suggested_plan"):
        lines.append("Plan")
        for item in payload["suggested_plan"]:
            lines.append(f"- {item}")
        lines.append("")
    if payload.get("suggested_workup"):
        lines.append("Plan sugerido")
        for item in payload["suggested_workup"]:
            if isinstance(item, dict):
                lines.append(f"- {item.get('title') or item.get('description') or item}")
            else:
                lines.append(f"- {item}")
        lines.append("")
    if payload.get("missing_information"):
        lines.append("Información faltante")
        for item in payload["missing_information"]:
            if isinstance(item, dict):
                lines.append(f"- {item.get('reason') or item.get('field')}")
            else:
                lines.append(f"- {item}")
        lines.append("")
    if payload.get("citations"):
        lines.append("Citas")
        for cite in payload["citations"]:
            title = cite.get("title") or cite.get("fuente") or cite.get("doc_id") or cite.get("source_id")
            section = cite.get("section") or cite.get("seccion")
            lines.append(f"- {title} / {section} [{cite.get('chunk_id')}]")
    return "\n".join(lines).strip() + "\n"


def export_result(entity_id: str, payload: dict[str, Any], fmt: str, radiology: bool = False) -> Path:
    fmt = fmt.lower()
    banner = RADIOLOGY_DRAFT_BANNER if radiology else AI_DRAFT_BANNER
    if payload.get("status") in {"validated", "validated_by_physician"}:
        banner = "Documento validado por el médico — conservar trazabilidad del borrador IA original"
    text = render_text(payload, banner)
    dest_base = export_dir() / entity_id
    if fmt == "json":
        path = dest_base.with_suffix(".json")
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        return path
    if fmt == "txt":
        path = dest_base.with_suffix(".txt")
        path.write_text(text, encoding="utf-8")
        return path
    if fmt == "docx":
        from docx import Document

        document = Document()
        document.add_heading("Localmed", level=1)
        for line in text.splitlines():
            document.add_paragraph(line)
        path = dest_base.with_suffix(".docx")
        document.save(str(path))
        return path
    if fmt == "pdf":
        from reportlab.lib.pagesizes import letter
        from reportlab.pdfgen import canvas

        path = dest_base.with_suffix(".pdf")
        pdf = canvas.Canvas(str(path), pagesize=letter)
        width, height = letter
        y = height - 50
        pdf.setFont("Times-Bold", 11)
        for line in text.splitlines():
            if y < 50:
                pdf.showPage()
                pdf.setFont("Times-Roman", 10)
                y = height - 50
            pdf.drawString(40, y, line[:110])
            y -= 14
            pdf.setFont("Times-Roman", 10)
        pdf.save()
        return path
    raise ValueError(f"Formato no soportado: {fmt}")
