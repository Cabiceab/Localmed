import { Fragment, KeyboardEvent, ReactNode, useEffect, useRef, useState } from "react";
import { api, chatStream } from "./api";

type Source = { n: number; title: string; section: string; text: string; key: string; url?: string | null; year?: number | string | null };
type Turn = {
  role: "user" | "assistant";
  content: string;
  sources?: Source[];
  literal?: { n: number; text: string }[];
  flags?: { label: string; action: string }[];
  warnings?: string[];
  disclaimer?: string;
  failed?: boolean;
  stopped?: boolean;
};

const EXAMPLES = [
  "¿Cómo diferencio una neumonía viral de una bacteriana?",
  "Paciente de 58 años con dolor torácico y sudoración: ¿qué hago primero?",
  "Explíqueme cómo interpretar una gasometría arterial",
  "¿Puedo usar losartán en el embarazo?",
];

function inline(text: string): ReactNode[] {
  return text.split(/(\*\*[^*]+\*\*|⚠)/).map((part, i) => {
    if (part === "⚠") return <abbr key={i} className="unverified" title="Cifra que no aparece en las fuentes consultadas">⚠</abbr>;
    return part.startsWith("**") && part.endsWith("**") && part.length > 4 ? <strong key={i}>{part.slice(2, -2)}</strong> : <Fragment key={i}>{part}</Fragment>;
  });
}

/** El modelo escribe Markdown sencillo: negritas, títulos y viñetas. */
function Answer({ text }: { text: string }) {
  return <>{text.split("\n").map((line, i) => {
    if (!line.trim()) return null;
    const heading = line.match(/^#{1,6}\s+(.*)/);
    if (heading) return <p key={i}><strong>{inline(heading[1].replace(/\*\*/g, ""))}</strong></p>;
    const bullet = line.match(/^(\s*)(?:[-*•]|(\d+)[.)])\s+(.*)/);
    if (bullet) return <div key={i} className="chat-item" style={{ marginLeft: bullet[1].length * 6 }}><span>{bullet[2] ? `${bullet[2]}.` : "•"}</span><span>{inline(bullet[3])}</span></div>;
    return <p key={i}>{inline(line)}</p>;
  })}</>;
}

