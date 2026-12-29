import { useEffect, useRef, useState } from "react";
import { api } from "./api";

function formatBytes(value?: number | null) {
  if (!value) return "—";
  if (value > 1024 ** 3) return `${(value / 1024 ** 3).toFixed(2)} GB`;
  if (value > 1024 ** 2) return `${(value / 1024 ** 2).toFixed(0)} MB`;
  return `${Math.max(1, Math.round(value / 1024))} KB`;
}

const TIER_LABELS: Record<string, string> = {
  lightweight: "Ligero",
  recommended: "Recomendado",
  "high-precision": "Alta precisión",
  imported: "Importado",
};

function ModelDetails({ item }: { item: any }) {
  return (
    <details className="model-details">
      <summary>Detalles técnicos y licencia</summary>
      <ul>
        <li>Nombre técnico: {item.name}</li>
        <li>Archivo: {item.filename || "—"}</li>
        <li>Tamaño: {item.parameters || "—"} · cuantización {item.quantization || "—"}</li>
        <li>Licencia: {item.license || "desconocida"}{item.license_url ? <> · <a href={item.license_url} target="_blank" rel="noreferrer">fuente oficial</a></> : null}</li>
        <li>Uso comercial: {item.evaluation_only ? "solo evaluación / no comercial" : item.commercial_ok === false ? "no" : "sí, con avisos de licencia"}</li>
        {item.attribution && <li>Atribución: {item.attribution}</li>}
        {item.sha256 && <li>SHA-256: <code>{item.sha256}</code></li>}
      </ul>
    </details>
  );
}

