"""Ugyldig API-nøkkel: brukeren velger demomodus selv (Story 3.6, E2).

Sporbarhet: FR-18, FR-13, FR-11, FR-16, AD-5, AD-18, D1 (Story 3.2), UX-DR21.
Serveren startes i **vanlig modus** (`testserver`) med falsk nøkkel, `_env_file=None` og
en eksplisitt innsatt mock-port. Ingen ekte KI-kall og ingen ekte nøkkel. `ugyldig_nokkel`
kommer fra mock-porten (`KIFeil`).

Datamappen har bare T1 som lagret svar, og T1 er en **konstruert testfixture**
(`tests/mockdata/demofiler/T1.json`), ikke et KI-svar. De ekte lagrede svarene fra E1 testes i
`test_vis_ekte_lagret.py` (Story 4.6).

Byttet gjelder bare tilstanden i nettleseren. Serveren står fortsatt i vanlig modus, og
ny innlasting gir vanlig modus igjen.
"""

import threading
from urllib.parse import urlsplit

import pytest
from demodata import lag_datamappe
from demotekster import INGEN_KONTAKT, KREVER, METADATA_T1
from mockkilde import les_mockdata
from playwright.sync_api import expect

from app.core.feil import KIFeil

pytestmark = pytest.mark.browser

CV = les_mockdata("fiktiv_cv.txt")
ANNONSE = les_mockdata("fiktiv_annonse.txt")
HENT_TILSTAND = "async () => (await import('/js/state.js')).hentTilstand()"
E2_FET = "AI-tjenesten godtok ikke API-nøkkelen."
REDIGERT = "Mitt redigerte utkast"
E2_FEIL = '[{ type: "ugyldig_nokkel", felt: null, grense: null, lengde: null }]'
# Utklippstavlen erstattes i siden. `__fullfor()` fullfører en kopiering som venter, så en
# kopiering kan bli ferdig etter byttet. Operativsystemets utklippstavle brukes aldri.
STUB_UTKLIPP = """(vent) => {
  window.__kopiert = [];
  window.__fullfor = () => {};
  Object.defineProperty(navigator, "clipboard", { configurable: true, value: {
    writeText(tekst) {
      window.__kopiert.push(tekst);
      if (!vent) { return Promise.resolve(); }
      return new Promise((ok) => { window.__fullfor = ok; });
    },
  }});
}"""
# Tilstanden etter byttet (D1). `demo.liste` fylles av `GET /api/demo` og kontrolleres for seg.
M0 = {
    "modus": "demo",
    "felter": {"cv": "", "annonse": ""},
    "bekreftet": False,
    "feil": None,
    "pagaende": None,
    "analysert_input": None,
    "siste_analyse_feilet": False,
    "sist_fullfort": None,
    "analyse": None,
    "utkast": None,
}
DEMO_M0 = {"valgt": None, "vist": None, "henter": None}


@pytest.fixture
def vanlig_datamappe(tmp_path):
    return lag_datamappe(tmp_path, demofiler=("T1",))


def tilstand(side) -> dict:
    return side.evaluate(HENT_TILSTAND)


def apne(side, server) -> list:
    """Åpner siden i vanlig modus og samler alle forespørsler (Playwright-`Request`)."""
    forespurte = []
    side.on("request", lambda r: forespurte.append(r))
    side.goto(server.opphav + "/")
    expect(side.locator("#analyser")).to_be_visible()
    return forespurte


def stier(forespurte) -> list[str]:
    return [urlsplit(r.url).path for r in forespurte if urlsplit(r.url).path.startswith("/api/")]


def lim_inn(side) -> None:
    side.get_by_label("CV-tekst").fill(CV)
    side.get_by_label("Annonsetekst").fill(ANNONSE)
    side.get_by_label("Jeg har lest informasjonen").check()


def forste_analyse(side, server) -> None:
    lim_inn(side)
    side.get_by_role("button", name="Analyser").click()
    expect(side.locator("#statuslinje")).to_have_text("Analysen er ferdig.")


