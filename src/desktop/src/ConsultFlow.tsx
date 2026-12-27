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

const MODULE_TITLES: Record<string, string> = {
  "cirugia-general": "Cirugía General",
  "medicina-interna": "Medicina Interna",
  ginecologia_obstetricia: "Ginecología y Obstetricia",
};

function emptyForm(moduleId: string) {
  const obgyn = moduleId === "ginecologia_obstetricia";
  return {
    age: obgyn ? 29 : 55,
    sex: obgyn ? "F" : "M",
    chief_complaint: "",
    history_present_illness: "",
    past_history: "",
    medications: "",
    allergies: "",
    physical_exam: "",
    labs: "",
    imaging: "",
    ecg: "",
    surgical_history: "",
    fase: "preoperatoria",
    pregnancy_status: obgyn ? "desconocido" : "",
    pregnancy_test_result: obgyn ? "no_realizada" : "",
    gestational_age_weeks: null as number | null,
    lmp_date: "",
    obstetric_formula: "",
    postpartum_days: null as number | null,
    menopause_status: obgyn ? "desconocido" : "",
    estimated_blood_loss_ml: null as number | null,
    fetal_heart_rate_bpm: null as number | null,
    gynecologic_obstetric_history: "",
    contraception_method: "",
    vitals: { bp_sys: null, bp_dia: null, hr: null, rr: null, spo2: null, temp: null, glucose: null, gcs: null },
  };
}

