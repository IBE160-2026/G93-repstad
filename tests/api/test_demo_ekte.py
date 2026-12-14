"""De ekte lagrede svarene fra E1 i API-et (Story 4.6, FR-15, FR-16, AD-4, AD-16).

Bruker repoets egne data (`data/lagrede-svar/`, laget av `eval/lag_demofiler.py`). Ingen
nøkkel eller en falsk nøkkel, `_env_file=None` og en eksplisitt innsatt mock-port som ikke
skal kalles. Ingen KI-kall.
"""

import json

import pytest
from mockkilde import FALSK_NOKKEL, MockKilde

from app.demo.innlaster import vis_lagret
from app.demo.liste import DATA_MAPPE, FORVENTEDE_IDER


def demofil(tk: str) -> dict:
    return json.loads((DATA_MAPPE / "lagrede-svar" / f"{tk}.json").read_bytes())


@pytest.fixture
def kilde() -> MockKilde:
    return MockKilde()


@pytest.fixture
def demo(lag_klient, kilde):
    """Demomodus uten nøkkel med repoets data. Porten skal aldri kalles."""
    yield lag_klient(None, kilde=kilde)
    assert kilde.kall == [], f"mock-porten ble kalt: {kilde.kall}"


def test_alle_seks_er_tilgjengelige_uten_nokkel(demo):
    assert demo.get("/api/status").json()["modus"] == "demo"
    liste = demo.get("/api/demo").json()["testkombinasjoner"]
    assert [(k["id"], k["tilgjengelig"]) for k in liste] == [(tk, True) for tk in FORVENTEDE_IDER]


@pytest.mark.parametrize("tk", FORVENTEDE_IDER)
def test_lagret_svar_vises_med_metadata_og_uten_ki(demo, tk: str):
    svar = demo.get(f"/api/demo/{tk}")
    assert svar.status_code == 200
    kropp = svar.json()
    assert kropp["metadata"] == {
        "kilde": "lagret",
        "modell": "claude-haiku-5-5",
        "promptversjon": "p2",
        "skjemaversjon": "v1",
        "testkombinasjon": tk,
        "kjoring": 1,
        "dato": "2026-12-14",
    }
    assert kropp["krav"] and kropp["soknadsutkast"]
    # Samme resultat som appens egen innlasting gir; svaret går gjennom pipelinen (AD-4).
    assert kropp == vis_lagret(tk).model_dump(mode="json")


@pytest.mark.parametrize("tk", FORVENTEDE_IDER)
def test_ingen_logg_eller_hashdetaljer_i_svaret(demo, tk: str):
    tekst = demo.get(f"/api/demo/{tk}").text
    fil = demofil(tk)
    for forbudt in (
        fil["request_id"],
        fil["sha256_rasvar"],
        fil["sha256_cv"],
        fil["sdk_versjon"],
        "request_id",
        "sha256",
        "evaluering_id",
        "lagrede-svar",
    ):
        assert forbudt not in tekst, forbudt


@pytest.mark.parametrize("tk", FORVENTEDE_IDER)
def test_samme_svar_med_falsk_nokkel_og_ingen_ki(lag_klient, kilde, tk: str):
    """FR-16, AD-5: demoruten er lik i begge moduser og bruker aldri porten."""
    uten = lag_klient(None, kilde=kilde).get(f"/api/demo/{tk}")
    med = lag_klient(FALSK_NOKKEL, kilde=kilde).get(f"/api/demo/{tk}")
    assert uten.status_code == med.status_code == 200
    assert uten.json() == med.json()
    assert kilde.kall == []
