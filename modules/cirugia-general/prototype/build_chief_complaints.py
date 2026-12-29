#!/usr/bin/env python3
"""Genera el catálogo de motivos de Cirugía General. Síntesis original. Pendiente de revisión médica."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "knowledge-base" / "clinical" / "chief_complaints_cirugia.json"

SRC = {
    "wses_appy": {"nombre": "Diagnosis and treatment of acute appendicitis: 2020 update of the WSES Jerusalem guidelines", "organizacion": "World Society of Emergency Surgery", "anio": 2020, "url": "https://wjes.biomedcentral.com/articles/10.1186/s13017-020-00306-3", "licencia": "CC BY 4.0 (síntesis original con atribución)", "version": "2020 update"},
    "wses_chole": {"nombre": "2020 WSES updated guidelines for the diagnosis and treatment of acute calculus cholecystitis", "organizacion": "World Society of Emergency Surgery", "anio": 2020, "url": "https://wjes.biomedcentral.com/articles/10.1186/s13017-020-00336-x", "licencia": "CC BY 4.0 (síntesis original con atribución)", "version": "2020"},
    "tg18": {"nombre": "Tokyo Guidelines 2018: diagnostic criteria and severity grading of acute cholangitis and cholecystitis", "organizacion": "Japanese Society of Hepato-Biliary-Pancreatic Surgery / TG18", "anio": 2018, "url": "https://www.jshbps.jp/modules/en/index.php?content_id=47", "licencia": "Referencia bibliográfica (síntesis original)", "version": "TG18"},
    "acg_panc": {"nombre": "ACG Guidelines: Management of Acute Pancreatitis", "organizacion": "American College of Gastroenterology", "anio": 2024, "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC13221274/", "licencia": "Referencia bibliográfica (síntesis original)", "version": "2024"},
    "atlanta": {"nombre": "Classification of acute pancreatitis—2012: revision of the Atlanta classification", "organizacion": "Acute Pancreatitis Classification Working Group", "anio": 2013, "url": "https://gut.bmj.com/content/62/1/102", "licencia": "Referencia bibliográfica (síntesis original)", "version": "revisión 2012, publicación 2013"},
    "iap": {"nombre": "IAP/APA evidence-based guidelines for the management of acute pancreatitis", "organizacion": "IAP / APA", "anio": 2013, "url": "https://doi.org/10.1016/j.pan.2013.07.063", "licencia": "Referencia bibliográfica (síntesis original)", "version": "2013"},
    "bologna": {"nombre": "Bologna guidelines for diagnosis and management of adhesive small bowel obstruction: 2017 update", "organizacion": "World Society of Emergency Surgery", "anio": 2018, "url": "https://wjes.biomedcentral.com/articles/10.1186/s13017-018-0185-2", "licencia": "CC BY 4.0 (síntesis original con atribución)", "version": "actualización 2017, publicación 2018"},
    "wses_div": {"nombre": "2020 update of the WSES guidelines for the management of acute colonic diverticulitis in the emergency setting", "organizacion": "World Society of Emergency Surgery", "anio": 2020, "url": "https://wjes.biomedcentral.com/articles/10.1186/s13017-020-00313-4", "licencia": "CC BY 4.0 (síntesis original con atribución)", "version": "2020"},
    "wses_hernia": {"nombre": "2017 update of the WSES guidelines for emergency repair of complicated abdominal wall hernias", "organizacion": "World Society of Emergency Surgery", "anio": 2017, "url": "https://wjes.biomedcentral.com/articles/10.1186/s13017-017-0149-y", "licencia": "CC BY 4.0 (síntesis original con atribución)", "version": "2017"},
    "wses_ppu": {"nombre": "Perforated and bleeding peptic ulcer: WSES guidelines", "organizacion": "World Society of Emergency Surgery", "anio": 2020, "url": "https://wjes.biomedcentral.com/articles/10.1186/s13017-019-0283-9", "licencia": "CC BY 4.0 (síntesis original con atribución)", "version": "2020"},
    "wses_ami": {"nombre": "Acute mesenteric ischemia: updated guidelines of the World Society of Emergency Surgery", "organizacion": "World Society of Emergency Surgery", "anio": 2022, "url": "https://wjes.biomedcentral.com/articles/10.1186/s13017-022-00443-x", "licencia": "CC BY 4.0 (síntesis original con atribución)", "version": "2022"},
    "wses_ssti": {"nombre": "2018 WSES/SIS-E consensus conference: recommendations for the management of skin and soft-tissue infections", "organizacion": "WSES / SIS-E", "anio": 2018, "url": "https://wjes.biomedcentral.com/articles/10.1186/s13017-018-0219-9", "licencia": "CC BY 4.0 (síntesis original con atribución)", "version": "2018"},
    "atls11": {"nombre": "ATLS 11: programa Advanced Trauma Life Support, algoritmo xABCDE", "organizacion": "American College of Surgeons", "anio": 2025, "url": "https://www.facs.org/quality-programs/trauma/education/advanced-trauma-life-support/atls-11/", "licencia": "Referencia bibliográfica (síntesis original; el manual ATLS no se redistribuye)", "version": "11.ª edición, lanzamiento 2025"},
    "crash2": {"nombre": "CRASH-2: tranexamic acid in trauma patients with significant haemorrhage", "organizacion": "CRASH-2 trial collaborators", "anio": 2010, "url": "https://www.thelancet.com/journals/lancet/article/PIIS0140-6736(10)60835-5/fulltext", "licencia": "Referencia bibliográfica (síntesis original)", "version": "2010"},
    "aba": {"nombre": "American Burn Association Clinical Practice Guidelines on Burn Shock Resuscitation", "organizacion": "American Burn Association", "anio": 2024, "url": "https://academic.oup.com/jbcr/article/45/3/565/7458089", "licencia": "Referencia bibliográfica (síntesis original)", "version": "guía 2023, publicación 2024"},
    "minsalud_acido": {"nombre": "Protocolo de atención integral a víctimas de crímenes con ácido, quemaduras químicas", "organizacion": "Ministerio de Salud y Protección Social de Colombia", "anio": 2014, "url": "https://www.minsalud.gov.co/sites/rid/Lists/BibliotecaDigital/RIDE/VS/PP/protocolo-manejo-ataques-acido-minsalud-2014.pdf", "licencia": "Documento público gubernamental Colombia (síntesis original)", "version": "2014"},
    "ascrs": {"nombre": "ASCRS Clinical Practice Guidelines for the Management of Anorectal Abscess, Fistula-in-Ano, and Rectovaginal Fistula", "organizacion": "American Society of Colon and Rectal Surgeons", "anio": 2022, "url": "https://pubmed.ncbi.nlm.nih.gov/35732009/", "licencia": "Referencia bibliográfica (síntesis original)", "version": "2022"},
    "esvs_ali": {"nombre": "ESVS 2020 Clinical Practice Guidelines on the Management of Acute Limb Ischaemia", "organizacion": "European Society for Vascular Surgery", "anio": 2020, "url": "https://www.ejves.com/article/S1078-5884(19)31515-1/fulltext", "licencia": "Referencia bibliográfica (síntesis original)", "version": "2020"},
    "acg_ugib": {"nombre": "ACG Clinical Guideline: Upper Gastrointestinal and Ulcer Bleeding", "organizacion": "American College of Gastroenterology", "anio": 2021, "url": "https://pubmed.ncbi.nlm.nih.gov/33929377/", "licencia": "Referencia bibliográfica (síntesis original)", "version": "2021"},
    "esge_ugib": {"nombre": "ESGE Guideline: nonvariceal upper gastrointestinal hemorrhage, update 2021", "organizacion": "European Society of Gastrointestinal Endoscopy", "anio": 2021, "url": "https://pubmed.ncbi.nlm.nih.gov/33567467/", "licencia": "Referencia bibliográfica (síntesis original)", "version": "2021"},
    "acg_lgib": {"nombre": "Management of Patients With Acute Lower Gastrointestinal Bleeding: An Updated ACG Guideline", "organizacion": "American College of Gastroenterology", "anio": 2023, "url": "https://www.ovid.com/jnls/ajg/fulltext/10.14309/ajg.0000000000002130", "licencia": "Referencia bibliográfica (síntesis original)", "version": "2023"},
    "bsg_lgib": {"nombre": "Diagnosis and management of acute lower gastrointestinal bleeding: BSG guidelines", "organizacion": "British Society of Gastroenterology", "anio": 2019, "url": "https://gut.bmj.com/content/68/5/776", "licencia": "Referencia bibliográfica (síntesis original)", "version": "2019"},
    "ashp": {"nombre": "Clinical practice guidelines for antimicrobial prophylaxis in surgery", "organizacion": "ASHP / IDSA / SIS / SHEA", "anio": 2013, "url": "https://www.idsociety.org/practice-guideline/antimicrobial-prophylaxis-in-surgery/", "licencia": "Referencia bibliográfica (síntesis original)", "version": "2013"},
    "rcri": {"nombre": "Derivation and prospective validation of a simple index for prediction of cardiac risk of major noncardiac surgery", "organizacion": "Lee TH et al., Circulation", "anio": 1999, "url": "https://www.ahajournals.org/doi/10.1161/01.CIR.100.10.1043", "licencia": "Referencia bibliográfica (síntesis original)", "version": "1999"},
    "asa": {"nombre": "ASA Physical Status Classification System", "organizacion": "American Society of Anesthesiologists", "anio": 2020, "url": "https://www.ncbi.nlm.nih.gov/books/NBK441940/", "licencia": "Referencia bibliográfica (síntesis original)", "version": "enmienda 13 de diciembre de 2020"},
    "caprini": {"nombre": "Thrombosis risk assessment as a guide to quality patient care (Caprini RAM)", "organizacion": "Caprini JA, Disease-a-Month", "anio": 2005, "url": "https://www.health.qld.gov.au/__data/assets/pdf_file/0028/1445905/caprini-prediction-score-for-risk-vte.pdf", "licencia": "Referencia bibliográfica (síntesis original; tabla de dominio institucional que reproduce Caprini 2005)", "version": "2005"},
    "eras1": {"nombre": "ERAS Society recommendations for emergency laparotomy, part 1 preoperative", "organizacion": "ERAS Society", "anio": 2021, "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC8026421/", "licencia": "CC BY 4.0 (síntesis original con atribución)", "version": "2021"},
    "eras3": {"nombre": "ERAS Society consensus guidelines for emergency laparotomy, part 3", "organizacion": "ERAS Society", "anio": 2023, "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC10241556/", "licencia": "CC BY 4.0 (síntesis original con atribución)", "version": "2023"},
    "hun_appy": {"nombre": "Estándar clínico: diagnóstico, tratamiento y seguimiento del adulto con apendicitis aguda, Hospital Universitario Nacional de Colombia", "organizacion": "Hospital Universitario Nacional de Colombia", "anio": 2024, "url": "https://www.hun.edu.co/sites/default/files/2024-08/02_14_ECBE_Daruma_VF_0.pdf", "licencia": "Documento institucional público (síntesis original; no es GPC nacional IETS)", "version": "vigente desde 24-07-2024"},
    "clavien": {"nombre": "Classification of surgical complications (Clavien-Dindo)", "organizacion": "Dindo, Demartines, Clavien, Annals of Surgery", "anio": 2004, "url": "https://journals.lww.com/annalsofsurgery/", "licencia": "Referencia bibliográfica (síntesis original)", "version": "2004"},
}


def S(*keys):
    return [SRC[k] for k in keys]


def D(id_, name, kind, base, supports, against=None, reasoning="", test=""):
    return {
        "id": id_,
        "name": name,
        "kind": kind,
        "base": base,
        "supports": [{"finding": f, "weight": w, "reason": r} for f, w, r in supports],
        "against": [{"finding": f, "weight": w, "reason": r} for f, w, r in (against or [])],
        "reasoning": reasoning,
        "suggested_test": test,
    }


def RF(id_, label, findings, reason, action, match="any"):
    return {"id": id_, "label": label, "findings": findings, "reason": reason, "action": action, "severity": "critica", "match": match}


def SC(id_, reason, when):
    return {"id": id_, "reason": reason, "when": when, "modules": ["cirugia-general"]}


def C(id_, label, synonyms, diffs, flags, scales, questions, management, sources):
    return {
        "id": id_,
        "label": label,
        "synonyms": synonyms,
        "modules": ["cirugia-general"],
        "module_exclusive": True,
        "differentials": diffs,
        "red_flags": flags,
        "scales": scales,
        "questions": questions,
        "management": management,
        "sources": sources,
        "fields": [],
    }


LEVEL_NOTE = {
    "level1": [
        "En primer nivel: vía venosa si hay vómito o sospecha quirúrgica, nada por boca, analgesia y traslado. No espere tomografía para remitir un abdomen quirúrgico.",
    ],
    "level4": [
        "En cuarto nivel: imagen, quirófano y cuidado intensivo según el síndrome. Documente tiempos de antibiótico y de control de foco.",
    ],
}


def M(now, refer, basic, lab, imaging):
    data = {
        "now": now,
        "refer": refer,
        "workup_basic": basic,
        "workup_lab": lab,
        "workup_imaging": imaging,
    }
    data.update(LEVEL_NOTE)
    return data


COMPLAINTS = [
    C(
        "cg_apendicitis",
        "Sospecha de apendicitis",
        ["apendicitis", "sospecha de apendicitis", "dolor en fosa iliaca derecha", "dolor en fid"],
        [
            D("cg_ap_ap", "Apendicitis aguda", "cant_miss", 3.2, [("fid", 2.8, "Dolor en fosa iliaca derecha"), ("migracion_fid", 2.2, "Migración del dolor"), ("nausea", 0.8, "Náuseas"), ("fiebre", 1.0, "Fiebre"), ("rebote", 1.2, "Rebote")], reasoning="Dolor migratorio a FID con anorexia o fiebre.", test="AIR o AAS opcionales; ecografía primero si está disponible."),
            D("cg_ap_perf", "Apendicitis perforada o absceso", "cant_miss", 1.6, [("defensa", 2.0, "Defensa"), ("fiebre", 1.2, "Fiebre"), ("masa", 1.0, "Masa")], reasoning="Evolución de varios días, masa o peritonismo.", test="Imagen y valoración quirúrgica; no demorar si hay sepsis."),
            D("cg_ap_ecto", "Embarazo ectópico", "cant_miss", 1.4, [("mujer", 1.0, "Mujer"), ("amenorrea", 2.0, "Amenorrea"), ("sangrado_vaginal", 1.6, "Sangrado"), ("sincope", 1.4, "Síncope")], reasoning="Toda mujer en edad fértil con dolor en FID requiere prueba de embarazo.", test="Prueba de embarazo."),
            D("cg_ap_gastro", "Gastroenteritis", "common", 1.5, [("diarrea", 2.2, "Diarrea"), ("vomito", 0.8, "Vómito")], [("defensa", 2.0, "El peritonismo no es gastroenteritis")], "Diarrea sin signos peritoneales.", "Hidratación y reevaluación."),
            D("cg_ap_itu", "Infección urinaria o cólico", "common", 1.3, [("disuria", 1.8, "Disuria"), ("hematuria", 1.4, "Hematuria"), ("flanco", 1.2, "Flanco")], reasoning="Síntomas urinarios.", test="Uroanálisis si hay laboratorio."),
            D("cg_ap_anex", "Patología anexial", "common", 1.2, [("mujer", 1.0, "Mujer"), ("dolor_pelvico", 1.6, "Dolor pélvico"), ("flujo_vaginal", 1.2, "Flujo")], reasoning="Dolor pélvico en mujer.", test="Examen pélvico y prueba de embarazo."),
        ],
        [RF("RF-CG-AP-PERI", "Apendicitis con peritonismo", ["defensa", "rebote", "rigidez_abdominal"], "Puede haber perforación.", "Nada por boca, acceso venoso y remisión quirúrgica."), RF("RF-CG-AP-ECT", "Dolor en FID con posible embarazo", ["amenorrea", "sangrado_vaginal", "sincope"], "Descartar ectópico.", "Prueba de embarazo y remisión.")],
        [SC("air", "AIR si hay sospecha de apendicitis. Opcional.", ["fid", "migracion_fid"]), SC("aas", "AAS si hay laboratorio. Opcional.", ["fid"]), SC("alvarado", "Alvarado es menos específico; WSES prefiere AIR o AAS. Opcional.", ["fid"]), SC("pas", "PAS solo en niños. Opcional.", ["nino"])],
        ["¿El dolor migró a la fosa iliaca derecha?", "¿Hay anorexia, vómito o fiebre?", "¿Hay posibilidad de embarazo?", "¿Cuántos días lleva el dolor?"],
        M(
            ["Nada por boca si la sospecha es alta.", "Analgesia: no retrasa el diagnóstico.", "Prueba de embarazo en mujer en edad fértil.", "WSES 2020: apendicectomía laparoscópica es el estándar; antibiótico solo es opción en no complicada sin apendicolito, con riesgo de recurrencia."],
            ["Remita sospecha de apendicitis si no hay cirujano, sobre todo con fiebre, peritonismo o más de 24–48 h.", "En primer nivel no espere TC."],
            ["Examen abdominal seriado", "Signos vitales"],
            ["Hemograma y PCR", "Prueba de embarazo"],
            ["Ecografía", "TC si la ecografía no concluye y el paciente está estable"],
        ),
        S("wses_appy", "hun_appy"),
    ),
    C(
        "cg_biliar",
        "Dolor biliar, colecistitis o colangitis",
        ["colecistitis", "colangitis", "colico biliar", "cólico biliar", "dolor biliar"],
        [
            D("cg_bi_colico", "Cólico biliar", "common", 2.4, [("hipocondrio_derecho", 2.4, "Hipocondrio derecho"), ("comida_grasa", 1.6, "Tras comida grasa"), ("vomito", 0.8, "Vómito")], [("fiebre", 1.2, "La fiebre sugiere colecistitis")], "Dolor posprandial que cede.", "Ecografía electiva si cede y no hay alarma."),
            D("cg_bi_cole", "Colecistitis aguda", "cant_miss", 2.6, [("hipocondrio_derecho", 2.2, "Hipocondrio derecho"), ("murphy", 2.2, "Murphy"), ("fiebre", 1.4, "Fiebre")], reasoning="Dolor persistente en hipocondrio derecho con inflamación.", test="Ecografía y criterios TG18."),
            D("cg_bi_colang", "Colangitis aguda", "cant_miss", 2.2, [("ictericia", 2.4, "Ictericia"), ("fiebre", 1.8, "Fiebre"), ("hipocondrio_derecho", 1.4, "Hipocondrio derecho"), ("hipotension", 1.6, "Hipotensión")], reasoning="Inflamación, colestasis e imagen biliar. Grado III si hay falla orgánica.", test="Antibiótico, reanimación y drenaje biliar."),
            D("cg_bi_coled", "Coledocolitiasis", "cant_miss", 1.6, [("ictericia", 2.0, "Ictericia"), ("coluria", 1.2, "Coluria"), ("hipocondrio_derecho", 1.2, "Hipocondrio derecho")], reasoning="Ictericia obstructiva sin sepsis.", test="Pruebas hepáticas y ecografía; CPRE si se confirma cálculo."),
            D("cg_bi_panc", "Pancreatitis biliar", "cant_miss", 1.5, [("epigastrio", 2.0, "Epigastrio"), ("vomito", 1.0, "Vómito"), ("litiasis_conocida", 1.2, "Litiasis")], reasoning="Dolor en banda con litiasis.", test="Lipasa."),
            D("cg_bi_hep", "Hepatitis aguda", "common", 1.1, [("ictericia", 1.4, "Ictericia"), ("astenia", 0.4, "Compromiso general")], reasoning="Ictericia con patrón hepatocelular.", test="Transaminasas."),
        ],
        [RF("RF-CG-BI-COLANG", "Colangitis: fiebre e ictericia", ["ictericia", "fiebre"], "Puede evolucionar a choque.", "Hemocultivos, antibiótico y remisión para drenaje."), RF("RF-CG-BI-CHOQUE", "Sepsis biliar con hipotensión", ["hipotension", "shock"], "Colangitis grado III o colecistitis grave.", "Reanimación y traslado inmediato.")],
        [SC("tg18_cholecystitis", "Gravedad TG18 de colecistitis. Opcional.", ["hipocondrio_derecho", "murphy"]), SC("tg18_cholangitis", "Gravedad TG18 de colangitis. Opcional.", ["ictericia"])],
        ["¿El dolor dura más de 6 horas o ya cedió?", "¿Hay fiebre, ictericia o coluria?", "¿Hay cálculos conocidos?", "¿Está hipotenso o confuso?"],
        M(
            ["Nada por boca si hay vómito o sospecha de colecistitis o colangitis.", "Cristaloide y analgesia.", "WSES 2020: colecistectomía laparoscópica temprana, idealmente en 7 días del ingreso y 10 del inicio, si hay experiencia.", "Colangitis: antibiótico y drenaje; el grado III requiere drenaje urgente."],
            ["Remita ictericia con fiebre, Murphy persistente, sepsis o falta de ecografía.", "En primer nivel no demore el traslado de una colangitis."],
            ["Signos vitales", "Examen de hipocondrio derecho y escleras"],
            ["Hemograma, PCR, bilirrubinas, fosfatasa alcalina, transaminasas", "Lipasa si hay dolor epigástrico"],
            ["Ecografía de vías biliares"],
        ),
        S("tg18", "wses_chole"),
    ),
    C(
        "cg_pancreatitis",
        "Sospecha de pancreatitis",
        ["pancreatitis", "sospecha de pancreatitis", "dolor pancreatico", "dolor en banda"],
        [
            D("cg_pa_leve", "Pancreatitis aguda", "cant_miss", 3.0, [("epigastrio", 2.4, "Epigastrio"), ("dolor_irradiado_espalda_biliar", 1.6, "Irradiación a espalda"), ("vomito", 1.2, "Vómito"), ("alcohol_pancreas", 1.2, "Alcohol"), ("litiasis_conocida", 1.2, "Litiasis")], reasoning="Dolor típico. El diagnóstico pide 2 de 3: clínica, lipasa ≥ 3 veces el límite, o imagen.", test="Lipasa y ecografía biliar."),
            D("cg_pa_grave", "Pancreatitis con falla orgánica", "cant_miss", 1.6, [("hipotension", 1.8, "Hipotensión"), ("oliguria", 1.4, "Oliguria"), ("disnea", 1.2, "Disnea")], reasoning="Atlanta: grave si la falla orgánica dura más de 48 h.", test="Vigilancia de falla orgánica; UCI si persiste."),
            D("cg_pa_colang", "Colangitis asociada", "cant_miss", 1.5, [("ictericia", 2.0, "Ictericia"), ("fiebre", 1.6, "Fiebre")], reasoning="Pancreatitis biliar con colangitis: CPRE temprana.", test="Pruebas hepáticas."),
            D("cg_pa_ulcera", "Úlcera péptica", "common", 1.3, [("epigastrio", 1.6, "Epigastrio"), ("aines_ulcera", 1.4, "AINE"), ("melena_qx", 1.6, "Melena")], reasoning="Dolor epigástrico sin irradiación en banda.", test="Descartar perforación si hay abdomen agudo."),
            D("cg_pa_iam", "Síndrome coronario inferior", "cant_miss", 1.2, [("diaforesis", 1.6, "Diaforesis"), ("dolor_toracico", 1.4, "Dolor torácico")], reasoning="El dolor epigástrico puede ser coronario.", test="Electrocardiograma."),
        ],
        [RF("RF-CG-PA-FALLA", "Pancreatitis con hipotensión o hipoperfusión", ["hipotension", "shock", "oliguria"], "Riesgo de pancreatitis grave.", "Reanimación y remisión a un nivel con vigilancia."), RF("RF-CG-PA-COLANG", "Pancreatitis con ictericia y fiebre", ["ictericia", "fiebre"], "Colangitis asociada.", "Antibiótico y remisión para drenaje.")],
        [SC("bisap", "BISAP si hay datos. Opcional.", ["epigastrio"]), SC("ranson", "Ranson requiere 48 h. Opcional.", ["epigastrio"]), SC("atlanta", "Clasificación de Atlanta si ya se conoce la evolución. Opcional.", ["epigastrio"])],
        ["¿El dolor es en banda hacia la espalda?", "¿Hubo alcohol o cálculos?", "¿Orina poco o está hipotenso?", "¿Hay ictericia y fiebre?"],
        M(
            ["ACG 2024: hidratación moderada con cristaloide, preferir lactato de Ringer; si no hay hipovolemia, no más de 1,5 mL/kg/h al inicio; bolo de 10 mL/kg si hay hipovolemia. Precaución en falla cardíaca o renal.", "Analgesia y vía oral temprana si es leve y tolera.", "No antibiótico profiláctico de rutina.", "CPRE temprana si hay colangitis; no CPRE urgente solo por pancreatitis biliar sin colangitis."],
            ["Remita hipotensión, oliguria, disnea, ictericia febril o imposibilidad de hidratar.", "La necrosis infectada y la falla orgánica persistente requieren nivel con UCI."],
            ["Signos vitales y diuresis", "Examen abdominal"],
            ["Lipasa", "Hemograma, BUN, creatinina, calcio, triglicéridos", "Pruebas hepáticas y ecografía para etiología biliar"],
            ["Ecografía biliar", "TC con contraste si no mejora en 48–72 h"],
        ),
        S("acg_panc", "atlanta", "iap"),
    ),
    C(
        "cg_obstruccion",
        "Obstrucción intestinal",
        ["obstruccion intestinal", "obstrucción intestinal", "ileo mecanico", "no expulsa gases", "cierre intestinal"],
        [
            D("cg_ob_bridas", "Obstrucción por adherencias", "cant_miss", 2.8, [("cirugia_reciente", 1.6, "Cirugía previa"), ("distension", 2.0, "Distensión"), ("vomito", 1.4, "Vómito"), ("no_gases", 1.8, "No expulsa gases"), ("estrenimiento", 1.2, "No deposita")], reasoning="Dolor cólico, vómito y cierre intestinal tras cirugía.", test="Radiografía o TC; sonda y líquidos."),
            D("cg_ob_hernia", "Hernia incarcerada", "cant_miss", 2.0, [("hernia", 2.2, "Hernia"), ("hernia_dolorosa", 2.4, "Hernia dolorosa o irreductible")], reasoning="Toda obstrucción exige revisar orificios herniarios.", test="Exploración de ingles y pared."),
            D("cg_ob_tumor", "Obstrucción por tumor de colon", "cant_miss", 1.6, [("cambio_habito", 1.6, "Cambio del hábito"), ("perdida_peso_alarma", 1.4, "Pérdida de peso"), ("distension", 1.2, "Distensión"), ("edad_mayor_50", 1.0, "Edad")], reasoning="Cierre bajo progresivo en adulto mayor.", test="TC y valoración quirúrgica."),
            D("cg_ob_ileo", "Íleo paralítico", "common", 1.3, [("cirugia_reciente", 1.4, "Postoperatorio"), ("rha_ausentes", 1.6, "Ruidos ausentes")], reasoning="Distensión sin peristaltismo tras cirugía o trastorno metabólico.", test="Descartar causa mecánica."),
            D("cg_ob_isq", "Isquemia intestinal", "cant_miss", 1.5, [("dolor_desproporcionado_abd", 2.4, "Dolor desproporcionado"), ("fibrilacion", 1.2, "Fibrilación"), ("defensa", 1.4, "Defensa")], reasoning="Dolor intenso con pocos hallazgos iniciales.", test="Lactato y angio-TC; no demorar."),
            D("cg_ob_estrang", "Obstrucción estrangulada", "cant_miss", 1.7, [("defensa", 2.0, "Defensa"), ("fiebre", 1.2, "Fiebre"), ("taquicardia", 1.0, "Taquicardia")], reasoning="Peritonismo o signos de isquemia contraindican manejo no operatorio.", test="Cirugía urgente."),
        ],
        [RF("RF-CG-OB-ESTR", "Obstrucción con peritonismo o sospecha de estrangulación", ["defensa", "rebote", "fiebre"], "Bologna: peritonitis, estrangulación o isquemia contraindican manejo conservador.", "Sonda, líquidos y cirugía."), RF("RF-CG-OB-HERN", "Hernia irreductible con obstrucción", ["hernia_dolorosa", "hernia_incarcerada"], "Puede haber asa estrangulada.", "No forzar la reducción si hay signos de estrangulación; remitir.")],
        [SC("shock_index", "Índice de choque si hay taquicardia o hipotensión. Opcional.", ["taquicardia", "hipotension"])],
        ["¿Hubo cirugía abdominal?", "¿Expulsa gases o materia fecal?", "¿Hay hernia?", "¿El dolor es continuo o cólico?"],
        M(
            ["Nada por boca, sonda nasogástrica si hay vómito, y cristaloides.", "Bologna 2017: manejo no operatorio si no hay peritonitis, estrangulación ni isquemia; puede intentarse hasta 72 h en adherencias.", "Revisar siempre ingles, ombligo y cicatrices."],
            ["Remita toda obstrucción desde primer nivel: hace falta imagen y cirugía disponible.", "Remita de inmediato si hay peritonismo, fiebre, hernia estrangulada o sospecha de isquemia."],
            ["Examen de orificios herniarios", "Sonda y balance hídrico"],
            ["Hemograma, electrolitos, creatinina, lactato"],
            ["Radiografía de abdomen", "TC si hay duda o sospecha de complicación"],
        ),
        S("bologna", "wses_hernia"),
    ),
    C(
        "cg_hernia",
        "Hernia de pared abdominal",
        ["hernia inguinal", "hernia umbilical", "hernia incarcerada", "hernia estrangulada", "hernia de pared"],
        [
            D("cg_he_red", "Hernia reductible", "common", 2.6, [("hernia", 2.4, "Hernia"), ("masa", 1.0, "Bulto")], [("hernia_dolorosa", 2.0, "Si no reduce, deja de ser electiva")], "Bulto que reduce y no duele de forma continua.", "Cirugía electiva; signos de alarma por escrito."),
            D("cg_he_inc", "Hernia incarcerada", "cant_miss", 2.4, [("hernia_dolorosa", 2.6, "No reduce"), ("hernia", 1.6, "Hernia"), ("vomito", 1.0, "Vómito")], reasoning="Contenido atrapado.", test="Valoración quirúrgica el mismo día."),
            D("cg_he_estr", "Hernia estrangulada", "cant_miss", 2.0, [("hernia_dolorosa", 2.2, "Hernia dolorosa"), ("fiebre", 1.2, "Fiebre"), ("defensa", 1.4, "Defensa")], reasoning="Dolor intenso, piel comprometida o signos sistémicos.", test="Cirugía inmediata. WSES: operar ya si se sospecha estrangulación."),
            D("cg_he_hidro", "Hidrocele o adenopatía", "common", 1.1, [("masa", 1.2, "Masa inguinal")], reasoning="Masa que no tiene impulso ni relación con esfuerzo.", test="Examen y ecografía si hay duda."),
        ],
        [RF("RF-CG-HE-ESTR", "Hernia dolorosa que no reduce", ["hernia_dolorosa", "hernia_incarcerada"], "Riesgo de estrangulación.", "Nada por boca y remisión quirúrgica. No forzar si hay signos de isquemia.")],
        [],
        ["¿La hernia reduce sola?", "¿Desde cuándo no reduce?", "¿Hay vómito o no expulsa gases?", "¿La piel está roja o hay fiebre?"],
        M(
            ["Si reduce y no hay dolor continuo, analgesia y remisión electiva.", "Si no reduce: nada por boca, no forzar la reducción si hay signos de estrangulación, y traslado.", "WSES 2017: operar de inmediato si se sospecha estrangulación."],
            ["Remita hernia incarcerada o estrangulada el mismo día.", "En primer nivel no hay quirófano: el traslado es el tratamiento."],
            ["Examen de pie y acostado", "Revisar signos de obstrucción"],
            ["Hemograma y lactato si hay sospecha de estrangulación"],
            ["Ecografía o TC si el diagnóstico no es clínico"],
        ),
        S("wses_hernia"),
    ),
    C(
        "cg_sangrado_digestivo",
        "Hemorragia digestiva quirúrgica",
        ["hemorragia digestiva", "sangrado digestivo", "hematemesis", "melena", "rectorragia", "hematoquecia"],
        [
            D("cg_sd_ulcera", "Úlcera péptica sangrante", "cant_miss", 2.6, [("melena_qx", 2.2, "Melena"), ("hematemesis_qx", 2.2, "Hematemesis"), ("aines_ulcera", 1.4, "AINE"), ("epigastrio", 1.0, "Epigastrio")], reasoning="Sangrado alto por úlcera.", test="Reanimación y endoscopia; Glasgow-Blatchford opcional."),
            D("cg_sd_varices", "Sangrado variceal", "cant_miss", 1.8, [("hematemesis_qx", 2.0, "Hematemesis"), ("ictericia", 1.0, "Hepatopatía")], reasoning="Hematemesis en hepatopatía.", test="Vía aérea, reanimación y endoscopia urgente."),
            D("cg_sd_div", "Sangrado diverticular", "common", 1.8, [("hematoquecia", 2.2, "Hematoquecia"), ("rectorragia_mayor", 1.6, "Rectorragia")], reasoning="Sangrado bajo indoloro.", test="Estabilizar; colonoscopia cuando esté estable. Oakland si está estable."),
            D("cg_sd_alto_bajo", "Sangrado alto que se presenta como hematoquecia", "cant_miss", 1.5, [("hematoquecia", 1.4, "Hematoquecia"), ("hipotension", 1.8, "Inestabilidad"), ("melena_qx", 1.0, "Melena")], reasoning="Hematoquecia con inestabilidad puede ser origen alto.", test="Descartar origen alto si hay inestabilidad."),
            D("cg_sd_tumor", "Neoplasia colorrectal", "cant_miss", 1.3, [("rectorragia_escasa", 1.4, "Rectorragia"), ("cambio_habito", 1.6, "Cambio del hábito"), ("perdida_peso_alarma", 1.4, "Pérdida de peso"), ("anemia", 1.2, "Anemia")], reasoning="Sangrado crónico con alarma.", test="Colonoscopia programada si está estable."),
            D("cg_sd_hemo", "Enfermedad hemorroidal", "common", 1.4, [("rectorragia_escasa", 1.8, "Sangrado al limpiarse"), ("dolor_anal", 1.0, "Dolor anal")], [("hipotension", 2.0, "La inestabilidad no se explica por hemorroides")], "Sangrado escaso con pujo o dolor.", "Tacto rectal; no atribuir un sangrado grave a hemorroides."),
        ],
        [RF("RF-CG-SD-CHOQUE", "Hemorragia digestiva con choque", ["hipotension", "shock", "sincope"], "Amenaza vital.", "Dos accesos, cristaloides, transfusión según protocolo y traslado."), RF("RF-CG-SD-HEMA", "Hematemesis", ["hematemesis", "hematemesis_qx"], "Sangrado alto activo.", "Proteger vía aérea y remitir.")],
        [SC("glasgow_blatchford", "Glasgow-Blatchford en sangrado alto. Opcional. ACG/ESGE 2021: 0–1 puede manejarse ambulatorio si el resto es favorable.", ["melena", "hematemesis", "melena_qx", "hematemesis_qx"]), SC("oakland", "Oakland en sangrado bajo estable. Opcional. ≤ 8 sugiere bajo riesgo.", ["hematoquecia", "rectorragia_escasa"]), SC("shock_index", "Índice de choque. Opcional.", ["taquicardia", "hipotension"])],
        ["¿Es vómito con sangre, deposición negra o sangre roja?", "¿Hubo síncope o mareo?", "¿Toma AINE, antiagregante o anticoagulante?", "¿Hay enfermedad hepática?"],
        M(
            ["ABC, dos accesos venosos y cristaloides. Suspender AINE.", "Transfundir con umbral restrictivo en paciente estable sin cardiopatía isquémica, según guías de sangrado; individualizar si hay choque.", "Nada por boca y remisión para endoscopia."],
            ["Remita todo sangrado con inestabilidad, hematemesis, melena abundante o hemoglobina en descenso.", "En primer nivel no hay endoscopia: el traslado no se demora."],
            ["Signos vitales seriados", "Tacto rectal"],
            ["Hemograma, BUN, creatinina, pruebas de coagulación", "Pruebas cruzadas"],
            ["Endoscopia según origen", "Angio-TC si el sangrado bajo es inestable y no hay endoscopia inmediata"],
        ),
        S("acg_ugib", "esge_ugib", "acg_lgib", "bsg_lgib", "wses_ppu"),
    ),
    C(
        "cg_diverticulitis",
        "Sospecha de diverticulitis",
        ["diverticulitis", "dolor en fosa iliaca izquierda", "dolor en fii"],
        [
            D("cg_di_no", "Diverticulitis no complicada", "common", 2.8, [("fii", 2.6, "Fosa iliaca izquierda"), ("fiebre", 1.0, "Fiebre")], [("defensa", 1.6, "El peritonismo sugiere complicación")], "Dolor en FII con inflamación local.", "WSES 2020: en inmunocompetente sin inflamación sistémica puede no usarse antibiótico; la TC es la imagen de elección."),
            D("cg_di_absc", "Diverticulitis con absceso", "cant_miss", 1.8, [("fii", 2.0, "FII"), ("fiebre", 1.6, "Fiebre"), ("masa", 1.2, "Masa")], reasoning="Fiebre persistente o masa.", test="TC; drenaje si el absceso es mayor de 4–5 cm."),
            D("cg_di_perf", "Diverticulitis perforada con peritonitis", "cant_miss", 1.8, [("defensa", 2.4, "Defensa"), ("rebote", 1.6, "Rebote"), ("fii", 1.2, "FII")], reasoning="Peritonitis.", test="Reanimación y cirugía."),
            D("cg_di_ap", "Apendicitis izquierda o del lado derecho", "cant_miss", 1.2, [("fid", 1.6, "FID"), ("migracion_fid", 1.2, "Migración")], reasoning="El dolor puede no estar en FII.", test="Reevaluar localización."),
            D("cg_di_colon", "Cáncer de colon", "cant_miss", 1.3, [("cambio_habito", 1.6, "Cambio del hábito"), ("rectorragia_escasa", 1.2, "Rectorragia"), ("perdida_peso_alarma", 1.4, "Pérdida de peso")], reasoning="Puede simular diverticulitis.", test="Colonoscopia diferida tras el episodio agudo."),
        ],
        [RF("RF-CG-DI-PERI", "Diverticulitis con peritonitis", ["defensa", "rebote", "rigidez_abdominal"], "Perforación.", "Nada por boca, antibiótico si hay sepsis y remisión quirúrgica.")],
        [SC("hinchey", "Hinchey si ya hay hallazgo operatorio o imagen clasificada. Opcional.", ["fii"])],
        ["¿El dolor está en fosa iliaca izquierda?", "¿Hay fiebre o peritonismo?", "¿Hubo episodios previos?", "¿Hay cambio del hábito o sangrado?"],
        M(
            ["Hidratación y analgesia.", "WSES 2020: no antibiótico de rutina en diverticulitis no complicada del inmunocompetente sin signos sistémicos; sí antibiótico si hay comorbilidad, inmunosupresión o inflamación sistémica.", "Nada por boca si hay vómito o sospecha de complicación."],
            ["Remita peritonitis, sepsis, absceso o falta de mejoría.", "En primer nivel, si no hay TC y el cuadro no es leve, remita."],
            ["Examen abdominal", "Signos vitales"],
            ["Hemograma y PCR"],
            ["TC con contraste", "Ecografía si la hace un operador experto, con TC si no concluye"],
        ),
        S("wses_div"),
    ),
    C(
        "cg_trauma_abd",
        "Trauma de abdomen",
        ["trauma de abdomen", "trauma abdominal", "herida abdominal", "golpe en el abdomen"],
        [
            D("cg_ta_sang", "Hemorragia intraabdominal", "cant_miss", 2.8, [("trauma_abdominal", 2.2, "Trauma abdominal"), ("hipotension", 2.0, "Hipotensión"), ("distension", 1.2, "Distensión")], reasoning="Trauma con choque.", test="Control de hemorragia, FAST si hay, y cirugía."),
            D("cg_ta_visc", "Lesión de víscera hueca", "cant_miss", 1.8, [("trauma_abdominal", 1.8, "Trauma"), ("defensa", 2.0, "Defensa"), ("cinturon", 1.4, "Signo del cinturón")], reasoning="Peritonismo tras trauma.", test="Cirugía; la TC no debe retrasar al inestable."),
            D("cg_ta_pen", "Trauma penetrante", "cant_miss", 2.0, [("trauma_penetrante_abd", 2.6, "Herida penetrante"), ("evisceracion", 2.4, "Evisceración"), ("arma", 1.6, "Arma")], reasoning="Penetración abdominal.", test="Exploración quirúrgica según protocolo de trauma."),
            D("cg_ta_pared", "Contusión de pared", "common", 1.4, [("hematoma_pared", 1.8, "Hematoma de pared"), ("trauma_abdominal", 1.0, "Trauma")], [("hipotension", 2.0, "La hipotensión no es solo pared"), ("defensa", 1.6, "El peritonismo obliga a buscar lesión interna")], "Dolor de pared sin signos de alarma.", "Observación y reevaluación."),
            D("cg_ta_pelvis", "Fractura de pelvis con sangrado", "cant_miss", 1.5, [("pelvis_inestable", 2.4, "Pelvis inestable"), ("hipotension", 1.6, "Hipotensión")], reasoning="Choque con pelvis inestable.", test="Faja pélvica y traslado."),
        ],
        [RF("RF-CG-TA-CHOQUE", "Trauma abdominal con choque", ["hipotension", "shock"], "Sangrado interno.", "xABCDE, control de hemorragia y traslado."), RF("RF-CG-TA-EVISC", "Evisceración o herida penetrante", ["evisceracion", "trauma_penetrante_abd"], "Trauma penetrante.", "Cubrir vísceras húmedas, no reducir a ciegas y trasladar.")],
        [SC("shock_index", "Índice de choque en trauma. Opcional.", ["taquicardia", "hipotension"]), SC("glasgow_coma", "Glasgow si hay trauma de cráneo asociado. Opcional.", ["trauma_craneo", "alteracion_conciencia"])],
        ["¿Fue cerrado o penetrante?", "¿Hay hipotensión?", "¿El abdomen está rígido?", "¿Hay otras lesiones?"],
        M(
            ["ATLS 11 (ACS, 2025): xABCDE; controlar primero la hemorragia externa exsanguinante.", "Dos accesos, evitar hipotermia, y no retrasar el traslado del inestable por imágenes.", "Ácido tranexámico: CRASH-2 usó 1 g en 10 min y luego 1 g en 8 h; el beneficio en mortalidad por sangrado fue mayor si se iniciaba dentro de 3 h. ATLS 11 respalda su uso en choque hemorrágico mayor. Verificar protocolo local."],
            ["Remita todo trauma abdominal con choque, peritonismo, herida penetrante o mecanismo de alta energía.", "En primer nivel: estabilizar y trasladar a un centro con cirugía."],
            ["xABCDE", "Exposición y control de sangrado externo"],
            ["Hemoglobina y pruebas cruzadas en el hospital receptor"],
            ["FAST o TC solo si el paciente está estable y el recurso existe"],
        ),
        S("atls11", "crash2"),
    ),
    C(
        "cg_trauma_torax",
        "Trauma de tórax",
        ["trauma de torax", "trauma de tórax", "trauma toracico", "golpe en el torax"],
        [
            D("cg_tt_neumo", "Neumotórax", "cant_miss", 2.6, [("trauma_torax", 2.0, "Trauma de tórax"), ("disnea", 1.6, "Disnea"), ("murmullo_abolido", 2.2, "Murmullo abolido")], reasoning="Trauma con hipoventilación unilateral.", test="Descompresión si hay tensión; no esperar radiografía si está inestable."),
            D("cg_tt_tension", "Neumotórax a tensión", "cant_miss", 2.0, [("murmullo_abolido", 2.0, "Silencio"), ("hipotension", 2.0, "Hipotensión"), ("ingurgitacion_yugular", 1.4, "Ingurgitación"), ("disnea", 1.4, "Disnea")], reasoning="Choque obstructivo.", test="Descompresión inmediata."),
            D("cg_tt_hemo", "Hemotórax", "cant_miss", 1.8, [("trauma_torax", 1.6, "Trauma"), ("hipotension", 1.6, "Hipotensión"), ("matidez", 1.4, "Matidez")], reasoning="Sangrado pleural.", test="Tubo a tórax y cirugía si el débito es alto."),
            D("cg_tt_tampon", "Taponamiento cardíaco", "cant_miss", 1.5, [("taponamiento", 2.4, "Ingurgitación y ruidos apagados"), ("hipotension", 1.8, "Hipotensión"), ("herida_penetrante", 1.2, "Herida penetrante")], reasoning="Trauma penetrante con choque obstructivo.", test="Traslado inmediato; pericardiocentesis solo como puente."),
            D("cg_tt_volet", "Tórax inestable", "cant_miss", 1.4, [("volet", 2.6, "Volet"), ("disnea", 1.4, "Disnea")], reasoning="Segmento con movimiento paradójico.", test="Oxígeno, analgesia y soporte ventilatorio."),
            D("cg_tt_pared", "Fractura costal simple", "common", 1.5, [("trauma_torax", 1.4, "Trauma"), ("dolor_pleuritico", 1.2, "Dolor al respirar")], [("disnea", 1.2, "La disnea obliga a buscar complicación"), ("hipotension", 2.0, "Hipotensión no es fractura simple")], "Dolor local sin dificultad respiratoria.", "Analgesia y vigilancia."),
        ],
        [RF("RF-CG-TT-TENS", "Trauma de tórax con choque o silencio auscultatorio", ["hipotension", "murmullo_abolido", "disnea"], "Neumotórax a tensión, hemotórax o taponamiento.", "xABCDE, descompresión si hay tensión y traslado.")],
        [SC("shock_index", "Índice de choque. Opcional.", ["hipotension", "taquicardia"])],
        ["¿Puede hablar y respirar?", "¿El murmullo es simétrico?", "¿Hay herida penetrante?", "¿Las venas del cuello están ingurgitadas?"],
        M(
            ["xABCDE. Oxígeno si hay hipoxemia.", "Neumotórax a tensión: descompresión inmediata, sin esperar imagen.", "Cubrir herida soplante y vigilar que no se convierta en tensión."],
            ["Remita trauma de tórax con disnea, hipoxemia, hipotensión o herida penetrante.", "En primer nivel no hay tubo a tórax en todos los sitios: estabilice lo que pueda y traslade."],
            ["Auscultación y oximetría", "Exposición del tórax"],
            ["Hemoglobina si hay sospecha de hemotórax"],
            ["Radiografía o eFAST si el paciente está estable"],
        ),
        S("atls11"),
    ),
    C(
        "cg_quemaduras",
        "Quemaduras",
        ["quemadura", "quemaduras", "escaldadura", "gran quemado", "quemadura electrica"],
        [
            D("cg_qu_term", "Quemadura térmica", "common", 2.6, [("quemadura", 2.4, "Quemadura"), ("escaldadura", 1.6, "Escaldadura")], reasoning="Lesión térmica.", test="Estimar superficie; regla de los nueves solo en adultos."),
            D("cg_qu_via", "Quemadura con lesión de vía aérea", "cant_miss", 2.0, [("via_aerea_quemadura", 2.4, "Signos de vía aérea"), ("inhalacion_humo", 2.0, "Humo"), ("quemadura_cara", 1.8, "Cara")], reasoning="Incendio en espacio cerrado, hollín o ronquera.", test="Oxígeno y vía aérea temprana; remitir."),
            D("cg_qu_ext", "Quemadura extensa con riesgo de choque", "cant_miss", 2.0, [("scq_extensa", 2.4, "Superficie extensa"), ("quemadura_extensa", 2.2, "Quemadura extensa")], reasoning="Adulto con ≥ 20 % SCQ requiere reanimación.", test="Cristaloide titulado; ABA 2023 inicia 2 mL/kg/% SCQ."),
            D("cg_qu_elec", "Quemadura eléctrica", "cant_miss", 1.6, [("quemadura_electrica", 2.6, "Electricidad"), ("electrico", 2.0, "Quemadura eléctrica")], reasoning="Lesión profunda mayor que la piel visible; riesgo de arritmia y rabdomiólisis.", test="Electrocardiograma y vigilancia."),
            D("cg_qu_quim", "Quemadura química", "cant_miss", 1.6, [("quemadura_quimica", 2.6, "Químico"), ("quimica", 1.8, "Quemadura química")], reasoning="Álcali o ácido.", test="Irrigación prolongada con agua; protocolo MinSalud 2014 para agresión con ácido."),
            D("cg_qu_circ", "Quemadura circunferencial", "cant_miss", 1.5, [("quemadura_circunferencial", 2.6, "Circunferencial")], reasoning="Riesgo de síndrome compartimental o restricción torácica.", test="Vigilar perfusión y remisión para escarotomía."),
        ],
        [RF("RF-CG-QU-VIA", "Quemadura con compromiso de vía aérea", ["via_aerea_quemadura", "inhalacion_humo", "quemadura_cara"], "Puede obstruirse la vía aérea.", "Oxígeno, preparar vía aérea y trasladar a unidad de quemados."), RF("RF-CG-QU-EXT", "Quemadura extensa", ["scq_extensa", "quemadura_extensa"], "Choque por quemadura.", "Cristaloide, evitar hipotermia y trasladar.")],
        [SC("burn_fluids", "Volumen inicial ABA 2023 si hay peso y superficie. Opcional.", ["quemadura", "scq_extensa", "quemadura_extensa"])],
        ["¿Qué causó la quemadura y hace cuánto?", "¿Fue en espacio cerrado?", "¿Qué porcentaje aproximado está quemado?", "¿Hay quemadura circular de un miembro o del tórax?"],
        M(
            ["Detener la quemadura, retirar ropa y joyas, y cubrir con apósito limpio. No hielo.", "Irrigar quemadura química con agua abundante; no neutralizar.", "Adulto con ≥ 20 % SCQ: cristaloide. ABA 2023 recomienda iniciar 2 mL/kg/% SCQ y titular a diuresis; Parkland 4 mL es histórico.", "Analgesia y vacuna antitetánica según esquema."],
            ["Remita a unidad de quemados: cara, manos, pies, genitales, pliegues, circunferencial, eléctrica, química, inhalación, o superficie extensa.", "En primer nivel inicie líquidos y traslado; no demore por curaciones complejas."],
            ["Vía aérea y estimación de superficie", "Retirar agente y cubrir"],
            ["Hemograma, electrolitos y creatinina si es extensa o eléctrica"],
            ["No se requiere imagen para iniciar reanimación"],
        ),
        S("aba", "minsalud_acido", "atls11"),
    ),
    C(
        "cg_piel",
        "Infección de piel y tejidos blandos",
        ["celulitis", "absceso de piel", "fascitis necrosante", "infeccion de tejidos blandos", "gangrena de fournier"],
        [
            D("cg_pi_cel", "Celulitis", "common", 2.6, [("erupcion", 1.2, "Eritema"), ("fiebre", 0.8, "Fiebre")], [("dolor_desproporcionado_piel", 2.2, "El dolor desproporcionado no es celulitis simple"), ("crepitacion", 2.4, "Crepitación")], "Eritema, calor y dolor proporcional.", "Antibiótico y marcar bordes; reevaluar."),
            D("cg_pi_absc", "Absceso", "common", 2.2, [("masa", 1.8, "Colección"), ("drenaje_purulento", 1.4, "Pus")], reasoning="Colección fluctuante.", test="Drenaje; antibiótico si hay celulitis extensa, fiebre o inmunosupresión."),
            D("cg_pi_nec", "Infección necrosante de tejidos blandos", "cant_miss", 2.2, [("dolor_desproporcionado_piel", 2.6, "Dolor desproporcionado"), ("progresion_rapida_piel", 2.2, "Progresión rápida"), ("crepitacion", 2.4, "Crepitación"), ("ampollas_piel", 1.8, "Ampollas o necrosis"), ("hipotension", 1.4, "Hipotensión")], reasoning="WSES 2018: una infección rápidamente progresiva se trata como necrosante.", test="Cirugía urgente; LRINEC no descarta."),
            D("cg_pi_four", "Gangrena de Fournier", "cant_miss", 1.6, [("dolor_perine", 1.8, "Dolor perineal"), ("dolor_anal", 1.0, "Dolor perineal"), ("crepitacion", 1.8, "Crepitación"), ("fiebre", 1.2, "Fiebre")], reasoning="Infección necrosante perineal.", test="Desbridamiento urgente."),
            D("cg_pi_piom", "Piomiositis o absceso profundo", "cant_miss", 1.2, [("dolor_articular", 0.6, "Dolor profundo"), ("fiebre", 1.0, "Fiebre")], reasoning="Dolor profundo con pocos signos cutáneos.", test="Imagen y drenaje."),
        ],
        [RF("RF-CG-PI-NEC", "Sospecha de infección necrosante", ["dolor_desproporcionado_piel", "crepitacion", "ampollas_piel", "progresion_rapida_piel"], "La demora aumenta la mortalidad.", "Antibiótico de amplio espectro y remisión quirúrgica inmediata."), RF("RF-CG-PI-SEP", "Infección de piel con choque", ["hipotension", "shock"], "Sepsis.", "Reanimación, antibiótico y traslado.")],
        [SC("lrinec", "LRINEC solo como apoyo. Un valor bajo no descarta fascitis. Opcional.", ["dolor_desproporcionado_piel", "progresion_rapida_piel", "celulitis"])],
        ["¿El dolor es mayor que lo que se ve en la piel?", "¿Avanza en horas?", "¿Hay ampollas, necrosis o crepitación?", "¿Hay diabetes o inmunosupresión?"],
        M(
            ["Marcar el borde, signos vitales y analgesia.", "Absceso: drenaje. Celulitis: antibiótico según protocolo local.", "Sospecha necrosante: no esperar el LRINEC. WSES 2018: control de foco lo antes posible, al menos dentro de 12 h si la sospecha es alta; incluir un antitoxina como clindamicina en el esquema empírico, ajustado al protocolo local."],
            ["Remita sospecha necrosante, Fournier, sepsis o progresión rápida.", "En primer nivel no hay desbridamiento: el traslado es urgente."],
            ["Inspección completa, incluido periné", "Marcar bordes y hora"],
            ["Hemograma, PCR, sodio, creatinina, glucosa, CPK si hay sospecha necrosante"],
            ["La imagen no debe retrasar la cirugía si la sospecha es alta"],
        ),
        S("wses_ssti"),
    ),
    C(
        "cg_perianal",
        "Dolor o masa perianal",
        ["absceso perianal", "dolor perianal", "fistula anal", "fístula anal", "dolor anal"],
        [
            D("cg_pe_absc", "Absceso perianal", "cant_miss", 3.0, [("dolor_anal", 2.4, "Dolor anal"), ("masa_perianal", 2.4, "Masa perianal"), ("fiebre", 1.0, "Fiebre")], reasoning="Dolor continuo perianal con masa.", test="ASCRS 2022: drenaje pronto. Antibiótico si hay celulitis, signos sistémicos o inmunosupresión."),
            D("cg_pe_fist", "Fístula anal", "common", 1.8, [("secrecion_anal", 2.4, "Secreción"), ("dolor_anal", 1.0, "Dolor")], reasoning="Supuración recurrente tras absceso.", test="Valoración por cirugía; no fistulotomía en urgencias si el trayecto es complejo."),
            D("cg_pe_fis", "Fisura anal", "common", 1.8, [("dolor_anal", 2.0, "Dolor al obrar"), ("rectorragia_escasa", 1.4, "Sangrado escaso")], reasoning="Dolor al paso de la deposición.", test="Medidas locales; descartar absceso si el dolor es continuo."),
            D("cg_pe_hemo", "Trombosis hemorroidal", "common", 1.6, [("dolor_anal", 1.6, "Dolor"), ("masa_perianal", 1.4, "Nódulo")], reasoning="Nódulo doloroso en el margen.", test="Examen; cirugía si es aguda y muy dolorosa."),
            D("cg_pe_four", "Gangrena de Fournier", "cant_miss", 1.5, [("crepitacion", 2.2, "Crepitación"), ("progresion_rapida_piel", 1.8, "Progresión"), ("fiebre", 1.4, "Fiebre"), ("dolor_desproporcionado_piel", 1.6, "Dolor desproporcionado")], reasoning="Infección necrosante perineal.", test="Cirugía inmediata."),
            D("cg_pe_crohn", "Enfermedad de Crohn perianal", "common", 1.1, [("diarrea", 1.2, "Diarrea"), ("secrecion_anal", 1.2, "Fístulas múltiples")], reasoning="Fístulas complejas o recidivantes.", test="Remisión a coloproctología."),
        ],
        [RF("RF-CG-PE-FOUR", "Dolor perianal con signos de infección necrosante", ["crepitacion", "progresion_rapida_piel", "ampollas_piel"], "Fournier.", "Antibiótico y desbridamiento urgente."), RF("RF-CG-PE-SEP", "Absceso perianal con fiebre o inmunosupresión", ["fiebre", "inmunosupresion"], "Puede extenderse.", "Drenaje y antibiótico; no tratar solo con antibiótico.")],
        [],
        ["¿El dolor es continuo o solo al obrar?", "¿Hay masa, pus o fiebre?", "¿Hay diabetes o inmunosupresión?", "¿El enrojecimiento avanza rápido?"],
        M(
            ["Examen perianal. El absceso se drena; el antibiótico solo no lo resuelve.", "ASCRS 2022: antibiótico si hay celulitis, signos sistémicos o inmunosupresión.", "Analgesia y reevaluación."],
            ["Remita absceso si no puede drenarse en el nivel, y toda sospecha de Fournier de inmediato.", "En primer nivel, un absceso fluctuante puede drenarse si hay capacidad; si no, traslado el mismo día."],
            ["Inspección y tacto si se tolera"],
            ["Glucemia y hemograma si hay fiebre o diabetes"],
            ["Imagen solo si el absceso es oculto, recidivante o hay Crohn"],
        ),
        S("ascrs", "wses_ssti"),
    ),
    C(
        "cg_isquemia",
        "Isquemia aguda de miembro",
        ["isquemia de miembro", "pierna fria", "pie frio", "miembro frio", "isquemia aguda"],
        [
            D("cg_is_emb", "Embolia arterial", "cant_miss", 2.6, [("miembro_frio", 2.4, "Miembro frío"), ("sin_pulsos_miembro", 2.2, "Sin pulsos"), ("fibrilacion_conocida", 1.6, "Fibrilación"), ("isquemia_miembro", 2.0, "Isquemia")], reasoning="Inicio súbito, miembro frío y sin pulso.", test="ESVS 2020: Rutherford, heparina y revascularización según grado."),
            D("cg_is_tromb", "Trombosis sobre arteria enferma", "cant_miss", 1.8, [("miembro_frio", 1.8, "Miembro frío"), ("claudicacion_previa", 1.4, "Claudicación previa"), ("tabaquismo", 1.0, "Tabaquismo")], reasoning="Antecedente de claudicación.", test="Valoración vascular urgente."),
            D("cg_is_traum", "Lesión arterial traumática", "cant_miss", 1.5, [("trauma", 1.4, "Trauma"), ("sin_pulsos_miembro", 2.0, "Sin pulsos"), ("sangrado_externo", 1.2, "Sangrado")], reasoning="Trauma con isquemia.", test="Control de hemorragia y cirugía vascular."),
            D("cg_is_tvp", "Trombosis venosa", "common", 1.3, [("edema_unilateral", 2.0, "Edema unilateral"), ("tvp_signos", 1.6, "Pantorrilla")], [("miembro_frio", 1.4, "El miembro frío sin pulso no es TVP")], "Pierna hinchada y caliente, con pulsos.", "Doppler venoso."),
            D("cg_is_comp", "Síndrome compartimental", "cant_miss", 1.5, [("sindrome_compartimental", 2.4, "Dolor desproporcionado"), ("parestesias_miembro", 1.6, "Parestesias")], reasoning="Dolor con estiramiento pasivo tras trauma o reperfusión.", test="Fasciotomía; no esperar a perder el pulso."),
        ],
        [RF("RF-CG-IS-MIEM", "Miembro frío sin pulsos", ["miembro_frio", "sin_pulsos_miembro", "isquemia_miembro"], "Amenaza de pérdida del miembro.", "Heparina si no hay contraindicación y traslado vascular inmediato."), RF("RF-CG-IS-COMP", "Síndrome compartimental", ["sindrome_compartimental"], "La pérdida del pulso es tardía.", "Remisión para fasciotomía.")],
        [SC("rutherford", "Rutherford si ya se exploró sensibilidad, motor y Doppler. Opcional.", ["miembro_frio", "sin_pulsos_miembro"])],
        ["¿Desde cuándo está frío o sin pulso?", "¿Puede mover los dedos y siente el pie?", "¿Hay fibrilación auricular?", "¿Hubo trauma?"],
        M(
            ["Comparar pulsos, temperatura, sensibilidad y movimiento.", "ESVS 2020: heparina no fraccionada si no hay contraindicación, mientras se organiza la revascularización. El bolo citado es 5000 UI o 70–100 UI/kg, luego infusión según protocolo.", "No elevar el miembro; analgesia."],
            ["Remita de inmediato isquemia aguda. El grado IIb requiere revascularización de emergencia; el III suele ir a amputación.", "En primer nivel no hay cirugía vascular: heparinizar según protocolo y trasladar."],
            ["Pulsos y Doppler si hay", "Sensibilidad y fuerza"],
            ["Hemograma, creatinina, tiempos de coagulación"],
            ["Angio-TC o arteriografía en el centro receptor, sin demorar el traslado"],
        ),
        S("esvs_ali"),
    ),
    C(
        "cg_alarma_oncologica",
        "Síntomas de alarma oncológica digestiva o de mama",
        ["masa abdominal", "ictericia obstructiva", "cambio del habito intestinal", "nodulo mamario", "disfagia progresiva"],
        [
            D("cg_on_colon", "Cáncer colorrectal", "cant_miss", 2.4, [("cambio_habito", 2.0, "Cambio del hábito"), ("rectorragia_escasa", 1.6, "Rectorragia"), ("anemia", 1.6, "Anemia"), ("masa_abdominal", 1.4, "Masa"), ("perdida_peso_alarma", 1.4, "Pérdida de peso")], reasoning="Sangrado, anemia o cambio del hábito en adulto.", test="Colonoscopia. Obstrucción o perforación es urgencia."),
            D("cg_on_panc", "Tumor periampular o de páncreas", "cant_miss", 2.0, [("ictericia", 2.2, "Ictericia indolora"), ("coluria", 1.2, "Coluria"), ("perdida_peso_alarma", 1.4, "Pérdida de peso"), ("prurito", 1.0, "Prurito")], reasoning="Ictericia obstructiva sin dolor.", test="Ecografía y pruebas hepáticas; remisión."),
            D("cg_on_gastr", "Cáncer gástrico", "cant_miss", 1.6, [("disfagia", 1.2, "Disfagia"), ("epigastrio", 1.2, "Epigastrio"), ("perdida_peso_alarma", 1.6, "Pérdida de peso"), ("anemia", 1.2, "Anemia")], reasoning="Dispepsia nueva con alarma en adulto.", test="Endoscopia."),
            D("cg_on_mama", "Nódulo mamario sospechoso", "cant_miss", 1.8, [("masa_mama", 2.6, "Nódulo mamario"), ("masa", 1.0, "Masa")], reasoning="Nódulo nuevo.", test="Examen, imagen según edad y biopsia; no tranquilizar sin estudio."),
            D("cg_on_obstr", "Obstrucción maligna", "cant_miss", 1.5, [("distension", 1.6, "Distensión"), ("no_gases", 1.6, "Cierre intestinal"), ("vomito", 1.0, "Vómito")], reasoning="Cáncer de colon que debuta obstruido.", test="Sonda, líquidos y cirugía."),
        ],
        [RF("RF-CG-ON-ICT", "Ictericia obstructiva", ["ictericia", "coluria"], "Puede ser tumor o cálculo; si hay fiebre es colangitis.", "Pruebas hepáticas, ecografía y remisión."), RF("RF-CG-ON-OBST", "Obstrucción intestinal", ["no_gases", "distension", "vomito_fecaloide"], "Puede ser cáncer de colon.", "Nada por boca y remisión.")],
        [],
        ["¿Hay pérdida de peso, anemia o sangrado?", "¿La ictericia duele o es indolora?", "¿El nódulo mamario es nuevo?", "¿Hay vómito y cierre intestinal?"],
        M(
            ["No atribuir rectorragia del adulto solo a hemorroides si hay anemia o cambio del hábito.", "Ictericia: buscar fiebre, que cambia la prioridad a colangitis.", "Explicar que la confirmación requiere estudio y que esto no es un diagnóstico."],
            ["Remita ictericia obstructiva, disfagia progresiva, masa, anemia con sangrado o nódulo mamario sospechoso.", "Si hay obstrucción, perforación o colangitis, la remisión es urgente."],
            ["Examen abdominal, tacto rectal y examen mamario si aplica"],
            ["Hemograma, pruebas hepáticas"],
            ["Ecografía", "Endoscopia o colonoscopia en el nivel correspondiente"],
        ),
        S("wses_div"),
    ),
    C(
        "cg_preoperatorio",
        "Valoración preoperatoria",
        ["valoracion preoperatoria", "valoración preoperatoria", "prequirurgico", "prequirúrgico", "cirugia programada"],
        [
            D("cg_pr_apto", "Riesgo perioperatorio bajo a moderado", "common", 2.2, [("ayuno_preop", 1.6, "Valoración preoperatoria")], reasoning="Evaluación antes de cirugía.", test="ASA, capacidad funcional y RCRI si es cirugía mayor."),
            D("cg_pr_card", "Riesgo cardíaco elevado", "cant_miss", 1.8, [("antecedente_ic", 1.6, "Falla cardíaca"), ("dolor_toracico", 1.4, "Dolor torácico")], reasoning="Cardiopatía o cirugía de alto riesgo.", test="RCRI opcional; no pedir pruebas que no cambien la conducta."),
            D("cg_pr_aco", "Anticoagulación perioperatoria", "cant_miss", 1.6, [("anticoagulado", 2.4, "Anticoagulado"), ("anticoagulacion", 2.0, "Anticoagulación")], reasoning="Hay que planear suspensión y puente según el fármaco y el riesgo.", test="Conciliar medicamentos; no suspender sin plan."),
            D("cg_pr_inf", "Infección activa que cambia el momento quirúrgico", "common", 1.3, [("fiebre", 1.6, "Fiebre"), ("tos", 1.0, "Tos")], reasoning="Infección no controlada.", test="Tratar la infección antes de cirugía electiva."),
            D("cg_pr_via", "Riesgo de vía aérea o aspiración", "cant_miss", 1.2, [("ayuno_preop", 0.8, "Preoperatorio")], reasoning="Ayuno y vía aérea los define anestesia.", test="Remitir a valoración anestésica."),
        ],
        [RF("RF-CG-PR-INEST", "Paciente inestable antes de cirugía electiva", ["hipotension", "dolor_toracico", "disnea"], "No es candidato a cirugía electiva en ese momento.", "Estabilizar y reprogramar.")],
        [SC("asa", "ASA la asigna el clínico. Opcional.", ["siempre"]), SC("rcri", "RCRI en cirugía no cardíaca mayor. Opcional.", ["siempre"]), SC("caprini", "Caprini para riesgo de trombosis. Opcional.", ["siempre"])],
        ["¿Qué cirugía y es urgente o electiva?", "¿Qué enfermedades y medicamentos tiene?", "¿Puede subir dos pisos sin detenerse?", "¿Toma anticoagulante o antiagregante?"],
        M(
            ["Registrar ASA, alergias, ayuno y medicamentos.", "Profilaxis antibiótica: ASHP/IDSA/SIS/SHEA 2013, cefazolina 2 g IV dentro de los 60 min previos a la incisión, 3 g si pesa ≥ 120 kg; en niños 30 mg/kg. Redosificar cefazolina a las 4 h. No prolongar más de 24 h. Ajustar al protocolo local y a la resistencia.", "Caprini orienta profilaxis de trombosis; el sangrado puede contraindicar heparina.", "ERAS de laparotomía de urgencia: reanimar desde el ingreso y control de foco pronto."],
            ["Remita a anestesia si ASA III–IV, vía aérea difícil, cardiopatía inestable o anticoagulación compleja.", "En primer nivel la cirugía mayor no se realiza: complete lo posible y remita."],
            ["Signos vitales, peso y capacidad funcional", "Lista de medicamentos"],
            ["Hemograma, creatinina y glucemia según la cirugía", "Prueba de embarazo si aplica"],
            ["Electrocardiograma según edad, riesgo y tipo de cirugía"],
        ),
        S("asa", "rcri", "caprini", "ashp", "eras1"),
    ),
    C(
        "cg_postoperatorio",
        "Complicación postoperatoria",
        ["complicacion postoperatoria", "complicación postoperatoria", "fiebre postoperatoria", "dolor de herida", "postoperatorio"],
        [
            D("cg_po_iso", "Infección del sitio operatorio", "common", 2.4, [("herida_qx", 1.8, "Herida"), ("drenaje_purulento", 2.2, "Pus"), ("fiebre_postop", 1.4, "Fiebre"), ("fiebre", 1.0, "Fiebre")], reasoning="Eritema, pus o dehiscencia.", test="Abrir la herida si hay colección; cultivo."),
            D("cg_po_fuga", "Fuga anastomótica", "cant_miss", 2.0, [("cirugia_reciente", 1.8, "Cirugía reciente"), ("fiebre", 1.4, "Fiebre"), ("dolor_abdominal", 1.4, "Dolor"), ("taquicardia", 1.2, "Taquicardia"), ("defensa", 1.4, "Defensa")], reasoning="Deterioro entre el día 3 y 7 tras anastomosis.", test="No atribuir a atelectasia una taquicardia persistente; imagen y cirugía."),
            D("cg_po_sang", "Sangrado postoperatorio", "cant_miss", 1.8, [("hipotension", 2.0, "Hipotensión"), ("taquicardia", 1.4, "Taquicardia"), ("sangrado_activo", 1.8, "Sangrado"), ("anemia", 1.2, "Caída de hemoglobina")], reasoning="Choque o débito hemático.", test="Reanimación y revisión quirúrgica."),
            D("cg_po_tep", "Tromboembolismo postoperatorio", "cant_miss", 1.6, [("disnea", 2.0, "Disnea"), ("dolor_pantorrilla_postop", 1.6, "Pantorrilla"), ("dolor_toracico", 1.2, "Dolor torácico"), ("hipoxia", 1.2, "Hipoxemia")], reasoning="Disnea súbita tras cirugía.", test="Oxígeno y remisión; no asumir atelectasia."),
            D("cg_po_ileo", "Íleo postoperatorio", "common", 1.5, [("distension", 1.6, "Distensión"), ("vomito", 1.2, "Vómito"), ("rha_ausentes", 1.4, "Ruidos ausentes")], reasoning="No resuelve o reaparece; descartar obstrucción mecánica y fuga.", test="Sonda, electrolitos y reevaluación."),
            D("cg_po_deh", "Dehiscencia o evisceración", "cant_miss", 1.5, [("dehiscencia", 2.6, "Dehiscencia"), ("evisceracion", 2.6, "Evisceración")], reasoning="Apertura de la herida.", test="Cubrir y reintervenir."),
            D("cg_po_nac", "Neumonía o atelectasia", "common", 1.3, [("fiebre", 1.0, "Fiebre"), ("tos", 1.2, "Tos"), ("disnea", 1.0, "Disnea")], reasoning="Complicación pulmonar.", test="Oximetría y radiografía si hay."),
        ],
        [RF("RF-CG-PO-FUGA", "Sospecha de fuga o sepsis postoperatoria", ["fiebre", "taquicardia", "defensa", "hipotension"], "Falla en el rescate si se demora.", "Reanimación, antibiótico y valoración quirúrgica."), RF("RF-CG-PO-EVISC", "Evisceración", ["evisceracion", "dehiscencia"], "Urgencia.", "Cubrir con compresa húmeda y trasladar.")],
        [SC("clavien_dindo", "Clavien-Dindo clasifica la complicación ya ocurrida. Opcional.", ["siempre"]), SC("caprini", "Caprini si aún no se definió profilaxis. Opcional.", ["cirugia_reciente"])],
        ["¿Qué día postoperatorio es?", "¿Hay fiebre, taquicardia o dolor que aumenta?", "¿La herida drena pus o se abrió?", "¿Hay disnea o dolor de pantorrilla?"],
        M(
            ["Signos vitales y examen de herida, abdomen, piernas y respiración.", "ERAS parte 3: vigilancia con alerta temprana para evitar falla en el rescate.", "Fuga, sangrado o evisceración: nada por boca, accesos y remisión.", "Clavien-Dindo sirve para clasificar, no para decidir solo."],
            ["Remita fiebre con taquicardia persistente, hipotensión, evisceración, disnea o sospecha de fuga.", "En primer nivel el postoperatorio complicado se estabiliza y se devuelve al hospital que operó o a un nivel superior."],
            ["Examen de herida y abdomen", "Oximetría"],
            ["Hemograma, PCR, creatinina", "Lactato si hay deterioro"],
            ["TC si se sospecha colección o fuga y el paciente está estable"],
        ),
        S("eras3", "clavien", "caprini"),
    ),
    C(
        "cg_perforacion",
        "Sospecha de perforación o peritonitis",
        ["ulcera perforada", "víscera perforada", "viscera perforada", "peritonitis", "abdomen en tabla"],
        [
            D("cg_pf_ulcera", "Úlcera péptica perforada", "cant_miss", 2.8, [("epigastrio", 1.8, "Epigastrio"), ("defensa", 2.4, "Defensa"), ("rigidez_abdominal", 2.2, "Abdomen en tabla"), ("aines_ulcera", 1.4, "AINE"), ("dolor_abdominal_intenso", 1.4, "Dolor súbito")], reasoning="Dolor súbito y abdomen en tabla.", test="Nada por boca, sonda, antibiótico y cirugía. WSES 2020 desaconseja manejo no operatorio de rutina."),
            D("cg_pf_ap", "Apendicitis perforada", "cant_miss", 1.6, [("fid", 1.8, "FID"), ("defensa", 1.6, "Defensa"), ("fiebre", 1.2, "Fiebre")], reasoning="Peritonismo en FID.", test="Cirugía."),
            D("cg_pf_div", "Diverticulitis perforada", "cant_miss", 1.6, [("fii", 1.8, "FII"), ("defensa", 1.8, "Defensa")], reasoning="Peritonitis de origen izquierdo.", test="Cirugía."),
            D("cg_pf_isq", "Isquemia mesentérica", "cant_miss", 1.5, [("dolor_desproporcionado_abd", 2.4, "Dolor desproporcionado"), ("fibrilacion_conocida", 1.2, "Fibrilación")], reasoning="Al inicio el examen puede ser pobre; luego hay peritonitis.", test="Angio-TC sin demora; cada 6 h de retraso duplica la mortalidad según WSES 2022."),
            D("cg_pf_aaa", "Aneurisma roto", "cant_miss", 1.3, [("masa_pulsatil", 2.6, "Masa pulsátil"), ("hipotension", 2.0, "Hipotensión"), ("dolor_lumbar", 1.2, "Dolor lumbar"), ("edad_mayor_50", 1.0, "Edad")], reasoning="Dolor, hipotensión y masa.", test="Traslado vascular inmediato; no TC si está inestable."),
        ],
        [RF("RF-CG-PF-TABLA", "Abdomen en tabla o peritonitis", ["defensa", "rigidez_abdominal", "rebote"], "Víscera perforada u otra catástrofe.", "Nada por boca, accesos, antibiótico si hay sepsis y quirófano."), RF("RF-CG-PF-AAA", "Sospecha de aneurisma roto", ["masa_pulsatil", "hipotension"], "Mortalidad alta.", "Traslado inmediato; no demorar por estudios.")],
        [SC("qsofa", "qSOFA si hay sospecha de sepsis. Opcional.", ["fiebre", "hipotension"])],
        ["¿El dolor empezó de golpe?", "¿El abdomen está rígido?", "¿Toma AINE o tiene úlcera?", "¿Hay masa pulsátil o hipotensión?"],
        M(
            ["Nada por boca, dos accesos, cristaloides y sonda nasogástrica.", "Antibiótico temprano si hay peritonitis o sepsis, según protocolo local.", "WSES 2020: la perforación de úlcera se opera; el manejo no operatorio solo cabe en casos muy seleccionados, sellados, sin peritonitis ni sepsis.", "Cada hora de demora empeora la supervivencia."],
            ["Remita de inmediato abdomen en tabla, sepsis o sospecha de aneurisma.", "En primer nivel no hay quirófano: estabilice y traslade."],
            ["Examen abdominal", "Signos vitales"],
            ["Hemograma, lactato, creatinina"],
            ["Radiografía de tórax de pie si está estable", "TC si el diagnóstico no es claro y no retrasa la cirugía"],
        ),
        S("wses_ppu", "wses_ami", "eras1"),
    ),
]


def main():
    OUT.write_text(
        json.dumps(
            {
                "version": "0.3",
                "estado": "borrador_pendiente_revision_medica",
                "idioma": "es",
                "modulo": "cirugia-general",
                "aviso": "Síntesis original para apoyo clínico offline. Pendiente de revisión médica. No sustituye el juicio presencial.",
                "complaints": COMPLAINTS,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    n_diff = sum(len(c["differentials"]) for c in COMPLAINTS)
    print(f"complaints={len(COMPLAINTS)} differentials={n_diff} sources={len(SRC)} -> {OUT}")


if __name__ == "__main__":
    main()