export default function ConsultFlow({ moduleId, busy, stream, onAnalyze }: any) {
  const obgyn = moduleId === "ginecologia_obstetricia";
  const [step, setStep] = useState("motivo");
  const [caseId, setCaseId] = useState("");
  const [scales, setScales] = useState<any[]>([]);
  const [lists, setLists] = useState<any[]>([]);
  const [scaleInputs, setScaleInputs] = useState<Record<string, any>>({});
  const [results, setResults] = useState<Record<string, any>>({});
  const [checked, setChecked] = useState<Record<string, Record<string, boolean>>>({});
  const [alerts, setAlerts] = useState<any[]>([]);
  const [form, setForm] = useState<any>(() => emptyForm(moduleId));
  useEffect(() => {
    setForm(emptyForm(moduleId));
    setStep("motivo");
    setCaseId("");
    setScaleInputs({});
    setResults({});
    setChecked({});
    setAlerts([]);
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
  if (obgyn && !form.pregnancy_test_result) missing.push("Prueba de embarazo");
  if (obgyn && (form.pregnancy_status === "embarazada" || form.pregnancy_status === "posparto") && !form.obstetric_formula) missing.push("Fórmula obstétrica");
  if (obgyn && form.pregnancy_status === "embarazada" && (form.gestational_age_weeks == null || form.gestational_age_weeks === "")) missing.push("Edad gestacional");

  return (
    <form className="card" onSubmit={submit}>
      <h2>Consulta guiada · {MODULE_TITLES[moduleId] || moduleId}</h2>
      <p className="banner">Borrador de apoyo. Escalas y alertas se calculan sin el modelo de lenguaje.</p>
      <div className="steps">{STEPS.map(([id, label], i) => <button type="button" key={id} className={step === id ? "primary" : "secondary"} onClick={() => setStep(id)}>{i + 1}. {label}</button>)}</div>
      {missing.length > 0 && <p className="error">Datos críticos pendientes: {missing.join(" · ")}</p>}
      {alerts.map((alert) => <div className="flag" key={alert.id}><strong>{alert.severity}: {alert.title}</strong><div>{alert.reason}</div><div className="muted">Disparador: {JSON.stringify(alert.trigger)}</div></div>)}
      {step === "motivo" && <>
        <div className="row"><div><label>Edad</label><input type="number" value={form.age} onChange={(e) => set("age", Number(e.target.value))} /></div><div><label>Sexo</label><select value={form.sex} onChange={(e) => set("sex", e.target.value)}><option>M</option><option>F</option></select></div></div>
        <label>Motivo de consulta</label><input required value={form.chief_complaint} onChange={(e) => set("chief_complaint", e.target.value)} />
        <label>Enfermedad actual</label><textarea value={form.history_present_illness} onChange={(e) => set("history_present_illness", e.target.value)} />
        {obgyn && <>
          <div className="row">
            <div><label>Estado gestacional</label><select value={form.pregnancy_status} onChange={(e) => set("pregnancy_status", e.target.value)}><option value="embarazada">Embarazada</option><option value="posparto">Posparto</option><option value="no_embarazada">No embarazada</option><option value="desconocido">Desconocido</option></select></div>
            <div><label>Prueba de embarazo (β-hCG)</label><select value={form.pregnancy_test_result} onChange={(e) => set("pregnancy_test_result", e.target.value)}><option value="positiva">Positiva</option><option value="negativa">Negativa</option><option value="pendiente">Pendiente</option><option value="no_realizada">No realizada</option></select></div>
          </div>
          <div className="row">
            <div><label>FUM</label><input value={form.lmp_date} onChange={(e) => set("lmp_date", e.target.value)} placeholder="YYYY-MM-DD" /></div>
            <div><label>Edad gestacional (semanas)</label><input type="number" value={form.gestational_age_weeks ?? ""} onChange={(e) => set("gestational_age_weeks", e.target.value === "" ? null : Number(e.target.value))} /></div>
            <div><label>Fórmula obstétrica G-P-C-A-V</label><input value={form.obstetric_formula} onChange={(e) => set("obstetric_formula", e.target.value)} placeholder="G2P1C0A0V1" /></div>
          </div>
          <div className="row">
            <div><label>Días posparto</label><input type="number" value={form.postpartum_days ?? ""} onChange={(e) => set("postpartum_days", e.target.value === "" ? null : Number(e.target.value))} /></div>
            <div><label>Estado menopáusico</label><select value={form.menopause_status} onChange={(e) => set("menopause_status", e.target.value)}><option value="premenopausica">Premenopáusica</option><option value="perimenopausica">Perimenopáusica</option><option value="posmenopausica">Posmenopáusica</option><option value="desconocido">Desconocido</option></select></div>
            <div><label>Pérdida sanguínea estimada (mL)</label><input type="number" value={form.estimated_blood_loss_ml ?? ""} onChange={(e) => set("estimated_blood_loss_ml", e.target.value === "" ? null : Number(e.target.value))} /></div>
            <div><label>FCF (lpm)</label><input type="number" value={form.fetal_heart_rate_bpm ?? ""} onChange={(e) => set("fetal_heart_rate_bpm", e.target.value === "" ? null : Number(e.target.value))} /></div>
          </div>
        </>}
      </>}
      {step === "antecedentes" && <>
        <label>Antecedentes</label><textarea value={form.past_history} onChange={(e) => set("past_history", e.target.value)} />
        {obgyn && <><label>Antecedentes gineco-obstétricos</label><textarea value={form.gynecologic_obstetric_history} onChange={(e) => set("gynecologic_obstetric_history", e.target.value)} /><label>Anticoncepción</label><input value={form.contraception_method} onChange={(e) => set("contraception_method", e.target.value)} /></>}
        <label>Medicamentos</label><textarea value={form.medications} onChange={(e) => set("medications", e.target.value)} />
        <label>Alergias</label><input value={form.allergies} onChange={(e) => set("allergies", e.target.value)} />
        {moduleId === "cirugia-general" && <><label>Fase</label><select value={form.fase} onChange={(e) => set("fase", e.target.value)}><option value="preoperatoria">Preoperatoria</option><option value="intraoperatoria">Intraoperatoria</option><option value="postoperatoria">Postoperatoria</option></select><label>Antecedentes quirúrgicos</label><textarea value={form.surgical_history} onChange={(e) => set("surgical_history", e.target.value)} /></>}
      </>}
      {step === "examen" && <>
        <div className="row">{Object.entries({ bp_sys: "PA sistólica", bp_dia: "PA diastólica", hr: "FC", rr: "FR", spo2: "SpO2", temp: "Temperatura", glucose: "Glucometría", gcs: "Glasgow" }).map(([key, label]) => <div key={key}><label>{label}</label><input value={form.vitals[key] ?? ""} onChange={(e) => setForm((f: any) => ({ ...f, vitals: { ...f.vitals, [key]: e.target.value === "" ? null : Number(e.target.value) } }))} /></div>)}</div>
        <label>Examen físico</label><textarea value={form.physical_exam} onChange={(e) => set("physical_exam", e.target.value)} />
        <label>Laboratorios</label><textarea value={form.labs} onChange={(e) => set("labs", e.target.value)} />
        {obgyn && <><label>Imágenes</label><textarea value={form.imaging} onChange={(e) => set("imaging", e.target.value)} /></>}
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
