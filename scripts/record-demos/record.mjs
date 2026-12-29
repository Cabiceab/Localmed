#!/usr/bin/env node
/**
 * Graba un video por módulo de Localmed con Playwright.
 * Casos ficticios. Requiere núcleo :8765 y UI :1420.
 */
import { chromium } from "playwright";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const OUT = path.join(__dirname, "output");
const UI = process.env.LOCALMED_UI || "http://localhost:1420";
const XRAY = path.join(__dirname, "fixtures", "rx_torax_demo.png");
const CHROME = process.env.CHROME_PATH || "/usr/local/bin/google-chrome";

fs.mkdirSync(OUT, { recursive: true });

const PACE = Number(process.env.DEMO_PACE || 2.4);
const sleep = (ms) => new Promise((r) => setTimeout(r, Math.round(ms * PACE)));

function clock(t0) {
  return (Date.now() - t0) / 1000;
}

async function fillLabeled(page, label, value, kind = "input") {
  const field = page.locator("label", { hasText: label }).locator(`xpath=following-sibling::${kind}[1]`).first();
  await field.scrollIntoViewIfNeeded();
  await field.click();
  await field.fill("");
  await field.fill(String(value));
}

async function selectLabeled(page, label, value) {
  const field = page.locator("label", { hasText: label }).locator("xpath=following-sibling::select[1]").first();
  await field.scrollIntoViewIfNeeded();
  await field.selectOption(String(value));
}

async function ensureLicense(page) {
  await page.goto(UI, { waitUntil: "networkidle" });
  const trial = page.getByRole("button", { name: "Activar licencia de prueba del prototipo" });
  if (await trial.count()) {
    await trial.click();
    await page.getByRole("heading", { name: "Módulos" }).waitFor({ timeout: 15000 });
  } else {
    await page.getByRole("heading", { name: "Módulos" }).waitFor({ timeout: 15000 });
  }
}

async function goHome(page) {
  await page.getByRole("button", { name: "Inicio" }).click();
  await page.getByRole("heading", { name: "Módulos" }).waitFor();
}

async function openModule(page, name) {
  await goHome(page);
  await page.locator(".module", { hasText: name }).click();
}

async function step(page, name) {
  await page.getByRole("button", { name }).click();
  await sleep(350);
}

async function fillVitals(page, vitals) {
  const labels = {
    bp_sys: "PA sistólica",
    bp_dia: "PA diastólica",
    hr: "FC",
    rr: "FR",
    spo2: "SpO2",
    temp: "Temperatura",
    glucose: "Glucometría",
    gcs: "Glasgow",
  };
  for (const [key, label] of Object.entries(labels)) {
    if (vitals[key] == null) continue;
    await fillLabeled(page, label, vitals[key]);
  }
}

async function computeScale(page, cardText, buttonName, filler) {
  const card = page.locator(".scale-card", { hasText: cardText }).first();
  await card.scrollIntoViewIfNeeded();
  await filler(card);
  await card.getByRole("button", { name: buttonName }).click();
  await card.locator(".scale-result").waitFor({ timeout: 8000 });
  await card.locator(".scale-result").scrollIntoViewIfNeeded();
}

async function analyzeConsult(page) {
  await step(page, "5. Análisis");
  await page.getByRole("button", { name: "Analizar caso" }).click();
  await page.getByRole("heading", { name: /Resultado/ }).waitFor({ timeout: 45000 });
}

async function exportPdf(page) {
  const downloadPromise = page.waitForEvent("download", { timeout: 20000 }).catch(() => null);
  await page.getByRole("button", { name: "Exportar PDF" }).click();
  await downloadPromise;
}

class Rec {
  constructor(page, t0) {
    this.page = page;
    this.t0 = t0;
    this.captions = [];
    this.marks = {};
  }
  cap(text) {
    const now = clock(this.t0);
    if (this.captions.length) this.captions[this.captions.length - 1].end = now;
    this.captions.push({ start: now, end: now + 4, text });
  }
  mark(name) {
    this.marks[name] = clock(this.t0);
  }
  finish() {
    if (this.captions.length) this.captions[this.captions.length - 1].end = clock(this.t0);
  }
}

