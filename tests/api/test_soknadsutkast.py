"""`POST /api/soknadsutkast` med mock-port (Story 2.4, FR-11, AD-6, AD-8, AD-10, AD-14, AD-20).

Testene bruker bare falsk nøkkel, `_env_file=None` og innsatt mock-port. Ingen KI-kall.
Kravanalysen hentes fra et ekte `/api/analyse`-svar mot mock-porten, slik klienten
sender den videre.
"""

import json

import pytest
from mockkilde import MockKilde, lag_rasvar, les_mockdata

from app.core.feil import KIFeil
from app.core.inputkontroll import MAKS, MAKS_KRAV, MAKS_KRAVFELT, trim

CV = les_mockdata("fiktiv_cv.txt")
ANNONSE = les_mockdata("fiktiv_annonse.txt")
KJENNING = "KJENNINGSSTRENG-4b8e1d"
RUTE = "/api/soknadsutkast"


def feilkropp(feiltype: str, grense: int | None = None, lengde: int | None = None) -> dict:
    return {"feil": [{"type": feiltype, "felt": None, "grense": grense, "lengde": lengde}]}


@pytest.fixture
def validerte_krav(lag_klient, falsk_nokkel) -> list[dict]:
    """Kravanalysen slik `/api/analyse` returnerer den (AD-20)."""
    svar = lag_klient(falsk_nokkel, kilde=MockKilde()).post(
        "/api/analyse", json={"cv": CV, "annonse": ANNONSE, "med_utkast": True}
    )
    assert svar.status_code == 200
    krav = svar.json()["krav"]
    assert any(k["status"] == "dekket" for k in krav)
    return krav


def krav_nr(i: int) -> dict:
    return {
        "id": f"K{i}",
        "tekst": f"Krav {i}",
        "kravtype": "skal_krav",
        "status": "ikke_oppgitt",
        "kildehenvisning": None,
        "kildehenvisning_ubekreftet": False,
    }


def post(klient, kropp):
    """JSON med ASCII-escaping, så enslige surrogater når serveren som `\\ud800`."""
    return klient.post(
        RUTE, content=json.dumps(kropp), headers={"Content-Type": "application/json"}
    )


def send(lag_klient, nokkel, port, krav, cv=CV, annonse=ANNONSE):
    return post(lag_klient(nokkel, kilde=port), {"cv": cv, "annonse": annonse, "krav": krav})


def test_gyldig_utkast_gir_utkastresultat(lag_klient, falsk_nokkel, validerte_krav):
    port = MockKilde()
    svar = send(lag_klient, falsk_nokkel, port, validerte_krav, cv=f"  {CV}\n", annonse=ANNONSE)
    assert svar.status_code == 200
    data = svar.json()
    assert list(data) == ["soknadsutkast", "metadata"]
    forventet = json.loads(les_mockdata("soknadsutkastsvar.json"))["soknadsutkast"]
    assert data["soknadsutkast"] == forventet
    assert data["metadata"]["kilde"] == "ki"
    assert data["metadata"]["modell"] == "mock"
    assert list(data["metadata"]) == [
        "kilde",
        "modell",
        "promptversjon",
        "skjemaversjon",
        "testkombinasjon",
        "kjoring",
        "dato",
    ]
    # Ett kall med trimmet tekst og kravene uendret (alle sitater står i CV-teksten).
    assert port.kall == [{"cv": trim(CV), "annonse": trim(ANNONSE), "krav": validerte_krav}]


def test_tom_kravanalyse_er_lovlig(lag_klient, falsk_nokkel):
    port = MockKilde()
    svar = send(lag_klient, falsk_nokkel, port, [])
    assert svar.status_code == 200
    assert port.kall[0]["krav"] == []


def test_demomodus_gir_409_uten_kall(lag_klient, validerte_krav):
    port = MockKilde()
    svar = send(lag_klient, None, port, validerte_krav)
    assert svar.status_code == 409
    assert svar.json() == feilkropp("ikke_tilgjengelig_i_demo")
    assert port.kall == []


def test_vanlig_modus_uten_port_gir_intern_feil(lag_klient, falsk_nokkel):
    svar = send(lag_klient, falsk_nokkel, None, [])
    assert svar.status_code == 500
    assert svar.json() == feilkropp("intern_feil")


