"""Razonamiento clínico determinista guiado por el motivo de consulta.

Funciona sin modelo de lenguaje. Las escalas no llenadas no modifican el
resultado. El contenido es un borrador pendiente de revisión médica.
"""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

from localmed.clinical_nlp import (
    affirmed,
    age_days,
    age_years,
    canon,
    case_blob,
    denied,
    extract_findings,
    is_pattern,
    normalize,
    present,
    vital,
)
from localmed import learning, urgency
from localmed.paths import repo_root

PENDING = "Contenido pendiente de revisión médica. Borrador de apoyo, no es una orden ni un diagnóstico cerrado."


def _merge_overlay(catalog: dict[str, Any], overlay: dict[str, Any]) -> None:
    """Añade motivos nuevos y profundiza motivos existentes sin borrar el catálogo base."""
    by_id = {item.get("id"): item for item in catalog.get("complaints") or []}
    for item in overlay.get("complaints") or []:
        complaint_id = item.get("id")
        if not complaint_id or complaint_id in by_id or not item.get("differentials"):
            continue
        catalog.setdefault("complaints", []).append(item)
        by_id[complaint_id] = item
    for complaint_id, extra in (overlay.get("deepen") or {}).items():
        target = by_id.get(complaint_id)
        if not target:
            continue
        for key in ("differentials", "red_flags", "scales", "questions", "sources", "fields", "synonyms"):
            def _marker(entry):
                if isinstance(entry, dict):
                    return entry.get("id") or entry.get("nombre") or str(entry)
                return str(entry)

            seen = {_marker(entry) for entry in target.get(key) or []}
            for entry in extra.get(key) or []:
                marker = _marker(entry)
                if marker in seen:
                    continue
                target.setdefault(key, []).append(entry)
                seen.add(marker)
        management = target.setdefault("management", {})
        for key, values in (extra.get("management") or {}).items():
            bucket = management.setdefault(key, [])
            for value in values or []:
                if value not in bucket:
                    bucket.append(value)


def _merge_specialty(complaints: list[dict[str, Any]], item: dict[str, Any]) -> None:
    """Agrega un motivo de especialidad conservando una versión por módulo.

    Si el id ya existe, la versión nueva se queda con sus módulos y la anterior
    conserva los demás. Así Ginecología no borra el motivo de Medicina Interna.
    """
    item_id = item.get("id")
    if not item_id:
        return
    new_modules = set(item.get("modules") or [])
    kept: list[dict[str, Any]] = []
    for existing in complaints:
        if existing.get("id") == item_id:
            remaining = [m for m in existing.get("modules") or [] if m not in new_modules]
            if not remaining:
                continue
            existing = {**existing, "modules": remaining}
        kept.append(existing)
    kept.append(item)
    complaints[:] = kept


@lru_cache(maxsize=1)
def load_catalog() -> dict[str, Any]:
    path = repo_root() / "knowledge-base" / "clinical" / "chief_complaints.json"
    if not path.is_file():
        path = Path(__file__).resolve().parent / "clinical_data" / "chief_complaints.json"
    catalog = json.loads(path.read_text(encoding="utf-8"))
    folder = path.parent
    # Catálogos por especialidad. No reescriben el archivo compartido.
    complaints = list(catalog.get("complaints") or [])
    for extra_path in sorted(folder.glob("chief_complaints_*.json")):
        extra = json.loads(extra_path.read_text(encoding="utf-8"))
        for item in extra.get("complaints") or []:
            _merge_specialty(complaints, item)
    catalog["complaints"] = complaints
    # Las ampliaciones van al final para profundizar el catálogo ya completo.
    for overlay_path in sorted((folder / "overlays").glob("*.json")):
        _merge_overlay(catalog, json.loads(overlay_path.read_text(encoding="utf-8")))
    return catalog


def catalog_findings() -> frozenset[str]:
    """Todos los hallazgos citados por diferenciales, banderas rojas y escalas."""
    used: set[str] = set()
    for item in load_catalog().get("complaints") or []:
        for diff in item.get("differentials") or []:
            for rule in (diff.get("supports") or []) + (diff.get("against") or []):
                used.add(rule.get("finding"))
        for flag in item.get("red_flags") or []:
            used.update(flag.get("findings") or [])
        for scale in item.get("scales") or []:
            used.update(scale.get("when") or [])
    for _, _, options, _ in GLOBAL_FLAGS:
        for keys in options:
            used.update(keys)
    used.discard(None)
    return frozenset(used)


def _complaints() -> list[dict[str, Any]]:
    return list(load_catalog().get("complaints") or [])


AGE_GATED = {
    "fiebre_neonato": "neonate",
    "fiebre_nino": "child",
    "fiebre_adulto": "adult",
    "dificultad_respiratoria_pediatrica": "child",
    "ictericia_neonatal": "neonate",
    "deshidratacion": None,
    "cianosis_neonatal": "neonate",
    "succion_debil_neonato": "neonate",
    "apnea_neonatal": "neonate",
    "fiebre_lactante_menor": "child",
    "bronquiolitis": "child",
    "asma_pediatrica": "child",
    "crup_pediatrico": "child",
    "neumonia_pediatrica": "child",
    "diarrea_pediatrica": "child",
    "desnutricion_aguda": "child",
    "convulsion_pediatrica": "child",
    "cetoacidosis_pediatrica": "child",
    "sepsis_pediatrica": "child",
    "dengue_pediatrico": "child",
}

# Motivos genéricos que no deben desplazar un motivo más específico.
GENERIC_IDS = {"fiebre_adulto", "fiebre_nino", "vomito_diarrea", "tos", "edema", "anemia", "ictericia"}


# Motivos generales que un módulo especializado también puede atender.
SHARED_BY_MODULE = {
    "pediatria": {
        "ictericia", "dolor_abdominal", "vomito_diarrea", "deshidratacion", "tos", "fiebre_nino", "convulsiones",
        "cefalea", "disuria", "erupcion", "intoxicacion", "odinofagia", "otalgia", "ojo_rojo",
    },
    "ginecologia_obstetricia": {
        "cefalea", "hipertension", "edema", "dolor_abdominal", "disuria", "sincope", "convulsiones",
    },
}


def _in_module(item: dict[str, Any], module_id: str | None) -> bool:
    modules = item.get("modules") or []
    return not module_id or not modules or module_id in modules or item.get("id") in SHARED_BY_MODULE.get(module_id, ())


