"""`POST /api/analyse` med mock-port (AD-5, AD-10, AD-20).

Testene bruker bare falsk nøkkel, `_env_file=None` og innsatt mock-port.
"""

import pytest
from mockkilde import MockKilde, lag_rasvar, les_mockdata

from app.core.feil import KIFeil

CV = les_mockdata("fiktiv_cv.txt")
ANNONSE = les_mockdata("fiktiv_annonse.txt")
KJENNING = "KJENNINGSSTRENG-7f3a9c"


def feilkropp(feiltype: str) -> dict:
    return {"feil": [{"type": feiltype, "felt": None, "grense": None, "lengde": None}]}


def test_gyldig_analyse_med_utkast(lag_klient, falsk_nokkel):
    port = MockKilde()
    svar = lag_klient(falsk_nokkel, kilde=port).post(
        "/api/analyse", json={"cv": CV, "annonse": ANNONSE, "med_utkast": True}
    )
    assert svar.status_code == 200
    data = svar.json()
    assert list(data) == ["krav", "forslag", "soknadsutkast", "antall_nedgradert", "metadata"]
    assert isinstance(data["soknadsutkast"], str) and data["soknadsutkast"]
    assert data["antall_nedgradert"] == 0
    assert list(data["krav"][0]) == [
        "id",
        "tekst",
        "kravtype",
        "status",
        "kildehenvisning",
        "kildehenvisning_ubekreftet",
    ]
    assert list(data["forslag"][0]) == ["type", "krav_ider", "forslag", "begrunnelse"]
    assert data["metadata"]["kilde"] == "ki"
    assert list(data["metadata"]) == [
        "kilde",
        "modell",
        "promptversjon",
        "skjemaversjon",
        "testkombinasjon",
        "kjoring",
        "dato",
    ]
    assert port.kall == [{"cv": CV, "annonse": ANNONSE, "med_utkast": True}]


def test_gyldig_analyse_uten_utkast(lag_klient, falsk_nokkel):
    svar = lag_klient(falsk_nokkel, kilde=MockKilde()).post(
        "/api/analyse", json={"cv": CV, "annonse": ANNONSE, "med_utkast": False}
    )
    assert svar.status_code == 200
    assert svar.json()["soknadsutkast"] is None


def test_demomodus_gir_409_uten_kall(lag_klient):
    port = MockKilde()
    svar = lag_klient(kilde=port).post(
        "/api/analyse", json={"cv": CV, "annonse": ANNONSE, "med_utkast": True}
    )
    assert svar.status_code == 409
    assert svar.json() == feilkropp("ikke_tilgjengelig_i_demo")
    assert port.kall == []


def test_vanlig_modus_uten_port_gir_intern_feil(lag_klient, falsk_nokkel):
    """Midlertidig til Story 1.6: `start()` sender ingen port ennå."""
    svar = lag_klient(falsk_nokkel).post(
        "/api/analyse", json={"cv": CV, "annonse": ANNONSE, "med_utkast": True}
    )
    assert svar.status_code == 500
    assert svar.json() == feilkropp("intern_feil")


@pytest.mark.parametrize(
    ("lag_port", "status", "feiltype"),
    [
        (lambda: MockKilde(rasvar=lag_rasvar("{}")), 502, "ufullstendig_svar"),
        (lambda: MockKilde(rasvar=lag_rasvar("ikke json")), 502, "ufullstendig_svar"),
        (
            lambda: MockKilde(
                rasvar=lag_rasvar(les_mockdata("analysesvar_med_utkast.json"), "max_tokens")
            ),
            502,
            "ufullstendig_svar",
        ),
        (lambda: MockKilde(feil=KIFeil("tjenestefeil")), 502, "tjenestefeil"),
        (lambda: MockKilde(feil=KIFeil("tidsavbrudd")), 504, "tidsavbrudd"),
    ],
    ids=["skjemabrudd", "ikke-json", "max-tokens", "tjenestefeil", "tidsavbrudd"],
)
def test_feil_fra_porten_og_pipeline(lag_klient, falsk_nokkel, lag_port, status, feiltype):
    port = lag_port()  # egen mock-port per test
    svar = lag_klient(falsk_nokkel, kilde=port).post(
        "/api/analyse",
        json={"cv": KJENNING + CV, "annonse": ANNONSE, "med_utkast": True},
    )
    assert svar.status_code == status
    assert svar.json() == feilkropp(feiltype)
    assert KJENNING not in svar.text
    assert len(port.kall) == 1


@pytest.mark.parametrize(
    ("kwargs"),
    [
        {"json": {"cv": KJENNING, "annonse": ANNONSE}},
        {"json": {"cv": KJENNING, "annonse": ANNONSE, "med_utkast": "ja"}},
        {"json": {"cv": KJENNING, "annonse": 5, "med_utkast": True}},
        {"json": {"cv": KJENNING, "annonse": ANNONSE, "med_utkast": True, "ekstra": 1}},
        {"json": [KJENNING]},
        {
            "content": '{"cv": "' + KJENNING + '", "annonse": ',
            "headers": {"Content-Type": "application/json"},
        },
        {"content": '{"cv": "' + KJENNING + '", "annonse": "a", "med_utkast": true}'},
        {
            "content": '{"cv": "' + KJENNING + '", "annonse": "a", "med_utkast": true}',
            "headers": {"Content-Type": "text/plain"},
        },
    ],
    ids=[
        "mangler-felt",
        "feil-type",
        "tall-som-tekst",
        "ekstra-felt",
        "liste",
        "ugyldig-json",
        "uten-content-type",
        "text-plain",
    ],
)
def test_ugyldig_foresporsel_gjengir_ikke_inndata(lag_klient, falsk_nokkel, kwargs):
    port = MockKilde()
    svar = lag_klient(falsk_nokkel, kilde=port).post("/api/analyse", **kwargs)
    assert svar.status_code == 400
    assert svar.json() == feilkropp("ugyldig_foresporsel")
    assert KJENNING not in svar.text
    assert "input" not in svar.text
    assert "detail" not in svar.text
    assert port.kall == []
