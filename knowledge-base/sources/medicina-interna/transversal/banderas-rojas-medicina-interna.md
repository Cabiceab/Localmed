---
id: mi-transversal-banderas-rojas
modulo: medicina_interna
especialidad: transversal
sindrome: banderas_rojas
tipo: red_flags
poblacion: adulto
fuentes:
  - nombre: "Reglas deterministas del módulo Medicina Interna (red_flags.yaml)"
    organizacion: "MedLocal / MedInterna Specialist"
    anio: 2026
    url: "interno"
    licencia: "Contenido original del proyecto"
  - nombre: "Surviving Sepsis Campaign (2021) / Sepsis-3 (2016) / ESC ACS (2023) / ESC PE (2019) / OPS Dengue (2022)"
    organizacion: "SCCM / ESC / OPS"
    anio: 2023
    url: "interno:catalogo-fuentes-y-licencias.md"
    licencia: "Referencia bibliográfica (síntesis original)"
version: "0.1"
fecha_revision: "2026-12-19"
estado: borrador_pendiente_revision_medica
idioma: es
---

# Compendio de banderas rojas en Medicina Interna (espejo de `red_flags.yaml`)

> **Borrador de apoyo a la decisión clínica — pendiente de revisión médica.** En MedLocal, estas alertas se ejecutan mediante **reglas deterministas previas al modelo generativo**. Si falta un dato indispensable para descartar una bandera roja, el sistema debe informarlo explícitamente y nunca tranquilizar.

## 1. Banderas rojas universales (ABCDE)

1. **Inestabilidad hemodinámica / choque:** PAS < 90 mmHg, PAM < 65 mmHg, signos de hipoperfusión periférica (piel fría/moteada, llenado capilar > 3 s, oliguria) o lactato > 2–4 mmol/L.
2. **Falla respiratoria aguda:** SpO2 < 90 % (o < 88 % en EPOC con hipoxemia crónica), FR > 30 rpm o < 8 rpm, uso de músculos accesorios, cianosis, estridor o tórax silente.
3. **Compromiso neurológico agudo:** escala de coma de Glasgow ≤ 8 (riesgo de vía aérea), caída ≥ 2 puntos, déficit neurológico focal agudo (código ACV) o convulsión activa.
4. **Hipoglucemia crítica:** glucemia capilar < 54 mg/dL (o < 70 mg/dL con síntomas neurológicos).

## 2. Banderas rojas por subespecialidad

### Cardiología
- Dolor torácico con **elevación del ST** en ECG o equivalente de oclusión coronaria aguda.
- Dolor torácico desgarrante súbito con **asimetría de PA > 20 mmHg entre brazos** o déficit de pulsos (disección aórtica).
- Dolor torácico o palpitaciones con **síncope** o inestabilidad hemodinámica.
- Edema pulmonar agudo o choque cardiogénico (perfil frío-húmedo).
- Crisis hipertensiva (**PA ≥ 180/120 mmHg**) con daño agudo de órgano blanco.

### Neumología
- Disnea súbita con hipoxemia e hipotensión (TEP de alto riesgo o neumotórax a tensión).
- Exacerbación de EPOC con **acidosis respiratoria (pH < 7.35 + PaCO2 > 45 mmHg)** o somnolencia hipercápnica.
- Crisis asmática con **tórax silente**, incapacidad para hablar o PaCO2 normal/alta con fatiga.
- **Hemoptisis masiva** o con compromiso respiratorio/hemodinámico.

### Infectología
- **Sospecha de sepsis / choque séptico:** infección + disfunción orgánica (SOFA ≥ 2), hipotensión o lactato elevado.
- **Meningitis bacteriana / meningococcemia:** fiebre + rigidez de nuca, petequias/púrpura no blanqueable o deterioro mental.
- **Neutropenia febril:** fiebre ≥ 38.3 °C (o ≥ 38.0 °C por 1 h) + RAN < 500/µL o quimioterapia reciente.
- **Fascitis necrotizante:** dolor desproporcionado, progresión rápida, bullas hemorrágicas, crepitación o toxicidad sistémica.
- **Dengue con signos de alarma o dengue grave** (dolor abdominal intenso continuo, vómitos persistentes, sangrado de mucosas, choque, hemoconcentración + caída de plaquetas).
- **Malaria grave** (alteración de conciencia, convulsiones, acidosis, hipoglucemia, hiperparasitemia, falla orgánica).

### Medicina Interna general / transversales
- **Hiperkalemia grave** (K+ ≥ 6.0–6.5 mEq/L o cualquier elevación con cambios en ECG).
- **CAD grave (pH < 7.00)** o inicio de insulina con **K+ < 3.5 mEq/L**.
- **Hemorragia digestiva masiva** o con inestabilidad hemodinámica / sospecha variceal.
- **Abdomen agudo quirúrgico** (irritación peritoneal, isquemia mesentérica, sospecha de AAA roto) → interconsulta inmediata a Cirugía General.
- **Colangitis aguda** o **falla hepática aguda** (ictericia + INR ≥ 1.5 + encefalopatía).
