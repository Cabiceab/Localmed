import json
from pathlib import Path

import pytest

from localmed import BETA_NOTICE
from localmed.export import export_result

APP = Path(__file__).resolve().parents[3] / "src" / "desktop" / "src" / "App.tsx"


def test_app_shows_the_same_notice():
    source = APP.read_text(encoding="utf-8")
    assert f'const BETA_NOTICE = "{BETA_NOTICE}"' in source
    assert "{BETA_NOTICE}</p>" in source


@pytest.mark.parametrize("fmt", ["txt", "md", "html"])
@pytest.mark.parametrize("status", ["draft", "validated"])
def test_export_carries_notice_even_when_validated(client, fmt, status):
    path = export_result("beta-prueba", {"status": status}, fmt)
    assert BETA_NOTICE in path.read_text(encoding="utf-8")


def test_json_export_carries_notice(client):
    path = export_result("beta-prueba", {"status": "draft"}, "json")
    assert json.loads(path.read_text(encoding="utf-8"))["aviso_beta"] == BETA_NOTICE
