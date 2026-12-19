# Nota de Valoración — Cirugía General (MedLocal)

> **BORRADOR GENERADO POR IA — PENDIENTE DE REVISIÓN MÉDICA**  
> Este documento es un apoyo a la decisión clínica generado localmente. No sustituye el criterio ni la prescripción del médico tratante.

- **ID del caso:** CG-SEED-09
- **Fecha/hora de generación:** 2026-12-19T22:19:49.484643+00:00
- **Fase quirúrgica:** preoperatoria
- **Síndrome principal:** hernia_complicada
- **Clasificación de urgencia:** emergente
- **Conducta sugerida:** quirurgico_urgente — Bandera roja emergente: valoración quirúrgica inmediata.

---

## 1. Resumen del caso
Paciente adulto (69 años, sexo M) en fase preoperatoria. Motivo: Masa inguinal derecha dolorosa, dura e irreductible. Signos vitales: TAS 118 mmHg, FC 108 lpm, T 37.9 °C, SpO2 97 %. Síndrome principal inferido: hernia complicada. Banderas rojas deterministas activadas: 3. Conducta: Bandera roja emergente: valoración quirúrgica inmediata.

## 2. Banderas rojas (Alertas prioritarias)
- **[EMERGENTE] Sospecha de sepsis o choque séptico de origen quirúrgico** (RF_CG_SEPSIS_ABDOMINAL, fuente gais_iai_survival_2024, origen rule): Activar protocolo de sepsis: hemocultivos, antibióticos intravenosos de amplio espectro dentro de la primera hora, reanimación guiada y control urgente del foco infeccioso.
- **[EMERGENTE] Hernia de pared abdominal con signos de estrangulación** (RF_CG_STRANGULATED_HERNIA, fuente wses_hernias_2017, origen rule): NO realizar intentos forzados de reducción manual (taxis); iniciar reanimación, antibióticos empíricos y programar reparación quirúrgica de emergencia (< 4–6 horas).
- **[EMERGENTE] Cirugía de emergencia en paciente bajo anticoagulación activa (DOAC/AVK)** (RF_CG_EMERGENCY_ANTICOAG, fuente peri_doac_gi_surg_2020, origen rule): Documentar fármaco exacto y hora de última dosis, solicitar pruebas de coagulación y depuración de creatinina, reservar hemoderivados y coordinar con Anestesia/Hematología el agente reversor específico según protocolo institucional.

## 3. Datos críticos faltantes (antes de concluir o tranquilizar)
- Sin datos críticos faltantes detectados por reglas.

## 4. Diagnósticos diferenciales
- **Hernia de pared abdominal estrangulada** — Apoya: Masa herniaria irreductible, dolor continuo, cambios cutáneos. En contra: No intentar reducción manual forzada ante signos de estrangulación. Estudio sugerido: Valoración quirúrgica inmediata; TC solo si diagnóstico incierto.
- **Hernia incarcerada sin estrangulación** — Apoya: Irreductibilidad sin signos inflamatorios. En contra: Dolor continuo, taquicardia o eritema indican estrangulación. Estudio sugerido: Lactato, hemograma y valoración quirúrgica urgente.
- **Adenitis o absceso inguinal / femoral** — Apoya: Masa dolorosa y eritema local. En contra: Antecedente de hernia y síntomas obstructivos. Estudio sugerido: Ecografía de tejidos blandos.

## 5. Escalas clínicas de apoyo
- **Clasificación ASA**: ASA 3 — Estado físico ASA 3 registrado en el caso (dato aportado por el clínico, no calculado por el sistema).

## 6. Plan de estudios y conducta por fase
### Estudios sugeridos
- Valoración quirúrgica inmediata; TC solo si diagnóstico incierto
- Lactato, hemograma y valoración quirúrgica urgente
- Ecografía de tejidos blandos

