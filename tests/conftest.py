"""Felles testoppsett (AD-19).

API-nøkkel: `ANTHROPIC_API_KEY` fjernes fra testprosessens miljø før hver test,
og testene lager `Konfig` med `_env_file=None`, slik at prosjektrotens `.env`
ikke leses. Dette gjelder testene som bruker fixturene her; en test som selv
lager `Konfig()` uten `_env_file=None`, er ikke dekket.

Nettverksvakt: i hver test (unntatt markør `browser`) erstattes
`socket.socket.connect`, `socket.socket.connect_ex`, `socket.create_connection`
og `socket.getaddrinfo` med versjoner som stopper adresser utenfor loopback før
noe sendes. Vakten reduserer risikoen for utilsiktede eksterne kall i
Python-koden i testprosessen. Den er ikke en garanti: den dekker ikke
underprosesser, C-utvidelser som åpner egne forbindelser, eller kode som
bruker andre lavnivå-API-er enn de fire som er erstattet.

Loopback er: IP-adresser i 127.0.0.0/8 og ::1, og navnet `localhost` uansett
store/små bokstaver og med eller uten avsluttende punktum. Tom vert og andre
navn (for eksempel `ip6-localhost`) regnes bevisst som eksterne og blokkeres,
fordi det ikke er dokumentert at de alltid peker til maskinen selv.
"""

import ipaddress
import socket

import pytest
from fastapi.testclient import TestClient

from app.api.main import lag_app
from app.konfig import Konfig


def _er_loopback(vert) -> bool:
    if vert is None:
        return True
    if isinstance(vert, bytes):
        vert = vert.decode("ascii", errors="replace")
    if vert.lower().rstrip(".") == "localhost":
        return True
    try:
        return ipaddress.ip_address(vert).is_loopback
    except ValueError:
        return False


def _blokker(vert) -> None:
    raise RuntimeError(f"Nettverk blokkert i test: {vert} er utenfor loopback")


@pytest.fixture(autouse=True)
def fjern_api_nokkel(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)


@pytest.fixture(autouse=True)
def nettverksvakt(request, monkeypatch):
    if request.node.get_closest_marker("browser"):
        return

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
def lag_klient():
    """Lager en testklient. Uten argument: ingen nøkkel. Med argument: en falsk nøkkel.

    Alle klienter som lages, lukkes etter testen.
    """
    klienter: list[TestClient] = []

    def _lag(nokkel: str | None = None, konfig: Konfig | None = None) -> TestClient:
        if konfig is None:
            konfig = Konfig(_env_file=None, anthropic_api_key=nokkel)
        klient = TestClient(lag_app(konfig, None), base_url="http://127.0.0.1")
        klienter.append(klient)
        return klient

    yield _lag
    for klient in klienter:
        klient.close()


@pytest.fixture
def klient(lag_klient) -> TestClient:
    return lag_klient()
