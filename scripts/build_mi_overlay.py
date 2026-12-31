#!/usr/bin/env python3
"""Genera el overlay de Medicina Interna, escalas, fuentes RAG y viñetas.

Síntesis original en español. Pendiente de revisión médica.
No copia texto literal de guías con derechos de autor.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OVERLAY = ROOT / "knowledge-base" / "clinical" / "overlays" / "medicina-interna.json"
SCALES = ROOT / "modules" / "medicina-interna" / "scales"
SOURCES = ROOT / "knowledge-base" / "sources" / "medicina-interna"
EVAL = ROOT / "knowledge-base" / "clinical" / "eval_vignettes_medicina_interna.json"
CATALOG = SOURCES / "transversal" / "fuentes-medicina-interna-2026.md"

SRC = {
    "esc_hf_2026": {"nombre": "2026 ESC Guidelines for the management of heart failure", "organizacion": "ESC", "anio": 2026, "url": "https://academic.oup.com/eurheartj/article/47/38/5346/8766302", "licencia": "Referencia bibliográfica (síntesis original)", "version": "publicado 2026-08-28"},
    "esc_af_2024": {"nombre": "2024 ESC Guidelines for the management of atrial fibrillation", "organizacion": "ESC / EACTS", "anio": 2024, "url": "https://academic.oup.com/eurheartj/article/45/36/3314/7738779", "licencia": "Referencia bibliográfica (síntesis original)", "version": "Eur Heart J 2024;45:3314-3414"},
    "esc_htn_2024": {"nombre": "2024 ESC Guidelines for the management of elevated blood pressure and hypertension", "organizacion": "ESC", "anio": 2024, "url": "https://academic.oup.com/eurheartj/article/45/38/3912/7741010", "licencia": "Referencia bibliográfica (síntesis original)", "version": "Eur Heart J 2024"},
    "esc_acs_2023": {"nombre": "2023 ESC Guidelines for the management of acute coronary syndromes", "organizacion": "ESC", "anio": 2023, "url": "https://academic.oup.com/eurheartj/article/44/38/3720/7243210", "licencia": "Referencia bibliográfica (síntesis original)", "version": "Eur Heart J 2023;44:3720-3826"},
    "esc_pe_2019": {"nombre": "2019 ESC Guidelines for the diagnosis and management of acute pulmonary embolism", "organizacion": "ESC / ERS", "anio": 2019, "url": "https://academic.oup.com/eurheartj/article/41/4/543/5556136", "licencia": "Referencia bibliográfica (síntesis original)", "version": "sigue siendo la guía ESC de TEP vigente al verificar en 2026"},
    "gold_2026": {"nombre": "Global Strategy for Prevention, Diagnosis and Management of COPD: 2026 Report", "organizacion": "GOLD", "anio": 2026, "url": "https://goldcopd.org/2026-gold-report-and-pocket-guide/", "licencia": "Referencia bibliográfica (síntesis original)", "version": "2026 Report"},
    "gina_2026": {"nombre": "Global Strategy for Asthma Management and Prevention, 2026", "organizacion": "GINA", "anio": 2026, "url": "https://ginasthma.org/2026-gina-strategy-report/", "licencia": "Referencia bibliográfica (síntesis original)", "version": "actualizado mayo 2026"},
    "ada_2026": {"nombre": "Standards of Care in Diabetes—2026, secciones 6 y 16", "organizacion": "American Diabetes Association", "anio": 2026, "url": "https://diabetesjournals.org/care/article/49/Supplement_1/S132/163927/6-Glycemic-Goals-Hypoglycemia-and-Hyperglycemic", "licencia": "Referencia bibliográfica (síntesis original)", "version": "Diabetes Care 2026;49(Suppl 1)"},
    "kdigo_ckd_2024": {"nombre": "KDIGO 2024 Clinical Practice Guideline for the Evaluation and Management of Chronic Kidney Disease", "organizacion": "KDIGO", "anio": 2024, "url": "https://kdigo.org/wp-content/uploads/2024/03/KDIGO-2024-CKD-Guideline.pdf", "licencia": "Referencia bibliográfica (síntesis original)", "version": "Kidney International 2024;105(4S)"},
    "kdigo_aki_2012": {"nombre": "KDIGO Clinical Practice Guideline for Acute Kidney Injury", "organizacion": "KDIGO", "anio": 2012, "url": "https://kdigo.org/guidelines/acute-kidney-injury/", "licencia": "Referencia bibliográfica (síntesis original)", "version": "guía publicada vigente; el borrador AKI/AKD 2026-2027 no estaba publicado como versión final al 2026-12-29"},
    "ssc_2021": {"nombre": "Surviving Sepsis Campaign: International Guidelines for Management of Sepsis and Septic Shock 2021", "organizacion": "SCCM / ESICM", "anio": 2021, "url": "https://www.sccm.org/clinical-resources/guidelines/guidelines/surviving-sepsis-guidelines-2021", "licencia": "Referencia bibliográfica (síntesis original)", "version": "Crit Care Med 2021;49:e1063-e1143"},
    "ats_cap_2025": {"nombre": "Diagnosis and Management of Community-acquired Pneumonia: ATS Clinical Practice Guideline", "organizacion": "ATS", "anio": 2025, "url": "https://academic.oup.com/ajrccm/article/212/1/24/8435770", "licencia": "Referencia bibliográfica (síntesis original)", "version": "publicado 2025-07-18; IDSA no endorsó el documento completo"},
    "who_arbo_2025": {"nombre": "WHO guidelines for clinical management of arboviral diseases: dengue, chikungunya, Zika and yellow fever", "organizacion": "OMS", "anio": 2025, "url": "https://www.who.int/publications/i/item/9789240111110", "licencia": "Documento público OMS (síntesis original)", "version": "4 julio 2025"},
    "paho_dengue_uci_2025": {"nombre": "Directrices para el manejo del dengue grave en unidades de cuidados intensivos", "organizacion": "OPS", "anio": 2025, "url": "https://www.paho.org/es/documentos/directrices-para-manejo-dengue-grave-unidades-cuidados-intensivos", "licencia": "Documento público OPS (síntesis original)", "version": "septiembre 2025"},
    "minsalud_dengue": {"nombre": "Guía para la atención clínica integral del paciente con dengue", "organizacion": "MinSalud Colombia", "anio": 2010, "url": "https://www.minsalud.gov.co/Documentos%20y%20Publicaciones/Gu%C3%ADa%20para%20la%20atenci%C3%B3n%20cl%C3%ADnica%20integral%20del%20paciente%20con%20dengue.pdf", "licencia": "Documento público gubernamental Colombia (síntesis original)", "version": "guía clínica; el año exacto de esta edición debe confirmarse en revisión médica"},
    "minsalud_dengue_2019": {"nombre": "Algoritmo de diagnóstico y tratamiento de dengue", "organizacion": "MinSalud Colombia", "anio": 2019, "url": "https://www.minsalud.gov.co/sites/rid/Lists/BibliotecaDigital/RIDE/VS/PP/ET/dengue-algoritmo-clinico-2019.pdf", "licencia": "Documento público gubernamental Colombia (síntesis original)", "version": "2019"},
    "ins_dengue_2024": {"nombre": "Protocolo de Vigilancia en Salud Pública de Dengue, versión 7", "organizacion": "Instituto Nacional de Salud de Colombia", "anio": 2024, "url": "https://www.ins.gov.co/buscador-eventos/Lineamientos/Pro_Dengue.pdf", "licencia": "Documento público gubernamental Colombia (síntesis original)", "version": "15 julio 2024"},
    "who_malaria_2024": {"nombre": "WHO guidelines for malaria, 30 November 2024", "organizacion": "OMS", "anio": 2024, "url": "https://www.who.int/publications/i/item/guidelines-for-malaria", "licencia": "Documento público OMS (síntesis original)", "version": "30 noviembre 2024"},
    "ins_malaria_2024": {"nombre": "Protocolo de Vigilancia en Salud Pública de Malaria, versión 6", "organizacion": "Instituto Nacional de Salud de Colombia", "anio": 2024, "url": "https://doi.org/10.33610/flcl8388", "licencia": "Documento público gubernamental Colombia (síntesis original)", "version": "19 abril 2024"},
    "ins_lepto_2024": {"nombre": "Protocolo de Vigilancia en Salud Pública de Leptospirosis, versión 6", "organizacion": "Instituto Nacional de Salud de Colombia", "anio": 2024, "url": "https://www.ins.gov.co/buscador-eventos/Lineamientos/Pro_Leptospirosis%202024.pdf", "licencia": "Documento público gubernamental Colombia (síntesis original)", "version": "9 julio 2024"},
    "who_tb_2022": {"nombre": "WHO consolidated guidelines on tuberculosis. Module 4: treatment. Drug-susceptible tuberculosis treatment", "organizacion": "OMS", "anio": 2022, "url": "https://www.who.int/publications/i/item/9789240048126", "licencia": "Documento público OMS (síntesis original)", "version": "módulo 4, 2022"},
    "aasld_alf_2022": {"nombre": "Management of Acute Liver Failure: Update 2022", "organizacion": "AASLD", "anio": 2022, "url": "https://www.aasld.org/practice-guidelines/management-acute-liver-failure", "licencia": "Referencia bibliográfica (síntesis original)", "version": "actualización 2022"},
    "acg_panc_2024": {"nombre": "American College of Gastroenterology Guidelines: Management of Acute Pancreatitis", "organizacion": "ACG", "anio": 2024, "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC13221274/", "licencia": "Referencia bibliográfica (síntesis original)", "version": "Am J Gastroenterol 2024;119:419-437"},
    "paho_chagas_2026": {"nombre": "Guía para el diagnóstico y el tratamiento de la enfermedad de Chagas. Segunda edición", "organizacion": "OPS", "anio": 2026, "url": "https://www.paho.org/es/documentos/guia-para-diagnostico-tratamiento-enfermedad-chagas-segunda-edicion", "licencia": "Documento público OPS (síntesis original)", "version": "publicada 18 septiembre 2026"},
    "who_chagas": {"nombre": "Chagas disease fact sheet", "organizacion": "OMS", "anio": 2026, "url": "https://www.who.int/news-room/fact-sheets/detail/chagas-disease-(american-trypanosomiasis)", "licencia": "Documento público OMS (síntesis original)", "version": "actualizada 8 abril 2026"},
}


def S(*keys):
    return [{k: SRC[key][k] for k in ("nombre", "organizacion", "anio", "url", "licencia")} for key in keys]


def D(id_, name, kind, base, supports, against=None, reasoning="", test=""):
    return {
        "id": id_,
        "name": name,
        "kind": kind,
        "base": base,
        "supports": [{"finding": a, "weight": b, "reason": c} for a, b, c in supports],
        "against": [{"finding": a, "weight": b, "reason": c} for a, b, c in (against or [])],
        "reasoning": reasoning or name,
        "suggested_test": test or "Anamnesis, examen y estudios según el nivel de atención.",
    }


def RF(id_, label, findings, reason, action, severity="alta"):
    return {"id": id_, "label": label, "findings": findings, "reason": reason, "action": action, "severity": severity, "match": "any"}


def SC(id_, reason, when=None):
    return {"id": id_, "reason": reason, "when": when or ["siempre"], "modules": ["medicina-interna"]}


def C(**kwargs):
    kwargs.setdefault("modules", ["medicina-interna"])
    kwargs.setdefault("fields", [])
    kwargs.setdefault("questions", [])
    kwargs.setdefault("scales", [])
    kwargs.setdefault("red_flags", [])
    kwargs.setdefault("management", {})
    kwargs.setdefault("sources", [])
    return kwargs


COMPLAINTS = [
    C(id="hipoglucemia", label="Hipoglucemia", synonyms=["hipoglucemia", "azucar baja", "glucosa baja", "glucometria baja"],
      differentials=[
          D("hipo_tx", "Hipoglucemia por tratamiento", "common", 5.0, [("hipoglucemia_clinica", 2.5, "Glucosa baja referida"), ("hipoglucemia", 2.0, "Glucometría baja"), ("insulina", 1.4, "Usa insulina"), ("sudoracion_hipo", 1.2, "Síntomas adrenérgicos")], reasoning="La hipoglucemia en persona con diabetes suele deberse a insulina o secretagogos, ayuno o enfermedad aguda.", test="Glucometría capilar inmediata."),
          D("hipo_sepsis", "Hipoglucemia asociada a enfermedad grave", "cant_miss", 2.4, [("fiebre", 1.2, "Fiebre"), ("shock", 1.6, "Hipoperfusión"), ("alteracion_conciencia", 1.2, "Compromiso de conciencia")], reasoning="Sepsis, insuficiencia hepática o suprarrenal pueden causar hipoglucemia.", test="Signos vitales, foco infeccioso y función hepática si hay recursos."),
          D("hipo_alcohol", "Hipoglucemia asociada a alcohol", "common", 2.0, [("alcohol", 1.8, "Consumo de alcohol"), ("ayuno", 0.4, "Ayuno")], reasoning="El alcohol inhibe la gluconeogénesis.", test="Glucometría y estado de conciencia."),
      ],
      red_flags=[RF("RF-HIPO-GRAVE", "Hipoglucemia grave", ["hipoglucemia", "alteracion_conciencia", "convulsion"], "Glucosa baja con compromiso neurológico.", "Corregir de inmediato y no retrasar el traslado.", "critica")],
      scales=[SC("glasgow_coma", "Glasgow si hay compromiso de conciencia.", ["alteracion_conciencia"])],
      questions=["¿Usa insulina o sulfonilurea?", "¿Comió?", "¿Hay convulsión o pérdida de conciencia?"],
      management={"now": ["Mida glucometría. Si está consciente y puede tragar, dé carbohidrato de absorción rápida y repita a los 15 minutos.", "Si no puede tragar o hay convulsión, use glucosa intravenosa si está disponible o glucagón según protocolo local, y remita."], "level1": ["En primer nivel, priorice glucosa oral o intravenosa disponible y traslado si no se recupera."], "refer": ["Remita si no recupera conciencia, si la hipoglucemia recurre o si usa insulina de acción prolongada o sulfonilurea."], "workup_basic": ["Glucometría seriada", "Estado de conciencia"], "workup_lab": ["Glucosa plasmática", "Función renal si hay sulfonilurea"]},
      sources=S("ada_2026")),
    C(id="lesion_renal_aguda", label="Lesión renal aguda", synonyms=["orina poco", "falla renal", "lesion renal", "creatinina alta", "casi no orina"],
      differentials=[
          D("lra_pre", "LRA prerrenal", "common", 4.2, [("deshidratacion", 1.6, "Deshidratación"), ("vomito", 1.0, "Pérdidas"), ("diarrea", 1.0, "Pérdidas"), ("hipotension", 1.4, "Hipoperfusión")], reasoning="Hipovolemia, sepsis o bajo gasto reducen la perfusión renal.", test="Estado de volumen, creatinina y diuresis."),
          D("lra_obstructiva", "LRA obstructiva", "cant_miss", 2.6, [("oliguria_lra", 1.4, "Oliguria o anuria"), ("masa", 0.6, "Globo vesical")], reasoning="La obstrucción urinaria es reversible si se descomprime a tiempo.", test="Globo vesical, tacto o ecografía si está disponible."),
          D("lra_intrinseca", "LRA intrínseca", "common", 2.8, [("aines", 1.2, "AINEs"), ("shock", 1.2, "Necrosis tubular tras hipoperfusión"), ("hematuria", 0.8, "Sedimento activo")], reasoning="Necrosis tubular, nefritis o tóxicos.", test="Creatinina seriada, uroanálisis y potasio."),
          D("lra_hiperk", "Hiperpotasemia asociada a LRA", "cant_miss", 2.2, [("hiperkalemia_clinica", 2.0, "Potasio alto"), ("debilidad_muscular", 1.0, "Debilidad")], reasoning="La hiperpotasemia es la complicación inmediata más peligrosa.", test="Potasio y ECG."),
      ],
      red_flags=[RF("RF-LRA-K", "Hiperpotasemia o anuria", ["hiperkalemia_clinica", "oliguria_lra", "cambios_ecg_k"], "Riesgo de arritmia o necesidad de diálisis.", "ECG, estabilizar potasio si hay cambios y remitir.", "critica")],
      scales=[SC("kdigo_aki", "Estadio KDIGO si hay creatinina basal o diuresis.", ["oliguria", "creatinina_alta"]), SC("ckd_epi_2021", "TFGe solo si la creatinina está estable; no usar en LRA aguda.", ["creatinina_alta"])],
      questions=["¿Cuánto orina?", "¿Hubo vómito, diarrea, AINEs o contraste?", "¿Hay dificultad para orinar?"],
      management={"now": ["Mida presión, diuresis y busque globo vesical.", "Suspenda AINEs, IECA o ARA II si hay hipoperfusión, y corrija el volumen con cristaloides si está depleto y no hay edema pulmonar."], "level1": ["En primer nivel, hidrate si hay pérdidas, suspenda nefrotóxicos y remita si no orina o hay signos de hiperpotasemia."], "refer": ["Remita ante anuria, sobrecarga, hiperpotasemia, acidosis o creatinina en ascenso."], "workup_basic": ["Diuresis", "Presión arterial", "Globo vesical"], "workup_lab": ["Creatinina", "Potasio", "Uroanálisis"], "workup_imaging": ["Ecografía renal y de vías urinarias si se sospecha obstrucción"]},
      sources=S("kdigo_aki_2012", "kdigo_ckd_2024")),
    C(id="hiponatremia", label="Hiponatremia", synonyms=["sodio bajo", "hiponatremia"],
      differentials=[
          D("hna_hipo", "Hiponatremia hipovolémica", "common", 3.6, [("vomito", 1.2, "Pérdidas"), ("diarrea", 1.2, "Pérdidas"), ("deshidratacion", 1.4, "Depleción")], reasoning="Pérdidas digestivas o renales con reposición hipotónica.", test="Sodio, estado de volumen y sodio urinario si hay laboratorio."),
          D("hna_siadh", "Hiponatremia euvolémica, incluido SIADH", "common", 3.0, [("hiponatremia_clinica", 1.4, "Sodio bajo sin edema ni deshidratación clara")], reasoning="SIADH, hipotiroidismo o cortisol bajo.", test="Osmolaridad, TSH y cortisol según disponibilidad."),
          D("hna_grave", "Hiponatremia sintomática grave", "cant_miss", 2.8, [("convulsion", 2.0, "Convulsión"), ("alteracion_conciencia", 1.6, "Compromiso de conciencia")], reasoning="Sodio bajo con síntomas neurológicos es emergencia.", test="Sodio urgente y vigilancia neurológica."),
      ],
      red_flags=[RF("RF-HNA-NEURO", "Hiponatremia con convulsión o coma", ["convulsion", "alteracion_conciencia"], "Riesgo de edema cerebral.", "No corregir a ciegas en exceso; estabilizar y remitir a un nivel con sodio seriado.", "critica")],
      scales=[SC("corrected_sodium", "Corrija el sodio si la glucosa está alta.", ["hiperglucemia"])],
      questions=["¿Hay vómito, diarrea o diurético?", "¿Hay convulsión o confusión?", "¿La glucosa está alta?"],
      management={"now": ["Busque síntomas neurológicos. Si hay convulsión o coma, es emergencia y requiere sodio y corrección controlada en un nivel con laboratorio.", "No restrinja agua ni dé suero hipertónico sin conocer el sodio y la causa."], "refer": ["Remita si hay síntomas neurológicos, sodio muy bajo o imposibilidad de medir electrolitos."], "workup_lab": ["Sodio, glucosa, creatinina"], "workup_basic": ["Estado de volumen", "Medicamentos"]},
      sources=S("kdigo_ckd_2024")),
    C(id="hiperpotasemia", label="Hiperpotasemia", synonyms=["potasio alto", "hiperkalemia", "hiperpotasemia"],
      differentials=[
          D("hk_renal", "Hiperpotasemia por falla renal", "common", 4.0, [("hiperkalemia_clinica", 2.0, "Potasio alto"), ("oliguria_lra", 1.4, "Oliguria"), ("creatinina_alta", 1.2, "Falla renal")], reasoning="La excreción renal de potasio cae en LRA o ERC avanzada.", test="Potasio, creatinina y ECG."),
          D("hk_farmaco", "Hiperpotasemia por fármacos", "common", 2.6, [("ieca", 1.2, "IECA o ARA II"), ("aines", 0.8, "AINEs")], reasoning="IECA, ARA II, ahorradores de potasio y AINEs.", test="Revisar medicamentos y repetir potasio."),
          D("hk_ecg", "Hiperpotasemia con cambios electrocardiográficos", "cant_miss", 3.2, [("cambios_ecg_k", 2.4, "Ondas T picudas o QRS ancho"), ("debilidad_muscular", 1.2, "Debilidad")], reasoning="Los cambios en el ECG indican riesgo de arritmia.", test="ECG inmediato."),
      ],
      red_flags=[RF("RF-HK-ECG", "Hiperpotasemia con cambios en el ECG o debilidad", ["cambios_ecg_k", "debilidad_muscular"], "Riesgo de paro.", "Calcio intravenoso si hay cambios en el ECG, medidas de desplazamiento y remisión.", "critica")],
      scales=[SC("kdigo_aki", "Busque LRA como causa.", ["oliguria"])],
      questions=["¿Hay falla renal u oliguria?", "¿Toma IECA, espironolactona o AINEs?", "¿Hay debilidad o palpitaciones?"],
      management={"now": ["Haga ECG. Si hay QRS ancho u ondas T picudas, el calcio intravenoso estabiliza la membrana mientras se traslada.", "Suspenda potasio, IECA, ARA II y ahorradores de potasio."], "level1": ["En primer nivel, ECG si está disponible, suspender fármacos y remitir. No demore el traslado por falta de laboratorio."], "refer": ["Remita todo potasio alto con síntomas, cambios en el ECG u oliguria."], "workup_lab": ["Potasio", "Creatinina", "Glucosa"], "workup_basic": ["ECG"]},
      sources=S("kdigo_aki_2012")),
    C(id="sospecha_dengue", label="Sospecha de dengue", synonyms=["sospecha de dengue", "dengue con signos de alarma", "dengue grave"],
      differentials=[
          D("dengue_sin", "Dengue sin signos de alarma", "common", 4.4, [("dengue_contexto", 1.8, "Contexto epidemiológico"), ("dolor_retroocular", 1.4, "Dolor retroocular"), ("mialgias", 1.2, "Mialgias"), ("fiebre", 1.0, "Fiebre")], against=[("dengue_alarma", 1.5, "Hay signos de alarma")], reasoning="Fiebre en zona endémica con cefalea, dolor retroocular, mialgias o exantema.", test="Hemograma seriado y prueba según día de enfermedad y protocolo local."),
          D("dengue_alarma", "Dengue con signos de alarma", "cant_miss", 3.6, [("dengue_alarma", 2.2, "Dolor abdominal, vómito persistente o sangrado"), ("vomito_persistente", 1.4, "Vómito persistente"), ("sangrado_mucosas", 1.4, "Sangrado de mucosas")], reasoning="Los signos de alarma aparecen cerca de la caída de la fiebre y obligan a observación.", test="Hematocrito y plaquetas seriados."),
          D("dengue_grave", "Dengue grave", "cant_miss", 2.8, [("shock", 2.0, "Choque"), ("sangrado_activo", 1.6, "Sangrado grave"), ("alteracion_conciencia", 1.2, "Compromiso de órgano")], reasoning="Choque por extravasación, sangrado grave o daño grave de órgano.", test="Perfusión, hematocrito y remisión inmediata."),
          D("dengue_malaria", "Malaria u otra fiebre tropical", "cant_miss", 2.0, [("malaria_clinica", 1.6, "Sospecha de malaria"), ("viaje_malaria", 1.2, "Zona de malaria")], reasoning="En Colombia, malaria y leptospirosis entran en el diferencial de la fiebre tropical.", test="Gota gruesa o prueba rápida donde haya transmisión."),
      ],
      red_flags=[RF("RF-DENGUE-ALARMA", "Signos de alarma de dengue", ["dengue_alarma", "vomito_persistente", "sangrado_mucosas", "shock"], "Riesgo de extravasación o choque.", "No dar AINE ni aspirina. Hidratar y remitir si hay alarma o no tolera vía oral.", "critica")],
      scales=[],
      questions=["¿Vive o viajó a zona de dengue?", "¿Hay dolor abdominal, vómito persistente o sangrado?", "¿Bajó la fiebre y empeoró?"],
      management={"now": ["Indique líquidos orales y paracetamol. No use AINE, aspirina, esteroides ni antibióticos de rutina.", "Busque signos de alarma, sobre todo al caer la fiebre."], "level1": ["En primer nivel, grupo sin alarma y sin riesgo puede vigilarse en casa con signos de alarma explicados. Con alarma, inicie cristaloide y remita."], "refer": ["Remita dengue con signos de alarma, dengue grave, embarazo, adulto mayor o quien no tolera la vía oral."], "workup_basic": ["Signos vitales", "Torniquete no sustituye el hemograma"], "workup_lab": ["Hemograma con hematocrito y plaquetas"]},
      sources=S("who_arbo_2025", "minsalud_dengue_2019", "ins_dengue_2024", "paho_dengue_uci_2025")),
    C(id="sospecha_malaria", label="Sospecha de malaria", synonyms=["sospecha de malaria", "paludismo", "gota gruesa"],
      differentials=[
          D("malaria_no_complicada", "Malaria no complicada", "common", 4.2, [("malaria_clinica", 2.0, "Sospecha de malaria"), ("fiebre", 1.2, "Fiebre"), ("viaje_malaria", 1.4, "Zona endémica"), ("escalofrios", 0.6, "Escalofríos")], reasoning="Fiebre en zona de transmisión requiere prueba parasitológica antes o al tiempo del tratamiento, sin retrasar el manejo si la sospecha es alta y no hay prueba inmediata.", test="Gota gruesa o prueba rápida."),
          D("malaria_grave", "Malaria grave", "cant_miss", 3.4, [("alteracion_conciencia", 1.8, "Compromiso de conciencia"), ("ictericia", 1.2, "Ictericia"), ("oliguria_lra", 1.2, "Oliguria"), ("shock", 1.4, "Choque"), ("convulsion", 1.4, "Convulsión")], reasoning="Malaria cerebral, anemia grave, falla renal, ictericia, choque o dificultad respiratoria.", test="Prueba parasitológica y remisión para artesunato parenteral."),
          D("malaria_dengue", "Dengue", "common", 2.2, [("dengue_contexto", 1.2, "Contexto de dengue"), ("dolor_retroocular", 1.0, "Dolor retroocular")], reasoning="Puede coexistir o confundirse con malaria.", test="Hemograma y prueba de malaria."),
      ],
      red_flags=[RF("RF-MALARIA-GRAVE", "Malaria grave", ["alteracion_conciencia", "convulsion", "shock", "oliguria_lra", "ictericia"], "Riesgo vital.", "Dosis pre-remisión si el protocolo local la tiene y traslado inmediato.", "critica")],
      questions=["¿Estuvo en zona de malaria?", "¿Hay ictericia, orina oscura, convulsión o confusión?"],
      management={"now": ["Solicite gota gruesa o prueba rápida. No espere el resultado para remitir si hay signos de gravedad.", "La malaria grave se trata con artesunato intravenoso o intramuscular según la guía OMS vigente."], "level1": ["En primer nivel, tome la muestra, dé tratamiento pre-remisión si el protocolo lo indica y traslade."], "refer": ["Remita malaria grave, embarazada, niño pequeño o quien no tolera la vía oral."], "workup_lab": ["Gota gruesa o prueba rápida", "Hemoglobina", "Glucosa"]},
      sources=S("who_malaria_2024", "ins_malaria_2024")),
    C(id="sospecha_leptospirosis", label="Sospecha de leptospirosis", synonyms=["sospecha de leptospirosis", "leptospirosis"],
      differentials=[
          D("lepto", "Leptospirosis", "common", 4.0, [("leptospira_clinica", 2.0, "Exposición a agua o roedores"), ("fiebre", 1.2, "Fiebre"), ("dolor_gemelos", 1.4, "Dolor de pantorrillas"), ("conjuntivitis_lepto", 1.0, "Ojos rojos")], reasoning="Fiebre, mialgias intensas, cefalea y exposición a agua contaminada.", test="Hemograma, creatinina, bilirrubina y notificación."),
          D("lepto_weil", "Leptospirosis grave, síndrome de Weil", "cant_miss", 3.2, [("ictericia", 1.6, "Ictericia"), ("oliguria_lra", 1.4, "Falla renal"), ("hemoptisis", 1.6, "Hemorragia pulmonar"), ("shock", 1.2, "Choque")], reasoning="Ictericia, falla renal y hemorragia pulmonar.", test="Función renal, hepática y remisión."),
          D("lepto_dengue", "Dengue", "common", 2.4, [("dengue_contexto", 1.2, "Dengue"), ("dolor_retroocular", 1.0, "Dolor retroocular")], reasoning="El dengue comparte fiebre y mialgias; el dolor de pantorrillas y la exposición hídrica orientan a leptospira.", test="Hemograma y contexto."),
      ],
      red_flags=[RF("RF-LEPTO-GRAVE", "Leptospirosis con ictericia, oliguria o hemoptisis", ["ictericia", "oliguria_lra", "hemoptisis", "shock"], "Forma grave.", "Antibiótico según protocolo local y remisión.", "critica")],
      questions=["¿Hubo inundación, alcantarilla o contacto con animales?", "¿Hay dolor de pantorrillas, ojos rojos, ictericia o poca orina?"],
      management={"now": ["Sospeche leptospirosis ante fiebre y exposición. Inicie antibiótico según el protocolo institucional si la sospecha es alta, sin esperar serología.", "Busque ictericia, oliguria, disnea o hemoptisis."], "refer": ["Remita formas graves o si no hay laboratorio para vigilar riñón e hígado."], "workup_lab": ["Creatinina", "Bilirrubina", "Hemograma"]},
      sources=S("ins_lepto_2024")),
    C(id="enfermedad_chagas", label="Enfermedad de Chagas", synonyms=["enfermedad de chagas", "chagas", "signo de romana"],
      differentials=[
          D("chagas_agudo", "Chagas agudo", "common", 3.6, [("chagas_clinica", 2.0, "Contexto de Chagas"), ("romaña", 1.8, "Signo de Romaña"), ("fiebre", 1.0, "Fiebre")], reasoning="Fase aguda tras picadura de triatomino o transmisión oral; el signo de Romaña es orientador.", test="Frotis o prueba parasitológica en fase aguda y notificación."),
          D("chagas_cronico", "Cardiopatía o megaórgano por Chagas crónico", "cant_miss", 3.0, [("cardiopatia_chagas", 1.6, "Falla cardíaca o bloqueo"), ("disfagia_chagas", 1.4, "Disfagia"), ("palpitaciones", 1.0, "Palpitaciones")], reasoning="La fase crónica puede causar miocardiopatía, bloqueos, megaesófago o megacolon.", test="ECG y ecocardiografía según disponibilidad."),
          D("chagas_ic", "Insuficiencia cardíaca de otra causa", "common", 2.0, [("disnea", 1.0, "Disnea"), ("edema", 1.0, "Edema")], reasoning="La falla cardíaca no siempre es Chagas.", test="ECG y evaluación de causa."),
      ],
      red_flags=[RF("RF-CHAGAS-CARD", "Chagas con síncope, bloqueo o falla cardíaca", ["sincope", "disnea", "dolor_toracico"], "Riesgo de arritmia o muerte súbita.", "ECG y remisión.", "alta")],
      scales=[SC("nyha", "NYHA solo si ya hay insuficiencia cardíaca crónica.", ["antecedente_ic"])],
      questions=["¿Vive en casa de bareque o vio pitos?", "¿Hay hinchazón de un párpado, palpitaciones, desmayo o dificultad para tragar?"],
      management={"now": ["Haga ECG si hay palpitaciones, síncope o disnea.", "Benznidazol o nifurtimox son los antiparasitarios. La OPS 2026 sugiere un esquema de 30 días; guías previas y CDC describen cursos de 60 días. Confirme el esquema del programa nacional antes de prescribir.", "No use antiparasitario en embarazo ni en falla hepática o renal grave."], "refer": ["Remita Chagas agudo, síncope, bloqueo o falla cardíaca."], "workup_basic": ["ECG"], "workup_lab": ["Pruebas parasitológicas o serología según la fase"]},
      sources=S("paho_chagas_2026", "who_chagas")),
    C(id="sospecha_tuberculosis", label="Sospecha de tuberculosis", synonyms=["sospecha de tuberculosis", "tos de un mes", "baciloscopia"],
      differentials=[
          D("tb_pulmonar", "Tuberculosis pulmonar", "common", 4.2, [("tos_cronica_tb", 2.0, "Tos prolongada"), ("sudoracion_nocturna", 1.4, "Sudoración nocturna"), ("perdida_peso", 1.4, "Pérdida de peso"), ("contacto_tb", 1.2, "Contacto")], reasoning="Tos de más de 2 a 3 semanas, fiebre, sudoración nocturna y pérdida de peso.", test="Prueba molecular rápida y baciloscopia según el programa."),
          D("tb_vih", "Tuberculosis asociada a VIH", "cant_miss", 2.8, [("vih", 1.8, "VIH"), ("tos", 1.0, "Tos"), ("fiebre", 0.8, "Fiebre")], reasoning="En VIH la TB puede ser paucisintomática o extrapulmonar.", test="Prueba molecular y prueba de VIH."),
          D("tb_cancer", "Cáncer de pulmón u otra enfermedad crónica", "cant_miss", 2.0, [("tabaquismo", 1.2, "Tabaquismo"), ("hemoptisis", 1.0, "Hemoptisis"), ("perdida_peso", 1.0, "Pérdida de peso")], reasoning="La hemoptisis y la pérdida de peso también obligan a descartar neoplasia.", test="Radiografía y estudio de esputo."),
      ],
      red_flags=[RF("RF-TB-GRAVE", "Tuberculosis con hemoptisis, disnea o VIH", ["hemoptisis", "disnea", "vih"], "Puede haber enfermedad extensa o coinfección.", "Aislamiento respiratorio y remisión.", "alta")],
      questions=["¿Cuánto tiempo lleva la tos?", "¿Hay sudoración nocturna, pérdida de peso o contacto?", "¿Tiene VIH?"],
      management={"now": ["Toda tos de más de 2 a 3 semanas requiere estudio de TB. Use mascarilla y ventilación.", "Ofrezca prueba de VIH."], "refer": ["Remita si hay dificultad respiratoria, hemoptisis o no puede tomarse la muestra."], "workup_lab": ["Prueba molecular o baciloscopia", "Prueba de VIH"], "workup_imaging": ["Radiografía de tórax"]},
      sources=S("who_tb_2022")),
    C(id="vih_sintomatico", label="VIH sintomático", synonyms=["vih sintomatico", "sospecha de vih", "sida"],
      differentials=[
          D("vih_agudo", "Infección aguda o crónica por VIH", "common", 3.4, [("vih_clinica", 1.8, "Contexto de VIH"), ("fiebre", 1.0, "Fiebre"), ("perdida_peso", 1.2, "Pérdida de peso"), ("candidiasis_oral", 1.4, "Candidiasis oral")], reasoning="Fiebre, pérdida de peso, candidiasis, diarrea crónica o adenopatías.", test="Prueba de VIH con consejería."),
          D("vih_pjp", "Neumonía por Pneumocystis", "cant_miss", 3.0, [("neumonia_pjp", 2.0, "Tos seca y disnea en VIH"), ("disnea", 1.2, "Disnea"), ("hipoxia", 1.2, "Hipoxemia")], reasoning="Tos seca, disnea e hipoxemia en inmunosupresión.", test="SpO2, radiografía y remisión."),
          D("vih_tb", "Tuberculosis", "cant_miss", 2.8, [("tos_cronica_tb", 1.6, "Tos prolongada"), ("sudoracion_nocturna", 1.2, "Sudoración nocturna")], reasoning="La TB es la coinfección más importante.", test="Prueba molecular de TB."),
          D("vih_cripto", "Meningitis criptocócica", "cant_miss", 2.4, [("cefalea", 1.4, "Cefalea"), ("fiebre", 1.0, "Fiebre"), ("alteracion_conciencia", 1.2, "Confusión")], reasoning="Cefalea subaguda en VIH avanzado.", test="Punción lumbar donde sea segura y esté disponible."),
      ],
      red_flags=[RF("RF-VIH-GRAVE", "VIH con disnea, cefalea intensa o confusión", ["disnea", "cefalea", "alteracion_conciencia", "hipoxia"], "Infección oportunista grave.", "Oxígeno si hay hipoxemia y remisión.", "critica")],
      questions=["¿Hay pérdida de peso, diarrea, tos o candidiasis?", "¿Hay cefalea o confusión?"],
      management={"now": ["Ofrezca prueba de VIH. Busque TB en toda persona con VIH y tos, fiebre, sudoración o pérdida de peso.", "No retrase el oxígeno ni la remisión si hay disnea."], "refer": ["Remita sospecha de infección oportunista grave."], "workup_lab": ["Prueba de VIH", "Estudio de TB si hay síntomas"]},
      sources=S("who_tb_2022")),
    C(id="neutropenia_febril", label="Neutropenia febril", synonyms=["neutropenia febril", "fiebre y quimioterapia", "neutropenia"],
      differentials=[
          D("nf", "Neutropenia febril", "cant_miss", 5.0, [("neutropenia_fiebre", 2.4, "Fiebre en neutropenia o quimioterapia"), ("fiebre", 1.4, "Fiebre"), ("cancer", 1.0, "Cáncer")], reasoning="Fiebre en neutropenia es emergencia infecciosa aunque el foco no sea evidente.", test="Hemocultivos si no retrasan el antibiótico y hemograma."),
          D("nf_sepsis", "Sepsis en neutropenia", "cant_miss", 3.2, [("shock", 2.0, "Choque"), ("hipotension", 1.6, "Hipotensión")], reasoning="Puede progresar rápido a choque.", test="Signos vitales y lactato si está disponible."),
      ],
      red_flags=[RF("RF-NF", "Fiebre en neutropenia", ["fiebre", "neutropenia_fiebre"], "Riesgo de sepsis.", "Antibiótico de amplio espectro lo antes posible y remisión.", "critica")],
      scales=[SC("qsofa", "qSOFA no descarta sepsis en neutropenia; úselo solo como apoyo.", ["fiebre"]), SC("news2", "NEWS2 para deterioro.", ["fiebre"])],
      questions=["¿Recibió quimioterapia en las últimas semanas?", "¿Hay foco: boca, piel, catéter, orina o pulmón?"],
      management={"now": ["Tome cultivos si no retrasan el tratamiento. Inicie antibiótico antipseudomónico según protocolo y remita.", "No espere el hemograma para actuar si la sospecha es alta y el paciente está grave."], "level1": ["En primer nivel, estabilice, primera dosis si el protocolo local lo permite y traslado inmediato."], "refer": ["Toda neutropenia febril se remite a un nivel con hemograma, cultivos y antibiótico hospitalario."], "workup_lab": ["Hemograma", "Hemocultivos"]},
      sources=S("ssc_2021")),
    C(id="sangrado_plaquetario", label="Sangrado o plaquetas bajas", synonyms=["plaquetas bajas", "trombocitopenia", "sangrado de encias", "moretones"],
      differentials=[
          D("pt_inmune", "Trombocitopenia inmune", "common", 3.2, [("plaquetas_bajas", 1.6, "Plaquetas bajas"), ("sangrado_piel", 1.4, "Petequias o equimosis")], reasoning="Sangrado mucocutáneo con plaquetas bajas aisladas.", test="Hemograma y frotis."),
          D("pt_dengue", "Dengue u otra infección", "cant_miss", 3.0, [("fiebre", 1.4, "Fiebre"), ("dengue_contexto", 1.4, "Dengue")], reasoning="El dengue baja las plaquetas; el sangrado y la extravasación cambian el manejo.", test="Hemograma seriado."),
          D("pt_medula", "Falla medular o leucemia", "cant_miss", 2.6, [("anemia", 1.2, "Anemia"), ("fiebre", 1.0, "Fiebre"), ("sangrado_espontaneo", 1.2, "Sangrado")], reasoning="Bicitopenia o pancitopenia.", test="Hemograma completo y frotis."),
          D("pt_cid", "Coagulación intravascular diseminada", "cant_miss", 2.2, [("shock", 1.4, "Choque"), ("sangrado_activo", 1.4, "Sangrado"), ("petequias", 1.0, "Petequias")], reasoning="Sepsis o complicación obstétrica.", test="Plaquetas, tiempos y fibrinógeno si hay laboratorio."),
      ],
      red_flags=[RF("RF-SANGRADO", "Sangrado activo o plaquetas muy bajas con fiebre", ["sangrado_activo", "fiebre", "shock"], "Riesgo vital.", "Estabilizar y remitir.", "critica")],
      questions=["¿Hay fiebre, dengue o medicamentos nuevos?", "¿El sangrado es de mucosas o hay moretones espontáneos?"],
      management={"now": ["Cuantifique el sangrado y busque fiebre. Evite inyecciones intramusculares y AINE.", "Si hay dengue, siga el algoritmo de dengue y no transfunda plaquetas de rutina."], "refer": ["Remita sangrado activo, sospecha de leucemia o plaquetas muy bajas."], "workup_lab": ["Hemograma", "Frotis"]},
      sources=S("who_arbo_2025", "minsalud_dengue_2019")),
    C(id="crisis_tiroidea", label="Crisis tiroidea", synonyms=["crisis tiroidea", "tormenta tiroidea", "tirotoxicosis"],
      differentials=[
          D("tormenta", "Tormenta tiroidea", "cant_miss", 4.2, [("tirotoxicosis", 2.0, "Tirotoxicosis"), ("fiebre", 1.4, "Fiebre"), ("taquicardia", 1.4, "Taquicardia"), ("alteracion_conciencia", 1.4, "Agitación o confusión")], reasoning="Fiebre, taquicardia, falla cardíaca o delirium en hipertiroidismo.", test="TSH y T4 libre cuando sea posible; el tratamiento no debe esperar si el cuadro es típico y grave."),
          D("tiro_fa", "Fibrilación auricular por hipertiroidismo", "common", 2.8, [("fa_clinica", 1.6, "Pulso irregular"), ("palpitaciones", 1.2, "Palpitaciones")], reasoning="El hipertiroidismo precipita fibrilación auricular.", test="ECG."),
          D("sepsis_tiro", "Sepsis", "cant_miss", 2.2, [("fiebre", 1.2, "Fiebre"), ("shock", 1.4, "Choque")], reasoning="La sepsis puede imitar o precipitar tormenta tiroidea.", test="Foco infeccioso."),
      ],
      red_flags=[RF("RF-TIROIDES", "Tormenta tiroidea", ["fiebre", "taquicardia", "alteracion_conciencia"], "Emergencia endocrina.", "Betabloqueo si no hay contraindicación, antitiroideo según protocolo y UCI.", "critica")],
      scales=[SC("news2", "NEWS2 si hay deterioro.", ["fiebre"])],
      questions=["¿Tiene hipertiroidismo o dejó el antitiroideo?", "¿Hay fiebre, agitación o falla cardíaca?"],
      management={"now": ["Soporte ABC, enfríe y trate el precipitante. El betabloqueador se usa si no hay falla cardíaca descompensada ni broncoespasmo grave.", "Remita a un nivel con antitiroideos, yodo y cuidado intensivo."], "refer": ["Toda sospecha de tormenta tiroidea se remite."], "workup_lab": ["TSH", "T4 libre"], "workup_basic": ["ECG", "Temperatura"]},
      sources=S("esc_af_2024")),
    C(id="crisis_suprarrenal", label="Crisis suprarrenal", synonyms=["crisis suprarrenal", "insuficiencia suprarrenal"],
      differentials=[
          D("csr", "Crisis suprarrenal", "cant_miss", 4.4, [("suprarrenal", 2.2, "Suspensión de corticoide o insuficiencia conocida"), ("hipotension", 1.6, "Hipotensión"), ("vomito", 1.0, "Vómito"), ("dolor_abdominal", 0.8, "Dolor abdominal")], reasoning="Choque refractario, dolor abdominal, vómito e hiponatremia tras suspender esteroides o en estrés.", test="Glucosa, sodio, potasio y cortisol si no retrasa el tratamiento."),
          D("csr_sepsis", "Choque séptico", "cant_miss", 2.6, [("fiebre", 1.4, "Fiebre"), ("shock", 1.4, "Choque")], reasoning="La sepsis puede coexistir y precipitar la crisis.", test="Foco y lactato."),
      ],
      red_flags=[RF("RF-CSR", "Crisis suprarrenal", ["hipotension", "suprarrenal"], "Choque por déficit de cortisol.", "Hidrocortisona y cristaloides sin esperar el cortisol.", "critica")],
      questions=["¿Tomaba corticoides y los suspendió?", "¿Hay vómito, dolor abdominal o hipoglucemia?"],
      management={"now": ["Si la sospecha es alta, administre hidrocortisona y cristaloide, corrija glucosa y remita.", "No suspenda de golpe un corticoide crónico."], "refer": ["Toda crisis suprarrenal se remite."], "workup_lab": ["Sodio", "Potasio", "Glucosa"]},
      sources=S("ssc_2021")),
    C(id="pancreatitis_aguda", label="Pancreatitis aguda", synonyms=["pancreatitis", "dolor en banda", "lipasa alta"],
      differentials=[
          D("panc", "Pancreatitis aguda", "common", 4.4, [("pancreatitis_clinica", 2.0, "Sospecha de pancreatitis"), ("dolor_banda", 1.6, "Dolor en banda"), ("vomito", 1.0, "Vómito"), ("alcohol", 1.0, "Alcohol")], reasoning="Dolor epigástrico intenso irradiado a la espalda, con vómito.", test="Lipasa y criterios de Atlanta: dolor típico, enzimas ≥ 3 veces el límite y/o imagen."),
          D("panc_biliar", "Pancreatitis biliar", "common", 2.8, [("dolor_hipocondrio", 1.2, "Dolor en hipocondrio"), ("ictericia", 1.0, "Ictericia")], reasoning="Litiasis biliar.", test="Ecografía y bilirrubinas."),
          D("panc_sca", "Síndrome coronario", "cant_miss", 2.0, [("dolor_toracico", 1.2, "Dolor torácico"), ("diaforesis", 1.0, "Diaforesis")], reasoning="El dolor epigástrico puede ser isquemia.", test="ECG."),
      ],
      red_flags=[RF("RF-PANC", "Pancreatitis con hipotensión, disnea o ictericia febril", ["hipotension", "disnea", "ictericia", "fiebre"], "Puede haber necrosis, colangitis o falla orgánica.", "Cristaloides, analgesia y remisión.", "alta")],
      scales=[SC("bisap", "BISAP si hay datos de laboratorio.", ["dolor_abdominal"])],
      questions=["¿El dolor va a la espalda?", "¿Hubo alcohol o cálculos?", "¿Hay fiebre o ictericia?"],
      management={"now": ["La guía ACG 2024 sugiere reanimación moderadamente agresiva, preferir lactato de Ringer y reiniciar vía oral temprana en pancreatitis leve si la tolera.", "No use antibiótico profiláctico. La CPRE temprana se reserva para colangitis, no para toda pancreatitis biliar.", "Haga ECG si el dolor es epigástrico."], "refer": ["Remita pancreatitis con signos de gravedad, colangitis o imposibilidad de hidratar."], "workup_lab": ["Lipasa", "Hemograma", "Creatinina", "Triglicéridos si no hay litiasis ni alcohol"], "workup_imaging": ["Ecografía abdominal para buscar causa biliar"]},
      sources=S("acg_panc_2024", "esc_acs_2023")),
    C(id="encefalopatia_hepatica", label="Encefalopatía hepática", synonyms=["encefalopatia hepatica", "asterixis", "confusion y cirrosis"],
      differentials=[
          D("eh", "Encefalopatía hepática", "common", 4.2, [("encefalopatia_hep", 2.0, "Cirrosis y confusión"), ("asterixis", 1.8, "Asterixis"), ("cirrosis_conocida", 1.4, "Cirrosis")], reasoning="Cambio del estado mental en hepatopatía, a menudo precipitado por infección, sangrado, estreñimiento o fármacos.", test="Buscar precipitante: infección, sangrado, electrolitos."),
          D("eh_hda", "Sangrado digestivo como precipitante", "cant_miss", 2.8, [("melena", 1.6, "Melena"), ("hematemesis", 1.6, "Hematemesis")], reasoning="El sangrado precipita encefalopatía.", test="Hemoglobina y remisión."),
          D("eh_neuro", "Evento neurológico", "cant_miss", 2.0, [("deficit_focal", 1.8, "Déficit focal")], reasoning="Un déficit focal no se explica solo por encefalopatía.", test="Glucosa y evaluación neurológica."),
      ],
      red_flags=[RF("RF-EH", "Encefalopatía con sangrado, fiebre o coma", ["melena", "hematemesis", "fiebre", "alteracion_conciencia"], "Precipitante grave.", "Proteger vía aérea y remitir.", "critica")],
      scales=[SC("child_pugh", "Child-Pugh si hay laboratorios de hepatopatía crónica.", ["ictericia"]), SC("meld_na", "MELD-Na si hay laboratorios completos.", ["ictericia"]), SC("glasgow_coma", "Glasgow si hay coma.", ["alteracion_conciencia"])],
      questions=["¿Tiene cirrosis?", "¿Hubo sangrado, infección, estreñimiento o sedantes?"],
      management={"now": ["Mida glucosa. Busque sangrado, infección y fármacos.", "La lactulosa es el tratamiento de primera línea si puede tragar y no hay íleo; titule a deposiciones blandas."], "refer": ["Remita encefalopatía grado alto, sangrado o sospecha de peritonitis bacteriana."], "workup_lab": ["Glucosa", "Electrolitos", "Hemograma"]},
      sources=S("aasld_alf_2022")),
    C(id="delirium_anciano", label="Delirium en adulto mayor", synonyms=["delirium", "confusion aguda", "adulto mayor confundido"],
      differentials=[
          D("delirium", "Delirium", "common", 4.2, [("delirium_anciano", 2.0, "Cambio agudo de atención"), ("anciano", 1.2, "Adulto mayor"), ("infeccion_urinaria_anciano", 1.0, "Posible infección")], reasoning="Inicio agudo, curso fluctuante e inatención. Casi siempre hay un precipitante médico.", test="Glucosa, infección, fármacos, dolor y retención."),
          D("delirium_itu", "Infección urinaria u otra infección", "common", 3.0, [("fiebre", 1.2, "Fiebre"), ("disuria", 1.0, "Disuria")], reasoning="La infección es un precipitante frecuente, pero el delirium no siempre es ITU.", test="Uroanálisis si hay síntomas urinarios; no tratar bacteriuria asintomática solo por confusión."),
          D("delirium_acv", "ACV o hematoma", "cant_miss", 2.6, [("deficit_focal", 2.0, "Déficit focal"), ("caida_reciente", 1.0, "Caída"), ("anticoagulado", 1.0, "Anticoagulación")], reasoning="Un déficit focal o una caída en anticoagulado obliga a descartar lesión estructural.", test="Glucosa y neuroimagen si está disponible."),
          D("delirium_farmaco", "Fármacos o abstinencia", "common", 2.4, [("polifarmacia", 1.4, "Polifarmacia"), ("alcohol", 1.0, "Alcohol")], reasoning="Benzodiacepinas, anticolinérgicos, opioides o abstinencia.", test="Reconciliación de medicamentos."),
      ],
      red_flags=[RF("RF-DELIRIUM", "Delirium con déficit focal, fiebre o hipoglucemia", ["deficit_focal", "fiebre", "hipoglucemia"], "Causa grave.", "Glucosa, estabilizar y remitir si no se identifica una causa reversible local.", "alta")],
      scales=[SC("glasgow_coma", "Glasgow si hay compromiso de conciencia.", ["alteracion_conciencia"]), SC("news2", "NEWS2 en adulto mayor con deterioro.", ["siempre"])],
      questions=["¿El cambio fue agudo?", "¿Hubo caída, fiebre, retención o un medicamento nuevo?"],
      management={"now": ["Mida glucosa y signos vitales. Busque infección, dolor, retención, estreñimiento y fármacos.", "Evite sujeción y benzodiacepinas de rutina, salvo abstinencia alcohólica."], "level1": ["En primer nivel, corrija glucosa, hidrate si hay pérdidas, revise medicamentos y remita si persiste o hay bandera roja."], "refer": ["Remita delirium con déficit, caída en anticoagulado, fiebre alta o imposibilidad de cuidar en casa."], "workup_basic": ["Glucosa", "Signos vitales", "Medicamentos"]},
      sources=S("esc_hf_2026")),
    C(id="sepsis_adulto", label="Sepsis en el adulto", synonyms=["sepsis", "choque septico", "infeccion grave"],
      differentials=[
          D("sepsis", "Sepsis", "cant_miss", 4.6, [("sepsis_clinica", 2.0, "Sospecha de sepsis"), ("fiebre", 1.2, "Fiebre"), ("taquicardia", 1.0, "Taquicardia"), ("alteracion_conciencia", 1.2, "Confusión")], reasoning="Infección con disfunción orgánica. qSOFA ayuda a identificar riesgo, pero no descarta sepsis.", test="Signos vitales, foco, lactato si está disponible."),
          D("choque_septico", "Choque séptico", "cant_miss", 3.6, [("shock", 2.0, "Choque"), ("hipotension", 1.8, "Hipotensión"), ("oliguria_choque", 1.0, "Oliguria")], reasoning="Hipotensión que requiere vasopresor o hipoperfusión persistente.", test="Perfusión y remisión a cuidado crítico."),
          D("sepsis_foco", "Foco: neumonía, urinario, piel o abdomen", "common", 3.0, [("tos", 0.8, "Tos"), ("disuria", 0.8, "Disuria"), ("dolor_abdominal", 0.8, "Dolor abdominal")], reasoning="El tratamiento incluye control del foco.", test="Examen dirigido."),
      ],
      red_flags=[RF("RF-SEPSIS-CHOQUE", "Choque o hipoperfusión", ["shock", "hipotension", "alteracion_conciencia"], "Emergencia.", "Cristaloide, antibiótico temprano y traslado.", "critica")],
      scales=[SC("qsofa", "qSOFA como alerta de riesgo, no como descarte.", ["fiebre"]), SC("news2", "NEWS2 para deterioro.", ["siempre"]), SC("sofa", "SOFA si hay laboratorios de cuidado crítico.", ["siempre"])],
      questions=["¿Cuál es el foco?", "¿Hay hipotensión, confusión u oliguria?"],
      management={"now": ["La sepsis es una emergencia. Tome cultivos si no retrasan el antibiótico.", "Si hay hipoperfusión, la campaña de sepsis sugiere al menos 30 mL/kg de cristaloide en las primeras 3 horas, ajustando a la respuesta y a la falla cardíaca.", "Norepinefrina es el vasopresor de primera línea cuando hay choque y ya hay acceso a cuidado crítico."], "level1": ["En primer nivel, oxígeno si hay hipoxemia, primera dosis de antibiótico si el protocolo lo permite, cristaloide si hay hipotensión y traslado inmediato."], "refer": ["Remita sepsis con hipotensión, lactato alto, confusión u oliguria."], "workup_lab": ["Lactato", "Hemograma", "Creatinina", "Cultivos"]},
      sources=S("ssc_2021")),
    C(id="hemoptisis", label="Hemoptisis", synonyms=["hemoptisis", "tos con sangre", "esputo con sangre"],
      differentials=[
          D("hemo_tb", "Tuberculosis", "cant_miss", 3.4, [("tos_cronica_tb", 1.6, "Tos prolongada"), ("sudoracion_nocturna", 1.2, "Sudoración nocturna"), ("hemoptisis_clinica", 1.2, "Hemoptisis")], reasoning="Causa frecuente de hemoptisis en Colombia.", test="Esputo y radiografía."),
          D("hemo_tep", "Tromboembolismo pulmonar", "cant_miss", 2.8, [("disnea", 1.2, "Disnea"), ("dolor_pleuritico", 1.2, "Dolor pleurítico"), ("tvp_signos", 1.2, "Signos de TVP")], reasoning="Infarto pulmonar.", test="Probabilidad clínica y estudio según recursos."),
          D("hemo_cancer", "Cáncer de pulmón", "cant_miss", 2.6, [("tabaquismo", 1.4, "Tabaquismo"), ("perdida_peso", 1.2, "Pérdida de peso")], reasoning="Hemoptisis en fumador.", test="Radiografía."),
          D("hemo_bronq", "Bronquitis o neumonía", "common", 2.8, [("tos", 1.0, "Tos"), ("fiebre", 1.0, "Fiebre")], reasoning="Causa frecuente de hemoptisis leve.", test="Examen y radiografía si persiste."),
      ],
      red_flags=[RF("RF-HEMO", "Hemoptisis masiva o con hipoxemia", ["hemoptisis_masiva", "hipoxia", "shock"], "Amenaza de vía aérea.", "Oxígeno, posición del lado sangrante si se conoce y traslado.", "critica")],
      scales=[SC("wells_pe", "Wells de TEP si el cuadro es compatible.", ["disnea", "dolor_pleuritico"])],
      questions=["¿Cuánta sangre y desde cuándo?", "¿Hay fiebre, pérdida de peso o falta de aire?"],
      management={"now": ["Distinga hemoptisis de hematemesis. Mida SpO2.", "Si el sangrado es abundante, proteja la vía aérea y remita."], "refer": ["Remita hemoptisis moderada o masiva, hipoxemia o sospecha de TB grave."], "workup_imaging": ["Radiografía de tórax"], "workup_lab": ["Hemograma", "Estudio de TB"]},
      sources=S("who_tb_2022", "esc_pe_2019")),
    C(id="fibrilacion_auricular", label="Fibrilación auricular", synonyms=["fibrilacion auricular", "pulso irregular"],
      differentials=[
          D("fa", "Fibrilación auricular", "common", 4.4, [("fa_clinica", 2.2, "Pulso irregular"), ("palpitaciones", 1.4, "Palpitaciones")], reasoning="Ritmo irregularmente irregular. El ECG lo confirma.", test="ECG de 12 derivaciones."),
          D("fa_inestable", "Fibrilación auricular con inestabilidad", "cant_miss", 3.2, [("hipotension", 1.8, "Hipotensión"), ("dolor_toracico", 1.4, "Dolor torácico"), ("sincope", 1.4, "Síncope"), ("ic_aguda", 1.2, "Falla cardíaca aguda")], reasoning="Inestabilidad obliga a cardioversión urgente.", test="ECG y monitoría."),
          D("fa_tiroides", "FA secundaria a hipertiroidismo o sepsis", "common", 2.2, [("fiebre", 1.0, "Fiebre"), ("tirotoxicosis", 1.2, "Tirotoxicosis")], reasoning="Busque precipitante.", test="TSH y foco infeccioso."),
      ],
      red_flags=[RF("RF-FA-INEST", "FA con hipotensión, dolor torácico o edema pulmonar", ["hipotension", "dolor_toracico", "edema_pulmon"], "Inestabilidad.", "Cardioversión sincronizada urgente y traslado.", "critica")],
      scales=[SC("cha2ds2_va", "CHA2DS2-VA de la guía ESC 2024, sin puntuar el sexo.", ["palpitaciones", "fa_clinica"]), SC("has_bled", "HAS-BLED para revisar factores de sangrado modificables.", ["palpitaciones"])],
      questions=["¿El pulso es irregular?", "¿Hay dolor de pecho, desmayo o falta de aire?", "¿Desde cuándo?"],
      management={"now": ["Haga ECG. Si hay inestabilidad, cardioversión sincronizada y traslado.", "La guía ESC 2024 usa CHA2DS2-VA, sin el punto por sexo, para apoyar la anticoagulación."], "refer": ["Remita FA nueva con inestabilidad, sospecha de SCA o imposibilidad de anticoagular con seguridad."], "workup_basic": ["ECG", "Presión arterial"], "workup_lab": ["TSH", "Creatinina", "Hemograma"]},
      sources=S("esc_af_2024")),
    C(id="falla_cardiaca_aguda", label="Falla cardíaca descompensada", synonyms=["edema agudo de pulmon", "falla cardiaca descompensada", "no puede respirar acostado"],
      differentials=[
          D("ic_desc", "Insuficiencia cardíaca descompensada", "common", 4.6, [("ic_aguda", 2.0, "Ortopnea o edema pulmonar"), ("ortopnea", 1.6, "Ortopnea"), ("edema", 1.2, "Edema"), ("antecedente_ic", 1.4, "Falla cardíaca conocida"), ("crepitantes_bilaterales", 1.2, "Crepitantes")], reasoning="Disnea, ortopnea, edema y crepitantes. La guía ESC 2026 habla de falla descompensada.", test="SpO2, ECG, radiografía y péptido natriurético si está disponible."),
          D("ic_sca", "Síndrome coronario como precipitante", "cant_miss", 2.8, [("dolor_toracico", 1.6, "Dolor torácico"), ("diaforesis", 1.2, "Diaforesis")], reasoning="La isquemia descompensa la falla cardíaca.", test="ECG inmediato."),
          D("ic_epoc", "EPOC o neumonía", "common", 2.2, [("sibilancias", 1.0, "Sibilancias"), ("fiebre", 1.0, "Fiebre"), ("antecedente_epoc", 1.2, "EPOC")], reasoning="Puede coexistir.", test="Examen y radiografía."),
      ],
      red_flags=[RF("RF-IC-EAP", "Edema pulmonar o hipoxemia", ["edema_pulmon", "hipoxia", "hipotension"], "Falla respiratoria o choque cardiogénico.", "Oxígeno, posición sentada, diurético si hay congestión y presión suficiente, y traslado.", "critica")],
      scales=[SC("nyha", "NYHA describe clase funcional crónica, no sustituye la evaluación aguda.", ["antecedente_ic"])],
      questions=["¿Puede acostarse?", "¿Hay dolor de pecho o aumento de peso?", "¿Dejó el diurético?"],
      management={"now": ["Siéntelo, mida SpO2 y dé oxígeno si está hipoxémico.", "Si hay congestión y la presión lo permite, furosemida intravenosa según disponibilidad.", "Haga ECG para no pasar por alto un síndrome coronario."], "level1": ["En primer nivel, oxígeno, posición sentada, primera dosis de diurético si hay congestión clara y traslado."], "refer": ["Remita edema pulmonar, hipoxemia, hipotensión o dolor torácico."], "workup_basic": ["SpO2", "ECG"], "workup_imaging": ["Radiografía de tórax"], "workup_lab": ["Creatinina", "Electrolitos", "Péptido natriurético si existe"]},
      sources=S("esc_hf_2026", "esc_acs_2023")),
    C(id="sospecha_tep", label="Sospecha de tromboembolismo pulmonar", synonyms=["sospecha de tromboembolismo", "embolia pulmonar"],
      differentials=[
          D("tep", "Tromboembolismo pulmonar", "cant_miss", 4.2, [("tep_clinica", 1.8, "Sospecha de TEP"), ("disnea_subita", 1.6, "Disnea súbita"), ("dolor_pleuritico", 1.4, "Dolor pleurítico"), ("tvp_signos", 1.4, "TVP"), ("hemoptisis", 1.0, "Hemoptisis"), ("sincope", 1.0, "Síncope")], reasoning="Disnea súbita, dolor pleurítico, taquicardia o síncope, sobre todo con factores de riesgo.", test="Probabilidad clínica; dímero D solo si la probabilidad es baja o intermedia."),
          D("tep_inestable", "TEP de alto riesgo", "cant_miss", 3.2, [("hipotension", 2.0, "Hipotensión"), ("shock", 1.8, "Choque"), ("sincope", 1.2, "Síncope")], reasoning="Hipotensión o choque definen alto riesgo.", test="Estabilizar y reperfusión en nivel con capacidad."),
          D("tep_nac", "Neumonía", "common", 2.2, [("fiebre", 1.2, "Fiebre"), ("tos_productiva", 1.0, "Tos productiva")], reasoning="Puede parecer TEP.", test="Radiografía."),
      ],
      red_flags=[RF("RF-TEP-INEST", "TEP con hipotensión o síncope", ["hipotension", "shock", "sincope"], "Alto riesgo.", "Oxígeno, no retrasar el traslado.", "critica")],
      scales=[SC("wells_pe", "Wells de TEP.", ["disnea", "dolor_pleuritico"]), SC("perc", "PERC solo si la probabilidad clínica ya es baja.", ["disnea"]), SC("spesi", "sPESI si el TEP ya está confirmado.", ["siempre"])],
      questions=["¿La falta de aire empezó de repente?", "¿Hay dolor de pantorrilla, cáncer, cirugía o viaje?"],
      management={"now": ["Mida SpO2 y presión. Si hay hipotensión, es alto riesgo y requiere traslado inmediato.", "No use dímero D para descartar si la probabilidad clínica es alta."], "refer": ["Remita sospecha de TEP si no hay angio-TC o si hay inestabilidad."], "workup_basic": ["SpO2", "Presión"], "workup_imaging": ["Angio-TC pulmonar"], "workup_lab": ["Dímero D solo en probabilidad baja o intermedia"]},
      sources=S("esc_pe_2019")),
    C(id="celulitis", label="Celulitis", synonyms=["celulitis", "pierna roja y caliente", "erisipela"],
      differentials=[
          D("cel", "Celulitis o erisipela", "common", 4.4, [("celulitis_clinica", 2.2, "Piel roja y caliente"), ("fiebre", 1.0, "Fiebre")], reasoning="Eritema, calor, dolor y a veces fiebre.", test="Marcar el borde y buscar puerta de entrada."),
          D("fascitis", "Fascitis necrosante", "cant_miss", 3.0, [("fascitis", 2.4, "Dolor desproporcionado, ampollas o piel morada"), ("shock", 1.4, "Toxicidad")], reasoning="Dolor desproporcionado, progresión rápida, ampollas o crepitación.", test="Valoración quirúrgica urgente."),
          D("tvp_cel", "Trombosis venosa", "cant_miss", 2.2, [("edema_unilateral", 1.4, "Edema unilateral"), ("dolor_pantorrilla_tvp", 1.2, "Dolor de pantorrilla")], reasoning="Puede confundirse con celulitis.", test="Wells y ecografía si está disponible."),
      ],
      red_flags=[RF("RF-FASCITIS", "Sospecha de fascitis o sepsis", ["fascitis", "shock", "hipotension"], "Emergencia quirúrgica.", "Antibiótico y traslado quirúrgico inmediato.", "critica")],
      scales=[SC("wells_dvt", "Wells de TVP si el edema es unilateral y el diagnóstico no es claro.", ["edema_unilateral"])],
      questions=["¿El dolor es mucho mayor que lo que se ve?", "¿Hay ampollas, piel morada o fiebre alta?"],
      management={"now": ["Marque el borde. Inicie antibiótico según gravedad y protocolo local.", "Si sospecha fascitis, no demore la valoración quirúrgica."], "refer": ["Remita fascitis, sepsis, falla del tratamiento oral o celulitis facial grave."], "workup_basic": ["Signos vitales", "Extensión del eritema"]},
      sources=S("ssc_2021")),
    C(id="sindrome_nefrotico", label="Síndrome nefrótico o edema renal", synonyms=["orina espumosa", "sindrome nefrotico", "hinchazon de cara y orina espumosa"],
      differentials=[
          D("nefrotico", "Síndrome nefrótico", "common", 4.0, [("nefropatia", 1.8, "Edema y orina espumosa"), ("edema_cara", 1.4, "Edema facial"), ("orina_espumosa", 1.6, "Orina espumosa")], reasoning="Proteinuria en rango nefrótico, hipoalbuminemia y edema.", test="Relación proteína/creatinina o proteinuria, albúmina y creatinina."),
          D("nefritico", "Síndrome nefrítico", "cant_miss", 2.8, [("hematuria", 1.4, "Hematuria"), ("hipertension", 1.2, "Hipertensión"), ("oliguria", 1.0, "Oliguria")], reasoning="Hematuria, hipertensión y deterioro de función renal.", test="Uroanálisis con sedimento y creatinina."),
          D("edema_ic", "Insuficiencia cardíaca", "common", 2.2, [("ortopnea", 1.4, "Ortopnea"), ("disnea", 1.0, "Disnea")], reasoning="El edema no siempre es renal.", test="Examen cardiopulmonar."),
      ],
      red_flags=[RF("RF-NEFRO", "Edema con oliguria, hipertensión grave o disnea", ["oliguria", "disnea", "hipertension"], "Puede haber falla renal o edema pulmonar.", "Remitir.", "alta")],
      scales=[SC("ckd_epi_2021", "TFGe CKD-EPI 2021 si la creatinina está estable.", ["siempre"])],
      questions=["¿La orina es espumosa?", "¿Hay sangre en la orina o presión alta?"],
      management={"now": ["Mida presión y busque edema pulmonar.", "Solicite uroanálisis y creatinina. Restrinja sal y revise AINEs."], "refer": ["Remita síndrome nefrótico nuevo, nefrítico o deterioro de función renal."], "workup_lab": ["Uroanálisis", "Creatinina", "Albúmina"]},
      sources=S("kdigo_ckd_2024")),
    C(id="golpe_de_calor", label="Golpe de calor", synonyms=["golpe de calor", "insolacion"],
      differentials=[
          D("golpe", "Golpe de calor", "cant_miss", 4.6, [("golpe_calor", 2.2, "Exposición al calor"), ("piel_caliente_seca", 1.4, "Piel caliente"), ("alteracion_conciencia", 1.6, "Confusión")], reasoning="Hipertermia con alteración neurológica tras esfuerzo o calor extremo.", test="Temperatura central y glucosa."),
          D("agotamiento", "Agotamiento por calor", "common", 3.0, [("golpe_calor", 1.2, "Calor"), ("deshidratacion", 1.2, "Deshidratación")], against=[("alteracion_conciencia", 1.6, "La confusión sugiere golpe de calor")], reasoning="Debilidad y deshidratación sin encefalopatía.", test="Temperatura y estado mental."),
          D("sepsis_calor", "Sepsis o síndrome neuroléptico", "cant_miss", 2.0, [("fiebre", 1.0, "Fiebre"), ("rigidez", 1.0, "Rigidez")], reasoning="No toda hipertermia es ambiental.", test="Medicamentos y foco."),
      ],
      red_flags=[RF("RF-CALOR", "Golpe de calor con confusión", ["alteracion_conciencia", "golpe_calor"], "Emergencia.", "Enfriamiento inmediato y traslado.", "critica")],
      scales=[SC("glasgow_coma", "Glasgow.", ["alteracion_conciencia"])],
      questions=["¿Hubo esfuerzo o exposición al sol?", "¿Hay confusión?"],
      management={"now": ["Enfríe de inmediato con agua y ventilación o inmersión si es segura. No espere el traslado para empezar a enfriar.", "Mida glucosa."], "refer": ["Remita todo golpe de calor con alteración neurológica."], "workup_basic": ["Temperatura", "Glucosa", "Estado mental"]},
      sources=S("ssc_2021")),
    C(id="anafilaxia", label="Anafilaxia", synonyms=["anafilaxia", "reaccion alergica grave", "hinchazon de labios y ahogo"],
      differentials=[
          D("ana", "Anafilaxia", "cant_miss", 5.0, [("anafilaxia_clinica", 2.4, "Compromiso respiratorio o circulatorio con alergia"), ("urticaria", 1.0, "Ronchas"), ("picadura", 1.0, "Picadura"), ("disnea", 1.2, "Disnea"), ("hipotension", 1.4, "Hipotensión")], reasoning="Inicio agudo con piel, vía aérea, respiración o circulación.", test="Clínico. No retrasar la adrenalina."),
          D("ana_asma", "Crisis asmática", "common", 2.2, [("sibilancias", 1.2, "Sibilancias"), ("antecedente", 0.2, "Asma")], reasoning="Puede coexistir. Si hay anafilaxia, la adrenalina va primero.", test="SpO2 y respuesta."),
          D("ana_angio", "Angioedema sin anafilaxia", "cant_miss", 2.0, [("edema", 0.8, "Edema de labios")], reasoning="El compromiso de lengua o vía aérea sigue siendo emergencia.", test="Vía aérea."),
      ],
      red_flags=[RF("RF-ANA", "Anafilaxia", ["anafilaxia_clinica", "anafilaxia_via", "alergia", "estridor", "hipotension"], "Riesgo vital.", "Adrenalina intramuscular en el muslo, repetible, y traslado.", "critica")],
      questions=["¿Hubo alimento, fármaco o picadura?", "¿Hay dificultad para respirar o mareo?"],
      management={"now": ["Adrenalina intramuscular en la cara anterolateral del muslo: 0.5 mg en adultos, repetible a los 5 minutos si no mejora.", "Acueste al paciente, oxígeno si hay hipoxemia y cristaloide si hay hipotensión. Los antihistamínicos no sustituyen la adrenalina."], "level1": ["En primer nivel, adrenalina IM, oxígeno si hay y traslado aunque mejore, por riesgo de reacción bifásica."], "refer": ["Toda anafilaxia se observa y se remite según la respuesta."], "workup_basic": ["SpO2", "Presión", "Vía aérea"]},
      sources=S("gina_2026")),
]


DEEPEN = {
    "fiebre_adulto": {
        "differentials": [
            D("fiebre_lepto", "Leptospirosis", "cant_miss", 2.3, [("leptospira_clinica", 1.8, "Exposición hídrica"), ("dolor_gemelos", 1.4, "Dolor de pantorrillas"), ("ictericia", 1.0, "Ictericia")], reasoning="Fiebre con mialgias intensas y exposición a agua.", test="Creatinina y bilirrubina."),
            D("fiebre_chagas", "Chagas agudo", "cant_miss", 1.6, [("romaña", 2.0, "Signo de Romaña"), ("chagas_clinica", 1.4, "Contexto de Chagas")], reasoning="Fiebre y edema palpebral unilateral.", test="Frotis en fase aguda."),
        ],
        "sources": S("ins_lepto_2024", "who_malaria_2024"),
        "management": {"refer": ["Remita fiebre con ictericia, oliguria, sangrado o hipotensión, pensando en dengue grave, malaria grave o leptospirosis."]},
    },
    "disnea": {
        "scales": [SC("spesi", "sPESI solo si el TEP ya está confirmado.", ["disnea"])],
        "management": {"now": ["En asma aguda, GINA 2026 indica oxígeno suplementario si la saturación es menor de 92 % y, en adultos, un objetivo de 93 a 95 %."], "level4": ["En exacerbación de EPOC, GOLD 2026 recomienda 40 mg de prednisona equivalente al día por 5 días cuando hay indicación de corticoide sistémico."]},
        "sources": S("gina_2026", "gold_2026", "esc_hf_2026"),
    },
    "dolor_toracico": {
        "management": {"now": ["Si hay síndrome coronario y no hay contraindicación, la guía ESC 2023 indica ácido acetilsalicílico con dosis de carga oral de 150 a 300 mg."]},
        "sources": S("esc_acs_2023"),
    },
    "ictericia": {
        "differentials": [
            D("ict_lepto", "Leptospirosis", "cant_miss", 2.2, [("leptospira_clinica", 1.6, "Exposición"), ("fiebre", 1.0, "Fiebre"), ("dolor_gemelos", 1.2, "Pantorrillas")], reasoning="Ictericia febril con falla renal.", test="Creatinina."),
            D("ict_malaria", "Malaria grave", "cant_miss", 2.0, [("malaria_clinica", 1.6, "Malaria"), ("fiebre", 1.0, "Fiebre")], reasoning="La malaria grave puede cursar con ictericia.", test="Gota gruesa."),
        ],
        "scales": [SC("fib4", "FIB-4 si hay AST, ALT y plaquetas en hepatopatía crónica.", ["ictericia"]), SC("maddrey", "Maddrey si hay hepatitis alcohólica y tiempos.", ["alcohol"])],
        "sources": S("ins_lepto_2024", "who_malaria_2024", "aasld_alf_2022"),
    },
    "alteracion_conciencia": {
        "differentials": [
            D("con_hipo", "Hipoglucemia", "cant_miss", 3.0, [("hipoglucemia", 2.4, "Glucometría baja")], reasoning="Toda alteración de conciencia requiere glucometría.", test="Glucometría inmediata."),
        ],
        "sources": S("ada_2026"),
    },
}


def sum_scale(id_, name, citation, inputs, rules, bands):
    return {"id": id_, "name": name, "kind": "sum", "citation": citation, "inputs": inputs, "rules": rules, "bands": bands}


def formula_scale(id_, name, formula, citation, inputs, bands):
    return {"id": id_, "name": name, "kind": "formula", "formula": formula, "citation": citation, "inputs": inputs, "bands": bands}


def yn(id_, label):
    return {"id": id_, "label": label, "type": "bool"}


def num(id_, label, unit=""):
    item = {"id": id_, "label": label, "type": "number"}
    if unit:
        item["unit"] = unit
    return item


SCALES_DEF = [
    sum_scale("spesi", "sPESI", "ESC 2019 pulmonary embolism guidelines, simplified PESI. Age >80, cancer, chronic cardiopulmonary disease, pulse ≥110, SBP <100, SpO2 <90: 1 point each. 0 = low risk.",
              [num("age", "Edad", "años"), yn("cancer", "Cáncer"), yn("chronic_cardiopulmonary", "Falla cardíaca o enfermedad pulmonar crónica"), num("pulse", "Pulso", "lpm"), num("systolic_bp", "PA sistólica", "mmHg"), num("spo2", "SpO2", "%")],
              [{"id": "age", "label": "Edad > 80", "points": 1, "when": {"field": "age", "op": "gt", "value": 80}},
               {"id": "cancer", "label": "Cáncer", "points": 1, "when": {"field": "cancer", "op": "truthy"}},
               {"id": "cp", "label": "Enfermedad cardiopulmonar", "points": 1, "when": {"field": "chronic_cardiopulmonary", "op": "truthy"}},
               {"id": "pulse", "label": "Pulso ≥ 110", "points": 1, "when": {"field": "pulse", "op": "gte", "value": 110}},
               {"id": "sbp", "label": "PAS < 100", "points": 1, "when": {"field": "systolic_bp", "op": "lt", "value": 100}},
               {"id": "spo2", "label": "SpO2 < 90", "points": 1, "when": {"field": "spo2", "op": "lt", "value": 90}}],
              [{"min": 0, "max": 0, "severity": "low", "interpretation": "sPESI 0: bajo riesgo de mortalidad a 30 días.", "action": "Puede valorarse manejo ambulatorio si el resto del cuadro lo permite."},
               {"min": 1, "max": 6, "severity": "high", "interpretation": "sPESI ≥ 1: no es bajo riesgo.", "action": "Hospitalizar y estratificar."}]),
    sum_scale("cha2ds2_va", "CHA2DS2-VA", "2024 ESC atrial fibrillation guidelines. Omite el sexo. IC 1, HTA 1, edad ≥75 2, diabetes 1, ACV/AIT 2, enfermedad vascular 1, edad 65-74 1.",
              [yn("heart_failure", "Insuficiencia cardíaca"), yn("hypertension", "Hipertensión"), num("age", "Edad", "años"), yn("diabetes", "Diabetes"), yn("stroke", "ACV, AIT o embolia previa"), yn("vascular", "Enfermedad vascular")],
              [{"id": "hf", "label": "IC", "points": 1, "when": {"field": "heart_failure", "op": "truthy"}},
               {"id": "htn", "label": "HTA", "points": 1, "when": {"field": "hypertension", "op": "truthy"}},
               {"id": "age75", "label": "Edad ≥ 75", "points": 2, "when": {"field": "age", "op": "gte", "value": 75}},
               {"id": "age65", "label": "Edad 65-74", "points": 1, "when": {"all": [{"field": "age", "op": "gte", "value": 65}, {"field": "age", "op": "lt", "value": 75}]}},
               {"id": "dm", "label": "Diabetes", "points": 1, "when": {"field": "diabetes", "op": "truthy"}},
               {"id": "stroke", "label": "ACV previo", "points": 2, "when": {"field": "stroke", "op": "truthy"}},
               {"id": "vasc", "label": "Enfermedad vascular", "points": 1, "when": {"field": "vascular", "op": "truthy"}}],
              [{"min": 0, "max": 0, "severity": "low", "interpretation": "CHA2DS2-VA 0.", "action": "Anticoagulación generalmente no indicada solo por el puntaje."},
               {"min": 1, "max": 1, "severity": "moderate", "interpretation": "CHA2DS2-VA 1.", "action": "La ESC 2024 indica considerar anticoagulación."},
               {"min": 2, "max": 8, "severity": "high", "interpretation": "CHA2DS2-VA ≥ 2.", "action": "La ESC 2024 recomienda anticoagulación oral si no hay contraindicación."}]),
    sum_scale("abcd2", "ABCD2", "Johnston SC et al. Lancet 2007. Edad ≥60 1, PA ≥140/90 1, clínica 1 o 2, duración 1 o 2, diabetes 1.",
              [num("age", "Edad", "años"), num("systolic_bp", "PAS", "mmHg"), num("diastolic_bp", "PAD", "mmHg"), yn("unilateral_weakness", "Debilidad unilateral"), yn("speech_without_weakness", "Alteración del habla sin debilidad"), num("duration_min", "Duración", "min"), yn("diabetes", "Diabetes")],
              [{"id": "age", "label": "Edad ≥ 60", "points": 1, "when": {"field": "age", "op": "gte", "value": 60}},
               {"id": "bp", "label": "PA ≥ 140/90", "points": 1, "when": {"any": [{"field": "systolic_bp", "op": "gte", "value": 140}, {"field": "diastolic_bp", "op": "gte", "value": 90}]}},
               {"id": "weak", "label": "Debilidad unilateral", "points": 2, "when": {"field": "unilateral_weakness", "op": "truthy"}},
               {"id": "speech", "label": "Habla sin debilidad", "points": 1, "when": {"all": [{"field": "speech_without_weakness", "op": "truthy"}, {"field": "unilateral_weakness", "op": "not_true"}]}},
               {"id": "dur2", "label": "≥ 60 min", "points": 2, "when": {"field": "duration_min", "op": "gte", "value": 60}},
               {"id": "dur1", "label": "10-59 min", "points": 1, "when": {"all": [{"field": "duration_min", "op": "gte", "value": 10}, {"field": "duration_min", "op": "lt", "value": 60}]}},
               {"id": "dm", "label": "Diabetes", "points": 1, "when": {"field": "diabetes", "op": "truthy"}}],
              [{"min": 0, "max": 3, "severity": "low", "interpretation": "ABCD2 0-3.", "action": "No retrasa el estudio de un AIT; el puntaje no descarta riesgo."},
               {"min": 4, "max": 5, "severity": "moderate", "interpretation": "ABCD2 4-5.", "action": "Estudio urgente."},
               {"min": 6, "max": 7, "severity": "high", "interpretation": "ABCD2 6-7.", "action": "Estudio y vigilancia urgentes."}]),
    sum_scale("aims65", "AIMS65", "Saltzman JR et al. Gastrointest Endosc 2011. Albúmina <3.0, INR >1.5, alteración mental, PAS ≤90, edad ≥65.",
              [num("albumin_g_dl", "Albúmina", "g/dL"), num("inr", "INR"), yn("altered_mental_status", "Alteración mental"), num("systolic_bp", "PAS", "mmHg"), num("age", "Edad", "años")],
              [{"id": "alb", "label": "Albúmina < 3.0", "points": 1, "when": {"field": "albumin_g_dl", "op": "lt", "value": 3.0}},
               {"id": "inr", "label": "INR > 1.5", "points": 1, "when": {"field": "inr", "op": "gt", "value": 1.5}},
               {"id": "ams", "label": "Alteración mental", "points": 1, "when": {"field": "altered_mental_status", "op": "truthy"}},
               {"id": "sbp", "label": "PAS ≤ 90", "points": 1, "when": {"field": "systolic_bp", "op": "lte", "value": 90}},
               {"id": "age", "label": "Edad ≥ 65", "points": 1, "when": {"field": "age", "op": "gte", "value": 65}}],
              [{"min": 0, "max": 1, "severity": "low", "interpretation": "AIMS65 0-1.", "action": "Menor mortalidad hospitalaria en las cohortes de derivación."},
               {"min": 2, "max": 5, "severity": "high", "interpretation": "AIMS65 ≥ 2.", "action": "Mayor riesgo; hospitalizar y remitir a endoscopia."}]),
    sum_scale("curb_note", "placeholder", "x", [], [], []),
    formula_scale("anion_gap", "Brecha aniónica", "anion_gap", "Brecha = Na - (Cl + HCO3). Corrección por albúmina: +2.5 por cada 1 g/dL por debajo de 4.0.",
                  [num("sodium", "Sodio", "mEq/L"), num("chloride", "Cloro", "mEq/L"), num("bicarbonate", "Bicarbonato", "mEq/L"), num("albumin_g_dl", "Albúmina", "g/dL")],
                  [{"min": -5, "max": 12, "severity": "low", "interpretation": "Brecha no elevada con el corte habitual de 12, que varía según el laboratorio.", "action": "Interpretar con el rango local."},
                   {"min": 12.1, "max": 80, "severity": "high", "interpretation": "Brecha elevada.", "action": "Buscar cetoacidosis, lactato, tóxicos o uremia."}]),
    formula_scale("corrected_sodium", "Sodio corregido por glucosa", "corrected_sodium", "Katz MA. N Engl J Med 1973: +1.6 mEq/L por cada 100 mg/dL de glucosa sobre 100. Hillier propone +2.4; las guías no son uniformes.",
                  [num("sodium", "Sodio medido", "mEq/L"), num("glucose_mg_dl", "Glucosa", "mg/dL")],
                  [{"min": 0, "max": 200, "severity": "info", "interpretation": "Sodio corregido por hiperglucemia.", "action": "Usar el valor corregido para interpretar la natremia."}]),
    formula_scale("corrected_calcium", "Calcio corregido", "corrected_calcium", "Calcio corregido = calcio medido + 0.8 × (4.0 - albúmina g/dL).",
                  [num("calcium_mg_dl", "Calcio", "mg/dL"), num("albumin_g_dl", "Albúmina", "g/dL")],
                  [{"min": 0, "max": 20, "severity": "info", "interpretation": "Calcio corregido por albúmina.", "action": "Confirmar con calcio iónico si el resultado cambia la conducta."}]),
    formula_scale("fena", "FENa", "fena", "FENa % = (Na urinario × creatinina plasmática) / (Na plasmático × creatinina urinaria) × 100.",
                  [num("urine_na", "Sodio urinario"), num("plasma_na", "Sodio plasmático"), num("urine_cr", "Creatinina urinaria"), num("plasma_cr", "Creatinina plasmática")],
                  [{"min": 0, "max": 1, "severity": "moderate", "interpretation": "FENa < 1 % sugiere causa prerrenal si no hay diurético.", "action": "Interpretar con el contexto; los diuréticos invalidan el corte."},
                   {"min": 1.01, "max": 100, "severity": "info", "interpretation": "FENa > 1 % puede verse en necrosis tubular.", "action": "No usar aislado."}]),
    formula_scale("fib4", "FIB-4", "fib4", "FIB-4 = (edad × AST) / (plaquetas × √ALT). Cortes de Sterling 2006: <1.30 y >2.67. Derivado en hepatitis C.",
                  [num("age", "Edad", "años"), num("ast", "AST"), num("alt", "ALT"), num("platelets", "Plaquetas", "10^9/L")],
                  [{"min": 0, "max": 1.29, "severity": "low", "interpretation": "FIB-4 < 1.30: baja probabilidad de fibrosis avanzada en la cohorte original.", "action": "No descarta enfermedad; correlacionar."},
                   {"min": 1.3, "max": 2.67, "severity": "moderate", "interpretation": "FIB-4 indeterminado.", "action": "Considerar elastografía u otra prueba."},
                   {"min": 2.68, "max": 30, "severity": "high", "interpretation": "FIB-4 > 2.67: mayor probabilidad de fibrosis avanzada.", "action": "Remitir a hepatología."}]),
    formula_scale("apri", "APRI", "apri", "APRI = ((AST / límite superior) / plaquetas 10^9/L) × 100. OMS hepatitis B usa APRI > 2 como sugestivo de cirrosis en adultos; el límite por defecto aquí es 40 si no se ingresa otro.",
                  [num("ast", "AST"), num("platelets", "Plaquetas", "10^9/L"), num("ast_uln", "Límite superior de AST")],
                  [{"min": 0, "max": 0.5, "severity": "low", "interpretation": "APRI ≤ 0.5.", "action": "Menor probabilidad de fibrosis significativa."},
                   {"min": 0.51, "max": 1.5, "severity": "moderate", "interpretation": "APRI intermedio.", "action": "No concluye."},
                   {"min": 1.51, "max": 20, "severity": "high", "interpretation": "APRI > 1.5.", "action": "Mayor probabilidad de fibrosis; confirmar."}]),
    formula_scale("maddrey", "Maddrey", "maddrey", "Función discriminante = 4.6 × (TP paciente − TP control) + bilirrubina mg/dL. ≥ 32 sugiere hepatitis alcohólica grave.",
                  [num("pt_patient", "TP paciente", "s"), num("pt_control", "TP control", "s"), num("bilirubin_mg_dl", "Bilirrubina", "mg/dL")],
                  [{"min": 0, "max": 31.9, "severity": "moderate", "interpretation": "Maddrey < 32.", "action": "Menor gravedad según este índice."},
                   {"min": 32, "max": 200, "severity": "high", "interpretation": "Maddrey ≥ 32: hepatitis alcohólica grave.", "action": "Hospitalizar y valorar corticoide si no hay contraindicación, según guía de hepatología."}]),
    formula_scale("cockcroft_gault", "Cockcroft-Gault", "cockcroft_gault", "Depuración = ((140 − edad) × peso kg) / (72 × creatinina). En mujeres × 0.85. No es TFGe indexada.",
                  [num("age", "Edad", "años"), num("weight_kg", "Peso", "kg"), num("creatinine_mg_dl", "Creatinina", "mg/dL"), {"id": "sex", "label": "Sexo", "type": "select", "options": [{"value": "M", "label": "M"}, {"value": "F", "label": "F"}]}],
                  [{"min": 0, "max": 300, "severity": "info", "interpretation": "Depuración estimada en mL/min.", "action": "Útil para ajuste de algunos fármacos; KDIGO prefiere ecuaciones de TFGe para clasificar ERC."}]),
    formula_scale("winter", "Fórmula de Winter", "winter", "PaCO2 esperada = 1.5 × HCO3 + 8 ± 2 en acidosis metabólica.",
                  [num("bicarbonate", "Bicarbonato", "mEq/L"), num("paco2", "PaCO2 medida", "mmHg")],
                  [{"min": 0, "max": 80, "severity": "info", "interpretation": "PaCO2 esperada por compensación.", "action": "Si la PaCO2 medida está fuera de ±2, hay trastorno respiratorio mixto."}]),
    formula_scale("kdigo_aki", "KDIGO LRA", "kdigo_aki", "KDIGO 2012: creatinina +0.3 mg/dL en 48 h, o ≥1.5 veces la basal en 7 días, o diuresis <0.5 mL/kg/h por ≥6 h. El borrador 2026-2027 no se usa como criterio final.",
                  [num("creatinine_mg_dl", "Creatinina actual", "mg/dL"), num("baseline_creatinine_mg_dl", "Creatinina basal", "mg/dL"), num("creatinine_rise_48h", "Aumento en 48 h", "mg/dL"), num("urine_ml_kg_h", "Diuresis", "mL/kg/h"), num("oliguria_hours", "Horas de oliguria"), yn("kidney_replacement", "Terapia de reemplazo renal")],
                  [{"id": "0", "min": 0, "max": 0, "severity": "low", "interpretation": "No cumple criterio de LRA con los datos ingresados.", "action": "Reevaluar si la creatinina sigue subiendo."},
                   {"min": 1, "max": 1, "severity": "moderate", "interpretation": "LRA estadio 1.", "action": "Buscar causa, suspender nefrotóxicos y vigilar diuresis."},
                   {"min": 2, "max": 2, "severity": "high", "interpretation": "LRA estadio 2.", "action": "Hospitalizar y vigilar potasio."},
                   {"min": 3, "max": 3, "severity": "high", "interpretation": "LRA estadio 3.", "action": "Remitir; valorar terapia de reemplazo según indicaciones clínicas."}]),
    formula_scale("light_criteria", "Criterios de Light", "light_criteria", "Exudado si proteína pleural/sérica > 0.5, LDH pleural/sérica > 0.6 o LDH pleural > 2/3 del límite superior sérico.",
                  [num("pleural_protein", "Proteína pleural"), num("serum_protein", "Proteína sérica"), num("pleural_ldh", "LDH pleural"), num("serum_ldh", "LDH sérica"), num("serum_ldh_uln", "Límite superior de LDH sérica")],
                  [{"id": "exudado", "interpretation": "Exudado.", "action": "Buscar infección, neoplasia o inflamación.", "severity": "moderate"},
                   {"id": "trasudado", "interpretation": "Trasudado.", "action": "Pensar en falla cardíaca, cirrosis o síndrome nefrótico.", "severity": "low"}]),
    formula_scale("sofa", "SOFA", "sofa", "Vincent JL et al. Intensive Care Med 1996. Seis órganos, 0 a 4 cada uno. Sepsis-3 usa un aumento de SOFA ≥ 2.",
                  [num("pao2_fio2", "PaO2/FiO2"), num("platelets", "Plaquetas", "10^9/L"), num("bilirubin_mg_dl", "Bilirrubina", "mg/dL"), num("map_mmhg", "PAM", "mmHg"), num("glasgow", "Glasgow"), num("creatinine_mg_dl", "Creatinina", "mg/dL"), yn("dopamine_or_dobutamine", "Dopamina o dobutamina"), yn("low_vasopressor", "Vasopresor en dosis baja"), yn("high_vasopressor", "Vasopresor en dosis alta")],
                  [{"min": 0, "max": 6, "severity": "moderate", "interpretation": "SOFA bajo a moderado.", "action": "Seguir la tendencia, no un valor aislado."},
                   {"min": 7, "max": 24, "severity": "high", "interpretation": "SOFA alto.", "action": "Disfunción multiorgánica; cuidado crítico."}]),
    sum_scale("four_ts", "4Ts de trombocitopenia por heparina", "Lo GK et al. J Thromb Haemost 2006. Probabilidad baja 0-3, intermedia 4-5, alta 6-8.",
              [num("thrombocytopenia_points", "Trombocitopenia 0-2"), num("timing_points", "Tiempo 0-2"), num("thrombosis_points", "Trombosis 0-2"), num("other_points", "Otras causas 0-2")],
              [{"id": "t", "label": "Trombocitopenia", "points": 1, "when": {"field": "thrombocytopenia_points", "op": "gte", "value": 1}}],
              [{"min": 0, "max": 8, "severity": "info", "interpretation": "El puntaje 4Ts se calcula sumando los cuatro dominios de 0 a 2.", "action": "Ingrese cada dominio; esta versión de suma simple requiere revisión."}]),
]

# 4Ts needs a real sum. Replace the placeholder rule with explicit domain points via formula-like sum of numeric fields.
# The sum engine only adds rule points when matched, so encode each domain value as separate boolean-like numeric equals.


def write_scales():
    SCALES.mkdir(parents=True, exist_ok=True)
    # Remove the unfinished 4Ts and the placeholder; rewrite 4Ts properly below.
    defs = [item for item in SCALES_DEF if item["id"] not in {"curb_note", "four_ts"}]
    defs.append(sum_scale(
        "four_ts", "4Ts",
        "Lo GK et al. J Thromb Haemost. 2006;4:759-765. Cada dominio puntúa 0, 1 o 2. Baja 0-3, intermedia 4-5, alta 6-8.",
        [num("thrombocytopenia_points", "Caída de plaquetas 0-2"), num("timing_points", "Tiempo de la caída 0-2"), num("thrombosis_points", "Trombosis u otras secuelas 0-2"), num("other_causes_points", "Otras causas 0-2")],
        [{"id": f"{field}_{n}", "label": f"{field} {n}", "points": n, "when": {"field": field, "op": "eq", "value": str(n)}}
         for field in ("thrombocytopenia_points", "timing_points", "thrombosis_points", "other_causes_points") for n in (1, 2)],
        [{"min": 0, "max": 3, "severity": "low", "interpretation": "4Ts 0-3: probabilidad baja.", "action": "HIT poco probable; no suspender heparina solo por este puntaje."},
         {"min": 4, "max": 5, "severity": "moderate", "interpretation": "4Ts 4-5: probabilidad intermedia.", "action": "Suspender heparina, anticoagular con alternativa y pedir prueba."},
         {"min": 6, "max": 8, "severity": "high", "interpretation": "4Ts 6-8: probabilidad alta.", "action": "Suspender heparina y anticoagular con alternativa mientras se confirma."}],
    ))
    # numeric eq compares strings after the engine converts? _match eq uses str. Inputs from JSON tests may be numbers. str(2)==str("2") is false if actual is int 2 and expected "2"? str(2)=="2" True. Good.
    for item in defs:
        (SCALES / f"{item['id']}.json").write_text(json.dumps(item, ensure_ascii=False, indent=2), encoding="utf-8")
    return [item["id"] for item in defs]


def write_markdown():
    folder = SOURCES / "motivos-consulta"
    folder.mkdir(parents=True, exist_ok=True)
    for complaint in COMPLAINTS:
        lines = ["---", f"id: motivo-{complaint['id']}", "modulo: medicina_interna", "especialidad: motivos_consulta", f"sindrome: {complaint['id']}", "tipo: abordaje", "poblacion: adulto", "fuentes:"]
        for src in complaint["sources"]:
            lines += [f"  - nombre: \"{src['nombre']}\"", f"    organizacion: \"{src['organizacion']}\"", f"    anio: {src['anio']}", f"    url: \"{src['url']}\"", f"    licencia: \"{src['licencia']}\""]
        lines += ["version: \"0.3\"", "fecha_revision: \"2026-12-29\"", "estado: borrador_pendiente_revision_medica", "idioma: es", "---", "", f"# {complaint['label']}: abordaje por motivo de consulta", "", "> Borrador de apoyo a la decisión clínica, pendiente de revisión médica.", "", "## Diagnósticos diferenciales", ""]
        for diff in complaint["differentials"]:
            kind = "no omitir" if diff["kind"] == "cant_miss" else "frecuente"
            lines.append(f"- **{diff['name']}** ({kind}): {diff['reasoning']} Estudio sugerido: {diff['suggested_test']}.")
        lines += ["", "## Banderas rojas", ""]
        for flag in complaint["red_flags"]:
            lines.append(f"- **{flag['label']}**: {flag['reason']} Acción: {flag['action']}")
        lines += ["", "## Escalas sugeridas (opcionales)", ""]
        if complaint["scales"]:
            for scale in complaint["scales"]:
                lines.append(f"- **{scale['id']}**: {scale['reason']} No es obligatoria.")
        else:
            lines.append("- No hay una escala imprescindible. El análisis no depende de escalas.")
        lines += ["", "## Conducta inicial y remisión", ""]
        management = complaint["management"]
        for key in ("now", "level1", "level4", "refer"):
            for item in management.get(key) or []:
                lines.append(f"- {item}")
        lines += ["", "## Fuentes", ""]
        for src in complaint["sources"]:
            lines.append(f"- {src['nombre']}. {src['organizacion']}. {src['anio']}. {src['url']}")
        lines.append("")
        (folder / f"{complaint['id']}.md").write_text("\n".join(lines), encoding="utf-8")


RAG_DOCS = {
    "cardiologia/falla-cardiaca-descompensada-esc-2026.md": ("Falla cardíaca descompensada", "esc_hf_2026", """