def e2_ved_analyse(side, server) -> None:
    server.kilde.feil = KIFeil("ugyldig_nokkel")
    side.locator("#analyser").click()
    expect(side.locator("#varsel strong")).to_have_text(E2_FET)


def e2_ved_utkast(side, server) -> None:
    """E2 i seksjon 4. Er utkastet redigert, åpnes dialogen først, og «Erstatt» velges."""
    server.kilde.feil = KIFeil("ugyldig_nokkel")
    side.get_by_role("button", name="Generer nytt søknadsutkast").click()
    if side.locator("#erstatt-dialog").is_visible():
        side.get_by_role("button", name="Erstatt").click()
    expect(side.locator("#varsel-utkast strong")).to_have_text(E2_FET)


def ga_til_demo(side, boks: str) -> None:
    side.locator(f"{boks} button", has_text="Gå til demomodus").click()


def vent_paa_kall(server, antall: int, side) -> None:
    for _ in range(250):
        if len(server.kilde.kall) >= antall:
            return
        side.wait_for_timeout(20)
    raise AssertionError("kallet nådde aldri mock-porten")


def sjekk_m0(side) -> None:
    """Tilstanden og siden etter byttet: M0 med banner og listen, uten brukerinnhold."""
    t = tilstand(side)
    for felt, verdi in M0.items():
        assert t[felt] == verdi, felt
    assert {k: t["demo"][k] for k in DEMO_M0} == DEMO_M0
    assert t["grenser"] is not None  # beholdt fra `GET /api/status`
    expect(side.locator("#demobanner")).to_be_visible()
    expect(side.locator("#demoliste")).to_be_visible()
    expect(side.locator("#testkombinasjon-T1")).to_be_enabled()
    expect(side.locator("#cv")).to_have_value("")
    expect(side.locator("#annonse")).to_have_value("")
    expect(side.locator("#cv")).to_have_attribute("readonly", "")
    expect(side.locator("#personvern")).to_be_hidden()
    assert side.locator("#bekreftet").is_checked() is False
    for seksjon in ("#seksjon2", "#seksjon3", "#seksjon4"):
        expect(side.locator(seksjon)).to_be_hidden()
    expect(side.locator("#kravgrupper tbody tr")).to_have_count(0)
    expect(side.locator("#forslagsliste")).to_have_text("")
    expect(side.locator("#utkast")).to_have_value("")
    expect(side.locator("#kopier-status")).to_have_text("")
    expect(side.locator("#varsel")).to_be_hidden()
    expect(side.locator("#varsel-utkast")).to_be_hidden()
    expect(side.locator("#statuslinje")).to_have_text("")
    expect(side.locator("#statuslinje-utkast")).to_have_text("")
    analyser = side.locator("#analyser")
    expect(analyser).to_be_disabled()
    expect(analyser).to_have_attribute("aria-describedby", "demo-hjelp")
    expect(side.locator("#demo-hjelp")).to_have_text(KREVER)


def sjekk_ingen_ki_etter(forespurte, fra: int, server, kall_for: int) -> None:
    """Ingen KI-kall etter byttet: bare GET til demorutene uten kropp (ingen brukertekst),
    og mock-porten har ikke fått nye kall."""
    for r in forespurte[fra:]:
        sti = urlsplit(r.url).path
        if sti.startswith("/api/"):
            assert sti == "/api/demo" or sti.startswith("/api/demo/"), sti
        assert r.method == "GET", (r.method, r.url)
        assert r.post_data is None, r.url
    assert len(server.kilde.kall) == kall_for, server.kilde.kall


def tving_klikk(side, selektor: str) -> None:
    """Sender et klikk til lytteren selv om knappen er deaktivert (P4, steg 4).

    Chromium sender ikke `click` til en deaktivert knapp, heller ikke med `force=True`.
    `disabled` slås derfor av bare under klikket, slik at sperren i koden prøves."""
    side.locator(selektor).evaluate(
        "k => { const d = k.disabled; k.disabled = false; k.click(); k.disabled = d; }"
    )


