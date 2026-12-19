---
doc_id: "rad-informes-01"
title: "Informes radiológicos estructurados: estándares, lenguaje, comunicación crítica y ejemplos"
modality: "GENERAL"
body_region: "general"
clinical_phase: "mvp"
topics:
  - "estructura informe radiológico"
  - "informe estructurado ESR RSNA"
  - "comunicación de hallazgos críticos ACR"
  - "lenguaje de incertidumbre y recomendaciones"
  - "ejemplos de informes normales y anormales"
source_ids:
  - "SRC-ESR-SR-2023"
  - "SRC-ESR-GP-2011"
  - "SRC-ACR-COMM-2025"
  - "SRC-RSNA-RADREPORT"
version: "1.0.0"
last_reviewed: "2026-12-19"
review_status: "pendiente_revision_radiologo"
---

# Informes radiológicos estructurados: estándares, lenguaje, comunicación crítica y ejemplos

> **Nota de alcance:** Basado en principios de buenas prácticas de la European Society of Radiology (ESR, 2011 y actualización 2023 bajo CC BY 4.0) y principios generales de comunicación clínica del ACR (2025). Todos los borradores generados por MedLocal deben llevar el encabezado visible **`BORRADOR GENERADO POR IA — PENDIENTE DE REVISIÓN Y FIRMA MÉDICA`**.

## 1. Estándares de informe estructurado y secciones obligatorias

Los informes estructurados por secciones estandarizadas mejoran la legibilidad para el médico tratante, reducen omisiones accidentales, minimizan ambigüedades y facilitan la auditoría clínica y la futura interoperabilidad (p. ej., HL7/FHIR y DICOM SR).

Toda plantilla de borrador en MedLocal debe incluir las siguientes secciones en orden fijo:

1. **Encabezado de estado y trazabilidad:** rótulo obligatorio de borrador IA, tipo de estudio, fecha/hora, identificador pseudonimizado.
2. **Indicación clínica:** motivo de consulta, síntomas principales, sospecha clínica y antecedentes relevantes suministrados (permite responder explícitamente a la pregunta clínica).
3. **Técnica y calidad diagnóstica:** modalidad, proyecciones adquiridas (p. ej., PA y lateral; supino y bipedestación), uso de contraste (si aplica en TC) y **limitaciones técnicas** (rotación, baja inspiración, proyección AP portátil, imagen no DICOM).
4. **Comparación:** fecha y hallazgo clave del estudio previo si fue provisto, o declaración explícita *"Sin estudios previos disponibles para comparación"*.
5. **Hallazgos (descripción sistemática por compartimentos):** describir primero los hallazgos directamente relacionados con la sospecha clínica o de mayor gravedad, y luego completar de manera ordenada el resto de compartimentos (incluyendo negativos pertinentes: p. ej., *"sin neumotórax"*, *"sin aire libre subdiafragmático"*).
6. **Impresión diagnóstica (Conclusión):** síntesis breve, numerada por prioridad clínica (lo más urgente primero), sin introducir hallazgos nuevos no descritos en el cuerpo. Debe contestar directamente a la indicación clínica.
7. **Correlato clínico y recomendaciones (sugerencias):** recomendaciones concretas, proporcionales y redactadas como sugerencias para el médico tratante (p. ej., *"Se sugiere correlacionar con..."*, *"Considerar ampliación con..."*).

## 2. Terminología estándar y lenguaje de incertidumbre (*hedging*)

- **Usar terminología descriptiva precisa:** preferir términos del glosario estándar (*consolidación*, *opacidad en vidrio esmerilado*, *nódulo*, *masa*, *atelectasia*, *derrame pleural*, *niveles hidroaéreos*) y evitar expresiones vagas o anticuadas como *"sombras"*, *"manchas"*, *"velamiento inespecífico"* sin localización ni patrón.
- **Graduación clara de certeza (evitar porcentajes no calibrados):**
  - *Alta probabilidad / hallazgo característico:* *"Hallazgos compatibles con..."* o *"Signos radiográficos de..."* (cuando el signo es específico, p. ej., línea pleural visceral con ausencia de trama vascular periférica = neumotórax).
  - *Probabilidad moderada / diferencial principal:* *"Hallazgos sugestivos de..., a correlacionar con el cuadro clínico; como diagnósticos diferenciales considerar..."*.
  - *Baja certeza / limitación técnica:* *"Opacidad tenue de valoración limitada por proyección AP/baja inspiración; no se descarta..., se sugiere correlato clínico o control en proyección PA si la sospecha persiste"*.
