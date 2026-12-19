import { useEffect, useRef, useState } from "react";
import { api } from "./api";

type PixelPayload = {
  rows: number;
  columns: number;
  photometric?: string;
  window_center?: number | null;
  window_width?: number | null;
  pixel_min?: number | null;
  pixel_max?: number | null;
  frames?: number;
  source_type?: string;
  pixels: Float32Array;
};

function percentileWindow(pixels: Float32Array): { center: number; width: number } {
  const sample = Array.from(pixels).filter((v) => Number.isFinite(v)).sort((a, b) => a - b);
  if (!sample.length) return { center: 128, width: 256 };
  const at = (p: number) => sample[Math.min(sample.length - 1, Math.max(0, Math.floor((p / 100) * (sample.length - 1))))];
  const p2 = at(2);
  const p50 = at(50);
  const p98 = at(98);
  return { center: p50, width: Math.max(p98 - p2, 1) };
}

function applyWindow(value: number, center: number, width: number, invert: boolean, brightness: number, contrast: number) {
  const ww = Math.max(width, 1);
  let scaled = (value - (center - ww / 2)) / ww;
  scaled = (scaled - 0.5) * contrast + 0.5 + brightness;
  scaled = Math.min(1, Math.max(0, scaled));
  if (invert) scaled = 1 - scaled;
  return Math.round(scaled * 255);
}

