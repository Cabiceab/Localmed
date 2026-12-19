# Núcleo Localmed (Python)

API local FastAPI que orquesta módulos clínicos, RAG, reglas deterministas, LLM local y radiología.

```bash
cd src/core
python -m pip install -e ".[dev]"
python -m localmed --mock-llm
```

Variables útiles: `LOCALMED_ROOT`, `LOCALMED_DATA`, `LOCALMED_MOCK_LLM=1`, `LOCALMED_MODEL_PATH`, `LOCALMED_LLAMA_SERVER`.
