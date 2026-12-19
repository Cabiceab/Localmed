from localmed.modules import load_module
from localmed.paths import modules_dir
from localmed.rules import evaluate_rules


def test_chest_pain_requires_ecg_and_flags_hypotension():
    module = load_module(modules_dir() / "medicina-interna")
    result = evaluate_rules(
        module.rules,
        {
            "age": 60,
            "sex": "M",
            "chief_complaint": "Dolor torácico opresivo",
            "history_present_illness": "Opresión retroesternal. Aún no se ha tomado ECG.",
            "vitals": {"bp_sys": 82, "spo2": 96},
        },
    )
    labels = [flag["label"] for flag in result["red_flags"]]
    assert any("Inestabilidad" in label or "choque" in label.lower() for label in labels)
    assert any("ECG" in msg for msg in result["missing_information"])
    assert "guard-dolor-toracico-sin-ecg" in result["missing_data_alerts"]


def test_surgery_peritonitis_rule():
    module = load_module(modules_dir() / "cirugia-general")
    result = evaluate_rules(
        module.rules,
        {
            "case_id": "T1",
            "fase": "preoperatoria",
            "demografia": {"edad": 58, "sexo": "M"},
            "motivo_consulta": "Dolor abdominal",
            "signos_vitales": {"tas_mmhg": 110, "fc_lpm": 100},
            "examen_fisico": {"abdomen_en_tabla": True, "defensa_involuntaria": True, "rebote_generalizado": True},
        },
    )
    assert any(flag.get("id") == "RF_CG_PERITONITIS" for flag in result["red_flags"])
