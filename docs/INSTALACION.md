# Instalación y modelos (offline)

## Desarrollo

1. Python 3.11+ y Node 20+.
2. `python -m pip install -e "./src/core[dev]"`
3. `python tools/fetch_llama_server.py`
4. `python tools/fetch_models.py --llm small`
5. `python tools/run_dev.py` (o `--mock-llm` si no hay GGUF)
6. En otra terminal: `cd src/desktop && npm install && npm run dev`
7. Abrir http://localhost:1420 y activar `tools/license-issuer/samples/trial.lic`

## Colocación de modelos

| Archivo | Ruta |
| :--- | :--- |
| LLM de texto GGUF | `models/*.gguf` o `LOCALMED_MODEL_PATH` |
| Embeddings ONNX | `models/embeddings/multilingual-e5-small/model.onnx` y `tokenizer.json` |
| VLM opcional | un GGUF con `vl`/`vision` en el nombre y su `*mmproj*.gguf` |
| llama-server | `vendor/llama/**/llama-server` o `LOCALMED_LLAMA_SERVER` |

Sin embeddings, el RAG sigue funcionando con FTS5 y un vector hash local.
Sin VLM, Radiología carga y previsualiza la imagen, pero no interpreta píxeles.

## Windows

El instalador NSIS se genera en GitHub Actions (`windows-latest`). Los modelos se copian después junto a la app o en la carpeta `models/` del directorio de recursos.

## Licencias

La clave privada del emisor no se distribuye. Regenere el par antes de un uso comercial.