def detect_complaints(case: dict[str, Any], module_id: str | None = None) -> list[dict[str, Any]]:
    """Motivos del módulo activo; si ninguno coincide, busca en las demás especialidades.

    Un dolor torácico escrito en Cirugía o Ginecología no debe quedar "sin clasificar"
    solo porque el médico eligió otro módulo.
    """
    own = [item for item in _complaints() if _in_module(item, module_id)]
    others = [
        item for item in _complaints()
        if module_id and not _in_module(item, module_id) and (item.get("modules") or []) != ["radiologia"]
    ]
    # Lo que se escribió como motivo pesa más que lo mencionado de paso en la historia,
    # aunque pertenezca a otra especialidad.
    found = _detect(case, module_id, own)
    # El motivo que confirma el médico manda sobre lo que interpretó el texto.
    chosen_id = str(case.get("motivo_id") or "")
    if chosen_id:
        chosen = next((item for item in [*own, *others] if item.get("id") == chosen_id), None)
        if chosen:
            found = [chosen, *[item for item in found if item.get("id") != chosen_id][:1]]
            return [item if _in_module(item, module_id) else {**item, "from_other_module": True} for item in found]
    years, days = age_years(case), age_days(case)
    neonate = days is not None and days <= 28
    child = (years is not None and years < 18) or neonate or module_id == "pediatria"
    named = _named_in_chief(case, [item for item in own if _age_allows(item, neonate, child)])
    if not named:
        elsewhere = _detect(case, module_id, others)[:2]
        if _named_in_chief(case, elsewhere):
            found, named = elsewhere, True
        else:
            by_findings = _detect_by_findings(case, module_id, 5 if found else 3)
            found = by_findings or found or elsewhere
    # Un hallazgo fuerte de otro cuadro no se pierde aunque el motivo escrito sea vago
    # ("dolor de barriga" con dolor escrotal en la historia).
    present_keys = {key for key, value in case_findings(case).items() if value == "presente"}
    for key, complaint_id in SIGNATURE_COMPLAINT.items():
        if key not in present_keys or complaint_id in {other.get("id") for other in found}:
            continue
        match = next((item for item in [*own, *others] if item.get("id") == complaint_id), None)
        if match and len(found) < 4:
            found = [*found, match]
    # Lo aprendido de casos firmados va primero solo si el catálogo no reconoció el motivo
    # escrito; si lo reconoció, se agrega al final. Nunca quita un motivo ya detectado.
    learned_id = learning.suggest(case, module_id)
    learned = next((item for item in [*own, *others] if item.get("id") == learned_id), None) if learned_id else None
    if learned and _age_allows(learned, neonate, child) and not _wrong_sex(learned, case):
        rest = [item for item in found if item.get("id") != learned_id]
        if not named:
            found = [{**learned, "learned": True}, *rest]
        elif len(rest) == len(found):
            found = [*found, {**learned, "learned": True}]
    return [item if _in_module(item, module_id) else {**item, "from_other_module": True} for item in found]


# Hallazgos que por sí solos abren su propio motivo.
SIGNATURE_COMPLAINT = {
    "dolor_escrotal": "escroto_agudo",
    "ideacion_suicida": "riesgo_suicida",
    "plan_suicida": "riesgo_suicida",
    "siempre_ofidismo": "accidente_ofidico",
    "violencia_sexual_h": "violencia_sexual",
    "perdida_vision_h": "perdida_vision",
    "angioedema": "anafilaxia",
    "necrosante_h": "celulitis",
    "utero_duro_h": "sangrado_embarazo",
    "ingesta_toxica": "intoxicacion",
}


def list_complaints(module_id: str) -> list[dict[str, Any]]:
    """Motivos que el médico puede elegir a mano: primero los de su especialidad."""
    items: dict[str, dict[str, Any]] = {}
    for item in sorted(_complaints(), key=lambda entry: not _in_module(entry, module_id)):
        if (item.get("modules") or []) == ["radiologia"] and module_id != "radiologia":
            continue
        items.setdefault(item["id"], {"id": item["id"], "label": item["label"], "own": _in_module(item, module_id)})
    return sorted(items.values(), key=lambda entry: (not entry["own"], normalize(entry["label"])))


def _named_in_chief(case: dict[str, Any], items: list[dict[str, Any]]) -> bool:
    chief = canon(" . ".join(str(case.get(key) or "") for key in ("chief_complaint", "motivo_consulta")))
    return any(affirmed(chief, synonym) for item in items for synonym in item.get("synonyms") or [])


def _wrong_sex(item: dict[str, Any], case: dict[str, Any]) -> bool:
    return (item.get("modules") or []) == ["ginecologia_obstetricia"] and str(case.get("sex") or "F").upper() == "M"


def _age_allows(item: dict[str, Any], neonate: bool, child: bool) -> bool:
    gate = AGE_GATED.get(item.get("id"), item.get("age_gate"))
    return not ((gate == "neonate" and not neonate) or (gate == "child" and not child) or (gate == "adult" and child))


_CONTEXT_ONLY = {"inicio_subito", "inicio_subito_escroto", "dolor_subito", "embarazo", "embarazo_h", "nino", "neonato", "mujer", "diaforesis", "posparto_h", "insulina", "babeo", "sialorrea", "sangrado_abundante"}


def _detect_by_findings(case: dict[str, Any], module_id: str | None, minimum: float = 4) -> list[dict[str, Any]]:
    """Último recurso: el motivo cuyos diferenciales explican mejor los hallazgos presentes."""
    # "De repente", "embarazo" o "sudo" describen el contexto, no el motivo: un control prenatal no es una cefalea.
    findings = {key for key, value in case_findings(case).items() if value == "presente"} - _CONTEXT_ONLY
    if not findings:
        return []
    years, days = age_years(case), age_days(case)
    neonate = days is not None and days <= 28
    child = (years is not None and years < 18) or neonate or module_id == "pediatria"
    best: tuple[float, dict[str, Any]] | None = None
    for item in _complaints():
        if (item.get("modules") or []) == ["radiologia"] != [module_id] or not _age_allows(item, neonate, child):
            continue
        if _wrong_sex(item, case):
            continue
        score = max(
            (sum(float(rule.get("weight") or 1) for rule in diff.get("supports") or [] if rule.get("finding") in findings)
             for diff in item.get("differentials") or []),
            default=0.0,
        )
        if _in_module(item, module_id):
            score += 1
        if best is None or score > best[0]:
            best = (score, item)
    return [best[1]] if best and best[0] >= minimum else []


