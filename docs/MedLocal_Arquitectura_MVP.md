# MedLocal — Arquitectura técnica del MVP

**Versión:** 1.0 (propuesta para discusión)
**Fecha:** 19 de diciembre de 2026
**Base:** solicitud de arquitectura, landing del producto (`/workspace/landing-ia-medica`) y especificación del módulo de Radiología (`/workspace/radiologia-mvp/Modulo_Radiologia_MVP_features.md`).

---

## 0. Resumen de decisiones

| Tema | Decisión propuesta | Por qué |
| :--- | :--- | :--- |
| Interfaz de escritorio | **Tauri 2** (Rust + UI web en React + TypeScript) | Instalador y consumo de memoria mucho menores que Electron; permite gestionar procesos auxiliares (*sidecars*); usa el WebView del sistema. |
| Núcleo clínico | **Python 3.11 + FastAPI**, empaquetado como ejecutable con **PyInstaller** | Ecosistema médico/IA maduro (pydicom, ONNX Runtime, embeddings); se entrega como *sidecar* de Tauri, sin que el usuario instale Python. |
| Motor de LLM | **llama.cpp (`llama-server`)** empaquetado como *sidecar* | Binario único sin instalación aparte, cuantización GGUF, CPU + GPU (CUDA, Vulkan, Metal), salida JSON forzada con gramáticas/esquemas. Ollama queda como opción cómoda solo para desarrollo. |
| Modelo de texto | Un LLM instruct de **7–8B cuantizado Q4_K_M** con buen español (p. ej., familia Qwen) | Cabe en 16 GB de RAM junto al resto de la app. El modelo exacto se elige con pruebas en español médico durante la fase 1. |
| Modelo de visión (Radiología) | **Híbrido:** clasificador de RX en **ONNX Runtime** + LLM de texto para correlato e informe. VLM local como mejora opcional. | Más control y menor consumo en equipos sin GPU, como ya sugiere la especificación de Radiología. |
| Base vectorial | **SQLite + `sqlite-vec`** | Un solo archivo, embebido, sin servidor; misma base para casos, auditoría e índices. |
| Embeddings | Modelo multilingüe pequeño en ONNX (p. ej., `multilingual-e5-small` o `bge-m3`) | Funciona en CPU; buen rendimiento en español. |
| Almacenamiento | **SQLCipher** (SQLite cifrado) + archivos cifrados para imágenes | Cumple el requisito de cifrado en reposo de la especificación de Radiología. |
| Licencias | **Archivo de licencia firmado (Ed25519)**, verificado localmente | Activación 100 % offline, como promete la landing. |
| Plataformas MVP | **Windows 10/11 x64 primero**, macOS (Apple Silicon) después | Coincide con la landing (macOS "por confirmar"). Linux solo para desarrollo. |

---

## 1. Principios de diseño

1. **Offline real:** ningún componente abre conexiones salientes en uso clínico. Actualizaciones y descarga de modelos solo por acción explícita del usuario.
2. **El médico decide:** toda salida es un borrador marcado como IA; red flags y validación se apoyan en reglas deterministas además del LLM.
3. **Módulos enchufables:** cada especialidad es un paquete con manifiesto, prompts, esquemas, reglas y su propio índice RAG; el núcleo no conoce detalles clínicos de cada especialidad.
4. **Modelos intercambiables:** el acceso a LLM, VLM, clasificadores y embeddings pasa por adaptadores con una interfaz fija.
5. **Un solo instalador que el médico puede usar sin ayuda técnica.**

---

## 2. Vista general

