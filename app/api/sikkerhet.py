"""Lokal server med begrenset flate (AD-2, AD-13, Story 1.8).

`SIKKERHETSHEADERE` er den eneste kilden til sikkerhetsheaderne. `Sikkerhetsheadere`
setter dem på alle svar som går gjennom den. `FangUventet` ligger utenfor og setter
dem selv på det sanerte 500-svaret, fra samme konstant.

`Foresporselsvakt` avviser forespørsler som ikke kommer fra appens egen side, før
kroppen parses. Den teller selv bytene i kroppen, så grensen gjelder også uten
`Content-Length`. Tiltakene reduserer kjente risikoer og er ingen garanti.
"""

from starlette.datastructures import Headers
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app.core.feil import HTTP_STATUS
from app.core.kontrakt import Feilelement, Feilsvar

# Headerne fra AD-13. `no-store` gjelder alle svar, ikke bare `/api` (AD-2,
# beslutningspunkt 2): én konstant, og nettleseren lagrer verken side eller svar.
SIKKERHETSHEADERE = {
    "Content-Security-Policy": (
        "default-src 'self'; base-uri 'none'; form-action 'self'; "
        "frame-ancestors 'none'; object-src 'none'"
    ),
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "Cache-Control": "no-store",
}
TILLATTE_VERTER = ["127.0.0.1", "localhost"]
# Største kropp i byte. Det største gyldige innholdet er `/api/soknadsutkast` (Story 2.4):
# 2 × 15 000 tegn tekst og 100 krav med tre felt på høyst 1 000 tegn, i alt 330 000
# kodepunkter. Med JSON-escaping av tegn utenfor BMP (`\uXXXX\uXXXX`, 12 byte per tegn)
# er det under 4 MB, så en gyldig kravanalyse aldri avvises her.
MAKS_BYTE = 4 * 1024 * 1024
_UTEN_KROPP = {"GET", "HEAD", "OPTIONS"}


def _ugyldig_foresporsel() -> JSONResponse:
    kropp = Feilsvar(feil=[Feilelement(type="ugyldig_foresporsel")])
    return JSONResponse(
        status_code=HTTP_STATUS["ugyldig_foresporsel"], content=kropp.model_dump(mode="json")
    )


def _er_utf8(kropp: bytes) -> bool:
    """JSON skal være UTF-8 (RFC 8259). Ellers gir FastAPI et svar utenfor AD-10."""
    try:
        kropp.decode("utf-8")
    except UnicodeDecodeError:
        return False
    return True


class Sikkerhetsheadere:
    """Setter `SIKKERHETSHEADERE` på alle svar og erstatter eventuelle like headere."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app
        self._headere = [
            (navn.lower().encode("latin-1"), verdi.encode("latin-1"))
            for navn, verdi in SIKKERHETSHEADERE.items()
        ]
        self._navn = {navn for navn, _ in self._headere}

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        async def send_med_headere(melding: Message) -> None:
            if melding["type"] == "http.response.start":
                beholdt = [(n, v) for n, v in melding.get("headers", []) if n not in self._navn]
                melding = {**melding, "headers": beholdt + self._headere}
            await send(melding)

        await self.app(scope, receive, send_med_headere)


class Foresporselsvakt:
    """Avviser forespørsler med kropp som ikke kommer fra appens egen side (AD-13).

    Gjelder alle metoder utenom GET, HEAD og OPTIONS. Svaret er 400
    `ugyldig_foresporsel` (AD-10) når `Content-Type` ikke er `application/json`,
    når `Origin` finnes og ikke er `http://<Host>`, når `Sec-Fetch-Site` er
    `cross-site`, når kroppen er større enn `MAKS_BYTE`, eller når den ikke er
    gyldig UTF-8. Kroppen leses inn
    her (høyst `MAKS_BYTE`) og spilles av for appen, så grensen også gjelder kropp
    uten `Content-Length`. Host er allerede kontrollert av `TrustedHostMiddleware`.
    """

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http" or scope["method"] in _UTEN_KROPP:
            await self.app(scope, receive, send)
            return
        if not self._godkjente_headere(Headers(scope=scope)):
            await _ugyldig_foresporsel()(scope, receive, send)
            return
        kropp = await self._les_kropp(receive)
        if kropp is None or not _er_utf8(kropp):
            await _ugyldig_foresporsel()(scope, receive, send)
            return
        avspilt = False

        async def spill_av() -> Message:
            nonlocal avspilt
            if not avspilt:
                avspilt = True
                return {"type": "http.request", "body": kropp, "more_body": False}
            return await receive()

        await self.app(scope, spill_av, send)

    @staticmethod
    def _godkjente_headere(headere: Headers) -> bool:
        medietype = headere.get("content-type", "").split(";", 1)[0].strip().lower()
        if medietype != "application/json":
            return False
        opphav = headere.get("origin")
        if opphav is not None and opphav.lower() != f"http://{headere.get('host', '')}".lower():
            return False
        if headere.get("sec-fetch-site", "").lower() == "cross-site":
            return False
        lengde = headere.get("content-length")
        if lengde is not None and (not lengde.isdigit() or int(lengde) > MAKS_BYTE):
            return False
        return True

    @staticmethod
    async def _les_kropp(receive: Receive) -> bytes | None:
        """Hele kroppen, eller `None` når den er for stor eller klienten koblet fra."""
        deler: list[bytes] = []
        antall = 0
        while True:
            melding = await receive()
            if melding["type"] != "http.request":
                return None
            del_ = melding.get("body", b"")
            antall += len(del_)
            if antall > MAKS_BYTE:
                return None
            deler.append(del_)
            if not melding.get("more_body", False):
                return b"".join(deler)
