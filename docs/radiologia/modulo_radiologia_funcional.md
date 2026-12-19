# Especificación Funcional y Técnica — Módulo de Radiología (MedLocal)

**Versión:** 2.0.0 (Prototipo Funcional de Estación Radiológica Local)  
**Fecha:** 2026-12-19  
**Ámbito:** Aplicación de escritorio 100 % offline (**Tauri 2 + React + TypeScript** / **Python 3.11 + FastAPI** / **llama.cpp** / **ONNX Runtime** / **SQLite-SQLCipher**), Windows 10/11 x64 prioritario.  
**Estado de revisión clínica:** `pendiente_revision_radiologo`  
**Repositorio destino:** `Cabiceab/Localmed` (`docs/radiologia/modulo_radiologia_funcional.md`)

---

## 1. Resumen ejecutivo y diagnóstico del estado actual en el repositorio

Esta especificación define cómo evolucionar el módulo de Radiología de **MedLocal** desde su base MVP actual hasta un **software radiológico local funcional** que permita al médico cargar estudios DICOM y JPG/PNG, manipular las imágenes en un visor interactivo, recibir sugerencias de hallazgos y diagnósticos diferenciales combinando imagen y contexto clínico, generar un borrador de informe estructurado, editarlo, versionarlo, firmarlo y exportarlo 100 % sin conexión.

### 1.1 Qué existe hoy en `Cabiceab/Localmed` (`origin/main`, commit `b5f4380`)

Tras inspeccionar `src/core/localmed/radiology.py`, `src/core/localmed/api.py`, `src/core/localmed/db.py`, `src/core/localmed/orchestrator.py`, `src/desktop/src/App.tsx` y `src/desktop/src/api.ts`, el estado real verificado es:

| Capacidad | Estado actual en `src/` | Brecha para estación radiológica funcional |
|---|---|---|
| **Carga de archivos** | `POST /api/v1/radiology/ingest` acepta múltiples `.dcm`, `.dicom`, `.png`, `.jpg`, `.jpeg`. Guarda copia original y SHA-256. | Falta soporte para cargar carpetas/series DICOM agrupadas por `SeriesInstanceUID`, manejo de multiframe (hoy `_load_dicom` descarta `array[1:]` al hacer `array = array[0]`) y listado de estudios previos (`GET /api/v1/radiology/studies`). |
| **Desidentificación DICOM** | `deidentify_dicom()` limpia 22 etiquetas PHI (`PHI_TAGS`) conservando `PatientSex`. | Falta opción explícita de qué mostrar en el visor (pseudonimizado) vs. exportación anónima y advertencia sobre texto "quemado" en píxeles (*burned-in annotation*). |
| **Chequeo de calidad** | `quality_check()` evalúa resolución (<256 px), desviación estándar (<1.0), oscuridad/brillo extremos y advertencia no-DICOM. | Mantener y ampliar en UI para mostrar notas técnicas junto al visor y trasladarlas automáticamente a la sección **Técnica** del informe. |
| **Visualizador** | `to_preview_png()` genera un PNG estático por min-max y `App.tsx` muestra `<img className="preview" />`. **No hay zoom, pan, ventana/nivel, brillo/contraste, inversión ni herramientas.** | **Brecha principal:** construir visor interactivo en `<canvas>` con zoom, pan, ventana/nivel (DICOM) y brillo/contraste (JPG/PNG), presets por modalidad, inversión (incluyendo corrección automática de `MONOCHROME1`), rotación/volteo, medidas, anotaciones y selector de series/frames. |
| **IA de imagen (Visión)** | `find_vlm()` busca modelo visual; si no existe, `vision_available = False` y `orchestrator.py` agrega `vision_notice`. Los hallazgos salen solo de metadatos + contexto clínico + RAG + reglas. | Integrar clasificador local **ONNX Runtime** opcional para RX de tórax (`DenseNet121`, ~28 MB, Apache-2.0) y permitir que el médico marque **hallazgos observados en el visor** para que el LLM local correlacione con el motivo de estudio y sugiera diferenciales. |
| **Borrador de informe y edición** | `POST /api/v1/radiology/analyze` produce `report_draft`, `red_flags` y citas RAG. `ResultView` permite editar y firmar (`PUT /api/v1/radiology/report/{study_id}/validate`). | Falta editor estructurado por secciones dedicadas (Indicación, Técnica, Comparación, Hallazgos por compartimento, Impresión, Recomendaciones), autoguardado de borrador editado, **versionado inmutable** (un informe validado no se sobrescribe sin crear nueva versión/enmienda) y vista lado a lado **Visor + Editor**. |
| **Exportación y auditoría** | `POST /api/v1/radiology/export/{study_id}` exporta PDF, DOCX y JSON; `audit_log` en SQLite usa cadena SHA-256 (`prev_hash` / `entry_hash`). | Agregar estado explícito `exported`, marca de agua clara si se exporta un borrador no firmado y registro de versión exportada en `audit_log`. |

---

## 2. Flujo clínico del radiólogo paso a paso

Este es el recorrido clínico real de principio a fin que debe soportar el módulo en una sola estación integrada:

1. **Paso 1 — Recepción / Carga del estudio:** El médico crea un estudio nuevo o abre uno existente desde la lista de trabajo. Arrastra o selecciona archivos DICOM (`.dcm` o carpeta de serie) o imágenes JPG/PNG. El sistema desidentifica los metadatos PHI en la copia de trabajo, extrae parámetros técnicos (modalidad, proyección, `WindowCenter/Width`, `PhotometricInterpretation`, `PixelSpacing`) y ejecuta el chequeo automático de calidad.
2. **Paso 2 — Visualización y manipulación diagnóstica:** Se abre el estudio en el visor principal (fondo negro para preservar adaptación visual). El médico ajusta **zoom**, **pan** y **ventana/nivel** (o **brillo/contraste** en JPG/PNG), aplica presets rápidos (p. ej., Pulmón, Óseo/Mediastino en RX de tórax), invierte o rota si es necesario, revisa miniaturas si hay varias proyecciones (PA + Lateral) y opcionalmente toma medidas o marca hallazgos/anotaciones.
3. **Paso 3 — Contexto clínico y motivo de estudio:** En el panel lateral (sin tapar la imagen), el médico confirma o ingresa tipo de estudio, edad, sexo, **motivo de estudio / síntomas**, sospecha clínica, antecedentes relevantes e informe previo (si existe).
4. **Paso 4 — Análisis asistido por IA (Imagen + Contexto + RAG + Red Flags):** Al pulsar **"Analizar con IA"**, el núcleo local ejecuta:
   - *(Si el clasificador ONNX de RX de tórax está instalado y el estudio es RX de tórax frontal):* inferencia local en CPU (<200 ms) que genera una probabilidad por etiqueta torácica (no calibrada clínicamente; se muestra como banda orientativa).
   - *(Siempre):* evaluación determinista de banderas rojas (`modules/radiologia/rules/red_flags.yaml`), recuperación RAG local (`radiologia_rag.sqlite`) y generación por el LLM local (`llama-server`) combinando hallazgos del clasificador (si existe) + hallazgos marcados por el médico en el visor + calidad técnica + contexto clínico.
   - El panel de IA muestra **hallazgos sugeridos**, **diagnósticos diferenciales ordenados**, **correlación con el motivo de estudio**, **banderas rojas** y **citas RAG**. El médico puede aceptar, modificar o descartar cada sugerencia antes o después de pasar al borrador.
