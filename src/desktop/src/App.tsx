import { FormEvent, useEffect, useMemo, useState } from "react";
import { analyzeStream, api, bootstrap, downloadResponse } from "./api";

type View = "license" | "home" | "case" | "radiology" | "settings" | "result";

const emptyVitals = { bp_sys: "", bp_dia: "", hr: "", rr: "", spo2: "", temp: "", glucose: "", gcs: "" };

export default function App() {
  const [ready, setReady] = useState(false);
  const [error, setError] = useState("");
  const [view, setView] = useState<View>("license");
  const [license, setLicense] = useState<any>(null);
  const [modules, setModules] = useState<any[]>([]);
  const [cases, setCases] = useState<any[]>([]);
  const [moduleId, setModuleId] = useState("medicina-interna");
  const [caseId, setCaseId] = useState("");
  const [result, setResult] = useState<any>(null);
  const [stream, setStream] = useState("");
  const [busy, setBusy] = useState(false);
  const [settings, setSettings] = useState<any>(null);

  async function refresh() {
    const lic = await api.license();
    setLicense(lic);
    const mods = await api.modules();
    setModules(mods.modules || []);
    const recent = await api.cases();
    setCases(recent.cases || []);
    if (lic.valid) setView((v) => (v === "license" ? "home" : v));
    else setView("license");
  }

  useEffect(() => {
    bootstrap()
      .then(refresh)
      .then(() => setReady(true))
      .catch((err) => setError(String(err)));
  }, []);

  if (!ready) {
    return (
      <div className="app">
        <header><h1>Localmed</h1></header>
        <main><div className="card">{error || "Conectando con el núcleo local…"}</div></main>
      </div>
    );
  }

  return (
    <div className="app">
      <header>
        <h1>Localmed · apoyo clínico offline</h1>
        <nav>
          <button onClick={() => setView("home")}>Inicio</button>
          <button onClick={() => { api.settings().then(setSettings); setView("settings"); }}>Ajustes</button>
          <button onClick={() => { api.settings().then(setSettings); setView("settings"); }}>Fuentes</button>
        </nav>
      </header>
      <main>
        {error && <p className="error">{error}</p>}
        {view === "license" && <LicenseScreen onActivated={refresh} />}
        {view === "home" && (
          <Home
            license={license}
            modules={modules}
            cases={cases}
            onOpen={(id: string) => {
              setModuleId(id);
              setResult(null);
              setView(id === "radiologia" ? "radiology" : "case");
            }}
            onCase={async (id: string) => {
              const data = await api.case(id);
              setCaseId(id);
              setModuleId(data.module_id);
              setResult(data.edited || data.output);
              setView("result");
            }}
          />
        )}
        {view === "case" && (
          <CaseForm
            moduleId={moduleId}
            busy={busy}
            stream={stream}
            onAnalyze={async (input: any) => {
              setBusy(true); setStream(""); setError("");
              try {
                const created = await api.createCase(moduleId, input);
                setCaseId(created.id);
                await analyzeStream(created.id, moduleId, input, (event) => {
                  if (event.event === "status") setStream((s) => s + event.message + "\n");
                  if (event.event === "token") setStream((s) => s + event.text + "\n");
                  if (event.event === "result") { setResult(event.data); setView("result"); }
                  if (event.event === "error") setError(event.message);
                });
                await refresh();
              } catch (err) {
                setError(String(err));
              } finally {
                setBusy(false);
              }
            }}
          />
        )}
        {view === "radiology" && (
          <RadiologyView
            onDone={(id, data) => { setCaseId(id); setResult(data); setModuleId("radiologia"); setView("result"); }}
          />
        )}
        {view === "result" && result && (
          <ResultView
            moduleId={moduleId}
            caseId={caseId}
            result={result}
            onChange={setResult}
            onBack={() => { refresh(); setView("home"); }}
          />
        )}
        {view === "settings" && <SettingsView settings={settings} onRebuild={async () => { await api.rebuild(); setSettings(await api.settings()); }} />}
      </main>
    </div>
  );
}

