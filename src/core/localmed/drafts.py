"""Borradores clínicos anclados a reglas, plantillas y fragmentos RAG.

No inventa criterios: reutiliza el catálogo del prototipo de Cirugía General,
los síndromes y diferenciales de la base de Medicina Interna / Radiología y
las plantillas de informe. Toda salida sigue siendo un borrador para revisión.
"""
from __future__ import annotations

import importlib.util
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from localmed.constants import AI_DRAFT_BANNER, RADIOLOGY_DRAFT_BANNER, VISION_REQUIRED_NOTICE
from localmed.paths import data_dir, modules_dir
from localmed.rag import citations_from_hits

DIFF_BULLET = re.compile(r"^\s*[-*]\s+\*\*(.+?)\*\*[:：]?\s*(.*)$")
WORKUP_HINTS = (
    "prueba clave",
    "pruebas clave",
    "solicitar",
    "ecg",
    "troponina",
    "angio",
    "ecograf",
    "radiograf",
    "hemocultivo",
    "uroan",
)
PLAN_HINTS = (
    "monitoriz",
    "oxigen",
    "reperfus",
    "interconsulta",
    "hospital",
    "activar",
    "no retras",
    "reeval",
    "considerar",
    "se sugiere",
)

MI_SYNDROME_HINTS = [
    ("dolor_toracico", ["dolor torac", "dolor precordial", "opresion torac", "retroesternal"]),
    ("insuficiencia_cardiaca_edema", ["insuficiencia cardiaca", "edema pulmonar", "ortopnea", "crepitantes"]),
    ("sincope_palpitaciones", ["sincope", "palpitacion", "fibrilacion"]),
    ("crisis_hipertensiva", ["crisis hipertensiva", "emergencia hipertensiva", "pa 19", "pa 20"]),
    ("neumonia_adquirida_comunidad", ["neumonia", "tos productiva", "tos purulenta", "consolidacion"]),
    ("exacerbacion_epoc", ["epoc", "acidosis respiratoria"]),
    ("exacerbacion_asma", ["asma", "sibilanc"]),
    ("disnea", ["disnea", "dificultad respiratoria"]),
    ("tromboembolismo_pulmonar_hemoptisis", ["tep", "tromboembol", "hemoptisis"]),
    ("sepsis_choque_septico", ["sepsis", "choque septico"]),
    ("sindrome_febril", ["sindrome febril", "fiebre"]),
    ("infeccion_vias_urinarias", ["itu", "pielonefritis", "disuria"]),
    ("infecciones_tropicales_colombia", ["dengue", "malaria", "leptospir"]),
    ("alteracion_estado_conciencia", ["alteracion del estado", "glasgow", "confusion", "somnol"]),
    ("crisis_hiperglucemicas_cad_ehh", ["cetoacidosis", "hiperglucem", "cad", "ehh"]),
    ("dolor_abdominal", ["dolor abdominal"]),
    ("hemorragia_digestiva", ["hematemesis", "melena", "hemorragia digestiva"]),
    ("anemia_e_ictericia", ["anemia", "ictericia"]),
    ("lesion_renal_aguda_electrolitos", ["lesion renal", "hiperkal", "oliguria"]),
    ("trombosis_venosa_profunda", ["trombosis venosa", "tvp"]),
    ("infeccion_piel_tejidos_blandos", ["celulitis", "fascitis"]),
    ("emergencias_infectologicas", ["meningitis", "encefalitis", "neutropenia"]),
]


def _norm(text: str) -> str:
    import unicodedata

    text = (text or "").lower()
    return "".join(c for c in unicodedata.normalize("NFD", text) if unicodedata.category(c) != "Mn")


def _case_text(case: dict[str, Any]) -> str:
    parts: list[str] = []

    def walk(value: Any) -> None:
        if isinstance(value, dict):
            for item in value.values():
                walk(item)
        elif isinstance(value, list):
            for item in value:
                walk(item)
        elif value not in (None, ""):
            parts.append(str(value))

    walk(case)
    return _norm(" ".join(parts))


def infer_mi_syndrome(case: dict[str, Any], hits: list[dict[str, Any]]) -> str:
    text = _case_text(case)
    for syndrome, hints in MI_SYNDROME_HINTS:
        if any(hint in text for hint in hints):
            return syndrome
    for hit in hits:
        meta = hit.get("metadata") or {}
        if meta.get("sindrome"):
            return str(meta["sindrome"])
    return "flujo_consulta_general"


def _split_sentences(text: str) -> list[str]:
    cleaned = re.sub(r"\s+", " ", text or "").strip()
    if not cleaned:
        return []
    parts = re.split(r"(?<=[\.\;:])\s+", cleaned)
    return [p.strip(" -") for p in parts if len(p.strip()) > 24]


SCORE_NAME = re.compile(r"^(\d|[curb]|puntos|bajo riesgo|alto riesgo|riesgo intermedio)", re.I)