def vent_paa_behandling(side, respons) -> None:
    """Venter til siden har behandlet et svar (P3, steg 4): hele kroppen er mottatt, og
    deretter kjøres flere runder med mikrooppgaver (`fetch` → `json()` → handlingen).
    Klokken står stille i testene som bruker dette, så `setTimeout` kan ikke brukes.
    At ventingen er lang nok, vises av `test_ventingen_er_lang_nok_uten_bytte`."""
    respons.finished()
    for _ in range(3):
        side.evaluate("async () => { for (let i = 0; i < 10; i++) { await Promise.resolve(); } }")


def feltverdier(side) -> str:
    """Verdiene i alle skrivefelt; `inner_text` tar ikke med dem (P7, steg 4)."""
    return "\n".join(
        side.evaluate("() => [...document.querySelectorAll('input, textarea')].map((e) => e.value)")
    )


def utdrag(tekst: str) -> list[str]:
    """Tre lengre utdrag fra starten, midten og slutten av en tekst."""
    t = tekst.strip()
    m = len(t) // 2
    return [t[:80], t[m : m + 80], t[-80:]]


def server_modus(side, server) -> str:
    return side.request.get(server.opphav + "/api/status").json()["modus"]


# --- E2 og «Lukk» ----------------------------------------------------------------------


@pytest.mark.parametrize("boks", ["#varsel", "#varsel-utkast"])
def test_lukk_beholder_alt_og_vanlig_modus(side, testserver, boks):
    forespurte = apne(side, testserver)
    forste_analyse(side, testserver)
    side.locator("#utkast").fill(REDIGERT)
    if boks == "#varsel":
        e2_ved_analyse(side, testserver)
    else:
        e2_ved_utkast(side, testserver)
    expect(side.locator(f"{boks} button:visible")).to_have_text(["Gå til demomodus", "Lukk"])
    for_ = tilstand(side)
    rader = side.locator("#kravgrupper tbody tr").all_inner_texts()
    side.locator(f"{boks} button", has_text="Lukk").click()
    expect(side.locator(boks)).to_be_hidden()
    etter = tilstand(side)
    for felt in ("modus", "felter", "bekreftet", "analysert_input", "analyse", "utkast", "demo"):
        assert etter[felt] == for_[felt], felt
    assert etter["modus"] == "vanlig"
    expect(side.get_by_label("CV-tekst")).to_have_value(CV)
    expect(side.locator("#utkast")).to_have_value(REDIGERT)
    assert side.locator("#kravgrupper tbody tr").all_inner_texts() == rader
    expect(side.locator("#demobanner")).to_be_hidden()
    assert "/api/demo" not in stier(forespurte)


# --- Byttet ----------------------------------------------------------------------------


def test_bytte_etter_mislykket_forste_analyse(side, testserver):
    forespurte = apne(side, testserver)
    lim_inn(side)
    e2_ved_analyse(side, testserver)
    assert tilstand(side)["analyse"] is None
    kall_for = len(testserver.kilde.kall)
    fra = len(forespurte)
    ga_til_demo(side, "#varsel")
    sjekk_m0(side)
    expect(side.locator("#seksjon1-overskrift")).to_be_focused()
    assert side.evaluate("() => window.scrollY") == 0
    assert stier(forespurte[fra:]) == ["/api/demo"]
    # Demovisningen virker via de eksisterende demorutene (konstruert fixture, ikke KI).
    side.locator("#testkombinasjon-T1").check()
    side.locator("#vis-analyse").click()
    expect(side.locator("#metadata")).to_have_text(METADATA_T1)
    # Deaktivert med forklaring, som i 3.5 (P5, steg 4).
    for navn, hjelp in (
        ("Analyser på nytt", "demo-hjelp"),
        ("Generer nytt søknadsutkast", "generer-demo-hjelp"),
    ):
        knapp = side.get_by_role("button", name=navn)
        expect(knapp).to_be_disabled()
        expect(knapp).to_have_attribute("aria-describedby", hjelp)
        expect(side.locator(f"#{hjelp}")).to_have_text(KREVER)
    # Klikk som når lytteren, prøver sperren i koden: ingen POST og ingen nye kall (P4).
    tving_klikk(side, "#generer")
    tving_klikk(side, "#analyser")
    expect(side.locator("#erstatt-dialog")).not_to_be_visible()
    assert stier(forespurte[fra:]) == ["/api/demo", "/api/demo/T1"]
    sjekk_ingen_ki_etter(forespurte, fra, testserver, kall_for)
    # Serveren er fortsatt i vanlig modus; byttet gjelder bare nettleseren.
    assert server_modus(side, testserver) == "vanlig"


