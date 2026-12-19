# Nota de Valoración — Cirugía General (MedLocal)

> **BORRADOR GENERADO POR IA — PENDIENTE DE REVISIÓN MÉDICA**  
> Este documento es un apoyo a la decisión clínica generado localmente. No sustituye el criterio ni la prescripción del médico tratante.

- **ID del caso:** CG-SEED-17
- **Fecha/hora de generación:** 2026-12-19T22:19:49.778063+00:00
- **Fase quirúrgica:** intraoperatoria
- **Síndrome principal:** sangrado_intraoperatorio
- **Clasificación de urgencia:** emergente
- **Conducta sugerida:** quirurgico_urgente — Fase intraoperatoria: aplicar la lista de verificación y las consideraciones técnicas citadas; decisión del equipo quirúrgico.

---

## 1. Resumen del caso
Paciente adulto (63 años, sexo M) en fase intraoperatoria. Motivo: Sangrado activo desde el triángulo de Calot durante colecistectomía laparoscópica con caída de presión arterial. Signos vitales: TAS 84 mmHg, FC 118 lpm, T 36.2 °C, SpO2 99 %. Síndrome principal inferido: sangrado intraoperatorio. Banderas rojas deterministas activadas: 2. Conducta: Fase intraoperatoria: aplicar la lista de verificación y las consideraciones técnicas citadas; decisión del equipo quirúrgico.

## 2. Banderas rojas (Alertas prioritarias)
- **[EMERGENTE] Inestabilidad hemodinámica o choque** (RF_CG_HEMO_SHOCK, fuente eras_el_part1_2021, origen rule): Activar reanimación hemodinámica inmediata (accesos venosos de grueso calibre, cristaloides balanceados guiados por respuesta, monitorización estrecha, hemotipificación) y valoración quirúrgica/UCI emergente para control rápido de foco o sangrado.
- **[EMERGENTE] Sangrado intraoperatorio con inestabilidad hemodinámica** (RF_CG_INTRAOP_BLEEDING, fuente wses_cesena_laparoscopy_2023, origen rule): Control hemostático inmediato, avisar a anestesia para reanimación y hemoderivados; si el abordaje es laparoscópico, considerar conversión a cirugía abierta (Cesena 2023: la laparotomía es obligatoria como abordaje inicial en choque hemorrágico) y control de daños si hay deterioro fisiológico grave (WSES úlcera sangrante 2020).

## 3. Datos críticos faltantes (antes de concluir o tranquilizar)
- Sin datos críticos faltantes detectados por reglas.

## 4. Diagnósticos diferenciales
- **Sangrado intraoperatorio de origen quirúrgico (vaso o lecho)** — Apoya: Sangrado activo en el campo, inestabilidad. En contra: Descartar coagulopatía. Estudio sugerido: Control hemostático, hemoglobina, coagulación y comunicación con anestesia.
- **Lesión vascular asociada (p. ej., arteria hepática derecha en colecistectomía)** — Apoya: Sangrado en el hilio hepático o triángulo hepatocístico. En contra: Sangrado de lecho superficial. Estudio sugerido: Identificar origen antes de clipar a ciegas; considerar conversión.
- **Coagulopatía / efecto de anticoagulantes** — Apoya: Anticoagulación, sangrado difuso. En contra: Sangrado localizado de un vaso. Estudio sugerido: Pruebas de coagulación y revisión de medicamentos.

## 5. Escalas clínicas de apoyo
- **Clasificación ASA**: ASA 3 — Estado físico ASA 3 registrado en el caso (dato aportado por el clínico, no calculado por el sistema).

## 6. Plan de estudios y conducta por fase
### Estudios sugeridos
- Control hemostático, hemoglobina, coagulación y comunicación con anestesia
- Identificar origen antes de clipar a ciegas; considerar conversión
- Pruebas de coagulación y revisión de medicamentos

