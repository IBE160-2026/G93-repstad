"""Integritet, importer og T1–T6-kontrollen for lagrede svar (Story 3.4, AD-5, AD-16)."""

import ast
import hashlib
import inspect
import json
import warnings
from pathlib import Path

import pytest
from demodata import DEMOFILER, TESTDATA, lag_datamappe
from test_avhengigheter import importerte_moduler

from app.api import ruter
from app.core.integritet import lik_hash, sha256_hex, sha256_tekst
from app.demo.innlaster import LagretSvarMangler, LagretSvarUgyldig, vis_lagret
from app.demo.liste import DATA_MAPPE, FORVENTEDE_IDER, les_mangler

PROSJEKTROT = Path(__file__).resolve().parents[2]
DEMO = PROSJEKTROT / "app" / "demo"


# --- Hashmetoden (AD-16) ------------------------------------------------------------


def test_sha256_kjent_vektor():
    # FIPS 180-2, «abc».
    assert sha256_tekst("abc") == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    assert sha256_hex(b"abc") == sha256_tekst("abc")


def test_sha256_tekst_er_utf8_uten_normalisering():
    assert sha256_tekst("å") == hashlib.sha256("å".encode()).hexdigest()
    # NFC og NFD gir ulike hasher: teksten normaliseres ikke.
    assert sha256_tekst("å") != sha256_tekst("å")
    assert sha256_tekst("a\n") != sha256_tekst("a\r\n")


def test_sha256_tekst_avviser_enslig_surrogat():
    with pytest.raises(UnicodeEncodeError):
        sha256_tekst("\ud800")


def test_lik_hash():
    assert lik_hash(sha256_hex(b"x"), b"x")
    assert not lik_hash(sha256_hex(b"x"), b"y")


def test_hashene_i_fixturen_stemmer_med_testdataene():
    """Fixturen er konstruert med metoden i `app/core/integritet.py` (se README)."""
    demofil = json.loads((DEMOFILER / "T1.json").read_text(encoding="utf-8"))
    assert demofil["sha256_rasvar"] == hashlib.sha256(demofil["rasvar_tekst"].encode()).hexdigest()
    assert demofil["sha256_cv"] == hashlib.sha256((TESTDATA / "CV1.txt").read_bytes()).hexdigest()
    assert (
        demofil["sha256_annonse"] == hashlib.sha256((TESTDATA / "A1.txt").read_bytes()).hexdigest()
    )


def test_fixturen_er_merket_som_testfixture():
    demofil = json.loads((DEMOFILER / "T1.json").read_text(encoding="utf-8"))
    for felt in ("evaluering_id", "modell", "sdk_versjon", "request_id"):
        assert "testfixture" in demofil[felt].lower()
    utkast = json.loads(demofil["rasvar_tekst"])["soknadsutkast"]
    assert utkast.startswith("KONSTRUERT TESTFIXTURE, IKKE ET KI-SVAR.")
    readme = (DEMOFILER / "README.md").read_text(encoding="utf-8")
    assert "ikke** KI-genererte svar" in readme


# --- Ingen referanse til porten eller adapteren (AD-5, FR-16) ----------------------------


@pytest.mark.parametrize("fil", sorted(DEMO.glob("*.py")), ids=lambda f: f.name)
def test_app_demo_importerer_ikke_porten_adapteren_eller_sdk(fil: Path):
    moduler = importerte_moduler(fil.read_text(encoding="utf-8"), "app.demo")
    fra_ki = {m for m in moduler if m == "app.ki" or m.startswith("app.ki.")}
    assert fra_ki <= {"app.ki.prompts", "app.ki.prompts.PROMPTVERSJON"}, fra_ki
    for forbudt in ("anthropic", "app.api", "httpx", "socket", "eval"):
        assert not any(m == forbudt or m.startswith(forbudt + ".") for m in moduler), forbudt


def test_prompts_importerer_ikke_sdk_eller_porten():
    # `app.ki.prompts` er det eneste `app/demo` bruker fra `app.ki`; den må ikke trekke
    # inn SDK-en eller adapteren.
    kilde = (PROSJEKTROT / "app" / "ki" / "prompts.py").read_text(encoding="utf-8")
    moduler = importerte_moduler(kilde, "app.ki")
    assert not any(m.startswith(("anthropic", "app.ki.port", "app.ki.anthropic")) for m in moduler)


