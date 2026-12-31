"""Genera la ampliación general del catálogo clínico (motivos que ninguna especialidad cubría).

Salidas:
  knowledge-base/clinical/overlays/general.json
  knowledge-base/clinical/findings_general.json

Todo el contenido es una síntesis original pendiente de revisión médica. No incluye dosis.
"""
from __future__ import annotations

import json
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "knowledge-base" / "clinical"
MI, CG, PED, GO = "medicina-interna", "cirugia-general", "pediatria", "ginecologia_obstetricia"
C, X = "common", "cant_miss"

COMPLAINTS: list[dict] = []
FINDINGS: dict[str, list[str]] = {}


def src(nombre: str, org: str, anio: int, url: str = "") -> dict:
    item = {"nombre": nombre, "organizacion": org, "anio": anio, "licencia": "Referencia bibliográfica (síntesis original)"}
    if url:
        item["url"] = url
    return item


def finding(key: str, *phrases: str) -> None:
    FINDINGS.setdefault(key, []).extend(phrases)


def d(name: str, kind: str, base: float, supports: str, why: str, test: str, against: str = "") -> dict:
    """supports/against: 'hallazgo:peso:razón | ...'"""
    def rules(text: str) -> list[dict]:
        out = []
        for part in filter(None, (p.strip() for p in text.split("|"))):
            key, weight, reason = part.split(":", 2)
            out.append({"finding": key.strip(), "weight": float(weight), "reason": reason.strip()})
        return out
    return {"name": name, "kind": kind, "base": base, "supports": rules(supports), "against": rules(against),
            "reasoning": why, "suggested_test": test}


def flag(label: str, findings: str, reason: str, action: str, severity: str = "critica", match: str = "any") -> dict:
    return {"label": label, "findings": findings.split(), "reason": reason, "action": action, "severity": severity, "match": match}


def complaint(cid: str, label: str, modules: list[str], synonyms: str, diffs: list[dict], flags: list[dict],
              questions: list[str], now: list[str], basic: list[str], lab: list[str], imaging: list[str],
              refer: list[str], level1: list[str], sources: list[dict], gate: str | None = None) -> None:
    for i, item in enumerate(diffs, 1):
        item["id"] = f"{cid}_{i}"
    for i, item in enumerate(flags, 1):
        item["id"] = f"RF-{cid.upper().replace('_', '-')}-{i}"
    entry = {"id": cid, "label": label, "modules": modules, "synonyms": [s.strip() for s in synonyms.split("|")],
             "differentials": diffs, "red_flags": flags, "scales": [], "questions": questions,
             "management": {"now": now, "level1": level1, "refer": refer, "workup_basic": basic, "workup_lab": lab,
                            "workup_imaging": imaging},
             "sources": sources, "fields": []}
    if gate:
        entry["age_gate"] = gate
    COMPLAINTS.append(entry)


TOX = src("Guía para el manejo de emergencias toxicológicas", "Ministerio de Salud y Protección Social de Colombia", 2017,
          "https://minsalud.gov.co/sites/rid/Lists/BibliotecaDigital/RIDE/DE/GT/guias-manejo-emergencias-toxicologicas-outpout.pdf")

# ---------------------------------------------------------------- Animales
finding("sangrado_incoagulable", "no para de sangrar", "sangra por las encias", "gingivorragia", "sangre incoagulable", "sangrado por el sitio de la mordedura")
finding("ptosis_neurotoxica", "ptosis", "parpados caidos", "se le caen los parpados", "vision doble", "diplopia")
finding("edema_progresivo", "edema progresivo", "la hinchazon sube", "hinchazon que avanza", "edema que avanza")
finding("serpiente_coral", "coral", "serpiente coral", "culebra de colores")
finding("serpiente_cascabel", "cascabel")
finding("animal_sospechoso_rabia", "murcielago", "perro callejero", "perro desconocido", "animal salvaje", "zorro", "perro que murio", "gato callejero")
finding("herida_cabeza_manos", "mordio la cara", "mordida en la cara", "mordedura en la cara", "mordio la mano", "mordedura en la mano", "mordida en la mano")
finding("hidrofobia", "hidrofobia", "miedo al agua", "aerofobia")
finding("sialorrea", "sialorrea", "saliva mucho", "babea mucho", "salivacion excesiva")
finding("picaduras_multiples", "muchas abejas", "enjambre", "multiples picaduras", "varias picaduras")

complaint("accidente_ofidico", "Mordedura de serpiente", [MI, PED],
  "mordedura de serpiente|mordedura de culebra|picadura de serpiente|picadura de culebra|lo mordio una serpiente|me mordio una culebra|me pico una culebra|accidente ofidico|ofidismo|mordida de serpiente",
  [d("Accidente ofídico bothrópico (mapaná, talla X)", C, 5, "edema_progresivo:2:Edema que progresa|sangrado_incoagulable:2.5:Sangrado o incoagulabilidad|dolor_intenso:1:Dolor local intenso|equimosis:1:Equimosis|ampollas:1:Ampollas", "Es el más frecuente en Colombia: dolor, edema progresivo, sangrado y consumo de fibrinógeno.", "Tiempo de coagulación en tubo seco de 20 minutos; TP, TTP y fibrinógeno.", "ptosis_neurotoxica:1.5:Los signos neuroparalíticos orientan a otra especie"),
   d("Accidente ofídico neurotóxico (coral / elapídico)", X, 2.5, "ptosis_neurotoxica:4:Ptosis o diplopía|serpiente_coral:3.5:Descripción de coral|disnea:1.5:Dificultad respiratoria", "Pocos signos locales y parálisis descendente que puede llegar a falla respiratoria horas después.", "Vigilancia de ptosis, deglución, fuerza cervical y capacidad ventilatoria.", "sangrado_incoagulable:1:El sangrado es más propio de víboras"),
   d("Accidente ofídico crotálico (cascabel)", X, 2, "serpiente_cascabel:4:Descripción de cascabel|ptosis_neurotoxica:1.5:Facies neurotóxica|orina_oscura:2.5:Orina oscura por rabdomiólisis|mialgias:1.5:Mialgias", "Combina neurotoxicidad, rabdomiólisis y lesión renal.", "CK, creatinina, potasio y uroanálisis."),
   d("Mordedura sin envenenamiento o por serpiente no venenosa", C, 2, "", "Solo se puede plantear tras observación y pruebas de coagulación repetidas normales.", "Repetir examen local y coagulación durante la observación.", "edema_progresivo:2.5:Hay edema progresivo|sangrado_incoagulable:3:Hay sangrado|ptosis_neurotoxica:3:Hay signos neurológicos"),
   d("Síndrome compartimental o infección de la herida", X, 1.5, "sindrome_compartimental:2.5:Dolor desproporcionado o tensión|ampollas:1:Ampollas|fiebre:1:Fiebre", "Complicación local; el edema del envenenamiento puede simularlo.", "Examen neurovascular seriado; medir presión si hay duda.")],
  [flag("Mordedura de serpiente: tratar como emergencia", "siempre_ofidismo", "Todo accidente ofídico puede empeorar en horas aunque el inicio sea leve.", "Inmovilice, retire anillos, no haga torniquete ni incisiones y traslade a un sitio con antiveneno."),
   flag("Neurotoxicidad por serpiente", "ptosis_neurotoxica", "Riesgo de parálisis respiratoria.", "Prepare soporte de vía aérea y antiveneno específico."),
   flag("Coagulopatía por envenenamiento", "sangrado_incoagulable", "Sangrado sistémico.", "Antiveneno urgente; evite punciones intramusculares.")],
  ["¿A qué hora fue y en qué parte del cuerpo?", "¿Cómo era la serpiente? No intente capturarla.", "¿Le hicieron torniquete, cortes, succión o remedios?", "¿Ha sangrado, ve doble o le cuesta tragar o respirar?", "¿Está embarazada o ha recibido antiveneno antes?"],
  ["Inmovilice la extremidad en posición neutra, retire anillos y ropa ajustada, y marque el borde del edema con la hora.", "No use torniquete, incisión, succión, hielo ni descargas eléctricas.", "Si hay signos de envenenamiento, administre antiveneno según gravedad y producto disponible, con vigilancia de anafilaxia.", "Evite AINE e inyecciones intramusculares mientras no se descarte coagulopatía."],
  ["Marcar y medir edema seriado", "Tiempo de coagulación en tubo seco de 20 minutos"], ["Hemograma, TP, TTP y fibrinógeno", "Creatinina, potasio y CK", "Uroanálisis"], ["Ecografía o radiografía solo si cambia la conducta"],
  ["Remita de inmediato si no hay antiveneno, laboratorio de coagulación o vigilancia continua."],
  ["Si no hay antiveneno, no espere a que aparezcan signos: active el traslado y avise a la línea toxicológica nacional."],
  [TOX, src("Guidelines for the management of snakebites, 2.ª ed.", "OMS, Oficina Regional para Asia Sudoriental", 2016)])
finding("siempre_ofidismo", "serpiente", "culebra", "accidente ofidico", "ofidismo")

complaint("mordedura_animal", "Mordedura de perro, gato u otro mamífero", [MI, PED, CG],
  "mordedura de perro|mordida de perro|lo mordio un perro|me mordio un perro|la mordio un perro|mordedura de gato|me mordio un gato|mordedura de animal|mordedura de murcielago|me mordio un murcielago|exposicion rabica|araño un gato",
  [d("Exposición a riesgo de rabia", X, 5, "animal_sospechoso_rabia:3:Animal desconocido, silvestre o no observable|herida_cabeza_manos:2:Mordedura en cara o manos|hidrofobia:5:Signos de rabia", "La rabia es casi siempre mortal cuando aparecen síntomas y se previene con lavado, vacuna y suero.", "Clasificar la exposición y verificar si el animal se puede observar 10 días."),
   d("Herida por mordedura con riesgo de infección", C, 4, "herida_cabeza_manos:1.5:Mano o cara|celulitis:2:Eritema o celulitis|fiebre:1:Fiebre", "Las mordeduras de gato, las de la mano y las punzantes se infectan con más frecuencia.", "Exploración de la herida, tendones, articulación y perfusión distal."),
   d("Lesión de tendón, articulación, vaso o fractura", X, 2, "sangrado_abundante:2:Sangrado abundante|deformidad:2:Deformidad|deficit_focal:1:Déficit distal", "Una herida pequeña puede ocultar daño profundo, sobre todo en niños y en la mano.", "Examen neurovascular y radiografía si hay sospecha.")],
  [flag("Exposición rábica probable", "animal_sospechoso_rabia herida_cabeza_manos", "Animal no observable o mordedura en zona de alto riesgo.", "Lave con abundante agua y jabón durante 15 minutos e inicie el protocolo antirrábico sin demora."),
   flag("Signos compatibles con rabia", "hidrofobia", "Hidrofobia o aerofobia después de una exposición.", "Aísle, notifique y remita de inmediato.")],
  ["¿Qué animal fue, tiene dueño y está vacunado?", "¿Se puede observar al animal durante 10 días?", "¿La mordedura fue provocada?", "¿Dónde es la herida y hace cuánto?", "¿Tiene vacuna de tétanos al día? ¿Está inmunosuprimido o sin bazo?"],
  ["Lave la herida con abundante agua y jabón durante unos 15 minutos y aplique un antiséptico.", "Clasifique la exposición rábica y aplique vacuna y suero según el protocolo nacional.", "Revise la vacunación antitetánica.", "Evite la sutura primaria en heridas de alto riesgo; si es necesaria por sangrado o estética, infiltre antes el suero cuando esté indicado."],
  ["Exploración de profundidad, sensibilidad, movilidad y pulsos"], ["Cultivo solo si hay infección establecida"], ["Radiografía si hay sospecha de fractura, diente retenido o lesión articular"],
  ["Remita si hay lesión de cara, mano, articulación o tendón, o si no hay vacuna o suero antirrábico."],
  ["Notifique la exposición rábica a vigilancia en salud pública."],
  [src("Rabies vaccines: WHO position paper", "OMS", 2018), src("Protocolo de vigilancia de rabia humana y agresiones por animales potencialmente transmisores", "Instituto Nacional de Salud de Colombia", 2022)])

complaint("picadura_ponzonosa", "Picadura de alacrán, araña o abeja", [MI, PED],
  "picadura de alacran|me pico un alacran|lo pico un alacran|picadura de escorpion|picadura de araña|me pico una araña|picadura de abeja|me picaron abejas|lo picaron abejas|picadura de avispa",
  [d("Reacción local a la picadura", C, 4, "dolor_intenso:1:Dolor local|erupcion:0.5:Eritema local", "Es lo más frecuente: dolor, eritema y edema limitados.", "Observación clínica."),
   d("Anafilaxia", X, 3, "disnea:2.5:Dificultad respiratoria|urticaria:2:Urticaria generalizada|sibilancias:2:Sibilancias|hipotension:3:Hipotensión|sincope:1.5:Síncope|vomito:0.7:Vómito", "Puede aparecer en minutos tras picadura de himenópteros y es mortal sin adrenalina.", "Diagnóstico clínico; no espere exámenes."),
   d("Escorpionismo con toxicidad sistémica", X, 2.5, "sialorrea:3:Sialorrea|diaforesis:1.5:Diaforesis|vomito:1.5:Vómito|taquicardia:1:Taquicardia|disnea:1.5:Disnea|nino:1.5:Los niños tienen mayor riesgo", "Tormenta autonómica con riesgo de miocarditis y edema pulmonar, sobre todo en niños.", "ECG, glucometría, troponina y vigilancia."),
   d("Loxoscelismo (araña de rincón)", X, 1.8, "ampollas:1.5:Ampolla o placa violácea|orina_oscura:2:Orina oscura por hemólisis|fiebre:1:Fiebre", "Lesión dolorosa violácea que evoluciona a necrosis; puede causar hemólisis.", "Hemograma, bilirrubinas, creatinina y uroanálisis."),
   d("Envenenamiento masivo por abejas", X, 1.5, "picaduras_multiples:4:Múltiples picaduras|orina_oscura:1.5:Orina oscura", "Las picaduras múltiples causan rabdomiólisis, hemólisis y lesión renal aun sin alergia.", "CK, creatinina, potasio y vigilancia.")],
  [flag("Posible anafilaxia", "disnea hipotension sibilancias sincope", "Compromiso respiratorio o circulatorio tras una picadura.", "Adrenalina intramuscular inmediata en la cara lateral del muslo, oxígeno y líquidos."),
   flag("Escorpionismo sistémico", "sialorrea", "Signos autonómicos tras picadura de alacrán.", "Antiveneno para alacrán si está disponible y vigilancia en UCI.")],
  ["¿Qué animal fue y a qué hora?", "¿Cuántas picaduras?", "¿Tiene dificultad para respirar, ronchas, vómito o sialorrea?", "¿Ha tenido reacciones alérgicas graves?"],
  ["Si hay compromiso respiratorio, circulatorio o de dos sistemas, trate como anafilaxia con adrenalina intramuscular sin demora.", "Retire el aguijón cuanto antes, lave, aplique frío local y dé analgesia.", "Observe a los niños con picadura de alacrán aunque al inicio estén bien."],
  ["Signos vitales seriados y examen de piel"], ["CK, creatinina y potasio si hay múltiples picaduras u orina oscura"], [],
  ["Remita si hay signos sistémicos, niño pequeño con escorpionismo, múltiples picaduras o lesión necrótica."],
  ["Tenga adrenalina lista antes de cualquier traslado."],
  [TOX, src("World Allergy Organization anaphylaxis guidance", "World Allergy Organization", 2020)])

# ---------------------------------------------------------------- Salud mental
finding("plan_suicida", "escribi una carta", "escribio una carta", "tiene un plan", "plan suicida", "dejo una carta", "carta de despedida", "consiguio pastillas", "compro veneno", "tiene un arma", "intento de suicidio", "intento suicida", "intento ahorcarse", "se corto las venas", "se tomo un frasco de pastillas", "se tomo unas pastillas para morir")
finding("ideacion_suicida", "ideas suicidas", "ideacion suicida", "quitarse la vida", "quitarme la vida", "quiere morir", "quiero morir", "no quiere vivir", "no quiero vivir", "pensamientos de muerte", "ideas de muerte", "matarse", "matarme", "suicidio", "suicidarse")
finding("animo_bajo", "tristeza", "triste", "animo bajo", "llora todo el tiempo", "desesperanza", "sin esperanza", "anhedonia", "nada lo motiva", "nada me motiva", "deprimido", "deprimida", "depresion")
finding("mania", "no necesita dormir", "euforia", "gasta mucho dinero", "habla sin parar", "episodio maniaco", "grandiosidad")
finding("psicosis", "oye voces", "escucha voces", "escucho voces", "alucinaciones", "alucina", "delirios", "ideas delirantes", "lo persiguen", "paranoia", "ve cosas")
finding("ansiedad", "ansiedad", "ansioso", "ansiosa", "nervios", "ataque de panico", "crisis de panico", "crisis de ansiedad", "miedo a morir", "preocupacion excesiva")
finding("abstinencia_alcohol", "dejo de tomar", "dejo de beber", "dejo el alcohol", "suspendio el alcohol", "ultimo trago", "abstinencia alcoholica")
finding("insomnio", "insomnio", "no duerme", "no puede dormir", "no puedo dormir", "despierta en la madrugada")
finding("agitacion", "agitado", "agitada", "agresivo", "agresiva", "agitacion")

MENTAL = [src("mhGAP guideline for mental, neurological and substance use disorders, 3.ª ed.", "OMS", 2023), src("Self-harm: assessment, management and preventing recurrence (NG225)", "NICE", 2022)]
complaint("riesgo_suicida", "Ideación o conducta suicida", [MI, PED, GO],
  "ideas suicidas|ideacion suicida|quitarse la vida|quitarme la vida|se quiere morir|quiere morir|me quiero morir|no quiere vivir|no quiero vivir|intento de suicidio|intento suicida|se quiere matar|me quiero matar|pensamientos de muerte|autolesion|se corta los brazos|se corto las venas|suicidio",
  [d("Riesgo suicida (requiere valoración inmediata)", X, 6, "plan_suicida:4:Plan, medio o intento|ideacion_suicida:2:Ideación expresada|psicosis:1.5:Síntomas psicóticos|alcohol:1:Consumo de alcohol|insomnio:0.5:Insomnio", "La ideación expresada se toma siempre en serio; las escalas no sirven para dar de alta.", "Entrevista directa sobre ideas, plan, medios, intentos previos y factores protectores."),
   d("Episodio depresivo mayor", C, 4, "animo_bajo:2.5:Ánimo bajo o anhedonia|insomnio:1:Insomnio|perdida_peso:0.7:Pérdida de peso|fatiga:0.7:Fatiga", "Es el trastorno asociado con mayor frecuencia.", "Entrevista clínica; PHQ-9 como apoyo; TSH y hemograma si hay sospecha orgánica."),
   d("Intoxicación voluntaria no declarada", X, 3, "plan_suicida:2:Intento referido|alteracion_conciencia:2.5:Alteración de conciencia|vomito:1:Vómito", "Quien consulta por ideación puede haber ingerido algo y no contarlo. La intoxicación por acetaminofén es silenciosa al inicio.", "Interrogar por ingestas, glucometría, ECG y nivel de acetaminofén si hay sospecha."),
   d("Trastorno bipolar, psicosis o consumo de sustancias", X, 2, "mania:3:Síntomas maníacos|psicosis:3:Síntomas psicóticos|alcohol:1:Alcohol|drogas:1:Sustancias", "Cambia el tratamiento: un antidepresivo solo puede inducir manía.", "Antecedente de manía, psicosis y consumo.")],
  [flag("Riesgo suicida: no dejar solo al paciente", "ideacion_suicida plan_suicida", "Hay ideas, plan o intento suicida.", "Acompañamiento permanente, retire medios letales y solicite valoración por salud mental hoy mismo.")],
  ["¿Ha pensado en quitarse la vida? ¿Tiene un plan?", "¿Tiene acceso a armas, medicamentos o venenos?", "¿Lo ha intentado antes? ¿Tomó algo hoy?", "¿Quién puede acompañarlo ahora?", "¿Ha tenido períodos de mucha energía sin necesidad de dormir?"],
  ["No deje solo al paciente. Pregunte de forma directa: preguntar no aumenta el riesgo.", "Retire medios letales y contacte a un acompañante confiable.", "Descarte una ingesta o lesión reciente que necesite tratamiento médico.", "Acuerde un plan de seguridad por escrito. No use solo el puntaje de una escala para decidir el alta."],
  ["Examen físico en busca de lesiones o toxíndromes", "Glucometría"], ["Acetaminofén sérico, función hepática y ECG si hay posible ingesta"], [],
  ["Remita de urgencia a salud mental si hay plan, intento, psicosis, agitación o falta de red de apoyo."],
  ["Si no hay psiquiatría, use teleconsulta y traslade acompañado. En Colombia, oriente también a la línea local de salud mental."], MENTAL)

