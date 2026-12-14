"""GET /api/demo – listen over testkombinasjoner (Story 3.3, FR-14, AD-5, AD-17, AD-20).

Svaret skal ha nøyaktig feltene i `Testkombinasjon`, hentet bare fra
`testkombinasjoner.json` og tekstfilene. Filstier, filnavn og hasher sendes aldri.
"""

import json
from pathlib import Path

import pytest
from demodata import TESTDATA, lag_datamappe
from mockkilde import MockKilde

FELT = {"id", "tittel", "beskrivelse", "sprakscenario", "cv", "annonse", "tilgjengelig"}
IDER = ["T1", "T2", "T3", "T4", "T5", "T6"]


def _kilde() -> list[dict]:
    return json.loads((TESTDATA / "testkombinasjoner.json").read_text(encoding="utf-8"))


def test_listen_har_t1_t6_med_noyaktig_feltene(klient):
    svar = klient.get("/api/demo")
    assert svar.status_code == 200
    assert svar.headers["content-type"].startswith("application/json")
    kropp = svar.json()
    assert set(kropp) == {"testkombinasjoner"}
    liste = kropp["testkombinasjoner"]
    assert [k["id"] for k in liste] == IDER
    for kombinasjon in liste:
        assert set(kombinasjon) == FELT


def test_tekstene_kommer_fra_json_og_filene(klient):
    liste = klient.get("/api/demo").json()["testkombinasjoner"]
    for kombinasjon, rad in zip(liste, _kilde(), strict=True):
        assert kombinasjon["id"] == rad["id"]
        assert kombinasjon["tittel"] == rad["tittel"]
        assert kombinasjon["beskrivelse"] == rad["beskrivelse"]
        assert kombinasjon["sprakscenario"] is rad["sprakscenario"]
        # Hele filinnholdet, med merkelinjen, uten normalisering.
        assert kombinasjon["cv"] == (TESTDATA / rad["cv_fil"]).read_bytes().decode("utf-8")
        assert kombinasjon["annonse"] == (TESTDATA / rad["annonse_fil"]).read_bytes().decode()


def test_bare_t6_er_sprakscenario(klient):
    liste = klient.get("/api/demo").json()["testkombinasjoner"]
    assert [k["id"] for k in liste if k["sprakscenario"]] == ["T6"]


def test_ingen_filstier_filnavn_eller_hasher_i_svaret(klient):
    tekst = klient.get("/api/demo").text
    for rad in _kilde():
        assert rad["cv_fil"] not in tekst
        assert rad["annonse_fil"] not in tekst
    for forbudt in ("_fil", "sha", "testdata", "lagrede-svar", str(TESTDATA.parent)):
        assert forbudt not in tekst


def test_uten_lagrede_svar_er_ingen_tilgjengelige(lag_klient, tmp_path: Path):
    # En datamappe uten demofiler (beslutningspunkt 2). Repoets egne, ekte demofiler fra E1
    # testes i `test_demo_ekte.py` (Story 4.6).
    datamappe = lag_datamappe(tmp_path)
    liste = lag_klient(datamappe=datamappe).get("/api/demo").json()["testkombinasjoner"]
    assert [k["tilgjengelig"] for k in liste] == [False] * 6


def test_tilgjengelig_folger_lagrede_svar(lag_klient, tmp_path: Path):
    datamappe = lag_datamappe(tmp_path, ("T1", "T3"))
    liste = lag_klient(datamappe=datamappe).get("/api/demo").json()["testkombinasjoner"]
    assert {k["id"]: k["tilgjengelig"] for k in liste} == {
        "T1": True,
        "T2": False,
        "T3": True,
        "T4": False,
        "T5": False,
        "T6": False,
    }


def test_en_mappe_med_demofilnavn_teller_ikke(lag_klient, tmp_path: Path):
    datamappe = lag_datamappe(tmp_path)
    (datamappe / "lagrede-svar" / "T2.json").mkdir()
    liste = lag_klient(datamappe=datamappe).get("/api/demo").json()["testkombinasjoner"]
    assert not any(k["tilgjengelig"] for k in liste)


@pytest.mark.parametrize("nokkel", [None, "sk-ant-falsk-kjenningsstreng-5678"])
def test_listen_finnes_i_begge_moduser_uten_kall_til_porten(lag_klient, nokkel):
    kilde = MockKilde()
    svar = lag_klient(nokkel, kilde=kilde).get("/api/demo")
    assert svar.status_code == 200
    assert len(svar.json()["testkombinasjoner"]) == 6
    assert kilde.kall == []


