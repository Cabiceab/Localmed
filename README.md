# Localmed (MedLocal)

Repositorio oficial: [github.com/Cabiceab/Localmed](https://github.com/Cabiceab/Localmed)

> **Versión beta de prueba. No usar con pacientes:** contenido pendiente de revisión médica.

Prototipo de escritorio **100 % offline** de apoyo a la decisión clínica para **Medicina Interna**, **Cirugía General**, **Radiología**, **Pediatría** y **Ginecología y Obstetricia**. Toda salida es un borrador de IA que el médico debe revisar.

> Localmed es una herramienta de apoyo a la decisión clínica. No sustituye el criterio médico.

## Qué incluye

- UI en español: licencia, selector de módulos, formularios, análisis, citas RAG, casos recientes, exportación y ajustes.
- Razonamiento por motivo de consulta: diferenciales pertinentes, banderas rojas, preguntas clave y plan según nivel de atención. Las escalas se sugieren y nunca son obligatorias.
- Núcleo Python FastAPI con módulos cargados por manifiesto.
- RAG local híbrido: BM25/FTS5 + embeddings semánticos `multilingual-e5-small` ONNX (`hybrid-semantic-onnx`); si el ONNX no está descargado, `lexical-fallback`.
- LLM local GGUF vía `LocalGGUFLLM` (`llama-server` o `llama-cpp-python`). Sin pesos: **Modo demostración (sin modelo GGUF instalado)**.
- **Consultar IA**: conversación directa con el modelo local, con alertas, pasos literales de las guías y cifras sin respaldo marcadas.
- Gestor de modelos en la UI: catálogo por RAM, descarga con SHA-256, importación `.gguf` desde USB.
- Historial clínico cifrado en reposo. Firma Authenticode / notarización Apple en CI cuando hay secretos.
- Radiología: DICOM y PNG/JPG, calidad, desidentificación, vista previa, informe editable y firma.
- Licencias Ed25519 offline y emisor en `tools/license-issuer`.
- CI para instalador Windows NSIS y DMG de macOS (`localmed-macos-dmg`).
- Bases de especialistas: Medicina Interna lote 1, Radiología lote 1, Cirugía General 0.2.0-prototipo y Pediatría v0.1.0.

## Estructura

```text
src/                 # Tauri + React y núcleo Python
modules/             # medicina-interna, cirugia-general, radiologia, pediatria
knowledge-base/      # sources e indexes
docs/                # arquitectura, radiología y colaboración
packaging/           # instaladores
tools/               # licencias, modelos, llama-server
```

## Arranque rápido

```bash
python -m pip install -e "./src/core[dev]"
python tools/fetch_llama_server.py
python tools/fetch_models.py --llm small
python tools/run_dev.py
# otra terminal
cd src/desktop && npm install && npm run dev
```

Abra http://localhost:1420, active `tools/license-issuer/samples/trial.lic` y cree un caso.

Sin modelo: `python tools/run_dev.py --mock-llm`.

## Documentación

- [Arquitectura técnica del MVP](docs/arquitectura-mvp.md)
- [Especificación del módulo de Radiología](docs/modulo-radiologia-mvp.md)
- [Cómo contribuyen los bots del equipo](docs/colaboracion-bots.md)
- [Instalación y modelos](docs/INSTALACION.md)
- [Comercialización, firma y claves](docs/comercializacion-y-firma.md)
- [Licencias de modelos de terceros](docs/licencias-modelos.md)
- [Guion de videos de comercialización](docs/videos-comercializacion.md)

## Aviso clínico

Los textos de la base de conocimiento son borradores pendientes de revisión médica. Las fuentes CC BY de Cirugía General requieren atribución; el catálogo de Radiología indica qué material es solo referencia.
