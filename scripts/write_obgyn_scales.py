#!/usr/bin/env python3
"""Escribe escalas nuevas de Ginecología y Obstetricia. Pendiente de revisión médica."""
from __future__ import annotations

import json
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "modules" / "ginecologia_obstetricia" / "scales"


def dump(name: str, payload: dict) -> None:
    path = OUT / name
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(path)


def yn(id_, label):
    return {"id": id_, "label": label, "type": "boolean", "required": True}


def rule(id_, label, field):
    return {"id": id_, "label": label, "points": 1, "when": {"field": field, "op": "truthy"}}


SCALES = []

# PUQE modificado (Lacasse 2008). Cada ítem 1-5. Total 3-15.
puqe_opts_nausea = [
    ("1", "Nada (1)"),
    ("2", "1 hora o menos (2)"),
    ("3", "2-3 horas (3)"),
    ("4", "4-6 horas (4)"),
    ("5", "Más de 6 horas (5)"),
]
puqe_opts_count = [
    ("1", "Ninguna vez (1)"),
    ("2", "1-2 veces (2)"),
    ("3", "3-4 veces (3)"),
    ("4", "5-6 veces (4)"),
    ("5", "7 o más veces (5)"),
]


def select_points(prefix, field, options):
    rules = []
    for value, label in options:
        rules.append(
            {
                "id": f"{prefix}_{value}",
                "label": label,
                "points": int(value),
                "when": {"field": field, "op": "eq", "value": value},
            }
        )
    return rules


dump(
    "obgyn_puqe.json",
    {
        "id": "obgyn_puqe",
        "name": "PUQE modificado (náuseas y vómito del embarazo)",
        "kind": "sum",
        "citation": "Lacasse A et al. Validity of a modified PUQE scoring index. Am J Obstet Gynecol. 2008;198:71.e1-7. Recomendado por ACOG Practice Bulletin No. 189 (2018, reafirmado 2024).",
        "source_refs": ["G33"],
        "population": "Gestantes con náuseas y vómito, sobre todo en el primer trimestre",
        "inputs": [
            {"id": "nausea_hours", "label": "Horas de náusea en un día promedio", "type": "select", "required": True, "options": [{"value": v, "label": l} for v, l in puqe_opts_nausea]},
            {"id": "vomits", "label": "Episodios de vómito en un día promedio", "type": "select", "required": True, "options": [{"value": v, "label": l} for v, l in puqe_opts_count]},
            {"id": "retching", "label": "Episodios de arcadas sin vómito en un día promedio", "type": "select", "required": True, "options": [{"value": v, "label": l} for v, l in puqe_opts_count]},
        ],
        "rules": select_points("n", "nausea_hours", puqe_opts_nausea)
        + select_points("v", "vomits", puqe_opts_count)
        + select_points("r", "retching", puqe_opts_count),
        "bands": [
            {"min": 3, "max": 6, "severity": "low", "interpretation": "PUQE ≤ 6: náuseas y vómito leves.", "action": "Medidas dietéticas, piridoxina con o sin doxilamina si hay síntomas, y control prenatal."},
            {"min": 7, "max": 12, "severity": "moderate", "interpretation": "PUQE 7-12: náuseas y vómito moderados.", "action": "Antiemético de primera línea, hidratación oral y reevaluación. Buscar pérdida de peso y cetonuria."},
            {"min": 13, "max": 15, "severity": "high", "interpretation": "PUQE ≥ 13: náuseas y vómito graves.", "action": "Valorar hiperémesis: hidratación, tiamina antes de dextrosa si el vómito es prolongado, y remisión si no tolera la vía oral."},
        ],
        "notes": "El PUQE-24 usa los mismos cortes referidos a las últimas 24 horas (Ebrahimi 2009). No sustituye la búsqueda de otra causa de vómito.",
    },
)