function LicenseScreen({ onActivated }: { onActivated: () => Promise<void> }) {
  const [text, setText] = useState("");
  const [msg, setMsg] = useState("");
  async function onFile(file: File) {
    setText(await file.text());
  }
  async function activate() {
    try {
      await api.activate(text);
      setMsg("Licencia activada");
      await onActivated();
    } catch (err) {
      setMsg(String(err));
    }
  }
  return (
    <div className="card">
      <h2>Activación de licencia</h2>
      <p className="muted">Cargue el archivo <code>.lic</code> firmado. La verificación es local (Ed25519) y no requiere internet.</p>
      <p>Para este prototipo puede usar <code>tools/license-issuer/samples/trial.lic</code>.</p>
      <input type="file" accept=".lic,.json" onChange={(e) => e.target.files && onFile(e.target.files[0])} />
      <label>O pegue el contenido</label>
      <textarea value={text} onChange={(e) => setText(e.target.value)} />
      <p><button className="primary" onClick={activate}>Activar</button></p>
      {msg && <p>{msg}</p>}
    </div>
  );
}

function Home({ license, modules, cases, onOpen, onCase }: any) {
  return (
    <>
      <div className="card">
        <h2>Módulos</h2>
        <p className="muted">
          Licencia {license?.plan || "—"} · {license?.holder || "sin titular"} · vence {license?.expires_at || "sin fecha"}
        </p>
        <div className="grid three">
          {modules.map((mod: any) => (
            <div key={mod.id} className={`module ${mod.enabled ? "" : "disabled"}`} onClick={() => mod.enabled && onOpen(mod.id)}>
              <h3>{mod.name}</h3>
              <p className="muted">{mod.description}</p>
              <small>{mod.enabled ? "Habilitado" : "No incluido en la licencia"}</small>
            </div>
          ))}
        </div>
      </div>
      <div className="card">
        <h2>Casos recientes</h2>
        {cases.length === 0 && <p className="muted">Aún no hay casos guardados.</p>}
        <ul>
          {cases.map((item: any) => (
            <li key={item.id}>
              <button className="secondary" onClick={() => onCase(item.id)}>{item.id}</button>{" "}
              {item.module_id} · {item.title} · {item.status}
            </li>
          ))}
        </ul>
      </div>
    </>
  );
}