```text
┌──────────────────────────── Equipo del médico (offline) ────────────────────────────┐
│                                                                                     │
│  ┌──────────────────────────┐   HTTP 127.0.0.1 + token   ┌────────────────────────┐ │
│  │  App Tauri 2 (Rust)      │ ─────────────────────────► │  Núcleo MedLocal       │ │
│  │  UI React + TypeScript   │ ◄───── SSE (streaming) ─── │  (FastAPI, Python)     │ │
│  │  - Selector de módulo    │                            │  - API local           │ │
│  │  - Formulario de caso    │   gestiona ciclo de vida   │  - Orquestador         │ │
│  │  - Resultado / editor    │ ─────────────────────────► │  - Registro de módulos │ │
│  │  - Visor DICOM           │                            │  - RAG                 │ │
│  │  - Licencia / ajustes    │                            │  - Reglas red flags    │ │
│  └──────────────────────────┘                            │  - Casos y auditoría   │ │
│                                                          │  - Licencias           │ │
│                                                          └───────┬───────┬────────┘ │
│                                                                  │       │          │
│                                              HTTP local          │       │ archivos │
│                                                                  ▼       ▼          │
│                                               ┌──────────────┐  ┌─────────────────┐ │
│                                               │ llama-server │  │ SQLite/SQLCipher│ │
│                                               │ (llama.cpp)  │  │ + sqlite-vec    │ │
│                                               │ LLM / VLM    │  │ casos, audit,   │ │
│                                               └──────────────┘  │ índices RAG     │ │
│                                               ┌──────────────┐  └─────────────────┘ │
│                                               │ ONNX Runtime │  ┌─────────────────┐ │
│                                               │ embeddings,  │  │ Modelos GGUF /  │ │
│                                               │ clasif. RX   │  │ ONNX en disco   │ │
│                                               └──────────────┘  └─────────────────┘ │
│                                                                                     │
│  Opcional (Radiología): Orthanc local / carpeta vigilada ──► ingesta de estudios     │
└─────────────────────────────────────────────────────────────────────────────────────┘
```

**Arranque:** Tauri inicia el núcleo Python en un puerto libre de `127.0.0.1` y le pasa un token aleatorio por variable de entorno. El núcleo detecta hardware (RAM, GPU), elige el perfil de modelo, lanza `llama-server` en otro puerto local y carga los módulos con licencia válida. La UI espera a `GET /api/v1/health` antes de mostrar la pantalla principal.

**Seguridad local:** la API solo escucha en `127.0.0.1`, exige el token de sesión en cada petición y rechaza orígenes distintos al WebView de la app.

---

## 3. Componentes

### 3.1 App de escritorio (Tauri 2 + React)
- Pantallas: activación de licencia, inicio con módulos disponibles, casos recientes, caso nuevo por especialidad, resultado con citas de fuentes, editor de borrador/informe, visor de imágenes para Radiología, ajustes (modelos, hardware, exportación, auditoría).
- Rust se limita a: ciclo de vida de sidecars, diálogos de archivos, rutas de datos del sistema, verificación de actualizaciones manual y cierre ordenado de procesos.
- Visor DICOM en el navegador con **Cornerstone.js**, o renderizado a PNG en el núcleo con ventana/nivel aplicado (más simple para el MVP).

### 3.2 Núcleo MedLocal (Python + FastAPI)
- API REST local versionada `/api/v1/...`.
- **Orquestador:** recibe el caso, aplica reglas, consulta RAG, construye el prompt del módulo, llama al LLM con salida estructurada y valida la respuesta contra el esquema JSON del módulo.
- **Registro de módulos:** descubre paquetes en la carpeta `modules/`, lee su manifiesto y los habilita según la licencia.
- **Motor RAG:** troceo, embeddings, búsqueda híbrida (vectorial + BM25 con SQLite FTS5), reordenamiento opcional y armado de citas.
- **Reglas clínicas deterministas:** listas de red flags por módulo (palabras clave, signos vitales fuera de umbral, combinaciones) que se evalúan sin LLM, para que una alerta crítica no dependa solo del modelo.
- **Persistencia y auditoría:** casos, borradores, versiones editadas, firmas y log solo-anexable con encadenamiento de hashes.
- **Exportación:** PDF, DOCX, TXT y JSON.
- **Licencias:** verificación de firma, módulos habilitados, vencimiento y número de equipos.

### 3.3 Runtime de modelos
- `llama-server` (llama.cpp) con API compatible con OpenAI en localhost. Un solo proceso para el LLM de texto; el VLM, si se usa, se carga bajo demanda y se descarga para liberar RAM.
- Adaptador `LLMProvider` con implementaciones `LlamaCppProvider` (producción) y `OllamaProvider` (desarrollo) y `MockProvider` (pruebas).
- ONNX Runtime para embeddings y para el clasificador de radiografías.
- Salidas estructuradas: se pasa el JSON Schema del módulo al servidor (`response_format` / gramática GBNF) y se reintenta una vez si la validación falla.