dump(
    "obgyn_amsel.json",
    {
        "id": "obgyn_amsel",
        "name": "Criterios de Amsel (vaginosis bacteriana)",
        "kind": "sum",
        "citation": "Amsel R et al. Am J Med. 1983;74:14-22. Criterio clínico adoptado por CDC STI Treatment Guidelines 2021: al menos 3 de 4.",
        "source_refs": ["G40", "G21"],
        "population": "Mujeres con flujo vaginal en quienes se sospecha vaginosis bacteriana",
        "inputs": [
            yn("discharge", "Flujo homogéneo, fino, que cubre las paredes vaginales"),
            yn("ph", "pH vaginal > 4.5"),
            yn("whiff", "Olor a aminas con KOH al 10 % (prueba de aminas)"),
            yn("clue", "Células guía en el extendido en fresco"),
        ],
        "rules": [
            rule("amsel_discharge", "Flujo característico", "discharge"),
            rule("amsel_ph", "pH > 4.5", "ph"),
            rule("amsel_whiff", "Prueba de aminas positiva", "whiff"),
            rule("amsel_clue", "Células guía", "clue"),
        ],
        "bands": [
            {"min": 0, "max": 2, "severity": "low", "interpretation": "Menos de 3 criterios de Amsel: no cumple definición clínica de vaginosis bacteriana.", "action": "Buscar candidiasis, tricomoniasis, cervicitis u otra causa de flujo."},
            {"min": 3, "max": 4, "severity": "moderate", "interpretation": "3 o 4 criterios de Amsel: vaginosis bacteriana.", "action": "Si hay síntomas: metronidazol 500 mg VO cada 12 horas por 7 días, o esquema vaginal según CDC 2021. En embarazo tratar si hay síntomas; evitar tinidazol."},
        ],
        "notes": "La tinción de Gram con puntaje de Nugent es el estándar de laboratorio. No cultivar Gardnerella de rutina.",
    },
)

dump(
    "obgyn_apgar.json",
    {
        "id": "obgyn_apgar",
        "name": "Puntaje de Apgar",
        "kind": "sum",
        "citation": "Apgar V. Curr Res Anesth Analg. 1953;32:260-267. Evaluación al minuto y a los 5 minutos; no se usa solo para decidir reanimación (AAP/ACOG).",
        "source_refs": ["G51"],
        "population": "Recién nacido, al minuto y a los 5 minutos de vida",
        "inputs": [
            {"id": "appearance", "label": "Color (0 pálido/cianótico, 1 cuerpo rosado y extremidades cianóticas, 2 rosado)", "type": "select", "required": True, "options": [{"value": "0", "label": "0"}, {"value": "1", "label": "1"}, {"value": "2", "label": "2"}]},
            {"id": "pulse", "label": "Frecuencia cardíaca (0 ausente, 1 < 100, 2 ≥ 100)", "type": "select", "required": True, "options": [{"value": "0", "label": "0"}, {"value": "1", "label": "1"}, {"value": "2", "label": "2"}]},
            {"id": "grimace", "label": "Irritabilidad refleja (0 nula, 1 mueca, 2 llanto o tos)", "type": "select", "required": True, "options": [{"value": "0", "label": "0"}, {"value": "1", "label": "1"}, {"value": "2", "label": "2"}]},
            {"id": "activity", "label": "Tono (0 flácido, 1 flexión leve, 2 movimiento activo)", "type": "select", "required": True, "options": [{"value": "0", "label": "0"}, {"value": "1", "label": "1"}, {"value": "2", "label": "2"}]},
            {"id": "respiration", "label": "Respiración (0 ausente, 1 lenta o irregular, 2 llanto fuerte)", "type": "select", "required": True, "options": [{"value": "0", "label": "0"}, {"value": "1", "label": "1"}, {"value": "2", "label": "2"}]},
        ],
        "rules": [
            {"id": "ap_a1", "label": "Color 1", "points": 1, "when": {"field": "appearance", "op": "eq", "value": "1"}},
            {"id": "ap_a2", "label": "Color 2", "points": 2, "when": {"field": "appearance", "op": "eq", "value": "2"}},
            {"id": "ap_p1", "label": "Pulso 1", "points": 1, "when": {"field": "pulse", "op": "eq", "value": "1"}},
            {"id": "ap_p2", "label": "Pulso 2", "points": 2, "when": {"field": "pulse", "op": "eq", "value": "2"}},
            {"id": "ap_g1", "label": "Reflejos 1", "points": 1, "when": {"field": "grimace", "op": "eq", "value": "1"}},
            {"id": "ap_g2", "label": "Reflejos 2", "points": 2, "when": {"field": "grimace", "op": "eq", "value": "2"}},
            {"id": "ap_t1", "label": "Tono 1", "points": 1, "when": {"field": "activity", "op": "eq", "value": "1"}},
            {"id": "ap_t2", "label": "Tono 2", "points": 2, "when": {"field": "activity", "op": "eq", "value": "2"}},
            {"id": "ap_r1", "label": "Respiración 1", "points": 1, "when": {"field": "respiration", "op": "eq", "value": "1"}},
            {"id": "ap_r2", "label": "Respiración 2", "points": 2, "when": {"field": "respiration", "op": "eq", "value": "2"}},
        ],
        "bands": [
            {"min": 0, "max": 3, "severity": "critical", "interpretation": "Apgar 0-3: depresión grave. La reanimación no se espera al minuto.", "action": "Iniciar reanimación neonatal de inmediato y pedir ayuda."},
            {"min": 4, "max": 6, "severity": "high", "interpretation": "Apgar 4-6: depresión moderada.", "action": "Continuar estabilización, oxígeno o ventilación según necesidad, y reevaluar."},
            {"min": 7, "max": 10, "severity": "low", "interpretation": "Apgar 7-10: buena adaptación.", "action": "Cuidado neonatal de rutina y contacto piel a piel si la madre y el recién nacido están estables."},
        ],
        "notes": "Un Apgar bajo no diagnostica asfixia por sí solo. Registrar el puntaje al minuto y a los 5 minutos.",
    },
)

