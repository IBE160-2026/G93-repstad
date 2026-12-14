"""Visning av lagrede svar i demomodus (Story 3.5, M1, M2, feilmeldinger i demomodus).

Sporbarhet: FR-15 (teknisk), FR-16, FR-17, AD-18, UX-DR16, 19, 25–27.
Serveren startes uten nøkkel (`demoserver`), med `_env_file=None` og en eksplisitt innsatt
mock-port som feiler testen hvis den kalles. Ingen KI-kall og ingen nøkkel.

Alle lagrede svar her er **konstruerte testfixtures** (`tests/mockdata/demofiler/T1.json`
og varianter laget i `tmp_path`), ikke KI-svar. At visningen virker med dem, viser at
demomodus fungerer teknisk. De ekte lagrede svarene fra E1 testes i
`test_vis_ekte_lagret.py` (Story 4.6).

Datamappen: T1 er fixturen, T2 og T5 er konstruerte varianter, T3 er en tom plassholder
(står som tilgjengelig, men består ikke kontrollen), og T4 og T6 er utilgjengelige.
"""

import json
from urllib.parse import urlsplit

import pytest
from demodata import DEMOFILER, TESTDATA, lag_datamappe, skriv_konstruert_variant
from demotekster import (
    DIALOG_TEKST,
    DIALOG_TITTEL,
    FEIL_I_APPEN,
    INGEN_KONTAKT,
    KREVER,
    MANGLER_T5,
    METADATA_T1,
    UGYLDIG_T3,
)
from mockkilde import les_mockdata
from playwright.sync_api import expect

pytestmark = pytest.mark.browser

HENT_TILSTAND = "async () => (await import('/js/state.js')).hentTilstand()"
FIXTURE = json.loads((DEMOFILER / "T1.json").read_text(encoding="utf-8"))
UTKAST_T1 = json.loads(FIXTURE["rasvar_tekst"])["soknadsutkast"]
KOMBINASJONER = json.loads((TESTDATA / "testkombinasjoner.json").read_text(encoding="utf-8"))
BANNER = "Demomodus"
STUB_UTKLIPP = """() => {
  window.__kopiert = [];
  Object.defineProperty(navigator, "clipboard", { configurable: true, value: {
    writeText(tekst) { window.__kopiert.push(tekst); return Promise.resolve(); },
  }});
}"""
TILLATTE_API = {"/api/status", "/api/demo"} | {f"/api/demo/T{n}" for n in range(1, 7)}


@pytest.fixture
def demodatamappe(tmp_path):
    datamappe = lag_datamappe(tmp_path, tilgjengelige=("T3",), demofiler=("T1",))
    skriv_konstruert_variant(datamappe, "T2")
    skriv_konstruert_variant(datamappe, "T5")
    return datamappe


def tekst(id_: str, felt: str) -> str:
    rad = next(r for r in KOMBINASJONER if r["id"] == id_)
    return (TESTDATA / rad[f"{felt}_fil"]).read_bytes().decode("utf-8")


def apne(side, server) -> list:
    """Åpner siden og samler alle forespørsler (Playwright-`Request`) fra og med nå."""
    forespurte = []
    side.on("request", lambda r: forespurte.append(r))
    side.goto(server.opphav + "/")
    expect(side.locator("#demoliste")).to_be_visible()
    return forespurte


def api_kall(forespurte) -> list[str]:
    stier = [urlsplit(r.url).path for r in forespurte]
    return [s for s in stier if s.startswith("/api/")]


def lagret_kall(forespurte) -> list[str]:
    return [p for p in api_kall(forespurte) if p.startswith("/api/demo/")]


def tilstand(side) -> dict:
    return side.evaluate(HENT_TILSTAND)


def vis_analyse(side):
    return side.get_by_role("button", name="Vis analyse", exact=True)


def velg(side, id_):
    side.locator(f'.test-option[data-id="{id_}"]').click()


