"""Oppsett for nettlesertestene (AD-19, deferred D2).

Testserver: appen lages med falsk nøkkel (`testserver`) eller uten nøkkel
(`demoserver`, demomodus), alltid med `_env_file=None` og en eksplisitt innsatt
mock-port, og kjøres av Uvicorn i en tråd på `127.0.0.1` med en ledig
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
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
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


@contextmanager
def _kjor_server(konfig: Konfig, datamappe: Path | None = None):
    """Kjører appen med en eksplisitt innsatt mock-port og stopper den etterpå.

    `datamappe` erstatter `data/` (Story 3.3); `None` gir repoets egne data.
    """
    kilde = MockKilde()
    app = lag_app(konfig, kilde) if datamappe is None else lag_app(konfig, kilde, datamappe)
    server = uvicorn.Server(
        uvicorn.Config(app, host=VERT, port=0, log_level="warning", lifespan="off")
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
def vanlig_datamappe() -> Path | None:
    """Datamappen for `testserver`. `None` gir repoets egne data. En testmodul kan overstyre
    fixturen med konstruerte testfixtures, slik at demovisningen etter E2 kan prøves med
    en server i vanlig modus (Story 3.6)."""
    return None


@pytest.fixture
def testserver(vanlig_datamappe):
    """Vanlig modus: falsk nøkkel og mock-port. Data fra `vanlig_datamappe`."""
    konfig = Konfig(_env_file=None, anthropic_api_key=FALSK_NOKKEL)
    with _kjor_server(konfig, vanlig_datamappe) as server:
        yield server


@pytest.fixture
def demodatamappe() -> Path | None:
    """Datamappen for `demoserver`. `None` gir repoets egne data, med de ekte
    lagrede svarene fra E1 (Story 4.6). En testmodul kan overstyre fixturen (Story 3.3)."""
    return None


@pytest.fixture
def demoserver(demodatamappe):
    """Demomodus (Story 3.2): ingen nøkkel. Mock-porten settes inn likevel, slik at
    testene kan vise at den aldri kalles (FR-16, AD-5). Data fra `demodatamappe`."""
    konfig = Konfig(_env_file=None, anthropic_api_key=None)
    with _kjor_server(konfig, demodatamappe) as server:
        yield server
        # Kontrolleres før serveren stoppes (P4). Feiler den, stopper `_kjor_server` likevel
        # serveren og tråden i sin `finally`.
        assert server.kilde.kall == [], f"mock-porten ble kalt i demomodus: {server.kilde.kall}"


@pytest.fixture
def blokkerte() -> list[str]:
    """URL-er som rutekontrollen har avbrutt i testen."""
    return []


@contextmanager
def _ny_side(browser, opphav: str, blokkerte: list[str]):
    """Side i en egen kontekst der bare serverens opphav er tillatt."""
    kontekst = browser.new_context(service_workers="block")

    def kontroller(route):
        url = urlsplit(route.request.url)
        if f"{url.scheme}://{url.netloc}" == opphav:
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


@pytest.fixture
def side(browser, testserver, blokkerte):
    """Side i vanlig modus der bare testserverens opphav er tillatt."""
    with _ny_side(browser, testserver.opphav, blokkerte) as side:
        yield side
    assert blokkerte == [], f"forespørsler utenfor testserveren ble blokkert: {blokkerte}"


@pytest.fixture
def demoside(browser, demoserver, blokkerte):
    """Side i demomodus, med samme nettverksvern som `side`."""
    with _ny_side(browser, demoserver.opphav, blokkerte) as side:
        yield side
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