complaint("depresion_ansiedad", "Tristeza, ansiedad o crisis de pánico", [MI, GO],
  "tristeza|depresion|deprimido|deprimida|ansiedad|crisis de ansiedad|ataque de panico|crisis de panico|nervios|llora todo el tiempo|llanto facil|desesperanza|animo bajo",
  [d("Episodio depresivo", C, 4, "animo_bajo:2.5:Ánimo bajo o anhedonia|insomnio:1:Insomnio|fatiga:1:Fatiga|perdida_peso:0.7:Cambio de peso", "Ánimo bajo o anhedonia durante al menos dos semanas con deterioro funcional.", "Entrevista clínica y PHQ-9 como apoyo."),
   d("Trastorno de ansiedad o crisis de pánico", C, 4, "ansiedad:2.5:Ansiedad referida|palpitaciones:1:Palpitaciones|disnea:0.7:Sensación de ahogo|parestesias:0.7:Parestesias", "Es un diagnóstico posible solo después de considerar causas orgánicas.", "Entrevista clínica y GAD-7 como apoyo."),
   d("Riesgo suicida asociado", X, 3, "ideacion_suicida:5:Ideas de muerte|plan_suicida:5:Plan o intento", "Se debe preguntar siempre, aunque no lo mencione.", "Pregunta directa sobre ideas, plan y medios."),
   d("Causa médica que simula ansiedad (arritmia, TEP, síndrome coronario, hipoglucemia, hipertiroidismo)", X, 3, "dolor_toracico:2:Dolor torácico|sincope:2:Síncope|hipoxia:2.5:Hipoxemia|taquicardia:1:Taquicardia|perdida_peso:1:Pérdida de peso", "Un primer episodio en adulto con dolor torácico, síncope o hipoxemia no es pánico hasta descartar lo demás.", "ECG, SpO2, glucometría y TSH."),
   d("Trastorno bipolar", X, 1.5, "mania:4:Períodos de euforia o poca necesidad de sueño", "Los antidepresivos solos pueden desencadenar manía.", "Preguntar por episodios previos de manía o hipomanía."),
   d("Hipotiroidismo o anemia", C, 1.5, "fatiga:1:Fatiga|estrenimiento:1:Estreñimiento|palidez:1:Palidez", "Causas tratables de fatiga y ánimo bajo.", "TSH y hemograma.")],
  [flag("Ideas de muerte o suicidio", "ideacion_suicida plan_suicida", "Riesgo vital.", "No deje solo al paciente y solicite valoración por salud mental hoy."),
   flag("Síntomas que no deben atribuirse a ansiedad", "dolor_toracico sincope hipoxia", "Puede haber una causa cardiaca o pulmonar.", "Tome ECG y SpO2 antes de concluir.", "alta")],
  ["¿Desde cuándo y cuánto le afecta el trabajo, el estudio o la casa?", "¿Ha pensado en la muerte o en hacerse daño?", "¿Ha tenido épocas de energía excesiva sin dormir?", "¿Consume alcohol, sustancias o medicamentos?", "¿Está embarazada o en posparto?"],
  ["Pregunte siempre por ideas suicidas.", "Descarte causas orgánicas según síntomas y signos vitales.", "Ofrezca psicoeducación y psicoterapia; valore medicación según gravedad y preferencia.", "Programe control temprano; no prescriba benzodiacepinas como tratamiento de fondo."],
  ["Signos vitales, ECG si hay síntomas cardiacos, glucometría"], ["TSH y hemograma"], [],
  ["Remita si hay riesgo suicida, psicosis, manía, embarazo o posparto con síntomas graves, o falta de respuesta."], [],
  [MENTAL[0], src("Depression in adults: treatment and management (NG222)", "NICE", 2022)], gate="adult")

complaint("psicosis_agitacion", "Agitación, alucinaciones o conducta extraña", [MI],
  "agitacion|agitado|agresivo|agresiva|oye voces|escucha voces|escucho voces|alucinaciones|alucina|psicosis|brote psicotico|ideas delirantes|conducta extraña|dice cosas raras",
  [d("Delirium o causa médica aguda", X, 4.5, "fiebre:2:Fiebre|alteracion_conciencia:2.5:Conciencia alterada|anciano:2:Adulto mayor|hipoglucemia:3:Hipoglucemia|trauma_craneo:2:Trauma craneal|cefalea:1:Cefalea", "Inicio agudo, fluctuación, alucinaciones visuales o signos vitales alterados son causa médica hasta demostrar lo contrario.", "Glucometría, SpO2, electrolitos, uroanálisis y neuroimagen según el caso."),
   d("Abstinencia alcohólica / delirium tremens", X, 3, "abstinencia_alcohol:4:Suspensión reciente de alcohol|temblor:1.5:Temblor|diaforesis:1:Diaforesis|convulsion:2:Convulsión", "Aparece entre 6 y 96 horas después del último consumo.", "Escala CIWA-Ar, electrolitos, magnesio y glucometría."),
   d("Intoxicación por estimulantes u otras sustancias", X, 2.5, "drogas:3:Consumo de sustancias|taquicardia:1:Taquicardia|fiebre:1:Hipertermia", "Puede cursar con hipertermia, rabdomiólisis y arritmia.", "ECG, temperatura, CK y tóxicos si están disponibles."),
   d("Trastorno psicótico primario", C, 3, "psicosis:2:Alucinaciones o delirios", "Más probable en joven con inicio gradual, orientación conservada y voces.", "Valoración por psiquiatría después de descartar causa orgánica.", "fiebre:2:La fiebre orienta a causa médica|alteracion_conciencia:2:La desorientación orienta a delirium"),
   d("Episodio maníaco", C, 2, "mania:3.5:Euforia o poca necesidad de sueño|insomnio:1:Insomnio", "Energía aumentada, verborrea y conductas de riesgo.", "Historia previa y valoración por psiquiatría."),
   d("Encefalitis infecciosa o autoinmune", X, 2, "fiebre:2:Fiebre|convulsion:2.5:Convulsión|cefalea:1:Cefalea|rigidez_nuca:2:Meningismo", "La psicosis de inicio subagudo con convulsiones, fiebre o catatonia obliga a descartarla.", "Punción lumbar y neuroimagen.")],
  [flag("Agitación con signos de causa médica", "fiebre alteracion_conciencia convulsion trauma_craneo hipoglucemia", "No atribuir a causa psiquiátrica sin estudio.", "Glucometría inmediata, signos vitales completos y búsqueda de causa orgánica.")],
  ["¿Comenzó en horas o días, o fue gradual?", "¿Hay fiebre, trauma, convulsión o medicamentos nuevos?", "¿Consume alcohol o sustancias? ¿Cuándo fue el último consumo?", "¿Oye voces que le ordenan hacer daño?"],
  ["Garantice la seguridad y use primero contención verbal.", "Mida glucometría, SpO2, temperatura y signos vitales a todo paciente agitado.", "Use sedación o sujeción solo como último recurso, por el menor tiempo y con vigilancia."],
  ["Examen neurológico y orientación", "Glucometría y ECG"], ["Electrolitos, función renal y hepática, hemograma y uroanálisis"], ["TC de cráneo si hay trauma, focalización, fiebre o primer episodio atípico"],
  ["Remita si es primer episodio, si hay causa médica o si hay riesgo para sí o para otros."], [], MENTAL[:1])

complaint("abstinencia_alcoholica", "Abstinencia de alcohol", [MI],
  "abstinencia alcoholica|abstinencia de alcohol|dejo de tomar|dejo de beber|dejo el alcohol|temblor por dejar el alcohol|delirium tremens|guayabo muy fuerte",
  [d("Síndrome de abstinencia alcohólica", C, 5, "abstinencia_alcohol:2:Suspensión reciente|temblor:2:Temblor|ansiedad:1:Ansiedad|diaforesis:1:Diaforesis|insomnio:0.7:Insomnio|vomito:0.7:Vómito", "Inicia entre 6 y 24 horas después del último consumo.", "CIWA-Ar seriado."),
   d("Delirium tremens", X, 3, "alteracion_conciencia:3.5:Desorientación|psicosis:3:Alucinaciones|fiebre:1.5:Fiebre|taquicardia:1.5:Taquicardia", "Desorientación y tormenta autonómica, típicamente a las 48-96 horas.", "Vigilancia en UCI o cuidado intermedio."),
   d("Convulsión por abstinencia", X, 2.5, "convulsion:4:Convulsión", "Suele aparecer entre 6 y 48 horas. Una crisis focal o repetida obliga a buscar otra causa.", "Glucometría, electrolitos y TC si es primera crisis o hay trauma."),
   d("Encefalopatía de Wernicke", X, 2.5, "alteracion_conciencia:1.5:Confusión|ataxia:2.5:Ataxia|ptosis_neurotoxica:1.5:Alteración ocular", "Rara vez aparece la tríada completa: trate ante la sospecha.", "Diagnóstico clínico; tiamina parenteral."),
   d("Otra causa: sepsis, hematoma subdural, encefalopatía hepática, hipoglucemia", X, 2, "fiebre:2:Fiebre|trauma_craneo:2.5:Trauma|ictericia:2:Ictericia|hipoglucemia:3:Hipoglucemia", "Coexisten con frecuencia en consumo crónico.", "Glucometría, función hepática, búsqueda de infección y TC según el caso.")],
  [flag("Abstinencia complicada", "convulsion psicosis alteracion_conciencia fiebre", "Convulsión, alucinaciones, desorientación o fiebre.", "Benzodiacepina, tiamina parenteral y traslado a un sitio con vigilancia continua.")],
  ["¿Cuándo fue el último trago y cuánto consumía?", "¿Ha convulsionado o tenido delirium tremens antes?", "¿Ve u oye cosas?", "¿Toma benzodiacepinas u otras sustancias?"],
  ["Administre tiamina parenteral si hay riesgo de Wernicke, idealmente antes o junto con la glucosa. No retrase la corrección de una hipoglucemia.", "Trate con benzodiacepinas guiadas por síntomas.", "Corrija magnesio, potasio, fósforo e hidratación."],
  ["Glucometría y examen neurológico"], ["Electrolitos con magnesio y fósforo, función hepática y hemograma"], ["TC de cráneo si hay trauma, focalización o conciencia que no mejora"],
  ["Remita si hay antecedente de convulsión o delirium tremens, embarazo, comorbilidad grave o síntomas que progresan."], [],
  [src("Clinical practice guideline on alcohol withdrawal management", "American Society of Addiction Medicine", 2020)], gate="adult")

# ---------------------------------------------------------------- Neurología
finding("debilidad_ascendente", "debilidad ascendente", "debilidad que sube", "las piernas no le responden", "las piernas no me responden", "no siente las piernas", "no puede mover las piernas", "debilidad en las piernas", "debilidad en piernas", "debilidad de ambas piernas", "hormigueo que sube")
finding("nivel_sensitivo", "nivel sensitivo", "no siente de la cintura para abajo", "adormecido de la cintura para abajo")
finding("retencion_orina", "retencion urinaria", "retencion de orina", "no puede orinar", "no puedo orinar", "globo vesical")
finding("infeccion_previa", "gripa hace", "diarrea hace", "infeccion reciente", "cuadro gripal previo", "despues de una diarrea", "despues de una gripa")
finding("bulbar", "le cuesta tragar", "dificultad para tragar", "voz nasal", "se ahoga con los liquidos", "disartria")
finding("fatigabilidad", "empeora en la tarde", "mejora con el reposo", "peor al final del dia", "se cansa al masticar")
finding("no_cierra_ojo", "no puede cerrar el ojo", "no cierra el ojo", "no arruga la frente", "no puede arrugar la frente")
finding("frente_respetada", "si arruga la frente", "frente conservada", "arruga la frente normal")
finding("vesiculas_oido", "vesiculas en el oido", "ampollas en el oido", "vesiculas en pabellon")

complaint("debilidad_piernas", "Debilidad progresiva de extremidades", [MI, PED],
  "debilidad ascendente|debilidad en las piernas|debilidad en piernas|debilidad de las piernas|no puede mover las piernas|no siente las piernas|las piernas no le responden|las piernas no me responden|se le doblan las piernas|paraparesia|paralisis de las piernas|debilidad que sube|debilidad generalizada|debilidad muscular",
  [d("Síndrome de Guillain-Barré", X, 4.5, "debilidad_ascendente:2.5:Debilidad simétrica o ascendente|arreflexia:3:Arreflexia|infeccion_previa:2:Infección previa|parestesias:1:Parestesias|bulbar:1:Compromiso bulbar", "Debilidad progresiva con reflejos disminuidos; hasta un tercio puede requerir ventilación.", "Capacidad vital seriada, punción lumbar y electrodiagnóstico; no retrase el manejo.", "nivel_sensitivo:3:Un nivel sensitivo orienta a médula"),
   d("Compresión medular o mielitis", X, 4, "nivel_sensitivo:4:Nivel sensitivo|retencion_orina:3:Alteración de esfínteres|dolor_lumbar:1.5:Dolor vertebral|fiebre:1:Fiebre|cancer:2:Antecedente de cáncer", "Es reversible solo si se actúa en horas.", "Resonancia urgente de toda la columna."),
   d("Alteración grave de potasio u otra causa metabólica", X, 3, "diarrea:1.5:Pérdidas digestivas|vomito:1:Vómito|palpitaciones:1.5:Palpitaciones|debilidad:0.5:Debilidad", "Se corrige rápido y puede causar arritmia letal.", "ECG y potasio inmediato; magnesio, fósforo y CK."),
   d("Miastenia gravis o crisis miasténica", X, 2.5, "ptosis_neurotoxica:2.5:Ptosis o diplopía|bulbar:2.5:Disfagia o disartria|fatigabilidad:3:Fatigabilidad", "Debilidad fluctuante con reflejos conservados.", "Capacidad vital, anticuerpos y valoración por neurología."),
   d("Miopatía o rabdomiólisis", C, 2, "mialgias:2:Mialgias|orina_oscura:2.5:Orina oscura", "Debilidad proximal con CK elevada.", "CK, creatinina, potasio y TSH."),
   d("Botulismo u organofosforados", X, 1.5, "ptosis_neurotoxica:1.5:Parálisis de pares craneales|sialorrea:2:Sialorrea|bulbar:1:Compromiso bulbar", "Parálisis descendente o síndrome colinérgico tras exposición.", "Interrogar alimentos enlatados y plaguicidas.")],
  [flag("Riesgo de falla respiratoria neuromuscular", "disnea bulbar", "Debilidad con disnea o compromiso para tragar.", "Mida capacidad vital, no espere a la hipoxemia y prepare vía aérea. Evite succinilcolina."),
   flag("Posible compresión medular", "nivel_sensitivo retencion_orina", "Debilidad con nivel sensitivo o retención urinaria.", "Resonancia urgente y valoración por neurocirugía."),
   flag("Debilidad aguda progresiva", "debilidad_ascendente arreflexia", "Puede ser Guillain-Barré.", "Hospitalice con vigilancia respiratoria y autonómica.", "alta")],
  ["¿Comenzó en horas, días o meses? ¿Sube desde los pies?", "¿Tuvo diarrea o gripa en el último mes?", "¿Puede orinar y siente al limpiarse?", "¿Le cuesta tragar, hablar o respirar?", "¿Tiene cáncer, fiebre o dolor de espalda?"],
  ["Explore reflejos, nivel sensitivo, esfínteres y fuerza de cuello.", "Mida capacidad vital o conteo en una sola respiración, y repita.", "Tome ECG y potasio de inmediato."],
  ["Examen neurológico completo con reflejos y sensibilidad", "ECG"], ["Potasio, magnesio, fósforo, CK, glucosa y TSH", "Punción lumbar si se sospecha Guillain-Barré"], ["Resonancia de columna urgente si hay nivel sensitivo o esfínteres"],
  ["Remita de inmediato si progresa, si hay compromiso respiratorio, bulbar o de esfínteres."],
  ["No espere confirmación para remitir: la falla respiratoria puede aparecer en horas."],
  [src("Guideline on diagnosis and treatment of Guillain-Barré syndrome", "European Academy of Neurology / Peripheral Nerve Society", 2023, "https://pubmed.ncbi.nlm.nih.gov/37814552/")])