5. **Paso 5 — Generación y edición del borrador de informe:** Se genera el borrador estructurado según la modalidad (`Indicación`, `Técnica`, `Comparación`, `Hallazgos`, `Impresión`, `Recomendaciones`) con el rótulo visible `BORRADOR GENERADO POR IA — PENDIENTE DE REVISIÓN Y FIRMA MÉDICA`. El médico edita libremente cualquier sección viendo la imagen al mismo tiempo (vista dividida). Cada guardado actualiza el estado a `edited` y registra auditoría.
6. **Paso 6 — Corrección, confirmación de banderas rojas y validación/firma médica:** Si existen banderas rojas activas, el sistema exige confirmación explícita de lectura (`urgent_flags_acknowledged = true`). El médico revisa su nombre/registro profesional y pulsa **"Validar y firmar informe"**. El sistema congela una versión inmutable (`v1`, estado `validated_by_physician`), conserva intacto el borrador original de IA para trazabilidad y escribe la firma en `audit_log`.
7. **Paso 7 — Exportación y eventual enmienda:** El médico exporta el informe en **PDF**, **DOCX** o **JSON** (anonimizado o pseudonimizado) y, si requiere corregir algo después de firmar, crea una **enmienda (`v2`)** que no sobrescribe `v1`, preservando el historial completo de versiones.

### 2.1 Diagrama de flujo completo (Mermaid)

```mermaid
flowchart TD
    A[Lista de Trabajo / Nuevo Estudio] --> B[Carga: DICOM / Carpeta / JPG / PNG]
    B --> C[Desidentificacion local + Extraccion de metadatos + Chequeo de calidad]
    C --> D[Visor Radiologico Interactivo: Zoom, Pan, W/L, Presets, Medidas, Anotaciones]
    D --> E[Panel de Contexto Clinico: Motivo, Sospecha, Antecedentes, Previo]
    E --> F{Clasificador ONNX local instalado y RX Torax?}
    F -- Si --> G[Inferencia ONNX local <200ms: probabilidades de hallazgos]
    F -- No --> H[Aviso visible: Sin modelo de vision local; usa hallazgos del visor + metadatos + clinica]
    G --> I[Motor Clinico Local: Reglas Red Flags + RAG FTS5/Vec + LLM texto]
    H --> I
    I --> J[Panel IA: Hallazgos sugeridos, Diferenciales, Correlacion con motivo, Red Flags, Citas]
    J --> K[Borrador de Informe Estructurado: Indicacion, Tecnica, Hallazgos, Impresion, Recomendaciones]
    K --> L[Edicion y correccion por el medico en vista dividida]
    L --> M{Hay Red Flags activas?}
    M -- Si --> N[Confirmacion obligatoria de lectura de Red Flags]
    M -- No --> O[Validacion y Firma Medica -> Version inmutable vN]
    N --> O
    O --> P[Exportacion PDF / DOCX / JSON]
    O --> Q{Requiere correccion posterior?}
    Q -- Si --> R[Crear Enmienda vN+1 sin sobrescribir vN]
    R --> L
```

### 2.2 Máquina de estados del informe, permisos y versionado

```mermaid
stateDiagram-v2
    [*] --> ingested: Carga de imagenes
    ingested --> ai_draft: Analisis IA completado
    ai_draft --> edited: Medico modifica campos o acepta/descarta sugerencias
    ai_draft --> validated_by_physician: Medico revisa, confirma Red Flags y firma
    edited --> validated_by_physician: Medico confirma Red Flags y firma
    validated_by_physician --> exported: Exportacion PDF / DOCX / JSON
    validated_by_physician --> amended_draft: Medico abre enmienda (nueva version vN+1)
    exported --> amended_draft: Medico abre enmienda (nueva version vN+1)
    amended_draft --> validated_by_physician: Medico firma version vN+1
```

**Reglas de control e integridad:**
- **Roles locales:** En el prototipo monousuario de escritorio el operador autenticado localmente es `local-physician` (con nombre y registro médico configurables en Ajustes). Un usuario con perfil de solo lectura o técnico (fase posterior) puede cargar estudios (`ingested`), pero **solo el médico** puede transicionar a `validated_by_physician`.
- **Inmutabilidad de informes validados:** Una vez que una versión alcanza `validated_by_physician`, la API **rechaza (`409 Conflict`)** cualquier `PUT` o `POST` que intente sobrescribir esa versión. Para modificar un informe ya firmado se debe invocar `POST /api/v1/radiology/report/{study_id}/amend`, que crea `version = N + 1` con `parent_version_id`, motivo de enmienda obligatorio y estado `amended_draft`.
- **Conservación del borrador original de IA:** La versión `v0` (`source = "ai_initial"`) se conserva siempre en `report_versions` para auditoría clínica y análisis de concordancia IA–médico.
- **Auditoría encadenada:** Toda transición (`ingest`, `analyze`, `draft.save`, `validate`, `amend`, `export`) genera un registro en `audit_log` con marca de tiempo UTC, actor, `study_id`, número de versión, hash del contenido del informe y cadena SHA-256 (`prev_hash` → `entry_hash`).

---

## 3. Pantallas del módulo de Radiología

La interfaz debe adoptar un **diseño de estación radiológica de tema oscuro en el área de imagen** (fondo `#0B0F14` en el lienzo para evitar deslumbramiento) combinado con paneles laterales claros o de alto contraste para lectura rápida de texto clínico.

### 3.1 Pantalla 1 — Lista de trabajo / Estudios (`WorklistView`)
- **Propósito:** Punto de entrada del módulo para buscar, filtrar y retomar estudios cargados, borradores pendientes o informes firmados.
- **Elementos:** Barra de búsqueda (por `study_id`, tipo de estudio o motivo), filtros por estado (`ingested`, `ai_draft`, `edited`, `validated_by_physician`, `exported`) y modalidad (`RX_TORAX`, `RX_ABDOMEN_SIMPLE`, `RX_OSEA_BASICA`), badge rojo si el estudio tiene *red flags* sin confirmar, botón primario **"Nuevo estudio"**.
- **Acciones:** Abrir estudio en la estación, filtrar, exportar rápido un estudio ya validado, eliminar estudio local (con confirmación y registro en `audit_log`).
- **Estados:**
  - *Vacío:* mensaje orientador + zona de arrastre directo para crear el primer estudio.
  - *Cargando:* esqueleto de filas.
  - *Error:* alerta con botón "Reintentar" si falla la conexión con `localmed-core`.
  - *Sin modelo de IA:* indicador discreto en cabecera ("LLM local: listo / Visión RX: no instalada").

### 3.2 Pantalla 2 — Carga de estudio (`IngestModal` o vista inicial de estudio)
- **Propósito:** Incorporar imágenes desde disco local de forma rápida y segura.
- **Elementos:** Zona *drag & drop* (archivos individuales `.dcm`, `.dicom`, `.png`, `.jpg`, `.jpeg` y botón **"Seleccionar carpeta DICOM"**), casilla **"Desidentificar metadatos DICOM al importar"** (activa por defecto), vista previa en miniatura de archivos detectados con tamaño, modalidad leída, número de frames y resultado del chequeo de calidad.
- **Acciones:** Agregar más proyecciones al mismo estudio, eliminar una imagen mal cargada, confirmar y pasar al Visor.
- **Estados:**
  - *Vacío:* instrucciones de formatos aceptados y advertencia sobre JPG/PNG vs. DICOM.
  - *Cargando:* barra de progreso por archivo (lectura, desidentificación, cálculo SHA-256).
  - *Error:* mensaje específico por archivo (formato no soportado, DICOM corrupto o compresión no decodificable sin códec), sin bloquear el resto de imágenes válidas.
  - *Carpeta vigilada (Fase 2):* configuración opcional en Ajustes para detectar automáticamente nuevos DICOM exportados desde un equipo local a una carpeta designada.

### 3.3 Pantalla 3 — Estación Principal: Visor Interactivo (`RadiologyViewer`)
- **Propósito:** Inspeccionar las imágenes diagnósticas con herramientas reales de manipulación.
- **Elementos:**
  - Barra superior de herramientas (iconos + tooltip con atajo): Selección/Pan, Zoom, Ventana/Nivel, Presets desplegables, Invertir, Rotar 90° izq/der, Voltear H/V, Ajustar a ventana / 1:1, Regla (distancia), Ángulo, Flecha/Anotación, Restablecer, Comparar (1x1 / 1x2), Mostrar/Ocultar metadatos.
  - Lienzo `<canvas>` principal con *overlay* de metadatos en las 4 esquinas (ocultable con tecla `O`).
  - Tira lateral o inferior de miniaturas (proyecciones/series del estudio actual).
  - Barra de reproducción *cine* (solo visible en DICOM multiframe o series multi-corte): Play/Pause, FPS, deslizador de frame `1 / N`.
