# Nota de Valoración — Cirugía General (MedLocal)

> **BORRADOR GENERADO POR IA — PENDIENTE DE REVISIÓN MÉDICA**  
> Este documento es un apoyo a la decisión clínica generado localmente. No sustituye el criterio ni la prescripción del médico tratante.

- **ID del caso:** CG-SEED-04
- **Fecha/hora de generación:** 2026-12-19T22:19:49.235775+00:00
- **Fase quirúrgica:** preoperatoria
- **Síndrome principal:** colangitis_aguda
- **Clasificación de urgencia:** emergente
- **Conducta sugerida:** drenaje_biliar_urgente — Colangitis aguda: el control del foco es el drenaje biliar urgente (endoscópico de preferencia; la urgencia depende de la gravedad TG18); coordinar con endoscopia/gastroenterología, además de reanimación y antibióticos.

---

## 1. Resumen del caso
Paciente adulto (72 años, sexo M) en fase preoperatoria. Motivo: Fiebre, ictericia, dolor en hipocondrio derecho y confusión. Signos vitales: TAS 84 mmHg, FC 124 lpm, T 39.2 °C, SpO2 94 %. Síndrome principal inferido: colangitis aguda. Banderas rojas deterministas activadas: 4. Conducta: Colangitis aguda: el control del foco es el drenaje biliar urgente (endoscópico de preferencia; la urgencia depende de la gravedad TG18); coordinar con endoscopia/gastroenterología, además de reanimación y antibióticos.

## 2. Banderas rojas (Alertas prioritarias)
- **[EMERGENTE] Inestabilidad hemodinámica o choque** (RF_CG_HEMO_SHOCK, fuente eras_el_part1_2021, origen rule): Activar reanimación hemodinámica inmediata (accesos venosos de grueso calibre, cristaloides balanceados guiados por respuesta, monitorización estrecha, hemotipificación) y valoración quirúrgica/UCI emergente para control rápido de foco o sangrado.
- **[EMERGENTE] Sospecha de sepsis o choque séptico de origen quirúrgico** (RF_CG_SEPSIS_ABDOMINAL, fuente gais_iai_survival_2024, origen rule): Activar protocolo de sepsis: hemocultivos, antibióticos intravenosos de amplio espectro dentro de la primera hora, reanimación guiada y control urgente del foco infeccioso.
- **[EMERGENTE] Alteración aguda del estado de conciencia** (RF_CG_ALTERED_MENTAL, fuente cholangitis_tg18_ed_2024, origen rule): Asegurar vía aérea, medir glucemia capilar, evaluar perfusión y oxigenación, y descartar choque séptico, hemorragia, colangitis grado III o delirium por complicación postoperatoria.
- **[EMERGENTE] Sospecha de colangitis aguda (tríada de Charcot / péntada de Reynolds / TG18)** (RF_CG_CHOLANGITIS, fuente cholangitis_tg18_ed_2024, origen rule): Iniciar reanimación, hemocultivos y antibióticos intravenosos con cobertura biliar de inmediato; estratificar severidad TG18 y gestionar drenaje biliar urgente (CPRE) especialmente si hay disfunción orgánica (Grado III).

## 3. Datos críticos faltantes (antes de concluir o tranquilizar)
- Sin datos críticos faltantes detectados por reglas.

## 4. Diagnósticos diferenciales
- **Colangitis aguda (estratificar gravedad TG18)** — Apoya: Fiebre, ictericia/colestasis y dolor en hipocondrio derecho o dilatación biliar. En contra: Requiere confirmar obstrucción biliar por imagen. Estudio sugerido: Ecografía hepatobiliar, hemocultivos, perfil hepático y coagulación.
- **Colecistitis aguda complicada** — Apoya: Dolor en hipocondrio derecho y respuesta inflamatoria. En contra: Ictericia marcada y dilatación del colédoco orientan a colangitis. Estudio sugerido: Ecografía biliar.
- **Pancreatitis aguda biliar / absceso hepático** — Apoya: Dolor en abdomen superior y fiebre/colestasis. En contra: Lipasa normal. Estudio sugerido: Lipasa sérica y TC abdominal si duda diagnóstica.

