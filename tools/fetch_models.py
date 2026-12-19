#!/usr/bin/env python3
"""Descarga opcional de modelo de texto GGUF y embeddings ONNX.

Los pesos no se commitean. En una instalación offline se copian a models/.
"""
from __future__ import annotations

import argparse
from pathlib import Path
from urllib.request import urlretrieve

DEFAULT_LLM = "https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/main/qwen2.5-1.5b-instruct-q4_k_m.gguf"
RECOMMENDED_LLM = "https://huggingface.co/Qwen/Qwen2.5-7B-Instruct-GGUF/resolve/main/qwen2.5-7b-instruct-q4_k_m.gguf"
E5_ONNX = "https://huggingface.co/Xenova/multilingual-e5-small/resolve/main/onnx/model.onnx"
E5_TOK = "https://huggingface.co/Xenova/multilingual-e5-small/resolve/main/tokenizer.json"


def download(url: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 0:
        print(f"Ya existe {dest}")
        return
    print(f"Descargando {url} -> {dest}")
    urlretrieve(url, dest)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="models")
    parser.add_argument("--llm", choices=["small", "recommended", "none"], default="small")
    parser.add_argument("--embeddings", action="store_true", default=True)
    args = parser.parse_args()
    out = Path(args.out)
    if args.llm == "small":
        download(DEFAULT_LLM, out / "qwen2.5-1.5b-instruct-q4_k_m.gguf")
    elif args.llm == "recommended":
        download(RECOMMENDED_LLM, out / "qwen2.5-7b-instruct-q4_k_m.gguf")
    if args.embeddings:
        download(E5_ONNX, out / "embeddings" / "multilingual-e5-small" / "model.onnx")
        download(E5_TOK, out / "embeddings" / "multilingual-e5-small" / "tokenizer.json")
    print("Coloque los .gguf en models/ y, si tiene un VLM, también el mmproj.")
    print("Sin embeddings ONNX el RAG usa FTS5 + vectores hash locales.")


if __name__ == "__main__":
    main()