dump(
    "obgyn_hellp.json",
    {
        "id": "obgyn_hellp",
        "name": "Criterios de Tennessee para síndrome HELLP",
        "kind": "sum",
        "citation": "Sibai BM. The HELLP syndrome: much ado about nothing? Am J Obstet Gynecol. 1990;162:311-316. Criterios de Tennessee: hemólisis, enzimas hepáticas elevadas y plaquetas bajas.",
        "source_refs": ["G01", "G27"],
        "population": "Gestante o puérpera con sospecha de preeclampsia o HELLP",
        "inputs": [
            yn("hemolysis", "Hemólisis: LDH ≥ 600 UI/L, bilirrubina ≥ 1.2 mg/dL o frotis anormal"),
            yn("elevated_liver", "AST o ALT ≥ 70 UI/L"),
            yn("low_platelets", "Plaquetas < 100.000/μL"),
        ],
        "rules": [
            rule("hellp_h", "Hemólisis", "hemolysis"),
            rule("hellp_el", "Enzimas hepáticas elevadas", "elevated_liver"),
            rule("hellp_lp", "Plaquetas bajas", "low_platelets"),
        ],
        "bands": [
            {"min": 0, "max": 2, "severity": "moderate", "interpretation": "HELLP incompleto (1 o 2 criterios de Tennessee). No descarta enfermedad grave.", "action": "Repetir laboratorios, vigilar y manejar como preeclampsia con criterios de severidad si el cuadro clínico lo indica."},
            {"min": 3, "max": 3, "severity": "critical", "interpretation": "HELLP completo: los 3 criterios de Tennessee.", "action": "Hospitalizar, sulfato de magnesio, estabilizar y planear la terminación del embarazo en un nivel con capacidad obstétrica y hematológica."},
        ],
        "notes": "Los cortes de laboratorio pueden variar según el método local. Mississippi clasifica por plaquetas y no reemplaza Tennessee.",
    },
)

