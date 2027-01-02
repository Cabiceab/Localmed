import { useEffect, useState } from "react";
import { analyzeStream, api, bootstrap, downloadResponse, readCoreDiagnostics, retryCore } from "./api";
import AskView from "./AskView";
import ChatView from "./ChatView";
import ConsultFlow from "./ConsultFlow";
import ModelManager from "./ModelManager";
import RadiologyErrorBoundary from "./RadiologyErrorBoundary";
import RadiologyStation from "./RadiologyStation";

type View = "license" | "home" | "case" | "radiology" | "settings" | "result" | "models" | "about" | "ask" | "chat";

// Igual que BETA_NOTICE en src/core/localmed/__init__.py (lo comprueba test_beta_notice.py).
const BETA_NOTICE = "Versión beta de prueba. No usar con pacientes: contenido pendiente de revisión médica.";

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
  const numericKeys = ["age", "age_days", "age_months", "weight_kg", "height_cm", "gestational_age_weeks", "capillary_refill_sec", "convulsion_duration_min", "postpartum_days", "estimated_blood_loss_ml", "fetal_heart_rate_bpm"];
  const next = { ...input, vitals };
  for (const key of numericKeys) {
    if (!(key in next)) continue;
    const value = next[key];
    next[key] = value === "" || value == null || Number.isNaN(Number(value)) ? null : Number(value);
  }
  return next;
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
  const [health, setHealth] = useState<any>(null);
  const [coreLogs, setCoreLogs] = useState<string>("");
  const [retrying, setRetrying] = useState(false);

  async function connectCore() {
    setError("");
    setReady(false);
    try {
      await bootstrap();
      await refresh();
      setReady(true);
    } catch (err) {
      const diag = await readCoreDiagnostics();
      setCoreLogs(diag ? `${diag.core_log}\n${diag.launch_log}\n${diag.boot_log}` : "");
      setError(String(err));
    }
  }

  async function refresh() {
    const lic = await api.license();
    setLicense(lic);
    const mods = await api.modules();
    setModules(mods.modules || []);
    const recent = await api.cases();
    setCases(recent.cases || []);
    try {
      setHealth(await api.health());
    } catch {
      setHealth(null);
    }
    if (lic.valid) setView((v) => (v === "license" ? "home" : v));
    else setView("license");
  }

  useEffect(() => {
    connectCore();
  }, []);

  if (!ready) {
    return (
      <div className="app">
        <header><h1>Localmed</h1></header>
        <main>
          <div className="card">
            {error ? (
              <>
                <p><strong>No se pudo cargar el núcleo local.</strong></p>
                <p>{error}</p>
                {coreLogs && (
                  <p className="muted" style={{ whiteSpace: "pre-wrap" }}>
                    Registros:{`\n`}{coreLogs}
                  </p>
                )}
                <p className="muted">
                  En Windows el registro suele estar en %LOCALAPPDATA%\com.localmed.desktop\logs.
                  Si SmartScreen o Defender bloquearon localmed-core.exe, permita la aplicación y reintente.
                </p>
                <button
                  disabled={retrying}
                  onClick={async () => {
                    setRetrying(true);
                    try {
                      await retryCore();
                    } catch {
                      // Si el comando no está disponible, igual se reintenta la conexión.
                    }
                    await connectCore();
                    setRetrying(false);
                  }}
                >
                  {retrying ? "Reintentando…" : "Reintentar"}
                </button>
              </>
            ) : (
              "Conectando con el núcleo local…"
            )}
          </div>
        </main>
      </div>
    );
  }

  return (
    <div className="app">
      <header>
        <h1>Localmed · apoyo clínico offline</h1>
        <nav>
          <button onClick={() => { setError(""); setView("home"); }}>Inicio</button>
          <button onClick={() => { setError(""); setView("chat"); }}>Consultar IA</button>
          <button onClick={() => { setError(""); setView("ask"); }}>Buscar en guías</button>
          <button onClick={() => { setError(""); setView("models"); }}>Modelos locales</button>
          <button onClick={() => { setError(""); api.settings().then(setSettings); setView("settings"); }}>Ajustes</button>
          <button onClick={() => { setError(""); api.settings().then(setSettings); setView("settings"); }}>Fuentes</button>
          <button onClick={() => { setError(""); setView("about"); }}>Acerca de</button>
        </nav>
      </header>
      <p className="beta-notice" role="note">{BETA_NOTICE}</p>
      <main>
        {error && <p className="error">{error}</p>}
        {view === "license" && <LicenseScreen onActivated={refresh} />}
        {health?.llm_badge && view !== "license" && (
          <div className={`engine-banner ${health.mock_llm ? "demo" : "live"}`}>
            {health.llm_badge} · RAG {health.retrieval_mode || health.embedding_backend}
            {health.built_with_llama ? ` · ${health.built_with_llama}` : ""}
          </div>
        )}
        {view === "home" && (
          <Home
            license={license}
            modules={modules}
            cases={cases}
            health={health}
            onModels={() => setView("models")}
            onOpen={(id: string) => {
              setError("");
              setModuleId(id);
              setResult(null);
              setCaseId("");
              setView(id === "radiologia" ? "radiology" : "case");
            }}
            onCase={async (id: string) => {
              const data = await api.case(id);
              setCaseId(id);
              setModuleId(data.module_id);
              setResult(data.edited || data.output);
              setView(data.module_id === "radiologia" ? "radiology" : "result");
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
          <RadiologyErrorBoundary>
            <RadiologyStation initialStudyId={moduleId === "radiologia" && caseId ? caseId : undefined} />
          </RadiologyErrorBoundary>
        )}
        {view === "result" && result && (
          <ResultView
            moduleId={moduleId}
            caseId={caseId}
            result={result}
            health={health}
            onChange={setResult}
            onBack={() => { refresh(); setView("home"); }}
          />
        )}
        {view === "ask" && <AskView />}
        {view !== "license" && <div hidden={view !== "chat"}><ChatView active={view === "chat"} onModels={() => setView("models")} /></div>}
        {view === "models" && <ModelManager onChanged={async () => { setHealth(await api.health()); }} onAbout={() => setView("about")} />}
        {view === "about" && <AboutView />}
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

function Home({ license, modules, cases, health, onOpen, onCase, onModels }: any) {
  return (
    <>
      {health?.mock_llm && (
        <div className="card">
          <h2>Primer arranque</h2>
          <p>No hay un modelo GGUF activo. Puede trabajar en modo demostración o instalar un modelo local para inferencia real offline.</p>
          <button className="primary" onClick={onModels}>Abrir Modelos locales</button>
        </div>
      )}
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

function ResultView({ moduleId, caseId, result, health, onChange, onBack }: any) {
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
      {health?.mock_llm || result.model_metadata?.mode === "mock" || result.model_metadata?.model_id === "mock-llm" || result.model_metadata?.mode === "rules_and_rag_draft" ? (
        <p className="badge badge-demo">Modo demostración (sin modelo GGUF instalado)</p>
      ) : (
        <p className="badge badge-ok">GGUF local</p>
      )}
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
      {result.suggested_plan && !result.que_hacer_ahora?.length && (
        <>
          <h3>Plan sugerido</h3>
          <ul>{result.suggested_plan.map((x: any, i: number) => <li key={i}>{asText(x)}</li>)}</ul>
        </>
      )}
      {result.que_hacer_ahora?.length > 0 && (
        <>
          <h3>Qué hacer ahora con lo disponible</h3>
          <ul>{result.que_hacer_ahora.map((x: any, i: number) => <li key={i}>{asText(x)}</li>)}</ul>
        </>
      )}
      {result.cuando_y_como_remitir?.length > 0 && (
        <>
          <h3>Cuándo y cómo remitir</h3>
          <ul>{result.cuando_y_como_remitir.map((x: any, i: number) => <li key={i}>{asText(x)}</li>)}</ul>
        </>
      )}
      {result.suggested_questions?.length > 0 && (
        <>
          <h3>Preguntas clave</h3>
          <ul>{result.suggested_questions.map((x: any, i: number) => <li key={i}>{asText(x)}</li>)}</ul>
        </>
      )}
      {result.weight_based_dosing_notes?.length > 0 && (
        <>
          <h3>Orientación ponderal</h3>
          <ul>{result.weight_based_dosing_notes.map((x: any, i: number) => <li key={i}>{asText(x)}</li>)}</ul>
        </>
      )}
      {result.age_vitals_interpretation?.length > 0 && (
        <>
          <h3>Signos vitales según la edad</h3>
          <ul>{result.age_vitals_interpretation.map((x: any, i: number) => <li key={i}>{asText(x)}</li>)}</ul>
        </>
      )}
      {result.caregiver_warning_signs?.length > 0 && (
        <>
          <h3>Signos de alarma para el cuidador</h3>
          <ul>{result.caregiver_warning_signs.map((x: any, i: number) => <li key={i}>{asText(x)}</li>)}</ul>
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

function PassphraseBox() {
  const [phrase, setPhrase] = useState("");
  const [msg, setMsg] = useState("");
  return (
    <div className="scale-card">
      <strong>Frase de cifrado del historial</strong>
      <p className="muted">Opcional. Protege notas y casos guardados con una clave derivada de su frase. Mínimo 8 caracteres.</p>
      <input type="password" value={phrase} onChange={(e) => setPhrase(e.target.value)} placeholder="Frase de cifrado" />
      <p>
        <button className="secondary" onClick={async () => {
          try {
            const status = await api.setPassphrase(phrase);
            setMsg(`Cifrado actualizado (${status.backend}).`);
          } catch (err) {
            setMsg(String(err));
          }
        }}>Guardar frase</button>
      </p>
      {msg && <p>{msg}</p>}
    </div>
  );
}

function LearningBox() {
  const [data, setData] = useState<any>(null);
  const [msg, setMsg] = useState("");
  const run = (call: Promise<any>) => call.then((d) => { setData(d); setMsg(""); }).catch((err) => setMsg(String(err)));
  useEffect(() => { run(api.learning()); }, []);
  return (
    <div className="scale-card">
      <strong>Aprendizaje en este equipo</strong>
      <p className="muted">Cuando usted elige el motivo en la lista y firma el caso, Localmed recuerda cómo estaba escrito. Con {data?.min_cases ?? 2} casos que coincidan, lo propone solo. Queda cifrado aquí y no se envía a nadie.</p>
      {data && <label><input type="checkbox" checked={data.enabled} onChange={(e) => run(api.setLearning(e.target.checked))} /> Aprender de los casos firmados</label>}
      {data?.items.length === 0 && <p>Aún no ha aprendido nada.</p>}
      {data?.items.length > 0 && <ul>
        {data.items.map((item: any) => (
          <li key={item.case_id}>
            «{item.phrase}» → {item.label} · {item.active ? "en uso" : "sin usar todavía"}{" "}
            <button className="secondary" onClick={() => run(api.forgetLearning(item.case_id))}>Olvidar</button>
          </li>
        ))}
      </ul>}
      {msg && <p>{msg}</p>}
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
      <p>Modo LLM: {settings.llm_badge || (settings.mock_llm ? "Modo demostración (sin modelo GGUF instalado)" : "GGUF local")}</p>
      <p>Modelo activo: {settings.mock_llm ? "ninguno (modo demostración)" : (settings.model_path || "no encontrado")}</p>
      <p>Modelo en disco: {settings.model_path || "no encontrado"}</p>
      <p>llama-server: {settings.mock_llm ? "no activo en este arranque" : (settings.llama_binary || "no encontrado")} {settings.llama_error ? `· ${settings.llama_error}` : ""}</p>
      <p>Embeddings: {settings.embedding_backend} · RAG {settings.retrieval_mode || "lexical-fallback"}</p>
      <p>Cifrado en reposo: {settings.encryption?.enabled ? `activo (${settings.encryption.backend})` : "inactivo"}</p>
      <PassphraseBox />
      <LearningBox />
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
      {sources?.library?.length > 0 && <>
        <p className="muted">{sources.library_note}</p>
        <details>
          <summary>Ver las {sources.library.length} fuentes de la biblioteca general</summary>
          <ul>
            {sources.library.map((src: any) => (
              <li key={src.source_id}>{src.authors ? `${src.authors} ` : ""}{src.title}. {src.organization_or_journal}{src.year ? `, ${src.year}` : ""} · {src.license_url || src.license} · {src.url}</li>
            ))}
          </ul>
        </details>
      </>}
    </div>
  );
}

function AboutView() {
  const [catalog, setCatalog] = useState<any>(null);
  useEffect(() => { api.models().then(setCatalog).catch(() => setCatalog({ llm: [], embeddings: [] })); }, []);
  const models = [...(catalog?.llm || []), ...(catalog?.embeddings || [])];
  return (
    <div className="card">
      <h2>Acerca de Localmed</h2>
      <p>Localmed es una herramienta de apoyo a la decisión clínica. Todo resultado es un borrador que el médico debe revisar.</p>
      <p className="llama-badge" role="note">Built with Llama</p>
      <p>Llama 3.2 is licensed under the Llama 3.2 Community License, Copyright © Meta Platforms, Inc. All Rights Reserved.</p>
      <p className="muted">Los nombres Localmed Ligero, Consultorio, Estándar y Pro identifican el producto. El modelo técnico, el tamaño, la cuantización y la licencia se listan abajo y en Modelos locales.</p>
      <h3>Licencias de modelos de terceros</h3>
      {!catalog && <p>Cargando catálogo…</p>}
      <table className="worklist">
        <thead>
          <tr>
            <th>Nombre Localmed</th>
            <th>Modelo técnico</th>
            <th>Licencia</th>
            <th>Uso comercial</th>
          </tr>
        </thead>
        <tbody>
          {models.map((item: any) => (
            <tr key={item.id} className={item.evaluation_only ? "eval-row" : ""}>
              <td>{item.display_name || item.name}</td>
              <td>{item.name}<div className="muted">{item.parameters || ""} {item.quantization || ""}</div></td>
              <td>
                {item.license}
                {item.license_url && <div><a href={item.license_url} target="_blank" rel="noreferrer">Texto oficial</a></div>}
              </td>
              <td>{item.evaluation_only ? "solo evaluación / no comercial" : "sí, conservando avisos"}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <h3>Textos que se conservan</h3>
      <ul>
        <li>Apache License 2.0 — Qwen2.5 1.5B, 7B y 14B; SmolVLM opcional; clasificador de RX opcional.</li>
        <li>Llama 3.2 Community License y Acceptable Use Policy — Localmed Consultorio.</li>
        <li>MIT — Localmed Índice (multilingual-e5-small).</li>
        <li>Qwen RESEARCH LICENSE AGREEMENT — Localmed Evaluación 3B, solo evaluación / no comercial.</li>
      </ul>
      <p className="muted">Qwen2.5 72B no se ofrece: su licencia oficial no es Apache-2.0. El detalle está en docs/licencias-modelos.md.</p>
    </div>
  );
}
