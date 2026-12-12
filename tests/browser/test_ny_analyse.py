"""Ny analyse beholder søknadsutkastet (Story 2.3, FR-10, FR-19, AD-6, AD-18, UX-tilstand
S3, UX-DR16).

Første analyse gir utkast; ny analyse ber om svar uten utkast og får nye krav og
forslag fra mock-porten. Ingen ekte KI-kall.
"""

import json
import threading

import pytest
from mockkilde import lag_rasvar, les_mockdata
from playwright.sync_api import expect

from app.core.feil import KIFeil

pytestmark = pytest.mark.browser

CV = les_mockdata("fiktiv_cv.txt")
ANNONSE = les_mockdata("fiktiv_annonse.txt")
HENT_TILSTAND = "async () => (await import('/js/state.js')).hentTilstand()"
MERKE = "Basert på forrige analyse"
OPPDATERT = "Analysen er oppdatert. Søknadsutkastet ditt er beholdt."
FERDIG = "Analysen er ferdig."
HJELP = "Du kan redigere teksten direkte. Kontroller alltid innholdet før du bruker det."


def forste_svar() -> str:
    return les_mockdata("analysesvar_med_utkast.json")


def nytt_svar() -> str:
    """Svar uten utkast med andre kravtekster og ett annet forslag."""
    data = json.loads(les_mockdata("analysesvar_uten_utkast.json"))
    for krav in data["krav"]:
        krav["tekst"] = f"Nytt {krav['id']}"
    data["forslag"] = [{**data["forslag"][0], "forslag": "Nytt forslag"}]
    return json.dumps(data, ensure_ascii=False)


def felt(side):
    return side.get_by_role("textbox", name="Søknadsutkast")


def merke(side):
    return side.locator("#utkast-merke")


def tilstand(side) -> dict:
    return side.evaluate(HENT_TILSTAND)


def forste_analyse(side, testserver):
    testserver.kilde.rasvar = lag_rasvar(forste_svar())
    side.goto(testserver.opphav + "/")
    side.get_by_label("CV-tekst").fill(CV)
    side.get_by_label("Annonsetekst").fill(ANNONSE)
    side.get_by_label("Jeg har lest informasjonen").check()
    side.get_by_role("button", name="Analyser").click()
    expect(side.locator("#statuslinje")).to_have_text(FERDIG)
    expect(merke(side)).to_be_hidden()


def ny_analyse(side, testserver, rasvar=None):
    testserver.kilde.rasvar = lag_rasvar(rasvar or nytt_svar())
    side.get_by_role("button", name="Analyser på nytt").click()


def kravtekster(side) -> list[str]:
    return side.locator("#kravgrupper td.kravtekst").all_inner_texts()


def varseltekst(side, *deler: str):
    """Varselet er synlig og gjelder feiltypen testen satte (ikke en vilkårlig feil)."""
    melding = side.locator("#varsel-melding")
    expect(melding).to_be_visible()
    for del_ in deler:
        expect(melding).to_contain_text(del_)


@pytest.mark.parametrize("redigert", [False, True], ids=["uredigert", "redigert"])
def test_s3_ny_analyse_erstatter_resultater_og_beholder_utkastet(side, testserver, redigert):
    side.set_viewport_size({"width": 1280, "height": 600})
    forste_analyse(side, testserver)
    for_krav = kravtekster(side)
    if redigert:
        felt(side).fill("Mitt redigerte utkast\nmed to linjer")
    for_utkast = tilstand(side)["utkast"]
    assert (for_utkast["tekst"] != for_utkast["generert_tekst"]) is redigert

    # S3: fokus og rulleposisjon står (AC 2). Fokus på knappen først, så måling.
    testserver.kilde.rasvar = lag_rasvar(nytt_svar())
    knapp = side.get_by_role("button", name="Analyser på nytt")
    knapp.focus()
    for_y = side.evaluate("window.scrollY")
    side.keyboard.press("Enter")
    expect(side.locator("#statuslinje")).to_have_text(OPPDATERT)
    expect(knapp).to_be_focused()
    # Liten toleranse for nettleserens scroll anchoring (som i test_kravanalyse.py).
    assert abs(side.evaluate("window.scrollY") - for_y) <= 2

    # Kravanalysen og forslagene er erstattet: alle krav er nye.
    expect(side.locator("#kravgrupper td.kravtekst").first).to_have_text("Nytt K1")
    nye = kravtekster(side)
    assert len(nye) == len(for_krav)
    assert all(t.startswith("Nytt K") for t in nye), nye
    expect(side.locator("#seksjon3 .forslag-korttekst")).to_have_text(["Nytt forslag"])

    # Utkastet er uendret, redigert eller ikke, og merket vises.
    etter = tilstand(side)["utkast"]
    assert etter == {**for_utkast, "basert_paa_forrige_analyse": True}
    expect(felt(side)).to_have_value(for_utkast["tekst"])
    expect(merke(side)).to_be_visible()
    expect(merke(side)).to_have_text(MERKE)
    expect(felt(side)).to_have_accessible_description(f"{MERKE} {HJELP}")

    # Første kall ba om utkast, det andre ikke (AD-6).
    assert [k["med_utkast"] for k in testserver.kilde.kall] == [True, False]


