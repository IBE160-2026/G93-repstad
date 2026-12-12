"""Felles behandling av råsvar (AD-4, trinn 1, 2 og 4). Kildekontrollen (trinn 3) kommer i 1.4."""

import json
from datetime import date

import pytest
from mockkilde import MockKilde, lag_rasvar, les_mockdata

from app.core.feil import Inputfeil, KIFeil
from app.core.inputkontroll import trim
from app.core.kontrakt import (
    AnalyseForesporsel,
    Analyseresultat,
    Metadata,
    UtkastForesporsel,
    Utkastresultat,
    ValidertKrav,
)
from app.core.modeller import (
    SKJEMAVERSJON,
    AnalysesvarMedUtkast,
    AnalysesvarUtenUtkast,
    Soknadsutkastsvar,
)
from app.core.pipeline import behandle_rasvar, kjor_analyse, kjor_soknadsutkast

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

    Alle sitatene i mockdataene står ordrett i `fiktiv_cv.txt`, så kildekontrollen
    (trinn 3) bekrefter dem, og de bekreftede sitatene går videre slik KI-en skrev dem.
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


OPPDIKTET = "OPPDIKTET-SITAT-4b1e"


def rasvar_med_ubekreftede() -> str:
    """Mocksvaret med to av tre `dekket`-krav endret: ett oppdiktet, ett uten sitat."""
    data = json.loads(GYLDIG)
    data["krav"][1]["kildehenvisning"] = OPPDIKTET
    data["krav"][4]["kildehenvisning"] = None
    return json.dumps(data, ensure_ascii=False)


def test_trinn_3_nedgraderer_ubekreftede_og_bevarer_rasvaret():
    tekst = rasvar_med_ubekreftede()
    rasvar = lag_rasvar(tekst)
    for_kopi = rasvar.model_copy(deep=True)
    resultat = behandle_rasvar(rasvar, CV, AnalysesvarMedUtkast, metadata())

    assert resultat.antall_nedgradert == 2
    status = [(k.id, k.status, k.kildehenvisning_ubekreftet) for k in resultat.krav]
    assert status == [
        ("K1", "dekket", False),
        ("K2", "ikke_oppgitt", True),
        ("K3", "ikke_oppgitt", False),
        ("K4", "mangler", False),
        ("K5", "ikke_oppgitt", True),
    ]
    assert [k.kildehenvisning for k in resultat.krav][1:] == [None] * 4
    # Råsvaret er uendret, og det oppdiktede sitatet finnes bare der (AD-9).
    assert rasvar == for_kopi
    assert rasvar.rasvar_tekst == tekst
    assert OPPDIKTET in rasvar.rasvar_tekst
    assert OPPDIKTET not in resultat.model_dump_json()


@pytest.mark.anyio
async def test_kildekontrollen_bruker_den_trimmede_cv_teksten():
    """R5: sitatet sammenlignes med CV-teksten som ble sendt til porten (trimmet, AD-14).

    U+FEFF er i trimmingssettet (AD-14), men er et vanlig tegn i kildekontrollen
    (AD-8). Et sitat med U+FEFF foran gir derfor treff bare mot den utrimmede teksten.
    """
    bom = chr(0xFEFF)
    data = json.loads(GYLDIG)
    data["krav"][0]["kildehenvisning"] = bom + trim(CV)[:20]
    port = MockKilde(rasvar=lag_rasvar(json.dumps(data, ensure_ascii=False)))
    foresporsel = AnalyseForesporsel(cv=bom + CV, annonse=ANNONSE, med_utkast=True)
    resultat = await kjor_analyse(port, foresporsel)
    assert port.kall[0]["cv"] == trim(CV)
    assert resultat.krav[0].status == "ikke_oppgitt"
    assert resultat.krav[0].kildehenvisning_ubekreftet is True
    assert resultat.antall_nedgradert == 1