@pytest.mark.parametrize("boks", ["#varsel", "#varsel-utkast"])
def test_bytte_med_resultater_redigert_og_kopiert_utkast(side, testserver, boks):
    side.set_viewport_size({"width": 900, "height": 400})
    forespurte = apne(side, testserver)
    side.evaluate(STUB_UTKLIPP, False)
    forste_analyse(side, testserver)
    side.locator("#utkast").fill(REDIGERT)
    side.get_by_role("button", name="Kopier søknadsutkast").click()
    expect(side.locator("#kopier-status")).to_have_text("Kopiert ✓")
    if boks == "#varsel":
        e2_ved_analyse(side, testserver)
    else:
        e2_ved_utkast(side, testserver)
    kall_for = len(testserver.kilde.kall)
    fra = len(forespurte)
    # Siden er rullet ned før byttet (P2, steg 4), så rullingen til toppen blir prøvd.
    knapp = side.locator(f"{boks} button", has_text="Gå til demomodus")
    knapp.scroll_into_view_if_needed()
    assert side.evaluate("() => window.scrollY") > 0
    ga_til_demo(side, boks)
    assert side.evaluate("() => window.scrollY") == 0
    expect(side.locator("#demobanner")).to_be_in_viewport()
    # Ingen dialog, selv om utkastet var redigert (E2-teksten varsler om det).
    expect(side.locator("#erstatt-dialog")).not_to_be_visible()
    sjekk_m0(side)
    expect(side.locator("#seksjon1-overskrift")).to_be_focused()
    # Ingen brukertekst igjen noe sted på siden.
    hele = side.locator("body").inner_text()
    verdier = feltverdier(side)
    for rest in [REDIGERT, *utdrag(CV), *utdrag(ANNONSE)]:
        assert rest not in hele
        assert rest not in verdier
    # Det som ble kopiert, står bare i nettleserens erstatning for utklippstavlen; appen
    # tømmer ikke operativsystemets utklippstavle og påstår ikke å gjøre det.
    assert side.evaluate("() => window.__kopiert") == [REDIGERT]
    sjekk_ingen_ki_etter(forespurte, fra, testserver, kall_for)


# Hvert felt settes til en annen verdi enn M0 før byttet, der grensesnittet tillater det.
# `pagaende`, `sist_fullfort` og `demo` er alltid i utgangsverdien når E2 vises (en ny
# handling fjerner E2), så for dem kontrolleres bare verdien etter byttet.
D1_FELT = [
    ("felter", "#cv"),
    ("bekreftet", "#bekreftet"),
    ("feil", "#varsel"),
    ("pagaende", "#spinner"),
    ("analysert_input", "#utkast-info"),
    ("siste_analyse_feilet", "#statuslinje"),
    ("sist_fullfort", "#statuslinje"),
    ("analyse", "#seksjon2"),
    ("utkast", "#seksjon4"),
    ("demo", "#demoliste"),
    ("modus", "#demobanner"),
]