function CaseForm({ moduleId, busy, stream, onAnalyze }: any) {
  const [form, setForm] = useState<any>({
    age: 55, sex: "M", chief_complaint: "", history_present_illness: "", past_history: "",
    medications: "", allergies: "", physical_exam: "", labs: "", ecg: "", surgical_history: "", imaging: "",
    vitals: { ...emptyVitals },
  });
  const title = moduleId === "cirugia-general" ? "Cirugía General" : "Medicina Interna";
  function set(key: string, value: any) { setForm((f: any) => ({ ...f, [key]: value })); }
  function setVital(key: string, value: string) {
    setForm((f: any) => ({ ...f, vitals: { ...f.vitals, [key]: value === "" ? null : Number(value) } }));
  }
  function submit(e: FormEvent) {
    e.preventDefault();
    onAnalyze(form);
  }
  return (
    <form className="card" onSubmit={submit}>
      <h2>Nuevo caso · {title}</h2>
      <p className="banner">Toda salida es un borrador de IA. El médico debe revisarlo.</p>
      <div className="row">
        <div><label>Edad</label><input type="number" value={form.age} onChange={(e) => set("age", Number(e.target.value))} /></div>
        <div><label>Sexo</label><select value={form.sex} onChange={(e) => set("sex", e.target.value)}><option>M</option><option>F</option><option>Otro</option></select></div>
      </div>
      <label>Motivo de consulta</label>
      <input required value={form.chief_complaint} onChange={(e) => set("chief_complaint", e.target.value)} />
      <label>Enfermedad actual</label>
      <textarea value={form.history_present_illness} onChange={(e) => set("history_present_illness", e.target.value)} />
      <label>Antecedentes</label>
      <textarea value={form.past_history} onChange={(e) => set("past_history", e.target.value)} />
      {moduleId === "cirugia-general" && (
        <>
          <label>Antecedentes quirúrgicos</label>
          <textarea value={form.surgical_history} onChange={(e) => set("surgical_history", e.target.value)} />
        </>
      )}
      <label>Examen físico</label>
      <textarea value={form.physical_exam} onChange={(e) => set("physical_exam", e.target.value)} />
      <div className="row">
        {["bp_sys", "bp_dia", "hr", "rr", "spo2", "temp", "glucose", "gcs"].map((key) => (
          <div key={key}><label>{key}</label><input value={form.vitals[key] ?? ""} onChange={(e) => setVital(key, e.target.value)} /></div>
        ))}
      </div>
      <label>Laboratorios</label>
      <textarea value={form.labs} onChange={(e) => set("labs", e.target.value)} />
      {moduleId === "medicina-interna" && (
        <>
          <label>ECG</label>
          <input value={form.ecg} onChange={(e) => set("ecg", e.target.value)} placeholder="Si no hay ECG en dolor torácico, el sistema lo marcará como faltante" />
        </>
      )}
      <p><button className="primary" disabled={busy}>{busy ? "Analizando…" : "Analizar caso"}</button></p>
      {stream && <div className="stream">{stream}</div>}
    </form>
  );
}

function RadiologyView({ onDone }: { onDone: (id: string, data: any) => void }) {
  const [files, setFiles] = useState<FileList | null>(null);
  const [ingest, setIngest] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  const [form, setForm] = useState({
    study_type: "RX_TORAX",
    age: 62,
    sex: "M",
    chief_complaint: "",
    clinical_suspicion: "",
    symptoms: "",
    history: "",
    prior_report: "",
  });
  async function upload() {
    if (!files) return;
    setBusy(true);
    try { setIngest(await api.ingest(files)); }
    finally { setBusy(false); }
  }
  async function analyze() {
    if (!ingest) return;
    setBusy(true);
    try {
      const data = await api.analyzeRadiology({
        study_id: ingest.study_id,
        study_type: form.study_type,
        prior_report: form.prior_report,
        clinical_context: {
          age_years: Number(form.age), sex: form.sex, chief_complaint: form.chief_complaint,
          clinical_suspicion: form.clinical_suspicion || form.chief_complaint,
          symptoms_duration: form.symptoms, relevant_history: form.history ? [form.history] : [],
          prior_report_text: form.prior_report,
        },
      });
      onDone(ingest.study_id, data);
    } finally { setBusy(false); }
  }
  return (
    <div className="card">
      <h2>Radiología</h2>
      <p className="banner">BORRADOR GENERADO POR IA — PENDIENTE DE REVISIÓN Y FIRMA MÉDICA</p>
      <p className="muted">Cargue DICOM (.dcm) o PNG/JPG. Las imágenes no DICOM muestran advertencia de posible pérdida de rango dinámico.</p>
      <input type="file" multiple accept=".dcm,.png,.jpg,.jpeg" onChange={(e) => setFiles(e.target.files)} />
      <p><button className="secondary" onClick={upload} disabled={busy}>Cargar y previsualizar</button></p>
      {ingest && (
        <div className="grid three">
          {ingest.images.map((img: any) => (
            <div key={img.image_id}>
              <img className="preview" src={img.preview_url} alt={img.filename} />
              <p className="muted">{img.filename} · {img.source_type}</p>
              <ul>{(img.quality?.notes || []).map((n: string) => <li key={n}>{n}</li>)}</ul>
            </div>
          ))}
        </div>
      )}
      <label>Tipo de estudio</label>
      <select value={form.study_type} onChange={(e) => setForm({ ...form, study_type: e.target.value })}>
        <option value="RX_TORAX">RX de tórax</option>
        <option value="RX_ABDOMEN_SIMPLE">RX de abdomen simple</option>
        <option value="RX_OSEA_BASICA">RX ósea básica</option>
      </select>
      <div className="row">
        <div><label>Edad</label><input type="number" value={form.age} onChange={(e) => setForm({ ...form, age: Number(e.target.value) })} /></div>
        <div><label>Sexo</label><select value={form.sex} onChange={(e) => setForm({ ...form, sex: e.target.value })}><option>M</option><option>F</option></select></div>
      </div>
      <label>Motivo / síntomas</label>
      <input value={form.chief_complaint} onChange={(e) => setForm({ ...form, chief_complaint: e.target.value })} />
      <label>Sospecha clínica</label>
      <input value={form.clinical_suspicion} onChange={(e) => setForm({ ...form, clinical_suspicion: e.target.value })} />
      <label>Antecedentes</label>
      <textarea value={form.history} onChange={(e) => setForm({ ...form, history: e.target.value })} />
      <label>Informe previo (opcional)</label>
      <textarea value={form.prior_report} onChange={(e) => setForm({ ...form, prior_report: e.target.value })} />
      <p><button className="primary" disabled={!ingest || busy} onClick={analyze}>Analizar estudio</button></p>
    </div>
  );
}