def dialog(side):
    return side.locator("#erstatt-dialog")


def utkastfelt(side):
    return side.locator("#utkast")


def vis(side, id_):
    """Velger `id_` og viser det lagrede svaret (uten redigert utkast)."""
    velg(side, id_)
    vis_analyse(side).click()
    expect(side.locator("#metadata")).to_contain_text(f"Lagret svar, ikke fasit. {id_} ·")


def resultater(side) -> dict:
    t = tilstand(side)
    return {"analyse": t["analyse"], "utkast": t["utkast"], "vist": t["demo"]["vist"]}


def vent_paa(side, ventende: list, frist_s: float = 5.0) -> None:
    """Venter til en holdt forespørsel har nådd ruten (ingen fast ventetid på svaret, P7)."""
    for _ in range(int(frist_s * 50)):
        if ventende:
            return
        side.wait_for_timeout(20)
    raise AssertionError("forespørselen nådde aldri ruten")


def sjekk_ingen_ki(forespurte, server) -> None:
    """Ingen KI-kall (FR-16, P6 i steg 4), kontrollert to steder:

    - nettverket: bare demorutene er kalt, alle med GET og uten kropp, så ingen
      brukertekst sendes;
    - mock-porten på serveren er ikke kalt (også kontrollert av `demoserver` ved slutt).
    """
    assert set(api_kall(forespurte)) <= TILLATTE_API, api_kall(forespurte)
    for r in forespurte:
        assert r.method == "GET", (r.method, r.url)
        assert r.post_data is None, r.url
    assert server.kilde.kall == [], server.kilde.kall


# --- M1 --------------------------------------------------------------------------------


def test_m1_viser_lagret_svar_med_metadata_og_uten_ki(demoside, demoserver):
    forespurte = apne(demoside, demoserver)
    poster = []
    demoside.on("request", lambda r: poster.append(r.method) if r.method != "GET" else None)
    velg(demoside, "T1")
    vis_analyse(demoside).click()
    metadata = demoside.locator("#metadata")
    expect(metadata).to_have_text(METADATA_T1)
    expect(metadata.locator("strong")).to_have_text("Lagret svar, ikke fasit.")
    expect(metadata).to_have_class("metadata-line")
    # Metadatalinjen står øverst i seksjon 2, rett under overskriften.
    forste = demoside.evaluate(
        "() => document.querySelector('#seksjon2 > h2').nextElementSibling.id"
    )
    assert forste == "metadata"
    # Seksjon 2–4 vises med de eksisterende komponentene; K6 er nedgradert av kildekontrollen.
    for seksjon in ("#seksjon2", "#seksjon3", "#seksjon4"):
        expect(demoside.locator(seksjon)).to_be_visible()
    expect(demoside.locator("#kravgrupper tbody tr")).to_have_count(7)
    expect(demoside.locator("#kravgrupper")).to_contain_text(
        "Kildehenvisningen kunne ikke bekreftes i CV-teksten"
    )
    expect(utkastfelt(demoside)).to_have_value(UTKAST_T1)
    assert utkastfelt(demoside).input_value().startswith("KONSTRUERT TESTFIXTURE")
    # Ingen lasteindikator og ingen statusmelding (beslutningspunkt 2).
    expect(demoside.locator("#spinner")).to_be_hidden()
    expect(demoside.locator("#statuslinje")).to_have_text("")
    # Rulling og fokus som S2.
    expect(demoside.locator("#kravanalyse-overskrift")).to_be_focused()
    t = tilstand(demoside)
    assert t["demo"]["vist"] == "T1"
    assert t["demo"]["henter"] is None
    assert t["analysert_input"] is None
    assert t["utkast"]["basert_paa_forrige_analyse"] is False
    assert t["utkast"]["generert_tekst"] == t["utkast"]["tekst"]
    assert t["analyse"]["metadata"]["kilde"] == "lagret"
    assert lagret_kall(forespurte) == ["/api/demo/T1"]
    assert poster == []
    sjekk_ingen_ki(forespurte, demoserver)
    # «Vis analyse» er deaktivert når kombinasjonen allerede vises.
    expect(vis_analyse(demoside)).to_be_disabled()


