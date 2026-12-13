"""GET /api/demo/{id} – innlasting og integritetskontroll av lagrede svar (Story 3.4).

Sporbarhet: FR-15 (teknisk), FR-16, FR-6, AD-4, AD-5, AD-16, AD-17, AD-20.
Alle demofiler er **konstruerte testfixtures** fra `tests/mockdata/demofiler/` eller
varianter av dem i `tmp_path`, aldri KI-svar (se README der). Ingen nøkkel eller en falsk
nøkkel, `_env_file=None` og en eksplisitt innsatt mock-port som ikke skal kalles.
"""

import hashlib
import json
from pathlib import Path

import pytest
from demodata import DEMOFILER, TESTDATA, lag_datamappe
from mockkilde import FALSK_NOKKEL, MockKilde

from app.core.kontrakt import Metadata, Rasvar
from app.core.modeller import AnalysesvarMedUtkast
from app.core.pipeline import behandle_rasvar

FIXTURE = json.loads((DEMOFILER / "T1.json").read_text(encoding="utf-8"))


def _feil(type_: str) -> dict:
    return {"feil": [{"type": type_, "felt": None, "grense": None, "lengde": None}]}


MANGLER = _feil("lagret_svar_mangler")
UGYLDIG = _feil("lagret_svar_ugyldig")
INTERN = _feil("intern_feil")
UTENFOR = "FIKTIVT-INNHOLD-UTENFOR-DATAMAPPEN"


@pytest.fixture
def kilde() -> MockKilde:
    return MockKilde()


@pytest.fixture
def hent(lag_klient, kilde):
    """Henter fra en app med `datamappe`. Én klient per (nøkkel, datamappe) (P9), og porten
    skal aldri kalles, uansett modus."""
    klienter = {}

    def _hent(datamappe: Path, sti: str = "/api/demo/T1", nokkel: str | None = None):
        if (nokkel, datamappe) not in klienter:
            klienter[nokkel, datamappe] = lag_klient(nokkel, kilde=kilde, datamappe=datamappe)
        return klienter[nokkel, datamappe].get(sti)

    yield _hent
    assert kilde.kall == [], f"mock-porten ble kalt i demoruten: {kilde.kall}"


def _ingen_detaljer(svar, tmp_path: Path) -> None:
    for forbudt in (
        str(tmp_path),
        "lagrede-svar",
        "testdata",
        ".json",
        ".txt",
        "sha256",
        "request_id",
        "testfixture",
        "Traceback",
        FIXTURE["sha256_cv"],
        UTENFOR,
    ):
        assert forbudt not in svar.text


def _forvent(svar, status: int, kropp: dict, tmp_path: Path) -> None:
    """Ett kall, statuskode, kropp og ingen detaljer i feilsvaret (P9)."""
    assert (svar.status_code, svar.json()) == (status, kropp)
    _ingen_detaljer(svar, tmp_path)


def _skriv_demofil(datamappe: Path, innhold, id_: str = "T1") -> None:
    fil = datamappe / "lagrede-svar" / f"{id_}.json"
    tekst = innhold if isinstance(innhold, str) else json.dumps(innhold, ensure_ascii=False)
    fil.write_text(tekst, encoding="utf-8")


def _med(**endringer) -> dict:
    return {**FIXTURE, **endringer}


def _uten(felt: str) -> dict:
    return {k: v for k, v in FIXTURE.items() if k != felt}


def _rehash(demofil: dict) -> dict:
    """Ny hash for et endret råsvar, så bare den kontrollen som testes, slår ut."""
    return {
        **demofil,
        "sha256_rasvar": hashlib.sha256(demofil["rasvar_tekst"].encode()).hexdigest(),
    }


# --- Gyldig demofil --------------------------------------------------------------------