@pytest.mark.parametrize(
    ("cv", "annonse", "forventet"),
    [
        ("a" * 299, ANNONSE, [("for_kort", "cv", 300, 299)]),
        (CV, "b" * 15_001, [("for_lang", "annonse", 15_000, 15_001)]),
        ("  \n", "", [("for_kort", "cv", 300, 0), ("for_kort", "annonse", 200, 0)]),
    ],
    ids=["kort-cv", "lang-annonse", "begge-tomme"],
)
def test_inputkontroll_for_cv_og_annonse_uten_kall(
    lag_klient, falsk_nokkel, cv, annonse, forventet
):
    port = MockKilde()
    svar = send(lag_klient, falsk_nokkel, port, [krav_nr(1)], cv=cv, annonse=annonse)
    assert svar.status_code == 422
    assert svar.json() == {
        "feil": [{"type": t, "felt": f, "grense": g, "lengde": n} for t, f, g, n in forventet]
    }
    assert port.kall == []


@pytest.mark.parametrize(("antall", "status"), [(MAKS_KRAV, 200), (MAKS_KRAV + 1, 422)])
def test_grense_for_antall_krav(lag_klient, falsk_nokkel, antall, status):
    port = MockKilde()
    svar = send(lag_klient, falsk_nokkel, port, [krav_nr(i) for i in range(1, antall + 1)])
    assert svar.status_code == status
    if status == 422:
        assert svar.json() == feilkropp("for_lang", MAKS_KRAV, MAKS_KRAV + 1)
        assert port.kall == []
    else:
        assert len(port.kall[0]["krav"]) == MAKS_KRAV


@pytest.mark.parametrize("felt", ["id", "tekst", "kildehenvisning"])
@pytest.mark.parametrize(("lengde", "status"), [(MAKS_KRAVFELT, 200), (MAKS_KRAVFELT + 1, 422)])
def test_grense_for_kravfelt_i_kodepunkter(lag_klient, falsk_nokkel, felt, lengde, status):
    """1 000 kodepunkter godtas, 1 001 gir 422 uten kall. I `tekst` og `kildehenvisning`
    teller tegn utenfor BMP som ett kodepunkt, og det telles uten trimming (avsluttende
    mellomrom), som `max_length` i AD-7. `id` må følge krav-id-mønsteret (`K` og sifre),
    så der prøves bare lengden."""
    krav = krav_nr(1)
    verdi = "K" + "1" * (lengde - 1) if felt == "id" else "😀" * (lengde - 1) + " "
    krav[felt] = verdi
    port = MockKilde()
    svar = send(lag_klient, falsk_nokkel, port, [krav_nr(2), krav])
    assert svar.status_code == status
    if status == 422:
        assert svar.json() == feilkropp("for_lang", MAKS_KRAVFELT, MAKS_KRAVFELT + 1)
        assert port.kall == []
    else:
        assert len(port.kall) == 1


def test_lengdefeil_i_tekst_meldes_for_kravfeil(lag_klient, falsk_nokkel):
    port = MockKilde()
    krav = [krav_nr(i) for i in range(1, MAKS_KRAV + 2)]
    svar = send(lag_klient, falsk_nokkel, port, krav, cv="kort")
    assert svar.status_code == 422
    assert [f["felt"] for f in svar.json()["feil"]] == ["cv"]
    assert port.kall == []


def test_kildekontrollen_kjores_paa_nytt_for_kallet(lag_klient, falsk_nokkel, validerte_krav):
    """AD-8 på nytt: klienten er ikke autoritativ, og tidligere nedgraderinger bevares."""
    dekket = next(k for k in validerte_krav if k["status"] == "dekket")
    krav = [
        # Dekket med sitat som står i CV-teksten: uendret.
        dekket,
        # Dekket med sitat som ikke står i CV-teksten: nedgraderes.
        {**dekket, "id": "K91", "kildehenvisning": KJENNING},
        # Dekket uten sitat: nedgraderes.
        {**dekket, "id": "K92", "kildehenvisning": None},
        # Tidligere nedgradert: informasjonen bevares.
        {**krav_nr(93), "kildehenvisning_ubekreftet": True},
        # Ikke-dekket med sitat: sitatet fjernes.
        {**krav_nr(94), "status": "mangler", "kildehenvisning": dekket["kildehenvisning"]},
        # Ikke oppgitt med sitat: sitatet fjernes.
        {**krav_nr(96), "kildehenvisning": dekket["kildehenvisning"]},
        # Inkonsistent: dekket og bekreftet, men merket som ubekreftet.
        {**dekket, "id": "K95", "kildehenvisning_ubekreftet": True},
    ]
    port = MockKilde()
    svar = send(lag_klient, falsk_nokkel, port, krav)
    assert svar.status_code == 200
    sendt = port.kall[0]["krav"]
    nedgradert = {"status": "ikke_oppgitt", "kildehenvisning": None}
    assert sendt == [
        dekket,
        {**dekket, "id": "K91", **nedgradert, "kildehenvisning_ubekreftet": True},
        {**dekket, "id": "K92", **nedgradert, "kildehenvisning_ubekreftet": True},
        {**krav_nr(93), "kildehenvisning_ubekreftet": True},
        {**krav_nr(94), "status": "mangler"},
        {**krav_nr(96)},
        {**dekket, "id": "K95"},
    ]
    assert KJENNING not in json.dumps(sendt)


