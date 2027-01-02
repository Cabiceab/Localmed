from localmed.scales import compute_scale, load_scale_defs


NEW_SCALES = {
    "spesi", "cha2ds2_va", "abcd2", "aims65", "anion_gap", "corrected_sodium", "corrected_calcium",
    "fena", "fib4", "apri", "maddrey", "cockcroft_gault", "winter", "kdigo_aki", "light_criteria",
    "sofa", "four_ts",
}


def test_new_mi_scales_are_registered():
    ids = {item["id"] for item in load_scale_defs("medicina-interna")}
    assert NEW_SCALES <= ids


def test_spesi_low_and_high():
    low = compute_scale("spesi", {"age": 60, "cancer": False, "chronic_cardiopulmonary": False, "pulse": 80, "systolic_bp": 120, "spo2": 96})
    assert low["score"] == 0
    high = compute_scale("spesi", {"age": 81, "cancer": True, "chronic_cardiopulmonary": False, "pulse": 110, "systolic_bp": 99, "spo2": 89})
    assert high["score"] == 5


def test_cha2ds2_va_omits_sex_and_scores_age():
    # IC 1 + edad >=75 (2) + ACV previo (2) = 5. El sexo no suma.
    result = compute_scale("cha2ds2_va", {"heart_failure": True, "hypertension": False, "age": 76, "diabetes": False, "stroke": True, "vascular": False, "sex": "F"})
    assert result["score"] == 5
    age_band = compute_scale("cha2ds2_va", {"age": 70})
    assert age_band["score"] == 1


def test_abcd2_and_aims65():
    assert compute_scale("abcd2", {"age": 70, "systolic_bp": 150, "diastolic_bp": 80, "unilateral_weakness": True, "duration_min": 90, "diabetes": True})["score"] == 7
    assert compute_scale("aims65", {"albumin_g_dl": 2.5, "inr": 1.8, "altered_mental_status": True, "systolic_bp": 88, "age": 70})["score"] == 5


def test_electrolyte_and_renal_formulas():
    assert compute_scale("anion_gap", {"sodium": 140, "chloride": 104, "bicarbonate": 24})["score"] == 12
    assert compute_scale("corrected_sodium", {"sodium": 130, "glucose_mg_dl": 600})["score"] == 138
    assert compute_scale("corrected_calcium", {"calcium_mg_dl": 8.0, "albumin_g_dl": 2.0})["score"] == 9.6
    assert compute_scale("fena", {"urine_na": 20, "plasma_na": 140, "urine_cr": 100, "plasma_cr": 1.0})["score"] == 0.14
    assert compute_scale("cockcroft_gault", {"age": 40, "weight_kg": 72, "creatinine_mg_dl": 1.0, "sex": "M"})["score"] == 100
    assert compute_scale("kdigo_aki", {"creatinine_mg_dl": 3.0, "baseline_creatinine_mg_dl": 1.0})["score"] == 3
    assert compute_scale("winter", {"bicarbonate": 12})["score"] == 26


def test_liver_pleural_sepsis_and_hit_scores():
    # FIB-4 = (50 * 80) / (100 * sqrt(40))
    assert compute_scale("fib4", {"age": 50, "ast": 80, "alt": 40, "platelets": 100})["score"] == 6.32
    assert compute_scale("apri", {"ast": 80, "platelets": 100, "ast_uln": 40})["score"] == 2.0
    assert compute_scale("maddrey", {"pt_patient": 20, "pt_control": 12, "bilirubin_mg_dl": 8})["score"] == 44.8
    assert compute_scale("light_criteria", {"pleural_protein": 4.0, "serum_protein": 6.0, "pleural_ldh": 300, "serum_ldh": 200})["score"] == "exudado"
    assert compute_scale("light_criteria", {"pleural_protein": 2.0, "serum_protein": 7.0, "pleural_ldh": 100, "serum_ldh": 200, "serum_ldh_uln": 250})["score"] == "trasudado"
    assert compute_scale("sofa", {"pao2_fio2": 250, "platelets": 80, "bilirubin_mg_dl": 2.5, "map_mmhg": 65, "glasgow": 14, "creatinine_mg_dl": 1.5})["score"] == 9
    assert compute_scale("four_ts", {"thrombocytopenia_points": 2, "timing_points": 2, "thrombosis_points": 1, "other_causes_points": 1})["score"] == 6
    incomplete = compute_scale("fib4", {"age": 50})
    assert incomplete["score"] is None