- **Acciones:** Arrastrar ratón según herramienta activa, rueda para zoom o cambio de corte (en multiframe), clic derecho/medio para W/L rápido, doble clic para ajustar a ventana, clic en botón **"Enviar anotación a hallazgos"**.
- **Estados:**
  - *Vacío:* enlace para cargar imágenes.
  - *Cargando:* spinner sobre el lienzo mientras se decodifica el buffer de 16 bits.
  - *Error:* aviso con detalle técnico (p. ej., Transfer Syntax comprimida no soportada) y opción de abrir otra instancia.

### 3.4 Pantalla 4 — Panel de Contexto Clínico (`ClinicalContextPanel`)
- **Propósito:** Capturar la información clínica mínima indispensable para que la correlación y las reglas deterministas sean útiles.
- **Elementos:** Selector de tipo de estudio (`RX_TORAX`, `RX_ABDOMEN_SIMPLE`, `RX_OSEA_BASICA`), proyección(es) (autodetectadas desde DICOM si existen, editables), lateralidad, edad, sexo, **Motivo de estudio / síntomas** (obligatorio), **Sospecha clínica**, duración de síntomas, antecedentes relevantes, signos vitales/paraclínicos opcionales, campo **Informe previo** (texto) y lista rápida **"Hallazgos que observo en la imagen"** (chips seleccionables o texto breve que el médico puede marcar desde el visor).
- **Acciones:** Guardar contexto, lanzar **"Analizar con IA"**.
- **Estados:** Validación en línea de campos obligatorios antes de analizar; indicador de "Contexto modificado — requiere re-analizar" si el médico cambia datos tras un análisis previo.

### 3.5 Pantalla 5 — Panel de Sugerencias de IA, Diferenciales y Banderas Rojas (`AiAssistPanel`)
- **Propósito:** Presentar de forma transparente qué encontró la IA, de qué fuente provino y por qué.
- **Elementos:**
  - Cabecera de transparencia de fuente: badge indicando `Visión ONNX RX + LLM local` o `Sin modelo de visión: hallazgos del médico + metadatos + clínica`.
  - Bloque prioritario rojo de **Banderas Rojas (*Red Flags*)** con severidad (`critica` / `alta`), criterio activado y acción sugerida.
  - Bloque **Correlación con el motivo de estudio**: responde explícitamente si los hallazgos explican o no el motivo de consulta y advierte falsos negativos frecuentes de la modalidad.
  - Lista de **Hallazgos sugeridos** (con banda de confianza `alta / moderada / baja` y origen `onnx` / `visor` / `llm`) con botones **[Aceptar en informe]** y **[Descartar]**.
  - Lista de **Diagnósticos diferenciales sugeridos** (ordenados por plausibilidad clínica, con hallazgos a favor y en contra).
  - Acordeón de **Citas RAG utilizadas** (título del documento, sección y fragmento) e **Información faltante**.
- **Estados:**
  - *Vacío:* botón "Ejecutar análisis IA".
  - *Cargando:* progreso por pasos vía eventos (`Evaluando calidad y reglas` → `Clasificador de imagen` → `Búsqueda RAG` → `Generando sugerencias y borrador`).
  - *Error:* fallback seguro manteniendo siempre visibles las reglas deterministas y permitiendo redactar el informe manualmente.
  - *Sin modelo de IA (ni visión ni LLM):* aviso claro; el visor, las plantillas estructuradas, las reglas de red flags y la firma/exportación **siguen funcionando al 100 %**.

### 3.6 Pantalla 6 — Editor de Informe Estructurado (`ReportEditorPanel`)
- **Propósito:** Permitir al médico redactar, corregir y pulir el informe en vista dividida junto al visor.
- **Elementos:** Banner fijo amarillo/naranja `BORRADOR GENERADO POR IA — PENDIENTE DE REVISIÓN Y FIRMA MÉDICA` (cambia a verde `VALIDADO POR EL MÉDICO — vN` al firmar), selector de plantilla por modalidad, campos estructurados editables (**Indicación clínica**, **Técnica y calidad diagnóstica**, **Comparación**, **Hallazgos** subdividido por compartimentos anatómicos, **Impresión diagnóstica**, **Recomendaciones**), indicador de versión (`v0 IA`, `v1 borrador`), botones **"Guardar borrador"**, **"Insertar texto normal en compartimentos vacíos"** y **"Ver diferencias vs. borrador IA"**.
- **Estados:** Autoguardado local debounced (cada 3–5 s o al perder foco), bloqueo de solo lectura cuando la versión actual ya está firmada (con botón **"Crear enmienda vN+1"**).

### 3.7 Pantalla 7 — Validación, Firma y Exportación (`ValidateExportBar`)
- **Propósito:** Garantizar el cierre médico responsable (*Human-in-the-Loop*) y la entrega del documento.
- **Elementos:** Casilla obligatoria **"Confirmo haber revisado las banderas de urgencia detectadas"** (cuando hay *red flags*), nombre y registro profesional del médico firmante, botón **"Validar y firmar informe"**, menú de exportación (**PDF**, **DOCX**, **JSON**), casilla **"Exportar sin datos identificadores (anonimizado)"** (activa por defecto).
- **Estados:** Si el médico intenta exportar un borrador sin firmar, se permite solo con advertencia explícita y marca de agua visible `BORRADOR NO VALIDADO`.

### 3.8 Pantalla 8 — Historial y Comparación con Estudios Previos (`ComparisonView`)
- **Propósito:** Comparar la imagen actual con otra proyección del mismo estudio o con un estudio previo del mismo paciente pseudonimizado.
- **Elementos:** Visor en cuadrícula `1x2` lado a lado, selector de estudio/serie previa en el panel derecho, sincronización opcional de zoom/pan y acceso al texto del informe previo.

### 3.9 Atajos de teclado estándar del visor radiológico

| Atajo | Acción | Prioridad |
|---|---|---|
| `W` | Activar herramienta Ventana / Nivel (o Brillo / Contraste en JPG/PNG) | MVP |
| `Z` | Activar herramienta Zoom (o rueda del ratón) | MVP |
| `P` o `Espacio + arrastrar` | Activar herramienta Desplazamiento (*Pan*) | MVP |
| `I` | Invertir escala de grises | MVP |
| `R` / `Shift + R` | Rotar 90° horario / antihorario | MVP |
| `H` / `V` | Voltear horizontal / vertical | MVP |
| `F` | Ajustar imagen a la ventana (*Fit to window*) | MVP |
| `1` .. `5` | Aplicar preset de ventana 1 a 5 según modalidad | MVP |
| `0` o `Esc` | Restablecer vista (W/L inicial, zoom, pan, rotación) | MVP |
| `O` | Mostrar / ocultar *overlay* de metadatos DICOM | MVP |
| `M` | Herramienta Medición de distancia (regla) | MVP |
| `A` | Herramienta Ángulo | Fase 2 |
| `N` | Herramienta Anotación / flecha | MVP |
| `←` / `→` o `↑` / `↓` | Imagen/proyección anterior o siguiente (o frame en multiframe) | MVP |
| `Ctrl + S` | Guardar borrador editado del informe | MVP |

---

## 4. Especificación detallada del Visualizador Radiológico

### 4.1 Formatos soportados y arquitectura de renderizado

