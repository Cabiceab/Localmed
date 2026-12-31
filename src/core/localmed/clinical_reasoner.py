"""Razonamiento clínico determinista guiado por el motivo de consulta.

Funciona sin modelo de lenguaje. Las escalas no llenadas no modifican el
resultado. El contenido es un borrador pendiente de revisión médica.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from localmed.clinical_nlp import (
    age_days,
    age_years,
    case_blob,
    denied,
    extract_findings,
    normalize,
    present,
    vital,
)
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
        for key in ("differentials", "red_flags", "scales", "questions", "sources", "fields"):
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


def detect_complaints(case: dict[str, Any], module_id: str | None = None) -> list[dict[str, Any]]:
    blob = case_blob(case)
    chief_text = normalize(" ".join(str(case.get(key) or "") for key in ("chief_complaint", "motivo_consulta")))
    history_text = normalize(" ".join(str(case.get(key) or "") for key in ("history_present_illness", "enfermedad_actual")))
    complaint_text = (chief_text + " " + history_text).strip()
    years = age_years(case)
    days = age_days(case)
    neonate = days is not None and days <= 28
    child = (years is not None and years < 18) or neonate or module_id == "pediatria"
    adult = not child
    scored: list[tuple[int, dict[str, Any]]] = []
    for item in _complaints():
        gate = AGE_GATED.get(item.get("id"))
        if gate == "neonate" and not neonate and "neonat" not in complaint_text and "recien nacido" not in complaint_text:
            continue
        if gate == "child" and adult and module_id != "pediatria":
            continue
        if gate == "adult" and child:
            continue
        if module_id and item.get("modules") and module_id not in item["modules"]:
            # Los motivos marcados como exclusivos no se ofrecen fuera de su módulo.
            if item.get("module_exclusive"):
                continue
            # Pediatría puede usar motivos generales si el módulo los declara; si no, se omite.
            if module_id == "pediatria" and "pediatria" not in (item.get("modules") or []) and item.get("id") not in {"ictericia", "dolor_abdominal", "vomito_diarrea", "deshidratacion", "tos", "fiebre_nino", "convulsiones", "cefalea", "disuria", "erupcion", "intoxicacion", "odinofagia", "otalgia", "ojo_rojo"}:
                continue
            if module_id == "ginecologia_obstetricia" and "ginecologia_obstetricia" not in (item.get("modules") or []) and item.get("id") not in {"cefalea", "hipertension", "edema", "dolor_abdominal", "disuria", "sincope", "convulsiones"}:
                continue
            if module_id not in {"pediatria", "ginecologia_obstetricia"}:
                continue
        score = 0
        for synonym in item.get("synonyms") or []:
            token = normalize(synonym)
            if not token or token.startswith("___"):
                continue
            if token in chief_text:
                score += 20 + min(len(token), 30)
            elif token in history_text:
                score += 4 + min(len(token), 12)
            elif token in blob:
                score += 2
        if score:
            if module_id and module_id in (item.get("modules") or []):
                score += 2
                # Un motivo propio del módulo activo gana al motivo genérico que comparte palabras.
                if item.get("module_exclusive"):
                    score += 24
            # En Pediatría, un motivo solo pediátrico gana a un síndrome de adulto
            # que comparte el mismo síntoma (disnea, ictericia, tos).
            if module_id == "pediatria" and (item.get("modules") or []) == ["pediatria"]:
                score += 40
            scored.append((score, item))
    scored.sort(key=lambda pair: pair[0], reverse=True)
    if not scored:
        return []
    top = scored[0][0]
    selected = [item for score, item in scored if score >= max(6, top * 0.35)]
    # El motivo escrito por el médico manda sobre síntomas acompañantes.
    allowed_ids = {item["id"] for _, item in scored}
    chief_hits = []
    for item in _complaints():
        if item["id"] not in allowed_ids:
            continue
        if any(normalize(syn) and normalize(syn) in chief_text for syn in item.get("synonyms") or []):
            chief_hits.append(item)
    score_by_id = {item["id"]: score for score, item in scored}
    chief_hits.sort(key=lambda item: score_by_id.get(item["id"], 0), reverse=True)
    specific_chief = [item for item in chief_hits if item["id"] not in GENERIC_IDS]
    score_by_id = {item["id"]: score for score, item in scored}
    specific_chief.sort(key=lambda item: score_by_id.get(item["id"], 0), reverse=True)
    if specific_chief:
        # El sinónimo más largo es el motivo más específico (p. ej. sangrado posmenopáusico antes que menopausia).
        def _syn_len(item: dict[str, Any]) -> int:
            best = 0
            for synonym in item.get("synonyms") or []:
                token = normalize(synonym)
                if token and token in chief_text:
                    best = max(best, len(token))
            return best
        specific_chief = sorted(specific_chief, key=_syn_len, reverse=True)
        selected = specific_chief[:2] + [item for item in selected if item not in specific_chief and item["id"] not in GENERIC_IDS]
    primary = selected[0]["id"] if selected else ""
    if primary and primary not in GENERIC_IDS:
        selected = [item for item in selected if item["id"] == primary or item["id"] not in GENERIC_IDS]
    # únicos
    unique = []
    seen = set()
    for item in selected:
        if item["id"] not in seen:
            seen.add(item["id"])
            unique.append(item)
    return unique[:3]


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
    if sbp is not None and sbp < 90:
        findings = {**findings, "hipotension": "presente", "shock": "presente"}
    if gcs is not None and gcs < 15:
        findings = {**findings, "alteracion_conciencia": "presente"}
    if glucose is not None and glucose >= 250:
        findings = {**findings, "hiperglucemia": "presente"}
    if glucose is not None and glucose < 70:
        findings = {**findings, "hipoglucemia": "presente"}
    return {
        "findings": findings,
        "years": years,
        "days": days,
        "sex": sex,
        "pregnant": pregnant,
        "spo2": spo2,
        "sbp": sbp,
        "dbp": dbp,
        "hr": hr,
        "rr": rr,
        "temp": temp,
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
        elif key == "hipotension" and ctx.get("sbp") is not None and ctx["sbp"] < 90:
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


def _red_flags(complaints: list[dict[str, Any]], findings: dict[str, str], ctx: dict[str, Any], case: dict[str, Any]) -> list[dict[str, Any]]:
    flags: list[dict[str, Any]] = []
    seen: set[str] = set()

    def add(flag_id: str, label: str, reason: str, severity: str = "alta", action: str | None = None) -> None:
        if flag_id in seen:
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
    if ctx.get("sbp") is not None and ctx["sbp"] < 90:
        add("RF-HIPOTENSION", "Hipotensión / posible choque", f"PA sistólica {ctx['sbp']:.0f} mmHg.", "critica")
    if ctx.get("gcs") is not None and ctx["gcs"] <= 8:
        add("RF-GCS", "Glasgow ≤ 8", "Proteger vía aérea y trasladar a un nivel con soporte avanzado.", "critica")
    if ctx.get("glucose") is not None and ctx["glucose"] < 70:
        add("RF-HIPOGLUCEMIA", "Hipoglucemia", f"Glucometría {ctx['glucose']:.0f} mg/dL. Corregir de inmediato.", "critica")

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


def suggest_scales(case: dict[str, Any], module_id: str, complaints: list[dict[str, Any]] | None = None) -> list[dict[str, Any]]:
    findings = extract_findings(case_blob(case))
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
    findings = extract_findings(case_blob(case))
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
    # Si un no-omitible del motivo quedó fuera, entra al final del top sin desplazar al más probable.
    for item in primary_ranked:
        if item.get("kind") == "cant_miss" and item not in top:
            top[-1] = item
            break
    top.sort(key=lambda item: (item["score"], 1 if item.get("kind") == "cant_miss" else 0), reverse=True)
    flags = _red_flags(complaints, findings, ctx, case)
    scales = suggest_scales(case, module_id, complaints)
    plan = _plan(complaints, ctx, flags)
    missing = []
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
        f"Hallazgos reconocidos: {', '.join(k for k, v in findings.items() if v == 'presente') or 'aún escasos'}.",
    ]
    if any(v == "negado" for v in findings.values()):
        summary_bits.append("Se tuvieron en cuenta negaciones explícitas (niega / sin / no).")
    return {
        "complaints": [{"id": item.get("id"), "label": item.get("label")} for item in complaints],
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
