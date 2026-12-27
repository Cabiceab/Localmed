import { useEffect, useState } from "react";
import { analyzeStream, api, bootstrap, downloadResponse } from "./api";
import ConsultFlow from "./ConsultFlow";
import RadiologyViewer from "./RadiologyViewer";

type View = "license" | "home" | "case" | "radiology" | "settings" | "result";

const emptyVitals = { bp_sys: null, bp_dia: null, hr: null, rr: null, spo2: null, temp: null, glucose: null, gcs: null };
const vitalLabels: Record<string, string> = {
  bp_sys: "PA sistólica (mmHg)", bp_dia: "PA diastólica (mmHg)", hr: "FC (lpm)", rr: "FR (rpm)",
  spo2: "SpO2 (%)", temp: "Temperatura (°C)", glucose: "Glucometría (mg/dL)", gcs: "Glasgow",
};
const reportLabels: Record<string, string> = {
  indication: "Indicación", technique: "Técnica", comparison: "Comparación",
  findings: "Hallazgos", impression: "Impresión", recommendations: "Recomendaciones",
};

function asText(value: any): string {
  if (value == null) return "";
  if (typeof value === "string" || typeof value === "number" || typeof value === "boolean") return String(value);
  if (Array.isArray(value)) return value.map(asText).filter(Boolean).join("; ");
  return value.diagnostico || value.name || value.title || value.label || value.reason || value.description || value.finding || JSON.stringify(value);
}

