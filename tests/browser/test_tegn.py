"""Felles testvektorer mot Python og `web/js/tegn.js` (AD-14)."""

import json
from pathlib import Path

import pytest

from app.core.inputkontroll import (
    ANNONSE_MIN,
    CV_MIN,
    MAKS,
    TRIMMINGSSETT,
    kontroller,
    lengde,
    trim,
)

pytestmark = pytest.mark.browser

VEKTORER = json.loads(
    (Path(__file__).parents[1] / "mockdata" / "tegnvektorer.json").read_text(encoding="utf-8")
)["vektorer"]
GRENSER = {"cv_min": CV_MIN, "annonse_min": ANNONSE_MIN, "maks": MAKS}

# Bygger teksten med samme oppskrift som Python og kjører tegn.js på hver vektor.
KJOR_JS = """async ({ vektorer, grenser }) => {
  const tegn = await import('/js/tegn.js');
  const bygg = (v) => v.foran + v.kjerne.repeat(v.antall) + v.bak;
  return {
    sett: [...tegn.TRIMMINGSSETT],
    resultat: vektorer.map((v) => {
      const t = bygg(v);
      return {
        lengde: tegn.lengde(t),
        trimmet: tegn.trim(t).length <= 64 ? tegn.trim(t) : null,
        // Samme tekst i begge felt, og hvert felt alene mot en gyldig tekst i det andre.
        avgjorelse: [
          tegn.kontroller(t, t, grenser),
          tegn.kontroller(t, 'y'.repeat(grenser.annonse_min), grenser),
          tegn.kontroller('x'.repeat(grenser.cv_min), t, grenser),
        ],
      };
    }),
  };
}"""


def bygg(v: dict) -> str:
    return v["foran"] + v["kjerne"] * v["antall"] + v["bak"]


@pytest.fixture
def js(side, testserver):
    side.goto(testserver.opphav + "/")
    return side.evaluate(KJOR_JS, {"vektorer": VEKTORER, "grenser": GRENSER})


def test_trimmingssettene_er_like(js):
    assert js["sett"] == sorted(TRIMMINGSSETT)


def test_vektorene_gir_samme_lengde_og_avgjorelse(js):
    for vektor, resultat in zip(VEKTORER, js["resultat"], strict=True):
        tekst = bygg(vektor)
        navn = vektor["navn"]
        assert resultat["lengde"] == vektor["lengde"] == lengde(tekst), navn
        trimmet = trim(tekst)
        if len(trimmet.encode("utf-16-le")) // 2 <= 64:
            assert resultat["trimmet"] == trimmet, navn
        par = [(tekst, tekst), (tekst, "y" * ANNONSE_MIN), ("x" * CV_MIN, tekst)]
        python = [
            [
                {"type": f.type, "felt": f.felt, "grense": f.grense, "lengde": f.lengde}
                for f in kontroller(cv, annonse)
            ]
            for cv, annonse in par
        ]
        assert resultat["avgjorelse"] == python, navn
