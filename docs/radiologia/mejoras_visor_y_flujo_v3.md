# Especificación de Mejoras v3 — Estación Radiológica Avanzada (MedLocal)

**Versión:** 3.0.0  
**Fecha:** 2026-12-20  
**Línea base verificada en repositorio:** `Cabiceab/Localmed`, rama `origin/main`, commit `35d921c` (incluye commits `087d53f` y `8bcd414`)  
**Estado de revisión clínica:** `pendiente_revision_radiologo`  
**Ruta destino:** `docs/radiologia/mejoras_visor_y_flujo_v3.md`

---

## 1. Diagnóstico exacto de lo implementado en `origin/main` (`35d921c`)

### 1.1 Ya implementado y funcionando
- **Backend (`src/core/localmed/radiology.py`, `api.py`, `db.py`):**
  - Carga DICOM y JPG/PNG con agrupación por `series_uid`, soporte multi-frame (`frames`), desidentificación básica de 22 etiquetas PHI, `dicom_codecs()` en `/radiology/health`, corrección de `MONOCHROME1` y `apply_window()` en `radiology.py`.
  - Endpoints activos: `GET /radiology/health`, `POST /radiology/ingest`, `GET /radiology/images/{image_id}/pixels`, `GET /radiology/pixels/{study_id}/{image_id}`, `GET /radiology/studies`, `POST /radiology/studies/{study_id}/annotations`, `POST /radiology/analyze`, `POST /radiology/report/draft`, `PUT /radiology/report/{study_id}/validate`, `POST /radiology/report/{study_id}/amend`, `GET /radiology/studies/{study_id}`, `POST /radiology/export/{study_id}`.
- **Frontend (`src/desktop/src/RadiologyViewer.tsx`, `App.tsx`):**
  - Visor `<canvas>` sobre píxeles originales (`Float32Array`) con zoom (rueda/botones), pan (arrastre), W/L (sliders + presets `1..4` por modalidad RX tórax, abdomen y ósea), brillo/contraste, invertir (con autodetección `MONOCHROME1`), ajustar, reiniciar, navegación de frames (`←/→` y botones), badge `NO DICOM (8 bits)`, y flujo de enmienda (`amend`) en `ResultView`.

### 1.2 Qué falta para superar un flujo radiológico convencional
1. **El visor desaparece al analizar:** en `App.tsx`, al terminar `analyze()` se cambia a `ResultView` y el médico deja de ver la imagen mientras edita el informe.
2. **Herramientas diagnósticas pendientes en `RadiologyViewer.tsx`:** falta **lupa**, **medición de distancia (mm/px)** y **ángulo**, **índice cardiotorácico (ICT) asistido**, **anotaciones/flechas en canvas conectadas al endpoint `/annotations`** (que ya existe en backend pero no está conectado en UI), **rotar 90° / voltear H-V**, **arrastre de ratón para W/L** (clic derecho o tecla `W`), **cine multiframe** (Play/Pause/FPS), **comparación lado a lado (`1x2`)**, y **overlay de metadatos DICOM en 4 esquinas** (conmutable con `O`).
3. **Lista de trabajo en UI:** el backend ya expone `GET /api/v1/radiology/studies`, pero la UI no tiene una tabla priorizada por *red flags* y estado del informe.
4. **Flujo inteligente superior al PACS/RIS convencional:** falta captura guiada de `viewer_findings` con el catálogo `descriptores_estructurados.json`, **frases normales en 1 clic** por compartimento, **checklist de control de calidad pre-firma**, **verificador de coherencia Hallazgos ↔ Impresión**, **registro cerrado (*closed-loop*) de comunicación de hallazgos críticos**, y conexión del clasificador opcional ONNX (`densenet121-res224-nih`, Apache-2.0, ~28–30 MB) para RX de tórax frontal.

---

## 2. Mejoras concretas y priorizadas al Visor y Flujo Clínico

