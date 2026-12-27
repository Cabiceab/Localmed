from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from localmed.paths import modules_dir


@dataclass
class ClinicalModule:
    folder: Path
    manifest: dict[str, Any]
    input_schema: dict[str, Any]
    output_schema: dict[str, Any]
    prompts: dict[str, str] = field(default_factory=dict)
    rules: dict[str, Any] = field(default_factory=dict)
    templates: dict[str, str] = field(default_factory=dict)
    lexicon: dict[str, Any] = field(default_factory=dict)

    @property
    def id(self) -> str:
        return self.manifest["id"]

    @property
    def name(self) -> str:
        return self.manifest.get("name", self.id)

    def prompt(self, name: str) -> str:
        return self.prompts.get(name) or self.prompts.get("system") or ""


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def load_module(folder: Path) -> ClinicalModule:
    manifest_path = folder / "manifest.json"
    if not manifest_path.is_file():
        raise FileNotFoundError(f"Manifiesto ausente en {folder}")
    manifest = _read_json(manifest_path)
    schemas = manifest.get("schemas") or {}
    input_rel = manifest.get("input_schema") or schemas.get("input") or "schemas/input.schema.json"
    output_rel = manifest.get("output_schema") or schemas.get("output") or "schemas/output.schema.json"
    input_schema = _read_json(folder / input_rel)
    output_schema = _read_json(folder / output_rel)
    prompts: dict[str, str] = {}
    prompt_dir = folder / "prompts"
    if prompt_dir.is_dir():
        for path in sorted(prompt_dir.glob("*.md")):
            prompts[path.stem] = path.read_text(encoding="utf-8")
    rules: dict[str, Any] = {}
    rules_decl = manifest.get("rules")
    rules_rel = manifest.get("red_flag_rules")
    if not rules_rel and isinstance(rules_decl, dict):
        rules_rel = rules_decl.get("red_flags")
    rules_rel = rules_rel or "rules/red_flags.yaml"
    rules_path = folder / rules_rel
    if rules_path.is_file():
        rules = yaml.safe_load(rules_path.read_text(encoding="utf-8")) or {}
    templates: dict[str, str] = {}
    templates_dir = folder / "templates"
    if templates_dir.is_dir():
        for path in sorted(templates_dir.glob("*")):
            if path.is_file():
                templates[path.stem] = path.read_text(encoding="utf-8")
    lexicon: dict[str, Any] = {}
    lexicon_path = folder / "lexicon" / "descriptores_estructurados.json"
    if lexicon_path.is_file():
        lexicon = _read_json(lexicon_path)
    return ClinicalModule(
        folder=folder,
        manifest=manifest,
        input_schema=input_schema,
        output_schema=output_schema,
        prompts=prompts,
        rules=rules,
        templates=templates,
        lexicon=lexicon,
    )


def discover_modules(root: Path | None = None) -> dict[str, ClinicalModule]:
    base = root or modules_dir()
    found: dict[str, ClinicalModule] = {}
    if not base.is_dir():
        return found
    for folder in sorted(base.iterdir()):
        if folder.is_dir() and (folder / "manifest.json").is_file():
            module = load_module(folder)
            found[module.id] = module
    return found
