"""Seksjon 1: innliming, lengdekontroll og bekreftelse (Story 1.3, S0 og S0a).

Bruker testserveren med mock-port og nettverksvernet fra `conftest.py`.
"""

import re

import pytest
from mockkilde import les_mockdata
from playwright.sync_api import expect

pytestmark = pytest.mark.browser

CV = les_mockdata("fiktiv_cv.txt")
ANNONSE = les_mockdata("fiktiv_annonse.txt")
HENT_TILSTAND = "async () => (await import('/js/state.js')).hentTilstand()"
PERSONVERN = (
    "Før du analyserer: CV-teksten og annonseteksten sendes til en ekstern AI-tjeneste for å "
    "lage analysen. Fjern unødvendige personopplysninger, som telefonnummer, e-postadresse og "
    "adresse, før du limer inn. Appen lagrer ikke teksten – alt forsvinner når du lukker eller "
    "laster inn siden på nytt."
)
HJELP = "Lim inn begge tekstene og bekreft informasjonen for å starte analysen."


TOPPTEKST = (
    "Se hvordan CV-en din møter kravene i en stillingsannonse, og få forslag og et "
    "søknadsutkast basert på det som faktisk står i CV-en."
)


def apne(side, testserver):
    forespurte = []
    side.on("request", lambda r: forespurte.append(r.url))
    side.goto(testserver.opphav + "/")
    expect(side.locator("#personvern")).to_be_visible()  # status er hentet
    return forespurte


def analysekall(forespurte):
    """HTTP-forespørsler fra nettleseren til `/api/analyse` (R3)."""
    return [u for u in forespurte if u.split("?")[0].endswith("/api/analyse")]


def knapp_analyser(side):
    # Nøyaktig navn, så «Analyser på nytt» ikke matcher (F16).
    return side.get_by_role("button", name="Analyser", exact=True)


def test_s0_forste_besok(side, testserver):
    forespurte = apne(side, testserver)

    expect(side.get_by_role("heading", level=1)).to_have_text("AI CV-assistent")
    expect(side.locator("#topptekst")).to_have_text(TOPPTEKST)
    expect(side.get_by_role("heading", name="1 Lim inn tekst")).to_be_visible()
    cv, annonse = side.get_by_label("CV-tekst"), side.get_by_label("Annonsetekst")
    expect(cv).to_have_attribute("placeholder", "Lim inn teksten fra CV-en din her.")
    expect(annonse).to_have_attribute(
        "placeholder",
        "Lim inn teksten fra stillingsannonsen her. Den kan være på norsk eller engelsk.",
    )
    expect(cv).to_have_attribute("autocomplete", "off")
    expect(annonse).to_have_attribute("autocomplete", "off")
    expect(side.locator("#cv-teller")).to_have_text("0 / 15 000 tegn")
    expect(side.locator("#annonse-teller")).to_have_text("0 / 15 000 tegn")
    expect(cv).to_have_attribute("aria-describedby", "cv-feil cv-teller")
    expect(annonse).to_have_attribute("aria-describedby", "annonse-feil annonse-teller")

    expect(side.locator("#personvern p")).to_have_text(PERSONVERN)
    avkrysning = side.get_by_label("Jeg har lest informasjonen")
    expect(avkrysning).not_to_be_checked()
    expect(avkrysning).to_have_accessible_description(PERSONVERN)
    knapp = knapp_analyser(side)
    expect(knapp).to_have_text("Analyser")
    expect(knapp).to_be_disabled()
    expect(side.locator("#analyser-hjelp")).to_have_text(HJELP)
    expect(side.locator("#analyser-hjelp")).to_be_visible()
    expect(knapp).to_have_accessible_description(HJELP)
    expect(side.locator("#seksjon2")).to_be_hidden()

    # Designtokens som CSS-variabler (UX-DR1).
    primar = side.evaluate(
        "getComputedStyle(document.documentElement).getPropertyValue('--farge-primary')"
    )
    assert primar.strip() == "#1D4ED8"

    # Ingen eksterne ressurser: alt hentes fra testserverens opphav.
    assert forespurte and all(u.startswith(testserver.opphav + "/") for u in forespurte)
    assert "samtykke" not in side.content().lower()


