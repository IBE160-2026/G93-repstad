"""Ingen lagring i nettleseren, og injeksjonstekst vises bokstavelig (Story 1.8: AD-2, AD-18).

Ingen ekte KI-kall; mock-porten svarer lokalt. Chromium er eneste nettleser som testes.
Chromium er satt opp av Playwright med bfcache slått av; én test starter den uten
flagget. Reell gjenoppretting fra bfcache er ikke observert (se testene under).
"""

import json

import pytest
from mockkilde import lag_rasvar, les_mockdata
from playwright.sync_api import expect

from app.api.sikkerhet import SIKKERHETSHEADERE

pytestmark = pytest.mark.browser

CV = les_mockdata("fiktiv_cv.txt")
ANNONSE = les_mockdata("fiktiv_annonse.txt")
HENT_TILSTAND = "async () => (await import('/js/state.js')).hentTilstand()"
LAGRING = """async () => ({
  local: localStorage.length,
  session: sessionStorage.length,
  idb: (await indexedDB.databases()).length,
  cookie: document.cookie,
})"""


def analyser(side, testserver, cv=CV):
    side.goto(testserver.opphav + "/")
    side.get_by_label("CV-tekst").fill(cv)
    side.get_by_label("Annonsetekst").fill(ANNONSE)
    side.get_by_label("Jeg har lest informasjonen").check()
    side.get_by_role("button", name="Analyser").click()
    expect(side.locator("#statuslinje")).to_have_text("Analysen er ferdig.")


def er_s0(side):
    expect(side.locator("#personvern")).to_be_visible()  # status er hentet
    expect(side.get_by_label("CV-tekst")).to_have_value("")
    expect(side.get_by_label("Annonsetekst")).to_have_value("")
    expect(side.get_by_label("Jeg har lest informasjonen")).not_to_be_checked()
    expect(side.locator("#seksjon2")).to_be_hidden()
    expect(side.locator("#statuslinje")).to_have_text("")
    t = side.evaluate(HENT_TILSTAND)
    assert t["felter"] == {"cv": "", "annonse": ""}
    assert t["bekreftet"] is False
    assert t["analyse"] is None and t["analysert_input"] is None and t["utkast"] is None


def ingen_lagring(side):
    assert side.evaluate(LAGRING) == {"local": 0, "session": 0, "idb": 0, "cookie": ""}
    assert side.context.cookies() == []


def test_omlasting_gir_s0_og_ingenting_er_lagret(side, testserver):
    analyser(side, testserver)
    ingen_lagring(side)
    side.reload()
    er_s0(side)
    ingen_lagring(side)


NAVIGASJON = """() => {
  const n = performance.getEntriesByType('navigation')[0];
  return { type: n.type,
           grunner: n.notRestoredReasons
             ? n.notRestoredReasons.reasons.map((r) => r.reason) : null };
}"""


def test_tilbake_og_fram_gir_s0(side, testserver):
    """Med Playwrights standardoppsett er bfcache slått av (`--disable-back-forward-cache`).
    Testen viser derfor bare at en vanlig ny innlasting etter «tilbake» gir S0."""
    analyser(side, testserver)
    side.goto(testserver.opphav + "/api/status")
    side.go_back()
    er_s0(side)
    side.go_forward()
    side.go_back()
    er_s0(side)
    ingen_lagring(side)


def test_tilbake_med_bfcache_paa_gir_s0_og_viser_hvorfor(side_med_bfcache, testserver):
    """R1: Chromium startes uten flagget som slår av bfcache. Observert med Chromium
    under Playwright (2026-12-12): siden gjenopprettes ikke fra bfcache, og nettleseren
    oppgir `response-cache-control-no-store` som grunn. Reell gjenoppretting fra bfcache
    er dermed ikke observert eller verifisert; `pageshow`-behandleren prøves separat med
    en kunstig hendelse. Endrer Chromium dette, feiler testen og må vurderes på nytt."""
    side = side_med_bfcache
    analyser(side, testserver)
    side.evaluate("window.__merke = 'samme-dokument'")
    side.goto(testserver.opphav + "/api/status")
    side.go_back()
    er_s0(side)
    assert side.evaluate("window.__merke") is None  # nytt dokument, ikke gjenopprettet
    navigasjon = side.evaluate(NAVIGASJON)
    assert navigasjon["type"] == "back_forward"  # vanlig innlasting, ikke `pageshow`-omlasting
    # Grunnene finnes bare når bfcache er på; med standardoppsettet er de `null`.
    assert navigasjon["grunner"] is not None
    assert "response-cache-control-no-store" in navigasjon["grunner"]
    ingen_lagring(side)


