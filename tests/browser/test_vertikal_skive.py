"""Vertikal skive: én analyse fra nettleseren via API og pipeline til mock-porten (U-2).

Tilstanden leses ved å importere `state.js` i siden. Det gir samme modulinstans
som siden bruker, uten at tilstanden eksponeres globalt.
"""

import json

import pytest
from mockkilde import les_mockdata
from playwright.sync_api import expect

from app.core.feil import KIFeil
from app.core.inputkontroll import trim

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
    "siste_analyse_feilet",
    "sist_fullfort",  # avvik fra AD-18, Story 2.5 (beslutningspunkt 1)
    "analyse",
    "utkast",
    "demo",
]
HENT_TILSTAND = "async () => (await import('/js/state.js')).hentTilstand()"


def test_en_analyse_ende_til_ende(side, testserver):
    side.goto(testserver.opphav + "/")
    knapp = side.get_by_role("button", name="Analyser")
    expect(side.locator("#personvern")).to_be_visible()  # status er hentet

    tilstand = side.evaluate(HENT_TILSTAND)
    assert list(tilstand) == NOKLER_AD18
    assert tilstand["modus"] == "vanlig"
    assert tilstand["analysert_input"] is None
    assert tilstand["bekreftet"] is False
    expect(side.locator("#seksjon2")).to_be_hidden()

    side.get_by_label("CV-tekst").fill(CV)
    side.get_by_label("Annonsetekst").fill(ANNONSE)
    expect(knapp).to_be_disabled()  # bekreftelsen mangler (FR-22)
    side.get_by_label("Jeg har lest informasjonen").check()
    expect(knapp).to_be_enabled()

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
    # Mockdataene er allerede gruppert (skal-krav først), så rekkefølgen er lik svaret.
    expect(side.locator("#kravgrupper .kravtekst")).to_have_text(KRAVTEKSTER)
    expect(side.get_by_role("heading", name="2 Kravanalyse")).to_be_visible()

    tilstand = side.evaluate(HENT_TILSTAND)
    # `analysert_input` er nøyaktig den trimmede teksten som ble sendt (AD-6, AD-14).
    assert tilstand["analysert_input"] == {"cv": trim(CV), "annonse": trim(ANNONSE)}
    expect(knapp).to_have_text("Analyser på nytt")
    assert tilstand["pagaende"] is None
    assert tilstand["feil"] is None
    assert tilstand["utkast"]["basert_paa_forrige_analyse"] is False

    # 3. Ny analyse når et utkast finnes: uten utkast, og utkastet beholdes (AD-6).
    knapp.click()
    side.wait_for_function(
        f"async () => ({HENT_TILSTAND})()"
        ".then((t) => t.pagaende === null && t.utkast.basert_paa_forrige_analyse)"
    )
    cv, annonse = trim(CV), trim(ANNONSE)
    assert testserver.kilde.kall == [
        {"cv": cv, "annonse": annonse, "med_utkast": True},
        {"cv": cv, "annonse": annonse, "med_utkast": True},
        {"cv": cv, "annonse": annonse, "med_utkast": False},
    ]
