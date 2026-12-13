"""Varselboksen ved analysefeil (Story 1.7: UX-tilstand E1 og midlertidig E2).

Porten styres per test (`feil`, `vent`). Ingen kontakt og ugyldig JSON lages med
en rute på siden. Ingen ekte KI-kall; mock-porten svarer alltid lokalt.
"""

import json
import logging
import threading

import pytest
from mockkilde import lag_rasvar, les_mockdata
from playwright.sync_api import expect

from app.core.feil import KIFeil

pytestmark = pytest.mark.browser

CV = les_mockdata("fiktiv_cv.txt")
ANNONSE = les_mockdata("fiktiv_annonse.txt")
HENT_TILSTAND = "async () => (await import('/js/state.js')).hentTilstand()"
BEHOLDT = "Teksten din og eventuelle tidligere resultater er beholdt."
FET = "Analysen ble ikke fullført."
MELDINGER = {
    "tidsavbrudd": "AI-tjenesten svarte ikke innen ett minutt.",
    "nettverksfeil": "Appen fikk ikke kontakt med AI-tjenesten. "
    "Sjekk nettforbindelsen og prøv igjen.",
    "kvote": "AI-tjenesten avviste forespørselen fordi en bruks- eller kostnadsgrense er nådd. "
    "Prøv igjen senere.",
    "ufullstendig_svar": "Svaret fra AI-tjenesten var ufullstendig og kan ikke vises.",
    "tjenestefeil": "AI-tjenesten svarte med en feil eller er overbelastet akkurat nå. "
    "Vent litt og prøv igjen.",
    "intern_feil": "Det oppstod en feil i appen. Kommer feilen tilbake, start appen på nytt "
    "slik README beskriver.",
    "server_utilgjengelig": "Nettleseren fikk ikke kontakt med appen. Sjekk at appen fortsatt "
    "kjører i terminalen, og prøv igjen.",
}
E2_FET = "AI-tjenesten godtok ikke API-nøkkelen."
E2_RESTEN = (
    "Sjekk nøkkelen i .env-fila (se README). Du kan også gå til demomodus og se lagrede svar "
    "for fiktive eksempler – teksten du har limt inn og eventuelle resultater blir da ikke "
    "tatt med."
)


def forventet(type_: str) -> str:
    return f"{FET} {MELDINGER[type_]} {BEHOLDT}"


def tilstand(side):
    return side.evaluate(HENT_TILSTAND)


def forste_analyse(side, testserver):
    """Vellykket første analyse, så det finnes resultater og et utkast å beholde."""
    side.goto(testserver.opphav + "/")
    side.get_by_label("CV-tekst").fill(CV)
    side.get_by_label("Annonsetekst").fill(ANNONSE)
    side.get_by_label("Jeg har lest informasjonen").check()
    side.get_by_role("button", name="Analyser").click()
    expect(side.locator("#statuslinje")).to_have_text("Analysen er ferdig.")
    return tilstand(side)


def feilende_analyse(side, testserver, feiltype: str):
    testserver.kilde.feil = KIFeil(feiltype)
    side.locator("#analyser").click()
    expect(side.locator("#varsel")).to_be_visible()


def tving_klikk(side, selektor: str) -> None:
    """Sender et klikk til lytteren selv om knappen er deaktivert eller skjult.

    Chromium sender ikke `click` til en deaktivert knapp (heller ikke via
    `dispatch_event`), så `disabled` slås av bare under klikket og settes tilbake.
    Da er det vakten i `startAnalyse` som prøves, ikke bare `disabled`. CSS-selektor
    brukes fordi rollelokatorer ikke finner skjulte elementer.
    """
    side.locator(selektor).evaluate(
        "k => { const d = k.disabled; k.disabled = false; k.click(); k.disabled = d; }"
    )


def antall_foresporsler(side):
    teller = []
    side.on("request", lambda r: teller.append(1) if r.url.endswith("/api/analyse") else None)
    return teller


