# MedLocal — Base de Conocimiento RAG y Módulo de Radiología

**Versión:** 1.0.0  
**Fecha:** 2026-12-19  
**Idioma:** Español (Colombia)  
**Estado de revisión clínica:** `pendiente_revision_radiologo`  
**Repositorio oficial de destino:** `https://github.com/Cabiceab/Localmed` (rama `main`)

> **Aviso clínico y regulatorio:** Todo el contenido de este paquete está diseñado exclusivamente como herramienta de **apoyo a la interpretación preliminar, correlación clínica y redacción de borradores de informes** bajo supervisión médica (*Human-in-the-Loop*). **No constituye un dispositivo médico diagnóstico autónomo.** Todos los documentos, reglas de banderas rojas y plantillas requieren **revisión y aprobación formal por un médico radiólogo** antes de su uso clínico.

---

## 1. Estructura del paquete y mapeo al repositorio

La estructura está alineada directamente con las convenciones del repositorio oficial `Cabiceab/Localmed`:

```text
medlocal-radiologia-kb/
├── README.md
├── knowledge-base/
│   ├── sources/
│   │   └── radiologia/
│   │       ├── 01_rx_torax_lectura_sistematica_y_calidad.md      # MVP (P1)
│   │       ├── 02_rx_torax_patrones_parenquima_pleura_mediastino.md # MVP (P1)
│   │       ├── 03_rx_torax_dispositivos_y_patologias_frecuentes.md  # MVP (P1)
│   │       ├── 04_rx_abdomen_simple_obstruccion_ileo_neumoperitoneo.md # MVP (P2)
│   │       ├── 05_rx_abdomen_simple_calcificaciones_cuerpos_extranos_otros.md # MVP (P2)
│   │       ├── 06_rx_osea_fracturas_luxaciones_pediatria_columna.md # MVP (P3)
│   │       ├── 07_tc_craneo_urgencias_hemorragia_acv_trauma.md   # Post-MVP (Fase 3)
│   │       ├── 08_tc_torax_tep_nodulo_pulmonar_patrones.md       # Post-MVP (Fase 3)
│   │       ├── 09_tc_abdomen_pelvis_abdomen_agudo_y_angiotc.md   # Post-MVP (Fase 3)
│   │       ├── 10_correlato_clinico_diferenciales_y_banderas_rojas.md # MVP transversal
│   │       ├── 11_informes_radiologicos_estructurados_y_comunicacion.md # MVP transversal
│   │       ├── sources_catalog.json / .csv / .md                 # 32 fuentes verificadas con licencias
│   │       ├── rag_schema.md                                     # Esquema de chunks, citas, retrieval y licencias
│   │       └── tools/
│   │           ├── chunk_sources.py                              # Trocea Markdown -> JSONL
│   │           └── build_index.py                                # Construye SQLite FTS5 + evaluación
│   └── indexes/
│       └── radiologia/
│           ├── radiologia_chunks.jsonl                           # 51 fragmentos estructurados
│           ├── radiologia_rag.sqlite                             # Índice SQLite FTS5 (BM25)
│           └── eval/
│               └── retrieval_test.md                             # Pruebas de 10 consultas en español
└── modules/
    └── radiologia/
        ├── manifest.json                                         # Manifiesto del módulo
        ├── prompts/system.md                                     # Prompt de sistema (citas, incertidumbre, banner IA)
        ├── schemas/input.schema.json                             # Esquema JSON de entrada (alineado al MVP)
        ├── schemas/output.schema.json                            # Esquema JSON de salida (alineado al MVP)
        ├── rules/red_flags.yaml                                  # 14 reglas deterministas de hallazgos críticos
        ├── templates/                                            # 6 plantillas de informe (RX y TC)
        └── eval/casos_prueba.jsonl                               # 6 casos de prueba ficticios (etiquetados fictional: true)
```

### Mapeo con `MedLocal_Arquitectura_MVP.md`
- `knowledge/sources/radiologia/` (propuesta inicial) → **`knowledge-base/sources/radiologia/`** (repo oficial).
- `modules/radiologia/index/` (propuesta inicial) → **`knowledge-base/indexes/radiologia/`** (repo oficial; referenciado desde `modules/radiologia/manifest.json`).
- La especificación funcional del MVP ya reside en el repositorio (`docs/modulo-radiologia-mvp.md`), por lo que no se duplica aquí.

---

## 2. Regeneración offline del índice RAG

Los scripts usan únicamente la biblioteca estándar de Python 3 (sin dependencias externas) y rutas relativas:

```bash
# 1. Regenerar corpus troceado (JSONL) desde los documentos Markdown
python3 knowledge-base/sources/radiologia/tools/chunk_sources.py

# 2. Reconstruir índice SQLite FTS5 (BM25) y ejecutar suite de evaluación (10 consultas)
python3 knowledge-base/sources/radiologia/tools/build_index.py
```

Para habilitar **búsqueda híbrida vectorial (`sqlite-vec` + modelo ONNX `multilingual-e5-small` o `bge-m3`)** durante el empaquetado de producción, consultar `knowledge-base/sources/radiologia/rag_schema.md` (sección 4.2) y el parámetro `--with-embeddings` de `build_index.py`.

---

## 3. Política de licencias y redistribución en software comercial

Se verificaron **32 fuentes** en `knowledge-base/sources/radiologia/sources_catalog.json`:
- **`permitido_con_atribucion` (2 fuentes):** ESR *Insights into Imaging* (2011 y actualización 2023 bajo CC BY 4.0).
- **`por_revisar` (3 fuentes):** Libros Open Access IDKD / Springer Open en NCBI Bookshelf (2020, 2025) y GPC de Neumonía/Bronquiolitis del Ministerio de Salud de Colombia (2021).
- **`solo_referencia` (27 fuentes):** StatPearls/NCBI Bookshelf (CC BY-NC-ND 4.0 — prohíbe redistribución comercial y obras derivadas del texto), Fleischner Society/RSNA (2017, 2024), ACR (2025), BTS (2023), RSNA RadReport y Radiopaedia (CC BY-NC-SA 3.0).

**Regla aplicada:** Ningún documento `.md` empaquetado contiene texto copiado ni tablas literales de fuentes `solo_referencia` o `por_revisar`. Todos los documentos de la base de conocimiento son **síntesis clínicas originales en español** redactadas para MedLocal, citando las fuentes originales únicamente para trazabilidad bibliográfica y verificación por el radiólogo revisor.