complaint("paralisis_facial", "Parálisis facial", [MI, PED],
  "paralisis facial|se le torcio la boca|se me torcio la boca|boca torcida|cara torcida|se le torcio la cara|desviacion de la boca|no puede cerrar un ojo|asimetria facial",
  [d("Ataque cerebrovascular", X, 4, "deficit_focal:3.5:Déficit en extremidades o lenguaje|disartria:2:Disartria|frente_respetada:3:Frente conservada|edad_mayor_50:1.5:Mayor de 50 años|hipertension:0.7:Hipertensión|cefalea:0.5:Cefalea", "La frente conservada o cualquier otro déficit es central hasta demostrar lo contrario.", "Hora de inicio, glucometría y TC de cráneo inmediata.", "no_cierra_ojo:1.5:El compromiso de la frente y del cierre ocular orienta a lesión periférica"),
   d("Parálisis de Bell", C, 4, "no_cierra_ojo:3:Compromiso de frente y cierre ocular|asimetria_facial:0.5:Asimetría facial", "Instauración en menos de 72 horas, periférica, sin otros déficits.", "Diagnóstico clínico.", "deficit_focal:4:Hay otros déficits neurológicos|frente_respetada:3:La frente está conservada"),
   d("Síndrome de Ramsay Hunt", X, 2, "vesiculas_oido:5:Vesículas en el oído|otalgia:2:Otalgia", "Reactivación de varicela zóster; requiere antiviral temprano.", "Examen de pabellón y conducto auditivo."),
   d("Otitis media complicada, tumor o trauma", X, 1.5, "otorrea:2.5:Otorrea|fiebre:1:Fiebre|trauma_craneo:2.5:Trauma", "Una parálisis progresiva por más de tres semanas o recurrente obliga a imagen.", "Otoscopia e imagen según hallazgos.")],
  [flag("Posible ataque cerebrovascular", "deficit_focal disartria frente_respetada", "Asimetría facial con otro déficit o con la frente conservada.", "Active el código ACV, registre la última hora en que se vio bien y mida glucometría.")],
  ["¿A qué hora empezó o cuándo se vio bien por última vez?", "¿Puede arrugar la frente y cerrar el ojo del lado afectado?", "¿Hay debilidad en brazo o pierna, o alteración del lenguaje?", "¿Hay dolor o vesículas en el oído?"],
  ["Compruebe frente, cierre ocular, fuerza y lenguaje antes de diagnosticar parálisis de Bell.", "Si es periférica aislada y lleva menos de 72 horas, valore corticoide oral.", "Proteja el ojo: lubricante de día, ungüento y oclusión de noche."],
  ["Examen neurológico completo y otoscopia", "Glucometría"], [], ["TC o resonancia si hay signos centrales, progresión o recurrencia"],
  ["Remita de inmediato si hay signos centrales. Remita a oftalmología si hay dolor ocular o queratitis."], [],
  [src("Clinical practice guideline: Bell's palsy", "American Academy of Otolaryngology", 2013), src("Guidelines for the early management of acute ischemic stroke", "AHA/ASA", 2019)])

finding("temblor_reposo", "temblor en reposo", "temblor de reposo", "tiembla cuando esta quieto", "movimientos lentos", "bradicinesia", "rigidez al moverse")
finding("temblor_accion", "tiembla al coger", "tiembla al escribir", "temblor al tomar un vaso", "temblor de accion", "temblor postural")
complaint("temblor", "Temblor", [MI], "temblor|me tiemblan las manos|le tiemblan las manos|temblor de manos|tembladera",
  [d("Temblor esencial", C, 3.5, "temblor_accion:3:Temblor de acción", "Bilateral, de acción, con historia familiar frecuente.", "Examen neurológico."),
   d("Enfermedad de Parkinson", C, 2.5, "temblor_reposo:4:Temblor de reposo o bradicinesia|edad_mayor_50:1:Edad", "Requiere bradicinesia más temblor de reposo o rigidez.", "Valoración por neurología."),
   d("Hipertiroidismo", X, 2.5, "perdida_peso:2:Pérdida de peso|palpitaciones:2:Palpitaciones|diaforesis:1:Diaforesis", "Causa tratable de temblor fino.", "TSH y T4 libre."),
   d("Abstinencia de alcohol o benzodiacepinas", X, 2, "abstinencia_alcohol:4.5:Suspensión reciente|ansiedad:0.7:Ansiedad", "Puede progresar a convulsión.", "Historia de consumo y CIWA-Ar."),
   d("Hipoglucemia", X, 2, "hipoglucemia:4:Glucometría baja|insulina:2:Usa insulina|diaforesis:1:Diaforesis", "Se confirma y corrige en minutos.", "Glucometría."),
   d("Temblor por medicamentos o tóxicos", C, 2, "sibilancias_recurrentes:0.5:Uso de broncodilatadores", "Salbutamol, valproato, litio, antidepresivos y antipsicóticos son causas comunes.", "Revisión de medicamentos; litemia si aplica.")],
  [flag("Temblor con hipoglucemia o abstinencia", "hipoglucemia abstinencia_alcohol", "Causa potencialmente grave.", "Mida glucometría y valore abstinencia ahora.", "alta")],
  ["¿Aparece en reposo o al usar las manos?", "¿Qué medicamentos toma?", "¿Dejó de beber hace poco?", "¿Ha perdido peso o tiene palpitaciones?"],
  ["Mida glucometría y revise medicamentos.", "Clasifique el temblor: reposo, postural o de acción."], ["Examen neurológico"], ["TSH, electrolitos y función renal"], [],
  ["Remita a neurología si hay parkinsonismo, inicio súbito, menor de 40 años o déficit asociado."], [],
  [src("Parkinson's disease in adults (NG71)", "NICE", 2017)], gate="adult")

# ---------------------------------------------------------------- Vascular y piernas
finding("pierna_hinchada_unilateral", "una pierna hinchada", "hinchazon de una pierna", "hinchazon de la pantorrilla", "pantorrilla hinchada", "dolor en la pantorrilla", "dolor de pantorrilla", "edema unilateral")
finding("inmovilidad_reciente", "viaje largo", "viaje de", "estuvo en cama", "yeso", "inmovilizado", "operado hace", "operada hace", "cirugia hace")
finding("pierna_fria_palida", "pierna fria", "pie frio", "pierna palida", "pie palido", "pie morado", "sin pulso en el pie", "ausencia de pulsos")
finding("claudicacion_intermitente", "duele al caminar y mejora al parar", "dolor en las piernas al caminar", "claudicacion intermitente")

complaint("dolor_pierna", "Dolor o hinchazón de una pierna", [MI, GO],
  "dolor en la pantorrilla|dolor de pantorrilla|dolor en la pierna|dolor de pierna|me duele la pierna|hinchada+pierna=|hinchazon de una pierna|una pierna hinchada|pantorrilla hinchada|pierna fria|pie frio|trombosis|trombosis venosa|pierna morada",
  [d("Trombosis venosa profunda", X, 4.5, "pierna_hinchada_unilateral:2:Edema o dolor unilateral|inmovilidad_reciente:2:Inmovilidad o cirugía reciente|cancer:1.5:Cáncer|anticonceptivos:1.5:Anticonceptivos|embarazo:1.5:Embarazo o puerperio|disnea:1:Disnea asociada", "Puede causar embolia pulmonar. El examen solo no la descarta.", "Wells para TVP, dímero D si es poco probable, ecografía si es probable.", "pierna_fria_palida:1:La frialdad orienta a causa arterial"),
   d("Isquemia aguda de la extremidad", X, 3, "pierna_fria_palida:4.5:Frialdad, palidez o ausencia de pulsos|fibrilacion_conocida:2:Fibrilación auricular|parestesias:1.5:Parestesias|inicio_subito:1:Inicio súbito", "Dolor, palidez, ausencia de pulso, parestesias y parálisis: hay pocas horas para salvar la extremidad.", "Pulsos, Doppler portátil y valoración vascular inmediata."),
   d("Celulitis o fascitis necrosante", X, 2.8, "celulitis:3:Eritema y calor|fiebre:2:Fiebre|fascitis:3:Dolor desproporcionado o ampollas", "El dolor desproporcionado y la toxicidad obligan a pensar en fascitis.", "Marcar borde del eritema; cirugía si hay sospecha de necrosis."),
   d("Lesión muscular, quiste de Baker roto o contusión", C, 3, "trauma:2:Trauma|ejercicio:1.5:Esfuerzo", "Diagnóstico que se hace después de descartar trombosis.", "Ecografía si hay duda."),
   d("Enfermedad arterial periférica", C, 2, "claudicacion_intermitente:4:Claudicación|antecedente_diabetes:1:Diabetes|tabaquismo:1.5:Tabaquismo", "Dolor con la marcha que cede al parar.", "Índice tobillo-brazo."),
   d("Insuficiencia venosa crónica", C, 2, "varices:2:Várices", "Pesadez vespertina, várices y cambios de piel.", "Examen y Doppler venoso.")],
  [flag("Isquemia aguda de extremidad", "pierna_fria_palida", "Extremidad fría, pálida o sin pulso.", "Emergencia vascular: valoración inmediata y anticoagulación si no hay contraindicación."),
   flag("Posible embolia pulmonar asociada", "disnea dolor_toracico hemoptisis sincope", "Síntomas torácicos con sospecha de trombosis.", "Evalúe embolia pulmonar ahora."),
   flag("Posible infección necrosante", "fascitis", "Dolor desproporcionado, ampollas o crepitación.", "Antibiótico y valoración quirúrgica inmediatos.")],
  ["¿Es una sola pierna? ¿Desde cuándo?", "¿Viaje largo, cirugía, yeso, cáncer, embarazo o anticonceptivos?", "¿Tiene falta de aire o dolor en el pecho?", "¿El pie está frío, pálido o dormido?"],
  ["Palpe pulsos y compare temperatura y perímetro de ambas piernas.", "Aplique Wells para TVP. Si es probable y la ecografía se demora, valore anticoagular mientras se confirma, si no hay contraindicación."],
  ["Pulsos, perímetro de pantorrilla y sensibilidad"], ["Dímero D solo si la probabilidad es baja", "Hemograma, creatinina y coagulación antes de anticoagular"], ["Ecografía Doppler venosa"],
  ["Remita de inmediato si no hay pulso, si hay síntomas torácicos o si no puede hacer ecografía en 24 horas."], [],
  [src("Venous thromboembolic diseases (NG158)", "NICE", 2020), src("Clinical practice guidelines on acute limb ischaemia", "European Society for Vascular Surgery", 2020)])

finding("ulcera_pie", "ulcera en el pie", "herida en el pie", "llaga en el pie", "herida en el pie que no cierra", "dedo negro", "dedo del pie negro")
finding("necrosis_pie", "dedo negro", "necrosis", "gangrena", "tejido negro")
complaint("pie_diabetico", "Herida o úlcera en pie diabético", [MI, CG],
  "pie diabetico|ulcera en el pie|herida en el pie que no cierra|llaga en el pie|herida en el pie|dedo del pie negro|dedo negro",
  [d("Úlcera de pie diabético infectada", X, 4.5, "ulcera_pie:1.5:Úlcera o herida|celulitis:2:Celulitis|fiebre:2:Fiebre|secrecion_purulenta:2:Secreción purulenta|antecedente_diabetes:1.5:Diabetes", "La infección se define por signos locales o sistémicos, no por el cultivo.", "Clasificación IWGDF/IDSA; cultivo de tejido profundo."),
   d("Isquemia crítica de la extremidad", X, 3, "necrosis_pie:3.5:Necrosis|pierna_fria_palida:3:Frialdad o ausencia de pulsos|tabaquismo:1:Tabaquismo", "Sin revascularización la úlcera no cierra.", "Pulsos, índice tobillo-brazo o presión de dedo del pie."),
   d("Osteomielitis", X, 3, "ulcera_pie:1:Úlcera profunda o crónica", "Sospéchela si toca hueso con la sonda, si hay úlcera grande o crónica, o VSG muy alta.", "Prueba de contacto óseo, radiografía, VSG y resonancia."),
   d("Úlcera neuropática sin infección", C, 3, "parestesias:1.5:Neuropatía|antecedente_diabetes:1.5:Diabetes", "Punto de presión plantar, indolora.", "Monofilamento de 10 g.", "fiebre:2:Hay fiebre|celulitis:1.5:Hay celulitis"),
   d("Infección necrosante", X, 2, "necrosis_pie:2:Necrosis|fascitis:3:Dolor o ampollas|shock:2:Choque", "Emergencia quirúrgica.", "Exploración quirúrgica.")],
  [flag("Pie diabético con amenaza para la extremidad", "necrosis_pie pierna_fria_palida fascitis", "Necrosis, isquemia o infección profunda.", "Hospitalice, inicie antibiótico y solicite valoración quirúrgica y vascular urgente."),
   flag("Pie diabético con infección sistémica", "fiebre shock", "Respuesta sistémica.", "Evalúe sepsis y hospitalice.")],
  ["¿Desde cuándo está la herida?", "¿Hay fiebre, mal olor o secreción?", "¿Siente los pies? ¿Ha tenido amputaciones?", "¿Cómo está el control de la glucosa?"],
  ["Examine pulsos, sensibilidad y profundidad con sonda estéril.", "Descargue la presión, desbride tejido muerto si hay perfusión adecuada y controle la glucosa.", "No dé antibiótico a una úlcera sin signos de infección."],
  ["Pulsos, monofilamento y prueba de contacto óseo", "Glucometría"], ["Hemograma, PCR o VSG, creatinina y HbA1c", "Cultivo de tejido profundo si hay infección"], ["Radiografía del pie; resonancia si hay duda de osteomielitis"],
  ["Remita de urgencia si hay isquemia, necrosis, absceso, osteomielitis o fiebre."], [],
  [src("IWGDF guidelines on the prevention and management of diabetes-related foot disease", "International Working Group on the Diabetic Foot", 2023)], gate="adult")

# ---------------------------------------------------------------- Urología / escroto
finding("dolor_escrotal", "dolor testicular", "dolor en el testiculo", "dolor en un testiculo", "me duele un testiculo", "le duele un testiculo", "testiculo hinchado", "escroto hinchado", "dolor en los testiculos")
finding("cremasterico_ausente", "reflejo cremasterico ausente", "sin reflejo cremasterico", "testiculo alto", "testiculo ascendido", "testiculo horizontal")
finding("inicio_subito_escroto", "de repente", "subito", "de golpe", "lo desperto")
complaint("escroto_agudo", "Dolor testicular o escroto agudo", [CG, MI, PED],
  "dolor testicular|dolor en el testiculo|dolor en un testiculo|dolor en los testiculos|dolor de testiculo|me duele un testiculo|le duele un testiculo|testiculo hinchado|escroto agudo|escroto hinchado|hinchazon del escroto",
  [d("Torsión testicular", X, 5.5, "inicio_subito_escroto:2:Inicio súbito|inicio_subito:1.5:Inicio súbito|vomito:2:Vómito|cremasterico_ausente:3.5:Reflejo cremastérico ausente o testículo alto|nino:1:Edad típica", "La viabilidad cae con rapidez después de unas 6 horas. Un puntaje bajo no la descarta si la sospecha es alta.", "Si la sospecha es alta, exploración quirúrgica sin esperar ecografía."),
   d("Epididimitis u orquitis", C, 3.5, "fiebre:1.5:Fiebre|disuria:2:Disuria|uretritis:2:Secreción uretral", "Inicio gradual, con síntomas urinarios o de ITS.", "Uroanálisis y pruebas para gonorrea y clamidia."),
   d("Hernia inguinoescrotal incarcerada", X, 2, "hernia_incarcerada:4:Hernia que no reduce|vomito:1:Vómito|estrenimiento:1:Estreñimiento", "Puede presentarse como masa escrotal dolorosa.", "Examen inguinal y ecografía."),
   d("Gangrena de Fournier", X, 2, "antecedente_diabetes:1.5:Diabetes|fiebre:1.5:Fiebre|fascitis:3:Crepitación o dolor desproporcionado", "Infección necrosante perineal, con alta mortalidad.", "Cirugía inmediata; no retrase por imagen."),
   d("Torsión de apéndice testicular", C, 2.5, "nino:1.5:Edad prepuberal", "Dolor localizado en el polo superior con cremastérico presente.", "Ecografía Doppler.", "cremasterico_ausente:2.5:Reflejo cremastérico ausente"),
   d("Tumor testicular", X, 1, "masa_testicular:3:Masa indolora", "Masa firme, casi siempre indolora, en hombre joven.", "Ecografía y marcadores tumorales.")],
  [flag("Escroto agudo: sospecha de torsión", "dolor_escrotal", "Todo dolor testicular agudo es torsión hasta demostrar lo contrario.", "Valoración quirúrgica inmediata; deje al paciente en ayuno."),
   flag("Posible Fournier", "fascitis", "Dolor desproporcionado, crepitación o necrosis perineal.", "Antibiótico y cirugía inmediatos.")],
  ["¿A qué hora empezó y fue súbito?", "¿Hay vómito, fiebre o ardor al orinar?", "¿Hubo trauma?", "¿Le había pasado antes y se le quitó solo?"],
  ["Pregunte la hora exacta de inicio y llame a cirugía o urología de inmediato si sospecha torsión.", "No retrase la cirugía por la ecografía cuando la clínica es típica.", "Ayuno y analgesia."],
  ["Reflejo cremastérico, posición testicular y canal inguinal"], ["Uroanálisis; pruebas de ITS según edad y riesgo"], ["Ecografía Doppler escrotal solo si no retrasa la cirugía"],
  ["Remita de inmediato si no hay cirugía disponible. Valore detorsión manual si el traslado es prolongado y hay entrenamiento."],
  ["En primer nivel: traslado inmediato, sin esperar exámenes."],
  [src("Guidelines on paediatric urology", "European Association of Urology / ESPU", 2024)])
finding("masa_testicular", "masa en el testiculo", "bola en el testiculo", "testiculo duro")

complaint("retencion_urinaria", "Retención urinaria", [MI, CG],
  "retencion urinaria|retencion de orina|no puede orinar|no puedo orinar|no ha podido orinar|no he podido orinar|chorro debil|gotea al orinar",
  [d("Obstrucción por hiperplasia prostática", C, 4.5, "edad_mayor_50:2:Edad|chorro_debil:2:Chorro débil", "Causa más frecuente en hombre mayor.", "Ecografía vesical y examen prostático.", "mujer:6:No aplica en mujer"),
   d("Compresión medular o cauda equina", X, 3, "nivel_sensitivo:4:Anestesia en silla o nivel sensitivo|debilidad_ascendente:3.5:Debilidad en piernas|dolor_lumbar:2.5:Dolor lumbar", "Retención indolora con déficit en piernas o anestesia perineal.", "Resonancia urgente."),
   d("Prostatitis o infección urinaria", C, 2.5, "fiebre:2.5:Fiebre|disuria:2:Disuria", "Fiebre y dolor perineal; evite masaje prostático.", "Uroanálisis y urocultivo."),
   d("Retención por medicamentos", C, 2.5, "anticolinergicos:3:Uso de anticolinérgicos|opioides:2:Uso de opioides", "Antihistamínicos, anticolinérgicos, opioides y descongestionantes.", "Revisión de medicamentos."),
   d("Retención por coágulos, litiasis o estenosis uretral", C, 2, "hematuria:3:Hematuria|litiasis_conocida:2:Litiasis", "La hematuria con coágulos requiere sonda de tres vías.", "Ecografía."),
   d("Lesión renal aguda obstructiva", X, 2, "oliguria:1:Oliguria|edema:1:Edema|vomito:1:Vómito", "La obstrucción prolongada causa hiperpotasemia.", "Creatinina, potasio y ecografía renal.")],
  [flag("Retención con signos neurológicos", "nivel_sensitivo debilidad_ascendente", "Posible cauda equina o compresión medular.", "Resonancia y neurocirugía urgentes."),
   flag("Retención con fiebre", "fiebre", "Infección con obstrucción.", "Drene la vejiga, tome cultivos e inicie antibiótico.", "alta")],
  ["¿Desde cuándo no orina? ¿Duele?", "¿Tiene debilidad en las piernas o no siente al limpiarse?", "¿Tomó medicamentos para la gripa u opioides?", "¿Hay sangre o coágulos?"],
  ["Descomprima la vejiga con sonda y registre el volumen.", "Explore sensibilidad perineal, tono anal y fuerza de piernas.", "Vigile la diuresis posobstructiva si drena gran volumen."],
  ["Palpación o ecografía vesical", "Examen neurológico perineal"], ["Creatinina, potasio y uroanálisis"], ["Ecografía renal y vesical"],
  ["Remita si no puede pasar la sonda, hay trauma uretral, signos neurológicos, fiebre o falla renal."], [],
  [src("Management of non-neurogenic male lower urinary tract symptoms", "European Association of Urology", 2024)], gate="adult")
