"""App-fabrikk og oppstart (AD-13, AD-19)."""

import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api.feilbehandler import registrer_feilbehandlere
from app.api.ruter import ruter
from app.ki.anthropic_kilde import AnthropicKilde, lag_klient
from app.ki.port import KIKilde
from app.konfig import PROSJEKTROT, Konfig

VERT = "127.0.0.1"
PORT = 8000
WEB_MAPPE = PROSJEKTROT / "web"


def lag_app(konfig: Konfig, kilde: KIKilde | None = None) -> FastAPI:
    """Lager appen.

    `kilde` er KI-porten (AD-3). Testene og utviklingsserveren setter inn en
    mock-port. `start()` setter inn Anthropic-adapteren bare når konfigurasjonen
    har en nøkkel; uten nøkkel er appen i demomodus og har ingen port.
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
    registrer_feilbehandlere(app)
    app.include_router(ruter)
    app.mount("/", StaticFiles(directory=WEB_MAPPE, html=True, follow_symlink=False), name="web")
    return app


def start() -> None:
    """Starter appen lokalt (kommandoen `uv run cv-assistent`)."""
    konfig = Konfig()
    klient = lag_klient(konfig)
    kilde = AnthropicKilde(klient) if klient is not None else None
    # Uvicorn bekrefter selv når serveren faktisk lytter («Uvicorn running on …»).
    print(f"Starter AI CV & Job Application Assistant på http://{VERT}:{PORT}")
    uvicorn.run(lag_app(konfig, kilde), host=VERT, port=PORT)
