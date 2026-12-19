# Nota de Valoración — Cirugía General (MedLocal)

> **BORRADOR GENERADO POR IA — PENDIENTE DE REVISIÓN MÉDICA**  
> Este documento es un apoyo a la decisión clínica generado localmente. No sustituye el criterio ni la prescripción del médico tratante.

- **ID del caso:** CG-SEED-08
- **Fecha/hora de generación:** 2026-12-19T22:19:49.446422+00:00
- **Fase quirúrgica:** preoperatoria
- **Síndrome principal:** obstruccion_intestinal
- **Clasificación de urgencia:** emergente
- **Conducta sugerida:** quirurgico_urgente — Bandera roja emergente: valoración quirúrgica inmediata.

---

## 1. Resumen del caso
Paciente adulto (63 años, sexo F) en fase preoperatoria. Motivo: Distensión abdominal, vómitos fecaloides y dolor continuo. Signos vitales: TAS 100 mmHg, FC 118 lpm, T 38.4 °C, SpO2 96 %. Síndrome principal inferido: obstruccion intestinal. Banderas rojas deterministas activadas: 3. Conducta: Bandera roja emergente: valoración quirúrgica inmediata.

## 2. Banderas rojas (Alertas prioritarias)
- **[EMERGENTE] Sospecha de sepsis o choque séptico de origen quirúrgico** (RF_CG_SEPSIS_ABDOMINAL, fuente gais_iai_survival_2024, origen rule): Activar protocolo de sepsis: hemocultivos, antibióticos intravenosos de amplio espectro dentro de la primera hora, reanimación guiada y control urgente del foco infeccioso.
- **[EMERGENTE] Peritonitis difusa / abdomen en tabla (posible perforación de víscera hueca)** (RF_CG_PERITONITIS, fuente wses_peptic_ulcer_2020, origen rule): Nada por vía oral, reanimación IV inmediata, antibióticos empíricos de amplio espectro, valoración urgente por cirugía general para laparotomía o laparoscopia de emergencia sin demorar por estudios innecesarios si hay inestabilidad.
- **[EMERGENTE] Obstrucción intestinal con signos de estrangulación o isquemia** (RF_CG_STRANGULATED_OBSTRUCTION, fuente wses_asbo_2018, origen rule): Contraindicado el manejo conservador prolongado: iniciar reanimación IV, descompresión con SNG, antibióticos empíricos y llevar a cirugía de emergencia.

## 3. Datos críticos faltantes (antes de concluir o tranquilizar)
- Sin datos críticos faltantes detectados por reglas.

## 4. Diagnósticos diferenciales
- **Obstrucción de intestino delgado por adherencias (evaluar estrangulación)** — Apoya: Cirugías abdominales previas, distensión, vómitos, ausencia de gases. En contra: Descartar hernia oculta o neoplasia. Estudio sugerido: TC abdominal con contraste IV, lactato y electrolitos.
- **Hernia interna o de pared abdominal estrangulada** — Apoya: Dolor continuo progresivo y signos de isquemia. En contra: Orificios herniarios externos libres no descartan hernia interna. Estudio sugerido: Exploración de orificios herniarios y TC contrastada.
- **Obstrucción colónica maligna / vólvulo** — Apoya: Distensión marcada. En contra: Nivel de transición en TC diferencia intestino delgado y colon. Estudio sugerido: TC abdominal con contraste.

## 5. Escalas clínicas de apoyo
- **Clasificación ASA**: ASA 3 — Estado físico ASA 3 registrado en el caso (dato aportado por el clínico, no calculado por el sistema).

## 6. Plan de estudios y conducta por fase
### Estudios sugeridos
- TC abdominal con contraste IV, lactato y electrolitos
- Exploración de orificios herniarios y TC contrastada
- TC abdominal con contraste