La guía ESC 2026 sustituye el término falla cardíaca aguda por falla cardíaca descompensada y redefine FEVI reducida como menor de 50 % y FEVI preservada como 50 % o más. Ya no usa la categoría de FEVI levemente reducida.

En primer nivel: siente al paciente, mida SpO2, dé oxígeno si hay hipoxemia, haga ECG y remita si hay edema pulmonar, hipotensión o dolor torácico. Si hay congestión y la presión lo permite, un diurético de asa intravenoso es la medida inicial más disponible.

No use la clase NYHA para decidir la urgencia de un episodio agudo.
"""),
    "cardiologia/fibrilacion-auricular-esc-2024.md": ("Fibrilación auricular", "esc_af_2024", """
La guía ESC 2024 propone CHA2DS2-VA, sin puntuar el sexo. Anticoagulación: considerar si el puntaje es 1 y recomendar si es 2 o más, salvo contraindicación. Los anticoagulantes directos se prefieren sobre warfarina, excepto en válvula mecánica o estenosis mitral moderada a grave.

FA con hipotensión, edema pulmonar, dolor isquémico o síncope: cardioversión sincronizada y traslado.
"""),
    "cardiologia/hipertension-esc-2024.md": ("Presión arterial elevada e hipertensión", "esc_htn_2024", """