dump(
    "obgyn_iadpsg.json",
    {
        "id": "obgyn_iadpsg",
        "name": "PTOG 75 g: diagnóstico de diabetes gestacional (IADPSG / GPC Colombia)",
        "kind": "sum",
        "citation": "IADPSG consensus. Diabetes Care. 2010;33:676-682. Adoptado por la GPC MinSalud Colombia 2013: un solo valor alterado diagnostica diabetes gestacional. Ayuno ≥ 92, 1 h ≥ 180, 2 h ≥ 153 mg/dL.",
        "source_refs": ["G07", "G10"],
        "population": "Gestante con prueba de tolerancia oral a la glucosa de 75 g",
        "inputs": [
            {"id": "fasting", "label": "Glucemia en ayunas (mg/dL)", "type": "number", "required": True},
            {"id": "hour1", "label": "Glucemia a la hora (mg/dL)", "type": "number", "required": True},
            {"id": "hour2", "label": "Glucemia a las 2 horas (mg/dL)", "type": "number", "required": True},
        ],
        "rules": [
            {"id": "gdm_f", "label": "Ayunas ≥ 92 mg/dL", "points": 1, "when": {"field": "fasting", "op": "gte", "value": 92}},
            {"id": "gdm_1", "label": "1 hora ≥ 180 mg/dL", "points": 1, "when": {"field": "hour1", "op": "gte", "value": 180}},
            {"id": "gdm_2", "label": "2 horas ≥ 153 mg/dL", "points": 1, "when": {"field": "hour2", "op": "gte", "value": 153}},
        ],
        "bands": [
            {"min": 0, "max": 0, "severity": "low", "interpretation": "Ningún valor alcanza el umbral IADPSG.", "action": "Continuar control prenatal. Repetir según riesgo y protocolo local si la prueba fue temprana."},
            {"min": 1, "max": 3, "severity": "moderate", "interpretation": "Diabetes gestacional: al menos un valor de la PTOG de 75 g está alterado.", "action": "Terapia nutricional, automonitoreo y actividad física. Insulina si no se alcanzan metas. ACOG PB 190 también acepta el enfoque de dos pasos; en Colombia la GPC usa un paso."},
        ],
        "notes": "Metas de tratamiento habituales (ACOG PB 190): ayuno < 95 mg/dL, 1 h posprandial < 140 o 2 h < 120 mg/dL. Reclasificar con PTOG 75 g entre 4 y 12 semanas posparto.",
    },
)

# Ferriman-Gallwey modificado: 9 áreas, cada una 0-4.
fg_areas = [
    ("lip", "Labio superior"),
    ("chin", "Mentón"),
    ("chest", "Pecho"),
    ("upper_abd", "Abdomen superior"),
    ("lower_abd", "Abdomen inferior"),
    ("arms", "Brazos"),
    ("thighs", "Muslos"),
    ("upper_back", "Espalda superior"),
    ("lower_back", "Espalda inferior / lumbar"),
]
fg_inputs = []
fg_rules = []
for key, label in fg_areas:
    fg_inputs.append(
        {
            "id": key,
            "label": f"{label} (0 a 4)",
            "type": "select",
            "required": True,
            "options": [{"value": str(n), "label": str(n)} for n in range(5)],
        }
    )
    for n in range(1, 5):
        fg_rules.append({"id": f"fg_{key}_{n}", "label": f"{label} {n}", "points": n, "when": {"field": key, "op": "eq", "value": str(n)}})

dump(
    "obgyn_ferriman.json",
    {
        "id": "obgyn_ferriman",
        "name": "Ferriman-Gallwey modificado (hirsutismo, 9 áreas)",
        "kind": "sum",
        "citation": "Ferriman D, Gallwey JD. J Clin Endocrinol Metab. 1961;21:1440-1447. Versión modificada de 9 áreas. La guía internacional de SOP 2023 usa un corte ≥ 4-6 según la población; el corte clásico ≥ 8 se desarrolló en mujeres blancas.",
        "source_refs": ["G19"],
        "population": "Mujeres con sospecha de hiperandrogenismo clínico",
        "inputs": fg_inputs,
        "rules": fg_rules,
        "bands": [
            {"min": 0, "max": 3, "severity": "low", "interpretation": "Puntaje bajo: hirsutismo poco probable con el corte poblacional más usado.", "action": "Correlacionar con ciclos, acné y androgenización. El corte depende de la población."},
            {"min": 4, "max": 7, "severity": "moderate", "interpretation": "Puntaje 4-7: puede ser hirsutismo según el corte étnico (guía SOP 2023: a menudo ≥ 4-6).", "action": "Si hay oligomenorrea o sospecha de SOP, completar estudio. Descartar inicio súbito o virilización."},
            {"min": 8, "max": 36, "severity": "high", "interpretation": "Puntaje ≥ 8: hirsutismo por el corte clásico de Ferriman-Gallwey.", "action": "Estudiar hiperandrogenismo. Inicio rápido, voz grave o clitoromegalia obligan a descartar tumor productor de andrógenos."},
        ],
        "notes": "La guía internacional de SOP 2023 advierte que el corte de 8 no aplica igual en todas las poblaciones. Pendiente de revisión médica.",
    },
)

