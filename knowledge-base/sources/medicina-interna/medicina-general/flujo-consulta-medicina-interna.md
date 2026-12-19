---
id: mi-general-flujo-consulta
modulo: medicina_interna
especialidad: medicina_general
sindrome: flujo_consulta_general
tipo: algoritmo
poblacion: adulto
fuentes:
  - nombre: "Especificación MVP MedLocal — Módulo de Medicina Interna"
    organizacion: "MedLocal"
    anio: 2026
    url: "interno"
    licencia: "Contenido original del proyecto"
  - nombre: "The Third International Consensus Definitions for Sepsis and Septic Shock (Sepsis-3)"
    organizacion: "JAMA / Sepsis-3 Task Force"
    anio: 2016
    url: "https://pmc.ncbi.nlm.nih.gov/articles/PMC4968574/"
    licencia: "Referencia bibliográfica (síntesis original)"
version: "0.1"
fecha_revision: "2026-12-19"
estado: borrador_pendiente_revision_medica
idioma: es
---

# Flujo de consulta clínica en Medicina Interna (Adultos)

> **Borrador de apoyo a la decisión clínica — pendiente de revisión médica.** Toda recomendación generada por el sistema es un borrador informativo que debe ser validado por el médico tratante. No emite prescripciones autónomas.

## 1. Objetivo del flujo de consulta

Estandarizar la evaluación del paciente adulto en urgencias, hospitalización o consulta externa mediante una secuencia reproducible que prioriza la detección temprana de amenazas vitales (banderas rojas), evita sesgos de cierre prematuro y documenta la trazabilidad clínica.

## 2. Secuencia estructurada en 8 pasos

### Paso 1. Captura clínica inicial
Recopilar datos mínimos indispensables: edad, sexo, motivo de consulta, enfermedad actual (inicio, duración, evolución, factores agravantes/atenuantes), antecedentes personales y patológicos, medicamentos habituales, alergias, signos vitales completos (PA, FC, FR, SpO2, temperatura, estado de conciencia/Glasgow) y paraclínicos disponibles.

### Paso 2. Verificación de datos críticos faltantes
Antes de emitir diferenciales o tranquilizar al clínico, identificar vacíos críticos según el motivo de consulta:
- **Dolor torácico:** exigir ECG de 12 derivaciones y signos vitales completos.
- **Disnea:** exigir SpO2, frecuencia respiratoria y signos de esfuerzo respiratorio.
- **Fiebre o sospecha de infección:** exigir PA, FC, FR, temperatura, estado mental y antecedentes de inmunosupresión o quimioterapia reciente.
- **Alteración del estado de conciencia:** exigir glucometría capilar inmediata, SpO2, PA, temperatura y escala de coma de Glasgow.

Si falta un dato crítico para descartar una emergencia, el sistema debe declararlo explícitamente (por ejemplo: *"Sin ECG de 12 derivaciones no se puede descartar síndrome coronario agudo"*).

### Paso 3. Tamizaje determinista de banderas rojas (ABCDE)
Evaluar de forma prioritaria las reglas deterministas (`red_flags.yaml`):
- **A (Vía aérea):** obstrucción, estridor, incapacidad para proteger la vía aérea.
- **B (Respiración):** SpO2 < 90 %, FR > 30 rpm, uso de músculos accesorios, cianosis.
- **C (Circulación):** PAS < 90 mmHg o PAM < 65 mmHg, signos de hipoperfusión (llenado capilar lento, piel fría/moteada, oliguria, lactato elevado), arritmia con inestabilidad, sangrado activo.
- **D (Déficit neurológico):** Glasgow < 13 o caída ≥ 2 puntos, focalización aguda, convulsión activa, hipoglucemia grave (< 54 mg/dL o < 70 mg/dL con síntomas).
- **E (Exposición y contexto crítico):** fiebre con petequias/rigidez de nuca, fiebre en paciente neutropénico, dolor torácico desgarrante con asimetría de pulsos.

### Paso 4. Clasificación en síndrome clínico principal
Agrupar los hallazgos en uno o más síndromes rectores (dolor torácico, disnea aguda, síndrome febril, síncope/palpitaciones, edema/insuficiencia cardíaca, alteración del estado de conciencia, dolor abdominal médico) para orientar la recuperación RAG.

### Paso 5. Generación de diagnósticos diferenciales priorizados
Presentar entre 3 y 6 diferenciales ordenados combinando **gravedad ("no dejar pasar")** y **probabilidad clínica**. Para cada diferencial indicar:
1. Hallazgos del caso que lo apoyan.
2. Hallazgos en contra o ausentes.
3. Prueba diagnóstica clave para confirmarlo o descartarlo.

### Paso 6. Plan diagnóstico y terapéutico sugerido (apoyo a la decisión)
Proponer:
- Estudios iniciales priorizados (paraclínicos básicos, estudios dirigidos por síndrome).
- Medidas generales de estabilización y monitorización.
- Criterios de hospitalización, unidad de cuidado intensivo (UCI) o interconsulta con subespecialidad (Cardiología, Neumología, Infectología, Cirugía General, Neurología).

### Paso 7. Trazabilidad y límites del conocimiento
Cada recomendación clínica debe vincularse al fragmento de guía o protocolo recuperado. Si el caso corresponde a población fuera del alcance del MVP (pediatría, embarazo, trauma mayor) o no hay soporte en la base local, indicarlo de forma transparente.

### Paso 8. Nota resumen exportable
Generar un borrador estructurado (motivo, alertas activadas, síndrome, diferenciales, plan sugerido y datos pendientes) claramente rotulado como *borrador de apoyo clínico asistido por IA*.
