"""Datatest for de fiktive testdataene T1–T6 (Story 3.1).

Sporbarhet: U-10, U-8, NFR-1, NFR-16, AD-14, AD-16 (UTF-8, LF), AD-17, FR-2, PF-16, PF-17.
Testen leser bare filer. Den gjør ingen KI-kall og bruker ingen nøkkel.
"""

import json
import re
from pathlib import Path

import pytest

from app.core.inputkontroll import CV_MIN, kontroller, lengde, trim

PROSJEKTROT = Path(__file__).resolve().parents[2]
DATA = PROSJEKTROT / "data"
TESTDATA = DATA / "testdata"
MOCKDATA = PROSJEKTROT / "tests" / "mockdata"
DEMOFILER = MOCKDATA / "demofiler"
# Utviklingseksemplene fra Story 4.4. Finnes ikke mappen, hoppes kontrollen synlig over (PF-17).
UTVIKLINGSEKSEMPLER = DATA / "utviklingseksempler"
WEB = PROSJEKTROT / "web"

CV_FILER = [f"CV{n}.txt" for n in range(1, 6)]
ANNONSE_FILER = [f"A{n}.txt" for n in range(1, 7)]
TEKSTFILER = CV_FILER + ANNONSE_FILER
KOMBINASJONER = "testkombinasjoner.json"
NOKLER = {"id", "tittel", "beskrivelse", "sprakscenario", "cv_fil", "annonse_fil"}
FORVENTET = {
    "T1": ("CV1.txt", "A1.txt", False),
    "T2": ("CV2.txt", "A2.txt", False),
    "T3": ("CV3.txt", "A3.txt", False),
    "T4": ("CV4.txt", "A4.txt", False),
    "T5": ("CV5.txt", "A5.txt", False),
    "T6": ("CV1.txt", "A6.txt", True),
}
# Lokale filer fra operativsystem og editor. De er ignorert i git og er ikke data.
LOKALE_FILER = re.compile(r"^(\.DS_Store|.*\.swp|.*~)$")
# Setninger så lange at felles innhold ikke kan være tilfeldig (beslutningspunkt 5).
MIN_DELT_SETNING = 30
# Vanlige fraser som får forekomme begge steder. Holdes kort og begrunnes.
TILLATTE_FELLESFRASER = {
    "gode norskkunnskaper muntlig og skriftlig",  # standardkrav i norske annonser
}
# Filtyper i utviklingseksemplene: tekst leses, JSON leses som strengverdier, resten avvises.
TEKST_SUFFIKS = {".txt", ".md"}
WEB_TEKST_SUFFIKS = {".js", ".mjs", ".html", ".css", ".json", ".svg", ".txt", ".md"}
WEB_BINAER_SUFFIKS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".woff", ".woff2"}

# NFR-1: ingen kontaktopplysninger eller personnummer i testdataene.
EPOST = re.compile(r"\S+@\S+\.\S+|\(at\)", re.IGNORECASE)
# Åtte sifre med valgfrie mellomrom eller bindestreker, eventuelt med +47 eller 0047 foran.
# Perioder skrives med tankestrek (2022–2024), så to årstall gir ikke treff.
TELEFON = re.compile(r"(?<![\d-])(?:(?:\+|00)47[\s-]?)?\d(?:[\s-]?\d){7}(?![\d-])")
ELLEVE_SIFRE = re.compile(r"(?<!\d)\d{6}[\s-]?\d{5}(?!\d)")
# Usynlige tegn og uvanlige linjeskift som ikke hører hjemme i testdataene.
USYNLIGE_TEGN = re.compile("[\t\x0b\x0c\x85\xa0​  ﻿]")
PERSONNAVN = re.compile(r"[A-ZÆØÅ][a-zæøå]+(?: [A-ZÆØÅ][a-zæøå]+){1,3}")


def les(fil: Path) -> str:
    # Strengt: ugyldig UTF-8 gir unntak og dermed rød test (AD-16).
    return fil.read_bytes().decode("utf-8", errors="strict")