dump(
    "obgyn_rotterdam.json",
    {
        "id": "obgyn_rotterdam",
        "name": "Criterios de Rotterdam (síndrome de ovario poliquístico)",
        "kind": "sum",
        "citation": "Rotterdam ESHRE/ASRM 2004. Confirmados por la guía internacional de SOP 2023: se requieren 2 de 3 criterios, excluyendo otras causas.",
        "source_refs": ["G19"],
        "population": "Mujeres con sospecha de síndrome de ovario poliquístico",
        "inputs": [
            yn("oligo", "Oligoovulación o anovulación"),
            yn("hyperandrogen", "Hiperandrogenismo clínico o bioquímico"),
            yn("pcom", "Morfología de ovario poliquístico en ecografía, o AMH como alternativa en adultas según guía 2023"),
        ],
        "rules": [
            rule("rot_o", "Disfunción ovulatoria", "oligo"),
            rule("rot_h", "Hiperandrogenismo", "hyperandrogen"),
            rule("rot_p", "Ovarios poliquísticos o AMH", "pcom"),
        ],
        "bands": [
            {"min": 0, "max": 1, "severity": "low", "interpretation": "Menos de 2 criterios: no cumple Rotterdam.", "action": "Buscar otra causa de irregularidad menstrual o hiperandrogenismo."},
            {"min": 2, "max": 3, "severity": "moderate", "interpretation": "2 o 3 criterios: compatible con SOP si se excluyeron otras causas (tiroides, prolactina, hiperplasia suprarrenal no clásica).", "action": "Tamizar diabetes, riesgo cardiovascular y salud mental. Anticoncepción o progestágeno cíclico si no busca embarazo; metformina según guía 2023."},
        ],
        "notes": "En adolescentes el diagnóstico es más estricto: la guía 2023 pide hiperandrogenismo y disfunción ovulatoria, y no usa ecografía ni AMH de rutina.",
    },
)

vte_items = [
    ("prev_vte", "TEV previo, excepto un evento único por cirugía mayor", 4),
    ("prev_vte_surgery", "TEV previo provocado solo por cirugía mayor", 3),
    ("high_thrombophilia", "Trombofilia de alto riesgo", 3),
    ("comorbidity", "Comorbilidad médica (cáncer, falla cardíaca, LES activo, EII, síndrome nefrótico, anemia falciforme, uso de drogas IV)", 3),
    ("family_vte", "Familiar de primer grado con TEV no provocado o asociado a estrógeno", 1),
    ("low_thrombophilia", "Trombofilia de bajo riesgo sin TEV", 1),
    ("age_35", "Edad mayor de 35 años", 1),
    ("bmi_30", "IMC 30-39", 1),
    ("bmi_40", "IMC 40-49", 2),
    ("bmi_50", "IMC ≥ 50", 4),
    ("parity_3", "Paridad ≥ 3", 1),
    ("smoker", "Tabaquismo", 1),
    ("varicose", "Várices gruesas", 1),
    ("preeclampsia", "Preeclampsia en el embarazo actual", 1),
    ("multiple", "Embarazo múltiple", 1),
]
dump(
    "obgyn_vte_rcog.json",
    {
        "id": "obgyn_vte_rcog",
        "name": "Riesgo de TEV antenatal (RCOG Green-top 37a)",
        "kind": "sum",
        "citation": "RCOG Green-top Guideline No. 37a, 2015, enmienda 2023. Declaración interina de septiembre de 2026: IMC ≥ 50 puntúa 4. Puntaje ≥ 4: considerar HBPM desde el primer trimestre. Puntaje 3: considerar desde la semana 28.",
        "source_refs": ["G46"],
        "population": "Gestantes en valoración de riesgo de tromboembolismo venoso",
        "inputs": [yn(key, label) for key, label, _pts in vte_items],
        "rules": [{"id": f"vte_{key}", "label": label, "points": pts, "when": {"field": key, "op": "truthy"}} for key, label, pts in vte_items],
        "bands": [
            {"min": 0, "max": 2, "severity": "low", "interpretation": "Puntaje antenatal ≤ 2: no alcanza el umbral de tromboprofilaxis de la guía.", "action": "Reevaluar si hay ingreso, inmovilidad u otro factor nuevo."},
            {"min": 3, "max": 3, "severity": "moderate", "interpretation": "Puntaje antenatal 3: considerar HBPM desde la semana 28.", "action": "Confirmar ausencia de contraindicación de anticoagulación y planear profilaxis posparto."},
            {"min": 4, "max": 30, "severity": "high", "interpretation": "Puntaje antenatal ≥ 4: considerar HBPM desde el primer trimestre.", "action": "Remitir o iniciar profilaxis según disponibilidad de HBPM y riesgo de sangrado. Reevaluar en el parto y el puerperio."},
        ],
        "notes": "No marcar a la vez IMC 30-39, 40-49 y ≥ 50. La guía completa incluye más factores intraparto y posparto. La declaración de 2026 es interina.",
    },
)

