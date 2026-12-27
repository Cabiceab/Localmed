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

type Preset = { key: string; label: string; dicom: (wc0: number, ww0: number) => [number, number]; raster: [number, number] };

const CHEST_PRESETS: Preset[] = [
  { key: "1", label: "1 Estándar", dicom: (wc, ww) => [wc, ww], raster: [128, 255] },
  { key: "2", label: "2 Parénquima", dicom: (wc, ww) => [wc - 0.12 * ww, 0.75 * ww], raster: [110, 190] },
  { key: "3", label: "3 Mediastino", dicom: (wc, ww) => [wc + 0.18 * ww, 0.65 * ww], raster: [155, 165] },
  { key: "4", label: "4 Óseo", dicom: (wc, ww) => [wc + 0.10 * ww, 0.55 * ww], raster: [140, 140] },
];
const ABDOMEN_PRESETS: Preset[] = [
  { key: "1", label: "1 Gas intestinal", dicom: (wc, ww) => [wc, ww], raster: [128, 255] },
  { key: "2", label: "2 Partes blandas", dicom: (wc, ww) => [wc + 0.08 * ww, 0.60 * ww], raster: [138, 155] },
  { key: "3", label: "3 Aire libre", dicom: (wc, ww) => [wc - 0.15 * ww, 0.70 * ww], raster: [105, 180] },
  { key: "4", label: "4 Calcificaciones", dicom: (wc, ww) => [wc + 0.20 * ww, 0.50 * ww], raster: [160, 130] },
];
const BONE_PRESETS: Preset[] = [
  { key: "1", label: "1 Óseo estándar", dicom: (wc, ww) => [wc, ww], raster: [128, 255] },
  { key: "2", label: "2 Cortical / fractura", dicom: (wc, ww) => [wc + 0.10 * ww, 0.50 * ww], raster: [142, 130] },
  { key: "3", label: "3 Partes blandas", dicom: (wc, ww) => [wc - 0.20 * ww, 0.65 * ww], raster: [98, 165] },
];

function presetsFor(studyType?: string): Preset[] {
  if (studyType === "RX_ABDOMEN_SIMPLE") return ABDOMEN_PRESETS;
  if (studyType === "RX_OSEA_BASICA") return BONE_PRESETS;
  return CHEST_PRESETS;
}