def test_pageshow_fra_bfcache_laster_siden_paa_nytt(side, testserver):
    """Separat kontroll med kunstig hendelse: `pageshow` med `persisted` laster siden på
    nytt. Viser at behandleren virker, ikke at Chromium faktisk bruker bfcache."""
    analyser(side, testserver)
    with side.expect_navigation():
        side.evaluate(
            "window.dispatchEvent(new PageTransitionEvent('pageshow', { persisted: true }))"
        )
    er_s0(side)


def test_side_og_api_svar_har_no_store(side, testserver):
    svar = side.goto(testserver.opphav + "/")
    assert svar.headers["cache-control"] == SIKKERHETSHEADERE["Cache-Control"]
    assert svar.headers["content-security-policy"] == SIKKERHETSHEADERE["Content-Security-Policy"]
    with side.expect_response("**/api/status") as status:
        side.reload()
    assert status.value.headers["cache-control"] == "no-store"


def test_tekstfeltene_har_autocomplete_off(side, testserver):
    side.goto(testserver.opphav + "/")
    for felt in ("#cv", "#annonse", "#bekreftet", "#utkast"):
        expect(side.locator(felt)).to_have_attribute("autocomplete", "off")


INJEKSJON = '<img src=x onerror="window.__xss=1"><script>window.__xss=2</script>&lt;b&gt;</cv>'


def test_injeksjonstekst_i_alle_tekstfelt_vises_bokstavelig(side, testserver):
    """Alle tekstfelt i mock-råsvaret får injeksjonstekst. Kravtekst, sitat, forslag og
    begrunnelse vises og skal stå bokstavelig; `cv_grunnlag` vises ikke (Story 2.1).
    Søknadsutkastet står bokstavelig som verdi i feltet i seksjon 4 (Story 2.2)."""
    svar = json.loads(les_mockdata("analysesvar_med_utkast.json"))
    sitat = f"Sitat {INJEKSJON}"
    for krav in svar["krav"]:
        krav["tekst"] = f"{krav['id']} {INJEKSJON}"
        if krav["kildehenvisning"] is not None:
            krav["kildehenvisning"] = sitat
    for forslag in svar["forslag"]:
        for felt in ("forslag", "begrunnelse", "cv_grunnlag"):
            forslag[felt] = f"{felt} {INJEKSJON}"
    svar["soknadsutkast"] = f"utkast {INJEKSJON}"
    testserver.kilde.rasvar = lag_rasvar(json.dumps(svar, ensure_ascii=False))

    # Sitatet står i CV-teksten, så kildekontrollen godtar det og det vises.
    analyser(side, testserver, cv=CV + "\n" + sitat)
    tabeller = side.locator("#kravgrupper")
    expect(tabeller).to_contain_text(f"K1 {INJEKSJON}")
    expect(tabeller).to_contain_text(sitat)
    kortene = side.locator("#seksjon3 .suggestion-card")
    expect(kortene).to_have_count(len(svar["forslag"]))
    expect(kortene.locator(".forslag-korttekst")).to_have_text([f"forslag {INJEKSJON}"] * 2)
    expect(kortene.locator(".forslag-begrunnelse")).to_have_text([f"begrunnelse {INJEKSJON}"] * 2)
    expect(kortene.locator(".knyttet-til").first).to_contain_text(INJEKSJON)
    expect(side.locator("body")).not_to_contain_text("cv_grunnlag")
    assert side.locator("#seksjon2 img, #seksjon2 script, #seksjon2 b").count() == 0
    assert side.locator("#seksjon3 img, #seksjon3 script, #seksjon3 b").count() == 0
    utkast = side.get_by_role("textbox", name="Søknadsutkast")
    expect(utkast).to_have_value(f"utkast {INJEKSJON}")
    assert side.locator("#seksjon4 img, #seksjon4 script, #seksjon4 b").count() == 0
    # Like mange elementer i seksjon 4 som i `index.html` slik serveren leverer den (R7):
    # utkastet legger ikke til elementer, uansett hva 2.3–2.5 legger i markupen.
    i_markup = side.evaluate(
        "async () => new DOMParser().parseFromString(await (await fetch('/')).text(),"
        " 'text/html').querySelectorAll('#seksjon4 *').length"
    )
    assert side.locator("#seksjon4 *").count() == i_markup > 0
    assert side.evaluate("window.__xss") is None