def _detect(case: dict[str, Any], module_id: str | None, items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    chief_text = canon(" . ".join(str(case.get(key) or "") for key in ("chief_complaint", "motivo_consulta")))
    history_text = canon(" . ".join(str(case.get(key) or "") for key in ("history_present_illness", "enfermedad_actual")))
    blob = canon(case_blob(case))
    years = age_years(case)
    days = age_days(case)
    neonate = days is not None and days <= 28
    neonate_text = any(affirmed(chief_text + " . " + history_text, word) for word in ("neonato", "neonatal", "recien nacido"))
    child = (years is not None and years < 18) or neonate or module_id == "pediatria"
    scored: list[tuple[int, int, dict[str, Any]]] = []
    for item in items:
        if not _age_allows(item, neonate or neonate_text, child):
            continue
        if item.get("id") == "fiebre_nino" and (neonate or neonate_text):
            # En el neonato la fiebre siempre se trata como fiebre neonatal.
            neonatal = next((other for other in items if other.get("id") == "fiebre_neonato"), None)
            if neonatal is None:
                continue
            item = {**neonatal, "synonyms": [*neonatal.get("synonyms", []), *item.get("synonyms", [])]}
        score = 0
        chief_len = 0
        for synonym in item.get("synonyms") or []:
            # Un patrón de conceptos vale como una frase de longitud media.
            size = 6 + 5 * synonym.count("+") if is_pattern(synonym) else len(canon(synonym))
            if not size or str(synonym).startswith("___"):
                continue
            if affirmed(chief_text, synonym):
                score += 20 + min(size, 30)
                chief_len = max(chief_len, size)
            elif affirmed(history_text, synonym):
                score += 4 + min(size, 12)
            elif affirmed(blob, synonym):
                score += 2
        if not score:
            continue
        modules = item.get("modules") or []
        if module_id and module_id in modules:
            score += 2
            # Un motivo propio del módulo activo gana al genérico que comparte palabras.
            if item.get("module_exclusive"):
                score += 24
            if module_id == "pediatria" and modules == ["pediatria"]:
                score += 100 if chief_len else 40
        scored.append((score, chief_len, item))
    if not scored:
        return []
    scored.sort(key=lambda row: row[0], reverse=True)
    top = scored[0][0]
    selected = [item for score, _, item in scored if score >= max(6, top * 0.35)]
    # El motivo escrito por el médico manda sobre los síntomas acompañantes. En Ginecología
    # el sinónimo más largo es el más específico (sangrado posmenopáusico antes que menopausia).
    chief = [row for row in scored if row[1] and row[2]["id"] not in GENERIC_IDS]
    if module_id == "ginecologia_obstetricia":
        chief.sort(key=lambda row: row[1], reverse=True)
    specific = [item for _, _, item in chief]
    if specific:
        selected = specific[:2] + [item for item in selected if item not in specific and item["id"] not in GENERIC_IDS]
    if selected and selected[0]["id"] not in GENERIC_IDS:
        selected = [item for item in selected if item["id"] not in GENERIC_IDS]
    unique: dict[str, dict[str, Any]] = {}
    for item in selected:
        unique.setdefault(item["id"], item)
    return list(unique.values())[:3]


def hypotension_threshold(years: float | None, days: float | None) -> float:
    """PAS mínima aceptable por edad (PALS): 60 neonato, 70 lactante, 70 + 2 x edad hasta 10 años, 90 después."""
    if days is not None and days <= 28:
        return 60.0
    if years is None or years >= 10:
        return 90.0
    if years < 1:
        return 70.0
    return 70.0 + 2 * int(years)


def _context_flags(case: dict[str, Any], findings: dict[str, str]) -> dict[str, Any]:
    years = age_years(case)
    days = age_days(case)
    sex = str(case.get("sex") or (case.get("demografia") or {}).get("sexo") or "").upper()
    pregnant = (
        str(case.get("pregnancy_status") or "") in {"embarazada", "posparto"}
        or present(findings, "embarazo")
        or str(case.get("pregnancy_test_result") or "") == "positiva"
    )
    spo2 = vital(case, "spo2")
    sbp = vital(case, "bp_sys")
    dbp = vital(case, "bp_dia")
    hr = vital(case, "hr")
    rr = vital(case, "rr")
    temp = vital(case, "temp")
    gcs = vital(case, "gcs")
    glucose = vital(case, "glucose")
    temp_measured = temp is not None
    if temp is None and present(findings, "fiebre"):
        temp = 38.5
    if spo2 is not None and spo2 < 92:
        findings = {**findings, "hipoxia": "presente"}
    if temp is not None and temp >= 38.0:
        findings = {**findings, "fiebre": "presente"}
    if sbp is not None and (sbp >= 180 or (dbp or 0) >= 120):
        findings = {**findings, "hipertension": "presente"}
    # En embarazo o puerperio el umbral de hipertensión es 140/90 mmHg (ACOG PB 222 / ISSHP 2021).
    if pregnant and sbp is not None and (sbp >= 140 or (dbp or 0) >= 90):
        findings = {**findings, "hipertension": "presente"}
    if pregnant and sbp is not None and (sbp >= 160 or (dbp or 0) >= 110):
        findings = {**findings, "pa_severa_embarazo": "presente", "hipertension": "presente"}
    low_sbp = hypotension_threshold(years, days)
    if sbp is not None and sbp < low_sbp:
        findings = {**findings, "hipotension": "presente", "shock": "presente"}
    if gcs is not None and gcs < 15:
        findings = {**findings, "alteracion_conciencia": "presente"}
    if glucose is not None and glucose >= 250:
        findings = {**findings, "hiperglucemia": "presente"}
    low_glucose = 47 if days is not None and days <= 28 else 70
    if glucose is not None and glucose < low_glucose:
        findings = {**findings, "hipoglucemia": "presente"}
    return {
        "findings": findings,
        "years": years,
        "days": days,
        "sex": sex,
        "pregnant": pregnant,
        "spo2": spo2,
        "sbp": sbp,
        "low_sbp": low_sbp,
        "low_glucose": low_glucose,
        "dbp": dbp,
        "hr": hr,
        "rr": rr,
        "temp": temp,
        "temp_measured": temp_measured,
        "gcs": gcs,
        "glucose": glucose,
        "neonate": days is not None and days <= 28,
        "infant": (days is not None and days < 365) or (years is not None and years < 1),
        "child": years is not None and years < 18,
        "older": years is not None and years >= 50,
        "older65": years is not None and years >= 65,
        "level": int(case.get("nivel_atencion") or case.get("care_level") or 2),
        "resources": case.get("recursos") or case.get("resources") or {},
    }


_FEMALE_ONLY = re.compile(
    r"\b(embarazo|ectopico|\w*ovari\w*|uterin\w*|preeclampsia|eclampsia|hellp|endometri\w*|pelvica inflamatoria|"
    r"vaginitis|vulvovaginitis|placenta\w*|gestacional|hemorragia posparto|aborto)\b"
)
_MALE_ONLY = re.compile(r"\b(testicular|prostat\w*|epididimitis|orquitis)\b")


def _sex_allows(diff: dict[str, Any], ctx: dict[str, Any]) -> bool:
    """Descarta diagnósticos imposibles para el sexo registrado. Los nombres mixtos se conservan."""
    name = normalize(diff.get("name") or "")
    female, male = bool(_FEMALE_ONLY.search(name)), bool(_MALE_ONLY.search(name))
    if female == male:
        return True
    if ctx.get("sex") == "M":
        return not female
    if ctx.get("sex") == "F":
        # "Prostatitis o infección urinaria" conserva una parte válida en mujeres.
        return not male or " o infeccion" in name or name.startswith("hernia")
    return True


def _score_differential(diff: dict[str, Any], findings: dict[str, str], ctx: dict[str, Any]) -> dict[str, Any]:
    score = float(diff.get("base") or 1)
    supports: list[str] = []
    against: list[str] = []
    for rule in diff.get("supports") or []:
        key = rule.get("finding")
        weight = float(rule.get("weight") or 1)
        reason = rule.get("reason") or key
        if key == "edad_mayor_50" and ctx.get("older"):
            score += weight
            supports.append(reason)
        elif key == "embarazo" and ctx.get("pregnant"):
            score += weight
            supports.append(reason)
        elif key == "neonato" and ctx.get("neonate"):
            score += weight
            supports.append(reason)
        elif key == "nino" and ctx.get("child"):
            score += weight
            supports.append(reason)
        elif key == "mujer" and ctx.get("sex") == "F":
            score += weight
            supports.append(reason)
        elif key == "spo2_baja" and ctx.get("spo2") is not None and ctx["spo2"] < 92:
            score += weight
            supports.append(f"{reason} (SpO2 {ctx['spo2']:.0f} %)")
        elif key == "hipotension" and ctx.get("sbp") is not None and ctx["sbp"] < ctx["low_sbp"]:
            score += weight
            supports.append(reason)
        elif present(findings, key):
            score += weight
            supports.append(reason)
        elif denied(findings, key):
            score -= max(0.5, weight * 0.4)
            against.append(f"Niega o no presenta: {reason}")
    for rule in diff.get("against") or []:
        key = rule.get("finding")
        weight = float(rule.get("weight") or 1)
        reason = rule.get("reason") or key
        if present(findings, key) or (key == "embarazo" and ctx.get("pregnant")):
            score -= weight
            against.append(reason)
    if diff.get("requires_pregnancy") and not ctx.get("pregnant"):
        score -= 8
        against.append("No hay embarazo o puerperio documentado.")
    if diff.get("pediatric_only") and ctx.get("years") is not None and ctx["years"] >= 18:
        score -= 10
    if diff.get("adult_only") and ctx.get("child"):
        score -= 6
    if not supports:
        supports.append(diff.get("default_support") or "Compatible con el motivo de consulta; faltan datos para confirmarlo o descartarlo.")
    if not against:
        against.append("No hay un dato que lo descarte todavía; requiere correlación clínica.")
    likelihood = "alta" if score >= 7 else "moderada" if score >= 4 else "baja"
    if diff.get("kind") == "cant_miss" and score < 4:
        likelihood = "no se puede descartar aún"
    return {
        "name": diff["name"],
        "score": round(score, 2),
        "supports": supports[:4],
        "against": against[:3],
        "likelihood": likelihood,
        "reasoning": diff.get("reasoning") or f"{diff['name']}: se ponderan hallazgos a favor y en contra del motivo de consulta.",
        "kind": diff.get("kind") or "common",
        "suggested_test": diff.get("suggested_test") or "Correlacionar con anamnesis, examen y recursos disponibles.",
        "id": diff.get("id"),
    }


# Combinaciones que alertan siempre, aunque el motivo no se reconozca.
# (id, título, alternativas; cada alternativa exige todos sus hallazgos, acción)
GLOBAL_FLAGS: list[tuple[str, str, tuple[tuple[str, ...], ...], str]] = [
    ("RF-G-TOXICO", "Exposición a plaguicida u otro tóxico", (("plaguicida_h",),),
     "Retire la ropa contaminada, use protección, busque signos colinérgicos y llame a la línea toxicológica."),
    ("RF-G-OBSTRUCCION", "Posible obstrucción intestinal", (("no_gases", "vomito"), ("no_gases", "distension"), ("vomito", "distension")),
     "Ayuno, líquidos, imagen y valoración quirúrgica. No dé laxantes."),
    ("RF-G-NECROSIS", "Necrosis de una extremidad", (("necrosis_pie",),), "Valoración vascular y quirúrgica urgente."),
    ("RF-G-ABDOMEN-EMBARAZO", "Útero tenso con sangrado: posible desprendimiento de placenta", (("utero_duro_h",),),
     "Emergencia obstétrica: monitoría fetal, accesos venosos y obstetricia inmediata."),
    ("RF-G-SCA", "Posible síndrome coronario agudo",
     (("dolor_toracico", "diaforesis"), ("dolor_toracico", "irradiacion_brazo"), ("epigastralgia", "diaforesis"), ("pirosis", "diaforesis"),
      ("dolor_mandibula", "diaforesis"), ("dolor_mandibula", "disnea"), ("dolor_mandibula", "dolor_toracico")),
     "Tome ECG en los primeros 10 minutos."),
    ("RF-G-ACV", "Posible ataque cerebrovascular", (("deficit_focal",), ("disartria",), ("asimetria_facial", "brazo_sin_fuerza"), ("brazo_sin_fuerza", "cefalea")),
     "Registre la última hora en que se vio bien, mida glucometría y active la ruta de ACV."),
    ("RF-G-TORAX", "Dolor torácico con dificultad para respirar", (("dolor_toracico", "disnea"),),
     "Mida SpO2 y signos vitales y tome ECG; descarte síndrome coronario, embolia pulmonar y neumotórax."),
    ("RF-G-DISNEA-SUBITA", "Dificultad para respirar de inicio súbito", (("disnea", "inicio_subito"), ("disnea", "dolor_subito")),
     "Mida SpO2 y ausculte ya; descarte embolia pulmonar, neumotórax, anafilaxia y cuerpo extraño."),
    ("RF-G-ATRAGANTAMIENTO", "Posible cuerpo extraño en la vía aérea",
     (("atragantamiento_h", "cianosis"), ("atragantamiento_h", "sincope"), ("atragantamiento_h", "disnea"), ("atragantamiento_h", "estridor")),
     "Si no puede toser, hablar o llorar, inicie maniobras de desobstrucción. Valoración urgente aunque haya mejorado."),
    ("RF-G-DESHIDRATACION", "Posible deshidratación importante",
     (("llanto_sin_lagrimas", "diarrea"), ("llanto_sin_lagrimas", "vomito"), ("llanto_sin_lagrimas", "oliguria"), ("oliguria", "diarrea"),
      ("oliguria", "vomito"), ("ojos_hundidos", "diarrea"), ("ojos_hundidos", "vomito")),
     "Clasifique la hidratación ahora e inicie el plan que corresponda."),
    ("RF-G-ECTOPICO", "Atraso menstrual con dolor o sangrado: posible embarazo ectópico",
     (("atraso_menstrual", "dolor_pelvico"), ("atraso_menstrual", "dolor_abdominal"), ("atraso_menstrual", "sangrado_vaginal"), ("atraso_menstrual", "sincope")),
     "Prueba de embarazo inmediata y ecografía; si hay inestabilidad, traslado urgente."),
    ("RF-G-POSPARTO", "Sangrado abundante después del parto", (("posparto_h", "sangrado_abundante"),),
     "Active código rojo: masaje uterino, oxitocina, dos accesos venosos y cuantifique el sangrado."),
    ("RF-G-TIRAJE", "Trabajo respiratorio aumentado", (("tiraje",), ("disnea", "cianosis")), "Mida SpO2, dé oxígeno si lo necesita y trate la causa de inmediato."),
    ("RF-G-INMUNO", "Fiebre en paciente con defensas bajas", (("fiebre", "inmunosupresion"),), "Hemograma y cultivos urgentes; no retrase el antibiótico si hay neutropenia."),
    ("RF-G-PUERPERIO", "Fiebre después del parto", (("posparto_h", "fiebre"),), "Descarte endometritis y sepsis puerperal hoy."),
    ("RF-G-TABLA", "Abdomen en tabla: posible perforación", (("rigidez_abdominal", "dolor_abdominal"), ("rigidez_abdominal", "dolor_subito"), ("rigidez_abdominal", "inicio_subito")),
     "Ayuno, accesos venosos, imagen y cirugía de inmediato."),
    ("RF-G-PALPITACIONES", "Palpitaciones con desmayo", (("palpitaciones", "sincope"),), "Monitor y ECG inmediatos."),
    ("RF-G-EMBARAZO-SANGRADO", "Sangrado en el embarazo", (("embarazo_h", "sangrado_abundante"), ("embarazo_h", "sangrado_vaginal")),
     "Signos vitales, edad gestacional y ecografía. No haga tacto vaginal hasta descartar placenta previa."),
    ("RF-G-ORTOPNEA", "Falta de aire al acostarse", (("disnea", "ortopnea"), ("disnea", "espuma_rosada_h")), "Descarte edema pulmonar: SpO2, auscultación y ECG ahora."),
    ("RF-G-HEMOPTISIS", "Tos con sangre", (("hemoptisis",),), "Cuantifique el sangrado, mida SpO2 y descarte embolia pulmonar y tuberculosis."),
    ("RF-G-TCE", "Golpe o caída con signos de riesgo",
     (("caida_reciente", "vomito"), ("caida_reciente", "anticoagulacion"), ("trauma", "anticoagulacion"), ("golpe_cabeza_h", "anticoagulacion"), ("golpe_cabeza_h", "vomito")),
     "Glasgow, pupilas y TC de cráneo según reglas; revierta el anticoagulante si hay sangrado."),
    ("RF-G-INGESTA", "Ingestión de un tóxico o de muchas pastillas", (("ingesta_grave_h",),), "Identifique sustancia, cantidad y hora; línea toxicológica. Pregunte por intención suicida."),
    ("RF-G-ELECTRICA", "Descarga eléctrica con síntomas", (("corriente_h", "palpitaciones"), ("corriente_h", "sincope"), ("corriente_h", "quemadura"), ("corriente_h", "dolor_toracico")),
     "ECG y monitor; busque quemadura profunda y rabdomiólisis."),
    ("RF-G-FONTANELA", "Fontanela hundida", (("fontanela_hundida_h",),), "Evalúe deshidratación grave de inmediato."),
    ("RF-G-HEMATURIA", "Orina con coágulos o sin salida de orina", (("hematuria_coagulos_h",),), "Descarte retención por coágulos; sonda de tres vías si corresponde."),
    ("RF-G-MECONIO", "Líquido amniótico verde", (("liquido_verde_h",),), "Monitoría fetal y obstetricia ahora."),
    ("RF-G-FASCITIS", "Posible infección necrosante de piel", (("necrosante_h",),), "Valoración quirúrgica inmediata, antibiótico y líquidos."),
    ("RF-G-SIN-EXPLICACION", "Lesión sin explicación clara", (("equimosis", "mecanismo_no_explicado"), ("quemadura", "mecanismo_no_explicado"), ("trauma", "mecanismo_no_explicado"), ("rechazo_marcha", "mecanismo_no_explicado")),
     "Examine todo el cuerpo, considere maltrato y active la ruta de protección si corresponde."),
    ("RF-G-TRUENO", "Cefalea en trueno: posible hemorragia subaracnoidea", (("inicio_thunderclap",),),
     "TC de cráneo sin contraste urgente."),
    ("RF-G-MENINGITIS", "Posible meningitis", (("fiebre", "rigidez_nuca"),),
     "No retrase el antibiótico por la punción lumbar o la imagen."),
    ("RF-G-SUICIDIO", "Riesgo suicida: no dejar solo al paciente", (("ideacion_suicida",), ("plan_suicida",)),
     "Acompañamiento permanente, retire medios letales y solicite salud mental hoy."),
    ("RF-G-HEMORRAGIA", "Sangrado digestivo", (("hematemesis",), ("melena",)),
     "Accesos venosos, hemograma, pruebas cruzadas y endoscopia según gravedad."),
    ("RF-G-ANAFILAXIA", "Posible anafilaxia", (("urticaria", "disnea"), ("ronchas", "disnea"), ("urticaria", "hipotension"), ("ronchas", "hipotension"), ("angioedema", "disnea"),
      ("angioedema", "urticaria"), ("angioedema", "ronchas"), ("angioedema", "vomito"), ("angioedema", "sincope")),
     "Adrenalina intramuscular inmediata en la cara lateral del muslo."),
    ("RF-G-ANGIOEDEMA", "Hinchazón de labios, lengua o garganta: vía aérea en riesgo", (("angioedema",),),
     "Vigile la vía aérea. Si hay dificultad para respirar, hipotensión, vómito o ronchas, trate como anafilaxia."),
    ("RF-G-EXTREMIDAD", "Posible isquemia aguda de extremidad", (("pierna_fria_palida",),), "Compruebe pulsos y consulte a cirugía vascular de inmediato."),
    ("RF-G-VISION", "Pérdida visual súbita", (("perdida_vision_h",), ("cortina_vision",)), "Oftalmología el mismo día; descarte ACV."),
    ("RF-G-MEDULA", "Posible compresión medular o debilidad aguda progresiva",
     (("nivel_sensitivo",), ("debilidad_ascendente",), ("arreflexia",)), "Examine reflejos, nivel sensitivo y esfínteres; vigile la respiración."),
    ("RF-G-ESCROTO", "Escroto agudo: sospecha de torsión", (("dolor_escrotal",),), "Valoración quirúrgica inmediata."),
    ("RF-G-SEPTICA", "Posible artritis séptica", (("articulacion_caliente", "fiebre"),), "Artrocentesis antes del antibiótico."),
    ("RF-G-SJS", "Posible Stevens-Johnson / NET", (("mucosas_afectadas", "fiebre"), ("mucosas_afectadas", "medicamento_nuevo")),
     "Suspenda el fármaco sospechoso y hospitalice."),
    ("RF-G-OJO", "Ojo rojo doloroso con halos o vómito", (("ojo_rojo_doloroso", "ojo_doloroso_halos"), ("ojo_rojo_doloroso", "vomito")),
     "Mida presión intraocular: posible glaucoma agudo."),
    ("RF-G-HERNIA", "Hernia posiblemente incarcerada", (("hernia_incarcerada",),), "Valoración quirúrgica urgente; no fuerce la reducción."),
    ("RF-G-CONCIENCIA", "Alteración aguda de la conciencia", (("alteracion_conciencia",),), "Glucometría, SpO2 y signos vitales inmediatos."),
    ("RF-G-TEP", "Posible embolia pulmonar", (("disnea", "pierna_hinchada_unilateral"), ("disnea", "inmovilidad_reciente"), ("disnea", "cirugia_reciente")), "Evalúe probabilidad de embolia pulmonar ahora."),
    ("RF-G-HEMATO", "Palidez con sangrado en piel", (("palidez", "equimosis"), ("palidez", "petequias"), ("fiebre", "petequias")),
     "Hemograma con frotis hoy; si hay fiebre, descarte meningococcemia y dengue grave."),
]


_LABELS = {
    "dolor_toracico": "dolor torácico", "irradiacion_brazo": "irradiación al brazo", "deficit_focal": "déficit focal",
    "asimetria_facial": "asimetría facial", "inicio_thunderclap": "cefalea de inicio explosivo", "rigidez_nuca": "rigidez de nuca",
    "ideacion_suicida": "ideas de muerte o suicidio", "plan_suicida": "plan, medio o intento suicida", "hipotension": "hipotensión",
    "pierna_fria_palida": "extremidad fría o pálida", "perdida_vision_h": "pérdida de visión", "cortina_vision": "cortina o destellos en la visión",
    "debilidad_ascendente": "debilidad de piernas", "articulacion_caliente": "articulación caliente", "mucosas_afectadas": "mucosas o piel desprendida",
    "ojo_doloroso_halos": "halos alrededor de las luces", "hernia_incarcerada": "hernia que no reduce", "vomito": "vómito",
    "alteracion_conciencia": "alteración de conciencia", "pierna_hinchada_unilateral": "hinchazón de una pierna", "no_gases": "no elimina gases",
    "distension": "distensión abdominal", "necrosis_pie": "necrosis", "plaguicida_h": "contacto con plaguicida o tóxico",
    "dolor_mandibula": "dolor de mandíbula", "inicio_subito": "inicio súbito", "dolor_subito": "inicio súbito", "atragantamiento_h": "atragantamiento",
    "llanto_sin_lagrimas": "llanto sin lágrimas", "oliguria": "orina poco", "atraso_menstrual": "atraso menstrual", "dolor_pelvico": "dolor pélvico",
    "necrosante_h": "piel morada con ampollas o dolor desproporcionado", "mecanismo_no_explicado": "mecanismo no explicado", "rechazo_marcha": "no apoya la pierna", "posparto_h": "parto reciente", "embarazo_h": "embarazo",
    "espuma_rosada_h": "tos con espuma", "golpe_cabeza_h": "golpe en la cabeza", "caida_reciente": "caída", "anticoagulacion": "anticoagulante",
    "ingesta_grave_h": "ingestión referida", "corriente_h": "descarga eléctrica", "fontanela_hundida_h": "fontanela hundida",
    "hematuria_coagulos_h": "orina con coágulos", "liquido_verde_h": "líquido verde", "rigidez_abdominal": "abdomen rígido", "inmunosupresion": "defensas bajas", "sangrado_abundante": "sangrado abundante",
    "angioedema": "hinchazón de labios, lengua o garganta", "cirugia_reciente": "cirugía reciente", "brazo_sin_fuerza": "pérdida de fuerza en una extremidad",
    "sincope": "desmayo", "utero_duro_h": "abdomen o útero duro", "pirosis": "ardor epigástrico",
}


def finding_label(key: str) -> str:
    return _LABELS.get(key, key.replace("_", " "))


def _red_flags(complaints: list[dict[str, Any]], findings: dict[str, str], ctx: dict[str, Any], case: dict[str, Any]) -> list[dict[str, Any]]:
    flags: list[dict[str, Any]] = []
    seen: set[str] = set()

    def add(flag_id: str, label: str, reason: str, severity: str = "alta", action: str | None = None) -> None:
        if flag_id in seen or any(flag["label"] == label for flag in flags):
            return
        seen.add(flag_id)
        flags.append(
            {
                "id": flag_id,
                "rule_id": flag_id,
                "label": label,
                "reason": reason,
                "severity": severity,
                "source": "reasoner",
                "immediate_action": action or reason,
                "suggested_action": action or reason,
            }
        )

    if ctx.get("spo2") is not None and ctx["spo2"] < 90:
        add("RF-HIPOXEMIA", "Hipoxemia (SpO2 < 90 %)", f"SpO2 {ctx['spo2']:.0f} %. Oxígeno y evaluación urgente de la causa.", "critica")
    if ctx.get("sbp") is not None and ctx["sbp"] < ctx["low_sbp"]:
        add("RF-HIPOTENSION", "Hipotensión / posible choque", f"PA sistólica {ctx['sbp']:.0f} mmHg.", "critica")
    if ctx.get("gcs") is not None and ctx["gcs"] <= 8:
        add("RF-GCS", "Glasgow ≤ 8", "Proteger vía aérea y trasladar a un nivel con soporte avanzado.", "critica")
    if ctx.get("glucose") is not None and ctx["glucose"] < ctx["low_glucose"]:
        add("RF-HIPOGLUCEMIA", "Hipoglucemia", f"Glucometría {ctx['glucose']:.0f} mg/dL. Corregir de inmediato.", "critica")

    for flag_id, label, options, action in GLOBAL_FLAGS:
        for keys in options:
            if all(present(findings, key) for key in keys):
                reason_text = "Hallazgos: " + ", ".join(finding_label(key) for key in keys) + "."
                add(flag_id, label, reason_text, "critica", action)
                break

    adult = ctx.get("years") is not None and ctx["years"] >= 18
    if adult and ctx.get("rr") is not None and (ctx["rr"] >= 30 or ctx["rr"] <= 8):
        add("RF-FR", "Frecuencia respiratoria crítica", f"FR {ctx['rr']:.0f}/min. Evalúe vía aérea, ventilación y sepsis.", "critica")
    if adult and ctx.get("hr") is not None and (ctx["hr"] >= 131 or ctx["hr"] <= 40):
        add("RF-FC", "Frecuencia cardiaca crítica", f"FC {ctx['hr']:.0f}/min. Tome ECG y busque causa inmediata.", "critica")
    if ctx.get("temp") is not None and (ctx["temp"] >= 40.5 or ctx["temp"] < 35):
        add("RF-TEMP", "Temperatura extrema", f"Temperatura {ctx['temp']:.1f} °C. Confirme temperatura central e inicie manejo.", "critica")
    if ctx.get("days") is not None and ctx["days"] <= 90 and ctx.get("temp_measured") and ctx["temp"] >= 38:
        add("RF-FIEBRE-LACTANTE", "Fiebre en menor de 3 meses (incluye neonato)", "Riesgo de infección bacteriana grave aunque se vea bien: evaluación hospitalaria.", "critica")
    if ctx.get("glucose") is not None and ctx["glucose"] >= 600:
        add("RF-HIPERGLUCEMIA", "Hiperglucemia extrema", f"Glucometría {ctx['glucose']:.0f} mg/dL. Busque estado hiperosmolar o cetoacidosis.", "critica")

    for complaint in complaints:
        for flag in complaint.get("red_flags") or []:
            keys = flag.get("findings") or []
            hit = False
            reasons = []
            for key in keys:
                if key == "edad_mayor_50" and ctx.get("older"):
                    hit = True
                    reasons.append("edad mayor de 50 años")
                elif key == "edad_mayor_65" and ctx.get("older65"):
                    hit = True
                    reasons.append("edad mayor de 65 años")
                elif key == "embarazo" and ctx.get("pregnant"):
                    hit = True
                    reasons.append("embarazo o puerperio")
                elif key == "neonato" and ctx.get("neonate"):
                    hit = True
                    reasons.append("neonato")
                elif key == "spo2_baja" and ctx.get("spo2") is not None and ctx["spo2"] < 92:
                    hit = True
                    reasons.append(f"SpO2 {ctx['spo2']:.0f} %")
                elif key == "pa_severa" and ctx.get("sbp") is not None and (ctx["sbp"] >= 160 or (ctx.get("dbp") or 0) >= 110):
                    hit = True
                    reasons.append("presión arterial en rango severo")
                elif present(findings, key):
                    hit = True
                    reasons.append(flag.get("label") or key)
            mode = flag.get("match") or "any"
            if mode == "all":
                hit = bool(keys) and all(
                    (k == "edad_mayor_50" and ctx.get("older"))
                    or (k == "embarazo" and ctx.get("pregnant"))
                    or (k == "neonato" and ctx.get("neonate"))
                    or present(findings, k)
                    for k in keys
                )
            if hit:
                add(
                    flag.get("id") or flag.get("label"),
                    flag.get("label") or "Bandera roja",
                    flag.get("reason") or "; ".join(reasons),
                    flag.get("severity") or "alta",
                    flag.get("action"),
                )
    return flags


def case_findings(case: dict[str, Any]) -> dict[str, str]:
    """Hallazgos del texto libre más las respuestas Sí/No a las preguntas del motivo."""
    answers = case.get("hallazgos_contexto") or {}
    findings = extract_findings(case_blob({k: v for k, v in case.items() if k != "hallazgos_contexto"}))
    if isinstance(answers, dict):
        for key, value in answers.items():
            answer = normalize(str(value))
            if answer in {"si", "true"}:
                findings[key] = "presente"
            elif answer in {"no", "false"}:
                findings[key] = "negado"
    return findings


def suggest_scales(case: dict[str, Any], module_id: str, complaints: list[dict[str, Any]] | None = None) -> list[dict[str, Any]]:
    findings = case_findings(case)
    ctx = _context_flags(case, findings)
    findings = ctx["findings"]
    complaints = complaints if complaints is not None else detect_complaints(case, module_id)
    suggested: list[dict[str, Any]] = []
    seen: set[str] = set()
    for complaint in complaints:
        for item in complaint.get("scales") or []:
            scale_id = item.get("id")
            if not scale_id or scale_id in seen:
                continue
            modules = item.get("modules")
            if modules and module_id not in modules:
                continue
            when = item.get("when") or []
            if when and not any(
                present(findings, key)
                or (key == "embarazo" and ctx.get("pregnant"))
                or (key == "nino" and ctx.get("child"))
                or (key == "siempre")
                for key in when
            ):
                if "siempre" not in when:
                    continue
            seen.add(scale_id)
            suggested.append(
                {
                    "id": scale_id,
                    "reason": item.get("reason") or "Puede ayudar a estratificar este motivo de consulta.",
                    "optional": True,
                }
            )
    return suggested


def contextual_fields(case: dict[str, Any], module_id: str) -> list[dict[str, Any]]:
    complaints = detect_complaints(case, module_id)
    fields: list[dict[str, Any]] = []
    seen: set[str] = set()
    for complaint in complaints:
        for field in complaint.get("fields") or []:
            if field.get("id") in seen:
                continue
            seen.add(field["id"])
            fields.append(field)
    return fields


def _resources(ctx: dict[str, Any]) -> dict[str, bool]:
    level = int(ctx.get("level") or 2)
    raw = ctx.get("resources") or {}
    defaults = {
        1: {"laboratorio": False, "imagenes": False, "oxigeno": True, "especialistas": False, "quirofano": False, "uci": False, "medicamentos_clave": True},
        2: {"laboratorio": True, "imagenes": False, "oxigeno": True, "especialistas": False, "quirofano": False, "uci": False, "medicamentos_clave": True},
        3: {"laboratorio": True, "imagenes": True, "oxigeno": True, "especialistas": True, "quirofano": True, "uci": False, "medicamentos_clave": True},
        4: {"laboratorio": True, "imagenes": True, "oxigeno": True, "especialistas": True, "quirofano": True, "uci": True, "medicamentos_clave": True},
    }
    base = dict(defaults.get(level, defaults[2]))
    for key, value in raw.items():
        if isinstance(value, bool):
            base[key] = value
    return base


def _plan(complaints: list[dict[str, Any]], ctx: dict[str, Any], flags: list[dict[str, Any]]) -> dict[str, list[str]]:
    resources = _resources(ctx)
    level = int(ctx.get("level") or 2)
    now: list[str] = []
    refer: list[str] = []
    workup: list[str] = []
    questions: list[str] = []
    if flags:
        now.append("Atienda primero las banderas rojas: estabilice vía aérea, respiración y circulación, y no retrase el traslado si hay amenaza vital.")
    for complaint in complaints:
        questions.extend(complaint.get("questions") or [])
        management = complaint.get("management") or {}
        now.extend(management.get("now") or [])
        workup.extend(management.get("workup_basic") or [])
        if resources.get("laboratorio"):
            workup.extend(management.get("workup_lab") or [])
        else:
            refer.append("No hay laboratorio en este nivel: si el diagnóstico depende de un examen (por ejemplo hemograma, troponina, uroanálisis o prueba de embarazo), remita o tome la muestra y envíela según la red.")
        if resources.get("imagenes"):
            workup.extend(management.get("workup_imaging") or [])
        else:
            imaging = management.get("workup_imaging") or []
            if imaging:
                refer.append("En este nivel no hay imágenes. Si el cuadro sugiere que hacen falta, remita a un centro que sí las tenga.")
        if level <= 2 and (flags or complaint.get("id") in {"dolor_toracico", "deficit_focal", "trauma"}):
            refer.append("El nivel de atención es limitado para confirmar o tratar este cuadro: estabilice y remita a un nivel superior.")
        if resources.get("oxigeno") and ctx.get("spo2") is not None and ctx["spo2"] < 92:
            now.append("Administre oxígeno titulado para SpO2 ≥ 92 % (88–92 % si hay riesgo de retención de CO2) y reevalúe.")
        elif ctx.get("spo2") is not None and ctx["spo2"] < 92:
            refer.append("Hay hipoxemia y no hay oxígeno disponible: remisión inmediata.")
        refer.extend(management.get("refer") or [])
        if level >= 3 and resources.get("imagenes"):
            now.append("Hay imágenes disponibles en este nivel: solicite solo las que cambien la conducta y no retrasen una emergencia.")
        if level >= 4 and (management.get("level4") or []):
            now.extend(management.get("level4") or [])
        if level <= 1:
            now.extend(management.get("level1") or [])
    # Unique preserve order
    def uniq(items: list[str]) -> list[str]:
        out = []
        seen = set()
        for item in items:
            text = " ".join(str(item).split())
            if text and text not in seen:
                seen.add(text)
                out.append(text)
        return out

    if not now:
        now = [
            "Complete anamnesis y examen físico dirigidos al motivo de consulta.",
            "Registre signos vitales y reevalúe si el paciente empeora.",
        ]
    if not refer:
        refer = ["Remita si aparecen banderas rojas, si el paciente no mejora o si el estudio necesario no está disponible en este nivel."]
    return {
        "now": uniq(now)[:8],
        "refer": uniq(refer)[:8],
        "workup": uniq(workup)[:8],
        "questions": uniq(questions)[:8],
    }


def reason(case: dict[str, Any], module_id: str) -> dict[str, Any]:
    findings = case_findings(case)
    ctx = _context_flags(case, findings)
    findings = ctx["findings"]
    complaints = detect_complaints(case, module_id)
    catalog_fallback = None
    if not complaints:
        # Motivo no catalogado: no inventar un síndrome ajeno.
        catalog_fallback = {
            "id": "no_clasificado",
            "label": case.get("chief_complaint") or case.get("motivo_consulta") or "Consulta",
            "differentials": [
                {
                    "id": "por_caracterizar",
                    "name": "Cuadro por caracterizar según el motivo de consulta",
                    "base": 2,
                    "kind": "common",
                    "supports": [],
                    "against": [],
                    "reasoning": "El motivo no coincidió con un síndrome catalogado. Hay que ampliar la anamnesis antes de cerrar diferenciales.",
                },
                {
                    "id": "emergencia",
                    "name": "Emergencia no descartada por falta de datos",
                    "base": 1.5,
                    "kind": "cant_miss",
                    "supports": [],
                    "against": [],
                },
            ],
            "red_flags": [],
            "scales": [],
            "questions": [
                "¿Cuál es el síntoma principal, desde cuándo y cómo empezó?",
                "¿Hay signos de alarma: dificultad para respirar, dolor intenso, sangrado, alteración de conciencia o fiebre alta?",
            ],
            "management": {
                "now": ["Tome signos vitales, precise el motivo con las palabras del paciente y busque signos de alarma."],
                "workup_basic": ["Examen físico completo dirigido"],
                "refer": ["Remita si hay inestabilidad o si no puede descartar una emergencia con los recursos locales."],
            },
            "fields": [],
            "sources": [],
        }
        complaints = [catalog_fallback]

    ranked: list[dict[str, Any]] = []
    seen_names: set[str] = set()
    for complaint in complaints:
        for diff in complaint.get("differentials") or []:
            if not _sex_allows(diff, ctx):
                continue
            scored = _score_differential(diff, findings, ctx)
            key = normalize(scored["name"])
            if key in seen_names:
                continue
            seen_names.add(key)
            ranked.append(scored)
    ranked.sort(key=lambda item: (item["score"], 1 if item.get("kind") == "cant_miss" else 0), reverse=True)
    primary_names = {normalize(diff["name"]) for diff in (complaints[0].get("differentials") or [])}
    primary_ranked = [item for item in ranked if normalize(item["name"]) in primary_names] or ranked
    top = primary_ranked[:6]
    # Los no omitibles que quedaron fuera se agregan al final; no desplazan a los más probables.
    top += [item for item in primary_ranked[6:] if item.get("kind") == "cant_miss"][:4]
    # Con dos motivos ("dolor torácico y pierna hinchada"), lo grave del segundo también se muestra.
    top += [
        item for item in ranked
        if item not in top and item not in primary_ranked and item.get("kind") == "cant_miss" and item["score"] >= 4
    ][:3]
    # Y de cada motivo adicional se muestra al menos su causa más probable.
    for complaint in complaints[1:]:
        names = {normalize(diff["name"]) for diff in complaint.get("differentials") or []}
        best = next((item for item in ranked if normalize(item["name"]) in names), None)
        if best and best not in top:
            top.append(best)
    flags = _red_flags(complaints, findings, ctx, case)
    scales = suggest_scales(case, module_id, complaints)
    plan = _plan(complaints, ctx, flags)
    missing = []
    if ctx.get("years") is None and ctx.get("days") is None:
        missing.append("Falta la edad: cambia los diferenciales, las banderas rojas y las dosis.")
    if ctx.get("sex") not in {"M", "F"}:
        missing.append("Falta el sexo: cambia los diferenciales, sobre todo en dolor abdominal y pélvico.")
    if module_id == "cirugia-general" and ctx.get("child"):
        missing.append("Paciente menor de 18 años: el contenido de Cirugía General es de adultos. Use también Pediatría.")
    if vital(case, "bp_sys") is None:
        missing.append("Falta la presión arterial: es útil, pero no bloquea el análisis.")
    if vital(case, "spo2") is None:
        missing.append("Falta la SpO2: conviene medirla si hay síntomas respiratorios, fiebre o mal estado general.")
    if module_id == "pediatria" and case.get("weight_kg") in (None, ""):
        missing.append("Falta el peso en kg. Es recomendable para cualquier orientación de dosis; el análisis puede continuar sin él.")
    if ctx.get("sex") == "F" and (ctx.get("years") or 0) >= 10 and (ctx.get("years") or 99) <= 50:
        if not case.get("pregnancy_status") and not case.get("pregnancy_test_result") and not ctx.get("pregnant"):
            if any(item.get("id") in {"cefalea", "dolor_abdominal", "sangrado_vaginal", "dolor_pelvico", "sincope"} for item in complaints):
                missing.append("En mujer en edad fértil conviene confirmar si hay embarazo. No es obligatorio para analizar, pero cambia el diferencial.")
    complaint_labels = [item.get("label") for item in complaints]
    summary_bits = [
        f"Motivo de consulta interpretado: {', '.join(complaint_labels)}.",
        f"Hallazgos reconocidos: {', '.join(k.replace('_', ' ') for k, v in findings.items() if v == 'presente') or 'aún escasos'}.",
    ]
    if any(item.get("from_other_module") for item in complaints):
        note = "El motivo pertenece a otra especialidad: se usó su contenido. Considere cambiar de módulo."
        summary_bits.append(note)
        missing.append(note)
    if module_id == "pediatria" and ctx.get("days") is None and (ctx.get("years") is None or ctx["years"] < 1):
        missing.append("Precise la edad en días o meses: en menores de 1 año cambia los diferenciales y las banderas rojas.")
    if any(item.get("learned") for item in complaints):
        summary_bits.append("Un motivo se propuso por casos anteriores firmados en este equipo. Confírmelo.")
    if any(v == "negado" for v in findings.values()):
        summary_bits.append("Se tuvieron en cuenta negaciones explícitas (niega / sin / no).")
    result = {
        "complaints": [
            {"id": item.get("id"), "label": item.get("label"), **({"learned": True} if item.get("learned") else {})}
            for item in complaints
        ],
        "findings": findings,
        "differentials": top,
        "red_flags": flags,
        "suggested_scales": scales,
        "suggested_questions": plan["questions"],
        "suggested_workup": plan["workup"] or ["Examen físico dirigido al motivo de consulta"],
        "plan_now": plan["now"],
        "plan_refer": plan["refer"],
        "contextual_fields": contextual_fields(case, module_id),
        "missing_information": missing,
        "care_level": ctx.get("level"),
        "resources": _resources(ctx),
        "summary": " ".join(summary_bits),
        "notes": PENDING,
        "sources": [src for item in complaints for src in (item.get("sources") or [])],
    }
    return result if module_id == "radiologia" else urgency.add_flag(result, case)


def apply_to_output(output: dict[str, Any], reasoned: dict[str, Any], module_id: str) -> dict[str, Any]:
    """Sustituye diferenciales y planes por el razonamiento clínico y limpia fragmentos crudos."""
    diffs = []
    for item in reasoned.get("differentials") or []:
        if module_id == "cirugia-general":
            diffs.append(
                {
                    "diagnostico": item["name"],
                    "supports": item.get("supports") or [],
                    "against": item.get("against") or [],
                    "suggested_test": item.get("suggested_test") or "Valoración presencial",
                }
            )
        else:
            diffs.append(
                {
                    "name": item["name"],
                    "supports": item.get("supports") or [],
                    "against": item.get("against") or [],
                    "likelihood": item.get("likelihood"),
                    "reasoning": item.get("reasoning"),
                }
            )
    if diffs:
        output["differentials"] = diffs
    existing_flags = list(output.get("red_flags") or [])
    seen = {str(flag.get("label") if isinstance(flag, dict) else flag) for flag in existing_flags}
    for flag in reasoned.get("red_flags") or []:
        if flag.get("label") not in seen:
            existing_flags.append(flag)
            seen.add(flag.get("label"))
    output["red_flags"] = existing_flags
    output["suggested_workup"] = reasoned.get("suggested_workup") or output.get("suggested_workup")
    output["suggested_questions"] = reasoned.get("suggested_questions") or output.get("suggested_questions")
    output["suggested_plan"] = list(reasoned.get("plan_now") or [])
    output["que_hacer_ahora"] = list(reasoned.get("plan_now") or [])
    output["cuando_y_como_remitir"] = list(reasoned.get("plan_refer") or [])
    output["suggested_scales"] = reasoned.get("suggested_scales") or []
    output["care_level"] = reasoned.get("care_level")
    output["clinical_reasoning"] = {
        "complaints": reasoned.get("complaints"),
        "findings": reasoned.get("findings"),
    }
    if reasoned.get("complaints"):
        output["syndrome"] = reasoned["complaints"][0]["id"]
        if module_id == "cirugia-general":
            output["sindrome"] = reasoned["complaints"][0]["id"]
    labels = ", ".join(item.get("label") or "" for item in (reasoned.get("complaints") or []))
    if labels and output.get("case_summary"):
        summary = str(output.get("case_summary"))
        if "Síndrome de trabajo inferido:" in summary:
            summary = summary.split("Síndrome de trabajo inferido:")[0].strip()
        output["case_summary"] = (summary + f" Motivo interpretado: {labels}.").strip()
    missing = []
    seen_missing = set()
    for item in list(output.get("missing_information") or []) + list(reasoned.get("missing_information") or []):
        key = normalize(str(item.get("reason") if isinstance(item, dict) else item))
        # Evita repetir el mismo faltante con redacciones distintas (p. ej. SpO2).
        token = "spo2" if "spo2" in key or "saturacion" in key else key
        if token not in seen_missing:
            seen_missing.add(token)
            missing.append(item)
    output["missing_information"] = missing
    output["notes"] = (
        (output.get("notes") or "")
        + " Razonamiento guiado por el motivo de consulta. Las escalas no llenadas no se usaron. "
        + PENDING
    ).strip()
    # Limpieza de fragmentos RAG o JSON pegados en planes.
    for key in ("suggested_plan", "suggested_workup", "que_hacer_ahora", "cuando_y_como_remitir"):
        cleaned = []
        for item in output.get(key) or []:
            text = item if isinstance(item, str) else str(item)
            if text.strip().startswith("{") or text.strip().startswith("["):
                continue
            if "Respaldo RAG" in text or "__c" in text:
                continue
            cleaned.append(text)
        if cleaned:
            output[key] = cleaned
    return output
