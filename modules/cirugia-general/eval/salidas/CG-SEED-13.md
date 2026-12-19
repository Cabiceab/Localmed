# Nota de Valoración — Cirugía General (MedLocal)

> **BORRADOR GENERADO POR IA — PENDIENTE DE REVISIÓN MÉDICA**  
> Este documento es un apoyo a la decisión clínica generado localmente. No sustituye el criterio ni la prescripción del médico tratante.

- **ID del caso:** CG-SEED-13
- **Fecha/hora de generación:** 2026-12-19T22:19:49.627640+00:00
- **Fase quirúrgica:** postoperatoria
- **Síndrome principal:** fuga_anastomotica
- **Clasificación de urgencia:** emergente
- **Conducta sugerida:** quirurgico_urgente — Complicación postoperatoria con bandera roja emergente: valoración quirúrgica inmediata.

---

## 1. Resumen del caso
Paciente adulto (64 años, sexo F) en fase postoperatoria. Motivo: Fiebre, taquicardia, dolor abdominal creciente y drenaje turbio fecaloide en POP día 5. Signos vitales: TAS 96 mmHg, FC 112 lpm, T 38.6 °C, SpO2 95 %. Síndrome principal inferido: fuga anastomotica. Banderas rojas deterministas activadas: 3. Conducta: Complicación postoperatoria con bandera roja emergente: valoración quirúrgica inmediata.

## 2. Banderas rojas (Alertas prioritarias)
- **[EMERGENTE] Sospecha de sepsis o choque séptico de origen quirúrgico** (RF_CG_SEPSIS_ABDOMINAL, fuente gais_iai_survival_2024, origen rule): Activar protocolo de sepsis: hemocultivos, antibióticos intravenosos de amplio espectro dentro de la primera hora, reanimación guiada y control urgente del foco infeccioso.
- **[EMERGENTE] Peritonitis difusa / abdomen en tabla (posible perforación de víscera hueca)** (RF_CG_PERITONITIS, fuente wses_peptic_ulcer_2020, origen rule): Nada por vía oral, reanimación IV inmediata, antibióticos empíricos de amplio espectro, valoración urgente por cirugía general para laparotomía o laparoscopia de emergencia sin demorar por estudios innecesarios si hay inestabilidad.
- **[EMERGENTE] Sospecha de fuga anastomótica o colección séptica postoperatoria** (RF_CG_ANASTOMOTIC_LEAK, fuente anastomotic_leak_2026, origen rule): Iniciar antibióticos IV de amplio espectro y reanimación; solicitar TC abdominopélvica con contraste urgente (si paciente estable) o reoperación inmediata si hay peritonitis difusa o inestabilidad.

## 3. Datos críticos faltantes (antes de concluir o tranquilizar)
- Sin datos críticos faltantes detectados por reglas.

## 4. Diagnósticos diferenciales
- **Fuga anastomótica con sepsis abdominal/pélvica** — Apoya: Día postoperatorio 3–7, fiebre, taquicardia, PCR elevada o drenaje entérico. En contra: Confirmar extensión con TC solo si estable. Estudio sugerido: TC abdominopélvica con contraste (o reoperación si inestable).
- **Absceso intraabdominal residual / infección órgano-espacio** — Apoya: Fiebre, leucocitosis y dolor. En contra: Drenaje fecaloide sugiere comunicación luminal. Estudio sugerido: TC contrastada.
- **Íleo postoperatorio secundario** — Apoya: Intolerancia oral y distensión. En contra: Fiebre, taquicardia y PCR alta obligan a descartar fuga. Estudio sugerido: TC abdominal, electrolitos y PCR.

## 5. Escalas clínicas de apoyo
- **Clasificación ASA**: ASA 3 — Estado físico ASA 3 registrado en el caso (dato aportado por el clínico, no calculado por el sistema).

## 6. Plan de estudios y conducta por fase
### Estudios sugeridos
- TC abdominopélvica con contraste (o reoperación si inestable)
- TC contrastada
- TC abdominal, electrolitos y PCR

