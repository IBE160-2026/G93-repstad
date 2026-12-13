"""HTTP-ruter under /api (AD-20)."""

from fastapi import APIRouter, Request

from app.api.feilbehandler import feilsvar
from app.core import inputkontroll
from app.core.kontrakt import (
    AnalyseForesporsel,
    Analyseresultat,
    Demoliste,
    Grenser,
    Status,
    UtkastForesporsel,
    Utkastresultat,
)
from app.core.pipeline import kjor_analyse, kjor_soknadsutkast
from app.demo.liste import Demodatafeil, les_demoliste

ruter = APIRouter(prefix="/api")


@ruter.get("/status", response_model=Status)
def hent_status(request: Request) -> Status:
    return Status(
        modus=request.app.state.konfig.modus,
        grenser=Grenser(
            cv_min=inputkontroll.CV_MIN,
            annonse_min=inputkontroll.ANNONSE_MIN,
            maks=inputkontroll.MAKS,
        ),
    )


@ruter.post("/analyse", response_model=Analyseresultat)
async def analyser(foresporsel: AnalyseForesporsel, request: Request):
    """Én analyse: ett kall til porten (AD-6).

    Demomodus når aldri porten (AD-5). `start()` setter inn Anthropic-adapteren
    når det finnes en nøkkel. En app uten port i vanlig modus (bare mulig i tester)
    gir `intern_feil` uten noe kall. I tester og utviklingsserveren settes en
    mock-port inn eksplisitt.
    """
    if request.app.state.konfig.modus == "demo":
        return feilsvar("ikke_tilgjengelig_i_demo")
    kilde = request.app.state.kilde
    if kilde is None:
        return feilsvar("intern_feil")
    return await kjor_analyse(kilde, foresporsel)


@ruter.post("/soknadsutkast", response_model=Utkastresultat)
async def lag_soknadsutkast(foresporsel: UtkastForesporsel, request: Request):
    """Nytt søknadsutkast: ett kall til porten (AD-6), samme vern som `/analyse`.

    Demomodus når aldri porten (AD-5). Inputkontroll og kildekontroll kjøres i
    `kjor_soknadsutkast` før kallet (AD-14, AD-8).
    """
    if request.app.state.konfig.modus == "demo":
        return feilsvar("ikke_tilgjengelig_i_demo")
    kilde = request.app.state.kilde
    if kilde is None:
        return feilsvar("intern_feil")
    return await kjor_soknadsutkast(kilde, foresporsel)


@ruter.get("/demo", response_model=Demoliste)
def hent_demoliste(request: Request):
    """Listen over testkombinasjoner (Story 3.3, FR-14, AD-17, AD-20).

    Tilgjengelig i begge moduser, uten referanse til porten (AD-5). Ødelagte testdata
    gir `intern_feil` uten filstier eller andre detaljer.
    """
    try:
        return les_demoliste(request.app.state.datamappe)
    except Demodatafeil:
        return feilsvar("intern_feil")