@pytest.mark.parametrize("feiltype", [t for t in MELDINGER if t != "server_utilgjengelig"])
def test_e1_hver_feiltype_beholder_tekst_og_resultater(side, testserver, feiltype):
    for_ = forste_analyse(side, testserver)
    rader = side.locator("#kravgrupper tbody tr").all_inner_texts()
    feilende_analyse(side, testserver, feiltype)

    varsel = side.locator("#varsel")
    expect(varsel).to_have_attribute("role", "alert")
    expect(varsel).to_be_focused()
    expect(varsel.locator("#varsel-melding")).to_have_text(forventet(feiltype))
    expect(varsel.locator("strong")).to_have_text(FET)
    expect(side.get_by_role("button", name="Prøv igjen")).to_be_visible()
    expect(side.get_by_role("button", name="Lukk")).to_be_visible()
    # «Gå til demomodus» bare ved E2 (P1, Story 3.6).
    expect(side.locator("#varsel button:visible")).to_have_text(["Prøv igjen", "Lukk"])

    # Felt, resultater og utkast er uendret; et ufullstendig svar vises aldri.
    etter = tilstand(side)
    for nokkel in ("felter", "bekreftet", "analysert_input", "analyse", "utkast"):
        assert etter[nokkel] == for_[nokkel], nokkel
    expect(side.get_by_label("CV-tekst")).to_have_value(CV)
    expect(side.get_by_label("Annonsetekst")).to_have_value(ANNONSE)
    assert side.locator("#kravgrupper tbody tr").all_inner_texts() == rader
    expect(side.locator("#statuslinje")).to_have_text("")
    assert len(testserver.kilde.kall) == 2  # ingen automatiske nye forsøk


def test_e2_ugyldig_nokkel_har_ga_til_demomodus_og_lukk(side, testserver):
    for_ = forste_analyse(side, testserver)
    feilende_analyse(side, testserver, "ugyldig_nokkel")
    melding = side.locator("#varsel-melding")
    expect(melding).to_have_text(f"{E2_FET} {E2_RESTEN}")
    expect(melding.locator("strong")).to_have_text(E2_FET)
    # CSS-lokator: en rollelokator finner ikke skjulte elementer og ville alltid bestå.
    expect(side.locator("#prov-igjen")).to_have_count(1)
    expect(side.locator("#prov-igjen")).to_be_hidden()
    expect(side.get_by_role("button", name="Lukk")).to_be_visible()
    # Story 3.6: «Gå til demomodus» før «Lukk», og «Prøv igjen» er skjult (EXPERIENCE.md).
    expect(side.locator("#varsel button:visible")).to_have_text(["Gå til demomodus", "Lukk"])
    # Ingen bytte uten at knappen trykkes (FR-18).
    etter = tilstand(side)
    assert etter["modus"] == "vanlig"
    assert etter["analyse"] == for_["analyse"] and etter["utkast"] == for_["utkast"]


@pytest.mark.parametrize(
    ("rute", "type_"),
    [
        (lambda r: r.abort(), "server_utilgjengelig"),
        (lambda r: r.fulfill(status=200, body="ikke json"), "server_utilgjengelig"),
        (
            lambda r: r.fulfill(
                status=500,
                content_type="application/json",
                body=json.dumps(
                    {"feil": [{"type": "noe_nytt", "felt": None, "grense": None, "lengde": None}]}
                ),
            ),
            "intern_feil",
        ),
        (
            lambda r: r.fulfill(
                status=400,
                content_type="application/json",
                body=json.dumps(
                    {
                        "feil": [
                            {"type": "ugyldig_foresporsel", "felt": None, "grense": None}
                            | {"lengde": None}
                        ]
                    }
                ),
            ),
            "intern_feil",
        ),
    ],
    ids=["ingen-kontakt", "ugyldig-json", "ukjent-type", "ugyldig-foresporsel"],
)
def test_kontaktfeil_og_ukjente_typer(side, testserver, rute, type_):
    forste_analyse(side, testserver)
    side.route("**/api/analyse", rute)
    side.locator("#analyser").click()
    expect(side.locator("#varsel-melding")).to_have_text(forventet(type_))