async function recordModule(browser, id, runner) {
  const videoDir = path.join(OUT, id);
  fs.mkdirSync(videoDir, { recursive: true });
  const context = await browser.newContext({
    viewport: { width: 1280, height: 720 },
    locale: "es-CO",
    recordVideo: { dir: videoDir, size: { width: 1280, height: 720 } },
    acceptDownloads: true,
  });
  const page = await context.newPage();
  const t0 = Date.now();
  const rec = new Rec(page, t0);
  page.setDefaultTimeout(20000);
  try {
    await runner(page, rec);
    rec.finish();
    await sleep(800);
  } finally {
    await context.close();
  }
  const webm = fs.readdirSync(videoDir).find((f) => f.endsWith(".webm"));
  if (!webm) throw new Error(`No se grabó video para ${id}`);
  const dest = path.join(OUT, `${id}.webm`);
  fs.renameSync(path.join(videoDir, webm), dest);
  fs.writeFileSync(path.join(OUT, `${id}.captions.json`), JSON.stringify({ id, captions: rec.captions, marks: rec.marks }, null, 2));
  console.log(`OK ${id} -> ${dest}`);
}

async function medicinaInterna(page, rec) {
  rec.cap("Paso 1: Abrir Medicina Interna");
  rec.mark("home");
  await ensureLicense(page);
  await sleep(1200);
  await openModule(page, "Medicina Interna");
  await page.getByText("Consulta guiada").waitFor();
  await sleep(900);

  rec.cap("Paso 2: Caso de primer nivel · puesto rural sin laboratorio");
  rec.mark("primer");
  await fillLabeled(page, "Edad", 68);
  await selectLabeled(page, "Sexo", "M");
  await fillLabeled(page, "Motivo de consulta", "Neumonía adquirida en comunidad");
  await fillLabeled(page, "Enfermedad actual", "Hombre de 68 años en puesto de salud rural. Tos productiva y fiebre de 3 días. Sospecha de neumonía. No hay laboratorio, radiografía ni oxígeno de alto flujo. Solo estetoscopio, tensiómetro y pulsioxímetro.", "textarea");
  await sleep(1400);
  await step(page, "2. Antecedentes");
  await fillLabeled(page, "Antecedentes", "EPOC leve. Tabaquismo previo.", "textarea");
  await fillLabeled(page, "Medicamentos", "Salbutamol inhalado ocasional.", "textarea");
  await fillLabeled(page, "Alergias", "Ninguna conocida");
  await sleep(800);
  await step(page, "3. Signos vitales y examen");
  rec.cap("Paso 3: Signos vitales y banderas rojas inmediatas");
  rec.mark("alertas");
  await fillVitals(page, { bp_sys: 88, bp_dia: 54, hr: 118, rr: 32, spo2: 88, temp: 38.9, glucose: 118, gcs: 14 });
  await fillLabeled(page, "Examen físico", "Crepitantes en base derecha. Tiraje leve. Confusión leve.", "textarea");
  await fillLabeled(page, "Laboratorios", "No disponibles en este primer nivel.", "textarea");
  await sleep(1800);
  await page.locator(".flag").first().scrollIntoViewIfNeeded();
  await sleep(1600);

  rec.cap("Paso 4: Escalas que sí se pueden calcular sin laboratorio (qSOFA y NEWS2)");
  rec.mark("escalas");
  await step(page, "4. Escalas y listas");
  await computeScale(page, "qSOFA", "Calcular qSOFA", async (card) => {
    await card.locator("label", { hasText: "PA sistólica" }).locator("xpath=following-sibling::input[1]").fill("88");
    await card.locator("label", { hasText: /^FR$/ }).locator("xpath=following-sibling::input[1]").fill("32");
    await card.locator("label", { hasText: "Glasgow" }).locator("xpath=following-sibling::input[1]").fill("14");
  });
  await sleep(1400);
  await computeScale(page, "NEWS2", "Calcular NEWS2", async (card) => {
    await card.locator("label", { hasText: /^FR$/ }).locator("xpath=following-sibling::input[1]").fill("32");
    await card.locator("label", { hasText: "SpO2" }).locator("xpath=following-sibling::input[1]").fill("88");
    await card.locator("label", { hasText: "PA sistólica" }).locator("xpath=following-sibling::input[1]").fill("88");
    await card.locator("label", { hasText: "Pulso" }).locator("xpath=following-sibling::input[1]").fill("118");
    await card.locator("label", { hasText: "Conciencia" }).locator("xpath=following-sibling::select[1]").selectOption("cvpu");
    await card.locator("label", { hasText: "Temperatura" }).locator("xpath=following-sibling::input[1]").fill("38.9");
  });
  await sleep(1500);

  rec.cap("Paso 5: Análisis, plan sugerido y exportación");
  rec.mark("resultado");
  await analyzeConsult(page);
  await sleep(1200);
  await page.getByText("Banderas / alertas").scrollIntoViewIfNeeded();
  await sleep(1600);
  await page.getByText("Plan / estudios sugeridos").scrollIntoViewIfNeeded().catch(() => undefined);
  await sleep(1400);
  await page.getByRole("button", { name: "Exportar PDF" }).scrollIntoViewIfNeeded();
  await exportPdf(page);
  await sleep(1200);

  rec.cap("Paso 6: El mismo síndrome en cuarto nivel, con laboratorio e imagen");
  rec.mark("cuarto");
  await goHome(page);
  await openModule(page, "Medicina Interna");
  await fillLabeled(page, "Edad", 68);
  await fillLabeled(page, "Motivo de consulta", "Neumonía adquirida en comunidad");
  await fillLabeled(page, "Enfermedad actual", "Mismo cuadro de neumonía en hospital de cuarto nivel. Hay laboratorio, gases, radiografía y UCI.", "textarea");
  await step(page, "2. Antecedentes");
  await fillLabeled(page, "Alergias", "Ninguna conocida");
  await step(page, "3. Signos vitales y examen");
  await fillVitals(page, { bp_sys: 88, bp_dia: 54, hr: 118, rr: 32, spo2: 88, temp: 38.9, glucose: 118, gcs: 14 });
  await fillLabeled(page, "Laboratorios", "Leucocitos 18.400. Urea 68 mg/dL. Lactato 3,8. PCR 186.", "textarea");
  await fillLabeled(page, "ECG", "Taquicardia sinusal");
  await step(page, "4. Escalas y listas");
  await computeScale(page, "CURB-65", "Calcular CURB-65", async (card) => {
    await card.locator("label", { hasText: "Urea" }).locator("xpath=following-sibling::input[1]").fill("68");
    await card.locator("label", { hasText: "Frecuencia respiratoria" }).locator("xpath=following-sibling::input[1]").fill("32");
    await card.locator("label", { hasText: "PA sistólica" }).locator("xpath=following-sibling::input[1]").fill("88");
    await card.locator("label", { hasText: "PA diastólica" }).locator("xpath=following-sibling::input[1]").fill("54");
    await card.locator("label", { hasText: "Edad" }).locator("xpath=following-sibling::input[1]").fill("68");
  });
  await sleep(1400);
  await analyzeConsult(page);
  await sleep(1800);
  rec.cap("Nota: hoy el plan no cambia solo por el nivel de atención; el médico declara los recursos en el caso");
  await sleep(2200);
}

