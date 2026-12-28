import { useEffect, useMemo, useState } from "react";
import { api, downloadResponse } from "./api";
import RadiologyErrorBoundary from "./RadiologyErrorBoundary";
import RadiologyViewer from "./RadiologyViewer";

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

export default function RadiologyStation({ initialStudyId }: { initialStudyId?: string }) {
  const [studies, setStudies] = useState<any[]>([]);
  const [query, setQuery] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [modalityFilter, setModalityFilter] = useState("");
  const [openId, setOpenId] = useState<string | null>(initialStudyId || null);
  const [error, setError] = useState("");

  async function refresh() {
    const data = await api.radiologyStudies({ q: query, status: statusFilter, modality: modalityFilter });
    setStudies(data.studies || []);
  }
  useEffect(() => { refresh().catch((err) => setError(String(err))); }, [query, statusFilter, modalityFilter]);

  if (openId) {
    return <StudyWorkspace studyId={openId} onBack={() => { setOpenId(null); refresh().catch(() => undefined); }} />;
  }

  return (
    <div className="card">
      <h2>Radiología · lista de trabajo</h2>
      <p className="banner">BORRADOR DE APOYO — LA LECTURA Y LA FIRMA CORRESPONDEN AL MÉDICO</p>
      <p className="muted">Estudios locales cargados o guardados. Un hallazgo crítico no firmado queda priorizado. Un clic abre el visor.</p>
      {error && <p className="error">{error}</p>}
      <div className="row">
        <div><label>Buscar</label><input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="ID, motivo, modalidad" /></div>
        <div><label>Estado</label>
          <select value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
            <option value="">Todos</option>
            <option value="borrador">Borrador</option>
            <option value="pendiente de firma">Pendiente de firma</option>
            <option value="firmado">Firmado</option>
            <option value="enmendado">Enmendado</option>
          </select>
        </div>
        <div><label>Modalidad</label>
          <select value={modalityFilter} onChange={(e) => setModalityFilter(e.target.value)}>
            <option value="">Todas</option>
            <option value="RX_TORAX">RX de tórax</option>
            <option value="RX_ABDOMEN_SIMPLE">RX de abdomen</option>
            <option value="RX_OSEA_BASICA">RX ósea</option>
          </select>
        </div>
      </div>
      <p><button className="primary" onClick={() => setOpenId("nuevo")}>Nuevo estudio</button></p>
      {studies.length === 0 && <p className="muted">No hay estudios en la lista. Cargue un DICOM o PNG/JPG para comenzar.</p>}
      <table className="worklist">
        <thead><tr><th>Estudio</th><th>Estado</th><th>Modalidad</th><th>Prioridad</th><th>Motivo</th><th></th></tr></thead>
        <tbody>
          {studies.map((item) => (
            <tr key={item.id} className={item.unsigned_critical ? "critical-row" : ""}>
              <td>{item.id}</td>
              <td>{item.status_label}</td>
              <td>{item.study_type || item.modality || "—"}</td>
              <td>{item.red_flag ? <span className="badge-red">{item.priority === "critica" ? "Bandera crítica" : "Bandera roja"}</span> : "Rutinaria"}</td>
              <td>{item.chief_complaint || "—"}</td>
              <td><button className="secondary" onClick={() => setOpenId(item.id)}>Abrir</button></td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function StudyWorkspace({ studyId, onBack }: { studyId: string; onBack: () => void }) {
  const [files, setFiles] = useState<FileList | null>(null);
  const [ingest, setIngest] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  const [moduleInfo, setModuleInfo] = useState<any>(null);
  const [lists, setLists] = useState<any[]>([]);
  const [checked, setChecked] = useState<Record<string, boolean>>({});
  const [templateId, setTemplateId] = useState("rx_torax");
  const [viewerFindings, setViewerFindings] = useState<any[]>([]);
  const [result, setResult] = useState<any>(null);
  const [split, setSplit] = useState(true);
  const [splitPct, setSplitPct] = useState(55);
  const [imageIndex, setImageIndex] = useState(0);
  const [scales, setScales] = useState<any[]>([]);
  const [scaleInputs, setScaleInputs] = useState<Record<string, any>>({});
  const [scaleResults, setScaleResults] = useState<Record<string, any>>({});
  const [ack, setAck] = useState(false);
  const [signedMsg, setSignedMsg] = useState("");
  const [uploadError, setUploadError] = useState("");
  const [amendReason, setAmendReason] = useState("");
  const [versions, setVersions] = useState<any[]>([]);
  const [comm, setComm] = useState({ notified_physician: "", channel: "telefono", notified_at: "", read_back_confirmed: false, notes: "" });
  const [form, setForm] = useState({
    study_type: "RX_TORAX", age: "", sex: "M", chief_complaint: "", clinical_suspicion: "", symptoms: "", history: "", prior_report: "", projection: "PA",
  });

  useEffect(() => { api.module("radiologia").then(setModuleInfo).catch(() => setModuleInfo(null)); }, []);
  useEffect(() => { api.checklists("radiologia", form.study_type).then((d) => setLists(d.checklists || [])).catch(() => setLists([])); }, [form.study_type]);
  useEffect(() => { api.scales("radiologia").then((d) => setScales(d.scales || [])).catch(() => setScales([])); }, []);
  useEffect(() => {
    if (studyId === "nuevo") return;
    api.radiologyStudy(studyId).then((study) => {
      const images = (study.images || []).map((img: any) => ({ ...img, image_id: img.image_id || img.id, filename: img.filename, source_type: img.source_type, quality: img.quality, series_uid: img.metadata?.series_uid }));
      setIngest({ study_id: study.id, images });
      const payload = study.validated || study.output;
      if (payload) setResult(payload);
      const ctx = study.input?.clinical_context || {};
      setForm((prev) => ({
        ...prev,
        study_type: study.input?.study_type || prev.study_type,
        age: ctx.age_years != null ? String(ctx.age_years) : prev.age,
        sex: ctx.sex || prev.sex,
        chief_complaint: ctx.chief_complaint || "",
        clinical_suspicion: ctx.clinical_suspicion || "",
        history: Array.isArray(ctx.relevant_history) ? ctx.relevant_history.join("; ") : (ctx.relevant_history || ""),
        prior_report: study.input?.prior_report || ctx.prior_report_text || "",
      }));
      if (study.critical_communication_log) setComm((prev) => ({ ...prev, ...study.critical_communication_log }));
      setVersions(study.report_versions || []);
    }).catch(() => undefined);
  }, [studyId]);

  const current = ingest?.images?.[imageIndex];
  const flags = result?.red_flags || result?.urgent_flags || [];
  const report = result?.report_draft || {};
  const validated = ["validated", "validated_by_physician"].includes(result?.status);
  const criticalRequired = flags.some((flag: any) => String(flag.severity) === "critica" || flag.requires_immediate_communication);

  async function upload() {
    if (!files || files.length === 0) {
      setUploadError("Seleccione un archivo PNG, JPG o DICOM antes de previsualizar.");
      return;
    }
    setBusy(true);
    setUploadError("");
    try {
      const data = await api.ingest(files, ingest?.study_id);
      const images = Array.isArray(data?.images) ? data.images : [];
      const failed = images.filter((img: any) => img?.error || !img?.image_id);
      const loaded = images.filter((img: any) => img?.image_id && !img?.error);
      if (!loaded.length) {
        const detail = failed.map((img: any) => img.error || img.filename).filter(Boolean).join(" · ");
        setUploadError(detail || "No se pudo cargar ninguna imagen para previsualizar.");
        setIngest(null);
        return;
      }
      setIngest({ ...data, images: loaded });
      setImageIndex(0);
      if (failed.length) {
        setUploadError(failed.map((img: any) => img.error || `No se pudo cargar ${img.filename}`).join(" · "));
      }
    } catch (err) {
      setIngest(null);
      setUploadError(`No se pudo cargar o previsualizar el estudio. ${String(err).replace(/^Error:\s*/, "")}`);
    } finally {
      setBusy(false);
    }
  }

  async function analyze() {
    if (!ingest) return;
    if (form.age === "") { alert("Indique la edad antes de analizar."); return; }
    setBusy(true);
    try {
      await api.saveEncounter(ingest.study_id, { module_id: "radiologia", input: { study_type: form.study_type }, checklists: lists[0] ? { [lists[0].id]: checked } : {}, scales: scaleInputs });
      const data = await api.analyzeRadiology({
        study_id: ingest.study_id,
        study_type: form.study_type,
        prior_report: form.prior_report,
        viewer_findings: viewerFindings,
        template_id: templateId,
        projections: [form.projection],
        clinical_context: {
          age_years: Number(form.age), sex: form.sex, chief_complaint: form.chief_complaint,
          clinical_suspicion: form.clinical_suspicion || form.chief_complaint,
          symptoms_duration: form.symptoms, relevant_history: form.history ? [form.history] : [],
          prior_report_text: form.prior_report,
        },
      });
      setResult(data);
    } finally { setBusy(false); }
  }

  async function saveComm() {
    if (!ingest) return;
    const saved = await api.saveCriticalCommunication(ingest.study_id, { ...comm, notified_at: comm.notified_at || new Date().toISOString(), required: criticalRequired });
    setComm((prev) => ({ ...prev, ...saved.critical_communication_log }));
    setResult((prev: any) => prev ? { ...prev, critical_communication_log: saved.critical_communication_log } : prev);
    setSignedMsg("Registro de comunicación crítica guardado.");
  }

  async function validate() {
    if (!ingest || !result) return;
    if (criticalRequired) await saveComm();
    const signed = await api.validateRadiology(ingest.study_id, { ...result, critical_communication_log: { ...comm, required: criticalRequired } }, ack || flags.length === 0, { ...comm, required: criticalRequired });
    setResult(signed);
    setSignedMsg("Validado por el médico. El borrador original de IA se conserva en el registro.");
    const study = await api.radiologyStudy(ingest.study_id);
    setVersions(study.report_versions || []);
  }

  async function amend() {
    if (!ingest) return;
    if (!amendReason.trim()) { setSignedMsg("Indique el motivo de la enmienda."); return; }
    const amended = await api.amend(ingest.study_id, amendReason.trim(), result.report_draft || result);
    setResult(amended.output || amended);
    const study = await api.radiologyStudy(ingest.study_id);
    setVersions(study.report_versions || []);
    setSignedMsg(`Enmienda v${amended.version} abierta. La versión firmada anterior se conserva.`);
  }

  async function exportFmt(fmt: string) {
    if (!ingest) return;
    const res = await api.exportRadiology(ingest.study_id, fmt);
    await downloadResponse(res, `${ingest.study_id}.${fmt}`);
  }

  function insertFinding(text: string) {
    setViewerFindings((prev) => [...prev, { label: text, description: text, origin: "medico" }]);
    if (result?.report_draft) {
      const findings = Array.isArray(report.findings) ? report.findings.join("\n") : (report.findings || "");
      setResult({ ...result, report_draft: { ...report, findings: `${findings}\n${text}`.trim() } });
    }
  }

  const leftStyle = useMemo(() => ({ width: split ? `${splitPct}%` : "100%" }), [split, splitPct]);
  const rightStyle = useMemo(() => ({ width: split ? `${100 - splitPct}%` : "100%" }), [split, splitPct]);

  return (
    <div className="card radiology-station">
      <p><button className="secondary" onClick={onBack}>Volver a la lista de trabajo</button>{" "}
        <button className="secondary" onClick={() => setSplit((v) => !v)}>{split ? "Ocultar panel lateral" : "Vista dividida visor + informe"}</button>
      </p>
      <h2>Estación radiológica {ingest?.study_id ? `· ${ingest.study_id}` : ""}</h2>
      {validated ? <div className="banner ok-banner">Informe firmado. Documento validado por el médico. La versión firmada queda inmutable.</div> : <p className="banner">BORRADOR GENERADO POR IA — PENDIENTE DE REVISIÓN Y FIRMA MÉDICA</p>}
      {signedMsg && <p className="ok">{signedMsg}</p>}
      {split && <label className="muted">Ancho del visor {splitPct}% <input type="range" min={35} max={70} value={splitPct} onChange={(e) => setSplitPct(Number(e.target.value))} /></label>}
      <div className={split ? "split-workspace" : ""}>
        <div className="split-left" style={leftStyle}>
          <input type="file" multiple accept=".dcm,.dicom,.png,.jpg,.jpeg,.bmp,.webp,.tif,.tiff" onChange={(e) => setFiles(e.target.files)} />
          <p><button className="secondary" onClick={upload} disabled={busy}>Cargar y previsualizar</button></p>
          {uploadError && <p className="error">{uploadError}</p>}
          {ingest?.images?.length > 1 && (
            <p>{ingest.images.map((img: any, idx: number) => <button key={img.image_id} className={idx === imageIndex ? "primary" : "secondary"} onClick={() => setImageIndex(idx)}>{img.filename}</button>)}</p>
          )}
          {current?.image_id && (
            <RadiologyErrorBoundary onReset={() => setImageIndex(0)}>
              <RadiologyViewer studyId={ingest.study_id} imageId={current.image_id} studyType={form.study_type} projection={form.projection} label={`${current.filename} · ${current.source_type || "imagen"}`} onInsertFinding={insertFinding} />
            </RadiologyErrorBoundary>
          )}
          {current && <ul>{(current.quality?.notes || []).map((n: string) => <li key={n}>{n}</li>)}</ul>}
        </div>
        <div className="split-right" style={rightStyle}>
          <label>Tipo de estudio</label>
          <select value={form.study_type} onChange={(e) => setForm({ ...form, study_type: e.target.value })}>
            <option value="RX_TORAX">RX de tórax</option>
            <option value="RX_ABDOMEN_SIMPLE">RX de abdomen simple</option>
            <option value="RX_OSEA_BASICA">RX ósea básica</option>
          </select>
          <label>Proyección</label>
          <select value={form.projection} onChange={(e) => setForm({ ...form, projection: e.target.value })}>
            <option value="PA">PA</option><option value="AP_portatil">AP portátil</option><option value="LAT">Lateral</option>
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
          {moduleInfo?.lexicon?.modalities?.[form.study_type]?.one_click_normal_phrases && (
            <div>
              <h3>Frases normales de referencia</h3>
              {Object.entries(moduleInfo.lexicon.modalities[form.study_type].one_click_normal_phrases).map(([key, phrase]) => (
                <p key={key}><button type="button" className="secondary" onClick={() => setViewerFindings((prev) => [...prev, { label: key, description: String(phrase), origin: "medico" }])}>Insertar: {String(phrase).slice(0, 80)}</button></p>
              ))}
            </div>
          )}
          {viewerFindings.length > 0 && <ul>{viewerFindings.map((item, i) => <li key={i}>{item.label} {item.location || ""} {item.description || ""}</li>)}</ul>}
          {lists.map((list) => <div className="checklist" key={list.id}><h3>{list.name}</h3>{(list.sections || []).flatMap((section: any) => section.items || []).map((item: any) => <label key={item.id}><input type="checkbox" checked={!!checked[item.id]} onChange={(e) => setChecked((prev) => ({ ...prev, [item.id]: e.target.checked }))} /> {item.label}</label>)}</div>)}
          <h3>Escalas de imagen (apoyo determinista)</h3>
          <p className="muted">El médico introduce los rasgos. El sistema no asigna TI-RADS, BI-RADS, Lung-RADS ni Bosniak de forma autónoma a partir de los píxeles.</p>
          {scales.map((scale) => <div className="scale-card" key={scale.id}>
            <h4>{scale.name}</h4><p className="muted">{scale.citation}</p>
            {(scale.inputs || []).map((field: any) => <div key={field.id}>
              {field.type === "bool" && <label><input type="checkbox" checked={!!scaleInputs[scale.id]?.[field.id]} onChange={(e) => setScaleInputs((prev) => ({ ...prev, [scale.id]: { ...(prev[scale.id] || {}), [field.id]: e.target.checked } }))} /> {field.label}</label>}
              {field.type === "number" && <><label>{field.label}</label><input value={scaleInputs[scale.id]?.[field.id] ?? ""} onChange={(e) => setScaleInputs((prev) => ({ ...prev, [scale.id]: { ...(prev[scale.id] || {}), [field.id]: e.target.value === "" ? "" : Number(e.target.value) } }))} /></>}
              {field.type === "select" && <><label>{field.label}</label><select value={scaleInputs[scale.id]?.[field.id] ?? ""} onChange={(e) => setScaleInputs((prev) => ({ ...prev, [scale.id]: { ...(prev[scale.id] || {}), [field.id]: e.target.value } }))}><option value="">Seleccione</option>{(field.options || []).map((opt: any) => <option key={opt.value} value={opt.value}>{opt.label}</option>)}</select></>}
            </div>)}
            <button type="button" className="secondary" onClick={async () => { const computed = await api.computeScale(scale.id, scaleInputs[scale.id] || {}); setScaleResults((prev) => ({ ...prev, [scale.id]: computed })); }}>Calcular {scale.name}</button>
            {scaleResults[scale.id] && <div className="scale-result"><strong>{scaleResults[scale.id].complete ? `Resultado: ${scaleResults[scale.id].score}` : "Datos incompletos"}</strong><div>{scaleResults[scale.id].interpretation}</div><div>{scaleResults[scale.id].action}</div></div>}
          </div>)}
          <p><button className="primary" disabled={!ingest || busy} onClick={analyze}>Analizar estudio</button></p>
          {result && (
            <>
              {result.vision_notice && <p className="error">{result.vision_notice}</p>}
              {flags.length > 0 && <div><h3>Banderas / alertas</h3>{flags.map((flag: any, idx: number) => <div className="flag" key={idx}><strong>{asText(flag.label || flag.title || flag)}</strong><div>{asText(flag.reason || flag.immediate_action)}</div>{flag.communication_protocol && <div className="muted">{flag.communication_protocol}</div>}</div>)}
                <label><input type="checkbox" checked={ack} onChange={(e) => setAck(e.target.checked)} /> Confirmo que leí las alertas de urgencia</label>
              </div>}
              {(criticalRequired || comm.notified_physician) && (
                <div className="comm-log">
                  <h3>Registro de comunicación crítica</h3>
                  <p className="muted">Circuito cerrado: quién fue notificado, medio, hora y confirmación de lectura. Queda en el informe y en las exportaciones.</p>
                  <label>Médico notificado</label>
                  <input value={comm.notified_physician} onChange={(e) => setComm({ ...comm, notified_physician: e.target.value })} />
                  <label>Medio</label>
                  <select value={comm.channel} onChange={(e) => setComm({ ...comm, channel: e.target.value })}>
                    <option value="telefono">Teléfono</option>
                    <option value="presencial">Presencial</option>
                    <option value="mensajeria_interna">Mensajería interna</option>
                    <option value="no_aplica">No aplica</option>
                  </select>
                  <label>Hora local</label>
                  <input type="datetime-local" value={comm.notified_at} onChange={(e) => setComm({ ...comm, notified_at: e.target.value })} />
                  <label><input type="checkbox" checked={!!comm.read_back_confirmed} onChange={(e) => setComm({ ...comm, read_back_confirmed: e.target.checked })} /> Confirmación de lectura (read-back)</label>
                  <label>Notas</label>
                  <textarea value={comm.notes} onChange={(e) => setComm({ ...comm, notes: e.target.value })} />
                  <p><button type="button" className="secondary" onClick={saveComm}>Guardar comunicación</button></p>
                  {signedMsg.includes("comunicación") && <p className="ok">{signedMsg}</p>}
                </div>
              )}
              <h3>Borrador de informe (editable)</h3>
              {["indication", "technique", "comparison", "findings", "impression", "recommendations"].map((key) => (
                <div key={key}>
                  <label>{reportLabels[key] || key}</label>
                  <textarea
                    value={Array.isArray(report[key]) ? report[key].join("\n") : (report[key] || report[`${key}_text`] || "")}
                    onChange={(e) => setResult({ ...result, report_draft: { ...report, [key]: key === "impression" ? e.target.value.split("\n") : e.target.value } })}
                    disabled={validated}
                  />
                </div>
              ))}
              {versions.length > 0 && <p className="muted">Versiones: {versions.map((item) => `v${item.version_number} ${item.status}`).join(" · ")}</p>}
              <p>
                <button className="primary" onClick={validate} disabled={validated}>Validar / firmar</button>{" "}
                {validated && (<><input value={amendReason} onChange={(e) => setAmendReason(e.target.value)} placeholder="Motivo de la enmienda" /><button className="secondary" onClick={amend}>Crear enmienda</button>{" "}</>)}
                <button className="secondary" onClick={() => exportFmt("pdf")}>Exportar PDF</button>{" "}
                <button className="secondary" onClick={() => exportFmt("docx")}>DOCX</button>{" "}
                <button className="secondary" onClick={() => exportFmt("txt")}>TXT</button>{" "}
                <button className="secondary" onClick={() => exportFmt("md")}>Markdown</button>{" "}
                <button className="secondary" onClick={() => exportFmt("html")}>HTML</button>{" "}
                <button className="secondary" onClick={() => exportFmt("json")}>JSON</button>
              </p>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