def test_gyldig_demofil_gir_analyseresultat_merket_lagret(hent, tmp_path: Path):
    datamappe = lag_datamappe(tmp_path, demofiler=("T1",))
    svar = hent(datamappe)
    assert svar.status_code == 200
    kropp = svar.json()
    assert set(kropp) == {"krav", "forslag", "soknadsutkast", "antall_nedgradert", "metadata"}
    # Kilden er «lagret», og de opprinnelige metadataene er beholdt.
    assert kropp["metadata"] == {
        "kilde": "lagret",
        "modell": FIXTURE["modell"],
        "promptversjon": FIXTURE["promptversjon"],
        "skjemaversjon": FIXTURE["skjemaversjon"],
        "testkombinasjon": "T1",
        "kjoring": FIXTURE["kjoring"],
        "dato": "2026-12-13",
    }
    assert kropp["soknadsutkast"].startswith("KONSTRUERT TESTFIXTURE, IKKE ET KI-SVAR.")


def test_ugyldig_sitat_nedgraderes_og_gyldige_krav_beholdes(hent, tmp_path: Path):
    """FR-6, AD-8: K6 har et sitat som ikke står i CV1. De andre kravene er uendret."""
    datamappe = lag_datamappe(tmp_path, demofiler=("T1",))
    kropp = hent(datamappe).json()
    rasvar = json.loads(FIXTURE["rasvar_tekst"])
    assert kropp["antall_nedgradert"] == 1
    for krav, opprinnelig in zip(kropp["krav"], rasvar["krav"], strict=True):
        assert krav["id"] == opprinnelig["id"]
        assert krav["tekst"] == opprinnelig["tekst"]
        assert krav["kravtype"] == opprinnelig["kravtype"]
        if krav["id"] == "K6":
            assert krav["status"] == "ikke_oppgitt"
            assert krav["kildehenvisning"] is None
            assert krav["kildehenvisning_ubekreftet"] is True
        else:
            assert krav["status"] == "dekket"
            assert krav["kildehenvisning"] == opprinnelig["kildehenvisning"]
            assert krav["kildehenvisning_ubekreftet"] is False
    assert [f["forslag"] for f in kropp["forslag"]] == [f["forslag"] for f in rasvar["forslag"]]


def test_samme_behandling_som_vanlig_modus(hent, tmp_path: Path):
    """AD-4: resultatet er nøyaktig det `behandle_rasvar` gir for samme råsvar og CV."""
    datamappe = lag_datamappe(tmp_path, demofiler=("T1",))
    kropp = hent(datamappe).json()
    felt = {k: FIXTURE[k] for k in Rasvar.model_fields}
    metadata = Metadata.model_validate(kropp["metadata"])
    cv = (TESTDATA / "CV1.txt").read_text(encoding="utf-8").strip()
    forventet = behandle_rasvar(Rasvar(**felt), cv, AnalysesvarMedUtkast, metadata)
    assert kropp == forventet.model_dump(mode="json")


def test_ingen_hasher_eller_logginformasjon_i_svaret(hent, tmp_path: Path):
    datamappe = lag_datamappe(tmp_path, demofiler=("T1",))
    tekst = hent(datamappe).text
    for forbudt in (
        "sha256",
        FIXTURE["sha256_rasvar"],
        FIXTURE["sha256_cv"],
        "request_id",
        FIXTURE["request_id"],
        "input_tokens",
        "evaluering_id",
        "sdk_versjon",
        "rasvar_tekst",
        str(tmp_path),
        ".txt",
    ):
        assert forbudt not in tekst


@pytest.mark.parametrize(
    ("tidspunkt", "dato"),
    [("2026-12-13T23:30:00-05:00", "2026-12-13"), ("2026-01-02T00:00:00Z", "2026-01-02")],
)
def test_dato_er_datodelen_av_tidspunktet(hent, tmp_path: Path, tidspunkt, dato):
    datamappe = lag_datamappe(tmp_path)
    _skriv_demofil(datamappe, _med(tidspunkt=tidspunkt))
    assert hent(datamappe).json()["metadata"]["dato"] == dato


