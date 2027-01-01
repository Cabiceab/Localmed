import { FormEvent, useEffect, useState } from "react";
import { api } from "./api";

const STEPS = [
  ["motivo", "Motivo de consulta"],
  ["antecedentes", "Antecedentes"],
  ["examen", "Signos vitales y examen"],
  ["escalas", "Escalas sugeridas"],
  ["analisis", "Análisis"],
  ["plan", "Plan y documentación"],
];

const MODULE_LABELS: Record<string, string> = {
  "cirugia-general": "Cirugía General",
  "medicina-interna": "Medicina Interna",
  pediatria: "Pediatría",
  radiologia: "Radiología",
  ginecologia_obstetricia: "Ginecología y Obstetricia",
};

const RESOURCE_LABELS: Record<string, string> = {
  laboratorio: "Laboratorio",
  imagenes: "Imágenes",
  oxigeno: "Oxígeno",
  especialistas: "Especialistas",
  quirofano: "Quirófano",
  uci: "UCI",
  medicamentos_clave: "Medicamentos clave",
};

const emptyVitals = {
  bp_sys: null, bp_dia: null, hr: null, rr: null, spo2: null, temp: null, glucose: null, gcs: null, capillary_refill_sec: null,
};

function emptyToNull(value: any) {
  return value === "" || value == null || Number.isNaN(Number(value)) ? null : Number(value);
}

function initialForm(moduleId: string) {
  const pediatric = moduleId === "pediatria";
  const obgyn = moduleId === "ginecologia_obstetricia";
  return {
    age: "" as number | string,
    age_days: "",
    age_months: "",
    gestational_age_weeks: "",
    weight_kg: "",
    height_cm: "",
    sex: obgyn ? "F" : "",
    chief_complaint: "",
    motivo_id: "",
    history_present_illness: "",
    past_history: "",
    perinatal_history: "",
    vaccination_status: "",
    medications: "",
    allergies: "",
    physical_exam: "",
    labs: "",
    imaging: "",
    ecg: "",
    surgical_history: "",
    fase: "preoperatoria",
    capillary_refill_sec: null as number | null,
    convulsion_duration_min: "",
    pregnancy_status: obgyn ? "desconocido" : "",
    pregnancy_test_result: obgyn ? "no_realizada" : "",
    lmp_date: "",
    obstetric_formula: "",
    postpartum_days: "" as number | string | null,
    menopause_status: obgyn ? "desconocido" : "",
    estimated_blood_loss_ml: "" as number | string | null,
    fetal_heart_rate_bpm: "" as number | string | null,
    gynecologic_obstetric_history: "",
    contraception_method: "",
    nivel_atencion: 2,
    recursos: {
      laboratorio: true,
      imagenes: false,
      oxigeno: true,
      especialistas: false,
      quirofano: false,
      uci: false,
      medicamentos_clave: true,
    },
    hallazgos_contexto: {} as Record<string, string>,
    vitals: { ...emptyVitals },
  };
}

function preparePayload(moduleId: string, form: any) {
  const vitals: Record<string, number | null> = {};
  for (const [key, value] of Object.entries(form.vitals || {})) {
    vitals[key] = emptyToNull(value);
  }
  const payload: any = { ...form, vitals, age: emptyToNull(form.age) };
  if (moduleId === "pediatria") {
    payload.age = emptyToNull(form.age);
    payload.age_days = emptyToNull(form.age_days);
    payload.age_months = emptyToNull(form.age_months);
    payload.gestational_age_weeks = emptyToNull(form.gestational_age_weeks);
    if (payload.age == null && payload.age_months != null) payload.age = Math.floor(payload.age_months / 12);
    if (payload.age == null && payload.age_days != null) payload.age = Math.floor(payload.age_days / 365);
    payload.weight_kg = emptyToNull(form.weight_kg);
    payload.height_cm = emptyToNull(form.height_cm);
    payload.convulsion_duration_min = emptyToNull(form.convulsion_duration_min);
    const refill = emptyToNull(form.capillary_refill_sec ?? form.vitals?.capillary_refill_sec);
    payload.capillary_refill_sec = refill;
    payload.vitals = { ...vitals, capillary_refill_sec: refill };
  }
  if (moduleId === "ginecologia_obstetricia") {
    payload.age = emptyToNull(form.age);
    payload.gestational_age_weeks = emptyToNull(form.gestational_age_weeks);
    payload.postpartum_days = emptyToNull(form.postpartum_days);
    payload.estimated_blood_loss_ml = emptyToNull(form.estimated_blood_loss_ml);
    payload.fetal_heart_rate_bpm = emptyToNull(form.fetal_heart_rate_bpm);
  }
  return payload;
}