export default function ChatView({ active, onModels }: { active: boolean; onModels: () => void }) {
  const [turns, setTurns] = useState<Turn[]>([]);
  const [draft, setDraft] = useState("");
  const [status, setStatus] = useState("");
  const [busy, setBusy] = useState(false);
  const [engine, setEngine] = useState<any>(null);
  const [models, setModels] = useState<any[]>([]);
  const [switching, setSwitching] = useState(false);
  const [error, setError] = useState("");
  const abort = useRef<AbortController | null>(null);
  const end = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!active) return;
    let timer: ReturnType<typeof setTimeout>;
    let alive = true;
    const check = () => api.askStatus().then((s: any) => {
      if (!alive) return;
      setEngine(s);
      if (s.llm_starting || s.library === "preparando") timer = setTimeout(check, 3000);
    }).catch(() => undefined);
    check();
    api.models().then((m: any) => alive && setModels(m.llm.filter((x: any) => x.installed))).catch(() => undefined);
    return () => { alive = false; clearTimeout(timer); };
  }, [active]);

  useEffect(() => { end.current?.scrollIntoView({ block: "nearest" }); }, [turns, status]);
  useEffect(() => () => abort.current?.abort(), []);

  const current = models.find((m) => m.filename === engine?.model);

  async function choose(id: string) {
    setSwitching(true); setError("");
    try {
      const result = await api.modelActivate(id);
      if (!result.runtime?.started) setError(result.runtime?.error || "El modelo no arrancó.");
    } catch (err) {
      setError(String(err));
    }
    setEngine(await api.askStatus().catch(() => null));
    setSwitching(false);
  }

  async function send(text: string) {
    const question = text.trim();
    if (!question || busy || switching || !engine?.llm_ready) return;
    // Lo que falló no se reenvía al modelo como parte de la conversación.
    const past = turns.filter((t, i) => t.content && !t.failed && !turns[i + 1]?.failed);
    const sent = [...past, { role: "user" as const, content: question }].slice(-20).map(({ role, content }) => ({ role, content }));
    while (sent[0].role !== "user") sent.shift();
    setTurns((all) => [...all, { role: "user", content: question }, { role: "assistant", content: "" }]);
    setDraft(""); setBusy(true); setError(""); setStatus("Enviando…");
    const update = (change: (turn: Turn) => Partial<Turn>) =>
      setTurns((all) => all.map((t, i) => (i === all.length - 1 ? { ...t, ...change(t) } : t)));
    const controller = new AbortController();
    abort.current = controller;
    let finished = false;
    try {
      await chatStream(sent, (event) => {
        if (event.event === "status") setStatus(event.message);
        if (event.event === "flags") update(() => ({ flags: event.flags }));
        if (event.event === "sources") update(() => ({ sources: event.sources, literal: event.literal }));
        if (event.event === "token") { setStatus(""); update((t) => ({ content: t.content + event.text })); }
        if (event.event === "done") { finished = true; update(() => ({ content: event.answer, warnings: event.warnings, disclaimer: event.disclaimer })); }
        if (event.event === "error") { finished = true; setError(event.message); update(() => ({ failed: true })); }
      }, controller.signal);
      if (!finished) { setError("La respuesta se interrumpió."); update(() => ({ failed: true })); }
    } catch (err) {
      if (controller.signal.aborted) update((t) => ({ stopped: true, failed: !t.content }));
      else { setError(err instanceof Error ? err.message : String(err)); update(() => ({ failed: true })); }
    } finally {
      abort.current = null;
      setBusy(false); setStatus("");
    }
  }

  function onKey(e: KeyboardEvent<HTMLTextAreaElement>) {
    if (e.key === "Enter" && !e.shiftKey && !e.nativeEvent.isComposing) { e.preventDefault(); send(draft); }
  }

  return (
    <div className="card chat">
      <div className="chat-head">
        <div>
          <h2>Consultar a la IA</h2>
          <p className="muted">Conversación directa con el modelo instalado en este equipo, sin internet. No se guarda. No escriba nombres ni documentos del paciente.</p>
        </div>
        <div className="chat-tools">
          {models.length > 0 && <>
            <label htmlFor="modelo-chat">Modelo</label>
            <select id="modelo-chat" value={current?.id || ""} disabled={busy || switching || engine?.llm_starting} onChange={(e) => choose(e.target.value)}>
              {!current && <option value="">Elija un modelo</option>}
              {models.map((m) => <option key={m.id} value={m.id}>{m.display_name} · {m.name}{m.evaluation_only ? " (no comercial)" : ""}</option>)}
            </select>
          </>}
          <button className="secondary" disabled={busy || turns.length === 0} onClick={() => { setTurns([]); setError(""); }}>Nueva conversación</button>
        </div>
      </div>
      {switching && <p className="banner" role="status">Cargando el modelo…</p>}
      {!switching && engine && !engine.llm_ready && (engine.llm_starting
        ? <p className="banner" role="status">El modelo local está arrancando. Puede tardar un minuto.</p>
        : <p className="banner">No hay un modelo de IA activo. <button className="secondary" onClick={onModels}>Ir a Modelos locales</button></p>)}

      <div className="chat-log">
        {turns.length === 0 && <div className="chat-empty">
          <p>Puede preguntar lo que necesite y seguir la conversación. Por ejemplo:</p>
          {EXAMPLES.map((q) => <button key={q} className="secondary" disabled={!engine?.llm_ready || switching} onClick={() => send(q)}>{q}</button>)}
        </div>}
        {turns.map((turn, i) => turn.role === "user"
          ? <div key={i} className="chat-user">{turn.content}</div>
          : <div key={i} className="chat-ai">
            {turn.flags?.map((f) => <div className="flag" key={f.label}><strong>{f.label}. </strong>{f.action}</div>)}
            {turn.literal && turn.literal.length > 0 && <div className="chat-literal">
              <strong>Lo que dicen las fuentes, textual</strong>
              {turn.literal.map((q) => {
                const source = turn.sources?.find((s) => s.n === q.n);
                return <blockquote key={q.n}>{q.text}<cite>{source?.title} · {source?.section}</cite></blockquote>;
              })}
            </div>}
            {turn.content && <div className="chat-answer"><strong className="chat-label">Respuesta de la IA</strong><Answer text={turn.content} /></div>}
            {turn.stopped && <p className="muted">Respuesta detenida. Las cifras no se alcanzaron a comprobar.</p>}
            {turn.failed && !turn.stopped && <p className="error">No se completó la respuesta.</p>}
            {turn.warnings?.map((w) => <p className="chat-warning" key={w}>{w}</p>)}
            {turn.sources && turn.sources.length > 0 && !turn.failed && <details className="model-details">
              <summary>Fuentes locales consultadas ({turn.sources.length})</summary>
              {turn.sources.map((s) => <details className="scale-card" key={s.n}>
                <summary>{s.title} · {s.section}{s.year ? ` · ${s.year}` : ""}</summary>
                <p style={{ whiteSpace: "pre-wrap" }}>{s.text}</p>
              </details>)}
            </details>}
            {turn.disclaimer && <p className="muted chat-small">{turn.disclaimer}</p>}
          </div>)}
        {status && <p className="muted" role="status">{status}</p>}
        <div ref={end} />
      </div>
      {error && <p className="error" role="alert">{error}</p>}
      <form className="chat-form" onSubmit={(e) => { e.preventDefault(); send(draft); }}>
        <textarea aria-label="Su mensaje" maxLength={2000} value={draft} onChange={(e) => setDraft(e.target.value)} onKeyDown={onKey}
          placeholder="Escriba su pregunta. Enter envía; Mayús + Enter cambia de línea." />
        {busy
          ? <button type="button" className="secondary" onClick={() => abort.current?.abort()}>Detener</button>
          : <button className="primary" disabled={!draft.trim() || switching || !engine?.llm_ready}>Enviar</button>}
      </form>
    </div>
  );
}