finding("chorro_debil", "chorro debil", "gotea al orinar", "chorro delgado")
finding("anticolinergicos", "antigripal", "antihistaminico", "difenhidramina", "amitriptilina", "hioscina")

# ---------------------------------------------------------------- ORL / Ojo
finding("sangrado_posterior", "sangre por la garganta", "sangra por ambas fosas", "traga sangre", "sangrado posterior")
complaint("sangrado_nasal", "Sangrado nasal", [MI, PED],
  "sangrado nasal|sangrado de nariz|sangrado por la nariz|epistaxis|le sangra la nariz|me sangra la nariz|sangre por la nariz",
  [d("Epistaxis anterior", C, 5, "epistaxis:1:Sangrado nasal", "Más del 90 % viene del tabique anterior y cede con compresión.", "Rinoscopia anterior."),
   d("Epistaxis posterior", X, 2.5, "sangrado_posterior:4:Sangrado posterior o bilateral|edad_mayor_50:1.5:Edad|hipotension:2:Hipotensión|sangrado_abundante:1.5:Sangrado abundante", "Sangrado hacia la garganta que no cede; riesgo de vía aérea y choque.", "Taponamiento posterior y otorrinolaringología."),
   d("Trastorno de la coagulación o anticoagulación", X, 2.5, "anticoagulacion:3:Anticoagulantes|petequias:3:Petequias|equimosis:2:Equimosis|sangrado_encias:2:Sangrado de encías", "Incluye dengue, trombocitopenia, leucemia y fármacos.", "Hemograma, TP y TTP."),
   d("Cuerpo extraño nasal", C, 1.5, "nino:1.5:Niño", "Secreción unilateral fétida en niño.", "Rinoscopia."),
   d("Tumor nasosinusal o nasofaríngeo", X, 1, "perdida_peso:2:Pérdida de peso", "Sospéchelo si es unilateral, recurrente y con obstrucción nasal.", "Endoscopia nasal.")],
  [flag("Epistaxis con inestabilidad", "hipotension sincope sangrado_posterior", "Sangrado grave o posterior.", "Vía aérea, acceso venoso, hemoderivados y taponamiento."),
   flag("Epistaxis con otros sangrados", "petequias equimosis sangrado_encias", "Posible coagulopatía o trombocitopenia.", "Hemograma y coagulación hoy.", "alta")],
  ["¿Cuánto lleva sangrando y por cuál fosa?", "¿Toma anticoagulantes o aspirina?", "¿Tiene morados o sangrado de encías?", "¿Tiene fiebre?"],
  ["Siente al paciente inclinado hacia adelante y comprima la parte blanda de la nariz de forma continua por 10 a 15 minutos.", "Si no cede, aplique vasoconstrictor tópico, cauterice el punto visible o tapone."],
  ["Signos vitales y rinoscopia anterior"], ["Hemograma y coagulación si es recurrente, abundante o usa anticoagulantes"], [],
  ["Remita si no cede con taponamiento anterior, si es posterior o si hay inestabilidad."], [],
  [src("Clinical practice guideline: nosebleed (epistaxis)", "American Academy of Otolaryngology", 2020)])

finding("cortina_vision", "cortina", "sombra en la vision", "destellos", "moscas volantes", "relampagos en el ojo")
finding("ojo_rojo_doloroso", "ojo rojo y doloroso", "dolor en el ojo", "dolor ocular", "dolor de ojo", "halos alrededor de las luces")
finding("dolor_mandibula", "dolor al masticar", "claudicacion mandibular", "dolor en la sien", "cuero cabelludo doloroso")
complaint("perdida_vision", "Pérdida súbita de la visión", [MI],
  "perdida de la vision|perdida subita de la vision|perdida de vision|no ve por un ojo|no veo por un ojo|dejo de ver|deje de ver|vision borrosa subita|se le nublo la vision|ceguera subita|veo una cortina|ve una cortina",
  [d("Oclusión de arteria central de la retina", X, 4, "inicio_subito:1.5:Inicio súbito|fibrilacion_conocida:1.5:Fibrilación auricular|edad_mayor_50:1:Edad|hipertension:0.7:Hipertensión", "Pérdida indolora y profunda en segundos: es un equivalente de ACV.", "Fondo de ojo y ruta de ACV inmediata.", "ojo_rojo_doloroso:2.5:El dolor orienta a otra causa"),
   d("Desprendimiento de retina", X, 3.5, "cortina_vision:4:Cortina, destellos o moscas volantes|miopia:1.5:Miopía|trauma_ocular:1.5:Trauma", "Si la mácula sigue adherida, la cirugía urgente conserva la visión.", "Fondo de ojo dilatado o ecografía ocular."),
   d("Glaucoma agudo de ángulo cerrado", X, 3, "ojo_rojo_doloroso:4:Dolor, ojo rojo o halos|cefalea:1:Cefalea|vomito:1.5:Vómito", "Ojo rojo doloroso, pupila media fija y vómito.", "Presión intraocular."),
   d("Arteritis de células gigantes", X, 2.5, "dolor_mandibula:4:Claudicación mandibular o dolor en la sien|edad_mayor_50:1:Mayor de 50 años|cefalea:1.5:Cefalea nueva", "Riesgo de ceguera del otro ojo en días.", "VSG y PCR; inicie corticoide sin esperar la biopsia."),
   d("ACV occipital o ataque isquémico transitorio", X, 2.5, "deficit_focal:3:Otro déficit|fibrilacion_conocida:1:Fibrilación auricular", "Pérdida en el mismo lado del campo de ambos ojos.", "Campimetría por confrontación y TC."),
   d("Neuritis óptica, hemorragia vítrea u oclusión venosa", C, 2.5, "antecedente_diabetes:2:Diabetes|ojo_rojo_doloroso:0.5:Dolor al mover el ojo", "La diabetes sugiere hemorragia vítrea; el dolor al mover el ojo en joven, neuritis.", "Fondo de ojo.")],
  [flag("Pérdida visual súbita: urgencia", "perdida_vision_h cortina_vision dolor_mandibula ojo_rojo_doloroso deficit_focal", "La visión se pierde de forma irreversible en horas.", "Oftalmología inmediata. Active la ruta de ACV si comenzó hace pocas horas.")],
  ["¿Hora exacta de inicio? ¿Uno o ambos ojos?", "¿Duele? ¿Vio destellos o una cortina?", "¿Le duele la mandíbula al masticar o la sien?", "¿Tiene diabetes, hipertensión o arritmia?"],
  ["Mida agudeza visual en cada ojo y pupilas.", "Registre la hora de inicio y descarte ACV.", "Si tiene más de 50 años, pregunte por síntomas de arteritis."],
  ["Agudeza visual, pupilas, campos por confrontación y fondo de ojo", "Glucometría"], ["VSG y PCR en mayor de 50 años"], ["TC de cráneo si se sospecha ACV"],
  ["Toda pérdida visual súbita se remite el mismo día."], [],
  [src("Retinal and ophthalmic artery occlusions preferred practice pattern", "American Academy of Ophthalmology", 2019)])
finding("perdida_vision_h", "perdida de la vision", "perdida de vision", "no ve por un ojo", "no veo por un ojo", "dejo de ver", "deje de ver", "ceguera subita")
finding("miopia", "miope", "miopia")
finding("trauma_ocular", "golpe en el ojo", "trauma ocular")

complaint("hipoacusia_subita", "Pérdida súbita de la audición", [MI],
  "perdida de la audicion|dejo de oir|deje de oir|no oye por un oido|no oigo por un oido|sordera subita|hipoacusia subita|se me tapo el oido|oido tapado",
  [d("Hipoacusia neurosensorial súbita", X, 4, "inicio_subito:2:Inicio súbito|tinnitus:1.5:Tinnitus|vertigo:1.5:Vértigo", "Se confunde con tapón de cera u otitis; el corticoide es útil si se inicia temprano.", "Weber y Rinne, otoscopia y audiometría urgente."),
   d("Tapón de cerumen", C, 4, "", "Causa conductiva más frecuente.", "Otoscopia."),
   d("Otitis media u otitis externa", C, 2.5, "otalgia:2.5:Otalgia|otorrea:2.5:Otorrea|fiebre:1:Fiebre", "Hipoacusia conductiva con dolor o secreción.", "Otoscopia."),
   d("ACV de territorio posterior", X, 2, "deficit_focal:3:Déficit neurológico|ataxia:3:Ataxia|vertigo:1:Vértigo", "La hipoacusia con vértigo puede ser infarto de la AICA.", "Examen neurológico y HINTS."),
   d("Schwannoma vestibular u ototoxicidad", X, 1.5, "tinnitus:1:Tinnitus", "Toda hipoacusia asimétrica requiere resonancia.", "Resonancia y revisión de medicamentos.")],
  [flag("Hipoacusia con signos neurológicos", "deficit_focal ataxia", "Posible ACV.", "Active la ruta de ACV.")],
  ["¿Fue de repente? ¿Hace cuántos días?", "¿Tiene vértigo, zumbido o dolor?", "¿Usa medicamentos ototóxicos?"],
  ["Haga otoscopia, Weber y Rinne. Si el oído se ve normal y el Weber lateraliza al oído sano, trate como neurosensorial súbita.", "Remita a otorrinolaringología en 24 a 72 horas y valore corticoide."],
  ["Otoscopia, Weber y Rinne"], [], ["Resonancia si se confirma neurosensorial"], ["Remita de forma prioritaria si la otoscopia es normal."], [],
  [src("Clinical practice guideline: sudden hearing loss", "American Academy of Otolaryngology", 2019)], gate="adult")
finding("tinnitus", "tinnitus", "zumbido", "pito en el oido", "acufenos")

# ---------------------------------------------------------------- Digestivo y general
finding("pirosis", "acidez", "agriera", "reflujo", "ardor en el estomago", "ardor en la boca del estomago", "pirosis", "llenura")
finding("vomito_cafe", "vomito en cuncho de cafe", "cuncho de cafe")
complaint("dispepsia", "Acidez, gastritis o ardor epigástrico", [MI, CG],
  "gastritis|acidez|agriera|reflujo|ardor en el estomago|ardor en la boca del estomago|dolor en la boca del estomago|indigestion|dispepsia|pirosis|llenura",
  [d("Dispepsia funcional o por Helicobacter pylori", C, 4, "pirosis:1.5:Ardor o llenura", "Es lo más frecuente sin signos de alarma.", "Prueba no invasiva de H. pylori en menores de 60 años sin alarma."),
   d("Enfermedad por reflujo gastroesofágico", C, 3.5, "pirosis:2:Pirosis o regurgitación", "Síntomas típicos que empeoran al acostarse.", "Prueba terapéutica con inhibidor de bomba."),
   d("Úlcera péptica", X, 3, "aines:2.5:Uso de AINE|melena:4:Melena|hematemesis:4:Hematemesis|vomito_cafe:4:Vómito en cuncho de café|tabaquismo:0.7:Tabaquismo", "Puede sangrar o perforarse.", "Endoscopia si hay alarma; suspender AINE."),
   d("Síndrome coronario agudo", X, 3, "edad_mayor_50:1.5:Mayor de 50 años|diaforesis:3:Diaforesis|disnea:2:Disnea|dolor_toracico:2.5:Dolor torácico|antecedente_diabetes:1.5:Diabetes|irradiacion_brazo:3:Irradiación", "El infarto inferior se presenta como «gastritis», sobre todo en mujeres, mayores y personas con diabetes.", "ECG en los primeros 10 minutos y troponina seriada."),
   d("Cólico biliar o pancreatitis", C, 2.5, "hipocondrio_derecho:2.5:Dolor en hipocondrio derecho|vomito:1:Vómito|dolor_banda:2.5:Dolor en banda|alcohol:1:Alcohol", "Dolor epigástrico intenso, posprandial o irradiado a la espalda.", "Ecografía, lipasa y función hepática."),
   d("Cáncer gástrico", X, 2, "perdida_peso:3:Pérdida de peso|disfagia:2.5:Disfagia|anemia:2:Anemia|edad_mayor_50:1:Edad|vomito_persistente:1.5:Vómito persistente", "Colombia tiene zonas de alta incidencia.", "Endoscopia digestiva alta.")],
  [flag("Epigastralgia con posible causa cardiaca", "diaforesis disnea dolor_toracico irradiacion_brazo", "Puede ser un infarto.", "Tome ECG en los primeros 10 minutos."),
   flag("Signos de alarma digestivos", "melena hematemesis vomito_cafe perdida_peso disfagia anemia", "Sangrado o sospecha de cáncer.", "Endoscopia prioritaria; si hay sangrado activo, manejo de urgencia.", "alta")],
  ["¿Se acompaña de sudor, falta de aire o dolor en el pecho o el brazo?", "¿Ha hecho deposición negra o vómito con sangre?", "¿Ha perdido peso o le cuesta tragar?", "¿Toma ibuprofeno, diclofenaco, naproxeno o aspirina?"],
  ["En mayor de 40 años, con diabetes o con síntomas atípicos, tome ECG antes de tratar como gastritis.", "Suspenda AINE si es posible.", "Sin alarma: prueba y tratamiento de H. pylori o inhibidor de bomba por tiempo limitado."],
  ["ECG", "Examen abdominal"], ["Hemograma", "Prueba de H. pylori", "Troponina si hay sospecha cardiaca", "Lipasa si el dolor es intenso"], ["Ecografía hepatobiliar si hay dolor tipo cólico"],
  ["Remita a endoscopia si hay alarma, si es mayor de 60 años con síntomas nuevos o si no responde."], [],
  [src("ACG and CAG clinical guideline: management of dyspepsia", "American College of Gastroenterology", 2017), src("Management of Helicobacter pylori infection: Maastricht VI/Florence consensus", "European Helicobacter and Microbiota Study Group", 2022)], gate="adult")

finding("no_gases", "no expulsa gases", "no elimina gases", "no pasa gases", "sin flatos")
finding("distension", "distension abdominal", "abdomen distendido", "barriga hinchada", "abdomen hinchado")
finding("sangre_en_heces", "sangre en las heces", "sangre al defecar", "sangre en la deposicion", "rectorragia", "hematoquecia")
complaint("estrenimiento_adulto", "Estreñimiento en adulto", [MI, CG],
  "estreñimiento|estreñido|estreñida|no hace deposicion|no ha hecho deposicion|no puede hacer del cuerpo|no he podido hacer del cuerpo|dificultad para defecar|constipacion",
  [d("Estreñimiento funcional", C, 4.5, "", "Es la causa más común sin signos de alarma.", "Historia, dieta y tacto rectal."),
   d("Obstrucción intestinal", X, 3, "no_gases:4:No elimina gases|distension:2.5:Distensión|vomito:2.5:Vómito|dolor_abdominal:1.5:Dolor abdominal|cirugia_reciente:1:Cirugía previa", "Ausencia de gases, distensión y vómito son obstrucción hasta demostrar lo contrario.", "Radiografía o TC de abdomen y valoración quirúrgica."),
   d("Cáncer colorrectal", X, 2.5, "sangre_en_heces:3:Sangre en heces|perdida_peso:2.5:Pérdida de peso|anemia:2.5:Anemia|edad_mayor_50:1.5:Edad", "El cambio reciente del hábito intestinal en mayor de 45-50 años requiere estudio.", "Colonoscopia."),
   d("Causa farmacológica o metabólica", C, 2.5, "opioides:3:Opioides|anticolinergicos:2.5:Anticolinérgicos|fatiga:0.7:Fatiga", "Opioides, hierro, anticolinérgicos, hipotiroidismo, hipercalcemia e hipopotasemia.", "Revisión de medicamentos, TSH, calcio y potasio."),
   d("Impactación fecal", C, 2, "anciano:2:Adulto mayor", "Puede manifestarse como diarrea por rebosamiento.", "Tacto rectal."),
   d("Cauda equina o causa neurológica", X, 1.5, "retencion_orina:3:Retención urinaria|debilidad_ascendente:3:Debilidad|nivel_sensitivo:3:Anestesia en silla", "Asociado a retención urinaria o debilidad es una urgencia.", "Resonancia urgente.")],
  [flag("Posible obstrucción intestinal", "no_gases distension vomito", "Estreñimiento con vómito, distensión o ausencia de gases.", "No dé laxantes; ayuno, líquidos, imagen y valoración quirúrgica."),
   flag("Alarma de cáncer colorrectal", "sangre_en_heces perdida_peso anemia", "Requiere estudio.", "Colonoscopia prioritaria.", "alta")],
  ["¿Elimina gases? ¿Tiene vómito o abdomen hinchado?", "¿Es un cambio reciente?", "¿Hay sangre, pérdida de peso o anemia?", "¿Toma opioides, hierro u otros medicamentos?"],
  ["Descarte obstrucción antes de indicar laxantes.", "Haga tacto rectal.", "Sin alarma: fibra, líquidos, actividad y polietilenglicol."],
  ["Examen abdominal, orificios herniarios y tacto rectal"], ["Hemograma, TSH, calcio y potasio según el caso"], ["Radiografía o TC si se sospecha obstrucción"],
  ["Remita si hay obstrucción, alarma o falta de respuesta."], [],
  [src("Clinical practice guideline: pharmacological management of chronic idiopathic constipation", "AGA / ACG", 2023)], gate="adult")

finding("disfagia_progresiva", "primero solidos y luego liquidos", "cada vez le cuesta mas tragar", "se le atora la comida", "se me atora la comida", "se atasca la comida")
finding("no_traga_saliva", "no puede tragar ni saliva", "no puedo tragar ni la saliva", "no pasa ni la saliva")
complaint("disfagia", "Dificultad para tragar", [MI, CG],
  "dificultad para tragar|disfagia|le cuesta tragar|me cuesta tragar|se le atora la comida|se me atora la comida|no puede tragar|no puedo tragar|se ahoga con la comida",
  [d("Cáncer de esófago o de unión gastroesofágica", X, 4, "disfagia_progresiva:2.5:Disfagia progresiva|perdida_peso:3:Pérdida de peso|edad_mayor_50:1.5:Edad|tabaquismo:1.5:Tabaquismo|alcohol:1:Alcohol", "La disfagia en adulto es un signo de alarma por sí misma.", "Endoscopia prioritaria, idealmente en 2 semanas."),
   d("Impactación alimentaria o cuerpo extraño", X, 2.5, "no_traga_saliva:5:No traga saliva|cuerpo_extrano:3:Cuerpo extraño|inicio_subito:1.5:Inicio súbito", "Si no maneja la saliva, la endoscopia es una emergencia.", "Endoscopia urgente."),
   d("Estenosis péptica o esofagitis", C, 3, "pirosis:2.5:Pirosis previa", "Disfagia para sólidos con historia de reflujo.", "Endoscopia con biopsias."),
   d("Acalasia, incluida la causada por enfermedad de Chagas", C, 2.5, "chagas_clinica:3:Zona o antecedente de Chagas|regurgitacion:2:Regurgitación", "Disfagia para sólidos y líquidos desde el inicio.", "Manometría, esofagograma y serología de Chagas."),
   d("Disfagia orofaríngea por ACV o enfermedad neuromuscular", X, 2.5, "deficit_focal:3.5:Déficit neurológico|ptosis_neurotoxica:2.5:Ptosis|disartria:2:Disartria|fatigabilidad:2:Fatigabilidad", "Tos o ahogo al iniciar la deglución, con riesgo de aspiración.", "Examen neurológico y prueba de deglución."),
   d("Esofagitis eosinofílica o infecciosa", C, 1.8, "inmunosupresion:2.5:Inmunosupresión|antecedente_asma:1.5:Atopia", "Atopia en joven o candidiasis en inmunosupresión.", "Endoscopia con biopsias.")],
  [flag("Obstrucción esofágica completa", "no_traga_saliva", "No maneja secreciones.", "Endoscopia de urgencia; riesgo de aspiración."),
   flag("Disfagia con alarma", "perdida_peso disfagia_progresiva", "Sospecha de cáncer.", "Endoscopia prioritaria.", "alta"),
   flag("Disfagia con signos neurológicos", "deficit_focal ptosis_neurotoxica disartria", "Posible ACV o enfermedad neuromuscular.", "Nada por boca y evaluación neurológica inmediata.")],
  ["¿Es con sólidos, líquidos o ambos?", "¿Ha empeorado? ¿Ha perdido peso?", "¿Se atora en el pecho o se ahoga al comenzar a tragar?", "¿Puede tragar la saliva?"],
  ["Si no traga saliva, trate como emergencia.", "Si hay signos neurológicos, deje sin vía oral.", "Solicite endoscopia prioritaria en todo adulto con disfagia."],
  ["Examen de cavidad oral, cuello y neurológico"], ["Hemograma y albúmina"], ["Esofagograma si se sospecha acalasia o divertículo"], ["Remita a endoscopia de forma prioritaria."], [],
  [src("Suspected cancer: recognition and referral (NG12)", "NICE", 2015)], gate="adult")
