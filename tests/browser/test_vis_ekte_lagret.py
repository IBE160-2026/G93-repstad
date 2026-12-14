"""De ekte lagrede svarene fra E1 i nettleseren (Story 4.6, FR-15, FR-16, FR-17).

Serveren startes uten nøkkel (`demoserver`) med repoets egne data, `_env_file=None` og en
eksplisitt innsatt mock-port som feiler testen hvis den kalles. Ingen KI-kall og ingen
nøkkel. Svarene er de faktiske KI-svarene fra den formelle evalueringen E1, ikke fasit.
"""

import json

import pytest
from demotekster import KREVER
from playwright.sync_api import expect
from test_vis_lagret import (
    STUB_UTKLIPP,
    apne,
    lagret_kall,
    sjekk_ingen_ki,
    tilstand,
    utkastfelt,
    vis,
)

from app.demo.innlaster import vis_lagret
from app.demo.liste import FORVENTEDE_IDER

pytestmark = pytest.mark.browser


def metadata(tk: str) -> str:
    return (
        f"Lagret svar, ikke fasit. {tk} · Kjøring 1 · Modell: claude-haiku-5-5 · "
        "Promptversjon: p2 · Dato: 2026-12-14"
    )


@pytest.mark.parametrize("tk", FORVENTEDE_IDER)
def test_ekte_svar_vises_redigeres_og_kopieres_uten_ki(demoside, demoserver, tk: str):
    forventet = vis_lagret(tk)
    forespurte = apne(demoside, demoserver)
    demoside.evaluate(STUB_UTKLIPP)
    vis(demoside, tk)

    # Metadata: kjøring, modell, promptversjon og dato, og «ikke fasit».
    expect(demoside.locator("#metadata")).to_have_text(metadata(tk))
    expect(demoside.locator("#metadata strong")).to_have_text("Lagret svar, ikke fasit.")

    # Kravanalysen, forslagene og utkastet slik pipelinen gir dem.
    expect(demoside.locator("#kravgrupper tbody tr")).to_have_count(len(forventet.krav))
    if forventet.forslag:
        expect(demoside.locator("#seksjon3 .forslag-korttekst")).to_have_text(
            [f.forslag for f in forventet.forslag]
        )
    else:
        expect(demoside.locator("#seksjon3 .ingen-forslag")).to_have_count(1)
    expect(utkastfelt(demoside)).to_have_value(forventet.soknadsutkast)

    # KI-handlingene er deaktivert med forklaring.
    for navn in ("Analyser på nytt", "Generer nytt søknadsutkast"):
        knapp = demoside.get_by_role("button", name=navn)
        expect(knapp).to_be_disabled()
        knapp.click(force=True)
    expect(demoside.locator("#demo-hjelp")).to_have_text(KREVER)
    expect(demoside.locator("#generer-demo-hjelp")).to_have_text(KREVER)

    # Utkastet kan redigeres og kopieres.
    redigert = forventet.soknadsutkast + "\n\nMin egen avslutning."
    utkastfelt(demoside).fill(redigert)
    demoside.get_by_role("button", name="Kopier søknadsutkast").click()
    expect(demoside.locator("#kopier-status")).to_have_text("Kopiert ✓")
    assert demoside.evaluate("() => window.__kopiert") == [redigert]

    t = tilstand(demoside)
    assert t["demo"]["vist"] == tk
    assert t["analyse"]["metadata"]["kilde"] == "lagret"
    assert json.dumps(t["analyse"]["metadata"]) == json.dumps(
        forventet.metadata.model_dump(mode="json")
    )
    assert lagret_kall(forespurte) == [f"/api/demo/{tk}"]
    sjekk_ingen_ki(forespurte, demoserver)


def test_alle_seks_er_tilgjengelige_i_listen(demoside, demoserver):
    apne(demoside, demoserver)
    expect(demoside.locator(".test-option-status")).to_have_count(0)
    for tk in FORVENTEDE_IDER:
        demoside.locator(f'.test-option[data-id="{tk}"]').click()
        expect(demoside.get_by_role("button", name="Vis analyse", exact=True)).to_be_enabled()
        expect(demoside.locator("#ingen-lagret")).to_be_hidden()