def test_m1_ki_handlinger_deaktivert_med_forklaring_og_banner(demoside, demoserver):
    forespurte = apne(demoside, demoserver)
    vis(demoside, "T1")
    expect(demoside.locator("#demobanner")).to_be_visible()
    expect(demoside.locator("#demobanner")).to_contain_text(BANNER)
    analyser = demoside.get_by_role("button", name="Analyser på nytt")
    expect(analyser).to_be_disabled()
    expect(analyser).to_have_attribute("aria-describedby", "demo-hjelp")
    expect(demoside.locator("#demo-hjelp")).to_have_text(KREVER)
    generer = demoside.get_by_role("button", name="Generer nytt søknadsutkast")
    expect(generer).to_be_visible()
    expect(generer).to_be_disabled()
    expect(generer).to_have_attribute("aria-describedby", "generer-demo-hjelp")
    expect(demoside.locator("#generer-demo-hjelp")).to_be_visible()
    expect(demoside.locator("#generer-demo-hjelp")).to_have_text(KREVER)
    # Merket «Basert på forrige analyse» vises aldri i demo.
    expect(demoside.locator("#utkast-merke")).to_be_hidden()
    expect(demoside.locator("#utkast-info")).to_be_hidden()
    # Klikk på de deaktiverte knappene gir ingen kall.
    generer.click(force=True)
    analyser.click(force=True)
    sjekk_ingen_ki(forespurte, demoserver)
    assert lagret_kall(forespurte) == ["/api/demo/T1"]


def test_m1_utkastet_kan_redigeres_og_kopieres(demoside, demoserver):
    forespurte = apne(demoside, demoserver)
    demoside.evaluate(STUB_UTKLIPP)
    vis(demoside, "T1")
    utkastfelt(demoside).fill("Mitt redigerte utkast")
    assert tilstand(demoside)["utkast"]["tekst"] == "Mitt redigerte utkast"
    demoside.get_by_role("button", name="Kopier søknadsutkast").click()
    expect(demoside.locator("#kopier-status")).to_have_text("Kopiert ✓")
    assert demoside.evaluate("() => window.__kopiert") == ["Mitt redigerte utkast"]
    expect(demoside.locator("#utkast-merke")).to_be_hidden()
    sjekk_ingen_ki(forespurte, demoserver)


def test_lagret_svar_vises_ikke_i_vanlig_modus(side, testserver):
    """Metadatalinjen og forklaringen ved «Generer» hører bare til demomodus, også etter
    en analyse og et nytt utkast i vanlig modus (P2, steg 4). Mock-port, falsk nøkkel."""
    side.goto(testserver.opphav + "/")
    expect(side.locator("#metadata")).to_be_hidden()
    expect(side.locator("#generer-demo-hjelp")).to_be_hidden()
    side.get_by_label("CV-tekst").fill(les_mockdata("fiktiv_cv.txt"))
    side.get_by_label("Annonsetekst").fill(les_mockdata("fiktiv_annonse.txt"))
    side.get_by_label("Jeg har lest informasjonen").check()
    side.get_by_role("button", name="Analyser").click()
    expect(side.locator("#statuslinje")).to_have_text("Analysen er ferdig.")
    assert side.evaluate(HENT_TILSTAND)["analyse"]["metadata"] is not None
    expect(side.locator("#metadata")).to_be_hidden()
    expect(side.locator("#generer-demo-hjelp")).to_be_hidden()
    generer = side.get_by_role("button", name="Generer nytt søknadsutkast")
    expect(generer).to_be_enabled()
    assert generer.get_attribute("aria-describedby") != "generer-demo-hjelp"
    generer.click()
    expect(side.locator("#statuslinje-utkast")).to_have_text("Nytt søknadsutkast er laget.")
    expect(side.locator("#metadata")).to_be_hidden()
    expect(side.locator("#generer-demo-hjelp")).to_be_hidden()
    # Teksten står bare i de skjulte hjelpeelementene for demomodus.
    expect(side.locator("#demo-hjelp")).to_be_hidden()
    expect(side.get_by_text(KREVER).locator("visible=true")).to_have_count(0)


