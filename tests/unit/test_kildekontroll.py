"""Kildekontroll med fast normalisering (AD-8, FR-6, SM-2).

Usynlige og kombinerende tegn skrives med `chr(...)`, slik at testene ikke
avhenger av at en editor bevarer dem eller normaliserer dem.
"""

import ast
import unicodedata
from pathlib import Path

import pytest

from app.core import kildekontroll
from app.core.inputkontroll import TRIMMINGSSETT
from app.core.kildekontroll import (
    MELLOMROMSSETT,
    er_bekreftet,
    kontroller_krav,
    kontroller_validerte_krav,
    normaliser,
)
from app.core.kontrakt import ValidertKrav
from app.core.modeller import Annonsekrav

NBSP = chr(0x00A0)
NNBSP = chr(0x202F)
BOM = chr(0xFEFF)
E_NFD = "e" + chr(0x0301)  # «e» + kombinerende akutt
E_NFC = chr(0x00E9)  # «é» som ett kodepunkt

CV = (
    "Kari Fiktiv Nordmann\r\n"
    "Bachelorgrad i økonomi og administrasjon,  Universitetet i Eksempelby.\n"
    "Erfaring med Excel" + NBSP + "og\tPower BI.\n"
    "Kaf" + E_NFD + "medarbeider 2020–2021."
)

AD8_SETT = {0x20, 0x09, 0x0A, 0x0D, 0xA0, 0x202F}


def test_hjelpetegnene_er_som_forventet():
    assert E_NFD != E_NFC
    assert unicodedata.normalize("NFC", E_NFD) == E_NFC


def test_mellomromssettet_er_noyaktig_ad8():
    assert MELLOMROMSSETT == frozenset(AD8_SETT)
    # Ikke trimmingssettet i AD-14, og ikke generell whitespace.
    assert MELLOMROMSSETT < TRIMMINGSSETT


def test_normaliser_slaar_sammen_bare_ad8_tegn():
    tegn = "".join(chr(k) for k in sorted(AD8_SETT))
    assert normaliser(tegn + "a" + tegn + tegn + "b" + tegn) == "a b"
    for k in (0x0B, 0x0C, 0x85, 0x1680, 0x2009, 0x3000, 0xFEFF, 0x200B, 0x2028):
        assert normaliser("a" + chr(k) + "b") == "a" + chr(k) + "b", hex(k)
        assert normaliser(chr(k)) == chr(k), hex(k)


def test_normaliser_fjerner_mellomrom_i_endene():
    assert normaliser("  a b \n") == "a b"
    assert normaliser("\r\n\t" + NBSP + "a" + NNBSP) == "a"
    # Et sitat med mellomrom foran som står helt først i CV-teksten: krever trimming.
    assert er_bekreftet(" \tKari Fiktiv", CV) is True


def test_normaliser_bruker_nfc():
    assert normaliser(E_NFD) == E_NFC
    assert normaliser(" x" + E_NFD + " ") == "x" + E_NFC


def test_kilden_bruker_ikke_generell_whitespace():
    kilde = Path(kildekontroll.__file__).read_text(encoding="utf-8")
    for forbudt in (".split()", ".strip(", "\\s", "isspace"):
        assert forbudt not in kilde, forbudt


@pytest.mark.parametrize(
    "sitat",
    [
        "Bachelorgrad i økonomi og administrasjon",
        "Bachelorgrad i økonomi og administrasjon, Universitetet i Eksempelby.",
        "Bachelorgrad\ti\nøkonomi\r\nog" + NNBSP + "administrasjon",
        "  Erfaring med Excel og Power BI.  ",
        "Erfaring med Excel" + NBSP + NBSP + "og Power BI.",
        "Kari Fiktiv Nordmann Bachelorgrad",
        "Kaf" + E_NFC + "medarbeider",
        "Kaf" + E_NFD + "medarbeider",
        CV,
    ],
    ids=[
        "eksakt",
        "dobbelt-mellomrom-i-cv",
        "tab-lf-crlf-u202f",
        "mellomrom-rundt",
        "nbsp",
        "crlf-i-cv",
        "nfc-sitat-nfd-cv",
        "nfd-mot-nfd",
        "hele-cv-teksten",
    ],
)
def test_treff_etter_normalisering(sitat):
    assert er_bekreftet(sitat, CV) is True


def test_nfd_sitat_mot_nfc_cv():
    assert er_bekreftet("Kaf" + E_NFD, "Ansatt som Kaf" + E_NFC + " i to år") is True


