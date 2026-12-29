#!/usr/bin/env python3
"""Genera el catálogo pediátrico, documentos RAG de motivos y viñetas.

Síntesis original en español. Pendiente de revisión médica.
No copia texto literal de guías con derechos de autor.
No reescribe knowledge-base/clinical/chief_complaints.json.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_COMPLAINTS = ROOT / "knowledge-base" / "clinical" / "chief_complaints_pediatria.json"
OUT_VIGNETTES = ROOT / "knowledge-base" / "clinical" / "eval_vignettes_pediatria.json"
RAG_DIR = ROOT / "knowledge-base" / "sources" / "pediatria" / "motivos-consulta"

SRC = {
    "aap_fever": {"nombre": "Evaluation and Management of Well-Appearing Febrile Infants 8 to 60 Days Old", "organizacion": "American Academy of Pediatrics", "anio": 2021, "url": "https://publications.aap.org/pediatrics/article/148/2/e2021052228/179783/Evaluation-and-Management-of-Well-Appearing", "licencia": "Referencia bibliográfica (síntesis original)", "version_fecha": "2021-08"},
    "nice_fever": {"nombre": "Fever in under 5s: assessment and initial management (NG143)", "organizacion": "NICE", "anio": 2021, "url": "https://www.nice.org.uk/guidance/ng143", "licencia": "Referencia bibliográfica (síntesis original)", "version_fecha": "actualizada 2021-11-26; semáforo revisado sin cambios 2025-04"},
    "who_imci": {"nombre": "Integrated Management of Childhood Illness chart booklet", "organizacion": "OMS", "anio": 2014, "url": "https://www.who.int/publications/i/item/9789241506823", "licencia": "Documento público OMS (síntesis original)", "version_fecha": "2014-03"},
    "who_pocket": {"nombre": "Pocket book of hospital care for children, 2nd edition", "organizacion": "OMS", "anio": 2013, "url": "https://www.who.int/publications/i/item/978-92-4-154837-3", "licencia": "Documento público OMS (síntesis original)", "version_fecha": "2013"},
    "aap_bronch": {"nombre": "Clinical Practice Guideline: The Diagnosis, Management, and Prevention of Bronchiolitis", "organizacion": "American Academy of Pediatrics", "anio": 2014, "url": "https://publications.aap.org/pediatrics/article/134/5/e1474/75848/Clinical-Practice-Guideline-The-Diagnosis", "licencia": "Referencia bibliográfica (síntesis original)", "version_fecha": "2014-11; sigue siendo la guía AAP vigente verificada"},
    "gina": {"nombre": "Global Strategy for Asthma Management and Prevention, 2025 update", "organizacion": "GINA", "anio": 2025, "url": "https://ginasthma.org/2025-gina-strategy-report/", "licencia": "Referencia bibliográfica (síntesis original)", "version_fecha": "2025-05; actualización menor 2025-11"},
    "aap_bili": {"nombre": "Clinical Practice Guideline Revision: Management of Hyperbilirubinemia in the Newborn Infant 35 or More Weeks of Gestation", "organizacion": "American Academy of Pediatrics", "anio": 2022, "url": "https://publications.aap.org/pediatrics/article/150/3/e2022058859/188726/Clinical-Practice-Guideline-Revision-Management-of", "licencia": "Referencia bibliográfica (síntesis original)", "version_fecha": "2022-08; vigente hasta 2027-08 según AAP"},
    "aap_uti": {"nombre": "Reaffirmation of AAP Clinical Practice Guideline: UTI in Febrile Infants and Young Children 2 to 24 Months", "organizacion": "American Academy of Pediatrics", "anio": 2016, "url": "https://publications.aap.org/pediatrics/article/138/6/e20163026/52516/Reaffirmation-of-AAP-Clinical-Practice-Guideline", "licencia": "Referencia bibliográfica (síntesis original)", "version_fecha": "guía 2011 reafirmada 2016-12"},
    "ispad_dka": {"nombre": "ISPAD Clinical Practice Consensus Guidelines: Diabetic ketoacidosis and hyperglycemic hyperosmolar state", "organizacion": "ISPAD", "anio": 2022, "url": "https://www.ispad.org/resource/chapter-11-diabetic-ketoacidosis.html", "licencia": "Referencia bibliográfica (síntesis original)", "version_fecha": "capítulo 2022; republicado en el set 2024-09-10 sin ser uno de los 6 capítulos revisados ese año"},
    "pals": {"nombre": "Part 8: Pediatric Advanced Life Support. 2025 AHA/AAP Guidelines for CPR and ECC", "organizacion": "AHA / AAP", "anio": 2025, "url": "https://www.ahajournals.org/doi/10.1161/CIR.0000000000001368", "licencia": "Referencia bibliográfica (síntesis original)", "version_fecha": "2025-10-22"},
    "nrp": {"nombre": "Part 5: Neonatal Resuscitation. 2025 AHA/AAP Guidelines for CPR and ECC", "organizacion": "AHA / AAP", "anio": 2025, "url": "https://www.ahajournals.org/doi/10.1161/CIR.0000000000001367", "licencia": "Referencia bibliográfica (síntesis original)", "version_fecha": "2025-10-22"},
    "phoenix": {"nombre": "International Consensus Criteria for Pediatric Sepsis and Septic Shock", "organizacion": "SCCM", "anio": 2024, "url": "https://jamanetwork.com/journals/jama/fullarticle/2814297", "licencia": "Referencia bibliográfica (síntesis original)", "version_fecha": "2024-01-21"},
    "ssc_peds": {"nombre": "Surviving Sepsis Campaign International Guidelines for the Management of Septic Shock and Sepsis-Associated Organ Dysfunction in Children", "organizacion": "SCCM / ESICM", "anio": 2020, "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC7095013/", "licencia": "CC BY; síntesis original con atribución", "version_fecha": "2020-02"},
    "who_wasting": {"nombre": "WHO guideline on the prevention and management of wasting and nutritional oedema in infants and children under 5 years", "organizacion": "OMS", "anio": 2023, "url": "https://www.who.int/publications/i/item/9789240082830", "licencia": "Documento público OMS (síntesis original)", "version_fecha": "2023-12-29"},
    "who_zinc": {"nombre": "Zinc supplementation in the management of diarrhoea", "organizacion": "OMS", "anio": 2023, "url": "https://www.who.int/tools/elena/interventions/zinc-diarrhoea", "licencia": "Documento público OMS (síntesis original)", "version_fecha": "2023-08-09"},
    "espghan_age": {"nombre": "ESPGHAN/ESPID Evidence-Based Guidelines for the Management of Acute Gastroenteritis in Children in Europe: Update 2014", "organizacion": "ESPGHAN / ESPID", "anio": 2014, "url": "https://www.espghan.org/knowledge-center/publications/Gastroenterology/2014_Guidelines_for_the_Management_of_Acute_Gastroenteritis_in_children_in_Europe", "licencia": "Referencia bibliográfica (síntesis original)", "version_fecha": "2014-07"},
    "nice_mening": {"nombre": "Meningitis (bacterial) and meningococcal disease: recognition, diagnosis and management (NG240)", "organizacion": "NICE", "anio": 2024, "url": "https://www.nice.org.uk/guidance/ng240", "licencia": "Referencia bibliográfica (síntesis original)", "version_fecha": "2024-03-19"},
    "aap_fs": {"nombre": "Febrile Seizures: Guideline for the Neurodiagnostic Evaluation of the Child With a Simple Febrile Seizure", "organizacion": "American Academy of Pediatrics", "anio": 2011, "url": "https://publications.aap.org/pediatrics/article/127/2/389/65189/Febrile-Seizures-Guideline-for-the-Neurodiagnostic", "licencia": "Referencia bibliográfica (síntesis original)", "version_fecha": "2011-02"},
    "aha_kd": {"nombre": "Diagnosis, Treatment, and Long-Term Management of Kawasaki Disease: A Scientific Statement", "organizacion": "American Heart Association", "anio": 2017, "url": "https://www.ahajournals.org/doi/10.1161/CIR.0000000000000484", "licencia": "Referencia bibliográfica (síntesis original)", "version_fecha": "2017-03-29"},
    "ins_dengue": {"nombre": "Protocolo de Vigilancia en Salud Pública de Dengue, versión 7", "organizacion": "Instituto Nacional de Salud de Colombia", "anio": 2024, "url": "https://www.ins.gov.co/buscador-eventos/Lineamientos/Pro_Dengue.pdf", "licencia": "Documento público institucional Colombia (síntesis original)", "version_fecha": "2024-07-15"},
    "pai": {"nombre": "Esquema de vacunación PAI Colombia, afiche 2026", "organizacion": "Ministerio de Salud y Protección Social", "anio": 2026, "url": "https://www.minsalud.gov.co/sites/rid/Lists/BibliotecaDigital/RIDE/VS/PP/ET/afiche-esquema-vacunacion-col-2026.pdf", "licencia": "Documento público institucional Colombia (síntesis original)", "version_fecha": "2026"},
    "hcpi": {"nombre": "Herramienta Clínica Primera Infancia", "organizacion": "Ministerio de Salud y Protección Social", "anio": 2026, "url": "https://herramientaclinicaprimerainfancia.minsalud.gov.co/", "licencia": "Documento público institucional; licencia no declarada en la página (síntesis original)", "version_fecha": "sitio vigente consultado 2026-12"},
    "gpc_prem": {"nombre": "Guía de práctica clínica del recién nacido prematuro. Guía No. 04", "organizacion": "MinSalud / Colciencias / IETS", "anio": 2013, "url": "https://www.minsalud.gov.co/sites/rid/Lists/BibliotecaDigital/RIDE/INEC/IETS/GPC_Ptes_Premat.pdf", "licencia": "Documento público gubernamental Colombia (síntesis original)", "version_fecha": "2013-04"},
    "paho_dengue": {"nombre": "Algoritmos para el manejo clínico de los casos de dengue", "organizacion": "OPS", "anio": 2024, "url": "https://www.paho.org/sites/default/files/2024-05/2024-cde-algoritmos-manejo-clinico-dengue-es_0.pdf", "licencia": "Documento público OPS (síntesis original)", "version_fecha": "2024-05"},
}


def S(*keys):
    out = []
    for key in keys:
        src = dict(SRC[key])
        out.append(src)
    return out


def D(id_, name, kind, base, supports, against=None, reasoning="", test=""):
    return {
        "id": id_, "name": name, "kind": kind, "base": base,
        "supports": [{"finding": a, "weight": b, "reason": c} for a, b, c in supports],
        "against": [{"finding": a, "weight": b, "reason": c} for a, b, c in (against or [])],
        "reasoning": reasoning or name,
        "suggested_test": test or "Anamnesis y examen dirigidos; estudios según nivel.",
        "pediatric_only": True,
    }


def RF(id_, label, findings, reason, action, severity="alta"):
    return {"id": id_, "label": label, "findings": findings, "reason": reason, "action": action, "severity": severity, "match": "any"}


def SC(id_, reason, when):
    return {"id": id_, "reason": reason, "when": when, "modules": ["pediatria"]}


def C(**kwargs):
    kwargs.setdefault("modules", ["pediatria"])
    kwargs.setdefault("fields", [])
    kwargs.setdefault("scales", [])
    kwargs.setdefault("red_flags", [])
    return kwargs


COMPLAINTS = []


def add(item):
    COMPLAINTS.append(item)


# --- complaints are appended below ---
add(C(
    id="fiebre_lactante_menor", label="Fiebre en lactante menor de 3 meses",
    synonyms=["fiebre en menor de 3 meses", "fiebre en lactante menor", "lactante febril", "bebe de 2 meses con fiebre", "fiebre a los 40 dias"],
    differentials=[
        D("ibi", "Infección bacteriana invasora", "cant_miss", 3.4, [("fiebre", 1.4, "Fiebre"), ("aspecto_toxico", 2.0, "Aspecto tóxico"), ("letargo", 1.6, "Letargo")], [("consolable", 0.8, "Consolable no descarta infección en este grupo")], "En 8–60 días la fiebre ≥ 38 °C exige estudio aunque luzca bien.", "Según AAP 2021: orina, hemocultivo y, según edad, punción lumbar."),
        D("itu_lm", "Infección urinaria", "common", 2.4, [("fiebre", 0.8, "Fiebre sin foco")], [], "Causa bacteriana frecuente de fiebre sin foco.", "Orina por sondaje; la bolsa no sirve para cultivo."),
        D("mening_lm", "Meningitis bacteriana", "cant_miss", 2.0, [("fontanela", 2.0, "Fontanela"), ("convulsion", 1.8, "Convulsión"), ("irritabilidad", 1.0, "Irritabilidad")], [], "Lactante febril con signos neurológicos.", "No retrasar antibiótico si la sospecha es alta."),
        D("hsv_lm", "Enfermedad por herpes neonatal", "cant_miss", 1.3, [("convulsion", 1.4, "Convulsión"), ("letargo", 1.0, "Letargo"), ("vesiculas", 2.0, "Vesículas")], [], "Considerar HSV si hay convulsión, vesículas o hepatitis.", "Aciclovir hospitalario; no iniciar en casa."),
        D("viral_lm", "Infección viral", "common", 1.8, [("secrecion_nasal", 1.2, "Rinorrea"), ("consolable", 0.8, "Consolable")], [("aspecto_toxico", 1.6, "Aspecto tóxico")], "Puede coexistir con infección bacteriana; no cierra el estudio en menor de 60 días.", "El aspecto viral no reemplaza el algoritmo por edad."),
    ],
    red_flags=[
        RF("RF-FLM-FIEBRE", "Fiebre en menor de 3 meses", ["fiebre", "menor_12_semanas"], "NICE NG143: temperatura ≥ 38 °C antes de 3 meses es riesgo alto.", "Estabilizar y remitir; no observar en casa.", "critica"),
        RF("RF-FLM-TOX", "Lactante febril que luce grave", ["aspecto_toxico", "letargo", "petequias", "convulsion"], "La guía AAP 2021 no aplica si no luce bien.", "ABC, glucemia y traslado.", "critica"),
    ],
    scales=[SC("ped_gcs", "Si hay compromiso de conciencia. Opcional.", ["letargo", "convulsion"])],
    questions=["¿Cuántos días de vida tiene?", "¿La temperatura rectal fue ≥ 38 °C?", "¿Nació a término?", "¿Luce bien, succiona y está consolable?", "¿Hay vacunas recientes que expliquen fiebre baja?"],
    management={
        "now": ["Mida temperatura, FR, SpO2, llenado capilar y glucemia si puede.", "En primer nivel, todo menor de 3 meses con fiebre se remite: el estudio completo no se hace en casa.", "Si luce grave, oxígeno, calor y traslado."],
        "workup_basic": ["Edad en días", "Aspecto", "Signos vitales"],
        "workup_lab": ["Orina por sondaje", "Hemocultivo", "Marcadores inflamatorios según edad", "LCR según algoritmo AAP 2021"],
        "workup_imaging": [],
        "refer": ["Remita a hospital con capacidad de hospitalizar lactantes."],
        "level1": ["Primer nivel: no aplicar manejo ambulatorio de fiebre sin foco. Remisión el mismo día."],
        "level4": ["Cuarto nivel: algoritmo AAP 2021 por bandas 8–21, 22–28 y 29–60 días si luce bien y es a término."],
    },
    sources=S("aap_fever", "nice_fever", "who_imci"),
))

add(C(
    id="bronquiolitis", label="Bronquiolitis",
    synonyms=["bronquiolitis", "primer episodio de sibilancias", "lactante con sibilancias y mocos"],
    differentials=[
        D("bronq_v", "Bronquiolitis viral", "common", 3.6, [("sibilancias", 1.6, "Sibilancias"), ("secrecion_nasal", 1.4, "Pródromo de vía alta"), ("sibilancias_primer_episodio", 1.8, "Primer episodio")], [("aspecto_toxico", 1.2, "Aspecto tóxico")], "Lactante con coriza y luego tos, sibilancias o crepitantes.", "Diagnóstico clínico; AAP 2014 desaconseja radiografía y laboratorio de rutina."),
        D("neum_b", "Neumonía", "common", 1.8, [("fiebre", 1.2, "Fiebre"), ("taquipnea_nino", 1.2, "Taquipnea"), ("quejido", 1.2, "Quejido")], [], "Puede coexistir; sospechar si hay fiebre alta persistente o foco.", "SpO2 y examen."),
        D("asma_b", "Asma del lactante / sibilancias recurrentes", "common", 1.4, [("sibilancias_recurrentes", 2.0, "Episodios previos")], [], "Si no es el primer episodio.", "Respuesta a broncodilatador."),
        D("cardiop_b", "Cardiopatía o insuficiencia cardíaca", "cant_miss", 1.3, [("soplo", 1.6, "Soplo"), ("fatiga_succion", 1.8, "Fatiga al comer"), ("hepatomegalia", 1.4, "Hepatomegalia")], [], "Sibilancias con mala alimentación o soplo.", "Remisión."),
        D("cuext_b", "Cuerpo extraño", "cant_miss", 1.1, [("inicio_subito", 1.6, "Inicio súbito"), ("cuerpo_extrano_via_aerea", 2.4, "Atragantamiento")], [], "Sibilancias unilaterales de inicio brusco.", "Remisión."),
        D("apnea_b", "Bronquiolitis con apnea", "cant_miss", 1.5, [("apnea", 3.0, "Apnea"), ("menor_12_semanas", 1.2, "Menor de 3 meses")], [], "La apnea puede ser la primera manifestación en lactantes pequeños.", "Monitorizar y remitir."),
    ],
    red_flags=[
        RF("RF-BR-GRAVE", "Bronquiolitis con apnea, cianosis o SpO2 baja", ["apnea", "cianosis", "spo2_baja", "letargo"], "Riesgo de falla respiratoria.", "Oxígeno y remisión.", "critica"),
        RF("RF-BR-COME", "No puede alimentarse", ["rechazo_via_oral", "incapaz_beber"], "Riesgo de deshidratación.", "Hidratación y remisión.", "alta"),
    ],
    scales=[SC("ped_wood_downes_ferres", "Gradúa obstrucción en lactantes. Opcional.", ["sibilancias"]), SC("ped_silverman", "Si es recién nacido o hay dificultad marcada. Opcional.", ["tiraje", "quejido"])],
    questions=["¿Qué edad tiene, en semanas si es menor de 3 meses?", "¿Es el primer episodio?", "¿Nació prematuro?", "¿Come y orina?", "¿Ha tenido pausas o se ha puesto morado?"],
    management={
        "now": ["Aspire secreciones nasales, mida SpO2 y cuente la FR.", "AAP 2014: no use salbutamol, adrenalina ni corticoides de rutina en bronquiolitis.", "Oxígeno si SpO2 está persistentemente baja; AAP permite no oxigenar si SpO2 > 90 %, con juicio clínico. GINA 2025 usa meta ≥ 94 % en asma, no en bronquiolitis: no mezclar umbrales."],
        "workup_basic": ["SpO2", "FR", "Hidratación", "Factores de riesgo: < 12 semanas, prematuro, cardiopatía"],
        "workup_lab": ["No de rutina"],
        "workup_imaging": ["No de rutina; considerar si el curso es atípico"],
        "refer": ["Remita apnea, SpO2 baja, deshidratación, prematuro pequeño o empeoramiento."],
        "level1": ["Primer nivel: soporte, hidratación y remisión si hay alarma. No antibiótico si no hay sospecha bacteriana."],
        "level4": ["Cuarto nivel: oxígeno de alto flujo o soporte según protocolo local; vigilar apnea."],
    },
    sources=S("aap_bronch", "who_pocket", "gina"),
))

add(C(
    id="asma_pediatrica", label="Asma o crisis sibilante en niño",
    synonyms=["crisis asmatica", "crisis asmática", "asma en nino", "sibilancias recurrentes", "pitos y se ahoga"],
    differentials=[
        D("asma_ex", "Exacerbación de asma", "common", 3.4, [("sibilancias", 1.6, "Sibilancias"), ("antecedente_asma", 2.0, "Asma conocida"), ("sibilancias_recurrentes", 1.6, "Episodios previos")], [], "Disnea y sibilancias con respuesta esperada a broncodilatador.", "GINA 2025: salbutamol, oxígeno si hace falta, corticoide sistémico si moderada o grave."),
        D("bronq_a", "Bronquiolitis", "common", 1.6, [("sibilancias_primer_episodio", 1.8, "Primer episodio"), ("secrecion_nasal", 1.0, "Coriza")], [("antecedente_asma", 1.0, "Asma conocida")], "Primer episodio en lactante.", "No tratar como asma de entrada."),
        D("cuext_a", "Cuerpo extraño", "cant_miss", 1.4, [("inicio_subito", 1.8, "Inicio súbito"), ("cuerpo_extrano_via_aerea", 2.6, "Atragantamiento")], [], "Sibilancias unilaterales.", "Remisión."),
        D("neum_a", "Neumonía", "common", 1.5, [("fiebre", 1.4, "Fiebre"), ("dolor_pleuritico", 1.0, "Dolor pleurítico")], [], "Fiebre y foco.", "SpO2."),
        D("ana_a", "Anafilaxia", "cant_miss", 1.3, [("alergia", 1.8, "Alérgeno"), ("erupcion", 1.4, "Urticaria"), ("estridor", 1.4, "Estridor")], [], "Sibilancias tras exposición.", "Adrenalina IM."),
        D("ic_a", "Insuficiencia cardíaca", "cant_miss", 1.1, [("soplo", 1.4, "Soplo"), ("fatiga_succion", 1.4, "Fatiga"), ("hepatomegalia", 1.4, "Hepatomegalia")], [], "Sibilancias con signos cardíacos.", "Remisión."),
    ],
    red_flags=[
        RF("RF-AS-GRAVE", "Crisis grave: no habla, tórax silente, cianosis o SpO2 baja", ["no_puede_hablar", "torax_silente", "cianosis", "spo2_baja"], "Riesgo de paro.", "Oxígeno, broncodilatador y traslado.", "critica"),
    ],
    scales=[SC("ped_pram", "PRAM gradúa la crisis de asma. Opcional.", ["sibilancias", "disnea"]), SC("ped_wood_downes_ferres", "Alternativa en menores de 2 años. Opcional.", ["sibilancias"])],
    questions=["¿Ya tenía diagnóstico de asma?", "¿Puede hablar o comer?", "¿Usó inhalador y mejoró?", "¿Hay fiebre o atragantamiento?"],
    management={
        "now": ["Siéntelo, mida SpO2 y dé salbutamol con inhalador y espaciador si hay.", "GINA 2025: oxígeno para SpO2 ≥ 94 % en niños; en ≤ 5 años el nebulizado de salbutamol es 2,5 mg.", "Corticoide sistémico si la crisis es moderada o grave."],
        "workup_basic": ["SpO2", "FR", "Habla", "Tiraje"],
        "workup_lab": [],
        "workup_imaging": ["Radiografía solo si hay sospecha de complicación o cuerpo extraño"],
        "refer": ["Remita si no mejora, hay hipoxemia, tórax silente o no puede beber."],
        "level1": ["Primer nivel: salbutamol, oxígeno si hay, y remisión si PRAM alto o no responde."],
        "level4": ["Cuarto nivel: manejo de crisis grave, sulfato de magnesio IV si está indicado, y UCI si hay falla."],
    },
    sources=S("gina", "pals"),
))

def main() -> None:
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from pediatria_kb_rest import extend
    from pediatria_kb_more import extend_more
    from pediatria_kb_write import write_all

    extend(add, C, D, RF, SC, S)
    extend_more(add, C, D, RF, SC, S)
    seen = set()
    unique = []
    for item in COMPLAINTS:
        if item["id"] in seen:
            continue
        seen.add(item["id"])
        unique.append(item)
    write_all(unique)


if __name__ == "__main__":
    main()