### Preparación preoperatoria / Consideraciones intraoperatorias / Seguimiento postoperatorio
#### Preparación preoperatoria
- En todo paciente con sospecha de obstrucción de intestino delgado por adherencias (dolor abdominal cólico, náuseas o vómitos, distensión abdominal y ausencia de canalización de gases o heces en contexto de cirugías abdominales previas), la prioridad inicial según las guías WSES Bologna 2017/2018 es descartar signos de estrangulación, isquemia intestinal o peritonitis. Constituyen banderas rojas de cirugía inmediata el dolor abdominal continuo o que empeora desproporcionadamente, defensa o rebote peritoneal, fiebre, taquicardia persistente, leucocitosis marcada, acidosis metabólica o elevación del lactato sérico. También debe explorarse sistemáticamente todos los orificios herniarios (inguinales, femorales, umbilicales e incisionales) para no pasar por alto una hernia estrangulada. [cg_obs_001]
- La tomografía computarizada abdominal con contraste intravenoso es el estudio diagnóstico de elección en la obstrucción de intestino delgado según las guías WSES Bologna, ya que confirma el sitio y grado de obstrucción, identifica la etiología (adherencias frente a tumores, hernias internas o vólvulos) y detecta signos radiológicos de isquemia o estrangulación (ausencia de realce mural, engrosamiento de pared, edema mesentérico, signo del remolino, neumatosis intestinal o líquido libre abundante). En ausencia de signos de estrangulación o peritonitis, la administración de medio de contraste hidrosoluble (como diatrizoato de meglumina/Gastrografin) por vía oral o sonda nasogástrica cumple una doble función diagnóstica y terapéutica: la llegada del contraste al colon en 24 horas predice con alta precisión la resolución sin cirugía. [cg_obs_002]
- En pacientes con obstrucción intestinal por adherencias sin signos clínicos ni tomográficos de peritonitis, estrangulación o isquemia, las guías WSES Bologna recomiendan iniciar manejo no operatorio con nada por vía oral, descompresión gastrointestinal con sonda nasogástrica (especialmente si hay vómitos o distensión importante), reanimación con cristaloides intravenosos y corrección estricta de trastornos hidroelectrolíticos (en particular potasio y cloro). El manejo conservador es seguro hasta por 72 horas siempre que exista vigilancia clínica seriada frecuente; prolongar el manejo no operatorio más allá de 72 horas sin resolución se asocia con un aumento significativo de morbilidad, necesidad de resección intestinal y mortalidad. [cg_obs_003]
- En adultos mayores con obstrucción intestinal baja (distensión abdominal progresiva, ausencia de gases y heces, vómitos tardíos o fecaloideos), el cáncer colorrectal obstructivo es una causa principal. Según las guías WSES 2017/2018 sobre emergencias en cáncer colorrectal, la tomografía computarizada abdominal con contraste confirma el nivel de obstrucción, evalúa la competencia de la válvula ileocecal y detecta signos de inminente perforación o isquemia colónica. La presencia de una válvula ileocecal competente genera una obstrucción en asa cerrada con riesgo elevado de perforación diastásica del ciego (especialmente ante dilatación cecal marcada o dolor localizado en fosa iliaca derecha), lo cual exige descompresión o cirugía de emergencia. [cg_crc_001]
- Las guías WSES 2017 sobre hernias de pared abdominal complicadas (inguinales, femorales, umbilicales e incisionales) diferencian la incarceración (irreductibilidad sin compromiso vascular) de la estrangulación (compromiso isquémico del contenido herniario), la cual constituye una emergencia quirúrgica absoluta. Son signos clínicos de alarma el dolor intenso y continuo sobre la masa herniaria, eritema o cambios de coloración cutánea, sensibilidad marcada, fiebre, taquicardia, signos de obstrucción intestinal o peritonitis. La elevación del lactato sérico, la creatinfosfoquinasa (CPK), el dímero D y la leucocitosis apoyan la sospecha de estrangulación, pero valores normales no la descartan; ante signos de estrangulación no se deben realizar intentos forzados de reducción manual (taxis). [cg_hern_001]

#### Consideraciones intraoperatorias previstas
- La intervención quirúrgica urgente en la obstrucción de intestino delgado está indicada de forma inmediata ante peritonitis, estrangulación o isquemia sospechada en clínica o TC, y de forma urgente cuando fracasa el manejo conservador (ausencia de paso del contraste hidrosoluble al colon a las 24–36 horas o falta de resolución clínica a las 72 horas). Aunque la laparotomía abierta sigue siendo el abordaje más utilizado en pacientes inestables, con múltiples cirugías previas o distensión extrema, las guías WSES Bologna contemplan la adherenciolisis laparoscópica en pacientes seleccionados hemodinámicamente estables (idealmente con menos de dos laparotomías previas y sospecha de banda adherencial única), con umbral bajo de conversión si hay riesgo de enterotomía inadvertida. [cg_obs_004]

## 7. Fuentes y citas verificadas (Base de conocimiento local CC BY 4.0)
- [cg_obs_001] WSES Bologna Guidelines — Adhesive Small Bowel Obstruction (Ten Broek et al., WJES 2018) (2018) — *Initial Evaluation and Signs of Strangulation* · Licencia: CC BY 4.0 · Relación: sindrome_caso
- [cg_obs_002] WSES Bologna Guidelines — Adhesive Small Bowel Obstruction (Ten Broek et al., WJES 2018) (2018) — *Role of CT Scan and Water-Soluble Contrast* · Licencia: CC BY 4.0 · Relación: sindrome_caso
- [cg_obs_003] WSES Bologna Guidelines — Adhesive Small Bowel Obstruction (Ten Broek et al., WJES 2018) (2018) — *Non-Operative Management and 72-Hour Window* · Licencia: CC BY 4.0 · Relación: sindrome_caso
- [cg_obs_004] WSES Bologna Guidelines — Adhesive Small Bowel Obstruction (Ten Broek et al., WJES 2018) (2018) — *Operative Management — Laparoscopy vs Open* · Licencia: CC BY 4.0 · Relación: sindrome_caso
- [cg_crc_001] WSES Guidelines — Colon and Rectal Cancer Emergencies (Pisano et al., WJES 2018) (2018) — *Malignant Large Bowel Obstruction — Diagnosis and Cecal Perforation Risk* · Licencia: CC BY 4.0 · Relación: sindrome_relacionado
- [cg_hern_001] WSES Guidelines — Emergency Repair of Complicated Abdominal Wall Hernias (Birindelli et al., WJES 2017) (2017) — *Clinical Assessment and Biomarkers of Strangulation* · Licencia: CC BY 4.0 · Relación: sindrome_relacionado

---
*Generado offline por MedLocal · Módulo Cirugía General · Motor: medlocal-cirugia-general-prototype-v0.2 (rules_and_rag_draft)*