def test_ukjente_metadata_godtas(hent, tmp_path: Path):
    """P6: `"ukjent"` er dokumentert for tokenbruk (AD-15) og godtas fortsatt."""
    datamappe = lag_datamappe(tmp_path)
    _skriv_demofil(datamappe, _med(input_tokens="ukjent", output_tokens=0, request_id="ukjent"))
    assert hent(datamappe).status_code == 200


@pytest.mark.parametrize("kjoring", [1, 2, 3])
def test_kjoring_en_til_tre_godtas(hent, tmp_path: Path, kjoring):
    datamappe = lag_datamappe(tmp_path)
    _skriv_demofil(datamappe, _med(kjoring=kjoring))
    assert hent(datamappe).json()["metadata"]["kjoring"] == kjoring


# --- Begge moduser (P10) ---------------------------------------------------------------


def _demo_og_vanlig(hent, datamappe: Path, sti: str):
    demo = hent(datamappe, sti)
    vanlig = hent(datamappe, sti, nokkel=FALSK_NOKKEL)
    return demo, vanlig


@pytest.mark.parametrize(
    ("oppsett", "sti", "status"),
    [
        ({"demofiler": ("T1",)}, "/api/demo/T1", 200),
        ({"demofiler": ("T1",)}, "/api/demo/T2", 404),
        ({"demofiler": ("T1",)}, "/api/demo/T7", 404),
        ({"tilgjengelige": ("T1",)}, "/api/demo/T1", 500),
    ],
    ids=["gyldig", "mangler", "ukjent_id", "ugyldig"],
)
def test_samme_svar_med_og_uten_nokkel(hent, kilde, tmp_path: Path, oppsett, sti, status):
    """AD-5, FR-16: hele svaret er likt i demomodus og vanlig modus, og porten kalles ikke
    i noen av dem (også kontrollert av `hent` ved teardown)."""
    datamappe = lag_datamappe(tmp_path, **oppsett)
    demo, vanlig = _demo_og_vanlig(hent, datamappe, sti)
    assert demo.status_code == vanlig.status_code == status
    assert demo.json() == vanlig.json()
    assert demo.headers["content-type"] == vanlig.headers["content-type"]
    assert kilde.kall == []
    if status == 200:
        assert demo.json()["metadata"]["kilde"] == "lagret"


# --- Feil SHA-256 ----------------------------------------------------------------------


@pytest.mark.parametrize("felt", ["sha256_rasvar", "sha256_cv", "sha256_annonse"])
def test_feil_hash_i_demofilen(hent, tmp_path: Path, felt):
    datamappe = lag_datamappe(tmp_path)
    _skriv_demofil(datamappe, _med(**{felt: "0" * 64}))
    _forvent(hent(datamappe), 500, UGYLDIG, tmp_path)


def test_endret_rasvar_med_gammel_hash(hent, tmp_path: Path):
    datamappe = lag_datamappe(tmp_path)
    _skriv_demofil(datamappe, _med(rasvar_tekst=FIXTURE["rasvar_tekst"].replace("K1", "K9", 1)))
    _forvent(hent(datamappe), 500, UGYLDIG, tmp_path)


@pytest.mark.parametrize("fil", ["CV1.txt", "A1.txt"])
def test_endret_cv_eller_annonsefil(hent, tmp_path: Path, fil):
    """Hashen gjelder fila slik den ligger i `testdata/` (AD-16): én endret byte avvises."""
    datamappe = lag_datamappe(tmp_path, demofiler=("T1",))
    sti = datamappe / "testdata" / fil
    sti.write_bytes(sti.read_bytes() + b" ")
    _forvent(hent(datamappe), 500, UGYLDIG, tmp_path)


