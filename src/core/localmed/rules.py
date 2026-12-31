from __future__ import annotations

import json
import re
import unicodedata
from functools import lru_cache
from typing import Any

from localmed.clinical_nlp import affirmed, canon

OP_ALIASES = {
    "<": "lt",
    "<=": "lte",
    ">": "gt",
    ">=": "gte",
    "==": "eq",
    "!=": "neq",
    "neq": "neq",
    "lt": "lt",
    "lte": "lte",
    "gt": "gt",
    "gte": "gte",
    "eq": "eq",
    "contains": "contains",
}

FIELD_ALIASES = {
    "pas_mmhg": ["pas_mmhg", "vitals.bp_sys", "bp_sys", "clinical_context.vitals_and_labs.pas_mmhg"],
    "pad_mmhg": ["pad_mmhg", "vitals.bp_dia", "bp_dia"],
    "pam_mmhg": ["pam_mmhg"],
    "frecuencia_cardiaca": ["frecuencia_cardiaca", "vitals.hr", "hr"],
    "frecuencia_respiratoria": ["frecuencia_respiratoria", "vitals.rr", "rr"],
    "spo2_pct": ["spo2_pct", "vitals.spo2", "spo2", "clinical_context.vitals_and_labs.spo2_percent"],
    "temperatura_c": ["temperatura_c", "vitals.temp", "temp", "clinical_context.vitals_and_labs.temperature_c"],
    "glucometria_mg_dl": ["glucometria_mg_dl", "vitals.glucose", "glucose"],
    "glasgow": ["glasgow", "vitals.gcs", "gcs"],
    "ecg_12_derivaciones": ["ecg_12_derivaciones", "ecg"],
    "potasio_meq_l": ["potasio_meq_l", "labs.potasio_meq_l"],
    "weight_kg": ["weight_kg", "peso_kg", "peso"],
    "age_days": ["age_days"],
    "age_months": ["age_months"],
    "capillary_refill_sec": ["capillary_refill_sec", "vitals.capillary_refill_sec"],
}

SYNDROME_HINTS = {
    "dolor_toracico": ["dolor toracico", "dolor torácico", "dolor precordial", "opresion toracica", "opresión torácica", "retroesternal"],
    "disnea": ["disnea", "dificultad respiratoria", "ahogo", "ortopnea"],
    "alteracion_estado_conciencia": ["alteracion del estado de conciencia", "alteración del estado de conciencia", "glasgow", "somnolencia", "confusion", "confusión", "estupor", "coma"],
    "crisis_hiperglucemicas_cad_ehh": ["cetoacidosis", "cad", "ehh", "hiperglucemia", "kussmaul"],
    "convulsion": ["convulsion", "convulsión", "crisis convulsiva", "crisis tónico", "crisis tonico", "estatus epileptico", "estatus epiléptico"],
}


@lru_cache(maxsize=256)
def _canon_text(text: str) -> str:
    return canon(text)


def _keyword_present(text: str, word: str) -> bool:
    """True si la frase aparece como palabra completa y no está negada."""
    return affirmed(_canon_text(text), word)


def _normalize_text(text: str) -> str:
    text = (text or "").lower().replace("_", " ")
    return "".join(c for c in unicodedata.normalize("NFD", text) if unicodedata.category(c) != "Mn")


def json_dumps_safe(value: Any) -> str:
    try:
        return json.dumps(value, ensure_ascii=False)
    except TypeError:
        return str(value or "")


def _flatten(data: Any, prefix: str = "") -> dict[str, Any]:
    out: dict[str, Any] = {}
    if isinstance(data, dict):
        for key, value in data.items():
            path = f"{prefix}.{key}" if prefix else str(key)
            out.update(_flatten(value, path))
            out[str(key)] = value
    else:
        if prefix:
            out[prefix] = data
    return out


def _as_text(case: dict[str, Any]) -> str:
    parts: list[str] = []

    def walk(value: Any) -> None:
        if isinstance(value, dict):
            for item in value.values():
                walk(item)
        elif isinstance(value, list):
            for item in value:
                walk(item)
        elif value is not None:
            parts.append(str(value))

    walk(case)
    return " . ".join(parts).lower()