export default function RadiologyViewer({ studyId, imageId, label, studyType }: { studyId: string; imageId: string; label: string; studyType?: string }) {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const wrapRef = useRef<HTMLDivElement | null>(null);
  const [payload, setPayload] = useState<PixelPayload | null>(null);
  const [pixels, setPixels] = useState<Float32Array | null>(null);
  const [error, setError] = useState("");
  const [zoom, setZoom] = useState(1);
  const [fitScale, setFitScale] = useState(1);
  const [rotation, setRotation] = useState(0);
  const [flipH, setFlipH] = useState(false);
  const [measureMode, setMeasureMode] = useState(false);
  const [measure, setMeasure] = useState("");
  const measureStart = useRef<{ x: number; y: number } | null>(null);
  const [pan, setPan] = useState({ x: 0, y: 0 });
  const [center, setCenter] = useState(128);
  const [width, setWidth] = useState(256);
  const [brightness, setBrightness] = useState(0);
  const [contrast, setContrast] = useState(1);
  const [invert, setInvert] = useState(false);
  const [frame, setFrame] = useState(0);
  const drag = useRef<{ x: number; y: number; panX: number; panY: number } | null>(null);
  const presets = presetsFor(studyType);

  useEffect(() => {
    setFrame(0);
  }, [studyId, imageId]);

  useEffect(() => {
    let cancelled = false;
    setError("");
    api.pixels(studyId, imageId, frame)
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
  }, [studyId, imageId, frame]);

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
    const stage = wrapRef.current;
    if (!stage || !payload) return;
    const rotated = rotation % 180 !== 0;
    const imgW = rotated ? payload.rows : payload.columns;
    const imgH = rotated ? payload.columns : payload.rows;
    setFitScale(Math.min(stage.clientWidth / Math.max(imgW, 1), stage.clientHeight / Math.max(imgH, 1)));
    setZoom(1);
    setPan({ x: 0, y: 0 });
  }

  useEffect(() => { fit(); }, [payload, rotation]);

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

  function applyPreset(preset: Preset) {
    if (!payload || !pixels) return;
    const fallback = percentileWindow(pixels);
    const wc0 = payload.window_center ?? fallback.center;
    const ww0 = payload.window_width ?? fallback.width;
    const raster = (payload.source_type || "").toLowerCase() !== "dicom";
    const [nextCenter, nextWidth] = raster ? preset.raster : preset.dicom(wc0, ww0);
    setCenter(nextCenter);
    setWidth(Math.max(nextWidth, 1));
  }

  function stepFrame(delta: number) {
    const total = payload?.frames || 1;
    setFrame((current) => Math.min(total - 1, Math.max(0, current + delta)));
  }

  return (
    <div
      className="viewer"
      tabIndex={0}
      onKeyDown={(event) => {
        if (event.key === "ArrowLeft" || event.key === "ArrowUp") { event.preventDefault(); stepFrame(-1); }
        if (event.key === "ArrowRight" || event.key === "ArrowDown") { event.preventDefault(); stepFrame(1); }
        if (event.key === "r" || event.key === "R") setRotation((v) => (v + 90) % 360);
        if (event.key === "h" || event.key === "H") setFlipH((v) => !v);
        if (event.key === "i" || event.key === "I") setInvert((v) => !v);
        if (event.key === "f" || event.key === "F") fit();
        if (event.key === "0") { setFitScale(1); setZoom(1); }
        if (event.key === "m" || event.key === "M") setMeasureMode((v) => !v);
        const preset = presets.find((item) => item.key === event.key);
        if (preset) applyPreset(preset);
      }}
    >
      <div className="viewer-toolbar">
        <strong>{label}</strong>
        <button type="button" className="secondary" onClick={() => setZoom((z) => Math.min(8, z * 1.2))}>Zoom +</button>
        <button type="button" className="secondary" onClick={() => setZoom((z) => Math.max(0.2, z / 1.2))}>Zoom −</button>
        <button type="button" className="secondary" onClick={fit}>Ajustar</button>
        <button type="button" className="secondary" onClick={() => { setFitScale(1); setZoom(1); setPan({ x: 0, y: 0 }); }}>1:1</button>
        <button type="button" className="secondary" onClick={() => setRotation((v) => (v + 90) % 360)}>Rotar</button>
        <button type="button" className="secondary" onClick={() => setFlipH((v) => !v)}>Voltear</button>
        <button type="button" className="secondary" onClick={() => setInvert((v) => !v)}>Invertir</button>
        <button type="button" className="secondary" onClick={() => setMeasureMode((v) => !v)}>{measureMode ? "Midiendo" : "Medir"}</button>
        {measure && <span className="ok">{measure}</span>}
        <button type="button" className="secondary" onClick={reset}>Reiniciar</button>
        {presets.map((preset) => (
          <button type="button" className="secondary" key={preset.key} onClick={() => applyPreset(preset)}>{preset.label}</button>
        ))}
        {(payload?.frames || 1) > 1 && (
          <>
            <button type="button" className="secondary" onClick={() => stepFrame(-1)} disabled={frame <= 0}>Frame anterior</button>
            <span className="muted">Frame {frame + 1} / {payload?.frames}</span>
            <button type="button" className="secondary" onClick={() => stepFrame(1)} disabled={frame >= (payload?.frames || 1) - 1}>Frame siguiente</button>
          </>
        )}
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
          if (measureMode) {
            const canvas = canvasRef.current;
            if (!canvas) return;
            const rect = canvas.getBoundingClientRect();
            measureStart.current = { x: ((event.clientX - rect.left) / rect.width) * canvas.width, y: ((event.clientY - rect.top) / rect.height) * canvas.height };
            return;
          }
          drag.current = { x: event.clientX, y: event.clientY, panX: pan.x, panY: pan.y };
        }}
        onMouseMove={(event) => {
          if (!drag.current) return;
          setPan({
            x: drag.current.panX + (event.clientX - drag.current.x),
            y: drag.current.panY + (event.clientY - drag.current.y),
          });
        }}
        onMouseUp={(event) => {
          if (measureMode && measureStart.current && canvasRef.current && payload) {
            const rect = canvasRef.current.getBoundingClientRect();
            const x = ((event.clientX - rect.left) / rect.width) * canvasRef.current.width;
            const y = ((event.clientY - rect.top) / rect.height) * canvasRef.current.height;
            const dx = x - measureStart.current.x;
            const dy = y - measureStart.current.y;
            const row = (payload as any).pixel_spacing_row;
            const col = (payload as any).pixel_spacing_col;
            setMeasure(row && col ? `${Math.hypot(dx * col, dy * row).toFixed(1)} mm` : `${Math.hypot(dx, dy).toFixed(1)} px`);
          }
          drag.current = null;
          measureStart.current = null;
        }}
        onMouseLeave={() => { drag.current = null; }}
      >
        <canvas
          ref={canvasRef}
          style={{
            width: payload ? payload.columns * fitScale * zoom : undefined,
            height: payload ? payload.rows * fitScale * zoom : undefined,
            transform: `translate(${pan.x}px, ${pan.y}px) rotate(${rotation}deg) scaleX(${flipH ? -1 : 1})`,
          }}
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
