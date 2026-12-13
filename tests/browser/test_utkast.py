"""Seksjon 4: søknadsutkast som kan redigeres og kopieres (Story 2.2, FR-9, UX-DR15,
UX-DR17, UX-DR28, AD-18).

Utklippstavlen stubbes i siden (`navigator.clipboard.writeText`); ingenting skrives
til systemets utklippstavle. Tiden styres med Playwrights klokke. Ingen ekte KI-kall.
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
HJELP = "Du kan redigere teksten direkte. Kontroller alltid innholdet før du bruker det."
KOPIER = "Kopier søknadsutkast"
KOPIERT = "Kopiert ✓"
FEIL = "Kunne ikke kopiere. Marker teksten og kopier den manuelt."
UTKAST = "Hei,\r\n\r\nJeg søker stillingen.\rMed vennlig hilsen\nEmma"
UTKAST_LF = "Hei,\n\nJeg søker stillingen.\nMed vennlig hilsen\nEmma"

# Erstatter `writeText` i siden. `window.__kopier` styrer utfallet:
# "ok" lykkes, "avvis" gir et avvist løfte, "vent" holder svaret til `__slipp()`.
STUB_UTKLIPP = """() => {
  window.__kopiert = [];
  window.__kopier = "ok";
  Object.defineProperty(navigator, "clipboard", { configurable: true, value: {
    writeText(tekst) {
      window.__kopiert.push(tekst);
      if (window.__kopier === "avvis") return Promise.reject(new Error("nei"));
      if (window.__kopier === "vent") return new Promise((ok) => { window.__slipp = ok; });
      return Promise.resolve();
    },
  }});
}"""
UTEN_UTKLIPP = """() => {
  Object.defineProperty(navigator, "clipboard", { configurable: true, value: undefined });
}"""


def svar(utkast=UTKAST, **endringer) -> str:
    data = json.loads(les_mockdata("analysesvar_med_utkast.json"))
    data["soknadsutkast"] = utkast
    data.update(endringer)
    return json.dumps(data, ensure_ascii=False)


def uten_utkast() -> str:
    data = json.loads(svar())
    del data["soknadsutkast"]
    return json.dumps(data, ensure_ascii=False)


def analyser(side, testserver, rasvar=None):
    testserver.kilde.rasvar = lag_rasvar(rasvar or svar())
    side.goto(testserver.opphav + "/")
    side.evaluate(STUB_UTKLIPP)
    side.get_by_label("CV-tekst").fill(CV)
    side.get_by_label("Annonsetekst").fill(ANNONSE)
    side.get_by_label("Jeg har lest informasjonen").check()
    side.get_by_role("button", name="Analyser").click()
    expect(side.locator("#seksjon4")).to_be_visible()


def stopp_klokken(side):
    """Klokken står stille etter `clock.install()`, slik at bare `run_for` flytter tiden
    for tidtakerne i siden (R2). Uten pause går den videre i sanntid."""
    side.clock.pause_at(side.evaluate("Date.now()") + 1000)


def felt(side):
    return side.get_by_role("textbox", name="Søknadsutkast")


def utkast_i_tilstand(side) -> dict:
    return side.evaluate(HENT_TILSTAND)["utkast"]


def test_seksjon4_er_skjult_for_analyse(side, testserver):
    side.goto(testserver.opphav + "/")
    expect(side.locator("#seksjon4")).to_be_hidden()


def test_forste_analyse_viser_utkast_med_lf_hjelpetekst_og_ingen_merke(side, testserver):
    analyser(side, testserver)
    seksjon = side.locator("#seksjon4")
    expect(seksjon.get_by_role("heading", level=2)).to_have_text("4 Søknadsutkast")
    expect(felt(side)).to_have_value(UTKAST_LF)
    expect(felt(side)).to_be_editable()
    expect(felt(side)).to_have_accessible_description(HJELP)
    expect(seksjon.locator("#utkast-hjelp")).to_have_text(HJELP)
    assert felt(side).evaluate("e => e.getBoundingClientRect().height") >= 170
    assert utkast_i_tilstand(side) == {
        "generert_tekst": UTKAST_LF,
        "tekst": UTKAST_LF,
        "basert_paa_forrige_analyse": False,
    }
    # Ingen merke. Knappene i seksjon 4 er «Generer nytt søknadsutkast» (2.5) og kopiering
    # (varselboksens knapper er skjult).
    expect(seksjon.get_by_role("button")).to_have_text(["Generer nytt søknadsutkast", KOPIER])
    expect(seksjon).not_to_contain_text("Basert på forrige analyse")


def test_redigering_endrer_bare_tekst_og_kan_tilbakestilles(side, testserver):
    analyser(side, testserver)
    felt(side).fill("Min egen tekst\r\nlinje to")
    utkast = utkast_i_tilstand(side)
    assert utkast == {
        "generert_tekst": UTKAST_LF,
        "tekst": "Min egen tekst\nlinje to",
        "basert_paa_forrige_analyse": False,
    }
    assert utkast["tekst"] != utkast["generert_tekst"]  # «redigert» er avledet
    felt(side).fill(UTKAST_LF)
    utkast = utkast_i_tilstand(side)
    assert utkast["tekst"] == utkast["generert_tekst"]  # ikke lenger redigert
    assert set(utkast) == {"generert_tekst", "tekst", "basert_paa_forrige_analyse"}


def test_rediger_utkast_normaliserer_cr_til_lf(side, testserver):
    """`fill` normaliseres av nettleseren før `input`; her kalles handlingen direkte (R6)."""
    analyser(side, testserver)
    tekst = side.evaluate(
        "async () => { const s = await import('/js/state.js');"
        " s.redigerUtkast('a\\r\\nb\\rc'); return s.hentTilstand().utkast.tekst; }"
    )
    assert tekst == "a\nb\nc"
    expect(felt(side)).to_have_value("a\nb\nc")


def test_kopiering_bruker_redigert_tekst_og_viser_kopiert_i_to_sekunder(side, testserver):
    side.clock.install()
    analyser(side, testserver)
    stopp_klokken(side)
    felt(side).fill("Redigert utkast")
    knapp = side.get_by_role("button", name=KOPIER)
    knapp.click()
    assert side.evaluate("window.__kopiert") == ["Redigert utkast"]
    expect(side.locator("#kopier")).to_have_class("knapp-primar knapp-kopiert")
    expect(side.locator("#kopier")).to_have_text(KOPIERT)
    status = side.get_by_role("status").filter(has_text=KOPIERT)
    expect(status).to_have_attribute("aria-live", "polite")
    side.clock.run_for(1900)
    expect(side.locator("#kopier")).to_have_text(KOPIERT)
    side.clock.run_for(200)
    expect(side.locator("#kopier")).to_have_text(KOPIER)
    expect(side.locator("#kopier")).to_have_class("knapp-primar")
    expect(side.locator("#kopier-status")).to_have_text("")


def test_gjentatt_kopiering_starter_tiden_paa_nytt(side, testserver):
    side.clock.install()
    analyser(side, testserver)
    stopp_klokken(side)
    knapp = side.locator("#kopier")
    knapp.click()
    expect(knapp).to_have_text(KOPIERT)
    side.clock.run_for(1500)
    knapp.click()
    expect(knapp).to_have_text(KOPIERT)
    side.clock.run_for(1500)  # 3 s etter første, 1,5 s etter andre
    expect(knapp).to_have_text(KOPIERT)
    side.clock.run_for(600)
    expect(knapp).to_have_text(KOPIER)
    assert side.evaluate("window.__kopiert") == [UTKAST_LF, UTKAST_LF]


def test_mislykket_kopiering_viser_feilmelding_og_rorer_ikke_teksten(side, testserver):
    side.clock.install()
    analyser(side, testserver)
    stopp_klokken(side)
    side.evaluate("window.__kopier = 'avvis'")
    side.locator("#kopier").click()
    expect(side.locator("#kopier-status")).to_have_text(FEIL)
    expect(side.locator("#kopier-status")).to_be_visible()
    expect(side.locator("#kopier")).to_have_text(KOPIER)
    expect(felt(side)).to_have_value(UTKAST_LF)
    side.clock.run_for(5000)
    expect(side.locator("#kopier-status")).to_have_text(FEIL)  # står til neste forsøk
    side.evaluate("window.__kopier = 'ok'")
    side.locator("#kopier").click()
    expect(side.locator("#kopier")).to_have_text(KOPIERT)
    expect(side.locator("#kopier-status")).to_have_text(KOPIERT)


def test_feil_etter_vellykket_kopiering_stopper_tidtakeren(side, testserver):
    side.clock.install()
    analyser(side, testserver)
    stopp_klokken(side)
    side.locator("#kopier").click()
    expect(side.locator("#kopier")).to_have_text(KOPIERT)
    side.evaluate("window.__kopier = 'avvis'")
    side.locator("#kopier").click()
    expect(side.locator("#kopier-status")).to_have_text(FEIL)
    side.clock.run_for(3000)
    expect(side.locator("#kopier-status")).to_have_text(FEIL)
    expect(side.locator("#kopier")).to_have_text(KOPIER)


def test_manglende_clipboard_api_gir_feilmelding(side, testserver):
    analyser(side, testserver)
    side.evaluate(UTEN_UTKLIPP)
    side.locator("#kopier").click()
    expect(side.locator("#kopier-status")).to_have_text(FEIL)
    expect(side.locator("#kopier")).to_have_text(KOPIER)


# Et nytt utkast lages her med en eksisterende handling i `state.js` som setter
# `generert_tekst`, uten KI-kall. Knappen for nytt utkast (Story 2.5) testes i
# `test_nytt_utkast.py`.
NYTT_UTKAST = """async () => {
  const s = await import('/js/state.js');
  const t = s.hentTilstand();
  // Som i appen: analysen startes før svaret tas inn (Story 3.6 avviser ellers svaret).
  s.startAnalyse();
  s.analyseFullfort(
    { ...t.analyse, soknadsutkast: 'Nytt utkast' },
    { cv: 'x', annonse: 'y', med_utkast: true },
  );
}"""


def test_nytt_utkast_nullstiller_kopistatus(side, testserver):
    side.clock.install()
    analyser(side, testserver)
    stopp_klokken(side)
    side.locator("#kopier").click()
    expect(side.locator("#kopier")).to_have_text(KOPIERT)
    side.evaluate(NYTT_UTKAST)
    expect(felt(side)).to_have_value("Nytt utkast")
    expect(side.locator("#kopier")).to_have_text(KOPIER)
    expect(side.locator("#kopier-status")).to_have_text("")


def test_kopiering_som_henger_ignoreres_etter_nytt_utkast(side, testserver):
    """Klokken står stille, så en feilaktig «Kopiert ✓» kan ikke forsvinne av seg selv
    før kontrollen (R1). Verdiene leses én gang, uten å vente."""
    side.clock.install()
    analyser(side, testserver)
    stopp_klokken(side)
    side.evaluate("window.__kopier = 'vent'")
    side.locator("#kopier").click()
    side.evaluate(NYTT_UTKAST)
    expect(felt(side)).to_have_value("Nytt utkast")
    # Løftet løses i `__slipp`; mikrooppgavene kjøres før neste `evaluate`.
    side.evaluate("window.__slipp()")
    tilstand = side.evaluate(
        "() => [document.querySelector('#kopier').textContent,"
        " document.querySelector('#kopier-status').textContent]"
    )
    assert tilstand == [KOPIER, ""]


def test_kopiering_som_henger_ignoreres_naar_nyere_kopiering_er_ferdig(side, testserver):
    side.clock.install()
    analyser(side, testserver)
    stopp_klokken(side)
    side.evaluate("window.__kopier = 'vent'")
    side.locator("#kopier").click()
    side.evaluate("window.__kopier = 'avvis'")
    side.locator("#kopier").click()
    expect(side.locator("#kopier-status")).to_have_text(FEIL)
    side.evaluate("window.__slipp()")  # det første, eldre forsøket lykkes for sent
    expect(side.locator("#kopier-status")).to_have_text(FEIL)
    expect(side.locator("#kopier")).to_have_text(KOPIER)


def test_feltet_er_laast_under_kall_mens_kopiering_virker(side, testserver):
    analyser(side, testserver)
    felt(side).fill("Min tekst")
    testserver.kilde.rasvar = lag_rasvar(uten_utkast())
    testserver.kilde.vent = threading.Event()
    try:
        side.get_by_role("button", name="Analyser på nytt").click()
        expect(felt(side)).not_to_be_editable()
        expect(felt(side)).to_have_js_property("readOnly", True)
        felt(side).press("End")
        side.keyboard.type("XYZ")  # skrivebeskyttet: ingen endring
        expect(felt(side)).to_have_value("Min tekst")
        assert (
            side.evaluate(
                "async () => { (await import('/js/state.js')).redigerUtkast('omgått');"
                " return (await import('/js/state.js')).hentTilstand().utkast.tekst; }"
            )
            == "Min tekst"
        )
        knapp = side.locator("#kopier")
        expect(knapp).to_be_enabled()
        knapp.click()
        expect(knapp).to_have_text(KOPIERT)
        assert side.evaluate("window.__kopiert") == ["Min tekst"]
    finally:
        testserver.kilde.vent.set()
    expect(felt(side)).to_be_editable()
    expect(felt(side)).to_have_value("Min tekst")


def test_feilet_forste_analyse_viser_ikke_seksjon4(side, testserver):
    testserver.kilde.feil = KIFeil("tjenestefeil")
    side.goto(testserver.opphav + "/")
    side.get_by_label("CV-tekst").fill(CV)
    side.get_by_label("Annonsetekst").fill(ANNONSE)
    side.get_by_label("Jeg har lest informasjonen").check()
    side.get_by_role("button", name="Analyser").click()
    expect(side.locator("#varsel")).to_be_visible()
    expect(side.locator("#seksjon4")).to_be_hidden()


OBSERVER_STATUS = """() => {
  window.__endringer = 0;
  new MutationObserver((m) => { window.__endringer += m.length; }).observe(
    document.querySelector('#kopier-status'),
    { childList: true, characterData: true, subtree: true },
  );
}"""


def test_statusfeltet_skrives_ikke_paa_nytt_ved_tastetrykk(side, testserver):
    """R4: `aria-live`-feltet endres bare når meldingen endres, ikke ved omtegning."""
    analyser(side, testserver)
    side.evaluate("window.__kopier = 'avvis'")
    side.locator("#kopier").click()
    expect(side.locator("#kopier-status")).to_have_text(FEIL)
    side.evaluate(OBSERVER_STATUS)
    felt(side).press("End")
    side.keyboard.type("abc")
    expect(felt(side)).to_have_value(UTKAST_LF + "abc")
    assert side.evaluate("window.__endringer") == 0
    # En ny kopiering med samme utfall endrer feltet, så meldingen leses opp igjen.
    side.locator("#kopier").click()
    expect(side.locator("#kopier-status")).to_have_text(FEIL)
    assert side.evaluate("window.__endringer") > 0


def test_feltet_er_redigerbart_igjen_etter_feilet_kall(side, testserver):
    analyser(side, testserver)
    felt(side).fill("Min tekst")
    testserver.kilde.feil = KIFeil("tjenestefeil")
    testserver.kilde.vent = threading.Event()
    try:
        side.get_by_role("button", name="Analyser på nytt").click()
        expect(felt(side)).not_to_be_editable()
    finally:
        testserver.kilde.vent.set()
    expect(side.locator("#varsel")).to_be_visible()
    expect(felt(side)).to_be_editable()
    expect(felt(side)).to_have_value("Min tekst")
    felt(side).fill("Etter feil")
    assert utkast_i_tilstand(side)["tekst"] == "Etter feil"