def _skriv_json(datamappe: Path, rader) -> None:
    fil = datamappe / "testdata" / "testkombinasjoner.json"
    fil.write_text(json.dumps(rader, ensure_ascii=False), encoding="utf-8")


def _endre_forste(datamappe: Path, **endringer) -> None:
    rader = _kilde()
    rader[0] = {**rader[0], **endringer}
    _skriv_json(datamappe, rader)


ODELEGGELSER = {
    "json_mangler": lambda d: (d / "testdata" / "testkombinasjoner.json").unlink(),
    "ugyldig_json": lambda d: (d / "testdata" / "testkombinasjoner.json").write_text("[{"),
    "ikke_liste": lambda d: _skriv_json(d, {"T1": {}}),
    "ekstra_felt": lambda d: _endre_forste(d, sha256="abc"),
    "felt_mangler": lambda d: _skriv_json(d, [{"id": "T1"}]),
    "ukjent_id": lambda d: _endre_forste(d, id="T7"),
    "feil_type": lambda d: _endre_forste(d, sprakscenario="nei"),
    "duplikat": lambda d: _skriv_json(d, [_kilde()[0], _kilde()[0]]),
    "sti_med_punktum": lambda d: _endre_forste(d, cv_fil="../fasit/CV1.txt"),
    "sti_med_skrastrek": lambda d: _endre_forste(d, cv_fil="undermappe/CV1.txt"),
    "sti_med_bakoverstrek": lambda d: _endre_forste(d, annonse_fil="..\\A1.txt"),
    "absolutt_sti": lambda d: _endre_forste(d, cv_fil=str(TESTDATA / "CV1.txt")),
    "skjult_fil": lambda d: _endre_forste(d, cv_fil=".CV1.txt"),
    "tomt_filnavn": lambda d: _endre_forste(d, annonse_fil=""),
    "tekstfil_mangler": lambda d: (d / "testdata" / "CV1.txt").unlink(),
    "ugyldig_utf8": lambda d: (d / "testdata" / "A1.txt").write_bytes(b"Annonse \xff\xfe"),
    # P1 (steg 4): nøyaktig T1–T6 i rekkefølge, med tittel og beskrivelse.
    "tom_liste": lambda d: _skriv_json(d, []),
    "mangler_t3": lambda d: _skriv_json(d, [r for r in _kilde() if r["id"] != "T3"]),
    "bare_t1": lambda d: _skriv_json(d, _kilde()[:1]),
    "duplikat_i_full_liste": lambda d: _skriv_json(d, [*_kilde()[:5], _kilde()[0]]),
    "ekstra_kombinasjon": lambda d: _skriv_json(d, [*_kilde(), _kilde()[5]]),
    "feil_rekkefolge": lambda d: _skriv_json(d, [_kilde()[1], _kilde()[0], *_kilde()[2:]]),
    "omvendt_rekkefolge": lambda d: _skriv_json(d, list(reversed(_kilde()))),
    "tom_tittel": lambda d: _endre_forste(d, tittel=""),
    "blank_tittel": lambda d: _endre_forste(d, tittel=" \t\n"),
    "tom_beskrivelse": lambda d: _endre_forste(d, beskrivelse=""),
    "blank_beskrivelse": lambda d: _endre_forste(d, beskrivelse="   "),
    # P4: dypt nestet JSON gir `RecursionError` i `json.loads`.
    "dyp_json": lambda d: (d / "testdata" / "testkombinasjoner.json").write_text(
        "[" * 100_000 + "]" * 100_000
    ),
}


@pytest.mark.parametrize("odelegg", ODELEGGELSER.values(), ids=ODELEGGELSER.keys())
def test_odelagte_testdata_gir_intern_feil_uten_detaljer(lag_klient, tmp_path: Path, odelegg):
    datamappe = lag_datamappe(tmp_path)
    odelegg(datamappe)
    svar = lag_klient(datamappe=datamappe).get("/api/demo")
    assert svar.status_code == 500
    assert svar.json() == {
        "feil": [{"type": "intern_feil", "felt": None, "grense": None, "lengde": None}]
    }
    for forbudt in (str(tmp_path), "testdata", ".txt", ".json", "Traceback"):
        assert forbudt not in svar.text


def test_filnavnkontrollen_slipper_ikke_ut_av_testdata(lag_klient, tmp_path: Path):
    # En fil utenfor `testdata/` med gyldig innhold skal likevel ikke leses.
    datamappe = lag_datamappe(tmp_path)
    (datamappe / "hemmelig.txt").write_text("HEMMELIG-INNHOLD", encoding="utf-8")
    _endre_forste(datamappe, cv_fil="../hemmelig.txt")
    svar = lag_klient(datamappe=datamappe).get("/api/demo")
    assert svar.status_code == 500
    assert "HEMMELIG-INNHOLD" not in svar.text


