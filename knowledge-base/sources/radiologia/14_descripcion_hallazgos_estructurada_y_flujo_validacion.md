---
doc_id: "rad-descripcion-validacion-14"
title: "Descripción estructurada de hallazgos, edición y flujo de validación médica"
modality: "GENERAL"
body_region: "general"
clinical_phase: "mvp"
topics:
  - "descripción de hallazgos"
  - "informe estructurado"
  - "edición y corrección médica"
  - "validación y firma"
  - "versionado y enmiendas"
  - "human in the loop"
source_ids:
  - "SRC-RSNA-RADREPORT"
  - "SRC-ESR-SR-2023"
  - "SRC-ACR-COMM-2025"
version: "1.0.0"
last_reviewed: "2026-12-19"
review_status: "pendiente_revision_radiologo"
---

# Descripción estructurada de hallazgos, edición y flujo de validación médica

> **Nota de alcance:** Guía operativa original para la redacción de hallazgos, edición de borradores generados por IA y validación médica en MedLocal. Requiere revisión por médico radiólogo antes de uso asistencial.

## 1. Cómo describir un hallazgo observado en el visor para generar un informe útil

Cuando el médico describe hallazgos en el visor (con o sin apoyo de un clasificador ONNX), una redacción precisa permite que el borrador estructurado y los diagnósticos diferenciales sean clínicamente accionables:

1. **Localización anatómica precisa:** lado (derecho, izquierdo, bilateral), lóbulo o zona (apical, medio, basal, perihiliar, retrocardíaco) o hueso/segmento (epífisis, metáfisis, diáfisis, intraarticular).
2. **Morfología y densidad:** opacidad alveolar/consolidación, patrón intersticial reticular o nodular, hipertransparencia periférica sin trama vascular, nivel hidroaéreo, solución de continuidad cortical, calcificación o cuerpo extraño radiopaco.
3. **Extensión y tamaño:** aproximación cualitativa (pequeño, moderado, masivo) o medición en milímetros (solo en DICOM calibrado con `PixelSpacing`).
4. **Efecto secundario o de masa:** desplazamiento traqueal o mediastinal, pérdida de volumen/tracción cisural, borramiento de contornos (signo de la silueta), dilatación proximal de asas o desplazamiento/angulación del fragmento óseo distal.
5. **Negativos pertinentes:** consignar explícitamente la ausencia de hallazgos críticos relacionados con el motivo de estudio (p. ej., *"sin neumotórax ni derrame pleural"*, *"sin aire libre subdiafragmático evidente"*).

## 2. Reglas de redacción para cada sección editable del informe

- **Indicación clínica:** breve, clínica y pseudonimizada (edad, sexo, síntoma principal y sospecha diagnóstica).
- **Técnica:** modalidad, proyecciones evaluadas, posición del paciente, calidad diagnóstica y limitaciones explícitas (p. ej., proyección AP portátil, baja inspiración o imagen no DICOM de 8 bits).
- **Comparación:** fecha del estudio previo revisado o declaración explícita de ausencia de previos.
- **Hallazgos:** lenguaje descriptivo y objetivo organizado por compartimentos anatómicos; evitar mezclar conclusiones diagnósticas no probadas dentro de la descripción física.
- **Impresión diagnóstica:** lista numerada y jerárquica; el hallazgo urgente o crítico siempre va en el punto 1, seguido de la respuesta directa al motivo de consulta y diagnósticos diferenciales razonados cuando el hallazgo es inespecífico.
- **Recomendaciones:** sugerencias concretas y proporcionadas (correlación clínica, control evolutivo, proyección complementaria o estudio de mayor complejidad como TC/ecografía), evitando recomendaciones defensivas innecesarias.

## 3. Flujo Human-in-the-Loop: edición, validación, enmiendas y auditoría

- **Estado inicial (`ai_draft`):** toda salida asistida por IA se presenta con el aviso inmutable `BORRADOR GENERADO POR IA — PENDIENTE DE REVISIÓN Y FIRMA MÉDICA`. El médico debe revisar directamente la imagen en el visor antes de aceptar cualquier sugerencia.
- **Manejo de discrepancias IA–médico:** prevalece siempre el criterio del médico. Las sugerencias de IA se aceptan, editan o descartan individualmente; la versión inicial de IA (`v0`) se conserva internamente solo con fines de trazabilidad y auditoría.
- **Confirmación de banderas rojas (*Red Flags*):** antes de permitir la validación final, toda alerta de urgencia detectada debe ser explícitamente confirmada (o descartada con nota clínica) por el médico firmante.
- **Inmutabilidad tras la firma (`validated_by_physician`):** un informe validado no puede sobrescribirse silenciosamente. Cualquier cambio posterior genera una **enmienda numerada (`v2`, `v3`...)** con motivo explícito, fecha/hora local y firma del médico, manteniendo accesible la versión previa en el registro de auditoría local.
