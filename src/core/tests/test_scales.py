from localmed.scales import compute_scale, load_scale_defs


def test_catalogs():
    assert {"curb65", "qsofa", "news2", "heart", "meld_na"} <= {i["id"] for i in load_scale_defs("medicina-interna")}
    assert {"alvarado", "air", "caprini", "bisap", "ranson"} <= {i["id"] for i in load_scale_defs("cirugia-general")}
    assert {"acr_tirads", "acr_birads", "acr_lung_rads", "bosniak_2019"} <= {i["id"] for i in load_scale_defs("radiologia")}
    assert {"obgyn_bishop", "obgyn_preeclampsia_severidad", "obgyn_meows", "obgyn_shock_index", "obgyn_rmi1"} <= {i["id"] for i in load_scale_defs("ginecologia_obstetricia")}


def test_curb65_and_incomplete():
    high = compute_scale("curb65", {"confusion": True, "urea_mg_dl": 50, "respiratory_rate": 32, "systolic_bp": 88, "diastolic_bp": 50, "age": 70})
    assert high["score"] == 5
    missing = compute_scale("curb65", {"confusion": True})
    assert missing["score"] is None


def test_other_scores():
    assert compute_scale("qsofa", {"systolic_bp": 96, "respiratory_rate": 24, "glasgow": 14})["score"] == 3
    assert compute_scale("wells_pe", {"dvt_signs": True, "pe_most_likely": True})["score"] == 6
    assert compute_scale("glasgow_coma", {"eye": 4, "verbal": 5, "motor": 6})["score"] == 15
    assert compute_scale("alvarado", {"migration": True, "anorexia": True, "nausea_vomiting": True, "rlq_tenderness": True, "rebound": True, "fever": True, "leukocytosis": True, "left_shift": True})["score"] == 10
    assert compute_scale("tg18_cholangitis", {"vasopressors": True})["score"] == "III"
    assert 100 <= compute_scale("ckd_epi_2021", {"creatinine_mg_dl": 0.9, "age": 40, "sex": "M"})["score"] <= 120
    assert compute_scale("meld_na", {"bilirubin_mg_dl": 1, "inr": 1, "creatinine_mg_dl": 1, "sodium_meq_l": 137})["score"] == 6


def test_acr_tirads_points_and_spongiform():
    solid = compute_scale("acr_tirads", {
        "composition": "solid", "echogenicity": "very_hypoechoic", "shape": "taller",
        "margin": "lobulated_irregular", "punctate_echogenic_foci": True, "max_diameter_cm": 1.2,
    })
    # 2+3+3+2+3 = 13 → TR5
    assert solid["score"] == "TR5"
    spongiform = compute_scale("acr_tirads", {"composition": "spongiform"})
    assert spongiform["score"] == "TR1"
    tr3 = compute_scale("acr_tirads", {
        "composition": "solid", "echogenicity": "hyper_iso", "shape": "wider", "margin": "smooth",
    })
    # 2+1+0+0 = 3 → TR3
    assert tr3["score"] == "TR3"


def test_birads_helper_and_lung_rads_and_bosniak():
    birads = compute_scale("acr_birads", {"category": "4B"})
    assert birads["score"] == "4B"
    assert "10 %" in birads["interpretation"] or "10%" in birads["interpretation"] or "> 10" in birads["interpretation"]
    lung = compute_scale("acr_lung_rads", {"nodule_type": "solid", "mean_diameter_mm": 9, "nodule_status": "baseline"})
    assert lung["score"] == "4A"
    lung_s = compute_scale("acr_lung_rads", {"nodule_type": "solid", "mean_diameter_mm": 4, "nodule_status": "baseline", "s_modifier": True})
    assert lung_s["score"] == "2S"
    bosniak = compute_scale("bosniak_2019", {"simple_cyst": True})
    assert bosniak["score"] == "I"
    bosniak4 = compute_scale("bosniak_2019", {"enhancing_nodule": True})
    assert bosniak4["score"] == "IV"


def test_ranson_gallstone_vs_non_gallstone_cutoffs():
    # Edad 60 puntúa en no litiásica (>55) y no en litiásica (>70).
    non = compute_scale("ranson", {
        "etiology": "non_gallstone", "age": 60, "wbc": 17000, "glucose_mg_dl": 210, "ldh": 360, "ast": 260,
        "calcium_mg_dl": 7.5, "hematocrit_fall_pct": 12, "pao2_mmhg": 55, "bun_rise_mg_dl": 6, "base_deficit": 5, "fluid_sequestration_l": 7,
    })
    gall = compute_scale("ranson", {
        "etiology": "gallstone", "age": 60, "wbc": 17000, "glucose_mg_dl": 210, "ldh": 360, "ast": 260,
        "calcium_mg_dl": 7.5, "hematocrit_fall_pct": 12, "bun_rise_mg_dl": 6, "base_deficit": 6, "fluid_sequestration_l": 7,
    })
    assert non["score"] == 11
    # litiásica: edad/leucocitos/glucosa/LDH no alcanzan cortes; AST sí; 48 h: calcio, Hto, BUN >2, base >5, fluidos >4.
    assert gall["score"] == 6
    partial = compute_scale("ranson", {"etiology": "non_gallstone", "age": 40, "wbc": 8000, "glucose_mg_dl": 90, "ldh": 100, "ast": 20})
    assert str(partial["score"]).startswith("ingreso")
