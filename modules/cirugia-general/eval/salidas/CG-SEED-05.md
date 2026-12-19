# Nota de Valoración — Cirugía General (MedLocal)

> **BORRADOR GENERADO POR IA — PENDIENTE DE REVISIÓN MÉDICA**  
> Este documento es un apoyo a la decisión clínica generado localmente. No sustituye el criterio ni la prescripción del médico tratante.

- **ID del caso:** CG-SEED-05
- **Fecha/hora de generación:** 2026-12-19T22:19:49.281454+00:00
- **Fase quirúrgica:** preoperatoria
- **Síndrome principal:** ulcera_peptica_perforada
- **Clasificación de urgencia:** emergente
- **Conducta sugerida:** quirurgico_urgente — Bandera roja emergente: valoración quirúrgica inmediata.

---

## 1. Resumen del caso
Paciente adulto (58 años, sexo M) en fase preoperatoria. Motivo: Dolor epigástrico súbito en puñalada con abdomen rígido. Signos vitales: TAS 102 mmHg, FC 114 lpm, T 37.8 °C, SpO2 96 %. Síndrome principal inferido: ulcera peptica perforada. Banderas rojas deterministas activadas: 2. Conducta: Bandera roja emergente: valoración quirúrgica inmediata.

## 2. Banderas rojas (Alertas prioritarias)
- **[EMERGENTE] Sospecha de sepsis o choque séptico de origen quirúrgico** (RF_CG_SEPSIS_ABDOMINAL, fuente gais_iai_survival_2024, origen rule): Activar protocolo de sepsis: hemocultivos, antibióticos intravenosos de amplio espectro dentro de la primera hora, reanimación guiada y control urgente del foco infeccioso.
- **[EMERGENTE] Peritonitis difusa / abdomen en tabla (posible perforación de víscera hueca)** (RF_CG_PERITONITIS, fuente wses_peptic_ulcer_2020, origen rule): Nada por vía oral, reanimación IV inmediata, antibióticos empíricos de amplio espectro, valoración urgente por cirugía general para laparotomía o laparoscopia de emergencia sin demorar por estudios innecesarios si hay inestabilidad.

## 3. Datos críticos faltantes (antes de concluir o tranquilizar)
- **imagenes.estudios** (modulo): El estudio 'TC abdominal' está en estado 'draft' (no validado por médico): confirmar hallazgos antes de decisiones definitivas.

## 4. Diagnósticos diferenciales
- **Úlcera péptica perforada** — Apoya: Dolor epigástrico súbito, uso de AINEs, abdomen en tabla o neumoperitoneo. En contra: Confirmar sitio anatómico en TC o cirugía. Estudio sugerido: TC abdominal urgente (sin demorar cirugía si inestable).
- **Perforación de otra víscera hueca (diverticulitis, apendicitis perforada)** — Apoya: Peritonitis generalizada y aire libre. En contra: Inicio epigástrico súbito favorece tracto digestivo superior. Estudio sugerido: TC abdominal contrastada si estable.
- **Pancreatitis aguda grave / isquemia mesentérica** — Apoya: Dolor abdominal severo con taquicardia. En contra: Neumoperitoneo orienta a perforación. Estudio sugerido: Lipasa, lactato y angiotomografía si duda.

## 5. Escalas clínicas de apoyo
- **Clasificación ASA**: ASA 3 — Estado físico ASA 3 registrado en el caso (dato aportado por el clínico, no calculado por el sistema).

## 6. Plan de estudios y conducta por fase
### Estudios sugeridos
- TC abdominal urgente (sin demorar cirugía si inestable)
- TC abdominal contrastada si estable
- Lipasa, lactato y angiotomografía si duda

