"""Felles behandling av råsvar (AD-4, trinn 1, 2 og 4). Kildekontrollen (trinn 3) kommer i 1.4."""

import json
from datetime import date

import pytest
from mockkilde import MockKilde, lag_rasvar, les_mockdata

from app.core.feil import Inputfeil, KIFeil
from app.core.inputkontroll import trim
from app.core.kontrakt import AnalyseForesporsel, Analyseresultat, Metadata
from app.core.modeller import SKJEMAVERSJON, AnalysesvarMedUtkast, AnalysesvarUtenUtkast
from app.core.pipeline import behandle_rasvar, kjor_analyse

CV = les_mockdata("fiktiv_cv.txt")
ANNONSE = les_mockdata("fiktiv_annonse.txt")
GYLDIG = les_mockdata("analysesvar_med_utkast.json")


def metadata() -> Metadata:
    return Metadata(
        kilde="ki",
        modell="mock",
        promptversjon="mock",
        skjemaversjon=SKJEMAVERSJON,
        testkombinasjon=None,
        kjoring=None,
        dato="2026-12-11",
    )


def test_gyldig_rasvar_gir_analyseresultat():
    resultat = behandle_rasvar(lag_rasvar(GYLDIG), CV, AnalysesvarMedUtkast, metadata())
    assert isinstance(resultat, Analyseresultat)
    assert [k.id for k in resultat.krav] == ["K1", "K2", "K3", "K4", "K5"]
    assert resultat.soknadsutkast.startswith("Fiktivt søknadsutkast")
    assert resultat.antall_nedgradert == 0
    assert all(k.kildehenvisning_ubekreftet is False for k in resultat.krav)
    assert "cv_grunnlag" not in resultat.forslag[0].model_dump()
    assert resultat.metadata == metadata()


def test_trinn_4_kopierer_alle_verdier_uendret():
    """Alle feltverdier i krav og forslag går uendret videre (uten `cv_grunnlag`).

    Trinn 3 (kildekontroll) finnes ikke før Story 1.4, så ingenting nedgraderes her.
    """
    forventet = json.loads(GYLDIG)
    resultat = behandle_rasvar(lag_rasvar(GYLDIG), CV, AnalysesvarMedUtkast, metadata())
    data = resultat.model_dump()
    assert data["krav"] == [{**k, "kildehenvisning_ubekreftet": False} for k in forventet["krav"]]
    assert data["forslag"] == [
        {n: v for n, v in f.items() if n != "cv_grunnlag"} for f in forventet["forslag"]
    ]
    assert data["soknadsutkast"] == forventet["soknadsutkast"]


def test_uten_utkast_gir_null():
    rasvar = lag_rasvar(les_mockdata("analysesvar_uten_utkast.json"))
    resultat = behandle_rasvar(rasvar, CV, AnalysesvarUtenUtkast, metadata())
    assert resultat.soknadsutkast is None


@pytest.mark.parametrize("stop_reason", ["max_tokens", "refusal", "tool_use", None, "ukjent_ny"])
def test_feil_svarstatus_gir_ufullstendig_svar(stop_reason):
    rasvar = lag_rasvar(GYLDIG, stop_reason=stop_reason)
    for_kopi = rasvar.model_copy(deep=True)
    with pytest.raises(KIFeil) as feil:
        behandle_rasvar(rasvar, CV, AnalysesvarMedUtkast, metadata())
    assert feil.value.type == "ufullstendig_svar"
    assert rasvar == for_kopi


@pytest.mark.parametrize(
    "tekst",
    [
        "",
        "ikke json",
        "[]",
        GYLDIG[:-5],
        json.dumps({**json.loads(GYLDIG), "ekstra": 1}),
        json.dumps({k: v for k, v in json.loads(GYLDIG).items() if k != "soknadsutkast"}),
    ],
    ids=["tom", "ikke-json", "liste", "avkuttet", "ekstra-felt", "mangler-utkast"],
)
def test_skjemabrudd_gir_ufullstendig_svar(tekst):
    rasvar = lag_rasvar(tekst)
    for_kopi = rasvar.model_copy(deep=True)
    with pytest.raises(KIFeil) as feil:
        behandle_rasvar(rasvar, CV, AnalysesvarMedUtkast, metadata())
    assert feil.value.type == "ufullstendig_svar"
    assert str(feil.value) == "ufullstendig_svar"
    assert feil.value.__cause__ is None
    assert rasvar == for_kopi