finding("regurgitacion", "regurgita", "regurgitacion", "devuelve la comida")

finding("cansancio", "cansancio", "cansado", "cansada", "fatiga", "agotamiento", "sin energia", "decaimiento")
finding("intolerancia_frio", "siente mucho frio", "intolerancia al frio", "piel seca")
finding("ronca", "ronca", "ronquidos", "se queda sin respirar dormido", "somnolencia diurna", "apnea del sueño")
finding("adenopatia", "ganglios", "ganglio inflamado", "bola en el cuello", "bolita en el cuello", "adenopatia", "masa en el cuello", "bola en la axila")
finding("adenopatia_alarma", "ganglio duro", "bola dura", "ganglio que crece", "bola que crece", "supraclavicular", "ganglio fijo", "masa dura")
complaint("fatiga_perdida_peso", "Cansancio o pérdida de peso", [MI],
  "cansancio|cansado todo el tiempo|cansada todo el tiempo|fatiga|agotamiento|sin energia|decaimiento|perdida de peso|bajo de peso|he bajado de peso|ha bajado de peso|esta perdiendo peso|adelgazamiento",
  [d("Anemia o ferropenia", C, 3.5, "palidez:2.5:Palidez|menorragia:2.5:Menstruación abundante|melena:2.5:Melena|cansancio:0.7:Cansancio", "En hombre o mujer posmenopáusica, la ferropenia obliga a buscar sangrado digestivo.", "Hemograma y ferritina."),
   d("Cáncer oculto o hematológico", X, 3, "perdida_peso:3:Pérdida de peso|adenopatia:2.5:Adenopatías|sudoracion_nocturna:2:Sudoración nocturna|edad_mayor_50:1:Edad|fiebre:1:Fiebre|tabaquismo:1:Tabaquismo", "Pérdida mayor del 5 % en 6-12 meses sin intención requiere estudio.", "Hemograma, LDH, calcio, función hepática, radiografía de tórax y tamización según edad."),
   d("Diabetes", X, 2.8, "polidipsia:3:Polidipsia|poliuria:3:Poliuria|hiperglucemia:3.5:Hiperglucemia|perdida_peso:1.5:Pérdida de peso", "Se detecta con una glucometría.", "Glucometría y HbA1c."),
   d("Enfermedad tiroidea", C, 2.8, "intolerancia_frio:2.5:Intolerancia al frío o piel seca|palpitaciones:1.5:Palpitaciones|estrenimiento:1:Estreñimiento|temblor:1.5:Temblor", "Hipotiroidismo con cansancio; hipertiroidismo con pérdida de peso.", "TSH."),
   d("Tuberculosis o infección por VIH", X, 2.5, "tos_cronica:3:Tos de más de 2 semanas|sudoracion_nocturna:2.5:Sudoración nocturna|fiebre:1.5:Fiebre|perdida_peso:1.5:Pérdida de peso|hemoptisis:2.5:Hemoptisis", "Frecuentes en la región y curables o tratables.", "Prueba molecular de esputo, radiografía y prueba de VIH."),
   d("Depresión", C, 2.5, "animo_bajo:3.5:Ánimo bajo o anhedonia|insomnio:1.5:Insomnio", "Es diagnóstico positivo, no de exclusión.", "PHQ-9 y pregunta sobre ideas suicidas."),
   d("Apnea del sueño", C, 2, "ronca:4:Ronquido o somnolencia|obesidad:1.5:Obesidad", "Somnolencia diurna, ronquido e hipertensión.", "STOP-BANG y polisomnografía."),
   d("Insuficiencia cardiaca, renal, hepática o suprarrenal", X, 2, "edema:2.5:Edema|disnea:2:Disnea|hiperpigmentacion:3:Hiperpigmentación|hipotension:2:Hipotensión", "Fatiga con edema, disnea, hipotensión o hiperpigmentación.", "Creatinina, sodio, potasio, función hepática y ECG.")],
  [flag("Pérdida de peso con alarma", "perdida_peso adenopatia sudoracion_nocturna", "Puede ser cáncer, tuberculosis o VIH.", "Estudio dirigido prioritario.", "alta"),
   flag("Ideas de muerte", "ideacion_suicida", "Riesgo suicida.", "Valoración por salud mental hoy.")],
  ["¿Cuántos kilos ha perdido y en cuánto tiempo? ¿Fue intencional?", "¿Tiene fiebre, sudor nocturno, tos o ganglios?", "¿Tiene mucha sed u orina mucho?", "¿Cómo está el ánimo y el sueño? ¿Ronca?", "¿Tiene sangrado digestivo o menstrual abundante?"],
  ["Confirme la pérdida con pesos previos.", "Mida glucometría y signos vitales.", "Haga examen completo: ganglios, tiroides, mamas, abdomen y piel."],
  ["Glucometría", "Examen físico completo con ganglios"], ["Hemograma, ferritina, TSH, HbA1c, creatinina, electrolitos, calcio y función hepática", "Prueba de VIH"], ["Radiografía de tórax si hay pérdida de peso, tos o tabaquismo"],
  ["Remita si hay alarma, anemia ferropénica sin causa o adenopatía sospechosa."], [],
  [src("Suspected cancer: recognition and referral (NG12)", "NICE", 2015)], gate="adult")
finding("menorragia", "menstruacion abundante", "regla abundante", "mucho sangrado en la regla")
finding("hiperpigmentacion", "hiperpigmentacion", "piel oscura en pliegues")
finding("obesidad", "obesidad", "obeso", "obesa")

complaint("adenopatias", "Ganglios o masa en el cuello", [MI, PED, CG],
  "ganglios inflamados|ganglio inflamado|ganglios en el cuello|bola en el cuello|bolita en el cuello|masa en el cuello|adenopatia|adenopatias|bola en la axila|bola en la ingle",
  [d("Adenopatía reactiva o infecciosa", C, 4.5, "odinofagia:2:Odinofagia|fiebre:1:Fiebre|dolor_local:0.5:Dolorosa|nino:1:Niño", "Móvil, dolorosa, menor de 2 cm y con foco cercano.", "Buscar foco y controlar en 2-4 semanas."),
   d("Linfoma o leucemia", X, 3, "adenopatia_alarma:3:Dura, fija o en crecimiento|sudoracion_nocturna:2.5:Sudoración nocturna|perdida_peso:2.5:Pérdida de peso|equimosis:2:Equimosis|palidez:1.5:Palidez", "Adenopatía persistente o generalizada con síntomas B.", "Hemograma con frotis, LDH y biopsia escisional."),
   d("Metástasis de cabeza y cuello, tiroides, mama o abdomen", X, 2.5, "adenopatia_alarma:3:Dura, fija o supraclavicular|edad_mayor_50:2:Edad|tabaquismo:2:Tabaquismo|disfagia:2:Disfagia|disfonia:2:Disfonía", "La supraclavicular es maligna con alta frecuencia.", "Ecografía, aspiración con aguja fina y examen otorrinolaringológico."),
   d("Tuberculosis ganglionar", X, 2.5, "sudoracion_nocturna:1.5:Sudoración nocturna|tos_cronica:2:Tos crónica|perdida_peso:1:Pérdida de peso|vih:2:VIH", "Masa cervical indolora crónica, a veces con fístula.", "Aspiración o biopsia con prueba molecular."),
   d("Mononucleosis, VIH agudo, toxoplasmosis o arañazo de gato", C, 2, "odinofagia:1.5:Odinofagia|erupcion:1.5:Erupción|cansancio:1:Fatiga", "Cuadro generalizado en joven.", "Prueba de VIH, hemograma y serologías."),
   d("Quiste congénito o nódulo tiroideo", C, 1.5, "nodulo_tiroideo:3:Nódulo tiroideo", "Masa de línea media o lateral que no es ganglio.", "Ecografía de cuello.")],
  [flag("Adenopatía sospechosa de malignidad", "adenopatia_alarma perdida_peso sudoracion_nocturna", "Dura, fija, supraclavicular, en crecimiento o con síntomas B.", "Ecografía y biopsia prioritarias. No dé corticoides antes del diagnóstico.", "alta")],
  ["¿Hace cuánto está y ha crecido?", "¿Duele? ¿Es móvil o fija?", "¿Hay fiebre, sudor nocturno o pérdida de peso?", "¿Tiene gatos, tos crónica o factores de riesgo para VIH?"],
  ["Examine todas las cadenas ganglionares, bazo, garganta, piel y mamas.", "Si persiste más de 4 semanas, mide más de 2 cm o tiene alarma, estudie con biopsia.", "No use corticoides empíricos."],
  ["Medir y describir los ganglios"], ["Hemograma con frotis, LDH y prueba de VIH"], ["Ecografía de cuello y radiografía de tórax"], ["Remita si hay alarma o persiste más de 4 semanas."], [],
  [src("Suspected cancer: recognition and referral (NG12)", "NICE", 2015)])
finding("disfonia", "disfonia", "ronquera", "voz ronca")

# ---------------------------------------------------------------- Osteomuscular
finding("trauma_articular", "se torcio", "me torci", "se doblo", "golpe en la rodilla", "golpe en el hombro")
finding("articulacion_caliente", "articulacion caliente", "rodilla caliente", "rodilla roja", "rodilla hinchada y roja", "articulacion roja", "dedo gordo rojo", "dedo gordo hinchado")
finding("podagra", "dedo gordo", "gota", "acido urico alto")
complaint("dolor_rodilla_hombro", "Dolor de rodilla, hombro u otra articulación", [MI, CG],
  "dolor de rodilla|dolor en la rodilla|me duele la rodilla|le duele la rodilla|rodilla hinchada|dolor de hombro|dolor en el hombro|me duele el hombro|dolor en el dedo gordo|dolor de cadera|dolor de tobillo|gota",
  [d("Artrosis o tendinopatía", C, 4, "edad_mayor_50:1.5:Edad|dolor_al_mover:1:Dolor mecánico", "Dolor mecánico de inicio gradual, sin signos inflamatorios.", "Examen dirigido; radiografía si cambia la conducta.", "fiebre:2:Hay fiebre|articulacion_caliente:1.5:Articulación caliente"),
   d("Artritis séptica", X, 3.5, "fiebre:3:Fiebre|articulacion_caliente:3:Articulación caliente|antecedente_diabetes:1.5:Diabetes|inmunosupresion:1.5:Inmunosupresión", "Una articulación caliente y aguda es séptica hasta aspirarla; destruye el cartílago en días.", "Artrocentesis con células, Gram, cultivo y cristales antes del antibiótico."),
   d("Gota o pseudogota", C, 3, "podagra:3.5:Podagra o ácido úrico alto|articulacion_caliente:2:Articulación caliente|alcohol:1:Alcohol", "Ataque monoarticular muy doloroso. El ácido úrico puede ser normal durante el ataque.", "Cristales en líquido sinovial."),
   d("Fractura, lesión ligamentaria o meniscal", C, 2.5, "trauma_articular:3:Trauma o torsión|trauma:2.5:Trauma|deformidad:3:Deformidad", "Use las reglas de Ottawa para decidir la radiografía.", "Radiografía según Ottawa; estado neurovascular."),
   d("Dolor referido: infarto, abdomen, columna o cadera", X, 2, "disnea:2:Disnea|diaforesis:2.5:Diaforesis|dolor_toracico:3:Dolor torácico|dolor_abdominal:2:Dolor abdominal", "El dolor de hombro puede ser cardiaco, biliar, esplénico o por embarazo ectópico roto.", "ECG si hay síntomas asociados."),
   d("Artritis inflamatoria", C, 1.8, "rigidez_matutina:3:Rigidez matutina|erupcion:1:Erupción", "Rigidez matutina de más de 30-60 minutos o varias articulaciones.", "Factor reumatoide, anti-CCP, VSG y PCR.")],
  [flag("Posible artritis séptica", "articulacion_caliente fiebre", "Articulación caliente o fiebre con dolor articular.", "Artrocentesis urgente antes del antibiótico y valoración por ortopedia."),
   flag("Dolor de hombro con síntomas torácicos o abdominales", "dolor_toracico disnea diaforesis", "Puede ser dolor referido cardiaco o abdominal.", "ECG inmediato.")],
  ["¿Hubo trauma?", "¿Está caliente, roja o hinchada? ¿Hay fiebre?", "¿Puede apoyar o mover la articulación?", "¿Le había pasado antes? ¿Tiene gota?"],
  ["Si está caliente e hinchada, punce antes de tratar como gota.", "Aplique las reglas de Ottawa si hubo trauma.", "Dolor mecánico: ejercicio, analgesia tópica u oral según riesgo renal, gástrico y cardiovascular."],
  ["Examen de la articulación y de las vecinas"], ["Líquido sinovial: células, Gram, cultivo y cristales", "Hemograma y PCR"], ["Radiografía si hay trauma o sospecha estructural"],
  ["Remita de urgencia si sospecha artritis séptica, fractura o compromiso neurovascular."], [],
  [src("Guideline for the management of gout", "American College of Rheumatology", 2020), src("Osteoarthritis in over 16s (NG226)", "NICE", 2022)], gate="adult")
finding("rigidez_matutina", "rigidez matutina", "rigidez en la mañana", "amanece tieso", "amanece tiesa")

complaint("dolor_cuello", "Dolor de cuello", [MI, CG],
  "dolor de cuello|dolor en el cuello|me duele el cuello|le duele el cuello|torticolis|dolor cervical|cervicalgia",
  [d("Cervicalgia mecánica o tortícolis", C, 4.5, "dolor_al_mover:1:Dolor con el movimiento", "Dolor muscular sin déficit ni fiebre.", "Examen clínico."),
   d("Meningitis", X, 2.5, "fiebre:2.5:Fiebre|rigidez_nuca:3.5:Rigidez de nuca|cefalea:1.5:Cefalea|alteracion_conciencia:3:Alteración de conciencia", "Cuello rígido con fiebre o cefalea.", "Antibiótico sin demora y punción lumbar."),
   d("Disección arterial cervical", X, 2.5, "cefalea:1.5:Cefalea|deficit_focal:3.5:Déficit focal|vertigo:1.5:Vértigo|trauma:1:Trauma o manipulación|ptosis_neurotoxica:2:Síndrome de Horner", "Dolor cervical nuevo con cefalea o síntomas neurológicos en persona joven.", "Angio-TC de cuello."),
   d("Radiculopatía o mielopatía cervical", X, 2.5, "parestesias:2:Parestesias|debilidad_ascendente:2.5:Debilidad|retencion_orina:2.5:Esfínteres", "La torpeza de manos y la marcha inestable orientan a mielopatía.", "Resonancia cervical."),
   d("Absceso profundo de cuello o epidural", X, 2, "fiebre:2.5:Fiebre|odinofagia:1.5:Odinofagia|trismus:3:Trismus|bulbar:1.5:Disfagia", "Fiebre, disfagia, trismus o babeo.", "TC con contraste y vigilancia de vía aérea."),
   d("Fractura cervical", X, 2, "trauma:3.5:Trauma|caida_reciente:2:Caída", "Aplique la regla canadiense o NEXUS.", "TC cervical si no cumple criterios de bajo riesgo."),
   d("Síndrome coronario agudo", X, 1.5, "dolor_toracico:3:Dolor torácico|diaforesis:3:Diaforesis|disnea:2:Disnea", "Dolor irradiado a cuello o mandíbula.", "ECG.")],
  [flag("Dolor de cuello con fiebre o rigidez", "fiebre rigidez_nuca", "Posible meningitis o absceso.", "Evaluación urgente."),
   flag("Dolor de cuello con signos neurológicos", "deficit_focal ptosis_neurotoxica debilidad_ascendente", "Posible disección o compresión medular.", "Imagen urgente.")],
  ["¿Hubo trauma o manipulación?", "¿Hay fiebre, dolor de cabeza o rigidez?", "¿Hay hormigueo, debilidad o torpeza de las manos?", "¿Se corre a la mandíbula, el pecho o el brazo?"],
  ["Si hubo trauma, inmovilice y aplique NEXUS o la regla canadiense.", "Examine fuerza, reflejos, marcha y pupilas.", "Sin alarma: movilidad temprana y analgesia."],
  ["Examen neurológico"], [], ["TC cervical en trauma con riesgo; angio-TC si se sospecha disección"], ["Remita si hay fiebre, déficit, trauma de riesgo o dolor progresivo."], [],
  [src("Canadian C-Spine Rule", "Stiell y cols., JAMA", 2001)], gate="adult")

