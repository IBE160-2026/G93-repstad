"""Nettverksvernet i nettlesertestene virker (AD-19, deferred D2).

Testadressene er valgt slik at de ikke gir kontakt med en ekstern tjeneste selv
om vernet skulle svikte: `127.0.0.2` er loopback (forlater ikke maskinen), og
`192.0.2.1` (RFC 5737, dokumentasjonsadresse) brukes bare til et numerisk
navneoppslag, som ikke sender noe på nettet.
"""

import socket

import pytest

pytestmark = pytest.mark.browser

FREMMED_URL = "http://127.0.0.2:9/fremmed-opphav"

PROV_FETCH = """async (url) => {
  try {
    await fetch(url, { mode: "no-cors" });
    return "nådd";
  } catch {
    return "avbrutt";
  }
}"""


def test_rutekontrollen_avbryter_fremmed_opphav(side, testserver, blokkerte):
    # På appens side stopper CSP-en (`default-src 'self'`, Story 1.8) forespørselen før
    # den når rutekontrollen.
    side.goto(testserver.opphav + "/")
    assert side.evaluate(PROV_FETCH, FREMMED_URL) == "avbrutt"
    assert blokkerte == []
    # Uten CSP (about:blank) er det rutekontrollen som avbryter.
    side.goto("about:blank")
    assert side.evaluate(PROV_FETCH, FREMMED_URL) == "avbrutt"
    # Forventet blokkering: kontrolleres og tømmes her, ellers feiler `side`-fixturen.
    assert blokkerte == [FREMMED_URL]
    blokkerte.clear()


def test_python_vakten_gjelder_nettlesertestene():
    with pytest.raises(RuntimeError, match="Nettverk blokkert"):
        socket.getaddrinfo("192.0.2.1", 443)