### 3.4 Perfiles de hardware (estimaciones a validar con mediciones)

| Perfil | Hardware | Modelos | Uso |
| :--- | :--- | :--- | :--- |
| Básico | 16 GB RAM, solo CPU | LLM 7–8B Q4_K_M, embeddings ONNX, clasificador RX ONNX | Consultorio; respuestas en decenas de segundos (por medir). |
| Recomendado | 32 GB RAM, SSD | Igual que básico, más contexto mayor; VLM pequeño opcional | Mejor velocidad y margen para Radiología. |
| GPU | GPU con 8 GB VRAM o más, o Apple Silicon | LLM 8–14B, VLM para radiografías | Urgencias / instituciones. |

El disco necesario depende del modelo elegido; con un LLM de 7–8B en Q4 y el clasificador, el orden de magnitud esperado es de varios GB, y más si se incluye un VLM. Se confirma al fijar los modelos.

---

## 4. Estructura del código

Monorepo:

```text
medlocal/
├── apps/
│   └── desktop/                  # Tauri 2
│       ├── src/                  # React + TypeScript
│       │   ├── features/         # cases, module-view, report-editor, dicom-viewer, license, settings
│       │   ├── components/
│       │   └── api/              # cliente tipado generado desde OpenAPI del núcleo
│       └── src-tauri/            # Rust: sidecars, rutas, ciclo de vida
│           ├── binaries/         # medlocal-core, llama-server por plataforma
│           └── tauri.conf.json
├── core/                         # Núcleo Python
│   ├── medlocal/
│   │   ├── api/                  # routers FastAPI: health, cases, modules, radiology, license, export, audit
│   │   ├── orchestrator/         # pipeline de caso: reglas → RAG → prompt → LLM → validación
│   │   ├── modules/              # registro, carga de manifiestos, contrato ModulePlugin
│   │   ├── rag/                  # ingesta, troceo, embeddings, búsqueda híbrida, citas
│   │   ├── llm/                  # adaptadores llama.cpp / Ollama / mock
│   │   ├── vision/               # preprocesamiento DICOM, anonimización, clasificador ONNX
│   │   ├── rules/                # motor de red flags determinista
│   │   ├── storage/              # SQLCipher, modelos de datos, migraciones
│   │   ├── audit/                # log solo-anexable con hash encadenado
│   │   ├── licensing/            # verificación Ed25519, huella de equipo, prueba
│   │   ├── export/               # PDF / DOCX / TXT / JSON
│   │   └── config.py
│   ├── tests/
│   └── pyproject.toml
├── modules/                      # Módulos por especialidad (contenido de los especialistas)
│   ├── medicina_interna/
│   ├── cirugia_general/
│   └── radiologia/
├── knowledge/                    # Fuentes y scripts para construir los índices RAG (fuera del runtime)
│   ├── sources/<modulo>/
│   └── build_index.py
├── packaging/
│   ├── pyinstaller/              # .spec del núcleo
│   ├── windows/                  # NSIS, firma de código
│   ├── macos/                    # DMG, firma y notarización
│   └── models/                   # manifiesto de modelos con SHA-256
├── tools/
│   └── license-issuer/           # firma licencias (clave privada nunca se distribuye)
├── eval/                         # casos de prueba por especialidad y scripts de evaluación
└── docs/
```

Contenido de un módulo:

```text
modules/medicina_interna/
├── manifest.json          # id, versión, nombre, licencia requerida, esquemas, plantillas, índice
├── schemas/
│   ├── input.schema.json
│   └── output.schema.json
├── prompts/
│   ├── system.md
│   └── consulta.md
├── rules/
│   └── red_flags.yaml     # reglas deterministas
├── templates/             # plantillas de nota / informe
├── index/                 # índice RAG preconstruido (sqlite-vec) + metadatos de fuentes
└── plugin.py              # opcional: lógica propia (p. ej., preprocesamiento de imágenes)
```

---

## 5. Integración de módulos por especialidad

### 5.1 Contrato común
Todo módulo implementa la misma interfaz, declarativa cuando basta:

```python
class ModulePlugin(Protocol):
    manifest: ModuleManifest
    def validate_input(self, payload: dict) -> CaseInput: ...
    def preprocess(self, case: CaseInput) -> PreparedCase: ...      # p. ej. leer DICOM
    def build_prompt(self, case: PreparedCase, context: list[Chunk]) -> Prompt: ...
    def postprocess(self, raw: dict, case: PreparedCase) -> ModuleResult: ...
    def export(self, result: ModuleResult, fmt: str) -> Path: ...
```

Medicina Interna y Cirugía General usan el plugin genérico de texto configurado por su manifiesto. Radiología aporta `plugin.py` para ingesta de imágenes y el clasificador.

### 5.2 Manifiesto (ejemplo)
```json
{
  "id": "medicina_interna",
  "name": "Medicina Interna",
  "version": "0.1.0",
  "license_feature": "module.medicina_interna",
  "input_schema": "schemas/input.schema.json",
  "output_schema": "schemas/output.schema.json",
  "modes": ["consulta", "diferenciales", "red_flags", "plan"],
  "rag_index": "index/mi.sqlite",
  "red_flag_rules": "rules/red_flags.yaml",
  "requires_images": false
}
```

### 5.3 Salida común de texto (Medicina Interna / Cirugía General)
Esquema propuesto, alineado con lo que muestra la landing:
```json
{
  "module": "medicina_interna",
  "status": "draft",
  "ai_draft_banner": "BORRADOR GENERADO POR IA — PENDIENTE DE REVISIÓN MÉDICA",
  "case_summary": "...",
  "differentials": [{"name": "...", "supports": ["..."], "against": ["..."]}],
  "red_flags": [{"label": "...", "source": "rule|model", "reason": "..."}],
  "suggested_workup": ["..."],
  "missing_information": ["..."],
  "citations": [{"source_id": "...", "title": "...", "section": "...", "chunk_id": "..."}],
  "model_metadata": {"model_id": "...", "module_version": "...", "processed_offline": true}
}
```

### 5.4 Radiología
Se implementa el contrato REST ya definido en la especificación del módulo: `GET /api/v1/radiology/health`, `POST /api/v1/radiology/analyze`, `POST /api/v1/radiology/report/draft`, `PUT /api/v1/radiology/report/{study_id}/validate`, `GET /api/v1/radiology/studies/{study_id}`, `POST /api/v1/radiology/export/{study_id}`.

Pipeline: ingesta (carga manual en MVP; carpeta vigilada y Orthanc después) → validación y calidad → ventana/nivel → anonimización de etiquetas DICOM → clasificador ONNX de hallazgos → reglas de banderas urgentes → LLM para correlato y borrador con plantilla → revisión, confirmación de alertas y firma.

### 5.5 Intercambio entre módulos
- Un caso puede vincular estudios de Radiología. Medicina Interna y Cirugía General leen el JSON estructurado del estudio con su estado (`draft` o `validated_by_physician`) y muestran claramente cuando el hallazgo aún es borrador.
- Todo ocurre dentro del mismo núcleo, por llamadas internas; no hace falta un bus de red en el MVP.

### 5.6 Trabajo con los bots especialistas
Cada especialista entrega contenido en el formato del módulo: prompts, esquemas de salida, reglas de red flags, plantillas, lista de fuentes permitidas para el RAG y casos de prueba con la respuesta esperada. El equipo de desarrollo integra y evalúa; los cambios clínicos se versionan por módulo.

---

## 6. RAG local

1. **Construcción (fuera del equipo del médico):** las fuentes aprobadas (guías, protocolos, documentos de los especialistas) se convierten a texto, se trocean por secciones (aprox. 300–600 tokens con solapamiento) conservando título, sección y versión, se calculan embeddings y se guardan en un SQLite con `sqlite-vec` y FTS5 por módulo.
2. **Consulta:** el caso se resume en una consulta de búsqueda; se recuperan candidatos por similitud vectorial y por BM25, se combinan y se toman los mejores fragmentos.
3. **Generación:** los fragmentos van en el prompt con identificadores; la respuesta debe citarlos. Si no hay fragmentos relevantes, la respuesta lo indica en vez de inventar fuentes.
4. **Actualización:** un índice nuevo se distribuye como actualización del módulo, con versión registrada en auditoría.