@pytest.mark.parametrize(
    "sitat",
    [
        "Kafe",  # i CV-teksten er «e» + aksent ett tegn etter NFC
        chr(0x0301) + "medarbeider",  # begynner med et kombinerende tegn
    ],
    ids=["slutter-midt-i-sammensatt-tegn", "starter-med-kombinerende-tegn"],
)
def test_sitat_som_deler_et_sammensatt_tegn_gir_ikke_treff(sitat):
    """Kjent begrensning: tegn for tegn en delstreng av rå CV-tekst, men ikke etter NFC.

    Feilen går i trygg retning (nedgradering). Følger AD-8, som er uendret.
    """
    assert sitat in CV
    assert er_bekreftet(sitat, CV) is False


def test_kort_sitat_gir_treff_som_delstreng():
    """Kjent begrensning i AD-8: ingen minstelengde og ingen krav om hele ord.

    Et kort sitat som «Power» gir treff, og «Excel og Pow» gjør det også. Vurderes
    på nytt med data fra evalueringen i Epic 4.
    """
    assert er_bekreftet("Power", CV) is True
    assert er_bekreftet("Excel og Pow", CV) is True


@pytest.mark.parametrize(
    "sitat",
    [CV + " og mer", BOM + "Kari Fiktiv", "Kari Fiktiv" + BOM],
    ids=["lengre-enn-cv", "ufeff-forst", "ufeff-sist"],
)
def test_flere_tilfeller_uten_treff(sitat):
    assert er_bekreftet(sitat, CV) is False


@pytest.mark.parametrize(
    "sitat",
    [
        "bachelorgrad i økonomi og administrasjon",
        "BACHELORGRAD I ØKONOMI",
        "Bachelorgrad i økonomi og administrasjon.",
        "Bachelorgrad i økonomi, og administrasjon",
        "Bachelorgrad i økonomi og ledelse",
        "Bachelor's degree in economics and administration",
        "Bachelorgrad i " + BOM + "økonomi",
        "Bachelorgrad" + chr(0x2009) + "i økonomi",
        "Bachelorgrad" + chr(0x3000) + "i økonomi",
        "Bachelorgradi økonomi",
        "Master i økonomi og administrasjon",
    ],
    ids=[
        "smaa-bokstaver",
        "store-bokstaver",
        "ekstra-tegnsetting",
        "annen-tegnsetting",
        "annen-ordlyd",
        "annet-sprak",
        "ufeff-inne",
        "u2009-inne",
        "u3000-inne",
        "manglende-mellomrom",
        "oppdiktet",
    ],
)
def test_ingen_treff(sitat):
    assert er_bekreftet(sitat, CV) is False


@pytest.mark.parametrize(
    "sitat",
    [None, "", " ", "\t\n\r" + NBSP + NNBSP],
    ids=["mangler", "tom", "mellomrom", "bare-ad8-tegn"],
)
def test_manglende_eller_tomt_sitat_er_aldri_bekreftet(sitat):
    assert er_bekreftet(sitat, CV) is False
    assert er_bekreftet(sitat, "") is False


def test_tom_cv_gir_aldri_treff():
    assert er_bekreftet("Bachelorgrad", "") is False
    assert er_bekreftet("Bachelorgrad", " \n\t") is False


PROSJEKTROT = Path(__file__).resolve().parents[2]
TREFFREGELENS_NAVN = {"MELLOMROMSSETT", "normaliser", "er_bekreftet", "kontroller_krav"}


def _python_filer_utenfor_kildekontroll() -> list[Path]:
    filer = []
    for mappe in ("app", "eval"):
        if (PROSJEKTROT / mappe).is_dir():
            filer += sorted((PROSJEKTROT / mappe).rglob("*.py"))
    return [f for f in filer if f.resolve() != Path(kildekontroll.__file__).resolve()]


def test_treffregelen_finnes_bare_i_kildekontroll():
    """R7, SM-2: ingen egen variant av treffregelen andre steder.

    Testen ser bare etter treffregelens navn (definisjoner, tilordninger og bruk av
    den private hjelperen). Unicode-normalisering til andre formål er tillatt.
    """
    for fil in _python_filer_utenfor_kildekontroll():
        tre = ast.parse(fil.read_text(encoding="utf-8"))
        for node in ast.walk(tre):
            if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef):
                assert node.name not in TREFFREGELENS_NAVN, f"{fil}: {node.name}"
            if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
                assert node.id not in TREFFREGELENS_NAVN, f"{fil}: {node.id}"
            if isinstance(node, ast.Attribute | ast.Name):
                navn = node.attr if isinstance(node, ast.Attribute) else node.id
                assert navn != "_er_bekreftet_normalisert", f"{fil}: privat hjelper"