# --- M2 --------------------------------------------------------------------------------


def test_m2_uredigert_bytter_uten_dialog(demoside, demoserver):
    forespurte = apne(demoside, demoserver)
    vis(demoside, "T1")
    velg(demoside, "T2")
    # Valget fyller bare feltene; resultatene er uendret til «Vis analyse».
    expect(demoside.locator("#cv")).to_have_value(tekst("T2", "cv"))
    expect(demoside.locator("#metadata")).to_contain_text("T1 ·")
    vis_analyse(demoside).click()
    expect(dialog(demoside)).not_to_be_visible()
    expect(demoside.locator("#metadata")).to_contain_text("Lagret svar, ikke fasit. T2 ·")
    expect(demoside.locator("#demobanner")).to_be_visible()
    expect(demoside.locator("#kravanalyse-overskrift")).to_be_focused()
    assert tilstand(demoside)["demo"]["vist"] == "T2"
    assert lagret_kall(forespurte) == ["/api/demo/T1", "/api/demo/T2"]
    sjekk_ingen_ki(forespurte, demoserver)


@pytest.mark.parametrize("maate", ["behold", "esc", "utenfor"])
def test_m2_redigert_behold_setter_valget_tilbake(demoside, demoserver, maate):
    forespurte = apne(demoside, demoserver)
    vis(demoside, "T1")
    utkastfelt(demoside).fill("Mitt redigerte utkast")
    for_ = resultater(demoside)
    velg(demoside, "T2")
    vis_analyse(demoside).click()
    expect(dialog(demoside)).to_be_visible()
    expect(dialog(demoside).get_by_role("heading")).to_have_text(DIALOG_TITTEL)
    expect(dialog(demoside).locator("#erstatt-tekst")).to_have_text(DIALOG_TEKST)
    expect(demoside.locator("#demobanner")).to_be_visible()
    behold = demoside.get_by_role("button", name="Behold mitt utkast")
    expect(behold).to_be_focused()
    if maate == "behold":
        behold.click()
    elif maate == "esc":
        demoside.keyboard.press("Escape")
    else:
        demoside.mouse.click(5, 5)
    expect(dialog(demoside)).not_to_be_visible()
    # Valget og feltene er tilbake på T1; resultatene og utkastet er uendret.
    expect(demoside.locator("#testkombinasjon-T1")).to_be_checked()
    expect(demoside.locator("#testkombinasjon-T1")).to_be_focused()
    expect(demoside.locator("#cv")).to_have_value(tekst("T1", "cv"))
    expect(demoside.locator("#annonse")).to_have_value(tekst("T1", "annonse"))
    expect(utkastfelt(demoside)).to_have_value("Mitt redigerte utkast")
    assert resultater(demoside) == for_
    assert tilstand(demoside)["demo"]["valgt"] == "T1"
    expect(vis_analyse(demoside)).to_be_disabled()
    assert lagret_kall(forespurte) == ["/api/demo/T1"]
    sjekk_ingen_ki(forespurte, demoserver)


