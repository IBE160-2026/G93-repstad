"""Nytt søknadsutkast i grensesnittet (Story 2.5, FR-11, FR-19, PF-14, UX-DR18–20, 28,
UX-tilstand S4).

Svarene kommer fra mock-porten (`MockKilde.lag_soknadsutkast`) eller fra `page.route`
lokalt i nettleseren. Ingen ekte KI-kall.
"""

import json
import threading

import pytest
from mockkilde import lag_rasvar, les_mockdata
from playwright.sync_api import expect

from app.core.feil import KIFeil
from app.core.inputkontroll import trim

pytestmark = pytest.mark.browser

CV = les_mockdata("fiktiv_cv.txt")
ANNONSE = les_mockdata("fiktiv_annonse.txt")
FORSTE = json.loads(les_mockdata("analysesvar_med_utkast.json"))["soknadsutkast"]
NYTT = json.loads(les_mockdata("soknadsutkastsvar.json"))["soknadsutkast"]
HENT_TILSTAND = "async () => (await import('/js/state.js')).hentTilstand()"
GENERER = "Generer nytt søknadsutkast"
FERDIG = "Analysen er ferdig."
OPPDATERT = "Analysen er oppdatert. Søknadsutkastet ditt er beholdt."
LAGET = "Nytt søknadsutkast er laget."
INFO = (
    "Det nye utkastet bygger på teksten fra siste analyse. Du har endret CV-teksten eller "
    "annonseteksten etter det. Kjør «Analyser på nytt» først hvis endringene skal være med."
)
IKKE_LAGET = "Det nye søknadsutkastet ble ikke laget."
BEHOLDT = "Utkastet ditt er beholdt uendret."
STUB_UTKLIPP = """() => {
  Object.defineProperty(navigator, "clipboard", { configurable: true, value: {
    writeText() { return Promise.resolve(); },
  }});
}"""


def knapp(side):
    return side.get_by_role("button", name=GENERER)


def felt(side):
    return side.get_by_role("textbox", name="Søknadsutkast")


def tilstand(side) -> dict:
    return side.evaluate(HENT_TILSTAND)


def dialog(side):
    return side.locator("#erstatt-dialog")


def utkastkall(testserver) -> list[dict]:
    return [k for k in testserver.kilde.kall if "krav" in k]


def forste_analyse(side, testserver):
    side.goto(testserver.opphav + "/")
    side.get_by_label("CV-tekst").fill(CV)
    side.get_by_label("Annonsetekst").fill(ANNONSE)
    side.get_by_label("Jeg har lest informasjonen").check()
    side.get_by_role("button", name="Analyser").click()
    expect(side.locator("#statuslinje")).to_have_text(FERDIG)
    expect(felt(side)).to_have_value(FORSTE)


def ny_analyse(side):
    side.get_by_role("button", name="Analyser på nytt").click()
    expect(side.locator("#statuslinje")).to_have_text(OPPDATERT)


def forventet_foresporsel(side) -> dict:
    """`analysert_input` og den validerte kravanalysen, slik tilstanden har dem."""
    t = tilstand(side)
    return {
        "cv": t["analysert_input"]["cv"],
        "annonse": t["analysert_input"]["annonse"],
        "krav": t["analyse"]["krav"],
    }


def test_knappen_vises_som_sekundar_naar_utkast_finnes(side, testserver):
    side.goto(testserver.opphav + "/")
    expect(side.locator("#seksjon4")).to_be_hidden()
    forste_analyse(side, testserver)
    expect(knapp(side)).to_be_visible()
    expect(knapp(side)).to_be_enabled()
    expect(knapp(side)).to_have_class("knapp-sekundar")
    rad = side.locator(".utkast-handlinger > button")
    expect(rad).to_have_text([GENERER, "Kopier søknadsutkast"])
    expect(side.locator("#utkast-info")).to_be_hidden()


