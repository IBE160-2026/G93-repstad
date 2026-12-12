"""`api.js` gir `server_utilgjengelig` for svar med ugyldig JSON eller ukjent form (AD-10).

Svaret på `/api/analyse` erstattes med `page.route` (lokalt i nettleseren, ingen
nettverkstrafikk), og `analyser()` kalles direkte fra modulen i siden.
Regresjonstest for at ingen svarform gir et ukontrollert JavaScript-unntak.
"""

import json

import pytest

pytestmark = pytest.mark.browser

KALL_ANALYSER = """async () => {
  try {
    const api = await import('/js/api.js');
    return await api.analyser({ cv: 'x', annonse: 'y', med_utkast: true });
  } catch (feil) {
    return { unntak: String(feil) };
  }
}"""


def _svar_med_forslag(forslag: dict) -> str:
    return json.dumps({"krav": [], "forslag": [forslag], "soknadsutkast": None})


SERVER_UTILGJENGELIG = {
    "ok": False,
    "feil": [{"type": "server_utilgjengelig", "felt": None, "grense": None, "lengde": None}],
}


@pytest.mark.parametrize(
    "kropp",
    [
        "null",
        "42",
        '"tekst"',
        "true",
        "[]",
        "{}",
        '{"krav": null, "forslag": [], "soknadsutkast": null}',
        '{"krav": [], "forslag": {}, "soknadsutkast": null}',
        '{"krav": [], "forslag": []}',
        '{"krav": [], "forslag": [], "soknadsutkast": 5}',
        '{"krav": [], "forslag": [], "soknadsutkast": {}}',
        '{"krav": [], "forslag": [], "soknadsutkast": ""}',
        '{"krav": [], "forslag": [], "soknadsutkast": " \\n "}',
        '{"krav": [null], "forslag": [], "soknadsutkast": null}',
        '{"krav": [], "forslag": [null], "soknadsutkast": null}',
        _svar_med_forslag({"type": "flytt", "krav_ider": "K1", "forslag": "a", "begrunnelse": "b"}),
        _svar_med_forslag({"type": "flytt", "krav_ider": [1], "forslag": "a", "begrunnelse": "b"}),
        _svar_med_forslag({"type": None, "krav_ider": ["K1"], "forslag": "a", "begrunnelse": "b"}),
        _svar_med_forslag({"type": "flytt", "krav_ider": ["K1"], "begrunnelse": "b"}),
        _svar_med_forslag({"type": "flytt", "krav_ider": ["K1"], "forslag": "a", "begrunnelse": 5}),
        "ikke json",
        "",
    ],
    ids=[
        "null",
        "tall",
        "tekst",
        "bool",
        "liste",
        "tomt-objekt",
        "krav-null",
        "forslag-objekt",
        "mangler-utkast",
        "utkast-tall",
        "utkast-objekt",
        "utkast-tomt",
        "utkast-blankt",
        "krav-element-null",
        "forslag-null",
        "krav-ider-tekst",
        "krav-ider-tall",
        "type-null",
        "mangler-forslagstekst",
        "begrunnelse-tall",
        "ikke-json",
        "tom-kropp",
    ],
)
def test_ukjent_svarform_gir_server_utilgjengelig(side, testserver, kropp):
    side.goto(testserver.opphav + "/")
    side.route(
        "**/api/analyse",
        lambda route: route.fulfill(status=200, content_type="application/json", body=kropp),
    )
    assert side.evaluate(KALL_ANALYSER) == SERVER_UTILGJENGELIG
    assert testserver.kilde.kall == []


@pytest.mark.parametrize(
    "kropp",
    [
        '{"feil": null}',
        '{"feil": []}',
        '{"feil": [null]}',
        '{"feil": [{"felt": "cv"}]}',
        '{"feil": [{"type": "for_kort", "felt": "cv", "grense": null, "lengde": 12}]}',
        '{"feil": [{"type": "for_kort", "felt": "cv", "grense": 300, "lengde": "12"}]}',
        '{"feil": [{"type": "for_lang", "felt": "cv", "grense": 15000, "lengde": 1.5}]}',
        '{"feil": [{"type": "for_kort", "felt": null, "grense": 300, "lengde": 12}]}',
        '{"feil": [{"type": "for_lang", "felt": null, "grense": 100, "lengde": 101}]}',
        '{"feil": [{"type": "for_kort", "felt": "epost", "grense": 300, "lengde": 12}]}',
        '{"feil": [{"type": "for_kort", "felt": "annonse", "grense": 200, "lengde": 1},'
        ' {"type": "for_kort", "felt": "cv", "grense": 300, "lengde": 1}]}',
        '{"feil": [{"type": "for_kort", "felt": "cv", "grense": 300, "lengde": 1},'
        ' {"type": "for_kort", "felt": "cv", "grense": 300, "lengde": 1}]}',
        '{"feil": [{"type": "tjenestefeil"}, {"type": "kvote"}]}',
    ],
    ids=[
        "feil-null",
        "tom-liste",
        "element-null",
        "uten-type",
        "grense-null",
        "lengde-tekst",
        "lengde-desimal",
        "felt-null",
        "for-lang-uten-felt",
        "ukjent-felt",
        "feil-rekkefolge",
        "to-cv",
        "to-andre-feil",
    ],
)
def test_ugyldig_feilform_gir_server_utilgjengelig(side, testserver, kropp):
    """R7: ugyldige feildata gir aldri NaN, feil feltfeil eller unntak."""
    side.goto(testserver.opphav + "/")
    side.route(
        "**/api/analyse",
        lambda route: route.fulfill(status=422, content_type="application/json", body=kropp),
    )
    assert side.evaluate(KALL_ANALYSER) == SERVER_UTILGJENGELIG