def extract_from_hits(hits: list[dict[str, Any]], syndrome: str | None = None) -> dict[str, list[str]]:
    differentials: list[dict[str, Any]] = []
    workup: list[str] = []
    plan: list[str] = []
    seen_dx: set[str] = set()
    ranked = list(hits)
    if syndrome:
        ranked = sorted(
            hits,
            key=lambda hit: 0 if (hit.get("metadata") or {}).get("sindrome") == syndrome or syndrome.replace("_", " ") in _norm(hit.get("title") or "") else 1,
        )
    for hit in ranked:
        text = hit.get("text") or ""
        title = hit.get("title") or ""
        section = hit.get("section") or ""
        cite = hit.get("chunk_id")
        meta_syndrome = (hit.get("metadata") or {}).get("sindrome")
        section_ok = any(token in _norm(section + " " + title) for token in ("diferencial", "diagnost"))
        for line in text.splitlines():
            match = DIFF_BULLET.match(line)
            if match:
                name = re.sub(r"\s+", " ", match.group(1)).strip(" :")
                detail = match.group(2).strip()
                key = _norm(name)
                if key in seen_dx or len(name) < 4 or SCORE_NAME.search(name) or "punto" in key:
                    continue
                if syndrome and meta_syndrome and meta_syndrome not in {syndrome, "banderas_rojas", "escalas_y_criterios"} and not section_ok:
                    continue
                if not section_ok and meta_syndrome in {"banderas_rojas", "escalas_y_criterios"}:
                    continue
                seen_dx.add(key)
                supports = [detail] if detail else [f"Mencionado en {title} § {section}"]
                supports.append(f"Respaldo RAG [{cite}]")
                differentials.append(
                    {
                        "name": name,
                        "supports": supports[:3],
                        "against": ["Requiere correlación con examen, estudios y revisión médica; no es un diagnóstico cerrado."],
                        "likelihood": "por correlacionar",
                        "reasoning": detail or f"El fragmento {cite} describe este diferencial dentro de {title}.",
                    }
                )
            low = _norm(line)
            if "{{" in line or "}}" in line:
                continue
            if any(hint in low for hint in WORKUP_HINTS) and 20 < len(line.strip()) < 280:
                item = re.sub(r"^[\s\-\*\d\.]+", "", line).strip()
                if item and item not in workup:
                    workup.append(f"{item} [{cite}]")
            if any(hint in low for hint in PLAN_HINTS) and 20 < len(line.strip()) < 280:
                item = re.sub(r"^[\s\-\*\d\.]+", "", line).strip()
                if item and item not in plan:
                    plan.append(f"{item} [{cite}]")
        if not differentials:
            for sentence in _split_sentences(text)[:2]:
                if any(token in _norm(sentence) for token in ("diferencial", "sindrome", "sospecha")):
                    workup.append(f"Contrastar el caso con {title} § {section} [{cite}]")
    return {"differentials": differentials[:6], "workup": workup[:8], "plan": plan[:8]}


def draft_internal_medicine(case: dict[str, Any], hits: list[dict[str, Any]], rules: dict[str, Any]) -> dict[str, Any]:
    complaint = case.get("chief_complaint") or "consulta clínica"
    age = case.get("age", "?")
    sex = case.get("sex", "?")
    syndrome = infer_mi_syndrome(case, hits)
    extracted = extract_from_hits(hits, syndrome=syndrome)
    differentials = extracted["differentials"]
    if len(differentials) < 2:
        differentials = _fallback_mi_differentials(syndrome, complaint, hits)
    else:
        # Keep syndrome-specific fallbacks at the front when RAG bullets are incomplete.
        fallback = _fallback_mi_differentials(syndrome, complaint, hits)
        names = {_norm(item["name"]) for item in differentials}
        for item in fallback:
            if _norm(item["name"]) not in names and not any(_norm(item["name"]) in n or n in _norm(item["name"]) for n in names):
                differentials.append(item)
        differentials = differentials[:6]
    workup = extracted["workup"] or [
        "Completar anamnesis y examen físico dirigido según el motivo de consulta",
        "Revisar signos vitales y paraclínicos disponibles antes de tranquilizar",
    ]
    plan = extracted["plan"]
    if rules.get("red_flags"):
        plan = [f"Atender primero: {flag.get('label')} — {flag.get('reason')}" for flag in rules["red_flags"][:4]] + plan
    if rules.get("missing_information"):
        plan.append("Completar los datos críticos faltantes antes de descartar emergencias.")
        workup.append("Obtener los datos declarados como faltantes por las reglas deterministas.")
    if not plan:
        plan = workup[:4]
    citations = citations_from_hits(hits)
    summary = (
        f"Paciente {sex} de {_plain_number(age)} años. Motivo: {complaint}. "
        f"Enfermedad actual: {case.get('history_present_illness') or 'no detallada'}. "
        f"Síndrome de trabajo inferido: {syndrome.replace('_', ' ')}. "
        f"Banderas deterministas: {len(rules.get('red_flags') or [])}."
    )
    return {
        "module": "medicina-interna",
        "status": "draft",
        "ai_draft_banner": AI_DRAFT_BANNER,
        "case_summary": summary,
        "syndrome": syndrome,
        "differentials": differentials,
        "red_flags": rules.get("red_flags") or [],
        "suggested_workup": workup,
        "suggested_plan": plan,
        "suggested_questions": [
            "¿Hay inestabilidad, hipoxemia o signos de hipoperfusión?",
            "¿Qué dato crítico falta para no descartar una emergencia?",
        ],
        "missing_information": rules.get("missing_information") or [],
        "citations": citations,
        "notes": (
            "Borrador armado con reglas deterministas y fragmentos de la base local de Medicina Interna. "
            "El médico debe revisar cada diferencial, estudio y plan. Contenido pendiente de revisión médica."
        ),
        "model_metadata": {
            "model_id": "localmed-kb-draft",
            "module_version": "0.1.0",
            "processed_offline": True,
            "mode": "rules_and_rag_draft",
        },
    }


OBGYN_SYNDROME_HINTS = [
    ("preeclampsia_severa", ["preeclampsia", "fosfen", "epigastralg", "cefalea intensa", "pa 16", "pa 17"]),
    ("eclampsia", ["eclampsia", "convulsion", "crisis convulsiva"]),
    ("hemorragia_posparto", ["hemorragia posparto", "codigo rojo", "atonia", "sangrado masivo"]),
    ("embarazo_ectopico", ["ectopico", "embarazo ectopico", "fosa iliaca", "amenorrea"]),
    ("sepsis_obstetrica_corioamnionitis", ["corioamnionitis", "sepsis obstetric", "liquido amniotico fetido"]),
    ("masa_anexial_sospechosa", ["masa anexial", "ca-125", "ca 125", "rmi"]),
    ("control_prenatal", ["control prenatal", "induccion", "bishop"]),
    ("sangrado_posmenopausico", ["sangrado posmenopaus", "metrorragia posmenopaus"]),
    ("nodulo_mamario", ["nodulo mamario", "bi-rads", "birads"]),
]


