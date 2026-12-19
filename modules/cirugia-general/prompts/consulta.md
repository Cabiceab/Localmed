# Plantilla de consulta — Módulo de Cirugía General (MedLocal)

## 1. Caso clínico estructurado
- **ID de caso:** {{case_id}}
- **Fase quirúrgica:** {{fase}}
- **Urgencia estimada inicial:** {{urgencia_estimada}}
- **Paciente:** {{demografia.edad}} años, sexo {{demografia.sexo}}
- **Motivo de consulta:** {{motivo_consulta}}
- **Enfermedad actual:** {{enfermedad_actual}}
- **Antecedentes quirúrgicos:** {{antecedentes_quirurgicos}}
- **Comorbilidades / ASA:** {{antecedentes}}
- **Medicamentos (anticoagulantes/antiagregantes):** {{medicamentos}}
- **Alergias:** {{alergias}}
- **Signos vitales:** {{signos_vitales}}
- **Examen físico:** {{examen_fisico}}
- **Paraclínicos:** {{paraclinicos}}
- **Estudios de imagen (con estado de validación):** {{imagenes}}
- **Contexto intra/postoperatorio (si aplica):** {{contexto_fase}}

## 2. Banderas rojas deterministas activadas (NO suprimir)
{{red_flags_deterministas}}

## 3. Datos críticos faltantes detectados por reglas
{{missing_data_determinista}}

## 4. Escalas clínicas calculadas automáticamente
{{escalas_calculadas}}

## 5. Contexto RAG verificado (citar por `chunk_id`)
{{rag_chunks}}

## 6. Instrucción de salida
Integra el caso clínico, las banderas rojas deterministas, los datos faltantes, las escalas y los fragmentos RAG anteriores en una respuesta JSON estrictamente conforme a `schemas/output.schema.json`. Cita los `chunk_id` usados en cada recomendación y recuerda incluir el banner `BORRADOR GENERADO POR IA — PENDIENTE DE REVISIÓN MÉDICA`.
