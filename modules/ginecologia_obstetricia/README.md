# Módulo: ginecologia_obstetricia

Contenido clínico del módulo local 100 % offline de Ginecología y Obstetricia (versión `0.2.0`, `review_status: borrador_pendiente_revision_medica`).

La versión 0.2.0 agrega motivos de consulta en `knowledge-base/clinical/chief_complaints_ginecologia.json`, 10 escalas opcionales nuevas y documentos RAG. Todo sigue pendiente de revisión médica.

- `manifest.json`: metadatos, declaración de las 9 subespecialidades y mapa de artefactos.
- `schemas/`: esquemas JSON Schema Draft 2020-12 de entrada (`input.schema.json`) y salida (`output.schema.json`).
- `prompts/`: instrucciones del sistema (`system.md`) y plantilla de consulta (`consulta.md`).
- `rules/red_flags.yaml`: 17 reglas deterministas de banderas rojas (`rf-obgyn-*`) y 7 guardas de datos faltantes obligatorios (`guard-obgyn-*`), 100 % compatibles con `src/core/localmed/rules.py`.
- `scales/`: 5 escalas clínicas deterministas con prefijo único `obgyn_`:
  - `obgyn_bishop.json` (`kind: "sum"`)
  - `obgyn_preeclampsia_severidad.json` (`kind: "sum"`)
  - `obgyn_meows.json` (`kind: "sum"`)
  - `obgyn_shock_index.json` (`kind: "formula"`, fórmula `obgyn_shock_index`)
  - `obgyn_rmi1.json` (`kind: "formula"`, fórmula `obgyn_rmi1`)
- `checklists/`: 3 listas de verificación estructuradas (`obgyn_control_prenatal_3280`, `obgyn_codigo_rojo_hpp`, `obgyn_evaluacion_ginecologica_tamizaje`).
- `templates/`: 3 plantillas de nota clínica (control prenatal, ginecología ambulatoria, urgencias gineco-obstétricas).
- `eval/`: 19 casos ficticios sincronizados en `casos-prueba-mvp.yaml` y `eval_cases.json`.

Las fuentes RAG verificadas se encuentran en `knowledge-base/sources/ginecologia_obstetricia/`.