def test_frontendfristen_gir_tidsavbrudd(side, testserver):
    forste_analyse(side, testserver)
    side.evaluate("async () => (await import('/js/api.js')).settFristMs(300)")
    testserver.kilde.vent = threading.Event()  # porten svarer ikke; fixturen frigjør
    side.locator("#analyser").click()
    expect(side.locator("#varsel-melding")).to_have_text(forventet("tidsavbrudd"))


def test_prov_igjen_sender_feltene_slik_de_er_naa(side, testserver):
    forste_analyse(side, testserver)
    feilende_analyse(side, testserver, "tjenestefeil")
    testserver.kilde.feil = None
    ny_annonse = ANNONSE + "\nTillegg skrevet etter feilen."
    side.get_by_label("Annonsetekst").fill(ny_annonse)
    expect(side.locator("#varsel")).to_be_visible()  # endring i felt er ingen ny handling
    side.get_by_role("button", name="Prøv igjen").click()
    expect(side.locator("#varsel")).to_be_hidden()
    expect(side.locator("#statuslinje")).to_have_text(
        "Analysen er oppdatert. Søknadsutkastet ditt er beholdt."
    )
    assert len(testserver.kilde.kall) == 3
    assert testserver.kilde.kall[-1]["annonse"] == ny_annonse.strip()
    expect(side.locator("#analyser")).to_be_focused()


def test_prov_igjen_med_lengdefeil_gir_s0a_uten_kall(side, testserver):
    forste_analyse(side, testserver)
    feilende_analyse(side, testserver, "tjenestefeil")
    foresporsler = antall_foresporsler(side)
    side.get_by_label("CV-tekst").fill("For kort CV-tekst.")
    side.get_by_role("button", name="Prøv igjen").click()
    expect(side.locator("#cv-feil")).to_be_visible()
    expect(side.get_by_label("CV-tekst")).to_be_focused()
    expect(side.locator("#varsel")).to_be_hidden()
    assert foresporsler == [] and len(testserver.kilde.kall) == 2


def test_prov_igjen_uten_bekreftelse_gir_ingen_kall(side, testserver):
    forste_analyse(side, testserver)
    feilende_analyse(side, testserver, "tjenestefeil")
    foresporsler = antall_foresporsler(side)
    side.get_by_label("Jeg har lest informasjonen").uncheck()
    prov = side.get_by_role("button", name="Prøv igjen")
    expect(prov).to_be_disabled()
    expect(side.locator("#analyser-hjelp")).to_be_visible()
    tving_klikk(side, "#prov-igjen")  # vakten i `startAnalyse` prøves
    expect(side.locator("#varsel")).to_be_visible()
    # Kontroll: samme klikk med bekreftelsen gitt gir nøyaktig ett kall. Det viser at
    # klikket når lytteren, og tellingen skjer først når kontrollkallet er ferdig.
    side.get_by_label("Jeg har lest informasjonen").check()
    testserver.kilde.feil = None
    tving_klikk(side, "#prov-igjen")
    expect(side.locator("#statuslinje")).to_have_text(
        "Analysen er oppdatert. Søknadsutkastet ditt er beholdt."
    )
    assert len(foresporsler) == 1 and len(testserver.kilde.kall) == 3