def test_m2_redigert_erstatt_viser_ny_kombinasjon(demoside, demoserver):
    forespurte = apne(demoside, demoserver)
    vis(demoside, "T1")
    utkastfelt(demoside).fill("Mitt redigerte utkast")
    velg(demoside, "T2")
    vis_analyse(demoside).click()
    demoside.get_by_role("button", name="Erstatt").click()
    expect(demoside.locator("#metadata")).to_contain_text("Lagret svar, ikke fasit. T2 ·")
    expect(utkastfelt(demoside)).to_have_value(UTKAST_T1)  # varianten har samme utkast
    t = tilstand(demoside)
    assert t["demo"]["vist"] == "T2"
    assert t["utkast"]["tekst"] == t["utkast"]["generert_tekst"]
    assert t["utkast"]["basert_paa_forrige_analyse"] is False
    # Sitatene fra CV1 står ikke i CV2: kildekontrollen nedgraderer de dekkede kravene.
    assert t["analyse"]["antall_nedgradert"] >= 1
    assert lagret_kall(forespurte) == ["/api/demo/T1", "/api/demo/T2"]
    sjekk_ingen_ki(forespurte, demoserver)


@pytest.mark.parametrize("feil", ["ugyldig", "ingen_kontakt"])
def test_m2_feil_etter_erstatt_beholder_redigert_utkast_og_resultater(demoside, demoserver, feil):
    """Erstatning skjer først etter et vellykket og validert svar."""
    forespurte = apne(demoside, demoserver)
    vis(demoside, "T1")
    utkastfelt(demoside).fill("Mitt redigerte utkast")
    for_ = resultater(demoside)
    if feil == "ugyldig":
        kropp = {"feil": [{"type": "lagret_svar_ugyldig", "felt": None, "grense": None,
                           "lengde": None}]}  # fmt: skip
        demoside.route(
            "**/api/demo/T2",
            lambda r: r.fulfill(
                status=500, content_type="application/json", body=json.dumps(kropp)
            ),
        )
    else:
        demoside.route("**/api/demo/T2", lambda r: r.abort())
    velg(demoside, "T2")
    vis_analyse(demoside).click()
    demoside.get_by_role("button", name="Erstatt").click()
    varsel = demoside.locator("#varsel")
    expect(varsel).to_be_visible()
    expect(varsel).to_be_focused()
    forventet = "Det lagrede svaret for T2 kan ikke vises" if feil == "ugyldig" else INGEN_KONTAKT
    expect(varsel).to_contain_text(forventet)
    expect(utkastfelt(demoside)).to_have_value("Mitt redigerte utkast")
    # P1: resultatene gjelder fortsatt T1 (metadatalinjen uendret), mens valget og feltene
    # står på T2, som i M2 ellers. «Vis analyse» er aktiv for et nytt forsøk.
    expect(demoside.locator("#metadata")).to_have_text(METADATA_T1)
    expect(demoside.locator("#testkombinasjon-T2")).to_be_checked()
    expect(demoside.locator("#cv")).to_have_value(tekst("T2", "cv"))
    expect(demoside.locator("#annonse")).to_have_value(tekst("T2", "annonse"))
    expect(vis_analyse(demoside)).to_be_enabled()
    assert resultater(demoside) == for_
    assert tilstand(demoside)["demo"]["henter"] is None
    assert lagret_kall(forespurte) == ["/api/demo/T1", "/api/demo/T2"]
    sjekk_ingen_ki(forespurte, demoserver)


# --- Demofeilmeldinger -----------------------------------------------------------------


def test_ugyldig_lagret_svar_gir_melding_med_lukk(demoside, demoserver):
    forespurte = apne(demoside, demoserver)
    velg(demoside, "T3")
    vis_analyse(demoside).click()
    varsel = demoside.locator("#varsel")
    expect(varsel.locator("#varsel-melding")).to_have_text(UGYLDIG_T3)
    expect(varsel.locator("strong")).to_have_text("Det lagrede svaret for T3 kan ikke vises")
    expect(varsel).to_be_focused()
    expect(demoside.get_by_role("button", name="Prøv igjen")).to_be_hidden()
    lukk = demoside.get_by_role("button", name="Lukk")
    expect(lukk).to_be_visible()
    for seksjon in ("#seksjon2", "#seksjon3", "#seksjon4"):
        expect(demoside.locator(seksjon)).to_be_hidden()
    lukk.click()
    expect(varsel).to_be_hidden()
    assert tilstand(demoside)["feil"] is None
    sjekk_ingen_ki(forespurte, demoserver)


