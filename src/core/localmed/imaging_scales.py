"""Fórmulas deterministas de escalas de imagen y Ranson.

Los criterios se tomaron de las publicaciones citadas en cada JSON.
No se inventan umbrales: si falta un dato publicado, la escala queda incompleta.
"""
from __future__ import annotations

from typing import Any


def _num(value: Any) -> float | None:
    if value in (None, ""):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _truthy(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    if value in (None, ""):
        return False
    return str(value).strip().lower() in {"1", "true", "si", "sí", "yes", "on"}


def _choice(value: Any) -> str:
    return str(value or "").strip().lower()


COMPOSITION_POINTS = {
    "cystic": 0,
    "spongiform": 0,
    "mixed": 1,
    "solid": 2,
}
ECHOGENICITY_POINTS = {
    "anechoic": 0,
    "hyper_iso": 1,
    "hypoechoic": 2,
    "very_hypoechoic": 3,
}
SHAPE_POINTS = {"wider": 0, "taller": 3}
MARGIN_POINTS = {"smooth": 0, "ill_defined": 0, "lobulated_irregular": 2, "ete": 3}


def acr_tirads(inputs: dict[str, Any]):
    composition = _choice(inputs.get("composition"))
    if composition not in COMPOSITION_POINTS:
        return None, [], ["Composición"]
    if composition != "spongiform":
        needed = ["echogenicity", "shape", "margin"]
        missing = [k for k in needed if inputs.get(k) in (None, "")]
        if missing:
            return None, [], missing
    details = []
    if composition == "spongiform":
        details.append({"label": "Composición espongiforme (>50 % espacios quísticos): 0 puntos; no se suman otras categorías (ACR TI-RADS 2017).", "points": 0, "matched": True})
        score = 0.0
    else:
        echo = _choice(inputs.get("echogenicity"))
        shape = _choice(inputs.get("shape"))
        margin = _choice(inputs.get("margin"))
        if echo not in ECHOGENICITY_POINTS or shape not in SHAPE_POINTS or margin not in MARGIN_POINTS:
            return None, [], ["Ecogenicidad, forma o margen"]
        parts = [
            ("Composición", COMPOSITION_POINTS[composition]),
            ("Ecogenicidad", ECHOGENICITY_POINTS[echo]),
            ("Forma", SHAPE_POINTS[shape]),
            ("Margen", MARGIN_POINTS[margin]),
            ("Macrocalcificaciones", 1 if _truthy(inputs.get("macrocalcifications")) else 0),
            ("Calcificaciones periféricas", 2 if _truthy(inputs.get("peripheral_calcifications")) else 0),
            ("Focos ecogénicos puntiformes", 3 if _truthy(inputs.get("punctate_echogenic_foci")) else 0),
        ]
        score = float(sum(p for _, p in parts))
        details = [{"label": a, "points": b, "matched": b > 0 or a in {"Composición", "Ecogenicidad", "Forma", "Margen"}} for a, b in parts]
    if score == 0:
        level = "TR1"
    elif score == 2:
        level = "TR2"
    elif score == 3:
        level = "TR3"
    elif 4 <= score <= 6:
        level = "TR4"
    elif score >= 7:
        level = "TR5"
    else:
        return None, details, ["Puntaje 1 no corresponde a un nivel ACR TI-RADS publicado"]
    size = _num(inputs.get("max_diameter_cm"))
    rec = _tirads_recommendation(level, size)
    details.append({"label": f"Nivel {level}", "points": score, "matched": True, "recommendation": rec})
    return level, details, []


def _tirads_recommendation(level: str, size_cm: float | None) -> str:
    table = {
        "TR1": "Benigno. No se recomienda PAAF.",
        "TR2": "No sospechoso. No se recomienda PAAF.",
        "TR3": "Levemente sospechoso. PAAF si ≥ 2,5 cm; seguimiento si ≥ 1,5 cm.",
        "TR4": "Moderadamente sospechoso. PAAF si ≥ 1,5 cm; seguimiento si ≥ 1 cm.",
        "TR5": "Altamente sospechoso. PAAF si ≥ 1 cm; seguimiento si ≥ 0,5 cm. Nódulos TR5 de 5–9 mm: la PAAF puede considerarse en decisión compartida (microcarcinoma papilar).",
    }
    text = table[level]
    if size_cm is None:
        return text + " Indique el diámetro máximo para aplicar el umbral de tamaño."
    fna = {"TR3": 2.5, "TR4": 1.5, "TR5": 1.0}.get(level)
    follow = {"TR3": 1.5, "TR4": 1.0, "TR5": 0.5}.get(level)
    if fna is not None and size_cm >= fna:
        return text + f" Diámetro {size_cm:g} cm: alcanza umbral de PAAF."
    if follow is not None and size_cm >= follow:
        return text + f" Diámetro {size_cm:g} cm: seguimiento ecográfico, sin umbral de PAAF."
    if level in {"TR1", "TR2"}:
        return text
    return text + f" Diámetro {size_cm:g} cm: por debajo del umbral de seguimiento publicado."


BIRADS = {
    "0": ("Incompleta", "Se necesita evaluación de imagen adicional y/o comparación con estudios previos.", "N/A"),
    "1": ("Negativa", "Tamizaje de rutina.", "Probabilidad de malignidad esencialmente 0 %."),
    "2": ("Benigna", "Tamizaje de rutina.", "Probabilidad de malignidad esencialmente 0 %."),
    "3": ("Probablemente benigna", "Seguimiento a intervalo corto (6 meses) o vigilancia continuada.", "> 0 % pero ≤ 2 %."),
    "4": ("Sospechosa", "Se recomienda diagnóstico tisular.", "> 2 % pero < 95 %."),
    "4A": ("Sospecha baja", "Se recomienda diagnóstico tisular.", "> 2 % a ≤ 10 %."),
    "4B": ("Sospecha moderada", "Se recomienda diagnóstico tisular.", "> 10 % a ≤ 50 %."),
    "4C": ("Sospecha alta", "Se recomienda diagnóstico tisular.", "> 50 % a < 95 %."),
    "5": ("Altamente sugestiva de malignidad", "Se recomienda diagnóstico tisular.", "≥ 95 %."),
    "6": ("Malignidad conocida confirmada por biopsia", "Escisión quirúrgica cuando sea clínicamente apropiado.", "N/A"),
}


def acr_birads(inputs: dict[str, Any]):
    raw = str(inputs.get("category") or "").strip().upper().replace("BI-RADS", "").replace(" ", "")
    aliases = {"4a": "4A", "4b": "4B", "4c": "4C"}
    key = aliases.get(raw.lower(), raw)
    if key not in BIRADS:
        return None, [], ["Categoría BI-RADS"]
    name, action, likelihood = BIRADS[key]
    details = [
        {"label": f"BI-RADS {key}: {name}", "points": 0, "matched": True},
        {"label": action, "points": 0, "matched": True},
        {"label": likelihood, "points": 0, "matched": True},
    ]
    return key, details, []


def _lung_rank(code: str) -> int:
    order = {"0": 0, "1": 1, "2": 2, "3": 3, "4A": 4, "4B": 5, "4X": 6}
    return order.get(code, -1)


def acr_lung_rads(inputs: dict[str, Any]):
    if _truthy(inputs.get("incomplete")) or _truthy(inputs.get("inflammatory_infectious")):
        details = [{"label": "Categoría 0: incompleta o hallazgos inflamatorios/infecciosos.", "points": 0, "matched": True}]
        score = "0"
        if _truthy(inputs.get("s_modifier")):
            score = "0S"
        return score, details, []
    if _truthy(inputs.get("no_nodule")) or _truthy(inputs.get("benign_nodule_features")):
        score = "1S" if _truthy(inputs.get("s_modifier")) else "1"
        return score, [{"label": "Sin nódulos o nódulo con rasgos benignos (calcificación completa/central/palomitas/anillos o contenido graso).", "points": 0, "matched": True}], []

    ntype = _choice(inputs.get("nodule_type"))
    size = _num(inputs.get("mean_diameter_mm"))
    solid = _num(inputs.get("solid_component_mm"))
    status = _choice(inputs.get("nodule_status") or "baseline")
    if ntype not in {"solid", "part_solid", "ground_glass", "juxtapleural", "airway_subsegmental", "airway_segmental"}:
        return None, [], ["Tipo de nódulo"]
    if ntype in {"solid", "part_solid", "ground_glass", "juxtapleural"} and size is None:
        return None, [], ["Diámetro medio (mm)"]
    if ntype == "part_solid" and solid is None:
        return None, [], ["Componente sólido (mm)"]

    category = "2"
    reason = ""
    if ntype == "juxtapleural":
        if size < 10 and _truthy(inputs.get("juxtapleural_benign_shape", True)):
            category, reason = "2", "Nódulo yuxtapleural < 10 mm, sólido, márgenes lisos y forma oval/lentiforme/triangular."
        else:
            ntype = "solid"
    if ntype == "airway_subsegmental":
        category, reason = "2", "Nódulo de vía aérea subsegmentaria en basal, nuevo o estable."
    elif ntype == "airway_segmental":
        if status in {"stable", "growing"}:
            category, reason = "4B", "Nódulo de vía aérea segmentaria o más proximal, estable o en crecimiento."
        else:
            category, reason = "4A", "Nódulo de vía aérea segmentaria o más proximal en el estudio basal."
    elif ntype == "ground_glass":
        if size < 30:
            category, reason = "2", "Nódulo no sólido (GGN) < 30 mm."
        elif _truthy(inputs.get("slow_growing_ggn")):
            category, reason = "2", "GGN ≥ 30 mm estable o de crecimiento lento (nota 7 Lung-RADS v2022)."
        else:
            category, reason = "3", "GGN ≥ 30 mm en basal o nuevo."
    elif ntype == "part_solid":
        category, reason = _part_solid_category(size, solid, status)
    elif ntype == "solid":
        category, reason = _solid_category(size, status)

    if _truthy(inputs.get("category3_stable_6m")) and category == "3":
        category, reason = "2", "Lesión categoría 3 estable o disminuida a los 6 meses."
    if _truthy(inputs.get("category4a_stable_3m")) and category == "4A" and ntype != "airway_segmental":
        category, reason = "3", "Lesión 4A estable o disminuida a los 3 meses (excepto nódulos de vía aérea)."
    if _truthy(inputs.get("category4b_proven_benign")) and category == "4B":
        category, reason = "2", "Lesión 4B demostrada benigna tras estudio diagnóstico apropiado."
    if _truthy(inputs.get("slow_growing_solid_or_part_solid")) and ntype in {"solid", "part_solid"}:
        category, reason = "4B", "Nódulo sólido o parcialmente sólido de crecimiento lento en múltiples cribados (nota 8)."
    if _truthy(inputs.get("additional_suspicious_features")) and _lung_rank(category) >= _lung_rank("3"):
        category, reason = "4X", "Categoría 3 o 4 con rasgos adicionales que aumentan la sospecha (p. ej. especulación, adenopatías)."

    score = category + ("S" if _truthy(inputs.get("s_modifier")) else "")
    details = [{"label": reason or category, "points": 0, "matched": True}]
    if _truthy(inputs.get("s_modifier")):
        details.append({"label": "Modificador S: hallazgo clínica o potencialmente significativo no relacionado con cáncer de pulmón.", "points": 0, "matched": True})
    return score, details, []


def _solid_category(size: float, status: str) -> tuple[str, str]:
    if status == "new":
        if size < 4:
            return "2", "Nódulo sólido nuevo < 4 mm."
        if size < 6:
            return "3", "Nódulo sólido nuevo de 4 mm a < 6 mm."
        if size < 8:
            return "4A", "Nódulo sólido nuevo de 6 mm a < 8 mm."
        return "4B", "Nódulo sólido nuevo ≥ 8 mm."
    if status == "growing":
        if size < 8:
            return "4A", "Nódulo sólido en crecimiento < 8 mm."
        return "4B", "Nódulo sólido nuevo o en crecimiento ≥ 8 mm."
    if size < 6:
        return "2", "Nódulo sólido < 6 mm en basal."
    if size < 8:
        return "3", "Nódulo sólido ≥ 6 mm a < 8 mm en basal."
    if size < 15:
        return "4A", "Nódulo sólido ≥ 8 mm a < 15 mm en basal."
    return "4B", "Nódulo sólido ≥ 15 mm en basal."


def _part_solid_category(total: float, solid: float, status: str) -> tuple[str, str]:
    if status == "new":
        if total < 6:
            return "3", "Nódulo parcialmente sólido nuevo < 6 mm de diámetro total."
        if solid < 4:
            return "4A", "Nódulo parcialmente sólido nuevo o en crecimiento con componente sólido < 4 mm."
        return "4B", "Componente sólido nuevo o en crecimiento ≥ 4 mm."
    if status == "growing":
        if solid < 4:
            return "4A", "Componente sólido nuevo o en crecimiento < 4 mm."
        return "4B", "Componente sólido nuevo o en crecimiento ≥ 4 mm."
    if total < 6:
        return "2", "Nódulo parcialmente sólido < 6 mm de diámetro total en basal."
    if solid < 6:
        return "3", "Parcialmente sólido ≥ 6 mm total con componente sólido < 6 mm en basal."
    if solid < 8:
        return "4A", "Parcialmente sólido ≥ 6 mm total con componente sólido ≥ 6 mm a < 8 mm."
    return "4B", "Componente sólido ≥ 8 mm en basal."


def bosniak_2019(inputs: dict[str, Any]):
    if _truthy(inputs.get("enhancing_nodule")):
        return "IV", [{"label": "Nódulo realzado: protrusión convexa de cualquier tamaño con márgenes agudos, o ≥ 4 mm con márgenes obtusos.", "points": 0, "matched": True}], []
    wall = _num(inputs.get("wall_or_septa_thickness_mm"))
    if _truthy(inputs.get("thick_enhancing_wall_or_septa")) or (wall is not None and wall >= 4 and _truthy(inputs.get("wall_or_septa_enhances"))):
        return "III", [{"label": "Pared o septos realizados ≥ 4 mm (engrosados) sin nódulo.", "points": 0, "matched": True}], []
    if _truthy(inputs.get("irregular_obtuse_protrusion_le_3mm")):
        return "III", [{"label": "Engrosamiento irregular: protrusión obtusa ≤ 3 mm.", "points": 0, "matched": True}], []
    septa = _num(inputs.get("septa_count"))
    if _truthy(inputs.get("many_enhancing_thin_septa")) or (septa is not None and septa >= 4 and (wall is None or wall <= 2) and _truthy(inputs.get("wall_or_septa_enhances"))):
        return "IIF", [{"label": "Muchos (≥ 4) septos finos (≤ 2 mm) realizados.", "points": 0, "matched": True}], []
    if wall is not None and 2 < wall < 4 and _truthy(inputs.get("wall_or_septa_enhances")):
        return "IIF", [{"label": "Pared o septo mínimamente engrosado (3 mm) y realizado.", "points": 0, "matched": True}], []
    if _truthy(inputs.get("heterogeneous_t1_hyperintense_mri")):
        return "IIF", [{"label": "Masa heterogéneamente hiperintensa en T1 sin contraste, sin criterios III/IV.", "points": 0, "matched": True}], []
    if _truthy(inputs.get("simple_cyst")) or (
        (wall is None or wall <= 2)
        and (septa is None or septa == 0)
        and not _truthy(inputs.get("calcification_any"))
        and _choice(inputs.get("fluid_character") or "simple") in {"simple", "csf", ""}
        and not _truthy(inputs.get("enhancing_nodule"))
    ):
        if inputs.get("wall_or_septa_thickness_mm") in (None, "") and not _truthy(inputs.get("simple_cyst")) and septa is None:
            return None, [], ["Rasgos Bosniak (quiste simple o hallazgos de pared/septos)"]
        if _truthy(inputs.get("simple_cyst")) or ((wall is None or wall <= 2) and (septa or 0) == 0 and not _truthy(inputs.get("calcification_any"))):
            if _truthy(inputs.get("simple_cyst")):
                return "I", [{"label": "Quiste simple: pared lisa ≤ 2 mm, líquido homogéneo, sin septos ni calcificación.", "points": 0, "matched": True}], []
    if (septa is not None and 1 <= septa <= 3 and (wall is None or wall <= 2)) or _truthy(inputs.get("few_thin_septa")) or _truthy(inputs.get("calcification_any")):
        return "II", [{"label": "Pared lisa ≤ 2 mm con 1–3 septos finos y/o calcificación de cualquier tipo.", "points": 0, "matched": True}], []
    hu = _num(inputs.get("attenuation_hu"))
    if hu is not None and hu >= 70 and _truthy(inputs.get("homogeneous")) and not _truthy(inputs.get("enhances")):
        return "II", [{"label": "Masa homogénea ≥ 70 HU en TC sin contraste.", "points": 0, "matched": True}], []
    if hu is not None and hu > 20 and _truthy(inputs.get("homogeneous")) and _truthy(inputs.get("nonenhancing_renal_mass_protocol")):
        return "II", [{"label": "Masa homogénea > 20 HU y no realizada en protocolo de masa renal.", "points": 0, "matched": True}], []
    if _truthy(inputs.get("too_small_to_characterize")):
        return "II", [{"label": "Masa homogénea de baja atenuación demasiado pequeña para caracterizar.", "points": 0, "matched": True}], []
    if _truthy(inputs.get("t2_csf_like")) or _truthy(inputs.get("t1_markedly_hyperintense")):
        return "II", [{"label": "Masa homogénea con señal tipo LCR en T2 o marcadamente hiperintensa en T1 sin contraste.", "points": 0, "matched": True}], []
    return None, [], ["Rasgos insuficientes para asignar clase Bosniak v2019"]


def ranson(inputs: dict[str, Any]):
    etiology = _choice(inputs.get("etiology"))
    if etiology not in {"gallstone", "biliar", "litiásica", "litiasica", "non_gallstone", "no_biliar", "alcohol", "otra"}:
        return None, [], ["Etiología (litiásica vs no litiásica)"]
    gallstone = etiology in {"gallstone", "biliar", "litiásica", "litiasica"}
    age = _num(inputs.get("age"))
    wbc = _num(inputs.get("wbc"))
    glucose = _num(inputs.get("glucose_mg_dl"))
    ldh = _num(inputs.get("ldh"))
    ast = _num(inputs.get("ast"))
    admission_missing = [label for key, label, val in (
        ("age", "Edad", age), ("wbc", "Leucocitos", wbc), ("glucose_mg_dl", "Glucosa", glucose),
        ("ldh", "LDH", ldh), ("ast", "AST", ast),
    ) if val is None]
    if admission_missing:
        return None, [], admission_missing

    if gallstone:
        admission = [
            ("Edad > 70 años", age > 70),
            ("Leucocitos > 18 000/mm³", wbc > 18000),
            ("Glucosa > 220 mg/dL", glucose > 220),
            ("LDH > 400 UI/L", ldh > 400),
            ("AST > 250 UI/L", ast > 250),
        ]
        forty_eight_spec = [
            ("calcium_mg_dl", "Calcio < 8,0 mg/dL", lambda v: v < 8.0),
            ("hematocrit_fall_pct", "Descenso de hematocrito > 10 puntos", lambda v: v > 10),
            ("bun_rise_mg_dl", "Aumento de BUN > 2 mg/dL", lambda v: v > 2),
            ("base_deficit", "Déficit de base > 5 mEq/L", lambda v: v > 5),
            ("fluid_sequestration_l", "Secuestro de líquidos > 4 L", lambda v: v > 4),
        ]
        max_score = 10
        variant = "litiásica (Ranson 1979; 10 criterios; sin PaO2)"
    else:
        admission = [
            ("Edad > 55 años", age > 55),
            ("Leucocitos > 16 000/mm³", wbc > 16000),
            ("Glucosa > 200 mg/dL", glucose > 200),
            ("LDH > 350 UI/L", ldh > 350),
            ("AST > 250 UI/L", ast > 250),
        ]
        forty_eight_spec = [
            ("calcium_mg_dl", "Calcio < 8,0 mg/dL", lambda v: v < 8.0),
            ("hematocrit_fall_pct", "Descenso de hematocrito > 10 puntos", lambda v: v > 10),
            ("pao2_mmhg", "PaO2 < 60 mmHg", lambda v: v < 60),
            ("bun_rise_mg_dl", "Aumento de BUN > 5 mg/dL", lambda v: v > 5),
            ("base_deficit", "Déficit de base > 4 mEq/L", lambda v: v > 4),
            ("fluid_sequestration_l", "Secuestro de líquidos > 6 L", lambda v: v > 6),
        ]
        max_score = 11
        variant = "no litiásica (Ranson 1974; 11 criterios)"

    details = [{"label": f"Variante {variant}", "points": 0, "matched": True}]
    score = 0.0
    for label, hit in admission:
        details.append({"label": f"Ingreso: {label}", "points": 1 if hit else 0, "matched": hit})
        score += 1 if hit else 0

    missing_48 = [label for key, label, _pred in forty_eight_spec if _num(inputs.get(key)) is None]
    complete_48 = not missing_48
    if complete_48:
        for key, label, pred in forty_eight_spec:
            hit = bool(pred(_num(inputs.get(key))))
            details.append({"label": f"48 h: {label}", "points": 1 if hit else 0, "matched": hit})
            score += 1 if hit else 0
        details.append({"label": f"Puntaje completo {int(score)}/{max_score}", "points": score, "matched": True})
        return score, details, []

    details.append({"label": "Puntaje de ingreso únicamente; el Ranson completo exige los criterios de 48 horas.", "points": score, "matched": True})
    details.append({"label": "Faltan criterios de 48 h: " + ", ".join(missing_48), "points": 0, "matched": False})
    return f"ingreso {int(score)}/{5}", details, []