def test_enslig_surrogat_i_rasvaret(hent, tmp_path: Path):
    """P8: et enslig surrogat (`\\ud800`, gyldig JSON-escape) kan ikke kodes som UTF-8, så
    råsvarhashen kan ikke beregnes. Det skal gi `lagret_svar_ugyldig`, ikke `intern_feil`."""
    datamappe = lag_datamappe(tmp_path)
    tekst = json.dumps(_med(rasvar_tekst="PLASSHOLDER"), ensure_ascii=False)
    tekst = tekst.replace('"PLASSHOLDER"', '"svar \\ud800 slutt"')
    assert "\\ud800" in tekst
    _skriv_demofil(datamappe, tekst)
    _forvent(hent(datamappe), 500, UGYLDIG, tmp_path)


# --- Versjon, id og tidspunkt ----------------------------------------------------------


@pytest.mark.parametrize(
    "endring",
    [{"skjemaversjon": "v0"}, {"promptversjon": "p1"}, {"promptversjon": "p2 "}],
    ids=["skjemaversjon", "promptversjon", "promptversjon_med_mellomrom"],
)
def test_feil_versjon(hent, tmp_path: Path, endring):
    datamappe = lag_datamappe(tmp_path)
    _skriv_demofil(datamappe, _med(**endring))
    _forvent(hent(datamappe), 500, UGYLDIG, tmp_path)


def test_feil_testkombinasjon_i_demofilen(hent, tmp_path: Path):
    datamappe = lag_datamappe(tmp_path)
    _skriv_demofil(datamappe, _med(testkombinasjon="T2"))
    _forvent(hent(datamappe), 500, UGYLDIG, tmp_path)


@pytest.mark.parametrize(
    "tidspunkt",
    [
        "2026-12-13T12:00:00",
        "2026-12-13",
        "13.12.2026 12:00",
        "2026-13-01T00:00:00+00:00",
        "ikke et tidspunkt",
        "",
        " ",
    ],
)
def test_ugyldig_tidspunkt(hent, tmp_path: Path, tidspunkt):
    datamappe = lag_datamappe(tmp_path)
    _skriv_demofil(datamappe, _med(tidspunkt=tidspunkt))
    _forvent(hent(datamappe), 500, UGYLDIG, tmp_path)


# --- Ugyldig struktur -----------------------------------------------------------------


@pytest.mark.parametrize("felt", list(FIXTURE))
def test_obligatorisk_felt_mangler(hent, tmp_path: Path, felt):
    datamappe = lag_datamappe(tmp_path)
    _skriv_demofil(datamappe, _uten(felt))
    _forvent(hent(datamappe), 500, UGYLDIG, tmp_path)


UGYLDIGE_VERDIER = {
    "ekstra_felt": _med(ekstra="nei"),
    "kjoring_tekst": _med(kjoring="1"),
    "kjoring_null": _med(kjoring=0),
    "kjoring_fire": _med(kjoring=4),
    "forsok_fire": _med(forsok=4),
    "forsok_null": _med(forsok=0),
    "forsok_desimal": _med(forsok=1.0),
    "id_ukjent": _med(testkombinasjon="T7"),
    "sha_store_bokstaver": _med(sha256_cv=FIXTURE["sha256_cv"].upper()),
    "sha_for_kort": _med(sha256_cv=FIXTURE["sha256_cv"][:63]),
    "tokens_annen_tekst": _med(input_tokens="mange"),
    "tokens_negative_input": _med(input_tokens=-1),
    "tokens_negative_output": _med(output_tokens=-5),
    "tokens_desimal": _med(output_tokens=1.5),
    "request_id_tom": _med(request_id=""),
    "request_id_blank": _med(request_id="  "),
    "innstillinger_liste": _med(innstillinger=[]),
    "innstillinger_nestet": _med(innstillinger={"a": {"b": 1}}),
    "blank_evaluering_id": _med(evaluering_id="  "),
    "blank_modell": _med(modell=""),
    "rasvar_tall": _med(rasvar_tekst=1),
    "stop_reason_max_tokens": _med(stop_reason="max_tokens"),
    "stop_reason_null": _med(stop_reason=None),
    "rasvar_ikke_json": _rehash(_med(rasvar_tekst="ikke json")),
    "rasvar_uten_utkast": _rehash(
        _med(rasvar_tekst=json.dumps({"krav": [], "forslag": []}, ensure_ascii=False))
    ),
    "rasvar_ekstra_felt": _rehash(
        _med(
            rasvar_tekst=json.dumps(
                {**json.loads(FIXTURE["rasvar_tekst"]), "ekstra": "x"}, ensure_ascii=False
            )
        )
    ),
}


