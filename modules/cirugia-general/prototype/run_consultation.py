#!/usr/bin/env python3
"""Prototipo local de consulta para el módulo Cirugía General (MedLocal).

Flujo: reglas deterministas (red_flags.yaml) -> escalas -> RAG con mapa explícito de síndromes
relacionados (SQLite FTS5/BM25) -> ensamblado de prompt -> borrador estructurado JSON + nota Markdown.
"""
import argparse
import datetime
import json
import re
import sqlite3
import unicodedata
from pathlib import Path
from typing import Any

try:
    import yaml  # type: ignore
except ImportError:  # pragma: no cover
    yaml = None

MOD_DIR = Path(__file__).resolve().parents[1]
DEFAULT_DB = Path(__file__).resolve().parent / "cirugia_general_rag.sqlite"
RULES_PATH = MOD_DIR / "rules/red_flags.yaml"
SYSTEM_PROMPT_PATH = MOD_DIR / "prompts/system.md"
TEMPLATE_PATH = MOD_DIR / "templates/nota_valoracion_quirurgica.md"

AI_BANNER = "BORRADOR GENERADO POR IA — PENDIENTE DE REVISIÓN MÉDICA"
UNCLASSIFIED = "sindrome_no_clasificado"
PHASES = ("preoperatoria", "intraoperatoria", "postoperatoria")

# ---------------------------------------------------------------------------
# Carga de reglas (PyYAML si está disponible; si no, parser mínimo del subconjunto usado)
# ---------------------------------------------------------------------------