@pytest.mark.parametrize(
    "endring",
    [
        {"ekstra": 1},
        {"status": "ukjent"},
        {"kravtype": "kanskje"},
        {"kildehenvisning_ubekreftet": "true"},
        {"kildehenvisning_ubekreftet": 1},
        {"id": 1},
        {"tekst": None},
        {"tekst": "\ud800"},
        {"kildehenvisning": "a\udfffb"},
        {"id": "x"},
        {"id": "K0"},
        {"id": "K01"},
        {"id": "K1\n"},
        {"tekst": ""},
        {"tekst": " \n\t"},
    ],
    ids=[
        "ekstra-felt",
        "ukjent-status",
        "ukjent-kravtype",
        "bool-som-streng",
        "bool-som-tall",
        "id-som-tall",
        "tekst-null",
        "surrogat-tekst",
        "surrogat-sitat",
        "id-uten-monster",
        "id-k0",
        "id-ledende-null",
        "id-med-linjeskift",
        "tom-tekst",
        "blank-tekst",
    ],
)
def test_ugyldig_krav_gir_400_uten_kall(lag_klient, falsk_nokkel, endring):
    port = MockKilde()
    svar = send(lag_klient, falsk_nokkel, port, [{**krav_nr(1), **endring}])
    assert svar.status_code == 400
    assert svar.json() == feilkropp("ugyldig_foresporsel")
    assert port.kall == []


@pytest.mark.parametrize(
    "kropp",
    [
        {"cv": CV, "annonse": ANNONSE},
        {"cv": CV, "annonse": ANNONSE, "krav": [], "med_utkast": True},
        {"cv": CV, "annonse": ANNONSE, "krav": {}},
        {"cv": "\ud800" + CV, "annonse": ANNONSE, "krav": []},
        [CV],
    ],
    ids=["mangler-krav", "ekstra-felt", "krav-ikke-liste", "surrogat-cv", "liste"],
)
def test_ugyldig_kropp_gir_400_uten_kall(lag_klient, falsk_nokkel, kropp):
    port = MockKilde()
    svar = post(lag_klient(falsk_nokkel, kilde=port), kropp)
    assert svar.status_code == 400
    assert svar.json() == feilkropp("ugyldig_foresporsel")
    assert port.kall == []


@pytest.mark.parametrize(
    ("lag_port", "status", "feiltype"),
    [
        (lambda: MockKilde(rasvar=lag_rasvar("{}")), 502, "ufullstendig_svar"),
        (lambda: MockKilde(rasvar=lag_rasvar("ikke json")), 502, "ufullstendig_svar"),
        (
            lambda: MockKilde(rasvar=lag_rasvar('{"soknadsutkast": "  \\n "}')),
            502,
            "ufullstendig_svar",
        ),
        (
            lambda: MockKilde(rasvar=lag_rasvar('{"soknadsutkast": "Tekst", "krav": []}')),
            502,
            "ufullstendig_svar",
        ),
        (
            lambda: MockKilde(rasvar=lag_rasvar(les_mockdata("analysesvar_med_utkast.json"))),
            502,
            "ufullstendig_svar",
        ),
        (
            lambda: MockKilde(
                rasvar=lag_rasvar(les_mockdata("soknadsutkastsvar.json"), "max_tokens")
            ),
            502,
            "ufullstendig_svar",
        ),
        (lambda: MockKilde(feil=KIFeil("tjenestefeil")), 502, "tjenestefeil"),
        (lambda: MockKilde(feil=KIFeil("ugyldig_nokkel")), 502, "ugyldig_nokkel"),
        (lambda: MockKilde(feil=KIFeil("kvote")), 502, "kvote"),
        (lambda: MockKilde(feil=KIFeil("tidsavbrudd")), 504, "tidsavbrudd"),
        (lambda: MockKilde(feil=KIFeil("nettverksfeil")), 502, "nettverksfeil"),
        (lambda: MockKilde(feil=KIFeil("intern_feil")), 500, "intern_feil"),
    ],
    ids=[
        "tomt-objekt",
        "ikke-json",
        "blankt-utkast",
        "ekstra-felt",
        "analysesvar",
        "max-tokens",
        "tjenestefeil",
        "ugyldig-nokkel",
        "kvote",
        "tidsavbrudd",
        "nettverksfeil",
        "intern-feil",
    ],
)
def test_feil_fra_porten_og_pipeline(lag_klient, falsk_nokkel, lag_port, status, feiltype):
    port = lag_port()
    svar = send(lag_klient, falsk_nokkel, port, [krav_nr(1)], cv=KJENNING + CV)
    assert svar.status_code == status
    assert svar.json() == feilkropp(feiltype)
    assert KJENNING not in svar.text
    assert len(port.kall) == 1