export default function RadiologyViewer({ studyId, imageId, label }: { studyId: string; imageId: string; label: string }) {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const wrapRef = useRef<HTMLDivElement | null>(null);
  const [payload, setPayload] = useState<PixelPayload | null>(null);
  const [pixels, setPixels] = useState<Float32Array | null>(null);
  const [error, setError] = useState("");
  const [zoom, setZoom] = useState(1);
  const [pan, setPan] = useState({ x: 0, y: 0 });
  const [center, setCenter] = useState(128);
  const [width, setWidth] = useState(256);
  const [brightness, setBrightness] = useState(0);
  const [contrast, setContrast] = useState(1);
  const [invert, setInvert] = useState(false);
  const drag = useRef<{ x: number; y: number; panX: number; panY: number } | null>(null);

  useEffect(() => {
    let cancelled = false;
    setError("");
    api.pixels(studyId, imageId)
      .then((data: PixelPayload) => {
        if (cancelled) return;
        const decoded = data.pixels;
        setPayload(data);
        setPixels(decoded);
        const fallback = percentileWindow(decoded);
        const defaultCenter = data.window_center ?? fallback.center;
        const defaultWidth = data.window_width ?? fallback.width;
        setCenter(defaultCenter);
        setWidth(defaultWidth);
        setInvert((data.photometric || "").toUpperCase() === "MONOCHROME1");
        setZoom(1);
        setPan({ x: 0, y: 0 });
        setBrightness(0);
        setContrast(1);
      })
      .catch((err) => setError(String(err)));
    return () => {
      cancelled = true;
    };
  }, [studyId, imageId]);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas || !payload || !pixels) return;
    const rows = payload.rows;
    const cols = payload.columns;
    canvas.width = cols;
    canvas.height = rows;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    const image = ctx.createImageData(cols, rows);
    for (let i = 0; i < rows * cols; i += 1) {
      const gray = applyWindow(pixels[i] ?? 0, center, width, invert, brightness, contrast);
      const offset = i * 4;
      image.data[offset] = gray;
      image.data[offset + 1] = gray;
      image.data[offset + 2] = gray;
      image.data[offset + 3] = 255;
    }
    ctx.putImageData(image, 0, 0);
  }, [payload, pixels, center, width, invert, brightness, contrast]);

  function fit() {
    setZoom(1);
    setPan({ x: 0, y: 0 });
  }

  function reset() {
    if (!payload) return;
    const min = payload.pixel_min ?? 0;
    const max = payload.pixel_max ?? 255;
    setCenter(payload.window_center ?? (min + max) / 2);
    setWidth(payload.window_width ?? Math.max(max - min, 1));
    setBrightness(0);
    setContrast(1);
    setInvert((payload.photometric || "").toUpperCase() === "MONOCHROME1");
    fit();
  }

  function preset(kind: "standard" | "lung" | "mediastinum" | "bone") {
    if (!payload || !pixels) return;
    const fallback = percentileWindow(pixels);
    const wc0 = payload.window_center ?? fallback.center;
    const ww0 = payload.window_width ?? fallback.width;
    const raster = (payload.source_type || "").toLowerCase() !== "dicom";
    if (raster) {
      if (kind === "lung") { setCenter(110); setWidth(190); }
      else if (kind === "mediastinum") { setCenter(155); setWidth(165); }
      else if (kind === "bone") { setCenter(140); setWidth(140); }
      else { setCenter(128); setWidth(255); }
      return;
    }
    if (kind === "lung") { setCenter(wc0 - 0.12 * ww0); setWidth(0.75 * ww0); }
    else if (kind === "mediastinum") { setCenter(wc0 + 0.18 * ww0); setWidth(0.65 * ww0); }
    else if (kind === "bone") { setCenter(wc0 + 0.10 * ww0); setWidth(0.55 * ww0); }
    else { setCenter(wc0); setWidth(ww0); }
  }

  return (
    <div className="viewer">
      <div className="viewer-toolbar">
        <strong>{label}</strong>
        <button type="button" className="secondary" onClick={() => setZoom((z) => Math.min(8, z * 1.2))}>Zoom +</button>
        <button type="button" className="secondary" onClick={() => setZoom((z) => Math.max(0.2, z / 1.2))}>Zoom −</button>
        <button type="button" className="secondary" onClick={fit}>Ajustar</button>
        <button type="button" className="secondary" onClick={() => setInvert((v) => !v)}>Invertir</button>
        <button type="button" className="secondary" onClick={reset}>Reiniciar</button>
        <button type="button" className="secondary" onClick={() => preset("standard")}>1 Estándar</button>
        <button type="button" className="secondary" onClick={() => preset("lung")}>2 Parénquima</button>
        <button type="button" className="secondary" onClick={() => preset("mediastinum")}>3 Mediastino</button>
        <button type="button" className="secondary" onClick={() => preset("bone")}>4 Óseo</button>
        {(payload?.frames || 1) > 1 && <span className="muted">Frames: {payload?.frames}</span>}
        {(payload?.source_type || "").toLowerCase() !== "dicom" && <span className="error">NO DICOM (8 bits)</span>}
      </div>
      {error && <p className="error">{error}</p>}
      <div
        className="viewer-stage"
        ref={wrapRef}
        onWheel={(event) => {
          event.preventDefault();
          setZoom((z) => Math.min(8, Math.max(0.2, z * (event.deltaY < 0 ? 1.1 : 0.9))));
        }}
        onMouseDown={(event) => {
          drag.current = { x: event.clientX, y: event.clientY, panX: pan.x, panY: pan.y };
        }}
        onMouseMove={(event) => {
          if (!drag.current) return;
          setPan({
            x: drag.current.panX + (event.clientX - drag.current.x),
            y: drag.current.panY + (event.clientY - drag.current.y),
          });
        }}
        onMouseUp={() => { drag.current = null; }}
        onMouseLeave={() => { drag.current = null; }}
      >
        <canvas
          ref={canvasRef}
          style={{ transform: `translate(${pan.x}px, ${pan.y}px) scale(${zoom})` }}
        />
      </div>
      <div className="row">
        <label>Centro de ventana {Math.round(center)}
          <input type="range" min={payload?.pixel_min ?? 0} max={payload?.pixel_max ?? 255} step="1" value={center} onChange={(e) => setCenter(Number(e.target.value))} />
        </label>
        <label>Ancho de ventana {Math.round(width)}
          <input type="range" min="1" max={Math.max((payload?.pixel_max ?? 255) - (payload?.pixel_min ?? 0), 2)} step="1" value={width} onChange={(e) => setWidth(Number(e.target.value))} />
        </label>
        <label>Brillo {brightness.toFixed(2)}
          <input type="range" min="-0.5" max="0.5" step="0.01" value={brightness} onChange={(e) => setBrightness(Number(e.target.value))} />
        </label>
        <label>Contraste {contrast.toFixed(2)}
          <input type="range" min="0.2" max="3" step="0.05" value={contrast} onChange={(e) => setContrast(Number(e.target.value))} />
        </label>
      </div>
      <p className="muted">Visor sobre píxeles originales (no la miniatura). Rueda: zoom. Arrastrar: paneo. DICOM usa centro/ancho del archivo si existen.</p>
    </div>
  );
}
