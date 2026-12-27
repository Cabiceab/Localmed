import json
from pathlib import Path

from localmed.licensing import LicenseError, parse_license_file, verify_license


def test_trial_license_verifies():
    path = Path(__file__).resolve().parents[3] / "tools" / "license-issuer" / "samples" / "trial.lic"
    payload = verify_license(parse_license_file(path.read_text(encoding="utf-8")))
    assert "medicina-interna" in payload["modules"]
    assert "pediatria" in payload["modules"]
    assert "ginecologia_obstetricia" in payload["modules"]
    assert payload["trial"] is True


def test_tampered_license_fails():
    path = Path(__file__).resolve().parents[3] / "tools" / "license-issuer" / "samples" / "trial.lic"
    obj = json.loads(path.read_text(encoding="utf-8"))
    obj["payload"]["holder"] = "Atacante"
    try:
        verify_license(obj)
        assert False, "debía fallar"
    except LicenseError:
        pass