def test_manglende_lagret_svar_gir_melding_uten_knapp(demoside, demoserver, demodatamappe):
    """T5 står som tilgjengelig i listen, men fila er borte når den hentes (404)."""
    forespurte = apne(demoside, demoserver)
    vis(demoside, "T1")
    for_ = resultater(demoside)
    (demodatamappe / "lagrede-svar" / "T5.json").unlink()
    velg(demoside, "T5")
    vis_analyse(demoside).click()
    varsel = demoside.locator("#varsel")
    expect(varsel.locator("#varsel-melding")).to_have_text(MANGLER_T5)
    expect(varsel.locator("strong")).to_have_text("Det finnes ikke noe gyldig lagret svar for T5.")
    expect(varsel).to_be_focused()  # boksen har `tabindex="-1"`, også uten knapper
    expect(demoside.get_by_role("button", name="Lukk")).to_be_hidden()
    expect(demoside.get_by_role("button", name="Prøv igjen")).to_be_hidden()
    assert resultater(demoside) == for_
    # Meldingen forsvinner ved nytt valg (beslutningspunkt 4).
    velg(demoside, "T2")
    expect(varsel).to_be_hidden()
    sjekk_ingen_ki(forespurte, demoserver)


def test_demofeil_forsvinner_ved_vellykket_visning(demoside, demoserver):
    apne(demoside, demoserver)
    velg(demoside, "T3")
    vis_analyse(demoside).click()
    expect(demoside.locator("#varsel")).to_be_visible()
    velg(demoside, "T1")
    vis_analyse(demoside).click()
    expect(demoside.locator("#metadata")).to_contain_text("T1 ·")
    expect(demoside.locator("#varsel")).to_be_hidden()


@pytest.mark.parametrize(
    "endring",
    [
        {"metadata": {"kilde": "ki"}},
        {"metadata": {"testkombinasjon": "T1"}},
        {"metadata": {"kjoring": None}},
        {"metadata": {"kjoring": 0}},
        {"metadata": {"kjoring": "1"}},
        {"metadata": {"kjoring": 1.5}},
        {"metadata": {"kjoring": 4}},
        {"metadata": {"kjoring": 1e21}},
        {"metadata": {"testkombinasjon": None}},
        {"metadata": {"modell": None}},
        {"metadata": {"modell": "  "}},
        {"metadata": {"promptversjon": None}},
        {"metadata": {"promptversjon": "  "}},
        {"metadata": {"dato": None}},
        {"metadata": {"dato": "13.12.2026"}},
        {"metadata": {"dato": "2026-13-45"}},
        {"metadata": {"dato": "2026-02-30"}},
        {"metadata": {"dato": "0000-00-00"}},
        {"metadata": None},
        {"soknadsutkast": None},
        {"soknadsutkast": " "},
        {"antall_nedgradert": -1},
        {"antall_nedgradert": "1"},
        {"antall_nedgradert": 1.5},
        {"antall_nedgradert": None},
        {"krav": None},
    ],
    ids=lambda e: json.dumps(e, ensure_ascii=False),
)
def test_uventet_form_gir_feil_i_appen_og_ingen_endring(demoside, demoserver, endring):
    """Punkt 5: et svar som mangler eller har ugyldige metadata, vises aldri (ingen
    `undefined` eller `null` i metadatalinjen), og det som vises, er uendret."""
    forespurte = apne(demoside, demoserver)
    vis(demoside, "T1")
    for_ = resultater(demoside)
    linje = demoside.locator("#metadata").text_content()

    def endre(route):
        data = route.fetch().json()
        for felt, verdi in endring.items():
            if felt == "metadata" and isinstance(verdi, dict):
                data["metadata"] = {**data["metadata"], **verdi}
            else:
                data[felt] = verdi
        route.fulfill(status=200, content_type="application/json", body=json.dumps(data))

    demoside.route("**/api/demo/T2", endre)
    velg(demoside, "T2")
    vis_analyse(demoside).click()
    varsel = demoside.locator("#varsel")
    expect(varsel.locator("#varsel-melding")).to_have_text(FEIL_I_APPEN)
    expect(demoside.get_by_role("button", name="Lukk")).to_be_visible()
    assert resultater(demoside) == for_
    assert demoside.locator("#metadata").text_content() == linje
    for ord_ in ("undefined", "null", "NaN"):
        assert ord_ not in demoside.locator("main").inner_text()
    sjekk_ingen_ki(forespurte, demoserver)