@pytest.mark.parametrize(("felt", "selektor"), D1_FELT, ids=[f[0] for f in D1_FELT])
def test_d1_hvert_felt_nullstilles(side, testserver, felt, selektor):
    apne(side, testserver)
    forste_analyse(side, testserver)
    side.locator("#utkast").fill(REDIGERT)
    e2_ved_analyse(side, testserver)
    for_ = tilstand(side)
    if felt not in ("pagaende", "sist_fullfort", "demo"):
        assert for_[felt] != M0.get(felt), f"{felt} var allerede i utgangsverdien"
    ga_til_demo(side, "#varsel")
    expect(side.locator("#demobanner")).to_be_visible()
    etter = tilstand(side)
    if felt == "demo":
        assert {k: etter["demo"][k] for k in DEMO_M0} == DEMO_M0
        expect(side.locator("#testkombinasjon-T1")).to_be_visible()
    else:
        assert etter[felt] == M0[felt], felt
    # Visningen som hører til feltet.
    if felt == "felter":
        expect(side.locator("#cv")).to_have_value("")
        expect(side.locator("#annonse")).to_have_value("")
    elif felt == "bekreftet":
        assert side.locator(selektor).is_checked() is False
    elif felt in ("sist_fullfort", "siste_analyse_feilet"):
        expect(side.locator(selektor)).to_have_text("")
    elif felt in ("feil", "pagaende", "analysert_input", "analyse", "utkast"):
        expect(side.locator(selektor)).to_be_hidden()
    elif felt in ("demo", "modus"):
        expect(side.locator(selektor)).to_be_visible()


# --- Utdaterte svar --------------------------------------------------------------------


@pytest.mark.parametrize("handling", ["analyse_svar", "analyse_feil", "utkast_svar", "utkast_feil"])
def test_utdatert_svar_endrer_ingenting_etter_bytte(side, testserver, handling):
    """Et kall som er underveis når brukeren bytter, kan ikke gjeninnføre brukerdata,
    endre visningen eller flytte fokus. E2 kan ikke vises mens et kall pågår via
    grensesnittet, så E2 settes inn med `evaluate` mens mock-porten holder svaret.

    Før det gamle svaret slippes, vises T1 (konstruert fixture), utkastet kopieres, og fokus
    står på radioknappen. Da blir også `main.js` prøvd: rulling, fokus og nullstilling av
    kopistatusen ville vært synlige. Klokken står stille, så «Kopiert ✓» blir stående."""
    side.clock.install()
    forespurte = apne(side, testserver)
    side.clock.pause_at(side.evaluate("Date.now()") + 1000)
    side.evaluate(STUB_UTKLIPP, False)
    if handling.startswith("utkast"):
        forste_analyse(side, testserver)
        knapp, rute, boks, settes = (
            "Generer nytt søknadsutkast", "/api/soknadsutkast", "#varsel-utkast", "utkastFeilet"
        )  # fmt: skip
    else:
        lim_inn(side)
        knapp, rute, boks, settes = "Analyser", "/api/analyse", "#varsel", "analyseFeilet"
    kall_for = len(testserver.kilde.kall)
    testserver.kilde.vent = threading.Event()
    side.get_by_role("button", name=knapp).click()
    vent_paa_kall(testserver, kall_for + 1, side)
    assert side.evaluate(
        f"async () => (await import('/js/state.js')).{settes}({E2_FEIL})"
    ) is True  # fmt: skip
    expect(side.locator(f"{boks} strong")).to_have_text(E2_FET)
    ga_til_demo(side, boks)
    expect(side.locator("#seksjon1-overskrift")).to_be_focused()
    sjekk_m0(side)
    side.locator("#testkombinasjon-T1").check()
    side.locator("#vis-analyse").click()
    expect(side.locator("#metadata")).to_have_text(METADATA_T1)
    side.get_by_role("button", name="Kopier søknadsutkast").click()
    expect(side.locator("#kopier-status")).to_have_text("Kopiert ✓")
    side.locator("#testkombinasjon-T1").focus()
    side.evaluate("() => window.scrollTo(0, 0)")
    for_ = tilstand(side)
    if handling.endswith("feil"):
        testserver.kilde.feil = KIFeil("intern_feil")
    with side.expect_response(f"**{rute}") as svar:
        testserver.kilde.vent.set()
    vent_paa_behandling(side, svar.value)
    assert tilstand(side) == for_
    expect(side.locator("#metadata")).to_have_text(METADATA_T1)
    expect(side.locator("#varsel")).to_be_hidden()
    expect(side.locator("#varsel-utkast")).to_be_hidden()
    expect(side.locator("#kopier-status")).to_have_text("Kopiert ✓")
    expect(side.locator("#testkombinasjon-T1")).to_be_focused()
    assert side.evaluate("() => window.scrollY") == 0
    assert stier(forespurte).count("/api/demo") == 1