def uten_duplikatnokler(par: list[tuple[str, object]]) -> dict:
    nokler = [nokkel for nokkel, _ in par]
    assert len(nokler) == len(set(nokler)), f"duplikatnøkler: {nokler}"
    return dict(par)


def kombinasjoner() -> list[dict]:
    return json.loads(les(TESTDATA / KOMBINASJONER), object_pairs_hook=uten_duplikatnokler)


def datafiler(mappe: Path) -> list[Path]:
    return sorted(f for f in mappe.rglob("*") if f.is_file() and not LOKALE_FILER.match(f.name))


def personnavn(cv: str) -> str:
    """Navnet står på linje 3, mellom to tomme linjer, etter merkelinjen."""
    return cv.split("\n")[2]


def strengverdier(verdi: object) -> list[str]:
    if isinstance(verdi, str):
        return [verdi]
    if isinstance(verdi, dict):
        return [s for v in verdi.values() for s in strengverdier(v)]
    if isinstance(verdi, list):
        return [s for v in verdi for s in strengverdier(v)]
    return []


def tekster_i(mappe: Path, unntak: Path | None = None) -> list[str]:
    """Teksten i utviklingseksemplene. JSON leses som strengverdier, så `\\u`-escaper
    sammenlignes riktig. Uventede filtyper avvises i stedet for å dekodes. Filer under
    `unntak` tas ikke med."""
    tekster = []
    for fil in datafiler(mappe):
        if unntak is not None and fil.is_relative_to(unntak):
            continue
        if fil.name == ".gitkeep":
            continue
        if fil.suffix in TEKST_SUFFIKS:
            tekster.append(les(fil))
        elif fil.suffix == ".json":
            tekster.extend(strengverdier(json.loads(les(fil))))
        else:
            pytest.fail(f"uventet filtype i {mappe.name}: {fil.name}")
    return tekster


def normaliser(tekst: str) -> str:
    return " ".join(re.sub(r"[\W_]+", " ", tekst.casefold()).split())


def setninger(tekst: str) -> set[str]:
    deler = (normaliser(del_) for del_ in re.split(r"[.!?;:\n]+", tekst))
    return {d for d in deler if len(d) >= MIN_DELT_SETNING and d not in TILLATTE_FELLESFRASER}


def uten_merkelinje(tekst: str) -> str:
    return tekst.split("\n", 1)[1]


# --- Filer og format ---------------------------------------------------------------------


def test_testdatamappen_har_noyaktig_de_forventede_filene():
    filer = {f.relative_to(TESTDATA).as_posix() for f in datafiler(TESTDATA)}
    assert filer == set(TEKSTFILER) | {KOMBINASJONER}


@pytest.mark.parametrize("fil", datafiler(DATA), ids=lambda f: str(f.relative_to(DATA)))
def test_filene_i_data_er_utf8_uten_cr_og_bom(fil: Path):
    """AD-16: testen feiler hvis en fil i `data/` inneholder `\\r`."""
    bytene = fil.read_bytes()
    assert b"\r" not in bytene
    assert not bytene.startswith(b"\xef\xbb\xbf")
    bytene.decode("utf-8", errors="strict")


@pytest.mark.parametrize("navn", TEKSTFILER + [KOMBINASJONER])
def test_filene_slutter_med_ett_linjeskift(navn: str):
    tekst = les(TESTDATA / navn)
    assert tekst.endswith("\n")
    assert not tekst.endswith("\n\n")
    assert all(linje == linje.rstrip() for linje in tekst.split("\n"))


@pytest.mark.parametrize("navn", TEKSTFILER + [KOMBINASJONER])
def test_filene_har_ingen_usynlige_tegn(navn: str):
    treff = USYNLIGE_TEGN.search(les(TESTDATA / navn))
    assert treff is None, repr(treff and treff.group())


# --- testkombinasjoner.json (AD-17) -----------------------------------------------------