def test_tidsavbrudd_gir_ingen_kontakt(demoside, demoserver):
    forespurte = apne(demoside, demoserver)
    demoside.evaluate("async () => (await import('/js/api.js')).settFristMs(50)")
    demoside.route("**/api/demo/T1", lambda r: None)  # svarer aldri
    velg(demoside, "T1")
    vis_analyse(demoside).click()
    expect(demoside.locator("#varsel-melding")).to_have_text(INGEN_KONTAKT)
    expect(demoside.locator("#varsel")).to_be_focused()
    expect(demoside.get_by_role("button", name="Lukk")).to_be_visible()
    expect(demoside.get_by_role("button", name="Prøv igjen")).to_be_hidden()
    assert tilstand(demoside)["analyse"] is None
    assert tilstand(demoside)["demo"]["henter"] is None
    sjekk_ingen_ki(forespurte, demoserver)
    demoside.unroute_all(behavior="ignoreErrors")


# --- Lås og vakt mot utdaterte svar (punkt 6) ------------------------------------------


def test_gjentatte_klikk_gir_en_foresporsel(demoside, demoserver):
    forespurte = apne(demoside, demoserver)
    velg(demoside, "T1")
    demoside.evaluate(
        "() => { const k = document.getElementById('vis-analyse');"
        " k.click(); k.click(); k.click(); }"
    )
    expect(demoside.locator("#metadata")).to_contain_text("T1 ·")
    vis_analyse(demoside).dblclick(force=True)
    expect(demoside.locator("#metadata")).to_contain_text("T1 ·")
    assert lagret_kall(forespurte) == ["/api/demo/T1"]


def test_listen_og_knappen_er_laast_mens_svaret_hentes(demoside, demoserver):
    apne(demoside, demoserver)
    ventende = []
    demoside.route("**/api/demo/T1", lambda r: ventende.append(r))
    velg(demoside, "T1")
    vis_analyse(demoside).click()
    expect(vis_analyse(demoside)).to_be_disabled()
    expect(demoside.locator("#testkombinasjon-T2")).to_be_disabled()
    expect(demoside.locator("#spinner")).to_be_hidden()  # ingen KI-lasteindikator
    t = tilstand(demoside)
    assert t["demo"]["henter"] == "T1"
    # Valg via tilstanden avvises også mens hentingen pågår.
    demoside.evaluate("async () => (await import('/js/state.js')).velgTestkombinasjon('T2')")
    assert tilstand(demoside)["demo"]["valgt"] == "T1"
    vent_paa(demoside, ventende)
    ventende[0].continue_()
    expect(demoside.locator("#metadata")).to_contain_text("T1 ·")
    expect(demoside.locator("#testkombinasjon-T2")).to_be_enabled()