# ---------------------------------------------------------------- Exposición y violencia
complaint("violencia_sexual", "Violencia sexual", [MI, GO, PED],
  "violencia sexual|abuso sexual|violacion|la violaron|me violaron|lo violaron|fue violada|agresion sexual|acceso carnal violento",
  [d("Víctima de violencia sexual: atención integral urgente", X, 7, "", "Es una urgencia médica aunque no haya lesiones visibles y sin exigir denuncia previa.", "Ruta de atención integral, consentimiento y cadena de custodia."),
   d("Riesgo de VIH, hepatitis B y otras ITS", X, 5, "", "La profilaxis contra el VIH se inicia lo antes posible y dentro de las primeras 72 horas.", "Pruebas basales de VIH, sífilis y hepatitis B; no retrase la profilaxis."),
   d("Riesgo de embarazo", X, 4.5, "mujer:1:Mujer", "La anticoncepción de emergencia es más eficaz cuanto antes se use.", "Prueba de embarazo y anticoncepción de emergencia."),
   d("Lesiones físicas asociadas", X, 3.5, "sangrado_vaginal:2:Sangrado|trauma:2:Trauma|alteracion_conciencia:2:Alteración de conciencia", "Incluye trauma genital, estrangulación y sumisión química.", "Examen con acompañamiento y consentimiento; tóxicos si hay sospecha."),
   d("Reacción aguda a estrés o riesgo suicida", X, 3, "ideacion_suicida:4:Ideas suicidas|ansiedad:1.5:Ansiedad", "Requiere apoyo psicológico inmediato y seguimiento.", "Valoración por salud mental.")],
  [flag("Violencia sexual: urgencia médica", "violencia_sexual_h", "El tiempo define la eficacia de la profilaxis.", "Active la ruta de atención integral ahora e inicie profilaxis de VIH si han pasado menos de 72 horas.")],
  ["¿Está en un lugar seguro ahora?", "¿Hace cuántas horas ocurrió?", "¿Hay sangrado, dolor o hubo estrangulación?", "¿Quiere que alguien la o lo acompañe?"],
  ["Atienda en privado, crea en el relato, pida consentimiento en cada paso y no obligue a repetir la historia.", "No exija denuncia para atender.", "Inicie profilaxis de VIH y otras ITS, vacuna de hepatitis B y anticoncepción de emergencia según el tiempo transcurrido y el riesgo.", "Conserve las evidencias con cadena de custodia.", "Si es menor de edad, active la protección: es de notificación obligatoria."],
  ["Examen físico con consentimiento y registro de lesiones"], ["VIH, sífilis, hepatitis B y prueba de embarazo"], [],
  ["Remita si no hay profilaxis, si hay lesiones graves o si no hay valoración en salud mental."],
  ["En primer nivel, dé la primera dosis de profilaxis antes de remitir."],
  [src("Resolución 459 de 2012: protocolo de atención integral en salud para víctimas de violencia sexual (confirmar si ya fue reemplazada)", "Ministerio de Salud y Protección Social de Colombia", 2012, "https://normograma.supersalud.gov.co/compilacion/docs/resolucion_minsaludps_0459_2012.htm")])
finding("violencia_sexual_h", "violencia sexual", "abuso sexual", "violacion", "la violaron", "me violaron", "lo violaron", "fue violada", "agresion sexual", "acceso carnal violento")

finding("corriente_alta", "alta tension", "alto voltaje", "cable de alta", "rayo", "lo alcanzo un rayo")
complaint("lesion_electrica", "Descarga eléctrica o rayo", [MI, CG, PED],
  "descarga electrica|se electrocuto|electrocucion|choque electrico|lo cogio la corriente|me cogio la corriente|corrientazo|lo alcanzo un rayo|fulguracion",
  [d("Arritmia o lesión miocárdica", X, 4, "palpitaciones:2:Palpitaciones|sincope:3:Síncope|dolor_toracico:2.5:Dolor torácico|corriente_alta:2:Alto voltaje o rayo", "La fibrilación ventricular es la causa de muerte inmediata.", "ECG a todos; monitoreo si hay síncope, ECG anormal o alto voltaje."),
   d("Rabdomiólisis y lesión renal", X, 3, "orina_oscura:3.5:Orina oscura|corriente_alta:2.5:Alto voltaje|mialgias:1.5:Mialgias", "La lesión profunda es mayor que la quemadura visible.", "CK, potasio, creatinina y uroanálisis."),
   d("Síndrome compartimental", X, 2.5, "sindrome_compartimental:4:Dolor desproporcionado o tensión|corriente_alta:1.5:Alto voltaje", "El dolor al estiramiento pasivo es el signo más temprano.", "Examen seriado y fasciotomía si se confirma."),
   d("Trauma asociado por caída o contracción", X, 2.5, "caida_reciente:3:Caída|trauma:2:Trauma|alteracion_conciencia:2:Alteración de conciencia", "Incluye fracturas vertebrales y luxación posterior de hombro.", "Evaluación de trauma e inmovilización."),
   d("Exposición de bajo voltaje sin complicaciones", C, 3, "", "Asintomático, ECG normal y bajo voltaje: baja probabilidad de complicaciones tardías.", "ECG y examen de piel.", "corriente_alta:3:Alto voltaje|sincope:3:Síncope")],
  [flag("Lesión eléctrica de alto riesgo", "corriente_alta sincope dolor_toracico alteracion_conciencia orina_oscura", "Alto voltaje, síncope o lesión profunda.", "Monitoreo cardiaco, líquidos y remisión a centro de quemados.")],
  ["¿Voltaje casero o alta tensión?", "¿Perdió el conocimiento o se cayó?", "¿La orina está oscura?", "¿Está embarazada?"],
  ["Asegure que la fuente esté desconectada.", "Tome ECG a todos.", "En alto voltaje, trate como politrauma, con líquidos guiados por diuresis."],
  ["ECG", "Examen de puntos de entrada y salida, pulsos y compartimentos"], ["CK, potasio, creatinina y uroanálisis", "Troponina si hay ECG anormal"], ["Imágenes según trauma"],
  ["Remita si hay alto voltaje, síncope, ECG anormal, embarazo o quemadura profunda."], [],
  [src("Practice guidelines for the management of electrical injuries", "American Burn Association", 2006)])

finding("sumersion_grave", "inconsciente en el agua", "sin respirar", "necesito reanimacion", "le hicieron reanimacion", "espuma por la boca")
complaint("ahogamiento", "Ahogamiento o inmersión", [MI, PED],
  "ahogamiento|casi se ahoga|se estaba ahogando en la piscina|se ahogo en la piscina|se hundio en el agua|inmersion|lo sacaron del agua|la sacaron del agua",
  [d("Ahogamiento con lesión pulmonar hipóxica", X, 5, "disnea:2:Disnea|hipoxia:3:Hipoxemia|tos:1:Tos|crepitantes:2:Crepitantes|sumersion_grave:3:Pérdida de conciencia o reanimación", "La hipoxia es el problema central. Puede empeorar en las primeras 6-8 horas.", "SpO2 continua, gases y radiografía si hay síntomas."),
   d("Lesión cerebral hipóxica", X, 3, "alteracion_conciencia:4:Alteración de conciencia|convulsion:3:Convulsión|sumersion_grave:2.5:Reanimación", "Depende del tiempo de sumersión y de la reanimación temprana.", "Glasgow seriado."),
   d("Evento que causó el ahogamiento", X, 2.5, "convulsion:2:Convulsión|sincope:2:Síncope|alcohol:2:Alcohol|dolor_toracico:2:Dolor torácico", "Crisis epiléptica, arritmia, QT largo, alcohol o hipoglucemia.", "ECG, glucometría y alcoholemia."),
   d("Trauma cervical por clavado", X, 2, "trauma:2.5:Trauma|debilidad_ascendente:3:Déficit motor", "Sospéchelo solo si hubo clavado, trauma o signos.", "Inmovilización e imagen cervical."),
   d("Hipotermia", X, 1.5, "hipotermia:4:Temperatura baja", "Prolonga la reanimación y puede proteger el cerebro.", "Temperatura central.")],
  [flag("Ahogamiento con síntomas", "disnea hipoxia alteracion_conciencia sumersion_grave crepitantes", "Riesgo de deterioro.", "Oxígeno, ventilación si se requiere y hospitalización con vigilancia.")],
  ["¿Cuánto tiempo estuvo sumergido?", "¿Perdió el conocimiento o necesitó reanimación?", "¿Hubo clavado o trauma?", "¿Convulsionó, bebió alcohol o tuvo dolor en el pecho antes?"],
  ["Si no respira, inicie con ventilaciones de rescate.", "No haga maniobras para sacar agua del abdomen o los pulmones.", "Observe al menos 6-8 horas a quien tuvo síntomas. El alta requiere SpO2, examen y conciencia normales."],
  ["SpO2 continua, auscultación y Glasgow", "ECG y glucometría"], ["Gases arteriales si hay síntomas"], ["Radiografía de tórax si hay síntomas"], ["Remita si hay cualquier síntoma respiratorio o neurológico."], [],
  [src("Wilderness Medical Society clinical practice guidelines for the treatment and prevention of drowning", "Wilderness Medical Society", 2019)])
finding("hipotermia", "hipotermia", "temperatura baja", "muy frio al tacto")

# ---------------------------------------------------------------- Pediatría
finding("pila_boton", "pila", "bateria", "pila de boton", "pila boton", "bateria de reloj")
finding("iman", "iman", "imanes", "bolitas magneticas")
finding("atragantamiento_h", "se atraganto", "se atoro", "episodio de tos subita", "se puso morado")
complaint("cuerpo_extrano_ingerido", "Ingestión o aspiración de cuerpo extraño", [PED],
  "se trago una moneda|se trago una pila|se trago un iman|se trago|trago una moneda|trago una pila|ingestion de cuerpo extraño|cuerpo extraño|se atraganto|se atoro con|se metio algo a la boca",
  [d("Cuerpo extraño en esófago", X, 5, "sialorrea:3:Sialorrea|vomito:1.5:Vómito|bulbar:2:Disfagia", "Las monedas suelen quedar en el esófago proximal; pueden no dar síntomas.", "Radiografía de cuello, tórax y abdomen en dos proyecciones."),
   d("Pila de botón en esófago", X, 4, "pila_boton:6:Posible pila|hematemesis:3:Hematemesis|sialorrea:1.5:Sialorrea", "Causa necrosis en unas 2 horas y puede fistulizar a la aorta días después. En la radiografía se ve doble halo.", "Radiografía inmediata y endoscopia en menos de 2 horas."),
   d("Aspiración a la vía aérea", X, 4, "atragantamiento_h:3:Episodio de atragantamiento|tos:2:Tos|sibilancias:2.5:Sibilancias|disnea:3:Dificultad respiratoria|estridor:3:Estridor", "La radiografía normal no la descarta. Una historia de atragantamiento presenciado obliga a considerar broncoscopia.", "Radiografía en inspiración y espiración; broncoscopia si persiste la sospecha."),
   d("Imanes múltiples", X, 2.5, "iman:6:Imanes|dolor_abdominal:1.5:Dolor abdominal|vomito:1:Vómito", "Dos o más imanes perforan el intestino al atraerse entre asas.", "Radiografía y gastroenterología o cirugía urgentes."),
   d("Cuerpo extraño gástrico o intestinal de bajo riesgo", C, 3.5, "", "Los objetos romos que pasan al estómago suelen eliminarse solos.", "Control clínico y radiográfico.", "pila_boton:3:Posible pila|iman:3:Imanes")],
  [flag("Posible pila de botón o imanes", "pila_boton iman", "Lesión grave en pocas horas.", "Radiografía inmediata y remisión urgente para endoscopia. No induzca el vómito."),
   flag("Compromiso de vía aérea o esófago", "disnea estridor sialorrea hematemesis", "Obstrucción o complicación.", "Vía aérea primero; endoscopia o broncoscopia urgente.")],
  ["¿Qué se tragó y a qué hora? ¿Puede ser una pila o un imán?", "¿Tuvo tos súbita, ahogo o se puso morado?", "¿Babea, vomita o no quiere comer?", "¿Falta alguna pila de un juguete o control?"],
  ["Trate toda moneda como posible pila hasta ver la radiografía.", "No induzca el vómito ni haga barrido digital a ciegas.", "Si sospecha pila de botón en mayor de 1 año, con ingestión de menos de 12 horas, considere miel o sucralfato mientras traslada, sin retrasar la endoscopia.", "Si se ahoga y no puede toser ni llorar, haga maniobras de desobstrucción según la edad."],
  ["SpO2, auscultación y examen de orofaringe"], [], ["Radiografía de cuello, tórax y abdomen, frontal y lateral"],
  ["Remita de inmediato si es pila, imanes, objeto cortante, está en esófago o hay síntomas."], ["En primer nivel sin radiología: remita de inmediato."],
  [src("Diagnosis, management, and prevention of button battery ingestion in childhood: position paper", "ESPGHAN", 2021, "https://pmc.ncbi.nlm.nih.gov/articles/PMC8486471/")])

finding("llanto_inconsolable_h", "llanto inconsolable", "no para de llorar", "llora sin parar", "llora mucho", "irritable")
finding("hernia_ingle", "bola en la ingle", "masa en la ingle", "hernia inguinal")
finding("moretones_lactante", "moretones", "morados", "equimosis", "hematomas")
finding("piernas_encoge", "encoge las piernas", "dolor intermitente", "gelatina de grosella", "heces con sangre")
complaint("llanto_lactante", "Llanto inconsolable del lactante", [PED],
  "llanto inconsolable|no para de llorar|llora sin parar|llora mucho|llanto persistente|colicos del bebe|colico del lactante",
  [d("Cólico del lactante", C, 4, "", "Menor de 5 meses, sano, que gana peso y tiene examen normal. Es un diagnóstico de exclusión.", "Examen completo del bebé desnudo.", "fiebre:4:Fiebre|vomito:2:Vómito|moretones_lactante:4:Equimosis|letargo:4:Letargo"),
   d("Infección grave (sepsis, meningitis, infección urinaria)", X, 3.5, "fiebre:3.5:Fiebre|letargo:3:Letargo|rechazo_alimento:2.5:Rechazo del alimento", "El llanto puede ser el único signo.", "Uroanálisis; estudio de sepsis según edad."),
   d("Invaginación intestinal", X, 3, "piernas_encoge:3:Episodios intermitentes o sangre en heces|vomito:2:Vómito|letargo:2:Letargo", "Entre 3 meses y 3 años, con crisis intermitentes. La sangre en heces es tardía.", "Ecografía abdominal."),
   d("Hernia incarcerada o torsión testicular", X, 2.5, "hernia_ingle:4:Masa inguinal|vomito:1.5:Vómito|dolor_escrotal:3:Escroto doloroso", "Se diagnostica al quitar el pañal.", "Examen inguinal y genital."),
   d("Maltrato o fractura oculta", X, 2.5, "moretones_lactante:4:Equimosis en lactante|fractura:3:Fractura|convulsion:2:Convulsión", "Cualquier equimosis en un lactante que no se desplaza es sospechosa.", "Serie ósea y protección infantil."),
   d("Causa local: torniquete por cabello, otitis, abrasión corneal, dermatitis", C, 2.5, "otalgia:2:Otalgia|otorrea:2:Otorrea", "Revise dedos, pene, oídos, ojos y piel.", "Examen de cabeza a pies."),
   d("Reflujo o alergia a proteína de leche de vaca", C, 2, "sangre_heces:2:Sangre en heces|eccema:2:Eccema", "Con regurgitación, eccema o sangre en heces.", "Prueba de exclusión supervisada.")],
  [flag("Llanto con signos de enfermedad grave", "fiebre letargo rechazo_alimento convulsion piernas_encoge", "No es cólico.", "Evaluación hospitalaria."),
   flag("Sospecha de maltrato", "moretones_lactante fractura", "Lesiones en lactante no móvil.", "Hospitalice, notifique y proteja al niño.")],
  ["¿Edad exacta y cuánto llora al día?", "¿Tiene fiebre, vómito, sangre en heces o rechaza el alimento?", "¿Es por episodios con palidez o encoge las piernas?", "¿Cómo están los cuidadores? ¿Alguien ha sacudido al bebé?"],
  ["Desvista al bebé por completo: revise dedos, genitales, ingles, oídos, ojos y piel.", "Tome temperatura rectal y peso.", "Explique a la familia que nunca se debe sacudir al bebé."],
  ["Examen de cabeza a pies sin pañal", "Peso y temperatura"], ["Uroanálisis si hay fiebre o llanto sin causa en menor de 3 meses"], ["Ecografía abdominal si las crisis son intermitentes"],
  ["Remita si hay cualquier signo de alarma o si el llanto no cede y no tiene causa clara."], [],
  [src("Colic - infantile (Clinical Knowledge Summary)", "NICE CKS", 2022)])
finding("rechazo_alimento", "no quiere comer", "rechaza el seno", "rechaza el alimento", "no quiere el tetero", "no come")
finding("eccema", "eccema", "dermatitis atopica")

# ---------------------------------------------------------------- Piel y otros
finding("mucosas_afectadas", "ampollas en la boca", "llagas en la boca", "lesiones en la boca y ojos", "se le pela la piel", "se me pela la piel")
finding("medicamento_nuevo", "empezo un medicamento", "medicamento nuevo", "despues de tomar antibiotico", "alopurinol", "carbamazepina", "lamotrigina", "trimetoprim")
finding("dermatomal", "culebrilla", "en banda de un solo lado", "un solo lado del torax con ampollas", "herpes zoster")
complaint("lesion_piel", "Lesiones de piel, ampollas o rasquiña", [MI],
  "rasquiña|picazon|piquiña|prurito|ronchas|urticaria|ampollas en la piel|culebrilla|herpes zoster|se le pela la piel|se me pela la piel|lunar que cambio|lunar que crecio|sarna|hongos en la piel",
  [d("Dermatitis, urticaria o micosis", C, 4, "ronchas:2:Habones|prurito:1.5:Prurito", "Son las causas más frecuentes.", "Examen de piel; KOH si se sospecha micosis."),
   d("Escabiosis", C, 3, "prurito_nocturno:3.5:Prurito nocturno o familiares afectados|prurito:0.7:Prurito", "Prurito nocturno, contactos afectados y surcos en manos, axilas o genitales.", "Dermatoscopia o raspado."),
   d("Herpes zóster", C, 2.8, "dermatomal:4.5:Distribución en dermatoma|ampollas:1.5:Vesículas|dolor_intenso:1:Dolor", "Vesículas dolorosas unilaterales. El compromiso de nariz u ojo es urgente.", "Diagnóstico clínico; antiviral antes de 72 horas."),
   d("Síndrome de Stevens-Johnson / necrólisis epidérmica tóxica", X, 2.5, "mucosas_afectadas:4.5:Compromiso de mucosas o desprendimiento|medicamento_nuevo:2.5:Medicamento nuevo|fiebre:1.5:Fiebre|ampollas:1:Ampollas", "Dolor de piel, mucosas y ampollas 1-4 semanas después de un fármaco.", "Suspender el fármaco y hospitalizar."),
   d("Anafilaxia", X, 2.3, "urticaria:1:Urticaria|disnea:4:Disnea|hipotension:4:Hipotensión|vomito:1:Vómito|sibilancias:3:Sibilancias", "Urticaria con compromiso respiratorio, circulatorio o digestivo.", "Adrenalina intramuscular."),
   d("Melanoma u otro cáncer de piel", X, 1.5, "lunar_cambiante:5:Lunar cambiante", "Asimetría, bordes, color, diámetro y evolución.", "Dermatoscopia y biopsia escisional."),
   d("Prurito por colestasis, falla renal o linfoma", X, 1.5, "ictericia:3.5:Ictericia|perdida_peso:2:Pérdida de peso", "Prurito generalizado sin lesiones primarias.", "Función hepática, creatinina, TSH y hemograma.")],
  [flag("Posible Stevens-Johnson / NET", "mucosas_afectadas", "Compromiso de mucosas o desprendimiento de piel.", "Suspenda todo fármaco sospechoso y hospitalice, idealmente en unidad de quemados."),
   flag("Posible anafilaxia", "disnea hipotension sibilancias", "Lesiones de piel con compromiso sistémico.", "Adrenalina intramuscular inmediata."),
   flag("Lesión pigmentada sospechosa", "lunar_cambiante", "Posible melanoma.", "Dermatología y biopsia prioritarias.", "alta")],
  ["¿Desde cuándo y dónde empezó?", "¿Empezó algún medicamento en los últimos 2 meses?", "¿Hay lesiones en boca, ojos o genitales, o fiebre?", "¿A otros en casa también les pica?"],
  ["Revise mucosas y signos vitales en toda erupción con ampollas o fiebre.", "Suspenda fármacos sospechosos.", "Si hay zóster con menos de 72 horas, valore antiviral. Si afecta la nariz o el ojo, remita a oftalmología."],
  ["Examen de toda la piel y mucosas"], ["Hemograma, función hepática y renal si hay fiebre o prurito sin lesiones"], [], ["Remita si hay mucosas comprometidas, desprendimiento, zóster oftálmico o lesión sospechosa de cáncer."], [],
  [src("UK guidelines for the management of Stevens-Johnson syndrome/toxic epidermal necrolysis in adults", "British Association of Dermatologists", 2016)], gate="adult")