- **Formatos prioritarios:**
  - **DICOM (`.dcm`, `.dicom`, o sin extensión con cabecera `DICM` en byte 128):**
    - *Sin comprimir (imprescindible MVP):* Implicit VR Little Endian (`1.2.840.10008.1.2`), Explicit VR Little Endian (`1.2.840.10008.1.2.1`), Explicit VR Big Endian (`1.2.840.10008.1.2.2`).
    - *Comprimidos comunes (imprescindible MVP en RX hospitalaria):* JPEG Baseline (`.50`), JPEG Lossless (`.57`, `.70`), RLE Lossless (`.5`) y JPEG 2000 Lossless/Lossy (`.90`, `.91`). En Python (`localmed-core`), instalar `pylibjpeg`, `pylibjpeg-libjpeg` y `pylibjpeg-openjpeg` (o `gdcm`) junto con `pydicom` para decodificarlos offline sin errores.
    - *Multiframe:* cuando `NumberOfFrames > 1`, conservar todos los frames y servir por índice `frame=0..N-1` en lugar de descartar `array[1:]`.
  - **Imágenes raster 8 bits (`.jpg`, `.jpeg`, `.png`):** cargadas con advertencia obligatoria de pérdida de rango dinámico y ausencia de metadatos físicos/calibración espacial.

**Arquitectura recomendada de renderizado en tiempo real (sin lag al arrastrar W/L):**
1. El backend (`localmed-core`) decodifica el DICOM una vez con `pydicom`, aplica `RescaleSlope` / `RescaleIntercept` (Modality LUT) y expone un endpoint binario rápido (`GET /api/v1/radiology/images/{image_id}/pixels?frame=0`) que entrega el arreglo de intensidades en **`Int16Array` o `Float32Array`** (o `Uint8Array` para JPG/PNG) junto con sus metadatos de renderizado (`rows`, `cols`, `min`, `max`, `window_center`, `window_width`, `photometric`, `pixel_spacing`, `modality`).
2. El frontend React almacena ese buffer en memoria y ejecuta el mapeo **Ventana/Nivel → RGBA 8 bits** directamente en el cliente sobre un `<canvas>` HTML5 (toma <8 ms para una RX de 2048×2048), logrando arrastre fluido de W/L, zoom, pan, inversión y presets a 60 FPS sin hacer peticiones HTTP en cada movimiento del ratón.

### 4.2 Diferencia crítica: DICOM vs. JPG/PNG de 8 bits

| Aspecto técnico | DICOM (`.dcm`) | JPG / PNG (8 bits) |
|---|---|---|
| **Profundidad de bits** | `BitsStored` habitual de **10, 12 o 16 bits** (1 024 a 65 536 niveles de gris). Permite explorar pulmón, mediastino y hueso en la misma placa sin saturar. | **8 bits** (256 niveles, 0–255). El rango ya fue comprimido/recortado antes de exportar. |
| **Modality LUT (`RescaleSlope` / `RescaleIntercept`)** | En **TC**, transforma el valor crudo de píxel en **Unidades Hounsfield (UH)**: `UH = pixel * RescaleSlope + RescaleIntercept`. En **RX (CR/DX)**, los valores son intensidades relativas del detector (no existen UH estándar). | No existe; los valores son solo luminancia relativa 0–255. |
| **VOI LUT (`WindowCenter` / `WindowWidth`)** | El archivo suele traer valores óptimos del equipo (`WC`, `WW`, o tablas `VOILUTSequence`). El visor **debe iniciar con el WC/WW embebido** del archivo (o percentiles P2–P98 si faltan). | No existe WC/WW embebido. Se manipula mediante **Brillo** (desplazamiento de nivel) y **Contraste** (pendiente/ancho) o curva gamma. |
| **`PhotometricInterpretation`** | Si es **`MONOCHROME1`**, los valores altos representan negro (aire) y los bajos blanco (hueso): **el visor debe invertir automáticamente la LUT base** para mostrar el hueso blanco y el aire negro como en `MONOCHROME2`. *(Nota: `to_preview_png()` actual NO hace esta corrección y puede mostrar RX invertidas).* | Siempre se asume presentación directa (0 = negro, 255 = blanco); el botón "Invertir" sigue disponible manualmente. |
| **Calibración espacial (`PixelSpacing` / `ImagerPixelSpacing`)** | Permite medir distancias en **milímetros (mm)** reales (con nota de magnificación geométrica en RX). | Sin calibración espacial: las mediciones solo pueden mostrarse en **píxeles (px)** con advertencia explícita. |

### 4.3 Presets de ventana prácticos por modalidad

#### A. Radiografía convencional (RX: CR / DX) — Valores prácticos para DICOM y JPG/PNG

> **Nota técnica importante sobre RX DICOM:** A diferencia de la TC (que usa Unidades Hounsfield absolutas), en RX digital (CR/DX) cada fabricante y detector produce un rango dinámico distinto (p. ej., 0–4095 en 12 bits, 0–16383 en 14 bits, o 0–65535 en 16 bits). Por eso, los **presets de RX en DICOM** deben definirse como **factores relativos al `WC₀ / WW₀` embebido del archivo** (o, si el DICOM no trae WC/WW, tomando `WC₀ = P50` y `WW₀ = P98 - P2` de los píxeles dentro del campo de colimación). En **JPG/PNG de 8 bits**, se aplican sobre `[0..255]` con centro base `128` y ancho `255`.

| Modalidad | Preset (tecla) | Objetivo diagnóstico | Fórmula DICOM relativa a `WC₀, WW₀` | Equivalente JPG/PNG 8 bits (`Brillo / Contraste` o `WC / WW`) |
|---|---|---|---|---|
| **RX Tórax** | **1. Estándar / Original** | Lectura global equilibrada (parénquima + silueta) | `WC = WC₀`, `WW = WW₀` (VOI LUT nativa) | `WC = 128, WW = 255` (Brillo 0 %, Contraste 100 %) |
| **RX Tórax** | **2. Parénquima pulmonar** | Detectar infiltrados sutiles, nódulos, líneas de neumotórax | `WC = WC₀ - 0.12·WW₀`, `WW = 0.75·WW₀` | `WC = 110, WW = 190` (Brillo +10 %, Contraste 135 %) |
| **RX Tórax** | **3. Mediastino / Retrocardíaco / Tubos** | Ver tráquea, TET, CVC, SNG, columna dorsal y zona retrocardíaca | `WC = WC₀ + 0.18·WW₀`, `WW = 0.65·WW₀` | `WC = 155, WW = 165` (Brillo -15 %, Contraste 150 %) |
| **RX Tórax** | **4. Óseo / Costillas / Neumotórax invertido** | Revisar arcos costales, clavículas y línea pleural apical | `WC = WC₀ + 0.10·WW₀`, `WW = 0.55·WW₀` (+ opción Invertir `I`) | `WC = 140, WW = 140` (Contraste 180 % + opción Invertir) |
| **RX Abdomen** | **1. Estándar / Gas intestinal** | Patrón de gas, dilatación de asas y niveles hidroaéreos | `WC = WC₀`, `WW = WW₀` | `WC = 128, WW = 255` (Brillo 0 %, Contraste 100 %) |
| **RX Abdomen** | **2. Partes blandas / Líneas del psoas** | Siluetas renales, psoas, masas de densidad agua y líquido | `WC = WC₀ + 0.08·WW₀`, `WW = 0.60·WW₀` | `WC = 138, WW = 155` (Contraste 165 %) |
| **RX Abdomen** | **3. Aire libre / Subdiafragmático** | Resaltar neumoperitoneo sutil y neumatosis intestinal | `WC = WC₀ - 0.15·WW₀`, `WW = 0.70·WW₀` | `WC = 105, WW = 180` (Brillo +15 %, Contraste 140 %) |
| **RX Abdomen** | **4. Calcificaciones / Litiasis** | Litiasis urinaria, flebolitos, calcificaciones vasculares/biliares | `WC = WC₀ + 0.20·WW₀`, `WW = 0.50·WW₀` | `WC = 160, WW = 130` (Brillo -20 %, Contraste 195 %) |
| **RX Ósea** | **1. Óseo estándar** | Cortical, trabécula y alineación articular | `WC = WC₀`, `WW = WW₀` | `WC = 128, WW = 255` (Brillo 0 %, Contraste 100 %) |
| **RX Ósea** | **2. Cortical / Fractura sutil** | Alto contraste para trazos finos, fisuras y fisis pediátrica | `WC = WC₀ + 0.10·WW₀`, `WW = 0.50·WW₀` | `WC = 142, WW = 130` (Contraste 195 %) |
| **RX Ósea** | **3. Partes blandas / Derrame articular** | Signo de la almohadilla grasa (codo), derrame, edema y gas | `WC = WC₀ - 0.20·WW₀`, `WW = 0.65·WW₀` | `WC = 98, WW = 165` (Brillo +20 %, Contraste 155 %) |

