# Módulo: pediatria

Contenido clínico del módulo de Pediatría (versión 0.2.0, `review_status: borrador_pendiente_revision_medica`). Cada carpeta tiene un propósito:

- `prompts/`: instrucciones del sistema (`system.md`) y plantilla de consulta (`consulta.md`).
- `schemas/`: esquemas JSON 2020-12 de entrada y salida. La entrada añade `age_months`, `age_days`, `gestational_age_weeks`, `weight_kg`, `height_cm`, `vaccination_status`, `perinatal_history` y `vitals.capillary_refill_sec`.
- `rules/`: reglas deterministas de signos de alarma pediátricos y neonatales (`red_flags.yaml`) y guardas de datos faltantes.
- `scales/`: escalas pediátricas de suma (Westley, Wood-Downes-Ferrés, Clinical Dehydration Scale, Apgar, PRAM, Silverman-Andersen, FLACC, PAS, Kocher, Glasgow pediátrico, Phoenix y clasificación OMS de desnutrición aguda).
- `checklists/`: Triángulo de Evaluación Pediátrica y control de crecimiento, desarrollo y PAI.
- `templates/`: nota de consulta pediátrica y nota de urgencias pediátricas.
- `eval/`: casos de prueba ficticios con la respuesta esperada.

Las fuentes para el RAG van en `knowledge-base/sources/pediatria/`.
Ver [cómo contribuyen los bots](../../docs/colaboracion-bots.md).
