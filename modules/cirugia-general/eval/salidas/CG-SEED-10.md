# Nota de Valoración — Cirugía General (MedLocal)

> **BORRADOR GENERADO POR IA — PENDIENTE DE REVISIÓN MÉDICA**  
> Este documento es un apoyo a la decisión clínica generado localmente. No sustituye el criterio ni la prescripción del médico tratante.

- **ID del caso:** CG-SEED-10
- **Fecha/hora de generación:** 2026-12-19T22:19:49.519657+00:00
- **Fase quirúrgica:** preoperatoria
- **Síndrome principal:** infeccion_tejidos_blandos
- **Clasificación de urgencia:** emergente
- **Conducta sugerida:** quirurgico_urgente — Bandera roja emergente: valoración quirúrgica inmediata.

---

## 1. Resumen del caso
Paciente adulto (56 años, sexo M) en fase preoperatoria. Motivo: Dolor severo y eritema rápidamente progresivo en región perineal y flanco. Signos vitales: TAS 86 mmHg, FC 128 lpm, T 39.1 °C, SpO2 94 %. Síndrome principal inferido: infeccion tejidos blandos. Banderas rojas deterministas activadas: 4. Conducta: Bandera roja emergente: valoración quirúrgica inmediata.

## 2. Banderas rojas (Alertas prioritarias)
- **[EMERGENTE] Inestabilidad hemodinámica o choque** (RF_CG_HEMO_SHOCK, fuente eras_el_part1_2021, origen rule): Activar reanimación hemodinámica inmediata (accesos venosos de grueso calibre, cristaloides balanceados guiados por respuesta, monitorización estrecha, hemotipificación) y valoración quirúrgica/UCI emergente para control rápido de foco o sangrado.
- **[EMERGENTE] Sospecha de sepsis o choque séptico de origen quirúrgico** (RF_CG_SEPSIS_ABDOMINAL, fuente gais_iai_survival_2024, origen rule): Activar protocolo de sepsis: hemocultivos, antibióticos intravenosos de amplio espectro dentro de la primera hora, reanimación guiada y control urgente del foco infeccioso.
- **[EMERGENTE] Alteración aguda del estado de conciencia** (RF_CG_ALTERED_MENTAL, fuente cholangitis_tg18_ed_2024, origen rule): Asegurar vía aérea, medir glucemia capilar, evaluar perfusión y oxigenación, y descartar choque séptico, hemorragia, colangitis grado III o delirium por complicación postoperatoria.
- **[EMERGENTE] Sospecha de infección necrotizante de tejidos blandos / fascitis necrotizante** (RF_CG_NECROTIZING_FASCIITIS, fuente wses_ssti_2018, origen rule): Desbridamiento quirúrgico emergente radical sin retraso por imágenes ni por puntaje LRINEC bajo; iniciar antibióticos IV de amplio espectro con cobertura para SARM, gramnegativos, anaerobios y efecto antitoxina (clindamicina o linezolid).

## 3. Datos críticos faltantes (antes de concluir o tranquilizar)
- Sin datos críticos faltantes detectados por reglas.

## 4. Diagnósticos diferenciales
- **Fascitis necrotizante / infección necrotizante de tejidos blandos** — Apoya: Dolor desproporcionado a los hallazgos cutáneos, progresión rápida, crepitación, ampollas o choque. En contra: Un puntaje LRINEC bajo NO la descarta. Estudio sugerido: Exploración y desbridamiento quirúrgico inmediato; no retrasar por imágenes.
- **Celulitis complicada con absceso profundo** — Apoya: Eritema, dolor y fiebre. En contra: Crepitación, necrosis o toxicidad sistémica orientan a fascitis. Estudio sugerido: No retrasar quirófano si hay alta sospecha de necrosis.
- **Mionecrosis clostridial / gangrena de Fournier** — Apoya: Gas subcutáneo y sepsis fulminante. En contra: Confirmación intraoperatoria. Estudio sugerido: Desbridamiento emergente y cultivos profundos.

## 5. Escalas clínicas de apoyo
- **Clasificación ASA**: ASA 4 — Estado físico ASA 4 registrado en el caso (dato aportado por el clínico, no calculado por el sistema).

## 6. Plan de estudios y conducta por fase
### Estudios sugeridos
- Exploración y desbridamiento quirúrgico inmediato; no retrasar por imágenes
- No retrasar quirófano si hay alta sospecha de necrosis
- Desbridamiento emergente y cultivos profundos

