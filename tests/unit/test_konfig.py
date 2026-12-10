"""Konfigurasjon og startmodus (AD-3, AD-5, FR-12, K7).

Testene bruker bare `.env`-filer i `tmp_path`, aldri prosjektrotens `.env`.
Kontrollen av at nøkkelen ikke vises, gjelder `repr`, `str` og JSON-dump av
`Konfig`. Den viser ikke at nøkkelen aldri kan lekke andre steder; logger og
feilsvar kontrolleres i Story 1.8.
"""

import os
from pathlib import Path

import pytest
from pydantic import SecretStr

from app.konfig import ENV_FIL, PROSJEKTROT, Konfig

FALSK_NOKKEL = "sk-ant-falsk-testnokkel-1234"


def test_uten_nokkel_er_modus_demo():
    konfig = Konfig(_env_file=None)
    assert konfig.anthropic_api_key is None
    assert konfig.modus == "demo"


@pytest.mark.parametrize("verdi", ["", " ", "   ", "\t\n "])
def test_tom_nokkel_eller_bare_mellomrom_gir_demo(verdi: str):
    konfig = Konfig(_env_file=None, anthropic_api_key=verdi)
    assert konfig.anthropic_api_key is None
    assert konfig.modus == "demo"


def test_nokkel_gir_vanlig_modus_og_er_secretstr():
    konfig = Konfig(_env_file=None, anthropic_api_key=FALSK_NOKKEL)
    assert konfig.modus == "vanlig"
    assert isinstance(konfig.anthropic_api_key, SecretStr)
    assert konfig.anthropic_api_key.get_secret_value() == FALSK_NOKKEL


def test_nokkelen_vises_ikke_i_tekstform():
    konfig = Konfig(_env_file=None, anthropic_api_key=FALSK_NOKKEL)
    assert FALSK_NOKKEL not in repr(konfig)
    assert FALSK_NOKKEL not in str(konfig)
    assert FALSK_NOKKEL not in konfig.model_dump_json()


def test_nokkel_i_env_fil_gir_vanlig_modus(tmp_path: Path):
    env_fil = tmp_path / ".env"
    env_fil.write_text(f"ANTHROPIC_API_KEY={FALSK_NOKKEL}\n", encoding="utf-8")
    konfig = Konfig(_env_file=env_fil)
    assert konfig.modus == "vanlig"
    assert konfig.anthropic_api_key.get_secret_value() == FALSK_NOKKEL


@pytest.mark.parametrize("linje", ["ANTHROPIC_API_KEY=\n", 'ANTHROPIC_API_KEY="   "\n'])
def test_tom_nokkel_i_env_fil_gir_demo(tmp_path: Path, linje: str):
    env_fil = tmp_path / ".env"
    env_fil.write_text(linje, encoding="utf-8")
    assert Konfig(_env_file=env_fil).modus == "demo"


def test_andre_verdier_i_env_fil_ignoreres(tmp_path: Path):
    env_fil = tmp_path / ".env"
    env_fil.write_text("ANNEN_VARIABEL=1\n", encoding="utf-8")
    assert Konfig(_env_file=env_fil).modus == "demo"


def test_nokkel_fra_miljoet_leses(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", FALSK_NOKKEL)
    assert Konfig(_env_file=None).modus == "vanlig"


def test_mellomrom_rundt_nokkelen_fjernes():
    konfig = Konfig(_env_file=None, anthropic_api_key=f"  {FALSK_NOKKEL}\r\n")
    assert konfig.anthropic_api_key.get_secret_value() == FALSK_NOKKEL


def test_env_fil_med_bom_leses(tmp_path: Path):
    env_fil = tmp_path / ".env"
    env_fil.write_bytes(b"\xef\xbb\xbf" + f"ANTHROPIC_API_KEY={FALSK_NOKKEL}\n".encode())
    assert Konfig(_env_file=env_fil).anthropic_api_key.get_secret_value() == FALSK_NOKKEL


def test_nokkel_i_miljoet_gar_foran_env_fil(tmp_path: Path, monkeypatch):
    env_fil = tmp_path / ".env"
    env_fil.write_text("ANTHROPIC_API_KEY=sk-ant-falsk-fra-env-fil\n", encoding="utf-8")
    monkeypatch.setenv("ANTHROPIC_API_KEY", FALSK_NOKKEL)
    assert Konfig(_env_file=env_fil).anthropic_api_key.get_secret_value() == FALSK_NOKKEL


def test_tom_miljovariabel_gar_foran_env_fil_og_gir_demo(tmp_path: Path, monkeypatch):
    """Bevisst valg: en eksplisitt tom miljøvariabel overstyrer `.env` og gir demomodus."""
    env_fil = tmp_path / ".env"
    env_fil.write_text(f"ANTHROPIC_API_KEY={FALSK_NOKKEL}\n", encoding="utf-8")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "")
    assert Konfig(_env_file=env_fil).modus == "demo"


def test_nokkel_i_testprosessens_miljo_er_fjernet():
    assert "ANTHROPIC_API_KEY" not in os.environ
    assert Konfig(_env_file=None).modus == "demo"


def test_env_fil_leses_fra_prosjektroten():
    assert PROSJEKTROT == Path(__file__).resolve().parents[2]
    assert (PROSJEKTROT / "pyproject.toml").is_file()
    assert ENV_FIL == PROSJEKTROT / ".env"
    assert Konfig.model_config["env_file"] == ENV_FIL


def test_bare_konfig_leser_miljoet():
    """AD-3: ingen andre moduler i app/ leser miljøvariabler eller .env.

    Et tekstsøk etter kjente mønstre, ikke en fullstendig sikkerhetskontroll: kode
    som bygger navnene dynamisk eller leser miljøet indirekte, fanges ikke.
    """
    tegn = ("environ", "getenv", "dotenv", "BaseSettings", "pydantic_settings")
    treff = []
    for fil in sorted((PROSJEKTROT / "app").rglob("*.py")):
        if fil.name == "konfig.py" and fil.parent.name == "app":
            continue
        innhold = fil.read_text(encoding="utf-8")
        treff.extend(f"{fil.relative_to(PROSJEKTROT)}: {t}" for t in tegn if t in innhold)
    assert treff == []
