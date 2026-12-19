# Esquema de RAG Local — Módulo de Radiología (MedLocal)

**Versión:** 1.0.0  
**Fecha:** 2026-12-19  
**Estado de revisión clínica:** `pendiente_revision_radiologo`  
**Ámbito:** Base de conocimiento local (*100 % offline*) para apoyo a la interpretación preliminar, correlación clínica y redacción de borradores de informes en MedLocal.

> **Aviso clínico y regulatorio:** Esta base de conocimiento está diseñada únicamente para **apoyo a la decisión clínica y documentación (borradores)** bajo supervisión médica (*Human-in-the-Loop*). No constituye un sistema de diagnóstico autónomo. Todo contenido clínico aquí estructurado requiere **revisión y aprobación formal por un médico radiólogo** antes de su despliegue asistencial.

---

## 1. Arquitectura de carpetas y trazabilidad

Siguiendo las convenciones del repositorio de MedLocal (`/workspace/medlocal/repo`):

- `knowledge-base/sources/radiologia/` — Documentos fuente en Markdown con front matter YAML, catálogo de fuentes (`sources_catalog.json/.csv/.md`), este esquema (`rag_schema.md`) y scripts de construcción (`tools/chunk_sources.py`, `tools/build_index.py`).
- `knowledge-base/indexes/radiologia/` — Artefactos generados automáticamente (no editar manualmente):
  - `radiologia_chunks.jsonl`: corpus troceado listo para indexar o auditar.
  - `radiologia_rag.sqlite`: índice SQLite FTS5 (BM25) con tabla opcional preparada para `sqlite-vec`.
  - `eval/retrieval_test.md`: reporte de pruebas de recuperación en español.
- *Mapeo con `MedLocal_Arquitectura_MVP.md` (sección 4 y 6):* lo que la propuesta inicial llamó `knowledge/sources/radiologia/` y `modules/radiologia/index/` corresponde en el repositorio real a `knowledge-base/sources/radiologia/` y `knowledge-base/indexes/radiologia/`.

---

## 2. Esquema de documentos fuente (Markdown + YAML Front Matter)

Cada documento en `knowledge-base/sources/radiologia/*.md` debe iniciar con front matter YAML con los siguientes campos obligatorios:

```yaml
---
doc_id: "rad-rx-torax-01"
title: "Radiografía de tórax: lectura sistemática y control de calidad técnica"
modality: "RX"                     # RX | TC | GENERAL
body_region: "torax"               # torax | abdomen | musculoesqueletico | craneo | abdomen_pelvis | general
clinical_phase: "mvp"              # mvp | fase_posterior_post_mvp | transversal
topics:
  - "lectura sistemática"
  - "calidad técnica"
  - "proyecciones PA AP lateral"
source_ids:
  - "SRC-IDKD-CHEST-2025"
  - "SRC-SP-LUNG-2026"
version: "1.0.0"
last_reviewed: "2026-12-19"
review_status: "pendiente_revision_radiologo"
---
```

---

## 3. Esquema de fragmentos (`radiologia_chunks.jsonl`)

Cada línea de `radiologia_chunks.jsonl` es un objeto JSON válido con la siguiente estructura:

| Campo | Tipo | Descripción |
| :--- | :--- | :--- |
| `chunk_id` | `string` | Identificador único determinista: `<doc_id>__c<NNN>` (p. ej., `rad-rx-torax-01__c001`). |
| `doc_id` | `string` | Identificador del documento padre. |
| `title` | `string` | Título del documento padre. |
| `section` | `string` | Título de la sección más específica (encabezado `##` o `###`). |
| `section_path` | `string` | Ruta jerárquica de encabezados (p. ej., `Título > Sección > Subsección`). |
| `modality` | `string` | Modalidad principal (`RX`, `TC`, `GENERAL`). |
| `body_region` | `string` | Región anatómica principal. |
| `topics` | `string[]` | Lista de temas clínicos del documento. |
| `keywords` | `string[]` | Palabras clave extraídas automáticamente del título, sección y términos clínicos frecuentes. |
| `text` | `string` | Contenido del fragmento (incluye contexto breve de sección si fue dividido). |
| `token_estimate` | `integer` | Estimación de tokens (~1.33 × palabras en español). |
| `source_ids` | `string[]` | IDs de fuentes del catálogo (`sources_catalog.json`) asociadas al documento. |
| `version` | `string` | Versión semántica del documento fuente. |
| `language` | `string` | Código ISO del idioma (`"es"`). |

### Reglas de troceo (*chunking*)
1. **Troceo por secciones Markdown (`##` / `###`):** se respeta la unidad clínica de cada sección para no cortar criterios diagnósticos a la mitad.
2. **Tamaño objetivo:** entre **300 y 600 tokens** estimados por fragmento.
   - Si varias subsecciones cortas consecutivas dentro del mismo `##` suman menos de 300 tokens, se agrupan cuando comparten jerarquía.
   - Si una sección supera ~600 tokens, se divide por párrafos/viñetas con un **solapamiento (*overlap*) aproximado de 50–80 tokens** (último párrafo o bloque breve de contexto) conservando `section_path`.

