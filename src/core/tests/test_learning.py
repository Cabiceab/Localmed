from __future__ import annotations

import pytest

from localmed import learning
from localmed.clinical_reasoner import detect_complaints, reason

MI = "medicina-interna"
ODD = "siento un yunque encima"


@pytest.fixture(autouse=True)
def _clean_memory():
    learning.clear_memory()
    yield
    learning.clear_memory()


def case(text: str, **extra) -> dict:
    return {"age": 50, "sex": "M", "chief_complaint": text, **extra}


def sign(client, case_id: str, text: str, motivo: str, module: str = MI) -> dict:
    body = {"module_id": module, "case_id": case_id, "input": case(text, motivo_id=motivo)}
    assert client.post("/api/v1/cases", json=body).status_code == 200
    response = client.put(f"/api/v1/cases/{case_id}/validate", json={"edited": {"x": 1}})
    assert response.status_code == 200
    return response.json()


def ids(client, text: str, **extra) -> list[str]:
    data = client.post("/api/v1/clinical/context", json={"module_id": MI, "input": case(text, **extra)}).json()
    return [item["id"] for item in data["complaints"]]


def memorize(*examples: tuple[str, str]) -> None:
    learning._examples = tuple((MI, learning.phrase_key(case(text)), motivo) for text, motivo in examples)


def test_learns_after_two_signed_cases_and_survives_restart(client):
    assert ids(client, ODD) == ["no_clasificado"]
    assert sign(client, "A", ODD, "dolor_toracico")["learned"]
    sign(client, "A", ODD, "dolor_toracico")  # firmar otra vez no cuenta doble
    assert ids(client, ODD) == ["no_clasificado"]
    sign(client, "B", "hace 3 dias siento un yunque encima", "dolor_toracico")
    assert ids(client, ODD)[0] == "dolor_toracico"
    assert ids(client, "desde ayer siento como un yunque encima")[0] == "dolor_toracico"

    from localmed import api

    learning.clear_memory()
    learning.reload(api.STATE.conn)
    assert ids(client, ODD)[0] == "dolor_toracico"


def test_does_not_learn_without_explicit_choice_or_with_unknown_motive(client):
    assert not sign(client, "A", ODD, "")["learned"]
    assert not sign(client, "B", ODD, "no-existe")["learned"]
    assert client.get("/api/v1/learning").json()["items"] == []


def test_phrase_and_motive_are_encrypted_on_disk(client):
    from localmed import api

    sign(client, "A", ODD, "dolor_toracico")
    row = api.STATE.conn.execute("SELECT * FROM learned_motives").fetchone()
    assert "yunque" not in str(tuple(row)) and "dolor_toracico" not in str(tuple(row))


def test_toggle_and_forget(client):
    for case_id in "AB":
        sign(client, case_id, ODD, "dolor_toracico")
    assert all(item["active"] for item in client.get("/api/v1/learning").json()["items"])
    assert client.put("/api/v1/learning", json={"enabled": False}).json()["enabled"] is False
    assert ids(client, ODD) == ["no_clasificado"]
    assert not sign(client, "C", ODD, "dolor_toracico")["learned"]
    client.put("/api/v1/learning", json={"enabled": True})
    assert ids(client, ODD)[0] == "dolor_toracico"
    assert len(client.delete("/api/v1/learning/A").json()["items"]) == 1
    assert ids(client, ODD) == ["no_clasificado"]
    assert client.delete("/api/v1/learning/A").status_code == 404


def test_learning_failure_never_blocks_signature(client, monkeypatch):
    from localmed.crypto import CryptoError

    def fail(*_args):
        raise CryptoError("bloqueado")

    monkeypatch.setattr(learning, "learn", fail)
    assert sign(client, "A", ODD, "dolor_toracico")["status"] == "validated"


def test_tie_is_not_applied():
    memorize((ODD, "dolor_toracico"), (ODD, "dolor_toracico"), (ODD, "cefalea"), (ODD, "cefalea"))
    assert learning.suggest(case(ODD), MI) is None


def test_negation_and_other_module_do_not_match():
    memorize((ODD, "dolor_toracico"), (ODD, "dolor_toracico"))
    assert learning.suggest(case("no siento un yunque encima"), MI) is None
    assert learning.suggest(case(ODD), "cirugia-general") is None


def test_never_displaces_recognized_motive_or_its_flags():
    text = "dolor en el pecho opresivo"
    before = reason(case(text), MI)
    memorize((text, "cefalea"), (text, "cefalea"))
    after = reason(case(text), MI)
    count = len(before["complaints"])
    assert [c["id"] for c in after["complaints"]][:count] == [c["id"] for c in before["complaints"]]
    assert after["complaints"][-1] == {**after["complaints"][-1], "id": "cefalea", "learned": True}
    assert {f["label"] for f in before["red_flags"]} <= {f["label"] for f in after["red_flags"]}
    assert after["differentials"][: len(before["differentials"])] == before["differentials"]


def test_respects_age_and_sex():
    memorize((ODD, "fiebre_neonato"), (ODD, "fiebre_neonato"))
    assert detect_complaints(case(ODD), MI) == []


def test_manual_choice_still_wins():
    memorize((ODD, "dolor_toracico"), (ODD, "dolor_toracico"))
    assert detect_complaints(case(ODD, motivo_id="cefalea"), MI)[0]["id"] == "cefalea"