### Preparación preoperatoria / Consideraciones intraoperatorias / Seguimiento postoperatorio
#### Preparación preoperatoria
- La úlcera péptica perforada (UPP) se presenta clásicamente con dolor epigástrico súbito, intenso y de inicio agudo que progresa rápidamente a peritonitis difusa con abdomen en tabla, defensa involuntaria y taquicardia. Constituye una emergencia quirúrgica en la que cada hora de retraso hacia la cirugía incrementa la mortalidad. La guía WSES 2020 recomienda estratificar precozmente el riesgo de mortalidad mediante escalas validadas como la puntuación de Boey (que evalúa choque preoperatorio, comorbilidad médica mayor y duración de la perforación > 24 horas) o el puntaje PULP, útiles para identificar pacientes de alto riesgo que requieren reanimación intensiva inmediata y acceso prioritario a quirófano y UCI. [cg_upp_001]
- Antes de la intervención en la úlcera péptica perforada, la guía WSES 2020 enfatiza iniciar de inmediato la reanimación con fluidos cristaloides para corregir hipovolemia y choque, suspender vía oral, colocar sonda nasogástrica de descompresión, iniciar inhibidores de la bomba de protones intravenosos y administrar antibióticos empíricos de amplio espectro con cobertura para gramnegativos, grampositivos y anaerobios desde la primera hora en casos de sepsis. La adición de terapia antifúngica empírica no se indica de forma rutinaria en pacientes inmunocompetentes estables, pero debe considerarse en pacientes de alto riesgo (choque séptico, inmunosupresión, perforación tardía > 24 h, edad avanzada o exposición previa a antibióticos/esteroides). [cg_upp_003]
- En pacientes con sospecha de perforación de víscera hueca por úlcera péptica, la guía WSES 2020 recomienda la tomografía computarizada abdominal como el estudio diagnóstico de mayor sensibilidad y especificidad para detectar neumoperitoneo (incluso pequeñas burbujas de aire libre), líquido libre peritoneal y localizar el sitio probable de perforación. Si no se dispone de tomografía de forma inmediata, una radiografía de tórax o abdomen en bipedestación/decúbito lateral puede demostrar aire subdiafragmático, pero un resultado negativo no excluye la perforación. En pacientes con peritonitis franca e inestabilidad hemodinámica grave, los estudios de imagen no deben retrasar la reanimación ni la laparotomía de emergencia. [cg_upp_002]
- Las guías ERAS 2021 para laparotomía de urgencia (Parte 1) recomiendan realizar una estratificación formal y documentada del riesgo de mortalidad antes de ingresar al quirófano en todo adulto candidato a cirugía abdominal mayor de emergencia, utilizando herramientas validadas (como la escala NELA, P-POSSUM o el estado físico ASA junto con la evaluación clínica del equipo). Identificar pacientes de alto riesgo (por ejemplo, riesgo de mortalidad estimado >= 5–10 %) permite activar la presencia directa de cirujano y anestesiólogo especialistas con experiencia, planificar monitorización invasiva, reservar cama en unidad de cuidados intensivos (UCI) y alinear objetivos de cuidado con el paciente y la familia. [cg_pre_001]
- En pacientes con abdomen agudo candidato a laparotomía de urgencia, la guía ERAS Parte 1 (2021) recomienda acceso prioritario a tomografía computarizada con reporte rápido cuando la estabilidad lo permita, sin demorar la reanimación ni la cirugía en pacientes inestables. La optimización preoperatoria incluye corrección temprana de la hipovolemia y trastornos hidroelectrolíticos (especialmente potasio y magnesio), medición de lactato sérico y gases arteriales, monitorización de diuresis, reserva oportuna de hemoderivados en caso de anemia o hemorragia, y prevención de hipotermia desde urgencias. La reanimación no debe prolongarse de forma indefinida cuando la causa del choque es un foco séptico o hemorrágico que solo se controla en quirófano. [cg_pre_002]

#### Consideraciones intraoperatorias previstas
- En la úlcera péptica perforada, la cirugía urgente es el estándar de tratamiento (el manejo no operatorio solo es excepcional en pacientes estrictamente seleccionados, estables, sin peritonitis difusa y con perforación sellada demostrada por estudio con contraste hidrosoluble). La guía WSES 2020 recomienda el abordaje laparoscópico en pacientes hemodinámicamente estables cuando existe experiencia quirúrgica; en pacientes en choque séptico o con inestabilidad hemodinámica se prefiere la laparotomía abierta rápida. Para perforaciones pequeñas (< 2 cm), la técnica recomendada es el cierre primario con o sin parche de epiplón (parche de Graham). En perforaciones gástricas, se deben tomar biopsias del borde de la úlcera para descartar malignidad. El lavado peritoneal se dirige a retirar residuos alimentarios y contaminación purulenta. [cg_upp_004]

## 7. Fuentes y citas verificadas (Base de conocimiento local CC BY 4.0)
- [cg_upp_001] WSES Guidelines — Perforated and Bleeding Peptic Ulcer (Tarasconi et al., WJES 2020) (2020) — *Perforated Peptic Ulcer — Diagnosis and Risk Stratification* · Licencia: CC BY 4.0 · Relación: sindrome_caso
- [cg_upp_003] WSES Guidelines — Perforated and Bleeding Peptic Ulcer (Tarasconi et al., WJES 2020) (2020) — *Preoperative Resuscitation and Antimicrobial Therapy* · Licencia: CC BY 4.0 · Relación: sindrome_caso
- [cg_upp_002] WSES Guidelines — Perforated and Bleeding Peptic Ulcer (Tarasconi et al., WJES 2020) (2020) — *Imaging in Suspected Perforated Peptic Ulcer* · Licencia: CC BY 4.0 · Relación: sindrome_caso
- [cg_upp_004] WSES Guidelines — Perforated and Bleeding Peptic Ulcer (Tarasconi et al., WJES 2020) (2020) — *Surgical Treatment of Perforated Peptic Ulcer* · Licencia: CC BY 4.0 · Relación: sindrome_caso
- [cg_pre_001] ERAS Society Recommendations — Emergency Laparotomy Part 1: Preoperative Care (Peden et al., World J Surg 2021) (2021) — *Rapid Risk Assessment and Mortality Scoring* · Licencia: CC BY 4.0 · Relación: perioperatorio_general
- [cg_pre_002] ERAS Society Recommendations — Emergency Laparotomy Part 1: Preoperative Care (Peden et al., World J Surg 2021) (2021) — *Rapid Diagnosis, CT Access and Physiological Resuscitation* · Licencia: CC BY 4.0 · Relación: perioperatorio_general

---
*Generado offline por MedLocal · Módulo Cirugía General · Motor: medlocal-cirugia-general-prototype-v0.2 (rules_and_rag_draft)*