finding("prurito_nocturno", "rasquiña en la noche", "pica mas en la noche", "prurito nocturno", "a todos en la casa les pica")
finding("lunar_cambiante", "lunar que cambio", "lunar que crecio", "lunar que sangra", "lunar nuevo", "lunar que cambia")

complaint("its_hombre", "Secreción uretral o lesión genital en hombre", [MI],
  "secrecion por el pene|pus por el pene|secrecion uretral|ardor al orinar despues de relaciones|ulcera en el pene|llaga en el pene|lesion en el pene|verrugas en el pene|enfermedad de transmision sexual|infeccion de transmision sexual",
  [d("Uretritis por gonorrea o clamidia", C, 5, "uretritis:2.5:Secreción uretral|disuria:1.5:Disuria", "La coinfección es frecuente: trate ambas si no hay prueba inmediata.", "NAAT para gonorrea y clamidia."),
   d("Sífilis primaria o secundaria", X, 3, "ulcera_pene:3:Úlcera genital|erupcion:2:Erupción|adenopatia:1:Adenopatía", "Úlcera indolora única, o erupción que incluye palmas y plantas.", "Prueba treponémica rápida y no treponémica."),
   d("Herpes genital", C, 2.5, "ulcera_pene:1.5:Úlceras|vesiculas:3:Vesículas", "Vesículas o úlceras múltiples y dolorosas.", "PCR de lesión."),
   d("Infección por VIH", X, 2.5, "fiebre:1.5:Fiebre|adenopatia:1.5:Adenopatías|erupcion:1:Erupción", "Toda ITS es indicación de prueba de VIH.", "Prueba de VIH de cuarta generación; repetir según ventana."),
   d("Epididimitis o prostatitis", C, 2, "dolor_escrotal:3:Dolor escrotal|fiebre:1.5:Fiebre", "Complicación de uretritis.", "Examen escrotal."),
   d("Mpox", X, 1.3, "vesiculas:1.5:Lesiones vesiculopustulosas|fiebre:1:Fiebre|adenopatia:1.5:Adenopatías", "Lesiones umbilicadas con adenopatías.", "PCR de lesión y aislamiento.")],
  [flag("ITS con signos sistémicos", "fiebre dolor_escrotal", "Posible infección diseminada o complicación.", "Evalúe el mismo día.", "alta")],
  ["¿Hace cuánto fue la última relación sin condón?", "¿Hay úlceras, erupción o dolor testicular?", "¿Las parejas tienen síntomas?", "¿Se ha hecho prueba de VIH?"],
  ["Tome muestras y trate el mismo día.", "Ofrezca pruebas de VIH, sífilis y hepatitis B, vacunación y profilaxis preexposición si aplica.", "Trate a las parejas y recomiende evitar relaciones hasta completar el tratamiento."],
  ["Examen genital, oral y de piel"], ["NAAT de gonorrea y clamidia, VIH, sífilis y hepatitis B"], [], ["Remita si hay falla al tratamiento, embarazo de la pareja o infección diseminada."], [],
  [src("Sexually transmitted infections treatment guidelines", "CDC", 2021)], gate="adult")
finding("ulcera_pene", "ulcera en el pene", "llaga en el pene", "ulcera genital", "chancro")

finding("contacto_respiratorio", "contacto con covid", "familiares con gripa", "todos en la casa tienen gripa")
complaint("sindrome_gripal", "Gripa o síndrome gripal", [MI],
  "gripa|gripe|resfriado|covid|influenza|congestion nasal|malestar general y mocos|estado gripal|moqueo",
  [d("Infección respiratoria viral no complicada", C, 5, "tos:1:Tos|odinofagia:1:Odinofagia|contacto_respiratorio:1:Contacto|fiebre:0.5:Fiebre", "Autolimitada: no requiere antibiótico.", "Diagnóstico clínico; prueba si cambia la conducta."),
   d("Influenza o COVID-19", C, 3.5, "fiebre:1.5:Fiebre|mialgias:1.5:Mialgias|contacto_respiratorio:1.5:Contacto|anosmia:3:Anosmia", "El antiviral temprano beneficia a quien tiene riesgo alto.", "Prueba de antígeno o PCR en grupos de riesgo."),
   d("Neumonía", X, 3, "disnea:2.5:Disnea|hipoxia:3.5:Hipoxemia|dolor_toracico:1.5:Dolor pleurítico|crepitantes:3:Crepitantes|taquipnea:2:Taquipnea|anciano:1:Adulto mayor", "Fiebre con disnea, hipoxemia o signos focales.", "SpO2, auscultación y radiografía."),
   d("Dengue u otra enfermedad febril tropical", X, 2.8, "cefalea:0.7:Cefalea|mialgias:1:Mialgias|erupcion:1.5:Erupción|petequias:3:Petequias|zona_dengue:2.5:Zona endémica|dolor_retroocular:2.5:Dolor retroocular", "La fiebre sin síntomas respiratorios claros en zona endémica no es gripa hasta descartar dengue o malaria.", "Hemograma, prueba de dengue y gota gruesa.", "odinofagia:0.5:Hay foco respiratorio"),
   d("Sinusitis bacteriana", C, 1.8, "dolor_facial:3:Dolor facial", "Más de 10 días, o empeoramiento después de mejorar.", "Diagnóstico clínico.")],
  [flag("Síndrome gripal con dificultad respiratoria", "disnea hipoxia taquipnea", "Posible neumonía grave.", "Mida SpO2, dé oxígeno si está indicado y solicite radiografía."),
   flag("Fiebre con signos de alarma de dengue", "petequias dengue_alarma", "Posible dengue con alarma.", "Hemograma e hidratación vigilada. Evite AINE.")],
  ["¿Cuántos días lleva? ¿Mejoró y luego empeoró?", "¿Le falta el aire?", "¿Vive en zona de dengue o malaria, o viajó a una?", "¿Tiene enfermedad crónica, embarazo o más de 65 años?"],
  ["Mida SpO2 y frecuencia respiratoria.", "Sin alarma: reposo, líquidos y antipirético; no dé antibiótico.", "Evite aspirina y AINE si puede ser dengue."],
  ["SpO2 y auscultación"], ["Hemograma si hay fiebre de más de 3 días o zona endémica", "Prueba de influenza o COVID-19 en riesgo alto"], ["Radiografía de tórax si hay disnea, hipoxemia o signos focales"],
  ["Remita si hay hipoxemia, confusión, hipotensión o deshidratación."], [],
  [src("Clinical management of COVID-19: living guideline", "OMS", 2023), src("Clinical practice guidelines for influenza", "OMS", 2024)], gate="adult")
finding("anosmia", "no huele", "no huelo", "perdida del olfato", "anosmia", "perdida del gusto")
finding("zona_dengue", "zona de dengue", "hay dengue en", "vive en zona endemica", "tierra caliente")
finding("dolor_retroocular", "dolor detras de los ojos", "dolor retroocular", "dolor retro ocular")
finding("dolor_facial", "dolor facial", "dolor en la cara", "presion en la cara")

finding("dolor_intenso", "dolor intenso", "dolor severo", "mucho dolor", "dolor muy fuerte", "dolor insoportable")
finding("dolor_local", "duele al tocar", "dolorosa al tacto", "dolor local")
finding("opioides", "tramadol", "morfina", "codeina", "oxicodona", "opioides", "hidromorfona")
finding("secrecion_purulenta", "secrecion purulenta", "pus", "supura", "mal olor")
finding("taquipnea", "taquipnea", "respiracion rapida", "respira rapido", "polipnea")
finding("varices", "varices", "venas varices", "venas brotadas")

# ---------------------------------------------------------------- Refuerzo de motivos existentes
# Lenguaje cotidiano que ningún catálogo reconocía.
DEEPEN = {
    "dolor_toracico": "me duele el pecho|le duele el pecho|dolor en el pecho|dolor de pecho|opresion en el pecho|presion en el pecho|apreton en el pecho|punzada en el pecho|peso en el pecho",
    "disnea": "me ahogo|se ahoga|falta de aire|le falta el aire|me falta el aire|no puedo respirar|no puede respirar|dificultad para respirar|asfixia|cansancio al caminar|ahogo",
    "cefalea": "me duele la cabeza|le duele la cabeza|dolor de cabeza|jaqueca",
    "dolor_abdominal": "me duele la barriga|le duele la barriga|dolor de barriga|dolor de estomago|me duele el estomago|le duele el estomago|colico|retorcijones|dolor de abdomen",
    "deficit_focal": "se me durmio medio cuerpo|se le durmio medio cuerpo|se me durmio un brazo|se le durmio un brazo|no puede mover un brazo|no puede mover un lado|debilidad de un lado|derrame cerebral|trombosis cerebral|no puede hablar bien|no puede hablar|habla enredado|se le enreda la lengua|embolia",
    "mareo_vertigo": "todo me da vueltas|todo le da vueltas|mareado|mareada|mareo",
    "sincope": "se desmayo|me desmaye|desmayo|perdio el conocimiento|perdida de conocimiento|se privo",
    "convulsiones": "convulsiono|esta convulsionando|ataque epileptico|epilepsia|le dio un ataque",
    "alteracion_conciencia": "no responde|esta dormido y no despierta|esta confundido|esta confundida|desorientado|desorientada|inconsciente|no reconoce a la familia",
    "vomito_diarrea": "soltura|diarrea|daño de estomago|churrias|vomitando",
    "hemorragia_digestiva": "vomito sangre|vomita sangre|deposicion negra|deposiciones negras|popo negro|materia fecal negra|sangre en el vomito",
    "disuria": "ardor al orinar|me arde al orinar|le arde al orinar|orina con sangre|ganas de orinar a cada rato",
    "palpitaciones": "el corazon acelerado|se me acelera el corazon|se le acelera el corazon|taquicardia|corazon brinca",
    "dolor_lumbar": "dolor de espalda|me duele la espalda|le duele la espalda|dolor en los riñones|dolor de cintura|lumbago",
    "ictericia": "ojos amarillos|piel amarilla|se puso amarillo|se puso amarilla",
    "hiperglucemia": "azucar alta|azucar en la sangre alta|mucha sed y orina mucho",
    "erupcion": "brote en la piel|manchas rojas en la piel|granos en la piel",
    "hipertension": "presion alta|tension alta|se me subio la presion|se le subio la presion",
    "edema": "pies hinchados|piernas hinchadas|se me hinchan los pies|se le hinchan los pies|hinchazon de piernas",
    "odinofagia": "dolor de garganta|me duele la garganta|le duele la garganta|dolor al tragar",
    "otalgia": "dolor de oido|me duele el oido|le duele el oido",
    "intoxicacion": "se tomo un frasco de pastillas|se tomo un veneno|tomo veneno|sobredosis|intoxicado|intoxicada|se trago clorox|tomo limpido|trago limpido",
    "trauma": "accidente de moto|accidente de transito|se cayo|me cai|caida|atropellado|apuñalado|puñalada|herida con cuchillo|balazo",
    "fiebre_nino": "tiene calentura|calentura|fiebre alta",
    "fiebre_adulto": "calentura|fiebre y escalofrio|fiebre y malestar",
    "amenorrea": "no me baja la regla|no le baja la regla|no baja la regla|no me llega la regla|no me ha llegado|no me viene la regla|falta de menstruacion",
    "sangrado_embarazo": "estoy embarazada y sangro|embarazada con sangrado|embarazo y sangrado|embarazada y sangrando",
    "movimientos_fetales": "el bebe no se mueve|no siento al bebe|se mueve poco el bebe|no se mueve el bebe",
    "ruptura_membranas": "se me rompio la fuente|se rompio la fuente|rompio fuente|se me salio liquido",
    "trabajo_de_parto": "tengo contracciones|dolores de parto|contracciones cada",
    "dolor_pelvico": "dolor bajito|dolor en el vientre|dolor en los ovarios|dolor de ovarios|dolor bajo vientre",
    "nodulo_mamario": "bolita en el seno|bola en el seno|masa en el seno|masa en la mama|dolor en el seno|secrecion por el pezon",
    "flujo_vaginal": "flujo con mal olor|flujo amarillo|flujo blanco|rasquiña vaginal|picazon vaginal",
    "cg_hernia": "bola en la ingle|bola en el ombligo|hernia",
    "cg_apendicitis": "apendice|apendicitis",
    "cg_quemaduras": "se quemo|me queme|quemadura|quemado con agua caliente",
    "cg_perianal": "hemorroides|almorranas|dolor en el ano|bola en el ano",
    "cg_piel": "absceso|nacido|bola con pus",
    "crup_pediatrico": "tos de perro|tos perruna",
    "bronquiolitis": "se le hunde el pecho|pecho apretado del bebe|silbido en el pecho del bebe",
}


# Patrones de conceptos: "a+b" = ambas ideas en el mismo tramo, sin importar el orden.
# "/" = alternativas, "*" = cualquier terminación. Cubren frases que nadie enumeró.
PATTERNS = {
    "dolor_toracico": "dolor/duele/peso/presion/opresion/ardor/apret*/punzad*+pecho/torax",
    "cefalea": "dolor/duele/revienta/estalla/punzad*+cabeza",
    "dolor_abdominal": "dolor/duele/colico/retorcij*/ardor/punzad*+barriga/abdomen/estomago/vientre/costillas/ombligo",
    "disnea": "falta/faltando+aire|cuesta/dificil/dificultad+respirar|no+puedo/puede+respirar|ahogo/ahoga*+acost*/camin*/repente/noche/escaleras",
    "deficit_focal": "no+mueve/mover/muevo+brazo/pierna/mano/lado|debil*/dormid*/durmio/adormec*/paraliz*+lado/brazo/medio cuerpo|habl*+raro/enred*/arrastr*|no+puede/puedo+hablar",
    "paralisis_facial": "boca/cara+torcid*/torcio/chuec*/desvi*",
    "accidente_ofidico": "mord*/pic*+culebra/serpiente/vibora/mapana/coral/cascabel",
    "mordedura_animal": "mord*/arañ*/ataco+perro/perra/gato/mono/murcielago/rata/zorro",
    "picadura_ponzonosa": "pic*+alacran/escorpion/araña/abeja/avispa/avispon",
    "cuerpo_extrano_ingerido": "trago/comio/metio/puso+moneda/pila/bateria/iman/canica/juguete/boton/aguja/semilla/mani|atoro/atraganto/ahogo+comiendo/mani/juguete/semilla/uva/dulce|comiendo+atoro/atraganto/ahogo|se atoro",
    "riesgo_suicida": "no+quiero/quiere+viv*|quiero/quiere/ganas+morir*/matar*|mejor+muert*|acabar+vida/todo",
    "depresion_ansiedad": "trist*+mucha/mucho/siempre/todo/tan|no+disfruta/disfruto/provoca+nada|ataque/crisis+nervios/panico/ansiedad",
    "escroto_agudo": "dolor/duele/hinchad*/golpe+testiculo/escroto/huevo/bolsa escrotal",
    "debilidad_piernas": "hormigueo/debilidad/adormec*+subiendo/sube/ascend*|no+siento/siente/mueve/muevo/responden+piernas|debil*/flojera+piernas",
    "dolor_pierna": "hinchad*/hincho/inflamad*/morada/dolor/duele/fria/palida/blanca/helada+pierna=/pantorrilla=|pie+frio/helado/morado/palido",
    "retencion_urinaria": "no/sin+puedo/puede/poder/podido/logra+orinar",
    "estrenimiento_adulto": "no+hago/hace/hecho/puedo+cuerpo|no+boto/bota/pasa/paso/sale+gases|dias+sin+defecar/evacuar/popo",
    "disfagia": "no+pasa/baja+comida/alimento|comida+pegada/atora*/atasc*/queda|cuesta/duele/dificil+tragar/pasar",
    "perdida_vision": "perdi/perdio/fue/apago/quedo+vista/vision|no+veo/ve+ojo/nada|ciego/ciega+ojo/repente|cortina/sombra+ojo/vista",
    "fatiga_perdida_peso": "cansancio/cansad*/agotad*+todo/siempre/dia/meses|bajado/baje/perdido/adelgaz*+kilos/peso/mucho",
    "adenopatias": "bola/bolita/masa/ganglio/pepa+cuello/axila/ingle",
    "dolor_rodilla_hombro": "explot*/revent*+rodilla|rodilla/hombro/tobillo/codo/muñeca/cadera/dedo gordo+roj*/hinchad*/calient*/dolor/duele/inflamad*",
    "dolor_cuello": "cuello/nuca+dolor/duele/tieso/tiesa/trabad*",
    "violencia_sexual": "abus*+sexual*|viol*+sexual*|obligo/forzo/forzaron+relaciones/sexo|me/la/lo+violo/violaron",
    "lesion_piel": "pel*/despelleja*+piel/labios|pica/rasca/rasquiña/picazon+piel/cuerpo/todo/manos|lunar+crec*/cambi*/sangr*|ampollas+piel/cuerpo/pecho/espalda",
    "llanto_lactante": "llora/llanto+para/ratos/parar/calma/noche/mucho/consuela|encoge+piern*",
    "lesion_electrica": "corriente/electric*/rayo/luz+cogio/golpe/pego/descarga/alcanzo",
    "ahogamiento": "ahog*/hundi*/saco/sacaron+piscina/rio/mar/agua/tina",
    "sangrado_nasal": "sangr*+nariz/nasal/fosa",
    "hipoacusia_subita": "no/deje/dejo+oigo/oye/oir/escucho/escucha|sordo/sorda+repente/oido",
    "dispepsia": "ardor/arde/quema/agriera/acidez+estomago/pecho/garganta/comer",
    "temblor": "tiembl*+mano/brazo/cuerpo",
    "psicosis_agitacion": "oye/escucha/ve/habla+voces/cosas/solo/bichos/raras",
    "abstinencia_alcoholica": "dejo/deje/suspendio+tomar/beber/trago/alcohol/licor|bichos/animales+pared/ve",
    "pie_diabetico": "herida/llaga/ulcera/negro/negra+pie/dedo pie/talon",
    "sincope": "desmay*/desvanec*/privo/privado|perdi/perdio+conocimiento/sentido",
    "convulsiones": "convulsion*|temblo/sacudi*/tieso+ojos/espuma/desmayo",
    "hemorragia_digestiva": "vomit*+sangre/cafe|popo/heces/deposicion*/materia+negr*/sangre",
    "alteracion_conciencia": "confundid*/desorientad*/perdid*/ido+desde/muy/ayer/hoy|no+reconoce/despierta/responde",
    "hiperglucemia": "sed+mucha/tiempo/siempre/orin*|orin*+mucho/rato/cada+sed",
    "intoxicacion": "tomo/trago/tomaron/ingirio/bebio+frasco/pastillas/veneno/acetaminofen/clorox/limpido/insecticida/raticida/tabletas",
    "tos": "tos+flema/sangre/seca/mes/semanas/noche",
    "disuria": "arde/ardor/duele/dolor+orinar/orino/orina/miar",
    "palpitaciones": "corazon+acelera*/brinca/rapido/galop*/salta",
    "cg_trauma_abd": "chuzon/puñal*/apuñal*/cuchill*/balazo/disparo/bala/navaja+abdomen/barriga/estomago/ombligo/costado",
    "cg_trauma_torax": "chuzon/puñal*/apuñal*/cuchill*/balazo/disparo/bala/navaja+pecho/torax/espalda",
    "cg_quemaduras": "queme/quemo/quemad*+cara/mano/brazo/pierna/agua/aceite/fuego/cuerpo/incendio",
    "cg_apendicitis": "dolor/duele+derech*+abajo/bajo/ingle",
    "cg_biliar": "colico/dolor/duele+costillas/grasa+derech*/grasa",
    "cg_obstruccion": "no+boto/bota/pasa/elimina/expulsa+gases",
    "crup_pediatrico": "tos+perro/perruna/foca|ruido/estridor+aire/respirar/inspirar",
    "movimientos_fetales": "no/poco/menos+siento/mueve/moverse/movido/patea+bebe/niño/barriga",
    "sangrado_embarazo": "embaraz*+manch*/sangr*",
    "ruptura_membranas": "rompi*+fuente|sali*/bota/escurr*+liquido/agua+vagina/abajo/piernas",
    "hipertension_embarazo": "embaraz*/semanas+presion/lucecitas/hinchad*",
    "sospecha_malaria": "calentura/fiebre/escalofri*+cada+dias/dia",
    "sospecha_dengue": "fiebre/calentura+huesos/cuerpo/ojos",
    "fiebre_adulto": "calentura/fiebre",
    "vomito_diarrea": "vomit*+diarrea/soltura/comer/todo/veces",
}
MORE = {
    "picadura_ponzonosa": "aguijon/clavo+escorpion/abeja/avispa",
    "cuerpo_extrano_ingerido": "metio+nariz/oido/garganta",
    "escroto_agudo": "dolor/duele+bola/bolas+hinchad*",
    "debilidad_piernas": "perdi/perdio/sin/poca+fuerza+piernas/pies",
    "cefalea": "cabeza+estalla*/revent*/explot*|migraña",
    "lesion_piel": "ampollas+boca/ojos/fila/costado/labios",
    "nodulo_mamario": "bola/masa/duro/dureza/secrecion/liquido+seno/pezon/mama",
    "sangrado_posmenopausico": "manch*/sangr*+años+regla|sangr*/manch*+menopausia",
    "hemorragia_posparto": "sangr*/hemorragia+parto/cesarea/alumbramiento|sangr*+tuvo+infante",
    "amenorrea": "atraso|atrasad*|falta/baja/llega+regla/periodo",
    "palpitaciones": "corazon+salir/quiere/golpea/tamborea/fuerte",
    "depresion_ansiedad": "falta+respiracion+hormigue*",
    "cg_biliar": "dolor/duele+costilla",
    "cg_perianal": "dolor/duele/bola/sangr*/pica+ano/recto/nalgas",
    "cg_hernia": "hernia+entra/sale/salio/duele/dura",
    "ictericia": "ojos/piel/amarill*+amarill*",
    "edema": "hinchad*/hinchazon+pies/tobillos/piernas",
    "palidez_sangrado": "palid*+morad*/sangr*|morad*+cuerpo/piernas/todo",
    "edema_hematuria": "hinchad*+cara/ojos/parpados",
    "cetoacidosis_pediatrica": "agua/sed+orin*|toma+mucha+agua",
    "convulsion_pediatrica": "ataque/convulsion*+fiebre|ataque+rigido",
    "alteracion_conciencia": "no+reconoce",
    "its_hombre": "sale/bota/secrecion/gota+pus|pus+orinar/pene",
    "fiebre_neonato": "caliente/fiebre+despierta/come/muy",
    "dolor_rodilla_hombro": "no+aguanto/doblar/mover/apoyar+rodilla/hombro/tobillo/codo/cadera|rodilla/hombro/tobillo/codo/cadera+aguanto/doblar/mover/apoyar|rodilla/hombro/tobillo/codo+inflamad*/hinchad*+fiebre",
    "dolor_pelvico": "duele/dolor+lado+atraso",
}
for _key, _text in MORE.items():
    PATTERNS[_key] = "|".join(filter(None, [PATTERNS.get(_key, ""), _text]))