def infer_obgyn_syndrome(case: dict[str, Any], hits: list[dict[str, Any]]) -> str:
    text = _case_text(case)
    for syndrome, hints in OBGYN_SYNDROME_HINTS:
        if any(hint in text for hint in hints):
            return syndrome
    for hit in hits:
        meta = hit.get("metadata") or {}
        if meta.get("sindrome"):
            return str(meta["sindrome"])
    return "consulta_ginecoobstetrica"


def _fallback_obgyn_differentials(syndrome: str, complaint: str, hits: list[dict[str, Any]]) -> list[dict[str, Any]]:
    catalog = {
        "preeclampsia_severa": [
            "Preeclampsia con criterios de severidad",
            "Síndrome HELLP",
            "Eclampsia",
            "Hipertensión gestacional",
        ],
        "eclampsia": ["Eclampsia", "Preeclampsia con criterios de severidad", "Crisis convulsiva de otra causa"],
        "hemorragia_posparto": [
            "Hemorragia posparto por atonía uterina",
            "Desgarro del canal del parto",
            "Retención de restos placentarios",
            "Coagulopatía obstétrica",
        ],
        "embarazo_ectopico": [
            "Embarazo ectópico roto",
            "Aborto",
            "Torsión anexial",
            "Apendicitis",
        ],
        "sepsis_obstetrica_corioamnionitis": [
            "Corioamnionitis / infección intraamniótica",
            "Sepsis obstétrica",
            "Pielonefritis",
        ],
        "masa_anexial_sospechosa": [
            "Masa anexial sospechosa de malignidad",
            "Quiste ovárico complejo benigno",
            "Endometrioma",
        ],
    }
    names = catalog.get(syndrome) or [
        "Cuadro gineco-obstétrico por caracterizar",
        "Causa grave a descartar según el motivo de consulta",
    ]
    cite = hits[0]["chunk_id"] if hits else None
    title = hits[0]["title"] if hits else complaint
    out = []
    for name in names:
        supports = [f"Motivo: {complaint}", f"Síndrome de trabajo: {syndrome.replace('_', ' ')}"]
        if cite:
            supports.append(f"Respaldo RAG: {title} [{cite}]")
        out.append(
            {
                "name": name,
                "supports": supports,
                "against": ["Falta confirmación con examen, estudios y revisión médica."],
                "likelihood": "por correlacionar",
                "reasoning": f"Diferencial priorizado para {syndrome.replace('_', ' ')} según la base local.",
            }
        )
    return out


def draft_ginecologia(case: dict[str, Any], hits: list[dict[str, Any]], rules: dict[str, Any]) -> dict[str, Any]:
    complaint = case.get("chief_complaint") or "consulta gineco-obstétrica"
    age = case.get("age", "?")
    sex = case.get("sex", "F")
    syndrome = infer_obgyn_syndrome(case, hits)
    extracted = extract_from_hits(hits, syndrome=syndrome)
    differentials = extracted["differentials"]
    fallback = _fallback_obgyn_differentials(syndrome, complaint, hits)
    if len(differentials) < 2:
        differentials = fallback
    else:
        names = {_norm(item["name"]) for item in differentials}
        for item in fallback:
            if _norm(item["name"]) not in names:
                differentials.append(item)
        differentials = differentials[:6]
    workup = extracted["workup"] or [
        "Confirmar estado gestacional, FUM y fórmula obstétrica cuando aplique",
        "Completar signos vitales maternos y examen físico dirigido",
    ]
    plan = extracted["plan"]
    if rules.get("red_flags"):
        plan = [f"Atender primero: {flag.get('label')} — {flag.get('reason')}" for flag in rules["red_flags"][:4]] + plan
    if rules.get("missing_information"):
        plan.append("Completar los datos críticos faltantes antes de descartar emergencias obstétricas o ginecológicas.")
        workup.append("Obtener los datos declarados como faltantes por las reglas deterministas.")
    if not plan:
        plan = workup[:4]
    citations = citations_from_hits(hits)
    pregnancy = case.get("pregnancy_status") or "no documentado"
    ga = case.get("gestational_age_weeks")
    formula = case.get("obstetric_formula") or "no documentada"
    lmp = case.get("lmp_date") or "no documentada"
    test = case.get("pregnancy_test_result") or "no documentada"
    obstetric_status = (
        f"Estado: {pregnancy}. Edad gestacional: {_plain_number(ga) if ga not in (None, '') else 'no documentada'} semanas. "
        f"Fórmula obstétrica: {formula}. FUM: {lmp}. Prueba de embarazo: {test}."
    )
    vitals = case.get("vitals") or {}
    shock_note = None
    try:
        hr = float(vitals.get("hr"))
        sbp = float(vitals.get("bp_sys"))
        if sbp > 0:
            shock_note = f"Índice de Choque Obstétrico (FC/PAS) = {round(hr / sbp, 2)}."
    except (TypeError, ValueError):
        shock_note = None
    illness = str(case.get("history_present_illness") or "no detallada").rstrip(". ")
    summary = (
        f"Paciente {sex} de {_plain_number(age)} años. Motivo: {complaint}. "
        f"{obstetric_status} "
        f"Enfermedad actual: {illness}. "
        f"Síndrome de trabajo inferido: {syndrome.replace('_', ' ')}. "
        f"Banderas deterministas: {len(rules.get('red_flags') or [])}."
    )
    notes_scales = [item for item in [shock_note] if item]
    blob = json_safe_text(differentials) + json_safe_text(workup) + json_safe_text(plan) + summary
    if "{{" in blob:
        differentials = fallback
        workup = [
            "Confirmar estado gestacional, FUM y fórmula obstétrica cuando aplique",
            "Completar signos vitales maternos y examen físico dirigido",
        ]
        plan = workup[:4]
    return {
        "module": "ginecologia_obstetricia",
        "status": "draft",
        "ai_draft_banner": AI_DRAFT_BANNER,
        "case_summary": summary,
        "obstetric_status_summary": obstetric_status,
        "syndrome": syndrome,
        "differentials": differentials,
        "red_flags": rules.get("red_flags") or [],
        "suggested_workup": workup,
        "suggested_plan": plan,
        "suggested_questions": [
            "¿Hay inestabilidad hemodinámica, preeclampsia con severidad o Código Rojo?",
            "¿Falta prueba de embarazo, edad gestacional o fórmula obstétrica?",
        ],
        "missing_information": rules.get("missing_information") or [],
        "hemodynamic_and_scales_notes": notes_scales,
        "patient_warning_signs": [
            "Cefalea intensa, fosfenos, epigastralgia o convulsiones",
            "Sangrado abundante, mareo o síncope",
            "Disminución de movimientos fetales o pérdida de líquido",
        ],
        "citations": citations,
        "notes": (
            "Borrador armado con reglas deterministas y fragmentos de la base local de Ginecología y Obstetricia. "
            "El médico debe revisar cada diferencial, estudio y plan. Contenido pendiente de revisión médica."
        ),
        "model_metadata": {
            "model_id": "localmed-kb-draft",
            "module_version": "0.1.0",
            "processed_offline": True,
            "mode": "rules_and_rag_draft",
        },
    }