ESC 2024 mantiene hipertensión como PA de consultorio ≥ 140/90 mmHg e introduce presión elevada: sistólica 120-139 o diastólica 70-89. En la mayoría de adultos tratados, el objetivo sistólico es 120-129 mmHg si se tolera. Hay objetivos más laxos en mayores de 85 años, fragilidad, hipotensión ortostática o expectativa de vida limitada.

Esto puede diferir de metas más tradicionales usadas en algunas guías colombianas previas. La emergencia hipertensiva sigue definiéndose por daño agudo de órgano, no solo por la cifra.
"""),
    "neumologia/epoc-gold-2026.md": ("EPOC, informe GOLD 2026", "gold_2026", """
GOLD 2026 ajusta los grupos A, B y E: una sola exacerbación moderada o grave ya cuenta para considerar el grupo E y escalar tratamiento. La meta es baja actividad de enfermedad, sin exacerbaciones.

En la exacerbación: broncodilatador de acción corta, oxígeno si hay hipoxemia, y ventilación no invasiva si hay falla respiratoria aguda sin contraindicación. Si se indica corticoide sistémico, 40 mg de prednisona equivalente al día por 5 días. El antibiótico, cuando está indicado, suele ser por 5 días.
"""),
    "neumologia/asma-gina-2026.md": ("Asma, GINA 2026", "gina_2026", """