## 5. Escalas clínicas de apoyo
- **Clasificación ASA**: ASA 4 — Estado físico ASA 4 registrado en el caso (dato aportado por el clínico, no calculado por el sistema).
- **Severidad TG18 (colangitis aguda) — aproximada**: Grado III (grave) — Disfunción orgánica (hipotensión, alteración neurológica, creatinina > 2.0 mg/dL, INR > 1.5, plaquetas < 100.000/mm³): drenaje biliar urgente y soporte hemodinámico. Implementación aproximada del prototipo: confirmar con los criterios TG18 completos. (Faltan: paraclinicos.creatinina_mg_dl, paraclinicos.inr, paraclinicos.plaquetas_x10_3)

## 6. Plan de estudios y conducta por fase
### Estudios sugeridos
- Ecografía hepatobiliar, hemocultivos, perfil hepático y coagulación
- Ecografía biliar
- Lipasa sérica y TC abdominal si duda diagnóstica

### Preparación preoperatoria / Consideraciones intraoperatorias / Seguimiento postoperatorio
#### Preparación preoperatoria
- La colangitis aguda es una emergencia biliopancreática con alto riesgo de progresión a sepsis biliar y choque séptico. Aunque la tríada clásica de Charcot (fiebre, ictericia y dolor en hipocondrio derecho) y la péntada de Reynolds (que añade hipotensión y alteración del estado mental) son altamente sugestivas y constituyen banderas rojas inmediatas, su sensibilidad aislada es limitada en urgencias. Los criterios diagnósticos de las Guías de Tokio 2018 (TG18), evaluados en servicios de urgencias, integran tres dominios: A) inflamación sistémica (fiebre/escalofríos o leucocitosis/leucopenia o PCR elevada), B) colestasis (ictericia o elevación de pruebas hepáticas/fosfatasa alcalina/GGT) y C) imagen que evidencie dilatación biliar o etiología obstructiva (cálculo, estenosis, prótesis obstruida). Un criterio de cada dominio confirma el diagnóstico. [cg_colang_001]
- La estratificación de gravedad según los criterios TG18 clasifica la colangitis aguda en tres grados que determinan la urgencia del drenaje biliar: Grado III (grave) cuando existe disfunción de al menos un órgano o sistema (hipotensión que requiere vasopresores, alteración de conciencia, disfunción respiratoria, lesión renal aguda con creatinina > 2.0 mg/dL u oliguria, disfunción hepática con INR > 1.5 o trombocitopenia < 100.000/mm³); Grado II (moderada) cuando se cumplen al menos dos factores de riesgo como leucocitos > 12.000 o < 4.000/mm³, fiebre >= 39 °C, edad >= 75 años, hiperbilirrubinemia >= 5 mg/dL o hipoalbuminemia; y Grado I (leve) en ausencia de criterios de grados II y III. La presencia de criterios de Grado III constituye una emergencia inmediata. [cg_colang_002]
- El manejo inicial de la colangitis aguda en urgencias prioriza la estabilización hemodinámica, la toma de hemocultivos, el inicio inmediato de antibióticos intravenosos de amplio espectro con cobertura biliar (enterobacterias y anaerobios según gravedad y perfil de resistencia local) y la descompresión biliar oportuna. En la colangitis grave (Grado III) se requiere drenaje biliar urgente (preferiblemente endoscópico mediante CPRE, o percutáneo transhepático si la CPRE no es factible) tras la estabilización inicial inmediata; en la moderada (Grado II) está indicado el drenaje biliar temprano; y en la leve (Grado I) puede iniciarse manejo médico con antibióticos y realizar drenaje si no hay respuesta clínica rápida en las primeras 24 horas. Posteriormente se debe resolver la causa subyacente (como colecistectomía tras resolución de la sepsis biliar). [cg_colang_003]
- Según las guías WSES 2020 sobre colecistitis aguda calculosa, ningún hallazgo clínico o de laboratorio aislado posee suficiente poder diagnóstico para confirmar o descartar la enfermedad. El diagnóstico debe integrar una historia clínica compatible (dolor en hipocondrio derecho o epigastrio, fiebre), hallazgos físicos (sensibilidad en cuadrante superior derecho, signo de Murphy), marcadores inflamatorios (leucocitosis, proteína C reactiva elevada) y confirmación por imagen. La ecografía abdominal es la prueba de imagen de primera elección por su disponibilidad, seguridad y rendimiento para demostrar colelitiasis, engrosamiento de la pared vesicular, líquido perivesicular y signo de Murphy ecográfico. La tomografía computarizada se reserva para casos dudosos, sospecha de complicaciones locales (gangrena, perforación, colecistitis enfisematosa) o diagnósticos alternativos. [cg_cole_001]
- A diferencia de la cirugía electiva, los pacientes con abdomen agudo (especialmente con obstrucción intestinal, íleo, peritonitis o vómitos) se consideran con estómago lleno y alto riesgo de broncoaspiración independientemente de las horas de ayuno. La guía ERAS Parte 1 (2021) recomienda evaluar de forma individualizada la colocación preoperatoria de sonda nasogástrica (SNG) para descomprimir el estómago en pacientes con obstrucción intestinal, distensión marcada o vómitos persistentes, evitando su uso rutinario innecesario en pacientes sin indicación. En casos de urgencia diferible en pacientes sin obstrucción ni íleo, se siguen protocolos de hidratación intravenosa y control glucémico preoperatorio. [cg_pre_004]
- El consenso ADQI/POQI 2021 recomienda realizar una evaluación de salud renal (Kidney Health Assessment) antes y después de la cirugía, ajustada al riesgo del paciente (enfermedad renal crónica previa, diabetes, hipertensión, sepsis, cirugía abdominal mayor de urgencia). Las medidas clave de nefroprotección perioperatoria incluyen: evitar episodios de hipotensión intraoperatoria y postoperatoria manteniendo presión de perfusión adecuada, utilizar cristaloides balanceados evitando tanto la hipovolemia como la sobrecarga hídrica, suspender o evitar fármacos nefrotóxicos cuando sea posible (AINEs, aminoglucósidos, inhibidores del sistema renina-angiotensina en escenarios de hipotensión/hipovolemia) y reevaluar el volumen intravascular ante oliguria postoperatoria antes de administrar diuréticos. [cg_aki_002]