def test_bekreftet_sitat_gaar_videre_slik_ki_en_skrev_det():
    """R6: K1 bekreftes etter normalisering, men sendes videre uendret."""
    data = json.loads(GYLDIG)
    original = data["krav"][0]["kildehenvisning"]
    variant = "  " + original.replace(" ", "\n" + chr(0x00A0), 1) + "\t"
    data["krav"][0]["kildehenvisning"] = variant
    resultat = behandle_rasvar(
        lag_rasvar(json.dumps(data, ensure_ascii=False)), CV, AnalysesvarMedUtkast, metadata()
    )
    assert resultat.krav[0].status == "dekket"
    assert resultat.krav[0].kildehenvisning == variant
    assert resultat.antall_nedgradert == 0


SKJEMAER = [AnalysesvarMedUtkast, AnalysesvarUtenUtkast]


def _grunnsvar(skjema) -> dict:
    """Gyldig grunnsvar for skjemaet; uten utkast fjernes `soknadsutkast`."""
    data = json.loads(GYLDIG)
    if skjema is AnalysesvarUtenUtkast:
        del data["soknadsutkast"]
    return data


def _sett(felt, verdi):
    return lambda forslag: forslag.__setitem__(felt, verdi)


def _slett(felt):
    return lambda forslag: forslag.pop(felt)


@pytest.mark.parametrize("skjema", SKJEMAER)
def test_grunnsvaret_for_forslagstestene_er_gyldig(skjema):
    """Kontroll (R6): uten denne kunne de negative variantene bestå av en annen grunn."""
    data = _grunnsvar(skjema)
    resultat = behandle_rasvar(lag_rasvar(json.dumps(data)), CV, skjema, metadata())
    assert len(resultat.forslag) == len(data["forslag"]) > 0


@pytest.mark.parametrize(
    "endring",
    [
        pytest.param(_sett("krav_ider", []), id="tom-krav-ider"),
        pytest.param(_sett("krav_ider", ["K9"]), id="ukjent-krav-id"),
        pytest.param(_sett("krav_ider", ["K1", "K9"]), id="en-ukjent-blant-kjente"),
        pytest.param(_slett("krav_ider"), id="mangler-krav-ider"),
        pytest.param(_slett("type"), id="mangler-type"),
        pytest.param(_sett("type", None), id="type-null"),
        pytest.param(_sett("type", "fjern"), id="ugyldig-type"),
        pytest.param(_sett("type", "Fremhev"), id="type-store-bokstaver"),
        pytest.param(_sett("forslag", ""), id="tomt-forslag"),
        pytest.param(_slett("forslag"), id="mangler-forslag"),
        pytest.param(_sett("begrunnelse", " \n"), id="blank-begrunnelse"),
        pytest.param(_slett("begrunnelse"), id="mangler-begrunnelse"),
        pytest.param(_sett("cv_grunnlag", ""), id="tomt-cv-grunnlag"),
        pytest.param(_sett("cv_grunnlag", "\t"), id="blankt-cv-grunnlag"),
        pytest.param(_slett("cv_grunnlag"), id="mangler-cv-grunnlag"),
    ],
)
@pytest.mark.parametrize("skjema", SKJEMAER)
def test_ugyldig_forslag_gir_ufullstendig_svar_for_hele_svaret(endring, skjema):
    """Story 2.1, AC 1: gjennom `behandle_rasvar`, for begge analyseskjemaene.
    Grunnsvaret er kontrollert gyldig over."""
    data = _grunnsvar(skjema)
    endring(data["forslag"][0])
    with pytest.raises(KIFeil) as feil:
        behandle_rasvar(lag_rasvar(json.dumps(data, ensure_ascii=False)), CV, skjema, metadata())
    assert feil.value.type == "ufullstendig_svar"


