"""UTVIKLINGSSERVER – MOCK-PORT, INGEN KI-KALL, IKKE EN MODUS I APPEN (AD-5, AD-19).

Starter appen med mock-port for manuell utvikling av vanlig modus:

    uv run python tests/utviklingsserver.py

Atskilt fra den vanlige oppstarten (`uv run cv-assistent`, `app.api.main.start`).
Konfigurasjonen lages med en falsk nøkkel og `_env_file=None`: verken miljøet
eller `.env` leses, ingen Anthropic-klient opprettes, og alle svar kommer fra
fiktive mockdata i `tests/mockdata/`. Den falske nøkkelen gir bare vanlig modus
i grensesnittet og går aldri videre.
"""

import uvicorn
from mockkilde import FALSK_NOKKEL, MockKilde

from app.api.main import PORT, VERT, lag_app
from app.konfig import Konfig

BANNER = "UTVIKLINGSSERVER – MOCK-PORT, INGEN KI-KALL, IKKE EN MODUS I APPEN"


def lag_utviklingsapp():
    konfig = Konfig(_env_file=None, anthropic_api_key=FALSK_NOKKEL)
    return lag_app(konfig, MockKilde())


def start() -> None:
    print(BANNER)
    print(f"Starter utviklingsserveren på http://{VERT}:{PORT}")
    uvicorn.run(lag_utviklingsapp(), host=VERT, port=PORT)


if __name__ == "__main__":
    start()