#### Consideraciones intraoperatorias previstas
- Sin fragmentos pertinentes recuperados para esta fase.

## 7. Fuentes y citas verificadas (Base de conocimiento local CC BY 4.0)
- [cg_colang_001] Clinical Utility of Tokyo Guidelines 2018 for Acute Cholangitis in ED (JCM 2024) (2024) — *Introduction & TG2018 Diagnostic Criteria* · Licencia: CC BY 4.0 · Relación: sindrome_caso
- [cg_colang_002] Clinical Utility of Tokyo Guidelines 2018 for Acute Cholangitis in ED (JCM 2024) (2024) — *TG2018 Severity Assessment in Emergency Department* · Licencia: CC BY 4.0 · Relación: sindrome_caso
- [cg_colang_003] Clinical Utility of Tokyo Guidelines 2018 for Acute Cholangitis in ED (JCM 2024) (2024) — *Clinical Management and Biliary Drainage* · Licencia: CC BY 4.0 · Relación: sindrome_caso
- [cg_cole_001] WSES Updated Guidelines — Acute Calculous Cholecystitis (Pisano et al., WJES 2020) (2020) — *Section 1: Diagnosis of Acute Calculous Cholecystitis* · Licencia: CC BY 4.0 · Relación: sindrome_relacionado
- [cg_pre_004] ERAS Society Recommendations — Emergency Laparotomy Part 1: Preoperative Care (Peden et al., World J Surg 2021) (2021) — *Nasogastric Decompression, Fasting and Aspiration Risk* · Licencia: CC BY 4.0 · Relación: perioperatorio_general
- [cg_aki_002] ADQI/POQI Joint Consensus Report — Postoperative Acute Kidney Injury in Adult Non-Cardiac Surgery (Prowle et al., Nat Rev Nephrol 2021) (2021) — *Perioperative Kidney Health Assessment and Nephroprotection* · Licencia: CC BY 4.0 · Relación: perioperatorio_general

---
*Generado offline por MedLocal · Módulo Cirugía General · Motor: medlocal-cirugia-general-prototype-v0.2 (rules_and_rag_draft)*