# --- P2 (steg 4): symbolske lenker ut av de tillatte datamappene --------------------------
# Bare midlertidige, fiktive filer i `tmp_path`. Avvisningen skal ikke vise innholdet
# eller stien.
UTENFOR = "FIKTIVT-INNHOLD-UTENFOR-TESTDATA"


def _fil_utenfor(tmp_path: Path) -> Path:
    utenfor = tmp_path / "utenfor"
    utenfor.mkdir()
    fil = utenfor / "fiktiv.txt"
    fil.write_text(UTENFOR, encoding="utf-8")
    return fil


def _avvist_uten_lekkasje(svar, tmp_path: Path) -> None:
    assert svar.status_code == 500
    assert svar.json()["feil"][0]["type"] == "intern_feil"
    for forbudt in (UTENFOR, str(tmp_path), "utenfor", "fiktiv", ".txt"):
        assert forbudt not in svar.text


@pytest.mark.parametrize("fil", ["CV1.txt", "A1.txt"])
def test_symbolsk_lenke_ut_av_testdata_avvises(lag_klient, tmp_path: Path, fil: str):
    datamappe = lag_datamappe(tmp_path)
    lenke = datamappe / "testdata" / fil
    lenke.unlink()
    lenke.symlink_to(_fil_utenfor(tmp_path))
    svar = lag_klient(datamappe=datamappe).get("/api/demo")
    _avvist_uten_lekkasje(svar, tmp_path)


def test_symbolsk_lenke_for_json_fila_avvises(lag_klient, tmp_path: Path):
    datamappe = lag_datamappe(tmp_path)
    utenfor = tmp_path / "utenfor"
    utenfor.mkdir()
    kopi = utenfor / "testkombinasjoner.json"
    kopi.write_bytes((datamappe / "testdata" / "testkombinasjoner.json").read_bytes())
    (datamappe / "testdata" / "testkombinasjoner.json").unlink()
    (datamappe / "testdata" / "testkombinasjoner.json").symlink_to(kopi)
    svar = lag_klient(datamappe=datamappe).get("/api/demo")
    _avvist_uten_lekkasje(svar, tmp_path)


def test_symbolsk_lenke_innenfor_testdata_godtas(lag_klient, tmp_path: Path):
    # En lenke som løses opp til en fil i samme mappe, er innenfor (ingen falsk avvisning).
    datamappe = lag_datamappe(tmp_path)
    (datamappe / "testdata" / "CV2.txt").unlink()
    (datamappe / "testdata" / "CV2.txt").symlink_to(datamappe / "testdata" / "CV1.txt")
    liste = lag_klient(datamappe=datamappe).get("/api/demo").json()["testkombinasjoner"]
    assert liste[1]["cv"] == (TESTDATA / "CV1.txt").read_bytes().decode("utf-8")


def test_symbolsk_lenke_ut_av_lagrede_svar_teller_ikke(lag_klient, tmp_path: Path):
    datamappe = lag_datamappe(tmp_path, ("T2",))
    (datamappe / "lagrede-svar" / "T1.json").symlink_to(_fil_utenfor(tmp_path))
    svar = lag_klient(datamappe=datamappe).get("/api/demo")
    assert svar.status_code == 200
    liste = svar.json()["testkombinasjoner"]
    assert [k["tilgjengelig"] for k in liste] == [False, True, False, False, False, False]
    assert UTENFOR not in svar.text


def test_uten_mappe_for_lagrede_svar_er_ingen_tilgjengelige(lag_klient, tmp_path: Path):
    datamappe = lag_datamappe(tmp_path)
    (datamappe / "lagrede-svar").rmdir()
    liste = lag_klient(datamappe=datamappe).get("/api/demo").json()["testkombinasjoner"]
    assert not any(k["tilgjengelig"] for k in liste)


def test_dyp_json_blir_demodatafeil(tmp_path: Path):
    """P4: `RecursionError` fra `json.loads` gjøres om til `Demodatafeil` i modulen, ikke
    bare til et generelt 500-svar fra mellomvaren."""
    from app.demo.liste import Demodatafeil, les_demoliste

    datamappe = lag_datamappe(tmp_path)
    (datamappe / "testdata" / "testkombinasjoner.json").write_text("[" * 100_000 + "]" * 100_000)
    with pytest.raises(Demodatafeil):
        les_demoliste(datamappe)
