"""Oppsett for nettlesertestene (AD-19, deferred D2).

Testserver: appen lages med falsk nøkkel (`_env_file=None`) og en eksplisitt
innsatt mock-port, og kjøres av Uvicorn i en tråd på `127.0.0.1` med en ledig
port. Etter testen stoppes serveren; testen feiler hvis tråden fortsatt lever
eller noe fortsatt lytter på porten.

Nettlesertrafikk: nettlesertestene bruker fixturen `side`, ikke pytest-playwrights
`page`. Hver test får en egen kontekst med `service_workers="block"`, slik at en
service worker ikke kan omgå rutekontrollen. `context.route("**/*")` slipper bare
gjennom forespørsler til testserverens eksakte opphav (`http://127.0.0.1:<port>`)
og avbryter alle andre. En avbrutt forespørsel registreres i `blokkerte`, og
testen feiler med mindre den selv kontrollerer og tømmer lista (se
`test_nettverksvern.py`).

Begrensninger: rutekontrollen dekker forespørsler fra siden, ikke WebSocket
(appen bruker ingen), `data:`- og `blob:`-URL-er (lokale, ingen nettverkstrafikk)
og ikke Chromiums egen bakgrunnstrafikk utenfor siden. Python-nettverksvakten i
`tests/conftest.py` gjelder også her, men dekker ikke nettleseren eller
Playwright-driveren, som er egne prosesser. Tiltakene reduserer risikoen; de er
ingen garanti.
"""

import errno
import socket
import threading
import time
from dataclasses import dataclass
from urllib.parse import urlsplit

import pytest
import uvicorn
from mockkilde import FALSK_NOKKEL, MockKilde

from app.api.main import lag_app
from app.konfig import Konfig

VERT = "127.0.0.1"
OPPSTARTSFRIST_S = 10


@dataclass
class Testserver:
    opphav: str
    port: int
    kilde: MockKilde


def _noe_lytter(port: int) -> bool:
    """Sjekker om noe lytter på porten, med `connect_ex` mot loopback.

    `bind` ville kunne feile mens forbindelser står i `TIME_WAIT`, selv om
    serveren er stoppet. Avvist tilkobling (`ECONNREFUSED`) betyr at ingen lytter.
    """
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sokkel:
        sokkel.settimeout(2)
        resultat = sokkel.connect_ex((VERT, port))
    if resultat not in (0, errno.ECONNREFUSED):
        pytest.fail(f"uventet svar ved kontroll av port {port}: {errno.errorcode.get(resultat)}")
    return resultat == 0


def _faktisk_port(server: uvicorn.Server) -> int:
    # `servers` er Uvicorns interne tilstand (uvicorn 0.54); feil gir en tydelig melding.
    try:
        return server.servers[0].sockets[0].getsockname()[1]
    except (AttributeError, IndexError) as feil:
        pytest.fail(f"fant ikke porten til testserveren i Uvicorns tilstand: {feil!r}")


@pytest.fixture
def testserver():
    kilde = MockKilde()
    konfig = Konfig(_env_file=None, anthropic_api_key=FALSK_NOKKEL)
    server = uvicorn.Server(
        uvicorn.Config(
            lag_app(konfig, kilde), host=VERT, port=0, log_level="warning", lifespan="off"
        )
    )
    trad = threading.Thread(target=server.run, name="testserver", daemon=True)
    trad.start()
    try:
        frist = time.monotonic() + OPPSTARTSFRIST_S
        while not server.started:
            if not trad.is_alive() or time.monotonic() > frist:
                pytest.fail("testserveren startet ikke")
            time.sleep(0.02)
        port = _faktisk_port(server)
        yield Testserver(opphav=f"http://{VERT}:{port}", port=port, kilde=kilde)
    finally:
        # Et tilbakeholdt kall frigjøres også når testen feilet før `vent.set()` (R4).
        if kilde.vent is not None:
            kilde.vent.set()
        server.should_exit = True
        trad.join(timeout=OPPSTARTSFRIST_S)
    assert not trad.is_alive(), "testserveren ble ikke stoppet"
    assert not _noe_lytter(port), "noe lytter fortsatt på porten til testserveren"
    # Mellomvaren gjør mock-portens tidsavbrudd om til et stille 500-svar; her blir det rødt.
    assert not kilde.tidsavbrudd, "MockKilde.vent ble ikke frigjort innen fristen"


@pytest.fixture
def blokkerte() -> list[str]:
    """URL-er som rutekontrollen har avbrutt i testen."""
    return []


@pytest.fixture
def side(browser, testserver, blokkerte):
    """Side i en egen kontekst der bare testserverens opphav er tillatt."""
    kontekst = browser.new_context(service_workers="block")

    def kontroller(route):
        url = urlsplit(route.request.url)
        if f"{url.scheme}://{url.netloc}" == testserver.opphav:
            route.continue_()
        else:
            blokkerte.append(route.request.url)
            route.abort()

    kontekst.route("**/*", kontroller)
    side = kontekst.new_page()
    try:
        yield side
    finally:
        kontekst.close()
    assert blokkerte == [], f"forespørsler utenfor testserveren ble blokkert: {blokkerte}"


@pytest.fixture
def side_med_bfcache(playwright, browser_type_launch_args, testserver, blokkerte):
    """Som `side`, men Chromium startes uten Playwrights `--disable-back-forward-cache`
    (Story 1.8, R1), slik at nettleserens tilbake/fram-cache kan brukes."""
    nettleser = playwright.chromium.launch(
        **browser_type_launch_args, ignore_default_args=["--disable-back-forward-cache"]
    )
    kontekst = nettleser.new_context(service_workers="block")

    def kontroller(route):
        url = urlsplit(route.request.url)
        if f"{url.scheme}://{url.netloc}" == testserver.opphav:
            route.continue_()
        else:
            blokkerte.append(route.request.url)
            route.abort()

    kontekst.route("**/*", kontroller)
    side = kontekst.new_page()
    try:
        yield side
    finally:
        kontekst.close()
        nettleser.close()
    assert blokkerte == [], f"forespørsler utenfor testserveren ble blokkert: {blokkerte}"