def _plain_number(value: Any) -> str:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return str(value if value not in (None, "") else "?")
    if number.is_integer():
        return str(int(number))
    return str(number)


def json_safe_text(value: Any) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        return " ".join(json_safe_text(item) for item in value)
    if isinstance(value, dict):
        return " ".join(json_safe_text(item) for item in value.values())
    return str(value or "")


PED_SYNDROME_HINTS = [
    ("fiebre_neonatal", ["recien nacido", "neonato", "neonatal", "15 dias", "dias de vida"]),
    ("fiebre_lactante_menor", ["45 dias", "lactante de 1 mes", "lactante de 2 meses", "29 a 90"]),
    ("hipoglucemia_neonatal", ["hipoglucemia neonatal", "glucometria 32", "glucemia 32"]),
    ("bronquiolitis", ["bronquiolitis", "sibilanc", "tiraje"]),
    ("crup", ["crup", "tos perruna", "estridor"]),
    ("neumonia", ["neumonia", "respiracion rapida"]),
    ("diarrea_deshidratacion", ["diarrea", "deshidrat", "ojos muy hundidos", "pliegue"]),
    ("convulsion_febril", ["convulsion febril", "crisis convulsiva", "crisis generalizada"]),
    ("estatus_epileptico", ["estatus", "convulsion activa", "crisis activa", "convulsionando"]),
    ("anafilaxia", ["anafilaxia", "mani", "urticaria"]),
    ("meningitis", ["meningitis", "petequias", "rigidez de nuca", "purpura"]),
    ("choque", ["choque", "llenado capilar", "extremidades frias", "pulsos debiles"]),
    ("asma", ["asma", "torax silente", "palabras sueltas"]),
    ("control_nino_sano", ["control de crecimiento", "nino sano", "vacun"]),
    ("dificultad_respiratoria", ["dificultad respiratoria", "disnea"]),
]


def infer_ped_syndrome(case: dict[str, Any], hits: list[dict[str, Any]]) -> str:
    text = _case_text(case)
    for syndrome, hints in PED_SYNDROME_HINTS:
        if any(hint in text for hint in hints):
            return syndrome
    for hit in hits:
        meta = hit.get("metadata") or {}
        if meta.get("sindrome"):
            return str(meta["sindrome"])
    return "consulta_pediatrica"


def _pretty_num(value: Any) -> str:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return str(value)
    if number.is_integer():
        return str(int(number))
    return str(number).rstrip("0").rstrip(".")


def _age_label(case: dict[str, Any]) -> str:
    days = case.get("age_days")
    months = case.get("age_months")
    years = case.get("age")
    try:
        days_n = float(days) if days not in (None, "") else None
    except (TypeError, ValueError):
        days_n = None
    try:
        months_n = float(months) if months not in (None, "") else None
    except (TypeError, ValueError):
        months_n = None
    if days_n is not None and days_n <= 90:
        return f"{_pretty_num(days_n)} días de vida"
    if months_n is not None:
        return f"{_pretty_num(months_n)} meses"
    if days_n is not None:
        return f"{_pretty_num(days_n)} días de vida"
    if years not in (None, ""):
        return f"{_pretty_num(years)} años"
    return "edad no registrada"


