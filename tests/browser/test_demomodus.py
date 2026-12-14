"""Demomodus ved oppstart (Story 3.2, UX-tilstand M0).

Sporbarhet: FR-12, FR-13, FR-16, FR-17, FR-22, NFR-14, AD-5, UX-DR22, UX-DR24.
Serveren startes uten nøkkel (`demoserver`), med `_env_file=None` og en eksplisitt innsatt
mock-port. Fixturen feiler hvis porten blir kalt. Ingen KI-kall og ingen nøkkel.
"""

import pytest
from demodata import lag_datamappe
from playwright.sync_api import expect

pytestmark = pytest.mark.browser

HENT_TILSTAND = "async () => (await import('/js/state.js')).hentTilstand()"
BANNER = (
    "Demomodus – du ser lagrede svar for fiktive eksempler. Ingenting sendes til en "
    "AI-tjeneste. Vil du analysere egen tekst, trenger du vanlig modus med API-nøkkel "
    "(se README)."
)
LAAST = (
    "🔒 Feltene er låst i demomodus. Demomodus viser bare de forhåndsdefinerte "
    "testkombinasjonene. Slik analyserer du egen tekst: se «Vanlig modus» i README."
)
KREVER = "Krever vanlig modus med API-nøkkel."
FELT = ("#cv", "#annonse")


def apne(side, server):
    forespurte = []
    side.on("request", lambda r: forespurte.append(r.url))
    side.goto(server.opphav + "/")
    expect(side.locator("#demobanner")).to_be_visible()  # status er hentet
    return forespurte


def ki_kall(forespurte):
    return [
        u for u in forespurte if u.split("?")[0].endswith(("/api/analyse", "/api/soknadsutkast"))
    ]


def test_status_sier_demo(demoside, demoserver):
    svar = demoside.request.get(demoserver.opphav + "/api/status")
    assert svar.json()["modus"] == "demo"


def test_demobanneret_star_forst_og_kan_ikke_lukkes(demoside, demoserver):
    apne(demoside, demoserver)
    banner = demoside.locator("#demobanner")
    expect(banner).to_have_attribute("role", "status")
    expect(banner).to_have_text(BANNER)
    # Eksakt tekst uten normalisering av mellomrom (P3).
    assert banner.locator("p").evaluate("e => e.textContent") == BANNER
    expect(banner.locator("strong")).to_have_text("Demomodus")
    expect(banner.locator("button, a, [role=button]")).to_have_count(0)
    assert demoside.evaluate("document.body.firstElementChild.id") == "demobanner"
    # Over toppteksten: banneret kommer før headeren i dokumentet og på skjermen.
    assert demoside.evaluate(
        "document.getElementById('demobanner').compareDocumentPosition("
        "document.querySelector('header')) & Node.DOCUMENT_POSITION_FOLLOWING"
    )
    bannerboks = banner.bounding_box()
    toppboks = demoside.locator("#topptekst").bounding_box()
    assert bannerboks["y"] + bannerboks["height"] <= toppboks["y"]
    farger = banner.evaluate(
        "e => { const s = getComputedStyle(e); return [s.backgroundColor, "
        "s.borderBottomStyle, s.borderBottomWidth]; }"
    )
    assert farger == ["rgb(254, 243, 199)", "solid", "2px"]


def test_m0_seksjon1(demoside, demoserver):
    forespurte = apne(demoside, demoserver)

    expect(demoside.get_by_role("heading", name="1 Velg testkombinasjon")).to_be_visible()
    expect(demoside.locator("#laast-forklaring")).to_have_text(LAAST)
    # P7: ikonet leses ikke opp av skjermlesere.
    expect(demoside.locator("#laast-ikon")).to_have_attribute("aria-hidden", "true")
    expect(demoside.locator("#laast-ikon")).to_have_text("🔒")
    expect(demoside.locator("#laast-forklaring")).to_be_visible()
    for felt in FELT:
        lokator = demoside.locator(felt)
        expect(lokator).to_be_visible()
        expect(lokator).to_have_attribute("readonly", "")
        expect(lokator).to_have_value("")
        expect(lokator).to_have_attribute("placeholder", "")
        stil = lokator.evaluate("e => getComputedStyle(e).borderTopStyle")
        assert stil == "dashed"
        expect(demoside.locator(f"{felt}-teller")).to_be_hidden()

    vis = demoside.get_by_role("button", name="Vis analyse", exact=True)
    expect(vis).to_be_visible()
    expect(vis).to_be_disabled()
    paa_nytt = demoside.get_by_role("button", name="Analyser på nytt", exact=True)
    expect(paa_nytt).to_be_visible()
    expect(paa_nytt).to_be_disabled()
    expect(paa_nytt).to_have_accessible_description(KREVER)
    expect(demoside.locator("#demo-hjelp")).to_be_visible()
    expect(demoside.get_by_role("button", name="Analyser", exact=True)).to_have_count(0)

    # FR-22: ingen personvernboks i demomodus, og ingen hjelpetekst for vanlig modus.
    expect(demoside.locator("#personvern")).to_be_hidden()
    expect(demoside.locator("#analyser-hjelp")).to_be_hidden()
    expect(demoside.locator("#seksjon2")).to_be_hidden()
    assert ki_kall(forespurte) == []


