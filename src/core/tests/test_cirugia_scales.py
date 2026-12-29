from localmed.scales import compute_scale, load_scale_defs


def test_new_surgery_scales_are_catalogued():
    ids = {item["id"] for item in load_scale_defs("cirugia-general")}
    assert {"rcri", "lrinec", "pas", "aas", "oakland", "burn_fluids", "shock_index", "hinchey", "atlanta", "rutherford"} <= ids


def test_rcri_counts_six_factors():
    assert compute_scale("rcri", {})["score"] == 0
    high = compute_scale("rcri", {
        "high_risk_surgery": True, "ischemic_heart_disease": True, "heart_failure": True,
        "cerebrovascular_disease": True, "insulin_diabetes": True, "creatinine_gt_2": True,
    })
    assert high["score"] == 6


def test_lrinec_cutoffs():
    low = compute_scale("lrinec", {
        "crp_mg_l": 10, "wbc_10e9": 8, "hemoglobin_g_dl": 14, "sodium_mmol_l": 140,
        "creatinine_mg_dl": 0.8, "glucose_mg_dl": 90,
    })
    assert low["score"] == 0
    high = compute_scale("lrinec", {
        "crp_mg_l": 180, "wbc_10e9": 26, "hemoglobin_g_dl": 10.5, "sodium_mmol_l": 130,
        "creatinine_mg_dl": 1.8, "glucose_mg_dl": 200,
    })
    # 4+2+2+2+2+1 = 13
    assert high["score"] == 13
    mid = compute_scale("lrinec", {
        "crp_mg_l": 150, "wbc_10e9": 15, "hemoglobin_g_dl": 13.5, "sodium_mmol_l": 135,
        "creatinine_mg_dl": 1.6, "glucose_mg_dl": 180,
    })
    # PCR ≥150 = 4; leucocitos 15 = 1; Hb 13.5 = 1; resto 0
    assert mid["score"] == 6


def test_pas_and_aas():
    pas = compute_scale("pas", {
        "cough_percussion_hop": True, "anorexia": True, "fever": True, "nausea_vomiting": True,
        "rlq_tenderness": True, "leukocytosis": True, "neutrophilia": True, "migration": True,
    })
    assert pas["score"] == 10
    aas = compute_scale("aas", {
        "sex": "M", "age": 30, "rlq_pain": True, "pain_relocation": True, "rlq_tenderness": True,
        "guarding": "severe", "wbc": 15, "neutrophils_pct": 85, "crp": 30, "symptom_hours": 12,
    })
    # 2+2+3+4+3+4+5 = 23
    assert aas["score"] == 23
    woman = compute_scale("aas", {
        "sex": "F", "age": 30, "rlq_tenderness": True, "wbc": 5, "neutrophils_pct": 40, "crp": 1, "symptom_hours": 30,
    })
    assert woman["score"] == 1


def test_oakland_low_risk_threshold():
    low = compute_scale("oakland", {
        "age": 35, "sex": "F", "heart_rate": 68, "systolic_bp": 162, "hemoglobin_g_l": 165,
    })
    assert low["score"] == 0
    high = compute_scale("oakland", {
        "age": 72, "sex": "M", "previous_lgib": True, "dre_blood": True,
        "heart_rate": 112, "systolic_bp": 88, "hemoglobin_g_l": 68,
    })
    # 2+1+1+1+3+5+22 = 35
    assert high["score"] == 35


def test_burn_fluids_aba_start_and_shock_index():
    fluids = compute_scale("burn_fluids", {"weight_kg": 70, "tbsa_pct": 30})
    assert fluids["score"] == 4200  # 2 * 70 * 30
    shock = compute_scale("shock_index", {"heart_rate": 120, "systolic_bp": 80})
    assert shock["score"] == 1.5


def test_grade_scales():
    assert compute_scale("hinchey", {"stage": "III"})["score"] == "III"
    assert compute_scale("atlanta", {"severity": "grave"})["score"] == "GRAVE"
    assert compute_scale("rutherford", {"grade": "IIb"})["score"] == "IIB"
    assert compute_scale("hinchey", {})["score"] is None
