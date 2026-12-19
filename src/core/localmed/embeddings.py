from __future__ import annotations

import hashlib
from pathlib import Path

import numpy as np

from localmed.paths import model_search_dirs, models_dir

EMBED_DIM = 384


class Embedder:
    def __init__(self) -> None:
        self.backend = "hashed"
        self.session = None
        self.tokenizer = None
        self._try_onnx()

    def _model_dir(self) -> Path:
        return models_dir() / "embeddings" / "multilingual-e5-small"

    def _try_onnx(self) -> None:
        model_dir = self._model_dir()
        for base in model_search_dirs():
            candidate = base / "embeddings" / "multilingual-e5-small"
            if (candidate / "model.onnx").is_file() and (candidate / "tokenizer.json").is_file():
                model_dir = candidate
                break
        onnx_path = model_dir / "model.onnx"
        tok_path = model_dir / "tokenizer.json"
        if not onnx_path.is_file() or not tok_path.is_file():
            return
        try:
            import onnxruntime as ort
            from tokenizers import Tokenizer

            self.session = ort.InferenceSession(str(onnx_path), providers=["CPUExecutionProvider"])
            self.tokenizer = Tokenizer.from_file(str(tok_path))
            self.backend = "multilingual-e5-small-onnx"
        except Exception:
            self.session = None
            self.tokenizer = None
            self.backend = "hashed"

    def encode(self, texts: list[str], kind: str = "passage") -> np.ndarray:
        if self.backend.startswith("multilingual-e5") and self.session and self.tokenizer:
            try:
                return self._encode_e5(texts, kind)
            except Exception:
                self.backend = "hashed"
        return np.vstack([self._hashed(text) for text in texts])

    def _encode_e5(self, texts: list[str], kind: str) -> np.ndarray:
        prefix = "query: " if kind == "query" else "passage: "
        vectors = []
        input_names = {item.name for item in self.session.get_inputs()}
        for text in texts:
            encoded = self._tokenize(prefix + (text or ""))
            ids = encoded[:512]
            mask = [1] * len(ids)
            feeds = {}
            if "input_ids" in input_names:
                feeds["input_ids"] = np.array([ids], dtype=np.int64)
            if "attention_mask" in input_names:
                feeds["attention_mask"] = np.array([mask], dtype=np.int64)
            if "token_type_ids" in input_names:
                feeds["token_type_ids"] = np.zeros((1, len(ids)), dtype=np.int64)
            outputs = self.session.run(None, feeds)
            token_embeddings = outputs[0][0]
            attn = np.array(mask, dtype=np.float32)[:, None]
            summed = (token_embeddings * attn).sum(axis=0)
            counts = np.clip(attn.sum(axis=0), 1e-9, None)
            vec = summed / counts
            norm = np.linalg.norm(vec) or 1.0
            vectors.append((vec / norm).astype(np.float32))
        return np.vstack(vectors)

    def _tokenize(self, text: str) -> list[int]:
        tok = self.tokenizer
        if hasattr(tok, "encode"):
            encoded = tok.encode(text)
            return list(getattr(encoded, "ids", encoded))
        if hasattr(tok, "encode_batch"):
            encoded = tok.encode_batch([text])[0]
            return list(getattr(encoded, "ids", encoded))
        raise RuntimeError("El tokenizador no expone encode")

    def _hashed(self, text: str) -> np.ndarray:
        vec = np.zeros(EMBED_DIM, dtype=np.float32)
        tokens = (text or "").lower().split()
        grams = tokens + [" ".join(tokens[i : i + 2]) for i in range(max(0, len(tokens) - 1))]
        for gram in grams:
            digest = hashlib.sha256(gram.encode("utf-8")).digest()
            idx = int.from_bytes(digest[:4], "little") % EMBED_DIM
            sign = 1.0 if digest[4] % 2 == 0 else -1.0
            vec[idx] += sign
        norm = np.linalg.norm(vec) or 1.0
        return vec / norm
