"""Seksjon 3: CV-forbedringsforslag som forslagskort (Story 2.1, UX-DR14, AD-7, AD-20).

Mock-porten styres per test med `rasvar` og `feil`. Ingen ekte KI-kall.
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
LASTER = "Analyserer CV-teksten mot stillingsannonsen. Dette kan ta opptil ett minutt."
OPPDATERT = "Analysen er oppdatert. Søknadsutkastet ditt er beholdt."
INGEN_FORSLAG = (
    "Ingen CV-forbedringsforslag for denne stillingsannonsen. Analysen fant ikke noe i "
    "CV-teksten som bør fremheves, omformuleres eller flyttes."
)


def mockdata() -> dict:
    return json.loads(les_mockdata("analysesvar_med_utkast.json"))


def kravtekst(data: dict, kravid: str) -> str:
    return next(k["tekst"] for k in data["krav"] if k["id"] == kravid)


def uten_utkast(data: dict) -> str:
    """Råsvar for ny analyse: et utkast finnes, så appen ber om svar uten utkast (FR-10)."""
    return json.dumps({k: v for k, v in data.items() if k != "soknadsutkast"}, ensure_ascii=False)


def tre_forslag() -> dict:
    """Typene står bevisst i en rekkefølge som ikke er alfabetisk eller etter type."""
    data = mockdata()
    grunn = data["forslag"][0]
    data["forslag"] = [
        {
            **grunn,
            "type": "omformuler",
            "krav_ider": ["K5"],
            "forslag": "Første forslag",
            "begrunnelse": "Første begrunnelse",
            "cv_grunnlag": "GRUNNLAG-1",
        },
        {
            **grunn,
            "type": "flytt",
            "krav_ider": ["K3", "K1"],
            "forslag": "Andre forslag",
            "begrunnelse": "Andre begrunnelse",
            "cv_grunnlag": "GRUNNLAG-2",
        },
        {
            **grunn,
            "type": "fremhev",
            "krav_ider": ["K2", "K2"],
            "forslag": "Tredje forslag",
            "begrunnelse": "Tredje begrunnelse",
            "cv_grunnlag": "GRUNNLAG-3",
        },
    ]
    return data


def analyser(side, testserver, data=None):
    if data is not None:
        testserver.kilde.rasvar = lag_rasvar(json.dumps(data, ensure_ascii=False))
    side.goto(testserver.opphav + "/")
    side.get_by_label("CV-tekst").fill(CV)
    side.get_by_label("Annonsetekst").fill(ANNONSE)
    side.get_by_label("Jeg har lest informasjonen").check()
    side.get_by_role("button", name="Analyser").click()
    expect(side.locator("#seksjon2")).to_be_visible()


def test_seksjon3_er_skjult_for_analyse(side, testserver):
    side.goto(testserver.opphav + "/")
    expect(side.locator("#seksjon3")).to_be_hidden()


def test_kort_i_modellens_rekkefolge_med_kicker_tittel_begrunnelse_og_krav(side, testserver):
    data = tre_forslag()
    analyser(side, testserver, data)
    seksjon = side.locator("#seksjon3")
    expect(seksjon).to_be_visible()
    expect(seksjon.get_by_role("heading", level=2)).to_have_text("3 CV-forbedringsforslag")

    kort = seksjon.get_by_role("listitem")
    expect(kort).to_have_count(3)
    # Kickeren vises med store bokstaver (CSS); teksten i DOM er vanlig skrevet.
    expect(kort.locator(".kicker")).to_have_text(
        ["OMFORMULER", "FLYTT", "FREMHEV"], use_inner_text=True
    )
    expect(kort.locator(".kicker")).to_have_text(["Omformuler", "Flytt", "Fremhev"])
    # Typen står inne i overskriften (R2), så den høres ved navigering mellom overskrifter.
    expect(kort.get_by_role("heading", level=3)).to_have_text(
        ["Omformuler Første forslag", "Flytt Andre forslag", "Fremhev Tredje forslag"]
    )
    expect(kort.locator(".forslag-korttekst")).to_have_text(
        ["Første forslag", "Andre forslag", "Tredje forslag"]
    )
    expect(seksjon.locator(".ingen-forslag")).to_have_count(0)
    expect(kort.locator(".forslag-begrunnelse")).to_have_text(
        ["Første begrunnelse", "Andre begrunnelse", "Tredje begrunnelse"]
    )
    k = lambda i: kravtekst(data, i)  # noqa: E731
    expect(kort.locator(".knyttet-til")).to_have_text(
        [
            f"Knyttet til: {k('K5')}",
            f"Knyttet til: {k('K3')}, {k('K1')}",  # krav_ider-rekkefølgen, ikke sortert
            f"Knyttet til: {k('K2')}",  # dobbel id vises én gang
        ]
    )


def test_kortene_kan_bare_leses(side, testserver):
    analyser(side, testserver, tre_forslag())
    seksjon = side.locator("#seksjon3")
    expect(seksjon.get_by_role("listitem")).to_have_count(3)
    for valg in ("button", "input", "textarea", "select", "a", "[contenteditable]", "[tabindex]"):
        assert seksjon.locator(valg).count() == 0, valg


def test_tom_forslagsliste_viser_fast_tekst_og_ingen_feil(side, testserver):
    data = {**mockdata(), "forslag": []}
    analyser(side, testserver, data)
    seksjon = side.locator("#seksjon3")
    expect(seksjon).to_be_visible()
    expect(seksjon.locator(".ingen-forslag")).to_have_text(INGEN_FORSLAG)
    expect(seksjon.get_by_role("listitem")).to_have_count(0)
    expect(side.locator("#varsel")).to_be_hidden()
    expect(side.locator("#statuslinje")).to_have_text("Analysen er ferdig.")


def test_ingen_annonsekrav_gir_tom_tekst_i_seksjon3(side, testserver):
    analyser(side, testserver, {"krav": [], "forslag": [], "soknadsutkast": "Fiktivt."})
    expect(side.locator("#seksjon3 .ingen-forslag")).to_have_text(INGEN_FORSLAG)


def test_cv_grunnlag_finnes_ikke_i_tilstanden_eller_siden(side, testserver):
    analyser(side, testserver, tre_forslag())
    tilstand = side.evaluate(HENT_TILSTAND)
    assert [list(f) for f in tilstand["analyse"]["forslag"]] == [
        ["type", "krav_ider", "forslag", "begrunnelse"]
    ] * 3
    assert "GRUNNLAG-" not in json.dumps(tilstand)
    expect(side.locator("body")).not_to_contain_text("GRUNNLAG-")


TITLER = ["Første forslag", "Andre forslag", "Tredje forslag"]


def test_feilet_ny_analyse_beholder_forrige_kort(side, testserver):
    analyser(side, testserver, tre_forslag())
    titler = side.locator("#seksjon3 .forslag-korttekst")
    expect(titler).to_have_text(TITLER)
    testserver.kilde.feil = KIFeil("tjenestefeil")
    side.get_by_role("button", name="Analyser på nytt").click()
    expect(side.locator("#varsel")).to_be_visible()
    assert len(testserver.kilde.kall) == 2  # den nye analysen ble faktisk sendt
    expect(side.locator("#seksjon3")).to_be_visible()
    expect(titler).to_have_text(TITLER)


def test_ugyldig_api_svar_overskriver_ikke_forrige_kort(side, testserver):
    """R4: et svar som bryter kontrakten for forslag, gir feil og beholder resultatet."""
    analyser(side, testserver, tre_forslag())
    titler = side.locator("#seksjon3 .forslag-korttekst")
    expect(titler).to_have_text(TITLER)
    ugyldig = {"krav": [], "forslag": [None], "soknadsutkast": None, "antall_nedgradert": 0}
    side.route(
        "**/api/analyse",
        lambda route: route.fulfill(
            status=200, content_type="application/json", body=json.dumps(ugyldig)
        ),
    )
    side.get_by_role("button", name="Analyser på nytt").click()
    expect(side.locator("#varsel")).to_be_visible()
    expect(side.locator("#seksjon3")).to_be_visible()
    expect(titler).to_have_text(TITLER)
    tilstand = side.evaluate(HENT_TILSTAND)
    assert [f["forslag"] for f in tilstand["analyse"]["forslag"]] == TITLER


def test_kortene_staar_mens_ny_analyse_pagar(side, testserver):
    analyser(side, testserver, tre_forslag())
    titler = side.locator("#seksjon3 .forslag-korttekst")
    expect(titler).to_have_text(TITLER)
    testserver.kilde.rasvar = lag_rasvar(uten_utkast(tre_forslag()))
    testserver.kilde.vent = threading.Event()
    try:
        side.get_by_role("button", name="Analyser på nytt").click()
        expect(side.locator("#statuslinje")).to_have_text(LASTER)
        expect(side.locator("#seksjon3")).to_be_visible()
        expect(titler).to_have_text(TITLER)
    finally:
        testserver.kilde.vent.set()
    expect(side.locator("#statuslinje")).to_have_text(OPPDATERT)
    expect(side.locator("#varsel")).to_be_hidden()
    expect(titler).to_have_text(TITLER)


def test_feilet_forste_analyse_viser_ikke_seksjon3(side, testserver):
    testserver.kilde.feil = KIFeil("tjenestefeil")
    side.goto(testserver.opphav + "/")
    side.get_by_label("CV-tekst").fill(CV)
    side.get_by_label("Annonsetekst").fill(ANNONSE)
    side.get_by_label("Jeg har lest informasjonen").check()
    side.get_by_role("button", name="Analyser").click()
    expect(side.locator("#varsel")).to_be_visible()
    expect(side.locator("#seksjon3")).to_be_hidden()
    expect(side.locator("#seksjon3 li, #seksjon3 .ingen-forslag")).to_have_count(0)


def test_bytte_mellom_kort_og_tom_liste(side, testserver):
    """Kort → tom liste → kort i samme økt: aldri begge samtidig, ingen rester."""
    analyser(side, testserver, tre_forslag())
    seksjon = side.locator("#seksjon3")
    tom = seksjon.locator(".ingen-forslag")
    kort = seksjon.get_by_role("listitem")
    expect(kort).to_have_count(3)

    testserver.kilde.rasvar = lag_rasvar(uten_utkast({**mockdata(), "forslag": []}))
    side.get_by_role("button", name="Analyser på nytt").click()
    expect(side.locator("#varsel")).to_be_hidden()
    expect(tom).to_have_text(INGEN_FORSLAG)
    expect(kort).to_have_count(0)

    testserver.kilde.rasvar = lag_rasvar(uten_utkast(tre_forslag()))
    side.get_by_role("button", name="Analyser på nytt").click()
    expect(kort).to_have_count(3)
    expect(tom).to_have_count(0)
    assert len(testserver.kilde.kall) == 3