function ResultView({ moduleId, caseId, result, onChange, onBack }: any) {
  const radiology = moduleId === "radiologia";
  const [ack, setAck] = useState(false);
  const flags = result.red_flags || result.urgent_flags || [];
  const report = result.report_draft || {};
  async function exportFmt(fmt: string) {
    const res = radiology ? await api.exportRadiology(caseId, fmt) : await api.exportCase(caseId, fmt);
    await downloadResponse(res, `${caseId}.${fmt}`);
  }
  async function validate() {
    if (radiology) {
      const signed = await api.validateRadiology(caseId, result, ack || flags.length === 0);
      onChange(signed);
    } else {
      const signed = await api.validateCase(caseId, result);
      onChange(signed.edited);
    }
  }
  return (
    <div className="card">
      {result.ai_draft_banner && <div className="banner">{result.ai_draft_banner}</div>}
      {result.vision_notice && <p className="error">{result.vision_notice}</p>}
      <h2>Resultado · {caseId}</h2>
      {result.case_summary && <p>{result.case_summary}</p>}
      {flags.length > 0 && (
        <div>
          <h3>Banderas / alertas</h3>
          {flags.map((flag: any, idx: number) => (
            <div className="flag" key={idx}><strong>{flag.label || flag}</strong><div>{flag.reason}</div></div>
          ))}
          {radiology && (
            <label><input type="checkbox" checked={ack} onChange={(e) => setAck(e.target.checked)} /> Confirmo que leí las alertas de urgencia</label>
          )}
        </div>
      )}
      {result.differentials && (
        <>
          <h3>Diagnósticos diferenciales</h3>
          <ol>{result.differentials.map((d: any, i: number) => <li key={i}><strong>{d.diagnostico || d.name || d}</strong>{d.supports && <div className="muted">A favor: {(d.supports || []).join("; ")}</div>}</li>)}</ol>
        </>
      )}
      {result.conducta_sugerida && <p><strong>Conducta sugerida:</strong> {result.conducta_sugerida}. {result.conducta_detalle}</p>}
      {(result.suspicious_findings || result.findings) && (
        <>
          <h3>Hallazgos</h3>
          <ul>{(result.suspicious_findings || result.findings).map((f: any, i: number) => <li key={i}>{f.finding || f.region}: {f.location || f.description} ({f.confidence})</li>)}</ul>
        </>
      )}
      {result.clinical_correlation && (
        <>
          <h3>Correlato clínico</h3>
          <p>{result.clinical_correlation.summary}</p>
          <ol>{(result.clinical_correlation.differentials || result.clinical_correlation.ordered_differentials || []).map((d: any) => <li key={d.name || d}>{d.name || d}</li>)}</ol>
        </>
      )}
      {result.suggested_workup && (
        <>
          <h3>Plan / estudios sugeridos</h3>
          <ul>{result.suggested_workup.map((x: string) => <li key={x}>{x}</li>)}</ul>
        </>
      )}
      {result.missing_information?.length > 0 && (
        <>
          <h3>Información faltante</h3>
          <ul>{result.missing_information.map((x: any, i: number) => <li key={i}>{x.reason || x}</li>)}</ul>
        </>
      )}
      {radiology && (
        <>
          <h3>Borrador de informe (editable)</h3>
          {["indication", "technique", "comparison", "findings", "impression", "recommendations"].map((key) => (
            <div key={key}>
              <label>{key}</label>
              <textarea
                value={Array.isArray(report[key]) ? report[key].join("\n") : (report[key] || report[`${key}_text`] || "")}
                onChange={(e) => onChange({ ...result, report_draft: { ...report, [key]: key === "impression" ? e.target.value.split("\n") : e.target.value } })}
              />
            </div>
          ))}
        </>
      )}
      <h3>Citas de la base local</h3>
      {(result.citations || []).length === 0 && <p className="muted">No se recuperaron fuentes. El sistema no inventa citas.</p>}
      <ul>{(result.citations || []).map((c: any) => <li className="cite" key={c.chunk_id}>{c.title} · {c.section} · {c.chunk_id}</li>)}</ul>
      <p>
        <button className="primary" onClick={validate}>Validar / firmar</button>{" "}
        <button className="secondary" onClick={() => exportFmt("pdf")}>Exportar PDF</button>{" "}
        <button className="secondary" onClick={() => exportFmt("docx")}>DOCX</button>{" "}
        <button className="secondary" onClick={() => exportFmt("txt")}>TXT</button>{" "}
        <button className="secondary" onClick={() => exportFmt("json")}>JSON</button>{" "}
        <button className="secondary" onClick={onBack}>Volver</button>
      </p>
    </div>
  );
}

