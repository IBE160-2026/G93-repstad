"""Listen over testkombinasjoner i demomodus (Story 3.3, FR-14, UX-DR23).

Sporbarhet: FR-14, FR-15 (merking), FR-16, FR-17, AD-17, AD-18, AD-20.
Serveren startes uten nøkkel (`demoserver`), med `_env_file=None` og en eksplisitt innsatt
mock-port som feiler testen hvis den kalles. Datamappen er en kopi av `data/testdata/`
med tomme plassholdere for T1–T5 i `lagrede-svar/`, så T6 er utilgjengelig
(beslutningspunkt 7). Ingen KI-kall og ingen nøkkel.
"""

import json

import pytest
from demodata import TESTDATA, lag_datamappe
from playwright.sync_api import expect

pytestmark = pytest.mark.browser

HENT_TILSTAND = "async () => (await import('/js/state.js')).hentTilstand()"
IDER = ["T1", "T2", "T3", "T4", "T5", "T6"]
KOMBINASJONER = json.loads((TESTDATA / "testkombinasjoner.json").read_text(encoding="utf-8"))
INGEN_LAGRET_T6 = (
    "Det finnes ikke noe gyldig lagret svar for T6. Evalueringen ga ikke et gyldig og "
    "fullstendig svar for denne testkombinasjonen. Se resultattabellen i repoet."
)


@pytest.fixture
def demodatamappe(tmp_path):
    return lag_datamappe(tmp_path, ("T1", "T2", "T3", "T4", "T5"))


def tekst(id_: str, felt: str) -> str:
    rad = next(r for r in KOMBINASJONER if r["id"] == id_)
    return (TESTDATA / rad[f"{felt}_fil"]).read_bytes().decode("utf-8")


def apne(side, server):
    forespurte = []
    side.on("request", lambda r: forespurte.append(r.url))
    side.goto(server.opphav + "/")
    expect(side.locator("#demoliste")).to_be_visible()  # status og liste er hentet
    return forespurte


def ki_kall(forespurte):
    return [
        u for u in forespurte if u.split("?")[0].endswith(("/api/analyse", "/api/soknadsutkast"))
    ]


def radio(side, id_):
    return side.locator(f"#testkombinasjon-{id_}")


def alternativ(side, id_):
    return side.locator(f'.test-option[data-id="{id_}"]')


def seksjoner_2_4(side) -> dict:
    return side.evaluate(
        """() => Object.fromEntries(['seksjon2', 'seksjon3', 'seksjon4'].map(id => {
            const s = document.getElementById(id);
            return [id, { hidden: s.hidden, html: s.innerHTML }];
        }))"""
    )


def test_listen_er_en_radiogruppe_3x2_uten_valg(demoside, demoserver):
    forespurte = apne(demoside, demoserver)
    gruppe = demoside.get_by_role("radiogroup", name="Velg testkombinasjon")
    expect(gruppe).to_be_visible()
    radioer = gruppe.get_by_role("radio")
    expect(radioer).to_have_count(6)
    for id_ in IDER:
        expect(radio(demoside, id_)).not_to_be_checked()
    # Rutenett 3 × 2 i rekkefølgen T1–T6: tre per rad, samme rad har samme y.
    bokser = [alternativ(demoside, id_).bounding_box() for id_ in IDER]
    rader = [bokser[:3], bokser[3:]]
    for rad in rader:
        assert len({round(b["y"]) for b in rad}) == 1
        assert rad[0]["x"] < rad[1]["x"] < rad[2]["x"]
    assert rader[0][0]["y"] < rader[1][0]["y"]
    assert [round(b["x"]) for b in rader[0]] == [round(b["x"]) for b in rader[1]]
    tilstand = demoside.evaluate(HENT_TILSTAND)
    assert tilstand["demo"]["valgt"] is None
    assert tilstand["felter"] == {"cv": "", "annonse": ""}
    assert ki_kall(forespurte) == []


