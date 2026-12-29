"""Alertas deterministas."""
from __future__ import annotations

from typing import Any

from localmed.checklists import checklist_status, get_checklist
from localmed.rules import enrich_case, evaluate_rules

VITALS = [
    ("pas_mmhg", "lt", 90, "critica", "PA sistólica < 90 mmHg"),
    ("spo2_pct", "lt", 90, "critica", "SpO2 < 90 %"),
    ("frecuencia_respiratoria", "gt", 30, "alta", "FR > 30 rpm"),
    ("glasgow", "lte", 8, "critica", "Glasgow ≤ 8"),
]


def evaluate_alerts(module_id, case, rules_doc=None, scale_results=None, checklist_state=None):
    alerts = []
    enriched = enrich_case(case or {})
    rules = evaluate_rules(rules_doc or {}, case or {})
    for flag in rules.get("red_flags") or []:
        alerts.append({"id": flag.get("id"), "severity": flag.get("severity") or "alta", "title": flag.get("label"), "reason": flag.get("reason"), "trigger": {"source": "regla", "rule_id": flag.get("rule_id")}, "trigger_text": flag.get("reason") or flag.get("label"), "action": flag.get("immediate_action"), "communication_protocol": flag.get("communication_protocol"), "source": "regla_determinista"})
    # Los umbrales fijos de VITALS son de adulto (PAS < 90, FR > 30). En Pediatría
    # se omiten y se confía en rules/red_flags.yaml con umbrales por edad.
    if module_id != "pediatria":
        for field, op, threshold, severity, title in VITALS:
            try:
                value = float(enriched.get(field))
            except (TypeError, ValueError):
                continue
            hit = value < threshold if op == "lt" else value <= threshold if op == "lte" else value > threshold
            if hit:
                alerts.append({"id": f"vital-{field}", "severity": severity, "title": title, "reason": f"{field} = {value}", "trigger": {"field": field, "value": value, "threshold": threshold}, "trigger_text": f"{title}: valor {value}", "action": "Reevaluar de inmediato.", "source": "umbral_vital"})
    for result in scale_results or []:
        if result.get("complete") and str(result.get("severity")) in {"high", "critical"}:
            alerts.append({"id": f"scale-{result.get('scale_id')}", "severity": "critica" if result.get("severity") == "critical" else "alta", "title": f"{result.get('name')}: {result.get('score')}", "reason": result.get("interpretation"), "trigger": {"scale_id": result.get("scale_id"), "score": result.get("score")}, "action": result.get("action"), "source": "escala_determinista"})
    for checklist_id, checked in (checklist_state or {}).items():
        defn = get_checklist(checklist_id)
        if not defn:
            continue
        status = checklist_status(defn, checked if isinstance(checked, dict) else {})
        if status["missing_critical"]:
            alerts.append({"id": f"checklist-{checklist_id}", "severity": "alta", "title": f"Lista incompleta: {defn.get('name')}", "reason": "; ".join(item["label"] for item in status["missing_critical"][:8]), "trigger": {"checklist_id": checklist_id, "missing": status["missing_critical"]}, "action": "Completar ítems críticos.", "source": "checklist"})
    seen, unique = set(), []
    for alert in alerts:
        if alert["title"] in seen:
            continue
        seen.add(alert["title"])
        unique.append(alert)
    return {"alerts": unique, "missing_information": rules.get("missing_information") or [], "disclaimer": "Alertas deterministas de apoyo. No fueron generadas por el modelo de lenguaje."}