def test_pipeline_bruker_den_felles_kildekontrollen():
    kilde = (PROSJEKTROT / "app" / "core" / "pipeline.py").read_text(encoding="utf-8")
    assert "from app.core.kildekontroll import kontroller_krav" in kilde


def krav(id_: str, status: str, sitat: str | None) -> Annonsekrav:
    return Annonsekrav(
        id=id_, tekst=f"Krav {id_}", kravtype="skal_krav", status=status, kildehenvisning=sitat
    )


def test_kontroller_krav_nedgraderer_og_teller():
    oppdiktet = "Sertifisert revisor"
    inn = [
        krav("K1", "dekket", "Bachelorgrad i  økonomi\nog administrasjon"),
        krav("K2", "dekket", oppdiktet),
        krav("K3", "dekket", None),
        krav("K4", "dekket", "   "),
        krav("K5", "ikke_oppgitt", "Erfaring med Excel"),
        krav("K6", "mangler", "noe annet"),
    ]
    ut, antall = kontroller_krav(inn, CV)
    assert antall == 3
    assert [(k.id, k.status, k.kildehenvisning, k.kildehenvisning_ubekreftet) for k in ut] == [
        # Bekreftet: KI-ens sitat slik det ble skrevet, ikke normalisert.
        ("K1", "dekket", "Bachelorgrad i  økonomi\nog administrasjon", False),
        ("K2", "ikke_oppgitt", None, True),
        ("K3", "ikke_oppgitt", None, True),
        ("K4", "ikke_oppgitt", None, True),
        ("K5", "ikke_oppgitt", None, False),
        ("K6", "mangler", None, False),
    ]
    assert [(k.tekst, k.kravtype) for k in ut] == [(k.tekst, k.kravtype) for k in inn]
    assert all(oppdiktet not in k.model_dump_json() for k in ut)
    # Inndata endres ikke.
    assert inn[1].kildehenvisning == oppdiktet and inn[1].status == "dekket"


def test_kontroller_krav_uten_krav():
    assert kontroller_krav([], CV) == ([], 0)


def validert(id_: str, status: str, sitat: str | None, ubekreftet: bool = False) -> ValidertKrav:
    return ValidertKrav(
        id=id_,
        tekst=f"Krav {id_}",
        kravtype="onsket_kvalifikasjon",
        status=status,
        kildehenvisning=sitat,
        kildehenvisning_ubekreftet=ubekreftet,
    )


@pytest.mark.parametrize(
    "sitat",
    [
        "Bachelorgrad i  økonomi\nog administrasjon",
        "Kaf" + E_NFD + "medarbeider",
        "Erfaring med Excel" + NBSP + NBSP + "og Power BI.",
        "bachelorgrad i økonomi og administrasjon",
        "Bachelorgrad i " + BOM + "økonomi",
        "Sertifisert revisor",
        "   ",
        None,
    ],
)
def test_ny_kildekontroll_bruker_samme_treffregel(sitat):
    """Story 2.4: `kontroller_validerte_krav` gir samme avgjørelse som `er_bekreftet`."""
    [ut] = kontroller_validerte_krav([validert("K1", "dekket", sitat)], CV)
    if er_bekreftet(sitat, CV):
        assert ut == validert("K1", "dekket", sitat)
    else:
        assert ut == validert("K1", "ikke_oppgitt", None, ubekreftet=True)


def test_ny_kildekontroll_bevarer_nedgradering_og_endrer_ikke_inndata():
    inn = [
        validert("K1", "ikke_oppgitt", None, ubekreftet=True),
        validert("K2", "mangler", "Erfaring med Excel", ubekreftet=True),
        validert("K3", "dekket", "Erfaring med Excel", ubekreftet=True),
        validert("K4", "ikke_oppgitt", None),
        validert("K5", "ikke_oppgitt", "Erfaring med Excel"),
    ]
    kopi = [k.model_copy() for k in inn]
    ut = kontroller_validerte_krav(inn, CV)
    assert ut == [
        validert("K1", "ikke_oppgitt", None, ubekreftet=True),
        validert("K2", "mangler", None, ubekreftet=True),
        validert("K3", "dekket", "Erfaring med Excel"),
        validert("K4", "ikke_oppgitt", None),
        validert("K5", "ikke_oppgitt", None),
    ]
    assert inn == kopi
    assert [k.tekst for k in ut] == [k.tekst for k in inn]
    assert [k.kravtype for k in ut] == ["onsket_kvalifikasjon"] * 5
