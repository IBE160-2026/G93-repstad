"""`api.js` gir `server_utilgjengelig` for svar med ugyldig JSON eller ukjent form (AD-10).

Svaret på `/api/analyse` erstattes med `page.route` (lokalt i nettleseren, ingen
nettverkstrafikk), og `analyser()` kalles direkte fra modulen i siden.
Regresjonstest for at ingen svarform gir et ukontrollert JavaScript-unntak.
"""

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
