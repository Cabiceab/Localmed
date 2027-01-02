#!/usr/bin/env python3
"""Genera el catálogo clínico y las viñetas de Ginecología y Obstetricia.

Síntesis original en español. Pendiente de revisión médica.
No copia texto literal de guías con derechos de autor.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_C = ROOT / "knowledge-base" / "clinical" / "chief_complaints_ginecologia.json"
OUT_V = ROOT / "knowledge-base" / "clinical" / "eval_vignettes_ginecologia.json"

SRC = {
    "acog222": {"nombre": "Gestational Hypertension and Preeclampsia. Practice Bulletin 222, reafirmado 2026", "organizacion": "ACOG", "anio": 2020, "url": "https://www.acog.org/clinical/guidance/practice-bulletin/2020/06/gestational-hypertension-and-preeclampsia/", "licencia": "Referencia bibliográfica (síntesis original)"},
    "isshp": {"nombre": "ISSHP classification, diagnosis and management recommendations for international practice", "organizacion": "ISSHP", "anio": 2021, "url": "https://isshp.org/guidelines/", "licencia": "Referencia bibliográfica (síntesis original)"},
    "who_asa": {"nombre": "WHO recommendations on antiplatelet agents for the prevention of pre-eclampsia", "organizacion": "OMS", "anio": 2021, "url": "https://www.who.int/publications/i/item/9789240037540", "licencia": "Documento público OMS (síntesis original)"},
    "who_pph": {"nombre": "Consolidated guidelines for the prevention, diagnosis and treatment of postpartum haemorrhage", "organizacion": "OMS / FIGO / ICM", "anio": 2025, "url": "https://www.who.int/publications/i/item/9789240115637", "licencia": "Documento público OMS (síntesis original)"},
    "who_pph23": {"nombre": "WHO recommendations on the assessment of postpartum blood loss and use of a treatment bundle for postpartum haemorrhage", "organizacion": "OMS", "anio": 2023, "url": "https://www.who.int/publications/i/item/9789240085398", "licencia": "Documento público OMS (síntesis original)"},
    "gpc": {"nombre": "GPC para la prevención, detección temprana y tratamiento de las complicaciones del embarazo, parto o puerperio", "organizacion": "MinSalud Colombia / IETS", "anio": 2013, "url": "https://www.minsalud.gov.co/sites/rid/Lists/BibliotecaDigital/RIDE/INEC/IETS/Guia.completa.Embarazo.Parto.2013.pdf", "licencia": "Documento público gubernamental Colombia (síntesis original)"},
    "res3280": {"nombre": "Resolución 3280 de 2018. Ruta integral de atención materno perinatal y detección temprana", "organizacion": "MinSalud Colombia", "anio": 2018, "url": "https://www.minsalud.gov.co/sites/rid/lists/bibliotecadigital/ride/de/dij/resolucion-3280-de-2018.pdf", "licencia": "Norma pública oficial de Colombia (síntesis original)"},
    "who_anc": {"nombre": "WHO recommendations on antenatal care for a positive pregnancy experience", "organizacion": "OMS", "anio": 2016, "url": "https://www.who.int/publications/i/item/9789241549912", "licencia": "Documento público OMS (síntesis original)"},
    "acog193": {"nombre": "Tubal Ectopic Pregnancy. Practice Bulletin 193, reafirmado 2025", "organizacion": "ACOG", "anio": 2018, "url": "https://www.acog.org/clinical/guidance/practice-bulletin/2018/03/tubal-ectopic-pregnancy/", "licencia": "Referencia bibliográfica (síntesis original)"},
    "acog200": {"nombre": "Early Pregnancy Loss. Practice Bulletin 200, reafirmado 2025", "organizacion": "ACOG", "anio": 2018, "url": "https://www.acog.org/clinical/guidance/practice-bulletin/2018/11/early-pregnancy-loss/", "licencia": "Referencia bibliográfica (síntesis original)"},
    "acog217": {"nombre": "Prelabor Rupture of Membranes. Practice Bulletin 217, reafirmado 2026", "organizacion": "ACOG", "anio": 2020, "url": "https://www.acog.org/clinical/guidance/practice-bulletin/2020/03/prelabor-rupture-of-membranes/", "licencia": "Referencia bibliográfica (síntesis original)"},
    "acog234": {"nombre": "Prediction and Prevention of Spontaneous Preterm Birth. Practice Bulletin 234, reafirmado 2025", "organizacion": "ACOG", "anio": 2021, "url": "https://www.acog.org/clinical/guidance/practice-bulletin/2021/08/prediction-and-prevention-of-spontaneous-preterm-birth/", "licencia": "Referencia bibliográfica (síntesis original)"},
    "acog190": {"nombre": "Gestational Diabetes Mellitus. Practice Bulletin 190, reafirmado 2026", "organizacion": "ACOG", "anio": 2018, "url": "https://www.acog.org/clinical/guidance/practice-bulletin/2018/02/gestational-diabetes-mellitus/", "licencia": "Referencia bibliográfica (síntesis original)"},
    "acog189": {"nombre": "Nausea and Vomiting of Pregnancy. Practice Bulletin 189, reafirmado 2024", "organizacion": "ACOG", "anio": 2018, "url": "https://www.acog.org/clinical/guidance/practice-bulletin/2018/01/nausea-and-vomiting-of-pregnancy/", "licencia": "Referencia bibliográfica (síntesis original)"},
    "smfm": {"nombre": "SMFM Consult Series #67: Maternal sepsis, reafirmado 2025", "organizacion": "SMFM", "anio": 2023, "url": "https://www.smfm.org/professionals/publications-clinical-guidelines/2023/society-maternal-fetal-medicine-consult-series-67-maternal-sepsis", "licencia": "Referencia bibliográfica (síntesis original)"},
    "lcg": {"nombre": "WHO Labour Care Guide: user's manual", "organizacion": "OMS", "anio": 2020, "url": "https://www.who.int/publications/i/item/9789240017566", "licencia": "Documento público OMS (síntesis original)"},
    "figo_aub": {"nombre": "FIGO systems for abnormal uterine bleeding, 2018 revisions", "organizacion": "FIGO", "anio": 2018, "url": "https://obgyn.onlinelibrary.wiley.com/doi/full/10.1002/ijgo.12666", "licencia": "Referencia bibliográfica (síntesis original)"},
    "acog557": {"nombre": "Management of Acute Abnormal Uterine Bleeding. Committee Opinion 557, reafirmado 2026", "organizacion": "ACOG", "anio": 2013, "url": "https://www.acog.org/clinical/guidance/committee-opinion/2013/04/management-of-acute-abnormal-uterine-bleeding-in-nonpregnant-reproductive-aged-women/", "licencia": "Referencia bibliográfica (síntesis original)"},
    "cdc": {"nombre": "Sexually Transmitted Infections Treatment Guidelines, 2021", "organizacion": "CDC", "anio": 2021, "url": "https://www.cdc.gov/std/treatment-guidelines/default.htm", "licencia": "Dominio público federal EE. UU. (síntesis original)"},
    "asccp": {"nombre": "2019 ASCCP Risk-Based Management Consensus Guidelines", "organizacion": "ASCCP", "anio": 2019, "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC7147428/", "licencia": "Referencia bibliográfica (síntesis original)"},
    "mec": {"nombre": "Medical eligibility criteria for contraceptive use, 6th edition", "organizacion": "OMS", "anio": 2025, "url": "https://www.who.int/publications/i/item/9789240115583", "licencia": "Documento público OMS (síntesis original)"},
    "usmec": {"nombre": "U.S. Medical Eligibility Criteria for Contraceptive Use, 2024", "organizacion": "CDC", "anio": 2024, "url": "https://www.cdc.gov/contraception/hcp/usmec/", "licencia": "Dominio público federal EE. UU. (síntesis original)"},
    "nams": {"nombre": "The 2022 hormone therapy position statement of The North American Menopause Society", "organizacion": "The Menopause Society", "anio": 2022, "url": "https://pubmed.ncbi.nlm.nih.gov/35797481/", "licencia": "Referencia bibliográfica (síntesis original)"},
    "pcos": {"nombre": "International evidence-based guideline for the assessment and management of polycystic ovary syndrome", "organizacion": "International PCOS Network", "anio": 2023, "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC10505534/", "licencia": "Acceso abierto (síntesis original)"},
    "ins": {"nombre": "Protocolo de vigilancia de sífilis gestacional y congénita, versión 7", "organizacion": "Instituto Nacional de Salud de Colombia", "anio": 2024, "url": "https://www.ins.gov.co/buscador-eventos/Lineamientos/Pro_Si%CC%81filis%20Gestacional%20y%20Conge%CC%81nita%202024.pdf", "licencia": "Documento público gubernamental Colombia (síntesis original)"},
    "rcog34": {"nombre": "The Management of Ovarian Cysts in Postmenopausal Women. Green-top Guideline 34", "organizacion": "RCOG", "anio": 2016, "url": "https://www.rcog.org.uk/guidance/browse-all-guidance/green-top-guidelines/ovarian-cysts-in-postmenopausal-women-green-top-guideline-no-34/", "licencia": "Referencia bibliográfica (síntesis original)"},
    "rcog37": {"nombre": "Reducing the Risk of Venous Thromboembolism during Pregnancy and the Puerperium. Green-top 37a, con declaración interina 2026", "organizacion": "RCOG", "anio": 2015, "url": "https://www.rcog.org.uk/guidance/browse-all-guidance/green-top-guidelines/reducing-the-risk-of-thrombosis-and-embolism-during-pregnancy-and-the-puerperium-green-top-guideline-no-37a/", "licencia": "Referencia bibliográfica (síntesis original)"},
    "acog781": {"nombre": "Infertility Workup for the Women's Health Specialist. Committee Opinion 781", "organizacion": "ACOG", "anio": 2019, "url": "https://www.acog.org/clinical/clinical-guidance/committee-opinion/articles/2019/06/infertility-workup-for-the-womens-health-specialist", "licencia": "Referencia bibliográfica (síntesis original)"},
    "figo_pph": {"nombre": "FIGO recommendations on the management of postpartum hemorrhage 2022", "organizacion": "FIGO", "anio": 2022, "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC9313855/", "licencia": "Referencia bibliográfica (síntesis original)"},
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
        "suggested_test": test or "Anamnesis, examen y estudios según el nivel de atención.",
    }
    item.update(extra)
    return item


def RF(id_, label, findings, reason, action, severity="alta", match="any"):
    return {"id": id_, "label": label, "findings": findings, "reason": reason, "action": action, "severity": severity, "match": match}


def SC(id_, reason, when=None):
    return {"id": id_, "reason": reason, "when": when or ["siempre"], "modules": ["ginecologia_obstetricia"]}


def C(**kwargs):
    kwargs.setdefault("modules", ["ginecologia_obstetricia"])
    kwargs.setdefault("fields", [])
    kwargs.setdefault("questions", [])
    kwargs.setdefault("scales", [])
    kwargs.setdefault("red_flags", [])
    kwargs.setdefault("management", {})
    kwargs.setdefault("sources", [])
    return kwargs


COMPLAINTS = []

COMPLAINTS.append(C(
    id="sangrado_vaginal",
    label="Sangrado vaginal",
    synonyms=["sangrado vaginal", "metrorragia", "sangrado genital", "hemorragia vaginal", "sangrado despues del parto", "sangrado después del parto", "reglas abundantes", "sangrado menstrual"],
    differentials=[
        D("sua", "Sangrado uterino anormal", "common", 3.4, [("sangrado_vaginal", 1.2, "Sangrado vaginal"), ("sangrado_abundante", 1.6, "Sangrado abundante o reglas abundantes")], [("embarazo", 1.8, "Si hay embarazo el abordaje cambia"), ("sangrado_posparto", 2.0, "El posparto orienta a hemorragia posparto")], "Sangrado de origen uterino en mujer no gestante. Clasificar con PALM-COEIN (FIGO 2018).", "Prueba de embarazo, hemoglobina y examen con espéculo."),
        D("aborto", "Aborto / pérdida gestacional", "cant_miss", 2.0, [("embarazo", 2.2, "Embarazo"), ("sangrado_vaginal", 1.0, "Sangrado"), ("dolor_pelvico", 0.8, "Dolor")], [], "Sangrado en la primera mitad del embarazo.", "Prueba de embarazo, Rh y ecografía.", requires_pregnancy=True),
        D("ecto_sv", "Embarazo ectópico", "cant_miss", 2.6, [("atraso_menstrual", 2.0, "Atraso menstrual"), ("amenorrea", 1.8, "Amenorrea"), ("dolor_pelvico", 1.4, "Dolor pélvico"), ("sincope", 1.8, "Síncope"), ("hipotension", 2.0, "Hipotensión"), ("mareo_sangrado", 0.8, "Mareo")], [], "Sangrado y dolor en edad fértil: descartar ectópico.", "Prueba de embarazo urgente y remisión si hay dolor o inestabilidad."),
        D("hpp", "Hemorragia posparto", "cant_miss", 2.2, [("sangrado_posparto", 3.2, "Sangrado después del parto"), ("atonia", 1.6, "Útero blando"), ("hipotension", 1.4, "Hipotensión")], [], "Sangrado posparto: activar respuesta de hemorragia.", "Masaje uterino, uterotónico y traslado.", requires_pregnancy=True),
        D("ca_cx", "Cáncer de cuello u otra causa orgánica", "common", 1.4, [("sangrado_poscoital", 2.0, "Sangrado después de la relación"), ("sangrado_posmenopausico", 1.6, "Sangrado posmenopáusico"), ("edad_mayor_50", 0.8, "Edad mayor de 50 años")], [], "Sangrado poscoital o posmenopáusico requiere ver el cuello y estudiar endometrio.", "Espéculo, citología o prueba de VPH según edad, y biopsia si hay lesión visible."),
        D("coagulopatia", "Coagulopatía o sangrado por anticoagulante", "cant_miss", 1.1, [("sangrado_abundante", 0.8, "Sangrado abundante"), ("anticoagulacion", 2.2, "Anticoagulación")], [], "Sangrado abundante desde la menarquia o con anticoagulante.", "Hemograma, coagulación y revisar fármacos."),
    ],
    red_flags=[
        RF("RF-SV-INEST", "Sangrado con inestabilidad", ["hipotension", "sincope", "shock"], "Hemorragia con compromiso hemodinámico.", "Vía venosa, cuantificar y trasladar.", "critica"),
        RF("RF-SV-EMB", "Sangrado con atraso o sospecha de embarazo", ["atraso_menstrual", "amenorrea"], "Puede ser ectópico o pérdida gestacional.", "Prueba de embarazo el mismo día.", "alta"),
    ],
    scales=[SC("obgyn_shock_index", "Índice de choque si hay sangrado e inestabilidad. Opcional.", ["sangrado_vaginal", "hipotension", "sangrado_abundante"])],
    questions=["¿Está embarazada o podría estarlo?", "¿Cuántas toallas usa y hay coágulos o mareo?", "¿Tuvo un parto reciente?", "¿Hay dolor, fiebre, flujo o sangrado después de la relación?"],
    management={
        "now": ["Signos vitales, cuantificar el sangrado y prueba de embarazo en edad fértil.", "Si hay choque, dos venas gruesas, cristaloides y traslado.", "Ver vulva, vagina y cuello con espéculo si la paciente está estable."],
        "workup_basic": ["PA, FC, prueba de embarazo", "Espéculo si está estable"],
        "workup_lab": ["Hemoglobina", "Rh si hay embarazo", "TSH y prueba de embarazo cuantitativa según el caso"],
        "workup_imaging": ["Ecografía pélvica"],
        "refer": ["Remita inestabilidad, embarazo con dolor, posparto o sangrado abundante.", "Sangrado posmenopáusico: remisión prioritaria para estudio endometrial."],
        "level1": ["En primer nivel: estabilice, no demore la prueba de embarazo y remita si el sangrado es abundante o hay embarazo."],
        "level4": ["En cuarto nivel: reanimación, ecografía, manejo médico del sangrado agudo y cirugía si falla el tratamiento médico."],
    },
    sources=S("figo_aub", "acog557", "acog193", "who_pph"),
    fields=[{"id": "embarazo_sv", "label": "¿Hay posibilidad de embarazo?", "why": "Cambia el diferencial hacia ectópico o pérdida gestacional."}],
))

COMPLAINTS.append(C(
    id="sangrado_embarazo",
    label="Sangrado en el embarazo",
    synonyms=["sangrado en el embarazo", "sangrado embarazada", "metrorragia del embarazo", "sangrado en gestante"],
    differentials=[
        D("amenaza", "Amenaza de aborto", "common", 3.0, [("sangrado_vaginal", 1.2, "Sangrado"), ("embarazo", 1.4, "Embarazo")], [("hipotension", 1.4, "Inestabilidad"), ("sangrado_segunda_mitad", 1.6, "Sangrado de segunda mitad")], "Sangrado del primer trimestre con embarazo aún viable hasta demostrar lo contrario.", "Ecografía, Rh e inmunoglobulina anti-D si corresponde.", requires_pregnancy=True),
        D("ecto2", "Embarazo ectópico", "cant_miss", 3.2, [("dolor_pelvico", 1.6, "Dolor"), ("dolor_unilateral", 1.4, "Dolor de un lado"), ("sincope", 1.8, "Síncope"), ("hipotension", 2.2, "Choque"), ("atraso_menstrual", 1.0, "Atraso")], [], "Primera causa que no se puede omitir en el primer trimestre.", "Ecografía y remisión. No dar metotrexato si hay inestabilidad.", requires_pregnancy=True),
        D("perdida", "Pérdida gestacional temprana", "common", 2.2, [("sangrado_abundante", 1.2, "Sangrado abundante"), ("dolor_pelvico", 0.8, "Cólico")], [], "Sangrado con expulsión de tejido o embarazo no viable confirmado.", "Confirmar con ecografía antes de tratar. Misoprostol solo con diagnóstico cierto.", requires_pregnancy=True),
        D("placenta", "Placenta previa", "cant_miss", 2.4, [("sangrado_segunda_mitad", 2.6, "Sangrado indoloro de segunda mitad"), ("sangrado_vaginal", 0.6, "Sangrado")], [("dolor_abdominal", 1.0, "El dolor intenso aleja la previa no complicada"), ("utero_lenoso", 1.4, "Útero leñoso sugiere desprendimiento")], "Sangrado indoloro después de la semana 20: no hacer tacto vaginal.", "Ecografía para localizar la placenta. Remisión.", requires_pregnancy=True),
        D("dppni", "Desprendimiento de placenta", "cant_miss", 2.2, [("dolor_abdominal", 1.6, "Dolor"), ("utero_lenoso", 2.4, "Útero leñoso"), ("contracciones", 1.0, "Contracciones"), ("hipertension", 1.0, "Hipertensión")], [], "Sangrado doloroso con útero hipertónico.", "Monitoría fetal, venas gruesas y remisión. No tacto si no se descartó placenta previa.", requires_pregnancy=True),
        D("mola", "Enfermedad trofoblástica", "cant_miss", 1.2, [("vomito", 1.2, "Vómito intenso"), ("hipertension", 1.0, "Hipertensión temprana"), ("sangrado_vaginal", 0.6, "Sangrado")], [], "Sospecha por hiperémesis, útero mayor que la edad gestacional o hipertensión temprana.", "Ecografía y beta-hCG cuantitativa. Remisión.", requires_pregnancy=True),
    ],
    red_flags=[
        RF("RF-SE-CHOQUE", "Sangrado obstétrico con choque", ["hipotension", "sincope", "shock"], "Emergencia obstétrica.", "Reanimar y trasladar.", "critica"),
        RF("RF-SE-SEGUNDA", "Sangrado de segunda mitad", ["sangrado_segunda_mitad", "utero_lenoso"], "Placenta previa o desprendimiento.", "No hacer tacto vaginal. Remisión obstétrica.", "critica"),
    ],
    scales=[SC("obgyn_shock_index", "Índice de choque obstétrico. Opcional."), SC("obgyn_meows", "MEOWS si hay deterioro materno. Opcional.")],
    questions=["¿Cuántas semanas tiene?", "¿Hay dolor, mareo o salida de líquido?", "¿Siente movimientos fetales?", "¿El sangrado es indoloro o con útero duro?"],
    management={
        "now": ["No haga tacto vaginal si el sangrado es de segunda mitad, hasta ver la placenta en ecografía.", "Signos vitales, frecuencia fetal y vía venosa si hay inestabilidad.", "Anti-D en mujer Rh negativa con sangrado, según protocolo."],
        "workup_basic": ["Edad gestacional, PA, FC, movimientos fetales"],
        "workup_lab": ["Hemoglobina, Rh", "Beta-hCG si la edad gestacional es temprana"],
        "workup_imaging": ["Ecografía obstétrica"],
        "refer": ["Todo sangrado del embarazo con dolor, inestabilidad o de segunda mitad se remite."],
        "level1": ["En primer nivel: estabilice, evite el tacto y remita a un centro con ecografía y quirófano."],
        "level4": ["En cuarto nivel: ecografía, reserva de sangre y decisión de manejo expectante, médico o quirúrgico."],
    },
    sources=S("acog193", "acog200", "gpc"),
))

COMPLAINTS.append(C(
    id="dolor_pelvico",
    label="Dolor pélvico",
    synonyms=["dolor pelvico", "dolor pélvico", "dolor en bajo vientre", "dolor hipogastrico", "dolor hipogástrico"],
    differentials=[
        D("epi", "Enfermedad pélvica inflamatoria", "common", 3.0, [("flujo_vaginal", 1.4, "Flujo"), ("flujo_amarillo", 1.2, "Flujo purulento"), ("fiebre", 1.4, "Fiebre"), ("dolor_pelvico", 0.8, "Dolor pélvico"), ("dispareunia", 0.8, "Dispareunia")], [("dolor_subito", 0.6, "El inicio súbito obliga a pensar torsión o ectópico")], "Dolor pélvico con flujo, fiebre o dolor a la movilización cervical.", "Prueba de embarazo, examen y tratamiento de EPI según CDC 2021."),
        D("ecto3", "Embarazo ectópico", "cant_miss", 2.8, [("atraso_menstrual", 1.8, "Atraso"), ("amenorrea", 1.6, "Amenorrea"), ("sangrado_vaginal", 1.4, "Sangrado"), ("sincope", 1.8, "Síncope"), ("hipotension", 2.0, "Hipotensión")], [], "Descartar siempre en edad fértil.", "Prueba de embarazo el mismo día."),
        D("torsion", "Torsión anexial", "cant_miss", 2.6, [("dolor_subito", 2.2, "Inicio súbito"), ("vomito", 1.4, "Vómito"), ("nausea", 1.0, "Náuseas"), ("masa_anexial", 1.6, "Masa anexial"), ("dolor_unilateral", 1.2, "Dolor unilateral")], [], "Dolor súbito con vómito: torsión hasta demostrar lo contrario.", "Ecografía Doppler. Un Doppler presente no excluye torsión. Valoración quirúrgica."),
        D("quiste", "Quiste ovárico roto o hemorrágico", "common", 2.0, [("dolor_subito", 1.0, "Inicio súbito"), ("dolor_unilateral", 1.0, "Dolor de un lado"), ("masa_anexial", 0.8, "Quiste conocido")], [("hipotension", 1.2, "Si hay choque, pensar ruptura con sangrado")], "Dolor de inicio súbito, a menudo a mitad de ciclo.", "Ecografía y prueba de embarazo."),
        D("apend_p", "Apendicitis", "cant_miss", 1.8, [("fid", 2.2, "Dolor en fosa iliaca derecha"), ("fiebre", 1.0, "Fiebre"), ("vomito", 0.8, "Vómito"), ("migracion_fid", 1.4, "Migración del dolor")], [], "Puede presentarse como dolor pélvico.", "Valoración quirúrgica."),
        D("dismen", "Dismenorrea", "common", 2.0, [("dismenorrea_ciclica", 2.4, "Relación con la menstruación"), ("dismenorrea", 2.0, "Dolor menstrual")], [("fiebre", 1.4, "La fiebre aleja una dismenorrea no complicada")], "Dolor cíclico sin signos de alarma.", "Analgesia y seguimiento. Estudiar si no responde o hay dispareunia."),
    ],
    red_flags=[
        RF("RF-DP-ECT", "Dolor pélvico con síncope, atraso o hipotensión", ["sincope", "atraso_menstrual", "amenorrea", "hipotension"], "Posible ectópico roto.", "Prueba de embarazo y remisión.", "critica"),
        RF("RF-DP-TOR", "Dolor pélvico súbito con vómito", ["dolor_subito"], "Posible torsión anexial.", "Ecografía y valoración ginecológica urgente.", "alta"),
    ],
    scales=[],
    questions=["¿Hay atraso menstrual o prueba de embarazo?", "¿El dolor es súbito?", "¿Hay flujo, fiebre o sangrado?", "¿El dolor se va a la fosa iliaca derecha?"],
    management={
        "now": ["Prueba de embarazo y signos vitales.", "Examen abdominal y, si es posible, pélvico.", "Si hay peritonismo o choque, vía venosa y remisión."],
        "workup_basic": ["Prueba de embarazo", "Signos vitales"],
        "workup_lab": ["Hemograma", "Pruebas de ITS si hay flujo"],
        "workup_imaging": ["Ecografía pélvica"],
        "refer": ["Remita ectópico, torsión, peritonitis o inestabilidad."],
        "level1": ["En primer nivel: prueba de embarazo, analgesia y remisión si hay bandera roja."],
        "level4": ["En cuarto nivel: ecografía, laparoscopia si hay sospecha de torsión o ectópico, y antibiótico parenteral si la EPI es grave."],
    },
    sources=S("cdc", "acog193"),
))

# The rest of complaints are appended below by the same script structure.
print("partial definitions", len(COMPLAINTS))
