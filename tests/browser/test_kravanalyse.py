"""Seksjon 2 og lastetilstand (Story 1.5: UX-tilstand S1, S2, S2a, fokus og tastatur).

Mock-porten styres per test: `rasvar` gir et bestemt svar, `vent` holder svaret
tilbake slik at S1 kan kontrolleres, og `feil` gir en feil fra porten.
"""

import json
import threading
import time

import pytest
from mockkilde import lag_rasvar, les_mockdata
from playwright.sync_api import expect

from app.core.feil import KIFeil

pytestmark = pytest.mark.browser

CV = les_mockdata("fiktiv_cv.txt")
ANNONSE = les_mockdata("fiktiv_annonse.txt")
ENGELSK = json.loads(les_mockdata("analysesvar_engelsk.json"))
HENT_TILSTAND = "async () => (await import('/js/state.js')).hentTilstand()"
FORKLARING = [
    "✓ Dekket KI-en vurderer kravet som oppfylt, og kildehenvisningen er bekreftet i CV-teksten.",
    "? Ikke oppgitt CV-teksten sier ingenting som avgjør om kravet er oppfylt – har du "
    "kompetansen, kan du legge den til og analysere på nytt",
    "✕ Mangler CV-teksten viser at kravet ikke er oppfylt",
]
LASTER = "Analyserer CV-teksten mot stillingsannonsen. Dette kan ta opptil ett minutt."


def svar(data: dict):
    return lag_rasvar(json.dumps(data, ensure_ascii=False))


def klar(side, testserver, annonse=ANNONSE):
    side.goto(testserver.opphav + "/")
    side.get_by_label("CV-tekst").fill(CV)
    side.get_by_label("Annonsetekst").fill(annonse)
    side.get_by_label("Jeg har lest informasjonen").check()


def analyser(side):
    side.get_by_role("button", name="Analyser").click()


def rader(side, gruppe):
    return side.locator(f"section[aria-labelledby='kravgruppe-{gruppe}'] tbody tr")


def test_s2_tabeller_gruppert_i_svarets_rekkefolge_uten_oversettelse(side, testserver):
    """Engelsk mocksvar med vekslende kravtyper: K1 skal, K2 ønsket, K3 skal, K4 ønsket, K5 skal."""
    testserver.kilde.rasvar = svar(ENGELSK)
    klar(side, testserver, annonse=les_mockdata("fiktiv_annonse_engelsk.txt"))
    analyser(side)

    seksjon = side.locator("#seksjon2")
    expect(seksjon).to_be_visible()
    expect(side.locator("#statusforklaring li")).to_have_text(FORKLARING)

    tabeller = seksjon.get_by_role("table")
    expect(tabeller).to_have_count(2)
    expect(side.get_by_role("table", name="Skal-krav")).to_be_visible()
    expect(side.get_by_role("table", name="Ønskede kvalifikasjoner")).to_be_visible()
    for i in range(2):
        hode = tabeller.nth(i).locator("thead th")
        expect(hode).to_have_text(["Annonsekrav", "Status", "Kildehenvisning fra CV-en"])
        for j in range(3):
            expect(hode.nth(j)).to_have_attribute("scope", "col")

    krav = ENGELSK["krav"]
    skal = [k for k in krav if k["kravtype"] == "skal_krav"]
    onsket = [k for k in krav if k["kravtype"] == "onsket_kvalifikasjon"]
    for gruppe, forventet in (("skal_krav", skal), ("onsket_kvalifikasjon", onsket)):
        r = rader(side, gruppe)
        expect(r).to_have_count(len(forventet))
        # Rekkefølgen innenfor gruppen er svarets; teksten er uoversatt.
        expect(r.locator(".kravtekst")).to_have_text([k["tekst"] for k in forventet])
        for i, k in enumerate(forventet):
            expect(r.nth(i).locator(".status-badge")).to_have_count(1)
            kilde = r.nth(i).locator("td.kilde")
            if k["status"] == "dekket":
                expect(kilde).to_have_text(f"«{k['kildehenvisning']}»")
                stil = r.nth(i).locator(".sitat").evaluate("e => getComputedStyle(e).fontStyle")
                assert stil == "italic"
            else:
                expect(kilde).to_have_text("–")

    expect(rader(side, "skal_krav").nth(0).locator(".status-badge")).to_have_text("✓ Dekket")
    expect(rader(side, "skal_krav").nth(2).locator(".status-badge")).to_have_text("? Ikke oppgitt")
    # Ingen poengsum, opptelling, prosent, sortering eller filtrering.
    tekst = seksjon.inner_text()
    assert "%" not in tekst
    for ord_ in ("poeng", "score", "av 5", "Sorter", "Filtrer"):
        assert ord_ not in tekst
    expect(seksjon.locator("button, select, input")).to_have_count(0)
    expect(seksjon.locator("h3")).to_have_text(["Skal-krav", "Ønskede kvalifikasjoner"])
    expect(side.locator("#statusforklaring")).to_have_attribute("role", "list")