FINDING_PATTERNS = {
    "dolor_toracico": "dolor/duele/peso/presion/opresion/apret*/punzad*+pecho",
    "dolor_opresivo": "peso/presion/opresion/apret*+pecho",
    "irradiacion_brazo": "corre/baja/pasa/irradia*+brazo/mandibula",
    "diaforesis": "sud*+frio/frios/mucho/empapad*",
    "disnea": "falta/faltando+aire|cuesta/dificil+respirar|no+puedo/puede+respirar",
    "deficit_focal": "no+mueve/mover/muevo+brazo/pierna/mano/lado|debil*/durmio/adormec*/paraliz*+lado/brazo/medio cuerpo",
    "disartria": "habl*+raro/enred*/arrastr*",
    "no_cierra_ojo": "no+puedo/puede/logra+cerrar+ojo|tampoco/no+arruga*+frente",
    "edema_progresivo": "hinchazon/hinchad*/edema+va/sube/avanza/llega/llego/subiendo",
    "sangrado_incoagulable": "sangra*+encias/nariz/herida",
    "siempre_ofidismo": "mord*/pic*+culebra/serpiente/vibora/mapana/coral/cascabel",
    "animal_sospechoso_rabia": "perro/gato+calle/callejero/desconocido/suelto|murcielago|no+sabe+perro/gato/dueño",
    "herida_cabeza_manos": "mord*+mano/cara/cabeza/dedo/cuello",
    "sialorrea": "babea*/baba/saliva",
    "pila_boton": "pila/bateria",
    "iman": "iman*",
    "atragantamiento_h": "atoro/atraganto/ahogo+comiendo/mani/juguete/tos*/quedo|quedo+tosiendo",
    "sibilancias": "silb*/pit*+pecho",
    "ideacion_suicida": "acabar+vida/todo|no+quiero/quiere+viv*|quiero/quiere/ganas+morir*/matar*|mejor+muert*",
    "plan_suicida": "compro/consiguio/guardo/tiene+veneno/pastillas/arma/pistola/soga",
    "dolor_escrotal": "dolor/duele/hinchad*+testiculo/escroto",
    "inicio_subito": "momento+otro|de repente|llego/empezo/vino+golpe/repente",
    "inicio_thunderclap": "peor+vida|llego/empezo/vino+golpe/repente+cabeza|cabeza+golpe/repente+llego/empezo/vino|dolor cabeza+golpe/repente+llego/empezo/vino",
    "debilidad_ascendente": "hormigueo/debilidad/adormec*+subiendo/sube|duermen/siento/mueve/responden+piernas|no+puedo/puede+caminar",
    "infeccion_previa": "diarrea/gripa/infeccion+semana",
    "pierna_hinchada_unilateral": "pierna=/pantorrilla=+hinchad*/inflamad*/hincho",
    "pierna_fria_palida": "pierna/pie+fri*/blanc*/palid*/helad*",
    "inmovilidad_reciente": "viaje+largo/bus/avion|operad*/cirugia+hace|yeso+pierna",
    "no_gases": "no/ni+boto/bota/pasa/paso/elimina/expulsa/sale+gases",
    "distension": "barriga/abdomen/estomago+inflad*/hinchad*/distendid*",
    "hematemesis": "vomit*+sangre",
    "melena": "popo/heces/deposicion*/materia+negr*",
    "cortina_vision": "cortina|destellos|sombra+ojo/vista",
    "perdida_vision_h": "perdi/perdio/fue/apago+vista/vision|no+veo/ve+ojo",
    "dolor_mandibula": "duele/dolor+sien/masticar/mandibula",
    "mucosas_afectadas": "pel*/ampollas/llagas+labios/boca/ojos|pel*+piel",
    "medicamento_nuevo": "empezo/empece/inicio/tomando+alopurinol/antibiotico/medicamento/pastilla/anticonvulsivante",
    "adenopatia": "bola/bolita/masa/ganglio/pepa+cuello/axila/ingle",
    "adenopatia_alarma": "bola/bolita/masa/ganglio+crec*/dura/fija",
    "sudoracion_nocturna": "sud*+noche/noches",
    "perdida_peso": "bajado/baje/perdido/bajo+kilos/peso|adelgaz*",
    "articulacion_caliente": "rodilla/tobillo/codo/hombro/muñeca/dedo gordo+roj*/calient*",
    "podagra": "dedo gordo+roj*/hinchad*/dolor/duele",
    "chorro_debil": "chorro+debil/delgad*/poco",
    "abstinencia_alcohol": "dejo/deje/suspendio+tomar/beber/trago/alcohol/licor",
    "psicosis": "ve/oye/escucha+bichos/voces/animales/cosas",
    "violencia_sexual_h": "abus*+sexual*|viol*+sexual*|obligo/forzo/forzaron+relaciones/sexo|me/la/lo+violo/violaron",
    "disfagia_progresiva": "no+pasa/baja+comida|comida+pegada/atora*/atasc*",
    "intolerancia_frio": "siento/siente/mucho+frio+mucho/siempre/tod*",
    "llanto_inconsolable_h": "llora/llanto+para/parar/calma",
    "piernas_encoge": "encoge+piern*|popo/heces+sangre",
    "letargo": "decaid*/dormid*/flojit*+muy/todo",
    "poliuria": "orin*+mucho/cada/seguido",
    "polidipsia": "sed+mucha/tiempo/siempre",
    "kussmaul": "respira*+profundo/hondo",
    "hemoptisis": "tos/tose/flema/esputo+sangre",
    "ictericia": "ojos/piel+amarill*",
    "rigidez_nuca": "cuello/nuca+tieso/tiesa/rigid*",
    "fotofobia": "molesta/fastidia+luz",
    "petequias": "manch*/punt*+piel/roj*",
    "dengue_alarma": "dolor/duele+abdominal/barriga/abdomen+fuerte/intenso/severo/mucho",
    "zona_dengue": "vive/viajo/viene+girardot/melgar/villavicencio/cucuta/barranquilla/cali/neiva/tierra caliente",
    "malaria_zona": "choco/amazonas/guaviare/vichada/tumaco/bajo cauca/pacifico/quibdo|mina/mineria",
    "orina_oscura": "orina+oscura/cola/negra/te",
    "ortopnea": "ahogo/ahoga/falta aire+acost*|duerme+almohadas/sentad*",
    "defensa": "abdomen+duro/tabla",
    "trauma_penetrante_abd": "chuzon/puñal*/apuñal*/cuchill*/balazo/disparo/bala/navaja+abdomen/barriga/estomago",
    "via_aerea_quemadura": "holl*+nariz/boca|voz+ronca|quem*+cara",
    "vision_preeclampsia": "veo/ve+luces/lucecitas/estrellas/borroso",
    "dermatomal": "ampollas/granitos+fila/costado/lado/banda",
    "ojo_rojo_doloroso": "ojo+duele/dolor",
    "ojo_doloroso_halos": "aro+luces/luz",
    "hernia_incarcerada": "hernia+no+entra/mete/reduce|hernia+dura/morada",
    "equimosis": "morad*+lleno/llena/cuerpo/piernas/todo",
    "palidez": "palid*",
    "edema": "hinchad*/hinchazon+pies/tobillos",
    "ortopnea": "no+dormir/duerme+acostad*",
    "coluria": "orina+coca cola/oscura/te",
    "tvp_signos": "pantorrilla+dura/caliente/hinchad*",
    "anticoagulacion": "warfarina|rivaroxaban|apixaban|anticoagul*",
    "caida_reciente": "cayo/caida/cai+hace",
    "distension": "barriga+tambor/inflad*/globo",
}


# Ajustes hechos con los fallos del tercer grupo de frases.
THIRD = {
    "dolor_toracico": "dolor/duele+quijada/mandibula|elefante/ladrillo+pecho",
    "deficit_focal": "no+salen+palabras|duerme/dormid*/adormec*+cara/mano+lado/ratos",
    "intoxicacion": "fumig*|plaguicida/insecticida/herbicida/veneno",
    "riesgo_suicida": "no+sentido+vida|estar+muert*",
    "hemorragia_digestiva": "sangre+boca+trasbocar/vomitar|trasboc*+sangre",
    "retencion_urinaria": "orino/orina+gotas/goticas",
    "mareo_vertigo": "vueltas+cuarto/casa/todo/cama/cabeza",
    "cg_quemaduras": "aceite/agua/sopa+hirviendo/caliente",
    "cg_trauma_abd": "choque/moto/accidente/golpe/patada+barriga/abdomen|choque+moto",
    "cg_perianal": "grano/nacido/bola+nalga/ano",
    "cg_piel": "grano/nacido/bola+materia/pus",
    "sangrado_embarazo": "barriga/vientre+dura+sangre/boto",
    "dolor_pelvico": "dolor/duele+abajo+fiebre/flujo/relaciones",
    "nodulo_mamario": "seno+roj*/calient*/hinchad*",
    "sangrado_vaginal": "regla/periodo/menstruacion+dura/dias/coagulos/abundante",
    "crup_pediatrico": "respira*+ruido+ronco/ronca|tos+ladra/ladrido",
    "vomito_lactante": "vomit*+tetero/seno/leche/fuerza",
}
for _key, _text in THIRD.items():
    PATTERNS[_key] = "|".join(filter(None, [PATTERNS.get(_key, ""), _text]))

MORE_FINDINGS = {
    "plaguicida_h": "fumig*|plaguicida|insecticida|herbicida|organofosforado|raticida",
    "utero_duro_h": "barriga/vientre/utero+dura/duro/tenso+sangre/sangr*|barriga+dura",
    "dolor_toracico": "dolor/duele+quijada/mandibula",
    "necrosis_pie": "pie/dedo/dedos+negro/negra",
    "vomito": "trasboc*|vomit*",
    "distension": "abdomen+hinchad*/inflamad*",
    "urticaria": "brote+pica|ronchas",
    "hematemesis": "sangre+trasboc*",
    "ideacion_suicida": "preferiria/estar+muert*|no+sentido+vida",
    "deficit_focal": "arrastra*+pierna/pie",
    "disartria": "enred*+lengua|no+salen+palabras",
    "dolor_escrotal": "dolor/duele+bola/bolas+hinchad*",
    "debilidad_ascendente": "perdi/perdio/sin/poca+fuerza+piernas",
    "diaforesis": "sudoros*",
    "pirosis": "arde/ardor/quema+estomago",
    "inicio_thunderclap": "comenzo/empezo+segundo+otro|nunca+dolido+asi",
    "perdida_vision_h": "ciego/ciega+ojo",
    "articulacion_caliente": "rodilla/tobillo/codo/hombro+inflamad*/hinchad*+fiebre",
    "alteracion_conciencia": "no+reconoce/reconocen+hijos/familia/esposa/esposo/nadie/casa",
}

# Banderas que faltaban en motivos existentes.
FLAGS = {
    "sangrado_embarazo": [{**flag("Sangrado en el embarazo: descarte ectópico, desprendimiento y placenta previa", "embarazo", "Todo sangrado en el embarazo requiere valoración el mismo día.", "Signos vitales, ecografía y grupo Rh. No haga tacto vaginal en el segundo o tercer trimestre sin descartar placenta previa.", "alta"), "id": "RF-SANGRADO-EMBARAZO-GEN"}],
    "intoxicacion": [{**flag("Ingesta tóxica: puede no dar síntomas al inicio", "ingesta_toxica", "La intoxicación por acetaminofén y otros fármacos es silenciosa en las primeras horas.", "Registre sustancia, cantidad y hora; llame a la línea toxicológica; mida acetaminofén y tome ECG. Valore riesgo suicida."), "id": "RF-INGESTA-TOXICA"}],
    "cuerpo_extrano_ingerido": [{**flag("Atragantamiento presenciado: posible aspiración", "atragantamiento_h", "Una radiografía normal no descarta la aspiración.", "Evalúe vía aérea y considere broncoscopia."), "id": "RF-ASPIRACION-GEN"}],
}
finding("ingesta_toxica", "sobredosis", "tomo/trago/ingirio/bebio/tomaron+frasco/pastillas/veneno/clorox/limpido/insecticida/raticida/tabletas", "tomo/trago/ingirio+acetaminofen+frasco/muchas/caja")


def expand(text: str) -> list[str]:
    """Una lista de alternativas de una sola idea ("babea*/baba") pasa a frases sueltas."""
    out: list[str] = []
    for part in filter(None, text.split("|")):
        out.extend(part.split("/") if "+" not in part else [part])
    return out


DIFFERENTIALS = {
    "alteracion_conciencia": [
        {**d("Hematoma subdural o hemorragia intracraneana", X, 2.2, "caida_reciente:2.5:Caída reciente|trauma_craneo:3:Trauma craneal|anticoagulacion:2.5:Anticoagulante|edad_mayor_65:1:Adulto mayor", "En adulto mayor o anticoagulado puede aparecer días o semanas después de una caída leve.", "TC de cráneo sin contraste; INR si toma warfarina."), "id": "ac_subdural"},
    ],
    "palidez_sangrado": [
        {**d("Hemorragia digestiva (sangrado oculto o activo)", X, 1.5, "melena:4:Heces negras|hematemesis:4:Hematemesis|aines:1.5:Uso de AINE", "Anemia con heces negras es sangrado digestivo hasta demostrar lo contrario.", "Endoscopia; hemograma y pruebas cruzadas."), "id": "ps_digestivo"},
    ],
}


def main() -> None:
    for key, text in PATTERNS.items():
        DEEPEN[key] = "|".join(filter(None, [DEEPEN.get(key, ""), text]))
    for key, text in MORE_FINDINGS.items():
        finding(key, *expand(text))
    for key, text in FINDING_PATTERNS.items():
        finding(key, *expand(text))
    overlay = {
        "version": "1.0.0",
        "estado": "borrador_pendiente_revision_medica",
        "aviso": "Síntesis original generada con IA. Requiere revisión médica antes de uso clínico.",
        "complaints": COMPLAINTS,  # noqa: los patrones de motivos nuevos se suman en "deepen"
        "deepen": {key: {"synonyms": expand(value), "differentials": DIFFERENTIALS.get(key, []), "red_flags": FLAGS.get(key, [])} for key, value in DEEPEN.items()},
    }
    (OUT / "overlays" / "general.json").write_text(json.dumps(overlay, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (OUT / "findings_general.json").write_text(json.dumps(FINDINGS, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(len(COMPLAINTS), "motivos;", sum(len(c["differentials"]) for c in COMPLAINTS), "diferenciales;", len(FINDINGS), "hallazgos")


if __name__ == "__main__":
    main()