def test_gjentatte_klikk_gir_bare_ett_kall(side, testserver):
    forste_analyse(side, testserver)
    feilende_analyse(side, testserver, "tjenestefeil")
    testserver.kilde.feil = None
    testserver.kilde.vent = threading.Event()
    foresporsler = antall_foresporsler(side)
    side.get_by_role("button", name="Prøv igjen").click()
    expect(side.locator("#analyser")).to_have_text("Analyserer …")
    # Mens kallet pågår, er begge knappene deaktivert og «Prøv igjen» skjult. Klikkene
    # tvinges fram til lytterne, så vakten i `startAnalyse` (`pagaende`) prøves.
    for _ in range(3):
        tving_klikk(side, "#analyser")
        tving_klikk(side, "#prov-igjen")
    assert tilstand(side)["pagaende"] == "analyse"
    testserver.kilde.vent.set()
    expect(side.locator("#statuslinje")).to_have_text(
        "Analysen er oppdatert. Søknadsutkastet ditt er beholdt."
    )
    # Tellingen skjer etter at kallet er ferdig, så et sent ekstra kall ville vært med.
    assert len(foresporsler) == 1
    assert len(testserver.kilde.kall) == 3
    # Kontroll: et tvunget klikk når ingenting pågår, gir nøyaktig ett nytt kall.
    tving_klikk(side, "#analyser")
    expect(side.locator("#analyser")).to_have_text("Analyser på nytt")
    assert len(foresporsler) == 2
    assert len(testserver.kilde.kall) == 4


def test_lukk_fjerner_bare_meldingen(side, testserver):
    forste_analyse(side, testserver)
    side.get_by_label("Annonsetekst").fill(ANNONSE + "\nEndret.")
    feilende_analyse(side, testserver, "kvote")
    for_ = tilstand(side)
    side.get_by_role("button", name="Lukk").click()
    expect(side.locator("#varsel")).to_be_hidden()
    expect(side.locator("#analyser")).to_be_focused()
    etter = tilstand(side)
    assert etter["feil"] is None
    for nokkel in ("felter", "bekreftet", "analysert_input", "analyse", "utkast", "modus"):
        assert etter[nokkel] == for_[nokkel], nokkel
    expect(side.get_by_label("Annonsetekst")).to_have_value(ANNONSE + "\nEndret.")
    assert len(testserver.kilde.kall) == 2


def test_lukk_melder_ikke_forrige_analyse_som_ferdig(side, testserver):
    """R1: etter en mislykket analyse og «Lukk» er statuslinjen tom, selv om feltene er
    uendret og forrige analyse fortsatt vises. Resultatene og `analysert_input` står."""
    for_ = forste_analyse(side, testserver)
    feilende_analyse(side, testserver, "tjenestefeil")
    side.get_by_role("button", name="Lukk").click()
    expect(side.locator("#varsel")).to_be_hidden()
    expect(side.locator("#statuslinje")).to_have_text("")
    etter = tilstand(side)
    assert etter["siste_analyse_feilet"] is True
    for nokkel in ("felter", "analysert_input", "analyse", "utkast"):
        assert etter[nokkel] == for_[nokkel], nokkel
    # En vellykket analyse etterpå gir statusmeldingen tilbake.
    testserver.kilde.feil = None
    side.locator("#analyser").click()
    expect(side.locator("#statuslinje")).to_have_text(
        "Analysen er oppdatert. Søknadsutkastet ditt er beholdt."
    )
    assert tilstand(side)["siste_analyse_feilet"] is False


def test_ny_analyse_fjerner_varselboksen(side, testserver):
    forste_analyse(side, testserver)
    feilende_analyse(side, testserver, "kvote")
    testserver.kilde.feil = None
    testserver.kilde.vent = threading.Event()
    side.get_by_role("button", name="Analyser på nytt").click()
    expect(side.locator("#analyser")).to_have_text("Analyserer …")
    expect(side.locator("#varsel")).to_be_hidden()
    testserver.kilde.vent.set()
    expect(side.locator("#statuslinje")).to_have_text(
        "Analysen er oppdatert. Søknadsutkastet ditt er beholdt."
    )
    expect(side.locator("#varsel")).to_be_hidden()


def test_e2_lukk_gir_fokus_til_analyser(side, testserver):
    forste_analyse(side, testserver)
    feilende_analyse(side, testserver, "ugyldig_nokkel")
    expect(side.locator("#varsel")).to_be_focused()
    side.get_by_role("button", name="Lukk").click()
    expect(side.locator("#varsel")).to_be_hidden()
    expect(side.locator("#analyser")).to_be_focused()