def test_mangler_vises_med_merke_og_strek(side, testserver):
    klar(side, testserver)
    analyser(side)
    rad = rader(side, "onsket_kvalifikasjon").nth(0)  # K4 i mockdataene er «mangler»
    expect(rad.locator(".status-badge")).to_have_text("✕ Mangler")
    expect(rad.locator("td.kilde")).to_have_text("–")


def test_s2a_tom_gruppe(side, testserver):
    data = json.loads(les_mockdata("analysesvar_med_utkast.json"))
    data["krav"] = [k for k in data["krav"] if k["kravtype"] == "skal_krav"]
    data["forslag"] = [f for f in data["forslag"] if set(f["krav_ider"]) <= {"K1", "K2", "K3"}]
    testserver.kilde.rasvar = svar(data)
    klar(side, testserver)
    analyser(side)
    gruppe = side.locator("section[aria-labelledby='kravgruppe-onsket_kvalifikasjon']")
    expect(gruppe.locator(".tom-tekst")).to_have_text(
        "Stillingsannonsen har ingen ønskede kvalifikasjoner."
    )
    expect(gruppe.get_by_role("table")).to_have_count(0)
    expect(rader(side, "skal_krav")).to_have_count(len(data["krav"]))


def test_s2a_ingen_annonsekrav(side, testserver):
    testserver.kilde.rasvar = svar({"krav": [], "forslag": [], "soknadsutkast": "Fiktivt."})
    klar(side, testserver)
    analyser(side)
    expect(side.locator("#kravgrupper")).to_have_text(
        "Fant ingen annonsekrav i annonseteksten. Kontroller at du har limt inn hele "
        "stillingsannonsen."
    )
    expect(side.locator("#seksjon2").get_by_role("table")).to_have_count(0)
    expect(side.locator("#statusforklaring li")).to_have_count(3)


def vent_pa_kall(testserver, antall):
    """Venter til mock-porten har fått `antall` kall (forespørselen er asynkron)."""
    frist = time.monotonic() + 5
    while len(testserver.kilde.kall) < antall and time.monotonic() < frist:
        time.sleep(0.02)
    assert len(testserver.kilde.kall) == antall


def test_s1_lastetilstand_og_ny_analyse(side, testserver):
    foresporsler = []
    side.on(
        "request",
        lambda r: foresporsler.append(r.url) if r.url.endswith("/api/analyse") else None,
    )
    klar(side, testserver)
    analyser(side)
    expect(side.locator("#statuslinje")).to_have_text("Analysen er ferdig.")
    for_rader = side.locator("#kravgrupper tbody tr").all_inner_texts()

    testserver.kilde.vent = threading.Event()
    knapp = side.locator("#analyser")
    knapp.click()
    statuslinje = side.locator("#statuslinje")
    expect(statuslinje).to_have_text(LASTER)
    expect(statuslinje).to_have_attribute("aria-live", "polite")
    expect(side.locator("#spinner")).to_be_visible()
    expect(knapp).to_have_text("Analyserer …")
    expect(knapp).to_be_disabled()
    expect(side.get_by_label("CV-tekst")).to_have_attribute("readonly", "")
    expect(side.get_by_label("Annonsetekst")).to_have_attribute("readonly", "")
    # Tidligere resultater står uendret mens kallet pågår.
    assert side.locator("#kravgrupper tbody tr").all_inner_texts() == for_rader
    # En ny analyse kan ikke startes samtidig: verken via tilstanden eller brukerens vei.
    vent_pa_kall(testserver, 2)
    assert side.evaluate("async () => (await import('/js/state.js')).startAnalyse()") is None
    knapp.click(force=True)
    knapp.press("Enter")
    # Brukeren flytter selv fokus under kallet; det skal ikke overstyres (R1).
    cv = side.get_by_label("CV-tekst")
    cv.focus()

    testserver.kilde.vent.set()
    expect(statuslinje).to_have_text("Analysen er oppdatert. Søknadsutkastet ditt er beholdt.")
    expect(side.locator("#spinner")).to_be_hidden()
    expect(knapp).to_have_text("Analyser på nytt")
    expect(cv).not_to_have_attribute("readonly", "")
    expect(cv).to_be_focused()
    # Like mange HTTP-forespørsler som kall til porten: to (R5).
    assert len(testserver.kilde.kall) == 2
    assert len(foresporsler) == 2