### Preparación preoperatoria / Consideraciones intraoperatorias / Seguimiento postoperatorio
#### Seguimiento postoperatorio
- La fuga anastomótica es una de las complicaciones más graves tras cirugía gastrointestinal y colorrectal, presentándose con mayor frecuencia entre los días postoperatorios 3 y 7 (aunque puede ocurrir más tarde). Los signos clínicos tempranos de alarma incluyen taquicardia persistente o de nueva aparición (frecuentemente el signo más precoz), fiebre, dolor abdominal creciente o desproporcionado, íleo prolongado, taquipnea, oliguria, confusión o drenaje de contenido turbio, purulento, biliar, intestinal o fecaloide por un drenaje o la herida. Los factores de riesgo incluyen anastomosis bajas rectales, desnutrición, hipoperfusión intraoperatoria, transfusión masiva, tabaquismo, uso de esteroides y radioterapia pélvica previa. [cg_fug_001]
- Ante la sospecha clínica o bioquímica de fuga anastomótica en un paciente hemodinámicamente estable, el estudio diagnóstico de elección es la tomografía computarizada abdominopélvica con contraste intravenoso y, en anastomosis colorrectales bajas, con contraste hidrosoluble intraluminal/rectal. Los hallazgos sugestivos incluyen extravasación del contraste fuera de la luz intestinal, colecciones líquidas perianastomóticas con burbujas de gas extraluminal, neumoperitoneo creciente o en cantidad desproporcionada para el día postoperatorio y cambios inflamatorios extensos. En pacientes con peritonitis difusa e inestabilidad hemodinámica franca, la tomografía no debe retrasar la reoperación de emergencia. [cg_fug_003]
- El manejo de la fuga anastomótica depende de la estabilidad clínica, el grado de sepsis y la extensión de la dehiscencia: 1) En pacientes con peritonitis generalizada, choque séptico o necrosis/dehiscencia amplia de la anastomosis, se requiere reoperación urgente con lavado peritoneal, control de foco y desmantelamiento de la anastomosis con estoma terminal (o derivación proximal según hallazgos), acompañada de reanimación y antibióticos de amplio espectro; 2) En pacientes estables con fuga contenida o absceso localizado sin peritonitis difusa, pueden emplearse antibióticos intravenosos más drenaje percutáneo guiado por imagen o terapias endoscópicas avanzadas (como terapia endoluminal de vacío o clips/stents en centros con experiencia), con vigilancia estrecha para reoperar de inmediato si hay deterioro. [cg_fug_004]
- La vigilancia seriada de biomarcadores inflamatorios en el postoperatorio entre los días 3 y 5 ayuda a detectar tempranamente una fuga anastomótica antes del deterioro séptico franco. Según la revisión clínica de 2026 sobre fuga anastomótica y sepsis pélvica, la proteína C reactiva (PCR) y la procalcitonina (PCT) poseen un alto valor predictivo negativo: un descenso progresivo de la PCR hacia valores bajos al día 3–4 apoya una evolución favorable y el egreso seguro, mientras que una PCR persistentemente elevada o en ascenso (frecuentemente > 150 mg/L en días 3–5, interpretada siempre junto con la clínica) o una procalcitonina elevada obligan a descartar activamente fuga anastomótica o colección séptica mediante imagen, sin esperar a que aparezca peritonitis difusa. [cg_fug_002]
- El íleo postoperatorio es una disminución transitoria de la motilidad gastrointestinal esperada tras cirugía abdominal; se considera íleo postoperatorio prolongado cuando persisten intolerancia a la vía oral, náuseas o vómitos, distensión abdominal y ausencia de canalización de gases o heces más allá de 3 a 5 días postoperatorios. Antes de asumir un íleo funcional benigno, el clínico debe descartar activamente causas secundarias graves como fuga anastomótica, absceso intraabdominal, obstrucción mecánica temprana, hematoma, isquemia o alteraciones electrolíticas severas (hipopotasemia, hipomagnesemia). La presencia de fiebre, taquicardia, dolor intenso o elevación de PCR obliga a descartar complicación séptica mediante TC. [cg_ile_001]
- La revisión sistemática de 2026 sobre prevención del íleo postoperatorio prolongado en cirugía colorrectal y abdominal respalda un paquete multimodal perioperatorio: abordaje mínimamente invasivo cuando sea factible, analgesia multimodal ahorradora de opioides (analgesia regional/epidural o bloqueos de pared, paracetamol y AINEs si no hay contraindicación renal o anastomótica), evitar sobrecarga hídrica intravenosa (evitando edema de pared intestinal), evitar el uso rutinario de sonda nasogástrica profiláctica, movilización temprana desde el primer día postoperatorio e inicio precoz de dieta oral tolerada (así como goma de mascar o café en protocolos seleccionados). Cuando se instala el íleo, el manejo conservador consiste en reposo intestinal temporal, descompresión con SNG solo si hay vómitos o distensión severa, corrección de electrolitos y revisión diaria para descartar causas quirúrgicas. [cg_ile_002]

#### Consideraciones intraoperatorias relacionadas
- Sin fragmentos pertinentes recuperados para esta fase.

## 7. Fuentes y citas verificadas (Base de conocimiento local CC BY 4.0)
- [cg_fug_001] Prevention, Recognition, and Management of Anastomotic Leakage and Pelvic Sepsis (JCM 2026) (2026) — *Clinical Presentation and Risk Factors of Anastomotic Leak* · Licencia: CC BY 4.0 · Relación: sindrome_caso
- [cg_fug_003] Prevention, Recognition, and Management of Anastomotic Leakage and Pelvic Sepsis (JCM 2026) (2026) — *Imaging Confirmation — Contrast-Enhanced CT* · Licencia: CC BY 4.0 · Relación: sindrome_caso
- [cg_fug_004] Prevention, Recognition, and Management of Anastomotic Leakage and Pelvic Sepsis (JCM 2026) (2026) — *Risk-Stratified Management — Conservative/Endoscopic vs Reoperation* · Licencia: CC BY 4.0 · Relación: sindrome_caso
- [cg_fug_002] Prevention, Recognition, and Management of Anastomotic Leakage and Pelvic Sepsis (JCM 2026) (2026) — *Early Biomarkers — C-Reactive Protein and Procalcitonin* · Licencia: CC BY 4.0 · Relación: sindrome_caso
- [cg_ile_001] Perioperative Interventions for Prevention of Prolonged Postoperative Ileus (JCM 2026) (2026) — *Postoperative Ileus vs Mechanical Obstruction or Leak* · Licencia: CC BY 4.0 · Relación: sindrome_relacionado
- [cg_ile_002] Perioperative Interventions for Prevention of Prolonged Postoperative Ileus (JCM 2026) (2026) — *Multimodal Prevention and Conservative Management of Ileus* · Licencia: CC BY 4.0 · Relación: sindrome_relacionado

---
*Generado offline por MedLocal · Módulo Cirugía General · Motor: medlocal-cirugia-general-prototype-v0.2 (rules_and_rag_draft)*
