"""Avgjør om en vert er loopback, for nettverksvakten i `tests/conftest.py` (AD-19).

Egen modul fordi `tests/browser/conftest.py` også heter `conftest`, slik at en
import `from conftest import …` kan treffe feil fil.

Loopback er: IP-adresser i 127.0.0.0/8 og ::1, og navnet `localhost` uansett
store/små bokstaver og med eller uten avsluttende punktum. Tom vert og andre navn
(for eksempel `ip6-localhost`) regnes bevisst som eksterne.
"""

import ipaddress


def er_loopback(vert) -> bool:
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
