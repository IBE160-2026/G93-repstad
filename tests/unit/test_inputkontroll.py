"""Lengdekontroll og tegntelling (AD-14, FR-2, FR-3)."""

import json
from pathlib import Path

import pytest

from app.core import inputkontroll
from app.core.feil import HTTP_STATUS, Inputfeil, KIFeil
from app.core.inputkontroll import (
    ANNONSE_MIN,
    CV_MIN,
    MAKS,
    TRIMMINGSSETT,
    kontroller,
    lengde,
    trim,
)

VEKTORFIL = Path(__file__).parents[1] / "mockdata" / "tegnvektorer.json"
VEKTORER = json.loads(VEKTORFIL.read_text(encoding="utf-8"))["vektorer"]

AD14_SETT = {
    0x09, 0x0A, 0x0B, 0x0C, 0x0D, 0x20, 0xA0, 0x1680,
    *range(0x2000, 0x200B),
    0x2028, 0x2029, 0x202F, 0x205F, 0x3000, 0xFEFF,
}  # fmt: skip


def bygg(vektor: dict) -> str:
    return vektor["foran"] + vektor["kjerne"] * vektor["antall"] + vektor["bak"]


def som_tupler(feil: list[KIFeil]) -> list[tuple]:
    return [(f.type, f.felt, f.grense, f.lengde) for f in feil]


def test_trimmingssettet_er_noyaktig_ad14():
    assert TRIMMINGSSETT == frozenset(AD14_SETT)
    assert len(TRIMMINGSSETT) == 25


def test_vektorfila_dekker_hvert_tegn_i_trimmingssettet():
    enkelttegn = {
        ord(v["foran"]) for v in VEKTORER if v["navn"].startswith("U+") and v["lengde"] == 1
    }
    assert enkelttegn == AD14_SETT


def test_samlevektorene_har_hele_trimmingssettet():
    """Vern mot at en editor normaliserer usynlige tegn i vektorfila (F5)."""
    per_navn = {v["navn"]: v for v in VEKTORER}
    assert {ord(t) for t in per_navn["bare-trimmingstegn"]["foran"]} == AD14_SETT
    rundt = per_navn["alle-trimmingstegn-rundt"]
    assert {ord(t) for t in rundt["foran"]} == AD14_SETT
    assert {ord(t) for t in rundt["bak"]} == AD14_SETT


@pytest.mark.parametrize("vektor", VEKTORER, ids=[v["navn"] for v in VEKTORER])
def test_tegnvektorer(vektor):
    assert lengde(bygg(vektor)) == vektor["lengde"]


def test_innebygd_strip_brukes_ikke():
    # str.strip() fjerner U+0085 og U+001C–U+001F, som ikke er i trimmingssettet.
    for tegn in ("\u0085", "\u001c", "\u001f"):
        assert trim(tegn + "a" + tegn) == tegn + "a" + tegn
    kilde = Path(inputkontroll.__file__).read_text(encoding="utf-8")
    assert ".strip(" not in kilde


def test_trim_bevarer_innebygde_tegn():
    assert trim("  a 　 b﻿\n") == "a 　 b"


@pytest.mark.parametrize(
    ("cv_lengde", "annonse_lengde", "forventet"),
    [
        (CV_MIN - 1, ANNONSE_MIN, [("for_kort", "cv", CV_MIN, CV_MIN - 1)]),
        (CV_MIN, ANNONSE_MIN, []),
        (CV_MIN, ANNONSE_MIN - 1, [("for_kort", "annonse", ANNONSE_MIN, ANNONSE_MIN - 1)]),
        (CV_MIN + 1, ANNONSE_MIN + 1, []),
        (MAKS - 1, MAKS - 1, []),
        (MAKS, MAKS, []),
        (MAKS + 1, ANNONSE_MIN, [("for_lang", "cv", MAKS, MAKS + 1)]),
        (CV_MIN, MAKS + 1, [("for_lang", "annonse", MAKS, MAKS + 1)]),
        (
            CV_MIN - 1,
            MAKS + 1,
            [("for_kort", "cv", CV_MIN, CV_MIN - 1), ("for_lang", "annonse", MAKS, MAKS + 1)],
        ),
        (
            0,
            0,
            [("for_kort", "cv", CV_MIN, 0), ("for_kort", "annonse", ANNONSE_MIN, 0)],
        ),
    ],
    ids=[
        "cv-299",
        "cv-300-annonse-200",
        "annonse-199",
        "cv-301-annonse-201",
        "begge-14999",
        "begge-15000",
        "cv-15001",
        "annonse-15001",
        "begge-feil-cv-forst",
        "begge-tomme",
    ],
)
def test_grenser(cv_lengde, annonse_lengde, forventet):
    cv = " \n" + "x" * cv_lengde + " "
    annonse = "　" + "y" * annonse_lengde + "\t"
    assert som_tupler(kontroller(cv, annonse)) == forventet


def test_bare_trimmingstegn_er_tomt():
    tegn = "".join(chr(k) for k in sorted(AD14_SETT))
    assert som_tupler(kontroller(tegn, tegn)) == [
        ("for_kort", "cv", CV_MIN, 0),
        ("for_kort", "annonse", ANNONSE_MIN, 0),
    ]


def test_emoji_teller_som_ett_tegn_per_kodepunkt():
    assert kontroller("\U0001f600" * CV_MIN, "\U0001f600" * ANNONSE_MIN) == []
    assert som_tupler(kontroller("\U0001f600" * (MAKS + 1), "a" * ANNONSE_MIN)) == [
        ("for_lang", "cv", MAKS, MAKS + 1)
    ]


def test_inputfeil_samler_lengdefeil():
    feil = Inputfeil(kontroller("", "a" * (MAKS + 1)))
    assert isinstance(feil, Exception) and not isinstance(feil, KIFeil)
    assert type(feil).__mro__ == (Inputfeil, Exception, BaseException, object)
    assert str(feil) == "for_kort,for_lang"
    assert [f.felt for f in feil.feil] == ["cv", "annonse"]
    assert {HTTP_STATUS[f.type] for f in feil.feil} == {422}


def _kort(felt, grense=300, lengde=1):
    return KIFeil("for_kort", felt=felt, grense=grense, lengde=lengde)


@pytest.mark.parametrize(
    "feil",
    [
        [],
        [KIFeil("tjenestefeil")],
        [KIFeil("tjenestefeil", felt="cv")],
        [KIFeil("for_kort")],
        [_kort("cv"), _kort("cv")],
        [_kort("annonse"), _kort("cv")],
        [_kort("cv"), _kort("annonse"), _kort("annonse")],
        [_kort("cv", grense=None)],
        [_kort("cv", lengde=None)],
        [_kort("cv", lengde=1.0)],
        [_kort("cv", lengde=True)],
        [_kort("cv", lengde=-1)],
    ],
    ids=[
        "tom",
        "annen-type",
        "annen-type-med-felt",
        "uten-felt",
        "to-cv",
        "feil-rekkefolge",
        "tre",
        "grense-none",
        "lengde-none",
        "lengde-float",
        "lengde-bool",
        "lengde-negativ",
    ],
)
def test_inputfeil_godtar_bare_gyldige_lengdefeil(feil):
    with pytest.raises(ValueError):
        Inputfeil(feil)
