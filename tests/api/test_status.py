"""GET /api/status (AD-5, AD-14, AD-20, FR-12).

Kontrollen av at nøkkelen ikke finnes i svar, gjelder rutene som er testet her
(kropp og headere). Den viser ikke at nøkkelen aldri kan lekke via andre ruter,
logger eller feilsvar; det kontrolleres i Story 1.8.
"""

from pathlib import Path

import pytest

from app.konfig import Konfig

FALSK_NOKKEL = "sk-ant-falsk-kjenningsstreng-5678"
FORVENTEDE_GRENSER = {"cv_min": 300, "annonse_min": 200, "maks": 15000}


def test_status_uten_nokkel_er_demo(klient):
    svar = klient.get("/api/status")
    assert svar.status_code == 200
    assert svar.headers["content-type"].startswith("application/json")
    assert svar.json() == {"modus": "demo", "grenser": FORVENTEDE_GRENSER}


@pytest.mark.parametrize("nokkel", ["", "   "])
def test_status_med_tom_nokkel_er_demo(lag_klient, nokkel: str):
    assert lag_klient(nokkel).get("/api/status").json()["modus"] == "demo"


def test_status_med_nokkel_er_vanlig(lag_klient):
    svar = lag_klient(FALSK_NOKKEL).get("/api/status")
    assert svar.status_code == 200
    assert svar.json() == {"modus": "vanlig", "grenser": FORVENTEDE_GRENSER}


def test_status_med_nokkel_fra_env_fil_er_vanlig(lag_klient, tmp_path: Path):
    env_fil = tmp_path / ".env"
    env_fil.write_text(f"ANTHROPIC_API_KEY={FALSK_NOKKEL}\n", encoding="utf-8")
    klient = lag_klient(konfig=Konfig(_env_file=env_fil))
    assert klient.get("/api/status").json()["modus"] == "vanlig"


@pytest.mark.parametrize("sti", ["/api/status", "/", "/index.html", "/finnes-ikke"])
def test_nokkelen_finnes_ikke_i_noe_svar(lag_klient, sti: str):
    svar = lag_klient(FALSK_NOKKEL).get(sti)
    assert FALSK_NOKKEL not in svar.text
    assert all(FALSK_NOKKEL not in verdi for verdi in svar.headers.values())
