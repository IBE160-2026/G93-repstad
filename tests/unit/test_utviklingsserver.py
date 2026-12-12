"""Utviklingsserveren (AD-5, AD-19): mock-port, falsk nøkkel, atskilt fra appens oppstart."""

import ast
from pathlib import Path

import utviklingsserver
from mockkilde import MockKilde

from app.konfig import Konfig


def test_utviklingsserveren_bruker_mock_port_og_falsk_nokkel(monkeypatch, capsys):
    kjort = {}

    def falsk_run(app, host, port):
        kjort.update(app=app, host=host, port=port)

    monkeypatch.setattr(utviklingsserver.uvicorn, "run", falsk_run)
    utviklingsserver.start()

    app = kjort["app"]
    assert isinstance(app.state.kilde, MockKilde)
    assert app.state.konfig.modus == "vanlig"
    assert app.state.konfig.anthropic_api_key.get_secret_value().startswith("sk-ant-falsk-")
    assert kjort["host"] == "127.0.0.1"
    assert kjort["port"] == 8000
    utskrift = capsys.readouterr().out
    assert "MOCK-PORT, INGEN KI-KALL, IKKE EN MODUS I APPEN" in utskrift
    assert "sk-ant" not in utskrift


def test_appens_oppstart_bruker_ikke_mock_porten(monkeypatch):
    """`start()` sender ingen port før Story 1.6. `.env` leses ikke i testen."""
    from app.api import main

    kjort = {}
    monkeypatch.setattr(main, "Konfig", lambda: Konfig(_env_file=None))
    monkeypatch.setattr(main.uvicorn, "run", lambda app, host, port, **kw: kjort.update(app=app))
    main.start()
    assert kjort["app"].state.kilde is None


def test_app_importerer_ikke_mock_porten_eller_tests():
    """Mock-porten er aldri en del av appen (AD-1, AD-5). Statisk AST-sjekk av importene.

    Begrensning: fanger vanlige importer, ikke dynamiske (`importlib`, `__import__`)
    eller endringer i `sys.path`. Dynamisk import i `app/core` stoppes av
    `test_avhengigheter.py`.
    """
    forbudt = {"tests", "mockkilde", "utviklingsserver", "conftest"}
    rot = Path(__file__).resolve().parents[2] / "app"
    for fil in rot.rglob("*.py"):
        for node in ast.walk(ast.parse(fil.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Import):
                navn = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom):
                navn = [node.module or ""]
            else:
                continue
            assert not {n.split(".")[0] for n in navn} & forbudt, fil