@pytest.mark.parametrize("handling", ["lagretVist", "lagretFeilet"])
def test_utdatert_svar_forkastes(demoside, demoserver, handling):
    """Andre beskyttelse: et svar for en henting som ikke lenger gjelder, endrer ingenting."""
    apne(demoside, demoserver)
    vis(demoside, "T1")
    for_ = resultater(demoside)
    resultat = demoside.evaluate(
        f"""async () => {{
          const s = await import('/js/state.js');
          const data = {{ krav: [], forslag: [], soknadsutkast: "x", antall_nedgradert: 0,
            metadata: {{ kilde: "lagret", testkombinasjon: "T2", kjoring: 1, modell: "m",
              promptversjon: "p2", dato: "2026-12-13" }} }};
          const feil = [{{ type: "lagret_svar_ugyldig", felt: null, grense: null, lengde: null }}];
          return s.{handling}("T2", {handling!r} === "lagretVist" ? data : feil);
        }}"""
    )
    assert resultat is False
    assert resultater(demoside) == for_
    assert tilstand(demoside)["feil"] is None


# --- Tillegg fra steg 4 (P3, P4, P7) -----------------------------------------------------


def test_kopistatus_nullstilles_naar_nytt_lagret_svar_vises(demoside, demoserver):
    """P3: T1 og T2 har samme utkast, så bare nullstillingen i `main.js` fjerner «Kopiert ✓».
    Klokken står stille, så tidtakeren på 2 s ikke kan fjerne meldingen av seg selv."""
    demoside.clock.install()
    forespurte = apne(demoside, demoserver)
    demoside.clock.pause_at(demoside.evaluate("Date.now()") + 1000)
    demoside.evaluate(STUB_UTKLIPP)
    vis(demoside, "T1")
    demoside.get_by_role("button", name="Kopier søknadsutkast").click()
    expect(demoside.locator("#kopier-status")).to_have_text("Kopiert ✓")
    vis(demoside, "T2")
    expect(demoside.locator("#kopier-status")).to_have_text("")
    expect(demoside.locator("#kopier")).to_have_text("Kopier søknadsutkast")
    sjekk_ingen_ki(forespurte, demoserver)


def test_utkastet_er_laast_mens_svaret_hentes(demoside, demoserver):
    """P4: en endring i utkastet mens et nytt svar hentes, ville gått tapt uten dialog."""
    forespurte = apne(demoside, demoserver)
    vis(demoside, "T1")
    ventende = []
    demoside.route("**/api/demo/T2", lambda r: ventende.append(r))
    velg(demoside, "T2")
    vis_analyse(demoside).click()
    vent_paa(demoside, ventende)
    expect(utkastfelt(demoside)).to_have_attribute("readonly", "")
    for_ = tilstand(demoside)["utkast"]
    demoside.evaluate(
        "async () => (await import('/js/state.js')).redigerUtkast('Endret under henting')"
    )
    assert tilstand(demoside)["utkast"] == for_
    ventende[0].continue_()
    expect(demoside.locator("#metadata")).to_contain_text("T2 ·")
    expect(utkastfelt(demoside)).not_to_have_attribute("readonly", "")
    sjekk_ingen_ki(forespurte, demoserver)


def sjekk_overst(side) -> None:
    """Overskriften står øverst i visningen (`scrollIntoView({ block: "start" })`). Playwright
    ruller selv «Vis analyse» inn ved klikket, så «i visningen» alene er ikke nok."""
    topp = side.evaluate(
        "() => document.getElementById('kravanalyse-overskrift').getBoundingClientRect().top"
    )
    assert -2 <= topp < 5, topp  # brøkdeler av piksler etter rulling


def test_rulling_til_kravanalysen(demoside, demoserver):
    """P7: siden ruller til «2 Kravanalyse» etter visning, også ved bytte i M2 (som S2)."""
    demoside.set_viewport_size({"width": 900, "height": 500})
    apne(demoside, demoserver)
    overskrift = demoside.locator("#kravanalyse-overskrift")
    vis(demoside, "T1")
    sjekk_overst(demoside)
    demoside.evaluate("() => window.scrollTo(0, 0)")
    expect(overskrift).not_to_be_in_viewport()
    vis(demoside, "T2")
    sjekk_overst(demoside)
    expect(overskrift).to_be_focused()