def test_tittel_og_beskrivelse_fra_json(demoside, demoserver):
    apne(demoside, demoserver)
    for rad in KOMBINASJONER:
        id_ = rad["id"]
        tittel = alternativ(demoside, id_).locator("strong")
        expect(tittel).to_have_text(f"{id_} – {rad['tittel']}")
        expect(alternativ(demoside, id_)).to_contain_text(rad["beskrivelse"])
        expect(demoside.get_by_role("radio", name=f"{id_} – {rad['tittel']}")).to_have_count(1)
        expect(radio(demoside, id_)).to_have_accessible_description(
            rad["beskrivelse"] if id_ != "T6" else f"{rad['beskrivelse']} Ikke tilgjengelig"
        )


def test_t6_er_merket_som_sprakscenario(demoside, demoserver):
    apne(demoside, demoserver)
    assert [r["id"] for r in KOMBINASJONER if r["sprakscenario"]] == ["T6"]
    expect(alternativ(demoside, "T6").locator("strong")).to_contain_text("Språkscenario")
    for id_ in IDER[:5]:
        expect(alternativ(demoside, id_)).not_to_contain_text("Språkscenario")


def test_ikke_tilgjengelig_star_under_beskrivelsen(demoside, demoserver):
    apne(demoside, demoserver)
    status = alternativ(demoside, "T6").locator(".test-option-status")
    expect(status).to_have_text("Ikke tilgjengelig")
    beskrivelse = demoside.locator("#testkombinasjon-T6-beskrivelse")
    assert status.bounding_box()["y"] > beskrivelse.bounding_box()["y"]
    for id_ in IDER[:5]:
        expect(alternativ(demoside, id_)).not_to_contain_text("Ikke tilgjengelig")


def test_klikk_fyller_bare_feltene(demoside, demoserver):
    forespurte = apne(demoside, demoserver)
    for_valg = seksjoner_2_4(demoside)
    tilstand_for = demoside.evaluate(HENT_TILSTAND)
    alternativ(demoside, "T2").click()
    expect(radio(demoside, "T2")).to_be_checked()
    expect(demoside.locator("#cv")).to_have_value(tekst("T2", "cv"))
    expect(demoside.locator("#annonse")).to_have_value(tekst("T2", "annonse"))
    expect(alternativ(demoside, "T2")).to_have_class("test-option test-option-selected")
    assert seksjoner_2_4(demoside) == for_valg
    tilstand = demoside.evaluate(HENT_TILSTAND)
    assert tilstand["felter"] == {"cv": tekst("T2", "cv"), "annonse": tekst("T2", "annonse")}
    assert tilstand["demo"]["valgt"] == "T2"
    # Alt annet er uendret: bare `felter` og `demo.valgt` er endret.
    for nokkel in tilstand:
        if nokkel not in ("felter", "demo"):
            assert tilstand[nokkel] == tilstand_for[nokkel], nokkel
    assert tilstand["demo"]["vist"] is None
    assert tilstand["demo"]["liste"] == tilstand_for["demo"]["liste"]
    # Feltene er fortsatt låst (FR-17).
    expect(demoside.locator("#cv")).not_to_be_editable()
    expect(demoside.locator("#annonse")).not_to_be_editable()
    assert ki_kall(forespurte) == []


def test_mellomrom_og_piltaster_velger(demoside, demoserver):
    forespurte = apne(demoside, demoserver)
    for_valg = seksjoner_2_4(demoside)
    radio(demoside, "T1").focus()
    demoside.keyboard.press("Space")
    expect(radio(demoside, "T1")).to_be_checked()
    expect(demoside.locator("#cv")).to_have_value(tekst("T1", "cv"))
    # Valget følger fokus (EXPERIENCE.md): piltast høyre og ned velger neste.
    demoside.keyboard.press("ArrowRight")
    expect(radio(demoside, "T2")).to_be_checked()
    expect(radio(demoside, "T2")).to_be_focused()
    expect(demoside.locator("#annonse")).to_have_value(tekst("T2", "annonse"))
    demoside.keyboard.press("ArrowDown")
    expect(radio(demoside, "T3")).to_be_checked()
    expect(demoside.locator("#cv")).to_have_value(tekst("T3", "cv"))
    demoside.keyboard.press("ArrowLeft")
    expect(radio(demoside, "T2")).to_be_checked()
    demoside.keyboard.press("ArrowUp")
    expect(radio(demoside, "T1")).to_be_checked()
    expect(demoside.locator("#cv")).to_have_value(tekst("T1", "cv"))
    expect(demoside.locator("#annonse")).to_have_value(tekst("T1", "annonse"))
    assert seksjoner_2_4(demoside) == for_valg
    assert demoside.evaluate(HENT_TILSTAND)["demo"]["valgt"] == "T1"
    assert ki_kall(forespurte) == []


