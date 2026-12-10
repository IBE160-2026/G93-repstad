"""`uv run cv-assistent` starter Uvicorn på 127.0.0.1:8000 og skriver ut adressen (AD-13)."""

from importlib.metadata import entry_points

from fastapi import FastAPI

import app.api.main as hovedmodul
from app.konfig import Konfig


def test_start_binder_til_loopback_og_skriver_ut_adressen(monkeypatch, capsys):
    kall = {}

    def falsk_run(app, **kwargs):
        kall["app"] = app
        kall.update(kwargs)

    monkeypatch.setattr(hovedmodul.uvicorn, "run", falsk_run)
    # Leser aldri prosjektrotens .env i tester (AD-19).
    monkeypatch.setattr(hovedmodul, "Konfig", lambda: Konfig(_env_file=None))

    hovedmodul.start()

    assert kall["host"] == "127.0.0.1"
    assert kall["port"] == 8000
    assert isinstance(kall["app"], FastAPI)
    assert "http://127.0.0.1:8000" in capsys.readouterr().out


def test_kommandoen_cv_assistent_peker_pa_start():
    """Den installerte kommandoen er koblet til `start()` (pyproject `[project.scripts]`)."""
    (kommando,) = entry_points(group="console_scripts", name="cv-assistent")
    assert kommando.value == "app.api.main:start"
    assert kommando.load() is hovedmodul.start