@pytest.mark.parametrize("handling", ["analyse", "utkast"])
def test_ventingen_er_lang_nok_uten_bytte(side, testserver, handling):
    """Kontroll for P3 (steg 4): uten bytte tas det samme svaret inn etter nøyaktig samme
    venting, uten at testen venter mer. Da beviser den forrige testen at svaret faktisk
    ble behandlet og forkastet, ikke bare at det ennå ikke var kommet fram."""
    side.clock.install()
    apne(side, testserver)
    side.clock.pause_at(side.evaluate("Date.now()") + 1000)
    if handling == "utkast":
        forste_analyse(side, testserver)
        knapp, rute = "Generer nytt søknadsutkast", "/api/soknadsutkast"
    else:
        lim_inn(side)
        knapp, rute = "Analyser", "/api/analyse"
    kall_for = len(testserver.kilde.kall)
    testserver.kilde.vent = threading.Event()
    side.get_by_role("button", name=knapp).click()
    vent_paa_kall(testserver, kall_for + 1, side)
    assert tilstand(side)["pagaende"] == handling
    with side.expect_response(f"**{rute}") as svar:
        testserver.kilde.vent.set()
    vent_paa_behandling(side, svar.value)
    t = tilstand(side)  # leses én gang, uten å vente
    assert t["pagaende"] is None
    assert t["sist_fullfort"] == handling


@pytest.mark.parametrize("vent", [False, True], ids=["kopiert-for", "kopiering-underveis"])
def test_kopistatus_kommer_ikke_tilbake_etter_bytte(side, testserver, vent):
    """«Kopiert ✓» fra vanlig modus, eller en kopiering som blir ferdig etter byttet,
    vises ikke etter byttet, heller ikke når et lagret svar vises."""
    side.clock.install()
    apne(side, testserver)
    side.clock.pause_at(side.evaluate("Date.now()") + 1000)
    side.evaluate(STUB_UTKLIPP, vent)
    forste_analyse(side, testserver)
    e2_ved_analyse(side, testserver)
    side.get_by_role("button", name="Kopier søknadsutkast").click()
    if not vent:
        expect(side.locator("#kopier-status")).to_have_text("Kopiert ✓")
    ga_til_demo(side, "#varsel")
    sjekk_m0(side)
    side.evaluate("() => window.__fullfor()")
    # Før noe nytt vises: en sen kopiering skriver ikke status i den skjulte seksjonen
    # («Vis analyse» nullstiller selv, så det må kontrolleres her).
    assert side.evaluate("() => document.getElementById('kopier-status').textContent") == ""
    assert side.evaluate("() => document.getElementById('kopier').textContent") == (
        "Kopier søknadsutkast"
    )
    side.locator("#testkombinasjon-T1").check()
    side.locator("#vis-analyse").click()
    expect(side.locator("#metadata")).to_have_text(METADATA_T1)
    expect(side.locator("#kopier-status")).to_have_text("")
    expect(side.locator("#kopier")).to_have_text("Kopier søknadsutkast")


# --- Lås og vakt -----------------------------------------------------------------------


def test_gjentatte_klikk_gir_en_henting_av_listen(side, testserver):
    forespurte = apne(side, testserver)
    lim_inn(side)
    e2_ved_analyse(side, testserver)
    side.evaluate(
        "() => { const k = document.getElementById('gaa-til-demo');"
        " k.click(); k.click(); k.click(); }"
    )
    expect(side.locator("#testkombinasjon-T1")).to_be_visible()
    assert side.evaluate(
        "async () => (await import('/js/state.js')).gaaTilDemomodus()"
    ) is False  # fmt: skip
    assert stier(forespurte).count("/api/demo") == 1


