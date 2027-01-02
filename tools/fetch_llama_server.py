#!/usr/bin/env python3
"""Descarga binarios oficiales de llama-server para el sidecar."""
from __future__ import annotations

import argparse
import io
import platform
import tarfile
import zipfile
from pathlib import Path
from urllib.request import urlopen

TAG = "b13525"
# llama.cpp dejó de publicar binarios macOS x64 a partir de b13190.
INTEL_MAC_TAG = "b13171"
ASSETS = {
    # La variante Vulkan trae también las bibliotecas de CPU; sin GPU dedicada se usa el procesador.
    ("Windows", "AMD64"): f"https://github.com/ggml-org/llama.cpp/releases/download/{TAG}/llama-{TAG}-bin-win-vulkan-x64.zip",
    ("Linux", "x86_64"): f"https://github.com/ggml-org/llama.cpp/releases/download/{TAG}/llama-{TAG}-bin-ubuntu-x64.tar.gz",
    ("Darwin", "arm64"): f"https://github.com/ggml-org/llama.cpp/releases/download/{TAG}/llama-{TAG}-bin-macos-arm64.tar.gz",
    ("Darwin", "x86_64"): f"https://github.com/ggml-org/llama.cpp/releases/download/{INTEL_MAC_TAG}/llama-{INTEL_MAC_TAG}-bin-macos-x64.tar.gz",
}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="vendor/llama")
    args = parser.parse_args()
    key = (platform.system(), platform.machine())
    url = ASSETS.get(key)
    if not url:
        raise SystemExit(f"Plataforma no soportada: {key}")
    dest = Path(args.out)
    dest.mkdir(parents=True, exist_ok=True)
    print(f"Descargando {url}")
    data = urlopen(url).read()
    if url.endswith(".zip"):
        with zipfile.ZipFile(io.BytesIO(data)) as zf:
            zf.extractall(dest)
    else:
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tf:
            tf.extractall(dest)
    print(f"Extraído en {dest}")


if __name__ == "__main__":
    main()