def enrich_case(case: dict[str, Any]) -> dict[str, Any]:
    """Map UI/vitals fields and infer boolean flags from free text."""
    enriched = dict(case)
    text = _normalize_text(_as_text(case))
    vitals = case.get("vitals") or {}
    mapping = {
        "pas_mmhg": vitals.get("bp_sys", case.get("pas_mmhg")),
        "pad_mmhg": vitals.get("bp_dia", case.get("pad_mmhg")),
        "frecuencia_cardiaca": vitals.get("hr", case.get("frecuencia_cardiaca")),
        "frecuencia_respiratoria": vitals.get("rr", case.get("frecuencia_respiratoria")),
        "spo2_pct": vitals.get("spo2", case.get("spo2_pct")),
        "temperatura_c": vitals.get("temp", case.get("temperatura_c")),
        "glucometria_mg_dl": vitals.get("glucose", case.get("glucometria_mg_dl")),
        "glasgow": vitals.get("gcs", case.get("glasgow")),
        "capillary_refill_sec": vitals.get("capillary_refill_sec", case.get("capillary_refill_sec")),
    }
    if mapping["pas_mmhg"] is not None and mapping["pad_mmhg"] is not None and enriched.get("pam_mmhg") is None:
        try:
            mapping["pam_mmhg"] = round((float(mapping["pas_mmhg"]) + 2 * float(mapping["pad_mmhg"])) / 3, 1)
        except (TypeError, ValueError):
            pass
    for key, value in mapping.items():
        if value is not None and value != "" and enriched.get(key) in (None, ""):
            enriched[key] = value

    ecg = case.get("ecg") or case.get("ecg_12_derivaciones")
    if ecg not in (None, "", False):
        enriched["ecg_12_derivaciones"] = True if ecg is True else ecg
        ecg_text = _normalize_text(str(ecg) + " " + _as_text(case))
        if any(_keyword_present(ecg_text, token) for token in ["elevacion del st", "stemi", "iamcest", "st de 3", "elevacion del segmento st"]):
            enriched.setdefault("ecg_elevacion_st", True)
        if any(token in ecg_text for token in ["bloqueo", "qt", "isquem", "arritm", "fibril"]):
            enriched.setdefault("ecg_anormal_alto_riesgo", True)

    inferences = {
        "dolor_toracico": ["dolor toracico", "dolor torácico", "dolor precordial", "opresion", "opresión", "retroesternal"],
        "dolor_toracico_desgarrante": ["desgarrante", "desgarro"],
        "dolor_abdominal": ["dolor abdominal", "dolor de abdomen", "dolor de barriga", "dolor de estomago", "abdomen agudo", "abdomen doloroso"],
        "disnea_subita": ["disnea subita", "disnea súbita"],
        "sincope": ["sincope", "síncope"],
        "sincope_en_ejercicio_o_decubito": ["sincope de esfuerzo", "síncope de esfuerzo", "mientras subia", "mientras subía", "en ejercicio"],
        "sospecha_infeccion": ["fiebre", "sepsis", "infeccion", "infección", "escalofrio", "escalofrío"],
        "sospecha_dengue": ["dengue"],
        "sospecha_cad_ehh": ["cetoacidosis", "cad", "kussmaul", "cetonas"],
        "sospecha_ic": ["insuficiencia cardiaca", "insuficiencia cardíaca", "edema pulmonar", "ortopnea"],
        "sangrado_digestivo_activo": ["hematemesis", "melena", "hematoquecia", "sangrado digestivo"],
        "ictericia": ["ictericia", "icterico", "ictérico"],
        "hemoptisis": ["hemoptisis"],
        "antecedente_epoc": ["epoc"],
        "antecedente_asma": ["asma", "asmatica", "asmática"],
        "infeccion_piel_tejidos_blandos": ["celulitis", "fascitis", "eritema", "tejidos blandos"],
        "crepitantes_bilaterales": ["crepitantes"],
        "rigidez_nuca": ["rigidez de nuca", "rigidez nuca"],
        "deficit_neurologico_focal_agudo": ["hemiparesia", "focalizacion", "focalización", "deficit neurologico", "déficit neurológico"],
        "signos_irritacion_peritoneal": ["rebote", "defensa involuntaria", "abdomen en tabla", "irritacion peritoneal", "irritación peritoneal"],
        "dolor_desproporcionado_al_examen": ["dolor desproporcionado"],
        "dolor_desproporcionado_cutaneo": ["dolor severo desproporcionado", "dolor desproporcionado"],
        "bullas_hemorragicas_o_necrosis": ["bullas"],
        "progresion_rapida_eritema": ["avanzo", "avanzó", "progresion rapida", "progresión rápida"],
        "dolor_abdominal_intenso_continuo": ["dolor abdominal intenso"],
        "vomitos_persistentes": ["vomitos", "vómitos"],
        "sangrado_mucosas_o_grave": ["epistaxis", "sangrado"],
        "hemoconcentracion_con_caida_plaquetas": ["hemoconcentracion", "caida de plaquetas", "plaquetas bajas", "trombocitopenia", "plaquetopenia"],
        "quimioterapia_reciente_sin_hemograma": ["quimioterapia", "posquimioterapia"],
        "sospecha_cirrosis_variceal": ["cirrosis", "variceal"],
        "dolor_hipocondrio_derecho": ["hipocondrio derecho"],
        "uso_musculos_accesorios": ["musculos accesorios", "músculos accesorios"],
        "torax_silente": ["torax silente", "tórax silente"],
        "incapacidad_hablar_frases": ["palabras sueltas", "no puede hablar"],
        "somnolencia_hipercapnica": ["somnoliento", "somnolencia"],
        "deficit_pulsos": ["deficit de pulso", "déficit de pulso", "deficit de pulsos"],
        "dano_organo_blanco_agudo": ["daño de organo", "daño de órgano"],
        "cardiopatia_estructural": ["soplo", "estenosis aortica", "estenosis aórtica", "cardiopatia", "cardiopatía"],
        "ecg_cambios_hiperkalemia": ["ondas t picudas", "qrs ensanchado"],
        "petequias_purpura_no_blanqueable": ["petequias", "purpura", "púrpura"],
        "cefalea_intensa": ["cefalea intensa"],
        "confusion": ["confusion", "confusión"],
    }
    for field, keywords in inferences.items():
        if enriched.get(field) in (None, ""):
            if any(_keyword_present(text, word) for word in keywords):
                enriched[field] = True

    # Numeric extraction from free text when structured fields are absent.
    patterns = {
        "pas_mmhg": r"\b(?:pa|ta|presion arterial|tension arterial)\s*[:=]?\s*(?:de\s*)?(\d{2,3})\s*/\s*(\d{2,3})",
        "frecuencia_cardiaca": r"\b(?:fc|frecuencia cardiaca)\s*[:=]?\s*(\d{2,3})",
        "frecuencia_respiratoria": r"\b(?:fr|frecuencia respiratoria)\s*[:=]?\s*(\d{1,2})",
        "spo2_pct": r"\b(?:spo2|sato2|sat|saturacion)(?: de oxigeno)?\s*[:=]?\s*(\d{2,3})",
        "temperatura_c": r"\b(?:fiebre(?: de)?|temperatura(?: de)?|temp|t°|t)\s*[:=]?\s*((?:3[0-9]|4[0-3])(?:[.,]\d)?)(?!\d|\s*(?:dias|horas|semanas|anos|h\b))",
        "glasgow": r"glasgow\s*[:=]?\s*(\d{1,2})",
        "glucometria_mg_dl": r"\b(?:glucemia|glucometria|glicemia)\s*[:=]?\s*(\d{2,3})",
        "potasio_meq_l": r"(?:potasio|k\+)\s*(?:sérico|serico)?\s*[:=]?\s*(\d(?:[.,]\d)?)",
        "ph_arterial": r"\bph(?:\s+arterial|\s+venoso)?\s*[:=]?\s*([67][.,]\d+)",
        "paco2_mmhg": r"paco2\s*[:=]?\s*(\d{2,3})",
        "lactato_mmol_l": r"lactato\s*[:=]?\s*(\d(?:[.,]\d)?)",
        "hemoglobina_g_dl": r"\b(?:hb|hemoglobina)(?:\s+inicial)?\s*[:=]?\s*(\d{1,2}(?:[.,]\d+)?)(?!\d)",
    }
    pa = re.search(patterns["pas_mmhg"], text)
    if pa and enriched.get("pas_mmhg") in (None, ""):
        enriched["pas_mmhg"] = float(pa.group(1))
        enriched["pad_mmhg"] = float(pa.group(2))
    for field, pattern in patterns.items():
        if field == "pas_mmhg":
            continue
        if enriched.get(field) not in (None, ""):
            continue
        match = re.search(pattern, text)
        if match:
            enriched[field] = float(match.group(1).replace(",", "."))

    # Dual arm BP difference
    arms = re.findall(r"brazo (?:derecho|izquierdo)\s*(\d{2,3})\s*/\s*(\d{2,3})", text)
    if len(arms) >= 2 and enriched.get("diferencia_pas_brazos_mmhg") in (None, ""):
        enriched["diferencia_pas_brazos_mmhg"] = abs(float(arms[0][0]) - float(arms[1][0]))
        if enriched.get("pas_mmhg") in (None, ""):
            enriched["pas_mmhg"] = max(float(arms[0][0]), float(arms[1][0]))
            enriched["pad_mmhg"] = max(float(arms[0][1]), float(arms[1][1]))

    if "no se ha tomado ecg" in text:
        enriched["ecg_12_derivaciones"] = None
    elif "ecg" in text and enriched.get("ecg_12_derivaciones") in (None, ""):
        enriched["ecg_12_derivaciones"] = True
    if any(_keyword_present(text, token) for token in ["elevacion del st", "stemi", "iamcest", "elevacion del segmento st"]):
        enriched["ecg_elevacion_st"] = True
        enriched.setdefault("ecg_12_derivaciones", True)

    if enriched.get("deficit_pulsos") or (isinstance(enriched.get("diferencia_pas_brazos_mmhg"), (int, float)) and enriched.get("diferencia_pas_brazos_mmhg") > 20):
        enriched.setdefault("dano_organo_blanco_agudo", True)
    if enriched.get("deficit_neurologico_focal_agudo"):
        enriched.setdefault("dano_organo_blanco_agudo", True)

    if enriched.get("ph_arterial") in (None, "") and enriched.get("ph_sangre") not in (None, ""):
        enriched["ph_arterial"] = enriched["ph_sangre"]
    if "ph venoso" in text or "ph " in text:
        ph = re.search(r"\bph(?:\s+venoso|\s+arterial)?\s*[:=]?\s*([67][.,]\d+)", text)
        if ph:
            enriched.setdefault("ph_sangre", float(ph.group(1).replace(",", ".")))
            enriched.setdefault("ph_arterial", float(ph.group(1).replace(",", ".")))

    return enriched