@pytest.mark.parametrize("forut", ["ingen_feil", "e1", "e2_lukket"])
def test_ingen_bytte_uten_aktiv_e2(side, testserver, forut):
    forespurte = apne(side, testserver)
    forste_analyse(side, testserver)
    if forut == "e1":
        testserver.kilde.feil = KIFeil("intern_feil")
        side.get_by_role("button", name="Analyser på nytt").click()
        expect(side.locator("#varsel")).to_be_visible()
    elif forut == "e2_lukket":
        e2_ved_analyse(side, testserver)
        side.locator("#lukk-varsel").click()
    for_ = tilstand(side)
    # Knappen er skjult; klikk sendes likevel til lytterne, og handlingen kalles direkte.
    for knapp in ("gaa-til-demo", "gaa-til-demo-utkast"):
        side.evaluate(f"() => document.getElementById('{knapp}').click()")
    assert side.evaluate(
        "async () => (await import('/js/state.js')).gaaTilDemomodus()"
    ) is False  # fmt: skip
    assert tilstand(side) == for_
    expect(side.locator("#demobanner")).to_be_hidden()
    assert "/api/demo" not in stier(forespurte)


def test_listen_feiler_etter_bytte(side, testserver):
    forespurte = apne(side, testserver)
    lim_inn(side)
    e2_ved_analyse(side, testserver)
    side.route("**/api/demo", lambda r: r.abort())
    ga_til_demo(side, "#varsel")
    varsel = side.locator("#varsel")
    expect(varsel).to_be_visible()
    # Samme melding som når listen feiler ved oppstart i demomodus (Story 3.3).
    expect(side.locator("#varsel-melding")).to_have_text(INGEN_KONTAKT)
    expect(side.locator("#varsel button:visible")).to_have_text(["Lukk"])
    assert tilstand(side)["modus"] == "demo"
    expect(side.locator("#demobanner")).to_be_visible()
    assert stier(forespurte).count("/api/demo") == 1
    side.unroute_all(behavior="ignoreErrors")


# --- Aldri automatisk, og ny innlasting --------------------------------------------------


def test_ingen_automatisk_bytte_naar_tiden_gaar_eller_nye_feil(side, testserver):
    side.clock.install()
    forespurte = apne(side, testserver)
    forste_analyse(side, testserver)
    e2_ved_analyse(side, testserver)
    side.clock.run_for(10 * 60 * 1000)
    for feiltype in ("intern_feil", "ugyldig_nokkel", "nettverksfeil"):
        testserver.kilde.feil = KIFeil(feiltype)
        side.locator("#analyser").click()
        expect(side.locator("#varsel")).to_be_visible()
        side.clock.run_for(60 * 1000)
    t = tilstand(side)
    assert t["modus"] == "vanlig"
    assert t["analyse"] is not None
    expect(side.locator("#demobanner")).to_be_hidden()
    assert "/api/demo" not in stier(forespurte)
    assert server_modus(side, testserver) == "vanlig"


def test_ny_innlasting_gir_vanlig_modus(side, testserver):
    forespurte = apne(side, testserver)
    lim_inn(side)
    e2_ved_analyse(side, testserver)
    ga_til_demo(side, "#varsel")
    expect(side.locator("#demobanner")).to_be_visible()
    fra = len(forespurte)
    side.reload()
    expect(side.locator("#analyser")).to_be_visible()
    expect(side.locator("#statuslinje")).to_have_text("")
    t = tilstand(side)
    assert t["modus"] == "vanlig"
    assert t["felter"] == {"cv": "", "annonse": ""}
    assert t["bekreftet"] is False
    assert t["analyse"] is None and t["utkast"] is None and t["feil"] is None
    assert t["demo"] == {"liste": [], "valgt": None, "vist": None, "henter": None}
    expect(side.locator("#demobanner")).to_be_hidden()
    expect(side.locator("#demoliste")).to_be_hidden()
    # Etter innlastingen hentes bare status, ikke listen (P8, steg 4).
    assert stier(forespurte[fra:]) == ["/api/status"]
    assert server_modus(side, testserver) == "vanlig"