async function cirugia(page, rec) {
  rec.cap("Paso 1: Abrir Cirugía General");
  rec.mark("home");
  await ensureLicense(page);
  await sleep(900);
  await openModule(page, "Cirugía General");
  await page.getByText("Consulta guiada").waitFor();
  await sleep(800);

  rec.cap("Paso 2: Primer nivel · abdomen agudo sin tomografía");
  rec.mark("primer");
  await fillLabeled(page, "Edad", 62);
  await selectLabeled(page, "Sexo", "M");
  await fillLabeled(page, "Motivo de consulta", "Dolor abdominal súbito e intenso");
  await fillLabeled(page, "Enfermedad actual", "Hospital local de primer nivel. Dolor epigástrico súbito. No hay tomografía ni cirujano de turno. Hay vía venosa, cristaloides y traslado.", "textarea");
  await sleep(1200);
  await step(page, "2. Antecedentes");
  await fillLabeled(page, "Antecedentes", "Úlcera péptica. No se documentó anticoagulación.", "textarea");
  await fillLabeled(page, "Alergias", "Ninguna conocida");
  await selectLabeled(page, "Fase", "preoperatoria");
  await fillLabeled(page, "Antecedentes quirúrgicos", "Ninguno", "textarea");
  await sleep(700);
  await step(page, "3. Signos vitales y examen");
  rec.cap("Paso 3: Choque y abdomen en tabla · alerta inmediata");
  rec.mark("alertas");
  await fillVitals(page, { bp_sys: 84, bp_dia: 50, hr: 124, rr: 26, spo2: 94, temp: 38.4, gcs: 15 });
  await fillLabeled(page, "Examen físico", "Abdomen en tabla, defensa involuntaria, rebote generalizado.", "textarea");
  await fillLabeled(page, "Laboratorios", "No hay hemograma ni lactato en este nivel.", "textarea");
  await sleep(1600);
  await page.locator(".flag").first().scrollIntoViewIfNeeded();
  await sleep(1400);

  rec.cap("Paso 4: Escala ASA y análisis preoperatorio");
  rec.mark("escalas");
  await step(page, "4. Escalas y listas");
  await computeScale(page, "Estado físico ASA", "Calcular Estado físico ASA", async (card) => {
    await card.locator("select").first().selectOption("IV");
  });
  await sleep(1200);
  rec.mark("resultado");
  await analyzeConsult(page);
  await sleep(1200);
  await page.getByText("Banderas / alertas").scrollIntoViewIfNeeded();
  await sleep(1800);
  await page.getByText("Diagnósticos diferenciales").scrollIntoViewIfNeeded();
  await sleep(1200);
  await page.getByRole("button", { name: "Exportar PDF" }).scrollIntoViewIfNeeded();
  await exportPdf(page);
  await sleep(1100);

  rec.cap("Paso 5: Cuarto nivel · mismo abdomen con laboratorio e imagen");
  rec.mark("cuarto");
  await goHome(page);
  await openModule(page, "Cirugía General");
  await fillLabeled(page, "Edad", 62);
  await fillLabeled(page, "Motivo de consulta", "Dolor abdominal súbito e intenso");
  await fillLabeled(page, "Enfermedad actual", "Hospital de cuarto nivel. Dolor epigástrico súbito. Hay tomografía, lactato y quirófano disponible.", "textarea");
  await step(page, "2. Antecedentes");
  await fillLabeled(page, "Alergias", "Ninguna conocida");
  await step(page, "3. Signos vitales y examen");
  await fillVitals(page, { bp_sys: 84, bp_dia: 50, hr: 124, rr: 26, spo2: 94, temp: 38.4, gcs: 15 });
  await fillLabeled(page, "Examen físico", "Abdomen en tabla, defensa involuntaria.", "textarea");
  await fillLabeled(page, "Laboratorios", "Lactato 4,6 mmol/L. Leucocitos 19.200. Creatinina 1,4.", "textarea");
  await analyzeConsult(page);
  await sleep(1600);
  rec.cap("La conducta urgente se mantiene; el médico decide con los recursos que sí tiene");
  await sleep(2000);
}