function sanitizeCaseInput(input: any) {
  const vitals: Record<string, number | null> = {};
  for (const [key, value] of Object.entries(input.vitals || {})) {
    vitals[key] = value === "" || value == null || Number.isNaN(Number(value)) ? null : Number(value);
  }
  return { ...input, vitals };
}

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
          <button onClick={() => { setError(""); setView("home"); }}>Inicio</button>
          <button onClick={() => { setError(""); api.settings().then(setSettings); setView("settings"); }}>Ajustes</button>
          <button onClick={() => { setError(""); api.settings().then(setSettings); setView("settings"); }}>Fuentes</button>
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
              setError("");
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
          <ConsultFlow
            moduleId={moduleId}
            busy={busy}
            stream={stream}
            onAnalyze={async (input: any, existingId?: string) => {
              setBusy(true); setStream(""); setError("");
              try {
                const payload = sanitizeCaseInput(input);
                const id = existingId || (await api.createCase(moduleId, payload)).id;
                setCaseId(id);
                await analyzeStream(id, moduleId, payload, (event) => {
                  if (event.event === "status") setStream((s) => s + event.message + "\n");
                  if (event.event === "token") setStream((s) => s + event.text + "\n");
                  if (event.event === "result") { setResult(event.data); setView("result"); }
                  if (event.event === "error") setError([event.message, ...(event.details || [])].join(" · "));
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
      <p>
        <button className="primary" onClick={activate}>Activar</button>{" "}
        <button className="secondary" onClick={async () => {
          try {
            await api.trial();
            setMsg("Licencia de prueba activada");
            await onActivated();
          } catch (err) {
            setMsg(String(err));
          }
        }}>Activar licencia de prueba del prototipo</button>
      </p>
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

function RadiologyView({ onDone }: { onDone: (id: string, data: any) => void }) {
  const [files, setFiles] = useState<FileList | null>(null);
  const [ingest, setIngest] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  const [moduleInfo, setModuleInfo] = useState<any>(null);
  const [lists, setLists] = useState<any[]>([]);
  const [checked, setChecked] = useState<Record<string, boolean>>({});
  const [templateId, setTemplateId] = useState("rx_torax");
  const [viewerFindings, setViewerFindings] = useState<any[]>([]);
  const [form, setForm] = useState({
    study_type: "RX_TORAX",
    age: "",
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
  useEffect(() => { api.module("radiologia").then(setModuleInfo).catch(() => setModuleInfo(null)); }, []);
  useEffect(() => { api.checklists("radiologia", form.study_type).then((d) => setLists(d.checklists || [])).catch(() => setLists([])); }, [form.study_type]);
  async function analyze() {
    if (!ingest) return;
    if (form.age === "") { alert("Indique la edad antes de analizar."); return; }
    setBusy(true);
    try {
      await api.saveEncounter(ingest.study_id, { module_id: "radiologia", input: { study_type: form.study_type }, checklists: lists[0] ? { [lists[0].id]: checked } : {} });
      const data = await api.analyzeRadiology({
        study_id: ingest.study_id,
        study_type: form.study_type,
        prior_report: form.prior_report,
        viewer_findings: viewerFindings,
        template_id: templateId,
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
        <div>
          {ingest.images.map((img: any) => (
            <div key={img.image_id}>
              <RadiologyViewer studyId={ingest.study_id} imageId={img.image_id} studyType={form.study_type} label={`${img.filename} · ${img.source_type}`} />
              <p className="muted">{img.filename} · {img.source_type}{img.series_uid ? ` · serie ${img.series_uid}` : ""}</p>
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
        <div><label>Edad</label><input type="number" value={form.age} onChange={(e) => setForm({ ...form, age: e.target.value })} /></div>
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
      <label>Plantilla de informe</label>
      <select value={templateId} onChange={(e) => setTemplateId(e.target.value)}>
        {(moduleInfo?.templates || []).map((name: string) => <option key={name} value={name}>{name}</option>)}
      </select>
      {moduleInfo?.template_texts?.[templateId] && <pre className="stream">{moduleInfo.template_texts[templateId].slice(0, 600)}</pre>}
      {moduleInfo?.lexicon?.modalities?.[form.study_type]?.one_click_normal_phrases && (
        <div>
          <h3>Frases normales de referencia</h3>
          {Object.entries(moduleInfo.lexicon.modalities[form.study_type].one_click_normal_phrases).map(([key, phrase]) => (
            <p key={key}><button type="button" className="secondary" onClick={() => setViewerFindings((prev) => [...prev, { label: key, description: phrase, origin: "medico" }])}>Insertar: {String(phrase).slice(0, 80)}</button></p>
          ))}
        </div>
      )}
      {moduleInfo?.lexicon?.modalities?.[form.study_type] && (
        <p><button type="button" className="secondary" onClick={() => {
          const lex = moduleInfo.lexicon.modalities[form.study_type];
          const descriptor = (lex.descriptors || [])[0];
          const zone = (lex.zones || [])[0];
          if (descriptor) setViewerFindings((prev) => [...prev, { label: descriptor, location: zone, origin: "medico" }]);
        }}>Marcar descriptor del visor</button></p>
      )}
      {viewerFindings.length > 0 && <ul>{viewerFindings.map((item, i) => <li key={i}>{item.label} {item.location || ""} {item.description || ""}</li>)}</ul>}
      {lists.map((list) => <div className="checklist" key={list.id}><h3>{list.name}</h3>{(list.sections || []).flatMap((section: any) => section.items || []).map((item: any) => <label key={item.id}><input type="checkbox" checked={!!checked[item.id]} onChange={(e) => setChecked((prev) => ({ ...prev, [item.id]: e.target.checked }))} /> {item.label}</label>)}</div>)}
      <p><button className="primary" disabled={!ingest || busy} onClick={analyze}>Analizar estudio</button></p>
    </div>
  );
}

function ResultView({ moduleId, caseId, result, onChange, onBack }: any) {
  const radiology = moduleId === "radiologia";
  const [ack, setAck] = useState(false);
  const [signedMsg, setSignedMsg] = useState("");
  const [amendReason, setAmendReason] = useState("");
  const [versions, setVersions] = useState<any[]>([]);
  const flags = result.red_flags || result.urgent_flags || [];
  const report = result.report_draft || {};
  const validated = ["validated", "validated_by_physician"].includes(result.status);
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
    setSignedMsg("Validado por el médico. El borrador original de IA se conserva en el registro.");
    if (radiology) {
      const study = await api.radiologyStudy(caseId);
      setVersions(study.report_versions || []);
    }
  }
  async function amend() {
    if (!amendReason.trim()) {
      setSignedMsg("Indique el motivo de la enmienda.");
      return;
    }
    const amended = await api.amend(caseId, amendReason.trim(), result.report_draft || result);
    onChange(amended.output || amended);
    const study = await api.radiologyStudy(caseId);
    setVersions(study.report_versions || []);
    setSignedMsg(`Enmienda v${amended.version} abierta. La versión firmada anterior se conserva.`);
  }
  return (
    <div className="card">
      {validated ? <div className="banner ok-banner">Informe firmado. Documento validado por el médico. La versión firmada queda inmutable.</div> : (result.ai_draft_banner && <div className="banner">{result.ai_draft_banner}</div>)}
      {signedMsg && <p className="ok" role="status">{signedMsg}</p>}
      {radiology && versions.length > 0 && (
        <p className="muted">Versiones: {versions.map((item) => `v${item.version_number} ${item.status}`).join(" · ")}</p>
      )}
      {result.vision_notice && <p className="error">{result.vision_notice}</p>}
      <h2>Resultado · {caseId}</h2>
      {result.case_summary && <p>{result.case_summary}</p>}
      {(result.fase || result.urgencia || result.sindrome) && (
        <p className="muted">Fase: {result.fase || "—"} · Urgencia: {result.urgencia || "—"} · Síndrome: {String(result.sindrome || "—").replace(/_/g, " ")}</p>
      )}
      {result.technical_quality && (
        <>
          <h3>Calidad técnica</h3>
          <p>Adecuación: {result.technical_quality.adequacy}{result.technical_quality.non_dicom_warning ? " · advertencia no DICOM" : ""}</p>
          <ul>{(result.technical_quality.limitations || []).map((n: string, i: number) => <li key={i}>{n}</li>)}</ul>
        </>
      )}
      {flags.length > 0 && (
        <div>
          <h3>Banderas / alertas</h3>
          {flags.map((flag: any, idx: number) => (
            <div className="flag" key={idx}><strong>{asText(flag.label || flag.title || flag)}</strong><div>{asText(flag.reason || flag.immediate_action)}</div>{flag.communication_protocol && <div className="muted">{flag.communication_protocol}</div>}</div>
          ))}
          {radiology && (
            <label><input type="checkbox" checked={ack} onChange={(e) => setAck(e.target.checked)} /> Confirmo que leí las alertas de urgencia</label>
          )}
        </div>
      )}
      {result.differentials && (
        <>
          <h3>Diagnósticos diferenciales</h3>
          <ol>{result.differentials.map((d: any, i: number) => <li key={i}><strong>{asText(d)}</strong>{d?.supports && <div className="muted">A favor: {asText(d.supports)}</div>}{d?.against && <div className="muted">En contra: {asText(d.against)}</div>}{d?.reasoning && <div className="muted">Razonamiento: {asText(d.reasoning)}</div>}{d?.suggested_test && <div className="muted">Estudio sugerido: {asText(d.suggested_test)}</div>}</li>)}</ol>
        </>
      )}
      {result.conducta_sugerida && <p><strong>Conducta sugerida:</strong> {String(result.conducta_sugerida).replace(/_/g, " ")}. {result.conducta_detalle}</p>}
      {(result.suspicious_findings || result.findings) && (
        <>
          <h3>Hallazgos</h3>
          <ul>{(result.suspicious_findings || result.findings).map((f: any, i: number) => <li key={i}>{asText(f.finding || f.region)}: {asText(f.location || f.description)} ({asText(f.confidence)})</li>)}</ul>
        </>
      )}
      {result.clinical_correlation && (
        <>
          <h3>Correlato clínico</h3>
          <p>{result.clinical_correlation.summary}</p>
          <ol>{(result.clinical_correlation.differentials || result.clinical_correlation.ordered_differentials || []).map((d: any, i: number) => <li key={i}>{asText(d)}</li>)}</ol>
        </>
      )}
      {result.suggested_workup && (
        <>
          <h3>Plan / estudios sugeridos</h3>
          <ul>{result.suggested_workup.map((x: any, i: number) => <li key={i}>{asText(x)}</li>)}</ul>
        </>
      )}
      {result.suggested_plan && (
        <>
          <h3>Plan sugerido</h3>
          <ul>{result.suggested_plan.map((x: any, i: number) => <li key={i}>{asText(x)}</li>)}</ul>
        </>
      )}
      {result.preparacion_preoperatoria?.length > 0 && (
        <>
          <h3>Preparación preoperatoria</h3>
          <ul>{result.preparacion_preoperatoria.map((x: any, i: number) => <li key={i}>{asText(x)}</li>)}</ul>
        </>
      )}
      {result.consideraciones_intraoperatorias?.length > 0 && (
        <>
          <h3>Consideraciones intraoperatorias</h3>
          <ul>{result.consideraciones_intraoperatorias.map((x: any, i: number) => <li key={i}>{asText(x)}</li>)}</ul>
        </>
      )}
      {result.seguimiento_postoperatorio?.length > 0 && (
        <>
          <h3>Seguimiento postoperatorio</h3>
          <ul>{result.seguimiento_postoperatorio.map((x: any, i: number) => <li key={i}>{asText(x)}</li>)}</ul>
        </>
      )}
      {result.missing_information?.length > 0 && (
        <>
          <h3>Información faltante</h3>
          <ul>{result.missing_information.map((x: any, i: number) => <li key={i}>{asText(x.reason || x)}</li>)}</ul>
        </>
      )}
      {radiology && (
        <>
          <h3>Borrador de informe (editable)</h3>
          {["indication", "technique", "comparison", "findings", "impression", "recommendations"].map((key) => (
            <div key={key}>
              <label>{reportLabels[key] || key}</label>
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
      <ul>{(result.citations || []).map((c: any) => <li className="cite" key={c.chunk_id}>{c.title || c.fuente || c.doc_id || c.source_id} · {c.section || c.seccion} · {c.chunk_id}</li>)}</ul>
      <p>
        <button className="primary" onClick={validate} disabled={validated}>Validar / firmar</button>{" "}
        {radiology && validated && (
          <>
            <input value={amendReason} onChange={(e) => setAmendReason(e.target.value)} placeholder="Motivo de la enmienda" />
            <button className="secondary" onClick={amend}>Crear enmienda</button>{" "}
          </>
        )}
        <button className="secondary" onClick={() => exportFmt("pdf")}>Exportar PDF</button>{" "}
        <button className="secondary" onClick={() => exportFmt("docx")}>DOCX</button>{" "}
        <button className="secondary" onClick={() => exportFmt("txt")}>TXT</button>{" "}
        <button className="secondary" onClick={() => exportFmt("md")}>Markdown</button>{" "}
        <button className="secondary" onClick={() => exportFmt("html")}>HTML imprimible</button>{" "}
        <button className="secondary" onClick={() => exportFmt("json")}>JSON</button>{" "}
        <button className="secondary" onClick={async () => { const note = await api.note(caseId); await navigator.clipboard.writeText(note.text); setSignedMsg("Nota copiada al portapapeles."); }}>Copiar nota</button>{" "}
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
      <p>Modo LLM: {settings.mock_llm ? "simulado / respaldo (no se está usando el modelo GGUF en este arranque)" : "llama-server"}</p>
      <p>Modelo en disco: {settings.model_path || "no encontrado"}</p>
      <p>llama-server: {settings.mock_llm ? "no activo en este arranque" : (settings.llama_binary || "no encontrado")} {settings.llama_error ? `· ${settings.llama_error}` : ""}</p>
      <p>Embeddings: {settings.embedding_backend}</p>
      <p>Visión: {settings.vision_ready ? `activa · ${settings.vision_model}` : (settings.vision_model || "no hay modelo de visión; Radiología no lee píxeles y lo declara")}</p>
      {settings.vision_error && <p className="muted">Visión: {settings.vision_error}</p>}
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
