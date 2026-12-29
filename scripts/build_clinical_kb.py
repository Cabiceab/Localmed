#!/usr/bin/env python3
"""Genera el catálogo de motivos de consulta y las fuentes RAG asociadas.

Síntesis original en español. Pendiente de revisión médica.
No copia texto literal de guías con derechos de autor.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_JSON = ROOT / "knowledge-base" / "clinical" / "chief_complaints.json"

SRC = {
    "ichd": {"nombre": "International Classification of Headache Disorders, 3rd edition", "organizacion": "International Headache Society", "anio": 2018, "url": "https://ichd-3.org/", "licencia": "Referencia bibliográfica (síntesis original)"},
    "snnoop": {"nombre": "SNNOOP10 list of red and orange flags for secondary headache", "organizacion": "Do TP et al., Neurology", "anio": 2019, "url": "https://n.neurology.org/content/92/3/134", "licencia": "Referencia bibliográfica (síntesis original)"},
    "aha_chest": {"nombre": "2021 AHA/ACC Guideline for the Evaluation and Diagnosis of Chest Pain", "organizacion": "AHA / ACC", "anio": 2021, "url": "https://www.ahajournals.org/doi/10.1161/CIR.0000000000001029", "licencia": "Referencia bibliográfica (síntesis original)"},
    "esc_acs": {"nombre": "2023 ESC Guidelines for acute coronary syndromes", "organizacion": "European Society of Cardiology", "anio": 2023, "url": "https://www.escardio.org/Guidelines", "licencia": "Referencia bibliográfica (síntesis original)"},
    "nice_pe": {"nombre": "Venous thromboembolic diseases: diagnosis and management", "organizacion": "NICE", "anio": 2020, "url": "https://www.nice.org.uk/guidance/ng158", "licencia": "Referencia bibliográfica (síntesis original)"},
    "ats_cap": {"nombre": "Diagnosis and Treatment of Adults with Community-acquired Pneumonia", "organizacion": "ATS / IDSA", "anio": 2019, "url": "https://www.atsjournals.org/doi/10.1164/rccm.201908-1581ST", "licencia": "Referencia bibliográfica (síntesis original)"},
    "gold": {"nombre": "Global Strategy for Prevention, Diagnosis and Management of COPD", "organizacion": "GOLD", "anio": 2024, "url": "https://goldcopd.org/", "licencia": "Referencia bibliográfica (síntesis original)"},
    "gina": {"nombre": "Global Strategy for Asthma Management and Prevention", "organizacion": "GINA", "anio": 2024, "url": "https://ginasthma.org/", "licencia": "Referencia bibliográfica (síntesis original)"},
    "esc_hf": {"nombre": "2021 ESC Guidelines for the diagnosis and treatment of acute and chronic heart failure", "organizacion": "ESC", "anio": 2021, "url": "https://www.escardio.org/Guidelines", "licencia": "Referencia bibliográfica (síntesis original)"},
    "ssc": {"nombre": "Surviving Sepsis Campaign International Guidelines", "organizacion": "SCCM / ESICM", "anio": 2021, "url": "https://www.sccm.org/SurvivingSepsisCampaign/Guidelines", "licencia": "Referencia bibliográfica (síntesis original)"},
    "idsa_uti": {"nombre": "Clinical practice guidelines for urinary tract infection", "organizacion": "IDSA", "anio": 2011, "url": "https://www.idsociety.org/practice-guideline/uti/", "licencia": "Referencia bibliográfica (síntesis original)"},
    "wses_appy": {"nombre": "WSES Jerusalem guidelines for diagnosis and treatment of acute appendicitis", "organizacion": "World Society of Emergency Surgery", "anio": 2020, "url": "https://wjes.biomedcentral.com/articles/10.1186/s13017-020-00306-3", "licencia": "CC BY 4.0 (síntesis original con atribución)"},
    "tokyo": {"nombre": "Tokyo Guidelines 2018 for acute cholangitis and cholecystitis", "organizacion": "TG18", "anio": 2018, "url": "https://www.jshbps.jp/modules/en/index.php?content_id=47", "licencia": "Referencia bibliográfica (síntesis original)"},
    "acog_pe": {"nombre": "Gestational Hypertension and Preeclampsia. Practice Bulletin 222", "organizacion": "ACOG", "anio": 2020, "url": "https://www.acog.org/clinical/clinical-guidance/practice-bulletin/articles/2020/06/gestational-hypertension-and-preeclampsia", "licencia": "Referencia bibliográfica (síntesis original)"},
    "acog_bleed": {"nombre": "Early Pregnancy Loss and ectopic pregnancy guidance", "organizacion": "ACOG", "anio": 2018, "url": "https://www.acog.org/", "licencia": "Referencia bibliográfica (síntesis original)"},
    "who_imci": {"nombre": "Integrated Management of Childhood Illness chart booklet", "organizacion": "OMS / OPS", "anio": 2014, "url": "https://www.who.int/publications/i/item/9789241506823", "licencia": "Documento público OMS (síntesis original)"},
    "aap_fever": {"nombre": "Evaluation and Management of Well-Appearing Febrile Infants", "organizacion": "American Academy of Pediatrics", "anio": 2021, "url": "https://publications.aap.org/pediatrics", "licencia": "Referencia bibliográfica (síntesis original)"},
    "nice_fever": {"nombre": "Fever in under 5s: assessment and initial management", "organizacion": "NICE", "anio": 2019, "url": "https://www.nice.org.uk/guidance/ng143", "licencia": "Referencia bibliográfica (síntesis original)"},
    "aap_bili": {"nombre": "Clinical Practice Guideline Revision: Management of Hyperbilirubinemia in the Newborn Infant 35 or More Weeks of Gestation", "organizacion": "AAP", "anio": 2022, "url": "https://publications.aap.org/pediatrics", "licencia": "Referencia bibliográfica (síntesis original)"},
    "aha_stroke": {"nombre": "Guidelines for the Early Management of Patients With Acute Ischemic Stroke", "organizacion": "AHA / ASA", "anio": 2019, "url": "https://www.ahajournals.org/doi/10.1161/STR.0000000000000211", "licencia": "Referencia bibliográfica (síntesis original)"},
    "ilae": {"nombre": "Operational classification of seizure types and status epilepticus guidance", "organizacion": "ILAE", "anio": 2017, "url": "https://www.ilae.org/", "licencia": "Referencia bibliográfica (síntesis original)"},
    "nice_back": {"nombre": "Low back pain and sciatica in over 16s", "organizacion": "NICE", "anio": 2016, "url": "https://www.nice.org.uk/guidance/ng59", "licencia": "Referencia bibliográfica (síntesis original)"},
    "esc_syncope": {"nombre": "2018 ESC Guidelines for the diagnosis and management of syncope", "organizacion": "ESC", "anio": 2018, "url": "https://www.escardio.org/Guidelines", "licencia": "Referencia bibliográfica (síntesis original)"},
    "bsg_gib": {"nombre": "Management of acute upper and lower gastrointestinal bleeding", "organizacion": "BSG / ESGE", "anio": 2021, "url": "https://www.bsg.org.uk/clinical-resource/acute-upper-gi-bleeding/", "licencia": "Referencia bibliográfica (síntesis original)"},
    "ada": {"nombre": "Standards of Care in Diabetes — hyperglycemic crises", "organizacion": "American Diabetes Association", "anio": 2024, "url": "https://diabetesjournals.org/care", "licencia": "Referencia bibliográfica (síntesis original)"},
    "aha_htn": {"nombre": "Hypertensive crisis and target-organ damage guidance", "organizacion": "AHA / ESC", "anio": 2018, "url": "https://www.ahajournals.org/", "licencia": "Referencia bibliográfica (síntesis original)"},
    "who_paho_dengue": {"nombre": "Dengue: guías para la atención de enfermos en la Región de las Américas", "organizacion": "OPS / OMS", "anio": 2016, "url": "https://www.paho.org/", "licencia": "Documento público OPS (síntesis original)"},
    "atls": {"nombre": "Advanced Trauma Life Support principles", "organizacion": "American College of Surgeons", "anio": 2018, "url": "https://www.facs.org/quality-programs/trauma/education/advanced-trauma-life-support/", "licencia": "Referencia bibliográfica (síntesis original)"},
    "who_poison": {"nombre": "Guidelines for poison centre and initial toxicology care", "organizacion": "OMS", "anio": 2020, "url": "https://www.who.int/health-topics/chemical-safety", "licencia": "Documento público OMS (síntesis original)"},
    "aaao": {"nombre": "Preferred Practice Pattern: Conjunctivitis and acute angle-closure crisis", "organizacion": "American Academy of Ophthalmology", "anio": 2023, "url": "https://www.aao.org/education/preferred-practice-pattern", "licencia": "Referencia bibliográfica (síntesis original)"},
    "idsa_ssti": {"nombre": "Practice Guidelines for the Diagnosis and Management of Skin and Soft Tissue Infections", "organizacion": "IDSA", "anio": 2014, "url": "https://www.idsociety.org/practice-guideline/skin-and-soft-tissue-infections/", "licencia": "Referencia bibliográfica (síntesis original)"},
    "esc_af": {"nombre": "2020 ESC Guidelines for the diagnosis and management of atrial fibrillation", "organizacion": "ESC", "anio": 2020, "url": "https://www.escardio.org/Guidelines", "licencia": "Referencia bibliográfica (síntesis original)"},
    "kdigo": {"nombre": "KDIGO Clinical Practice Guideline for Acute Kidney Injury", "organizacion": "KDIGO", "anio": 2012, "url": "https://kdigo.org/guidelines/acute-kidney-injury/", "licencia": "Referencia bibliográfica (síntesis original)"},
    "minsalud": {"nombre": "Guías de práctica clínica del Ministerio de Salud y Protección Social de Colombia (síntesis de abordaje)", "organizacion": "MinSalud Colombia", "anio": 2013, "url": "https://www.minsalud.gov.co/", "licencia": "Documento público gubernamental Colombia (síntesis original)"},
    "who_anemia": {"nombre": "Haemoglobin concentrations for the diagnosis of anaemia and assessment of severity", "organizacion": "OMS", "anio": 2011, "url": "https://www.who.int/publications/i/item/WHO-NMH-NHD-MNM-11.1", "licencia": "Documento público OMS (síntesis original)"},
    "idsa_pharyngitis": {"nombre": "Clinical Practice Guideline for the Diagnosis and Management of Group A Streptococcal Pharyngitis", "organizacion": "IDSA", "anio": 2012, "url": "https://www.idsociety.org/practice-guideline/streptococcal-pharyngitis/", "licencia": "Referencia bibliográfica (síntesis original)"},
    "aap_aom": {"nombre": "The Diagnosis and Management of Acute Otitis Media", "organizacion": "AAP", "anio": 2013, "url": "https://publications.aap.org/pediatrics", "licencia": "Referencia bibliográfica (síntesis original)"},
    "bts_pleo": {"nombre": "Pleural disease guideline", "organizacion": "British Thoracic Society", "anio": 2023, "url": "https://www.brit-thoracic.org.uk/quality-improvement/guidelines/pleural-disease/", "licencia": "Referencia bibliográfica (síntesis original)"},
    "nice_jaundice": {"nombre": "Jaundice in newborn babies under 28 days", "organizacion": "NICE", "anio": 2010, "url": "https://www.nice.org.uk/guidance/cg98", "licencia": "Referencia bibliográfica (síntesis original)"},
    "who_diarrhea": {"nombre": "The treatment of diarrhoea: a manual for physicians and other senior health workers", "organizacion": "OMS", "anio": 2005, "url": "https://www.who.int/publications/i/item/9241593180", "licencia": "Documento público OMS (síntesis original)"},
    "surviving_peds": {"nombre": "Surviving Sepsis Campaign International Guidelines for the Management of Septic Shock and Sepsis-Associated Organ Dysfunction in Children", "organizacion": "SCCM / ESICM", "anio": 2020, "url": "https://www.sccm.org/", "licencia": "Referencia bibliográfica (síntesis original)"},
    "nice_head_injury": {"nombre": "Head injury: assessment and early management", "organizacion": "NICE", "anio": 2023, "url": "https://www.nice.org.uk/guidance/ng232", "licencia": "Referencia bibliográfica (síntesis original)"},
    "who_mhgap": {"nombre": "mhGAP Intervention Guide", "organizacion": "OMS", "anio": 2016, "url": "https://www.who.int/publications/i/item/9789241549790", "licencia": "Documento público OMS (síntesis original)"},
    "rcog_vte": {"nombre": "Reducing the Risk of Venous Thromboembolism during Pregnancy and the Puerperium", "organizacion": "RCOG", "anio": 2015, "url": "https://www.rcog.org.uk/guidance/browse-all-guidance/green-top-guidelines/", "licencia": "Referencia bibliográfica (síntesis original)"},
    "who_anc": {"nombre": "WHO recommendations on antenatal care for a positive pregnancy experience", "organizacion": "OMS", "anio": 2016, "url": "https://www.who.int/publications/i/item/9789241549912", "licencia": "Documento público OMS (síntesis original)"},
    "figo_pph": {"nombre": "FIGO recommendations on postpartum hemorrhage", "organizacion": "FIGO", "anio": 2022, "url": "https://www.figo.org/", "licencia": "Referencia bibliográfica (síntesis original)"},
    "nice_pid": {"nombre": "Pelvic inflammatory disease and ectopic pregnancy safety-netting (síntesis de abordaje)", "organizacion": "NICE / BASHH", "anio": 2019, "url": "https://www.bashh.org/guidelines", "licencia": "Referencia bibliográfica (síntesis original)"},
    "easl_liver": {"nombre": "EASL Clinical Practice Guidelines on acute-on-chronic liver failure and jaundice approach (síntesis)", "organizacion": "EASL", "anio": 2023, "url": "https://easl.eu/publications/clinical-practice-guidelines/", "licencia": "Referencia bibliográfica (síntesis original)"},
    "aha_palp": {"nombre": "Evaluation of palpitations and atrial fibrillation initial approach (síntesis ESC/AHA)", "organizacion": "ESC / AHA", "anio": 2020, "url": "https://www.escardio.org/Guidelines", "licencia": "Referencia bibliográfica (síntesis original)"},
    "nice_rash": {"nombre": "Sepsis and meningococcal disease recognition; feverish illness", "organizacion": "NICE", "anio": 2019, "url": "https://www.nice.org.uk/guidance/ng143", "licencia": "Referencia bibliográfica (síntesis original)"},
    "acr_red_eye": {"nombre": "Acute eye pain and red eye emergency approach (síntesis AAO)", "organizacion": "AAO", "anio": 2023, "url": "https://www.aao.org/", "licencia": "Referencia bibliográfica (síntesis original)"},
    "who_malaria": {"nombre": "WHO Guidelines for malaria", "organizacion": "OMS", "anio": 2023, "url": "https://www.who.int/publications/i/item/guidelines-for-malaria", "licencia": "Documento público OMS (síntesis original)"},
    "who_tb": {"nombre": "WHO consolidated guidelines on tuberculosis", "organizacion": "OMS", "anio": 2022, "url": "https://www.who.int/publications/i/item/9789240048126", "licencia": "Documento público OMS (síntesis original)"},
    "gold_asthma_peds": {"nombre": "Bronchiolitis and pediatric pneumonia initial assessment (AIEPI / AAP síntesis)", "organizacion": "OMS / AAP", "anio": 2014, "url": "https://www.who.int/", "licencia": "Documento público (síntesis original)"},
    "nice_meningitis": {"nombre": "Meningitis (bacterial) and meningococcal disease: recognition, diagnosis and management", "organizacion": "NICE", "anio": 2024, "url": "https://www.nice.org.uk/guidance/ng240", "licencia": "Referencia bibliográfica (síntesis original)"},
    "aha_bls": {"nombre": "Adult and pediatric basic life support: ABC, oxygen, glucose, naloxone when indicated", "organizacion": "AHA", "anio": 2020, "url": "https://cpr.heart.org/", "licencia": "Referencia bibliográfica (síntesis original)"},
}


def S(*keys):
    return [SRC[k] for k in keys]


def D(id_, name, kind, base, supports, against=None, reasoning="", test="", **extra):
    item = {
        "id": id_,
        "name": name,
        "kind": kind,
        "base": base,
        "supports": [{"finding": a, "weight": b, "reason": c} for a, b, c in supports],
        "against": [{"finding": a, "weight": b, "reason": c} for a, b, c in (against or [])],
        "reasoning": reasoning or name,
        "suggested_test": test or "Anamnesis y examen dirigidos; estudios según nivel de atención.",
    }
    item.update(extra)
    return item


def RF(id_, label, findings, reason, action, severity="alta", match="any"):
    return {"id": id_, "label": label, "findings": findings, "reason": reason, "action": action, "severity": severity, "match": match}


def SC(id_, reason, when=None, modules=None):
    item = {"id": id_, "reason": reason, "when": when or ["siempre"]}
    if modules:
        item["modules"] = modules
    return item


def complaint(**kwargs):
    kwargs.setdefault("fields", [])
    kwargs.setdefault("questions", [])
    kwargs.setdefault("scales", [])
    kwargs.setdefault("red_flags", [])
    kwargs.setdefault("management", {})
    kwargs.setdefault("sources", [])
    kwargs.setdefault("modules", ["medicina-interna"])
    return kwargs


COMPLAINTS = []

COMPLAINTS.append(complaint(
    id="cefalea",
    label="Cefalea",
    synonyms=["cefalea", "dolor de cabeza", "dolor de caberza", "jaqueca", "migraña", "migrana", "dolor de cabeza y vomito", "dolor de cabeza y vómito"],
    modules=["medicina-interna", "pediatria", "ginecologia_obstetricia"],
    fields=[
        {"id": "inicio_cefalea", "label": "¿El dolor llegó al máximo en segundos o minutos?", "why": "Una cefalea en trueno obliga a descartar hemorragia subaracnoidea."},
        {"id": "fiebre_rigidez", "label": "¿Hay fiebre, rigidez de nuca o manchas en la piel?", "why": "Orienta a meningitis o meningococcemia."},
        {"id": "deficit", "label": "¿Hay debilidad, dificultad para hablar o alteración visual nueva?", "why": "Sugiere evento vascular o masa."},
        {"id": "embarazo_cefalea", "label": "¿Hay embarazo o puerperio reciente?", "why": "Cambia el diferencial: preeclampsia, trombosis venosa cerebral."},
    ],
    differentials=[
        D("migrana", "Migraña", "common", 4.2, [("unilateral", 1.6, "Dolor hemicraneal"), ("fotofobia", 1.4, "Fotofobia"), ("fonofobia", 1.0, "Fonofobia"), ("nausea", 1.2, "Náuseas"), ("vomito", 1.0, "Vómito"), ("aura", 1.8, "Aura visual o sensitiva")], [("fiebre", 1.5, "La fiebre aleja una migraña no complicada"), ("rigidez_nuca", 2.5, "El meningismo no es propio de la migraña"), ("inicio_thunderclap", 2.5, "El inicio en trueno no es migraña")], "Cefalea recurrente con náuseas, foto/fonofobia y a veces aura.", "Diario de cefalea; neuroimagen solo si hay banderas SNNOOP10."),
        D("tensional", "Cefalea tensional", "common", 3.6, [("bilateral_opresiva", 2.0, "Dolor opresivo en banda"), ("nausea", 0.2, "Puede haber náusea leve")], [("vomito", 1.4, "El vómito es poco habitual en la tensional"), ("fotofobia", 0.6, "Foto/fonofobia marcadas alejan la tensional pura"), ("fiebre", 1.5, "Fiebre sugiere otra causa")], "Dolor bilateral opresivo, sin vómito ni aura.", "Revisar analgesia excesiva y signos de alarma."),
        D("hsa", "Hemorragia subaracnoidea", "cant_miss", 2.4, [("inicio_thunderclap", 4.0, "Inicio súbito, máximo en segundos"), ("vomito", 1.2, "Vómito al inicio"), ("rigidez_nuca", 1.6, "Rigidez de nuca"), ("alteracion_conciencia", 1.5, "Compromiso de conciencia"), ("peor_esfuerzo", 1.0, "Inicio con esfuerzo")], [("bilateral_opresiva", 0.8, "Patrón tensional crónico aleja HSA")], "Cefalea en trueno: emergencia hasta demostrar lo contrario.", "TC de cráneo urgente; si es negativa y la sospecha es alta, punción lumbar según protocolo y nivel."),
        D("meningitis", "Meningitis o encefalitis", "cant_miss", 2.2, [("fiebre", 2.2, "Fiebre"), ("rigidez_nuca", 2.8, "Rigidez de nuca"), ("fotofobia", 1.0, "Fotofobia"), ("alteracion_conciencia", 1.8, "Confusión o somnolencia"), ("petequias", 2.5, "Petequias o púrpura"), ("convulsion", 1.4, "Convulsión")], [("bilateral_opresiva", 0.4, "Cefalea tensional aislada es menos probable")], "Cefalea + fiebre + meningismo o alteración de conciencia.", "No retrasar antibiótico si hay sospecha alta; remisión si no hay capacidad de punción y manejo."),
        D("masa_hic", "Hipertensión intracraneana o masa", "cant_miss", 1.8, [("vomito", 1.3, "Vómito, a veces matutino"), ("papiledema", 3.0, "Papiledema"), ("deficit_focal", 2.2, "Déficit focal"), ("peor_esfuerzo", 1.4, "Empeora con Valsalva o al acostarse"), ("cancer", 1.6, "Antecedente de cáncer"), ("cambio_patron", 1.2, "Cefalea nueva o cambio de patrón")], [], "Cefalea progresiva con vómito, papiledema o déficit.", "Fondo de ojo y neuroimagen según disponibilidad; remisión si hay papiledema o déficit."),
        D("emergencia_hta", "Emergencia hipertensiva", "cant_miss", 1.6, [("hipertension", 2.4, "Presión arterial muy elevada"), ("vomito", 0.8, "Vómito"), ("vision_alterada", 1.4, "Alteración visual"), ("alteracion_conciencia", 1.4, "Encefalopatía"), ("deficit_focal", 1.5, "Déficit neurológico")], [], "Cefalea con PA muy alta y daño de órgano blanco.", "Confirmar PA en ambos brazos; buscar déficit, dolor torácico y edema pulmonar."),
        D("co", "Intoxicación por monóxido de carbono", "cant_miss", 1.2, [("exposicion_co", 4.0, "Brasero, calentador, incendio o varios afectados"), ("nausea", 0.8, "Náuseas"), ("vomito", 0.8, "Vómito"), ("mareo", 1.0, "Mareo"), ("alteracion_conciencia", 1.2, "Confusión")], [], "Cefalea + náuseas en ambiente cerrado o con combustión.", "Retirar de la fuente, oxígeno al 100 % y carboxihemoglobina si está disponible."),
        D("sinusitis", "Sinusitis aguda", "common", 2.0, [("dolor_facial", 2.2, "Dolor facial o en senos"), ("secrecion_nasal", 1.8, "Congestión o secreción"), ("fiebre", 0.8, "Fiebre")], [("rigidez_nuca", 1.5, "Meningismo no se explica solo por sinusitis")], "Dolor facial con congestión nasal.", "Examen de senos y signos de complicación orbitaria o neurológica."),
        D("preeclampsia", "Preeclampsia / eclampsia", "cant_miss", 1.4, [("embarazo", 3.5, "Embarazo o puerperio"), ("hipertension", 2.0, "Hipertensión"), ("fosfenos", 1.8, "Fosfenos o visión borrosa"), ("epigastrio", 1.6, "Epigastralgia"), ("vomito", 0.8, "Vómito")], [], "Cefalea en gestante o puérpera: medir PA y buscar criterios de severidad.", "PA, proteinuria si hay laboratorio, y remisión obstétrica si PA ≥ 140/90 o síntomas de severidad.", requires_pregnancy=True),
        D("glaucoma", "Glaucoma agudo de ángulo cerrado", "cant_miss", 1.3, [("ojo_doloroso_halos", 3.2, "Dolor ocular, halos, ojo rojo"), ("vision_alterada", 1.6, "Visión borrosa"), ("vomito", 1.0, "Náuseas o vómito"), ("ojo_rojo", 1.4, "Ojo rojo")], [], "Cefalea con ojo rojo doloroso y halos.", "Pupila media dilatada, dureza ocular; remisión oftalmológica urgente."),
        D("arteritis", "Arteritis de células gigantes", "cant_miss", 1.1, [("edad_mayor_50", 2.0, "Edad mayor de 50 años"), ("vision_alterada", 1.8, "Síntomas visuales"), ("cambio_patron", 1.0, "Cefalea nueva")], [], "Cefalea nueva en mayor de 50 años, sobre todo con síntomas visuales o claudicación mandibular.", "VSG/PCR si hay laboratorio; no retrasar corticoides si hay pérdida visual.", adult_only=True),
        D("tvc", "Trombosis venosa cerebral", "cant_miss", 1.2, [("embarazo", 2.0, "Puerperio o embarazo"), ("anticonceptivos", 1.4, "Anticonceptivos"), ("convulsion", 1.6, "Convulsión"), ("deficit_focal", 1.6, "Déficit focal"), ("papiledema", 1.4, "Papiledema")], [], "Cefalea subaguda con convulsión, déficit o papiledema, sobre todo en puerperio.", "Neuroimagen venosa en nivel con tomografía o resonancia."),
    ],
    red_flags=[
        RF("RF-CEF-TRUENO", "Cefalea en trueno", ["inicio_thunderclap"], "Inicio súbito de máxima intensidad: descartar hemorragia subaracnoidea.", "Estabilizar, neuroimagen urgente y remisión si no hay TC.", "critica"),
        RF("RF-CEF-MENING", "Meningismo, fiebre o púrpura", ["rigidez_nuca", "petequias", "fiebre"], "Cefalea con fiebre, rigidez o manchas: posible infección del SNC.", "ABC, antibiótico si la sospecha es alta y traslado.", "critica"),
        RF("RF-CEF-FOCAL", "Déficit neurológico o papiledema", ["deficit_focal", "papiledema", "alteracion_conciencia"], "Hay compromiso neurológico.", "Glucometría, vía aérea y neuroimagen o remisión.", "critica"),
        RF("RF-CEF-EMB", "Cefalea en embarazo o puerperio", ["embarazo"], "En gestante o puérpera la cefalea puede ser preeclampsia o trombosis venosa.", "Medir PA y remitir a obstetricia si hay hipertensión o síntomas visuales.", "alta"),
        RF("RF-CEF-SNNOOP", "Banderas SNNOOP10", ["inmunosupresion", "cancer", "trauma", "anticoagulacion", "edad_mayor_50", "cambio_patron", "peor_esfuerzo"], "Hay al menos una bandera de cefalea secundaria (SNNOOP10).", "No atribuir a migraña sin reevaluar; ampliar estudio según el recurso.", "alta"),
        RF("RF-CEF-OJO", "Ojo rojo doloroso con halos", ["ojo_doloroso_halos", "ojo_rojo"], "Sospecha de glaucoma agudo.", "Remisión oftalmológica el mismo día.", "alta"),
        RF("RF-CEF-CO", "Posible monóxido de carbono", ["exposicion_co"], "Cefalea en contexto de combustión.", "Oxígeno y retirar de la fuente.", "critica"),
    ],
    scales=[
        SC("glasgow_coma", "Si hay somnolencia, confusión o sospecha de hemorragia o infección del SNC, Glasgow documenta la conciencia. Es opcional.", ["alteracion_conciencia", "convulsion", "inicio_thunderclap"]),
    ],
    questions=[
        "¿El dolor empezó de golpe y llegó al máximo en menos de un minuto?",
        "¿Es la peor cefalea de su vida o distinta a las habituales?",
        "¿Hay fiebre, rigidez de nuca, manchas, vómito persistente o visión doble?",
        "¿Hay debilidad, dificultad para hablar o convulsión?",
        "¿Está embarazada, en puerperio, anticoagulada o inmunosuprimida?",
        "¿Hubo golpe reciente, o exposición a brasero, calentador o incendio?",
        "¿El ojo está rojo y duele, o ve halos?",
        "¿Qué analgésicos ha tomado y con qué frecuencia?",
    ],
    management={
        "now": [
            "Mida presión arterial, temperatura, glucemia si hay alteración de conciencia, y examine pupilas, nuca, fuerza y fondo de ojo si puede.",
            "Si no hay banderas y el patrón es de migraña o tensional, ofrezca analgesia adecuada, hidratación y un ambiente oscuro; evite opioides de rutina.",
            "No diagnostique migraña si hay fiebre, meningismo, déficit, papiledema, inicio en trueno o embarazo con hipertensión.",
        ],
        "level1": ["En primer nivel, priorice signos vitales, examen neurológico básico y decisión de remisión. No espere un laboratorio para trasladar una cefalea en trueno o con meningismo."],
        "workup_basic": ["Signos vitales y examen neurológico", "Glucometría si hay confusión", "Prueba de embarazo en mujer en edad fértil si está disponible"],
        "workup_lab": ["Hemograma, PCR o VSG según sospecha", "Prueba de embarazo", "Carboxihemoglobina si hay exposición a combustión"],
        "workup_imaging": ["TC de cráneo si hay trueno, déficit, trauma o alteración de conciencia"],
        "refer": [
            "Remita de inmediato si hay trueno, meningismo, déficit, papiledema, Glasgow bajo, ojo rojo doloroso o cefalea de gestante con PA elevada.",
            "Remita si la cefalea es nueva después de los 50 años, progresiva, o no cede y hay banderas SNNOOP10.",
        ],
        "level4": ["En cuarto nivel: neuroimagen, punción lumbar si está indicada, y valoración por neurología, neurocirugía u obstetricia según el caso."],
    },
    sources=S("ichd", "snnoop", "nice_meningitis", "acog_pe", "aaao", "minsalud"),
))

# The rest of complaints are appended below by COMPLAINTS.extend in this same file.
# To keep the generator readable, remaining syndromes are defined next.

def add_more():
    C = COMPLAINTS.append
    C(complaint(
        id="dolor_toracico", label="Dolor torácico",
        synonyms=["dolor toracico", "dolor torácico", "dolor de pecho", "dolor precordial", "opresion toracica", "dolor retroesternal"],
        modules=["medicina-interna", "cirugia-general"],
        differentials=[
            D("sca", "Síndrome coronario agudo", "cant_miss", 4.0, [("dolor_opresivo", 2.2, "Dolor opresivo"), ("irradiacion_brazo", 1.6, "Irradiación a brazo, cuello o mandíbula"), ("diaforesis", 1.6, "Diaforesis"), ("disnea", 1.0, "Disnea"), ("nausea", 0.8, "Náuseas"), ("antecedente_diabetes", 0.8, "Diabetes")], [("dolor_pleuritico", 1.0, "El dolor pleurítico aislado aleja SCA típico")], "Dolor opresivo con síntomas vegetativos o equivalentes.", "ECG de 12 derivaciones en los primeros 10 minutos."),
            D("diseccion", "Síndrome aórtico agudo", "cant_miss", 1.8, [("dolor_desgarrante", 3.0, "Dolor desgarrante"), ("asimetria_pulsos", 2.4, "Asimetría de pulsos o de PA"), ("deficit_focal", 1.4, "Déficit neurológico"), ("hipertension", 1.0, "Hipertensión")], [], "Dolor desgarrante o con déficit de pulsos.", "PA en ambos brazos; angio-TC si está disponible; remisión."),
            D("tep", "Tromboembolismo pulmonar", "cant_miss", 2.0, [("disnea", 1.6, "Disnea"), ("dolor_pleuritico", 1.8, "Dolor pleurítico"), ("sincope", 1.4, "Síncope"), ("hemoptisis", 1.6, "Hemoptisis"), ("tvp_signos", 1.8, "Signos de TVP"), ("viaje_inmovilidad", 1.2, "Inmovilidad, viaje o posoperatorio"), ("cancer", 1.0, "Cáncer")], [], "Dolor pleurítico o disnea súbita con factores trombóticos.", "Wells/PERC solo si se llenan; dímero D o angio-TC según nivel."),
            D("neumotorax", "Neumotórax", "cant_miss", 1.6, [("dolor_pleuritico", 1.6, "Dolor pleurítico súbito"), ("disnea", 1.4, "Disnea"), ("murmullo_abolido", 2.4, "Murmullo abolido"), ("trauma", 1.2, "Trauma")], [], "Dolor súbito con disnea y silencio auscultatorio.", "No retrasar descompresión si hay inestabilidad."),
            D("pericarditis", "Pericarditis / miocarditis", "common", 1.8, [("dolor_pleuritico", 1.0, "Dolor que cambia con la posición"), ("fiebre", 1.0, "Fiebre o pródromo viral")], [("diaforesis", 0.6, "Diaforesis intensa obliga a no cerrar como pericarditis")], "Dolor posicional o pleurítico tras cuadro viral.", "ECG; troponina si hay laboratorio."),
            D("neumonia_dt", "Neumonía", "common", 1.7, [("fiebre", 1.6, "Fiebre"), ("tos", 1.4, "Tos"), ("dolor_pleuritico", 1.0, "Dolor pleurítico"), ("spo2_baja", 1.2, "Hipoxemia")], [], "Dolor torácico con fiebre y tos.", "SpO2, examen pulmonar; CURB-65 solo si se confirma neumonía y se llenan datos."),
            D("musculo", "Dolor osteomuscular de pared torácica", "common", 1.5, [], [("diaforesis", 1.2, "Diaforesis"), ("disnea", 1.0, "Disnea"), ("sincope", 1.4, "Síncope")], "Diagnóstico de exclusión después de descartar causas graves.", "Palpación de pared; no tranquilizar si el ECG no se ha hecho."),
            D("reflujo", "Enfermedad por reflujo / espasmo esofágico", "common", 1.3, [("epigastrio", 0.8, "Pirosis o relación con comidas")], [("diaforesis", 1.0, "Diaforesis"), ("irradiacion_brazo", 0.8, "Irradiación típica")], "Puede imitar isquemia; no es el primer diagnóstico si hay factores de riesgo.", "ECG primero si el dolor es nuevo o de esfuerzo."),
        ],
        red_flags=[
            RF("RF-DT-SCA", "Dolor torácico de posible origen coronario", ["dolor_opresivo", "diaforesis", "irradiacion_brazo"], "Patrón isquémico.", "ECG inmediato, aspirina si no hay contraindicación y traslado.", "critica"),
            RF("RF-DT-INEST", "Inestabilidad con dolor torácico", ["hipotension", "sincope", "spo2_baja"], "Dolor torácico con hipoperfusión o hipoxemia.", "ABC, oxígeno y remisión.", "critica"),
            RF("RF-DT-AO", "Sospecha de disección", ["dolor_desgarrante", "asimetria_pulsos"], "Posible síndrome aórtico.", "Control de PA y traslado a centro con imagen y cirugía.", "critica"),
        ],
        scales=[
            SC("heart", "HEART ayuda a estratificar dolor torácico de posible origen coronario cuando ya hay ECG y, si es posible, troponina. No es obligatoria.", ["dolor_toracico"], ["medicina-interna"]),
            SC("timi", "TIMI estima riesgo en síndrome coronario sin elevación del ST si se dispone de los datos. Opcional.", ["dolor_opresivo"], ["medicina-interna"]),
            SC("wells_pe", "Wells de TEP se sugiere si hay disnea, dolor pleurítico, síncope o factores trombóticos.", ["disnea", "dolor_pleuritico", "sincope", "tvp_signos"], ["medicina-interna"]),
            SC("perc", "PERC puede evitar estudios de TEP solo si el paciente está en bajo riesgo y se llenan todos los ítems. Opcional.", ["dolor_pleuritico", "disnea"], ["medicina-interna"]),
        ],
        questions=["¿El dolor es opresivo, desgarrante o pleurítico?", "¿Se irradia a brazo, mandíbula o espalda?", "¿Hay sudoración, disnea, síncope o palpitaciones?", "¿Desde cuándo y se relaciona con el esfuerzo?", "¿Hay fiebre, tos o hemoptisis?", "¿Toma anticoagulantes o tuvo cirugía, viaje o cáncer reciente?"],
        management={
            "now": ["Haga un ECG de 12 derivaciones lo antes posible, aunque el recurso de troponina no exista.", "Mida PA en ambos brazos, SpO2 y busque signos de hipoperfusión.", "Si el cuadro es isquémico y no hay contraindicación, aspirina masticable y traslado."],
            "workup_basic": ["ECG de 12 derivaciones", "Signos vitales y SpO2", "Examen cardiopulmonar y de pulsos"],
            "workup_lab": ["Troponina seriada según protocolo", "Dímero D solo si la probabilidad de TEP es baja o intermedia"],
            "workup_imaging": ["Radiografía de tórax si hay disnea, fiebre o trauma", "Angio-TC si hay sospecha de TEP o disección y el paciente está estable"],
            "refer": ["Remita todo dolor torácico con ECG isquémico, inestabilidad, sospecha de disección, TEP o neumotórax.", "Si no hay troponina en este nivel, no espere ese resultado para trasladar un síndrome coronario probable."],
            "level1": ["En primer nivel: ECG si hay equipo, aspirina si procede, oxígeno si hay hipoxemia y remisión."],
            "level4": ["En cuarto nivel: código SCA, reperfusión según tiempos, y estudio de aorta o TEP si el cuadro lo sugiere."],
        },
        sources=S("aha_chest", "esc_acs", "nice_pe", "minsalud"),
    ))
    C(complaint(
        id="disnea", label="Disnea",
        synonyms=["disnea", "dificultad para respirar", "ahogo", "falta de aire", "me ahogo", "dificultad respiratoria"],
        modules=["medicina-interna", "pediatria"],
        differentials=[
            D("asma_d", "Crisis asmática", "common", 2.4, [("sibilancias", 2.2, "Sibilancias"), ("antecedente_asma", 2.0, "Asma conocida"), ("tos", 0.8, "Tos")], [], "Disnea con sibilancias y antecedente de asma.", "SpO2, pico flujo si hay; GINA."),
            D("epoc_d", "Exacerbación de EPOC", "common", 2.2, [("antecedente_epoc", 2.4, "EPOC"), ("tabaquismo", 1.0, "Tabaquismo"), ("biomasa", 1.0, "Humo de leña"), ("tos_productiva", 1.0, "Esputo")], [], "Aumento de disnea y esputo en paciente con EPOC.", "SpO2 objetivo 88–92 % si es retenedor."),
            D("nac_d", "Neumonía", "common", 2.6, [("fiebre", 1.8, "Fiebre"), ("tos", 1.4, "Tos"), ("tos_productiva", 1.2, "Esputo"), ("dolor_pleuritico", 1.0, "Dolor pleurítico"), ("crepitantes", 1.4, "Crepitantes"), ("spo2_baja", 1.3, "Hipoxemia")], [("ortopnea", 0.8, "Ortopnea marcada orienta más a falla cardíaca")], "Fiebre, tos y hallazgos focales. La hipoxemia sola no define falla cardíaca.", "SpO2 y examen; CURB-65 opcional."),
            D("ic_d", "Insuficiencia cardíaca / edema pulmonar", "cant_miss", 2.0, [("ortopnea", 2.2, "Ortopnea"), ("edema", 1.6, "Edema"), ("antecedente_ic", 2.2, "Falla cardíaca previa"), ("crepitantes_bilaterales", 1.8, "Crepitantes bilaterales"), ("ingurgitacion_yugular", 1.6, "Ingurgitación yugular")], [("fiebre", 1.0, "Fiebre alta con foco pulmonar aleja IC aislada")], "Disnea con ortopnea, edema o crepitantes bilaterales y antecedente cardíaco.", "No clasificar como IC solo por SpO2 baja."),
            D("tep_d", "Tromboembolismo pulmonar", "cant_miss", 1.8, [("disnea", 0.6, "Disnea"), ("dolor_pleuritico", 1.4, "Dolor pleurítico"), ("sincope", 1.4, "Síncope"), ("tvp_signos", 1.8, "TVP"), ("hemoptisis", 1.4, "Hemoptisis")], [], "Disnea súbita sin otra causa clara.", "Wells/PERC opcionales."),
            D("neumotx_d", "Neumotórax", "cant_miss", 1.4, [("dolor_pleuritico", 1.4, "Dolor súbito"), ("murmullo_abolido", 2.4, "Silencio auscultatorio")], [], "Disnea súbita unilateral.", "Descompresión si hay tensión."),
            D("anafilaxia_d", "Anafilaxia", "cant_miss", 1.3, [("erupcion", 1.6, "Urticaria"), ("estridor", 2.0, "Estridor"), ("alergia", 1.8, "Exposición a alérgeno"), ("hipotension", 1.6, "Hipotensión")], [], "Disnea tras alérgeno, con piel o hipotensión.", "Adrenalina IM inmediata."),
            D("cuerpo_ext", "Cuerpo extraño en vía aérea", "cant_miss", 1.1, [("cuerpo_extrano_via_aerea", 4.0, "Atragantamiento"), ("estridor", 1.4, "Estridor")], [], "Inicio súbito tras atragantamiento.", "Maniobras de desobstrucción y remisión."),
        ],
        red_flags=[
            RF("RF-DIS-HIP", "Hipoxemia o trabajo respiratorio grave", ["spo2_baja", "cianosis", "tiraje", "estridor", "torax_silente"], "La oxigenación o la vía aérea están amenazadas.", "Oxígeno, vía aérea y traslado.", "critica"),
            RF("RF-DIS-ANA", "Anafilaxia", ["alergia", "estridor"], "Compromiso respiratorio alérgico.", "Adrenalina IM y remisión.", "critica"),
        ],
        scales=[
            SC("news2", "NEWS2 resume signos vitales en disnea aguda del adulto. Opcional; si no se llena, no cambia el análisis.", ["disnea"], ["medicina-interna"]),
            SC("curb65", "CURB-65 solo aplica si el cuadro es compatible con neumonía. Opcional.", ["fiebre", "tos"], ["medicina-interna"]),
            SC("wells_pe", "Wells PE si la disnea es súbita o hay factores de TEP.", ["dolor_pleuritico", "sincope", "tvp_signos"], ["medicina-interna"]),
            SC("ped_wood_downes_ferres", "Wood-Downes-Ferres ayuda a graduar crisis obstructiva en niños. Opcional.", ["sibilancias", "nino"], ["pediatria"]),
        ],
        questions=["¿Empezó de golpe o en horas?", "¿Hay fiebre, tos, dolor al respirar o sangre en el esputo?", "¿Puede hablar frases completas?", "¿Hay asma, EPOC o falla cardíaca?", "¿Hubo atragantamiento, picadura o medicamento nuevo?", "¿Hay hinchazón de piernas u ortopnea?"],
        management={
            "now": ["Siéntelo, mida SpO2 y FR, y dé oxígeno si SpO2 < 92 % (u 88–92 % en EPOC).", "Busque sibilancias, silencio auscultatorio, crepitantes, edema y signos de TVP.", "Si hay anafilaxia, adrenalina IM en el muslo."],
            "workup_basic": ["SpO2, FR, uso de músculos accesorios", "Auscultación", "Temperatura"],
            "workup_lab": ["Hemograma y PCR si hay fiebre", "BNP o gases según disponibilidad"],
            "workup_imaging": ["Radiografía de tórax", "Angio-TC si sospecha de TEP y paciente estable"],
            "refer": ["Remita si SpO2 < 90 %, no habla, hay estridor, silencio torácico, hipotensión o sospecha de TEP/neumotórax."],
            "level1": ["En primer nivel: oxígeno si hay, broncodilatador si es sibilante, y remisión si no mejora o hay hipoxemia."],
        },
        sources=S("gina", "gold", "ats_cap", "esc_hf", "nice_pe", "bts_pleo"),
    ))

add_more()


def more_complaints():
    C = COMPLAINTS.append
    C(complaint(
        id="dolor_abdominal", label="Dolor abdominal",
        synonyms=["dolor abdominal", "dolor de barriga", "dolor de panza", "dolor de estomago", "dolor de estómago", "abdomen agudo", "hipocondrio derecho", "fosa iliaca derecha", "fosa iliaca izquierda", "dolor en flanco"],
        modules=["medicina-interna", "cirugia-general", "pediatria", "ginecologia_obstetricia"],
        differentials=[
            D("apendicitis", "Apendicitis aguda", "cant_miss", 2.4, [("fid", 2.6, "Dolor en fosa iliaca derecha"), ("migracion_fid", 2.2, "Migración del dolor"), ("nausea", 0.8, "Náuseas"), ("vomito", 0.8, "Vómito"), ("fiebre", 1.0, "Fiebre"), ("rebote", 1.4, "Rebote")], [], "Dolor que migra a FID con anorexia.", "Alvarado/AIR/PAS opcionales; valoración quirúrgica."),
            D("colecistitis", "Colecistitis / cólico biliar", "common", 2.0, [("hipocondrio_derecho", 2.6, "Hipocondrio derecho"), ("murphy", 2.0, "Murphy"), ("vomito", 0.8, "Vómito"), ("fiebre", 1.0, "Fiebre")], [], "Dolor en hipocondrio derecho, a veces tras comida grasa.", "Ecografía si hay; TG18 si se confirma."),
            D("colangitis", "Colangitis aguda", "cant_miss", 1.5, [("hipocondrio_derecho", 1.4, "Hipocondrio derecho"), ("ictericia", 2.2, "Ictericia"), ("fiebre", 1.6, "Fiebre"), ("hipotension", 1.6, "Hipotensión")], [], "Tríada de Charcot o pentada de Reynolds.", "Antibiótico, reanimación y drenaje urgente."),
            D("pancreatitis", "Pancreatitis aguda", "cant_miss", 1.6, [("epigastrio", 2.0, "Epigastrio irradiado a espalda"), ("vomito", 1.2, "Vómito"), ("alcohol", 1.2, "Alcohol")], [], "Dolor epigástrico intenso en banda.", "Lipasa si hay laboratorio; BISAP opcional."),
            D("obstruccion", "Obstrucción intestinal", "cant_miss", 1.6, [("distension", 2.0, "Distensión"), ("vomito", 1.4, "Vómito"), ("estrenimiento", 1.4, "No deposita ni flatos"), ("cirugia_reciente", 1.2, "Cirugía previa")], [], "Dolor cólico, distensión y vómito.", "Radiografía o TC según nivel; sonda y cirugía."),
            D("perforacion", "Víscera perforada / peritonitis", "cant_miss", 1.7, [("defensa", 2.6, "Defensa o abdomen en tabla"), ("rebote", 2.0, "Rebote"), ("dolor_abdominal_intenso", 1.2, "Dolor intenso")], [], "Abdomen quirúrgico.", "Nada por boca, vía venosa y quirófano."),
            D("isquemia_mes", "Isquemia mesentérica", "cant_miss", 1.2, [("dolor_desproporcionado_al_examen", 2.4, "Dolor desproporcionado"), ("fibrilacion", 0.2, ""), ("edad_mayor_50", 1.0, "Edad avanzada")], [], "Dolor intenso con examen pobre.", "Lactato y angio-TC; remisión."),
            D("aaa", "Aneurisma de aorta roto", "cant_miss", 1.1, [("masa_pulsatil", 3.0, "Masa pulsátil"), ("hipotension", 1.8, "Hipotensión"), ("dolor_lumbar", 1.0, "Dolor lumbar o abdominal"), ("edad_mayor_50", 1.0, "Mayor de 50 años")], [], "Dolor + hipotensión + masa pulsátil.", "No demorar traslado a cirugía vascular."),
            D("diverticulitis", "Diverticulitis", "common", 1.5, [("fii", 2.4, "Fosa iliaca izquierda"), ("fiebre", 1.0, "Fiebre")], [], "Dolor en FII con fiebre.", "Valorar complicación y peritonitis."),
            D("gastro", "Gastroenteritis", "common", 1.8, [("diarrea", 2.0, "Diarrea"), ("vomito", 1.0, "Vómito"), ("fiebre", 0.6, "Fiebre")], [("defensa", 2.0, "Peritonismo no es gastroenteritis")], "Dolor difuso con diarrea, sin peritonismo.", "Hidratación; reevaluar si hay signos quirúrgicos."),
            D("itu_abd", "Pielonefritis / cólico renal", "common", 1.6, [("flanco", 2.0, "Dolor en flanco"), ("disuria", 1.6, "Disuria"), ("fiebre", 1.0, "Fiebre"), ("hematuria", 1.2, "Hematuria")], [], "Dolor lumbar o en flanco con síntomas urinarios.", "Uroanálisis si hay laboratorio."),
            D("ectopico_abd", "Embarazo ectópico", "cant_miss", 1.4, [("mujer", 1.0, "Mujer en edad fértil"), ("sangrado_vaginal", 1.6, "Sangrado"), ("amenorrea", 1.8, "Amenorrea"), ("dolor_pelvico", 1.4, "Dolor pélvico"), ("sincope", 1.4, "Síncope"), ("hipotension", 1.8, "Hipotensión")], [], "Dolor abdominal en mujer fértil: descartar ectópico.", "Prueba de embarazo siempre que se pueda.", requires_pregnancy=False),
            D("epiplon", "Enfermedad pélvica inflamatoria", "common", 1.2, [("dolor_pelvico", 1.8, "Dolor pélvico"), ("flujo_vaginal", 1.4, "Flujo"), ("fiebre", 0.8, "Fiebre"), ("mujer", 1.0, "Mujer")], [], "Dolor pélvico con flujo o fiebre.", "Examen pélvico y prueba de embarazo."),
        ],
        red_flags=[
            RF("RF-ABD-PERI", "Peritonismo o abdomen en tabla", ["defensa", "rebote", "rigidez_abdominal"], "Sospecha de peritonitis.", "Nada por boca, acceso venoso y remisión quirúrgica.", "critica"),
            RF("RF-ABD-CHOQUE", "Dolor abdominal con choque", ["hipotension", "shock", "sincope"], "Puede ser hemorragia, sepsis o aneurisma.", "Reanimación y traslado.", "critica"),
            RF("RF-ABD-ECT", "Posible ectópico", ["amenorrea", "sangrado_vaginal", "sincope"], "Mujer fértil con dolor y sangrado o síncope.", "Prueba de embarazo y remisión.", "critica"),
        ],
        scales=[
            SC("alvarado", "Alvarado ayuda si el dolor sugiere apendicitis. Opcional.", ["fid", "migracion_fid"], ["cirugia-general"]),
            SC("air", "AIR es alternativa para apendicitis. Opcional.", ["fid"], ["cirugia-general"]),
            SC("bisap", "BISAP solo si se sospecha pancreatitis y hay datos. Opcional.", ["epigastrio"], ["cirugia-general"]),
            SC("tg18_cholecystitis", "TG18 si hay sospecha de colecistitis. Opcional.", ["hipocondrio_derecho"], ["cirugia-general"]),
            SC("tg18_cholangitis", "TG18 de colangitis si hay ictericia y fiebre. Opcional.", ["ictericia"], ["cirugia-general"]),
            SC("obgyn_shock_index", "Índice de choque si hay sangrado o inestabilidad en contexto obstétrico.", ["sangrado_vaginal", "hipotension"], ["ginecologia_obstetricia"]),
        ],
        questions=["¿En qué cuadrante empezó y hacia dónde se movió?", "¿Hay vómito, diarrea, fiebre o incapacidad para expulsar gases?", "¿El abdomen está rígido o duele al soltar?", "¿Hay sangrado vaginal, atraso menstrual o posibilidad de embarazo?", "¿Hubo cirugía abdominal previa?", "¿El dolor es desproporcionado al examen?"],
        management={
            "now": ["Signos vitales, hidratación si tolera, y examen abdominal completo incluida puño-percusión y orificios herniarios.", "Nada por boca si hay sospecha quirúrgica.", "Prueba de embarazo en toda mujer en edad fértil."],
            "workup_basic": ["Examen abdominal seriado", "Signos vitales", "Prueba de embarazo si aplica"],
            "workup_lab": ["Hemograma, PCR, parcial de orina", "Lipasa si dolor epigástrico", "Pruebas hepáticas si ictericia o hipocondrio derecho"],
            "workup_imaging": ["Ecografía de abdomen o pelvis", "TC si hay sospecha de complicación y el paciente está estable"],
            "refer": ["Remita abdomen agudo, peritonismo, choque, sospecha de ectópico, aneurisma, isquemia o colangitis.", "En primer nivel no demore el traslado esperando imágenes."],
        },
        sources=S("wses_appy", "tokyo", "acog_bleed", "minsalud"),
    ))
    C(complaint(
        id="fiebre_adulto", label="Fiebre en adulto",
        synonyms=["fiebre", "sindrome febril", "síndrome febril", "calentura", "temperatura alta"],
        modules=["medicina-interna"],
        differentials=[
            D("viral", "Síndrome viral agudo", "common", 2.4, [("mialgias", 1.0, "Mialgias"), ("tos", 0.8, "Tos"), ("odinofagia", 0.8, "Odinofagia")], [("hipotension", 1.6, "Hipotensión no es un cuadro viral simple"), ("petequias", 2.0, "Petequias")], "Fiebre con síntomas respiratorios altos sin toxicidad.", "Hidratación y signos de alarma."),
            D("nac_f", "Neumonía", "common", 2.2, [("tos", 1.6, "Tos"), ("disnea", 1.4, "Disnea"), ("dolor_pleuritico", 1.0, "Dolor pleurítico"), ("spo2_baja", 1.2, "Hipoxemia")], [], "Fiebre con síntomas respiratorios bajos.", "SpO2 y examen pulmonar."),
            D("itu_f", "Infección urinaria / pielonefritis", "common", 2.0, [("disuria", 2.0, "Disuria"), ("dolor_lumbar", 1.4, "Dolor lumbar"), ("polaquiuria", 1.2, "Polaquiuria")], [], "Fiebre con síntomas urinarios o dolor lumbar.", "Uroanálisis."),
            D("dengue", "Dengue u otra arbovirosis", "cant_miss", 1.8, [("dengue_contexto", 2.2, "Contexto epidemiológico"), ("dolor_retroocular", 1.8, "Dolor retroocular"), ("mialgias", 1.2, "Mialgias"), ("erupcion", 1.0, "Exantema")], [], "Fiebre en zona endémica con mialgias o dolor retroocular.", "Signos de alarma de dengue; hemograma si hay."),
            D("malaria", "Malaria", "cant_miss", 1.3, [("malaria_zona", 3.0, "Zona o antecedente de malaria"), ("escalofrios", 0.2, "")], [], "Fiebre en picos en zona de malaria.", "Gota gruesa o prueba rápida."),
            D("sepsis_f", "Sepsis", "cant_miss", 1.6, [("hipotension", 2.2, "Hipotensión"), ("alteracion_conciencia", 1.8, "Confusión"), ("spo2_baja", 1.2, "Hipoxemia"), ("oliguria", 1.2, "Oliguria"), ("aspecto_toxico", 1.6, "Mal estado general")], [], "Fiebre con disfunción de órgano.", "qSOFA/NEWS2 opcionales; antibiótico y traslado."),
            D("mening_f", "Meningitis", "cant_miss", 1.3, [("cefalea", 1.4, "Cefalea"), ("rigidez_nuca", 2.4, "Rigidez"), ("petequias", 2.2, "Petequias"), ("fotofobia", 1.0, "Fotofobia")], [], "Fiebre con cefalea y meningismo.", "No retrasar manejo."),
            D("tb_f", "Tuberculosis", "common", 1.2, [("tos_cronica", 2.0, "Tos prolongada"), ("sudoracion_nocturna", 1.6, "Sudoración nocturna"), ("perdida_peso", 1.4, "Pérdida de peso"), ("contacto_tb", 1.6, "Contacto")], [], "Fiebre prolongada con tos y síntomas constitucionales.", "Baciloscopia o prueba molecular según programa."),
            D("piel_f", "Infección de piel y tejidos blandos", "common", 1.3, [("celulitis", 2.2, "Celulitis"), ("erupcion", 0.8, "Lesión cutánea")], [], "Fiebre con eritema, calor o herida.", "Buscar fascitis si el dolor es desproporcionado."),
        ],
        red_flags=[
            RF("RF-FIEB-SEPSIS", "Fiebre con hipoperfusión o alteración de conciencia", ["hipotension", "alteracion_conciencia", "petequias", "spo2_baja"], "Posible sepsis o meningococcemia.", "ABC, antibiótico si hay capacidad y traslado.", "critica"),
            RF("RF-FIEB-DENGUE", "Signos de alarma de dengue", ["dolor_abdominal_intenso", "vomito", "sangrado_mucosas_o_grave"], "Dengue con alarma.", "Hidratación vigilada y remisión.", "alta"),
        ],
        scales=[
            SC("qsofa", "qSOFA puede alertar riesgo en infección del adulto. Opcional.", ["fiebre"], ["medicina-interna"]),
            SC("news2", "NEWS2 resume deterioro fisiológico. Opcional.", ["fiebre"], ["medicina-interna"]),
            SC("curb65", "CURB-65 solo si el foco parece neumonía.", ["tos", "disnea"], ["medicina-interna"]),
        ],
        questions=["¿Cuántos días lleva la fiebre y cuál ha sido la cifra más alta?", "¿Hay tos, disuria, dolor abdominal, rigidez de nuca o brote?", "¿Viajó o vive en zona de dengue o malaria?", "¿Hay inmunosupresión, embarazo o dispositivos?", "¿Orina menos, está confuso o le falta el aire?"],
        management={
            "now": ["Mida temperatura, PA, FC, FR y SpO2.", "Busque foco: pulmón, orina, piel, abdomen, SNC.", "Si hay hipotensión o confusión, trate como sepsis: acceso venoso, oxígeno y traslado."],
            "workup_basic": ["Signos vitales completos", "Examen por focos", "Glucometría si hay alteración"],
            "workup_lab": ["Hemograma, PCR", "Uroanálisis", "Gota gruesa o dengue según epidemiología", "Hemocultivos si hay sepsis y laboratorio"],
            "workup_imaging": ["Radiografía de tórax si hay síntomas respiratorios"],
            "refer": ["Remita sepsis, petequias, rigidez de nuca, dengue grave, malaria complicada o fiebre sin foco en inmunosuprimido."],
        },
        sources=S("ssc", "ats_cap", "idsa_uti", "who_paho_dengue", "who_malaria", "who_tb", "nice_meningitis"),
    ))
    C(complaint(
        id="fiebre_nino", label="Fiebre en niño",
        synonyms=["fiebre", "calentura", "niño con fiebre", "nino con fiebre"],
        modules=["pediatria"],
        differentials=[
            D("viral_n", "Infección viral autolimitada", "common", 2.6, [("tos", 0.8, "Tos"), ("secrecion_nasal", 1.0, "Rinorrea")], [("letargo", 1.8, "Letargo"), ("petequias", 2.2, "Petequias"), ("rigidez_nuca", 2.2, "Rigidez")], "Niño irritable consolable, con foco viral y buen aspecto.", "AIEPI: signos de peligro."),
            D("itu_n", "Infección urinaria", "common", 2.0, [("disuria", 1.6, "Disuria"), ("vomito", 0.6, "Vómito")], [], "Fiebre sin foco, sobre todo en lactante.", "Uroanálisis y urocultivo."),
            D("nac_n", "Neumonía", "common", 2.0, [("tos", 1.4, "Tos"), ("disnea", 1.6, "Respiración rápida"), ("tiraje", 1.8, "Tiraje"), ("spo2_baja", 1.4, "Hipoxemia")], [], "Fiebre con taquipnea o tiraje.", "FR por edad y SpO2."),
            D("mening_n", "Meningitis / meningococcemia", "cant_miss", 1.5, [("rigidez_nuca", 2.4, "Rigidez"), ("petequias", 2.6, "Petequias"), ("fontanela", 2.0, "Fontanela abombada"), ("letargo", 1.8, "Letargo"), ("convulsion", 1.4, "Convulsión")], [], "Fiebre con signos meníngeos, púrpura o compromiso de conciencia.", "Traslado urgente."),
            D("bacteriana", "Infección bacteriana grave", "cant_miss", 1.6, [("aspecto_toxico", 2.2, "Aspecto tóxico"), ("llenado_capilar", 1.6, "Llenado lento"), ("rechazo_via_oral", 1.2, "Rechazo de alimento")], [], "Niño febril que luce grave.", "ABC, glucemia y remisión."),
            D("dengue_n", "Dengue", "cant_miss", 1.3, [("dengue_contexto", 2.0, "Zona endémica"), ("dolor_abdominal", 1.0, "Dolor abdominal"), ("vomito", 0.8, "Vómito")], [], "Fiebre en zona de dengue.", "Signos de alarma."),
            D("kawasaki_n", "Enfermedad de Kawasaki", "cant_miss", 0.9, [("fiebre", 0.4, "Fiebre de varios días"), ("erupcion", 1.0, "Exantema"), ("ojo_rojo", 1.0, "Conjuntivitis")], [], "Fiebre ≥ 5 días con signos mucocutáneos.", "Remisión; riesgo coronario."),
        ],
        red_flags=[
            RF("RF-FN-PELIGRO", "Signos de peligro AIEPI", ["letargo", "convulsion", "incapaz_beber", "vomita_todo", "rigidez_nuca", "petequias"], "El niño febril tiene signos de peligro.", "Estabilizar y remitir.", "critica"),
            RF("RF-FN-HIPOX", "Dificultad respiratoria o hipoxemia", ["tiraje", "spo2_baja", "cianosis", "estridor", "disnea"], "Compromiso respiratorio.", "Oxígeno y traslado.", "critica"),
        ],
        scales=[
            SC("ped_wood_downes_ferres", "Si hay sibilancias o dificultad respiratoria. Opcional.", ["sibilancias", "disnea"], ["pediatria"]),
            SC("ped_cds_deshidratacion", "Si además hay vómito o diarrea. Opcional.", ["vomito", "diarrea"], ["pediatria"]),
        ],
        questions=["¿Qué edad exacta tiene, en días si es menor de 3 meses?", "¿Cuál es el peso actual?", "¿Toma líquidos, orina y está consolable?", "¿Hay tos, dificultad para respirar, rigidez, manchas o convulsión?", "¿Las vacunas están al día?", "¿Hay dengue o malaria en la zona?"],
        management={
            "now": ["Pese al niño si puede; el peso se recomienda para dosis, pero el análisis no se bloquea si falta.", "Busque signos de peligro AIEPI y mida FR y SpO2.", "Antitérmico según peso si hay malestar; no use aspirina."],
            "workup_basic": ["Edad exacta y aspecto general", "FR, SpO2, llenado capilar", "Signos meníngeos y piel"],
            "workup_lab": ["Uroanálisis", "Hemograma si el niño luce tóxico o la fiebre es prolongada", "Gota gruesa o dengue según zona"],
            "workup_imaging": ["Radiografía de tórax si hay hipoxemia o asimetría"],
            "refer": ["Remita todo menor de 3 meses con fiebre, y cualquier niño con signos de peligro, petequias, hipoxemia o deshidratación grave."],
        },
        sources=S("who_imci", "nice_fever", "aap_fever", "nice_meningitis", "who_paho_dengue"),
    ))
    C(complaint(
        id="fiebre_neonato", label="Fiebre en neonato",
        synonyms=["fiebre neonatal", "recien nacido", "recién nacido", "neonato", "neonatal", "fiebre en recien nacido"],
        modules=["pediatria"],
        differentials=[
            D("sepsis_neo", "Sepsis neonatal / infección bacteriana grave", "cant_miss", 4.0, [("fiebre", 1.5, "Fiebre o hipotermia"), ("letargo", 1.6, "Letargo"), ("succion_debil", 1.6, "Succión débil"), ("quejido", 1.4, "Quejido"), ("ictericia", 0.8, "Ictericia")], [], "Todo neonato febril es infección grave hasta demostrar lo contrario.", "Remisión inmediata para estudio completo."),
            D("itu_neo", "Infección urinaria neonatal", "common", 2.0, [("fiebre", 0.8, "Fiebre")], [], "Causa frecuente de fiebre sin foco en neonato.", "Urocultivo en el hospital."),
            D("mening_neo", "Meningitis neonatal", "cant_miss", 2.2, [("fontanela", 2.0, "Fontanela"), ("convulsion", 2.0, "Convulsión"), ("letargo", 1.4, "Letargo")], [], "Neonato febril con signos neurológicos.", "Punción y antibiótico hospitalario."),
            D("hsv", "Enfermedad por herpes neonatal", "cant_miss", 1.2, [("convulsion", 1.4, "Convulsión"), ("vesiculas", 0.2, ""), ("letargo", 1.0, "Letargo")], [], "Neonato febril con convulsión o vesículas.", "Aciclovir hospitalario."),
            D("onfalitis_n", "Onfalitis", "common", 1.3, [("onfalitis", 3.0, "Ombligo rojo o con secreción")], [], "Infección del cordón que puede diseminarse.", "Antibiótico y remisión."),
        ],
        red_flags=[RF("RF-NEO-FIEBRE", "Fiebre en menor de 28 días", ["neonato", "fiebre"], "La fiebre neonatal es una emergencia.", "No manejar en casa: remitir.", "critica", "any")],
        scales=[],
        questions=["¿Cuántos días de vida tiene?", "¿Nació a término?", "¿Succiona, orina y está activo?", "¿Hay quejido, cianosis, ictericia o el ombligo está rojo?"],
        management={
            "now": ["Todo neonato con fiebre ≥ 38 °C o hipotermia se remite. No se observa en casa.", "Mantenga calor, vía aérea y glucemia si puede medirla."],
            "workup_basic": ["Edad en días, peso, temperatura, FR, SpO2, llenado capilar"],
            "workup_lab": ["El estudio completo (hemocultivo, orina, punción lumbar) se hace en el hospital"],
            "workup_imaging": [],
            "refer": ["Remisión inmediata a un hospital con hospitalización neonatal."],
        },
        sources=S("aap_fever", "who_imci", "surviving_peds"),
    ))

more_complaints()


def even_more():
    C = COMPLAINTS.append
    specs = [
        ("tos", "Tos", ["tos", "tosiendo", "tos seca", "tos con flema"], ["medicina-interna", "pediatria"],
         [D("resfriado_t", "Infección viral de vías altas", "common", 2.5, [("secrecion_nasal", 1.4, "Rinorrea"), ("odinofagia", 1.0, "Odinofagia")], [("disnea", 1.0, "Disnea"), ("hemoptisis", 1.6, "Hemoptisis")], "Tos con catarro, sin dificultad respiratoria.", "Manejo sintomático."),
          D("neumonia_t", "Neumonía", "common", 2.2, [("fiebre", 1.6, "Fiebre"), ("disnea", 1.4, "Disnea"), ("dolor_pleuritico", 1.0, "Dolor pleurítico"), ("spo2_baja", 1.2, "Hipoxemia")], [], "Tos con fiebre y compromiso respiratorio.", "SpO2."),
          D("asma_t", "Asma / hiperreactividad", "common", 1.8, [("sibilancias", 2.0, "Sibilancias"), ("antecedente_asma", 1.8, "Asma")], [], "Tos nocturna o con sibilancias.", "Broncodilatador de prueba."),
          D("tb_t", "Tuberculosis", "cant_miss", 1.3, [("tos_cronica", 2.4, "Tos de más de 2–3 semanas"), ("sudoracion_nocturna", 1.4, "Sudoración"), ("perdida_peso", 1.4, "Pérdida de peso"), ("hemoptisis", 1.6, "Hemoptisis")], [], "Tos prolongada con síntomas constitucionales.", "Baciloscopia."),
          D("tep_t", "Tromboembolismo pulmonar", "cant_miss", 1.1, [("disnea", 1.2, "Disnea"), ("hemoptisis", 1.6, "Hemoptisis"), ("dolor_pleuritico", 1.2, "Dolor pleurítico")], [], "Tos con disnea súbita.", "Wells opcional."),
          D("ic_t", "Insuficiencia cardíaca", "common", 1.2, [("ortopnea", 1.8, "Ortopnea"), ("edema", 1.2, "Edema")], [], "Tos de predominio nocturno con ortopnea.", "Examen cardíaco."),
          D("cuerpo_t", "Cuerpo extraño", "cant_miss", 1.0, [("cuerpo_extrano_via_aerea", 3.5, "Atragantamiento")], [], "Tos súbita tras atragantamiento.", "Remisión."),
          D("ferina", "Síndrome coqueluchoide", "common", 0.9, [("tos", 0.4, "Tos en accesos")], [], "Tos paroxística, a veces con vómito.", "Aislamiento y valoración.")],
         [RF("RF-TOS-HEMO", "Hemoptisis o hipoxemia", ["hemoptisis", "spo2_baja", "cianosis"], "Tos con sangrado o baja saturación.", "Oxígeno y remisión.", "critica")],
         [SC("curb65", "Si la tos se acompaña de neumonía. Opcional.", ["fiebre", "disnea"], ["medicina-interna"])],
         S("ats_cap", "gina", "who_tb", "who_imci")),
        ("vomito_diarrea", "Vómito y diarrea", ["vomito", "vómito", "diarrea", "gastroenteritis", "deposiciones liquidas"], ["medicina-interna", "pediatria"],
         [D("gastro_vd", "Gastroenteritis aguda", "common", 3.2, [("diarrea", 2.0, "Diarrea"), ("vomito", 1.4, "Vómito"), ("fiebre", 0.6, "Fiebre")], [("defensa", 2.0, "Peritonismo")], "Vómito y diarrea sin signos quirúrgicos.", "Plan de hidratación."),
          D("deshid_vd", "Deshidratación", "cant_miss", 2.0, [("deshidratacion", 2.2, "Signos de deshidratación"), ("oliguria", 1.4, "Oliguria"), ("letargo", 1.4, "Letargo")], [], "Pérdidas con pocos orines o mucosas secas.", "Plan A/B/C OMS."),
          D("abdomen_vd", "Abdomen quirúrgico", "cant_miss", 1.4, [("defensa", 2.4, "Defensa"), ("fid", 1.6, "FID"), ("dolor_abdominal_intenso", 1.4, "Dolor intenso")], [], "Vómito con dolor localizado o peritonismo.", "Valoración quirúrgica."),
          D("cad_vd", "Cetoacidosis diabética", "cant_miss", 1.2, [("poliuria", 1.6, "Poliuria"), ("polidipsia", 1.4, "Polidipsia"), ("hiperglucemia", 2.2, "Hiperglucemia"), ("dolor_abdominal", 0.8, "Dolor abdominal")], [], "Vómito con poliuria y glucemia alta.", "Glucometría."),
          D("obstr_vd", "Obstrucción o invaginación", "cant_miss", 1.2, [("vomito_bilioso", 2.4, "Vómito bilioso"), ("distension", 1.6, "Distensión"), ("sangre_heces", 1.4, "Sangre en heces")], [], "Vómito bilioso o heces en jalea.", "Remisión quirúrgica."),
          D("hta_vd", "Hipertensión endocraneana", "cant_miss", 1.0, [("cefalea", 1.4, "Cefalea"), ("vomito", 0.6, "Vómito"), ("papiledema", 2.0, "Papiledema")], [], "Vómito con cefalea y signos neurológicos.", "Examen neurológico.")],
         [RF("RF-VD-DES", "Deshidratación grave o choque", ["letargo", "hipotension", "ojos_hundidos", "incapaz_beber"], "No tolera vía oral o está hipoperfundido.", "Rehidratación y remisión.", "critica")],
         [SC("ped_cds_deshidratacion", "Escala de deshidratación pediátrica. Opcional.", ["diarrea", "vomito"], ["pediatria"])],
         S("who_diarrhea", "who_imci", "ada")),
        ("sincope", "Síncope", ["sincope", "síncope", "desmayo", "perdida de conciencia", "se desmayo"], ["medicina-interna"],
         [D("reflejo", "Síncope reflejo / vasovagal", "common", 2.6, [("nausea", 0.6, "Pródromo")], [("dolor_toracico", 1.4, "Dolor torácico"), ("disnea", 1.2, "Disnea"), ("sincope_en_ejercicio_o_decubito", 2.0, "Síncope de esfuerzo")], "Pródromo, desencadenante y recuperación rápida.", "ECG."),
          D("orto", "Hipotensión ortostática", "common", 1.8, [("hipotension_ortostatica", 2.2, "Síntomas al ponerse de pie")], [], "Caída de PA al incorporarse.", "PA acostado y de pie."),
          D("card_sin", "Síncope cardíaco", "cant_miss", 2.0, [("dolor_toracico", 1.6, "Dolor torácico"), ("palpitaciones", 1.6, "Palpitaciones"), ("sincope_en_ejercicio_o_decubito", 2.4, "Durante el esfuerzo o acostado"), ("soplo", 1.2, "Soplo"), ("antecedente_ic", 1.0, "Cardiopatía")], [], "Síncope sin pródromo, de esfuerzo o con cardiopatía.", "ECG y remisión."),
          D("tep_sin", "Tromboembolismo pulmonar", "cant_miss", 1.2, [("disnea", 1.4, "Disnea"), ("dolor_pleuritico", 1.0, "Dolor pleurítico")], [], "Síncope con disnea.", "Wells opcional."),
          D("sangrado_sin", "Hemorragia / hipovolemia", "cant_miss", 1.3, [("melena", 1.8, "Melena"), ("hematemesis", 1.8, "Hematemesis"), ("sangrado_vaginal", 1.4, "Sangrado"), ("hipotension", 1.6, "Hipotensión")], [], "Síncope con sangrado o anemia.", "Hemoglobina y control del sangrado."),
          D("neuro_sin", "Causa neurológica / convulsión", "common", 1.1, [("convulsion", 2.0, "Movimientos o postictal"), ("deficit_focal", 1.6, "Déficit"), ("cefalea", 1.0, "Cefalea intensa")], [], "Confusión prolongada o déficit después del episodio.", "Glucometría y examen neurológico.")],
         [RF("RF-SIN-CARD", "Síncope de alto riesgo", ["dolor_toracico", "disnea", "palpitaciones", "sincope_en_ejercicio_o_decubito", "hipotension"], "Puede ser arritmia, TEP, sangrado o SCA.", "ECG y remisión.", "critica")],
         [SC("heart", "Si el síncope se acompaña de dolor torácico. Opcional.", ["dolor_toracico"], ["medicina-interna"])],
         S("esc_syncope", "aha_chest")),
        ("mareo_vertigo", "Mareo o vértigo", ["mareo", "vertigo", "vértigo", "inestabilidad", "todo da vueltas"], ["medicina-interna"],
         [D("vppb", "Vértigo posicional paroxístico benigno", "common", 2.6, [("vertigo_posicional", 2.6, "Se dispara al girar en la cama"), ("nausea", 0.8, "Náuseas")], [("deficit_focal", 2.0, "Déficit"), ("disartria", 0.2, "")], "Crisis breves posicionales sin déficit.", "Dix-Hallpike si está entrenado."),
          D("neuritis", "Neuritis vestibular", "common", 1.8, [("vertigo", 1.4, "Vértigo continuo de días"), ("nausea", 1.0, "Náuseas"), ("vomito", 0.8, "Vómito")], [("hipoacusia", 1.0, "Hipoacusia marcada")], "Vértigo agudo prolongado sin déficit central.", "HINTS solo por personal entrenado."),
          D("central", "Vértigo central / ACV de fosa posterior", "cant_miss", 1.6, [("deficit_focal", 2.2, "Déficit"), ("disartria", 2.0, "Disartria"), ("diplopia", 2.0, "Diplopía"), ("cefalea", 1.0, "Cefalea intensa"), ("ataxia", 0.2, "")], [], "Vértigo con signos de tallo o cerebelo.", "Remisión inmediata."),
          D("meniere", "Enfermedad de Ménière", "common", 1.2, [("hipoacusia", 1.6, "Hipoacusia"), ("acufenos", 1.6, "Acúfenos")], [], "Vértigo con síntomas auditivos.", "Audiometría ambulatoria."),
          D("orto_m", "Presíncope / ortostatismo", "common", 1.5, [("mareo", 0.8, "Mareo al pararse"), ("anemia", 1.0, "Anemia")], [], "Sensación de desmayo, no de giro.", "PA y hemoglobina.")],
         [RF("RF-VER-CEN", "Vértigo con signos centrales", ["deficit_focal", "disartria", "diplopia", "cefalea"], "No es un vértigo periférico típico.", "Remisión para neuroimagen.", "critica")],
         [],
         S("aha_stroke", "esc_syncope")),
        ("alteracion_conciencia", "Alteración del estado de conciencia", ["alteracion de conciencia", "confusion", "confusión", "somnolencia", "estupor", "coma", "desorientado"], ["medicina-interna", "pediatria"],
         [D("hipogluc", "Hipoglucemia", "cant_miss", 2.4, [("hipoglucemia", 3.0, "Glucometría baja"), ("sudoracion", 1.0, "Sudoración"), ("antecedente_diabetes", 1.2, "Diabetes")], [], "Causa reversible: medir glucemia ya.", "Glucometría capilar."),
          D("acv_c", "Ataque cerebrovascular", "cant_miss", 2.0, [("deficit_focal", 2.4, "Déficit focal"), ("cefalea", 0.8, "Cefalea")], [], "Inicio súbito con focalización.", "Hora de inicio y remisión."),
          D("mening_c", "Infección del SNC / sepsis", "cant_miss", 1.8, [("fiebre", 1.8, "Fiebre"), ("rigidez_nuca", 2.0, "Rigidez"), ("hipotension", 1.4, "Hipotensión")], [], "Confusión febril.", "ABC y antibiótico."),
          D("toxico", "Intoxicación o abstinencia", "cant_miss", 1.6, [("intoxicacion", 2.4, "Ingesta"), ("alcohol", 1.4, "Alcohol"), ("drogas", 1.6, "Sustancias"), ("pupilas", 1.0, "Pupilas alteradas")], [], "Contexto tóxico.", "Glucemia, naloxona si opioide y soporte."),
          D("hipercap", "Hipercapnia / hipoxia", "cant_miss", 1.4, [("spo2_baja", 1.8, "Hipoxemia"), ("antecedente_epoc", 1.4, "EPOC"), ("somnolencia_hipercapnica", 1.6, "Somnolencia")], [], "Retención de CO2 o hipoxia.", "Oxígeno titulado."),
          D("postictal", "Estado postictal", "common", 1.3, [("convulsion", 2.2, "Convulsión reciente")], [], "Somnolencia después de una crisis.", "Proteger vía aérea y buscar causa."),
          D("hiponatremia", "Trastorno metabólico (sodio, calcio, uremia, hígado)", "common", 1.2, [], [], "Confusión sin focalización clara.", "Electrolitos si hay laboratorio.")],
         [RF("RF-CONC", "Glasgow bajo o vía aérea amenazada", ["glasgow_bajo", "convulsion_activa", "hipoglucemia"], "Riesgo vital inmediato.", "ABC, glucemia y traslado.", "critica")],
         [SC("glasgow_coma", "Glasgow cuantifica la conciencia. Opcional, pero muy útil.", ["alteracion_conciencia"])],
         S("aha_stroke", "nice_meningitis", "aha_bls", "ada")),
        ("convulsiones", "Convulsiones", ["convulsion", "convulsión", "crisis convulsiva", "ataque", "estatus"], ["medicina-interna", "pediatria"],
         [D("epilepsia_c", "Crisis epiléptica / epilepsia", "common", 2.4, [("epilepsia", 2.0, "Epilepsia conocida"), ("postictal", 1.2, "Postictal")], [], "Crisis en paciente con epilepsia o primera crisis ya recuperada.", "Glucemia y causa provocada."),
          D("febril_c", "Convulsión febril", "common", 1.8, [("fiebre", 1.8, "Fiebre"), ("nino", 1.6, "Niño entre 6 meses y 5 años")], [], "Crisis con fiebre en preescolar, ya recuperado.", "Descartar infección del SNC si hay signos."),
          D("estatus_c", "Estado epiléptico", "cant_miss", 2.0, [("convulsion_activa", 3.0, "Crisis activa o mayor de 5 minutos"), ("estatus", 0.2, "")], [], "Crisis prolongada: emergencia.", "Benzodiacepina y ABC."),
          D("mening_cv", "Infección del SNC", "cant_miss", 1.5, [("fiebre", 1.6, "Fiebre"), ("rigidez_nuca", 2.0, "Rigidez"), ("petequias", 2.0, "Petequias")], [], "Crisis con fiebre y meningismo.", "Traslado."),
          D("metabol_cv", "Crisis provocada (glucosa, sodio, tóxico, trauma)", "cant_miss", 1.6, [("hipoglucemia", 2.0, "Hipoglucemia"), ("trauma", 1.4, "Trauma"), ("intoxicacion", 1.6, "Tóxico"), ("abstinencia", 1.4, "Abstinencia")], [], "Buscar causa reversible.", "Glucometría."),
          D("eclampsia_cv", "Eclampsia", "cant_miss", 1.3, [("embarazo", 3.0, "Embarazo o puerperio"), ("hipertension", 1.6, "Hipertensión"), ("cefalea", 1.0, "Cefalea")], [], "Convulsión en gestante o puérpera.", "Sulfato de magnesio y remisión obstétrica.", requires_pregnancy=True)],
         [RF("RF-CV-EST", "Crisis activa o repetida", ["convulsion_activa", "estatus_epileptico"], "Estado epiléptico.", "ABC, glucemia, benzodiacepina y traslado.", "critica"),
          RF("RF-CV-ECL", "Convulsión en embarazo", ["embarazo"], "Posible eclampsia.", "Magnesio y remisión.", "critica")],
         [SC("glasgow_coma", "Tras la crisis, Glasgow documenta la recuperación. Opcional.", ["convulsion"])],
         S("ilae", "who_imci", "acog_pe")),
        ("dolor_lumbar", "Dolor lumbar", ["dolor lumbar", "lumbago", "dolor de espalda", "dolor de cintura", "lumbalgia"], ["medicina-interna", "cirugia-general"],
         [D("mecanico", "Lumbalgia mecánica", "common", 3.0, [("dolor_lumbar", 1.0, "Dolor lumbar")], [("fiebre", 1.4, "Fiebre"), ("anestesia_silla", 2.4, "Cola de caballo"), ("cancer", 1.4, "Cáncer")], "Dolor que cambia con la postura, sin banderas.", "Actividad según tolerancia."),
          D("ciatica", "Radiculopatía / ciática", "common", 2.0, [("irradiacion_pierna", 2.4, "Irradiación a la pierna")], [("anestesia_silla", 1.6, "Síntomas esfinterianos")], "Dolor radicular sin déficit progresivo.", "Examen neurológico de miembros inferiores."),
          D("cauda", "Síndrome de cola de caballo", "cant_miss", 1.4, [("anestesia_silla", 3.2, "Anestesia en silla de montar o retención"), ("deficit_focal", 1.4, "Debilidad")], [], "Urgencia quirúrgica.", "Remisión inmediata."),
          D("fractura_v", "Fractura vertebral", "cant_miss", 1.2, [("trauma", 1.8, "Trauma"), ("edad_mayor_50", 0.8, "Edad o osteoporosis"), ("corticoides", 1.2, "Corticoides")], [], "Dolor tras trauma o en hueso frágil.", "Inmovilización y radiografía."),
          D("infeccion_col", "Infección espinal / absceso", "cant_miss", 1.2, [("fiebre", 1.8, "Fiebre"), ("inmunosupresion", 1.4, "Inmunosupresión"), ("dolor_nocturno", 0.2, "")], [], "Dolor lumbar con fiebre o déficit.", "Remisión."),
          D("aaa_l", "Aneurisma de aorta", "cant_miss", 1.1, [("masa_pulsatil", 2.6, "Masa pulsátil"), ("hipotension", 1.8, "Hipotensión"), ("edad_mayor_50", 1.0, "Mayor de 50")], [], "Dolor lumbar con choque.", "Traslado."),
          D("pielo_l", "Pielonefritis", "common", 1.4, [("fiebre", 1.4, "Fiebre"), ("disuria", 1.6, "Disuria"), ("giordano", 1.8, "Puño-percusión positiva")], [], "Dolor lumbar con síntomas urinarios.", "Uroanálisis.")],
         [RF("RF-LUM-CAUDA", "Cola de caballo o déficit progresivo", ["anestesia_silla", "deficit_focal"], "Compresión neural.", "Remisión quirúrgica urgente.", "critica"),
          RF("RF-LUM-AAA", "Dolor lumbar con hipotensión", ["hipotension", "masa_pulsatil"], "Posible ruptura de aneurisma.", "Traslado.", "critica")],
         [],
         S("nice_back", "idsa_uti")),
        ("disuria", "Disuria", ["disuria", "ardor al orinar", "dolor al orinar", "infeccion urinaria", "infección urinaria"], ["medicina-interna", "ginecologia_obstetricia", "pediatria"],
         [D("cistitis", "Cistitis aguda", "common", 3.0, [("disuria", 1.6, "Disuria"), ("polaquiuria", 1.4, "Polaquiuria")], [("fiebre", 1.2, "Fiebre"), ("dolor_lumbar", 1.4, "Dolor lumbar")], "Síntomas urinarios bajos sin fiebre.", "Uroanálisis si hay."),
          D("pielonefritis", "Pielonefritis", "cant_miss", 2.0, [("fiebre", 1.8, "Fiebre"), ("dolor_lumbar", 1.8, "Dolor lumbar"), ("vomito", 0.8, "Vómito")], [], "ITU alta.", "Antibiótico y remisión si hay sepsis o embarazo."),
          D("uretritis", "Uretritis / ITS", "common", 1.5, [("flujo_vaginal", 1.0, "Secreción"), ("ulcera_genital", 1.2, "Úlcera")], [], "Disuria con secreción o conducta de riesgo.", "Evaluar ITS."),
          D("vaginitis", "Vaginitis", "common", 1.3, [("flujo_vaginal", 1.8, "Flujo"), ("prurito", 1.4, "Prurito"), ("mujer", 1.0, "Mujer")], [], "Disuria externa con flujo.", "Examen genital."),
          D("litiasis", "Litiasis urinaria", "common", 1.4, [("flanco", 1.8, "Cólico en flanco"), ("hematuria", 1.6, "Hematuria")], [], "Dolor cólico irradiado a ingle.", "Analgesia y descartar infección."),
          D("itu_emb", "ITU en el embarazo", "cant_miss", 1.4, [("embarazo", 3.0, "Embarazo")], [], "Toda ITU en gestante requiere tratamiento y control.", "Urocultivo.", requires_pregnancy=True)],
         [RF("RF-DIS-PIELO", "Fiebre o dolor lumbar con disuria", ["fiebre", "dolor_lumbar"], "Posible pielonefritis.", "Hidratar, antibiótico según guía local y remisión si hay sepsis o embarazo.", "alta")],
         [],
         S("idsa_uti", "who_anc")),
    ]
    for id_, label, syn, mods, diffs, flags, scales, sources in specs:
        C(complaint(id=id_, label=label, synonyms=syn, modules=mods, differentials=diffs, red_flags=flags, scales=scales, sources=sources,
                    questions=["¿Desde cuándo y cómo empezó?", "¿Hay fiebre, dificultad para respirar, sangrado o alteración de conciencia?", "¿Qué enfermedades y medicamentos tiene?", "¿Hay embarazo posible?"],
                    management={"now": ["Signos vitales y examen dirigido al motivo.", "Busque banderas rojas antes de un manejo sintomático."],
                                "workup_basic": ["Signos vitales", "Examen físico dirigido"],
                                "workup_lab": ["Laboratorio según el diferencial principal, si está disponible"],
                                "workup_imaging": ["Imagen solo si cambia la conducta y el nivel la tiene"],
                                "refer": ["Remita si hay inestabilidad, banderas rojas o si el estudio necesario no está disponible."]}))

even_more()


def last_block():
    C = COMPLAINTS.append
    items = [
        complaint(id="sangrado_vaginal", label="Sangrado vaginal", synonyms=["sangrado vaginal", "metrorragia", "sangrado genital", "hemorragia vaginal", "sangrado despues del parto", "sangrado después del parto"],
                  modules=["ginecologia_obstetricia", "medicina-interna"],
                  differentials=[
                      D("sua", "Sangrado uterino anormal", "common", 2.4, [("sangrado_vaginal", 1.2, "Sangrado vaginal")], [("embarazo", 1.6, "Si hay embarazo el abordaje cambia"), ("hipotension", 1.4, "Inestabilidad")], "Sangrado en no gestante.", "Descartar embarazo y anemia."),
                      D("aborto", "Aborto / pérdida gestacional", "cant_miss", 2.0, [("embarazo", 2.4, "Embarazo"), ("sangrado_vaginal", 1.2, "Sangrado"), ("dolor_pelvico", 1.0, "Dolor")], [], "Sangrado en la primera mitad del embarazo.", "Prueba de embarazo, Rh y remisión si hay dolor o inestabilidad."),
                      D("ecto_sv", "Embarazo ectópico", "cant_miss", 2.2, [("amenorrea", 1.8, "Atraso"), ("dolor_pelvico", 1.6, "Dolor"), ("sincope", 1.6, "Síncope"), ("hipotension", 2.0, "Hipotensión")], [], "Sangrado + dolor en mujer fértil.", "Prueba de embarazo urgente."),
                      D("hpp", "Hemorragia posparto", "cant_miss", 2.0, [("sangrado_posparto", 3.0, "Sangrado después del parto"), ("hipotension", 1.6, "Hipotensión")], [], "Sangrado posparto: código rojo.", "Masaje uterino, uterotónicos y traslado.", requires_pregnancy=True),
                      D("ca_cx", "Cáncer de cuello u otra causa orgánica", "common", 1.1, [("sangrado_posmenopausico", 0.2, ""), ("edad_mayor_50", 1.0, "Posmenopausia")], [], "Sangrado posmenopáusico requiere estudio.", "Citología/colposcopia según programa."),
                  ],
                  red_flags=[RF("RF-SV-INEST", "Sangrado con inestabilidad", ["hipotension", "sincope", "shock"], "Hemorragia con compromiso hemodinámico.", "Vía venosa, cuantificar y trasladar.", "critica")],
                  scales=[SC("obgyn_shock_index", "Índice de choque si hay sangrado e inestabilidad. Opcional.", ["sangrado_vaginal", "hipotension"], ["ginecologia_obstetricia"])],
                  questions=["¿Está embarazada o podría estarlo?", "¿Cuántas toallas usa y hay coágulos o mareo?", "¿Tuvo un parto reciente?", "¿Hay dolor, fiebre o flujo?"],
                  management={"now": ["Signos vitales, cuantificar el sangrado y prueba de embarazo.", "Si hay choque, reanimar y trasladar."], "workup_basic": ["PA, FC, prueba de embarazo"], "workup_lab": ["Hemoglobina, Rh", "Prueba de embarazo cuantitativa si hay"], "workup_imaging": ["Ecografía pélvica"], "refer": ["Remita inestabilidad, embarazo con dolor, posparto o sangrado abundante."]},
                  sources=S("acog_bleed", "figo_pph", "who_anc")),
        complaint(id="sangrado_embarazo", label="Sangrado en el embarazo", synonyms=["sangrado en el embarazo", "sangrado embarazada", "metrorragia del embarazo"],
                  modules=["ginecologia_obstetricia"],
                  differentials=[
                      D("amenaza", "Amenaza de aborto", "common", 2.2, [("sangrado_vaginal", 1.2, "Sangrado"), ("embarazo", 1.5, "Embarazo")], [("hipotension", 1.4, "Inestabilidad")], "Sangrado con cérvix cerrado.", "Ecografía y Rh."),
                      D("ecto2", "Embarazo ectópico", "cant_miss", 2.4, [("dolor_pelvico", 1.6, "Dolor"), ("sincope", 1.6, "Síncope"), ("hipotension", 2.0, "Choque")], [], "Primera causa que no se puede omitir.", "Remisión."),
                      D("placenta", "Placenta previa / desprendimiento", "cant_miss", 1.8, [("sangrado_vaginal", 1.0, "Sangrado en segunda mitad"), ("dolor_abdominal", 1.2, "Dolor"), ("contracciones", 1.0, "Contracciones")], [], "Sangrado de segunda mitad.", "No tacto vaginal; remisión."),
                      D("mola", "Enfermedad trofoblástica", "common", 0.8, [("vomito", 1.0, "Hiperemesis"), ("hipertension", 0.8, "HTA temprana")], [], "Sospecha por clínica y ecografía.", "Remisión."),
                  ],
                  red_flags=[RF("RF-SE-CHOQUE", "Sangrado obstétrico con choque", ["hipotension", "sincope"], "Emergencia obstétrica.", "Código rojo y traslado.", "critica")],
                  scales=[SC("obgyn_shock_index", "Índice de choque obstétrico. Opcional.", ["siempre"], ["ginecologia_obstetricia"]), SC("obgyn_meows", "MEOWS si hay deterioro materno. Opcional.", ["siempre"], ["ginecologia_obstetricia"])],
                  questions=["¿Cuántas semanas tiene?", "¿Hay dolor, mareo o salida de líquido?", "¿Siente movimientos fetales?"],
                  management={"now": ["No haga tacto vaginal si el sangrado es de segunda mitad.", "Signos vitales, vía venosa si hay inestabilidad y remisión."], "workup_basic": ["Edad gestacional, PA, FC, movimientos fetales"], "workup_lab": ["Hemoglobina, Rh"], "workup_imaging": ["Ecografía obstétrica"], "refer": ["Todo sangrado del embarazo con dolor, inestabilidad o segunda mitad se remite."]},
                  sources=S("acog_bleed", "who_anc", "figo_pph")),
        complaint(id="dolor_pelvico", label="Dolor pélvico", synonyms=["dolor pelvico", "dolor pélvico", "dolor en bajo vientre", "dolor hipogastrico"],
                  modules=["ginecologia_obstetricia", "medicina-interna"],
                  differentials=[
                      D("epi", "Enfermedad pélvica inflamatoria", "common", 2.2, [("flujo_vaginal", 1.4, "Flujo"), ("fiebre", 1.2, "Fiebre"), ("dolor_pelvico", 1.0, "Dolor pélvico")], [], "Dolor pélvico con flujo o fiebre.", "Examen y tratar ITS."),
                      D("ecto3", "Embarazo ectópico", "cant_miss", 2.3, [("amenorrea", 1.8, "Atraso"), ("sangrado_vaginal", 1.4, "Sangrado"), ("sincope", 1.6, "Síncope")], [], "Descartar siempre en edad fértil.", "Prueba de embarazo."),
                      D("torsion", "Torsión anexial", "cant_miss", 1.6, [("dolor_anexial", 1.8, "Dolor anexial súbito"), ("vomito", 1.2, "Vómito"), ("nausea", 1.0, "Náuseas")], [], "Dolor súbito con vómito.", "Ecografía Doppler y cirugía."),
                      D("quiste", "Quiste ovárico roto o hemorrágico", "common", 1.5, [("dolor_anexial", 1.2, "Dolor anexial")], [("hipotension", 1.2, "Si hay choque, pensar ruptura")], "Dolor de inicio súbito a mitad de ciclo.", "Ecografía."),
                      D("apend_p", "Apendicitis", "cant_miss", 1.4, [("fid", 2.0, "FID"), ("fiebre", 1.0, "Fiebre"), ("vomito", 0.8, "Vómito")], [], "Puede presentarse como dolor pélvico.", "Valoración quirúrgica."),
                      D("dismen", "Dismenorrea", "common", 1.3, [("dismenorrea", 2.4, "Relación con la menstruación")], [("fiebre", 1.2, "Fiebre")], "Dolor cíclico sin signos de alarma.", "Analgesia y seguimiento."),
                  ],
                  red_flags=[RF("RF-DP-ECT", "Dolor pélvico con síncope o atraso", ["sincope", "amenorrea", "hipotension"], "Posible ectópico roto.", "Prueba de embarazo y remisión.", "critica")],
                  scales=[],
                  questions=["¿Hay atraso menstrual o prueba de embarazo?", "¿El dolor es súbito?", "¿Hay flujo, fiebre o sangrado?", "¿El dolor se va a la fosa iliaca derecha?"],
                  management={"now": ["Prueba de embarazo y signos vitales.", "Examen abdominal y, si es posible, pélvico."], "workup_basic": ["Prueba de embarazo", "Signos vitales"], "workup_lab": ["Hemograma", "Pruebas de ITS si hay flujo"], "workup_imaging": ["Ecografía pélvica"], "refer": ["Remita ectópico, torsión, peritonitis o inestabilidad."]},
                  sources=S("nice_pid", "acog_bleed", "wses_appy")),
        complaint(id="ictericia", label="Ictericia", synonyms=["ictericia", "ojos amarillos", "piel amarilla"],
                  modules=["medicina-interna", "cirugia-general", "pediatria"],
                  differentials=[
                      D("hep_viral", "Hepatitis viral aguda", "common", 2.2, [("coluria", 1.4, "Coluria"), ("nausea", 1.0, "Náuseas"), ("dolor_abdominal", 0.8, "Dolor en hipocondrio")], [], "Ictericia con pródromo digestivo.", "Pruebas hepáticas."),
                      D("coledoco", "Obstrucción biliar / coledocolitiasis", "cant_miss", 2.0, [("hipocondrio_derecho", 1.6, "Dolor biliar"), ("coluria", 1.2, "Coluria"), ("heces_acolicas", 1.6, "Acolia")], [], "Ictericia obstructiva.", "Ecografía."),
                      D("colang_i", "Colangitis", "cant_miss", 1.8, [("fiebre", 2.0, "Fiebre"), ("hipocondrio_derecho", 1.4, "Dolor"), ("hipotension", 1.6, "Hipotensión")], [], "Ictericia + fiebre + dolor.", "Antibiótico y drenaje."),
                      D("farmaco_i", "Hepatitis tóxica o por fármacos", "common", 1.4, [("acetaminofen", 0.2, ""), ("alcohol", 1.2, "Alcohol")], [], "Revisar fármacos y tóxicos.", "Suspender hepatotóxicos."),
                      D("hemolisis", "Hemólisis", "common", 1.2, [("anemia", 1.4, "Anemia"), ("orina_oscura", 1.0, "Orina oscura")], [], "Ictericia con anemia y sin colestasis marcada.", "Hemograma, bilirrubina indirecta."),
                      D("falla_hep", "Falla hepática aguda", "cant_miss", 1.3, [("alteracion_conciencia", 2.2, "Encefalopatía"), ("sangrado", 1.2, "Sangrado")], [], "Ictericia con encefalopatía.", "Remisión a centro con hepatología."),
                      D("neo_i", "Ictericia obstructiva maligna", "cant_miss", 1.0, [("perdida_peso", 1.6, "Pérdida de peso"), ("edad_mayor_50", 1.0, "Edad"), ("masa", 1.2, "Masa")], [], "Ictericia indolora progresiva.", "Imagen y remisión."),
                  ],
                  red_flags=[RF("RF-ICT-COL", "Ictericia con fiebre o encefalopatía", ["fiebre", "alteracion_conciencia", "hipotension"], "Colangitis o falla hepática.", "Remisión urgente.", "critica")],
                  scales=[SC("child_pugh", "Child-Pugh si ya hay hepatopatía crónica y laboratorios. Opcional.", ["ictericia"], ["medicina-interna"]), SC("meld_na", "MELD-Na solo con laboratorios completos. Opcional.", ["ictericia"], ["medicina-interna"])],
                  questions=["¿Hay fiebre, dolor o confusión?", "¿La orina está oscura y las heces claras?", "¿Qué medicamentos o alcohol consume?", "¿Hay pérdida de peso?"],
                  management={"now": ["Busque encefalopatía, fiebre, sangrado e hipotensión.", "Revise fármacos."], "workup_basic": ["Estado mental, signos vitales, examen abdominal"], "workup_lab": ["Bilirrubinas, transaminasas, FA, INR, hemograma"], "workup_imaging": ["Ecografía hepatobiliar"], "refer": ["Remita colangitis, falla hepática, INR alto o sospecha de obstrucción maligna."]},
                  sources=S("easl_liver", "tokyo")),
        complaint(id="hemorragia_digestiva", label="Hemorragia digestiva", synonyms=["hemorragia digestiva", "hematemesis", "melena", "sangrado digestivo", "vomito con sangre", "heces negras", "sangrado rectal"],
                  modules=["medicina-interna", "cirugia-general"],
                  differentials=[
                      D("ulcera", "Úlcera péptica sangrante", "cant_miss", 2.6, [("melena", 1.6, "Melena"), ("hematemesis", 1.8, "Hematemesis"), ("aines", 1.4, "AINES"), ("epigastrio", 1.0, "Epigastralgia")], [], "Causa frecuente de sangrado alto.", "Reanimación y endoscopia."),
                      D("varices", "Sangrado variceal", "cant_miss", 1.8, [("hematemesis", 1.6, "Hematemesis"), ("ictericia", 1.2, "Hepatopatía"), ("alcohol", 1.2, "Alcohol")], [], "Sangrado alto en hepatópata.", "Vía aérea, vasoconstrictor y traslado."),
                      D("mallory", "Desgarro de Mallory-Weiss", "common", 1.3, [("vomito", 1.4, "Vómito previo"), ("hematemesis", 1.2, "Hematemesis")], [], "Hematemesis después de vómitos.", "Endoscopia."),
                      D("baja", "Sangrado digestivo bajo", "common", 1.6, [("hematoquecia", 2.2, "Hematoquecia")], [("hematemesis", 1.0, "Hematemesis orienta a origen alto")], "Sangre roja o vinosa por recto.", "Descartar inestabilidad y origen alto."),
                      D("divert_sang", "Divertículos / angiodisplasia", "common", 1.2, [("hematoquecia", 1.4, "Hematoquecia"), ("edad_mayor_50", 1.0, "Edad")], [], "Sangrado bajo indoloro en adulto mayor.", "Colonoscopia según estabilidad."),
                  ],
                  red_flags=[RF("RF-HD-CHOQUE", "Sangrado con choque", ["hipotension", "sincope", "shock", "hematemesis"], "Hemorragia con compromiso.", "Dos vías, cristaloides juiciosos y traslado.", "critica")],
                  scales=[SC("glasgow_blatchford", "Glasgow-Blatchford estima riesgo en sangrado alto si hay BUN y Hb. Opcional.", ["melena", "hematemesis"], ["medicina-interna"])],
                  questions=["¿Es vómito con sangre, melena o sangre roja?", "¿Hay mareo, síncope o dolor?", "¿Toma AINES, anticoagulantes o tiene cirrosis?"],
                  management={"now": ["ABC, dos accesos venosos si hay inestabilidad, y suspender AINES.", "No dar vía oral."], "workup_basic": ["PA, FC, perfusión", "Tacto rectal si es pertinente"], "workup_lab": ["Hemoglobina, BUN, pruebas de coagulación"], "workup_imaging": ["Endoscopia en centro con ese recurso"], "refer": ["Todo sangrado con inestabilidad, hematemesis o sospecha variceal se remite."]},
                  sources=S("bsg_gib")),
        complaint(id="edema", label="Edema", synonyms=["edema", "hinchazon", "hinchazón", "piernas hinchadas", "pierna hinchada", "anasarca"],
                  modules=["medicina-interna"],
                  differentials=[
                      D("ic_e", "Insuficiencia cardíaca", "common", 2.4, [("edema", 1.0, "Edema"), ("disnea", 1.6, "Disnea"), ("ortopnea", 1.8, "Ortopnea"), ("antecedente_ic", 1.8, "IC previa")], [], "Edema con síntomas de congestión.", "NYHA solo si se confirma IC crónica y se llena; no aplica a otros motivos."),
                      D("tvp_e", "Trombosis venosa profunda", "cant_miss", 2.0, [("edema_unilateral", 2.6, "Edema unilateral"), ("dolor_lumbar", 0.2, ""), ("viaje_inmovilidad", 1.2, "Inmovilidad"), ("cancer", 1.0, "Cáncer")], [], "Una sola pierna hinchada y dolorosa.", "Wells TVP opcional."),
                      D("renal_e", "Síndrome nefrótico / enfermedad renal", "common", 1.5, [("edema", 1.0, "Edema"), ("oliguria", 1.2, "Oliguria"), ("espuma", 0.2, "")], [], "Edema con proteinuria u oliguria.", "Creatinina y uroanálisis."),
                      D("hep_e", "Cirrosis / hipoalbuminemia", "common", 1.4, [("ictericia", 1.4, "Ictericia"), ("ascitis", 0.2, ""), ("alcohol", 1.0, "Alcohol")], [], "Edema con estigmas de hepatopatía.", "Albúmina y pruebas hepáticas."),
                      D("farmaco_e", "Edema por fármacos", "common", 1.1, [("aines", 0.8, "AINES u otros fármacos")], [], "Inicio tras calcioantagonista, AINE u hormonas.", "Revisar medicamentos."),
                      D("embarazo_e", "Preeclampsia", "cant_miss", 1.2, [("embarazo", 2.6, "Embarazo"), ("hipertension", 1.6, "HTA"), ("cefalea", 1.0, "Cefalea")], [], "Edema de cara y manos con HTA en gestante.", "PA y remisión obstétrica.", requires_pregnancy=True),
                  ],
                  red_flags=[RF("RF-ED-TVP", "Edema unilateral o disnea súbita", ["edema_unilateral", "disnea", "dolor_toracico"], "Posible TVP/TEP.", "No masajear; remisión.", "alta"),
                             RF("RF-ED-IC", "Edema con disnea de reposo o hipoxemia", ["ortopnea", "spo2_baja"], "Congestión aguda.", "Oxígeno y traslado.", "critica")],
                  scales=[SC("nyha", "NYHA solo tiene sentido si el edema corresponde a insuficiencia cardíaca crónica ya conocida. Opcional.", ["antecedente_ic", "ortopnea"], ["medicina-interna"]), SC("wells_dvt", "Wells de TVP si el edema es unilateral. Opcional.", ["edema_unilateral"], ["medicina-interna"])],
                  questions=["¿Es una o ambas piernas?", "¿Hay disnea, ortopnea o dolor torácico?", "¿Orina menos o tiene espuma?", "¿Está embarazada?"],
                  management={"now": ["Compare ambas piernas, busque fóvea, signos de TVP y congestión pulmonar.", "Mida PA y SpO2."], "workup_basic": ["Inspección de miembros", "Auscultación pulmonar", "PA"], "workup_lab": ["Creatinina, albúmina, uroanálisis", "Dímero D si Wells bajo y hay laboratorio"], "workup_imaging": ["Ecografía Doppler si sospecha TVP", "Radiografía de tórax si hay disnea"], "refer": ["Remita TVP proximal, disnea con hipoxemia o anasarca con oliguria."]},
                  sources=S("esc_hf", "nice_pe", "kdigo", "acog_pe")),
        complaint(id="palpitaciones", label="Palpitaciones", synonyms=["palpitaciones", "taquicardia", "el corazon se acelera", "arritmia"],
                  modules=["medicina-interna"],
                  differentials=[
                      D("sinusal", "Taquicardia sinusal (fiebre, anemia, ansiedad, dolor)", "common", 2.2, [("fiebre", 1.2, "Fiebre"), ("ansiedad", 1.2, "Ansiedad"), ("anemia", 1.0, "Anemia")], [("sincope", 1.2, "Síncope")], "Ritmo rápido regular con causa aparente.", "Tratar la causa."),
                      D("fa", "Fibrilación auricular", "common", 2.0, [("palpitaciones", 1.0, "Palpitaciones irregulares"), ("edad_mayor_50", 0.8, "Edad")], [], "Pulso irregular.", "ECG; CHA2DS2-VASc opcional si se confirma FA."),
                      D("tpsv", "Taquicardia paroxística supraventricular", "common", 1.6, [("palpitaciones", 1.2, "Inicio y fin súbitos")], [], "Crisis de inicio súbito.", "ECG durante la crisis; maniobras vagales."),
                      D("tv", "Taquicardia ventricular", "cant_miss", 1.4, [("sincope", 1.8, "Síncope"), ("dolor_toracico", 1.4, "Dolor"), ("hipotension", 1.8, "Hipotensión"), ("antecedente_ic", 1.2, "Cardiopatía")], [], "Palpitaciones con inestabilidad.", "Cardioversión si hay inestabilidad."),
                      D("tep_p", "Tromboembolismo pulmonar", "cant_miss", 1.1, [("disnea", 1.4, "Disnea"), ("dolor_pleuritico", 1.0, "Dolor")], [], "Taquicardia con disnea.", "Wells opcional."),
                      D("tiroides_p", "Hipertiroidismo", "common", 1.2, [("perdida_peso", 1.2, "Pérdida de peso"), ("temblor", 0.2, ""), ("calor", 0.2, "")], [], "Palpitaciones con síntomas adrenérgicos.", "TSH si hay laboratorio."),
                  ],
                  red_flags=[RF("RF-PAL-INEST", "Palpitaciones con síncope, dolor o hipotensión", ["sincope", "dolor_toracico", "hipotension", "disnea"], "Posible arritmia grave.", "ECG y traslado.", "critica")],
                  scales=[SC("cha2ds2_vasc", "Solo si el ECG confirma fibrilación auricular. Opcional.", ["palpitaciones"], ["medicina-interna"])],
                  questions=["¿El pulso es regular o irregular?", "¿Empieza y termina de golpe?", "¿Hubo síncope, dolor o disnea?", "¿Toma estimulantes o tiene tiroides?"],
                  management={"now": ["Mida FC, PA y haga ECG si hay equipo.", "Si hay inestabilidad, trate como emergencia."], "workup_basic": ["Pulso, PA, ECG"], "workup_lab": ["Hemoglobina, TSH, electrolitos"], "workup_imaging": [], "refer": ["Remita inestabilidad, síncope, sospecha de TV o FA nueva con compromiso."]},
                  sources=S("esc_af", "aha_palp")),
        complaint(id="deficit_focal", label="Debilidad o déficit focal", synonyms=["debilidad", "hemiparesia", "deficit neurologico", "no puede mover", "acv", "derrame", "perdida de fuerza", "afasia"],
                  modules=["medicina-interna"],
                  differentials=[
                      D("acv_i", "ACV isquémico", "cant_miss", 3.2, [("deficit_focal", 2.4, "Déficit focal súbito"), ("disartria", 1.4, "Disartria"), ("asimetria_facial", 0.2, "")], [], "Déficit focal de inicio súbito: tiempo es cerebro.", "Hora de inicio, glucemia y remisión."),
                      D("acv_h", "ACV hemorrágico", "cant_miss", 2.0, [("cefalea", 1.4, "Cefalea"), ("vomito", 1.2, "Vómito"), ("hipertension", 1.4, "HTA"), ("alteracion_conciencia", 1.4, "Compromiso de conciencia")], [], "Déficit con cefalea, vómito o HTA severa.", "TC urgente."),
                      D("ait_d", "Ataque isquémico transitorio", "cant_miss", 1.6, [("deficit_focal", 1.2, "Déficit que resolvió")], [], "Déficit transitorio: alto riesgo de ACV.", "Remisión el mismo día."),
                      D("hipo_d", "Hipoglucemia", "cant_miss", 1.8, [("hipoglucemia", 3.0, "Glucometría baja"), ("antecedente_diabetes", 1.2, "Diabetes")], [], "Puede imitar un ACV.", "Glucometría inmediata."),
                      D("todd", "Parálisis de Todd / postictal", "common", 1.2, [("convulsion", 2.2, "Convulsión previa")], [], "Déficit después de una crisis.", "Reevaluar; no atribuir todo a Todd si persiste."),
                      D("guillain", "Guillain-Barré", "cant_miss", 1.1, [("debilidad", 1.4, "Debilidad ascendente"), ("arreflexia", 0.2, "")], [], "Debilidad progresiva, a veces tras infección.", "Vigilar capacidad vital y remitir."),
                      D("mielopatia", "Compresión medular", "cant_miss", 1.2, [("anestesia_silla", 1.8, "Nivel o esfínteres"), ("dolor_lumbar", 1.0, "Dolor de espalda"), ("cancer", 1.4, "Cáncer")], [], "Debilidad de piernas con nivel sensitivo.", "Remisión urgente."),
                  ],
                  red_flags=[RF("RF-DEF-ACV", "Déficit focal agudo", ["deficit_focal", "disartria"], "Posible ACV: ventana de reperfusión.", "Glucemia, hora de inicio y traslado a centro con imagen.", "critica")],
                  scales=[SC("glasgow_coma", "Glasgow si hay compromiso de conciencia. Opcional.", ["alteracion_conciencia"])],
                  questions=["¿A qué hora se le vio bien por última vez?", "¿Hay desviación de la cara, debilidad de un brazo o dificultad para hablar?", "¿Tuvo convulsión, trauma o hipoglucemia?", "¿Toma anticoagulantes?"],
                  management={"now": ["Anote la hora de inicio, mida glucemia y PA, y no dé nada por boca.", "Active remisión a un centro con tomografía."], "workup_basic": ["Glucemia", "Hora de inicio", "Examen neurológico breve"], "workup_lab": ["Glucemia, hemograma, coagulación si hay laboratorio"], "workup_imaging": ["TC de cráneo urgente"], "refer": ["Todo déficit focal agudo se remite de inmediato."], "level4": ["Código ACV, imagen y reperfusión si está indicada."]},
                  sources=S("aha_stroke", "minsalud")),
        complaint(id="erupcion", label="Erupción cutánea", synonyms=["erupcion", "erupción", "rash", "brote", "ronchas", "manchas en la piel", "exantema"],
                  modules=["medicina-interna", "pediatria"],
                  differentials=[
                      D("viral_r", "Exantema viral", "common", 2.4, [("fiebre", 1.0, "Fiebre"), ("tos", 0.6, "Catarro")], [("petequias", 2.0, "Petequias")], "Brote con cuadro viral y buen estado.", "Hidratación."),
                      D("urt_r", "Urticaria", "common", 2.0, [("prurito", 1.6, "Prurito"), ("ronchas", 0.2, ""), ("erupcion", 0.6, "Habones")], [("disnea", 1.4, "Si hay disnea, pensar anafilaxia")], "Habones evanescentes.", "Antihistamínico; adrenalina si anafilaxia."),
                      D("ana_r", "Anafilaxia", "cant_miss", 1.5, [("disnea", 1.8, "Disnea"), ("estridor", 2.0, "Estridor"), ("hipotension", 1.8, "Hipotensión"), ("alergia", 1.4, "Alérgeno")], [], "Brote + compromiso respiratorio o circulatorio.", "Adrenalina IM."),
                      D("mening_r", "Meningococcemia / sepsis", "cant_miss", 1.6, [("petequias", 3.0, "Petequias o púrpura"), ("fiebre", 1.6, "Fiebre"), ("aspecto_toxico", 1.6, "Mal estado")], [], "Manchas que no blanquean con fiebre.", "Antibiótico y traslado."),
                      D("sjs", "Stevens-Johnson / NET", "cant_miss", 1.2, [("farmaco_nuevo", 2.0, "Fármaco nuevo"), ("ampollas", 1.8, "Ampollas"), ("mucosas", 0.2, "")], [], "Brote con mucosas o despegamiento.", "Suspender el fármaco y remitir."),
                      D("cel_r", "Celulitis", "common", 1.4, [("celulitis", 2.2, "Eritema, calor, dolor")], [("dolor_desproporcionado_piel", 1.8, "Dolor desproporcionado: fascitis")], "Placa eritematosa localizada.", "Marcar bordes; buscar fascitis."),
                      D("dengue_r", "Dengue", "common", 1.2, [("fiebre", 1.2, "Fiebre"), ("dengue_contexto", 1.6, "Zona endémica")], [], "Exantema en la defervescencia.", "Signos de alarma."),
                  ],
                  red_flags=[RF("RF-RAS-PET", "Petequias con fiebre", ["petequias", "fiebre"], "Posible meningococcemia.", "Traslado inmediato.", "critica"),
                             RF("RF-RAS-ANA", "Anafilaxia", ["disnea", "estridor", "hipotension"], "Reacción sistémica.", "Adrenalina IM.", "critica")],
                  scales=[],
                  questions=["¿Las manchas blanquean al presionar?", "¿Hay fiebre, dificultad para respirar o hinchazón de labios?", "¿Empezó un medicamento nuevo?", "¿Hay ampollas o dolor de mucosas?"],
                  management={"now": ["Mire si las lesiones blanquean.", "Busque compromiso de vía aérea y signos vitales."], "workup_basic": ["Signos vitales", "Inspección de piel y mucosas"], "workup_lab": ["Hemograma si hay púrpura o fiebre"], "workup_imaging": [], "refer": ["Remita púrpura febril, anafilaxia, despegamiento cutáneo o fascitis."]},
                  sources=S("nice_rash", "idsa_ssti", "who_paho_dengue")),
        complaint(id="dolor_articular", label="Dolor articular", synonyms=["dolor articular", "artralgia", "artritis", "rodilla hinchada", "dolor de articulacion"],
                  modules=["medicina-interna", "pediatria"],
                  differentials=[
                      D("septica", "Artritis séptica", "cant_miss", 2.2, [("fiebre", 1.8, "Fiebre"), ("dolor_articular", 1.2, "Articulación caliente"), ("incapacidad", 0.2, "")], [], "Una articulación aguda, caliente y muy dolorosa.", "No demorar artrocentesis y antibiótico."),
                      D("gota_a", "Gota / cristales", "common", 1.8, [("gota", 2.4, "Primer dedo o antecedente de gota")], [], "Monoartritis muy aguda.", "Descartar infección si hay fiebre."),
                      D("trauma_a", "Trauma / hemartrosis", "common", 1.6, [("trauma", 2.2, "Trauma")], [], "Dolor tras golpe o torsión.", "Radiografía si no apoya."),
                      D("viral_a", "Artralgias virales / chikungunya", "common", 1.5, [("fiebre", 1.2, "Fiebre"), ("mialgias", 1.0, "Mialgias"), ("dengue_contexto", 1.0, "Zona tropical")], [], "Poliartralgias con cuadro febril.", "Descartar dengue grave."),
                      D("reactiva", "Artritis reactiva o inflamatoria", "common", 1.2, [("uretritis", 0.2, ""), ("rigidez_matutina", 1.4, "Rigidez matutina")], [], "Oligoartritis tras infección o patrón inflamatorio.", "Remisión a reumatología si persiste."),
                      D("cel_a", "Celulitis periarticular", "common", 1.1, [("celulitis", 1.8, "Eritema de piel")], [], "La piel está más comprometida que la articulación.", "Antibiótico y reevaluar movilidad."),
                  ],
                  red_flags=[RF("RF-ART-SEP", "Monoartritis febril", ["fiebre", "dolor_articular"], "Artritis séptica hasta demostrar lo contrario.", "Remisión para artrocentesis.", "critica")],
                  scales=[],
                  questions=["¿Es una o varias articulaciones?", "¿Puede apoyarla?", "¿Hay fiebre, herida o secreción uretral?", "¿Hubo trauma?"],
                  management={"now": ["Examine calor, derrame y rango de movimiento.", "Si hay fiebre y una articulación muy dolorosa, remita."], "workup_basic": ["Examen articular y piel"], "workup_lab": ["Hemograma, PCR", "Artrocentesis en hospital"], "workup_imaging": ["Radiografía si hay trauma"], "refer": ["Remita sospecha de artritis séptica o incapacidad para apoyar."]},
                  sources=S("idsa_ssti", "who_paho_dengue")),
        complaint(id="trauma", label="Trauma", synonyms=["trauma", "traumatismo", "accidente", "golpe", "caida", "caída", "herida", "politrauma"],
                  modules=["cirugia-general", "medicina-interna", "pediatria"],
                  differentials=[
                      D("tce", "Trauma craneoencefálico", "cant_miss", 2.2, [("trauma_craneo", 2.4, "Golpe en la cabeza"), ("perdida_conciencia_trauma", 1.8, "Pérdida de conciencia"), ("vomito", 1.0, "Vómito"), ("amnesia", 1.2, "Amnesia")], [], "Trauma de cráneo con signos de alarma.", "NICE head injury; TC según criterios."),
                      D("neumo_t", "Neumotórax / trauma de tórax", "cant_miss", 1.6, [("trauma_torax", 2.0, "Trauma de tórax"), ("disnea", 1.4, "Disnea"), ("murmullo_abolido", 2.0, "Silencio")], [], "Trauma torácico con disnea.", "Descompresión si hay tensión."),
                      D("abd_t", "Trauma abdominal", "cant_miss", 1.6, [("trauma_abdominal", 2.2, "Trauma abdominal"), ("hipotension", 1.6, "Hipotensión"), ("defensa", 1.4, "Defensa")], [], "Trauma con dolor o choque.", "FAST/TC según nivel; cirugía."),
                      D("fractura_t", "Fractura / luxación", "common", 1.8, [("deformidad", 0.2, ""), ("fractura", 2.0, "Deformidad o impotencia")], [], "Dolor óseo con deformidad.", "Inmovilizar y radiografía."),
                      D("shock_t", "Choque hemorrágico", "cant_miss", 1.7, [("hipotension", 2.0, "Hipotensión"), ("taquicardia", 1.2, "Taquicardia"), ("sangrado_externo", 1.8, "Sangrado")], [], "Trauma con hipoperfusión.", "Control de hemorragia y traslado."),
                      D("raqui", "Trauma raquimedular", "cant_miss", 1.3, [("dolor_cuello", 1.4, "Dolor cervical"), ("deficit_focal", 1.6, "Déficit"), ("trauma", 0.8, "Trauma de alta energía")], [], "Déficit o dolor de columna tras trauma.", "Inmovilización."),
                  ],
                  red_flags=[RF("RF-TR-ABC", "Trauma con vía aérea, respiración o choque comprometidos", ["hipotension", "disnea", "glasgow_bajo", "sangrado_externo"], "Amenaza vital.", "ABC del trauma y traslado.", "critica")],
                  scales=[SC("glasgow_coma", "Glasgow en trauma de cráneo. Opcional pero recomendable.", ["trauma_craneo", "alteracion_conciencia"])],
                  questions=["¿Cuál fue el mecanismo?", "¿Hubo pérdida de conciencia, vómito o amnesia?", "¿Hay dificultad para respirar o dolor abdominal?", "¿Puede mover las cuatro extremidades?"],
                  management={"now": ["ABCDE del trauma, control de hemorragia externa e inmovilización cervical si el mecanismo lo indica.", "No retrase el traslado por radiografías en un paciente inestable."], "workup_basic": ["ABCDE", "Glasgow", "Exposición y control de sangrado"], "workup_lab": ["Hemoglobina y pruebas cruzadas en hospital"], "workup_imaging": ["Radiografías o TC según estabilidad y nivel"], "refer": ["Remita trauma de alta energía, TCE con alarma, choque, déficit o abdomen agudo traumático."]},
                  sources=S("atls", "nice_head_injury")),
        complaint(id="intoxicacion", label="Intoxicación", synonyms=["intoxicacion", "intoxicación", "envenenamiento", "sobredosis", "tomo pastillas", "veneno", "plaguicida", "mordedura de serpiente"],
                  modules=["medicina-interna", "pediatria"],
                  differentials=[
                      D("farma", "Intoxicación medicamentosa", "cant_miss", 2.4, [("intoxicacion", 1.6, "Ingesta"), ("alteracion_conciencia", 1.2, "Somnolencia")], [], "Ingesta de fármacos, accidental o voluntaria.", "ABC, glucemia y carbón solo si está indicado y hay vía aérea segura."),
                      D("opioide", "Intoxicación por opioides", "cant_miss", 1.6, [("drogas", 1.6, "Opioide"), ("pupilas", 1.2, "Miosis"), ("spo2_baja", 1.4, "Hipoventilación")], [], "Miosis + depresión respiratoria.", "Naloxona y soporte ventilatorio."),
                      D("benzo", "Benzodiacepinas / alcohol", "common", 1.5, [("alcohol", 1.6, "Alcohol"), ("alteracion_conciencia", 1.0, "Somnolencia")], [], "Depresión del SNC.", "Vía aérea y glucemia."),
                      D("cof", "Organofosforados", "cant_miss", 1.5, [("intoxicacion_organofosforado", 3.2, "Plaguicida"), ("sibilancias", 1.0, "Broncorrea"), ("vomito", 0.8, "Vómito")], [], "Síndrome colinérgico.", "Descontaminar, atropina y traslado."),
                      D("co_i", "Monóxido de carbono", "cant_miss", 1.3, [("exposicion_co", 3.2, "Combustión"), ("cefalea", 1.2, "Cefalea")], [], "Varios afectados o fuente de combustión.", "Oxígeno al 100 %."),
                      D("acet", "Acetaminofén", "cant_miss", 1.2, [("intoxicacion_acetaminofen", 3.0, "Acetaminofén")], [], "Puede estar asintomático al inicio.", "Nivel sérico y N-acetilcisteína en hospital."),
                      D("ofidio", "Accidente ofídico", "cant_miss", 1.3, [("mordedura_serpiente", 3.4, "Mordedura de serpiente")], [], "Mordedura con edema o sangrado.", "Inmovilizar y suero antiofídico en hospital."),
                      D("caustico", "Cáusticos", "cant_miss", 1.1, [("ingestion_caustico", 3.2, "Ingesta de cáustico")], [], "No inducir vómito.", "Vía aérea y remisión."),
                  ],
                  red_flags=[RF("RF-TOX-VIA", "Intoxicación con vía aérea o respiración comprometida", ["alteracion_conciencia", "spo2_baja", "convulsion"], "Riesgo vital.", "ABC, glucemia y traslado.", "critica")],
                  scales=[SC("glasgow_coma", "Glasgow en intoxicación con compromiso de conciencia. Opcional.", ["alteracion_conciencia"])],
                  questions=["¿Qué sustancia, cuánto y a qué hora?", "¿Fue accidental o con intención suicida?", "¿Hay vómito, convulsión o dificultad para respirar?", "¿Hay otras personas con los mismos síntomas?"],
                  management={"now": ["ABC, glucemia y retirar la fuente.", "No induzca vómito.", "Si hay ideación suicida, no deje solo al paciente."], "workup_basic": ["Glucemia", "Pupilas", "FR y SpO2", "Glasgow"], "workup_lab": ["Niveles específicos si el hospital los tiene"], "workup_imaging": ["Radiografía si hay aspiración"], "refer": ["Toda intoxicación con compromiso de conciencia, respiración, convulsión, cáusticos, ofidio u organofosforado se remite."]},
                  sources=S("who_poison", "aha_bls", "who_mhgap")),
        complaint(id="hipertension", label="Hipertensión", synonyms=["hipertension", "hipertensión", "presion alta", "presión alta", "crisis hipertensiva"],
                  modules=["medicina-interna", "ginecologia_obstetricia"],
                  differentials=[
                      D("hta_cron", "Hipertensión crónica no controlada", "common", 2.4, [("antecedente_hta", 1.6, "HTA conocida"), ("hipertension", 1.0, "PA elevada")], [("dolor_toracico", 1.2, "Dolor torácico"), ("deficit_focal", 1.6, "Déficit")], "PA alta sin daño agudo de órgano.", "Confirmar la toma y revisar adherencia."),
                      D("urgencia_h", "Urgencia hipertensiva", "common", 1.6, [("hipertension", 1.4, "PA muy alta"), ("cefalea", 0.8, "Cefalea")], [("deficit_focal", 1.4, "Déficit"), ("dolor_toracico", 1.2, "Dolor torácico")], "PA muy alta sin daño agudo.", "Descenso gradual; no bajar de golpe."),
                      D("emerg_h", "Emergencia hipertensiva", "cant_miss", 2.2, [("hipertension", 1.4, "PA severa"), ("dolor_toracico", 1.6, "Dolor torácico"), ("disnea", 1.4, "Disnea"), ("deficit_focal", 2.0, "Déficit"), ("alteracion_conciencia", 1.6, "Encefalopatía"), ("vision_alterada", 1.2, "Visión")], [], "PA alta con daño de órgano.", "Remisión para manejo endovenoso."),
                      D("pree_h", "Preeclampsia", "cant_miss", 1.8, [("embarazo", 3.0, "Embarazo ≥ 20 semanas o puerperio"), ("cefalea", 1.2, "Cefalea"), ("fosfenos", 1.4, "Fosfenos"), ("epigastrio", 1.2, "Epigastralgia")], [], "HTA en el embarazo.", "Criterios de severidad y remisión.", requires_pregnancy=True),
                      D("feo", "Causa secundaria (feocromocitoma, renal, fármacos)", "common", 0.9, [("palpitaciones", 1.0, "Paroxismos"), ("sudoracion", 1.0, "Sudoración")], [], "HTA paroxística o resistente.", "Estudio ambulatorio si no hay emergencia."),
                  ],
                  red_flags=[RF("RF-HTA-EM", "Emergencia hipertensiva", ["deficit_focal", "dolor_toracico", "disnea", "alteracion_conciencia", "pa_severa"], "PA alta con posible daño de órgano.", "No bajar la PA de forma brusca en primer nivel; remitir.", "critica"),
                             RF("RF-HTA-PE", "HTA en embarazo", ["embarazo"], "Descartar preeclampsia.", "PA, síntomas de severidad y remisión obstétrica.", "alta")],
                  scales=[SC("obgyn_preeclampsia_severidad", "Criterios de severidad de preeclampsia si hay embarazo. Opcional; los booleanos deben poder marcarse.", ["embarazo"], ["ginecologia_obstetricia"])],
                  questions=["¿Cuál es la cifra y en ambos brazos?", "¿Hay dolor de pecho, falta de aire, déficit, confusión o cambios visuales?", "¿Está embarazada o en puerperio?", "¿Toma los antihipertensivos?"],
                  management={"now": ["Repita la PA con técnica correcta, en ambos brazos.", "Busque daño de órgano: neuro, corazón, pulmón, riñón, embarazo."], "workup_basic": ["PA en ambos brazos", "Examen neurológico y cardiopulmonar"], "workup_lab": ["Creatinina, uroanálisis", "Prueba de embarazo si aplica"], "workup_imaging": ["TC si hay déficit", "ECG si hay dolor torácico"], "refer": ["Remita emergencia hipertensiva y toda preeclampsia con criterios de severidad."]},
                  sources=S("aha_htn", "acog_pe", "minsalud")),
        complaint(id="hiperglucemia", label="Hiperglucemia", synonyms=["hiperglucemia", "azucar alta", "azúcar alta", "glucemia alta", "diabetes descompensada", "cetoacidosis"],
                  modules=["medicina-interna", "pediatria"],
                  differentials=[
                      D("dm_desc", "Diabetes descompensada", "common", 2.4, [("hiperglucemia", 1.6, "Glucemia alta"), ("poliuria", 1.4, "Poliuria"), ("polidipsia", 1.4, "Polidipsia")], [("vomito", 1.0, "Vómito persistente"), ("alteracion_conciencia", 1.4, "Alteración")], "Hiperglucemia sin cetosis aparente.", "Hidratación y control."),
                      D("cad_h", "Cetoacidosis diabética", "cant_miss", 2.2, [("vomito", 1.4, "Vómito"), ("dolor_abdominal", 1.2, "Dolor abdominal"), ("hiperglucemia", 1.4, "Hiperglucemia"), ("kussmaul", 0.2, ""), ("deshidratacion", 1.2, "Deshidratación")], [], "Hiperglucemia con vómito, dolor abdominal o respiración acidótica.", "Líquidos, potasio y traslado."),
                      D("ehh_h", "Estado hiperosmolar", "cant_miss", 1.6, [("hiperglucemia", 1.6, "Glucemia muy alta"), ("alteracion_conciencia", 1.8, "Alteración"), ("deshidratacion", 1.4, "Deshidratación"), ("edad_mayor_50", 1.0, "Adulto mayor")], [], "Hiperosmolar en adulto mayor.", "Hidratación cuidadosa y remisión."),
                      D("sepsis_h", "Infección desencadenante", "common", 1.4, [("fiebre", 1.6, "Fiebre"), ("disuria", 0.8, "Foco")], [], "Buscar el precipitante.", "Tratar el foco."),
                  ],
                  red_flags=[RF("RF-HG-CAD", "Sospecha de CAD o estado hiperosmolar", ["vomito", "alteracion_conciencia", "deshidratacion", "dolor_abdominal"], "Descompensación hiperglucémica grave.", "Hidratación IV y remisión.", "critica")],
                  scales=[],
                  questions=["¿Cuál es la glucometría?", "¿Hay vómito, dolor abdominal, respiración rápida o confusión?", "¿Orina mucho y tiene mucha sed?", "¿Hay fiebre o infección?"],
                  management={"now": ["Mida glucometría y, si puede, cetonas.", "Hidrate si no hay contraindicación y busque infección."], "workup_basic": ["Glucometría", "Signos vitales", "Estado de hidratación"], "workup_lab": ["Gases, electrolitos, cetonas, creatinina"], "workup_imaging": [], "refer": ["Remita CAD, estado hiperosmolar, vómito persistente o alteración de conciencia."]},
                  sources=S("ada", "minsalud")),
        complaint(id="anemia", label="Anemia", synonyms=["anemia", "palidez", "hemoglobina baja", "cansancio y palidez"],
                  modules=["medicina-interna", "pediatria"],
                  differentials=[
                      D("ferro", "Anemia ferropénica", "common", 2.4, [("palidez", 1.2, "Palidez"), ("fatiga", 1.0, "Fatiga"), ("pica", 1.2, "Pica"), ("sangrado", 0.8, "Pérdidas")], [], "Anemia microcítica por pérdidas o dieta.", "Ferritina y buscar sangrado."),
                      D("sangrado_a", "Anemia por sangrado", "cant_miss", 2.0, [("melena", 1.8, "Melena"), ("hematemesis", 1.6, "Hematemesis"), ("sangrado_vaginal", 1.4, "Sangrado vaginal"), ("hipotension", 1.6, "Hipotensión")], [], "Anemia con pérdida evidente o inestabilidad.", "Control del sangrado."),
                      D("hemol_a", "Anemia hemolítica", "common", 1.4, [("ictericia", 1.6, "Ictericia"), ("orina_oscura", 1.2, "Orina oscura")], [], "Anemia con ictericia.", "Frotis y bilirrubina."),
                      D("cronica_a", "Anemia de enfermedad crónica / renal", "common", 1.3, [("enfermedad_renal", 0.2, ""), ("fatiga", 0.8, "Fatiga")], [], "Contexto de enfermedad crónica.", "Creatinina."),
                      D("megal_a", "Anemia megaloblástica", "common", 1.0, [("neuropatia", 0.2, ""), ("dieta", 0.2, "")], [], "Déficit de B12 o folato.", "Volumen corpuscular."),
                      D("medula", "Falla medular / leucemia", "cant_miss", 1.1, [("fiebre", 1.0, "Fiebre"), ("sangrado_encias", 1.4, "Sangrado"), ("petequias", 1.4, "Petequias"), ("dolor_oseo", 1.2, "Dolor óseo")], [], "Anemia con otras citopenias.", "Hemograma completo y remisión."),
                      D("malaria_a", "Malaria", "cant_miss", 1.0, [("fiebre", 1.4, "Fiebre"), ("malaria_zona", 2.0, "Zona de malaria")], [], "Anemia febril en zona endémica.", "Gota gruesa."),
                  ],
                  red_flags=[RF("RF-AN-INEST", "Anemia con inestabilidad o sangrado activo", ["hipotension", "sincope", "melena", "hematemesis"], "Puede requerir transfusión.", "ABC y remisión.", "critica")],
                  scales=[],
                  questions=["¿Hay sangrado visible, heces negras o menstruaciones abundantes?", "¿Hay fiebre, ictericia o moretones?", "¿Cuál fue la última hemoglobina?"],
                  management={"now": ["Busque signos de hipoperfusión y sangrado.", "No transfunda solo por una cifra si el paciente está estable y no hay laboratorio: remita según clínica."], "workup_basic": ["PA, FC, palidez, ictericia, sangrado"], "workup_lab": ["Hemograma, reticulocitos, ferritina"], "workup_imaging": [], "refer": ["Remita inestabilidad, sangrado activo, sospecha de hemólisis grave o pancitopenia."]},
                  sources=S("who_anemia", "bsg_gib", "who_malaria")),
        complaint(id="odinofagia", label="Dolor de garganta", synonyms=["odinofagia", "dolor de garganta", "dolor al tragar", "amigdalitis"],
                  modules=["medicina-interna", "pediatria"],
                  differentials=[
                      D("viral_o", "Faringitis viral", "common", 2.8, [("odinofagia", 1.0, "Odinofagia"), ("tos", 1.0, "Tos"), ("secrecion_nasal", 1.0, "Rinorrea")], [("babeo", 0.2, ""), ("estridor", 2.0, "Estridor")], "Dolor de garganta con catarro.", "Sintomático."),
                      D("estrepto", "Faringoamigdalitis estreptocócica", "common", 2.0, [("fiebre", 1.2, "Fiebre"), ("odinofagia_exudado", 1.8, "Exudado"), ("adenopatias", 1.0, "Adenopatías")], [("tos", 1.0, "La tos aleja estreptococo")], "Fiebre, exudado y ausencia de tos.", "Prueba rápida si hay; antibiótico si se confirma."),
                      D("mono_o", "Mononucleosis", "common", 1.3, [("fatiga", 1.2, "Fatiga"), ("adenopatias", 1.2, "Adenopatías"), ("odinofagia", 0.8, "Odinofagia")], [], "Adolescente con odinofagia y fatiga.", "Evitar deportes de contacto si hay esplenomegalia."),
                      D("periamig", "Absceso periamigdalino", "cant_miss", 1.4, [("trismus", 0.2, ""), ("voz_gangosa", 0.2, ""), ("odinofagia", 1.0, "Odinofagia intensa unilateral")], [], "Dolor unilateral, trismus y voz gangosa.", "Drenaje en hospital."),
                      D("epiglot_o", "Epiglotitis / obstrucción", "cant_miss", 1.3, [("babeo", 2.2, "Babeo"), ("estridor", 2.2, "Estridor"), ("disfagia", 1.2, "No puede tragar")], [], "Vía aérea amenazada.", "No examinar la faringe a la fuerza; trasladar."),
                  ],
                  red_flags=[RF("RF-ODI-VIA", "Babeo, estridor o incapacidad para tragar", ["babeo", "estridor", "disfagia"], "Vía aérea en riesgo.", "Traslado urgente.", "critica")],
                  scales=[],
                  questions=["¿Puede tragar su saliva?", "¿Hay dificultad para respirar o abrir la boca?", "¿Tiene tos o mocos?", "¿Hay fiebre?"],
                  management={"now": ["Mire si hay babeo, estridor o trismus.", "Si la vía aérea está bien, maneje el dolor y la hidratación."], "workup_basic": ["Vía aérea", "Faringe y cuello"], "workup_lab": ["Prueba rápida de estreptococo si está disponible"], "workup_imaging": [], "refer": ["Remita estridor, babeo, trismus o sospecha de absceso."]},
                  sources=S("idsa_pharyngitis", "who_imci")),
        complaint(id="otalgia", label="Dolor de oído", synonyms=["otalgia", "dolor de oido", "dolor de oído", "otitis"],
                  modules=["medicina-interna", "pediatria"],
                  differentials=[
                      D("oma", "Otitis media aguda", "common", 2.8, [("otalgia", 1.2, "Otalgia"), ("fiebre", 1.2, "Fiebre"), ("hipoacusia", 0.8, "Hipoacusia")], [], "Dolor de oído con fiebre, frecuente en niños.", "Otoscopia."),
                      D("externa", "Otitis externa", "common", 2.0, [("otalgia", 1.0, "Dolor al mover el pabellón"), ("otorrea", 1.0, "Otorrea")], [], "Dolor al traccionar el pabellón.", "Gotas óticas si no hay perforación dudosa."),
                      D("mastoid", "Mastoiditis", "cant_miss", 1.3, [("otalgia", 1.0, "Otalgia"), ("fiebre", 1.2, "Fiebre"), ("pabellon", 0.2, "")], [], "Dolor e inflamación retroauricular.", "Remisión."),
                      D("dental_ref", "Dolor referido dental o faríngeo", "common", 1.1, [("odinofagia", 1.0, "Odinofagia"), ("dolor_dental", 0.2, "")], [], "Oído normal con otro foco.", "Examinar boca y faringe."),
                      D("cuerpo_o", "Cuerpo extraño", "common", 1.0, [("cuerpo_extrano", 2.4, "Cuerpo extraño")], [], "Niño con otalgia unilateral súbita.", "Extracción cuidadosa o remisión."),
                  ],
                  red_flags=[RF("RF-OTA-MAST", "Inflamación retroauricular o compromiso general", ["fiebre", "letargo"], "Posible mastoiditis o complicación.", "Remisión.", "alta")],
                  scales=[],
                  questions=["¿Hay fiebre o secreción?", "¿Duele al mover la oreja?", "¿Hay hinchazón detrás del oído?"],
                  management={"now": ["Otoscopia si tiene otoscopio.", "Analgesia."], "workup_basic": ["Otoscopia", "Región mastoidea"], "workup_lab": [], "workup_imaging": [], "refer": ["Remita mastoiditis, lactante muy irritable o falta de respuesta."]},
                  sources=S("aap_aom", "who_imci")),
        complaint(id="ojo_rojo", label="Ojo rojo", synonyms=["ojo rojo", "conjuntivitis", "dolor ocular", "ojo irritado"],
                  modules=["medicina-interna", "pediatria"],
                  differentials=[
                      D("conj_v", "Conjuntivitis viral o bacteriana", "common", 2.6, [("ojo_rojo", 1.2, "Ojo rojo"), ("secrecion_purulenta_ojo", 1.2, "Secreción"), ("prurito", 0.6, "Prurito")], [("vision_alterada", 1.4, "Baja visual"), ("fotofobia", 1.2, "Fotofobia intensa")], "Ojo rojo con secreción y visión conservada.", "Higiene; antibiótico si secreción purulenta."),
                      D("alerg_o", "Conjuntivitis alérgica", "common", 1.8, [("prurito", 2.0, "Prurito intenso"), ("ojo_rojo", 0.8, "Ojo rojo bilateral")], [], "Prurito y lagrimeo.", "Compresas y antialérgico."),
                      D("querat", "Queratitis", "cant_miss", 1.5, [("dolor_ocular", 1.6, "Dolor"), ("fotofobia", 1.6, "Fotofobia"), ("vision_alterada", 1.4, "Visión baja"), ("lentes", 0.2, "")], [], "Dolor, fotofobia y baja visual.", "Remisión oftalmológica."),
                      D("glauc_o", "Glaucoma agudo", "cant_miss", 1.6, [("ojo_doloroso_halos", 2.8, "Halos y dolor intenso"), ("vomito", 1.2, "Náuseas"), ("vision_alterada", 1.4, "Visión borrosa")], [], "Ojo rojo doloroso con halos.", "Remisión el mismo día."),
                      D("uve_o", "Uveítis", "cant_miss", 1.2, [("fotofobia", 1.4, "Fotofobia"), ("dolor_ocular", 1.2, "Dolor"), ("vision_alterada", 1.2, "Visión")], [], "Dolor y fotofobia sin secreción.", "Oftalmología."),
                      D("trauma_o", "Trauma o cuerpo extraño", "cant_miss", 1.3, [("trauma_ocular", 2.4, "Trauma"), ("cuerpo_extrano", 2.0, "Cuerpo extraño")], [], "Ojo rojo tras trauma.", "No presionar; remitir si hay baja visual."),
                      D("orbit", "Celulitis orbitaria", "cant_miss", 1.3, [("fiebre", 1.4, "Fiebre"), ("edema_palpebral", 1.6, "Párpado hinchado"), ("dolor_al_mover", 0.2, "")], [], "Ojo rojo con dolor al mover y fiebre.", "Remisión hospitalaria."),
                  ],
                  red_flags=[RF("RF-OJO-GRAVE", "Ojo rojo con baja visual, dolor intenso o trauma", ["vision_alterada", "ojo_doloroso_halos", "trauma_ocular", "fotofobia"], "Puede ser glaucoma, queratitis o trauma penetrante.", "Remisión oftalmológica urgente.", "critica")],
                  scales=[],
                  questions=["¿Bajó la visión?", "¿Hay dolor intenso, halos o fotofobia?", "¿Hubo trauma o químico?", "¿Usa lentes de contacto?"],
                  management={"now": ["Mida agudeza visual si puede.", "No parchee un ojo con secreción ni use esteroides sin diagnóstico."], "workup_basic": ["Agudeza visual", "Pupilas", "Tinción si hay"], "workup_lab": [], "workup_imaging": [], "refer": ["Remita baja visual, trauma, químico, glaucoma o celulitis orbitaria."]},
                  sources=S("aaao", "acr_red_eye")),
        complaint(id="dificultad_respiratoria_pediatrica", label="Dificultad respiratoria pediátrica", synonyms=["dificultad respiratoria", "respira rapido", "respira rápido", "tiraje", "sibilancias", "bronquiolitis", "crup", "tos perruna"],
                  modules=["pediatria"],
                  differentials=[
                      D("bronq", "Bronquiolitis", "common", 2.6, [("sibilancias", 1.6, "Sibilancias"), ("tos", 1.2, "Tos"), ("nino", 1.0, "Lactante")], [("aspecto_toxico", 1.2, "Aspecto tóxico")], "Primer episodio de sibilancias en lactante.", "SpO2, hidratación; Wood-Downes opcional."),
                      D("crup_p", "Crup", "common", 2.0, [("tos_perruna", 2.6, "Tos perruna"), ("estridor", 2.0, "Estridor")], [], "Estridor y tos metálica.", "Westley opcional; adrenalina nebulizada si grave."),
                      D("neum_p", "Neumonía", "common", 2.2, [("fiebre", 1.4, "Fiebre"), ("taquipnea_nino", 1.6, "Respiración rápida"), ("tiraje", 1.4, "Tiraje"), ("spo2_baja", 1.4, "Hipoxemia")], [], "Taquipnea y fiebre.", "AIEPI."),
                      D("asma_p", "Crisis asmática", "common", 1.8, [("sibilancias_recurrentes", 2.0, "Sibilancias recurrentes"), ("antecedente_asma", 1.6, "Asma")], [], "Niño con asma conocida.", "Broncodilatador."),
                      D("cuext_p", "Cuerpo extraño", "cant_miss", 1.4, [("cuerpo_extrano_via_aerea", 3.2, "Atragantamiento"), ("inicio_subito", 0.2, "")], [], "Inicio súbito.", "Desobstrucción y remisión."),
                      D("neomo_p", "Neumonía grave / sepsis", "cant_miss", 1.5, [("spo2_baja", 1.8, "Hipoxemia"), ("letargo", 1.6, "Letargo"), ("cianosis", 2.0, "Cianosis")], [], "Dificultad respiratoria con signos de peligro.", "Oxígeno y traslado."),
                  ],
                  red_flags=[RF("RF-DRP", "Tiraje, cianosis, estridor en reposo o SpO2 baja", ["tiraje", "cianosis", "estridor", "spo2_baja", "letargo"], "Dificultad respiratoria grave.", "Oxígeno y remisión.", "critica")],
                  scales=[SC("ped_wood_downes_ferres", "Gradúa obstrucción bronquial en niños. Opcional.", ["sibilancias"], ["pediatria"]), SC("ped_westley_croup", "Westley si hay crup. Opcional.", ["tos_perruna", "estridor"], ["pediatria"])],
                  questions=["¿Qué edad y peso tiene?", "¿Puede comer o beber?", "¿Hay estridor, quejido o pausas?", "¿Empezó de golpe mientras comía?"],
                  management={"now": ["Cuente la FR, mida SpO2 y mire tiraje.", "Oxígeno si SpO2 < 90–92 %.", "Peso recomendado para dosis."], "workup_basic": ["FR por edad", "SpO2", "Tiraje y estado general"], "workup_lab": [], "workup_imaging": ["Radiografía si hay asimetría o mala evolución"], "refer": ["Remita hipoxemia, estridor en reposo, apnea, cianosis o incapacidad para beber."]},
                  sources=S("who_imci", "gold_asthma_peds", "gina")),
        complaint(id="deshidratacion", label="Deshidratación", synonyms=["deshidratacion", "deshidratación", "ojos hundidos", "no orina", "mucosas secas"],
                  modules=["pediatria", "medicina-interna"],
                  differentials=[
                      D("dh_leve", "Deshidratación leve", "common", 2.2, [("sed_intensa", 1.2, "Sed"), ("diarrea", 1.0, "Diarrea")], [("letargo", 1.4, "Letargo")], "Sed y mucosas algo secas, orina presente.", "Plan A/B."),
                      D("dh_mod", "Deshidratación moderada", "common", 2.0, [("ojos_hundidos", 1.6, "Ojos hundidos"), ("mucosas_secas", 1.4, "Mucosas secas"), ("pliegue_lento", 1.4, "Pliegue lento")], [], "Varios signos de deshidratación.", "Plan B supervisado."),
                      D("dh_grave", "Deshidratación grave / choque hipovolémico", "cant_miss", 2.2, [("letargo", 1.8, "Letargo"), ("incapaz_beber", 1.8, "No puede beber"), ("hipotension", 1.8, "Hipotensión"), ("llenado_capilar", 1.4, "Llenado lento")], [], "Choque o signos graves.", "Plan C y remisión."),
                      D("cad_dh", "Cetoacidosis", "cant_miss", 1.2, [("poliuria", 1.4, "Poliuria"), ("hiperglucemia", 2.0, "Hiperglucemia"), ("vomito", 1.0, "Vómito")], [], "Deshidratación con poliuria.", "Glucometría."),
                  ],
                  red_flags=[RF("RF-DH-GRAVE", "Deshidratación grave", ["letargo", "incapaz_beber", "hipotension", "ojos_hundidos"], "Riesgo de choque.", "Rehidratación y remisión.", "critica")],
                  scales=[SC("ped_cds_deshidratacion", "Escala clínica de deshidratación. Opcional; si no se llena, se usan los signos referidos.", ["diarrea", "vomito"], ["pediatria"])],
                  questions=["¿Cuántas veces ha vomitado o tenido diarrea?", "¿Orina? ¿Llora con lágrimas?", "¿Puede beber?", "¿Cuál es el peso?"],
                  management={"now": ["Clasifique hidratación con signos clínicos.", "Ofrezca suero oral si puede beber.", "Peso recomendado para calcular líquidos."], "workup_basic": ["Estado general", "Ojos, mucosas, pliegue, llenado capilar", "Diuresis"], "workup_lab": ["Electrolitos si hay letargo o plan C"], "workup_imaging": [], "refer": ["Remita deshidratación grave, choque, vómito incoercible o alteración de conciencia."]},
                  sources=S("who_diarrhea", "who_imci")),
        complaint(id="ictericia_neonatal", label="Ictericia neonatal", synonyms=["ictericia neonatal", "bebe amarillo", "bebé amarillo", "ictericia en recien nacido", "ictericia"],
                  modules=["pediatria"],
                  differentials=[
                      D("fisio", "Ictericia fisiológica", "common", 2.4, [("ictericia", 1.2, "Ictericia después de las 24 h")], [("ictericia_primeras_24h", 2.4, "Antes de 24 h"), ("letargo", 1.4, "Letargo")], "Aparece después del primer día en neonato a término que succiona bien.", "Control clínico y bilirrubina si es posible."),
                      D("lactancia", "Ictericia por lactancia / deshidratación", "common", 1.6, [("succion_debil", 1.4, "Succión pobre"), ("perdida_peso", 1.2, "Pérdida de peso")], [], "Poca ingesta.", "Apoyo a la lactancia."),
                      D("hemol_n", "Hemólisis (incompatibilidad, sepsis)", "cant_miss", 1.8, [("ictericia_primeras_24h", 2.8, "Ictericia en las primeras 24 h"), ("palidez", 1.2, "Palidez")], [], "Ictericia precoz.", "Remisión para bilirrubina y Coombs."),
                      D("colestasis", "Colestasis / atresia biliar", "cant_miss", 1.4, [("ictericia_prolongada", 2.2, "Ictericia prolongada"), ("heces_acolicas", 2.4, "Heces acólicas"), ("coluria", 1.6, "Coluria")], [], "Ictericia después de 14 días o heces claras.", "Remisión: la atresia es tiempo-dependiente."),
                      D("sepsis_i", "Sepsis neonatal", "cant_miss", 1.5, [("fiebre", 1.6, "Fiebre"), ("letargo", 1.6, "Letargo"), ("succion_debil", 1.4, "Succión débil")], [], "Ictericia con mal aspecto.", "Remisión inmediata."),
                  ],
                  red_flags=[RF("RF-IN-PRECOZ", "Ictericia en las primeras 24 horas o neonato que luce enfermo", ["ictericia_primeras_24h", "letargo", "fiebre", "succion_debil"], "No es fisiológica.", "Remisión.", "critica"),
                             RF("RF-IN-COLES", "Heces acólicas o ictericia prolongada", ["heces_acolicas", "ictericia_prolongada"], "Posible colestasis.", "Remisión a pediatría.", "alta")],
                  scales=[],
                  questions=["¿Cuántas horas o días de vida tiene?", "¿La ictericia empezó el primer día?", "¿De qué color son las heces y la orina?", "¿Succiona bien?"],
                  management={"now": ["Estime extensión (cara, tronco, palmas).", "Valore succión, tono y temperatura.", "Si hay bilirrubinómetro, úselo; si no, remita si hay alarma."], "workup_basic": ["Edad en horas", "Extensión de la ictericia", "Succión y estado general"], "workup_lab": ["Bilirrubina total y directa", "Grupo sanguíneo y Coombs"], "workup_imaging": [], "refer": ["Remita ictericia < 24 h, palmas amarillas, mal aspecto, prematuro o heces acólicas."]},
                  sources=S("aap_bili", "nice_jaundice", "who_imci")),
        complaint(id="dolor_toracico_trauma_placeholder", label="placeholder", synonyms=["___never___"], modules=[], differentials=[], red_flags=[], scales=[], questions=[], management={}, sources=[]),
    ]
    for item in items:
        if item["id"] != "dolor_toracico_trauma_placeholder":
            C(item)

last_block()


def write_markdown(complaint: dict) -> None:
    module = (complaint.get("modules") or ["medicina-interna"])[0]
    folder = {
        "medicina-interna": ROOT / "knowledge-base" / "sources" / "medicina-interna" / "motivos-consulta",
        "pediatria": ROOT / "knowledge-base" / "sources" / "pediatria" / "motivos-consulta",
        "ginecologia_obstetricia": ROOT / "knowledge-base" / "sources" / "ginecologia_obstetricia" / "motivos-consulta",
        "cirugia-general": ROOT / "knowledge-base" / "sources" / "cirugia-general" / "motivos-consulta",
    }[module]
    folder.mkdir(parents=True, exist_ok=True)
    fuentes = complaint.get("sources") or []
    lines = [
        "---",
        f"id: motivo-{complaint['id']}",
        f"modulo: {module.replace('-', '_')}",
        "especialidad: motivos_consulta",
        f"sindrome: {complaint['id']}",
        "tipo: abordaje",
        "poblacion: general",
        "fuentes:",
    ]
    for src in fuentes:
        lines.append(f"  - nombre: \"{src['nombre']}\"")
        lines.append(f"    organizacion: \"{src['organizacion']}\"")
        lines.append(f"    anio: {src['anio']}")
        lines.append(f"    url: \"{src['url']}\"")
        lines.append(f"    licencia: \"{src['licencia']}\"")
    lines += [
        "version: \"0.2\"",
        "fecha_revision: \"2026-12-29\"",
        "estado: borrador_pendiente_revision_medica",
        "idioma: es",
        "---",
        "",
        f"# {complaint['label']}: abordaje por motivo de consulta",
        "",
        "> Borrador de apoyo a la decisión clínica, pendiente de revisión médica. No sustituye el juicio presencial.",
        "",
        "## Diagnósticos diferenciales",
        "",
    ]
    for diff in complaint.get("differentials") or []:
        kind = "no omitir" if diff.get("kind") == "cant_miss" else "frecuente"
        lines.append(f"- **{diff['name']}** ({kind}): {diff.get('reasoning') or diff['name']}. Estudio sugerido: {diff.get('suggested_test')}.")
    lines += ["", "## Banderas rojas", ""]
    for flag in complaint.get("red_flags") or []:
        lines.append(f"- **{flag['label']}**: {flag.get('reason')} Acción: {flag.get('action')}")
    if not complaint.get("red_flags"):
        lines.append("- Reevaluar signos vitales y signos de alarma del motivo.")
    lines += ["", "## Escalas sugeridas (opcionales)", ""]
    for scale in complaint.get("scales") or []:
        lines.append(f"- **{scale['id']}**: {scale.get('reason')} No es obligatoria.")
    if not complaint.get("scales"):
        lines.append("- No hay una escala específica imprescindible para este motivo. El análisis no depende de escalas.")
    lines += ["", "## Preguntas clave", ""]
    for q in complaint.get("questions") or []:
        lines.append(f"- {q}")
    lines += ["", "## Conducta inicial y remisión", ""]
    management = complaint.get("management") or {}
    for item in management.get("now") or []:
        lines.append(f"- {item}")
    for item in management.get("refer") or []:
        lines.append(f"- Remisión: {item}")
    lines += ["", "## Fuentes", ""]
    for src in fuentes:
        lines.append(f"- {src['nombre']}. {src['organizacion']}. {src['anio']}. {src['url']}")
    lines.append("")
    (folder / f"{complaint['id']}.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    # Quitar duplicados por id, conservando el primero.
    seen = set()
    unique = []
    for item in COMPLAINTS:
        if item["id"] in seen or not item.get("differentials"):
            continue
        seen.add(item["id"])
        unique.append(item)
    payload = {
        "version": "0.2",
        "estado": "borrador_pendiente_revision_medica",
        "idioma": "es",
        "aviso": "Síntesis original para apoyo clínico offline. Pendiente de revisión médica.",
        "complaints": unique,
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    for item in unique:
        write_markdown(item)
    sources = {(s["nombre"], s["organizacion"], s["anio"]) for item in unique for s in item.get("sources") or []}
    print(f"complaints={len(unique)} sources={len(sources)}")


if __name__ == "__main__":
    main()