#### B. Tomografía Computarizada (TC — Valores absolutos en Unidades Hounsfield, Fase 2 / soporte en visor)

Requiere aplicar `UH = pixel * RescaleSlope + RescaleIntercept` antes de aplicar la ventana:

| Preset TC | Nivel / Centro (`WL / WC`, UH) | Ancho (`WW`, UH) | Uso clínico |
|---|---|---|---|
| **Pulmón** | `-600` | `1500` | Parénquima pulmonar, nódulos, enfisema, neumotórax |
| **Mediastino / Tórax blando** | `+40` a `+50` | `350` a `400` | Grandes vasos, ganglios, derrame pleural, pared |
| **Abdomen / Partes blandas** | `+40` | `400` | Hígado, bazo, riñones, asas, líquido libre |
| **Hueso** | `+300` a `+500` | `1500` a `2000` | Fracturas, cortical ósea, columna |
| **Cerebro (parénquima)** | `+35` a `+40` | `80` | Hemorragia aguda, isquemia precoz, edema |
| **Subdural / Sangre** | `+75` | `215` | Hematoma subdural delgado adyacente a calota |

### 4.4 Metadatos DICOM en pantalla (*overlay*) y privacidad

- **Esquina superior izquierda (Identificación pseudonimizada):** `study_id`, sexo, edad (si existe en contexto), fecha del estudio (`StudyDate`). **Nunca** mostrar nombre completo, documento, teléfono ni dirección si está activa la desidentificación.
- **Esquina superior derecha (Adquisición):** Modalidad (`CR/DX/CT`), `BodyPartExamined`, `ViewPosition` (`PA/AP/LAT`), `Laterality`, advertencia roja `NO DICOM (8 bits)` si es JPG/PNG.
- **Esquina inferior izquierda (Visualización):** `Zoom: 125%`, `WC / WW` actual (o `Brillo / Contraste`), `Invertido` si aplica, resolución (`Cols × Rows`, `BitsStored`).
- **Esquina inferior derecha (Navegación):** `Serie 1/2 · Imagen 1/2` (o `Frame 1/N`) y escala gráfica (en mm si existe `PixelSpacing`).

### 4.5 Priorización de herramientas del visor (MVP Funcional vs. Fase 2)

| Herramienta / Capacidad | Prototipo Funcional (MVP actual — Implementar ya) | Fase 2 (Posterior) |
|---|---|---|
| Zoom fluido, Pan, Ajuste a ventana (`F`), Escala 1:1 | **Sí (Imprescindible)** | — |
| Ventana/Nivel por arrastre de ratón (DICOM) y Brillo/Contraste (JPG/PNG) | **Sí (Imprescindible)** | Curvas gamma / CLAHE opcional |
| Corrección automática `MONOCHROME1` + botón Invertir (`I`) | **Sí (Imprescindible)** | — |
| Presets por modalidad (RX tórax, abdomen, ósea; TC básico) | **Sí (Imprescindible)** | Presets personalizables por médico |
| Rotar 90° / Voltear H-V / Restablecer (`0`) | **Sí (Imprescindible)** | — |
| Miniaturas de múltiples proyecciones (PA + Lateral) | **Sí (Imprescindible)** | Árbol completo multi-estudio |
| Regla de distancia (mm con `PixelSpacing` o px con aviso) | **Sí (Imprescindible)** | Índice cardiotorácico asistido (ICT) |
| Anotación simple (flecha/etiqueta) vinculable a hallazgos del panel clínico | **Sí (Imprescindible)** | ROI elíptica con media/DE en UH (TC) |
| Herramienta de ángulo (Cobb / angulación de fracturas) | Opcional en MVP (recomendada en RX ósea) | **Sí** |
| Cine multiframe (Play/Pause/FPS) y scroll con rueda | Básico si `NumberOfFrames > 1` | **Sí (completo)** |
| Comparación lado a lado `1x2` (con proyección previa o estudio anterior) | Vista `1x2` básica entre imágenes del estudio | **Sí (sincronizada con estudios previos)** |
| Carpeta vigilada (*watch folder*) / PACS DICOM C-STORE | No | **Sí** |

---

## 5. Arquitectura de IA de Imagen y Contexto Clínico (Honestidad Técnica y Licencias)

### 5.1 Qué ve la IA y qué NO ve

Es fundamental ser explícito tanto en la arquitectura como en la interfaz:
- El LLM local configurado hoy en `packaging/models/manifest.json` (**Qwen2.5-1.5B / Qwen2.5-7B-Instruct GGUF** en `llama-server`) es un **modelo solo de texto**: **no ve píxeles**.
- Para que la IA sugiera hallazgos **a partir de la imagen**, MedLocal emplea una arquitectura híbrida en 2 capas:
  1. **Capa de Visión Local (Clasificador ONNX opcional para RX de tórax):** analiza directamente los píxeles de una radiografía frontal (PA/AP) en CPU con `onnxruntime` (ya instalado en `src/core/pyproject.toml`) y produce un vector de hallazgos candidatos con banda de confianza (`alta / moderada / baja`).
  2. **Capa Clínica y de Razonamiento (Reglas Deterministas + RAG + LLM de texto):** combina los hallazgos del clasificador ONNX (si está disponible) **+** los hallazgos observados/marcados por el médico en el visor **+** los metadatos y calidad técnica **+** el contexto clínico (motivo de estudio, sospecha, antecedentes, informe previo) para generar diagnósticos diferenciales, correlación clínica, banderas rojas y el borrador estructurado.
- **Límite clave:** En **RX de abdomen** y **RX ósea**, el clasificador torácico **NO aplica** y no debe ejecutarse; en esas modalidades la IA de texto trabaja con los metadatos, la calidad técnica, el contexto clínico y los hallazgos que el médico señale en el visor.

### 5.2 Modelos abiertos locales verificados (licencia, tamaño y uso comercial)

Verificado directamente en los repositorios oficiales (GitHub `mlmed/torchxrayvision`, Hugging Face Model API y Google Developers HAI-DEF Terms):