Pendiente con los especialistas: qué fuentes se pueden redistribuir legalmente dentro del software (derechos de autor de guías).

---

## 7. Datos, privacidad y auditoría

- Base `medlocal.db` cifrada con SQLCipher; clave derivada de la credencial del usuario o protegida por el almacén de credenciales del sistema.
- Imágenes y exportaciones en una carpeta de datos cifrada.
- Tablas principales: `users`, `cases`, `case_inputs`, `ai_outputs`, `edits`, `reports`, `studies`, `study_images`, `audit_log`, `licenses`, `modules_installed`.
- `audit_log` solo-anexable; cada fila guarda el hash de la anterior para detectar alteraciones. Registra usuario, fecha, módulo y versión de modelo, hash de entradas, alertas y su confirmación, y diferencias entre borrador y versión final.
- Identificadores pseudonimizados en logs; utilidad de anonimización DICOM antes de la inferencia.
- Usuarios locales con contraseña y roles (médico, administrador) en el MVP.

---

## 8. Licencias offline

- Al comprar, se emite un archivo `medlocal.lic` firmado con Ed25519 que contiene: id de licencia, plan, módulos habilitados, número de equipos, tipo (suscripción, perpetua, prueba) y fechas.
- **Activación offline:** la app muestra un código de solicitud con la huella del equipo; el usuario lo envía o lo ingresa en un portal desde otro dispositivo con internet y recibe el archivo de licencia ya vinculado a ese equipo. Alternativa más simple para el MVP: licencia sin vínculo al equipo, con el número de activaciones controlado al emitirla.
- Verificación solo con la clave pública embebida en la app.
- Versión de prueba: licencia de prueba firmada incluida o emitida igual, con duración y límites por definir.
- Límite conocido: una licencia offline no puede revocarse ni contar equipos en tiempo real; para el MVP es aceptable y se mitiga con vinculación al equipo.

---

## 9. Empaquetado e instalación

### 9.1 Construcción
1. Núcleo Python → ejecutable con **PyInstaller** (modo carpeta, arranque más rápido que un solo archivo).
2. `llama-server` → binarios oficiales o compilados por plataforma y variante (CPU, CUDA, Vulkan, Metal).
3. Tauri empaqueta la UI y declara los ejecutables anteriores como *sidecars*.
4. Modelos y módulos → carpeta de recursos con manifiesto y SHA-256.
5. Firma de código: certificado de firma para Windows (evita alertas de SmartScreen) y Developer ID + notarización para macOS.

### 9.2 Variantes de distribución

| Variante | Contenido | Tamaño | Uso |
| :--- | :--- | :--- | :--- |
| Instalador completo offline | App + sidecars + modelos + módulos | Varios GB | USB, sedes rurales, instituciones sin internet. |
| Instalador ligero + paquete de modelos | App pequeña; modelos descargados una vez o copiados desde USB, verificados con SHA-256 | Instalador pequeño + paquete de modelos | Descarga web tras la compra. |
| Instalador institucional | Completo, instalación silenciosa (`/S` en NSIS) | Varios GB | Despliegue interno en clínicas e IPS. |

Windows: instalador **NSIS** generado por Tauri (MSI con WiX si una institución lo requiere). macOS: **DMG**.

### 9.3 Actualizaciones
Manuales y con consentimiento: el usuario descarga un nuevo instalador o paquete de módulo/modelo y lo aplica. Cada actualización queda en auditoría. Sin actualizaciones automáticas en segundo plano.

---

## 10. API local principal (núcleo)

| Método y ruta | Propósito |
| :--- | :--- |
| `GET /api/v1/health` | Estado del núcleo, modelos cargados, hardware detectado. |
| `GET /api/v1/modules` | Módulos instalados y habilitados por licencia. |
| `POST /api/v1/cases` | Crea un caso. |
| `POST /api/v1/cases/{id}/analyze` | Ejecuta el módulo; respuesta en streaming (SSE) y resultado estructurado final. |
| `GET /api/v1/cases/{id}` | Caso, salidas, ediciones y estado. |
| `PUT /api/v1/cases/{id}/validate` | Guarda la versión revisada y registra la validación. |
| `POST /api/v1/cases/{id}/export` | Exporta a PDF, DOCX, TXT o JSON. |
| `/api/v1/radiology/...` | Contrato de Radiología descrito en 5.4. |
| `POST /api/v1/license/activate` | Carga y verifica el archivo de licencia. |
| `GET /api/v1/audit/export` | Exporta el log de auditoría para soporte o revisión. |