def test_testkombinasjonene_har_riktig_form():
    data = kombinasjoner()
    assert isinstance(data, list)
    assert [k["id"] for k in data] == list(FORVENTET)
    for k in data:
        assert set(k) == NOKLER
        for felt in ("id", "tittel", "beskrivelse", "cv_fil", "annonse_fil"):
            assert isinstance(k[felt], str)
            assert k[felt].strip() == k[felt] != ""
        assert type(k["sprakscenario"]) is bool
        assert (k["cv_fil"], k["annonse_fil"], k["sprakscenario"]) == FORVENTET[k["id"]]
    assert len({k["tittel"] for k in data}) == len(data)
    assert len({k["beskrivelse"] for k in data}) == len(data)


def test_t6_bruker_noyaktig_samme_cv_som_t1():
    data = {k["id"]: k for k in kombinasjoner()}
    assert data["T1"]["cv_fil"] == data["T6"]["cv_fil"] == "CV1.txt"


def test_titler_og_beskrivelser_finnes_ikke_i_web():
    """AD-17: tekst om testkombinasjonene kommer bare fra `testkombinasjoner.json`."""
    tekster = []
    for fil in WEB.rglob("*"):
        if not fil.is_file() or LOKALE_FILER.match(fil.name):
            continue
        assert fil.suffix in WEB_TEKST_SUFFIKS | WEB_BINAER_SUFFIKS, f"uventet filtype: {fil}"
        if fil.suffix in WEB_TEKST_SUFFIKS:
            tekster.append(les(fil))
    webtekst = normaliser("\n".join(tekster))
    for k in kombinasjoner():
        assert normaliser(k["tittel"]) not in webtekst
        assert normaliser(k["beskrivelse"]) not in webtekst


# --- Lengder (AD-14, FR-2, U-8) ---------------------------------------------------------


# Parametrisert over konstanten, så en ødelagt JSON-fil ikke stopper innsamlingen.
@pytest.mark.parametrize(
    "cv_fil,annonse_fil", [v[:2] for v in FORVENTET.values()], ids=list(FORVENTET)
)
def test_ingen_kombinasjon_avvises_av_lengdekontrollen(cv_fil: str, annonse_fil: str):
    cv = les(TESTDATA / cv_fil)
    annonse = les(TESTDATA / annonse_fil)
    assert kontroller(cv, annonse) == []


def test_cv5_holder_minstegrensen_ogsa_uten_merkelinjen():
    cv5 = les(TESTDATA / "CV5.txt")
    assert lengde(trim(uten_merkelinje(cv5))) >= CV_MIN


# --- Fiktive data og atskillelse (NFR-1, PF-16, PF-17) ----------------------------------


@pytest.mark.parametrize("navn", TEKSTFILER)
def test_filene_er_merket_som_fiktive(navn: str):
    forste = les(TESTDATA / navn).split("\n", 1)[0]
    assert forste.startswith(("Fiktiv CV", "Fiktiv stillingsannonse", "Fictional job"))


@pytest.mark.parametrize("navn", TEKSTFILER)
def test_ingen_kontaktopplysninger_eller_personnummer(navn: str):
    tekst = les(TESTDATA / navn)
    assert not EPOST.search(tekst)
    assert not TELEFON.search(tekst), TELEFON.search(tekst)
    assert not ELLEVE_SIFRE.search(tekst)


@pytest.mark.parametrize("navn", CV_FILER)
def test_personnavnet_star_pa_linje_tre(navn: str):
    linjer = les(TESTDATA / navn).split("\n")
    assert linjer[1] == "" and linjer[3] == ""
    assert PERSONNAVN.fullmatch(linjer[2]), linjer[2]


def test_personnavnene_og_etternavnene_er_unike():
    navn = [personnavn(les(TESTDATA / f)) for f in CV_FILER]
    etternavn = [n.split()[-1] for n in navn]
    assert len(set(navn)) == len(navn)
    assert len(set(etternavn)) == len(etternavn)