| Modelo | Alcance | Licencia publicada | Tamaño aproximado | ¿Permite uso comercial y redistribución? | Recomendación para MedLocal |
|---|---|---|---|---|---|
| **`torchxrayvision/densenet121-res224-nih`** (exportado a ONNX) | RX de tórax frontal (14 patologías: atelectasia, cardiomegalia, derrame, infiltrado, masa, nódulo, neumonía, neumotórax, consolidación, edema, enfisema, fibrosis, engrosamiento pleural, hernia) | **Apache-2.0** (código y pesos en HF/GitHub; entrenado sobre **NIH ChestX-ray14**, cuyo uso el NIH permite sin restricciones si se atribuye la fuente) | **28.4 MB** (`model.pt`) · **~28–30 MB** ONNX FP32 · **~8–10 MB** ONNX INT8 | **Sí**, Apache-2.0 permite uso comercial, modificación y redistribución con atribución. Al derivar de NIH ChestX-ray14 (uso sin restricciones con atribución: enlazar la página de descarga del NIH, reconocer al NIH Clinical Center y citar Wang et al., CVPR 2017), tiene el **menor riesgo jurídico** para empaquetar en software comercial. | **RECOMENDADO PARA PROTOTIPO COMERCIALIZABLE** (paquete ligero, CPU <150 ms, sin GPU). |
| **`torchxrayvision/densenet121-res224-all`** (exportado a ONNX) | RX de tórax frontal (18 etiquetas, mejor generalización multihospitalaria) | **Apache-2.0** en HF/GitHub, *pero* entrenado mezclando NIH + RSNA + PadChest + **CheXpert** (licencia de investigación no comercial) + **MIMIC-CXR** (PhysioNet credentialed) | **28.4 MB** (`model.pt`) · **~28–30 MB** ONNX FP32 | **Con cautela legal:** aunque el peso se distribuye bajo Apache-2.0, antes de comercializarlo conviene validación jurídica sobre los términos de los datasets CheXpert/MIMIC; ideal para **evaluación interna / prototipo no comercial** o descarga opcional. | Alternativa técnica de mayor cobertura; preferir `-nih` (o `-rsna` para neumonía) si se redistribuye comercialmente sin revisión legal adicional. |
| **`google/medgemma-4b-it`** (y MedGemma 2) | VLM multimodal (imagen 2D + texto) | **Health AI Developer Foundations (HAI-DEF) Terms of Use** (NO es Apache-2.0) | ~8 GB BF16 · **~2.5–3.5 GB** GGUF Q4_K_M (+ mmproj ~400–800 MB) | **Condicionado:** permite distribución solo si se traslada la Sec. 3.2 y Política de Uso Prohibido al contrato del usuario final, se incluye archivo `Notice`, se asume indemnidad total frente a Google y riesgo de revocación si una autoridad sanitaria clasifica a Google como fabricante de dispositivo médico. | **NO empaquetar en el instalador base MVP** (alto consumo RAM/disco + carga contractual). Evaluar solo como módulo opcional descargable en Fase 2. |

**Especificación de inferencia del clasificador ONNX (`densenet121-res224-nih`):**
- Preprocesamiento exacto de TorchXRayVision: escala de grises 1 canal, corrección `MONOCHROME1`, recorte centrado cuadrado, redimensionado a `224×224`, normalización al rango `[-1024, +1024]` (`float32`, tensor `[1, 1, 224, 224]`).
- Salida: 18 logits/probabilidades (filtrar únicamente las 14 etiquetas entrenadas en `nih`; las 4 no entrenadas se ignoran).
- Bandas de confianza (nunca diagnóstico definitivo). **Importante:** los umbrales operativos publicados por TorchXRayVision para este modelo (`op_threshs`) son muy bajos, del orden de 0,0004 a 0,11 según la etiqueta. Por eso no deben usarse cortes fijos de 0,70 o 0,45 sobre la salida sigmoid: casi todo quedaría como negativo. La banda debe calcularse por etiqueta respecto a su `op_threshs`, o con umbrales propios ajustados en casos locales:
  - probabilidad claramente por encima del umbral operativo de la etiqueta → `alta` (sugerir como hallazgo candidato prioritario; si es `Pneumothorax`, activar revisión de bandera roja).
  - probabilidad cercana al umbral operativo → `moderada` (sugerir para verificación en visor).
  - probabilidad por debajo del umbral operativo → no listar como positivo (o solo mencionar como negativo pertinente si responde al motivo de estudio).
  - Mostrar siempre el resultado como sugerencia para que el médico lo verifique en el visor, nunca como hallazgo confirmado.

### 5.3 Comportamiento obligatorio si el modelo de visión NO está instalado

La aplicación **nunca debe bloquearse ni inventar hallazgos visuales** cuando el modelo ONNX no esté presente (o cuando la modalidad sea RX de abdomen / RX ósea):
1. `GET /api/v1/radiology/health` devuelve `"vision_available": false` y `"vision_model": null` (o `"vision_supported_modalities": ["RX_TORAX"]`).
2. En el panel de IA se muestra un aviso claro y no bloqueante:
   > *"Modelo de visión local no instalado (o no aplicable a esta modalidad). Las sugerencias de IA se basan en metadatos técnicos, contexto clínico y los hallazgos que usted marque en el visor."*
3. El campo `vision_source` del resultado se marca explícitamente como `"physician_viewer_only"` (si el médico ingresó observaciones desde el visor) o `"metadata_and_clinical_only"` (si solo hay contexto clínico y metadatos).
4. El médico puede usar **todas las herramientas del visor**, marcar sus observaciones en 1 clic (chips rápidos por modalidad), recibir **correlación con el motivo de estudio**, **diagnósticos diferenciales**, **alertas de banderas rojas deterministas**, **citas RAG**, **borrador estructurado editable**, **firma** y **exportación**.

---

## 6. Estructura del informe por modalidad y campos editables

Todo informe radiológico en MedLocal sigue la estructura estándar de 6 bloques clínicos editables + bloque de seguridad/trazabilidad, adaptado por modalidad (alineado con `modules/radiologia/templates/*.md`):

### 6.1 Campos editables comunes a todas las modalidades

| Campo JSON en `report_draft` | Etiqueta en UI | ¿Editable por el médico? | Comportamiento por defecto |
|---|---|---|---|
| `indicacion` | **Indicación clínica** | Sí (texto multilínea) | Prellenado con edad, sexo, motivo de estudio y sospecha clínica. |
| `tecnica` | **Técnica y calidad diagnóstica** | Sí (texto multilínea) | Prellenado con modalidad, proyecciones DICOM, hallazgos de `quality_check()` y advertencia no-DICOM si aplica. |
| `comparacion` | **Comparación** | Sí (texto corto) | Prellenado con fecha/resumen del estudio previo o *"Sin estudios previos disponibles para comparación."* |
| `hallazgos` | **Hallazgos (por compartimento)** | Sí (campos estructurados por compartimento + modo texto libre) | Prellenado con hallazgos aceptados de IA/visor + botón para completar compartimentos sin alteraciones con redacción normal de referencia. |
| `impresion` | **Impresión diagnóstica** | Sí (lista numerada editable) | Síntesis jerárquica (hallazgo crítico primero, luego respuesta directa al motivo de estudio y diferenciales). |
| `recomendaciones` | **Correlato clínico y recomendaciones** | Sí (texto/lista editable) | Sugerencias de correlación clínica, seguimiento o estudio complementario (p. ej., TC si RX no concluyente). |
| `banderas_rojas` | **Banderas de urgencia (*Red Flags*)** | Confirmación obligatoria + nota médica | Generadas por `red_flags.yaml` + IA; el médico puede marcarlas como *confirmadas* o *descartadas con justificación*. |

### 6.2 Compartimentos específicos de `hallazgos` por modalidad

1. **RX de Tórax (`RX_TORAX`):**
   - `dispositivos_soporte` (TET, CVC, SNG, tubo a tórax, marcapasos)
   - `via_aerea` (tráquea, carina, bronquios principales)
   - `parenquima_pulmonar` (opacidades alveolares, intersticiales, nódulos/masas, atelectasias)
   - `pleura` (derrame, neumotórax, ángulos costofrénicos)
   - `silueta_cardiomediastinica_hilios` (corazón, mediastino, botón aórtico, hilios — con nota de no afirmar cardiomegalia en AP portátil)
   - `diafragma_abdomen_superior` (hemidiafragmas, aire libre subdiafragmático)
   - `pared_toracica_oseo` (costillas, clavículas, columna visible, tejidos blandos)
2. **RX de Abdomen Simple (`RX_ABDOMEN_SIMPLE`):**
   - `patron_gas_intestinal` (intestino delgado, colon, recto, niveles hidroaéreos)
   - `gas_extraluminal` (neumoperitoneo, Rigler, neumatosis, aerobilia/gas portal)
   - `organos_solidos_psoas` (siluetas hepática/esplénica/renal, líneas del psoas, masas)
   - `calcificaciones_cuerpos_extranos` (litiasis urinaria/biliar, flebolitos, cuerpos extraños)
   - `oseo_y_bases_pulmonares` (pelvis, columna lumbar, bases pulmonares visibles)