def test_knappen_krever_tekst_og_bekreftelse(side, testserver):
    forespurte = apne(side, testserver)
    knapp = knapp_analyser(side)
    avkrysning = side.get_by_label("Jeg har lest informasjonen")

    avkrysning.check()
    expect(knapp).to_be_disabled()  # tomme felt
    side.get_by_label("CV-tekst").fill("  \n")  # bare trimmingstegn regnes som tomt
    side.get_by_label("Annonsetekst").fill(ANNONSE)
    expect(knapp).to_be_disabled()
    side.get_by_label("CV-tekst").fill(CV)
    expect(knapp).to_be_enabled()
    expect(side.locator("#analyser-hjelp")).to_be_hidden()
    # Skjult hjelpetekst er ikke knyttet til den aktive knappen (R6).
    expect(knapp).not_to_have_attribute("aria-describedby", re.compile(".*"))

    avkrysning.uncheck()
    expect(knapp).to_be_disabled()
    expect(side.locator("#analyser-hjelp")).to_be_visible()
    tilstand = side.evaluate(HENT_TILSTAND)
    assert tilstand["bekreftet"] is False

    # Et klikk på deaktivert knapp, eller et direkte kall, sender ingenting og gir ingen feil.
    knapp.click(force=True)
    resultat = side.evaluate("async () => (await import('/js/state.js')).startAnalyse()")
    assert resultat is None
    assert side.evaluate(HENT_TILSTAND)["feil"] is None
    assert analysekall(forespurte) == []
    assert testserver.kilde.kall == []


def test_tegnteller_teller_kodepunkter_og_blir_rod_over_maks(side, testserver):
    apne(side, testserver)
    cv = side.get_by_label("CV-tekst")
    cv.fill("  \U0001f600" * 3 + "\n")
    # «😀␣␣😀␣␣😀» etter trimming: 3 emoji (ett kodepunkt hver) + 4 innebygde mellomrom.
    expect(side.locator("#cv-teller")).to_have_text("7 / 15 000 tegn")
    teller = side.locator("#cv-teller")
    expect(teller).not_to_have_class(re.compile(r"\bover\b"))
    cv.fill("x" * 15_000)
    expect(teller).to_have_text("15 000 / 15 000 tegn")
    expect(teller).not_to_have_class(re.compile(r"\bover\b"))  # nøyaktig maks er ikke rød
    cv.fill("x" * 15_001)
    expect(teller).to_have_text("15 001 / 15 000 tegn")
    expect(teller).to_have_class(re.compile(r"\bover\b"))
    # Ingen lengdekontroll mens brukeren skriver.
    expect(side.locator("#cv-feil")).to_be_hidden()
    expect(cv).not_to_have_attribute("aria-invalid", "true")