def test_s4_uredigert_utkast_genereres_direkte(side, testserver):
    forste_analyse(side, testserver)
    ny_analyse(side)
    expect(side.locator("#utkast-merke")).to_be_visible()
    forventet = forventet_foresporsel(side)
    testserver.kilde.vent = threading.Event()
    try:
        knapp_ = side.locator("#generer")
        knapp_.click()
        # S4 under kallet: alt låst som i S1, kopiering virker.
        expect(knapp_).to_have_text("Genererer …")
        expect(knapp_).to_be_disabled()
        expect(side.get_by_role("button", name="Analyser på nytt")).to_be_disabled()
        expect(side.get_by_label("CV-tekst")).not_to_be_editable()
        expect(side.get_by_label("Annonsetekst")).not_to_be_editable()
        expect(felt(side)).not_to_be_editable()
        # A1: lasteteksten og spinneren står i seksjon 4, ikke i seksjon 1.
        expect(side.locator("#statuslinje-utkast")).to_have_text("Genererer nytt søknadsutkast …")
        expect(side.locator("#spinner-utkast")).to_be_visible()
        expect(side.locator("#statuslinje")).to_have_text("")
        expect(side.locator("#spinner")).to_be_hidden()
        expect(side.locator("#kopier")).to_be_enabled()
        expect(dialog(side)).not_to_be_visible()
    finally:
        testserver.kilde.vent.set()
    expect(side.locator("#statuslinje-utkast")).to_have_text(LAGET)
    expect(felt(side)).to_have_value(NYTT)
    expect(felt(side)).to_be_editable()
    expect(side.locator("#utkast-merke")).to_be_hidden()
    expect(side.locator("#spinner-utkast")).to_be_hidden()
    # Bare én statuslinje har meldingen, så den leses opp én gang (A1).
    expect(side.locator("#statuslinje")).to_have_text("")
    expect(side.get_by_role("status").filter(has_text=LAGET)).to_have_count(1)
    expect(knapp(side)).to_be_focused()
    assert tilstand(side)["utkast"] == {
        "generert_tekst": NYTT,
        "tekst": NYTT,
        "basert_paa_forrige_analyse": False,
    }
    assert utkastkall(testserver) == [forventet]


def test_grunnlaget_er_analysert_input_og_informasjonslinjen(side, testserver):
    forste_analyse(side, testserver)
    forventet = forventet_foresporsel(side)
    assert forventet["cv"] == trim(CV)
    # Feltene endres etter analysen: informasjonslinjen vises, knappen er aktiv.
    side.get_by_label("CV-tekst").fill(CV + "\nNy linje som ikke er analysert.")
    info = side.locator("#utkast-info")
    expect(info).to_be_visible()
    expect(info).to_have_text(INFO)
    expect(info).to_have_class("metadata-line")
    expect(knapp(side)).to_be_enabled()
    # Linjen står over knappen.
    assert info.bounding_box()["y"] < knapp(side).bounding_box()["y"]
    knapp(side).click()
    expect(side.locator("#statuslinje-utkast")).to_have_text(LAGET)
    # Kallet bygger på teksten fra siste analyse, aldri på feltene slik de står nå.
    assert utkastkall(testserver) == [forventet]
    assert "Ny linje" not in json.dumps(utkastkall(testserver), ensure_ascii=False)
    expect(info).to_be_visible()
    # Etter neste vellykkede analyse forsvinner linjen.
    side.get_by_role("button", name="Analyser på nytt").click()
    expect(side.locator("#statuslinje")).to_have_text(OPPDATERT)
    expect(info).to_be_hidden()


def test_informasjonslinjen_vises_ikke_naar_bare_mellomrom_er_endret(side, testserver):
    forste_analyse(side, testserver)
    side.get_by_label("CV-tekst").fill("\n  " + CV + "  \n")
    expect(side.locator("#utkast-info")).to_be_hidden()


def rediger(side, tekst="Mitt redigerte utkast"):
    felt(side).fill(tekst)
    return tekst


