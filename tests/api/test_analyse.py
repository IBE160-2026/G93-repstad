"""`POST /api/analyse` med mock-port (AD-5, AD-10, AD-20).

Testene bruker bare falsk nøkkel, `_env_file=None` og innsatt mock-port.
"""

import json

import pytest
from mockkilde import MockKilde, lag_rasvar, les_mockdata

from app.core.feil import KIFeil
from app.core.inputkontroll import trim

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
    assert port.kall == [{"cv": trim(CV), "annonse": trim(ANNONSE), "med_utkast": True}]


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


FYLL = KJENNING + "x" * 15_001  # kjenningsstrengen sikrer at brukerteksten ikke gjengis


@pytest.mark.parametrize(
    ("cv", "annonse", "forventet"),
    [
        ("x" * 299, "y" * 200, [("for_kort", "cv", 300, 299)]),
        (" " + KJENNING + "x" * 300, "y" * 199, [("for_kort", "annonse", 200, 199)]),
        (FYLL[:15_001], "y" * 200, [("for_lang", "cv", 15_000, 15_001)]),
        ("x" * 300, FYLL[:15_001], [("for_lang", "annonse", 15_000, 15_001)]),
        (
            KJENNING,
            FYLL[:15_001],
            [("for_kort", "cv", 300, len(KJENNING)), ("for_lang", "annonse", 15_000, 15_001)],
        ),
        (
            "",
            " 　﻿ \n",
            [("for_kort", "cv", 300, 0), ("for_kort", "annonse", 200, 0)],
        ),
        ("\U0001f600" * 299, "y" * 200, [("for_kort", "cv", 300, 299)]),
        ("\U0001f600" * 15_001, "y" * 200, [("for_lang", "cv", 15_000, 15_001)]),
    ],
    ids=[
        "cv-299",
        "annonse-199",
        "cv-15001",
        "annonse-15001",
        "begge-feil",
        "tom-og-bare-mellomrom",
        "emoji-299",
        "emoji-15001",
    ],
)
def test_lengdefeil_gir_422_uten_kall(lag_klient, falsk_nokkel, cv, annonse, forventet):
    port = MockKilde()
    svar = lag_klient(falsk_nokkel, kilde=port).post(
        "/api/analyse", json={"cv": cv, "annonse": annonse, "med_utkast": True}
    )
    assert svar.status_code == 422
    assert svar.json() == {
        "feil": [
            {"type": t, "felt": felt, "grense": grense, "lengde": lengde}
            for t, felt, grense, lengde in forventet
        ]
    }
    assert KJENNING not in svar.text
    assert port.kall == []


@pytest.mark.parametrize(
    ("cv_lengde", "annonse_lengde"),
    [(300, 200), (15_000, 15_000)],
    ids=["minimum", "maksimum"],
)
def test_grenseverdier_godtas_og_trimmes(lag_klient, falsk_nokkel, cv_lengde, annonse_lengde):
    port = MockKilde()
    svar = lag_klient(falsk_nokkel, kilde=port).post(
        "/api/analyse",
        json={
            "cv": "\t" + "x" * cv_lengde + " ",
            "annonse": " " + "y" * annonse_lengde + "\r\n",
            "med_utkast": False,
        },
    )
    assert svar.status_code == 200
    assert port.kall == [
        {"cv": "x" * cv_lengde, "annonse": "y" * annonse_lengde, "med_utkast": False}
    ]


def test_ubekreftet_sitat_lekker_ikke_i_api_svaret(lag_klient, falsk_nokkel):
    """FR-6, AD-8: et oppdiktet sitat nedgraderes og finnes bare i råsvaret."""
    data = json.loads(les_mockdata("analysesvar_med_utkast.json"))
    data["krav"][0]["kildehenvisning"] = KJENNING + " Sertifisert revisor"
    port = MockKilde(rasvar=lag_rasvar(json.dumps(data, ensure_ascii=False)))
    svar = lag_klient(falsk_nokkel, kilde=port).post(
        "/api/analyse", json={"cv": CV, "annonse": ANNONSE, "med_utkast": True}
    )
    assert svar.status_code == 200
    resultat = svar.json()
    assert resultat["antall_nedgradert"] == 1
    assert resultat["krav"][0] == {
        "id": "K1",
        "tekst": data["krav"][0]["tekst"],
        "kravtype": data["krav"][0]["kravtype"],
        "status": "ikke_oppgitt",
        "kildehenvisning": None,
        "kildehenvisning_ubekreftet": True,
    }
    assert KJENNING not in svar.text
    assert "Sertifisert revisor" not in svar.text