function isBoolField(field: any) {
  return field?.type === "bool" || field?.type === "boolean";
}

export default function ConsultFlow({ moduleId, busy, stream, onAnalyze }: any) {
  const pediatric = moduleId === "pediatria";
  const obgyn = moduleId === "ginecologia_obstetricia";
  const [step, setStep] = useState("motivo");
  const [caseId, setCaseId] = useState("");
  const [scales, setScales] = useState<any[]>([]);
  const [contextFields, setContextFields] = useState<any[]>([]);
  const [contextQuestions, setContextQuestions] = useState<string[]>([]);
  const [complaints, setComplaints] = useState<any[]>([]);
  const [catalog, setCatalog] = useState<any[]>([]);
  useEffect(() => {
    setCatalog([]);
    api.moduleComplaints(moduleId).then((d) => setCatalog(d.complaints || [])).catch(() => undefined);
  }, [moduleId]);
  const [openScale, setOpenScale] = useState<string>("");
  const [scaleInputs, setScaleInputs] = useState<Record<string, any>>({});
  const [results, setResults] = useState<Record<string, any>>({});
  const [alerts, setAlerts] = useState<any[]>([]);
  const [form, setForm] = useState<any>(() => initialForm(moduleId));
  useEffect(() => {
    setForm(initialForm(moduleId));
    setCaseId("");
    setStep("motivo");
    setScaleInputs({});
    setResults({});
    setAlerts([]);
    setScales([]);
    setContextFields([]);
  }, [moduleId]);
  useEffect(() => {
    const t = setTimeout(() => {
      const payload = preparePayload(moduleId, form);
      api.evaluateAlerts({ module_id: moduleId, input: payload, scales: scaleInputs, checklists: {} }).then((d) => setAlerts(d.alerts || [])).catch(() => undefined);
      if ((form.chief_complaint || "").trim().length >= 3) {
        api.clinicalContext({ module_id: moduleId, input: payload }).then((d) => {
          setScales(d.scales || []);
          setContextFields(d.fields || []);
          setContextQuestions(d.questions || []);
          setComplaints(d.complaints || []);
        }).catch(() => undefined);
      } else {
        setScales([]);
        setContextFields([]);
        setComplaints([]);
      }
    }, 250);
    return () => clearTimeout(t);
  }, [JSON.stringify(form), JSON.stringify(scaleInputs), moduleId]);

  function set(key: string, value: any) { setForm((f: any) => ({ ...f, [key]: value })); }
  async function persist() {
    const payload = preparePayload(moduleId, form);
    let id = caseId;
    if (!id) { id = (await api.createCase(moduleId, payload)).id; setCaseId(id); }
    const encounter = await api.saveEncounter(id, { module_id: moduleId, input: payload, step, scales: scaleInputs, checklists: {} });
    return { id, encounter };
  }
  async function submit(e: FormEvent) {
    e.preventDefault();
    const saved = await persist();
    onAnalyze(preparePayload(moduleId, form), saved.id);
  }
  const recommended = [];
  if (!form.chief_complaint) recommended.push("Motivo de consulta");
  if (pediatric && (form.weight_kg === "" || form.weight_kg == null)) recommended.push("Peso (kg), recomendado para dosis");
  if (pediatric && (form.age === "" || form.age == null) && form.age_days === "" && form.age_months === "") recommended.push("Edad");

  const hasAge = [form.age, form.age_months, form.age_days].some((value) => value !== "" && value != null);
  const missingRequired = [!form.chief_complaint && "motivo de consulta", !hasAge && "edad", !form.sex && "sexo"].filter(Boolean);

  return (
    <form className="card" onSubmit={submit}>
      <h2>Consulta guiada · {MODULE_LABELS[moduleId] || moduleId}</h2>
      <p className="banner">Borrador de apoyo. Las escalas son opcionales: si no las llena, el análisis no las usa.</p>
      <div className="steps">{STEPS.map(([id, label], i) => <button type="button" key={id} className={step === id ? "primary" : "secondary"} onClick={() => setStep(id)}>{i + 1}. {label}</button>)}</div>
      {recommended.length > 0 && <p className="muted">Recomendado completar: {recommended.join(" · ")}. Para analizar bastan motivo, edad y sexo.</p>}
      {alerts.map((alert) => <div className="flag" key={alert.id}><strong>{alert.severity}: {alert.title}</strong><div>{alert.reason}</div><div className="muted">{alert.trigger_text || alert.action || "Alerta clínica"}</div></div>)}
      {step === "motivo" && <>
        <div className="row">
          <div>
            <label>Nivel de atención</label>
            <select value={form.nivel_atencion} onChange={(e) => {
              const level = Number(e.target.value);
              const defaults: Record<number, Record<string, boolean>> = {
                1: { laboratorio: false, imagenes: false, oxigeno: true, especialistas: false, quirofano: false, uci: false, medicamentos_clave: true },
                2: { laboratorio: true, imagenes: false, oxigeno: true, especialistas: false, quirofano: false, uci: false, medicamentos_clave: true },
                3: { laboratorio: true, imagenes: true, oxigeno: true, especialistas: true, quirofano: true, uci: false, medicamentos_clave: true },
                4: { laboratorio: true, imagenes: true, oxigeno: true, especialistas: true, quirofano: true, uci: true, medicamentos_clave: true },
              };
              setForm((f: any) => ({ ...f, nivel_atencion: level, recursos: defaults[level] || f.recursos }));
            }}>
              <option value={1}>1 · Primer nivel (pocos recursos)</option>
              <option value={2}>2 · Segundo nivel</option>
              <option value={3}>3 · Tercer nivel</option>
              <option value={4}>4 · Cuarto nivel (alta complejidad)</option>
            </select>
          </div>
        </div>
        <div className="resource-grid">
          {Object.entries(RESOURCE_LABELS).map(([key, label]) => (
            <label key={key}><input type="checkbox" checked={!!form.recursos?.[key]} onChange={(e) => setForm((f: any) => ({ ...f, recursos: { ...f.recursos, [key]: e.target.checked } }))} /> {label}</label>
          ))}
        </div>
        {pediatric ? (
          <>
            <div className="weight-panel">
              <label>Peso actual (kg) — recomendado para cualquier dosis</label>
              <input type="number" min="0" step="0.01" value={form.weight_kg} onChange={(e) => set("weight_kg", e.target.value)} placeholder="Ej. 8.4" />
              <p className="muted">Sin peso no se orienta ninguna dosis. El análisis del cuadro sí puede continuar.</p>
            </div>
            <div className="row">
              <div><label>Edad (años cumplidos)</label><input type="number" min="0" max="18" value={form.age} onChange={(e) => set("age", e.target.value)} placeholder="Vacío hasta registrar" /></div>
              <div><label>Edad (meses)</label><input type="number" min="0" value={form.age_months} onChange={(e) => set("age_months", e.target.value)} /></div>
              <div><label>Edad (días de vida)</label><input type="number" min="0" value={form.age_days} onChange={(e) => set("age_days", e.target.value)} /></div>
              <div><label>Edad gestacional (semanas)</label><input type="number" min="20" max="45" value={form.gestational_age_weeks} onChange={(e) => set("gestational_age_weeks", e.target.value)} /></div>
              <div><label>Sexo</label><select value={form.sex} onChange={(e) => set("sex", e.target.value)}><option value="">Seleccione</option><option value="M">M</option><option value="F">F</option></select></div>
            </div>
          </>
        ) : (
          <div className="row"><div><label>Edad (años)</label><input type="number" min="0" max="120" value={form.age} onChange={(e) => set("age", e.target.value)} /></div><div><label>Sexo</label><select value={form.sex} onChange={(e) => set("sex", e.target.value)}><option value="">Seleccione</option><option value="M">M</option><option value="F">F</option></select></div></div>
        )}
        <label>Motivo de consulta</label><input required value={form.chief_complaint} onChange={(e) => set("chief_complaint", e.target.value)} placeholder="Ej. dolor de cabeza y vómito" />
        <label>Enfermedad actual</label><textarea value={form.history_present_illness} onChange={(e) => set("history_present_illness", e.target.value)} placeholder="Puede escribir lo que niega: niega fiebre, sin rigidez de nuca…" />
        {complaints.length > 0 && (complaints[0].id === "no_clasificado"
          ? <p className="banner">No se reconoció el motivo. Elíjalo en la lista para recibir diferenciales y alertas específicas.</p>
          : <p className="muted">Motivo interpretado: {complaints.map((item) => item.learned ? `${item.label} (aprendido de sus casos firmados)` : item.label).join(" · ")}</p>)}
        <label htmlFor="motivo-id">Confirme o cambie el motivo</label>
        <select id="motivo-id" value={form.motivo_id || ""} onChange={(e) => set("motivo_id", e.target.value)}>
          <option value="">Automático, según el texto</option>
          <optgroup label="De esta especialidad">{catalog.filter((item) => item.own).map((item) => <option key={item.id} value={item.id}>{item.label}</option>)}</optgroup>
          <optgroup label="Otras especialidades">{catalog.filter((item) => !item.own).map((item) => <option key={item.id} value={item.id}>{item.label}</option>)}</optgroup>
        </select>
        {contextFields.length > 0 && <>
          <h3>Preguntas según el motivo</h3>
          {contextFields.map((field) => (
            <div key={field.id}>
              <label>{field.label}</label>
              <select value={form.hallazgos_contexto?.[field.id] || ""} onChange={(e) => setForm((f: any) => ({ ...f, hallazgos_contexto: { ...(f.hallazgos_contexto || {}), [field.id]: e.target.value } }))}>
                <option value="">Sin registrar</option>
                <option value="sí">Sí</option>
                <option value="no">No / niega</option>
              </select>
              <p className="muted">{field.why}</p>
            </div>
          ))}
        </>}
        {contextQuestions.length > 0 && <ul>{contextQuestions.slice(0, 6).map((q) => <li key={q}>{q}</li>)}</ul>}
        {obgyn && <>
          <div className="row">
            <div><label>Estado gestacional</label><select value={form.pregnancy_status} onChange={(e) => set("pregnancy_status", e.target.value)}><option value="embarazada">Embarazada</option><option value="posparto">Posparto</option><option value="no_embarazada">No embarazada</option><option value="desconocido">Desconocido</option></select></div>
            <div><label>Prueba de embarazo (β-hCG)</label><select value={form.pregnancy_test_result} onChange={(e) => set("pregnancy_test_result", e.target.value)}><option value="positiva">Positiva</option><option value="negativa">Negativa</option><option value="pendiente">Pendiente</option><option value="no_realizada">No realizada</option></select></div>
          </div>
          <div className="row">
            <div><label>FUM</label><input value={form.lmp_date} onChange={(e) => set("lmp_date", e.target.value)} placeholder="YYYY-MM-DD" /></div>
            <div><label>Edad gestacional (semanas)</label><input type="number" value={form.gestational_age_weeks ?? ""} onChange={(e) => set("gestational_age_weeks", e.target.value === "" ? "" : Number(e.target.value))} /></div>
            <div><label>Fórmula obstétrica G-P-C-A-V</label><input value={form.obstetric_formula} onChange={(e) => set("obstetric_formula", e.target.value)} placeholder="G2P1C0A0V1" /></div>
          </div>
        </>}
      </>}
      {step === "antecedentes" && <>
        <label>Antecedentes</label><textarea value={form.past_history} onChange={(e) => set("past_history", e.target.value)} />
        {pediatric && <>
          <label>Antecedentes perinatales</label><textarea value={form.perinatal_history} onChange={(e) => set("perinatal_history", e.target.value)} placeholder="Prenatales, parto, edad gestacional, hospitalización neonatal" />
          <label>Estado de vacunación (PAI Colombia)</label><textarea value={form.vaccination_status} onChange={(e) => set("vaccination_status", e.target.value)} placeholder="Completo, incompleto o desconocido, con detalle" />
          <label>Talla / longitud (cm)</label><input type="number" min="0" step="0.1" value={form.height_cm} onChange={(e) => set("height_cm", e.target.value)} />
        </>}
        {obgyn && <><label>Antecedentes gineco-obstétricos</label><textarea value={form.gynecologic_obstetric_history} onChange={(e) => set("gynecologic_obstetric_history", e.target.value)} /><label>Anticoncepción</label><input value={form.contraception_method} onChange={(e) => set("contraception_method", e.target.value)} /></>}
        <label>Medicamentos</label><textarea value={form.medications} onChange={(e) => set("medications", e.target.value)} />
        <label>Alergias</label><input value={form.allergies} onChange={(e) => set("allergies", e.target.value)} placeholder="Recomendado, no bloquea el análisis" />
        {moduleId === "cirugia-general" && <><label>Fase</label><select value={form.fase} onChange={(e) => set("fase", e.target.value)}><option value="preoperatoria">Preoperatoria</option><option value="intraoperatoria">Intraoperatoria</option><option value="postoperatoria">Postoperatoria</option></select><label>Antecedentes quirúrgicos</label><textarea value={form.surgical_history} onChange={(e) => set("surgical_history", e.target.value)} /></>}
      </>}
      {step === "examen" && <>
        <div className="row">{Object.entries({ bp_sys: "PA sistólica", bp_dia: "PA diastólica", hr: "FC", rr: "FR", spo2: "SpO2", temp: "Temperatura", glucose: "Glucometría", gcs: "Glasgow" }).map(([key, label]) => <div key={key}><label>{label}</label><input value={form.vitals[key] ?? ""} onChange={(e) => setForm((f: any) => ({ ...f, vitals: { ...f.vitals, [key]: e.target.value === "" ? null : Number(e.target.value) } }))} /></div>)}</div>
        {pediatric && <>
          <div className="row">
            <div>
              <label>Llenado capilar (segundos)</label>
              <input type="number" min="0" step="0.1" value={form.vitals.capillary_refill_sec ?? form.capillary_refill_sec ?? ""} onChange={(e) => {
                const value = e.target.value === "" ? null : Number(e.target.value);
                setForm((f: any) => ({ ...f, capillary_refill_sec: value, vitals: { ...f.vitals, capillary_refill_sec: value } }));
              }} />
            </div>
            <div>
              <label>Duración de convulsión (min)</label>
              <input type="number" min="0" step="0.5" value={form.convulsion_duration_min} onChange={(e) => set("convulsion_duration_min", e.target.value)} />
            </div>
          </div>
        </>}
        <label>Examen físico</label><textarea value={form.physical_exam} onChange={(e) => set("physical_exam", e.target.value)} />
        <label>Laboratorios</label><textarea value={form.labs} onChange={(e) => set("labs", e.target.value)} />
        {obgyn && <><label>Imágenes</label><textarea value={form.imaging} onChange={(e) => set("imaging", e.target.value)} /></>}
        {moduleId === "medicina-interna" && <><label>ECG</label><input value={form.ecg} onChange={(e) => set("ecg", e.target.value)} /></>}
      </>}
      {step === "escalas" && <>
        <h3>Escalas sugeridas</h3>
        <p className="muted">Solo aparecen las escalas pertinentes a este motivo. Son opcionales y plegables. Si no las llena, no cambian el diagnóstico.</p>
        {scales.length === 0 && <p>Para este motivo no hay una escala específica que haga falta. Puede analizar el caso sin escalas.</p>}
        {scales.map((scale) => <div className="scale-card" key={scale.id}>
          <button type="button" className="secondary" onClick={() => setOpenScale(openScale === scale.id ? "" : scale.id)}>{openScale === scale.id ? "Ocultar" : "Abrir"} {scale.name}</button>
          <p className="muted">{scale.suggestion_reason}</p>
          {openScale === scale.id && <>
            <p className="muted">{scale.citation}</p>
            {(scale.inputs || []).map((field: any) => <div key={field.id}>
              {isBoolField(field) && <label><input type="checkbox" checked={!!scaleInputs[scale.id]?.[field.id]} onChange={(e) => setScaleInputs((prev) => ({ ...prev, [scale.id]: { ...(prev[scale.id] || {}), [field.id]: e.target.checked } }))} /> {field.label}</label>}
              {field.type === "number" && <><label>{field.label}</label><input value={scaleInputs[scale.id]?.[field.id] ?? ""} onChange={(e) => setScaleInputs((prev) => ({ ...prev, [scale.id]: { ...(prev[scale.id] || {}), [field.id]: e.target.value === "" ? "" : Number(e.target.value) } }))} /></>}
              {field.type === "select" && <><label>{field.label}</label><select value={scaleInputs[scale.id]?.[field.id] ?? ""} onChange={(e) => setScaleInputs((prev) => ({ ...prev, [scale.id]: { ...(prev[scale.id] || {}), [field.id]: e.target.value } }))}><option value="">Seleccione</option>{(field.options || []).map((opt: any) => <option key={opt.value} value={opt.value}>{opt.label}</option>)}</select></>}
            </div>)}
            <button type="button" className="secondary" onClick={async () => { const result = await api.computeScale(scale.id, scaleInputs[scale.id] || {}); setResults((prev) => ({ ...prev, [scale.id]: result })); }}>Calcular {scale.name}</button>
            {results[scale.id] && <div className="scale-result"><strong>{results[scale.id].complete ? `Resultado: ${results[scale.id].score}` : "Datos incompletos: esta escala no se usará"}</strong><div>{results[scale.id].interpretation}</div></div>}
          </>}
        </div>)}
        <button type="button" className="secondary" onClick={() => persist()}>Guardar</button>
      </>}
      {step === "analisis" && <><p><button className="primary" disabled={busy || missingRequired.length > 0}>{busy ? "Analizando…" : "Analizar caso"}</button></p>{missingRequired.length > 0 && <p className="muted">Para analizar falta: {missingRequired.join(", ")}.</p>}{stream && <div className="stream">{stream}</div>}</>}
      {step === "plan" && <p>El plan se documenta en el resultado después del análisis. Puede volver a cualquier paso.</p>}
    </form>
  );
}