def test_feltene_kan_ikke_endres(demoside, demoserver):
    """FR-17: skriving, innliming, sletting og innsetting som ved slipp endrer ingenting."""
    forespurte = apne(demoside, demoserver)
    for felt in FELT:
        lokator = demoside.locator(felt)
        lokator.click()
        demoside.keyboard.type("abc")
        demoside.keyboard.insert_text("limt inn")  # som innliming
        demoside.keyboard.press("Backspace")
        demoside.keyboard.press("Delete")
        # Standardhandlingen ved innliming og slipp av tekst er «insertText».
        lokator.evaluate("e => { e.focus(); document.execCommand('insertText', false, 'slipp'); }")
        expect(lokator).to_have_value("")
        # Selv om en endring skulle nå feltet, tegnes tilstandens tekst tilbake.
        lokator.evaluate(
            "e => { e.value = 'omgått'; e.dispatchEvent(new Event('input', { bubbles: true })); }"
        )
        expect(lokator).to_have_value("")
    tilstand = demoside.evaluate(HENT_TILSTAND)
    assert tilstand["felter"] == {"cv": "", "annonse": ""}
    assert ki_kall(forespurte) == []


def test_deaktiverte_knapper_gir_ingen_foresporsel(demoside, demoserver):
    """FR-16: ingen forespørsel til KI-rutene. Fixturen kontrollerer at porten ikke kalles."""
    forespurte = apne(demoside, demoserver)
    for navn in ("Vis analyse", "Analyser på nytt"):
        knapp = demoside.get_by_role("button", name=navn, exact=True)
        knapp.click(force=True)
        knapp.focus()
        demoside.keyboard.press("Enter")
        demoside.keyboard.press("Space")
    tilstand = demoside.evaluate(HENT_TILSTAND)
    assert tilstand["pagaende"] is None
    assert tilstand["analyse"] is None
    assert ki_kall(forespurte) == []


def test_tekst_fra_for_status_tommes_ved_oppstart(demoside, demoserver):
    """P1: den reelle oppstarten. `GET /api/status` holdes tilbake mens begge feltene fylles
    (modus er ukjent, så feltene kan redigeres). Når svaret slippes gjennom, tømmes både
    feltene på siden og tilstanden."""
    holdt = []
    demoside.route("**/api/status", lambda rute: holdt.append(rute))
    demoside.goto(demoserver.opphav + "/")
    demoside.wait_for_function("() => document.getElementById('seksjon1-tittel').textContent")
    assert len(holdt) == 1, "statuskallet ble ikke holdt tilbake"
    demoside.locator("#cv").fill("autofylt CV-tekst")
    demoside.locator("#annonse").fill("autofylt annonsetekst")
    for_ = demoside.evaluate(HENT_TILSTAND)
    assert for_["modus"] is None
    assert for_["felter"] == {"cv": "autofylt CV-tekst", "annonse": "autofylt annonsetekst"}
    expect(demoside.locator("#cv")).to_have_value("autofylt CV-tekst")
    expect(demoside.locator("#annonse")).to_have_value("autofylt annonsetekst")

    holdt[0].fallback()  # videre gjennom nettverksvernet i konteksten
    expect(demoside.locator("#demobanner")).to_be_visible()
    for felt in FELT:
        expect(demoside.locator(felt)).to_have_value("")
    etter = demoside.evaluate(HENT_TILSTAND)
    assert etter["modus"] == "demo"
    assert etter["felter"] == {"cv": "", "annonse": ""}


def test_demostatus_nullstiller_bekreftelse_og_feil(demoside, demoserver):
    """P1: bekreftelsen og feilen settes faktisk før byttet, og nullstilles av demostatusen."""
    apne(demoside, demoserver)
    resultat = demoside.evaluate(
        """async () => {
          const s = await import('/js/state.js');
          const grenser = s.hentTilstand().grenser;
          s.settStatus({ modus: 'vanlig', grenser });
          s.settFelt('cv', 'for kort');
          s.settFelt('annonse', 'for kort');
          s.settBekreftet(true);
          s.startAnalyse();  // gir lengdefeil (S0a), ingen forespørsel
          const for_ = s.hentTilstand();
          s.settStatus({ modus: 'demo', grenser });
          return { for_, etter: s.hentTilstand() };
        }"""
    )
    assert resultat["for_"]["bekreftet"] is True
    assert resultat["for_"]["feil"] is not None
    assert resultat["for_"]["feil"]["omrade"] == "seksjon1"
    assert resultat["for_"]["felter"] == {"cv": "for kort", "annonse": "for kort"}
    assert resultat["etter"]["bekreftet"] is False
    assert resultat["etter"]["feil"] is None
    assert resultat["etter"]["felter"] == {"cv": "", "annonse": ""}


