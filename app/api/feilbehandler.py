"""Feilsvar etter AD-10.

Feilsvar inneholder aldri brukerens tekst eller rå inndata. FastAPIs
standardsvar ved valideringsfeil gjengir hele kroppen (`input`, spike 4); det
erstattes her med 400 `ugyldig_foresporsel` uten detaljer.

Uventede unntak fanges av mellomvaren `FangUventet` (Story 1.7). Den gir 500
`intern_feil` og logger verken unntaket, meldingen eller forespørselen. Unntaket
sendes ikke videre, så heller ikke Starlette eller Uvicorn logger tracebacken
(AD-10, AD-12). Sikkerhetsheadere for alle svar og `Cache-Control: no-store` for
hele `/api` kommer i Story 1.8; det sanerte 500-svaret har dem allerede.
"""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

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


# Headerne fra AD-13, pluss `no-store` (AD-2). Story 1.8 setter dem på alle svar.
SIKKERHETSHEADERE = {
    "Content-Security-Policy": (
        "default-src 'self'; base-uri 'none'; form-action 'self'; "
        "frame-ancestors 'none'; object-src 'none'"
    ),
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "Cache-Control": "no-store",
}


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

        try:
            await self.app(scope, receive, send_og_merk)
        except Exception:
            if pabegynt:
                return
            svar = feilsvar("intern_feil")
            svar.headers.update(SIKKERHETSHEADERE)
            await svar(scope, receive, send)


def registrer_feilbehandlere(app: FastAPI) -> None:
    app.add_exception_handler(KIFeil, _ki_feil)
    app.add_exception_handler(Inputfeil, _inputfeil)
    app.add_exception_handler(RequestValidationError, _valideringsfeil)
    # Ytterst av appens egne lag (innenfor Starlettes `ServerErrorMiddleware`), så
    # uventede unntak aldri når den og blir logget.
    app.add_middleware(FangUventet)