def test_forslag_beholder_modellens_rekkefolge_uten_cv_grunnlag():
    """Rekkefølgen er verken alfabetisk, omvendt eller etter enum/kravid, uansett
    om det sorteres på type, tekst eller første kravid (R1)."""
    data = json.loads(GYLDIG)
    mal = data["forslag"][0]
    data["forslag"] = [
        {**mal, "type": "omformuler", "krav_ider": ["K3"], "forslag": "B forslag"},
        {**mal, "type": "flytt", "krav_ider": ["K5", "K1"], "forslag": "C forslag"},
        {**mal, "type": "fremhev", "krav_ider": ["K1", "K1"], "forslag": "A forslag"},
    ]
    resultat = behandle_rasvar(
        lag_rasvar(json.dumps(data, ensure_ascii=False)), CV, AnalysesvarMedUtkast, metadata()
    )
    assert [(f.type, f.krav_ider, f.forslag) for f in resultat.forslag] == [
        ("omformuler", ["K3"], "B forslag"),
        ("flytt", ["K5", "K1"], "C forslag"),
        ("fremhev", ["K1", "K1"], "A forslag"),
    ]
    assert all("cv_grunnlag" not in f.model_dump() for f in resultat.forslag)


def test_tom_forslagsliste_er_gyldig():
    data = {**json.loads(GYLDIG), "forslag": []}
    resultat = behandle_rasvar(lag_rasvar(json.dumps(data)), CV, AnalysesvarMedUtkast, metadata())
    assert resultat.forslag == []


# --- Nytt søknadsutkast (Story 2.4) ---------------------------------------------

UTKASTSVAR = les_mockdata("soknadsutkastsvar.json")


def test_behandle_rasvar_med_utkastskjema_gir_utkastresultat_og_endrer_ikke_rasvaret():
    rasvar = lag_rasvar(UTKASTSVAR)
    for_kopi = rasvar.model_copy(deep=True)
    resultat = behandle_rasvar(rasvar, CV, Soknadsutkastsvar, metadata())
    assert isinstance(resultat, Utkastresultat)
    assert resultat.soknadsutkast == json.loads(UTKASTSVAR)["soknadsutkast"]
    assert resultat.metadata == metadata()
    assert rasvar == for_kopi


@pytest.mark.parametrize("stop_reason", ["max_tokens", None, "refusal"])
def test_utkastsvar_uten_end_turn_er_ufullstendig(stop_reason):
    with pytest.raises(KIFeil) as feil:
        behandle_rasvar(lag_rasvar(UTKASTSVAR, stop_reason), CV, Soknadsutkastsvar, metadata())
    assert feil.value.type == "ufullstendig_svar"


@pytest.mark.anyio
async def test_kjor_soknadsutkast_kontrollerer_for_kallet():
    port = MockKilde()
    krav = ValidertKrav(
        id="K1",
        tekst="Krav",
        kravtype="skal_krav",
        status="dekket",
        kildehenvisning="Oppdiktet sitat som ikke står i CV-teksten",
        kildehenvisning_ubekreftet=False,
    )
    foresporsel = UtkastForesporsel(cv=f"\n {CV} ", annonse=ANNONSE, krav=[krav])
    resultat = await kjor_soknadsutkast(port, foresporsel)
    assert isinstance(resultat, Utkastresultat)
    assert resultat.metadata.kilde == "ki"
    assert resultat.metadata.dato == date.today().isoformat()
    [kall] = port.kall
    assert kall["cv"] == trim(CV)
    assert kall["krav"][0]["status"] == "ikke_oppgitt"
    assert kall["krav"][0]["kildehenvisning_ubekreftet"] is True


@pytest.mark.anyio
async def test_kjor_soknadsutkast_med_lengdefeil_kaller_ikke_porten():
    port = MockKilde()
    with pytest.raises(Inputfeil):
        await kjor_soknadsutkast(port, UtkastForesporsel(cv="kort", annonse=ANNONSE, krav=[]))
    assert port.kall == []