def test_ufullstendig_svar_fra_ekte_pipeline_gir_e1(side, testserver):
    """Råsvaret går gjennom den ekte pipelinen (AD-4) og avvises i trinn 2; ingen
    delresultater vises, og forrige analyse står."""
    for_ = forste_analyse(side, testserver)
    rader = side.locator("#kravgrupper tbody tr").all_inner_texts()
    testserver.kilde.rasvar = lag_rasvar("{}")
    side.locator("#analyser").click()
    expect(side.locator("#varsel-melding")).to_have_text(forventet("ufullstendig_svar"))
    assert side.locator("#kravgrupper tbody tr").all_inner_texts() == rader
    etter = tilstand(side)
    for nokkel in ("analysert_input", "analyse", "utkast"):
        assert etter[nokkel] == for_[nokkel], nokkel


def test_varselboksen_kan_brukes_med_tastatur(side, testserver):
    forste_analyse(side, testserver)
    testserver.kilde.feil = KIFeil("nettverksfeil")
    side.locator("#analyser").focus()
    side.keyboard.press("Enter")
    expect(side.locator("#varsel")).to_be_focused()
    side.keyboard.press("Tab")
    expect(side.get_by_role("button", name="Prøv igjen")).to_be_focused()
    side.keyboard.press("Tab")
    expect(side.get_by_role("button", name="Lukk")).to_be_focused()
    side.keyboard.press("Shift+Tab")
    testserver.kilde.feil = None
    side.keyboard.press("Enter")
    expect(side.locator("#varsel")).to_be_hidden()
    expect(side.locator("#statuslinje")).to_have_text(
        "Analysen er oppdatert. Søknadsutkastet ditt er beholdt."
    )


def test_fokus_overstyres_ikke_naar_brukeren_flyttet_det(side, testserver):
    forste_analyse(side, testserver)
    testserver.kilde.feil = KIFeil("tjenestefeil")
    testserver.kilde.vent = threading.Event()
    side.locator("#analyser").click()
    expect(side.locator("#analyser")).to_have_text("Analyserer …")
    side.get_by_label("Jeg har lest informasjonen").focus()
    testserver.kilde.vent.set()
    expect(side.locator("#varsel")).to_be_visible()
    expect(side.get_by_label("Jeg har lest informasjonen")).to_be_focused()


def test_uventet_unntak_i_ekte_uvicorn_gir_e1_og_logges_ikke(side, testserver, capfd, caplog):
    """Uvicorn kjører i testserveren: tracebacken skal ikke nå stderr eller loggene."""
    caplog.set_level(logging.DEBUG)
    kjenning = "KJENNING-UVICORN-5e1a"
    forste_analyse(side, testserver)

    async def kaster(cv, annonse, med_utkast):
        raise RuntimeError(f"{kjenning} {cv[:30]}")

    testserver.kilde.analyser = kaster
    side.locator("#analyser").click()
    expect(side.locator("#varsel-melding")).to_have_text(forventet("intern_feil"))
    # Kontroll: Uvicorns logger skriver faktisk til det som fanges her.
    logging.getLogger("uvicorn.error").warning("KONTROLL-uvicorn-logg")
    ut = capfd.readouterr()
    # Målt: Uvicorns `StreamHandler` er bundet til pytests egen fangstfil (ikke fd 2),
    # men loggpostene når `caplog`. En traceback fra «Exception in ASGI application»
    # går til samme logger og ville dermed vært med i `caplog.text`.
    assert "KONTROLL-uvicorn-logg" in caplog.text
    assert not [r for r in caplog.records if r.exc_info]
    for tekst in (ut.out, ut.err, caplog.text):
        assert kjenning not in tekst
        assert CV[:30] not in tekst
        assert "Traceback" not in tekst