dump(
    "obgyn_naegele.json",
    {
        "id": "obgyn_naegele",
        "name": "Edad gestacional por regla de Naegele",
        "kind": "formula",
        "formula": "obgyn_naegele",
        "citation": "Regla de Naegele: fecha probable de parto = FUM + 7 días − 3 meses + 1 año. ACOG Committee Opinion No. 700 (2017): la ecografía del primer trimestre es el método más preciso para datar el embarazo.",
        "source_refs": ["G06", "G08"],
        "population": "Gestante con FUM conocida",
        "inputs": [
            {"id": "fum", "label": "Fecha de última menstruación (AAAA-MM-DD)", "type": "text", "required": True},
            {"id": "fecha_consulta", "label": "Fecha de consulta (AAAA-MM-DD)", "type": "text", "required": True},
        ],
        "bands": [
            {"min": 0, "max": 97, "severity": "low", "interpretation": "Menos de 14 semanas: primer trimestre.", "action": "Confirmar con ecografía si la FUM es incierta o hay discordancia."},
            {"min": 98, "max": 195, "severity": "low", "interpretation": "14 a 27 semanas: segundo trimestre.", "action": "Usar la edad ya confirmada para tamizajes y remisiones."},
            {"min": 196, "max": 320, "severity": "moderate", "interpretation": "28 semanas o más: tercer trimestre.", "action": "Vigilar movimientos fetales, presión arterial y signos de trabajo de parto."},
        ],
        "notes": "El resultado se expresa en días desde la FUM. No usar si la FUM es incierta.",
    },
)

dump(
    "obgyn_iota.json",
    {
        "id": "obgyn_iota",
        "name": "Reglas simples IOTA para masa anexial",
        "kind": "formula",
        "formula": "obgyn_iota_simple",
        "citation": "Timmerman D et al. Simple ultrasound-based rules for the diagnosis of ovarian cancer. Ultrasound Obstet Gynecol. 2008;31:681-690. IOTA group.",
        "source_refs": ["G16", "G17"],
        "population": "Mujer con masa anexial estudiada con ecografía",
        "inputs": [
            yn("b1", "B1: lesión unilocular"),
            yn("b2", "B2: componente sólido < 7 mm"),
            yn("b3", "B3: sombra acústica"),
            yn("b4", "B4: tumor multilocular de paredes lisas < 100 mm"),
            yn("b5", "B5: sin flujo Doppler"),
            yn("m1", "M1: tumor sólido irregular"),
            yn("m2", "M2: ascitis"),
            yn("m3", "M3: al menos 4 estructuras papilares"),
            yn("m4", "M4: tumor multilocular sólido irregular ≥ 100 mm"),
            yn("m5", "M5: flujo Doppler muy intenso"),
        ],
        "bands": [
            {"id": "benigna", "severity": "low", "interpretation": "Solo reglas B: masa probablemente benigna.", "action": "Seguimiento o manejo conservador según tamaño, síntomas y estado menopáusico."},
            {"id": "maligna", "severity": "high", "interpretation": "Solo reglas M: masa probablemente maligna.", "action": "Remitir a ginecología oncológica. No asumir benignidad."},
            {"id": "no_concluyente", "severity": "moderate", "interpretation": "Reglas mixtas o ninguna regla: resultado no concluyente.", "action": "Ecografía experta, marcadores según contexto y remisión si persiste la duda."},
        ],
        "notes": "Las reglas simples no reemplazan el juicio de un ecografista experto. RMI 1 sigue disponible para masa posmenopáusica.",
    },
)