function SettingsView({ settings, onRebuild }: any) {
  const [sources, setSources] = useState<any>(null);
  useEffect(() => { api.sources().then(setSources).catch(() => setSources({ sources: [] })); }, []);
  if (!settings) return <div className="card">Cargando ajustes…</div>;
  return (
    <div className="card">
      <h2>Ajustes y estado</h2>
      <p>Modo LLM: {settings.mock_llm ? "simulado / respaldo" : "llama-server"}</p>
      <p>Modelo: {settings.model_path || "no encontrado"}</p>
      <p>llama-server: {settings.llama_binary || "no encontrado"} {settings.llama_error ? `· ${settings.llama_error}` : ""}</p>
      <p>Embeddings: {settings.embedding_backend}</p>
      <p>Visión: {settings.vision_model || "no hay modelo de visión; Radiología usa metadatos + clínica"}</p>
      <p>Hardware: {settings.hardware?.os} · RAM {settings.hardware?.ram_gb} GB · CPU {settings.hardware?.cpu_count} · {settings.hardware?.gpu}</p>
      <p>Datos: {settings.data_dir}</p>
      <button className="primary" onClick={onRebuild}>Reconstruir índices RAG</button>
      <h3>Fuentes y atribución</h3>
      <p className="muted">{sources?.attribution_note}</p>
      <ul>
        {(sources?.sources || []).slice(0, 40).map((src: any) => (
          <li key={`${src.module}-${src.source_id}`}>{src.module}: {src.title} · {src.license} · {src.source_id}</li>
        ))}
      </ul>
    </div>
  );
}
