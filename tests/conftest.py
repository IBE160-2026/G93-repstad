"""Felles testoppsett (AD-19).

API-nøkkel: `ANTHROPIC_API_KEY` fjernes fra testprosessens miljø før hver test,
og testene lager `Konfig` med `_env_file=None`, slik at prosjektrotens `.env`
ikke leses. Dette gjelder testene som bruker fixturene her; en test som selv
lager `Konfig()` uten `_env_file=None`, er ikke dekket.

Nettverksvakt: i hver test, også nettlesertestene (markør `browser`), erstattes
`socket.socket.connect`, `socket.socket.connect_ex`, `socket.create_connection`
og `socket.getaddrinfo` med versjoner som stopper adresser utenfor loopback før
noe sendes. Vakten reduserer risikoen for utilsiktede eksterne kall i
Python-koden i testprosessen. Den er ikke en garanti: den dekker ikke
underprosesser (heller ikke nettleseren eller Playwright-driveren), C-utvidelser
som åpner egne forbindelser, eller kode som bruker andre lavnivå-API-er enn de
fire som er erstattet. Nettleserens trafikk avgrenses i `tests/browser/conftest.py`.

Loopback er: IP-adresser i 127.0.0.0/8 og ::1, og navnet `localhost` uansett
store/små bokstaver og med eller uten avsluttende punktum. Tom vert og andre
navn (for eksempel `ip6-localhost`) regnes bevisst som eksterne og blokkeres,
fordi det ikke er dokumentert at de alltid peker til maskinen selv.
"""

import socket
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from loopback import er_loopback as _er_loopback
from mockkilde import FALSK_NOKKEL

from app.api.main import lag_app
from app.ki.port import KIKilde
from app.konfig import Konfig

NETTLESERFIXTURER = {"page", "context", "browser", "side", "testserver"}


def _er_nettlesertest(item) -> bool:
    return item.get_closest_marker("browser") is not None or bool(
        NETTLESERFIXTURER & set(getattr(item, "fixturenames", ()))
    )


@pytest.hookimpl(tryfirst=True)
def pytest_collection_finish(session):
    """Nettlesertestene kjøres sist. MIDLERTIDIG TEKNISK LØSNING (deferred-work.md).

    pytest-playwright holder Playwrights synkrone API, og dermed en asyncio-løkke
    i hovedtråden, i gang resten av testøkten (fixturene `playwright` og `browser`
    varer hele økten). Asynkrone tester (AnyIO) og `asyncio.run` i hovedtråden
    etter den første nettlesertesten feiler da. Det er ingen oppryddingsfeil i
    prosjektets kode, men en egenskap ved fixturene.

    Sorteringen skjer når innsamlingen er ferdig, altså etter all omsortering i
    `pytest_collection_modifyitems` (også `--ff`/`--nf`). En test regnes som
    nettlesertest når den har markøren `browser` eller bruker en nettleserfixture.
    Sorteringen er stabil. Begrensning: en asynkron nettlesertest vil fortsatt
    feile. Varig løsning er å kjøre nettlesertestene i en egen pytest-kjøring.
    """
    session.items.sort(key=_er_nettlesertest)


def _blokker(vert) -> None:
    raise RuntimeError(f"Nettverk blokkert i test: {vert} er utenfor loopback")


@pytest.fixture(autouse=True)
def fjern_api_nokkel(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    # Story 1.8: en variabel i maskinens miljø skal ikke stoppe eller styre testene.
    monkeypatch.delenv("ANTHROPIC_CUSTOM_HEADERS", raising=False)


@pytest.fixture(autouse=True)
def nettverksvakt(monkeypatch):
    ekte_connect = socket.socket.connect
    ekte_connect_ex = socket.socket.connect_ex
    ekte_create_connection = socket.create_connection
    ekte_getaddrinfo = socket.getaddrinfo

    def connect(sock, adresse):
        if sock.family in (socket.AF_INET, socket.AF_INET6) and not _er_loopback(adresse[0]):
            _blokker(adresse[0])
        return ekte_connect(sock, adresse)

    def connect_ex(sock, adresse):
        if sock.family in (socket.AF_INET, socket.AF_INET6) and not _er_loopback(adresse[0]):
            _blokker(adresse[0])
        return ekte_connect_ex(sock, adresse)

    def create_connection(adresse, *args, **kwargs):
        if not _er_loopback(adresse[0]):
            _blokker(adresse[0])
        return ekte_create_connection(adresse, *args, **kwargs)

    def getaddrinfo(vert, *args, **kwargs):
        if not _er_loopback(vert):
            _blokker(vert)
        return ekte_getaddrinfo(vert, *args, **kwargs)

    monkeypatch.setattr(socket.socket, "connect", connect)
    monkeypatch.setattr(socket.socket, "connect_ex", connect_ex)
    monkeypatch.setattr(socket, "create_connection", create_connection)
    monkeypatch.setattr(socket, "getaddrinfo", getaddrinfo)


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
def falsk_nokkel() -> str:
    """Falsk nøkkel som gir vanlig modus. Den går aldri videre: testene setter inn mock-port."""
    return FALSK_NOKKEL


@pytest.fixture
def lag_klient():
    """Lager en testklient. Uten nøkkel: demomodus. Med nøkkel: en falsk nøkkel.

    `kilde` er porten som settes inn eksplisitt (i testene alltid en mock-port eller
    `None`). `datamappe` erstatter `data/` (Story 3.3). Alle klienter som lages,
    lukkes etter testen.
    """
    klienter: list[TestClient] = []

    def _lag(
        nokkel: str | None = None,
        konfig: Konfig | None = None,
        kilde: KIKilde | None = None,
        datamappe: Path | None = None,
    ) -> TestClient:
        if konfig is None:
            konfig = Konfig(_env_file=None, anthropic_api_key=nokkel)
        app = lag_app(konfig, kilde) if datamappe is None else lag_app(konfig, kilde, datamappe)
        klient = TestClient(app, base_url="http://127.0.0.1")
        klienter.append(klient)
        return klient

    yield _lag
    for klient in klienter:
        klient.close()


@pytest.fixture
def klient(lag_klient) -> TestClient:
    return lag_klient()