@pytest.mark.parametrize("maate", ["behold", "esc", "utenfor"])
def test_dialog_behold_gir_ingen_kall_og_uendret_utkast(side, testserver, maate):
    forste_analyse(side, testserver)
    tekst = rediger(side)
    for_ = tilstand(side)["utkast"]
    knapp(side).click()
    expect(dialog(side)).to_be_visible()
    expect(dialog(side).get_by_role("heading")).to_have_text("Erstatte søknadsutkastet ditt?")
    expect(dialog(side)).to_contain_text(
        "Du har endret søknadsutkastet. Et nytt utkast erstatter teksten din, og endringene "
        "dine går tapt."
    )
    behold = side.get_by_role("button", name="Behold mitt utkast")
    expect(behold).to_be_focused()
    expect(behold).to_have_class("knapp-ghost")
    expect(side.get_by_role("button", name="Erstatt")).to_have_class("knapp-primar")
    if maate == "behold":
        behold.click()
    elif maate == "esc":
        side.keyboard.press("Escape")
    else:
        side.mouse.click(5, 5)
    expect(dialog(side)).not_to_be_visible()
    expect(knapp(side)).to_be_focused()
    expect(felt(side)).to_have_value(tekst)
    assert tilstand(side)["utkast"] == for_
    assert utkastkall(testserver) == []


def test_dialog_erstatt_starter_genereringen(side, testserver):
    forste_analyse(side, testserver)
    rediger(side)
    knapp(side).click()
    side.get_by_role("button", name="Erstatt").click()
    expect(dialog(side)).not_to_be_visible()
    expect(side.locator("#statuslinje-utkast")).to_have_text(LAGET)
    expect(felt(side)).to_have_value(NYTT)
    expect(knapp(side)).to_be_focused()
    assert len(utkastkall(testserver)) == 1


def test_fokus_holdes_inne_i_dialogen(side, testserver):
    forste_analyse(side, testserver)
    rediger(side)
    knapp(side).click()
    behold = side.get_by_role("button", name="Behold mitt utkast")
    erstatt = side.get_by_role("button", name="Erstatt")
    expect(behold).to_be_focused()
    side.keyboard.press("Tab")
    expect(erstatt).to_be_focused()
    side.keyboard.press("Tab")
    expect(behold).to_be_focused()
    side.keyboard.press("Shift+Tab")
    expect(erstatt).to_be_focused()
    # Resten av siden er utilgjengelig mens dialogen er åpen (modal).
    assert side.evaluate("document.querySelector('#erstatt-dialog').matches(':modal')")
    side.keyboard.press("Escape")
    expect(knapp(side)).to_be_focused()
    assert utkastkall(testserver) == []


def test_utkast_satt_tilbake_til_det_genererte_gir_ingen_dialog(side, testserver):
    forste_analyse(side, testserver)
    rediger(side)
    rediger(side, FORSTE)
    knapp(side).click()
    expect(side.locator("#statuslinje-utkast")).to_have_text(LAGET)
    expect(dialog(side)).not_to_be_visible()


def test_bekreftelse_fjernet_gir_ingen_kall(side, testserver):
    """PF-14: knappen og «Prøv igjen» i seksjon 4 deaktiveres med den eksisterende
    hjelpeteksten, og heller ikke `startUtkast` gjør noe."""
    forste_analyse(side, testserver)
    testserver.kilde.feil = KIFeil("tjenestefeil")
    knapp(side).click()
    prov = side.locator("#prov-igjen-utkast")
    expect(prov).to_be_visible()
    side.get_by_label("Jeg har lest informasjonen").uncheck()
    hjelp = side.locator("#analyser-hjelp")
    expect(hjelp).to_be_visible()
    expect(hjelp).to_have_text(
        "Lim inn begge tekstene og bekreft informasjonen for å starte analysen."
    )
    for k in (knapp(side), prov):
        expect(k).to_be_disabled()
        expect(k).to_have_attribute("aria-describedby", "analyser-hjelp")
    foresporsel = side.evaluate("async () => (await import('/js/state.js')).startUtkast()")
    assert foresporsel is None
    assert len(utkastkall(testserver)) == 1  # bare kallet som feilet
    # Bekreftelsen gis igjen: knappene virker, og beskrivelsen er borte.
    side.get_by_label("Jeg har lest informasjonen").check()
    expect(knapp(side)).to_be_enabled()
    expect(knapp(side)).not_to_have_attribute("aria-describedby", "analyser-hjelp")