@pytest.mark.parametrize("demofil", UGYLDIGE_VERDIER.values(), ids=UGYLDIGE_VERDIER.keys())
def test_ugyldige_verdier(hent, tmp_path: Path, demofil):
    datamappe = lag_datamappe(tmp_path)
    _skriv_demofil(datamappe, demofil)
    _forvent(hent(datamappe), 500, UGYLDIG, tmp_path)


def _dupliser(tekst: str, felt: str) -> str:
    """Legger feltet til en gang til med **samme** verdi, rett etter det første."""
    verdi = json.dumps(FIXTURE[felt], ensure_ascii=False)
    gammel = f'"{felt}": {verdi}'
    assert tekst.count(gammel) == 1, felt
    return tekst.replace(gammel, f"{gammel}, {gammel}", 1)


@pytest.mark.parametrize("felt", ["evaluering_id", "kjoring", "sha256_cv", "rasvar_tekst"])
def test_like_nokler_med_samme_verdi_avvises(hent, tmp_path: Path, felt):
    """P5: hashen og verdiene er riktige, så bare kontrollen av like nøkler slår ut."""
    datamappe = lag_datamappe(tmp_path)
    _skriv_demofil(datamappe, _dupliser(json.dumps(FIXTURE, ensure_ascii=False), felt))
    _forvent(hent(datamappe), 500, UGYLDIG, tmp_path)


def test_like_nokler_i_nestet_objekt_avvises(hent, tmp_path: Path):
    """P5: `innstillinger` er et nestet objekt i kontrakten; like nøkler der avvises også."""
    datamappe = lag_datamappe(tmp_path)
    tekst = json.dumps(FIXTURE, ensure_ascii=False)
    gammel = '"max_tokens": 8000'
    assert tekst.count(gammel) == 1
    _skriv_demofil(datamappe, tekst.replace(gammel, f"{gammel}, {gammel}", 1))
    _forvent(hent(datamappe), 500, UGYLDIG, tmp_path)


def test_demofil_uten_like_nokler_godtas(hent, tmp_path: Path):
    # Kontroll av at testene over avviser bare på grunn av duplikatet.
    datamappe = lag_datamappe(tmp_path)
    _skriv_demofil(datamappe, json.dumps(FIXTURE, ensure_ascii=False))
    assert hent(datamappe).status_code == 200


@pytest.mark.parametrize(
    "innhold",
    [
        "",
        "{",
        "[]",
        "null",
        '"T1"',
        "[" * 100_000 + "]" * 100_000,
        json.dumps(_med(kjoring=None)).replace("null", "NaN"),
        # `innstillinger` godtar flyttall, så her stopper bare NaN-kontrollen i `les_json`.
        json.dumps(_med(innstillinger={"temperature": None})).replace("null", "NaN"),
        json.dumps(_med(innstillinger={"temperature": None})).replace("null", "Infinity"),
    ],
    ids=["tom", "avbrutt", "liste", "null", "streng", "dyp", "nan", "nan_flyttall", "infinity"],
)
def test_ugyldig_json(hent, tmp_path: Path, innhold):
    datamappe = lag_datamappe(tmp_path)
    _skriv_demofil(datamappe, innhold)
    _forvent(hent(datamappe), 500, UGYLDIG, tmp_path)


def test_ugyldig_utf8_i_demofilen(hent, tmp_path: Path):
    datamappe = lag_datamappe(tmp_path)
    (datamappe / "lagrede-svar" / "T1.json").write_bytes(b'{"evaluering_id": "\xff"}')
    _forvent(hent(datamappe), 500, UGYLDIG, tmp_path)