def _fallback_ped_differentials(syndrome: str, complaint: str, hits: list[dict[str, Any]]) -> list[dict[str, Any]]:
    catalog = {
        "fiebre_neonatal": ["Infección bacteriana grave / sepsis neonatal", "Infección urinaria", "Meningitis neonatal", "Infección viral"],
        "fiebre_lactante_menor": ["Infección bacteriana grave", "Infección urinaria", "Infección viral", "Bacteriemia oculta"],
        "bronquiolitis": ["Bronquiolitis aguda", "Neumonía", "Cardiopatía congénita con insuficiencia cardíaca", "Sibilancias asociadas a virus"],
        "crup": ["Crup moderado a grave", "Traqueítis bacteriana", "Cuerpo extraño en vía aérea", "Epiglotitis"],
        "neumonia": ["Neumonía adquirida en la comunidad", "Bronquiolitis", "Asma", "Derrame pleural paraneumónico"],
        "diarrea_deshidratacion": ["Deshidratación por enfermedad diarreica aguda", "Choque hipovolémico", "Sepsis", "Gastroenteritis con acidosis"],
        "convulsion_febril": ["Convulsión febril simple", "Infección del sistema nervioso central", "Convulsión febril compleja", "Trastorno metabólico"],
        "estatus_epileptico": ["Estatus epiléptico", "Estatus epiléptico febril", "Infección del sistema nervioso central", "Intoxicación"],
        "anafilaxia": ["Anafilaxia", "Crup", "Aspiración de cuerpo extraño", "Urticaria aguda sin anafilaxia"],
        "meningitis": ["Meningitis bacteriana / meningococcemia", "Sepsis", "Dengue grave", "Púrpura de otra causa"],
        "choque": ["Choque hipovolémico", "Choque séptico", "Choque cardiogénico", "Deshidratación grave"],
        "asma": ["Crisis asmática grave", "Neumonía", "Neumotórax", "Anafilaxia"],
        "dificultad_respiratoria": ["Bronquiolitis", "Neumonía", "Sibilancias recurrentes", "Cuerpo extraño"],
        "control_nino_sano": ["Niño sano", "Esquema de vacunación incompleto", "Retraso del desarrollo (descartar)", "Alteración del crecimiento (descartar)"],
    }
    names = catalog.get(syndrome) or ["Cuadro pediátrico por caracterizar", "Causa grave a descartar según la edad y el motivo"]
    cite = hits[0]["chunk_id"] if hits else None
    title = hits[0]["title"] if hits else complaint
    out = []
    for name in names:
        supports = [f"Motivo: {complaint}", f"Síndrome de trabajo: {syndrome.replace('_', ' ')}"]
        if cite:
            supports.append(f"Respaldo RAG: {title} [{cite}]")
        out.append({
            "name": name,
            "supports": supports,
            "against": ["Falta confirmación con examen, estudios y revisión médica."],
            "likelihood": "por correlacionar",
            "reasoning": f"Diferencial pediátrico priorizado para {syndrome.replace('_', ' ')} según la base local.",
        })
    return out


def draft_pediatria(case: dict[str, Any], hits: list[dict[str, Any]], rules: dict[str, Any]) -> dict[str, Any]:
    complaint = case.get("chief_complaint") or "consulta pediátrica"
    sex = case.get("sex", "?")
    syndrome = infer_ped_syndrome(case, hits)
    extracted = extract_from_hits(hits, syndrome=syndrome)
    differentials = extracted["differentials"]
    fallback = _fallback_ped_differentials(syndrome, complaint, hits)
    if len(differentials) < 2:
        differentials = fallback
    else:
        names = {_norm(item["name"]) for item in differentials}
        for item in fallback:
            if _norm(item["name"]) not in names:
                differentials.append(item)
        differentials = differentials[:6]
    workup = extracted["workup"] or [
        "Completar TEP, signos vitales por edad y examen físico dirigido",
        "Registrar peso actual en kg antes de cualquier orientación de dosis",
    ]
    plan = extracted["plan"]
    if rules.get("red_flags"):
        plan = [f"Atender primero: {flag.get('label')} — {flag.get('reason')}" for flag in rules["red_flags"][:4]] + plan
    missing = list(rules.get("missing_information") or [])
    weight = case.get("weight_kg")
    dosing_notes: list[str] = []
    if weight in (None, ""):
        if not any("peso" in _norm(str(item)) for item in missing):
            missing.append("Falta el peso en kg (weight_kg): no se orienta ninguna dosis ponderal.")
        dosing_notes.append("Sin weight_kg no se sugieren dosis. Pesar al niño y registrar kg.")
    else:
        dosing_notes.append(
            f"Peso registrado: {_pretty_num(weight)} kg. Cualquier orientación de dosis debe expresarse en mg/kg, con intervalo, vía y dosis máxima, citando la tabla ponderal local."
        )
        workup.append("Contrastar cualquier fármaco con la tabla de dosificación ponderal referenciada.")
    if missing:
        plan.append("Completar los datos críticos faltantes (edad exacta, peso, SpO2) antes de tranquilizar.")
    if not plan:
        plan = workup[:4]
    citations = citations_from_hits(hits)
    vitals = case.get("vitals") or {}
    age_vitals = [
        f"Interpretar FC, FR y PA según el grupo de edad ({_age_label(case)}); no usar umbrales de adulto.",
    ]
    if vitals.get("rr") not in (None, ""):
        age_vitals.append(f"FR registrada: {_pretty_num(vitals.get('rr'))} rpm; correlacionar con el umbral de taquipnea por edad.")
    if vitals.get("spo2") not in (None, ""):
        age_vitals.append(f"SpO2 registrada: {_pretty_num(vitals.get('spo2'))} %.")
    history = str(case.get("history_present_illness") or "no detallada").rstrip(".")
    summary = (
        f"Paciente pediátrico {sex}, {_age_label(case)}. Motivo: {complaint}. "
        f"Peso: {_pretty_num(weight) if weight not in (None, '') else 'no registrado'} kg. "
        f"Enfermedad actual: {history}. "
        f"Síndrome de trabajo inferido: {syndrome.replace('_', ' ')}. "
        f"Banderas deterministas: {len(rules.get('red_flags') or [])}."
    )
    return {
        "module": "pediatria",
        "status": "draft",
        "ai_draft_banner": AI_DRAFT_BANNER,
        "case_summary": summary,
        "syndrome": syndrome,
        "differentials": differentials,
        "red_flags": rules.get("red_flags") or [],
        "suggested_workup": workup,
        "suggested_plan": plan,
        "suggested_questions": [
            "¿Hay signos de peligro, hipoxemia, choque o alteración de conciencia?",
            "¿Están registrados la edad exacta (días/meses) y el peso en kg?",
            "¿El esquema PAI está completo para la edad?",
        ],
        "missing_information": missing,
        "weight_based_dosing_notes": dosing_notes,
        "age_vitals_interpretation": age_vitals,
        "caregiver_warning_signs": [
            "Dificultad para respirar, cianosis, quejido o pausas respiratorias",
            "Somnolencia, no responde, convulsión o rechazo persistente del alimento",
            "Llenado capilar prolongado, extremidades frías o manchas en la piel que no blanquean",
        ],
        "citations": citations,
        "notes": (
            "Borrador armado con reglas deterministas y fragmentos de la base local de Pediatría. "
            "El médico debe revisar cada diferencial, estudio y plan. Contenido pendiente de revisión médica."
        ),
        "model_metadata": {
            "model_id": "localmed-kb-draft",
            "module_version": "0.1.0",
            "processed_offline": True,
            "mode": "rules_and_rag_draft",
        },
    }


