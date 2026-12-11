"""Nettverksvakten i conftest.py stopper alt utenfor loopback (AD-19).

192.0.2.1 er en dokumentasjonsadresse (RFC 5737). Ingen pakker sendes, fordi
vakten stopper kallet før det går ut. Testene viser at de fire erstattede
funksjonene stopper eksterne adresser og slipper gjennom loopback. De viser ikke
at alle mulige veier ut av prosessen er stengt (se conftest.py).
"""

import socket

import pytest
from loopback import er_loopback as _er_loopback

UTENFOR = "192.0.2.1"


def test_connect_utenfor_loopback_blokkeres():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        with pytest.raises(RuntimeError, match="Nettverk blokkert"):
            sock.connect((UTENFOR, 80))


def test_connect_ex_utenfor_loopback_blokkeres():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        with pytest.raises(RuntimeError, match="Nettverk blokkert"):
            sock.connect_ex((UTENFOR, 80))


def test_create_connection_utenfor_loopback_blokkeres():
    with pytest.raises(RuntimeError, match="Nettverk blokkert"):
        socket.create_connection((UTENFOR, 80), timeout=1)


def test_navneoppslag_utenfor_loopback_blokkeres():
    with pytest.raises(RuntimeError, match="Nettverk blokkert"):
        socket.getaddrinfo("api.anthropic.com", 443)


def test_loopback_er_tillatt():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as tjener:
        tjener.bind(("127.0.0.1", 0))
        tjener.listen(1)
        port = tjener.getsockname()[1]
        with socket.create_connection(("127.0.0.1", port), timeout=1):
            pass


def test_navneoppslag_for_localhost_er_tillatt():
    assert socket.getaddrinfo("localhost", 80)


@pytest.mark.parametrize(
    ("vert", "forventet"),
    [
        ("localhost", True),
        ("LOCALHOST", True),
        ("localhost.", True),
        ("127.0.0.1", True),
        ("127.1.2.3", True),
        ("::1", True),
        (b"localhost", True),
        ("", False),
        ("ip6-localhost", False),
        ("localhost.example.com", False),
        ("192.0.2.1", False),
    ],
)
def test_loopback_avgrensning(vert, forventet: bool):
    """Tester klassifiseringen direkte, uten ekte navneoppslag."""
    assert _er_loopback(vert) is forventet