@pytest.mark.parametrize(
    ("feil", "andre"),
    [
        (KIFeil("tidsavbrudd"), "AI-tjenesten svarte ikke innen ett minutt."),
        (
            KIFeil("tjenestefeil"),
            "AI-tjenesten svarte med en feil eller er overbelastet akkurat nå. "
            "Vent litt og prøv igjen.",
        ),
        (None, "Svaret fra AI-tjenesten var ufullstendig og kan ikke vises."),
    ],
    ids=["tidsavbrudd", "tjenestefeil", "ufullstendig"],
)
def test_e1_i_seksjon4_beholder_utkast_og_merke(side, testserver, feil, andre):
    forste_analyse(side, testserver)
    ny_analyse(side)
    for_ = tilstand(side)
    forventet = forventet_foresporsel(side)
    if feil is None:
        testserver.kilde.rasvar = lag_rasvar("{}")
    else:
        testserver.kilde.feil = feil
    knapp(side).click()
    varsel = side.locator("#varsel-utkast")
    expect(varsel).to_be_visible()
    expect(varsel).to_have_attribute("role", "alert")
    expect(varsel).to_be_focused()
    expect(side.locator("#varsel-utkast-melding")).to_have_text(f"{IKKE_LAGET} {BEHOLDT} {andre}")
    expect(varsel.locator("strong")).to_have_text(IKKE_LAGET)
    expect(side.locator("#prov-igjen-utkast")).to_be_visible()
    # E1 har bare «Prøv igjen»; «Gå til demomodus» hører bare til E2 (P1, Story 3.6).
    expect(side.locator("#varsel-utkast button:visible")).to_have_text(["Prøv igjen"])
    expect(side.locator("#lukk-varsel-utkast")).to_be_hidden()
    # Varselboksen i seksjon 1 vises ikke, og statuslinjen er tom.
    expect(side.locator("#varsel")).to_be_hidden()
    expect(side.locator("#statuslinje")).to_have_text("")
    expect(side.locator("#statuslinje-utkast")).to_have_text("")
    etter = tilstand(side)
    for nokkel in ("felter", "analyse", "analysert_input", "utkast"):
        assert etter[nokkel] == for_[nokkel], nokkel
    expect(side.locator("#utkast-merke")).to_be_visible()
    expect(felt(side)).to_have_value(FORSTE)
    # «Prøv igjen» sender det samme grunnlaget på nytt og lykkes nå.
    testserver.kilde.feil = None
    testserver.kilde.rasvar = None
    side.locator("#prov-igjen-utkast").click()
    expect(side.locator("#statuslinje-utkast")).to_have_text(LAGET)
    expect(varsel).to_be_hidden()
    expect(felt(side)).to_have_value(NYTT)
    expect(side.locator("#utkast-merke")).to_be_hidden()
    expect(knapp(side)).to_be_focused()
    assert utkastkall(testserver) == [forventet, forventet]


def test_prov_igjen_med_redigert_utkast_spor_forst(side, testserver):
    forste_analyse(side, testserver)
    testserver.kilde.feil = KIFeil("nettverksfeil")
    knapp(side).click()
    expect(side.locator("#varsel-utkast")).to_be_visible()
    tekst = rediger(side, "Redigert etter feilen")
    testserver.kilde.feil = None
    prov = side.locator("#prov-igjen-utkast")
    prov.click()
    expect(dialog(side)).to_be_visible()
    side.get_by_role("button", name="Behold mitt utkast").click()
    expect(prov).to_be_focused()
    expect(felt(side)).to_have_value(tekst)
    assert len(utkastkall(testserver)) == 1
    prov.click()
    side.get_by_role("button", name="Erstatt").click()
    expect(side.locator("#statuslinje-utkast")).to_have_text(LAGET)
    expect(felt(side)).to_have_value(NYTT)
    assert len(utkastkall(testserver)) == 2


def test_e2_i_seksjon4_har_ga_til_demomodus_og_lukk(side, testserver):
    forste_analyse(side, testserver)
    for_ = tilstand(side)["utkast"]
    testserver.kilde.feil = KIFeil("ugyldig_nokkel")
    knapp(side).click()
    varsel = side.locator("#varsel-utkast")
    expect(varsel).to_be_focused()
    expect(varsel.locator("strong")).to_have_text("AI-tjenesten godtok ikke API-nøkkelen.")
    expect(side.locator("#prov-igjen-utkast")).to_be_hidden()
    expect(side.locator("#varsel-utkast button:visible")).to_have_text(["Gå til demomodus", "Lukk"])
    lukk = side.locator("#lukk-varsel-utkast")
    expect(lukk).to_be_visible()
    lukk.click()
    expect(varsel).to_be_hidden()
    expect(knapp(side)).to_be_focused()
    assert tilstand(side)["utkast"] == for_
    # «Lukk» bytter ikke modus (FR-18, Story 3.6).
    assert tilstand(side)["modus"] == "vanlig"
    expect(side.locator("#statuslinje")).to_have_text("")
    expect(side.locator("#statuslinje-utkast")).to_have_text("")