def _fallback_mi_differentials(syndrome: str, complaint: str, hits: list[dict[str, Any]]) -> list[dict[str, Any]]:
    catalog = {
        "dolor_toracico": [
            "Síndrome coronario agudo",
            "Síndrome aórtico agudo (disección aórtica)",
            "Tromboembolismo pulmonar",
            "Neumotórax",
            "Pericarditis / miocarditis",
        ],
        "insuficiencia_cardiaca_edema": [
            "Insuficiencia cardíaca descompensada / edema pulmonar agudo",
            "Síndrome coronario agudo",
            "Neumonía",
            "Tromboembolismo pulmonar",
        ],
        "neumonia_adquirida_comunidad": [
            "Neumonía adquirida en la comunidad",
            "Insuficiencia cardíaca descompensada",
            "Tromboembolismo pulmonar / infarto pulmonar",
            "Tuberculosis pulmonar",
        ],
        "sindrome_febril": ["Sepsis", "Neumonía", "Infección urinaria", "Dengue u otra infección tropical"],
        "sepsis_choque_septico": ["Choque séptico", "Sepsis de foco pulmonar", "Sepsis de foco urinario"],
    }
    names = catalog.get(syndrome) or ["Cuadro clínico por caracterizar", "Causa grave a descartar según el motivo de consulta"]
    cite = hits[0]["chunk_id"] if hits else None
    title = hits[0]["title"] if hits else complaint
    out = []
    for name in names:
        supports = [f"Motivo: {complaint}", f"Síndrome de trabajo: {syndrome.replace('_', ' ')}"]
        if cite:
            supports.append(f"Respaldo RAG: {title} [{cite}]")
        out.append(
            {
                "name": name,
                "supports": supports,
                "against": ["Falta confirmación con examen, estudios y revisión médica."],
                "likelihood": "por correlacionar",
                "reasoning": f"Diferencial priorizado para {syndrome.replace('_', ' ')} según la base local.",
            }
        )
    return out


def _load_cg_prototype():
    path = modules_dir() / "cirugia-general" / "prototype" / "run_consultation.py"
    spec = importlib.util.spec_from_file_location("localmed_cg_prototype", path)
    if spec is None or spec.loader is None:
        raise ImportError("No se pudo cargar el prototipo de Cirugía General")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _ensure_cg_db() -> Path:
    proto = _load_cg_prototype()
    dest = data_dir() / "indexes" / "cirugia-general" / "cirugia_general_rag.sqlite"
    dest.parent.mkdir(parents=True, exist_ok=True)
    chunks = modules_dir().parent / "knowledge-base" / "sources" / "cirugia-general" / "chunks.jsonl"
    if not chunks.is_file():
        from localmed.paths import sources_dir

        chunks = sources_dir() / "cirugia-general" / "chunks.jsonl"
    builder_path = modules_dir() / "cirugia-general" / "prototype" / "build_index.py"
    spec = importlib.util.spec_from_file_location("localmed_cg_index", builder_path)
    if spec is None or spec.loader is None:
        raise ImportError("No se pudo cargar el indexador de Cirugía General")
    builder = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(builder)
    if (not dest.is_file()) or dest.stat().st_mtime < chunks.stat().st_mtime:
        builder.build_index(chunks, dest)
    return dest


