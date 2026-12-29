#!/usr/bin/env python3
"""Escribe documentos RAG en español a partir del catálogo de Cirugía General."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CATALOG = ROOT / "knowledge-base" / "clinical" / "chief_complaints_cirugia.json"
OUT = ROOT / "knowledge-base" / "sources" / "cirugia-general" / "motivos-consulta"


def main() -> None:
    data = json.loads(CATALOG.read_text(encoding="utf-8"))
    OUT.mkdir(parents=True, exist_ok=True)
    for item in data["complaints"]:
        sources = item.get("sources") or []
        fuente_lines = []
        for src in sources:
            fuente_lines.append(
                "  - nombre: \"{nombre}\"\n    organizacion: \"{organizacion}\"\n    anio: {anio}\n    url: \"{url}\"\n    version: \"{version}\"\n    licencia: \"{licencia}\"".format(
                    nombre=src.get("nombre", "").replace('"', "'"),
                    organizacion=src.get("organizacion", "").replace('"', "'"),
                    anio=src.get("anio", ""),
                    url=src.get("url", ""),
                    version=src.get("version", src.get("anio", "")),
                    licencia=src.get("licencia", "").replace('"', "'"),
                )
            )
        diffs = []
        for diff in item.get("differentials") or []:
            kind = "no omitir" if diff.get("kind") == "cant_miss" else "frecuente"
            diffs.append(f"- **{diff['name']}** ({kind}): {diff.get('reasoning') or ''} Estudio sugerido: {diff.get('suggested_test') or ''}")
        flags = []
        for flag in item.get("red_flags") or []:
            flags.append(f"- **{flag['label']}**: {flag.get('reason')} Acción: {flag.get('action')}")
        scales = []
        for scale in item.get("scales") or []:
            scales.append(f"- `{scale['id']}`: {scale.get('reason')}")
        mgmt = item.get("management") or {}
        body = f"""---
id: motivo-{item['id']}
modulo: cirugia_general
especialidad: motivos_consulta
sindrome: {item['id']}
tipo: abordaje
poblacion: adulto
fuentes:
{chr(10).join(fuente_lines)}
version: "0.3"
fecha_revision: "2026-12-29"
estado: borrador_pendiente_revision_medica
idioma: es
---

# {item['label']}: abordaje por motivo de consulta

> Borrador de apoyo a la decisión clínica, pendiente de revisión médica. No sustituye el juicio presencial. Síntesis original; no copia el texto de las guías.

## Diagnósticos diferenciales

{chr(10).join(diffs)}

## Banderas rojas

{chr(10).join(flags) or "- Sin bandera específica además de los signos vitales."}

## Escalas opcionales

{chr(10).join(scales) or "- Ninguna escala es obligatoria para este motivo."}

## Qué hacer ahora con lo disponible

{chr(10).join("- " + line for line in (mgmt.get("now") or []) + (mgmt.get("level1") or []))}

## Estudios

Básico: {"; ".join(mgmt.get("workup_basic") or [])}.

Laboratorio: {"; ".join(mgmt.get("workup_lab") or [])}.

Imagen: {"; ".join(mgmt.get("workup_imaging") or [])}.

## Cuándo y cómo remitir

{chr(10).join("- " + line for line in (mgmt.get("refer") or []))}

## Cuarto nivel

{chr(10).join("- " + line for line in (mgmt.get("level4") or []))}

## Preguntas útiles

{chr(10).join("- " + q for q in item.get("questions") or [])}

## Seguimiento

Reevaluar signos vitales, dolor y tolerancia oral. Si aparece peritonismo, choque, sangrado activo o deterioro, la conducta pasa a remisión urgente. El seguimiento ambulatorio solo cabe cuando el cuadro es leve, estable y el paciente puede volver si empeora.
"""
        (OUT / f"{item['id']}.md").write_text(body, encoding="utf-8")
    print(f"docs={len(data['complaints'])} -> {OUT}")


if __name__ == "__main__":
    main()
