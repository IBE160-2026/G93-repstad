"""Feilsvar etter AD-10.

Feilsvar inneholder aldri brukerens tekst eller rå inndata. FastAPIs
standardsvar ved valideringsfeil gjengir hele kroppen (`input`, spike 4); det
erstattes her med 400 `ugyldig_foresporsel` uten detaljer. Full feilbehandling
og logging etter AD-12 kommer i Story 1.7 og 1.8.
"""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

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


def registrer_feilbehandlere(app: FastAPI) -> None:
    app.add_exception_handler(KIFeil, _ki_feil)
    app.add_exception_handler(Inputfeil, _inputfeil)
    app.add_exception_handler(RequestValidationError, _valideringsfeil)