@pytest.mark.parametrize("rute", [ruter.hent_demoliste, ruter.hent_lagret_svar])
def test_demorutene_bruker_ikke_porten(rute):
    navn = {
        n.attr for n in ast.walk(ast.parse(inspect.getsource(rute))) if isinstance(n, ast.Attribute)
    }
    assert "kilde" not in navn
    assert "konfig" not in navn


# --- T1–T6 i repoets egne data (AD-16, NFR-17) -------------------------------------------


def _har_lagrede_svar(datamappe: Path) -> bool:
    lagrede = datamappe / "lagrede-svar"
    filer = [lagrede / f"{id_}.json" for id_ in FORVENTEDE_IDER] + [lagrede / "mangler.json"]
    return any(fil.exists() or fil.is_symlink() for fil in filer)


def kontroller_t1_t6(datamappe: Path) -> None:
    """Hver av T1–T6 har en gyldig demofil eller en post i `mangler.json` (AD-16)."""
    mangler = les_mangler(datamappe)
    for id_ in FORVENTEDE_IDER:
        if id_ in mangler:
            warnings.warn(
                f"{id_} har ingen gyldig lagret svar (mangler.json); FR-15 er ikke oppfylt.",
                stacklevel=1,
            )
            with pytest.raises(LagretSvarMangler):
                vis_lagret(id_, datamappe)
            continue
        resultat = vis_lagret(id_, datamappe)
        assert resultat.metadata.kilde == "lagret"
        assert resultat.metadata.testkombinasjon == id_


def test_hver_testkombinasjon_har_demofil_eller_mangelpost():
    """Hoppes over fram til Epic 4. Når `data/lagrede-svar/` har en demofil eller
    `mangler.json`, kjøres testen og er obligatorisk i NFR-17-kontrollen: hver av T1–T6
    må da ha en gyldig demofil eller en post i `mangler.json`. En dokumentert mangel gir
    en advarsel; mangler begge, feiler testen. Den kan derfor ikke skjule en manglende
    leveranse ved sluttkontrollen."""
    if not _har_lagrede_svar(DATA_MAPPE):
        pytest.skip(
            "data/lagrede-svar/ har verken demofiler eller mangler.json ennå. De lages av "
            "eval/lag_demofiler.py i Epic 4; da er denne testen obligatorisk (AD-16, NFR-17)."
        )
    kontroller_t1_t6(DATA_MAPPE)


def test_kontrollen_godtar_demofil_og_dokumenterte_mangler(tmp_path: Path):
    poster = [
        {"testkombinasjon": id_, "evaluering_id": "TESTFIXTURE", "antall_forsok": 3}
        for id_ in FORVENTEDE_IDER[1:]
    ]
    datamappe = lag_datamappe(tmp_path, demofiler=("T1",), mangler=poster)
    assert _har_lagrede_svar(datamappe)
    with pytest.warns(UserWarning) as advarsler:
        kontroller_t1_t6(datamappe)
    assert [str(a.message)[:2] for a in advarsler] == FORVENTEDE_IDER[1:]


def test_kontrollen_feiler_naar_begge_mangler(tmp_path: Path):
    # T1 har demofil, T3–T6 er dokumentert, men T2 har ingen av delene.
    poster = [
        {"testkombinasjon": id_, "evaluering_id": "TESTFIXTURE", "antall_forsok": 3}
        for id_ in FORVENTEDE_IDER[2:]
    ]
    datamappe = lag_datamappe(tmp_path, demofiler=("T1",), mangler=poster)
    with pytest.raises(LagretSvarMangler):
        kontroller_t1_t6(datamappe)


def test_kontrollen_feiler_for_ugyldig_demofil(tmp_path: Path):
    datamappe = lag_datamappe(tmp_path, tilgjengelige=FORVENTEDE_IDER)
    with pytest.raises(LagretSvarUgyldig):
        kontroller_t1_t6(datamappe)