- **Negativos pertinentes:** mencionar explícitamente la ausencia de complicaciones o banderas rojas relevantes a la indicación (p. ej., en trauma torácico: ausencia de neumotórax evidente; en abdomen agudo: ausencia de aire libre subdiafragmático evidente).

## 3. Comunicación de hallazgos críticos y registro

Siguiendo los principios de comunicación no rutinaria de hallazgos críticos (ACR):
- Ante cualquier **Bandera Roja Crítica** (p. ej., neumotórax a tensión, neumoperitoneo, mala posición crítica de TET/SNG, hemorragia intracraneal aguda), el informe escrito por sí solo **no es suficiente**.
- Se requiere **comunicación directa y oportuna** (verbal/telefónica o en persona) al médico responsable del paciente, dejando constancia en el informe final del **nombre del médico notificado, fecha y hora de la comunicación**.
- En MedLocal, la interfaz marca el borrador con alerta roja destacada y exige confirmación explícita de lectura por el profesional que valida el estudio.

## 4. Checklist anti-omisión antes de finalizar el borrador

Antes de emitir el borrador estructurado, el módulo verifica internamente:
- [ ] ¿Se registró la proyección, calidad técnica y limitaciones (especialmente si es AP portátil o imagen PNG/JPG no DICOM)?
- [ ] ¿Se evaluaron dispositivos invasivos si existen (TET, CVC, SNG, drenajes)?
- [ ] ¿Se respondió directamente a la sospecha clínica ingresada?
- [ ] ¿Se incluyeron los negativos pertinentes (neumotórax, derrame, aire libre, fractura evidente)?
- [ ] ¿Se activaron y destacaron todas las banderas rojas presentes?
- [ ] ¿Todas las afirmaciones basadas en criterios clínicos citan los fragmentos RAG utilizados o declaran ausencia de evidencia?
- [ ] ¿El documento incluye el rótulo obligatorio de borrador IA pendiente de revisión y firma médica?

## 5. Ejemplos de referencia de informes (normales y anormales — casos ficticios)

### Ejemplo 1 (Ficticio) — RX de tórax NORMAL (PA y lateral)
> **BORRADOR GENERADO POR IA — PENDIENTE DE REVISIÓN Y FIRMA MÉDICA**  
> **Estudio:** Radiografía de tórax (proyecciones PA y lateral).  
> **Indicación clínica:** Control preoperatorio / tos seca leve de 5 días, sin fiebre.  
> **Técnica:** Proyecciones PA y lateral en bipedestación con adecuada inspiración, centrado y penetración.  
> **Comparación:** Sin estudios previos disponibles.  
> **Hallazgos:**  
> - *Vía aérea:* Tráquea central y de calibre conservado.  
> - *Parénquima pulmonar:* Campos pulmonares adecuadamente expandidos y radiolúcidos, sin consolidaciones, nódulos, masas ni patrón intersticial patológico.  
> - *Pleura:* Ángulos costofrénicos y cardiofrénicos libres; sin evidencia de derrame pleural ni neumotórax.  
> - *Silueta cardiomediastínica e hilios:* Silueta cardíaca de tamaño y morfología dentro de límites normales (ICT < 0,50). Mediastino e hilios de configuración habitual.  
> - *Diafragma y estructuras óseas:* Hemidiafragmas de contorno regular; sin aire libre subdiafragmático. Estructuras óseas y tejidos blandos visibles sin alteraciones agudas evidentes.  
> **Impresión diagnóstica:** Radiografía de tórax sin alteraciones pleuropulmonares ni cardiomediastínicas agudas evidentes.  
> **Recomendaciones:** Correlacionar con la evolución clínica; recordar que una RX normal no excluye procesos infecciosos muy incipientes ni patología vascular pulmonar si existiera sospecha clínica.

