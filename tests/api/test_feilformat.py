"""Feilformat ved analyse (Story 1.7, AD-10, AD-12).

Hver feiltype fra porten gir AD-10-form og -status uten brukertekst. Et uventet
unntak gir 500 `intern_feil` og logges ikke: verken svaret eller loggutdataene
(også fra Starlette og Uvicorn) inneholder unntaksteksten eller brukerens tekst.
"""

import asyncio
import logging

import pytest
from mockkilde import MockKilde, les_mockdata

from app.api.feilbehandler import SIKKERHETSHEADERE
from app.core.feil import HTTP_STATUS, KIFeil

CV = les_mockdata("fiktiv_cv.txt")
ANNONSE = les_mockdata("fiktiv_annonse.txt")
KJENNING = "KJENNING-1-7-d41f"
PORTFEIL = ["tidsavbrudd", "nettverksfeil", "kvote", "ufullstendig_svar", "tjenestefeil"]
PORTFEIL += ["intern_feil", "ugyldig_nokkel"]


def kropp(feiltype: str) -> dict:
    return {"feil": [{"type": feiltype, "felt": None, "grense": None, "lengde": None}]}


def post(klient):
    return klient.post(
        "/api/analyse",
        json={"cv": KJENNING + CV, "annonse": KJENNING + ANNONSE, "med_utkast": True},
    )


@pytest.mark.parametrize("feiltype", PORTFEIL)
def test_hver_feiltype_fra_porten(lag_klient, falsk_nokkel, feiltype, caplog):
    caplog.set_level(logging.DEBUG)
    port = MockKilde(feil=KIFeil(feiltype))
    svar = post(lag_klient(falsk_nokkel, kilde=port))
    assert svar.status_code == HTTP_STATUS[feiltype]
    assert svar.json() == kropp(feiltype)
    assert KJENNING not in svar.text
    assert KJENNING not in caplog.text
    assert len(port.kall) == 1  # ingen automatiske nye forsøk


class KasterUventet(MockKilde):
    """Port som kaster et vanlig unntak med kjenningsstreng og brukertekst."""

    def __init__(self, unntak: BaseException) -> None:
        super().__init__()
        self.unntak = unntak

    async def analyser(self, cv, annonse, med_utkast):
        self.kall.append({"cv": cv})
        raise self.unntak


@pytest.mark.parametrize(
    "unntak",
    [
        RuntimeError(f"uventet {KJENNING}"),
        ValueError(f"{KJENNING} {CV[:40]}"),
        KeyError(KJENNING),
    ],
    ids=["RuntimeError", "ValueError", "KeyError"],
)
def test_uventet_unntak_gir_sanert_500_uten_logging(
    lag_klient, falsk_nokkel, unntak, caplog, capfd
):
    caplog.set_level(logging.DEBUG)
    svar = post(lag_klient(falsk_nokkel, kilde=KasterUventet(unntak)))
    assert svar.status_code == 500
    assert svar.json() == kropp("intern_feil")
    assert svar.headers["content-type"].startswith("application/json")
    for navn, verdi in SIKKERHETSHEADERE.items():
        assert svar.headers[navn] == verdi
    assert KJENNING not in svar.text
    assert CV[:40] not in svar.text
    # Ingenting logges fra unntaket, heller ikke av Starlette eller Uvicorn.
    assert KJENNING not in caplog.text
    assert not [r for r in caplog.records if r.exc_info]
    ut = capfd.readouterr()  # stderr/stdout utenom loggingen (AD-12)
    for tekst in (ut.out, ut.err):
        assert KJENNING not in tekst
        assert "Traceback" not in tekst


def test_kjente_feil_beholder_sin_status(lag_klient, falsk_nokkel):
    """Mellomvaren forstyrrer ikke kjent feilbehandling: lengdefeil, valideringsfeil og 404."""
    klient = lag_klient(falsk_nokkel, kilde=MockKilde())
    kort = {"cv": "kort", "annonse": "kort", "med_utkast": True}
    assert klient.post("/api/analyse", json=kort).status_code == 422
    assert klient.post("/api/analyse", json={"cv": 1}).status_code == 400
    assert klient.get("/api/finnes-ikke").status_code == 404


def test_kansellering_slipper_gjennom_mellomvaren():
    """`CancelledError` er ingen `Exception` og blir ikke gjort om til 500."""
    from app.api.feilbehandler import FangUventet

    async def app(scope, receive, send):
        raise asyncio.CancelledError

    sendt = []

    async def send(melding):
        sendt.append(melding)

    async def kjor():
        with pytest.raises(asyncio.CancelledError):
            await FangUventet(app)({"type": "http"}, None, send)

    asyncio.run(kjor())
    assert sendt == []


def test_pabegynt_svar_blir_ikke_erstattet():
    from app.api.feilbehandler import FangUventet

    async def app(scope, receive, send):
        await send({"type": "http.response.start", "status": 200, "headers": []})
        raise RuntimeError(KJENNING)

    sendt = []

    async def send(melding):
        sendt.append(melding)

    asyncio.run(FangUventet(app)({"type": "http"}, None, send))
    assert [m["type"] for m in sendt] == ["http.response.start"]
    assert KJENNING not in repr(sendt)


def test_mockportens_tidsavbrudd_registreres_selv_om_svaret_er_sanert(
    lag_klient, falsk_nokkel, monkeypatch
):
    """R2: mellomvaren gjør mock-portens `AssertionError` om til et stille 500-svar.
    `tidsavbrudd` registrerer det, så testserver-fixturen kan gjøre testen rød."""
    import threading

    import mockkilde

    monkeypatch.setattr(mockkilde, "VENTEFRIST_S", 0.05)
    port = MockKilde()
    port.vent = threading.Event()  # frigjøres aldri
    svar = post(lag_klient(falsk_nokkel, kilde=port))
    assert svar.status_code == 500
    assert svar.json() == kropp("intern_feil")
    assert port.tidsavbrudd is True
