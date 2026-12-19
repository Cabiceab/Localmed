# Prototipo local de consulta — Cirugía General (MedLocal)

Prototipo funcional 100 % offline en Python (sin descargas en ejecución ni pesos de modelos requeridos) que ejecuta el pipeline completo del módulo:

1. **Construcción de índice local (`build_index.py`)**: ingesta `knowledge-base/sources/cirugia-general/chunks.jsonl` en SQLite con **FTS5 + BM25** (`cirugia_general_rag.sqlite`).
2. **Motor determinista + consulta (`run_consultation.py`)**: evalúa `rules/red_flags.yaml` (banderas rojas y datos críticos faltantes), calcula escalas validadas (Alvarado, severidad TG18, ASA), recupera fragmentos RAG filtrados por síndrome/fase, ensambla el prompt listo para `llama.cpp` y genera un borrador estructurado JSON (`schemas/output.schema.json`) y una nota Markdown (`templates/nota_valoracion_quirurgica.md`) con citas verificadas.
3. **Evaluación sobre casos semilla (`run_eval.py`)**: ejecuta el flujo completo sobre los 18 casos ficticios de `eval/casos_semilla.jsonl` y guarda salidas en `eval/salidas/`.

## Requisitos
- Python 3.10+ (100 % biblioteca estándar `sqlite3`, `json`, `pathlib`; `PyYAML` es opcional, incluye cargador nativo sin dependencias externas).

## Comandos exactos

```bash
# 1. Construir el índice local SQLite FTS5/BM25 desde chunks.jsonl
python3 modules/cirugia-general/prototype/build_index.py

# 2. Ejecutar evaluación completa sobre los 18 casos semilla (genera eval/salidas/)
python3 modules/cirugia-general/prototype/run_eval.py

# 3. Consultar un caso individual en JSON
python3 modules/cirugia-general/prototype/run_consultation.py \
  --case /ruta/al/caso.json \
  --out-dir /ruta/de/salida
```