def test_like_krav_id_er_gir_400_uten_kall(lag_klient, falsk_nokkel):
    port = MockKilde()
    svar = send(lag_klient, falsk_nokkel, port, [krav_nr(1), {**krav_nr(2), "id": "K1"}])
    assert svar.status_code == 400
    assert svar.json() == feilkropp("ugyldig_foresporsel")
    assert port.kall == []


def test_for_mange_krav_meldes_for_for_langt_kravfelt(lag_klient, falsk_nokkel):
    krav = [krav_nr(i) for i in range(1, MAKS_KRAV + 2)]
    krav[0]["tekst"] = "x" * (MAKS_KRAVFELT + 1)
    port = MockKilde()
    svar = send(lag_klient, falsk_nokkel, port, krav)
    assert svar.status_code == 422
    assert svar.json() == feilkropp("for_lang", MAKS_KRAV, MAKS_KRAV + 1)
    assert port.kall == []


@pytest.mark.parametrize(
    ("rute", "gyldig_men_for_kort", "ugyldig"),
    [
        (
            "/api/analyse",
            {"cv": "kort", "annonse": "kort", "med_utkast": True},
            {"cv": "kort", "annonse": "kort", "med_utkast": "ja"},
        ),
        (
            RUTE,
            {"cv": "kort", "annonse": "kort", "krav": []},
            {"cv": "kort", "annonse": "kort", "krav": [{"id": "x"}]},
        ),
    ],
    ids=["analyse", "soknadsutkast"],
)
def test_demomodus_validerer_kroppen_forst(lag_klient, rute, gyldig_men_for_kort, ugyldig):
    """I demomodus gir en ugyldig kropp 400 (FastAPI validerer før ruten), mens en gyldig
    kropp gir 409 før inputkontrollen. Ingen kall i noen av tilfellene (AD-5, AD-10)."""
    port = MockKilde()
    klient = lag_klient(kilde=port)
    svar = klient.post(rute, json=ugyldig)
    assert svar.status_code == 400
    assert svar.json() == feilkropp("ugyldig_foresporsel")
    svar = klient.post(rute, json=gyldig_men_for_kort)
    assert svar.status_code == 409
    assert svar.json() == feilkropp("ikke_tilgjengelig_i_demo")
    assert port.kall == []


@pytest.mark.parametrize("tegn", ["😀", "æ"], ids=["utenfor-bmp-escapet", "latin-escapet"])
def test_storste_gyldige_kropp_godtas(lag_klient, falsk_nokkel, tegn):
    """R3: 2 × 15 000 tegn og 100 krav med tre felt på 1 000 tegn, alt ASCII-escapet
    (`\\uXXXX`), er under `MAKS_BYTE` og godtas."""
    cv = tegn * MAKS
    krav = [
        {
            **krav_nr(i),
            # Unik id på nøyaktig 1 000 tegn som følger mønsteret: K9 og i med ledende nuller.
            "id": "K9" + str(i).rjust(MAKS_KRAVFELT - 2, "0"),
            "tekst": tegn * MAKS_KRAVFELT,
            "status": "dekket",
            "kildehenvisning": tegn * MAKS_KRAVFELT,
        }
        for i in range(1, MAKS_KRAV + 1)
    ]
    kropp = json.dumps({"cv": cv, "annonse": cv, "krav": krav})
    assert len(kropp.encode()) > 1024 * 1024
    port = MockKilde()
    svar = lag_klient(falsk_nokkel, kilde=port).post(
        RUTE, content=kropp, headers={"Content-Type": "application/json"}
    )
    assert svar.status_code == 200
    assert len(port.kall[0]["krav"]) == MAKS_KRAV
