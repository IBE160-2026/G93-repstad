"""Statisk side og avslått API-dokumentasjon (AD-13, K8)."""

import pytest


def test_forsiden_serverer_index_html(klient):
    svar = klient.get("/")
    assert svar.status_code == 200
    assert svar.headers["content-type"].startswith("text/html")
    assert '<html lang="nb">' in svar.text


@pytest.mark.parametrize("sti", ["/docs", "/redoc", "/openapi.json"])
def test_api_dokumentasjon_er_slatt_av(klient, sti: str):
    assert klient.get(sti).status_code == 404


def test_ukjent_sti_gir_404(klient):
    assert klient.get("/finnes-ikke").status_code == 404


def test_api_ruter_skygges_ikke_av_statiske_filer(klient):
    svar = klient.get("/api/status")
    assert svar.status_code == 200
    assert svar.headers["content-type"].startswith("application/json")


def test_ukjent_api_sti_gir_404(klient):
    assert klient.get("/api/finnes-ikke").status_code == 404
