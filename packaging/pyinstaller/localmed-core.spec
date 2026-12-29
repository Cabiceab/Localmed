# -*- mode: python ; coding: utf-8 -*-
from pathlib import Path

ROOT = Path(SPECPATH).resolve().parents[1]
CORE = ROOT / "src" / "core"

a = Analysis(
    [str(CORE / "localmed" / "__main__.py")],
    pathex=[str(CORE)],
    binaries=[],
    datas=[
        (str(ROOT / "modules"), "modules"),
        (str(ROOT / "knowledge-base"), "knowledge-base"),
        (str(CORE / "localmed" / "keys" / "public.pem"), "keys"),
        (str(ROOT / "models_catalog.json"), "."),
        (str(ROOT / "docs" / "licencias-modelos.md"), "docs"),
        (str(ROOT / "docs" / "licencias"), "docs/licencias"),
    ],
    hiddenimports=[
        # uvicorn importa la app por nombre ("localmed.api:app"), así que hay que
        # declarar explícitamente todos los módulos del núcleo.
        "localmed",
        "localmed.api",
        "localmed.constants",
        "localmed.db",
        "localmed.embeddings",
        "localmed.export",
        "localmed.hardware",
        "localmed.licensing",
        "localmed.llm",
        "localmed.modules",
        "localmed.orchestrator",
        "localmed.paths",
        "localmed.radiology",
        "localmed.rag",
        "localmed.rules",
        "localmed.scales",
        "localmed.checklists",
        "localmed.alerts",
        "localmed.drafts",
        "localmed.clinical_nlp",
        "localmed.clinical_reasoner",
        "localmed.obgyn_formulas",
        "localmed.vision_onnx",
        "localmed.catalog",
        "localmed.crypto",
        "localmed.model_manager",
        "uvicorn.logging",
        "uvicorn.loops.auto",
        "uvicorn.protocols.http.auto",
        "uvicorn.protocols.websockets.auto",
        "sqlite_vec",
        "onnxruntime",
        "pydicom",
        "pylibjpeg",
        "openjpeg",
        "PIL",
        "yaml",
        "jsonschema",
        "reportlab",
        "docx",
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="localmed-core",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=True,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name="localmed-core",
)