@pytest.mark.parametrize(
    ("status", "kropp"),
    [
        (422, '{"feil": [{"type": "for_lang", "felt": null, "grense": 100, "lengde": 101}]}'),
        (400, '{"feil": [{"type": "ugyldig_foresporsel"}]}'),
        (409, '{"feil": [{"type": "ikke_tilgjengelig_i_demo"}]}'),
    ],
    ids=["kravgrense", "ugyldig-foresporsel", "demo"],
)
def test_feiltyper_uten_egen_tekst_gir_intern_feil(side, testserver, status, kropp):
    forste_analyse(side, testserver)
    for_ = tilstand(side)["utkast"]
    side.route(
        "**/api/soknadsutkast",
        lambda route: route.fulfill(status=status, content_type="application/json", body=kropp),
    )
    knapp(side).click()
    expect(side.locator("#varsel-utkast")).to_be_focused()
    expect(side.locator("#varsel-utkast-melding")).to_have_text(
        f"{IKKE_LAGET} {BEHOLDT} Det oppstod en feil i appen. Kommer feilen tilbake, start "
        "appen på nytt slik README beskriver."
    )
    assert tilstand(side)["utkast"] == for_
    # Ingen feltfeil i seksjon 1.
    expect(side.locator("#cv-feil")).to_be_hidden()


def test_ny_analyse_fjerner_varselboksen_i_seksjon4(side, testserver):
    forste_analyse(side, testserver)
    testserver.kilde.feil = KIFeil("kvote")
    knapp(side).click()
    expect(side.locator("#varsel-utkast")).to_be_visible()
    testserver.kilde.feil = None
    ny_analyse(side)
    expect(side.locator("#varsel-utkast")).to_be_hidden()


def test_nytt_utkast_med_samme_tekst_nullstiller_kopistatus(side, testserver):
    """Åpent punkt fra 2.2: kopistatusen nullstilles også når teksten er lik."""
    side.clock.install()
    forste_analyse(side, testserver)
    side.clock.pause_at(side.evaluate("Date.now()") + 1000)
    side.evaluate(STUB_UTKLIPP)
    side.locator("#kopier").click()
    expect(side.locator("#kopier")).to_have_text("Kopiert ✓")
    testserver.kilde.rasvar = lag_rasvar(json.dumps({"soknadsutkast": FORSTE}))
    knapp(side).click()
    expect(side.locator("#statuslinje-utkast")).to_have_text(LAGET)
    expect(felt(side)).to_have_value(FORSTE)
    expect(side.locator("#kopier")).to_have_text("Kopier søknadsutkast")
    expect(side.locator("#kopier-status")).to_have_text("")


# --- Rettelser etter gjennomgangen i steg 4 (R1–R7, T1–T2) -------------------------------

SEKS_KRAVFELT = {
    "id",
    "tekst",
    "kravtype",
    "status",
    "kildehenvisning",
    "kildehenvisning_ubekreftet",
}
SETT_UBEKREFTET = "async () => (await import('/js/state.js')).settBekreftet(false)"


def test_r1_melding_etter_nytt_utkast_selv_om_analyse_har_feilet(side, testserver):
    """R1: «Nytt søknadsutkast er laget.» vises også etter en mislykket analyse. Et nytt
    utkast fjerner dessuten varselboksen i seksjon 1 (T2)."""
    forste_analyse(side, testserver)
    testserver.kilde.feil = KIFeil("tjenestefeil")
    side.get_by_role("button", name="Analyser på nytt").click()
    expect(side.locator("#varsel")).to_be_visible()
    testserver.kilde.feil = None
    knapp(side).click()
    expect(side.locator("#statuslinje-utkast")).to_have_text(LAGET)
    expect(side.locator("#varsel")).to_be_hidden()
    expect(side.locator("#statuslinje")).to_have_text("")
    assert tilstand(side)["siste_analyse_feilet"] is True
    assert len(utkastkall(testserver)) == 1


