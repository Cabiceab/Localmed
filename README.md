# Localmed (MedLocal)

Repositorio oficial: [github.com/Cabiceab/Localmed](https://github.com/Cabiceab/Localmed)

Prototipo de escritorio **100 % offline** de apoyo a la decisión clínica para **Medicina Interna**, **Cirugía General** y **Radiología**. Toda salida es un borrador de IA que el médico debe revisar.

> Localmed es una herramienta de apoyo a la decisión clínica. No sustituye el criterio médico.

## Qué incluye

- UI en español: licencia, selector de módulos, formularios, análisis, citas RAG, casos recientes, exportación y ajustes.
- Núcleo Python FastAPI con módulos cargados por manifiesto.
- RAG local: troceo por secciones, FTS5 y embeddings (`multilingual-e5-small` ONNX si está en `models/`; si no, FTS5 + vector hash).
- LLM local vía `llama-server` + GGUF, con modo mock para pruebas.
- Radiología: DICOM y PNG/JPG, calidad, desidentificación, vista previa, informe editable y firma.
- Licencias Ed25519 offline y emisor en `tools/license-issuer`.
- CI para instalador Windows NSIS.
- Bases de especialistas: Medicina Interna lote 1, Radiología lote 1 y Cirugía General 0.2.0-prototipo.

## Estructura

```text
src/                 # Tauri + React y núcleo Python
modules/             # medicina-interna, cirugia-general, radiologia
knowledge-base/      # sources e indexes
docs/                # arquitectura, radiología y colaboración
packaging/           # instaladores
tools/               # licencias, modelos, llama-server
web/                 # landing estática de MedLocal (Vercel)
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
- [Landing de presentación y despliegue en Vercel](web/README.md)

## Aviso clínico

Los textos de la base de conocimiento son borradores pendientes de revisión médica. Las fuentes CC BY de Cirugía General requieren atribución; el catálogo de Radiología indica qué material es solo referencia.