### Ejemplo 2 (Ficticio) — RX de tórax ANORMAL (Consolidación lobar + derrame pequeño)
> **BORRADOR GENERADO POR IA — PENDIENTE DE REVISIÓN Y FIRMA MÉDICA**  
> **Estudio:** Radiografía de tórax (proyecciones PA y lateral).  
> **Indicación clínica:** Masculino de 62 años con fiebre, tos productiva purulenta de 4 días y leucocitosis; sospecha de neumonía adquirida en la comunidad.  
> **Técnica:** PA y lateral en bipedestación de adecuada calidad diagnóstica.  
> **Comparación:** Sin estudios previos disponibles.  
> **Hallazgos:**  
> - *Parénquima pulmonar:* Consolidación alveolar en base pulmonar derecha con borramiento del contorno posterior del hemidiafragma derecho en la proyección lateral y respeto parcial del borde cardíaco derecho, compatible con localización en lóbulo inferior derecho. Resto del parénquima sin otras consolidaciones evidentes.  
> - *Pleura:* Leve borramiento del ángulo costofrénico posterior derecho sugestivo de escaso derrame pleural paraneumónico. Sin signos de neumotórax.  
> - *Silueta cardiomediastínica e hilios:* Silueta cardíaca y mediastino dentro de límites normales.  
> - *Vía aérea y pared torácica:* Tráquea central; estructuras óseas sin lesiones agudas evidentes.  
> **Impresión diagnóstica:**  
> 1. Consolidación en lóbulo inferior derecho, en el contexto clínico sugerente de proceso infeccioso neumónico (NAC).  
> 2. Escaso derrame pleural derecho asociado, probable origen paraneumónico.  
> **Correlato y recomendaciones:** Alta concordancia con la sospecha clínica e inflamatoria. Se sugiere correlacionar con oximetría y escalas de gravedad clínica; en caso de deterioro o persistencia febril, considerar ecografía pleural para caracterizar el derrame. En pacientes con factores de riesgo, considerar RX de control tras resolución clínica para verificar resolución completa.

### Ejemplo 3 (Ficticio) — RX de abdomen simple ANORMAL (Obstrucción de intestino delgado)
> **BORRADOR GENERADO POR IA — PENDIENTE DE REVISIÓN Y FIRMA MÉDICA**  
> **Estudio:** Radiografía de abdomen simple (decúbito supino y bipedestación).  
> **Indicación clínica:** Femenina de 58 años con antecedente de apendicectomía, dolor abdominal cólico, vómito y ausencia de canalización de gases de 24 horas.  
> **Técnica:** Proyecciones en decúbito supino y bipedestación de calidad adecuada; se incluye hasta sínfisis púbica.  
> **Comparación:** Sin estudios previos.  
> **Hallazgos:**  
> - *Patrón de gas intestinal:* Dilatación de múltiples asas de intestino delgado de distribución central (calibre aproximado > 3 cm) con prominencia de válvulas conniventes. En proyección de bipedestación se observan múltiples niveles hidroaéreos escalonados a diferentes alturas. Escaso gas en marco colónico y ampolla rectal.  
> - *Gas extraluminal:* Sin evidencia de aire libre subdiafragmático, signo de Rigler ni neumatosis intestinal evidente en las proyecciones evaluadas.  
> - *Otros:* Sin calcificaciones anormales ni cuerpos extraños radiopacos; estructuras óseas visibles sin alteraciones agudas.  
> **Impresión diagnóstica:**  
> 1. Hallazgos radiográficos sugestivos de **obstrucción mecánica de intestino delgado** (en el contexto de cirugía previa, probable etiología adherencial).  
> 2. Sin signos evidentes de neumoperitoneo en este estudio (recordar sensibilidad limitada de la RX simple).  
> **Correlato y recomendaciones:** **Prioridad alta.** Se sugiere valoración oportuna por Cirugía General y considerar TC de abdomen y pelvis con contraste IV (según función renal) para definir punto de transición, etiología y descartar signos de estrangulación o compromiso vascular.