def test_r3_dobbeltklikk_aapner_dialogen_uten_aa_velge(side, testserver):
    forste_analyse(side, testserver)
    rediger(side)
    knapp(side).dblclick()
    expect(dialog(side)).to_be_visible()
    expect(side.get_by_role("button", name="Behold mitt utkast")).to_be_focused()
    side.keyboard.press("Escape")
    expect(dialog(side)).not_to_be_visible()
    expect(knapp(side)).to_be_focused()
    assert utkastkall(testserver) == []


def test_r3_gjentatt_enter_velger_ingenting(side, testserver):
    forste_analyse(side, testserver)
    tekst = rediger(side)
    knapp(side).focus()
    side.keyboard.down("Enter")
    expect(dialog(side)).to_be_visible()
    behold = side.get_by_role("button", name="Behold mitt utkast")
    expect(behold).to_be_focused()
    # Tasten holdes inne: de neste `keydown` har `repeat: true`.
    side.keyboard.down("Enter")
    side.keyboard.down("Enter")
    side.keyboard.up("Enter")
    expect(dialog(side)).to_be_visible()
    expect(behold).to_be_focused()
    # Et nytt, vanlig Enter på «Behold» virker.
    side.keyboard.press("Enter")
    expect(dialog(side)).not_to_be_visible()
    expect(knapp(side)).to_be_focused()
    expect(felt(side)).to_have_value(tekst)
    assert utkastkall(testserver) == []


def test_r3_dra_og_slipp_utenfor_lukker_ikke(side, testserver):
    forste_analyse(side, testserver)
    tekst = rediger(side)
    knapp(side).click()
    boks = side.locator("#erstatt-tekst").bounding_box()
    side.mouse.move(boks["x"] + 5, boks["y"] + 5)
    side.mouse.down()
    side.mouse.move(5, 5)
    side.mouse.up()
    expect(dialog(side)).to_be_visible()
    expect(side.get_by_role("button", name="Behold mitt utkast")).to_be_focused()
    # Et vanlig klikk utenfor betyr «Behold».
    side.mouse.click(5, 5)
    expect(dialog(side)).not_to_be_visible()
    expect(knapp(side)).to_be_focused()
    expect(felt(side)).to_have_value(tekst)
    assert utkastkall(testserver) == []


def test_r4_ugyldig_kravanalyse_laaser_ikke_appen(side, testserver):
    side.goto(testserver.opphav + "/")
    side.route(
        "**/api/analyse",
        lambda route: route.fulfill(
            status=200,
            content_type="application/json",
            body='{"krav": [null], "forslag": [], "soknadsutkast": "Tekst"}',
        ),
    )
    side.get_by_label("CV-tekst").fill(CV)
    side.get_by_label("Annonsetekst").fill(ANNONSE)
    side.get_by_label("Jeg har lest informasjonen").check()
    side.get_by_role("button", name="Analyser").click()
    expect(side.locator("#varsel")).to_be_visible()
    expect(side.locator("#seksjon4")).to_be_hidden()
    t = tilstand(side)
    assert t["pagaende"] is None
    assert t["analyse"] is None
    expect(side.get_by_role("button", name="Analyser")).to_be_enabled()


def test_r4_erstatt_uten_grunnlag_gir_ingen_kall_og_ingen_laas(side, testserver):
    """Bekreftelsen fjernes mens dialogen er åpen: «Erstatt» gir ingen kall, ingen lås,
    og fokus havner på bekreftelsen fordi knappen er deaktivert."""
    forste_analyse(side, testserver)
    rediger(side)
    knapp(side).click()
    expect(dialog(side)).to_be_visible()
    side.evaluate(SETT_UBEKREFTET)
    side.get_by_role("button", name="Erstatt").click()
    expect(dialog(side)).not_to_be_visible()
    expect(side.get_by_label("Jeg har lest informasjonen")).to_be_focused()
    assert tilstand(side)["pagaende"] is None
    assert utkastkall(testserver) == []
    side.get_by_label("Jeg har lest informasjonen").check()
    expect(knapp(side)).to_be_enabled()