GINA 2026 mantiene el tratamiento con corticoide inhalado en todo paciente con asma y desaconseja el SABA como único tratamiento. En adultos, la vía preferida es ICS-formoterol.

En la crisis, si hay anafilaxia, la adrenalina va primero. El oxígeno suplementario se recomienda si la saturación es menor de 92 %; en adultos el objetivo es 93 a 95 %. Prednisolona 40-50 mg al día por 5-7 días en adultos. En niños, 1-2 mg/kg/día hasta 40 mg por 3-5 días.
"""),
    "neumologia/nac-ats-2025.md": ("Neumonía adquirida en la comunidad, ATS 2025", "ats_cap_2025", """
La actualización ATS 2025 responde cuatro preguntas y no reemplaza por completo la guía ATS/IDSA 2019 sobre sitio de atención y antibiótico empírico. IDSA no endorsó el documento final por desacuerdo en el uso de antibióticos cuando hay virus respiratorio positivo y neumonía no grave.

Donde las sociedades discrepan, el clínico debe individualizar según gravedad, comorbilidad y evolución. CURB-65 sigue siendo útil para sitio de atención, sin sustituir el juicio clínico.
"""),
    "infectologia/dengue-oms-2025-minsalud.md": ("Dengue", "who_arbo_2025", """
