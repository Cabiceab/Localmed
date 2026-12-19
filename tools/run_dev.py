#!/usr/bin/env python3
"""Arranca el núcleo y, si existe, sirve la UI compilada."""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    os.environ.setdefault("LOCALMED_ROOT", str(ROOT))
    llama = next(ROOT.joinpath("vendor/llama").rglob("llama-server"), None)
    if llama:
        os.environ.setdefault("LOCALMED_LLAMA_SERVER", str(llama))
    mock = "--mock-llm" in sys.argv or os.environ.get("LOCALMED_MOCK_LLM") == "1"
    cmd = [sys.executable, "-m", "localmed", "--port", "8765"]
    if mock:
        cmd.append("--mock-llm")
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT / "src" / "core") + os.pathsep + env.get("PYTHONPATH", "")
    print("Núcleo en http://127.0.0.1:8765")
    print("UI de desarrollo: cd src/desktop && npm run dev")
    raise SystemExit(subprocess.call(cmd, cwd=str(ROOT / "src" / "core"), env=env))


if __name__ == "__main__":
    main()
