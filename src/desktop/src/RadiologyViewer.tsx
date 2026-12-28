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
  pixel_spacing_row?: number | null;
  pixel_spacing_col?: number | null;
  pixels: Float32Array;
};

type Point = { x: number; y: number };
type Tool = "pan" | "measure" | "angle" | "ict" | "loupe";

function percentileWindow(pixels: Float32Array): { center: number; width: number } {
  const step = Math.max(1, Math.floor(pixels.length / 50000));
  const sample: number[] = [];
  for (let i = 0; i < pixels.length; i += step) {
    const value = pixels[i];
    if (Number.isFinite(value)) sample.push(value);
  }
  sample.sort((a, b) => a - b);
  if (!sample.length) return { center: 128, width: 256 };
  const at = (p: number) => sample[Math.min(sample.length - 1, Math.max(0, Math.floor((p / 100) * (sample.length - 1))))];
  return { center: at(50), width: Math.max(at(98) - at(2), 1) };
}

function applyWindow(value: number, center: number, width: number, invert: boolean, brightness: number, contrast: number) {
  const ww = Math.max(Number.isFinite(width) ? width : 1, 1);
  const wc = Number.isFinite(center) ? center : 128;
  const safe = Number.isFinite(value) ? value : 0;
  let scaled = (safe - (wc - ww / 2)) / ww;
  scaled = (scaled - 0.5) * contrast + 0.5 + brightness;
  scaled = Math.min(1, Math.max(0, scaled));
  if (invert) scaled = 1 - scaled;
  return Math.round(scaled * 255);
}