async function pediatria(page, rec) {
  rec.cap("Paso 1: Abrir Pediatría · el peso es obligatorio");
  rec.mark("home");
  await ensureLicense(page);
  await sleep(900);
  await openModule(page, "Pediatría");
  await page.getByText("Consulta guiada").waitFor();
  await sleep(800);

  rec.cap("Paso 2: Primer nivel · lactante con diarrea y deshidratación grave");
  rec.mark("primer");
  await fillLabeled(page, "Peso actual (kg) — obligatorio para cualquier dosis", "9.2");
  await fillLabeled(page, "Edad (años cumplidos)", "1");
  await fillLabeled(page, "Edad (meses)", "14");
  await selectLabeled(page, "Sexo", "M");
  await fillLabeled(page, "Motivo de consulta", "Diarrea, vómito y deshidratación grave");
  await fillLabeled(page, "Enfermedad actual", "Puesto de salud rural. Diarrea líquida desde ayer. Ojos muy hundidos. No puede beber. No hay laboratorio. Hay SRO y se puede canalizar vía.", "textarea");
  await sleep(1300);
  await step(page, "2. Antecedentes");
  await fillLabeled(page, "Antecedentes", "Sin hospitalizaciones previas.", "textarea");
  await fillLabeled(page, "Estado de vacunación (PAI Colombia)", "Esquema PAI completo para la edad.", "textarea");
  await fillLabeled(page, "Alergias", "Ninguna conocida");
  await sleep(700);
  await step(page, "3. Signos vitales y examen");
  rec.cap("Paso 3: Perfusión, SpO2 y bandera de deshidratación grave");
  rec.mark("alertas");
  await fillVitals(page, { bp_sys: 82, bp_dia: 48, hr: 158, rr: 38, spo2: 97, temp: 37.9, glucose: 78, gcs: 14 });
  await fillLabeled(page, "Llenado capilar (segundos)", "4");
  await fillLabeled(page, "Examen físico", "Letárgico, ojos muy hundidos, mucosas secas, pliegue cutáneo muy lento.", "textarea");
  await fillLabeled(page, "Laboratorios", "No disponibles.", "textarea");
  await sleep(1600);
  await page.locator(".flag").first().scrollIntoViewIfNeeded();
  await sleep(1500);

  rec.cap("Paso 4: Escala clínica de deshidratación (CDS)");
  rec.mark("escalas");
  await step(page, "4. Escalas y listas");
  await computeScale(page, "Clinical Dehydration Scale", "Calcular Clinical Dehydration Scale (CDS) de Friedman", async (card) => {
    await card.locator("label", { hasText: "Aspecto general" }).locator("xpath=following-sibling::select[1]").selectOption("2");
    await card.locator("label", { hasText: "Ojos" }).locator("xpath=following-sibling::select[1]").selectOption("2");
    await card.locator("label", { hasText: "Mucosas" }).locator("xpath=following-sibling::select[1]").selectOption("2");
    await card.locator("label", { hasText: "Lágrimas" }).locator("xpath=following-sibling::select[1]").selectOption("2");
  });
  await sleep(1500);
  rec.mark("resultado");
  await analyzeConsult(page);
  await sleep(1100);
  await page.getByText("Banderas / alertas").scrollIntoViewIfNeeded().catch(() => undefined);
  await sleep(1400);
  await page.getByText("Orientación ponderal").scrollIntoViewIfNeeded().catch(() => undefined);
  await sleep(1200);
  await page.getByRole("button", { name: "Exportar PDF" }).scrollIntoViewIfNeeded();
  await exportPdf(page);
  await sleep(1100);

  rec.cap("Paso 5: Cuarto nivel · mismo lactante con gases, electrolitos e ingreso");
  rec.mark("cuarto");
  await goHome(page);
  await openModule(page, "Pediatría");
  await fillLabeled(page, "Peso actual (kg) — obligatorio para cualquier dosis", "9.2");
  await fillLabeled(page, "Edad (años cumplidos)", "1");
  await fillLabeled(page, "Edad (meses)", "14");
  await fillLabeled(page, "Motivo de consulta", "Diarrea, vómito y deshidratación grave");
  await fillLabeled(page, "Enfermedad actual", "Hospital de cuarto nivel. Deshidratación grave. Hay gases, electrolitos, glucometría y cuidado intensivo pediátrico.", "textarea");
  await step(page, "2. Antecedentes");
  await fillLabeled(page, "Alergias", "Ninguna conocida");
  await step(page, "3. Signos vitales y examen");
  await fillVitals(page, { hr: 158, rr: 38, spo2: 97, temp: 37.9, glucose: 78 });
  await fillLabeled(page, "Llenado capilar (segundos)", "4");
  await fillLabeled(page, "Laboratorios", "Na 132. K 3,1. Glucosa 78. pH 7,28. HCO3 14.", "textarea");
  await analyzeConsult(page);
  await sleep(1600);
  rec.cap("El peso sigue mandando la dosis; el nivel de atención aún no es un ajuste automático");
  await sleep(2000);
}

