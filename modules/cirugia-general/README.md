# Módulo: cirugia-general (MedLocal)

**Versión:** 0.2.0-prototipo

Módulo de apoyo a la decisión clínica **100 % offline** para **Cirugía General del adulto**, enfocado en **abdomen agudo**, **complicaciones postoperatorias** y el flujo completo por fases (**preoperatoria**, **intraoperatoria** y **postoperatoria**).

## Arquitectura del módulo (3 capas)
1. **Capa determinista (`rules/red_flags.yaml`)**: evalúa umbrales clínicos y signos de alarma compartidos con Medicina Interna y específicos de Cirugía General, (18 reglas de banderas rojas y 7 reglas de datos faltantes), además de reglas de **datos críticos faltantes** (si falta un dato clave para descartar una bandera roja, el sistema no tranquiliza e indica qué falta) y calculadoras de escalas validadas (Alvarado, AIR, gravedad TG18 de colangitis, ASA).
2. **Capa RAG (`knowledge-base/sources/cirugia-general/`)**: 101 fragmentos estructurados en español derivados exclusivamente de **26 fuentes abiertas con licencia CC BY 4.0 verificada** en PubMed Central (WSES, GAIS, ERAS, ADQI/POQI, SBACV y revisiones clínicas abiertas).
3. **Capa de generación (`prompts/` + `schemas/` + `templates/`)**: ensambla el prompt de consulta con las alertas deterministas y los fragmentos citados para el LLM local (`llama.cpp`) o genera un borrador estructurado determinista + RAG cuando se ejecuta el prototipo sin modelo cargado.

## Estructura de archivos
```text
modules/cirugia-general/
├── manifest.json                         # Metadatos del módulo para el registro de MedLocal
├── README.md                             # Esta guía
├── REVISION_CLINICA.md                   # Puntos para revisión médica, brechas y conflictos
├── prompts/
│   ├── system.md                         # Prompt del sistema con reglas de seguridad y citas
│   └── consulta.md                       # Plantilla de consulta (caso + reglas + RAG)
├── schemas/
│   ├── input.schema.json                 # Esquema de entrada del caso quirúrgico
│   └── output.schema.json                # Esquema de salida estructurada con banner IA
├── rules/
│   └── red_flags.yaml                    # Reglas deterministas de banderas rojas y datos faltantes
├── templates/
│   └── nota_valoracion_quirurgica.md     # Plantilla exportable de nota de valoración
├── prototype/
│   ├── build_index.py                    # Construye índice SQLite + FTS5/BM25 desde chunks.jsonl
│   ├── run_consultation.py               # Evalúa reglas, recupera chunks y genera borrador JSON/MD
│   ├── run_eval.py                       # Ejecuta el prototipo sobre todos los casos semilla
│   └── README.md                         # Comandos exactos de ejecución
└── eval/
    ├── casos_semilla.jsonl               # 18 casos ficticios etiquetados (pre/intra/post; 4 intraoperatorios)
    └── salidas/                          # Resultados JSON y Markdown del prototipo por caso
```

## Cómo debe ingerir el núcleo los fragmentos (`chunks.jsonl`)
- Archivo fuente: `knowledge-base/sources/cirugia-general/chunks.jsonl` (UTF-8, un objeto JSON por línea).
- Campos obligatorios por fragmento: `chunk_id`, `source_id`, `especialidad`, `sindrome`, `fase`, `procedimiento`, `urgencia`, `tipo_contenido`, `poblacion`, `fuente`, `anio`, `seccion`, `pagina`, `vigencia`, `license`, `url`, `escalas_criterios`, `text`.
- Estrategia de recuperación recomendada: filtrar primero por `especialidad` y `fase` (y `sindrome` cuando se infiere con alta confianza), y combinar búsqueda léxica (FTS5/BM25) con búsqueda vectorial (`sqlite-vec` + embeddings locales en producción), recuperando entre **4 y 8 fragmentos** por consulta.
- Verificación de licencias: solo se ingieren fragmentos cuyo `source_id` figura en `knowledge-base/sources/cirugia-general/sources.json` con `redistributable: true` y licencia verificada `CC BY 4.0`.

## Cambios de la versión 0.2.0-prototipo
- Filtrado de diferenciales, estudios sugeridos, texto citado y reglas por sexo y edad (contenido ginecológico solo para sexo F en edad fértil).
- Recuperación con mapa explícito de síndromes relacionados y temas perioperatorios generales permitidos por fase/caso; sin relleno con fragmentos no relacionados.
- Síndrome no clasificado: sindrome_no_clasificado con conducta requiere_valoracion_medica, sin diferenciales de otro síndrome.
- Nuevo campo de salida conducta_detalle (motivo de la conducta), visible junto a "Conducta sugerida" en la nota. Nuevos valores de conducta: drenaje_biliar_urgente (colangitis) y requiere_valoracion_medica.
- Si se activa RF_CG_ECTOPIC_PREGNANCY, "Embarazo ectópico roto" aparece primero en los diferenciales.
- Evaluación con comprobaciones de compatibilidad por sexo y de pertinencia de citas.
- sources.md incluye la sección de atribución CC BY 4.0.
