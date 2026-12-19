# Localmed (MedLocal)

Prototipo de escritorio **100 % offline** de apoyo a la decisión clínica para **Medicina Interna**, **Cirugía General** y **Radiología**. Toda salida es un borrador de IA que el médico debe revisar.

## Qué incluye

- UI en español: licencia, selector de módulos, formularios, análisis, citas RAG, casos recientes, exportación y ajustes.
- Núcleo Python FastAPI con módulos cargados por manifiesto.
- RAG local: troceo por secciones, FTS5 y embeddings (`multilingual-e5-small` ONNX si está en `models/`; si no, FTS5 + vector hash).
- LLM local vía `llama-server` + GGUF, con modo mock para pruebas.
- Radiología: DICOM y PNG/JPG, calidad, desidentificación, vista previa, informe editable y firma.
- Licencias Ed25519 offline y emisor en `tools/license-issuer`.
- CI para instalador Windows NSIS.
- Bases de especialistas: Medicina Interna lote 1, Radiología lote 1 y Cirugía General 0.2.0-prototipo, con reglas, plantillas, casos de evaluación y atribución CC BY.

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

Detalle de modelos e instalador: [docs/INSTALACION.md](docs/INSTALACION.md).

## Aviso clínico

Localmed no es un dispositivo de diagnóstico autónomo. Los textos de la base de conocimiento son borradores pendientes de revisión médica. No se incluye texto literal de guías con copyright.
