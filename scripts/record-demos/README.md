# Grabación de videos demo de Localmed

Estos scripts graban la interfaz web de desarrollo (Vite + núcleo local) con casos ficticios en español. No modifican la aplicación.

## Requisitos

- Núcleo en `http://127.0.0.1:8765` (`python -m localmed --mock-llm`)
- UI en `http://localhost:1420` (`cd src/desktop && npm run dev`)
- Google Chrome o Chromium
- `ffmpeg` con libx264
- Node 18+

## Uso

```bash
# terminal 1
python -m localmed --mock-llm --port 8765

# terminal 2
cd src/desktop && npm run dev

# terminal 3
cd scripts/record-demos
npm install
python3 generate_sample_xray.py
node record.mjs
python3 compose.py
```

`record.mjs` escribe WebM y un JSON de subtítulos en `scripts/record-demos/output/` (no se versiona).
La primera vez, Playwright necesita su ffmpeg de grabación: `npx playwright install ffmpeg`.
`DEMO_PACE=2.4` alarga las pausas para que el video se pueda seguir. Un módulo concreto: `node record.mjs radiologia`.
`compose.py` quema subtítulos en español, añade la tarjeta inicial y el cierre, y copia los MP4 a `/opt/cursor/artifacts` si esa carpeta existe.

Los videos usan modo demostración (sin modelo GGUF) y datos de pacientes ficticios.
