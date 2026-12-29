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
| VLM opcional | `models/vlm/SmolVLM-500M-Instruct-Q8_0.gguf` y `models/vlm/mmproj-SmolVLM-500M-Instruct-Q8_0.gguf` |
| llama-server | `vendor/llama/**/llama-server` o `LOCALMED_LLAMA_SERVER` |

Sin embeddings, el RAG sigue funcionando en `lexical-fallback` (FTS5/BM25 + vector hash). Con ONNX el modo es `hybrid-semantic-onnx`. El catálogo curado está en `models_catalog.json`. En la app: **Modelos locales** muestra nombres Localmed (Ligero, Consultorio, Estándar, Pro), permite descargar, verificar SHA-256, importar un `.gguf` desde USB, activar y probar inferencia. El detalle técnico y la licencia quedan en cada ficha y en **Acerca de**. Qwen2.5 3B aparece como **Localmed Evaluación 3B** (solo evaluación / no comercial) y no se recomienda.
Sin VLM, Radiología carga y previsualiza la imagen, pero no interpreta píxeles. El visor sí usa los píxeles originales para zoom, paneo y ventana/nivel.

## Códecs DICOM

El núcleo incluye `pylibjpeg` (MIT) y `pylibjpeg-openjpeg` (MIT, OpenJPEG BSD) para JPEG 2000. `pylibjpeg-libjpeg` es **GPLv3**: permite redistribución, pero obligaría a licenciar el conjunto bajo GPL, así que no se empaqueta. Si un DICOM comprimido no se puede decodificar, la carga devuelve un mensaje claro y no cierra la aplicación.

## Clasificador de RX de tórax (opcional)

`densenet121-res224-nih` de TorchXRayVision, Apache-2.0, solo RX de tórax frontal. No se usa la variante `-all`. Descarga/exportación: `python tools/fetch_models.py --chest-onnx` (requiere torch solo en la máquina de descarga). Si el ONNX ya está en `models/vision/`, el instalador lo incluye como recurso local.

Atribución NIH ChestX-ray14: datos del NIH Clinical Center, https://nihcc.app.box.com/v/ChestXray-NIHCC. Cita: Wang et al., ChestX-ray8, IEEE CVPR 2017.

## Modelo de visión opcional

El prototipo usa **SmolVLM-500M-Instruct** (Hugging Face `HuggingFaceTB/SmolVLM-500M-Instruct`, pesos GGUF `ggml-org/SmolVLM-500M-Instruct-GGUF`).

- Licencia: **Apache 2.0**, que permite uso comercial si se conservan los avisos de licencia.
- Motor: `llama-server --mmproj`.
- Descarga: `python tools/fetch_models.py --vlm`.
- No se eligió Qwen2.5-VL-3B porque sus pesos están bajo Qwen Research License (no comercial sin acuerdo aparte).

Sin ese par GGUF + mmproj, el informe declara que la imagen no fue leída.

## Windows

El instalador NSIS se genera en GitHub Actions (`windows-latest`). Los modelos se copian después junto a la app o en la carpeta `models/` del directorio de recursos.

Si Windows SmartScreen avisa que el editor no se reconoce, pulse **Más información** y **Ejecutar de todas formas**. El instalador de CI no está firmado mientras no haya certificado Authenticode.

La aplicación abre el núcleo en `127.0.0.1:8765`. El primer arranque puede tardar mientras Defender revisa `localmed-core.exe` y sus DLL. Si la ventana dice que no se pudo cargar el núcleo, use **Reintentar** y revise:

- `%LOCALAPPDATA%\com.localmed.desktop\logs\core.log`
- `%LOCALAPPDATA%\com.localmed.desktop\logs\core-launch.log`
- `%LOCALAPPDATA%\com.localmed.desktop\logs\core-boot.log`

La instalación habitual queda en `C:\Program Files\Localmed\`. El núcleo empaquetado es `localmed-core\localmed-core.exe`.

## macOS

El DMG se genera en GitHub Actions. El artefacto principal se llama `localmed-macos-dmg`.

- Apple Silicon (M1 y posteriores): use `Localmed-macos-arm64.dmg`. Es un binario **arm64**.
- Intel: si el runner arm64 no estuvo disponible, la CI publica `Localmed-macos-x86_64.dmg` (también dentro de `localmed-macos-dmg` y en `localmed-macos-dmg-x86_64`).
- Esta beta **no incluye un DMG universal**. Descargue el archivo que coincida con su Mac.

Los modelos se copian después junto a la app o en la carpeta `models/` del directorio de recursos.

### App sin firmar (Gatekeeper)

Si la CI no tiene certificados de Apple, el DMG lleva firma ad-hoc (no Developer ID ni notarización). macOS puede bloquear la primera apertura.

1. Abra el DMG y arrastre `Localmed.app` a Aplicaciones.
2. Intente abrir Localmed. Si aparece que no se puede verificar el desarrollador, vaya a **Ajustes del Sistema → Privacidad y seguridad** y pulse **Abrir de todos modos**.
3. Si Gatekeeper sigue bloqueando la app descargada, quite la cuarentena y vuelva a abrirla:

```bash
xattr -dr com.apple.quarantine /Applications/Localmed.app
open /Applications/Localmed.app
```

4. Active `tools/license-issuer/samples/trial.lic` o la licencia que le hayan entregado.

La firma Developer ID y la notarización se describen en [comercializacion-y-firma.md](comercializacion-y-firma.md).

## Licencias

La clave privada del emisor no se distribuye. Regenere el par antes de un uso comercial.