def _get_field(flat: dict[str, Any], field: str) -> Any:
    candidates = FIELD_ALIASES.get(field, [field])
    for candidate in candidates:
        if candidate in flat and flat[candidate] not in (None, ""):
            return flat[candidate]
        for key, value in flat.items():
            if (key.endswith("." + candidate) or key == candidate) and value not in (None, ""):
                return value
    if field in flat:
        return flat[field]
    return None


def _as_bool(value: Any) -> bool | None:
    if isinstance(value, bool):
        return value
    if value is None or value == "":
        return None
    text = str(value).strip().lower()
    if text in {"true", "1", "si", "sí", "yes"}:
        return True
    if text in {"false", "0", "no"}:
        return False
    return None


def _compare(actual: Any, op: str, expected: Any) -> bool:
    op = OP_ALIASES.get(str(op), str(op))
    if actual is None or actual == "":
        return False
    if op in {"eq", "neq"}:
        expected_bool = _as_bool(expected)
        actual_bool = _as_bool(actual)
        if expected_bool is not None and actual_bool is not None:
            result = actual_bool is expected_bool
        else:
            result = str(actual).lower() == str(expected).lower()
        return result if op == "eq" else not result
    try:
        if op in {"lt", "lte", "gt", "gte"}:
            left = float(actual)
            right = float(expected)
            return {"lt": left < right, "lte": left <= right, "gt": left > right, "gte": left >= right}[op]
        if op == "contains":
            return str(expected).lower() in str(actual).lower()
    except (TypeError, ValueError):
        return False
    return False