def test_sitat_paa_krav_som_ikke_er_dekket_blir_null_og_lekker_ikke(lag_klient, falsk_nokkel):
    """R6: `ikke_oppgitt` og `mangler` får alltid `null` og telles ikke (AD-8)."""
    data = json.loads(les_mockdata("analysesvar_med_utkast.json"))
    assert [data["krav"][i]["status"] for i in (2, 3)] == ["ikke_oppgitt", "mangler"]
    data["krav"][2]["kildehenvisning"] = KJENNING + " A"
    data["krav"][3]["kildehenvisning"] = KJENNING + " B"
    port = MockKilde(rasvar=lag_rasvar(json.dumps(data, ensure_ascii=False)))
    svar = lag_klient(falsk_nokkel, kilde=port).post(
        "/api/analyse", json={"cv": CV, "annonse": ANNONSE, "med_utkast": True}
    )
    assert svar.status_code == 200
    resultat = svar.json()
    assert resultat["antall_nedgradert"] == 0
    for i, status in ((2, "ikke_oppgitt"), (3, "mangler")):
        assert resultat["krav"][i]["status"] == status
        assert resultat["krav"][i]["kildehenvisning"] is None
        assert resultat["krav"][i]["kildehenvisning_ubekreftet"] is False
    # Bekreftede sitater går videre uendret.
    assert resultat["krav"][0]["kildehenvisning"] == data["krav"][0]["kildehenvisning"]
    assert KJENNING not in svar.text


@pytest.mark.parametrize("med_utkast", [True, False])
def test_cv_grunnlag_sendes_aldri_til_nettleseren(lag_klient, falsk_nokkel, med_utkast):
    """Story 2.1, AC 3 (AD-20): verken feltnavnet eller verdien finnes i svarteksten.
    Forslagene står i modellens rekkefølge, som verken er alfabetisk, omvendt eller
    etter enum/kravid (R1)."""
    navn = "analysesvar_med_utkast.json" if med_utkast else "analysesvar_uten_utkast.json"
    data = json.loads(les_mockdata(navn))
    mal = data["forslag"][0]
    grunnlag = ["CVGRUNNLAG-a1b2c3", "CVGRUNNLAG-d4e5f6", "CVGRUNNLAG-g7h8i9"]
    data["forslag"] = [
        {**mal, "type": "omformuler", "krav_ider": ["K3"], "forslag": "B forslag"},
        {**mal, "type": "flytt", "krav_ider": ["K5"], "forslag": "C forslag"},
        {**mal, "type": "fremhev", "krav_ider": ["K1"], "forslag": "A forslag"},
    ]
    for forslag, verdi in zip(data["forslag"], grunnlag, strict=True):
        forslag["cv_grunnlag"] = verdi
    port = MockKilde(rasvar=lag_rasvar(json.dumps(data, ensure_ascii=False)))
    svar = lag_klient(falsk_nokkel, kilde=port).post(
        "/api/analyse", json={"cv": CV, "annonse": ANNONSE, "med_utkast": med_utkast}
    )
    assert svar.status_code == 200
    assert "cv_grunnlag" not in svar.text
    assert all(verdi not in svar.text for verdi in grunnlag)
    assert [(f["type"], f["forslag"]) for f in svar.json()["forslag"]] == [
        ("omformuler", "B forslag"),
        ("flytt", "C forslag"),
        ("fremhev", "A forslag"),
    ]


@pytest.mark.parametrize(
    ("med_utkast", "mockfil"),
    [
        (False, "analysesvar_med_utkast.json"),  # utkast i svaret: ekstra felt
        (True, "analysesvar_uten_utkast.json"),  # utkast mangler
    ],
    ids=["uten-utkast-faar-utkast", "med-utkast-mangler-utkast"],
)
def test_skjemaet_velges_etter_med_utkast(lag_klient, falsk_nokkel, med_utkast, mockfil):
    """Story 2.3, AC 1: `med_utkast: false` gir `AnalysesvarUtenUtkast` (ingen ekstra
    felt), `true` gir `AnalysesvarMedUtkast`. Feil skjema for svaret gir 502."""
    port = MockKilde(rasvar=lag_rasvar(les_mockdata(mockfil)))
    svar = lag_klient(falsk_nokkel, kilde=port).post(
        "/api/analyse", json={"cv": CV, "annonse": ANNONSE, "med_utkast": med_utkast}
    )
    assert svar.status_code == 502
    assert svar.json() == feilkropp("ufullstendig_svar")
    assert port.kall == [{"cv": trim(CV), "annonse": trim(ANNONSE), "med_utkast": med_utkast}]