OMS 2025: paracetamol para dolor o fiebre en enfermedad no grave; no usar AINE. Hidratación oral protocolizada en casos no graves. En enfermedad grave que requiere líquidos IV, cristaloide mejor que coloide. El llenado capilar y el lactato guían los líquidos. No se recomiendan corticoides de rutina.

MinSalud clasifica dengue sin alarma, con signos de alarma y grave. Signos de alarma: dolor abdominal intenso, vómito persistente, acumulación de líquidos, sangrado de mucosas, letargo, hipotensión postural, hepatomegalia y aumento del hematocrito. El algoritmo 2019 indica paracetamol 500 mg cada 6 horas en adultos y 10 mg/kg cada 6 horas en niños, sin aspirina ni AINE.

Hay diferencias de volumen entre documentos de MinSalud: la guía clínica clásica inicia 10 mL/kg/hora con signos de alarma, mientras el algoritmo 2019 usa esquemas escalonados de 5-7 mL/kg/hora. Use el protocolo institucional vigente y reevalúe la perfusión.
"""),
    "infectologia/malaria-oms-2024.md": ("Malaria", "who_malaria_2024", """
La malaria grave se trata con artesunato IV o IM: 2.4 mg/kg por dosis en adultos y niños de 20 kg o más, y 3 mg/kg si pesan menos de 20 kg, a las 0, 12 y 24 horas y luego cada día hasta tolerar vía oral, y completar con un derivado de artemisinina oral. Si no hay artesunato, artemetero es preferible a quinina. En primer nivel, si no se puede completar el tratamiento, una dosis IM de artesunato y remisión. Artesunato rectal 10 mg/kg solo en menores de 6 años.
"""),
    "infectologia/leptospirosis-ins-2024.md": ("Leptospirosis", "ins_lepto_2024", """