def _match_clause(clause: dict[str, Any], case: dict[str, Any], flat: dict[str, Any], text: str) -> bool:
    if "field" in clause:
        return _compare(_get_field(flat, clause["field"]), clause.get("op", "eq"), clause.get("value"))
    if "keywords" in clause:
        return any(_keyword_present(text, str(word)) for word in clause["keywords"])
    if "regex" in clause:
        return re.search(clause["regex"], text, flags=re.IGNORECASE) is not None
    if "all" in clause:
        return all(_match_clause(item, case, flat, text) for item in clause["all"])
    if "any" in clause:
        return any(_match_clause(item, case, flat, text) for item in clause["any"])
    if "conditions" in clause:
        return _match_clause(clause["conditions"], case, flat, text)
    return False


def _syndrome_applies(syndrome: str | None, text: str, case: dict[str, Any]) -> bool:
    if not syndrome or syndrome == "universal":
        return True
    if case.get("sindrome") == syndrome or case.get("expected_syndrome") == syndrome:
        return True
    hints = SYNDROME_HINTS.get(syndrome, [syndrome.replace("_", " ")])
    return any(_keyword_present(text, hint) for hint in hints)


def evaluate_rules(rules_doc: dict[str, Any], case: dict[str, Any]) -> dict[str, Any]:
    enriched = enrich_case(case)
    flat = _flatten(enriched)
    text = _as_text(enriched)
    flags: list[dict[str, Any]] = []
    missing: list[str] = []
    missing_ids: list[str] = []
    missing_struct: list[dict[str, Any]] = []

    for rule in rules_doc.get("rules") or []:
        matched = False
        if "triggers" in rule:
            matched = _match_clause(rule["triggers"], enriched, flat, text)
        elif "conditions" in rule:
            matched = _match_clause(rule["conditions"], enriched, flat, text)
        elif "when" in rule:
            matched = _match_clause(rule["when"], enriched, flat, text)
        elif "any" in rule or "all" in rule or "keywords" in rule or "field" in rule:
            matched = _match_clause(rule, enriched, flat, text)
        if not matched and rule.get("trigger_keywords"):
            haystack = _normalize_text(
                text + " " + json_dumps_safe(enriched.get("vision_findings")) + " " + json_dumps_safe(enriched.get("viewer_findings"))
            )
            matched = any(_keyword_present(haystack, str(word)) for word in rule["trigger_keywords"])
        if matched and rule.get("clinical_phase") == "fase_posterior_post_mvp":
            study_type = str(enriched.get("study_type") or "")
            if not study_type.startswith("TC"):
                matched = False
        if matched:
            flags.append(
                {
                    "id": rule.get("id") or rule.get("rule_id"),
                    "rule_id": rule.get("rule_id") or rule.get("id"),
                    "label": rule.get("label"),
                    "source": "rule",
                    "reason": rule.get("suggested_immediate_action") or rule.get("recommended_action") or rule.get("immediate_action") or rule.get("reason") or rule.get("rationale") or rule.get("label"),
                    "severity": rule.get("severity", "high"),
                    "source_ref": rule.get("source_id") or rule.get("source_ref") or rule.get("rag_doc_ref"),
                    "source_id": rule.get("source_id") or rule.get("source_ref") or "local-rule",
                    "immediate_action": rule.get("suggested_immediate_action") or rule.get("recommended_action") or rule.get("immediate_action") or rule.get("label"),
                    "requires_immediate_communication": bool(rule.get("requires_immediate_communication", rule.get("severity") in {"critica", "critical", "emergente"})),
                    "suggested_action": rule.get("suggested_immediate_action") or rule.get("recommended_action") or rule.get("immediate_action"),
                    "communication_protocol": rule.get("communication_protocol"),
                }
            )
        for field in rule.get("required_fields") or []:
            value = _get_field(flat, field)
            if value is None or value == "":
                missing.append(rule.get("missing_message") or f"Falta el dato crítico: {field}")

    guards = list(rules_doc.get("missing_data_guards") or []) + list(rules_doc.get("missing_data") or [])
    for item in rules_doc.get("missing_data_rules") or []:
        applies = True
        if "applies_when" in item:
            applies = _match_clause(item["applies_when"], enriched, flat, text)
        if not applies:
            continue
        field = item.get("required_field")
        value = _get_field(flat, field) if field else None
        missing_value = value in (None, "") or value == []
        if missing_value:
            missing.append(item.get("message") or f"Falta el dato crítico: {field}")
            if item.get("id"):
                missing_ids.append(item["id"])
            missing_struct.append({"field": field, "reason": item.get("message"), "source_id": item.get("source_id") or "local-rule", "id": item.get("id")})
    for item in guards:
        applies = True
        if "when" in item:
            applies = _match_clause(item["when"], enriched, flat, text)
        elif item.get("syndrome"):
            applies = _syndrome_applies(item.get("syndrome"), text, enriched)
        if not applies:
            continue
        fields = item.get("required_fields") or item.get("fields") or []
        absent = [field for field in fields if _get_field(flat, field) in (None, "")]
        if absent:
            missing.append(item.get("message") or f"Faltan datos críticos: {', '.join(absent)}")
            if item.get("id"):
                missing_ids.append(item["id"])

    seen = set()
    missing_unique = []
    for msg in missing:
        if msg not in seen:
            seen.add(msg)
            missing_unique.append(msg)
    return {
        "red_flags": flags,
        "missing_information": missing_unique,
        "missing_data_alerts": missing_ids,
        "missing_information_structured": missing_struct,
        "enriched_case": {k: v for k, v in enriched.items() if k != "enriched_case"},
    }