def test_feil_under_analyse_lar_resultatene_sta(side, testserver):
    klar(side, testserver)
    analyser(side)
    for_rader = side.locator("#kravgrupper tbody tr").all_inner_texts()
    testserver.kilde.feil = KIFeil("tjenestefeil")
    knapp = side.locator("#analyser")
    knapp.focus()
    side.keyboard.press("Enter")
    vent_pa_kall(testserver, 2)
    expect(knapp).to_be_enabled()
    tilstand = side.evaluate(HENT_TILSTAND)
    assert tilstand["feil"] == {
        "omrade": "seksjon1",
        "feil": [{"type": "tjenestefeil", "felt": None, "grense": None, "lengde": None}],
    }
    expect(side.locator("#statuslinje")).to_have_text("")
    expect(side.locator("#spinner")).to_be_hidden()
    assert side.locator("#kravgrupper tbody tr").all_inner_texts() == for_rader
    # Ingen feltfeil: fokus faller ikke til siden. Fra Story 1.7 går det til
    # varselboksen (UX-DR20) i stedet for tilbake til knappen (R1 i Story 1.5).
    expect(side.locator("#varsel")).to_be_focused()


def test_feltfeil_har_forrang_for_fokus_og_toemmer_statuslinjen(side, testserver):
    klar(side, testserver)
    analyser(side)
    statuslinje = side.locator("#statuslinje")
    expect(statuslinje).to_have_text("Analysen er ferdig.")
    # Endret felt: meldingen gjelder ikke lenger teksten i feltene (R3).
    cv = side.get_by_label("CV-tekst")
    cv.fill("For kort CV-tekst.")
    expect(statuslinje).to_have_text("")
    # Lengdefeil: fokus til feltet, statuslinjen forblir tom, resultatene står.
    knapp = side.locator("#analyser")
    knapp.focus()
    side.keyboard.press("Enter")
    expect(cv).to_be_focused()
    expect(statuslinje).to_have_text("")
    expect(side.locator("#kravgrupper tbody tr")).to_have_count(5)
    assert len(testserver.kilde.kall) == 1


def test_fjernet_bekreftelse_tommer_statuslinjen(side, testserver):
    """R3: meldingen forsvinner når bekreftelsen fjernes; resultatene står (UX: Personvernboks)."""
    klar(side, testserver)
    analyser(side)
    statuslinje = side.locator("#statuslinje")
    expect(statuslinje).to_have_text("Analysen er ferdig.")
    avkrysning = side.get_by_label("Jeg har lest informasjonen")
    avkrysning.uncheck()
    expect(statuslinje).to_have_text("")
    expect(side.locator("#analyser")).to_be_disabled()
    expect(side.locator("#kravgrupper tbody tr")).to_have_count(5)
    assert (
        side.evaluate(
            "async () => { const s = await import('/js/state.js'); "
            "return s.statusmelding(s.hentTilstand()); }"
        )
        is None
    )


