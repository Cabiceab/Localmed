# Nota de Valoración — Cirugía General (MedLocal)

> **BORRADOR GENERADO POR IA — PENDIENTE DE REVISIÓN MÉDICA**  
> Este documento es un apoyo a la decisión clínica generado localmente. No sustituye el criterio ni la prescripción del médico tratante.

- **ID del caso:** CG-SEED-12
- **Fecha/hora de generación:** 2026-12-19T22:19:49.591814+00:00
- **Fase quirúrgica:** postoperatoria
- **Síndrome principal:** sangrado_postoperatorio
- **Clasificación de urgencia:** emergente
- **Conducta sugerida:** quirurgico_urgente — Complicación postoperatoria con bandera roja emergente: valoración quirúrgica inmediata.

---

## 1. Resumen del caso
Paciente adulto (66 años, sexo M) en fase postoperatoria. Motivo: Taquicardia, hipotensión y salida abundante de sangre fresca por drenaje en POP día 1. Signos vitales: TAS 86 mmHg, FC 124 lpm, T 36.4 °C, SpO2 96 %. Síndrome principal inferido: sangrado postoperatorio. Banderas rojas deterministas activadas: 2. Conducta: Complicación postoperatoria con bandera roja emergente: valoración quirúrgica inmediata.

## 2. Banderas rojas (Alertas prioritarias)
- **[EMERGENTE] Inestabilidad hemodinámica o choque** (RF_CG_HEMO_SHOCK, fuente eras_el_part1_2021, origen rule): Activar reanimación hemodinámica inmediata (accesos venosos de grueso calibre, cristaloides balanceados guiados por respuesta, monitorización estrecha, hemotipificación) y valoración quirúrgica/UCI emergente para control rápido de foco o sangrado.
- **[EMERGENTE] Sospecha de sangrado postoperatorio activo** (RF_CG_POSTOP_BLEEDING, fuente eras_el_part3_2023, origen rule): Reanimación inmediata, suspender anticoagulantes/tromboprofilaxis farmacológica, controlar hemoglobina/coagulación, reservar hemoderivados y valorar reoperación hemostática o angioembolización urgente.

## 3. Datos críticos faltantes (antes de concluir o tranquilizar)
- Sin datos críticos faltantes detectados por reglas.

## 4. Diagnósticos diferenciales
- **Sangrado postoperatorio activo (hemoperitoneo)** — Apoya: Postoperatorio temprano, caída de hemoglobina, drenaje hemático, taquicardia/hipotensión. En contra: Evaluar coagulopatía y fuente. Estudio sugerido: Hemograma seriado, coagulación, reserva de hemoderivados y evaluación de reoperación o angioembolización.
- **Coagulopatía** — Apoya: Anticoagulantes, alteración de coagulación. En contra: Drenaje hemático abundante orienta a origen quirúrgico. Estudio sugerido: Tiempos de coagulación.
- **Fuga anastomótica temprana / sepsis postoperatoria** — Apoya: Inestabilidad y taquicardia. En contra: Drenaje hemático fresco y caída de Hb orientan a hemorragia. Estudio sugerido: Lactato y valoración quirúrgica inmediata.

## 5. Escalas clínicas de apoyo
- **Clasificación ASA**: ASA 3 — Estado físico ASA 3 registrado en el caso (dato aportado por el clínico, no calculado por el sistema).

## 6. Plan de estudios y conducta por fase
### Estudios sugeridos
- Hemograma seriado, coagulación, reserva de hemoderivados y evaluación de reoperación o angioembolización
- Tiempos de coagulación
- Lactato y valoración quirúrgica inmediata

### Preparación preoperatoria / Consideraciones intraoperatorias / Seguimiento postoperatorio
#### Seguimiento postoperatorio
- El seguimiento estructurado diario del paciente postoperatorio quirúrgico debe evaluar sistemáticamente seis dominios: signos vitales y perfusión, control del dolor, tolerancia a la vía oral y tránsito intestinal, estado de la herida quirúrgica, volumen y características de drenajes, y diuresis. En las primeras 24 a 48 horas, las complicaciones prioritarias a vigilar son el sangrado postoperatorio (taquicardia, hipotensión, palidez, drenaje hemático abundante o caída de hemoglobina >= 2 g/dL, que exige reanimación inmediata, revisión de coagulación y evaluación urgente de reoperación o angioembolización) y las complicaciones respiratorias (atelectasia y neumonía postoperatoria, prevenidas con movilización temprana, fisioterapia respiratoria y control óptimo del dolor). Del día 3 al 7, la vigilancia se centra en fuga anastomótica, infección del sitio operatorio, íleo prolongado, dehiscencia y TEP. [cg_seg_post_001]
- El consenso conjunto ADQI/POQI 2021 recomienda definir la lesión renal aguda postoperatoria (PO-AKI) cuando se cumplen los criterios KDIGO dentro de los primeros 7 días tras una intervención quirúrgica: aumento de la creatinina sérica >= 0.3 mg/dL en 48 horas, incremento >= 1.5 veces el valor basal dentro de los 7 días, o disminución del gasto urinario < 0.5 mL/kg/hora durante al menos 6 horas. Si los criterios persisten más allá del día postoperatorio 7 tras haberse iniciado en los primeros 7 días, se denomina enfermedad renal aguda postoperatoria (PO-AKD). La vigilancia estrecha de la diuresis horaria y la creatinina sérica en pacientes de alto riesgo es esencial para la detección precoz. [cg_aki_001]

#### Consideraciones intraoperatorias relacionadas
- Sin fragmentos pertinentes recuperados para esta fase.

## 7. Fuentes y citas verificadas (Base de conocimiento local CC BY 4.0)
- [cg_seg_post_001] ERAS Society Consensus Guidelines — Emergency Laparotomy Part 3: Organizational Aspects (Peden et al., World J Surg 2023) (2023) — *Structured Postoperative Surveillance — Bleeding and Respiratory Complications* · Licencia: CC BY 4.0 · Relación: sindrome_relacionado
- [cg_aki_001] ADQI/POQI Joint Consensus Report — Postoperative Acute Kidney Injury in Adult Non-Cardiac Surgery (Prowle et al., Nat Rev Nephrol 2021) (2021) — *ADQI/POQI Definition of Postoperative AKI (KDIGO Criteria)* · Licencia: CC BY 4.0 · Relación: perioperatorio_general

---
*Generado offline por MedLocal · Módulo Cirugía General · Motor: medlocal-cirugia-general-prototype-v0.2 (rules_and_rag_draft)*