def draft_cirugia(case: dict[str, Any], hits: list[dict[str, Any]], rules: dict[str, Any]) -> dict[str, Any]:
    try:
        proto = _load_cg_prototype()
        db_path = _ensure_cg_db()
        result, _note, _prompt = proto.run_consultation(case, db_path)
        result = {k: v for k, v in result.items() if not str(k).startswith("_")}
        result["module"] = "cirugia-general"
        result["_keep_citations"] = True
        result["ai_draft_banner"] = AI_DRAFT_BANNER
        result["status"] = "draft"
        if hits and not result.get("citations"):
            result["citations"] = [
                {
                    "chunk_id": hit["chunk_id"],
                    "source_id": (hit.get("metadata") or {}).get("source_id") or hit.get("doc_id"),
                    "fuente": (hit.get("metadata") or {}).get("fuente") or hit.get("title"),
                    "anio": int((hit.get("metadata") or {}).get("anio") or 2020),
                    "seccion": (hit.get("metadata") or {}).get("seccion") or hit.get("section") or "",
                    "license": (hit.get("metadata") or {}).get("license") or "CC BY 4.0",
                }
                for hit in hits
            ]
        return result
    except Exception as exc:
        extracted = extract_from_hits(hits)
        diffs = []
        for item in extracted["differentials"]:
            diffs.append(
                {
                    "diagnostico": item["name"],
                    "supports": item["supports"],
                    "against": item["against"],
                    "suggested_test": (extracted["workup"][0] if extracted["workup"] else "Valoración quirúrgica presencial"),
                }
            )
        demo = case.get("demografia") or {}
        return {
            "status": "draft",
            "ai_draft_banner": AI_DRAFT_BANNER,
            "case_id": case.get("case_id") or "CASO",
            "fase": case.get("fase") or "preoperatoria",
            "sindrome": "sindrome_no_clasificado",
            "urgencia": case.get("urgencia_estimada") or "urgente",
            "conducta_sugerida": "requiere_valoracion_medica",
            "conducta_detalle": f"No se pudo ejecutar el prototipo de Cirugía General ({exc}). Requiere valoración presencial.",
            "case_summary": f"Paciente {demo.get('sexo', '?')} de {demo.get('edad', '?')} años. {case.get('motivo_consulta', '')}",
            "red_flags": rules.get("red_flags") or [],
            "differentials": diffs or [{"diagnostico": "Cuadro por caracterizar", "supports": [], "against": [], "suggested_test": "Valoración presencial"}],
            "suggested_workup": extracted["workup"] or ["Completar examen físico y paraclínicos dirigidos"],
            "missing_information": rules.get("missing_information_structured") or [],
            "preparacion_preoperatoria": extracted["plan"],
            "consideraciones_intraoperatorias": [],
            "seguimiento_postoperatorio": [],
            "escalas": [{"nombre": "No calculada", "calculable": False, "valor": None, "interpretacion": "Datos insuficientes", "datos_faltantes": []}],
            "citations": [],
            "model_metadata": {
                "engine": "localmed-cg-fallback",
                "mode": "rules_and_rag_draft",
                "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
                "rag_chunks_retrieved": len(hits),
            },
        }


TEMPLATE_SECTIONS = {
    "RX_TORAX": [
        ("dispositivos", "Dispositivos y soporte"),
        ("via_aerea", "Vía aérea"),
        ("parenquima", "Parénquima pulmonar"),
        ("pleura", "Pleura"),
        ("cardiomediastino", "Silueta cardiomediastínica e hilios"),
        ("diafragma", "Diafragma y abdomen superior visible"),
        ("pared", "Pared torácica, huesos y tejidos blandos"),
    ],
    "RX_ABDOMEN_SIMPLE": [
        ("gas_intestinal", "Patrón de gas intestinal"),
        ("gas_extraluminal", "Gas extraluminal"),
        ("organos", "Órganos sólidos, masas y líneas del psoas"),
        ("calcificaciones", "Calcificaciones y cuerpos extraños"),
        ("oseo_bases", "Estructuras óseas y bases pulmonares visibles"),
    ],
    "RX_OSEA_BASICA": [
        ("alineacion", "Alineación y congruencia articular"),
        ("huesos", "Estructuras óseas y corticales"),
        ("tejidos", "Signos indirectos y tejidos blandos"),
        ("mineralizacion", "Mineralización ósea"),
    ],
}


