"""Porten `KIKilde` (AD-1, AD-3).

Kjernen bruker porten strukturelt uten å importere `app.ki` (AD-1). Prosjektet
har ingen statisk typekontroll, så samsvaret kontrolleres her: `runtime_checkable`
ser bare at metodene finnes, derfor sammenlignes også signaturene med `inspect`.
"""

import inspect

import pytest
from mockkilde import MockKilde

from app.ki.port import KIKilde

OPERASJONER = ["analyser", "lag_soknadsutkast"]


def test_porten_har_to_asynkrone_operasjoner():
    offentlige = sorted(n for n, _ in inspect.getmembers(KIKilde) if not n.startswith("_"))
    assert offentlige == OPERASJONER
    for navn in OPERASJONER:
        assert inspect.iscoroutinefunction(getattr(KIKilde, navn))


def test_signaturene_i_porten():
    assert list(inspect.signature(KIKilde.analyser).parameters) == [
        "self",
        "cv",
        "annonse",
        "med_utkast",
    ]
    assert list(inspect.signature(KIKilde.lag_soknadsutkast).parameters) == [
        "self",
        "cv",
        "annonse",
        "krav",
    ]


def test_mockkilden_er_en_kikilde():
    assert isinstance(MockKilde(), KIKilde)


@pytest.mark.parametrize("navn", OPERASJONER)
def test_mockkilden_har_samme_signaturer_som_porten(navn):
    port = getattr(KIKilde, navn)
    mock = getattr(MockKilde, navn)
    assert inspect.iscoroutinefunction(mock)
    assert inspect.signature(mock) == inspect.signature(port)


def test_objekt_uten_operasjonene_er_ikke_en_kikilde():
    assert not isinstance(object(), KIKilde)