def test_s0a_begge_feil_uten_kall(side, testserver):
    forespurte = apne(side, testserver)
    cv, annonse = side.get_by_label("CV-tekst"), side.get_by_label("Annonsetekst")
    cv.fill("  " + "a" * 299 + "\n")
    annonse.fill("b" * 15_001)
    side.get_by_label("Jeg har lest informasjonen").check()
    knapp_analyser(side).click()

    expect(side.locator("#cv-feil")).to_have_text(
        "CV-teksten er for kort til å analysere. Den må ha minst 300 tegn (nå 299). "
        "Ingenting er sendt."
    )
    expect(side.locator("#annonse-feil")).to_have_text(
        "Annonseteksten er for lang. Kort den ned med 1 tegn (maks 15 000). Ingenting er sendt."
    )
    expect(cv).to_have_attribute("aria-invalid", "true")
    expect(annonse).to_have_attribute("aria-invalid", "true")
    expect(cv).to_be_focused()
    # R3: verken HTTP-forespørsel til /api/analyse eller kall til KI-porten.
    assert analysekall(forespurte) == []
    assert testserver.kilde.kall == []

    # Meldingen forsvinner når feltet endres; den andre står.
    cv.press("End")
    cv.type("a")
    expect(side.locator("#cv-feil")).to_be_hidden()
    expect(cv).not_to_have_attribute("aria-invalid", "true")
    expect(side.locator("#annonse-feil")).to_be_visible()

    # Etter at begge feltene er rettet, går nøyaktig ett kall. «End» står etter det
    # avsluttende linjeskiftet, så CV-teksten er nå a×299 + LF + a = 301 tegn (gyldig).
    annonse.fill("b" * 15_000)
    knapp_analyser(side).click()
    expect(side.locator("#seksjon2")).to_be_visible()
    assert len(analysekall(forespurte)) == 1
    assert testserver.kilde.kall == [
        {"cv": "a" * 299 + "\na", "annonse": "b" * 15_000, "med_utkast": True}
    ]


def test_s0a_fokus_til_annonse_naar_bare_den_har_feil(side, testserver):
    forespurte = apne(side, testserver)
    side.get_by_label("CV-tekst").fill("\U0001f600" * 300)  # 300 kodepunkter er nok
    annonse = side.get_by_label("Annonsetekst")
    annonse.fill("　" + "b" * 199 + "﻿")
    side.get_by_label("Jeg har lest informasjonen").check()
    side.get_by_role("button", name="Analyser").click()
    expect(side.locator("#annonse-feil")).to_have_text(
        "Annonseteksten er for kort til å analysere. Den må ha minst 200 tegn (nå 199). "
        "Ingenting er sendt."
    )
    expect(side.locator("#cv-feil")).to_be_hidden()
    expect(annonse).to_be_focused()
    assert analysekall(forespurte) == []
    assert testserver.kilde.kall == []

    # Annonseteksten på nøyaktig 200 tegn (etter trimming) går gjennom.
    annonse.fill(chr(0x3000) + "b" * 200 + chr(0xFEFF))
    knapp_analyser(side).click()
    expect(side.locator("#seksjon2")).to_be_visible()
    assert len(analysekall(forespurte)) == 1
    assert testserver.kilde.kall[0]["annonse"] == "b" * 200


def test_enter_gir_linjeskift_og_starter_ikke_analyse(side, testserver):
    apne(side, testserver)
    side.get_by_label("CV-tekst").fill(CV)
    annonse = side.get_by_label("Annonsetekst")
    annonse.fill(ANNONSE)
    side.get_by_label("Jeg har lest informasjonen").check()
    annonse.press("End")
    annonse.press("Enter")
    expect(annonse).to_have_value(ANNONSE + "\n")
    side.wait_for_timeout(200)
    assert testserver.kilde.kall == []


def test_fjernet_bekreftelse_lar_resultatene_sta(side, testserver):
    apne(side, testserver)
    side.get_by_label("CV-tekst").fill(CV)
    side.get_by_label("Annonsetekst").fill(ANNONSE)
    avkrysning = side.get_by_label("Jeg har lest informasjonen")
    avkrysning.check()
    side.get_by_role("button", name="Analyser").click()
    expect(side.locator("#seksjon2")).to_be_visible()

    knapp = side.get_by_role("button", name="Analyser på nytt")
    expect(knapp).to_be_enabled()
    avkrysning.uncheck()
    expect(knapp).to_be_disabled()
    expect(side.locator("#seksjon2")).to_be_visible()
    expect(side.locator("#kravgrupper tbody tr").first).to_be_visible()
    assert len(testserver.kilde.kall) == 1