function usableWindow(center: number | null | undefined, width: number | null | undefined, fallback: { center: number; width: number }) {
  const nextCenter = center != null && Number.isFinite(center) ? center : fallback.center;
  const nextWidth = width != null && Number.isFinite(width) && width > 0 ? width : fallback.width;
  return { center: nextCenter, width: Math.max(nextWidth, 1) };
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

function dist(a: Point, b: Point, payload: PixelPayload | null) {
  const dx = b.x - a.x;
  const dy = b.y - a.y;
  const row = payload?.pixel_spacing_row;
  const col = payload?.pixel_spacing_col;
  if (row && col) return { value: Math.hypot(dx * col, dy * row), unit: "mm" };
  return { value: Math.hypot(dx, dy), unit: "px" };
}

function angleDeg(a: Point, vertex: Point, c: Point) {
  const v1 = { x: a.x - vertex.x, y: a.y - vertex.y };
  const v2 = { x: c.x - vertex.x, y: c.y - vertex.y };
  const dot = v1.x * v2.x + v1.y * v2.y;
  const n = Math.hypot(v1.x, v1.y) * Math.hypot(v2.x, v2.y);
  if (!n) return 0;
  return (Math.acos(Math.min(1, Math.max(-1, dot / n))) * 180) / Math.PI;
}

export default function RadiologyViewer({
  studyId, imageId, label, studyType, projection, onInsertFinding,
}: {
  studyId: string; imageId: string; label: string; studyType?: string; projection?: string;
  onInsertFinding?: (text: string) => void;
}) {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const overlayRef = useRef<HTMLCanvasElement | null>(null);
  const loupeRef = useRef<HTMLCanvasElement | null>(null);
  const wrapRef = useRef<HTMLDivElement | null>(null);
  const [payload, setPayload] = useState<PixelPayload | null>(null);
  const [pixels, setPixels] = useState<Float32Array | null>(null);
  const [error, setError] = useState("");
  const [zoom, setZoom] = useState(1);
  const [fitScale, setFitScale] = useState(1);
  const [rotation, setRotation] = useState(0);
  const [flipH, setFlipH] = useState(false);
  const [tool, setTool] = useState<Tool>("pan");
  const [measure, setMeasure] = useState("");
  const [angleText, setAngleText] = useState("");
  const [ictText, setIctText] = useState("");
  const [ictWarn, setIctWarn] = useState("");
  const points = useRef<Point[]>([]);
  const measureStart = useRef<Point | null>(null);
  const [pan, setPan] = useState({ x: 0, y: 0 });
  const [center, setCenter] = useState(128);
  const [width, setWidth] = useState(256);
  const [brightness, setBrightness] = useState(0);
  const [contrast, setContrast] = useState(1);
  const [invert, setInvert] = useState(false);
  const [frame, setFrame] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [fps, setFps] = useState(10);
  const [loupe, setLoupe] = useState<{ x: number; y: number } | null>(null);
  const [shapes, setShapes] = useState<{ kind: string; points: Point[]; label: string }[]>([]);
  const windowLocked = useRef(false);
  const drag = useRef<{ x: number; y: number; panX: number; panY: number } | null>(null);
  const presets = presetsFor(studyType);
  const frames = payload?.frames || 1;

  useEffect(() => { setFrame(0); setPlaying(false); points.current = []; setShapes([]); windowLocked.current = false; }, [studyId, imageId]);

  useEffect(() => {
    let cancelled = false;
    setError("");
    api.pixels(studyId, imageId, frame)
      .then((data: PixelPayload) => {
        if (cancelled) return;
        if (!data?.pixels || data.rows < 1 || data.columns < 1) {
          setPayload(null);
          setPixels(null);
          setError("No se pudieron leer las dimensiones o los píxeles de la imagen.");
          return;
        }
        setPayload(data);
        setPixels(data.pixels);
        if (!windowLocked.current) {
          const next = usableWindow(data.window_center, data.window_width, percentileWindow(data.pixels));
          setCenter(next.center);
          setWidth(next.width);
          setInvert((data.photometric || "").toUpperCase() === "MONOCHROME1");
          windowLocked.current = true;
        }
      })
      .catch((err) => {
        setPayload(null);
        setPixels(null);
        setError(String(err).replace(/^Error:\s*/, "") || "No se pudo cargar la vista previa.");
      });
    return () => { cancelled = true; };
  }, [studyId, imageId, frame]);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas || !payload || !pixels) return;
    const rows = Number(payload.rows);
    const columns = Number(payload.columns);
    if (!Number.isFinite(rows) || !Number.isFinite(columns) || rows < 1 || columns < 1) {
      setError("La imagen no tiene dimensiones válidas para previsualizar.");
      return;
    }
    if (rows * columns > 40_000_000) {
      setError("La imagen es demasiado grande para previsualizarla en el visor.");
      return;
    }
    try {
      canvas.width = columns;
      canvas.height = rows;
      const ctx = canvas.getContext("2d");
      if (!ctx) {
        setError("El visor no pudo inicializar el lienzo de dibujo.");
        return;
      }
      const image = ctx.createImageData(columns, rows);
      const total = rows * columns;
      for (let i = 0; i < total; i += 1) {
        const gray = applyWindow(pixels[i] ?? 0, center, width, invert, brightness, contrast);
        const offset = i * 4;
        image.data[offset] = gray;
        image.data[offset + 1] = gray;
        image.data[offset + 2] = gray;
        image.data[offset + 3] = 255;
      }
      ctx.putImageData(image, 0, 0);
      drawOverlay();
    } catch (err) {
      setError(`No se pudo dibujar la vista previa. ${String(err).replace(/^Error:\s*/, "")}`);
    }
  }, [payload, pixels, center, width, invert, brightness, contrast, measure, angleText, ictText, shapes, tool]);

  useEffect(() => {
    if (!playing || frames <= 1) return;
    const id = window.setInterval(() => setFrame((current) => (current + 1) % frames), Math.max(40, Math.round(1000 / fps)));
    return () => window.clearInterval(id);
  }, [playing, fps, frames]);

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

  function canvasPoint(event: { clientX: number; clientY: number }): Point | null {
    const canvas = canvasRef.current;
    if (!canvas) return null;
    const rect = canvas.getBoundingClientRect();
    return { x: ((event.clientX - rect.left) / rect.width) * canvas.width, y: ((event.clientY - rect.top) / rect.height) * canvas.height };
  }

  function drawOverlay() {
    const overlay = overlayRef.current;
    const canvas = canvasRef.current;
    if (!overlay || !canvas) return;
    overlay.width = canvas.width;
    overlay.height = canvas.height;
    const ctx = overlay.getContext("2d");
    if (!ctx) return;
    ctx.clearRect(0, 0, overlay.width, overlay.height);
    ctx.strokeStyle = "#7CFFB2";
    ctx.fillStyle = "#7CFFB2";
    ctx.lineWidth = 3;
    ctx.font = "16px sans-serif";
    const drawPoly = (pts: Point[]) => {
      if (!pts.length) return;
      ctx.beginPath();
      ctx.moveTo(pts[0].x, pts[0].y);
      pts.slice(1).forEach((p) => ctx.lineTo(p.x, p.y));
      ctx.stroke();
    };
    shapes.forEach((shape) => {
      if (shape.kind === "distance" && shape.points.length === 2) drawPoly(shape.points);
      if (shape.kind === "angle") drawPoly(shape.points);
      if (shape.kind === "ict") {
        for (let i = 0; i < shape.points.length; i += 2) {
          if (shape.points[i + 1]) drawPoly([shape.points[i], shape.points[i + 1]]);
        }
      }
      const anchor = shape.points[shape.points.length - 1] || shape.points[0];
      if (anchor) ctx.fillText(shape.kind === "ict" ? "ICT" : shape.label, anchor.x + 6, anchor.y - 8);
    });
    const pts = points.current;
    if ((tool === "angle" || tool === "measure") && pts.length) drawPoly(pts);
    if (tool === "ict") {
      pts.forEach((p, i) => {
        ctx.beginPath();
        ctx.moveTo(p.x - 18, p.y);
        ctx.lineTo(p.x + 18, p.y);
        ctx.stroke();
        ctx.fillText(["A1", "A2", "B1", "B2", "C1", "C2"][i] || "", p.x + 6, p.y - 6);
      });
    }
  }

  async function persist(kind: string, geometry: unknown, value: number | null, unit: string, text: string) {
    try {
      await api.saveAnnotation(studyId, { image_id: imageId, frame_index: frame, kind, geometry, measurement_value: value, measurement_unit: unit, label: text });
    } catch {
      /* la medición local sigue visible aunque falle el guardado */
    }
  }

  function reset() {
    if (!payload) return;
    const next = usableWindow(payload.window_center, payload.window_width, pixels ? percentileWindow(pixels) : { center: 128, width: 256 });
    setCenter(next.center);
    setWidth(next.width);
    setBrightness(0); setContrast(1);
    setInvert((payload.photometric || "").toUpperCase() === "MONOCHROME1");
    setMeasure(""); setAngleText(""); setIctText(""); setIctWarn(""); setShapes([]); points.current = [];
    windowLocked.current = false;
    fit();
  }

  function applyPreset(preset: Preset) {
    if (!payload || !pixels) return;
    const base = usableWindow(payload.window_center, payload.window_width, percentileWindow(pixels));
    const wc0 = base.center;
    const ww0 = base.width;
    const raster = (payload.source_type || "").toLowerCase() !== "dicom";
    const [nextCenter, nextWidth] = raster ? preset.raster : preset.dicom(wc0, ww0);
    setCenter(nextCenter);
    setWidth(Math.max(nextWidth, 1));
  }

  function stepFrame(delta: number) {
    setFrame((current) => Math.min(frames - 1, Math.max(0, current + delta)));
  }

  function updateLoupe(event: React.MouseEvent) {
    if (tool !== "loupe") { setLoupe(null); return; }
    setLoupe({ x: event.clientX, y: event.clientY });
  }

  useEffect(() => {
    if (tool !== "loupe" || !loupe) return;
    const canvas = canvasRef.current;
    const loupeCanvas = loupeRef.current;
    if (!canvas || !loupeCanvas) return;
    const rect = canvas.getBoundingClientRect();
    const pt = {
      x: ((loupe.x - rect.left) / Math.max(rect.width, 1)) * canvas.width,
      y: ((loupe.y - rect.top) / Math.max(rect.height, 1)) * canvas.height,
    };
    const ctx = loupeCanvas.getContext("2d");
    if (!ctx) return;
    const size = 140;
    loupeCanvas.width = size;
    loupeCanvas.height = size;
    ctx.imageSmoothingEnabled = false;
    ctx.fillStyle = "#111";
    ctx.fillRect(0, 0, size, size);
    ctx.save();
    ctx.beginPath();
    ctx.arc(size / 2, size / 2, size / 2 - 2, 0, Math.PI * 2);
    ctx.clip();
    ctx.drawImage(canvas, pt.x - 22, pt.y - 22, 44, 44, 0, 0, size, size);
    ctx.restore();
    ctx.strokeStyle = "#7CFFB2";
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.arc(size / 2, size / 2, size / 2 - 2, 0, Math.PI * 2);
    ctx.stroke();
  }, [tool, loupe, pixels, center, width, invert, brightness, contrast]);

  const displayW = payload ? payload.columns * fitScale * zoom : undefined;
  const displayH = payload ? payload.rows * fitScale * zoom : undefined;
  const transform = `translate(${pan.x}px, ${pan.y}px) rotate(${rotation}deg) scaleX(${flipH ? -1 : 1})`;

  return (
    <div className="viewer" tabIndex={0} onKeyDown={(event) => {
      if (event.key === "ArrowLeft" || event.key === "ArrowUp") { event.preventDefault(); stepFrame(-1); }
      if (event.key === "ArrowRight" || event.key === "ArrowDown") { event.preventDefault(); stepFrame(1); }
      if (event.key === "r" || event.key === "R") setRotation((v) => (v + 90) % 360);
      if (event.key === "h" || event.key === "H") setFlipH((v) => !v);
      if (event.key === "i" || event.key === "I") setInvert((v) => !v);
      if (event.key === "f" || event.key === "F") fit();
      if (event.key === "m" || event.key === "M") setTool((v) => (v === "measure" ? "pan" : "measure"));
      if (event.key === "a" || event.key === "A") { setTool("angle"); points.current = []; }
      if (event.key === "c" || event.key === "C") { setTool("ict"); points.current = []; }
      if (event.key === "l" || event.key === "L") setTool((v) => (v === "loupe" ? "pan" : "loupe"));
      if (event.key === " ") { event.preventDefault(); if (frames > 1) setPlaying((v) => !v); }
      const preset = presets.find((item) => item.key === event.key);
      if (preset) applyPreset(preset);
    }}>
      <div className="viewer-toolbar">
        <strong>{label}</strong>
        <button type="button" className="secondary" onClick={() => setZoom((z) => Math.min(8, z * 1.2))}>Zoom +</button>
        <button type="button" className="secondary" onClick={() => setZoom((z) => Math.max(0.2, z / 1.2))}>Zoom −</button>
        <button type="button" className="secondary" onClick={fit}>Ajustar</button>
        <button type="button" className="secondary" onClick={() => { setFitScale(1); setZoom(1); setPan({ x: 0, y: 0 }); }}>1:1</button>
        <button type="button" className="secondary" onClick={() => setRotation((v) => (v + 90) % 360)}>Rotar</button>
        <button type="button" className="secondary" onClick={() => setFlipH((v) => !v)}>Voltear</button>
        <button type="button" className="secondary" onClick={() => setInvert((v) => !v)}>Invertir</button>
        <button type="button" className={tool === "measure" ? "primary" : "secondary"} onClick={() => setTool(tool === "measure" ? "pan" : "measure")}>Medir</button>
        <button type="button" className={tool === "angle" ? "primary" : "secondary"} onClick={() => { setTool("angle"); points.current = []; setAngleText("Marque 3 puntos: extremo, vértice, extremo"); }}>Ángulo</button>
        <button type="button" className={tool === "ict" ? "primary" : "secondary"} onClick={() => { setTool("ict"); points.current = []; setIctText("ICT: marque bordes cardíacos (A) y diámetro torácico interno (C)"); setIctWarn(""); }}>ICT</button>
        <button type="button" className={tool === "loupe" ? "primary" : "secondary"} onClick={() => setTool(tool === "loupe" ? "pan" : "loupe")}>Lupa</button>
        {measure && <span className="ok">{measure}</span>}
        {angleText && angleText.startsWith("Ángulo ") && angleText.includes("°") && <span className="ok">{angleText}</span>}
        {ictText && ictText.startsWith("ICT ") && ictText.includes("=") && <span className="ok">{ictText}</span>}
        <button type="button" className="secondary" onClick={reset}>Reiniciar</button>
        {presets.map((preset) => <button type="button" className="secondary" key={preset.key} onClick={() => applyPreset(preset)}>{preset.label}</button>)}
        {(payload?.source_type || "").toLowerCase() !== "dicom" && <span className="error">NO DICOM (8 bits)</span>}
      </div>
      {angleText && !angleText.includes("°") && <p className="muted">{angleText}</p>}
      {ictText && !ictText.includes("=") && <p className="muted">{ictText}</p>}
      {ictWarn && <p className="error">{ictWarn}</p>}
      {ictText.includes("=") && onInsertFinding && <p><button type="button" className="secondary" onClick={() => onInsertFinding(ictText + (ictWarn ? " " + ictWarn : ""))}>Insertar ICT en hallazgos</button></p>}
      <div className="cine-bar">
        {frames > 1 ? (
          <>
            <button type="button" className="secondary" onClick={() => setPlaying((v) => !v)}>{playing ? "Pausa" : "Reproducir"}</button>
            <label>FPS
              <select value={fps} onChange={(e) => setFps(Number(e.target.value))}>
                <option value={5}>5</option><option value={10}>10</option><option value={15}>15</option>
              </select>
            </label>
            <label>Fotograma {frame + 1} / {frames}
              <input type="range" min={0} max={frames - 1} value={frame} onChange={(e) => { setPlaying(false); setFrame(Number(e.target.value)); }} />
            </label>
          </>
        ) : (
          <span className="muted">Estudio de un solo fotograma: la reproducción cine no aplica. Use zoom, ventana y lupa para inspeccionar la imagen.</span>
        )}
      </div>
      {error && <p className="error">{error}</p>}
      <div className="viewer-stage" ref={wrapRef}
        onWheel={(event) => { event.preventDefault(); setZoom((z) => Math.min(8, Math.max(0.2, z * (event.deltaY < 0 ? 1.1 : 0.9)))); }}
        onMouseDown={(event) => {
          const pt = canvasPoint(event);
          if (!pt) return;
          if (tool === "measure") { measureStart.current = pt; return; }
          if (tool === "angle" || tool === "ict") {
            points.current = [...points.current, pt];
            if (tool === "angle" && points.current.length >= 3) {
              const deg = angleDeg(points.current[0], points.current[1], points.current[2]);
              const text = `Ángulo ${deg.toFixed(1)}°`;
              setAngleText(text);
              const anglePoints = points.current.slice(0, 3);
              persist("angle", { points: anglePoints }, deg, "deg", text);
              setShapes((prev) => [...prev.filter((s) => s.kind !== "angle"), { kind: "angle", points: anglePoints, label: text }]);
              points.current = [];
            }
            if (tool === "ict" && points.current.length >= 6) {
              const a = dist(points.current[0], points.current[1], payload);
              const b = dist(points.current[2], points.current[3], payload);
              const c = dist(points.current[4], points.current[5], payload);
              const ict = c.value ? (a.value + b.value) / c.value : 0;
              const text = `ICT ${(ict).toFixed(2)} = (A ${a.value.toFixed(1)} + B ${b.value.toFixed(1)}) / C ${c.value.toFixed(1)} ${c.unit}`;
              setIctText(text);
              const proj = (projection || "").toUpperCase();
              if (proj.includes("AP") || studyType !== "RX_TORAX") {
                setIctWarn("El ICT solo es confiable en RX de tórax PA bien inspirada. En proyección AP portátil o espirada no debe afirmarse cardiomegalia solo por este índice.");
              } else if (ict > 0.5) {
                setIctWarn("ICT > 0,50 en PA de adulto sugiere cardiomegalia; correlacionar con la lectura completa. Apoyo a la decisión, no diagnóstico autónomo.");
              } else {
                setIctWarn("ICT ≤ 0,50 en PA. Interpretar junto con la silueta y la calidad técnica.");
              }
              const ictPoints = points.current.slice(0, 6);
              persist("ict", { points: ictPoints, ict }, ict, "ratio", text);
              setShapes((prev) => [...prev.filter((s) => s.kind !== "ict"), { kind: "ict", points: ictPoints, label: text }]);
              points.current = [];
            }
            drawOverlay();
            return;
          }
          drag.current = { x: event.clientX, y: event.clientY, panX: pan.x, panY: pan.y };
        }}
        onMouseMove={(event) => {
          updateLoupe(event);
          if (!drag.current) return;
          setPan({ x: drag.current.panX + (event.clientX - drag.current.x), y: drag.current.panY + (event.clientY - drag.current.y) });
        }}
        onMouseUp={(event) => {
          if (tool === "measure" && measureStart.current && payload) {
            const pt = canvasPoint(event);
            if (pt) {
              const d = dist(measureStart.current, pt, payload);
              const text = `${d.value.toFixed(1)} ${d.unit}${d.unit === "px" ? " (sin PixelSpacing)" : ""}`;
              setMeasure(text);
              persist("distance", { start: measureStart.current, end: pt }, d.value, d.unit, text);
              setShapes((prev) => [...prev.filter((s) => s.kind !== "distance"), { kind: "distance", points: [measureStart.current!, pt], label: text }]);
            }
          }
          drag.current = null;
          measureStart.current = null;
        }}
        onMouseLeave={() => { drag.current = null; setLoupe(null); }}
      >
        <div className="viewer-canvas-wrap" style={{ width: displayW, height: displayH, transform }}>
          <canvas ref={canvasRef} style={{ width: displayW, height: displayH }} />
          <canvas ref={overlayRef} className="viewer-overlay" style={{ width: displayW, height: displayH }} />
        </div>
        {tool === "loupe" && <canvas ref={loupeRef} className="loupe" style={{ left: (loupe?.x ?? 24) + 18, top: (loupe?.y ?? 24) + 18, display: loupe ? "block" : "none" }} />}
      </div>
      <div className="row">
        <label>Centro de ventana {Math.round(center)}<input type="range" min={payload?.pixel_min ?? 0} max={payload?.pixel_max ?? 255} step="1" value={center} onChange={(e) => setCenter(Number(e.target.value))} /></label>
        <label>Ancho de ventana {Math.round(width)}<input type="range" min="1" max={Math.max((payload?.pixel_max ?? 255) - (payload?.pixel_min ?? 0), 2)} step="1" value={width} onChange={(e) => setWidth(Number(e.target.value))} /></label>
        <label>Brillo {brightness.toFixed(2)}<input type="range" min="-0.5" max="0.5" step="0.01" value={brightness} onChange={(e) => setBrightness(Number(e.target.value))} /></label>
        <label>Contraste {contrast.toFixed(2)}<input type="range" min="0.2" max="3" step="0.05" value={contrast} onChange={(e) => setContrast(Number(e.target.value))} /></label>
      </div>
      <p className="muted">Visor sobre píxeles originales. Rueda: zoom. Arrastrar: paneo. Ángulo: 3 clics. ICT: 6 clics (A, B, C). Lupa: siga el cursor. Medidas en mm si hay PixelSpacing DICOM.</p>
    </div>
  );
}
