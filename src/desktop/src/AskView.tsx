import { FormEvent, useEffect, useState } from "react";
import { api, askStream } from "./api";

const KINDS: Record<string, string> = { guia: "Guía", ficha: "Ficha de medicamento", educativo: "Material educativo" };

function Passage({ text, highlight }: { text: string; highlight?: string }) {
  const at = highlight ? text.indexOf(highlight) : -1;
  return (
    <p style={{ whiteSpace: "pre-wrap" }}>
      {at < 0 ? text : <>{text.slice(0, at)}<mark>{highlight}</mark>{text.slice(at + highlight!.length)}</>}
    </p>
  );
}

export default function AskView() {
  const [question, setQuestion] = useState("");
  const [asked, setAsked] = useState("");
  const [status, setStatus] = useState("");
  const [text, setText] = useState("");
  const [sources, setSources] = useState<any[]>([]);
  const [done, setDone] = useState<any>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [engine, setEngine] = useState<any>(null);

  useEffect(() => {
    let timer: ReturnType<typeof setTimeout>;
    let active = true;
    const check = () => api.askStatus().then((s) => {
      if (!active) return;
      setEngine(s);
      if (s.llm_starting || s.library === "preparando") timer = setTimeout(check, 3000);
    }).catch(() => undefined);
    check();
    return () => { active = false; clearTimeout(timer); };
  }, []);

  async function submit(e: FormEvent) {
    e.preventDefault();
    if (busy || question.trim().length < 3) return;
    setBusy(true); setError(""); setText(""); setSources([]); setDone(null); setAsked(question.trim()); setStatus("");
    try {
      await askStream(question.trim(), (event) => {
        if (event.event === "status") setStatus(event.message);
        if (event.event === "sources") setSources(event.sources);
        if (event.event === "token") setText((t) => t + event.text);
        if (event.event === "done") { setDone(event); setText(event.answer || ""); }
        if (event.event === "error") setError(event.message);
      });
    } catch (err) {
      setError(String(err));
    } finally {
      setBusy(false); setStatus("");
    }
  }

  return (
    <div className="card">
      <h2>Pregúntele a Localmed</h2>
      <p className="muted">Responde con las guías, fichas de medicamentos y temas instalados en este equipo, sin internet. No escriba nombres ni documentos del paciente.</p>
      {engine && !engine.llm_ready && <p className="banner">{engine.llm_starting ? "El modelo local está arrancando. Mientras tanto verá los fragmentos encontrados." : "No hay un modelo local activo: verá los fragmentos encontrados, sin respuesta redactada. Descárguelo en Modelos locales."}</p>}
      {engine?.library === "preparando" && <p className="muted">Preparando la biblioteca general. Por ahora se busca solo en las especialidades.</p>}
      {engine?.library === "error" && <p className="error">No se pudo preparar la biblioteca general. Se busca solo en las especialidades.</p>}
      <form onSubmit={submit}>
        <label htmlFor="pregunta">Su pregunta</label>
        <textarea id="pregunta" maxLength={600} value={question} onChange={(e) => setQuestion(e.target.value)} placeholder="Ej. ¿Cómo manejo una crisis hipertensiva en el embarazo?" />
        <p><button className="primary" disabled={busy || question.trim().length < 3}>{busy ? "Respondiendo…" : "Preguntar"}</button></p>
      </form>
      {status && <p className="muted" role="status">{status}</p>}
      {error && <p className="error">{error}</p>}
      {asked && (text || done) && <>
        <h3>{asked}</h3>
        {(done?.warnings || []).map((w: string) => <div className="flag" key={w}><strong>Revise: </strong>{w}</div>)}
        {done?.note && <p className="banner">{done.note}</p>}
        {text && <p style={{ whiteSpace: "pre-wrap" }}>{text}</p>}
        {done && !done.covered && <p className="muted">Pruebe con otras palabras o consulte una fuente externa. Localmed no responde sin respaldo.</p>}
        {done && <p className="muted">{done.disclaimer}</p>}
      </>}
      {sources.length > 0 && <>
        <h3>Fuentes consultadas</h3>
        {sources.map((s) => (
          <details className="scale-card" key={`${asked}-${s.n}-${done?.mode === "fragmentos"}`} open={done?.mode === "fragmentos" || undefined}>
            <summary>[{s.n}] {s.title} · {s.section}{s.year ? ` · ${s.year}` : ""}{KINDS[s.kind] ? ` · ${KINDS[s.kind]}` : ""}</summary>
            <Passage text={s.text} highlight={s.key} />
            {s.url && <p className="muted">Original (requiere internet): {s.url}</p>}
          </details>
        ))}
      </>}
    </div>
  );
}