---

## 4. Estrategia de recuperación (*Retrieval*)

### 4.1 Modo base 100 % offline sin GPU: SQLite FTS5 (BM25)
- Se crea una tabla de metadatos `chunks` y una tabla virtual `chunks_fts` usando `FTS5` con el tokenizador `unicode61 remove_diacritics 2` para que las búsquedas en español funcionen indistintamente con o sin tildes (*neumotórax* / *neumotorax*, *cráneo* / *craneo*, *obstrucción* / *obstruccion*).
- Ponderación BM25 por columnas: mayor peso a `title`, `section` y `keywords`, seguido de `topics` y `text`.
- Filtros opcionales en tiempo de consulta por `modality` (`RX`, `TC`, `GENERAL`) y `body_region`.

### 4.2 Modo híbrido recomendado en producción: FTS5 (BM25) + Vectorial (`sqlite-vec`)
- **Modelo de embeddings sugerido:** `intfloat/multilingual-e5-small` (384 dimensiones, cuantizado ONNX INT8/FP16) o `BAAI/bge-m3` en equipos con mayor RAM.
- **Almacenamiento vectorial:** tabla virtual `chunks_vec` en la misma base SQLite mediante `sqlite-vec`.
- **Fusión de rankings:** *Reciprocal Rank Fusion* (RRF):
  $$\text{score}_{\text{RRF}}(d) = \frac{1}{k + \text{rank}_{\text{BM25}}(d)} + \frac{1}{k + \text{rank}_{\text{vec}}(d)}, \quad k = 60$$
- El script `build_index.py` construye el índice FTS5 de inmediato sin dependencias externas y expone el gancho `--with-embeddings` con instrucciones claras para habilitar `sqlite-vec` + ONNX en el entorno de empaquetado de MedLocal.

---

## 5. Formato de citas y política de no alucinación

1. Todo fragmento inyectado al prompt del LLM se identifica por `chunk_id`, `title`, `section` y `source_ids`.
2. Las respuestas estructuradas (campo `citations` del JSON de salida) y las notas de respaldo clínico deben citar en el formato:
   `[chunk_id | doc_id § sección | SRC-...]`
3. **Regla de ausencia de evidencia:** si la recuperación no devuelve fragmentos con relevancia suficiente (p. ej., patología compleja fuera del alcance del módulo o sin respaldo en la KB), el sistema debe declararlo explícitamente (*"No se encontró respaldo específico en la base de conocimiento local de Radiología para este hallazgo; se recomienda valoración directa por radiólogo y consulta de guías institucionales"*), **nunca inventar umbrales, clasificaciones ni referencias**.

---

## 6. Versionado, actualización y revisión por radiólogo

- **SemVer por documento y por catálogo:** `MAJOR.MINOR.PATCH`.
  - `PATCH`: correcciones tipográficas o de formato sin cambio clínico.
  - `MINOR`: adición de criterios, plantillas o nuevas fuentes verificadas.
  - `MAJOR`: cambio en el esquema JSONL o actualización mayor de guías clínicas (p. ej., nueva edición de Fleischner o BTS).
- **Ciclo de revisión:** todo documento nace con `review_status: "pendiente_revision_radiologo"`. Solo pasa a `"validado_radiologo"` cuando un médico radiólogo registra su revisión, fecha (`last_reviewed`) y observaciones.
- **Auditoría en MedLocal:** el índice `radiologia_rag.sqlite` incluye una tabla `index_metadata` con `schema_version`, `built_at_utc`, `source_doc_count`, `chunk_count` y `sha256` del JSONL, para trazabilidad en el `audit_log` del núcleo.

---

## 7. Política de licencias y redistribución en el software

Cada fuente registrada en `sources_catalog.json` lleva el campo `redistribution_in_software` con uno de cuatro valores:

| Valor | Significado | Qué se permite en el instalador de MedLocal |
| :--- | :--- | :--- |
| `permitido` | Dominio público o licencia abierta comercial sin restricciones. | Se puede resumir o incluir extractos fieles. |
| `permitido_con_atribucion` | Licencia abierta comercial con atribución (p. ej., CC BY 4.0 como ESR *Insights into Imaging*). | Se puede incluir síntesis o extractos manteniendo atribución explícita al autor, año, revista y licencia. |
| `solo_referencia` | Copyright cerrado, Free Access sin licencia comercial, o licencias CC con cláusula `-NC` / `-ND` (p. ej., StatPearls CC BY-NC-ND 4.0, Radiopaedia CC BY-NC-SA 3.0, Fleischner/RSNA, ACR, BTS). | **No se empaqueta texto copiado ni tablas literales.** Solo se cita como referencia bibliográfica de hechos y criterios médicos estándar redactados como **síntesis original en español** propia de MedLocal. |
| `por_revisar` | Acceso abierto institucional o editorial pendiente de verificación jurídica antes de redistribución textual (p. ej., libros IDKD Springer Open, GPC Minsalud Colombia). | Tratar operativamente igual que `solo_referencia` (solo síntesis original) hasta confirmación legal. |
