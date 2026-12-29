#!/usr/bin/env python3
"""Prepara los recursos de la app de escritorio antes de `tauri build`.

Copia:
- la carpeta onedir de PyInstaller (dist/localmed-core) a
  src/desktop/src-tauri/resources/localmed-core/
- la distribución de llama.cpp (llama-server + bibliotecas) desde vendor/llama a
  src/desktop/src-tauri/resources/llama/

Tauri solo admite ejecutables sueltos como sidecars (externalBin), pero tanto el
núcleo onedir como llama-server dependen de bibliotecas vecinas, por eso se
empaquetan como carpetas de recursos y la app los lanza como procesos normales.
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "src" / "desktop" / "src-tauri" / "resources"


def find_llama_dir(vendor: Path) -> Path | None:
    for name in ("llama-server", "llama-server.exe"):
        hits = sorted(p for p in vendor.rglob(name) if p.is_file())
        if hits:
            return hits[0].parent
    return None


def copy_tree(src: Path, dst: Path) -> None:
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst, symlinks=True)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--core-dist", default=str(ROOT / "dist" / "localmed-core"))
    parser.add_argument("--llama", default=str(ROOT / "vendor" / "llama"))
    parser.add_argument("--skip-llama", action="store_true")
    args = parser.parse_args()

    core = Path(args.core_dist)
    if not any((core / n).is_file() for n in ("localmed-core", "localmed-core.exe")):
        print(f"No se encontró el núcleo onedir en {core}. Ejecute PyInstaller primero.", file=sys.stderr)
        return 1
    DEST.mkdir(parents=True, exist_ok=True)
    copy_tree(core, DEST / "localmed-core")
    print(f"Núcleo copiado a {DEST / 'localmed-core'}")

    # Copias locales: en macOS, recursos con ../ pueden quedar fuera de Contents/Resources/modules.
    copy_tree(ROOT / "modules", DEST / "modules")
    copy_tree(ROOT / "knowledge-base", DEST / "knowledge-base")
    (DEST / "keys").mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / "src" / "core" / "localmed" / "keys" / "public.pem", DEST / "keys" / "public.pem")
    (DEST / "licenses").mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / "tools" / "license-issuer" / "samples" / "trial.lic", DEST / "licenses" / "trial.lic")
    shutil.copy2(ROOT / "models_catalog.json", DEST / "models_catalog.json")
    (DEST / "docs").mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / "docs" / "licencias-modelos.md", DEST / "docs" / "licencias-modelos.md")
    copy_tree(ROOT / "docs" / "licencias", DEST / "docs" / "licencias")
    print(f"Módulos y base de conocimiento copiados a {DEST}")

    llama_dest = DEST / "llama"
    llama_dir = None if args.skip_llama else find_llama_dir(Path(args.llama))
    if llama_dir is None:
        # Tauri exige que la carpeta de recursos exista; se deja vacía.
        if llama_dest.exists():
            shutil.rmtree(llama_dest)
        llama_dest.mkdir(parents=True)
        print("Aviso: no se encontró llama-server; la app funcionará sin LLM local.")
    else:
        copy_tree(llama_dir, llama_dest)
        print(f"llama.cpp copiado desde {llama_dir} a {llama_dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