def load_yaml_file(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    if yaml is not None:
        return yaml.safe_load(text)
    return _mini_yaml(text)


def _scalar(v: str) -> Any:
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        return v[1:-1]
    if v in ("true", "True"):
        return True
    if v in ("false", "False"):
        return False
    if v in ("null", "~", ""):
        return None
    if v.startswith("[") and v.endswith("]"):
        inner = v[1:-1].strip()
        return [] if not inner else [_scalar(x) for x in inner.split(",")]
    if v.startswith("{") and v.endswith("}"):
        obj = {}
        for part in v[1:-1].split(","):
            k, _, rv = part.partition(":")
            obj[k.strip().strip("\"'")] = _scalar(rv)
        return obj
    try:
        return int(v)
    except ValueError:
        try:
            return float(v)
        except ValueError:
            return v


def _mini_yaml(text: str) -> Any:
    lines = []
    for ln in text.splitlines():
        s = ln.strip()
        if not s or s.startswith("#"):
            continue
        lines.append((len(ln) - len(ln.lstrip(" ")), s))

    def block(i: int, ind: int):
        if lines[i][1].startswith("- "):
            arr = []
            while i < len(lines) and lines[i][0] == ind and lines[i][1].startswith("- "):
                item = lines[i][1][2:].strip()
                if ":" in item and not item.startswith(("{", "[")):
                    obj = {}
                    k, _, rv = item.partition(":")
                    i += 1
                    if rv.strip():
                        obj[k.strip()] = _scalar(rv)
                    elif i < len(lines) and lines[i][0] > ind:
                        obj[k.strip()], i = block(i, lines[i][0])
                    if i < len(lines) and lines[i][0] > ind and not lines[i][1].startswith("- "):
                        sub, i = block(i, lines[i][0])
                        obj.update(sub)
                    arr.append(obj)
                else:
                    arr.append(_scalar(item))
                    i += 1
            return arr, i
        obj = {}
        while i < len(lines) and lines[i][0] == ind and not lines[i][1].startswith("- "):
            k, _, rv = lines[i][1].partition(":")
            i += 1
            if rv.strip():
                obj[k.strip()] = _scalar(rv)
            elif i < len(lines) and lines[i][0] > ind:
                obj[k.strip()], i = block(i, lines[i][0])
            else:
                obj[k.strip()] = None
        return obj, i

    parsed, _ = block(0, lines[0][0])
    return parsed


# ---------------------------------------------------------------------------
# Utilidades y motor de reglas
# ---------------------------------------------------------------------------

def get_nested(data: dict, path: str) -> Any:
    cur: Any = data
    for part in path.split("."):
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        else:
            return None
    return cur


def eval_cond(case: dict, cond: dict) -> bool:
    if "all" in cond:
        return all(eval_cond(case, c) for c in cond["all"])
    if "any" in cond:
        return any(eval_cond(case, c) for c in cond["any"])
    val = get_nested(case, cond["field"])
    op = cond["op"]
    target = cond["value"]
    if op == "!=":
        # Un dato ausente se considera "distinto de" el valor indicado (p. ej., no hay infección de tejidos blandos registrada).
        return val != target
    if val is None:
        return False
    if op == "==":
        return val == target
    try:
        if op == "<":
            return float(val) < float(target)
        if op == "<=":
            return float(val) <= float(target)
        if op == ">":
            return float(val) > float(target)
        if op == ">=":
            return float(val) >= float(target)
    except (TypeError, ValueError):
        return False
    return False


def evaluate_rules(case: dict, rules_doc: dict) -> tuple[list[dict], list[dict]]:
    fired = []
    phase = case.get("fase")
    for r in rules_doc.get("rules", []):
        if phase not in r.get("phase", []):
            continue
        if eval_cond(case, r["triggers"]):
            fired.append({
                "id": r["id"], "label": r["label"], "severity": r["severity"], "source": "rule",
                "immediate_action": r["suggested_immediate_action"], "source_id": r["source_id"],
            })
    missing = []
    for m in rules_doc.get("missing_data_rules", []):
        if eval_cond(case, m["applies_when"]):
            val = get_nested(case, m["required_field"])
            if val is None or (isinstance(val, list) and len(val) == 0):
                missing.append({"id": m["id"], "field": m["required_field"], "reason": m["message"], "source_id": m["source_id"]})
    return fired, missing


# ---------------------------------------------------------------------------
# Sexo y edad
# ---------------------------------------------------------------------------

FERTILE_MIN, FERTILE_MAX = 15, 50  # mismo rango que MD_BETA_HCG (prototipo; revisar con médico)
FEMALE_ONLY_RE = re.compile(r"ginecol|embarazo|ect[oó]pic|beta-?hcg|anexial|ováric|ovár|transvaginal|p[eé]lvic[ao] inflamatoria|obstétr", re.I)
MALE_ONLY_RE = re.compile(r"test[ií]cul|escrot|torsión testicular|próstata", re.I)


def sex_of(case: dict) -> str | None:
    s = get_nested(case, "demografia.sexo")
    return s if s in ("M", "F") else None


def female_specific_applicable(case: dict) -> bool:
    if sex_of(case) != "F":
        return False
    age = get_nested(case, "demografia.edad")
    return age is not None and FERTILE_MIN <= int(age) <= FERTILE_MAX


def sex_incompatible(text: str, case: dict) -> bool:
    s = sex_of(case)
    if s != "F" and FEMALE_ONLY_RE.search(text):
        return True
    if s == "F" and not female_specific_applicable(case) and re.search(r"embarazo|ect[oó]pic|beta-?hcg", text, re.I):
        return True
    if s != "M" and MALE_ONLY_RE.search(text):
        return True
    return False


def strip_sex_incompatible_sentences(text: str, case: dict) -> str:
    parts = re.split(r"(?<=[.;])\s+", text)
    return " ".join(p for p in parts if not sex_incompatible(p, case))


# ---------------------------------------------------------------------------
# Síndromes: relacionados y temas perioperatorios generales permitidos por fase
# ---------------------------------------------------------------------------

RELATED_SYNDROMES: dict[str, list[str]] = {
    "apendicitis_aguda": ["infeccion_intraabdominal"],
    "colecistitis_aguda": ["colangitis_aguda", "lesion_via_biliar", "pancreatitis_aguda"],
    "colangitis_aguda": ["colecistitis_aguda", "lesion_via_biliar", "pancreatitis_aguda"],
    "lesion_via_biliar": ["colecistitis_aguda", "colangitis_aguda"],
    "pancreatitis_aguda": ["colangitis_aguda", "colecistitis_aguda"],
    "ulcera_peptica_perforada": ["infeccion_intraabdominal"],
    "diverticulitis_aguda": ["infeccion_intraabdominal", "emergencia_colorrectal"],
    "obstruccion_intestinal": ["hernia_complicada", "emergencia_colorrectal", "isquemia_mesenterica"],
    "hernia_complicada": ["obstruccion_intestinal"],
    "emergencia_colorrectal": ["obstruccion_intestinal", "diverticulitis_aguda"],
    "isquemia_mesenterica": ["aneurisma_aorta_roto", "obstruccion_intestinal"],
    "aneurisma_aorta_roto": ["isquemia_mesenterica"],
    "infeccion_intraabdominal": ["ulcera_peptica_perforada", "diverticulitis_aguda", "apendicitis_aguda"],
    "infeccion_tejidos_blandos": [],
    "trauma_y_laparoscopia": [],
    "sangrado_intraoperatorio": ["colecistitis_aguda", "lesion_via_biliar"],
    "fuga_anastomotica": ["infeccion_intraabdominal", "ileo_postoperatorio", "seguimiento_y_egreso"],
    "ileo_postoperatorio": ["fuga_anastomotica", "obstruccion_intestinal", "seguimiento_y_egreso"],
    "cierre_laparotomia_dehiscencia": ["infeccion_sitio_operatorio", "seguimiento_y_egreso"],
    "infeccion_sitio_operatorio": ["cierre_laparotomia_dehiscencia", "seguimiento_y_egreso", "infeccion_tejidos_blandos"],
    "sangrado_postoperatorio": ["seguimiento_y_egreso", "anticoagulacion_perioperatoria"],
    "tromboprofilaxis_tep": ["seguimiento_y_egreso"],
    "lesion_renal_postoperatoria": ["seguimiento_y_egreso"],
    "seguimiento_y_egreso": ["infeccion_sitio_operatorio", "ileo_postoperatorio", "fuga_anastomotica"],
    "evaluacion_preoperatoria": [],
    "anticoagulacion_perioperatoria": [],
    "seguridad_intraoperatoria": [],
}

GENERAL_BY_PHASE = {
    "preoperatoria": {"evaluacion_preoperatoria"},
    "intraoperatoria": {"seguridad_intraoperatoria", "infeccion_sitio_operatorio"},
    "postoperatoria": {"seguimiento_y_egreso"},
}


# Aplicabilidad de fragmentos a subgrupos (fase del fragmento, edad, escenario clínico).
CHUNK_MIN_AGE = {"cg_pre_005": 65}
CHUNK_REQUIRES_ANY = {
    # plastrón/absceso apendicular: solo presentación tardía o masa/absceso
    "cg_apen_006": ["plastr", "absceso", "masa apendicular", "tardí", "dias de evolucion", "días de evolución"],
    # colecistostomía/drenaje vesicular: solo alto riesgo / no candidato a cirugía
    "cg_cole_004": ["alto riesgo", "no candidat", "colecistostom", "inestab", "prohibitivo"],
    # sangrado por úlcera: solo si el caso menciona úlcera/digestiva alta
    "cg_upp_006": ["úlcera", "ulcera", "digestiva alta", "hematemesis", "melena"],
    # úlcera sangrante: solo si el caso es de hemorragia digestiva
    "cg_upp_005": ["sangr", "hemorrag", "hematemesis", "melena"],
    # técnica de apendicitis complicada: solo si hay perforación/complicación
    "cg_apen_007": ["perfora", "complicad", "peritonitis", "absceso", "purulent"],
}
# Fragmentos cuyo contenido es de laparotomía de urgencia mayor: ERAS excluye apendicectomía y colecistectomía.
ERAS_LAPAROTOMY_EXCLUDED_SYNDROMES = {"apendicitis_aguda", "colecistitis_aguda"}
MAJOR_LAPAROTOMY_GENERAL = {"cg_pre_001", "cg_pre_002", "cg_pre_004", "cg_pre_005"}

PHASE_OK = {
    "preoperatoria": {"preoperatoria", "intraoperatoria"},
    "intraoperatoria": {"preoperatoria", "intraoperatoria", "postoperatoria"},
    "postoperatoria": {"intraoperatoria", "postoperatoria"},
}


def chunk_applicable(r: dict, case: dict, syndrome: str, phase: str, tier: int) -> bool:
    if r["fase"] not in PHASE_OK.get(phase, set()):
        return False
    age = get_nested(case, "demografia.edad")
    if r["chunk_id"] in CHUNK_MIN_AGE and (age is None or int(age) < CHUNK_MIN_AGE[r["chunk_id"]]):
        return False
    txt = _norm(_txt(case))
    req = CHUNK_REQUIRES_ANY.get(r["chunk_id"])
    if req and not any(_norm(k) in txt for k in req):
        return False
    if r["chunk_id"] in MAJOR_LAPAROTOMY_GENERAL and syndrome in ERAS_LAPAROTOMY_EXCLUDED_SYNDROMES:
        return False
    if tier == 2 and phase == "postoperatoria" and r["fase"] == "preoperatoria":
        return False
    # criterios de egreso: no aplican ante una complicación postoperatoria activa
    if r["chunk_id"] == "cg_seg_post_002" and syndrome != "seguimiento_y_egreso":
        return False
    if tier == 2 and phase == "intraoperatoria" and r["sindrome"] == "infeccion_sitio_operatorio" and r["fase"] != "intraoperatoria":
        return False
    return True


def general_allowed(case: dict, syndrome: str, phase: str) -> set[str]:
    allowed = set(GENERAL_BY_PHASE.get(phase, set()))
    meds = case.get("medicamentos", {}) or {}
    anticoag = meds.get("anticoagulante_activo") is True or meds.get("antiagregante_activo") is True
    creat = get_nested(case, "paraclinicos.creatinina_mg_dl")
    postop_bleeding = syndrome == "sangrado_postoperatorio" or any(
        get_nested(case, f) is True for f in ("postoperatorio.drenaje_hematico_abundante",)
    )
    if phase in ("preoperatoria", "intraoperatoria") and anticoag:
        allowed.add("anticoagulacion_perioperatoria")
    if phase == "postoperatoria" and (anticoag or postop_bleeding):
        allowed.add("anticoagulacion_perioperatoria")
    if phase == "preoperatoria" and creat is not None and float(creat) >= 1.5:
        allowed.add("lesion_renal_postoperatoria")
    if phase == "postoperatoria":
        allowed.add("lesion_renal_postoperatoria")
        if not postop_bleeding:
            allowed.add("tromboprofilaxis_tep")
    allowed.discard(syndrome)
    return allowed


def citation_allowed_syndromes(case: dict, syndrome: str, phase: str) -> set[str]:
    return {syndrome} | set(RELATED_SYNDROMES.get(syndrome, [])) | general_allowed(case, syndrome, phase)


# ---------------------------------------------------------------------------
# Inferencia de síndrome (sin fallback silencioso)
# ---------------------------------------------------------------------------

def _txt(case: dict) -> str:
    io = case.get("intraoperatorio", {}) or {}
    po = case.get("postoperatorio", {}) or {}
    return " ".join([
        case.get("motivo_consulta", "") or "", case.get("enfermedad_actual", "") or "",
        (case.get("examen_fisico", {}) or {}).get("hallazgos_texto", "") or "",
        io.get("hallazgos", "") or "", io.get("procedimiento_planeado", "") or "",
        po.get("procedimiento_realizado", "") or "",
    ]).lower()


def infer_syndrome(case: dict, fired: list[dict]) -> str:
    rf = {r["id"] for r in fired}
    phase = case.get("fase")
    t = _txt(case)
    io = case.get("intraoperatorio", {}) or {}
    ef = case.get("examen_fisico", {}) or {}

    if phase == "postoperatoria":
        if "RF_CG_ANASTOMOTIC_LEAK" in rf or "fuga" in t:
            return "fuga_anastomotica"
        if "RF_CG_EVISCERATION_DEHISCENCE" in rf or "dehiscencia" in t or "asalmonado" in t or "eviscera" in t:
            return "cierre_laparotomia_dehiscencia"
        if "RF_CG_POSTOP_PE" in rf or "disnea" in t:
            return "tromboprofilaxis_tep"
        if "RF_CG_POSTOP_BLEEDING" in rf or "sangr" in t or "hemát" in t or "hemat" in t:
            return "sangrado_postoperatorio"
        if "infección de herida" in t or "sitio operatorio" in t or get_nested(case, "postoperatorio.herida_signos_infeccion"):
            return "infeccion_sitio_operatorio"
        if "íleo" in t or "ileo" in t:
            return "ileo_postoperatorio"
        if "lesión renal" in t or "oliguria" in t:
            return "lesion_renal_postoperatoria"
        if get_nested(case, "postoperatorio.dia_postoperatorio") is not None:
            return "seguimiento_y_egreso"
        return UNCLASSIFIED

    if phase == "intraoperatoria":
        if io.get("sangrado_activo") is True or "RF_CG_INTRAOP_BLEEDING" in rf or ("sangrado" in t and "biliar" not in t):
            return "sangrado_intraoperatorio"
        if "vía biliar" in t or "via biliar" in t or "bilis" in t or "visión crítica" in t or "colecistect" in t:
            return "lesion_via_biliar"
        if "contamin" in t or "perforaci" in t or "peritonitis" in t:
            return "infeccion_intraabdominal"
        if "apendic" in t:
            return "apendicitis_aguda"
        if "cierre" in t or "fascia" in t:
            return "cierre_laparotomia_dehiscencia"
        if "lista de verificación" in t or "pausa quirúrgica" in t:
            return "seguridad_intraoperatoria"
        return UNCLASSIFIED

    if phase == "preoperatoria":
        if "RF_CG_RUPTURED_AAA" in rf or "aorta" in t or "pulsátil" in t:
            return "aneurisma_aorta_roto"
        if "RF_CG_NECROTIZING_FASCIITIS" in rf or ef.get("infeccion_tejidos_blandos") or "fascitis" in t or "crepitación" in t:
            return "infeccion_tejidos_blandos"
        if "RF_CG_MESENTERIC_ISCHEMIA" in rf or "mesentéric" in t:
            return "isquemia_mesenterica"
        if "RF_CG_CHOLANGITIS" in rf or "colangitis" in t or (ef.get("ictericia") and "fiebre" in t):
            return "colangitis_aguda"
        if "RF_CG_STRANGULATED_OBSTRUCTION" in rf or get_nested(case, "sintomas.sospecha_obstruccion_intestinal") or "obstrucción" in t or "vómitos fecaloid" in t:
            return "obstruccion_intestinal"
        if "RF_CG_STRANGULATED_HERNIA" in rf or ef.get("masa_herniaria_irreductible") or "hernia" in t:
            return "hernia_complicada"
        if ("epigástric" in t or "aine" in t or "úlcera" in t or get_nested(case, "imagenes.neumoperitoneo")) and (
            "RF_CG_PERITONITIS" in rf or "perfora" in t
        ):
            return "ulcera_peptica_perforada"
        if "diverticul" in t or "fosa iliaca izquierda" in t:
            return "diverticulitis_aguda"
        if "pancreatitis" in t:
            return "pancreatitis_aguda"
        if "colecist" in t or ef.get("signo_murphy") or "hipocondrio derecho" in t:
            return "colecistitis_aguda"
        if "fosa iliaca derecha" in t or "mcburney" in t or "apendic" in t or get_nested(case, "sintomas.dolor_fid_o_pelvico"):
            return "apendicitis_aguda"
        if "trauma" in t:
            return "trauma_y_laparoscopia"
        if "peritonitis" in t or "RF_CG_PERITONITIS" in rf:
            return "infeccion_intraabdominal"
        return UNCLASSIFIED

    return UNCLASSIFIED


# ---------------------------------------------------------------------------
# Escalas
# ---------------------------------------------------------------------------

def compute_scores(case: dict, syndrome: str) -> list[dict]:
    scores = []
    phase = case.get("fase")
    sv = case.get("signos_vitales", {}) or {}
    sint = case.get("sintomas", {}) or {}
    ef = case.get("examen_fisico", {}) or {}
    lab = case.get("paraclinicos", {}) or {}
    ant = case.get("antecedentes", {}) or {}
    dem = case.get("demografia", {}) or {}

    asa = ant.get("asa")
    scores.append({
        "nombre": "Clasificación ASA", "calculable": asa is not None,
        "valor": f"ASA {asa}" if asa is not None else None,
        "interpretacion": (f"Estado físico ASA {asa} registrado en el caso (dato aportado por el clínico, no calculado por el sistema)."
                           if asa is not None else "No se registró la clasificación ASA; en urgencia, ERAS 2021 recomienda estratificación formal del riesgo antes del quirófano."),
        "datos_faltantes": [] if asa is not None else ["antecedentes.asa"],
    })

    if phase == "preoperatoria" and syndrome == "apendicitis_aguda":
        miss, pts = [], 0
        def add(cond_val, points, name):
            nonlocal pts
            if cond_val is True:
                pts += points
            elif cond_val is None:
                miss.append(name)
        add(sint.get("migracion_dolor_fid"), 1, "sintomas.migracion_dolor_fid")
        add(sint.get("anorexia"), 1, "sintomas.anorexia")
        add(sint.get("nauseas_vomitos"), 1, "sintomas.nauseas_vomitos")
        add(ef.get("sensibilidad_fid"), 2, "examen_fisico.sensibilidad_fid")
        reb = ef.get("rebote_localizado")
        if reb is None and ef.get("rebote_generalizado") is None:
            miss.append("examen_fisico.rebote_localizado")
        elif reb or ef.get("rebote_generalizado"):
            pts += 1
        if sv.get("temperatura_c") is None:
            miss.append("signos_vitales.temperatura_c")
        elif float(sv["temperatura_c"]) >= 37.3:
            pts += 1
        if lab.get("leucocitos_x10_3") is None:
            miss.append("paraclinicos.leucocitos_x10_3")
        elif float(lab["leucocitos_x10_3"]) > 10.0:
            pts += 2
        if lab.get("neutrofilos_pct") is None:
            miss.append("paraclinicos.neutrofilos_pct")
        elif float(lab["neutrofilos_pct"]) > 75.0:
            pts += 1
        ok = not miss
        if ok:
            interp = ("Alvarado < 5: alta sensibilidad para descartar apendicitis (WSES 2020)." if pts < 5
                      else "Alvarado 5–6: riesgo intermedio; imagen escalonada (ecografía/TC)." if pts <= 6
                      else "Alvarado >= 7: compatible con riesgo elevado; la escala no es suficientemente específica para confirmar, correlacionar con imagen y valoración quirúrgica (WSES 2020).")
            if female_specific_applicable(case):
                interp += " En mujer en edad fértil, considerar además diagnósticos ginecológicos y beta-hCG."
        else:
            interp = f"Cálculo incompleto (puntaje parcial {pts}); faltan datos para completar Alvarado."
        scores.append({"nombre": "Escala de Alvarado", "calculable": ok, "valor": pts if ok else None,
                       "interpretacion": interp, "datos_faltantes": miss})

    if phase == "preoperatoria" and syndrome == "colangitis_aguda":
        miss = [f for f in ("paraclinicos.creatinina_mg_dl", "paraclinicos.inr", "paraclinicos.plaquetas_x10_3") if lab.get(f) is None]
        org = []
        if sv.get("tas_mmhg") is not None and float(sv["tas_mmhg"]) < 90: org.append("hipotensión")
        if ef.get("alteracion_conciencia"): org.append("alteración neurológica")
        if lab.get("creatinina_mg_dl") is not None and float(lab["creatinina_mg_dl"]) > 2.0: org.append("creatinina > 2.0 mg/dL")
        if lab.get("inr") is not None and float(lab["inr"]) > 1.5: org.append("INR > 1.5")
        if lab.get("plaquetas_x10_3") is not None and float(lab["plaquetas_x10_3"]) < 100: org.append("plaquetas < 100.000/mm³")
        mod = 0
        if lab.get("leucocitos_x10_3") is not None and (float(lab["leucocitos_x10_3"]) > 12 or float(lab["leucocitos_x10_3"]) < 4): mod += 1
        if sv.get("temperatura_c") is not None and float(sv["temperatura_c"]) >= 39.0: mod += 1
        if dem.get("edad") is not None and int(dem["edad"]) >= 75: mod += 1
        if lab.get("bilirrubina_total_mg_dl") is not None and float(lab["bilirrubina_total_mg_dl"]) >= 5.0: mod += 1
        if lab.get("albumina_g_dl") is not None and float(lab["albumina_g_dl"]) < 3.0: mod += 1
        if org:
            grade, interp = "Grado III (grave)", f"Disfunción orgánica ({', '.join(org)}): drenaje biliar urgente y soporte hemodinámico."
        elif mod >= 2:
            grade, interp = "Grado II (moderada)", "Cumple >= 2 criterios moderados TG18: drenaje biliar temprano."
        else:
            grade, interp = "Grado I (leve) provisional", "Sin criterios de grado II/III con los datos disponibles."
        if miss and not org:
            interp += " Faltan datos de disfunción orgánica; el grado podría ser mayor."
        scores.append({"nombre": "Severidad TG18 (colangitis aguda) — aproximada", "calculable": True, "valor": grade,
                       "interpretacion": interp + " Implementación aproximada del prototipo: confirmar con los criterios TG18 completos.",
                       "datos_faltantes": miss})

    if phase == "postoperatoria" and syndrome == "lesion_renal_postoperatoria":
        scores.append({"nombre": "Criterios KDIGO de lesión renal aguda postoperatoria", "calculable": False, "valor": None,
                       "interpretacion": "Requiere creatinina basal, creatinina actual y diuresis (mL/kg/h); ver cg_aki_001.",
                       "datos_faltantes": ["creatinina basal", "paraclinicos.creatinina_mg_dl", "postoperatorio.diuresis_ml_kg_h"]})
    return scores


# ---------------------------------------------------------------------------
# Recuperación RAG
# ---------------------------------------------------------------------------

STOP = set("""para como pero este esta estos estas hace horas dias paciente dolor desde hacia sobre entre cuando donde tiene
sido muy mas más sus por con sin los las del una uno unos unas que fue son ser está estan abdomen abdominal años
""".split())

PHASE_RANK = {
    "preoperatoria": {"preoperatoria": 0, "intraoperatoria": 1, "postoperatoria": 2},
    "intraoperatoria": {"intraoperatoria": 0, "preoperatoria": 1, "postoperatoria": 1},
    "postoperatoria": {"postoperatoria": 0, "intraoperatoria": 1, "preoperatoria": 2},
}


def _norm(s: str) -> str:
    return "".join(ch for ch in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(ch) != "Mn")


def _tokens(text: str) -> list[str]:
    stop = {_norm(x) for x in STOP}
    return [t for t in re.findall(r"[a-z]{4,}", _norm(text)) if t not in stop]


def retrieve_chunks(db_path: Path, case: dict, syndrome: str, phase: str, limit: int = 6) -> list[dict]:
    if syndrome == UNCLASSIFIED:
        return []
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    rows = [dict(r) for r in conn.execute("SELECT * FROM chunks").fetchall()]
    related = RELATED_SYNDROMES.get(syndrome, [])
    general = general_allowed(case, syndrome, phase)

    case_query = " ".join([case.get("motivo_consulta", "") or "", case.get("enfermedad_actual", "") or "",
                      (case.get("examen_fisico", {}) or {}).get("hallazgos_texto", "") or "",
                      (case.get("intraoperatorio", {}) or {}).get("hallazgos", "") or ""])
    query = " ".join([syndrome.replace("_", " "), case.get("motivo_consulta", "") or "", case.get("enfermedad_actual", "") or "",
                      (case.get("examen_fisico", {}) or {}).get("hallazgos_texto", "") or "",
                      (case.get("intraoperatorio", {}) or {}).get("hallazgos", "") or ""])
    toks = sorted(set(_tokens(query)))[:14]
    bm25: dict[str, float] = {}
    if toks:
        try:
            for r in conn.execute(
                "SELECT chunk_id, bm25(chunks_fts) AS s FROM chunks_fts WHERE chunks_fts MATCH ?", (" OR ".join(toks),)
            ).fetchall():
                bm25[r["chunk_id"]] = -float(r["s"])  # mayor = más relevante
        except sqlite3.OperationalError:
            bm25 = {}
    conn.close()
    best = max(bm25.values(), default=0.0) or 1.0
    case_toks = set(_tokens(case_query))

    tier_of = {}
    for r in rows:
        s = r["sindrome"]
        if s == syndrome:
            tier_of[r["chunk_id"]] = 0
        elif s in related:
            tier_of[r["chunk_id"]] = 1
        elif s in general:
            tier_of[r["chunk_id"]] = 2

    pr = PHASE_RANK.get(phase, PHASE_RANK["preoperatoria"])

    def key(r):
        rel = bm25.get(r["chunk_id"], 0.0) / best
        return (tier_of[r["chunk_id"]], pr.get(r["fase"], 2), -rel, r["chunk_id"])

    def applicable(r):
        return chunk_applicable(r, case, syndrome, phase, tier_of[r["chunk_id"]])
    own = sorted([r for r in rows if tier_of.get(r["chunk_id"]) == 0 and applicable(r)], key=key)
    rel = sorted([r for r in rows if tier_of.get(r["chunk_id"]) == 1 and applicable(r)], key=key)
    gen = sorted([r for r in rows if tier_of.get(r["chunk_id"]) == 2 and applicable(r)], key=key)

    picked: list[dict] = []
    # 1) síndrome del caso: hasta 4 (misma fase primero)
    picked += own[:4]
    # 2) síndromes relacionados: solo si tienen coincidencia léxica real con el caso, máximo 2
    def overlaps_case(r):
        ct = set(_tokens(" ".join([r["text"], r["seccion"], r.get("escalas_criterios", "")])))
        return len(case_toks & ct) >= 2
    picked += [r for r in rel if overlaps_case(r)][:2]
    # 3) temas perioperatorios generales pertinentes a la fase/caso, máximo 2
    for r in gen:
        if len([p for p in picked if tier_of[p["chunk_id"]] == 2]) >= 2:
            break
        picked.append(r)
    # 4) completar con más fragmentos del propio síndrome si quedan cupos
    for r in own[4:]:
        if len(picked) >= limit:
            break
        picked.append(r)
    picked = picked[:limit]

    out = []
    for r in picked:
        r = dict(r)
        r["_tier"] = ["sindrome_caso", "sindrome_relacionado", "perioperatorio_general"][tier_of[r["chunk_id"]]]
        r["text"] = strip_sex_incompatible_sentences(r["text"], case)
        out.append(r)
    return out


# ---------------------------------------------------------------------------
# Diferenciales por síndrome (con restricción de sexo/edad por entrada)
# ---------------------------------------------------------------------------

def D(dx, supports, against, test, sex=None, fertile=False):
    return {"diagnostico": dx, "supports": supports, "against": against, "suggested_test": test, "_sex": sex, "_fertile": fertile}

DIFFERENTIALS: dict[str, list[dict]] = {
    "apendicitis_aguda": [
        D("Apendicitis aguda", ["Dolor en fosa iliaca derecha, migración y signos inflamatorios"], ["Confirmar con imagen si riesgo intermedio o atípico"], "Ecografía abdominal de primera línea; TC de baja dosis si no concluyente"),
        D("Patología ginecológica (embarazo ectópico, torsión anexial, enfermedad pélvica inflamatoria)", ["Dolor en FID o pélvico en mujer en edad fértil"], ["Beta-hCG negativa y ecografía pélvica normal"], "Beta-hCG y ecografía pélvica/transvaginal", sex="F", fertile=True),
        D("Quiste ovárico complicado / torsión anexial", ["Dolor en FID o pélvico en mujer"], ["Ecografía pélvica normal"], "Ecografía pélvica", sex="F"),
        D("Adenitis mesentérica / ileítis terminal / diverticulitis cecal", ["Dolor en cuadrante inferior derecho con síntomas gastrointestinales"], ["Evolución progresiva con signos peritoneales localizados orienta a apendicitis"], "TC abdominal si duda diagnóstica"),
        D("Cólico ureteral derecho", ["Dolor cólico irradiado a región inguinal, síntomas urinarios"], ["Fiebre y signos peritoneales orientan a causa inflamatoria"], "Uroanálisis"),
    ],
    "colecistitis_aguda": [
        D("Colecistitis aguda calculosa", ["Dolor en hipocondrio derecho, fiebre, signo de Murphy"], ["Ningún hallazgo aislado confirma el diagnóstico (WSES 2020)"], "Ecografía abdominal"),
        D("Cólico biliar", ["Dolor biliar sin signos inflamatorios"], ["Fiebre, leucocitosis o engrosamiento vesicular orientan a colecistitis"], "Ecografía abdominal"),
        D("Colangitis aguda", ["Fiebre, ictericia y dolor en hipocondrio derecho"], ["Ausencia de colestasis"], "Perfil hepático, bilirrubinas y ecografía de vía biliar"),
        D("Pancreatitis aguda biliar", ["Dolor epigástrico irradiado a dorso"], ["Lipasa normal"], "Lipasa sérica"),
        D("Hepatitis / absceso hepático / neumonía basal derecha", ["Dolor en hipocondrio derecho con fiebre"], ["Ecografía sin hallazgos biliares"], "Pruebas hepáticas, ecografía y radiografía de tórax si sospecha respiratoria"),
    ],
    "colangitis_aguda": [
        D("Colangitis aguda (estratificar gravedad TG18)", ["Fiebre, ictericia/colestasis y dolor en hipocondrio derecho o dilatación biliar"], ["Requiere confirmar obstrucción biliar por imagen"], "Ecografía hepatobiliar, hemocultivos, perfil hepático y coagulación"),
        D("Colecistitis aguda complicada", ["Dolor en hipocondrio derecho y respuesta inflamatoria"], ["Ictericia marcada y dilatación del colédoco orientan a colangitis"], "Ecografía biliar"),
        D("Pancreatitis aguda biliar / absceso hepático", ["Dolor en abdomen superior y fiebre/colestasis"], ["Lipasa normal"], "Lipasa sérica y TC abdominal si duda diagnóstica"),
    ],
    "lesion_via_biliar": [
        D("Colecistitis aguda difícil con alto riesgo de lesión de vía biliar", ["Bloqueo inflamatorio del triángulo hepatocístico sin visión crítica de seguridad"], ["Evitar disección ciega del hilio"], "Colangiografía intraoperatoria / fluorescencia ICG o maniobra de rescate (colecistectomía subtotal)"),
        D("Lesión de vía biliar (si aparece bilis no explicada)", ["Bilis de origen no explicado en el campo operatorio"], ["Visión crítica de seguridad lograda y anatomía confirmada"], "Colangiografía intraoperatoria y opinión de otro cirujano"),
        D("Síndrome de Mirizzi", ["Impactación de cálculo e inflamación hiliar severa"], ["Confirmar anatomía biliar intraoperatoria"], "Colangiografía intraoperatoria y estrategia de rescate"),
    ],
    "pancreatitis_aguda": [
        D("Pancreatitis aguda (evaluar origen biliar y gravedad)", ["Dolor epigástrico irradiado a dorso, lipasa elevada"], ["Lipasa < 3 veces el límite superior normal sin imagen compatible"], "Lipasa, ecografía biliar y evaluación de falla orgánica"),
        D("Úlcera péptica perforada", ["Dolor abdominal intenso"], ["Sin neumoperitoneo"], "TC abdominal si duda"),
        D("Colangitis aguda", ["Dolor, fiebre e ictericia"], ["Sin dilatación biliar"], "Perfil hepático y ecografía"),
        D("Isquemia mesentérica aguda", ["Dolor intenso desproporcionado"], ["Lipasa muy elevada con imagen pancreática"], "Angiotomografía si sospecha"),
    ],
    "ulcera_peptica_perforada": [
        D("Úlcera péptica perforada", ["Dolor epigástrico súbito, uso de AINEs, abdomen en tabla o neumoperitoneo"], ["Confirmar sitio anatómico en TC o cirugía"], "TC abdominal urgente (sin demorar cirugía si inestable)"),
        D("Perforación de otra víscera hueca (diverticulitis, apendicitis perforada)", ["Peritonitis generalizada y aire libre"], ["Inicio epigástrico súbito favorece tracto digestivo superior"], "TC abdominal contrastada si estable"),
        D("Pancreatitis aguda grave / isquemia mesentérica", ["Dolor abdominal severo con taquicardia"], ["Neumoperitoneo orienta a perforación"], "Lipasa, lactato y angiotomografía si duda"),
    ],
    "diverticulitis_aguda": [
        D("Diverticulitis aguda (estadificar WSES)", ["Dolor en fosa iliaca izquierda, fiebre"], ["TC sin cambios diverticulares"], "TC abdominal con contraste"),
        D("Cáncer colorrectal complicado", ["Cambios inflamatorios en colon"], ["TC característica de diverticulitis no excluye neoplasia: colonoscopia diferida tras episodio complicado"], "Colonoscopia diferida"),
        D("Apendicitis / causa ginecológica", ["Dolor en fosa iliaca"], ["Localización izquierda"], "Según clínica"),
        D("Cólico ureteral izquierdo", ["Dolor irradiado a región inguinal"], ["Fiebre orienta a causa inflamatoria"], "Uroanálisis"),
    ],
    "obstruccion_intestinal": [
        D("Obstrucción de intestino delgado por adherencias (evaluar estrangulación)", ["Cirugías abdominales previas, distensión, vómitos, ausencia de gases"], ["Descartar hernia oculta o neoplasia"], "TC abdominal con contraste IV, lactato y electrolitos"),
        D("Hernia interna o de pared abdominal estrangulada", ["Dolor continuo progresivo y signos de isquemia"], ["Orificios herniarios externos libres no descartan hernia interna"], "Exploración de orificios herniarios y TC contrastada"),
        D("Obstrucción colónica maligna / vólvulo", ["Distensión marcada"], ["Nivel de transición en TC diferencia intestino delgado y colon"], "TC abdominal con contraste"),
    ],
    "hernia_complicada": [
        D("Hernia de pared abdominal estrangulada", ["Masa herniaria irreductible, dolor continuo, cambios cutáneos"], ["No intentar reducción manual forzada ante signos de estrangulación"], "Valoración quirúrgica inmediata; TC solo si diagnóstico incierto"),
        D("Hernia incarcerada sin estrangulación", ["Irreductibilidad sin signos inflamatorios"], ["Dolor continuo, taquicardia o eritema indican estrangulación"], "Lactato, hemograma y valoración quirúrgica urgente"),
        D("Adenitis o absceso inguinal / femoral", ["Masa dolorosa y eritema local"], ["Antecedente de hernia y síntomas obstructivos"], "Ecografía de tejidos blandos"),
    ],
    "emergencia_colorrectal": [
        D("Obstrucción colónica maligna", ["Distensión, ausencia de gases y heces en adulto mayor"], ["TC define nivel y causa"], "TC abdominal con contraste"),
        D("Perforación colorrectal", ["Peritonitis y neumoperitoneo"], ["Sin aire libre"], "TC abdominal"),
        D("Vólvulo de colon", ["Distensión marcada"], ["TC/radiografía"], "TC abdominal"),
    ],
    "isquemia_mesenterica": [
        D("Isquemia mesentérica aguda", ["Dolor intenso desproporcionado al examen, fibrilación auricular o enfermedad vascular"], ["Lactato normal inicial NO la descarta"], "Angiotomografía trifásica inmediata"),
        D("Aneurisma de aorta abdominal roto", ["Dolor abdominal intenso en adulto mayor con riesgo vascular"], ["Sin masa pulsátil"], "Angiotomografía abdominal inmediata"),
        D("Perforación de víscera hueca temprana / pancreatitis aguda", ["Dolor abdominal agudo intenso"], ["Sin neumoperitoneo, lipasa normal"], "TC, lactato y lipasa"),
    ],
    "aneurisma_aorta_roto": [
        D("Aneurisma de aorta abdominal roto", ["Dolor abdominal/lumbar súbito, hipotensión y masa pulsátil"], ["AngioTC solo si la estabilidad permite planear EVAR"], "Activación inmediata de cirugía vascular"),
        D("Isquemia mesentérica aguda / disección aórtica", ["Dolor desgarrador súbito y colapso"], ["Masa pulsátil sugiere AAA roto"], "Angiotomografía si estable"),
        D("Pancreatitis hemorrágica / úlcera perforada", ["Dolor severo y choque"], ["Masa pulsátil orienta a aorta"], "Ecografía aórtica a pie de cama"),
    ],
    "infeccion_intraabdominal": [
        D("Infección intraabdominal complicada / peritonitis secundaria", ["Signos peritoneales, fiebre, respuesta inflamatoria"], ["Buscar siempre el origen"], "TC abdominal si estable; control de foco si sepsis"),
        D("Perforación de víscera hueca", ["Neumoperitoneo, peritonitis"], ["Sin aire libre no la excluye"], "TC abdominal"),
        D("Absceso intraabdominal", ["Fiebre persistente, dolor localizado"], ["Sin colección en imagen"], "TC con contraste"),
    ],
    "infeccion_tejidos_blandos": [
        D("Fascitis necrotizante / infección necrotizante de tejidos blandos", ["Dolor desproporcionado a los hallazgos cutáneos, progresión rápida, crepitación, ampollas o choque"], ["Un puntaje LRINEC bajo NO la descarta"], "Exploración y desbridamiento quirúrgico inmediato; no retrasar por imágenes"),
        D("Celulitis complicada con absceso profundo", ["Eritema, dolor y fiebre"], ["Crepitación, necrosis o toxicidad sistémica orientan a fascitis"], "No retrasar quirófano si hay alta sospecha de necrosis"),
        D("Mionecrosis clostridial / gangrena de Fournier", ["Gas subcutáneo y sepsis fulminante"], ["Confirmación intraoperatoria"], "Desbridamiento emergente y cultivos profundos"),
    ],
    "trauma_y_laparoscopia": [
        D("Lesión intraabdominal traumática", ["Mecanismo traumático"], ["Paciente inestable requiere laparotomía"], "Valoración según estabilidad hemodinámica"),
    ],
    "sangrado_intraoperatorio": [
        D("Sangrado intraoperatorio de origen quirúrgico (vaso o lecho)", ["Sangrado activo en el campo, inestabilidad"], ["Descartar coagulopatía"], "Control hemostático, hemoglobina, coagulación y comunicación con anestesia"),
        D("Lesión vascular asociada (p. ej., arteria hepática derecha en colecistectomía)", ["Sangrado en el hilio hepático o triángulo hepatocístico"], ["Sangrado de lecho superficial"], "Identificar origen antes de clipar a ciegas; considerar conversión"),
        D("Coagulopatía / efecto de anticoagulantes", ["Anticoagulación, sangrado difuso"], ["Sangrado localizado de un vaso"], "Pruebas de coagulación y revisión de medicamentos"),
    ],
    "sangrado_postoperatorio": [
        D("Sangrado postoperatorio activo (hemoperitoneo)", ["Postoperatorio temprano, caída de hemoglobina, drenaje hemático, taquicardia/hipotensión"], ["Evaluar coagulopatía y fuente"], "Hemograma seriado, coagulación, reserva de hemoderivados y evaluación de reoperación o angioembolización"),
        D("Coagulopatía", ["Anticoagulantes, alteración de coagulación"], ["Drenaje hemático abundante orienta a origen quirúrgico"], "Tiempos de coagulación"),
        D("Fuga anastomótica temprana / sepsis postoperatoria", ["Inestabilidad y taquicardia"], ["Drenaje hemático fresco y caída de Hb orientan a hemorragia"], "Lactato y valoración quirúrgica inmediata"),
    ],
    "fuga_anastomotica": [
        D("Fuga anastomótica con sepsis abdominal/pélvica", ["Día postoperatorio 3–7, fiebre, taquicardia, PCR elevada o drenaje entérico"], ["Confirmar extensión con TC solo si estable"], "TC abdominopélvica con contraste (o reoperación si inestable)"),
        D("Absceso intraabdominal residual / infección órgano-espacio", ["Fiebre, leucocitosis y dolor"], ["Drenaje fecaloide sugiere comunicación luminal"], "TC contrastada"),
        D("Íleo postoperatorio secundario", ["Intolerancia oral y distensión"], ["Fiebre, taquicardia y PCR alta obligan a descartar fuga"], "TC abdominal, electrolitos y PCR"),
    ],
    "ileo_postoperatorio": [
        D("Íleo postoperatorio prolongado", ["Intolerancia oral, distensión, ausencia de tránsito > 3–5 días"], ["Descartar causas secundarias"], "Electrolitos y revisión clínica"),
        D("Fuga anastomótica / absceso", ["Fiebre, taquicardia, PCR elevada"], ["Afebril y PCR en descenso"], "TC abdominal"),
        D("Obstrucción mecánica temprana", ["Vómitos, distensión"], ["Imagen"], "TC abdominal"),
    ],
    "cierre_laparotomia_dehiscencia": [
        D("Dehiscencia fascial aguda / evisceración inminente", ["Día postoperatorio 5–10, líquido asalmonado, brecha fascial"], ["Explorar en quirófano"], "Valoración quirúrgica emergente"),
        D("Infección profunda del sitio operatorio", ["Dolor y secreción por la herida"], ["Brecha fascial confirma dehiscencia"], "Evaluación en quirófano / TC si colección profunda"),
        D("Seroma o hematoma superficial", ["Secreción serosa o hemática"], ["Líquido asalmonado abundante sugiere dehiscencia"], "Exploración de la herida"),
    ],
    "infeccion_sitio_operatorio": [
        D("Infección del sitio operatorio", ["Eritema, dolor creciente o secreción purulenta desde el día 4–7"], ["Aparición en primeras 24–48 h con toxicidad sugiere germen agresivo"], "Exploración de la herida"),
        D("Dehiscencia fascial", ["Secreción abundante"], ["Fascia íntegra"], "Exploración"),
        D("Colección órgano-espacio / fuga", ["Fiebre y dolor abdominal"], ["Sin signos sistémicos"], "TC si sospecha"),
    ],
    "tromboprofilaxis_tep": [
        D("Tromboembolismo pulmonar postoperatorio", ["Disnea súbita, hipoxemia, taquicardia tras cirugía abdominal mayor"], ["Dímero D poco específico en postoperatorio"], "Angiotomografía pulmonar (ecocardiografía si inestable)"),
        D("Neumonía nosocomial / atelectasia", ["Hipoxemia y taquipnea"], ["Inicio súbito al deambular orienta a TEP"], "Radiografía de tórax y gases"),
        D("Complicación séptica intraabdominal con falla respiratoria", ["Taquicardia y taquipnea"], ["Abdomen blando"], "Marcadores inflamatorios y valoración abdominal"),
    ],
    "lesion_renal_postoperatoria": [
        D("Lesión renal aguda postoperatoria", ["Aumento de creatinina u oliguria en los primeros 7 días (KDIGO)"], ["Comparar con creatinina basal"], "Creatinina seriada y diuresis"),
        D("Hipovolemia / hipoperfusión", ["Oliguria, hipotensión"], ["Euvolemia"], "Evaluación de volumen"),
        D("Obstrucción urinaria / retención", ["Globo vesical, sonda obstruida"], ["Sonda permeable"], "Revisión de sonda y ecografía"),
    ],
    "seguimiento_y_egreso": [
        D("Evolución postoperatoria sin complicación evidente", ["Estabilidad, tolerancia oral, tránsito"], ["Reevaluar si aparecen signos de alarma"], "Seguimiento clínico diario"),
        D("Complicación postoperatoria temprana (sangrado, infección, íleo, TEP)", ["Fiebre, taquicardia, dolor creciente, disnea"], ["Signos vitales y laboratorio estables"], "Según signo de alarma"),
    ],
    "seguridad_intraoperatoria": [
        D("Verificación de seguridad intraoperatoria", ["Fase intraoperatoria sin hallazgo específico"], ["No aplica diagnóstico diferencial"], "Lista de verificación: entrada, pausa quirúrgica y salida"),
    ],
}


def select_differentials(case: dict, syndrome: str, fired_ids: set | None = None) -> list[dict]:
    out = []
    for d in DIFFERENTIALS.get(syndrome, []):
        if d["_sex"] and sex_of(case) != d["_sex"]:
            continue
        if d["_fertile"] and not female_specific_applicable(case):
            continue
        out.append({k: v for k, v in d.items() if not k.startswith("_")})
    if fired_ids and "RF_CG_ECTOPIC_PREGNANCY" in fired_ids and female_specific_applicable(case):
        ect = D("Embarazo ectópico roto", ["Dolor en FID o pélvico en mujer en edad fértil con beta-hCG positiva y/o inestabilidad"], ["Beta-hCG negativa"], "Beta-hCG y ecografía pélvica/transvaginal; interconsulta a Ginecología", sex="F", fertile=True)
        out = [{k: v for k, v in ect.items() if not k.startswith("_")}] + out
    return out


# ---------------------------------------------------------------------------
# Conducta
# ---------------------------------------------------------------------------

DRAINAGE_FIRST = {"colangitis_aguda"}


def suggest_conducta(case: dict, syndrome: str, fired: list[dict], missing: list[dict]) -> tuple[str, str]:
    phase = case.get("fase")
    ids = {r["id"] for r in fired}
    emergent = any(r["severity"] == "emergente" for r in fired)
    if syndrome == UNCLASSIFIED:
        return "requiere_valoracion_medica", "SÍNDROME NO CLASIFICADO por el prototipo: no se emite una conducta orientada por síndrome. Requiere valoración médica; completar los datos faltantes. La ausencia de banderas rojas no debe interpretarse como tranquilizadora."
    if "RF_CG_ECTOPIC_PREGNANCY" in ids:
        return "interconsulta_medicina_interna_o_especialidad", "Sospecha de embarazo ectópico: interconsulta prioritaria a Ginecología y Obstetricia."
    if syndrome in DRAINAGE_FIRST:
        return "drenaje_biliar_urgente", "Colangitis aguda: el control del foco es el drenaje biliar urgente (endoscópico de preferencia; la urgencia depende de la gravedad TG18); coordinar con endoscopia/gastroenterología, además de reanimación y antibióticos."
    if "RF_CG_RUPTURED_AAA" in ids:
        return "quirurgico_urgente", "Sospecha de AAA roto: activar cirugía vascular de emergencia."
    if "RF_CG_POSTOP_PE" in ids:
        return "interconsulta_medicina_interna_o_especialidad", "Sospecha de TEP postoperatorio: coordinar con Medicina Interna/UCI; valorar riesgo de sangrado antes de anticoagular."
    if phase == "intraoperatoria":
        return "quirurgico_urgente", "Fase intraoperatoria: aplicar la lista de verificación y las consideraciones técnicas citadas; decisión del equipo quirúrgico."
    if phase == "postoperatoria":
        if emergent:
            return "quirurgico_urgente", "Complicación postoperatoria con bandera roja emergente: valoración quirúrgica inmediata."
        return "observacion_con_reevaluacion", "Seguimiento postoperatorio con reevaluación seriada."
    if emergent:
        return "quirurgico_urgente", "Bandera roja emergente: valoración quirúrgica inmediata."
    if missing:
        return "observacion_con_reevaluacion", "Faltan datos críticos: completarlos antes de definir conducta; no interpretar la ausencia de banderas rojas como tranquilizadora."
    if syndrome in {"apendicitis_aguda", "colecistitis_aguda", "hernia_complicada"}:
        return "quirurgico_urgente", "Síndrome habitualmente quirúrgico; confirmar con imagen y valoración del cirujano."
    return "observacion_con_reevaluacion", "Sin bandera roja detectada: observación con reevaluación seriada y valoración por el cirujano."


# ---------------------------------------------------------------------------
# Consulta
# ---------------------------------------------------------------------------

def run_consultation(case: dict, db_path: Path = DEFAULT_DB) -> tuple[dict, str, str]:
    rules_doc = load_yaml_file(RULES_PATH)
    fired, missing = evaluate_rules(case, rules_doc)
    phase = case.get("fase")
    input_problems = []
    if phase not in PHASES:
        input_problems.append({"id": "MD_FASE", "field": "fase", "reason": "Fase ausente o inválida (debe ser preoperatoria, intraoperatoria o postoperatoria).", "source_id": "modulo"})
        phase = phase or "desconocida"
    if sex_of(case) is None:
        input_problems.append({"id": "MD_SEXO", "field": "demografia.sexo", "reason": "Sexo no registrado: no se pueden aplicar filtros por sexo (p. ej., beta-hCG, diferenciales ginecológicos).", "source_id": "modulo"})
    syndrome = infer_syndrome(case, fired) if phase in PHASES else UNCLASSIFIED

    for est in (case.get("imagenes", {}) or {}).get("estudios", []) or []:
        if est.get("status") == "draft":
            missing.append({"id": "MD_IMAGEN_DRAFT", "field": "imagenes.estudios",
                            "reason": f"El estudio '{est.get('modalidad')}' está en estado 'draft' (no validado por médico): confirmar hallazgos antes de decisiones definitivas.",
                            "source_id": "modulo"})
    missing = input_problems + missing

    if syndrome == UNCLASSIFIED:
        missing.append({"id": "MD_SINDROME", "field": "sindrome",
                        "reason": "Síndrome no clasificado: el prototipo no identificó un síndrome quirúrgico con los datos disponibles. Aportar localización del dolor, examen físico, fase y hallazgos; no se muestran diferenciales de otro síndrome.",
                        "source_id": "modulo"})

    chunks = retrieve_chunks(db_path, case, syndrome, phase, limit=6) if phase in PHASES else []
    escalas = compute_scores(case, syndrome)
    conducta, conducta_detalle = suggest_conducta(case, syndrome, fired, missing)
    emergent = any(r["severity"] == "emergente" for r in fired)
    urgencia = "emergente" if emergent else (case.get("urgencia_estimada") or "urgente")

    citations = [{"chunk_id": c["chunk_id"], "source_id": c["source_id"], "fuente": c["fuente"], "anio": int(c["anio"]),
                  "seccion": c["seccion"], "license": c["license"], "sindrome_chunk": c["sindrome"], "relacion": c["_tier"]} for c in chunks]

    pre, intra, post, deferred = [], [], [], []
    for c in chunks:
        snippet = c["text"].strip() + f" [{c['chunk_id']}]"
        if phase == "preoperatoria" and c["fase"] == "postoperatoria" and c["sindrome"] not in ("anticoagulacion_perioperatoria",):
            continue
        if phase in ("intraoperatoria", "postoperatoria") and c["fase"] == "preoperatoria":
            deferred.append(snippet)
            continue
        {"preoperatoria": pre, "intraoperatoria": intra, "postoperatoria": post}[c["fase"]].append(snippet)

    diffs = select_differentials(case, syndrome, {r["id"] for r in fired})
    workup = list(dict.fromkeys(d["suggested_test"] for d in diffs))
    if phase == "intraoperatoria" and syndrome == "infeccion_intraabdominal":
        workup = [
            "Cultivos de líquido peritoneal durante el control de foco (IIA asociada a atención en salud, riesgo de resistencias o paciente crítico) y reevaluación antibiótica según resultado",
            "Extensión de la contaminación y viabilidad de los tejidos para decidir lavado/aspiración, drenaje y cierre",
        ]
    if syndrome == UNCLASSIFIED:
        workup = ["Completar datos clínicos para clasificar el síndrome (localización del dolor, examen físico, fase, hallazgos)"]

    dem = case.get("demografia", {}) or {}
    sv = case.get("signos_vitales", {}) or {}
    summary = (
        f"Paciente adulto ({dem.get('edad', '?')} años, sexo {dem.get('sexo', 'no registrado')}) en fase {phase}. "
        f"Motivo: {case.get('motivo_consulta', '')}. "
        f"Signos vitales: TAS {sv.get('tas_mmhg', 'N/D')} mmHg, FC {sv.get('fc_lpm', 'N/D')} lpm, T {sv.get('temperatura_c', 'N/D')} °C, SpO2 {sv.get('spo2_pct', 'N/D')} %. "
        f"Síndrome principal inferido: {syndrome.replace('_', ' ')}. Banderas rojas deterministas activadas: {len(fired)}. "
        f"Conducta: {conducta_detalle}"
    )

    result = {
        "status": "draft", "ai_draft_banner": AI_BANNER, "case_id": case.get("case_id", "SIN-ID"),
        "fase": phase, "sindrome": syndrome, "urgencia": urgencia, "conducta_sugerida": conducta, "conducta_detalle": conducta_detalle,
        "case_summary": summary, "red_flags": fired, "differentials": diffs, "suggested_workup": workup,
        "missing_information": [{"field": m["field"], "reason": m["reason"], "source_id": m["source_id"]} for m in missing],
        "preparacion_preoperatoria": pre, "consideraciones_intraoperatorias": intra, "seguimiento_postoperatorio": post, "contexto_preoperatorio_relacionado": deferred,
        "escalas": escalas, "citations": citations,
        "model_metadata": {"engine": "medlocal-cirugia-general-prototype-v0.2", "mode": "rules_and_rag_draft",
                           "generated_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                           "rag_chunks_retrieved": len(chunks)},
        "_missing_rule_ids": [m["id"] for m in missing],
    }

    rag_block = "\n\n".join(f"[{c['chunk_id']}] ({c['fuente']}, {c['anio']} — {c['seccion']} | {c['license']} | {c['_tier']})\n{c['text']}" for c in chunks) or "(sin fragmentos pertinentes recuperados)"
    prompt_txt = (
        SYSTEM_PROMPT_PATH.read_text(encoding="utf-8") + "\n\n---\n\n"
        + f"### CASO JSON\n{json.dumps(case, ensure_ascii=False, indent=2)}\n\n"
        + f"### SÍNDROME INFERIDO\n{syndrome}\n\n"
        + f"### BANDERAS ROJAS DETERMINISTAS\n{json.dumps(fired, ensure_ascii=False, indent=2)}\n\n"
        + f"### DATOS FALTANTES DETERMINISTAS\n{json.dumps(missing, ensure_ascii=False, indent=2)}\n\n"
        + f"### ESCALAS\n{json.dumps(escalas, ensure_ascii=False, indent=2)}\n\n"
        + f"### CONTEXTO RAG ({len(chunks)} FRAGMENTOS)\n{rag_block}\n"
    )

    tpl = TEMPLATE_PATH.read_text(encoding="utf-8")
    rf_md = "\n".join(f"- **[{r['severity'].upper()}] {r['label']}** ({r['id']}, fuente {r['source_id']}, origen {r['source']}): {r['immediate_action']}" for r in fired) or "- Ninguna bandera roja determinista activada con los datos actuales (no equivale a descartarlas si faltan datos; ver sección 3)."
    miss_md = "\n".join(f"- **{m['field']}** ({m['source_id']}): {m['reason']}" for m in result["missing_information"]) or "- Sin datos críticos faltantes detectados por reglas."
    diff_md = "\n".join(f"- **{d['diagnostico']}** — Apoya: {'; '.join(d['supports'])}. En contra: {'; '.join(d['against'])}. Estudio sugerido: {d['suggested_test']}." for d in diffs) or "- Síndrome no clasificado o sin diferenciales definidos para esta fase: el médico debe completar la valoración."
    esc_md = "\n".join(f"- **{e['nombre']}**: {e['valor'] if e['calculable'] else 'No calculable / registrado'} — {e['interpretacion']}" + (f" (Faltan: {', '.join(e['datos_faltantes'])})" if e["datos_faltantes"] else "") for e in escalas)
    wk_md = "\n".join(f"- {w}" for w in workup) or "- Sin estudios sugeridos por el prototipo."

    def sect(title, items):
        return f"#### {title}\n" + ("\n".join(f"- {x}" for x in items) if items else "- Sin fragmentos pertinentes recuperados para esta fase.")
    if phase == "preoperatoria":
        plan = sect("Preparación preoperatoria", pre) + "\n\n" + sect("Consideraciones intraoperatorias previstas", intra)
    elif phase == "intraoperatoria":
        plan = sect("Consideraciones intraoperatorias", intra) + "\n\n" + sect("Plan postoperatorio derivado", post)
        if deferred:
            plan += "\n\n" + sect("Contexto preoperatorio relacionado (no intraoperatorio)", deferred)
    else:
        plan = sect("Seguimiento postoperatorio", post) + "\n\n" + sect("Consideraciones intraoperatorias relacionadas", intra)
    cit_md = "\n".join(f"- [{c['chunk_id']}] {c['fuente']} ({c['anio']}) — *{c['seccion']}* · Licencia: {c['license']} · Relación: {c['relacion']}" for c in citations) or "- Sin citas: no se recuperaron fragmentos pertinentes."

    note = tpl
    for k, v in {
        "{{case_id}}": result["case_id"], "{{generated_at}}": result["model_metadata"]["generated_at_utc"], "{{fase}}": str(phase),
        "{{sindrome}}": syndrome, "{{urgencia}}": urgencia, "{{conducta_sugerida}}": f"{conducta} — {conducta_detalle}", "{{case_summary}}": summary,
        "{{red_flags_md}}": rf_md, "{{missing_information_md}}": miss_md, "{{differentials_md}}": diff_md, "{{escalas_md}}": esc_md,
        "{{suggested_workup_md}}": wk_md, "{{phase_plan_md}}": plan, "{{citations_md}}": cit_md,
        "{{engine}}": result["model_metadata"]["engine"], "{{mode}}": result["model_metadata"]["mode"],
    }.items():
        note = note.replace(k, v)
    return result, note, prompt_txt


def main():
    p = argparse.ArgumentParser(description="Ejecutar consulta clínica local (Cirugía General)")
    p.add_argument("--case", type=Path, required=True)
    p.add_argument("--db", type=Path, default=DEFAULT_DB)
    p.add_argument("--out-dir", type=Path, default=None)
    args = p.parse_args()
    case = json.loads(args.case.read_text(encoding="utf-8"))
    if "input" in case:
        case = case["input"]
    result, note, prompt = run_consultation(case, args.db)
    clean = {k: v for k, v in result.items() if not k.startswith("_")}
    if args.out_dir:
        args.out_dir.mkdir(parents=True, exist_ok=True)
        cid = result["case_id"]
        (args.out_dir / f"{cid}.json").write_text(json.dumps(clean, ensure_ascii=False, indent=2), encoding="utf-8")
        (args.out_dir / f"{cid}.md").write_text(note, encoding="utf-8")
        (args.out_dir / f"{cid}_prompt.txt").write_text(prompt, encoding="utf-8")
        print(f"Guardado {cid} en {args.out_dir}")
    else:
        print(json.dumps(clean, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
