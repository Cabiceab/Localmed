#!/usr/bin/env python3
"""Descarga opcional de modelo de texto GGUF y embeddings ONNX.

Los pesos no se commitean. En una instalación offline se copian a models/.
"""
from __future__ import annotations

import argparse
from pathlib import Path
from urllib.request import urlretrieve

# small = Localmed Ligero (Qwen2.5 1.5B, Apache-2.0). No usar Qwen2.5 3B: licencia de investigación, no comercial.
DEFAULT_LLM = "https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/main/qwen2.5-1.5b-instruct-q4_k_m.gguf"
# recommended = Localmed Estándar (Qwen2.5 7B, Apache-2.0).
RECOMMENDED_LLM = "https://huggingface.co/Qwen/Qwen2.5-7B-Instruct-GGUF/resolve/main/qwen2.5-7b-instruct-q4_k_m.gguf"
E5_ONNX = "https://huggingface.co/Xenova/multilingual-e5-small/resolve/main/onnx/model.onnx"
E5_TOK = "https://huggingface.co/Xenova/multilingual-e5-small/resolve/main/tokenizer.json"
# Visión opcional: SmolVLM-500M-Instruct, Apache 2.0 (uso comercial permitido).
# Pesos GGUF publicados por ggml-org para llama.cpp / llama-server --mmproj.
VLM_GGUF = "https://huggingface.co/ggml-org/SmolVLM-500M-Instruct-GGUF/resolve/main/SmolVLM-500M-Instruct-Q8_0.gguf"
VLM_MMPROJ = "https://huggingface.co/ggml-org/SmolVLM-500M-Instruct-GGUF/resolve/main/mmproj-SmolVLM-500M-Instruct-Q8_0.gguf"
XRV_WEIGHTS = "https://huggingface.co/torchxrayvision/densenet121-res224-nih/resolve/main/model.pt"


def download(url: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 0:
        print(f"Ya existe {dest}")
        return
    print(f"Descargando {url} -> {dest}")
    urlretrieve(url, dest)


def export_chest_onnx(dest: Path) -> None:
    """Exporta densenet121-res224-nih a ONNX. Requiere torch y torchxrayvision solo en la máquina de descarga."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 0:
        print(f"Ya existe {dest}")
        return
    try:
        import torch
        import torchxrayvision as xrv
    except ImportError as exc:
        raise SystemExit(
            "Para exportar el clasificador instale torch y torchxrayvision en el entorno de descarga: "
            "pip install torch torchxrayvision. El instalador no incluye esos paquetes."
        ) from exc
    model = xrv.models.DenseNet(weights="densenet121-res224-nih")
    model.eval()
    dummy = torch.randn(1, 1, 224, 224)
    torch.onnx.export(model, dummy, str(dest), input_names=["image"], output_names=["preds"], opset_version=17)
    print(f"ONNX escrito en {dest}")
    print("Atribución NIH ChestX-ray14: https://nihcc.app.box.com/v/ChestXray-NIHCC ; Wang et al., CVPR 2017.")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="models")
    parser.add_argument("--llm", choices=["small", "recommended", "none"], default="small")
    parser.add_argument("--embeddings", action="store_true", default=True)
    parser.add_argument("--vlm", action="store_true", help="Descarga SmolVLM-500M (Apache 2.0) y su mmproj")
    parser.add_argument("--chest-onnx", action="store_true", help="Exporta densenet121-res224-nih a ONNX si torch está instalado")
    args = parser.parse_args()
    out = Path(args.out)
    if args.llm == "small":
        download(DEFAULT_LLM, out / "qwen2.5-1.5b-instruct-q4_k_m.gguf")
    elif args.llm == "recommended":
        download(RECOMMENDED_LLM, out / "qwen2.5-7b-instruct-q4_k_m.gguf")
    if args.embeddings:
        download(E5_ONNX, out / "embeddings" / "multilingual-e5-small" / "model.onnx")
        download(E5_TOK, out / "embeddings" / "multilingual-e5-small" / "tokenizer.json")
    if args.chest_onnx:
        export_chest_onnx(out / "vision" / "densenet121-res224-nih.onnx")
    if args.vlm:
        download(VLM_GGUF, out / "vlm" / "SmolVLM-500M-Instruct-Q8_0.gguf")
        download(VLM_MMPROJ, out / "vlm" / "mmproj-SmolVLM-500M-Instruct-Q8_0.gguf")
        print("VLM: SmolVLM-500M-Instruct, licencia Apache 2.0. Requiere llama-server con --mmproj.")
    print("Coloque los .gguf en models/ y, si tiene un VLM, también el mmproj.")
    print("Sin embeddings ONNX el RAG usa FTS5 + vectores hash locales.")


if __name__ == "__main__":
    main()