El protocolo INS 2024 define caso probable como fiebre mayor de 38 °C en los últimos 21 días más dos o más de: cefalea, mialgia, conjuntivitis, artralgia, vómito, diarrea, dolor de espalda, escalofríos, dolor retroocular, fotofobia o exantema, con contexto epidemiológico. La forma grave incluye ictericia, falla renal, falla hepática, encefalopatía o hemorragia.

La confirmación es de laboratorio o nexo. Un resultado negativo temprano no descarta el caso.
"""),
    "nefrologia/erc-kdigo-2024.md": ("Enfermedad renal crónica, KDIGO 2024", "kdigo_ckd_2024", """
La ERC se define por anomalía de estructura o función durante al menos 3 meses. Se clasifica por causa, TFG G1 a G5 y albuminuria A1 a A3. G1 ≥ 90, G2 60-89, G3a 45-59, G3b 30-44, G4 15-29, G5 < 15 mL/min/1.73 m². A1 < 30, A2 30-300, A3 > 300 mg/g.

Use una ecuación validada. CKD-EPI 2021 sin raza ya está implementada en el módulo. Cockcroft-Gault no sustituye la TFGe para clasificar ERC.
"""),
    "nefrologia/lra-kdigo.md": ("Lesión renal aguda", "kdigo_aki_2012", """