def test_gyldig_lengdefeil_godtas(side, testserver):
    side.goto(testserver.opphav + "/")
    kropp = (
        '{"feil": [{"type": "for_kort", "felt": "cv", "grense": 300, "lengde": 0},'
        ' {"type": "for_lang", "felt": "annonse", "grense": 15000, "lengde": 15001}]}'
    )
    side.route(
        "**/api/analyse",
        lambda route: route.fulfill(status=422, content_type="application/json", body=kropp),
    )
    svar = side.evaluate(KALL_ANALYSER)
    assert svar["ok"] is False
    assert [f["felt"] for f in svar["feil"]] == ["cv", "annonse"]


def test_gyldig_svarform_godtas(side, testserver):
    side.goto(testserver.opphav + "/")
    side.route(
        "**/api/analyse",
        lambda route: route.fulfill(
            status=200,
            content_type="application/json",
            body='{"krav": [], "forslag": [], "soknadsutkast": null}',
        ),
    )
    svar = side.evaluate(KALL_ANALYSER)
    assert svar["ok"] is True


# --- Nytt søknadsutkast (Story 2.5) ------------------------------------------------------

KALL_UTKAST = """async () => {
  try {
    const api = await import('/js/api.js');
    return await api.lagSoknadsutkast({ cv: 'x', annonse: 'y', krav: [] });
  } catch (feil) {
    return { unntak: String(feil) };
  }
}"""


@pytest.mark.parametrize(
    "kropp",
    [
        "null",
        "[]",
        "{}",
        '{"soknadsutkast": null, "metadata": {}}',
        '{"soknadsutkast": 5, "metadata": {}}',
        '{"soknadsutkast": "", "metadata": {}}',
        '{"soknadsutkast": "  \\n ", "metadata": {}}',
        '{"soknadsutkast": "Tekst"}',
        '{"soknadsutkast": "Tekst", "metadata": null}',
        '{"soknadsutkast": "Tekst", "metadata": {}, "ekstra": 1}',
        "ikke json",
    ],
    ids=[
        "null",
        "liste",
        "tomt-objekt",
        "utkast-null",
        "utkast-tall",
        "utkast-tomt",
        "utkast-blankt",
        "uten-metadata",
        "metadata-null",
        "ekstra-felt",
        "ikke-json",
    ],
)
def test_ukjent_utkastform_gir_server_utilgjengelig(side, testserver, kropp):
    side.goto(testserver.opphav + "/")
    side.route(
        "**/api/soknadsutkast",
        lambda route: route.fulfill(status=200, content_type="application/json", body=kropp),
    )
    assert side.evaluate(KALL_UTKAST) == SERVER_UTILGJENGELIG


def test_gyldig_utkastform_godtas(side, testserver):
    side.goto(testserver.opphav + "/")
    side.route(
        "**/api/soknadsutkast",
        lambda route: route.fulfill(
            status=200,
            content_type="application/json",
            body='{"soknadsutkast": "Tekst", "metadata": {"kilde": "ki"}}',
        ),
    )
    svar = side.evaluate(KALL_UTKAST)
    assert svar["ok"] is True
    assert svar["data"]["soknadsutkast"] == "Tekst"


def test_for_lang_uten_felt_godtas_bare_alene(side, testserver):
    """Kravgrensene i `/api/soknadsutkast` gir `for_lang` med `felt: null` (Story 2.4)."""
    side.goto(testserver.opphav + "/")
    kropper = {
        "alene": '{"feil": [{"type": "for_lang", "felt": null, "grense": 100, "lengde": 101}]}',
        "med-annen": '{"feil": [{"type": "for_lang", "felt": null, "grense": 100, "lengde": 101},'
        ' {"type": "for_kort", "felt": "cv", "grense": 300, "lengde": 1}]}',
        "uten-tall": '{"feil": [{"type": "for_lang", "felt": null, "grense": null, "lengde": 1}]}',
    }
    gjeldende = {"kropp": ""}
    side.route(
        "**/api/soknadsutkast",
        lambda route: route.fulfill(
            status=422, content_type="application/json", body=gjeldende["kropp"]
        ),
    )
    resultat = {}
    for navn, kropp in kropper.items():
        gjeldende["kropp"] = kropp
        resultat[navn] = side.evaluate(KALL_UTKAST)
    assert resultat["alene"] == {
        "ok": False,
        "feil": [{"type": "for_lang", "felt": None, "grense": 100, "lengde": 101}],
    }
    assert resultat["med-annen"] == SERVER_UTILGJENGELIG
    assert resultat["uten-tall"] == SERVER_UTILGJENGELIG