# --- Mangler ---------------------------------------------------------------------------


def _post(id_: str = "T1") -> dict:
    return {"testkombinasjon": id_, "evaluering_id": "TESTFIXTURE", "antall_forsok": 3}


def _liste(lag_klient, datamappe: Path):
    return lag_klient(datamappe=datamappe).get("/api/demo")


def test_uten_demofil_gir_mangler(hent, lag_klient, tmp_path: Path):
    datamappe = lag_datamappe(tmp_path, demofiler=("T1",))
    _forvent(hent(datamappe, "/api/demo/T2"), 404, MANGLER, tmp_path)
    assert _liste(lag_klient, datamappe).json()["testkombinasjoner"][1]["tilgjengelig"] is False


def test_mangler_json_har_forrang_foran_demofil(hent, lag_klient, tmp_path: Path):
    datamappe = lag_datamappe(tmp_path, demofiler=("T1",), mangler=[_post("T1")])
    _forvent(hent(datamappe), 404, MANGLER, tmp_path)
    assert _liste(lag_klient, datamappe).json()["testkombinasjoner"][0]["tilgjengelig"] is False


def test_mangler_for_en_annen_paavirker_ikke(hent, tmp_path: Path):
    datamappe = lag_datamappe(tmp_path, demofiler=("T1",), mangler=[_post("T3")])
    assert hent(datamappe).status_code == 200
    _forvent(hent(datamappe, "/api/demo/T3"), 404, MANGLER, tmp_path)


def test_mangler_leses_for_testdataene(hent, tmp_path: Path):
    """P3: en kombinasjon som mangler, gir 404 selv om testdataene er ødelagt; de leses
    først når det finnes en demofil som skal kontrolleres."""
    datamappe = lag_datamappe(tmp_path, mangler=[_post("T1")])
    (datamappe / "testdata" / "testkombinasjoner.json").write_text("[", encoding="utf-8")
    _forvent(hent(datamappe), 404, MANGLER, tmp_path)
    _forvent(hent(datamappe, "/api/demo/T2"), 404, MANGLER, tmp_path)


@pytest.mark.parametrize("id_", ["T7", "T0", "t1", "x", "T1.json", "T10", "%2E%2E", "mangler"])
def test_ukjent_id_gir_mangler(hent, tmp_path: Path, id_):
    datamappe = lag_datamappe(tmp_path, demofiler=("T1",))
    _forvent(hent(datamappe, f"/api/demo/{id_}"), 404, MANGLER, tmp_path)


UGYLDIGE_MANGLER = {
    "ukjent_id": [_post("T7")],
    "duplikat": [_post("T2"), _post("T2")],
    "ikke_liste": {"T2": 3},
    "ekstra_felt": [{**_post("T2"), "grunn": "x"}],
    "felt_mangler": [{"testkombinasjon": "T2"}],
    "negativt_antall": [{**_post("T2"), "antall_forsok": -1}],
    "antall_som_tekst": [{**_post("T2"), "antall_forsok": "3"}],
    "blank_evaluering_id": [{**_post("T2"), "evaluering_id": " "}],
}


@pytest.mark.parametrize("mangler", UGYLDIGE_MANGLER.values(), ids=UGYLDIGE_MANGLER.keys())
def test_ugyldig_mangler_json(hent, lag_klient, tmp_path: Path, mangler):
    """Beslutningspunkt 2: listen gir `intern_feil`, enkeltsvaret `lagret_svar_ugyldig`."""
    datamappe = lag_datamappe(tmp_path, demofiler=("T1",), mangler=mangler)
    _forvent(hent(datamappe), 500, UGYLDIG, tmp_path)
    _forvent(_liste(lag_klient, datamappe), 500, INTERN, tmp_path)