### Preparación preoperatoria / Consideraciones intraoperatorias / Seguimiento postoperatorio
#### Preparación preoperatoria
- Las guías WSES 2017 sobre hernias de pared abdominal complicadas (inguinales, femorales, umbilicales e incisionales) diferencian la incarceración (irreductibilidad sin compromiso vascular) de la estrangulación (compromiso isquémico del contenido herniario), la cual constituye una emergencia quirúrgica absoluta. Son signos clínicos de alarma el dolor intenso y continuo sobre la masa herniaria, eritema o cambios de coloración cutánea, sensibilidad marcada, fiebre, taquicardia, signos de obstrucción intestinal o peritonitis. La elevación del lactato sérico, la creatinfosfoquinasa (CPK), el dímero D y la leucocitosis apoyan la sospecha de estrangulación, pero valores normales no la descartan; ante signos de estrangulación no se deben realizar intentos forzados de reducción manual (taxis). [cg_hern_001]
- Cuando se sospecha estrangulación herniaria, la guía WSES 2017 recomienda llevar al paciente a cirugía de emergencia de forma inmediata (idealmente antes de 4 a 6 horas desde el inicio del compromiso vascular) para minimizar el riesgo de necrosis intestinal, perforación y mortalidad. La tomografía computarizada abdominal puede ayudar en casos de diagnóstico incierto (como hernias obturatrices, femorales ocultas o pacientes obesos), pero nunca debe retrasar el quirófano ante una estrangulación clínicamente evidente. En el periodo preoperatorio se debe iniciar reanimación hídrica, descompresión si hay obstrucción y profilaxis o terapia antibiótica empírica acorde al grado de contaminación esperada. [cg_hern_002]
- En todo paciente con sospecha de obstrucción de intestino delgado por adherencias (dolor abdominal cólico, náuseas o vómitos, distensión abdominal y ausencia de canalización de gases o heces en contexto de cirugías abdominales previas), la prioridad inicial según las guías WSES Bologna 2017/2018 es descartar signos de estrangulación, isquemia intestinal o peritonitis. Constituyen banderas rojas de cirugía inmediata el dolor abdominal continuo o que empeora desproporcionadamente, defensa o rebote peritoneal, fiebre, taquicardia persistente, leucocitosis marcada, acidosis metabólica o elevación del lactato sérico. También debe explorarse sistemáticamente todos los orificios herniarios (inguinales, femorales, umbilicales e incisionales) para no pasar por alto una hernia estrangulada. [cg_obs_001]
- Cuando un paciente anticoagulado con DOAC requiere cirugía abdominal de emergencia que no puede posponerse, constituye una alerta mayor de sangrado perioperatorio. Se debe registrar la hora exacta de la última ingesta, solicitar pruebas básicas de coagulación y función renal, y evaluar la necesidad de reversión específica si el procedimiento es de alto riesgo hemorrágico y la última dosis fue reciente (generalmente < 12–24 horas) o existe sangrado activo grave: idarucizumab es el agente reversor específico para dabigatrán; para inhibidores del factor Xa (apixabán, rivaroxabán, edoxabán), se considera concentrado de complejo protrombínico (CCP) de 4 factores o agente reversor específico si está disponible en la institución. Siempre debe verificarse la dosis exacta con el protocolo institucional y hematología/anestesia antes de administrar. [cg_ant_003]

#### Consideraciones intraoperatorias previstas
- Durante la exploración quirúrgica de una hernia estrangulada, la guía WSES 2017 recomienda inspeccionar cuidadosamente el asa comprometida tras liberar el anillo constrictor y aplicar compresas tibias durante algunos minutos para valorar la recuperación del color, peristaltismo y pulso mesentérico. Si el asa presenta necrosis franca o perforación, está indicada la resección del segmento no viable con anastomosis primaria en pacientes estables o derivación según estabilidad hemodinámica y contaminación. Si el contenido herniario se redujo espontáneamente durante la inducción anestésica y persiste duda sobre su viabilidad, se recomienda realizar inspección laparoscópica (hernioscopia o laparoscopia diagnóstica) para descartar isquemia oculta. [cg_hern_004]
- La selección de prótesis durante la reparación de urgencia de hernias complicadas según la guía WSES 2017 depende del grado de contaminación del campo quirúrgico (clasificación CDC): en campos limpios (sin resección ni perforación) y en campos limpio-contaminados (incluso si se realizó resección intestinal controlada sin derrame grosero de contenido entérico), el uso de malla sintética de polipropileno de poro grande se recomienda porque reduce la tasa de recurrencia sin un incremento inaceptable de infección del sitio operatorio. En campos contaminados o sucios (perforación intestinal, peritonitis purulenta o fecaloidea), se prefiere la reparación primaria con sutura en defectos pequeños (< 3 cm) o el uso de malla biológica o reparación diferida en defectos grandes cuando el riesgo de infección protésica es elevado. [cg_hern_003]

## 7. Fuentes y citas verificadas (Base de conocimiento local CC BY 4.0)
- [cg_hern_001] WSES Guidelines — Emergency Repair of Complicated Abdominal Wall Hernias (Birindelli et al., WJES 2017) (2017) — *Clinical Assessment and Biomarkers of Strangulation* · Licencia: CC BY 4.0 · Relación: sindrome_caso
- [cg_hern_002] WSES Guidelines — Emergency Repair of Complicated Abdominal Wall Hernias (Birindelli et al., WJES 2017) (2017) — *Timing of Emergency Hernia Repair* · Licencia: CC BY 4.0 · Relación: sindrome_caso
- [cg_hern_004] WSES Guidelines — Emergency Repair of Complicated Abdominal Wall Hernias (Birindelli et al., WJES 2017) (2017) — *Bowel Viability and Laparoscopic Evaluation* · Licencia: CC BY 4.0 · Relación: sindrome_caso
- [cg_hern_003] WSES Guidelines — Emergency Repair of Complicated Abdominal Wall Hernias (Birindelli et al., WJES 2017) (2017) — *Mesh Selection According to Contamination Class* · Licencia: CC BY 4.0 · Relación: sindrome_caso
- [cg_obs_001] WSES Bologna Guidelines — Adhesive Small Bowel Obstruction (Ten Broek et al., WJES 2018) (2018) — *Initial Evaluation and Signs of Strangulation* · Licencia: CC BY 4.0 · Relación: sindrome_relacionado
- [cg_ant_003] Perioperative Antithrombotic Management of DOACs in GI Surgery (Ann Gastroenterol Surg 2020) (2020) — *Emergency Surgery Under Active Anticoagulation and Reversal* · Licencia: CC BY 4.0 · Relación: perioperatorio_general

---
*Generado offline por MedLocal · Módulo Cirugía General · Motor: medlocal-cirugia-general-prototype-v0.2 (rules_and_rag_draft)*
