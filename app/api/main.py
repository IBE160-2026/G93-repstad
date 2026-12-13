"""App-fabrikk og oppstart (AD-13, AD-19)."""

from pathlib import Path

import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware

from app.api.feilbehandler import FangUventet, registrer_feilbehandlere
from app.api.ruter import ruter
from app.api.sikkerhet import TILLATTE_VERTER, Foresporselsvakt, Sikkerhetsheadere
from app.demo.liste import DATA_MAPPE
from app.ki.anthropic_kilde import AnthropicKilde, Oppsettfeil, lag_klient
from app.ki.port import KIKilde
from app.konfig import PROSJEKTROT, Konfig

VERT = "127.0.0.1"
PORT = 8000
WEB_MAPPE = PROSJEKTROT / "web"


def lag_app(konfig: Konfig, kilde: KIKilde | None = None, datamappe: Path = DATA_MAPPE) -> FastAPI:
    """Lager appen.

    `kilde` er KI-porten (AD-3). Testene og utviklingsserveren setter inn en
    mock-port. `start()` setter inn Anthropic-adapteren bare når konfigurasjonen
    har en nøkkel; uten nøkkel er appen i demomodus og har ingen port.
    `datamappe` er `data/`; testene kan sette inn en kopi med egne lagrede svar (Story 3.3).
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
    app.state.datamappe = datamappe
    registrer_feilbehandlere(app)
    # `add_middleware` legger hvert nytt lag ytterst. Rekkefølgen her gir, fra ytterst:
    # FangUventet → Sikkerhetsheadere → TrustedHost → Foresporselsvakt → rutene.
    # `FangUventet` skal alltid legges til sist (Story 1.7/1.8, testet).
    app.add_middleware(Foresporselsvakt)
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=TILLATTE_VERTER)
    app.add_middleware(Sikkerhetsheadere)
    app.add_middleware(FangUventet)
    app.include_router(ruter)
    app.mount("/", StaticFiles(directory=WEB_MAPPE, html=True, follow_symlink=False), name="web")
    return app


def start() -> None:
    """Starter appen lokalt (kommandoen `uv run cv-assistent`).

    Uvicorns tilgangslogg er slått av (AD-12): URL-er kan inneholde opplysninger.
    Oppstartsmeldingene beholdes.
    """
    konfig = Konfig()
    try:
        klient = lag_klient(konfig)
    except Oppsettfeil as feil:
        raise SystemExit(str(feil)) from None
    kilde = AnthropicKilde(klient) if klient is not None else None
    # Uvicorn bekrefter selv når serveren faktisk lytter («Uvicorn running on …»).
    print(f"Starter AI CV & Job Application Assistant på http://{VERT}:{PORT}")
    uvicorn.run(lag_app(konfig, kilde), host=VERT, port=PORT, access_log=False)