def test_ukjent_modus_gir_ingen_analyse(demoside, demoserver):
    """P2: en ukjent modus i statussvaret tas ikke inn. Analyse og nytt utkast kan ikke
    startes, og ingen KI-forespørsel sendes."""
    grenser = demoside.request.get(demoserver.opphav + "/api/status").json()["grenser"]
    demoside.route(
        "**/api/status",
        lambda rute: rute.fulfill(json={"modus": "ukjent", "grenser": grenser}),
    )
    forespurte = []
    demoside.on("request", lambda r: forespurte.append(r.url))
    with demoside.expect_response("**/api/status"):
        demoside.goto(demoserver.opphav + "/")
    demoside.locator("#cv").fill("tekst")
    demoside.locator("#annonse").fill("tekst")
    knapp = demoside.get_by_role("button", name="Analyser", exact=True)
    expect(knapp).to_be_disabled()
    knapp.click(force=True)
    for id_ in ("#demobanner", "#laast-forklaring", "#vis-analyse", "#personvern"):
        expect(demoside.locator(id_)).to_be_hidden()
    resultat = demoside.evaluate(
        """async () => {
          const s = await import('/js/state.js');
          const t = s.hentTilstand();
          return { modus: t.modus, kanAnalysere: s.kanAnalysere(t),
                   kanGenerere: s.kanGenerere(t), start: s.startAnalyse(),
                   pagaende: s.hentTilstand().pagaende };
        }"""
    )
    assert resultat == {
        "modus": None,
        "kanAnalysere": False,
        "kanGenerere": False,
        "start": None,
        "pagaende": None,
    }
    assert ki_kall(forespurte) == []


def test_vanlig_modus_har_ingen_demoelementer(side, testserver):
    side.goto(testserver.opphav + "/")
    expect(side.locator("#personvern")).to_be_visible()  # status er hentet
    for id_ in ("#demobanner", "#laast-forklaring", "#vis-analyse", "#demo-hjelp"):
        expect(side.locator(id_)).to_be_hidden()
    expect(side.get_by_role("heading", name="1 Lim inn tekst")).to_be_visible()
    for felt in FELT:
        expect(side.locator(felt)).not_to_have_attribute("readonly", "")
        expect(side.locator(f"{felt}-teller")).to_be_visible()
    expect(side.get_by_role("button", name="Analyser", exact=True)).to_be_visible()


def test_uten_status_vises_ikke_banneret(demoside, demoserver):
    """Feiler `GET /api/status`, er modus ukjent: ingen banner og ingen demoelementer."""
    demoside.route("**/api/status", lambda rute: rute.abort())
    with demoside.expect_event("requestfailed", lambda r: r.url.endswith("/api/status")):
        demoside.goto(demoserver.opphav + "/")
    expect(demoside.get_by_role("heading", name="1 Lim inn tekst")).to_be_visible()
    for id_ in ("#demobanner", "#laast-forklaring", "#vis-analyse"):
        expect(demoside.locator(id_)).to_be_hidden()
    assert demoside.evaluate(HENT_TILSTAND)["modus"] is None


@pytest.fixture
def demodatamappe(request, tmp_path):
    """Repoets egne data (`None`), eller med `indirect` en datamappe der alle seks står i
    `mangler.json`."""
    if getattr(request, "param", None) != "alle_mangler":
        return None
    poster = [
        {"testkombinasjon": f"T{n}", "evaluering_id": "TESTFIXTURE", "antall_forsok": 3}
        for n in range(1, 7)
    ]
    return lag_datamappe(tmp_path, mangler=poster)


@pytest.mark.parametrize("demodatamappe", ["alle_mangler"], indirect=True)
def test_informasjonslinjen_bytter_mellom_utilgjengelige(demoside, demoserver):
    """P5 (Story 3.3, steg 4): alle seks er utilgjengelige (konstruert datamappe med alle i
    `mangler.json`; repoets egne data har ekte svar fra Story 4.6). Meldingen oppdateres til
    riktig T{n} ved hvert bytte. Kontrollerer DOM og ARIA, ikke faktisk opplesning i en
    skjermleser."""
    apne(demoside, demoserver)
    melding = demoside.locator("#ingen-lagret")
    knapp = demoside.get_by_role("button", name="Vis analyse", exact=True)
    for id_ in ("T1", "T3", "T6", "T2"):
        demoside.locator(f'.test-option[data-id="{id_}"]').click()
        expect(melding.locator("strong")).to_have_text(
            f"Det finnes ikke noe gyldig lagret svar for {id_}."
        )
        expect(knapp).to_be_disabled()
        expect(knapp).to_have_attribute("aria-describedby", "ingen-lagret")
    expect(demoside.locator(".test-option-status")).to_have_count(6)