3. **RX Ósea Básica (`RX_OSEA_BASICA`):**
   - `alineacion_articulaciones` (congruencia, luxación/subluxación)
   - `estructuras_oseas_corticales` (hueso, segmento, trazo, desplazamiento/angulación, conminución, compromiso articular, Salter-Harris si pediátrico)
   - `signos_indirectos_partes_blandas` (derrame articular, signo de almohadilla grasa, edema, gas en tejidos blandos, cuerpos extraños)
   - `mineralizacion_osea` (calidad ósea general, lesiones líticas/blásticas)
4. **TC (Cráneo / Tórax / Abdomen-Pelvis — Fase 2):** mantiene la misma estructura de 6 secciones usando las plantillas ya presentes en `modules/radiologia/templates/tc_*.md`.

---

## 7. Contrato de API local (`/api/v1/radiology/*`)

Todos los endpoints corren exclusivamente en `127.0.0.1` con cabecera `X-Localmed-Token` (excepto donde el cliente Tauri use token en sesión). Se conserva compatibilidad total con los endpoints ya implementados en `src/core/localmed/api.py` y se añaden los necesarios para el visor y versionado:

| Método y Ruta | Estado en `src/` | Propósito |
|---|---|---|
| `GET /api/v1/radiology/health` | Existente (ampliar) | Estado del módulo, `vision_available`, `vision_model`, `vision_supported_modalities`, `llm_available`, códecs DICOM disponibles. |
| `GET /api/v1/radiology/studies` | **Nuevo** | Lista de trabajo filtrable por `status`, `study_type`, `q`, paginada. |
| `POST /api/v1/radiology/ingest` | Existente (ampliar) | Carga 1..N archivos DICOM/JPG/PNG; agrupa por `SeriesInstanceUID`, conserva `NumberOfFrames`, desidentifica PHI, extrae metadatos de renderizado (`rescale_slope`, `rescale_intercept`, `pixel_spacing`, `photometric`, `window_center`, `window_width`). |
| `GET /api/v1/radiology/images/{image_id}/meta` | **Nuevo** | Metadatos completos de visualización (incluyendo presets recomendados calculados para esa imagen y número de frames). |
| `GET /api/v1/radiology/images/{image_id}/pixels` | **Nuevo** | Devuelve buffer binario (`application/octet-stream`) con arreglo `int16`/`float32`/`uint8` del frame solicitado (`?frame=0`) y cabeceras `X-Rows`, `X-Cols`, `X-Dtype`, `X-Min`, `X-Max`, `X-Photometric`. |
| `GET /api/v1/radiology/preview/{study_id}/{filename}` | Existente (corregir) | Vista previa PNG (miniaturas / lista de trabajo), **corrigiendo `MONOCHROME1` y aplicando VOI LUT**. |
| `POST /api/v1/radiology/studies/{study_id}/annotations` | **Nuevo** | Guardar/actualizar mediciones (distancia/ángulo) y anotaciones del visor asociadas a una imagen. |
| `POST /api/v1/radiology/analyze` | Existente (ampliar) | Ejecuta visión ONNX (si disponible y RX tórax) + reglas deterministas + RAG + LLM texto; acepta `viewer_findings` del médico y devuelve `suspicious_findings`, `differential_diagnoses`, `study_reason_correlation`, `red_flags`, `report_draft`, `vision_source`. |
| `POST /api/v1/radiology/report/draft` | Existente (ampliar) | Guarda borrador editado del médico (transiciona a `edited` y registra revisión). Rechaza con `409` si el estudio está bloqueado en estado validado sin abrir enmienda. |
| `PUT /api/v1/radiology/report/{study_id}/validate` | Existente (ampliar) | Firma médica: exige `urgent_flags_acknowledged=true` si hay *red flags*, congela versión inmutable `vN` en `report_versions` y actualiza estado a `validated_by_physician`. |
| `POST /api/v1/radiology/report/{study_id}/amend` | **Nuevo** | Crea nueva versión editable `vN+1` a partir de una versión validada con `amendment_reason` obligatorio, sin sobrescribir `vN`. |
| `GET /api/v1/radiology/studies/{study_id}` | Existente (ampliar) | Devuelve estudio completo: imágenes/series, anotaciones, contexto, análisis IA, versión actual e historial de `report_versions`. |
| `POST /api/v1/radiology/export/{study_id}` | Existente (ampliar) | Exporta PDF, DOCX o JSON de la versión indicada (`version`, `anonymize=true`), marca estado `exported` si era validada o estampa marca de agua `BORRADOR NO VALIDADO` si es borrador. |

### 7.1 Ejemplos de Request / Response JSON

#### Ejemplo `POST /api/v1/radiology/analyze` (Request)
```json
{
  "study_id": "EST-A1B2C3D4E5",
  "study_type": "RX_TORAX",
  "body_region": "torax",
  "projections": ["PA", "LATERAL"],
  "clinical_context": {
    "age_years": 64,
    "sex": "M",
    "chief_complaint": "Fiebre de 38.8 C y tos productiva hace 4 dias",
    "clinical_suspicion": "Neumonia adquirida en la comunidad",
    "symptoms_duration": "4 dias",
    "relevant_history": ["EPOC leve", "Exfumador"],
    "vitals_and_labs": { "spo2_pct": 91, "fr_rpm": 24, "fc_lpm": 104 }
  },
  "viewer_findings": [
    {
      "image_id": "rx_pa-8a1f2c3d",
      "location": "lobulo inferior derecho",
      "description": "Opacidad alveolar con broncograma aereo y borramiento parcial del hemidiafragma derecho",
      "preset_used": "parenquima_pulmonar"
    }
  ]
}
```

#### Ejemplo `POST /api/v1/radiology/analyze` (Response resumida)
```json
{
  "module": "radiologia",
  "study_id": "EST-A1B2C3D4E5",
  "status": "draft",
  "vision_source": "hybrid_onnx_and_physician",
  "ai_draft_banner": "BORRADOR GENERADO POR IA — PENDIENTE DE REVISIÓN Y FIRMA MÉDICA",
  "technical_quality": {
    "adequacy": "adecuada",
    "non_dicom_warning": false,
    "limitations": []
  },
  "suspicious_findings": [
    {
      "finding": "Consolidacion alveolar en lobulo inferior derecho",
      "location": "base pulmonar derecha",
      "confidence_band": "alta",
      "source": "hybrid_onnx_and_physician"
    }
  ],
  "differential_diagnoses": [
    {
      "diagnosis": "Neumonia adquirida en la comunidad (consolidacion lobar derecha)",
      "likelihood": "alta",
      "supporting_features": ["Fiebre y tos productiva de 4 dias", "Opacidad alveolar basal derecha con broncograma aereo"],
      "against_or_to_exclude": ["Evaluar derrame paraneumonico asociado en proyeccion lateral"]
    },
    {
      "diagnosis": "Atelectasia basal derecha o tapon mucoso",
      "likelihood": "moderada",
      "supporting_features": ["Antecedente de EPOC"],
      "against_or_to_exclude": ["Buscar signos de perdida de volumen (elevacion hemidiafragmatica o traccion cisural)"]
    }
  ],
  "study_reason_correlation": {
    "explains_chief_complaint": "si_probable",
    "summary": "La consolidacion basal derecha observada correlaciona directamente con el cuadro febril respiratorio agudo y la sospecha de NAC."
  },
  "red_flags": [],
  "report_draft": {
    "version": 0,
    "indicacion": "Masculino de 64 años con fiebre y tos productiva de 4 días; sospecha de NAC.",
    "tecnica": "Radiografía de tórax en proyecciones PA y lateral en bipedestación. Calidad técnica adecuada.",
    "comparacion": "Sin estudios previos disponibles para comparación.",
    "hallazgos": {
      "dispositivos_soporte": "Sin dispositivos médicos visibles.",
      "via_aerea": "Tráquea central y de calibre conservado.",
      "parenquima_pulmonar": "Opacidad alveolar con broncograma aéreo en lóbulo inferior derecho.",
      "pleura": "Ángulos costofrénicos libres; descartar pequeño derrame paraneumónico en lateral.",
      "silueta_cardiomediastinica_hilios": "Silueta cardíaca de tamaño conservado, mediastino e hilios sin ensanchamiento.",
      "diafragma_abdomen_superior": "Borramiento parcial del hemidiafragma derecho por vecindad; sin aire libre subdiafragmático.",
      "pared_toracica_oseo": "Estructuras óseas visibles sin lesiones agudas."
    },
    "impresion": [
      "Consolidación alveolar en lóbulo inferior derecho compatible con proceso infeccioso neumónico en el contexto clínico referido.",
      "Sin evidencia de neumotórax ni derrame pleural significativo."
    ],
    "recomendaciones": [
      "Correlacionar con clínica, oximetría (SpO2 91 %) y escalas de severidad (CURB-65).",
      "Considerar radiografía de control según evolución clínica y factores de riesgo de tabaquismo."
    ]
  },
  "citations": [
    { "chunk_id": "rad-rx-torax-03-c04", "doc_id": "rad-rx-torax-03", "section": "Neumonia y consolidacion" }
  ]
}
```