async function ginecologia(page, rec) {
  rec.cap("Paso 1: Abrir Ginecología y Obstetricia");
  rec.mark("home");
  await ensureLicense(page);
  await sleep(900);
  await openModule(page, "Ginecología y Obstetricia");
  await page.getByText("Consulta guiada").waitFor();
  await sleep(800);

  rec.cap("Paso 2: Primer nivel · gestante con preeclampsia grave, sin laboratorio");
  rec.mark("primer");
  await fillLabeled(page, "Edad", 29);
  await fillLabeled(page, "Motivo de consulta", "Cefalea intensa y presión alta en el embarazo");
  await fillLabeled(page, "Enfermedad actual", "Puesto de salud rural. Gestante de 34 semanas con cefalea intensa y fosfenos. No hay laboratorio ni sulfato de magnesio en el puesto. Hay tensiómetro y traslado.", "textarea");
  await selectLabeled(page, "Estado gestacional", "embarazada");
  await selectLabeled(page, "Prueba de embarazo (β-hCG)", "no_realizada");
  await fillLabeled(page, "Edad gestacional (semanas)", "34");
  await fillLabeled(page, "Fórmula obstétrica G-P-C-A-V", "G2P1C0A0V1");
  await fillLabeled(page, "FCF (lpm)", "142");
  await sleep(1200);
  await step(page, "2. Antecedentes");
  await fillLabeled(page, "Antecedentes gineco-obstétricos", "Un parto vaginal previo. Controles prenatales incompletos.", "textarea");
  await fillLabeled(page, "Alergias", "Ninguna conocida");
  await sleep(700);
  await step(page, "3. Signos vitales y examen");
  rec.cap("Paso 3: PA ≥ 160/110 · bandera de preeclampsia severa");
  rec.mark("alertas");
  await fillVitals(page, { bp_sys: 168, bp_dia: 112, hr: 98, rr: 20, spo2: 97, temp: 36.8, gcs: 15 });
  await fillLabeled(page, "Examen físico", "Edema de manos. Hiperreflexia. Cefalea y fosfenos. FCF 142.", "textarea");
  await fillLabeled(page, "Laboratorios", "No hay hemograma, creatinina ni transaminasas.", "textarea");
  await sleep(1700);
  await page.locator(".flag").first().scrollIntoViewIfNeeded();
  await sleep(1500);

  rec.cap("Paso 4: Criterios de severidad por presión arterial");
  rec.mark("escalas");
  await step(page, "4. Escalas y listas");
  await computeScale(page, "preeclampsia", "Calcular Criterios determinísticos de preeclampsia con características de severidad (ACOG PB 222)", async (card) => {
    await card.locator("label", { hasText: "Presión arterial sistólica" }).locator("xpath=following-sibling::input[1]").fill("168");
    await card.locator("label", { hasText: "Presión arterial diastólica" }).locator("xpath=following-sibling::input[1]").fill("112");
  });
  await sleep(1500);
  rec.mark("resultado");
  await analyzeConsult(page);
  await sleep(1100);
  await page.getByText("Banderas / alertas").scrollIntoViewIfNeeded();
  await sleep(1600);
  await page.getByRole("button", { name: "Exportar PDF" }).scrollIntoViewIfNeeded();
  await exportPdf(page);
  await sleep(1100);

  rec.cap("Paso 5: Cuarto nivel · misma gestante con laboratorios de HELLP");
  rec.mark("cuarto");
  await goHome(page);
  await openModule(page, "Ginecología y Obstetricia");
  await fillLabeled(page, "Motivo de consulta", "Cefalea intensa y presión alta en el embarazo");
  await fillLabeled(page, "Enfermedad actual", "Hospital de cuarto nivel. Gestante de 34 semanas. Hay laboratorio, sulfato de magnesio y unidad obstétrica.", "textarea");
  await selectLabeled(page, "Estado gestacional", "embarazada");
  await selectLabeled(page, "Prueba de embarazo (β-hCG)", "positiva");
  await fillLabeled(page, "Edad gestacional (semanas)", "34");
  await fillLabeled(page, "Fórmula obstétrica G-P-C-A-V", "G2P1C0A0V1");
  await step(page, "2. Antecedentes");
  await fillLabeled(page, "Alergias", "Ninguna conocida");
  await step(page, "3. Signos vitales y examen");
  await fillVitals(page, { bp_sys: 168, bp_dia: 112, hr: 98, rr: 20, spo2: 97, temp: 36.8 });
  await fillLabeled(page, "Laboratorios", "Plaquetas 78.000. Creatinina 1,3. AST 146. ALT 132. LDH 780.", "textarea");
  await analyzeConsult(page);
  await sleep(1600);
  rec.cap("Hoy hay que escribir los recursos en el caso: no existe selector de nivel 1 a 4");
  await sleep(2000);
}