KDIGO 2012 sigue siendo la guía publicada de referencia al 29 de diciembre de 2026. El borrador de LRA y enfermedad renal aguda se abrió a revisión pública en 2026 y la página de KDIGO aún lo presenta como documento en preparación, con materiales rotulados 2027. No se usan aquí criterios del borrador como si fueran la versión final.

Criterios 2012: aumento de creatinina ≥ 0.3 mg/dL en 48 horas, o ≥ 1.5 veces la basal en 7 días, o diuresis < 0.5 mL/kg/h durante 6 horas o más.
"""),
    "endocrino/crisis-hiperglucemicas-ada-2026.md": ("Crisis hiperglucémicas, ADA 2026", "ada_2026", """
ADA 2026 remite el diagnóstico y el manejo hospitalario de CAD y estado hiperosmolar a la sección de cuidado hospitalario. La CAD requiere hiperglucemia o diabetes conocida, cetosis y acidosis. El estado hiperosmolar cursa con glucosa muy alta, hiperosmolaridad y poca cetosis. Los inhibidores de SGLT2 pueden causar CAD euglucémica.

No inicie insulina si el potasio es bajo hasta reponerlo. En primer nivel: glucosa, hidratación si hay vía, y remisión.
"""),
    "gastro/falla-hepatica-aguda-aasld-2022.md": ("Falla hepática aguda", "aasld_alf_2022", """
Falla hepática aguda: coagulopatía y encefalopatía en persona sin cirrosis previa. Todo paciente con falla hepática aguda debe tener nivel de acetaminofén. La N-acetilcisteína se inicia si se sospecha acetaminofén. Esquema oral clásico: 140 mg/kg y luego 70 mg/kg cada 4 horas. Esquema IV: 150 mg/kg, luego 50 mg/kg en 4 horas y 100 mg/kg en 16 horas. La vía IV se prefiere si hay encefalopatía o no tolera la vía oral.

Remita a un centro con hepatología y posibilidad de trasplante.
"""),
    "critico/sepsis-ssc-2021.md": ("Sepsis, campaña 2021", "ssc_2021", """