def test_rasvaret_er_uendret_etter_vellykket_behandling():
    rasvar = lag_rasvar(GYLDIG)
    for_kopi = rasvar.model_copy(deep=True)
    behandle_rasvar(rasvar, CV, AnalysesvarMedUtkast, metadata())
    assert rasvar == for_kopi
    assert rasvar.rasvar_tekst == GYLDIG


@pytest.mark.anyio
@pytest.mark.parametrize(("med_utkast", "har_utkast"), [(True, True), (False, False)])
async def test_kjor_analyse(med_utkast, har_utkast):
    port = MockKilde()
    foresporsel = AnalyseForesporsel(cv=CV, annonse=ANNONSE, med_utkast=med_utkast)
    resultat = await kjor_analyse(port, foresporsel)
    assert port.kall == [{"cv": trim(CV), "annonse": trim(ANNONSE), "med_utkast": med_utkast}]
    assert (resultat.soknadsutkast is not None) is har_utkast
    assert resultat.metadata.kilde == "ki"
    assert resultat.metadata.modell == "mock"
    assert resultat.metadata.skjemaversjon == SKJEMAVERSJON
    assert resultat.metadata.dato == date.today().isoformat()


@pytest.mark.anyio
async def test_kjor_analyse_sender_feil_fra_porten_videre():
    port = MockKilde(feil=KIFeil("tjenestefeil"))
    with pytest.raises(KIFeil) as feil:
        await kjor_analyse(port, AnalyseForesporsel(cv=CV, annonse=ANNONSE, med_utkast=True))
    assert feil.value.type == "tjenestefeil"


@pytest.mark.anyio
async def test_kjor_analyse_med_ufullstendig_svar_fra_porten():
    port = MockKilde(rasvar=lag_rasvar(GYLDIG, stop_reason="max_tokens"))
    with pytest.raises(KIFeil) as feil:
        await kjor_analyse(port, AnalyseForesporsel(cv=CV, annonse=ANNONSE, med_utkast=True))
    assert feil.value.type == "ufullstendig_svar"


@pytest.mark.anyio
async def test_kjor_analyse_trimmer_selv_og_sender_trimmet_tekst():
    """Backend trimmer uavhengig av frontend (AD-14)."""
    port = MockKilde()
    foresporsel = AnalyseForesporsel(
        cv="﻿ \n" + trim(CV) + "　\r\n",
        annonse=" " + trim(ANNONSE) + "\t",
        med_utkast=True,
    )
    await kjor_analyse(port, foresporsel)
    assert port.kall == [{"cv": trim(CV), "annonse": trim(ANNONSE), "med_utkast": True}]


@pytest.mark.anyio
@pytest.mark.parametrize(
    ("cv", "annonse", "forventet"),
    [
        ("x" * 299, "y" * 200, [("for_kort", "cv", 300, 299)]),
        ("x" * 300, "　" * 5, [("for_kort", "annonse", 200, 0)]),
        (
            "x" * 15_001,
            "y" * 199,
            [("for_lang", "cv", 15_000, 15_001), ("for_kort", "annonse", 200, 199)],
        ),
    ],
    ids=["cv-for-kort", "annonse-bare-mellomrom", "begge-feil"],
)
async def test_kjor_analyse_stopper_lengdefeil_for_porten(cv, annonse, forventet):
    port = MockKilde()
    with pytest.raises(Inputfeil) as feil:
        await kjor_analyse(port, AnalyseForesporsel(cv=cv, annonse=annonse, med_utkast=True))
    assert [(f.type, f.felt, f.grense, f.lengde) for f in feil.value.feil] == forventet
    assert port.kall == []
