"""`uv run cv-assistent` starter Uvicorn på 127.0.0.1:8000 og skriver ut adressen (AD-13)."""

import ast
from importlib.metadata import entry_points
from pathlib import Path

import anthropic
import pytest
from fastapi import FastAPI
from mockkilde import FALSK_NOKKEL

import app.api.main as hovedmodul
from app.ki import anthropic_kilde
from app.konfig import Konfig


def test_start_binder_til_loopback_og_skriver_ut_adressen(monkeypatch, capsys):
    kall = {}

    def falsk_run(app, **kwargs):
        kall["app"] = app
        kall.update(kwargs)

    monkeypatch.setattr(hovedmodul.uvicorn, "run", falsk_run)
    # Leser aldri prosjektrotens .env eller en nøkkel i miljøet i tester (AD-19).
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.setattr(hovedmodul, "Konfig", lambda: Konfig(_env_file=None))

    hovedmodul.start()

    assert kall["host"] == "127.0.0.1"
    assert kall["port"] == 8000
    assert kall["access_log"] is False  # AD-12: URL-er logges ikke (Story 1.8)
    assert isinstance(kall["app"], FastAPI)
    assert "http://127.0.0.1:8000" in capsys.readouterr().out


def _start_med(monkeypatch, nokkel):
    """Kjører `start()` med falsk Uvicorn og falsk SDK-klasse. Gir appen og klientkallene."""
    kall, klienter = {}, []
    monkeypatch.setattr(hovedmodul.uvicorn, "run", lambda app, **kw: kall.update(app=app))
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.setattr(
        hovedmodul, "Konfig", lambda: Konfig(_env_file=None, anthropic_api_key=nokkel)
    )
    monkeypatch.setattr(anthropic_kilde, "AsyncAnthropic", lambda **kw: klienter.append(kw) or kw)
    hovedmodul.start()
    return kall["app"], klienter


def test_start_uten_nokkel_lager_ingen_klient_og_ingen_port(monkeypatch):
    app, klienter = _start_med(monkeypatch, None)
    assert klienter == []
    assert app.state.kilde is None


def test_start_med_nokkel_setter_inn_anthropic_adapteren(monkeypatch):
    app, klienter = _start_med(monkeypatch, FALSK_NOKKEL)
    assert len(klienter) == 1
    assert klienter[0]["api_key"] == FALSK_NOKKEL
    assert klienter[0]["max_retries"] == 0
    assert isinstance(app.state.kilde, anthropic_kilde.AnthropicKilde)
    # Adapteren bruker nettopp klienten `lag_klient` laget.
    assert app.state.kilde._klient is klienter[0]


def test_import_av_adapteren_lager_ingen_klient():
    """Klienten lages aldri ved import (AD-3): `AsyncAnthropic(...)` kalles bare inne i
    funksjoner, og modulen har ingen klientobjekter etter import."""
    tre = ast.parse(Path(anthropic_kilde.__file__).read_text(encoding="utf-8"))
    funksjoner = [n for n in ast.walk(tre) if isinstance(n, ast.FunctionDef)]
    i_funksjoner = {id(n) for f in funksjoner for n in ast.walk(f)}
    kall = [
        n
        for n in ast.walk(tre)
        if isinstance(n, ast.Call) and getattr(n.func, "id", None) == "AsyncAnthropic"
    ]
    assert kall and all(id(n) in i_funksjoner for n in kall)
    assert not any(isinstance(v, anthropic.AsyncAnthropic) for v in vars(anthropic_kilde).values())


def test_kommandoen_cv_assistent_peker_pa_start():
    """Den installerte kommandoen er koblet til `start()` (pyproject `[project.scripts]`)."""
    (kommando,) = entry_points(group="console_scripts", name="cv-assistent")
    assert kommando.value == "app.api.main:start"
    assert kommando.load() is hovedmodul.start


def test_start_stopper_ved_custom_headers_uten_aa_vise_verdien(monkeypatch):
    """Story 1.8: med `ANTHROPIC_CUSTOM_HEADERS` satt starter ikke appen i vanlig modus."""
    verdi = "x-api-key: KJENNING-HEADER-51c0"
    monkeypatch.setenv("ANTHROPIC_CUSTOM_HEADERS", verdi)
    kall, klienter = {}, []
    monkeypatch.setattr(hovedmodul.uvicorn, "run", lambda app, **kw: kall.update(app=app))
    monkeypatch.setattr(
        hovedmodul, "Konfig", lambda: Konfig(_env_file=None, anthropic_api_key=FALSK_NOKKEL)
    )
    monkeypatch.setattr(anthropic_kilde, "AsyncAnthropic", lambda **kw: klienter.append(kw) or kw)
    with pytest.raises(SystemExit) as fanget:
        hovedmodul.start()
    assert kall == {} and klienter == []
    assert "ANTHROPIC_CUSTOM_HEADERS" in str(fanget.value.code)
    assert "KJENNING-HEADER" not in str(fanget.value.code)