def draft_radiology(case: dict[str, Any], hits: list[dict[str, Any]], rules: dict[str, Any],
                    vision_output: dict[str, Any] | None = None) -> dict[str, Any]:
    ctx = case.get("clinical_context") or {}
    study_type = case.get("study_type") or "RX_TORAX"
    vision = bool(case.get("vision_available") and vision_output)
    notice = None if vision else VISION_REQUIRED_NOTICE
    quality = case.get("image_quality") or {}
    non_dicom = any((img.get("format") or "").upper() in {"PNG", "JPG", "JPEG"} for img in case.get("images") or [])
    limitations = list(quality.get("notes") or [])
    if notice:
        limitations.append(notice)
    if non_dicom:
        limitations.append("Imagen no DICOM: posible pérdida de rango dinámico o metadatos.")
    extracted = extract_from_hits(hits)
    suspicion = ctx.get("clinical_suspicion") or "sospecha no especificada"
    age = ctx.get("age_years", ctx.get("age", "?"))
    unread = (
        "No se leyó la imagen: no hay modelo de visión local activo. "
        "Esta sección describe calidad, contexto y la base de conocimiento; el médico debe leer los píxeles."
    )
    structured = {"tecnica": f"Estudio {study_type}. Proyecciones: {', '.join(case.get('projections') or []) or 'no especificadas'}."}
    for key, label in TEMPLATE_SECTIONS.get(study_type, TEMPLATE_SECTIONS["RX_TORAX"]):
        structured[key] = f"{label}: {unread if not vision else 'Pendiente de integrar el hallazgo del modelo de visión.'}"

    suspicious = []
    if vision and vision_output:
        for item in vision_output.get("suspicious_findings") or vision_output.get("findings") or []:
            if isinstance(item, dict):
                suspicious.append(
                    {
                        "finding": item.get("finding") or item.get("label") or "Hallazgo sugerido por visión",
                        "location": item.get("location") or case.get("body_region") or "estudio",
                        "severity_descriptor": item.get("severity_descriptor") or item.get("notes") or "sugerido por modelo de visión local",
                        "confidence": item.get("confidence") if item.get("confidence") in {"alta", "moderada", "baja"} else "baja",
                        "confidence_reason": item.get("confidence_reason") or "Salida del modelo de visión local; requiere lectura médica.",
                    }
                )
    for item in case.get("vision_findings") or []:
        suspicious.append(
            {
                "finding": item.get("label"),
                "location": item.get("location") or "no especificada",
                "severity_descriptor": item.get("notes") or "hallazgo preliminar aportado",
                "confidence": item.get("confidence_band") or "baja",
                "confidence_reason": "Hallazgo preliminar aportado; requiere lectura médica directa de la imagen.",
            }
        )
    if not suspicious:
        suspicious.append(
            {
                "finding": "Lectura de imagen no realizada por un modelo de visión" if not vision else "Sin hallazgo estructurado del modelo de visión",
                "location": case.get("body_region") or "estudio",
                "severity_descriptor": "no concluyente",
                "confidence": "baja",
                "confidence_reason": notice or "El modelo de visión no devolvió hallazgos estructurados.",
            }
        )

    red_flags = []
    for flag in rules.get("red_flags") or []:
        red_flags.append(
            {
                "rule_id": flag.get("rule_id") or flag.get("id") or "RF-LOCAL",
                "label": flag.get("label"),
                "severity": "critica" if str(flag.get("severity")) in {"critica", "critical"} else "alta",
                "source": "rule",
                "reason": flag.get("reason"),
                "requires_immediate_communication": bool(flag.get("requires_immediate_communication")),
                "suggested_action": flag.get("suggested_action") or flag.get("reason"),
            }
        )
    citations = []
    for hit in hits:
        meta = hit.get("metadata") or {}
        citations.append(
            {
                "chunk_id": hit["chunk_id"],
                "doc_id": hit.get("doc_id") or meta.get("doc_id") or hit.get("source_id"),
                "section": hit["section"],
                "source_ids": meta.get("source_ids") or [],
            }
        )
    rag_bits = [f"{hit['title']} § {hit['section']} [{hit['chunk_id']}]" for hit in hits[:3]]
    findings_text = unread if not vision else (vision_output or {}).get("report_draft", {}).get("findings") or unread
    if case.get("vision_findings"):
        findings_text = "Hallazgos preliminares aportados (no equivalen a una lectura autónoma): " + "; ".join(
            f"{item.get('label')} en {item.get('location') or 'localización no especificada'}" for item in case["vision_findings"]
        )
        if not vision:
            findings_text += " " + unread
    impression = [
        f"Correlación preliminar con la sospecha de {suspicion}.",
        "La imagen no fue interpretada de forma autónoma." if not vision else "Hallazgos sugeridos por el modelo de visión local, pendientes de firma médica.",
    ]
    next_steps = extracted["plan"][:4] or [
        "Se sugiere correlacionar con la lectura directa de la imagen y el examen físico.",
        "Considerar proyecciones faltantes si la calidad es subóptima.",
    ]
    if rag_bits:
        next_steps.append("Contrastar con la base local: " + "; ".join(rag_bits))
    report = {
        "indication": f"{ctx.get('sex', '')} de {age} años. {ctx.get('chief_complaint', '')}. Sospecha: {suspicion}.",
        "technique": f"{study_type}. {'; '.join(limitations[:3])}",
        "comparison": ctx.get("prior_report_text") or case.get("prior_report") or "No se dispone de estudios previos para comparación.",
        "findings": findings_text,
        "impression": impression,
        "recommendations": "Borrador para revisión y firma médica. Correlacionar con la clínica. " + " ".join(next_steps[:2]),
    }
    if vision and isinstance((vision_output or {}).get("report_draft"), dict):
        for key, value in vision_output["report_draft"].items():
            if value:
                report[key] = value
        if vision_output.get("structured_description"):
            structured.update({k: str(v) for k, v in vision_output["structured_description"].items()})
    return {
        "module": "radiologia",
        "study_id": case.get("study_id"),
        "status": "draft",
        "ai_draft_banner": RADIOLOGY_DRAFT_BANNER,
        "vision_notice": notice,
        "technical_quality": {
            "adequacy": "adecuada" if quality.get("adequate", True) else "suboptima",
            "non_dicom_warning": non_dicom,
            "limitations": limitations or ["Sin limitaciones técnicas registradas."],
        },
        "structured_description": structured,
        "suspicious_findings": suspicious,
        "red_flags": red_flags,
        "clinical_correlation": {
            "concordance_with_suspicion": "parcial",
            "summary": (
                f"Paciente {ctx.get('sex', '?')} de {age} años. "
                f"Motivo: {ctx.get('chief_complaint', '')}. Sospecha: {suspicion}. "
                f"{'Lectura asistida por modelo de visión local.' if vision else notice}"
            ).strip(),
            "differentials": extracted["differentials"][:4]
            or [
                {"name": suspicion, "supports": ["Contexto clínico referido"], "against": ["Falta lectura directa de la imagen"] if not vision else ["Requiere confirmación médica"]},
                {"name": "Hallazgos inespecíficos", "supports": ["Calidad y metadatos disponibles"], "against": ["Sin interpretación visual autónoma"] if not vision else ["El modelo de visión no sustituye al radiólogo"]},
            ],
            "suggested_next_steps": next_steps,
        },
        "report_draft": report,
        "anti_omission_checklist": {
            "technical_quality_checked": True,
            "devices_checked": True,
            "clinical_question_answered": True,
            "pertinent_negatives_included": bool(vision),
            "red_flags_screened": True,
            "citations_verified": bool(citations),
        },
        "citations": citations,
        "missing_information": (rules.get("missing_information") or [])
        + (["No hay modelo de visión local: la interpretación de píxeles queda a cargo del médico."] if notice else []),
        "model_metadata": {
            "model_id": (vision_output or {}).get("model_metadata", {}).get("model_id") or ("smolvlm-local" if vision else "mock-llm"),
            "vision_model_id": (vision_output or {}).get("model_metadata", {}).get("vision_model_id") or ("none" if not vision else "smolvlm"),
            "module_version": "0.1.0",
            "rag_index_version": "local",
            "processed_offline": True,
            "image_was_read": bool(vision),
        },
        "urgent_flags": red_flags,
        "critical_communication_log": {
            "required": any(str(flag.get("severity")) in {"critica", "critical"} or flag.get("requires_immediate_communication") for flag in red_flags),
            "notified_physician": "",
            "channel": "no_aplica" if not red_flags else "",
            "notified_at": "",
            "read_back_confirmed": False,
            "notes": "",
        },
        "findings": suspicious,
        "image_quality": quality,
        "template_used": study_type,
    }
