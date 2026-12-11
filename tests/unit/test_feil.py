"""Feiltyper og HTTP-status (AD-10)."""

from typing import get_args

import pytest

from app.core.feil import HTTP_STATUS, Feiltype, KIFeil


def test_http_status_har_noyaktig_feiltypene():
    assert set(HTTP_STATUS) == set(get_args(Feiltype))


def test_server_utilgjengelig_finnes_bare_i_frontend():
    assert "server_utilgjengelig" not in get_args(Feiltype)


@pytest.mark.parametrize(
    ("feiltype", "status"),
    [
        ("for_kort", 422),
        ("ugyldig_foresporsel", 400),
        ("ikke_tilgjengelig_i_demo", 409),
        ("ugyldig_nokkel", 502),
        ("tidsavbrudd", 504),
        ("ufullstendig_svar", 502),
        ("intern_feil", 500),
        ("lagret_svar_mangler", 404),
        ("lagret_svar_ugyldig", 500),
    ],
)
def test_utvalgte_statuser_etter_ad10(feiltype, status):
    assert HTTP_STATUS[feiltype] == status


def test_unntaksteksten_er_bare_typen():
    feil = KIFeil("for_kort", felt="cv", grense=300, lengde=12)
    assert str(feil) == "for_kort"
    assert (feil.felt, feil.grense, feil.lengde) == ("cv", 300, 12)


@pytest.mark.parametrize("argumenter", [("ukjent_type",), ("for_kort", "epost")])
def test_ugyldig_type_eller_felt_avvises(argumenter):
    with pytest.raises(ValueError):
        KIFeil(*argumenter)