def test_422_fra_serveren_vises_som_feltfeil(side, testserver):
    """Serverens kontroll er sikringen: et 422-svar vises som S0a i riktig felt."""
    apne(side, testserver)
    side.route(
        testserver.opphav + "/api/analyse",
        lambda route: route.fulfill(
            status=422,
            content_type="application/json",
            body='{"feil":[{"type":"for_kort","felt":"annonse","grense":200,"lengde":150}]}',
        ),
    )
    side.get_by_label("CV-tekst").fill(CV)
    annonse = side.get_by_label("Annonsetekst")
    annonse.fill(ANNONSE)
    side.get_by_label("Jeg har lest informasjonen").check()
    side.get_by_role("button", name="Analyser").click()
    expect(side.locator("#annonse-feil")).to_have_text(
        "Annonseteksten er for kort til å analysere. Den må ha minst 200 tegn (nå 150). "
        "Ingenting er sendt."
    )
    expect(annonse).to_be_focused()


def test_ny_innlasting_nullstiller_bekreftelse_og_felt(side, testserver):
    """R4: alt er borte etter ny innlasting (AD-2, FR-20, EXPERIENCE «Omlasting»)."""
    apne(side, testserver)
    side.get_by_label("CV-tekst").fill(CV)
    side.get_by_label("Annonsetekst").fill(ANNONSE)
    side.get_by_label("Jeg har lest informasjonen").check()
    expect(knapp_analyser(side)).to_be_enabled()

    side.reload()
    expect(side.locator("#personvern")).to_be_visible()
    expect(side.get_by_label("Jeg har lest informasjonen")).not_to_be_checked()
    expect(side.get_by_label("CV-tekst")).to_have_value("")
    expect(side.get_by_label("Annonsetekst")).to_have_value("")
    expect(knapp_analyser(side)).to_be_disabled()
    tilstand = side.evaluate(HENT_TILSTAND)
    assert tilstand["bekreftet"] is False
    assert tilstand["felter"] == {"cv": "", "annonse": ""}


# Fyller feltene og avkrysningen idet de dukker opp, før modulen kjører, slik nettleseren
# eller en utvidelse kan gjøre uten `input`-hendelse.
FORHANDSUTFYLL = """
new MutationObserver((_, observator) => {
  const cv = document.getElementById('cv');
  const boks = document.getElementById('bekreftet');
  if (cv && boks) {
    cv.value = 'forhåndsutfylt';
    boks.checked = true;
    observator.disconnect();
  }
}).observe(document, { childList: true, subtree: true });
"""


def test_forhandsutfylte_felt_leses_inn_men_bekreftelsen_gjenopprettes_ikke(side, testserver):
    """R8: feltverdien leses inn ved oppstart; bekreftelsen gjenopprettes aldri (AD-2)."""
    side.add_init_script(FORHANDSUTFYLL)
    apne(side, testserver)
    expect(side.locator("#cv-teller")).to_have_text("14 / 15 000 tegn")
    expect(side.get_by_label("Jeg har lest informasjonen")).not_to_be_checked()
    tilstand = side.evaluate(HENT_TILSTAND)
    assert tilstand["felter"]["cv"] == "forhåndsutfylt"
    assert tilstand["bekreftet"] is False


@pytest.mark.parametrize(("bredde", "under_hverandre"), [(1280, False), (1000, True)])
def test_feltene_legges_under_hverandre_under_1024_px(side, testserver, bredde, under_hverandre):
    """UX-DR35."""
    side.set_viewport_size({"width": bredde, "height": 900})
    apne(side, testserver)
    cv = side.get_by_label("CV-tekst").bounding_box()
    annonse = side.get_by_label("Annonsetekst").bounding_box()
    if under_hverandre:
        assert annonse["y"] >= cv["y"] + cv["height"]
    else:
        assert annonse["y"] == cv["y"]
        assert annonse["x"] > cv["x"] + cv["width"]
