"""Vertikal skive: én analyse fra nettleseren via API og pipeline til mock-porten (U-2).

Tilstanden leses ved å importere `state.js` i siden. Det gir samme modulinstans
som siden bruker, uten at tilstanden eksponeres globalt.
"""

import json

import pytest
from mockkilde import les_mockdata
from playwright.sync_api import expect

from app.core.feil import KIFeil

pytestmark = pytest.mark.browser

CV = les_mockdata("fiktiv_cv.txt")
ANNONSE = les_mockdata("fiktiv_annonse.txt")
KRAVTEKSTER = [k["tekst"] for k in json.loads(les_mockdata("analysesvar_med_utkast.json"))["krav"]]
NOKLER_AD18 = [
    "modus",
    "grenser",
    "felter",
    "bekreftet",
    "pagaende",
    "feil",
    "analysert_input",
    "analyse",
    "utkast",
    "demo",
]
HENT_TILSTAND = "async () => (await import('/js/state.js')).hentTilstand()"


def test_en_analyse_ende_til_ende(side, testserver):
    side.goto(testserver.opphav + "/")
    knapp = side.get_by_role("button", name="Analyser")
    expect(knapp).to_be_enabled()

    tilstand = side.evaluate(HENT_TILSTAND)
    assert list(tilstand) == NOKLER_AD18
    assert tilstand["modus"] == "vanlig"
    assert tilstand["analysert_input"] is None
    assert tilstand["bekreftet"] is False
    expect(side.locator("#seksjon2")).to_be_hidden()

    side.get_by_label("CV-tekst").fill(CV)
    side.get_by_label("Annonsetekst").fill(ANNONSE)

    # 1. Mislykket analyse: `analysert_input` settes ikke (AD-6).
    testserver.kilde.feil = KIFeil("tjenestefeil")
    knapp.click()
    side.wait_for_function(f"async () => ({HENT_TILSTAND})().then((t) => t.feil !== null)")
    tilstand = side.evaluate(HENT_TILSTAND)
    assert tilstand["analysert_input"] is None
    assert tilstand["analyse"] is None
    assert tilstand["pagaende"] is None
    assert tilstand["feil"]["omrade"] == "seksjon1"
    assert tilstand["feil"]["feil"][0]["type"] == "tjenestefeil"
    expect(side.locator("#seksjon2")).to_be_hidden()

    # 2. Vellykket analyse.
    testserver.kilde.feil = None
    expect(knapp).to_be_enabled()
    knapp.click()
    expect(side.locator("#krav-liste li")).to_have_text(KRAVTEKSTER)
    expect(side.get_by_role("heading", name="2 Kravanalyse")).to_be_visible()

    tilstand = side.evaluate(HENT_TILSTAND)
    assert tilstand["analysert_input"] == {"cv": CV, "annonse": ANNONSE}
    assert tilstand["pagaende"] is None
    assert tilstand["feil"] is None
    assert tilstand["utkast"]["basert_paa_forrige_analyse"] is False

    # 3. Ny analyse når et utkast finnes: uten utkast, og utkastet beholdes (AD-6).
    knapp.click()
    side.wait_for_function(
        f"async () => ({HENT_TILSTAND})()"
        ".then((t) => t.pagaende === null && t.utkast.basert_paa_forrige_analyse)"
    )
    assert testserver.kilde.kall == [
        {"cv": CV, "annonse": ANNONSE, "med_utkast": True},
        {"cv": CV, "annonse": ANNONSE, "med_utkast": True},
        {"cv": CV, "annonse": ANNONSE, "med_utkast": False},
    ]
