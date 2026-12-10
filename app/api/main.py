"""App-fabrikk og oppstart (AD-13, AD-19)."""

import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api.ruter import ruter
from app.konfig import PROSJEKTROT, Konfig

VERT = "127.0.0.1"
PORT = 8000
WEB_MAPPE = PROSJEKTROT / "web"


def lag_app(konfig: Konfig, kilde: object | None = None) -> FastAPI:
    """Lager appen.

    `kilde` er KI-porten. Typen `KIKilde` innføres i Story 1.2; til da er den `None`.
    API-dokumentasjonen er slått av (AD-13). `web/` monteres etter API-rutene,
    slik at de statiske filene aldri skygger for `/api`.
    """
    app = FastAPI(
        title="AI CV & Job Application Assistant",
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
    )
    app.state.konfig = konfig
    app.state.kilde = kilde
    app.include_router(ruter)
    app.mount("/", StaticFiles(directory=WEB_MAPPE, html=True, follow_symlink=False), name="web")
    return app


def start() -> None:
    """Starter appen lokalt (kommandoen `uv run cv-assistent`)."""
    konfig = Konfig()
    # Uvicorn bekrefter selv når serveren faktisk lytter («Uvicorn running on …»).
    print(f"Starter AI CV & Job Application Assistant på http://{VERT}:{PORT}")
    uvicorn.run(lag_app(konfig), host=VERT, port=PORT)
