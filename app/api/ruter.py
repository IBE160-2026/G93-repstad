"""HTTP-ruter under /api (AD-20)."""

from fastapi import APIRouter, Request

from app.core import inputkontroll
from app.core.kontrakt import Grenser, Status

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