def test_statusmelding_skiller_beholdt_og_nytt_utkast(side, testserver):
    """R2: «oppdatert» bare når et eksisterende utkast ble beholdt."""
    klar(side, testserver)
    meldinger = side.evaluate(
        """async () => {
          const s = await import('/js/state.js');
          const resultat = (utkast) => ({
            krav: [], forslag: [], antall_nedgradert: 0, metadata: {}, soknadsutkast: utkast,
          });
          const ut = [];
          // 1. Første analyse uten utkast i svaret.
          let f = s.startAnalyse();
          s.analyseFullfort(resultat(null), f);
          ut.push([f.med_utkast, s.statusmelding(s.hentTilstand())]);
          // 2. Utkastet lages for første gang: ingenting ble «beholdt».
          f = s.startAnalyse();
          s.analyseFullfort(resultat('Nytt utkast.'), f);
          ut.push([f.med_utkast, s.statusmelding(s.hentTilstand())]);
          // 3. Eksisterende utkast beholdes.
          f = s.startAnalyse();
          s.analyseFullfort(resultat(null), f);
          ut.push([f.med_utkast, s.statusmelding(s.hentTilstand())]);
          return ut;
        }"""
    )
    assert meldinger == [[True, "ferdig"], [True, "ferdig"], [False, "oppdatert"]]
    expect(side.locator("#statuslinje")).to_have_text(
        "Analysen er oppdatert. Søknadsutkastet ditt er beholdt."
    )
    assert testserver.kilde.kall == []


def test_redusert_bevegelse_stopper_ringen(side, testserver):
    side.emulate_media(reduced_motion="reduce")
    klar(side, testserver)
    testserver.kilde.vent = threading.Event()
    analyser(side)
    spinner = side.locator("#spinner")
    expect(spinner).to_be_visible()
    assert spinner.evaluate("e => getComputedStyle(e).animationName") == "none"
    testserver.kilde.vent.set()
    expect(spinner).to_be_hidden()


def test_fokus_og_rulling_bare_etter_forste_analyse(side, testserver):
    side.set_viewport_size({"width": 1280, "height": 600})
    klar(side, testserver)
    analyser(side)
    overskrift = side.locator("#kravanalyse-overskrift")
    expect(overskrift).to_be_focused()
    expect(overskrift).to_have_attribute("tabindex", "-1")
    expect(side.locator("#statuslinje")).to_have_text("Analysen er ferdig.")
    assert side.evaluate("window.scrollY") > 0
    # Overskriften er rullet inn i vinduet (siden kan ikke rulle forbi bunnen).
    boks = overskrift.evaluate(
        "e => { const r = e.getBoundingClientRect(); return [r.top, r.bottom]; }"
    )
    assert 0 <= boks[0] and boks[1] <= 600

    # Feltene står uendret og kan endres (FR-1).
    cv = side.get_by_label("CV-tekst")
    expect(cv).to_have_value(CV)
    expect(cv).to_be_editable()

    # Senere analyse: fokus og rulleposisjon står.
    # Fokuset flyttes til knappen (som kan rulle litt); posisjonen da skal stå.
    knapp = side.locator("#analyser")
    knapp.focus()
    for_y = side.evaluate("window.scrollY")
    side.keyboard.press("Enter")
    expect(side.locator("#statuslinje")).to_have_text(
        "Analysen er oppdatert. Søknadsutkastet ditt er beholdt."
    )
    expect(knapp).to_be_focused()
    # Liten toleranse for nettleserens scroll anchoring når oppsettet endres under kallet.
    assert abs(side.evaluate("window.scrollY") - for_y) <= 2


def test_tastaturflyt_gjennom_kjerneflyten(side, testserver):
    side.goto(testserver.opphav + "/")
    expect(side.locator("#personvern")).to_be_visible()
    side.keyboard.press("Tab")
    expect(side.get_by_label("CV-tekst")).to_be_focused()
    side.keyboard.insert_text(CV)
    side.keyboard.press("Tab")
    expect(side.get_by_label("Annonsetekst")).to_be_focused()
    side.keyboard.insert_text(ANNONSE)
    side.keyboard.press("Tab")
    avkrysning = side.get_by_label("Jeg har lest informasjonen")
    expect(avkrysning).to_be_focused()
    side.keyboard.press("Space")
    expect(avkrysning).to_be_checked()
    side.keyboard.press("Tab")
    expect(side.locator("#analyser")).to_be_focused()
    side.keyboard.press("Enter")
    expect(side.locator("#kravanalyse-overskrift")).to_be_focused()
    assert len(testserver.kilde.kall) == 1