| # | Mejora | Prioridad | ¿Existe en `origin/main`? | Cambio necesario (Backend / Frontend) | Criterio de aceptación verificable |
|---|---|---|---|---|---|
| **1** | **Vista dividida Visor + Editor (Workspace unificado)** | **P0 (Crítica)** | No (hoy cambia a `ResultView` sin visor) | Frontend (`App.tsx`): layout 2 columnas (`55 %` Visor + `45 %` Contexto/IA/Editor con pestañas) para editar y firmar viendo siempre la imagen. | El médico puede ajustar W/L o zoom en el visor mientras edita `Hallazgos` o `Impresión` sin perder cambios del borrador. |
| **2** | **Lista de trabajo priorizada por Red Flags** | **P0 (Crítica)** | Parcial (solo backend `GET /radiology/studies`) | Frontend: pantalla `WorklistView` consumiendo `GET /radiology/studies`, ordenando primero estudios con `red_flags` sin confirmar, con filtros por estado y modalidad. | Un estudio con `RF-RXT-001` aparece fijado arriba con badge rojo hasta ser firmado; clic abre el estudio directamente en la vista dividida. |
| **3** | **Medidas de distancia (mm/px), ángulo e ICT asistido** | **P0 (Crítica)** | No en UI (backend ya tiene `/annotations`) | Frontend (`RadiologyViewer.tsx`): capa SVG/Canvas sobre la imagen para trazar regla (`M`), ángulo (`A`) e **ICT asistido** (3 segmentos horizontales en RX tórax PA → calcula `ICT = (A+B)/C` con advertencia automática si la proyección es `AP_portatil`). Persistir con `POST /radiology/studies/{id}/annotations`. | Trazar una línea en un DICOM con `PixelSpacing` muestra valor en `mm`; en JPG/PNG muestra `px` con aviso; en RX tórax PA calcula ICT y permite insertarlo en el informe en 1 clic. |
| **4** | **Anotaciones vinculadas a hallazgos (`viewer_findings`)** | **P0 (Crítica)** | Parcial (backend tiene `/annotations` y schema acepta `viewer_findings`) | Frontend: al colocar una flecha/etiqueta (`N`) en el visor, abrir selector rápido basado en `lexicon/descriptores_estructurados.json` (lado, zona, descriptor) y enviarlo en `viewer_findings` al llamar `POST /radiology/analyze`. | Una flecha marcada en "base derecha — consolidación alveolar" aparece en el contexto y la IA la integra en `structured_finding_suggestions` con `origin: "medico"`. |
| **5** | **Frases normales de referencia en 1 clic** | **P0 (Crítica)** | No | Frontend (`ReportEditorPanel`): botón **"Completar compartimentos normales"** y botones individuales por compartimento usando `one_click_normal_phrases` de `descriptores_estructurados.json` y las 15 plantillas. | En menos de 1 segundo el médico llena los compartimentos sin hallazgos sin sobrescribir compartimentos ya editados. |
| **6** | **Verificador de coherencia Hallazgos ↔ Impresión y checklist pre-firma** | **P0 (Crítica)** | No | Backend (`radiology.py` / `rules.py`) + Frontend: antes de firmar, ejecutar chequeo determinista que detecta: (a) hallazgos críticos o *red flags* presentes en `findings` ausentes en `impression`, (b) contradicciones directas (p. ej. "neumotórax" en hallazgos y "sin neumotórax" en impresión), (c) motivo de estudio sin respuesta y (d) advertencia no-DICOM faltante en `technique`. | Si existe contradicción o falta una *red flag* en `impression`, la UI muestra advertencia explícita en el checklist pre-firma antes de habilitar la firma. |
| **7** | **Registro cerrado (*closed-loop*) de comunicación de hallazgos críticos** | **P0 (Crítica)** | Parcial (solo casilla `urgent_flags_acknowledged`) | Backend + Frontend: cuando hay una *red flag* de severidad `critica`, mostrar mini-formulario en la barra de firma para registrar **médico notificado**, **medio** (teléfono/presencial), **hora local** y **confirmación de lectura (*read-back*)**, guardado en `critical_communication_log` y en `audit_log`. | Al firmar un estudio con hallazgo crítico, el PDF/DOCX exportado y `audit_log` incluyen el registro verificable de a quién y a qué hora se notificó. |
| **8** | **Lupa, rotar 90° / voltear H-V, W/L con ratón y overlay DICOM** | **P1 (Alta)** | No | Frontend (`RadiologyViewer.tsx`): lupa circular 2x–4x bajo el cursor (`L`), rotación 90° (`R`), volteo (`H`/`V`), arrastre con clic derecho (o herramienta `W`) para ajustar WC/WW directamente sobre la imagen, y *overlay* de metadatos en 4 esquinas conmutable (`O`). | El radiólogo ajusta W/L sin soltar la imagen, usa lupa en ápices/fracturas sutiles y oculta/muestra metadatos con `O`. |
| **9** | **Comparación lado a lado (`1x2`) y cine multiframe** | **P1 (Alta)** | Parcial (hay stepFrame manual, no Play/Pause ni `1x2`) | Frontend: botón `1x2` para ver PA + Lateral (o estudio actual vs. previo) lado a lado con sincronización opcional de zoom/pan; botón Play/Pause + selector FPS (5/10/15) cuando `frames > 1`. | En un estudio PA + Lateral el médico ve ambas proyecciones a la vez; en un DICOM multiframe reproduce en bucle continuo a 10 FPS. |
| **10** | **Clasificador local ONNX opcional para RX de tórax** | **P1 (Alta)** | No (`onnxruntime` ya está en `pyproject.toml`) | Backend (`radiology.py`): módulo opcional `vision_onnx.py` que carga `densenet121-res224-nih.onnx` (Apache-2.0, ~28–30 MB) si existe en `models/vision/`, corre solo en `RX_TORAX` frontal y emite `vision_findings` con bandas `alta/moderada/baja`. | Con el archivo ONNX presente, `/radiology/health` reporta `vision_available: true` y sugiere hallazgos en <200 ms en CPU; sin el archivo, degrada limpiamente sin error. |

---

## 3. Notas de compatibilidad con `src/core/localmed/rules.py` y pruebas

1. **Motor determinista `rules.py`:**
   - Campos ya soportados y leídos por `rules.py`: `rule_id`, `label`, `clinical_phase` (filtra `fase_posterior_post_mvp` para `TC*`), `severity`, `requires_immediate_communication`, `trigger_keywords`, `recommended_action`, `rag_doc_ref`, `source_id`.
   - Campo nuevo añadido en v3: `communication_protocol` (cadena descriptiva del tiempo objetivo y protocolo de notificación). `rules.py` lo ignora de forma segura hoy; se recomienda propagarlo en el objeto de `flags` devuelto por `rules.py` para mostrarlo en la tarjeta roja de la UI.
   - Mejora recomendada en `rules.py`: incluir también `enriched.get("viewer_findings")` junto a `vision_findings` en la línea del `haystack` de `trigger_keywords` para garantizar que toda observación marcada por el médico en el visor dispare las reglas deterministas aunque no venga en `clinical_context`.
2. **Prueba `src/core/tests/test_radiology_eval.py`:**
   - Hoy tiene `assert len(cases) == 8`. Al integrar los 14 casos de `casos_prueba.jsonl` de v3, actualizar a `assert len(cases) >= 14` (o `== 14`).