def test_merket_bruker_draft_tag_og_staar_forst_i_handlingsraden(side, testserver):
    forste_analyse(side, testserver)
    ny_analyse(side, testserver)
    expect(merke(side)).to_be_visible()
    expect(merke(side)).to_have_class("draft-tag")
    stil = merke(side).evaluate(
        "e => { const s = getComputedStyle(e);"
        " return [s.backgroundColor, s.color, s.borderTopLeftRadius]; }"
    )
    assert stil[:2] == ["rgb(254, 243, 199)", "rgb(146, 64, 14)"]  # status-not-stated(-bg)
    assert float(stil[2].removesuffix("px")) >= 999  # radius-full
    rad = side.locator(".utkast-handlinger > *:not([hidden])")
    expect(rad.first).to_have_id("utkast-merke")
    expect(rad.last).to_have_id("kopier")
    x = [rad.nth(i).bounding_box()["x"] for i in range(rad.count())]
    assert x == sorted(x)
    # Merket står helt til venstre og knappen helt til høyre (DESIGN.md:341).
    raden = side.locator(".utkast-handlinger").bounding_box()
    m = merke(side).bounding_box()
    k = side.locator("#kopier").bounding_box()
    assert abs(m["x"] - raden["x"]) <= 1
    assert abs((k["x"] + k["width"]) - (raden["x"] + raden["width"])) <= 1
    assert k["x"] - (m["x"] + m["width"]) > 100  # rommet mellom dem


def test_feilet_ny_analyse_etter_forste_analyse_gir_ingen_merke(side, testserver):
    forste_analyse(side, testserver)
    felt(side).fill("Redigert")
    for_ = tilstand(side)
    for_krav = kravtekster(side)
    testserver.kilde.feil = KIFeil("tjenestefeil")
    side.get_by_role("button", name="Analyser på nytt").click()
    varseltekst(side, "Analysen ble ikke fullført.", "svarte med en feil eller er overbelastet")
    etter = tilstand(side)
    for nokkel in ("felter", "analyse", "utkast", "analysert_input"):
        assert etter[nokkel] == for_[nokkel], nokkel
    expect(merke(side)).to_be_hidden()
    expect(felt(side)).to_have_value("Redigert")
    assert kravtekster(side) == for_krav
    expect(side.get_by_label("CV-tekst")).to_have_value(CV)

    # Vellykket ny analyse etter feilen: merket og «oppdatert» (R4).
    testserver.kilde.feil = None
    ny_analyse(side, testserver)
    expect(side.locator("#statuslinje")).to_have_text(OPPDATERT)
    expect(merke(side)).to_be_visible()
    expect(felt(side)).to_have_value("Redigert")
    assert tilstand(side)["utkast"]["basert_paa_forrige_analyse"] is True


def test_feilet_ny_analyse_etter_vellykket_ny_analyse_beholder_merket(side, testserver):
    forste_analyse(side, testserver)
    ny_analyse(side, testserver)
    expect(side.locator("#statuslinje")).to_have_text(OPPDATERT)
    felt(side).fill("Redigert etter ny analyse")
    for_ = tilstand(side)
    for_krav = kravtekster(side)
    testserver.kilde.feil = KIFeil("tidsavbrudd")
    side.get_by_role("button", name="Analyser på nytt").click()
    varseltekst(side, "Analysen ble ikke fullført.", "svarte ikke innen ett minutt")
    etter = tilstand(side)
    for nokkel in ("felter", "analyse", "utkast", "analysert_input"):
        assert etter[nokkel] == for_[nokkel], nokkel
    assert etter["utkast"]["basert_paa_forrige_analyse"] is True
    expect(merke(side)).to_be_visible()
    expect(merke(side)).to_have_text(MERKE)
    expect(felt(side)).to_have_value("Redigert etter ny analyse")
    assert kravtekster(side) == for_krav
    expect(side.locator("#seksjon3 .forslag-korttekst")).to_have_text(["Nytt forslag"])


def test_merket_mens_ny_analyse_pagar(side, testserver):
    forste_analyse(side, testserver)
    # Første nye analyse pågår: merket vises ikke før analysen er fullført.
    testserver.kilde.rasvar = lag_rasvar(nytt_svar())
    testserver.kilde.vent = threading.Event()
    try:
        side.get_by_role("button", name="Analyser på nytt").click()
        expect(felt(side)).not_to_be_editable()
        expect(merke(side)).to_be_hidden()
    finally:
        testserver.kilde.vent.set()
    expect(side.locator("#statuslinje")).to_have_text(OPPDATERT)
    expect(merke(side)).to_be_visible()

    # Neste nye analyse pågår: merket står.
    testserver.kilde.rasvar = lag_rasvar(nytt_svar())
    testserver.kilde.vent = threading.Event()
    try:
        side.get_by_role("button", name="Analyser på nytt").click()
        expect(felt(side)).not_to_be_editable()
        expect(merke(side)).to_be_visible()
    finally:
        testserver.kilde.vent.set()
    expect(side.locator("#statuslinje")).to_have_text(OPPDATERT)
    expect(merke(side)).to_be_visible()


def test_utkast_i_svaret_overskriver_ikke_naar_det_ikke_ble_bedt_om(side, testserver):
    """R3: kommer det likevel et utkast i svaret på `med_utkast: false`, overses det
    (FR-10). Serveren hindrer dette (502), så vernet i `analyseFullfort` prøves direkte
    via `state.js`, uten kall."""
    forste_analyse(side, testserver)
    felt(side).fill("Mitt redigerte utkast")
    for_ = tilstand(side)["utkast"]
    resultat = side.evaluate(
        """async (svar) => {
          const s = await import('/js/state.js');
          const f = s.startAnalyse();
          s.analyseFullfort({ ...svar, soknadsutkast: 'Overskrivende utkast' }, f);
          return [f.med_utkast, s.hentTilstand().utkast];
        }""",
        json.loads(nytt_svar()),
    )
    assert resultat == [False, {**for_, "basert_paa_forrige_analyse": True}]
    expect(felt(side)).to_have_value("Mitt redigerte utkast")
    expect(merke(side)).to_be_visible()
    assert len(testserver.kilde.kall) == 1
