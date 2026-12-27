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

export default function ModelManager({ onChanged }: { onChanged?: () => void }) {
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

  async function download(id: string) {
    setError("");
    setBusy(id);
    try {
      const started = await api.modelDownload(id);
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

  async function activate(id: string) {
    setBusy(id);
    setError("");
    try {
      await api.modelActivate(id);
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
  return (
    <>
      <div className="card">
        <h2>Modelos locales</h2>
        <p className="muted">Instale un GGUF y los embeddings ONNX para la beta cerrada. Todo permanece en este equipo.</p>
        {error && <p className="error">{error}</p>}
        <div className="status-grid">
          <div>
            <strong>Hardware detectado</strong>
            <p>CPU: {hw.cpu_brand || "CPU"} · {hw.cpu_count} núcleos</p>
            <p>RAM: {hw.ram_gb ?? "—"} GB · GPU: {hw.gpu}</p>
            <p>Disco libre: {hw.disk_free_gb ?? "—"} GB</p>
            <p>Nivel recomendado: <strong>{TIER_LABELS[data.recommended_tier] || data.recommended_tier}</strong></p>
          </div>
          <div>
            <strong>Motores activos</strong>
            <p>LLM: <span className={`badge ${data.llm_backend === "demo" ? "badge-demo" : "badge-ok"}`}>{data.llm_badge}</span></p>
            <p>RAG: <span className="badge">{data.retrieval_mode}</span> · {data.embedding_backend}</p>
            <p>Modelo activo: {data.active?.filename || "ninguno"}</p>
            {data.llama_error && <p className="muted">{data.llama_error}</p>}
          </div>
        </div>
        <p>
          <button className="primary" onClick={runProbe} disabled={busy === "probe"}>Probar inferencia local</button>{" "}
          <button className="secondary" onClick={() => fileRef.current?.click()}>Importar archivo .gguf local</button>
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
        <h3>Catálogo GGUF</h3>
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
              <tr key={item.id} className={item.recommended ? "recommended-row" : ""}>
                <td>
                  <strong>{item.name}</strong>
                  <div className="muted">{item.filename}</div>
                  {item.recommended && <small>Recomendado para este equipo</small>}
                </td>
                <td>{TIER_LABELS[item.tier] || item.tier}</td>
                <td>{item.ram_required_gb ? `${item.ram_required_gb}–${item.ram_recommended_gb} GB` : "—"}</td>
                <td>{item.disk_gb ? `${item.disk_gb} GB` : formatBytes(item.disk_bytes)}</td>
                <td>{item.active ? "activo" : item.installed ? "instalado" : "no instalado"}</td>
                <td>
                  {!item.installed && item.source && (
                    <button className="primary" disabled={!!busy} onClick={() => download(item.id)}>Descargar</button>
                  )}
                  {item.installed && !item.active && (
                    <button className="primary" disabled={!!busy} onClick={() => activate(item.id)}>Activar</button>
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
        <h3>Embeddings RAG</h3>
        {(data.embeddings || []).map((item: any) => (
          <div key={item.id} className="scale-card">
            <strong>{item.name}</strong>
            <p className="muted">{item.clinical_notes}</p>
            <p>Estado: {item.installed ? "instalado · hybrid-semantic-onnx" : "no instalado · lexical-fallback"}</p>
            {!item.installed && (
              <button className="primary" onClick={() => download(item.id)}>Descargar embeddings ONNX</button>
            )}
          </div>
        ))}
      </div>
    </>
  );
}