export default function ModelManager({ onChanged, onAbout }: { onChanged?: () => void; onAbout?: () => void }) {
  const [data, setData] = useState<any>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState("");
  const [probe, setProbe] = useState<any>(null);
  const [job, setJob] = useState<any>(null);
  const poll = useRef<number | null>(null);
  const fileRef = useRef<HTMLInputElement | null>(null);

  async function refresh() {
    const payload = await api.models();
    setData(payload);
  }

  useEffect(() => {
    refresh().catch((err) => setError(String(err)));
    return () => {
      if (poll.current) window.clearInterval(poll.current);
    };
  }, []);

  function watch(jobId: string) {
    if (poll.current) window.clearInterval(poll.current);
    poll.current = window.setInterval(async () => {
      try {
        const status = await api.modelDownloadStatus(jobId);
        setJob(status);
        if (["completed", "error", "cancelled"].includes(status.status)) {
          if (poll.current) window.clearInterval(poll.current);
          poll.current = null;
          await refresh();
          onChanged?.();
        }
      } catch (err) {
        setError(String(err));
      }
    }, 600);
  }

  async function download(item: any) {
    if (item.evaluation_only) {
      const ok = window.confirm(
        `${item.display_name || item.name} es solo evaluación / no comercial. No debe usarse en una instalación vendida. ¿Descargar de todos modos para pruebas internas?`
      );
      if (!ok) return;
    }
    setError("");
    setBusy(item.id);
    try {
      const started = await api.modelDownload(item.id);
      setJob(started);
      watch(started.id);
    } catch (err) {
      setError(String(err));
    } finally {
      setBusy("");
    }
  }

  async function cancel() {
    if (!job?.id) return;
    await api.modelDownloadCancel(job.id);
  }

  async function activate(item: any) {
    if (item.evaluation_only) {
      const ok = window.confirm(
        `${item.display_name || item.name} es solo evaluación / no comercial. Localmed no lo recomienda para uso clínico comercial. ¿Activar solo para evaluación?`
      );
      if (!ok) return;
    }
    setBusy(item.id);
    setError("");
    try {
      await api.modelActivate(item.id);
      await refresh();
      onChanged?.();
    } catch (err) {
      setError(String(err));
    } finally {
      setBusy("");
    }
  }

  async function remove(id: string) {
    setBusy(id);
    try {
      await api.modelDelete(id);
      await refresh();
      onChanged?.();
    } catch (err) {
      setError(String(err));
    } finally {
      setBusy("");
    }
  }

  async function importFile(file: File) {
    setBusy("import");
    setError("");
    try {
      await api.modelImport(file);
      await refresh();
      onChanged?.();
    } catch (err) {
      setError(String(err));
    } finally {
      setBusy("");
    }
  }

  async function runProbe() {
    setBusy("probe");
    try {
      setProbe(await api.modelProbe());
    } catch (err) {
      setError(String(err));
    } finally {
      setBusy("");
    }
  }

  if (!data) return <div className="card">Cargando modelos locales…</div>;
  const hw = data.hardware || {};
  const activeItem = (data.llm || []).find((item: any) => item.active);
  return (
    <>
      <div className="card">
        <h2>Modelos locales</h2>
        <p className="muted">Instale un modelo Localmed y los embeddings de índice. Todo permanece en este equipo. Los nombres comerciales ocultan el detalle técnico; ábralo en cada ficha.</p>
        {data.built_with_llama && (
          <p className="llama-badge" role="note">Built with Llama</p>
        )}
        {error && <p className="error">{error}</p>}
        <div className="status-grid">
          <div>
            <strong>Hardware detectado</strong>
            <p>CPU: {hw.cpu_brand || "CPU"} · {hw.cpu_count} núcleos</p>
            <p>RAM: {hw.ram_gb ?? "—"} GB · GPU: {hw.gpu}</p>
            <p>Disco libre: {hw.disk_free_gb ?? "—"} GB</p>
            <p>Nivel recomendado: <strong>{TIER_LABELS[data.recommended_tier] || data.recommended_tier}</strong></p>
            <p>Modelo sugerido: <strong>{data.recommended_display_name || "—"}</strong></p>
          </div>
          <div>
            <strong>Motores activos</strong>
            <p>LLM: <span className={`badge ${data.llm_backend === "demo" ? "badge-demo" : "badge-ok"}`}>{data.llm_badge}</span></p>
            <p>RAG: <span className="badge">{data.retrieval_mode}</span> · {data.embedding_backend}</p>
            <p>Modelo activo: {activeItem?.display_name || data.active?.filename || "ninguno"}</p>
            {data.llama_error && <p className="muted">{data.llama_error}</p>}
          </div>
        </div>
        <p>
          <button className="primary" onClick={runProbe} disabled={busy === "probe"}>Probar inferencia local</button>{" "}
          <button className="secondary" onClick={() => fileRef.current?.click()}>Importar archivo .gguf local</button>{" "}
          {onAbout && <button className="secondary" onClick={onAbout}>Licencias de terceros</button>}
          <input
            ref={fileRef}
            type="file"
            accept=".gguf"
            hidden
            onChange={(e) => e.target.files && importFile(e.target.files[0])}
          />
        </p>
        {probe && (
          <p className={probe.ok ? "ok" : "error"}>
            {probe.badge || probe.mode}: {probe.message || JSON.stringify(probe.sample || probe)}
          </p>
        )}
        {job && (
          <div className="download-progress">
            <p>Descarga {job.model_id}: {job.status} · {Math.round((job.progress || 0) * 100)}%</p>
            <progress max={1} value={job.progress || 0} />
            {["queued", "downloading", "cancelling"].includes(job.status) && (
              <button className="secondary" onClick={cancel}>Cancelar</button>
            )}
            {job.error && <p className="error">{job.error}</p>}
          </div>
        )}
      </div>
      <div className="card">
        <h3>Catálogo Localmed</h3>
        <table className="worklist">
          <thead>
            <tr>
              <th>Modelo</th>
              <th>Nivel</th>
              <th>RAM</th>
              <th>Disco</th>
              <th>Estado</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {(data.llm || []).map((item: any) => (
              <tr key={item.id} className={`${item.recommended ? "recommended-row" : ""} ${item.evaluation_only ? "eval-row" : ""}`}>
                <td>
                  <strong>{item.display_name || item.name}</strong>
                  {item.evaluation_only && <div className="badge badge-eval">solo evaluación / no comercial</div>}
                  {item.built_with_llama && <div className="badge badge-ok">Built with Llama</div>}
                  {item.recommended && <small className="recommended-label">Recomendado para este equipo</small>}
                  <ModelDetails item={item} />
                </td>
                <td>{TIER_LABELS[item.tier] || item.tier}</td>
                <td>{item.ram_required_gb ? `${item.ram_required_gb}–${item.ram_recommended_gb} GB` : "—"}</td>
                <td>{item.disk_gb ? `${item.disk_gb} GB` : formatBytes(item.disk_bytes)}</td>
                <td>{item.active ? "activo" : item.installed ? "instalado" : "no instalado"}</td>
                <td>
                  {!item.installed && item.source && (
                    <button className="primary" disabled={!!busy} onClick={() => download(item)}>Descargar</button>
                  )}
                  {item.installed && !item.active && (
                    <button className="primary" disabled={!!busy} onClick={() => activate(item)}>Activar</button>
                  )}
                  {item.installed && (
                    <button className="secondary" disabled={!!busy} onClick={() => remove(item.id)}>Eliminar</button>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <div className="card">
        <h3>Índice RAG</h3>
        {(data.embeddings || []).map((item: any) => (
          <div key={item.id} className="scale-card">
            <strong>{item.display_name || item.name}</strong>
            <p className="muted">{item.clinical_notes}</p>
            <p>Estado: {item.installed ? "instalado · hybrid-semantic-onnx" : "no instalado · lexical-fallback"}</p>
            <ModelDetails item={item} />
            {!item.installed && (
              <button className="primary" onClick={() => download(item)}>Descargar embeddings ONNX</button>
            )}
          </div>
        ))}
      </div>
    </>
  );
}
