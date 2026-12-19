# Base de conocimiento clínico — Módulo de Medicina Interna (MedLocal)

> **Aviso importante:** Todo el contenido de esta carpeta es un **borrador clínico de apoyo a la decisión** pendiente de revisión y validación médica formal (`estado: borrador_pendiente_revision_medica`). No constituye prescripción autónoma ni reemplaza el juicio clínico presencial.

## 1. Alcance y cobertura clínica

Base de conocimiento RAG 100 % offline para el módulo `medicina-interna` de **MedLocal** (repositorio destino: `Cabiceab/Localmed`), redactada en español para el contexto clínico de adultos en Colombia y Latinoamérica.

- **Medicina Interna general (8 documentos):** flujo de consulta estructurado, alteración del estado de conciencia, dolor abdominal médico, lesión renal aguda y trastornos hidroelectrolíticos (K+/Na+), crisis hiperglucémicas (CAD/EHH), hemorragia digestiva alta/baja, anemia e ictericia, y trombosis venosa profunda.
- **Cardiología (4 documentos):** dolor torácico y SCA, insuficiencia cardíaca aguda/crónica y edema, síncope y palpitaciones/FA, y crisis hipertensiva.
- **Neumología (6 documentos):** disnea aguda/crónica, neumonía adquirida en la comunidad (ATS/IDSA + ACIN Colombia 2026), exacerbación y manejo de EPOC (GOLD 2026), exacerbación y manejo de asma (GINA 2026), tromboembolismo pulmonar y hemoptisis, y derrame pleural e insuficiencia respiratoria.
- **Infectología (6 documentos):** síndrome febril agudo/prolongado, sepsis y choque séptico (Sepsis-3 / SSC 2021), ITU y pielonefritis (IDSA 2025), infecciones de piel y tejidos blandos (IDSA 2014), emergencias infectológicas (meningitis, encefalitis, endocarditis ESC 2023 y neutropenia febril), e infecciones tropicales prioritarias en Colombia (dengue OPS 2022, malaria, tuberculosis y leptospirosis).
- **Transversal (3 documentos):** compendio de banderas rojas, referencia rápida de escalas y criterios diagnósticos, y catálogo de fuentes y licencias.
- **Reglas deterministas y evaluación:** `modules/medicina-interna/rules/red_flags.yaml` (23 reglas deterministas + 4 guardrails de datos críticos faltantes) y `modules/medicina-interna/eval/casos-prueba-mvp.yaml` (20 casos ficticios de evaluación).

## 2. Esquema de metadatos (YAML front matter)

Todos los documentos Markdown clínicos inician con YAML front matter válido:
`id`, `modulo`, `especialidad`, `sindrome`, `tipo`, `poblacion`, `fuentes` (lista con `nombre`, `organizacion`, `anio`, `url`, `licencia`), `version`, `fecha_revision`, `estado`, `idioma`.

## 3. Notas de integración para Software Engineer (`Cabiceab/Localmed`)

- **Rutas exactas (espejo del repo):**
  - Fuentes RAG: `knowledge-base/sources/medicina-interna/`
  - Reglas deterministas: `modules/medicina-interna/rules/red_flags.yaml`
  - Casos de evaluación sintéticos: `modules/medicina-interna/eval/casos-prueba-mvp.yaml`
  - Índices/chunks futuros (cuando se construyan): `knowledge-base/indexes/medicina-interna/`
- **Troceo recomendado:** dividir por encabezados `##` / `###` en fragmentos de ~300–600 tokens conservando el título (`#`), encabezado de sección y metadatos del front matter (`id`, `especialidad`, `sindrome`, `tipo`, `version`). Mantener tablas de escalas completas sin partir filas.
- **Ejecución de reglas:** evaluar `missing_data_guards` y `rules` de `red_flags.yaml` **antes** de la generación del LLM.
- **Propiedad intelectual:** síntesis originales redactadas en español sin copia literal de guías con copyright; ver [catalogo-fuentes-y-licencias.md](./catalogo-fuentes-y-licencias.md).
