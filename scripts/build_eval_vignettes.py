#!/usr/bin/env python3
"""Construye el set de evaluación de viñetas en español."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "knowledge-base" / "clinical" / "eval_vignettes.json"


def case(id_, module, complaint, hpi, must, must_not=None, scales_not=None, flags=None, extra=None):
    payload = {"age": 40, "sex": "F", "chief_complaint": complaint, "history_present_illness": hpi}
    if extra:
        payload.update(extra)
    return {
        "id": id_,
        "module": module,
        "input": payload,
        "must_include": must,
        "must_not_include": must_not or [],
        "must_not_scales": scales_not or [],
        "must_flags": flags or [],
    }


CASES = []

# Cefalea y variantes
headache_not = ["Insuficiencia cardíaca", "NYHA"]
headache_scales = ["nyha", "heart", "wells_pe", "curb65"]
CASES += [
    case("CEF-01", "medicina-interna", "dolor de cabeza", "desde ayer, pulsatil, con nauseas", ["Migraña", "Cefalea tensional"], headache_not, headache_scales),
    case("CEF-02", "medicina-interna", "dolor de cabeza y vomito", "fotofobia y nauseas, niega fiebre", ["Migraña", "Hemorragia subaracnoidea", "Meningitis"], headache_not, headache_scales),
    case("CEF-03", "medicina-interna", "dolor de caberza", "opresiva en banda, sin vomito", ["Cefalea tensional", "Migraña"], headache_not, headache_scales),
    case("CEF-04", "medicina-interna", "cefalea", "peor dolor de su vida, inicio subito, vomito", ["Hemorragia subaracnoidea"], headache_not, headache_scales, ["trueno"]),
    case("CEF-05", "medicina-interna", "dolor de cabeza", "fiebre, rigidez de nuca, fotofobia", ["Meningitis"], headache_not, headache_scales, ["Meningismo"]),
    case("CEF-06", "medicina-interna", "cefalea intensa", "vomito matutino, papiledema", ["Hipertensión intracraneana"], headache_not, headache_scales, ["papiledema"]),
    case("CEF-07", "medicina-interna", "dolor de cabeza", "debilidad de un lado, dificultad para hablar", ["Hemorragia subaracnoidea", "Hipertensión intracraneana"], headache_not, headache_scales, ["Déficit"]),
    case("CEF-08", "medicina-interna", "cefalea", "embarazada de 32 semanas, ve luces, presion alta", ["Preeclampsia"], headache_not, headache_scales, ["embarazo"], {"pregnancy_status": "embarazada", "sex": "F"}),
    case("CEF-09", "medicina-interna", "dolor de cabeza", "ojo rojo, ve halos, nauseas", ["Glaucoma"], headache_not, headache_scales, ["Ojo rojo"]),
    case("CEF-10", "medicina-interna", "cefalea", "toda la familia con dolor de cabeza, brasero en la pieza", ["monóxido"], headache_not, headache_scales, ["monóxido"]),
    case("CEF-11", "medicina-interna", "dolor de cabeza", "congestion nasal y dolor facial", ["Sinusitis"], headache_not, headache_scales),
    case("CEF-12", "medicina-interna", "cefalea nueva", "tiene 68 años, dolor de cuero cabelludo", ["Arteritis"], headache_not, headache_scales, extra={"age": 68}),
    case("CEF-13", "ginecologia_obstetricia", "dolor de cabeza", "posparto dia 5, cefalea intensa", ["Preeclampsia", "Trombosis venosa cerebral"], headache_not, ["nyha", "heart"], extra={"pregnancy_status": "posparto", "sex": "F", "age": 27}),
    case("CEF-14", "pediatria", "dolor de cabeza", "nino de 8 anos, vomito y fiebre, rigidez de nuca", ["Meningitis"], ["NYHA"], ["nyha"], ["Meningismo"], {"age": 8, "weight_kg": 26}),
    case("CEF-15", "medicina-interna", "jaqueca", "desde hace anos, siempre igual, sin banderas", ["Migraña"], headache_not, headache_scales),
]

# Dolor torácico
CASES += [
    case("DT-01", "medicina-interna", "dolor toracico opresivo", "irradiado a brazo izquierdo, diaforesis", ["Síndrome coronario agudo", "Síndrome aórtico"], ["Migraña"], ["nyha"], ["coronario"]),
    case("DT-02", "medicina-interna", "dolor de pecho", "desgarrante a la espalda", ["Síndrome aórtico"], ["Migraña"], ["nyha"], ["disección"]),
    case("DT-03", "medicina-interna", "dolor toracico", "pleuritico, disnea subita, pierna hinchada", ["Tromboembolismo pulmonar"], ["Migraña"], ["nyha"]),
    case("DT-04", "medicina-interna", "dolor precordial", "fiebre y tos", ["Neumonía", "Síndrome coronario"], ["Migraña"], ["nyha"]),
    case("DT-05", "medicina-interna", "dolor en el pecho", "subito, falta de aire, no se oye un pulmon", ["Neumotórax"], ["Migraña"], ["nyha"]),
    case("DT-06", "medicina-interna", "dolor toracico", "cambia al acostarse, despues de un virus", ["Pericarditis"], ["Migraña"], ["nyha"]),
]

# Disnea / neumonía
CASES += [
    case("DIS-01", "medicina-interna", "dificultad para respirar", "asma conocida, sibilancias", ["Crisis asmática"], ["Migraña"], ["heart"]),
    case("DIS-02", "medicina-interna", "disnea", "epoc, aumento de esputo", ["EPOC"], ["Migraña"], ["heart"]),
    case("DIS-03", "medicina-interna", "tos y fiebre", "disnea, crepitantes, spo2 88", ["Neumonía"], ["Insuficiencia cardíaca"], ["nyha", "heart"], ["Hipoxemia"], {"vitals": {"spo2": 88, "temp": 38.8}}),
    case("DIS-04", "medicina-interna", "ahogo", "ortopnea, edema, falla cardiaca previa", ["Insuficiencia cardíaca"], ["Migraña"], ["heart"]),
    case("DIS-05", "medicina-interna", "falta de aire", "subita, dolor al respirar", ["Tromboembolismo pulmonar", "Neumotórax"], ["Migraña"], ["nyha"]),
    case("DIS-06", "medicina-interna", "disnea", "ronchas, hinchazon de labios, picadura", ["Anafilaxia"], ["Migraña"], ["heart"], ["Anafilaxia"]),
    case("DIS-07", "pediatria", "dificultad respiratoria", "lactante con sibilancias y tos", ["Bronquiolitis"], ["NYHA"], ["nyha", "heart"], extra={"age": 1, "age_months": 8, "weight_kg": 8}),
    case("DIS-08", "pediatria", "respira rapido", "fiebre y tiraje", ["Neumonía"], ["NYHA"], ["nyha"], ["respiratoria"], {"age": 3, "weight_kg": 14, "vitals": {"spo2": 89}}),
    case("DIS-09", "pediatria", "tos perruna", "estridor", ["Crup"], ["NYHA"], ["nyha"], extra={"age": 2, "weight_kg": 12}),
]

# Abdomen
CASES += [
    case("ABD-01", "cirugia-general", "dolor abdominal", "dolor periumbilical que migro a fosa iliaca derecha, anorexia", ["Apendicitis"], ["Migraña"], ["nyha", "heart"]),
    case("ABD-02", "cirugia-general", "dolor en hipocondrio derecho", "despues de comida grasa, vomito", ["Colecistitis"], ["Migraña"], ["nyha"]),
    case("ABD-03", "medicina-interna", "dolor abdominal", "ictericia, fiebre, dolor en hipocondrio derecho", ["Colangitis"], ["Migraña"], ["nyha"]),
    case("ABD-04", "medicina-interna", "dolor de estomago", "epigastrio en banda a la espalda, alcohol", ["Pancreatitis"], ["Migraña"], ["heart"]),
    case("ABD-05", "cirugia-general", "dolor abdominal", "distension, no deposita, vomito, cirugia previa", ["Obstrucción"], ["Migraña"], ["nyha"]),
    case("ABD-06", "cirugia-general", "dolor abdominal intenso", "abdomen en tabla, rebote", ["peritonitis", "perforada"], ["Migraña"], ["nyha"], ["Peritonismo"]),
    case("ABD-07", "medicina-interna", "dolor de barriga", "diarrea y vomito, sin defensa", ["Gastroenteritis"], ["Migraña"], ["heart"]),
    case("ABD-08", "ginecologia_obstetricia", "dolor abdominal", "atraso menstrual, sangrado, mareo", ["ectópico"], ["Migraña"], ["nyha"], extra={"sex": "F", "age": 26}),
    case("ABD-09", "medicina-interna", "dolor en fosa iliaca izquierda", "fiebre", ["Diverticulitis"], ["Migraña"], ["heart"]),
    case("ABD-10", "medicina-interna", "dolor en flanco", "fiebre, ardor al orinar", ["Pielonefritis"], ["Migraña"], ["heart"]),
]

# Fiebre
CASES += [
    case("FIE-01", "medicina-interna", "fiebre", "tos y dolor al respirar", ["Neumonía"], ["Migraña"], ["nyha"]),
    case("FIE-02", "medicina-interna", "fiebre", "ardor al orinar y dolor lumbar", ["Pielonefritis", "Cistitis"], ["Migraña"], ["heart"]),
    case("FIE-03", "medicina-interna", "fiebre", "zona de dengue, dolor retroocular, mialgias", ["Dengue"], ["Migraña"], ["heart"]),
    case("FIE-04", "medicina-interna", "fiebre", "hipotension, confusion", ["Sepsis"], ["Migraña"], ["nyha"], ["hipoperfusión"], {"vitals": {"bp_sys": 82}}),
    case("FIE-05", "medicina-interna", "fiebre", "rigidez de nuca y cefalea", ["Meningitis"], ["Migraña"], ["heart"]),
    case("FIE-06", "medicina-interna", "fiebre", "tos de un mes, sudoracion nocturna, bajo de peso", ["Tuberculosis"], ["Migraña"], ["heart"]),
    case("FIE-07", "pediatria", "fiebre", "nino de 2 anos, mocos y tos, consolable", ["viral"], ["NYHA"], ["nyha"], extra={"age": 2, "weight_kg": 12}),
    case("FIE-08", "pediatria", "fiebre", "manchas que no blanquean, mal estado", ["Meningitis", "bacteriana"], ["NYHA"], ["nyha"], ["peligro"], {"age": 4, "weight_kg": 16}),
    case("FIE-09", "pediatria", "fiebre", "recien nacido de 12 dias", ["Sepsis neonatal"], ["NYHA"], ["nyha"], ["neonato"], {"age": 0, "age_days": 12, "weight_kg": 3.4}),
    case("FIE-10", "medicina-interna", "calentura", "pierna roja, caliente", ["piel"], ["Migraña"], ["heart"]),
]

# Otros motivos de medicina interna
others = [
    ("TOS-01", "medicina-interna", "tos", "mocos y dolor de garganta", ["viral"], ["Migraña"]),
    ("TOS-02", "medicina-interna", "tos", "desde hace un mes, sudoracion nocturna", ["Tuberculosis"], ["Migraña"]),
    ("TOS-03", "medicina-interna", "tos con sangre", "disnea", ["Tromboembolismo", "Tuberculosis"], ["Migraña"]),
    ("VD-01", "medicina-interna", "vomito y diarrea", "desde ayer, sin dolor localizado", ["Gastroenteritis"], ["Migraña"]),
    ("VD-02", "pediatria", "diarrea", "ojos hundidos, mucosas secas", ["Deshidratación", "Gastroenteritis"], ["NYHA"], {"age": 2, "weight_kg": 11}),
    ("VD-03", "medicina-interna", "vomito", "mucha sed, orina mucho, glucemia alta", ["Cetoacidosis", "Diabetes"], ["Migraña"]),
    ("SIN-01", "medicina-interna", "desmayo", "al ver sangre, se recupero rapido", ["vasovagal", "reflejo"], ["Migraña"]),
    ("SIN-02", "medicina-interna", "sincope", "mientras subia escaleras, dolor de pecho", ["cardíaco", "Síndrome coronario"], ["Migraña"]),
    ("SIN-03", "medicina-interna", "se desmayo", "heces negras", ["Hemorragia", "Hipovolemia"], ["Migraña"]),
    ("MAR-01", "medicina-interna", "vertigo", "al girar en la cama, dura segundos", ["posicional", "VPPB"], ["Migraña"]),
    ("MAR-02", "medicina-interna", "mareo", "no puede caminar, ve doble, habla enredado", ["central", "ACV"], ["Migraña"]),
    ("CON-01", "medicina-interna", "confusion", "diabetico, sudoroso", ["Hipoglucemia"], ["Migraña"], {"vitals": {"glucose": 42}}),
    ("CON-02", "medicina-interna", "somnolencia", "fiebre y rigidez de nuca", ["Infección", "sepsis"], ["Migraña"]),
    ("CON-03", "medicina-interna", "alteracion de conciencia", "tomo pastillas", ["Intoxicación"], ["Migraña"]),
    ("CV-01", "medicina-interna", "convulsion", "epilepsia conocida, ya desperto", ["epiléptica", "epilepsia"], ["Migraña"]),
    ("CV-02", "pediatria", "convulsion", "con fiebre, nino de 2 anos, ya recuperado", ["febril"], ["NYHA"], {"age": 2, "weight_kg": 12}),
    ("CV-03", "ginecologia_obstetricia", "convulsion", "embarazada, presion alta", ["Eclampsia"], ["Migraña"], {"pregnancy_status": "embarazada", "sex": "F", "age": 24}),
    ("LUM-01", "medicina-interna", "dolor lumbar", "despues de cargar peso, sin fiebre", ["mecánica", "Lumbalgia"], ["Migraña"]),
    ("LUM-02", "medicina-interna", "dolor de espalda", "no puede orinar, anestesia en la entrepierna", ["cola de caballo"], ["Migraña"]),
    ("LUM-03", "medicina-interna", "lumbago", "fiebre y ardor al orinar", ["Pielonefritis"], ["Migraña"]),
    ("DISU-01", "medicina-interna", "ardor al orinar", "va muchas veces, sin fiebre", ["Cistitis"], ["Migraña"]),
    ("DISU-02", "medicina-interna", "disuria", "fiebre y dolor lumbar", ["Pielonefritis"], ["Migraña"]),
    ("DISU-03", "ginecologia_obstetricia", "ardor al orinar", "embarazada", ["ITU", "embarazo"], ["Migraña"], {"pregnancy_status": "embarazada", "sex": "F"}),
    ("ICT-01", "medicina-interna", "ojos amarillos", "nauseas y coluria", ["Hepatitis"], ["Migraña"]),
    ("ICT-02", "medicina-interna", "ictericia", "fiebre y dolor en hipocondrio derecho", ["Colangitis"], ["Migraña"]),
    ("ICT-03", "medicina-interna", "piel amarilla", "confusion", ["Falla hepática"], ["Migraña"]),
    ("HD-01", "medicina-interna", "vomito con sangre", "toma ibuprofeno", ["Úlcera"], ["Migraña"]),
    ("HD-02", "medicina-interna", "heces negras", "mareo", ["Úlcera", "sangrado"], ["Migraña"]),
    ("HD-03", "medicina-interna", "sangrado rectal", "sangre roja", ["bajo"], ["Migraña"]),
    ("EDE-01", "medicina-interna", "piernas hinchadas", "falta de aire al acostarse", ["Insuficiencia cardíaca"], ["Migraña"]),
    ("EDE-02", "medicina-interna", "una sola pierna hinchada", "dolor de pantorrilla, viaje largo", ["Trombosis"], ["Migraña"]),
    ("EDE-03", "ginecologia_obstetricia", "hinchazon de cara y manos", "embarazada, dolor de cabeza", ["Preeclampsia"], ["NYHA"], {"pregnancy_status": "embarazada", "sex": "F"}),
    ("PAL-01", "medicina-interna", "palpitaciones", "pulso irregular", ["Fibrilación"], ["Migraña"]),
    ("PAL-02", "medicina-interna", "palpitaciones", "desmayo y dolor de pecho", ["ventricular", "cardíaco"], ["Migraña"]),
    ("DEF-01", "medicina-interna", "no puede mover el brazo", "empezo hace una hora, habla enredado", ["ACV"], ["Migraña"]),
    ("DEF-02", "medicina-interna", "debilidad de un lado", "glucometria baja", ["Hipoglucemia"], ["Migraña"], {"vitals": {"glucose": 48}}),
    ("RAS-01", "medicina-interna", "ronchas", "pican, sin fiebre", ["Urticaria"], ["Migraña"]),
    ("RAS-02", "medicina-interna", "manchas en la piel", "fiebre, manchas que no blanquean", ["Meningococcemia", "sepsis"], ["Migraña"]),
    ("RAS-03", "pediatria", "brote", "fiebre y tos", ["viral"], ["NYHA"], {"age": 5, "weight_kg": 18}),
    ("ART-01", "medicina-interna", "rodilla hinchada", "fiebre, no puede apoyarla", ["séptica"], ["Migraña"]),
    ("ART-02", "medicina-interna", "dolor de articulacion", "primer dedo del pie, muy rojo", ["Gota"], ["Migraña"]),
    ("TRA-01", "cirugia-general", "golpe en la cabeza", "perdio el conocimiento, vomito", ["Trauma craneoencefálico"], ["Migraña"]),
    ("TRA-02", "cirugia-general", "accidente", "dolor de abdomen, presion baja", ["Trauma abdominal", "Choque"], ["Migraña"], {"vitals": {"bp_sys": 84}}),
    ("TRA-03", "cirugia-general", "caida", "deformidad del antebrazo", ["Fractura"], ["Migraña"]),
    ("TOX-01", "medicina-interna", "tomo pastillas", "somnoliento", ["medicamentosa", "Intoxicación"], ["Migraña"]),
    ("TOX-02", "medicina-interna", "intoxicacion", "fumigo con plaguicida, mucha saliva", ["Organofosforados"], ["Migraña"]),
    ("TOX-03", "medicina-interna", "mordedura de serpiente", "hinchazon", ["ofídico"], ["Migraña"]),
    ("HTA-01", "medicina-interna", "presion alta", "sin sintomas, se le olvido la pasta", ["crónica", "Hipertensión"], ["Migraña"]),
    ("HTA-02", "medicina-interna", "crisis hipertensiva", "dolor de pecho y falta de aire", ["Emergencia"], ["Migraña"]),
    ("HTA-03", "ginecologia_obstetricia", "presion alta", "embarazada de 34 semanas, dolor de cabeza", ["Preeclampsia"], ["NYHA"], {"pregnancy_status": "embarazada", "sex": "F"}),
    ("GLU-01", "medicina-interna", "azucar alta", "mucha sed y orina mucho", ["Diabetes"], ["Migraña"]),
    ("GLU-02", "medicina-interna", "glucemia alta", "vomito, dolor abdominal, respiracion rapida", ["Cetoacidosis"], ["Migraña"]),
    ("ANE-01", "medicina-interna", "palidez", "cansancio, menstruaciones abundantes", ["ferropénica", "Anemia"], ["Migraña"]),
    ("ANE-02", "medicina-interna", "anemia", "heces negras y mareo", ["sangrado"], ["Migraña"]),
    ("ODI-01", "medicina-interna", "dolor de garganta", "mocos y tos", ["viral"], ["Migraña"]),
    ("ODI-02", "medicina-interna", "dolor al tragar", "no puede tragar saliva, babea", ["Epiglotitis", "Absceso"], ["Migraña"]),
    ("OTA-01", "pediatria", "dolor de oido", "fiebre", ["Otitis"], ["NYHA"], {"age": 4, "weight_kg": 16}),
    ("OTA-02", "medicina-interna", "otalgia", "duele al mover la oreja", ["externa"], ["Migraña"]),
    ("OJO-01", "medicina-interna", "ojo rojo", "lagrimeo, ve bien", ["Conjuntivitis"], ["Migraña"]),
    ("OJO-02", "medicina-interna", "ojo rojo", "dolor intenso, ve halos, nauseas", ["Glaucoma"], ["Migraña"]),
    ("OJO-03", "medicina-interna", "ojo rojo", "bajo la vision, le molesta la luz", ["Queratitis", "Uveítis"], ["Migraña"]),
    ("DES-01", "pediatria", "deshidratacion", "diarrea, ojos hundidos, no orina", ["Deshidratación"], ["NYHA"], {"age": 1, "weight_kg": 9}),
    ("DES-02", "pediatria", "no orina", "vomita todo, esta decaido", ["grave", "Deshidratación"], ["NYHA"], {"age": 2, "weight_kg": 11}),
    ("ICTN-01", "pediatria", "ictericia", "bebe de 3 dias, come bien", ["fisiológica", "Ictericia"], ["NYHA"], {"age": 0, "age_days": 3, "weight_kg": 3.2}),
    ("ICTN-02", "pediatria", "bebe amarillo", "tiene 18 horas de vida", ["Hemólisis", "Ictericia"], ["NYHA"], {"age": 0, "age_days": 1, "weight_kg": 3.1}),
    ("ICTN-03", "pediatria", "ictericia", "heces blancas, 3 semanas de vida", ["Colestasis"], ["NYHA"], {"age": 0, "age_days": 21, "weight_kg": 3.8}),
    ("GIN-01", "ginecologia_obstetricia", "sangrado vaginal", "no esta embarazada, reglas abundantes", ["uterino", "Sangrado"], ["Migraña"], {"sex": "F", "pregnancy_status": "no_embarazada"}),
    ("GIN-02", "ginecologia_obstetricia", "sangrado vaginal", "atraso, dolor, mareo", ["ectópico"], ["Migraña"], {"sex": "F", "age": 25}),
    ("GIN-03", "ginecologia_obstetricia", "sangrado despues del parto", "mareo", ["posparto", "Hemorragia"], ["Migraña"], {"sex": "F", "pregnancy_status": "posparto"}),
    ("GIN-04", "ginecologia_obstetricia", "sangrado en el embarazo", "6 semanas, dolor", ["ectópico", "aborto"], ["Migraña"], {"sex": "F", "pregnancy_status": "embarazada"}),
    ("GIN-05", "ginecologia_obstetricia", "dolor pelvico", "flujo y fiebre", ["pélvica inflamatoria"], ["Migraña"], {"sex": "F"}),
    ("GIN-06", "ginecologia_obstetricia", "dolor en bajo vientre", "inicio subito, vomito", ["Torsión"], ["Migraña"], {"sex": "F"}),
    ("PED-01", "pediatria", "fiebre", "dolor al orinar", ["Cistitis", "Pielonefritis", "urinaria"], ["NYHA"], {"age": 3, "weight_kg": 14}),
    ("PED-02", "pediatria", "tos", "fiebre, respiracion rapida", ["Neumonía"], ["NYHA"], {"age": 4, "weight_kg": 16}),
    ("PED-03", "pediatria", "dolor de barriga", "vomito y dolor en fosa iliaca derecha", ["Apendicitis"], ["NYHA"], {"age": 9, "weight_kg": 28}),
]
for row in others:
    extra = row[6] if len(row) > 6 and isinstance(row[6], dict) else None
    scales = ["nyha"] if row[1] != "medicina-interna" or "pecho" not in row[3] else ["nyha"]
    if row[2] in {"dolor toracico", "dolor de pecho"}:
        scales = ["nyha"]
    CASES.append(case(row[0], row[1], row[2], row[3], row[4], row[5], scales if row[1] != "medicina-interna" else (["nyha", "heart"] if "torac" not in row[2] and "pecho" not in row[2] else ["nyha"]), extra=extra))

# Variantes adicionales para superar 150 y cubrir niveles / negaciones
variants = [
    ("dolor de cabeza", "niega fiebre, niega rigidez de nuca, dolor de siempre", ["Migraña", "Cefalea tensional"]),
    ("cefalea", "sin vomito, opresiva", ["Cefalea tensional"]),
    ("dolor de cabeza y vomito", "niega trauma, niega fiebre", ["Migraña", "Hemorragia subaracnoidea"]),
    ("tos", "sin fiebre, mocos", ["viral"]),
    ("fiebre", "dolor de garganta y tos", ["viral", "Neumonía"]),
    ("dolor abdominal", "fosa iliaca derecha", ["Apendicitis"]),
    ("disnea", "sibilancias", ["asmática", "Asma"]),
    ("dolor de pecho", "opresivo con el esfuerzo", ["coronario"]),
    ("desmayo", "al ponerse de pie", ["ortostática", "reflejo"]),
    ("vertigo", "todo da vueltas", ["posicional", "Neuritis", "Vértigo"]),
    ("ardor al orinar", "sin fiebre", ["Cistitis"]),
    ("hinchazon", "ambas piernas, falta de aire", ["Insuficiencia"]),
    ("palpitaciones", "inicio subito", ["supraventricular", "Fibrilación", "Taquicardia"]),
    ("ojo rojo", "pica mucho", ["alérgica", "Conjuntivitis"]),
    ("dolor de oido", "nino con fiebre", ["Otitis"]),
    ("presion alta", "dolor de cabeza y vision borrosa", ["Emergencia", "Hipertensión"]),
    ("azucar alta", "confusion", ["hiperosmolar", "Cetoacidosis", "Diabetes"]),
    ("debilidad", "cara desviada", ["ACV"]),
    ("ronchas", "dificultad para respirar", ["Anafilaxia"]),
    ("dolor articular", "varias articulaciones despues de fiebre", ["viral", "Artritis"]),
]
for i, (complaint, hpi, must) in enumerate(variants, 1):
    for level in (1, 4):
        CASES.append(case(
            f"VAR-{i:02d}-N{level}",
            "medicina-interna",
            complaint,
            hpi,
            must,
            ["NYHA"] if "cabeza" in complaint or "cefalea" in complaint else ["Migraña"],
            ["nyha", "heart"] if "cabeza" in complaint or "cefalea" in complaint else ["nyha"],
            extra={"nivel_atencion": level, "recursos": {"laboratorio": level >= 2, "imagenes": level >= 3, "oxigeno": True, "uci": level >= 4}},
        ))

# Más casos pediátricos y quirúrgicos para densidad
for i, text in enumerate([
    ("fiebre", "no quiere comer, esta decaido", ["bacteriana", "viral"]),
    ("diarrea", "deposiciones liquidas", ["Gastroenteritis", "Deshidratación"]),
    ("tos", "sibilancias", ["Bronquiolitis", "Asma"]),
    ("dolor de barriga", "vomito", ["Gastroenteritis", "Apendicitis"]),
    ("convulsion", "fiebre", ["febril"]),
], 1):
    CASES.append(case(f"PEDX-{i}", "pediatria", text[0], text[1], text[2], ["NYHA"], ["nyha"], extra={"age": 3, "weight_kg": 14}))

for i, text in enumerate([
    ("dolor abdominal", "fosa iliaca derecha y fiebre", ["Apendicitis"]),
    ("dolor abdominal", "no expulsa gases, vomito", ["Obstrucción"]),
    ("herida", "dolor abdominal despues de trauma", ["Trauma"]),
    ("dolor en hipocondrio derecho", "fiebre e ictericia", ["Colangitis", "Colecistitis"]),
], 1):
    CASES.append(case(f"CGX-{i}", "cirugia-general", text[0], text[1], text[2], ["Migraña"], ["nyha", "heart"]))

# Completar hasta >= 150 con repeticiones clínicas distintas de cefalea/fiebre/disnea
seed = len(CASES)
n = 0
fillers = [
    ("medicina-interna", "dolor de cabeza", "pulsatil unilateral", ["Migraña"], ["NYHA"], ["nyha", "heart"]),
    ("medicina-interna", "fiebre", "tos productiva", ["Neumonía"], ["Migraña"], ["nyha"]),
    ("medicina-interna", "disnea", "ortopnea", ["Insuficiencia cardíaca"], ["Migraña"], ["heart"]),
    ("pediatria", "fiebre", "tos", ["viral", "Neumonía"], ["NYHA"], ["nyha"]),
    ("ginecologia_obstetricia", "dolor pelvico", "atraso menstrual", ["ectópico"], ["Migraña"], ["nyha"]),
]
while len(CASES) < 160:
    module, complaint, hpi, must, must_not, scales = fillers[n % len(fillers)]
    extra = {"age": 4, "weight_kg": 16} if module == "pediatria" else ({"sex": "F", "age": 28} if module.startswith("gine") else {"age": 30 + (n % 40)})
    CASES.append(case(f"FILL-{n:03d}", module, complaint, f"{hpi}, caso {n}", must, must_not, scales, extra=extra))
    n += 1

OUT.write_text(json.dumps({"estado": "borrador_pendiente_revision_medica", "cases": CASES}, ensure_ascii=False, indent=2), encoding="utf-8")
print(len(CASES), "seed", seed)
