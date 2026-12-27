import { FormEvent, useEffect, useState } from "react";
import { api } from "./api";

const STEPS = [
  ["motivo", "Motivo de consulta"],
  ["antecedentes", "Antecedentes"],
  ["examen", "Signos vitales y examen"],
  ["escalas", "Escalas y listas"],
  ["analisis", "Análisis"],
  ["plan", "Plan y documentación"],
];

export default function ConsultFlow({ moduleId, busy, stream, onAnalyze }: any) {
  const [step, setStep] = useState("motivo");
  const [caseId, setCaseId] = useState("");
  const [scales, setScales] = useState<any[]>([]);
  const [lists, setLists] = useState<any[]>([]);
  const [scaleInputs, setScaleInputs] = useState<Record<string, any>>({});
  const [results, setResults] = useState<Record<string, any>>({});
  const [checked, setChecked] = useState<Record<string, Record<string, boolean>>>({});
  const [alerts, setAlerts] = useState<any[]>([]);
  const [form, setForm] = useState<any>({
    age: 55, sex: "M", chief_complaint: "", history_present_illness: "", past_history: "",
    medications: "", allergies: "", physical_exam: "", labs: "", ecg: "", surgical_history: "", fase: "preoperatoria",
    vitals: { bp_sys: null, bp_dia: null, hr: null, rr: null, spo2: null, temp: null, glucose: null, gcs: null },
  });
  useEffect(() => {
    api.scales(moduleId).then((d) => setScales(d.scales || []));
    api.checklists(moduleId).then((d) => setLists(d.checklists || []));
  }, [moduleId]);
  useEffect(() => {
    const t = setTimeout(() => {
      api.evaluateAlerts({ module_id: moduleId, input: form, scales: scaleInputs, checklists: checked }).then((d) => setAlerts(d.alerts || [])).catch(() => undefined);
    }, 250);
    return () => clearTimeout(t);
  }, [JSON.stringify(form), JSON.stringify(scaleInputs), JSON.stringify(checked), moduleId]);

  function set(key: string, value: any) { setForm((f: any) => ({ ...f, [key]: value })); }
  async function persist() {
    let id = caseId;
    if (!id) { id = (await api.createCase(moduleId, form)).id; setCaseId(id); }
    const encounter = await api.saveEncounter(id, { module_id: moduleId, input: form, step, scales: scaleInputs, checklists: checked });
    return { id, encounter };
  }
  async function submit(e: FormEvent) {
    e.preventDefault();
    const saved = await persist();
    onAnalyze(form, saved.id);
  }
  const missing = [];
  if (!form.chief_complaint) missing.push("Motivo de consulta");
  if (!form.allergies) missing.push("Alergias");
  if (form.vitals.spo2 == null || form.vitals.bp_sys == null) missing.push("Signos vitales");

  return (
    <form className="card" onSubmit={submit}>
      <h2>Consulta guiada · {moduleId === "cirugia-general" ? "Cirugía General" : "Medicina Interna"}</h2>
      <p className="banner">Borrador de apoyo. Escalas y alertas se calculan sin el modelo de lenguaje.</p>
      <div className="steps">{STEPS.map(([id, label], i) => <button type="button" key={id} className={step === id ? "primary" : "secondary"} onClick={() => setStep(id)}>{i + 1}. {label}</button>)}</div>
      {missing.length > 0 && <p className="error">Datos críticos pendientes: {missing.join(" · ")}</p>}
      {alerts.map((alert) => <div className="flag" key={alert.id}><strong>{alert.severity}: {alert.title}</strong><div>{alert.reason}</div><div className="muted">Disparador: {JSON.stringify(alert.trigger)}</div></div>)}
      {step === "motivo" && <>
        <div className="row"><div><label>Edad</label><input type="number" value={form.age} onChange={(e) => set("age", Number(e.target.value))} /></div><div><label>Sexo</label><select value={form.sex} onChange={(e) => set("sex", e.target.value)}><option>M</option><option>F</option></select></div></div>
        <label>Motivo de consulta</label><input required value={form.chief_complaint} onChange={(e) => set("chief_complaint", e.target.value)} />
        <label>Enfermedad actual</label><textarea value={form.history_present_illness} onChange={(e) => set("history_present_illness", e.target.value)} />
      </>}
      {step === "antecedentes" && <>
        <label>Antecedentes</label><textarea value={form.past_history} onChange={(e) => set("past_history", e.target.value)} />
        <label>Medicamentos</label><textarea value={form.medications} onChange={(e) => set("medications", e.target.value)} />
        <label>Alergias</label><input value={form.allergies} onChange={(e) => set("allergies", e.target.value)} />
        {moduleId === "cirugia-general" && <><label>Fase</label><select value={form.fase} onChange={(e) => set("fase", e.target.value)}><option value="preoperatoria">Preoperatoria</option><option value="intraoperatoria">Intraoperatoria</option><option value="postoperatoria">Postoperatoria</option></select><label>Antecedentes quirúrgicos</label><textarea value={form.surgical_history} onChange={(e) => set("surgical_history", e.target.value)} /></>}
      </>}
      {step === "examen" && <>
        <div className="row">{Object.entries({ bp_sys: "PA sistólica", bp_dia: "PA diastólica", hr: "FC", rr: "FR", spo2: "SpO2", temp: "Temperatura", glucose: "Glucometría", gcs: "Glasgow" }).map(([key, label]) => <div key={key}><label>{label}</label><input value={form.vitals[key] ?? ""} onChange={(e) => setForm((f: any) => ({ ...f, vitals: { ...f.vitals, [key]: e.target.value === "" ? null : Number(e.target.value) } }))} /></div>)}</div>
        <label>Examen físico</label><textarea value={form.physical_exam} onChange={(e) => set("physical_exam", e.target.value)} />
        <label>Laboratorios</label><textarea value={form.labs} onChange={(e) => set("labs", e.target.value)} />
        {moduleId === "medicina-interna" && <><label>ECG</label><input value={form.ecg} onChange={(e) => set("ecg", e.target.value)} /></>}
      </>}
      {step === "escalas" && <>
        <h3>Escalas</h3>
        {scales.map((scale) => <div className="scale-card" key={scale.id}>
          <h4>{scale.name}</h4><p className="muted">{scale.citation}</p>
          {(scale.inputs || []).map((field: any) => <div key={field.id}>
            {field.type === "bool" && <label><input type="checkbox" checked={!!scaleInputs[scale.id]?.[field.id]} onChange={(e) => setScaleInputs((prev) => ({ ...prev, [scale.id]: { ...(prev[scale.id] || {}), [field.id]: e.target.checked } }))} /> {field.label}</label>}
            {field.type === "number" && <><label>{field.label}</label><input value={scaleInputs[scale.id]?.[field.id] ?? ""} onChange={(e) => setScaleInputs((prev) => ({ ...prev, [scale.id]: { ...(prev[scale.id] || {}), [field.id]: e.target.value === "" ? "" : Number(e.target.value) } }))} /></>}
            {field.type === "select" && <><label>{field.label}</label><select value={scaleInputs[scale.id]?.[field.id] ?? ""} onChange={(e) => setScaleInputs((prev) => ({ ...prev, [scale.id]: { ...(prev[scale.id] || {}), [field.id]: e.target.value } }))}><option value="">Seleccione</option>{(field.options || []).map((opt: any) => <option key={opt.value} value={opt.value}>{opt.label}</option>)}</select></>}
          </div>)}
          <button type="button" className="secondary" onClick={async () => { const result = await api.computeScale(scale.id, scaleInputs[scale.id] || {}); setResults((prev) => ({ ...prev, [scale.id]: result })); }}>Calcular {scale.name}</button>
          {results[scale.id] && <div className="scale-result"><strong>{results[scale.id].complete || String(results[scale.id].score || "").startsWith("ingreso") ? `Resultado: ${results[scale.id].score}` : "Datos incompletos"}</strong><div>{results[scale.id].interpretation}</div><div>{results[scale.id].action}</div>{(results[scale.id].details || []).slice(0, 12).map((item: any, idx: number) => <div className="muted" key={idx}>{item.label}: {item.points}</div>)}</div>}
        </div>)}
        <h3>Listas de verificación</h3>
        {lists.map((list) => <div className="checklist" key={list.id}><h4>{list.name}</h4><p className="muted">{list.citation}</p>{(list.sections || []).map((section: any) => <div key={section.id}><strong>{section.title}</strong>{(section.items || []).map((item: any) => <label key={item.id}><input type="checkbox" checked={!!checked[list.id]?.[item.id]} onChange={(e) => setChecked((prev) => ({ ...prev, [list.id]: { ...(prev[list.id] || {}), [item.id]: e.target.checked } }))} /> {item.label}</label>)}</div>)}</div>)}
        <button type="button" className="secondary" onClick={() => persist()}>Guardar escalas y listas</button>
      </>}
      {step === "analisis" && <><p><button className="primary" disabled={busy}>{busy ? "Analizando…" : "Analizar caso"}</button></p>{stream && <div className="stream">{stream}</div>}</>}
      {step === "plan" && <p>El plan se documenta en el resultado después del análisis. Puede volver a cualquier paso.</p>}
    </form>
  );
}