#### Códigos de error estándar
- `400 Bad Request`: entrada inválida contra `input.schema.json`, formato de archivo no soportado o intento de validar sin confirmar `red_flags`.
- `402 Payment Required`: licencia ausente, vencida o sin el módulo `radiologia`.
- `404 Not Found`: `study_id`, `image_id` o `frame` inexistente.
- `409 Conflict`: intento de sobrescribir un informe ya validado sin invocar `/amend`.
- `422 Unprocessable Entity`: DICOM corrupto o Transfer Syntax comprimida sin códec disponible.

---

## 8. Modelo de datos local (SQLite / SQLCipher)

Extensión compatible hacia atrás sobre las tablas `studies`, `study_images` y `audit_log` ya presentes en `src/core/localmed/db.py`:

```sql
-- Ampliacion de study_images (via ALTER TABLE o migracion versionada)
-- Nuevas columnas: series_uid TEXT, instance_number INTEGER, num_frames INTEGER DEFAULT 1,
--   modality TEXT, view_position TEXT, photometric TEXT, window_center REAL, window_width REAL,
--   rescale_slope REAL DEFAULT 1.0, rescale_intercept REAL DEFAULT 0.0,
--   pixel_spacing_json TEXT, sha256 TEXT, deid_json TEXT

CREATE TABLE IF NOT EXISTS study_annotations (
  id TEXT PRIMARY KEY,
  study_id TEXT NOT NULL,
  image_id TEXT NOT NULL,
  frame_index INTEGER NOT NULL DEFAULT 0,
  kind TEXT NOT NULL,              -- 'distance' | 'angle' | 'arrow' | 'roi'
  geometry_json TEXT NOT NULL,     -- puntos normalizados [0..1]
  measurement_value REAL,
  measurement_unit TEXT,           -- 'mm' | 'px' | 'deg'
  label TEXT,
  created_by TEXT NOT NULL,
  created_at TEXT NOT NULL,
  FOREIGN KEY (study_id) REFERENCES studies(id)
);

CREATE TABLE IF NOT EXISTS report_versions (
  id TEXT PRIMARY KEY,
  study_id TEXT NOT NULL,
  version_number INTEGER NOT NULL, -- 0 = ai_initial, 1..N = borrador/validado/enmienda
  parent_version_id TEXT,
  status TEXT NOT NULL,            -- 'ai_draft' | 'edited' | 'validated_by_physician' | 'exported' | 'amended_draft'
  source TEXT NOT NULL,            -- 'ai_initial' | 'physician_edit' | 'physician_amendment'
  report_json TEXT NOT NULL,
  amendment_reason TEXT,
  urgent_flags_acknowledged INTEGER NOT NULL DEFAULT 0,
  physician_name TEXT,
  physician_license TEXT,
  content_sha256 TEXT NOT NULL,
  created_at TEXT NOT NULL,
  validated_at TEXT,
  UNIQUE (study_id, version_number),
  FOREIGN KEY (study_id) REFERENCES studies(id)
);
```

---

## 9. Criterios de aceptación verificables y casos de prueba E2E

### 9.1 Criterios de aceptación del prototipo funcional
1. **Carga y calidad:** Al cargar un DICOM de RX tórax (`MONOCHROME1` o `MONOCHROME2`) y un JPG, el DICOM se desidentifica (22 etiquetas PHI), muestra sus metadatos técnicos y el JPG muestra advertencia explícita `NO DICOM (8 bits)`.
2. **Visor interactivo:** El usuario puede hacer zoom (50 %–400 %), pan, ajustar W/L con el ratón, cambiar entre los 4 presets de RX tórax, invertir (`I`), rotar (`R`), medir una distancia (`M`) y restablecer (`0`) en menos de 100 ms por interacción sin llamadas de red externas.
3. **Transparencia de IA:** Si el modelo ONNX no está instalado, la app muestra el aviso correspondiente, acepta observaciones del médico desde el visor, genera diferenciales, correlación con el motivo de estudio, banderas rojas deterministas y borrador estructurado sin fallar.
4. **Flujo de edición y firma inmutable:** El médico edita al menos dos secciones del borrador, guarda (`edited`), confirma lectura de *red flags* (si las hay) y firma (`validated_by_physician`, `v1`). Un intento posterior de sobrescribir `v1` devuelve `409`, mientras que `/amend` crea `v2` conservando `v0` (IA) y `v1` (firmada).
5. **Exportación y auditoría:** Exportar PDF/DOCX de `v1` incluye los 6 bloques estructurados, nombre del médico firmante y fecha local; exportar un borrador no firmado estampa la advertencia `BORRADOR NO VALIDADO`. `GET /api/v1/audit/export` conserva la cadena SHA-256 intacta.

### 9.2 Casos de prueba ficticios de extremo a extremo (E2E)
Los casos estructurados ejecutables residen en `modules/radiologia/eval/casos_prueba.jsonl` (8 casos en total, incluyendo los 6 originales + 2 nuevos casos de estación radiológica):
- **`RAD-E2E-07` (RX Tórax DICOM `MONOCHROME1` sin modelo ONNX + hallazgos marcados en visor):** Masculino 29 años con dolor pleurítico súbito y disnea; médico marca línea pleural visceral sin trama vascular periférica en hemitórax derecho usando preset Parénquima/Invertir → activa *red flag* de neumotórax, exige confirmación antes de firmar y genera informe estructurado con correlación clínica.
- **`RAD-E2E-08` (RX Ósea JPG 8 bits de muñeca con advertencia no-DICOM + edición y enmienda `v1 → v2`):** Femenina 71 años tras caída sobre mano extendida; advertencia automática de imagen no DICOM y ausencia de modelo de visión para RX ósea; médico marca angulación dorsal de radio distal, firma `v1` y luego abre enmienda `v2` agregando fractura asociada de estiloides cubital sin sobrescribir `v1`.

---

## 10. Seguridad, privacidad offline y cumplimiento

- **100 % Offline:** Cero llamadas de red hacia internet durante carga, visualización, inferencia ONNX/LLM, RAG, firma o exportación. El núcleo escucha únicamente en `127.0.0.1`.
- **Protección de datos del paciente:** Desidentificación DICOM activa por defecto al importar; almacenamiento local en carpeta de datos del usuario (con soporte previsto para SQLCipher); exportación anonimizada por defecto y aviso al médico para revisar posibles etiquetas quemadas en píxeles (*burned-in PHI*).
- **Responsabilidad clínica (*Human-in-the-Loop*):** Todo borrador lleva el rótulo inmutable `BORRADOR GENERADO POR IA — PENDIENTE DE REVISIÓN Y FIRMA MÉDICA`. MedLocal es una herramienta de apoyo a la decisión y documentación clínica; no es un dispositivo médico autónomo ni sustituye el criterio ni la firma del médico radiólogo o tratante.
