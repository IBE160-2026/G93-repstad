"""Kontrastformelen i `tests/kontrast.py` (Story 5.2) mot kjente verdier.

Referanseverdiene er standardpar for WCAG-formelen: svart mot hvitt er 21:1, og #767676
mot hvitt er 4,54:1 (laveste grå som når 4,5:1).
"""

import pytest
from kontrast import (
    bland,
    er_stor_tekst,
    flat_bakgrunn,
    forhold,
    heks,
    tolk_farge,
)

HVIT = (255, 255, 255, 1.0)
SVART = (0, 0, 0, 1.0)


def test_svart_mot_hvitt_er_21():
    assert forhold(SVART, HVIT) == pytest.approx(21.0)
    assert forhold(HVIT, SVART) == pytest.approx(21.0)


def test_lik_farge_er_1():
    assert forhold((29, 78, 216, 1.0), (29, 78, 216, 1.0)) == pytest.approx(1.0)


@pytest.mark.parametrize(
    ("forgrunn", "bakgrunn", "forventet"),
    [
        ("#767676", "#FFFFFF", 4.54),
        ("#1F2937", "#F5F7FA", 13.7),  # text mot background (DESIGN.md)
        ("#8A94A6", "#FFFFFF", 3.1),  # field-border mot hvit (DESIGN.md)
        ("#78350F", "#FEF3C7", 8.1),  # demo-text mot demo-bg (DESIGN.md)
    ],
)
def test_kjente_par(forgrunn, bakgrunn, forventet):
    def rgb(h):
        return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 1.0)

    assert forhold(rgb(forgrunn), rgb(bakgrunn)) == pytest.approx(forventet, abs=0.05)


@pytest.mark.parametrize(
    ("verdi", "forventet"),
    [
        ("rgb(29, 78, 216)", (29, 78, 216, 1.0)),
        ("rgba(0, 0, 0, 0)", (0, 0, 0, 0.0)),
        ("rgba(17, 24, 39, 0.45)", (17, 24, 39, 0.45)),
        ("rgb(1 2 3 / 50%)", (1, 2, 3, 0.5)),
        ("color(srgb 1 0 0)", None),
        ("transparent", None),
    ],
)
def test_tolk_farge(verdi, forventet):
    assert tolk_farge(verdi) == forventet


def test_gjennomsiktig_lag_blandes_med_laget_under():
    # Halvgjennomsiktig svart på hvitt gir midtgrå (127,5).
    assert bland((0, 0, 0, 0.5), HVIT)[:3] == pytest.approx((127.5, 127.5, 127.5))
    # Lag fra elementet og utover: helt gjennomsiktig øverst, så blått, så hvitt lerret.
    assert flat_bakgrunn([(0, 0, 0, 0.0), (29, 78, 216, 1.0)])[:3] == (29, 78, 216)
    # Ingen ugjennomsiktige lag: lerretet er hvitt.
    assert flat_bakgrunn([(0, 0, 0, 0.0)]) == HVIT


def test_stor_tekst():
    assert er_stor_tekst(24, 400)
    assert er_stor_tekst(18.66, 700)
    assert not er_stor_tekst(18.66, 600)
    assert not er_stor_tekst(18, 700)  # seksjonstittelen er 18 px fet: vanlig tekst


def test_heks():
    assert heks((29, 78, 216, 1.0)) == "#1D4ED8"
    assert heks((127.5, 127.5, 127.5, 1.0)) == "#808080"