def test_vis_analyse_aktiv_for_tilgjengelig(demoside, demoserver):
    forespurte = apne(demoside, demoserver)
    knapp = demoside.get_by_role("button", name="Vis analyse", exact=True)
    expect(knapp).to_be_disabled()  # ingen valgt
    alternativ(demoside, "T1").click()
    expect(knapp).to_be_enabled()
    expect(demoside.locator("#ingen-lagret")).to_be_hidden()
    assert knapp.get_attribute("aria-describedby") is None
    # Story 3.5: klikket henter det lagrede svaret. Plassholderen er en tom fil og består
    # ikke kontrollen, så demofeilen vises, og seksjon 2–4 er uendret (tom).
    for_klikk = seksjoner_2_4(demoside)
    knapp.click()
    expect(demoside.locator("#varsel")).to_contain_text("Det lagrede svaret for T1 kan ikke vises")
    assert seksjoner_2_4(demoside) == for_klikk
    tilstand = demoside.evaluate(HENT_TILSTAND)
    assert tilstand["analyse"] is None
    assert tilstand["demo"]["vist"] is None
    assert [u.split("/api/")[1] for u in forespurte if "/api/demo/" in u] == ["demo/T1"]
    assert ki_kall(forespurte) == []


def test_utilgjengelig_valg_gir_melding_og_deaktivert_knapp(demoside, demoserver):
    forespurte = apne(demoside, demoserver)
    knapp = demoside.get_by_role("button", name="Vis analyse", exact=True)
    melding = demoside.locator("#ingen-lagret")
    alternativ(demoside, "T6").click()
    # Feltene fylles også for en utilgjengelig kombinasjon.
    expect(demoside.locator("#cv")).to_have_value(tekst("T6", "cv"))
    expect(demoside.locator("#annonse")).to_have_value(tekst("T6", "annonse"))
    expect(knapp).to_be_disabled()
    expect(melding).to_be_visible()
    expect(melding).to_have_text(INGEN_LAGRET_T6)
    expect(melding.locator("strong")).to_have_text("Det finnes ikke noe gyldig lagret svar for T6.")
    # Meldingen står i seksjon 1 og forklarer knappen.
    assert melding.evaluate("e => e.closest('section').id") == "seksjon1"
    expect(knapp).to_have_accessible_description(INGEN_LAGRET_T6)
    # Tilbake til en tilgjengelig: meldingen forsvinner, og knappen blir aktiv.
    alternativ(demoside, "T5").click()
    expect(melding).to_be_hidden()
    expect(knapp).to_be_enabled()
    assert knapp.get_attribute("aria-describedby") is None
    assert ki_kall(forespurte) == []


def test_valg_endrer_ikke_resultater_som_vises(demoside, demoserver):
    """AC 3: også et nytt valg etter et tidligere valg endrer bare feltene. Med lagrede svar
    i seksjon 2–4 testes dette på nytt i Story 3.5 (M1, M2)."""
    apne(demoside, demoserver)
    demoside.evaluate(
        """async () => {
            const s = await import('/js/state.js');
            s.velgTestkombinasjon('T1');
        }"""
    )
    for_valg = seksjoner_2_4(demoside)
    tilstand_for = demoside.evaluate(HENT_TILSTAND)
    alternativ(demoside, "T4").click()
    expect(demoside.locator("#cv")).to_have_value(tekst("T4", "cv"))
    assert seksjoner_2_4(demoside) == for_valg
    tilstand = demoside.evaluate(HENT_TILSTAND)
    for nokkel in ("analyse", "utkast", "analysert_input", "sist_fullfort", "feil", "pagaende"):
        assert tilstand[nokkel] == tilstand_for[nokkel], nokkel


def test_ukjent_id_endrer_ingenting(demoside, demoserver):
    apne(demoside, demoserver)
    for_ = demoside.evaluate(HENT_TILSTAND)
    demoside.evaluate("async () => (await import('/js/state.js')).velgTestkombinasjon('T7')")
    assert demoside.evaluate(HENT_TILSTAND) == for_