@pytest.mark.parametrize(
    "innhold",
    ["", "[", "[" * 100_000 + "]" * 100_000, "[NaN]"]
    + [
        '[{"testkombinasjon": "T2", "testkombinasjon": "T2", '
        '"evaluering_id": "TESTFIXTURE", "antall_forsok": 3}]'
    ],
    ids=["tom", "avbrutt", "dyp", "nan", "like_nokler"],
)
def test_mangler_json_som_ikke_kan_leses(hent, lag_klient, tmp_path: Path, innhold):
    datamappe = lag_datamappe(tmp_path, demofiler=("T1",))
    (datamappe / "lagrede-svar" / "mangler.json").write_text(innhold, encoding="utf-8")
    _forvent(hent(datamappe), 500, UGYLDIG, tmp_path)
    _forvent(_liste(lag_klient, datamappe), 500, INTERN, tmp_path)


def test_tom_mangler_json_er_gyldig(hent, tmp_path: Path):
    datamappe = lag_datamappe(tmp_path, demofiler=("T1",), mangler=[])
    assert hent(datamappe).status_code == 200


# --- Listen og P1: utilgjengelig (404) eller ugyldig (500) ---------------------------


def test_tilgjengelig_i_listen_folger_demofil_og_mangler(lag_klient, tmp_path: Path):
    datamappe = lag_datamappe(
        tmp_path, tilgjengelige=("T4",), demofiler=("T1",), mangler=[_post("T4"), _post("T5")]
    )
    liste = _liste(lag_klient, datamappe).json()["testkombinasjoner"]
    assert [k["tilgjengelig"] for k in liste] == [True, False, False, False, False, False]


def test_tilgjengelig_betyr_ikke_kontrollert(lag_klient, hent, tmp_path: Path):
    """Beslutningspunkt 3: en tillatt fil med ødelagt integritet står som tilgjengelig i
    listen, men gir `lagret_svar_ugyldig` når den hentes."""
    datamappe = lag_datamappe(tmp_path)
    _skriv_demofil(datamappe, _med(sha256_cv="0" * 64))
    assert _liste(lag_klient, datamappe).json()["testkombinasjoner"][0]["tilgjengelig"] is True
    _forvent(hent(datamappe), 500, UGYLDIG, tmp_path)


def _fil_utenfor(tmp_path: Path, navn: str, innhold: bytes) -> Path:
    utenfor = tmp_path / "utenfor"
    utenfor.mkdir(exist_ok=True)
    fil = utenfor / navn
    fil.write_bytes(innhold)
    return fil


def _lenke_ut(datamappe: Path, tmp_path: Path) -> None:
    kopi = _fil_utenfor(tmp_path, "T1.json", (DEMOFILER / "T1.json").read_bytes())
    (datamappe / "lagrede-svar" / "T1.json").symlink_to(kopi)


UTILGJENGELIGE = {
    # En gyldig demofil utenfor `lagrede-svar/` leses ikke.
    "lenke_ut_av_mappen": _lenke_ut,
    "brutt_lenke": lambda d, t: (d / "lagrede-svar" / "T1.json").symlink_to(t / "finnes-ikke"),
    "mappe": lambda d, t: (d / "lagrede-svar" / "T1.json").mkdir(),
}


@pytest.mark.parametrize("lag", UTILGJENGELIGE.values(), ids=UTILGJENGELIGE.keys())
def test_utilgjengelig_demofil_gir_mangler_og_ikke_tilgjengelig(hent, lag_klient, tmp_path, lag):
    """P1: en manglende eller utilgjengelig fil gir 404 og `tilgjengelig: false`, samme
    regel i listen og i enkeltsvaret."""
    datamappe = lag_datamappe(tmp_path)
    lag(datamappe, tmp_path)
    _forvent(hent(datamappe), 404, MANGLER, tmp_path)
    assert _liste(lag_klient, datamappe).json()["testkombinasjoner"][0]["tilgjengelig"] is False