### Preparación preoperatoria / Consideraciones intraoperatorias / Seguimiento postoperatorio
#### Preparación preoperatoria
- El consenso WSES/SIS-E 2018 clasifica las infecciones de piel y tejidos blandos según su carácter necrotizante o no necrotizante, extensión anatómica, purulencia y condición clínica del paciente. Las infecciones necrotizantes de tejidos blandos (incluyendo fascitis necrotizante y gangrena de Fournier) son emergencias quirúrgicas de altísima mortalidad. Constituyen banderas rojas de sospecha inmediata el dolor intenso desproporcionado a los signos cutáneos visibles, la rápida progresión del eritema o edema más allá de los bordes marcados, induración leñosa, ampollas o bulas hemorrágicas, equimosis o necrosis cutánea, crepitación subcutánea (gas en tejidos), anestesia cutánea local y toxicidad sistémica (fiebre, hipotensión, taquicardia o disfunción orgánica). [cg_ssti_001]
- La guía WSES/SIS-E 2018 señala que la escala LRINEC (Laboratory Risk Indicator for Necrotizing Fasciitis, basada en PCR, leucocitos, hemoglobina, sodio, creatinina y glucosa) puede servir como herramienta complementaria cuando la sospecha clínica es dudosa, pero carece de sensibilidad suficiente para descartar una infección necrotizante de tejidos blandos. Un puntaje LRINEC bajo nunca debe utilizarse para tranquilizar ni para diferir la exploración quirúrgica cuando el cuadro clínico sugiere fascitis necrotizante. Las imágenes (radiografía, ecografía o tomografía) pueden demostrar gas subcutáneo o colecciones profundas en pacientes estables con duda diagnóstica, pero jamás deben retrasar el desbridamiento en pacientes con alta sospecha clínica o sepsis. [cg_ssti_002]
- El consenso ADQI/POQI 2021 recomienda realizar una evaluación de salud renal (Kidney Health Assessment) antes y después de la cirugía, ajustada al riesgo del paciente (enfermedad renal crónica previa, diabetes, hipertensión, sepsis, cirugía abdominal mayor de urgencia). Las medidas clave de nefroprotección perioperatoria incluyen: evitar episodios de hipotensión intraoperatoria y postoperatoria manteniendo presión de perfusión adecuada, utilizar cristaloides balanceados evitando tanto la hipovolemia como la sobrecarga hídrica, suspender o evitar fármacos nefrotóxicos cuando sea posible (AINEs, aminoglucósidos, inhibidores del sistema renina-angiotensina en escenarios de hipotensión/hipovolemia) y reevaluar el volumen intravascular ante oliguria postoperatoria antes de administrar diuréticos. [cg_aki_002]
- Todo paciente evaluado para cirugía abdominal de urgencia debe someterse a tamizaje inmediato de sepsis según ERAS Parte 1 (2021). Cuando se identifica sepsis o sospecha de infección intraabdominal grave con disfunción orgánica o choque séptico, se deben obtener hemocultivos (sin retrasar el tratamiento) e iniciar antibióticos empíricos intravenosos de amplio espectro lo antes posible (idealmente dentro de la primera hora del reconocimiento de sepsis), combinados con control oportuno del foco quirúrgico. [cg_pre_003]

#### Consideraciones intraoperatorias previstas
- El pilar del tratamiento de las infecciones necrotizantes de tejidos blandos según WSES/SIS-E 2018 es el desbridamiento quirúrgico emergente, temprano y radical de todo el tejido necrótico e infectado hasta alcanzar tejido sangrante viable, acompañado de reanimación hemodinámica intensiva y toma de cultivos profundos y hemocultivos. La demora quirúrgica más allá de 12–24 horas incrementa drásticamente la mortalidad. Se debe iniciar de inmediato antibioticoterapia empírica intravenosa de amplio espectro cubriendo grampositivos (incluyendo SARM con vancomicina o linezolid), gramnegativos y anaerobios (por ejemplo piperacilina-tazobactam o carbapenémico), asociando un inhibidor de la síntesis proteica con efecto antitoxina (como clindamicina o linezolid). Se recomienda una revisión quirúrgica programada en quirófano cada 12 a 24 horas hasta confirmar ausencia de necrosis progresiva. [cg_ssti_003]

## 7. Fuentes y citas verificadas (Base de conocimiento local CC BY 4.0)
- [cg_ssti_001] WSES/SIS-E Consensus Conference — Skin and Soft-Tissue Infections (Sartelli et al., WJES 2018) (2018) — *Classification of SSTIs and Red Flags of Necrotizing Soft Tissue Infection* · Licencia: CC BY 4.0 · Relación: sindrome_caso
- [cg_ssti_002] WSES/SIS-E Consensus Conference — Skin and Soft-Tissue Infections (Sartelli et al., WJES 2018) (2018) — *Role and Limitations of LRINEC Score and Imaging* · Licencia: CC BY 4.0 · Relación: sindrome_caso
- [cg_ssti_003] WSES/SIS-E Consensus Conference — Skin and Soft-Tissue Infections (Sartelli et al., WJES 2018) (2018) — *Urgent Surgical Debridement and Empiric Antibiotics* · Licencia: CC BY 4.0 · Relación: sindrome_caso
- [cg_aki_002] ADQI/POQI Joint Consensus Report — Postoperative Acute Kidney Injury in Adult Non-Cardiac Surgery (Prowle et al., Nat Rev Nephrol 2021) (2021) — *Perioperative Kidney Health Assessment and Nephroprotection* · Licencia: CC BY 4.0 · Relación: perioperatorio_general
- [cg_pre_003] ERAS Society Recommendations — Emergency Laparotomy Part 1: Preoperative Care (Peden et al., World J Surg 2021) (2021) — *Sepsis Screening and Early Broad-Spectrum Antibiotics* · Licencia: CC BY 4.0 · Relación: perioperatorio_general

---
*Generado offline por MedLocal · Módulo Cirugía General · Motor: medlocal-cirugia-general-prototype-v0.2 (rules_and_rag_draft)*
