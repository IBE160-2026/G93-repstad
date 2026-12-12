"""Feilsvar etter AD-10.

Feilsvar inneholder aldri brukerens tekst eller rå inndata. FastAPIs
standardsvar ved valideringsfeil gjengir hele kroppen (`input`, spike 4); det
erstattes her med 400 `ugyldig_foresporsel` uten detaljer.

Uventede unntak fanges av mellomvaren `FangUventet` (Story 1.7). Den gir 500
`intern_feil` og logger verken unntaket, meldingen eller forespørselen. Unntaket
sendes ikke videre, så heller ikke Starlette eller Uvicorn logger tracebacken
(AD-10, AD-12). `FangUventet` er det ytterste av appens egne lag (`lag_app`) og
setter selv sikkerhetsheaderne fra `SIKKERHETSHEADERE` på det sanerte svaret.
"""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app.api.sikkerhet import SIKKERHETSHEADERE
from app.core.feil import HTTP_STATUS, Feiltype, Feltnavn, Inputfeil, KIFeil
from app.core.kontrakt import Feilelement, Feilsvar


def feilsvar(
    type: Feiltype,
    felt: Feltnavn | None = None,
    grense: int | None = None,
    lengde: int | None = None,
) -> JSONResponse:
    kropp = Feilsvar(feil=[Feilelement(type=type, felt=felt, grense=grense, lengde=lengde)])
    return JSONResponse(status_code=HTTP_STATUS[type], content=kropp.model_dump(mode="json"))


async def _ki_feil(_request: Request, feil: KIFeil) -> JSONResponse:
    return feilsvar(feil.type, feil.felt, feil.grense, feil.lengde)


async def _inputfeil(_request: Request, feil: Inputfeil) -> JSONResponse:
    """Lengdefeil (AD-14): 422 med ett element per felt, CV-teksten først."""
    kropp = Feilsvar(
        feil=[
            Feilelement(type=f.type, felt=f.felt, grense=f.grense, lengde=f.lengde)
            for f in feil.feil
        ]
    )
    status = HTTP_STATUS[feil.feil[0].type]  # for_kort og for_lang har samme status (422)
    return JSONResponse(status_code=status, content=kropp.model_dump(mode="json"))


async def _valideringsfeil(_request: Request, _feil: RequestValidationError) -> JSONResponse:
    return feilsvar("ugyldig_foresporsel")


def _rens(unntak: BaseException) -> BaseException:
    """Unntaket uten tekst fra andre unntak, for videre kasting fra `FangUventet`.

    Enkeltunntak (f.eks. `CancelledError`, `KeyboardInterrupt`) beholdes som samme
    objekt, så kansellering og nedstengning virker som før, men mister `__context__`,
    `__cause__` og `__notes__`. Grupper bygges på nytt, også nestede, med en fast
    melding, fordi gruppemeldingen kan inneholde tekst. Rammene i tracebacken viser
    bare kode, ikke verdier.
    """
    if isinstance(unntak, BaseExceptionGroup):
        rensede = BaseExceptionGroup("avbrutt", [_rens(u) for u in unntak.exceptions])
        rensede.__traceback__ = unntak.__traceback__
        unntak = rensede
    unntak.__context__ = None
    unntak.__cause__ = None
    unntak.__suppress_context__ = True
    if hasattr(unntak, "__notes__"):
        del unntak.__notes__
    return unntak


class FangUventet:
    """ASGI-mellomvare: et uventet `Exception` blir 500 `intern_feil` (AD-10).

    Ingenting fra unntaket logges eller sendes videre (AD-12). Kjente feil
    (`KIFeil`, `Inputfeil`, valideringsfeil) behandles før de når hit, med sin
    egen status. `CancelledError` og andre `BaseException` slippes gjennom, så
    kansellering og nedstengning virker som før. Er svaret alt påbegynt, kan det
    ikke erstattes; da returnerer mellomvaren uten mer innhold, og Uvicorn lukker
    forbindelsen og logger bare en fast tekst uten data. Klienten får et avkortet svar.
    """

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        pabegynt = False

        async def send_og_merk(melding: Message) -> None:
            nonlocal pabegynt
            if melding["type"] == "http.response.start":
                pabegynt = True
            await send(melding)

        videre: BaseException | None = None
        try:
            await self.app(scope, receive, send_og_merk)
        except Exception:
            pass
        except BaseExceptionGroup as gruppe:
            # En gruppe med både vanlige unntak og f.eks. `CancelledError`: resten
            # (`BaseException`) kastes videre uten de vanlige unntakene, så kansellering
            # og nedstengning virker. Uvicorn logger det som kastes med traceback, så
            # kjeder, notater og gruppemeldinger fjernes først (R9, Story 1.8).
            _, resten = gruppe.split(Exception)
            if resten is not None:
                videre = _rens(resten)
        else:
            return
        if videre is not None:
            # Kastes utenfor `except`, så Python ikke knytter gruppen til som kontekst.
            raise videre
        if pabegynt:
            return
        svar = feilsvar("intern_feil")
        # Ligger utenfor `Sikkerhetsheadere`, så headerne settes her fra samme konstant.
        svar.headers.update(SIKKERHETSHEADERE)
        await svar(scope, receive, send)


def registrer_feilbehandlere(app: FastAPI) -> None:
    """Behandlere for kjente feil. Mellomvarelagene registreres i `lag_app`."""
    app.add_exception_handler(KIFeil, _ki_feil)
    app.add_exception_handler(Inputfeil, _inputfeil)
    app.add_exception_handler(RequestValidationError, _valideringsfeil)
