"""Nedgradert krav i nettleseren (FR-6, UX-DR13, Story 1.4).

Mock-porten gir et råsvar der ett `dekket`-krav har et oppdiktet sitat og ett
mangler sitat. Siden skal vise «Ikke oppgitt» og den faste advarselen, og den
ugyldige teksten skal aldri finnes på siden.
"""

import json

import pytest
from mockkilde import lag_rasvar, les_mockdata
from playwright.sync_api import expect

pytestmark = pytest.mark.browser

CV = les_mockdata("fiktiv_cv.txt")
ANNONSE = les_mockdata("fiktiv_annonse.txt")
OPPDIKTET = "OPPDIKTET-SITAT-9c2d Sertifisert revisor"
ADVARSEL = "⚠ Kildehenvisningen kunne ikke bekreftes i CV-teksten, så kravet vises ikke som dekket."


def test_nedgradert_krav_viser_advarsel_og_aldri_den_ugyldige_teksten(side, testserver):
    data = json.loads(les_mockdata("analysesvar_med_utkast.json"))
    bekreftet = data["krav"][0]["kildehenvisning"]
    data["krav"][1]["kildehenvisning"] = OPPDIKTET
    data["krav"][4]["kildehenvisning"] = None
    testserver.kilde.rasvar = lag_rasvar(json.dumps(data, ensure_ascii=False))

    side.goto(testserver.opphav + "/")
    side.get_by_label("CV-tekst").fill(CV)
    side.get_by_label("Annonsetekst").fill(ANNONSE)
    side.get_by_label("Jeg har lest informasjonen").check()
    side.get_by_role("button", name="Analyser", exact=True).click()

    # Rader i visningsrekkefølge: skal-krav K1–K3, deretter ønskede K4–K5.
    krav = side.locator("#kravgrupper tbody tr")
    expect(krav).to_have_count(5)
    # K1: bekreftet sitat vises slik KI-en skrev det, i «».
    expect(krav.nth(0).locator(".status-badge")).to_have_text("✓ Dekket")
    expect(krav.nth(0).locator(".sitat")).to_have_text(f"«{bekreftet}»")
    # K2 (oppdiktet) og K5 (uten sitat): nedgradert med fast advarsel i kildekolonnen.
    for i in (1, 4):
        expect(krav.nth(i).locator(".status-badge")).to_have_text("? Ikke oppgitt")
        expect(krav.nth(i).locator("td.kilde")).to_have_text(ADVARSEL)
        expect(krav.nth(i).locator(".sitat")).to_have_count(0)
    # K3 er ikke oppgitt i råsvaret: «–», ingen advarsel.
    expect(krav.nth(2).locator("td.kilde")).to_have_text("–")

    assert "OPPDIKTET-SITAT-9c2d" not in side.content()
    tilstand = side.evaluate("async () => (await import('/js/state.js')).hentTilstand()")
    assert tilstand["analyse"]["antall_nedgradert"] == 2
    assert "OPPDIKTET-SITAT-9c2d" not in json.dumps(tilstand, ensure_ascii=False)