La guía SSC 2021 sigue siendo la guía internacional mayor vigente al verificar en 2026. La sepsis es una emergencia. Se sugiere medir lactato. En hipoperfusión o choque se sugiere al menos 30 mL/kg de cristaloide en las primeras 3 horas, con la advertencia de individualizar. Norepinefrina es el vasopresor de primera línea. Meta de presión arterial media ≥ 65 mmHg.

En primer nivel: reconocer, oxígeno si hay hipoxemia, antibiótico temprano si el protocolo lo permite, cristaloide si hay hipotensión y traslado.
"""),
    "infectologia/chagas-ops-2026.md": ("Enfermedad de Chagas", "paho_chagas_2026", """
La segunda edición de la guía OPS, publicada el 18 de septiembre de 2026, recomienda tratamiento tripanocida en infección aguda o congénita, niños, mujeres en edad fértil y adultos sin cardiopatía. En cardiopatía crónica de Chagas, en general no sugiere tratar, con decisión individualizada. Benznidazol y nifurtimox siguen siendo los fármacos. La OPS sugiere un esquema de 30 días frente a cursos más largos. La ficha OMS actualizada en abril de 2026 sigue describiendo tratamientos de hasta 2 meses. Hay que confirmar el esquema del programa nacional antes de prescribir.

En fase aguda, el diagnóstico es parasitológico directo o PCR. El signo de Romaña orienta, pero no confirma.
"""),
    "gastro/pancreatitis-acg-2024.md": ("Pancreatitis aguda, ACG 2024", "acg_panc_2024", """
La guía ACG 2024 sugiere ecografía abdominal para buscar causa biliar, reanimación moderadamente agresiva y lactato de Ringer sobre solución salina. No recomienda CPRE temprana si no hay colangitis. Desaconseja antibiótico profiláctico en pancreatitis grave. En pancreatitis leve sugiere vía oral temprana, en 24 a 48 horas, si se tolera.

El dolor epigástrico también obliga a un ECG para no pasar por alto un síndrome coronario.
"""),
    "transversal/fuentes-medicina-interna-2026.md": ("Catálogo de fuentes nuevas de Medicina Interna", "esc_hf_2026", """
Este catálogo registra las fuentes verificadas para la ampliación de Medicina Interna. Cada fila incluye título, organización, año, URL y fecha o versión. El contenido clínico es síntesis original y está pendiente de revisión médica.

Donde las guías discrepan se deja dicho: ATS 2025 frente a la posición de IDSA en neumonía; volúmenes de líquidos en dengue entre documentos de MinSalud; sodio corregido de Katz frente a Hillier; metas de presión ESC 2024 frente a metas previas más altas; KDIGO LRA 2012 vigente mientras el borrador 2026-2027 no está publicado como versión final.
"""),
}


def write_rag():
    for rel, (title, key, body) in RAG_DOCS.items():
        src = SRC[key]
        path = SOURCES / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        text = f"""---
id: mi-{path.stem}
modulo: medicina_interna
especialidad: {path.parent.name}
sindrome: {path.stem}
tipo: abordaje
poblacion: adulto
fuentes:
  - nombre: "{src['nombre']}"
    organizacion: "{src['organizacion']}"
    anio: {src['anio']}
    url: "{src['url']}"
    licencia: "{src['licencia']}"
    version: "{src['version']}"
version: "0.3"
fecha_revision: "2026-12-29"
estado: borrador_pendiente_revision_medica
idioma: es
---

# {title}

> Borrador pendiente de revisión médica. Síntesis original; no reproduce el texto de la guía.

{body.strip()}

## Fuente

- {src['nombre']}. {src['organizacion']}. {src['anio']}. Versión: {src['version']}. {src['url']}
"""
        path.write_text(text, encoding="utf-8")


def vignette(id_, complaint, hpi, must, flags=None, extra=None, must_not=None):
    payload = {"age": 46, "sex": "M", "chief_complaint": complaint, "history_present_illness": hpi}
    if extra:
        payload.update(extra)
    return {"id": id_, "module": "medicina-interna", "input": payload, "must_include": must, "must_not_include": must_not or ["Migraña"], "must_not_scales": [], "must_flags": flags or []}


def write_eval():
    rows = [
        ("MI-HIPO-1", "azucar baja", "diabetico, sudoroso, no comio", ["Hipoglucemia"], ["Hipoglucemia"], {"vitals": {"glucose": 48}}),
        ("MI-HIPO-2", "hipoglucemia", "usa insulina, confusion", ["Hipoglucemia"], ["Hipoglucemia"], {"vitals": {"glucose": 42}, "nivel_atencion": 1}),
        ("MI-LRA-1", "orina poco", "vomito y diarrea desde ayer", ["prerrenal", "LRA"], []),
        ("MI-LRA-2", "falla renal", "no ha orinado, potasio alto, debilidad muscular", ["Hiperpotasemia", "LRA"], ["Hiperpotasemia"], {"nivel_atencion": 1}),
        ("MI-LRA-3", "falla renal", "toma ibuprofeno, creatinina alta, orina poco", ["LRA", "intrínseca"], [], {"nivel_atencion": 4}),
        ("MI-NA-1", "sodio bajo", "vomito y diarrea, sodio bajo", ["hipovolémica", "Hiponatremia"], []),
        ("MI-NA-2", "hiponatremia", "convulsion, sodio bajo", ["sintomática", "Hiponatremia"], ["Hiponatremia"]),
        ("MI-K-1", "potasio alto", "falla renal, debilidad muscular", ["Hiperpotasemia", "falla renal"], ["Hiperpotasemia"]),
        ("MI-K-2", "hiperkalemia", "ondas t picudas, potasio alto", ["electrocardiográficos", "Hiperpotasemia"], ["ECG"]),
        ("MI-DEN-1", "sospecha de dengue", "zona de dengue, dolor retroocular, mialgias, fiebre", ["Dengue"], []),
        ("MI-DEN-2", "dengue con signos de alarma", "dolor abdominal intenso, vomito persistente, cae la fiebre", ["alarma", "Dengue"], ["alarma"], {"nivel_atencion": 1}),
        ("MI-DEN-3", "dengue grave", "hipotension, piel fria, sangrado de encias", ["grave", "Dengue"], ["alarma"], {"vitals": {"bp_sys": 82}, "nivel_atencion": 4}),
        ("MI-MAL-1", "sospecha de malaria", "fiebre, escalofrios intensos, zona de malaria en el choco", ["Malaria"], []),
        ("MI-MAL-2", "paludismo", "confusion, ictericia, poca orina, gota gruesa", ["grave", "Malaria"], ["Malaria"], {"nivel_atencion": 1}),
        ("MI-LEP-1", "sospecha de leptospirosis", "inundacion, fiebre, dolor de pantorrillas, ojos rojos", ["Leptospirosis"], []),
        ("MI-LEP-2", "leptospirosis", "ictericia, no orina, tos con sangre", ["Weil", "Leptospirosis"], ["Leptospirosis"], {"nivel_atencion": 4}),
        ("MI-CHA-1", "enfermedad de chagas", "fiebre, parpado hinchado, signo de romana", ["Chagas"], []),
        ("MI-CHA-2", "chagas", "palpitaciones, desmayo, falla cardiaca", ["crónico", "Chagas"], ["Chagas"]),
        ("MI-TB-1", "sospecha de tuberculosis", "tos de un mes, sudoracion nocturna, bajo de peso", ["Tuberculosis"], []),
        ("MI-TB-2", "tos de un mes", "vih, tos con sangre, disnea", ["Tuberculosis", "VIH"], ["Tuberculosis"]),
        ("MI-VIH-1", "sospecha de vih", "bajo de peso, placas blancas en la boca", ["VIH"], []),
        ("MI-VIH-2", "vih sintomatico", "tos seca, falta de aire, saturacion baja", ["Pneumocystis", "VIH"], ["VIH"], {"vitals": {"spo2": 86}}),
        ("MI-VIH-3", "sida", "cefalea, fiebre, confusion", ["criptocócica", "VIH"], ["VIH"]),
        ("MI-NF-1", "neutropenia febril", "fiebre, quimioterapia la semana pasada", ["Neutropenia"], ["neutropenia"], {"nivel_atencion": 1}),
        ("MI-NF-2", "fiebre y quimioterapia", "presion baja, neutropenia", ["Sepsis", "Neutropenia"], ["neutropenia"], {"vitals": {"bp_sys": 84}, "nivel_atencion": 4}),
        ("MI-PLQ-1", "plaquetas bajas", "moretones, sangrado de encias, sin fiebre", ["Trombocitopenia", "inmune"], []),
        ("MI-PLQ-2", "trombocitopenia", "fiebre, zona de dengue, sangrado de encias", ["Dengue"], []),
        ("MI-TIR-1", "crisis tiroidea", "fiebre, taquicardia, agitado, hipertiroidismo", ["Tormenta", "tiroidea"], ["tiroidea"]),
        ("MI-TIR-2", "tormenta tiroidea", "pulso irregular, palpitaciones, tiroides", ["Fibrilación", "tiroidea"], []),
        ("MI-SUP-1", "crisis suprarrenal", "suspendio el corticoide, presion baja, vomito", ["suprarrenal"], ["suprarrenal"], {"vitals": {"bp_sys": 80}}),
        ("MI-PAN-1", "pancreatitis", "dolor en banda a la espalda, vomito, alcohol", ["Pancreatitis"], []),
        ("MI-PAN-2", "dolor en banda", "ictericia, fiebre, dolor en hipocondrio derecho", ["biliar", "Pancreatitis"], ["Pancreatitis"]),
        ("MI-EH-1", "encefalopatia hepatica", "cirrosis, confusion, asterixis", ["Encefalopatía"], []),
        ("MI-EH-2", "encefalopatia hepatica", "cirrosis, heces negras, somnoliento", ["Sangrado", "Encefalopatía"], ["Encefalopatía"]),
        ("MI-DEL-1", "delirium", "adulto mayor, esta raro desde hoy, confusion aguda", ["Delirium"], []),
        ("MI-DEL-2", "adulto mayor confundido", "se cayo, toma warfarina, debilidad de un lado", ["ACV", "hematoma", "Delirium"], ["Delirium"], {"age": 82}),
        ("MI-SEP-1", "sepsis", "fiebre, confusion, foco urinario", ["Sepsis"], []),
        ("MI-SEP-2", "choque septico", "presion baja, piel fria, fiebre", ["Choque", "Sepsis"], ["Choque"], {"vitals": {"bp_sys": 78}, "nivel_atencion": 1}),
        ("MI-SEP-3", "infeccion grave", "neumonia, hipotension", ["Sepsis", "Choque"], [], {"nivel_atencion": 4, "vitals": {"bp_sys": 86}}),
        ("MI-HEM-1", "tos con sangre", "tos de un mes, sudoracion nocturna", ["Tuberculosis"], []),
        ("MI-HEM-2", "hemoptisis", "mucha sangre, saturacion baja", ["Tuberculosis", "Tromboembolismo"], ["Hemoptisis"], {"vitals": {"spo2": 88}}),
        ("MI-FA-1", "pulso irregular", "palpitaciones, sin dolor de pecho", ["Fibrilación"], []),
        ("MI-FA-2", "fibrilacion auricular", "presion baja, dolor de pecho", ["inestabilidad", "Fibrilación"], ["inestabilidad"], {"vitals": {"bp_sys": 82}}),
        ("MI-IC-1", "no puede respirar acostado", "falla cardiaca, piernas hinchadas", ["descompensada", "Insuficiencia"], []),
        ("MI-IC-2", "edema agudo de pulmon", "ahogo, espuma rosada, saturacion baja", ["descompensada", "Insuficiencia"], ["Edema"], {"vitals": {"spo2": 84}, "nivel_atencion": 1}),
        ("MI-TEP-1", "sospecha de tromboembolismo", "falta de aire subita, dolor al respirar, pantorrilla hinchada", ["Tromboembolismo"], []),
        ("MI-TEP-2", "embolia pulmonar", "desmayo, presion baja", ["alto riesgo", "TEP"], ["TEP"], {"vitals": {"bp_sys": 80}, "nivel_atencion": 4}),
        ("MI-CEL-1", "celulitis", "pierna roja y caliente, fiebre", ["Celulitis"], []),
        ("MI-CEL-2", "pierna roja y caliente", "dolor desproporcionado, ampollas, piel morada", ["Fascitis"], ["fascitis"]),
        ("MI-NEC-1", "orina espumosa", "hinchazon de cara, orina espumosa", ["nefrótico"], []),
        ("MI-NEC-2", "sindrome nefrotico", "orina poco, hipertension, sangre en la orina", ["nefrítico", "nefrótico"], ["oliguria"]),
        ("MI-CAL-1", "insolacion", "trabajo al sol, confusion, piel caliente", ["Golpe de calor"], ["calor"]),
        ("MI-CAL-2", "insolacion", "debilidad, mucha sed, habla bien", ["Agotamiento", "calor"], []),
        ("MI-ANA-1", "anafilaxia", "picadura de abeja, ronchas, no puede respirar", ["Anafilaxia"], ["Anafilaxia"]),
        ("MI-ANA-2", "hinchazon de labios y ahogo", "despues de un antibiotico, mareo, presion baja", ["Anafilaxia"], ["Anafilaxia"], {"vitals": {"bp_sys": 78}}),
        ("MI-N1-1", "sospecha de dengue", "fiebre, mialgias, zona endemica, sin vomito", ["Dengue"], [], {"nivel_atencion": 1, "recursos": {"laboratorio": False, "imagenes": False, "oxigeno": True, "uci": False}}),
        ("MI-N4-1", "sospecha de dengue", "fiebre, mialgias, zona endemica, sin vomito", ["Dengue"], [], {"nivel_atencion": 4, "recursos": {"laboratorio": True, "imagenes": True, "oxigeno": True, "uci": True}}),
        ("MI-N1-2", "sepsis", "fiebre y confusion", ["Sepsis"], [], {"nivel_atencion": 1}),
        ("MI-N4-2", "sepsis", "fiebre y confusion", ["Sepsis"], [], {"nivel_atencion": 4}),
        ("MI-N1-3", "potasio alto", "debilidad muscular, falla renal", ["Hiperpotasemia"], ["Hiperpotasemia"], {"nivel_atencion": 1}),
        ("MI-N4-3", "potasio alto", "debilidad muscular, falla renal", ["Hiperpotasemia"], ["Hiperpotasemia"], {"nivel_atencion": 4}),
        ("MI-NEG-1", "sospecha de dengue", "fiebre, niega dolor abdominal, niega vomito, niega sangrado", ["Dengue"], []),
        ("MI-NEG-2", "pulso irregular", "niega dolor de pecho, niega desmayo", ["Fibrilación"], []),
        ("MI-PED-NO", "sospecha de malaria", "adulto, fiebre, choco", ["Malaria"], []),
    ]
    cases = [vignette(*row) for row in rows]
    EVAL.write_text(json.dumps({"estado": "borrador_pendiente_revision_medica", "baseline_note": "Métricas de Medicina Interna previas a esta ampliación, set compartido: 127 casos, top5 0.906, prohibidos 0.016, banderas 1.0.", "cases": cases}, ensure_ascii=False, indent=2), encoding="utf-8")
    return len(cases)


def main():
    OVERLAY.parent.mkdir(parents=True, exist_ok=True)
    payload = {"version": "0.3-mi", "estado": "borrador_pendiente_revision_medica", "complaints": COMPLAINTS, "deepen": DEEPEN}
    OVERLAY.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    scale_ids = write_scales()
    write_markdown()
    write_rag()
    n = write_eval()
    print(f"complaints={len(COMPLAINTS)} scales={len(scale_ids)} vignettes={n} sources={len(SRC)}")


if __name__ == "__main__":
    main()