### Preparación preoperatoria / Consideraciones intraoperatorias / Seguimiento postoperatorio
#### Consideraciones intraoperatorias
- Las guías WSES Cesena 2023 señalan que, cuando se intenta la laparoscopia en cirugía de urgencia, las causas principales de conversión son el deterioro de las condiciones clínicas, la visualización anatómica poco clara, la perforación intestinal y el sangrado. En pacientes inestables con choque séptico por peritonitis o con choque hemorrágico por sangrado abdominal, la laparotomía abierta como abordaje inicial sigue siendo obligatoria. En pacientes inestables seleccionados, la cirugía de control de daños con laparotomías escalonadas se sugiere para facilitar el control de la sepsis grave. [cg_lap_003]
- En la colecistectomía por colecistitis aguda, cuando la identificación anatómica es difícil y el riesgo de lesión iatrogénica es alto, la guía WSES 2020 recomienda la colecistectomía subtotal, laparoscópica o abierta, como alternativa cuando no se logra la visión crítica de seguridad. La guía también recomienda convertir de laparoscopia a cirugía abierta ante inflamación local severa, adherencias, sangrado desde el triángulo de Calot o sospecha de lesión de vía biliar. Con experiencia disponible en colecistectomía difícil, la conversión no se considera un fracaso sino una opción válida de seguridad. [cg_cole_006]
- Cuando la inflamación severa, la fibrosis (como en síndrome de Mirizzi o colecistitis gangrenosa) o las variantes anatómicas impiden alcanzar la Visión Crítica de Seguridad durante una colecistectomía laparoscópica, la guía WSES recomienda detener la disección agresiva del hilio y aplicar una estrategia de rescate (bail-out) antes de provocar una lesión biliar o vascular mayor. Las opciones válidas incluyen la colecistectomía subtotal (fenestrada o reconstituyente), el abordaje fondo-cístico (top-down) con extrema precaución respecto a la arteria hepática derecha, la colocación de drenaje/colecistostomía o la conversión a cirugía abierta, recordando que la conversión por sí sola no garantiza la claridad anatómica si persiste el bloqueo inflamatorio. [cg_bdi_002]
- La implementación estructurada de la lista de verificación de seguridad quirúrgica divide el proceso intraoperatorio en tres momentos críticos obligatorios: 1) Entrada (Sign In, antes de la inducción anestésica): confirmar identidad del paciente, sitio y procedimiento, consentimiento informado, marcación del sitio cuando aplica, alergias conocidas, riesgo de vía aérea difícil y riesgo de pérdida sanguínea significativa con accesos y hemoderivados previstos; 2) Pausa quirúrgica (Time Out, antes de la incisión cutánea): presentación del equipo, confirmación verbal de paciente, sitio y procedimiento, verificación de administración de profilaxis antibiótica en los últimos 60 minutos, revisión de eventos críticos previstos por cirugía, anestesia y enfermería, y disponibilidad de imágenes esenciales; 3) Salida (Sign Out, antes de salir del quirófano): confirmación del procedimiento realizado, recuento completo de gasas, compresas e instrumental, etiquetado correcto de muestras anatomopatológicas y plan de recuperación postoperatoria. [cg_seg_001]
- Para reducir la infección del sitio operatorio en cirugía abdominal, la guía WSES 2020 recomienda: preparar la piel con una solución antiséptica de base alcohólica (preferiblemente gluconato de clorhexidina en alcohol frente a povidona yodada acuosa, respetando el tiempo de secado para evitar riesgo de ignición con electrocauterio); evitar el rasurado con cuchilla y realizar recorte eléctrico únicamente si el vello interfiere con la incisión; utilizar protectores de borde de herida (especialmente de doble anillo) en cirugía gastrointestinal limpio-contaminada, contaminada o sucia; y cambiar guantes e instrumental antes del cierre de la pared abdominal tras procedimientos contaminados. [cg_iso_002]

#### Plan postoperatorio derivado
- Sin fragmentos pertinentes recuperados para esta fase.

## 7. Fuentes y citas verificadas (Base de conocimiento local CC BY 4.0)
- [cg_lap_003] WSES Cesena Guidelines — Laparoscopic-First Approach to Emergencies and Trauma (Sermonesi et al., WJES 2023) (2023) — *Cesena guidelines — Hemodynamic instability, conversion and open approach* · Licencia: CC BY 4.0 · Relación: sindrome_caso
- [cg_cole_006] WSES Updated Guidelines — Acute Calculous Cholecystitis (Pisano et al., WJES 2020) (2020) — *Section 3: Difficult gallbladder and conversion (recommendations 3.4 and 3.5)* · Licencia: CC BY 4.0 · Relación: sindrome_relacionado
- [cg_bdi_002] WSES Guidelines — Detection and Management of Bile Duct Injury (de'Angelis et al., WJES 2021) (2021) — *Q1 & Q2: Difficult Gallbladder and Bail-Out Procedures* · Licencia: CC BY 4.0 · Relación: sindrome_relacionado
- [cg_seg_001] Adherence to the WHO Surgical Safety Checklist (Patient Saf Surg 2019) (2019) — *Three Phases of the Surgical Safety Checklist* · Licencia: CC BY 4.0 · Relación: perioperatorio_general
- [cg_iso_002] WSES Position Paper — Intraoperative Surgical Site Infection Control and Prevention (De Simone et al., WJES 2020) (2020) — *Skin Antisepsis, Hair Removal and Wound Protectors* · Licencia: CC BY 4.0 · Relación: perioperatorio_general

---
*Generado offline por MedLocal · Módulo Cirugía General · Motor: medlocal-cirugia-general-prototype-v0.2 (rules_and_rag_draft)*
