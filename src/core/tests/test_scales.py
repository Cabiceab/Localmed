from localmed.scales import compute_scale, load_scale_defs


def test_catalogs():
    assert {"curb65", "qsofa", "news2", "heart", "meld_na"} <= {i["id"] for i in load_scale_defs("medicina-interna")}
    assert {"alvarado", "air", "caprini", "bisap"} <= {i["id"] for i in load_scale_defs("cirugia-general")}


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
