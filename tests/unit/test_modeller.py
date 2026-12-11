"""KI-svarskjemaene (AD-7)."""

import json

import pytest
from mockkilde import les_mockdata
from pydantic import ValidationError

from app.core import inputkontroll
from app.core.modeller import (
    SKJEMAVERSJON,
    AnalysesvarMedUtkast,
    AnalysesvarUtenUtkast,
    Annonsekrav,
    Forbedringsforslag,
    Soknadsutkastsvar,
)


def gyldig() -> dict:
    return json.loads(les_mockdata("analysesvar_med_utkast.json"))


def valider(data: dict, skjema=AnalysesvarMedUtkast):
    return skjema.model_validate_json(json.dumps(data))


def test_skjemaversjon_er_satt():
    assert SKJEMAVERSJON == "v1"


def test_feltene_i_skjemaene():
    assert list(Annonsekrav.model_fields) == [
        "id",
        "tekst",
        "kravtype",
        "status",
        "kildehenvisning",
    ]
    assert list(Forbedringsforslag.model_fields) == [
        "type",
        "krav_ider",
        "forslag",
        "begrunnelse",
        "cv_grunnlag",
    ]
    assert list(AnalysesvarMedUtkast.model_fields) == ["krav", "forslag", "soknadsutkast"]
    assert list(AnalysesvarUtenUtkast.model_fields) == ["krav", "forslag"]
    assert list(Soknadsutkastsvar.model_fields) == ["soknadsutkast"]


def test_gyldige_mocksvar():
    assert len(valider(gyldig()).krav) == 5
    assert valider(json.loads(les_mockdata("analysesvar_uten_utkast.json")), AnalysesvarUtenUtkast)
    assert Soknadsutkastsvar.model_validate_json('{"soknadsutkast": "Tekst"}')


def test_tomme_lister_er_lovlige():
    data = {"krav": [], "forslag": [], "soknadsutkast": "Tekst"}
    assert valider(data).krav == []


@pytest.mark.parametrize("kildehenvisning", [None, "", "   "])
def test_dekket_uten_kildehenvisning_er_ikke_strukturfeil(kildehenvisning):
    data = gyldig()
    data["krav"][0]["kildehenvisning"] = kildehenvisning
    assert valider(data).krav[0].status == "dekket"


def _endre(sti, verdi):
    def endre(data):
        mal = data
        for nokkel in sti[:-1]:
            mal = mal[nokkel]
        if verdi is _SLETT:
            del mal[sti[-1]]
        else:
            mal[sti[-1]] = verdi

    return endre


_SLETT = object()


@pytest.mark.parametrize(
    "endring",
    [
        pytest.param(_endre(["ekstra"], "x"), id="ekstra-felt-toppnivå"),
        pytest.param(_endre(["krav", 0, "ekstra"], "x"), id="ekstra-felt-krav"),
        pytest.param(_endre(["forslag", 0, "ekstra"], "x"), id="ekstra-felt-forslag"),
        pytest.param(_endre(["soknadsutkast"], _SLETT), id="mangler-soknadsutkast"),
        pytest.param(_endre(["krav", 0, "kravtype"], "bor_krav"), id="ugyldig-kravtype"),
        pytest.param(_endre(["krav", 0, "status"], "delvis"), id="ugyldig-status"),
        pytest.param(_endre(["krav", 0, "id"], "K0"), id="id-K0"),
        pytest.param(_endre(["krav", 0, "id"], "k1"), id="id-små-bokstaver"),
        pytest.param(_endre(["krav", 0, "id"], "K01"), id="id-ledende-null"),
        pytest.param(_endre(["krav", 0, "id"], "K1 "), id="id-mellomrom"),
        pytest.param(_endre(["krav", 1, "id"], "K1"), id="dobbel-id"),
        pytest.param(_endre(["krav", 0, "tekst"], "  \n"), id="blank-tekst"),
        pytest.param(_endre(["krav", 0, "kildehenvisning"], _SLETT), id="mangler-kildehenvisning"),
        pytest.param(_endre(["forslag", 0, "type"], _SLETT), id="mangler-type"),
        pytest.param(_endre(["forslag", 0, "type"], "fjern"), id="ugyldig-type"),
        pytest.param(_endre(["forslag", 0, "cv_grunnlag"], _SLETT), id="mangler-cv-grunnlag"),
        pytest.param(_endre(["forslag", 0, "cv_grunnlag"], " "), id="blank-cv-grunnlag"),
        pytest.param(_endre(["forslag", 0, "forslag"], ""), id="tomt-forslag"),
        pytest.param(_endre(["forslag", 0, "begrunnelse"], "\t"), id="blank-begrunnelse"),
        pytest.param(_endre(["forslag", 0, "krav_ider"], []), id="tom-krav-ider"),
        pytest.param(_endre(["forslag", 0, "krav_ider"], ["K9"]), id="ukjent-krav-id"),
        pytest.param(_endre(["soknadsutkast"], " "), id="blankt-soknadsutkast"),
        pytest.param(_endre(["krav", 0, "tekst"], 5), id="tall-som-tekst"),
    ],
)
def test_skjemabrudd_avvises(endring):
    data = gyldig()
    endring(data)
    with pytest.raises(ValidationError):
        valider(data)


def test_over_maks_antall_krav_avvises():
    krav = gyldig()["krav"][2]
    data = {
        "krav": [{**krav, "id": f"K{i}"} for i in range(1, inputkontroll.MAKS_KRAV + 2)],
        "forslag": [],
        "soknadsutkast": "Tekst",
    }
    with pytest.raises(ValidationError):
        valider(data)
    data["krav"] = data["krav"][: inputkontroll.MAKS_KRAV]
    assert len(valider(data).krav) == inputkontroll.MAKS_KRAV


@pytest.mark.parametrize("felt", ["tekst", "kildehenvisning"])
def test_kravfelt_over_maks_lengde_avvises(felt):
    data = gyldig()
    # Tegn utenfor BMP: grensen gjelder kodepunkter, ikke UTF-16-enheter.
    data["krav"][0][felt] = "😀" * inputkontroll.MAKS_KRAVFELT
    assert valider(data)
    data["krav"][0][felt] = "😀" * (inputkontroll.MAKS_KRAVFELT + 1)
    with pytest.raises(ValidationError):
        valider(data)


def test_id_lenger_enn_maks_avvises():
    data = gyldig()
    data["krav"][0]["id"] = "K" + "1" * inputkontroll.MAKS_KRAVFELT
    with pytest.raises(ValidationError):
        valider(data)


def test_grensene_er_felles_konstanter():
    assert inputkontroll.MAKS_KRAV == 100
    assert inputkontroll.MAKS_KRAVFELT == 1000
