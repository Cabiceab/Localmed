# -*- mode: python ; coding: utf-8 -*-
from pathlib import Path

ROOT = Path(SPECPATH).resolve().parents[2]
CORE = ROOT / "src" / "core"

a = Analysis(
    [str(CORE / "localmed" / "__main__.py")],
    pathex=[str(CORE)],
    binaries=[],
    datas=[
        (str(ROOT / "modules"), "modules"),
        (str(ROOT / "knowledge-base"), "knowledge-base"),
        (str(CORE / "localmed" / "keys" / "public.pem"), "keys"),
    ],
    hiddenimports=[
        "uvicorn.logging",
        "uvicorn.loops.auto",
        "uvicorn.protocols.http.auto",
        "uvicorn.protocols.websockets.auto",
        "sqlite_vec",
        "onnxruntime",
        "pydicom",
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