def test_r5_feltfeil_staar_etter_nytt_utkast(side, testserver):
    forste_analyse(side, testserver)
    maks = tilstand(side)["grenser"]["maks"]
    side.get_by_label("CV-tekst").fill("x" * (maks + 1))
    side.get_by_role("button", name="Analyser på nytt").click()
    cv_feil = side.locator("#cv-feil")
    expect(cv_feil).to_be_visible()
    knapp(side).click()
    expect(side.locator("#statuslinje-utkast")).to_have_text(LAGET)
    expect(cv_feil).to_be_visible()
    expect(side.get_by_label("CV-tekst")).to_have_attribute("aria-invalid", "true")


def test_t1_bare_de_seks_kravfeltene_sendes(side, testserver):
    merke = "T1-GJENKJENNELIG-VERDI-7F3A"

    def legg_til_felt(route):
        svar = route.fetch()
        data = svar.json()
        data["krav"][0]["testfelt_t1"] = merke
        route.fulfill(response=svar, json=data)

    side.route("**/api/analyse", legg_til_felt)
    forste_analyse(side, testserver)
    # Feltet kommer inn i tilstanden, så testen viser at `startUtkast` fjerner det.
    assert tilstand(side)["analyse"]["krav"][0]["testfelt_t1"] == merke
    sendt = []

    def fang(route):
        sendt.append(route.request.post_data)
        route.continue_()

    side.route("**/api/soknadsutkast", fang)
    knapp(side).click()
    expect(side.locator("#statuslinje-utkast")).to_have_text(LAGET)
    assert len(sendt) == 1
    assert "testfelt_t1" not in sendt[0]
    assert merke not in sendt[0]
    kropp = json.loads(sendt[0])
    assert kropp["krav"]
    assert all(set(k) == SEKS_KRAVFELT for k in kropp["krav"])
    assert len(utkastkall(testserver)) == 1


def test_t2_generer_er_laast_mens_analysen_pagar(side, testserver):
    forste_analyse(side, testserver)
    testserver.kilde.vent = threading.Event()
    try:
        side.get_by_role("button", name="Analyser på nytt").click()
        expect(side.locator("#statuslinje")).to_have_text(
            "Analyserer CV-teksten mot stillingsannonsen. Dette kan ta opptil ett minutt."
        )
        expect(side.locator("#generer")).to_be_disabled()
        expect(side.locator("#statuslinje-utkast")).to_have_text("")
        expect(side.locator("#spinner-utkast")).to_be_hidden()
    finally:
        testserver.kilde.vent.set()
    expect(side.locator("#statuslinje")).to_have_text(OPPDATERT)
    expect(knapp(side)).to_be_enabled()
    assert utkastkall(testserver) == []


def test_t2_lukk_i_e2_gir_fokus_til_bekreftelsen_naar_knappen_er_deaktivert(side, testserver):
    forste_analyse(side, testserver)
    testserver.kilde.feil = KIFeil("ugyldig_nokkel")
    knapp(side).click()
    expect(side.locator("#lukk-varsel-utkast")).to_be_visible()
    side.get_by_label("Jeg har lest informasjonen").uncheck()
    side.locator("#lukk-varsel-utkast").click()
    expect(side.locator("#varsel-utkast")).to_be_hidden()
    expect(side.get_by_label("Jeg har lest informasjonen")).to_be_focused()


def test_t2_ekstra_linjeskift_regnes_som_redigert(side, testserver):
    forste_analyse(side, testserver)
    rediger(side, FORSTE + "\n")
    knapp(side).click()
    expect(dialog(side)).to_be_visible()
    side.keyboard.press("Escape")
    assert utkastkall(testserver) == []


def test_t2_rulleposisjonen_staar_ved_suksess(side, testserver):
    forste_analyse(side, testserver)
    knapp(side).scroll_into_view_if_needed()
    for_ = side.evaluate("window.scrollY")
    knapp(side).click()
    expect(side.locator("#statuslinje-utkast")).to_have_text(LAGET)
    expect(knapp(side)).to_be_focused()
    assert side.evaluate("window.scrollY") == for_