def test_ingen_tekst_om_testkombinasjonene_i_web(demoside, demoserver):
    """AD-17: titler og beskrivelser kommer bare fra API-et, aldri fra filene i `web/`."""
    filer = ["/", "/js/tekster.js", "/js/main.js", "/js/state.js", "/js/render/demoliste.js"]
    for sti in filer:
        innhold = demoside.request.get(demoserver.opphav + sti).text()
        for rad in KOMBINASJONER:
            assert rad["tittel"] not in innhold, (sti, rad["id"])
            assert rad["beskrivelse"] not in innhold, (sti, rad["id"])


@pytest.mark.parametrize(
    ("svar", "forventet"),
    [
        (
            {
                "status": 500,
                "body": '{"feil":[{"type":"intern_feil","felt":null,"grense":null,"lengde":null}]}',
            },
            "Det oppstod en feil i appen.",
        ),
        (
            {"status": 200, "body": '{"testkombinasjoner":[{"id":"T1"}]}'},
            "Nettleseren fikk ikke kontakt med appen.",
        ),
        ({"status": 200, "body": "ikke json"}, "Nettleseren fikk ikke kontakt med appen."),
    ],
    ids=["intern_feil", "ukjent_form", "ikke_json"],
)
def test_feil_ved_henting_av_listen(demoside, demoserver, svar, forventet):
    """Beslutningspunkt 5: varselboksen i seksjon 1 med bare «Lukk». Listen vises ikke."""
    demoside.route(
        "**/api/demo",
        lambda rute: rute.fulfill(
            status=svar["status"], content_type="application/json", body=svar["body"]
        ),
    )
    forespurte = []
    demoside.on("request", lambda r: forespurte.append(r.url))
    demoside.goto(demoserver.opphav + "/")
    varsel = demoside.locator("#varsel")
    expect(varsel).to_be_visible()
    expect(demoside.locator("#varsel-melding")).to_contain_text(forventet)
    expect(varsel).not_to_contain_text("Analysen ble ikke fullført.")
    expect(demoside.locator("#prov-igjen")).to_be_hidden()
    expect(demoside.locator("#demoliste")).to_be_hidden()
    expect(demoside.get_by_role("button", name="Vis analyse", exact=True)).to_be_disabled()
    demoside.get_by_role("button", name="Lukk").click()
    expect(varsel).to_be_hidden()
    expect(demoside.locator("#seksjon1-overskrift")).to_be_focused()
    assert demoside.evaluate(HENT_TILSTAND)["feil"] is None
    assert ki_kall(forespurte) == []


def test_ingen_kontakt_ved_henting_av_listen(demoside, demoserver):
    demoside.route("**/api/demo", lambda rute: rute.abort())
    demoside.goto(demoserver.opphav + "/")
    varsel = demoside.locator("#varsel-melding")
    expect(varsel).to_have_text(
        "Nettleseren fikk ikke kontakt med appen. Sjekk at appen fortsatt kjører i terminalen, "
        "og prøv igjen.",
        use_inner_text=True,
    )


def test_vanlig_modus_henter_ikke_listen(side, testserver):
    forespurte = []
    side.on("request", lambda r: forespurte.append(r.url))
    side.goto(testserver.opphav + "/")
    expect(side.locator("#personvern")).to_be_visible()  # status er hentet
    expect(side.locator("#demoliste")).to_be_hidden()
    expect(side.locator("#ingen-lagret")).to_be_hidden()
    assert [u for u in forespurte if "/api/demo" in u] == []


# --- P1 (steg 4): frontend godtar bare nøyaktig T1–T6 med tittel og beskrivelse ------------
def _full_liste() -> list[dict]:
    return [
        {
            "id": r["id"],
            "tittel": r["tittel"],
            "beskrivelse": r["beskrivelse"],
            "sprakscenario": r["sprakscenario"],
            "cv": tekst(r["id"], "cv"),
            "annonse": tekst(r["id"], "annonse"),
            "tilgjengelig": False,
        }
        for r in KOMBINASJONER
    ]


def _med(endring) -> str:
    liste = _full_liste()
    return json.dumps({"testkombinasjoner": endring(liste)})