# --- Tillegg fra steg 4 (P1, P9) ---------------------------------------------------------


@pytest.mark.parametrize(
    ("omrade", "feil", "vises"),
    [
        ("seksjon4", ["intern_feil", "ugyldig_nokkel"], False),
        ("seksjon4", ["ugyldig_nokkel", "intern_feil"], True),
        ("seksjon1", ["for_lang", "intern_feil", "ugyldig_nokkel"], False),
        ("seksjon1", ["for_lang", "ugyldig_nokkel", "intern_feil"], True),
    ],
    ids=["s4-e1-forst", "s4-e2-forst", "s1-e1-forst", "s1-e2-forst"],
)
def test_knappen_og_byttet_folger_feilen_som_vises(side, testserver, omrade, feil, vises):
    """P1 (steg 4): knappen og byttet følger feilen varselboksen viser, ikke en
    `ugyldig_nokkel` et annet sted i lista. En skjult knapp kan aldri utløse byttet.
    Lister med flere feil kommer ikke fra serveren i dag; de settes inn med `evaluate`
    mens mock-porten holder svaret tilbake."""
    forespurte = apne(side, testserver)
    if omrade == "seksjon4":
        forste_analyse(side, testserver)
        knapp, boks, settes = "Generer nytt søknadsutkast", "#varsel-utkast", "utkastFeilet"
        id_ = "gaa-til-demo-utkast"
    else:
        lim_inn(side)
        knapp, boks, settes = "Analyser", "#varsel", "analyseFeilet"
        id_ = "gaa-til-demo"
    kall_for = len(testserver.kilde.kall)
    testserver.kilde.vent = threading.Event()
    side.get_by_role("button", name=knapp).click()
    vent_paa_kall(testserver, kall_for + 1, side)
    liste = [
        {"type": t, "felt": "cv", "grense": 10, "lengde": 11}
        if t == "for_lang"
        else {"type": t, "felt": None, "grense": None, "lengde": None}
        for t in feil
    ]
    assert side.evaluate(
        f"async (l) => (await import('/js/state.js')).{settes}(l)", liste
    ) is True  # fmt: skip
    expect(side.locator(boks)).to_be_visible()
    if vises:
        expect(side.locator(f"#{id_}")).to_be_visible()
    else:
        expect(side.locator(f"#{id_}")).to_be_hidden()
        side.evaluate(f"() => document.getElementById('{id_}').click()")
    byttet = side.evaluate("async () => (await import('/js/state.js')).hentTilstand().modus")
    if not vises:
        assert byttet == "vanlig"
        assert side.evaluate(
            "async () => (await import('/js/state.js')).gaaTilDemomodus()"
        ) is False  # fmt: skip
        assert "/api/demo" not in stier(forespurte)
    else:
        ga_til_demo(side, boks)
        expect(side.locator("#demobanner")).to_be_visible()
    testserver.kilde.vent.set()


def test_knappen_med_tastatur_og_stil(side, testserver):
    """P9 (steg 4): knappen er en sekundærknapp foran «Lukk», og den kan brukes med
    tastaturet. Varselboksen får fokus ved E2, og Tab går først til knappen."""
    apne(side, testserver)
    lim_inn(side)
    e2_ved_analyse(side, testserver)
    expect(side.locator("#varsel")).to_be_focused()
    knapp = side.locator("#gaa-til-demo")
    expect(knapp).to_have_class("knapp-sekundar")
    rekkefolge = side.evaluate(
        "() => [...document.querySelectorAll('#varsel button')].map((k) => k.id)"
    )
    assert rekkefolge.index("gaa-til-demo") < rekkefolge.index("lukk-varsel")
    side.keyboard.press("Tab")
    expect(knapp).to_be_focused()
    side.keyboard.press("Enter")
    expect(side.locator("#demobanner")).to_be_visible()
    expect(side.locator("#seksjon1-overskrift")).to_be_focused()
    assert tilstand(side)["modus"] == "demo"
