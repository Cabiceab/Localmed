#!/usr/bin/env python3
"""Escribe el catálogo de motivos de Ginecología y Obstetricia."""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from build_ginecologia_content import COMPLAINTS, OUT_C  # noqa: E402
from ginecologia_complaints_extra import extra_complaints  # noqa: E402
from ginecologia_complaints_extra2 import extra_complaints_2  # noqa: E402
from ginecologia_complaints_extra3 import extra_complaints_3  # noqa: E402


def main() -> None:
    complaints = list(COMPLAINTS) + extra_complaints() + extra_complaints_2() + extra_complaints_3()
    ids = [item["id"] for item in complaints]
    if len(ids) != len(set(ids)):
        raise SystemExit(f"ids repetidos: {ids}")
    payload = {
        "version": "0.3",
        "estado": "borrador_pendiente_revision_medica",
        "idioma": "es",
        "aviso": "Síntesis original para apoyo clínico offline. Pendiente de revisión médica.",
        "complaints": complaints,
    }
    OUT_C.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    diffs = sum(len(item.get("differentials") or []) for item in complaints)
    print(f"{len(complaints)} motivos, {diffs} diferenciales -> {OUT_C}")


if __name__ == "__main__":
    main()