UGYLDIGE_LISTER = {
    "tom_liste": lambda li: [],
    "mangler_t3": lambda li: [k for k in li if k["id"] != "T3"],
    "duplikat": lambda li: [*li[:5], li[0]],
    "ekstra_kombinasjon": lambda li: [*li, li[5]],
    "feil_rekkefolge": lambda li: [li[1], li[0], *li[2:]],
    "tom_tittel": lambda li: [{**li[0], "tittel": ""}, *li[1:]],
    "blank_tittel": lambda li: [{**li[0], "tittel": "  \t"}, *li[1:]],
    "tom_beskrivelse": lambda li: [{**li[0], "beskrivelse": ""}, *li[1:]],
    "blank_beskrivelse": lambda li: [{**li[0], "beskrivelse": " \n "}, *li[1:]],
}


def test_gyldig_full_liste_godtas(demoside, demoserver):
    # Kontrollerer at `_full_liste` er gyldig, så avvisningene under skyldes endringen.
    demoside.route(
        "**/api/demo",
        lambda rute: rute.fulfill(
            status=200, content_type="application/json", body=_med(lambda li: li)
        ),
    )
    apne(demoside, demoserver)
    expect(demoside.get_by_role("radio")).to_have_count(6)
    expect(demoside.locator("#varsel")).to_be_hidden()


@pytest.mark.parametrize("endring", UGYLDIGE_LISTER.values(), ids=UGYLDIGE_LISTER.keys())
def test_ugyldig_liste_avvises_i_frontend(demoside, demoserver, endring):
    demoside.route(
        "**/api/demo",
        lambda rute: rute.fulfill(status=200, content_type="application/json", body=_med(endring)),
    )
    demoside.goto(demoserver.opphav + "/")
    expect(demoside.locator("#varsel-melding")).to_contain_text(
        "Nettleseren fikk ikke kontakt med appen."
    )
    expect(demoside.locator("#demoliste")).to_be_hidden()
    assert demoside.evaluate(HENT_TILSTAND)["demo"]["liste"] == []


# --- P3 (steg 4): tidsavbrudd ved henting av listen --------------------------------------
def test_tidsavbrudd_for_listen_vises_som_ingen_kontakt(demoside, demoserver):
    apne(demoside, demoserver)
    typer = demoside.evaluate(
        """async () => {
            const { varselType } = await import('/js/render/varsel.js');
            const t = (type) => ({ feil: { omrade: 'demoliste', feil: [{ type }] } });
            return ['tidsavbrudd', 'server_utilgjengelig', 'intern_feil', 'ugyldig_nokkel']
                .map((type) => varselType(t(type), 'demoliste'));
        }"""
    )
    assert typer == ["server_utilgjengelig", "server_utilgjengelig", "intern_feil", "intern_feil"]


# --- P5 (steg 4): informasjonslinjen følger valget ---------------------------------------
# Testene kontrollerer DOM og ARIA-attributter. Faktisk opplesning i en skjermleser er
# ikke verifisert.
def test_informasjonslinjen_folger_bytte_av_valg(demoside, demoserver):
    apne(demoside, demoserver)
    melding = demoside.locator("#ingen-lagret")
    knapp = demoside.get_by_role("button", name="Vis analyse", exact=True)
    expect(melding).to_have_attribute("aria-live", "polite")
    expect(melding).not_to_have_attribute("role", "alert")
    expect(melding).to_have_text("")
    for id_, tilgjengelig in [("T6", False), ("T1", True), ("T6", False), ("T5", True)]:
        alternativ(demoside, id_).click()
        if tilgjengelig:
            expect(melding).to_have_text("")
            expect(melding).to_be_hidden()
            expect(knapp).to_be_enabled()
            assert knapp.get_attribute("aria-describedby") is None
        else:
            expect(melding).to_have_text(INGEN_LAGRET_T6)
            expect(melding).to_be_visible()
            expect(knapp).to_be_disabled()
            expect(knapp).to_have_accessible_description(INGEN_LAGRET_T6)
        # Samme element hele tiden, så den levende regionen ikke byttes ut.
        assert melding.evaluate("e => e.isConnected && e.hasAttribute('aria-live')")
