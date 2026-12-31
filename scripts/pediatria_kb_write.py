"""Escribe catálogo, RAG de motivos y viñetas de Pediatría."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_COMPLAINTS = ROOT / "knowledge-base" / "clinical" / "chief_complaints_pediatria.json"
OUT_VIGNETTES = ROOT / "knowledge-base" / "clinical" / "eval_vignettes_pediatria.json"
RAG_DIR = ROOT / "knowledge-base" / "sources" / "pediatria" / "motivos-consulta"


def write_markdown(complaint: dict) -> None:
    RAG_DIR.mkdir(parents=True, exist_ok=True)
    fuentes = complaint.get("sources") or []
    lines = [
        "---",
        f"id: motivo-{complaint['id']}",
        "modulo: pediatria",
        "especialidad: motivos_consulta",
        f"sindrome: {complaint['id']}",
        "tipo: abordaje",
        "poblacion: pediatrico_y_neonatal",
        "fuentes:",
    ]
    for src in fuentes:
        lines.append(f"  - nombre: \"{src['nombre']}\"")
        lines.append(f"    organizacion: \"{src['organizacion']}\"")
        lines.append(f"    anio: {src['anio']}")
        lines.append(f"    url: \"{src['url']}\"")
        lines.append(f"    licencia: \"{src['licencia']}\"")
        if src.get("version_fecha"):
            lines.append(f"    version_fecha: \"{src['version_fecha']}\"")
    lines += [
        "version: \"0.2\"",
        "fecha_revision: \"2026-12-29\"",
        "estado: borrador_pendiente_revision_medica",
        "idioma: es",
        "---",
        "",
        f"# {complaint['label']}: abordaje pediátrico",
        "",
        "> Borrador de apoyo a la decisión clínica, pendiente de revisión médica. No sustituye el juicio presencial.",
        "",
        "## Diagnósticos diferenciales",
        "",
    ]
    for diff in complaint.get("differentials") or []:
        kind = "no omitir" if diff.get("kind") == "cant_miss" else "frecuente"
        lines.append(f"- **{diff['name']}** ({kind}): {diff.get('reasoning')}. Estudio sugerido: {diff.get('suggested_test')}.")
    lines += ["", "## Banderas rojas", ""]
    for flag in complaint.get("red_flags") or []:
        lines.append(f"- **{flag['label']}**: {flag.get('reason')} Acción: {flag.get('action')}")
    lines += ["", "## Escalas sugeridas (opcionales)", ""]
    for scale in complaint.get("scales") or []:
        lines.append(f"- **{scale['id']}**: {scale.get('reason')} No es obligatoria.")
    if not complaint.get("scales"):
        lines.append("- No hay una escala imprescindible. El análisis no depende de escalas.")
    lines += ["", "## Preguntas clave", ""]
    for q in complaint.get("questions") or []:
        lines.append(f"- {q}")
    lines += ["", "## Qué hacer ahora y cuándo remitir", ""]
    management = complaint.get("management") or {}
    for key in ("now", "level1", "level4", "refer"):
        for item in management.get(key) or []:
            lines.append(f"- {item}")
    lines += ["", "## Fuentes", ""]
    for src in fuentes:
        extra = f" Versión o fecha: {src['version_fecha']}." if src.get("version_fecha") else ""
        lines.append(f"- {src['nombre']}. {src['organizacion']}. {src['anio']}. {src['url']}.{extra}")
    lines.append("")
    (RAG_DIR / f"{complaint['id']}.md").write_text("\n".join(lines), encoding="utf-8")


def case(id_, complaint, hpi, must, must_not, flags, extra):
    payload = {"sex": "M", "chief_complaint": complaint, "history_present_illness": hpi, "age": 3, "weight_kg": 14}
    payload.update(extra or {})
    return {
        "id": id_,
        "module": "pediatria",
        "input": payload,
        "must_include": must,
        "must_not_include": must_not,
        "must_not_scales": ["nyha", "heart", "curb65"],
        "must_flags": flags,
    }


def vignettes():
    rows = []
    data = [
        ("PEDN-01", "bronquiolitis", "lactante de 8 meses, primer episodio de sibilancias, mocos, come menos", ["Bronquiolitis"], ["EPOC", "NYHA"], [], {"age": 0, "age_months": 8, "weight_kg": 8}),
        ("PEDN-02", "bronquiolitis", "tiene 6 semanas, sibilancias, dejo de respirar y se puso morado", ["Bronquiolitis"], ["EPOC", "NYHA"], ["apnea"], {"age": 0, "age_months": 1, "age_days": 42, "weight_kg": 4.2, "vitals": {"spo2": 88}}),
        ("PEDN-03", "crisis asmatica", "asma conocida, sibilancias recurrentes, no puede hablar frases", ["asma"], ["EPOC", "NYHA"], ["Crisis grave"], {"age": 7, "weight_kg": 22, "vitals": {"spo2": 90}}),
        ("PEDN-04", "crisis asmatica", "pitos despues de correr, ya le habia pasado, mejora con inhalador", ["asma"], ["EPOC", "NYHA"], [], {"age": 9, "weight_kg": 28}),
        ("PEDN-05", "tos perruna", "estridor en reposo, tos de perro, inicio en la noche", ["Crup"], ["Migraña", "NYHA"], ["Estridor"], {"age": 2, "weight_kg": 12}),
        ("PEDN-06", "estridor", "babea, posicion de tripode, aspecto toxico, fiebre alta", ["Epiglotitis"], ["Migraña"], ["babeo"], {"age": 4, "weight_kg": 16}),
        ("PEDN-07", "neumonia", "tos, fiebre, respiracion rapida, tiraje", ["Neumonía"], ["Migraña", "NYHA"], [], {"age": 3, "weight_kg": 14}),
        ("PEDN-08", "neumonia", "no puede beber, quejido, saturacion baja", ["Neumonía grave"], ["Migraña"], ["hipoxemia"], {"age": 2, "weight_kg": 11, "vitals": {"spo2": 86}}),
        ("PEDN-09", "diarrea", "deposiciones liquidas desde ayer, ojos hundidos, mucosas secas", ["Gastroenteritis", "Deshidratación"], ["Apendicitis", "NYHA"], ["Deshidratación"], {"age": 2, "weight_kg": 11}),
        ("PEDN-10", "diarrea", "sangre en las heces, fiebre, decaido", ["sangre"], ["Migraña"], ["sangre"], {"age": 3, "weight_kg": 13}),
        ("PEDN-11", "diarrea", "dolor intermitente, letargo entre episodios, heces en jalea de grosella", ["Invaginación"], ["Migraña"], [], {"age": 1, "weight_kg": 9}),
        ("PEDN-12", "desnutricion", "muy delgado, edema en ambos pies, no quiere comer", ["Desnutrición aguda grave"], ["Migraña"], ["Desnutrición"], {"age": 2, "weight_kg": 7}),
        ("PEDN-13", "bajo peso", "muy delgado, sin edema, come poco", ["moderada", "Desnutrición"], ["Migraña"], [], {"age": 3, "weight_kg": 10}),
        ("PEDN-14", "convulsion febril", "nino de 2 anos, crisis con fiebre, generalizada, ya se recupero", ["febril simple"], ["Migraña"], [], {"age": 2, "weight_kg": 12}),
        ("PEDN-15", "convulsion", "con fiebre, rigidez de nuca, no despierta bien", ["Meningitis"], ["Migraña"], ["meníngeos"], {"age": 3, "weight_kg": 14}),
        ("PEDN-16", "convulsion", "sigue convulsionando, mas de 5 minutos", ["Estado epiléptico"], ["Migraña"], ["prolongada"], {"age": 4, "weight_kg": 16}),
        ("PEDN-17", "cetoacidosis", "mucha sed, orina mucho, vomito, respiracion rapida y profunda, aliento a frutas", ["Cetoacidosis"], ["Migraña"], ["cetoacidosis"], {"age": 8, "weight_kg": 26, "vitals": {"glucose": 410}}),
        ("PEDN-18", "azucar alta", "orina mucho, mucha sed, bajo de peso, sin vomito", ["Diabetes"], ["Migraña"], [], {"age": 10, "weight_kg": 32, "vitals": {"glucose": 280}}),
        ("PEDN-19", "sepsis", "fiebre, extremidades frias, llenado capilar lento, decaido", ["Sepsis"], ["Migraña"], ["perfusión"], {"age": 4, "weight_kg": 16}),
        ("PEDN-20", "manchas que no blanquean", "fiebre, petequias, aspecto toxico", ["Sepsis"], ["Migraña"], ["perfusión"], {"age": 5, "weight_kg": 18}),
        ("PEDN-21", "dengue", "zona de dengue, fiebre, dolor de cuerpo, sin vomito", ["Dengue sin signos"], ["Migraña"], [], {"age": 6, "weight_kg": 20}),
        ("PEDN-22", "dengue", "zona de dengue, dolor de barriga intenso, vomitos persistentes, letargo", ["signos de alarma"], ["Migraña"], ["alarma"], {"age": 7, "weight_kg": 22}),
        ("PEDN-23", "fiebre en menor de 3 meses", "tiene 40 dias, fiebre, luce bien", ["Infección bacteriana invasora"], ["Migraña"], ["3 meses"], {"age": 0, "age_days": 40, "age_months": 1, "weight_kg": 4.5, "vitals": {"temp": 38.4}}),
        ("PEDN-24", "fiebre en lactante menor", "2 meses, fiebre, fontanela abombada, irritable", ["Meningitis"], ["Migraña"], [], {"age": 0, "age_months": 2, "weight_kg": 5}),
        ("PEDN-25", "infeccion urinaria", "fiebre sin foco, orina fetida, 10 meses", ["urinaria"], ["Migraña"], [], {"age": 0, "age_months": 10, "weight_kg": 9}),
        ("PEDN-26", "dolor al orinar", "fiebre, dolor lumbar, vomito", ["Pielonefritis"], ["Migraña"], [], {"age": 5, "weight_kg": 18}),
        ("PEDN-27", "dolor de barriga", "dolor en fosa iliaca derecha, vomito, fiebre", ["Apendicitis"], ["Migraña"], [], {"age": 9, "weight_kg": 28}),
        ("PEDN-28", "vomito bilioso", "vomito verde, abdomen distendido", ["Obstrucción"], ["Migraña"], ["bilioso"], {"age": 1, "weight_kg": 9}),
        ("PEDN-29", "dolor de barriga", "dolor escrotal subito, vomito", ["Torsión"], ["Migraña"], ["Torsión"], {"age": 12, "weight_kg": 40}),
        ("PEDN-30", "ictericia prolongada", "3 semanas, heces blancas, orina oscura", ["Colestasis"], ["Migraña"], ["acólicas"], {"age": 0, "age_days": 21, "weight_kg": 3.8}),
        ("PEDN-31", "bebe morado", "recien nacido de 2 dias, lengua morada, quejido", ["Cardiopatía"], ["Migraña"], ["Cianosis"], {"age": 0, "age_days": 2, "weight_kg": 3.1}),
        ("PEDN-32", "recien nacido que respira mal", "prematuro, quejido, tiraje", ["membrana hialina"], ["Migraña"], ["quejido"], {"age": 0, "age_days": 1, "weight_kg": 1.8, "gestational_age_weeks": 32}),
        ("PEDN-33", "soplo cardiaco", "se cansa al mamar, suda, no sube de peso", ["Cardiopatía"], ["Migraña"], ["fatiga"], {"age": 0, "age_months": 3, "weight_kg": 4.5}),
        ("PEDN-34", "soplo cardiaco", "control de nino sano, soplo, crece bien, sin sintomas", ["inocente"], ["Migraña"], [], {"age": 4, "weight_kg": 16}),
        ("PEDN-35", "hinchazon de parpados", "orina color coca cola, orina poco, presion alta", ["nefrítico"], ["Migraña"], ["Oliguria"], {"age": 6, "weight_kg": 20}),
        ("PEDN-36", "orina espumosa", "parpados hinchados al despertar, edema", ["nefrótico"], ["Migraña"], [], {"age": 5, "weight_kg": 18}),
        ("PEDN-37", "orina poco", "despues de diarrea con sangre, palido", ["hemolítico"], ["Migraña"], ["Oliguria"], {"age": 3, "weight_kg": 14}),
        ("PEDN-38", "palidez", "cansancio, come poco, sin fiebre", ["ferropénica"], ["Migraña"], [], {"age": 3, "weight_kg": 13}),
        ("PEDN-39", "moretones", "petequias, fiebre, dolor de huesos, palido", ["Leucemia"], ["Migraña"], ["Petequias"], {"age": 4, "weight_kg": 16}),
        ("PEDN-40", "sangrado de nariz", "moretones, sangrado de encias, sin trauma", ["Trombocitopenia"], ["Migraña"], [], {"age": 6, "weight_kg": 20}),
        ("PEDN-41", "pupila blanca", "en las fotos un ojo se ve blanco", ["Retinoblastoma"], ["Migraña"], ["oncológica"], {"age": 2, "weight_kg": 12}),
        ("PEDN-42", "masa", "masa abdominal, orina con sangre", ["Tumor abdominal"], ["Migraña"], ["oncológica"], {"age": 3, "weight_kg": 14}),
        ("PEDN-43", "dolor de huesos", "dolor de noche, cojera, fiebre, palidez", ["Leucemia"], ["Migraña"], [], {"age": 5, "weight_kg": 18}),
        ("PEDN-44", "moretones raros", "bebe de 4 meses con moretones, la historia no cuadra", ["Maltrato"], ["Migraña"], ["incompatible"], {"age": 0, "age_months": 4, "weight_kg": 6}),
        ("PEDN-45", "sospecha de abuso", "flujo, relato de abuso sexual", ["Abuso sexual"], ["Migraña"], [], {"age": 8, "sex": "F", "weight_kg": 25}),
        ("PEDN-46", "adolescente", "se quiere morir, pensamientos de muerte", ["salud mental"], ["Migraña"], ["suicida"], {"age": 15, "sex": "F", "weight_kg": 50}),
        ("PEDN-47", "no le ha llegado la regla", "adolescente, relaciones sexuales, atraso menstrual", ["Embarazo"], ["Migraña"], [], {"age": 16, "sex": "F", "weight_kg": 52}),
        ("PEDN-48", "dolor testicular", "adolescente, dolor subito de un testiculo", ["Torsión"], ["Migraña"], ["testicular"], {"age": 14, "weight_kg": 48}),
        ("PEDN-49", "vacunas", "carne de vacunas, esquema incompleto, 4 meses", ["incompleto"], ["Migraña"], [], {"age": 0, "age_months": 4, "weight_kg": 6.5}),
        ("PEDN-50", "vacunacion", "despues de la vacuna, estridor, dificultad para respirar", ["Evento adverso"], ["Migraña"], [], {"age": 1, "weight_kg": 10}),
        ("PEDN-51", "no camina", "tiene 20 meses y no camina", ["Retraso"], ["Migraña"], [], {"age": 1, "age_months": 20, "weight_kg": 10}),
        ("PEDN-52", "dejo de hablar", "ya hablaba y dejo de hablar, regresion", ["Regresión"], ["Migraña"], ["Regresión"], {"age": 3, "weight_kg": 14}),
        ("PEDN-53", "cojera", "fiebre, no apoya la pierna, cadera", ["Artritis séptica"], ["Migraña"], ["no apoya"], {"age": 4, "weight_kg": 16}),
        ("PEDN-54", "no quiere caminar", "despues de un virus, apoya, sin fiebre", ["Sinovitis"], ["Migraña"], [], {"age": 5, "weight_kg": 18}),
        ("PEDN-55", "fiebre y ronchas", "fiebre de 5 dias, ojos rojos sin pus, labios fisurados, manos hinchadas", ["Kawasaki"], ["Migraña"], ["5 días"], {"age": 3, "weight_kg": 14}),
        ("PEDN-56", "brote y fiebre", "consolable, mocos, brote, sin petequias", ["viral"], ["Migraña"], [], {"age": 4, "weight_kg": 16}),
        ("PEDN-57", "dolor de cabeza", "vomito al despertar, cefalea matutina", ["intracraneana"], ["NYHA"], ["matutina"], {"age": 8, "weight_kg": 26}),
        ("PEDN-58", "cefalea", "fiebre, rigidez de nuca", ["Meningitis"], ["NYHA"], ["Meningitis"], {"age": 7, "weight_kg": 22}),
        ("PEDN-59", "tomo pastillas", "se tomo las pastillas de la abuela, somnoliento", ["medicamentosa"], ["Migraña"], ["conciencia"], {"age": 2, "weight_kg": 12}),
        ("PEDN-60", "intoxicacion", "tomo kerosene, tos y dificultad para respirar", ["Hidrocarburo"], ["Migraña"], [], {"age": 2, "weight_kg": 11}),
        ("PEDN-61", "estrenimiento", "heces duras, dolor al obrar, fisura", ["funcional"], ["Migraña"], [], {"age": 4, "weight_kg": 16}),
        ("PEDN-62", "no hace popo", "estrenimiento, no expulso meconio, distension", ["Hirschsprung"], ["Migraña"], [], {"age": 1, "weight_kg": 8}),
        ("PEDN-63", "vomito en proyectil", "bebe de 5 semanas, vomito en proyectil, no sube de peso", ["píloro"], ["Migraña"], ["proyectil"], {"age": 0, "age_days": 35, "weight_kg": 4}),
        ("PEDN-64", "vomito bilioso", "vomito verde, abdomen distendido", ["Obstrucción"], ["Migraña"], ["bilioso"], {"age": 0, "age_months": 2, "weight_kg": 5}),
        ("PEDN-65", "fiebre sin foco", "lactante de 10 meses, fiebre, sin mocos, consolable", ["urinaria"], ["Migraña"], [], {"age": 0, "age_months": 10, "weight_kg": 9}),
        ("PEDN-66", "fiebre prolongada", "lleva 5 dias de fiebre", ["Kawasaki"], ["Migraña"], ["5 días"], {"age": 2, "weight_kg": 12}),
        ("PEDN-67", "fiebre", "nino de 2 anos, mocos, consolable, nivel 1", ["viral"], ["NYHA"], [], {"age": 2, "weight_kg": 12, "nivel_atencion": 1}),
        ("PEDN-68", "bronquiolitis", "lactante con sibilancias, nivel 4, saturacion 91", ["Bronquiolitis"], ["EPOC"], [], {"age": 1, "weight_kg": 9, "nivel_atencion": 4, "vitals": {"spo2": 91}}),
        ("PEDN-69", "diarrea", "primer nivel, puede beber, sin sangre", ["Gastroenteritis"], ["Migraña"], [], {"age": 2, "weight_kg": 11, "nivel_atencion": 1}),
        ("PEDN-70", "cetoacidosis", "cuarto nivel, somnoliento, glucemia alta, respiracion rapida y profunda", ["Cetoacidosis"], ["Migraña"], ["cetoacidosis"], {"age": 9, "weight_kg": 28, "nivel_atencion": 4, "vitals": {"glucose": 480}}),
    ]
    for row in data:
        rows.append(case(*row))
    return rows


def write_all(complaints):
    payload = {
        "version": "0.2",
        "estado": "borrador_pendiente_revision_medica",
        "idioma": "es",
        "modulo": "pediatria",
        "aviso": "Síntesis original de Pediatría para apoyo clínico offline. Pendiente de revisión médica.",
        "complaints": complaints,
    }
    OUT_COMPLAINTS.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    for item in complaints:
        write_markdown(item)
    cases = vignettes()
    OUT_VIGNETTES.write_text(json.dumps({"estado": "borrador_pendiente_revision_medica", "cases": cases}, ensure_ascii=False, indent=2), encoding="utf-8")
    sources = {(s["nombre"], s["anio"]) for item in complaints for s in item.get("sources") or []}
    diagnoses = sum(len(item.get("differentials") or []) for item in complaints)
    print(f"complaints={len(complaints)} diagnoses={diagnoses} vignettes={len(cases)} sources={len(sources)}")