async function radiologia(page, rec) {
  rec.cap("Paso 1: Abrir Radiología y la lista de trabajo");
  rec.mark("home");
  await ensureLicense(page);
  await sleep(900);
  await openModule(page, "Radiología");
  await page.getByRole("button", { name: "Nuevo estudio" }).waitFor();
  await sleep(1000);
  await page.getByRole("button", { name: "Nuevo estudio" }).click();
  await page.getByText("Estación radiológica").waitFor();

  rec.cap("Paso 2: Cargar una RX de tórax ficticia y previsualizar");
  rec.mark("preview");
  await page.locator("input[type=file]").setInputFiles(XRAY);
  await page.getByRole("button", { name: "Cargar y previsualizar" }).click();
  await page.locator("canvas").first().waitFor({ timeout: 20000 });
  await page.locator("canvas").first().scrollIntoViewIfNeeded();
  await sleep(1200);
  await page.getByRole("button", { name: "Zoom +" }).click();
  await sleep(700);
  await page.getByRole("button", { name: "2 Parénquima" }).click();
  await sleep(900);
  await page.getByRole("button", { name: "Ajustar" }).click();
  await sleep(800);

  rec.cap("Paso 3: Primer nivel · RX simple, sin TC ni informe previo");
  rec.mark("primer");
  await fillLabeled(page, "Edad", "62");
  await selectLabeled(page, "Sexo", "M");
  await fillLabeled(page, "Motivo / síntomas", "Tos, fiebre y disnea de 3 días");
  await fillLabeled(page, "Sospecha clínica", "Neumonía adquirida en comunidad");
  await fillLabeled(page, "Antecedentes", "Hospital local con un equipo de RX. No hay TC ni radiólogo de turno.", "textarea");
  await sleep(1100);

  rec.cap("Paso 4: El médico calcula escalas; el sistema no las asigna solo desde los píxeles");
  rec.mark("escalas");
  const tirads = page.locator(".scale-card", { hasText: "TI-RADS" }).first();
  await tirads.scrollIntoViewIfNeeded();
  await tirads.locator("label", { hasText: "Composición" }).locator("xpath=following-sibling::select[1]").selectOption("solid");
  await tirads.locator("label", { hasText: "Ecogenicidad" }).locator("xpath=following-sibling::select[1]").selectOption("hypoechoic");
  await tirads.locator("label", { hasText: "Forma" }).locator("xpath=following-sibling::select[1]").selectOption("taller");
  await tirads.locator("label", { hasText: "Margen" }).locator("xpath=following-sibling::select[1]").selectOption("lobulated_irregular");
  await tirads.locator("label", { hasText: "Focos ecogénicos puntiformes" }).locator("input[type=checkbox]").check();
  await tirads.locator("label", { hasText: "Diámetro máximo" }).locator("xpath=following-sibling::input[1]").fill("1.6");
  await tirads.getByRole("button", { name: "Calcular ACR TI-RADS (2017)" }).click();
  await tirads.locator(".scale-result").waitFor();
  await sleep(1400);

  const birads = page.locator(".scale-card", { hasText: "BI-RADS" }).first();
  await birads.scrollIntoViewIfNeeded();
  await birads.locator("select").first().selectOption("4B");
  await birads.getByRole("button", { name: /Calcular ACR BI-RADS/ }).click();
  await birads.locator(".scale-result").waitFor();
  await sleep(1200);

  rec.cap("Paso 5: Análisis, borrador de informe y exportación");
  rec.mark("resultado");
  await page.getByRole("button", { name: "Analizar estudio" }).click();
  await page.getByText("Borrador de informe").waitFor({ timeout: 45000 });
  await page.getByText("Borrador de informe").scrollIntoViewIfNeeded();
  await sleep(1600);
  await page.getByText("Modelo de visión local no instalado").scrollIntoViewIfNeeded().catch(() => undefined);
  await sleep(1200);
  await page.getByRole("button", { name: "Exportar PDF" }).scrollIntoViewIfNeeded();
  await exportPdf(page);
  await sleep(1100);

  rec.cap("Paso 6: Cuarto nivel · Lung-RADS con nódulo descrito por el médico");
  rec.mark("cuarto");
  const lung = page.locator(".scale-card", { hasText: "Lung-RADS" }).first();
  await lung.scrollIntoViewIfNeeded();
  await lung.locator("label", { hasText: "Tipo de nódulo" }).locator("xpath=following-sibling::select[1]").selectOption("solid");
  await lung.locator("label", { hasText: "Diámetro medio" }).locator("xpath=following-sibling::input[1]").fill("8");
  await lung.locator("label", { hasText: "Estado" }).locator("xpath=following-sibling::select[1]").selectOption("baseline");
  await lung.getByRole("button", { name: "Calcular ACR Lung-RADS v2022" }).click();
  await lung.locator(".scale-result").waitFor();
  await sleep(1400);
  const bosniak = page.locator(".scale-card", { hasText: "Bosniak" }).first();
  await bosniak.scrollIntoViewIfNeeded();
  await bosniak.locator("label", { hasText: "Quiste simple" }).locator("input[type=checkbox]").check();
  await bosniak.getByRole("button", { name: "Calcular Bosniak v2019" }).click();
  await bosniak.locator(".scale-result").waitFor();
  await sleep(1600);
  rec.cap("La vista previa funciona con PNG; un hallazgo crítico lo confirma y firma el médico");
  await sleep(1800);
}

