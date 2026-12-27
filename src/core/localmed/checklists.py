"""Listas de verificación en modules/<especialidad>/checklists/*.json."""
from __future__ import annotations

import json
from typing import Any

from localmed.paths import modules_dir


def load_checklists(module_id: str | None = None) -> list[dict[str, Any]]:
    roots = [modules_dir() / module_id] if module_id else sorted(p for p in modules_dir().iterdir() if p.is_dir())
    found: list[dict[str, Any]] = []
    for root in roots:
        folder = root / "checklists"
        if not folder.is_dir():
            continue
        for path in sorted(folder.glob("*.json")):
            data = json.loads(path.read_text(encoding="utf-8"))
            data.setdefault("module_id", root.name)
            found.append(data)
    return found


def get_checklist(checklist_id: str) -> dict[str, Any] | None:
    return next((item for item in load_checklists() if item.get("id") == checklist_id), None)


def checklist_status(defn: dict[str, Any], checked: dict[str, Any] | None) -> dict[str, Any]:
    checked = checked or {}
    missing, total, done = [], 0, 0
    for section in defn.get("sections") or []:
        for item in section.get("items") or []:
            total += 1
            if checked.get(item["id"]):
                done += 1
            elif item.get("critical"):
                missing.append({"id": item["id"], "label": item.get("label"), "section": section.get("title")})
    return {"checklist_id": defn["id"], "name": defn.get("name"), "total": total, "done": done, "complete": total > 0 and done == total, "missing_critical": missing, "citation": defn.get("citation")}