def test_lenke_innenfor_lagrede_svar_godtas(hent, lag_klient, tmp_path: Path):
    datamappe = lag_datamappe(tmp_path, demofiler=("T1",))
    lagrede = datamappe / "lagrede-svar"
    (lagrede / "T1.json").rename(lagrede / "kopi.json")
    (lagrede / "T1.json").symlink_to(lagrede / "kopi.json")
    assert hent(datamappe).status_code == 200
    assert _liste(lag_klient, datamappe).json()["testkombinasjoner"][0]["tilgjengelig"] is True


def test_mangler_json_som_lenke_ut_av_mappen(hent, lag_klient, tmp_path: Path):
    datamappe = lag_datamappe(tmp_path, demofiler=("T1",))
    fil = _fil_utenfor(tmp_path, "mangler.json", json.dumps([_post("T2")]).encode())
    (datamappe / "lagrede-svar" / "mangler.json").symlink_to(fil)
    _forvent(hent(datamappe), 500, UGYLDIG, tmp_path)
    _forvent(_liste(lag_klient, datamappe), 500, INTERN, tmp_path)


def test_cv_fil_som_lenke_ut_av_testdata(hent, tmp_path: Path):
    datamappe = lag_datamappe(tmp_path, demofiler=("T1",))
    kopi = _fil_utenfor(tmp_path, "CV1.txt", (TESTDATA / "CV1.txt").read_bytes())
    (datamappe / "testdata" / "CV1.txt").unlink()
    (datamappe / "testdata" / "CV1.txt").symlink_to(kopi)
    # Testdataene selv er ugyldige: samme `intern_feil` som listen (Story 3.3, P2).
    _forvent(hent(datamappe), 500, INTERN, tmp_path)


# --- P2: selve mappen som lenke ut av datamappen --------------------------------------


def _flytt_ut_og_lenk(datamappe: Path, tmp_path: Path, mappe: str) -> Path:
    """Flytter `mappe` ut av datamappen og setter en lenke tilbake. Innholdet er fiktivt."""
    utenfor = tmp_path / "utenfor-datamappen" / mappe
    utenfor.parent.mkdir()
    (datamappe / mappe).rename(utenfor)
    (datamappe / mappe).symlink_to(utenfor, target_is_directory=True)
    (utenfor / "hemmelig.txt").write_text(UTENFOR, encoding="utf-8")
    return utenfor


def test_lagrede_svar_som_lenke_ut_av_datamappen(hent, lag_klient, tmp_path: Path):
    """En gyldig demofil i en mappe utenfor `data/` leses ikke, selv om `lagrede-svar`
    peker dit."""
    datamappe = lag_datamappe(tmp_path, demofiler=("T1",))
    _flytt_ut_og_lenk(datamappe, tmp_path, "lagrede-svar")
    _forvent(hent(datamappe), 404, MANGLER, tmp_path)
    liste = _liste(lag_klient, datamappe)
    assert liste.status_code == 200
    assert not any(k["tilgjengelig"] for k in liste.json()["testkombinasjoner"])
    assert UTENFOR not in liste.text


def test_lagrede_svar_som_lenke_med_mangler_json(hent, lag_klient, tmp_path: Path):
    datamappe = lag_datamappe(tmp_path, demofiler=("T1",), mangler=[_post("T2")])
    _flytt_ut_og_lenk(datamappe, tmp_path, "lagrede-svar")
    _forvent(hent(datamappe), 500, UGYLDIG, tmp_path)
    _forvent(_liste(lag_klient, datamappe), 500, INTERN, tmp_path)


def test_testdata_som_lenke_ut_av_datamappen(hent, lag_klient, tmp_path: Path):
    datamappe = lag_datamappe(tmp_path, demofiler=("T1",))
    _flytt_ut_og_lenk(datamappe, tmp_path, "testdata")
    _forvent(hent(datamappe), 500, INTERN, tmp_path)
    _forvent(_liste(lag_klient, datamappe), 500, INTERN, tmp_path)