@pytest.mark.parametrize("mappe", [MOCKDATA, UTVIKLINGSEKSEMPLER], ids=["mockdata", "utvikling"])
def test_testdataene_deler_ikke_tekst_med_utviklingseksemplene(mappe: Path):
    """T1–T6 holdes atskilt fra utviklingseksemplene (PF-17).

    Teksten normaliseres (små bokstaver, uten tegnsetting) og deles i setninger. Ingen setning
    på minst 30 tegn fra den ene siden skal finnes i den andre, i begge retninger, og verken
    fullt navn eller etternavn fra CV-ene skal forekomme. Kontrollen reduserer risikoen for
    overlapp, men beviser ikke at datasettene er uavhengige: omskrevne setninger fanges ikke.
    """
    if not mappe.is_dir():
        pytest.skip(f"{mappe.name} finnes ikke ennå (Story 4.4)")
    # Unntak (Story 3.4): de konstruerte demofilene i `tests/mockdata/demofiler/` må sitere
    # CV1 for å teste kildekontrollen. De sendes aldri til en port og brukes ikke til
    # utviklingskall; det kontrollerer `test_demofilene_brukes_ikke_av_mockporten`.
    andre = tekster_i(mappe, unntak=DEMOFILER)
    andre_normalisert = normaliser("\n".join(andre))
    t_tekster = [uten_merkelinje(les(TESTDATA / navn)) for navn in TEKSTFILER]
    t_normalisert = normaliser("\n".join(t_tekster))

    for setning in set().union(*(setninger(t) for t in t_tekster)):
        assert setning not in andre_normalisert, setning
    for setning in set().union(set(), *(setninger(t) for t in andre)):
        assert setning not in t_normalisert, setning

    for navn in CV_FILER:
        fullt = personnavn(les(TESTDATA / navn))
        for del_ in (fullt, fullt.split()[-1]):
            assert not re.search(rf"(?<!\w){re.escape(del_)}(?!\w)", "\n".join(andre)), del_


def test_demofilene_brukes_ikke_av_mockporten():
    """Unntaket over gjelder bare de konstruerte demofilene. Verken mock-porten,
    utviklingsserveren eller adapteren viser til dem, så teksten fra T1–T6 i dem brukes
    aldri til utviklingskall (PF-17).

    Søket skiller ikke mellom store og små bokstaver (P7), så også `DEMOFILER` fanges. Appen
    selv (`app/`) viser heller aldri til dem; den leser bare `data/lagrede-svar/`.
    """
    for fil in (
        PROSJEKTROT / "tests" / "mockkilde.py",
        PROSJEKTROT / "tests" / "utviklingsserver.py",
        PROSJEKTROT / "tests" / "conftest.py",
        PROSJEKTROT / "tests" / "loopback.py",
        *sorted((PROSJEKTROT / "app").rglob("*.py")),
    ):
        # `eval/lag_demofiler.py` (Epic 4) er et skript, ikke mappen med fixtures.
        treff = re.search(r"(?<!lag_)demofiler", fil.read_text(encoding="utf-8"), re.IGNORECASE)
        assert treff is None, fil.name


def test_demofilene_er_merket_som_konstruerte():
    """P7: nye fixtures (også i Story 3.5) er lov, men bare som `README.md` og `T{n}.json`
    for T1–T6, og hver `T{n}.json` er tydelig merket som konstruert. Skjulte filer som
    `.DS_Store` ignoreres. De ekte demofilene fra Epic 4 i `data/lagrede-svar/` skal aldri
    bære merkingen, så konstruerte og faktiske svar holdes atskilt."""
    navn = {f.name for f in DEMOFILER.iterdir() if not f.name.startswith(".")}
    assert "README.md" in navn
    demofiler = navn - {"README.md"}
    assert demofiler, "minst én konstruert demofil forventes"
    assert all(re.fullmatch(r"T[1-6]\.json", n) for n in demofiler), sorted(demofiler)
    for n in demofiler:
        innhold = json.loads((DEMOFILER / n).read_text(encoding="utf-8"))
        assert innhold["evaluering_id"].startswith("TESTFIXTURE"), n
        assert innhold["modell"].startswith("testfixture"), n
        assert "KONSTRUERT TESTFIXTURE, IKKE ET KI-SVAR." in innhold["rasvar_tekst"], n
    lagrede = DATA / "lagrede-svar"
    for fil in sorted(lagrede.glob("*.json")) if lagrede.is_dir() else ():
        assert "testfixture" not in fil.read_text(encoding="utf-8").lower(), fil.name