---

## 11. Plan de desarrollo por fases

Estimación para un desarrollador a tiempo completo con apoyo de los especialistas para contenido clínico; se ajusta según equipo y disponibilidad de fuentes.

| Fase | Duración estimada | Entregable | Criterio de salida |
| :--- | :--- | :--- | :--- |
| **0. Base técnica** | 1–2 semanas | Monorepo, Tauri + núcleo FastAPI como sidecar, `llama-server` empaquetado, SQLite, `health`, CI que genera instalador Windows. | La app abre en Windows sin Python instalado, responde a un prompt local y cierra todos los procesos al salir. |
| **1. Primer módulo de texto** | 2–3 semanas | Medicina Interna de punta a punta: formulario, reglas de red flags, RAG con fuentes de prueba, salida JSON con citas, guardado de casos, exportación. Comparación de 2–3 modelos en español médico. | Casos de prueba de Medicina Interna producen salida estructurada válida con citas; modelo elegido y requisitos de hardware medidos. |
| **2. Módulos y contrato común** | 2 semanas | Carga por manifiestos, Cirugía General como segundo módulo solo con contenido, licencias que habilitan módulos, intercambio básico entre módulos. | Agregar un módulo nuevo no requiere cambiar el núcleo; licencia por especialidad y suite funcionan. |
| **3. Radiología** | 3–4 semanas | Ingesta DICOM/PNG/JPG, calidad, anonimización, clasificador ONNX, correlato, borrador con plantilla, alertas con confirmación, firma, endpoints del contrato. | Los tres casos de ejemplo de la especificación recorren el flujo completo hasta informe firmado y exportado. |
| **4. Seguridad, licencias y producto** | 2 semanas | SQLCipher, auditoría encadenada, usuarios, activación offline, versión de prueba, instaladores completo y ligero, firma de código. | Instalación limpia en un equipo Windows sin internet; verificación de cero tráfico saliente. |
| **5. Piloto** | 2–3 semanas | Evaluación con casos de los especialistas, ajustes de prompts y reglas, instalador para piloto. | Métricas del piloto definidas en las especificaciones medidas y documentadas. |

Total aproximado: **12–16 semanas** hasta un MVP listo para piloto.

### Primeros pasos concretos (semana 1)
1. Crear el monorepo con la estructura de la sección 4.
2. Prototipo Tauri que lanza un núcleo FastAPI empaquetado y muestra `health`.
3. Integrar `llama-server` como sidecar y probar un LLM 7–8B en CPU.
4. Definir con los especialistas los esquemas JSON de entrada y salida de Medicina Interna y Cirugía General, y la lista de fuentes para el RAG.

---

## 12. Riesgos y decisiones pendientes

| Riesgo / pendiente | Impacto | Propuesta |
| :--- | :--- | :--- |
| Velocidad en CPU con 16 GB | Experiencia lenta | Medir en fase 1; respuestas en streaming; modelos más pequeños si hace falta. |
| Fiabilidad de modelos de visión generales en RX | Hallazgos erróneos | Clasificador específico + reglas; siempre borrador; piloto antes de uso amplio. |
| Licencias de modelos y de fuentes clínicas | No poder redistribuir | Revisar licencia de cada modelo y fuente antes de incluirlos. |
| Firma de código Windows y Apple Developer | Alertas al instalar, retrasos | Tramitar certificados durante las fases 1–2. |
| PyInstaller y antivirus | Falsos positivos | Firma de código; probar en Windows limpio con antivirus activo. |
| Regulación como software de dispositivo médico | Requisitos adicionales | Mantener el alcance de apoyo con revisión médica; revisión legal/regulatoria aparte. |
| macOS en el MVP | Alcance | Windows primero; macOS Apple Silicon después de la fase 4. |

Decisiones que necesito del usuario: si Windows como única plataforma inicial es aceptable, y si hay preferencia por Ollama frente a llama.cpp empaquetado.