async function overviewSeed(page, rec) {
  rec.cap("Localmed · cinco módulos clínicos, 100 % offline");
  rec.mark("home");
  await ensureLicense(page);
  await sleep(1800);
  await page.locator(".module", { hasText: "Medicina Interna" }).scrollIntoViewIfNeeded();
  await sleep(1200);
  rec.cap("Consulta guiada, escalas, alertas y exportación");
  await openModule(page, "Medicina Interna");
  await sleep(1400);
  rec.cap("Radiología: carga, visor y escalas TI-RADS, BI-RADS, Lung-RADS y Bosniak");
  await goHome(page);
  await openModule(page, "Radiología");
  await sleep(1600);
  rec.cap("Herramienta de apoyo: el médico revisa y firma cada borrador");
  await sleep(1800);
}

const MODULES = {
  "medicina-interna": medicinaInterna,
  "cirugia-general": cirugia,
  radiologia,
  pediatria,
  "ginecologia-obstetricia": ginecologia,
  "overview-seed": overviewSeed,
};

const only = process.argv[2];
const browser = await chromium.launch({
  executablePath: fs.existsSync(CHROME) ? CHROME : undefined,
  headless: true,
  args: ["--no-sandbox", "--disable-dev-shm-usage", "--window-size=1280,720"],
});

try {
  const entries = only ? [[only, MODULES[only]]] : Object.entries(MODULES);
  for (const [id, runner] of entries) {
    if (!runner) throw new Error(`Módulo desconocido: ${id}`);
    console.log("Recording", id);
    await recordModule(browser, id, runner);
  }
} finally {
  await browser.close();
}
