"""Skjelettet følger kildetreet i spine-en (Story 1.1, AD-16, AD-17, NFR-16)."""

from pathlib import Path

import pytest

PROSJEKTROT = Path(__file__).resolve().parents[2]

MAPPER = [
    "app/core",
    "app/ki",
    "app/demo",
    "app/api",
    "web/css",
    "web/js",
    "data/testdata",
    "data/fasit",
    "data/lagrede-svar",
    "eval",
    "tests/unit",
    "tests/api",
    "tests/browser",
    "tests/mockdata",
]


@pytest.mark.parametrize("mappe", MAPPER)
def test_mappen_finnes(mappe: str):
    assert (PROSJEKTROT / mappe).is_dir()


def test_python_versjon():
    assert (PROSJEKTROT / ".python-version").read_text(encoding="utf-8").strip() == "3.14"


def test_env_example_har_bare_nokkelnavnet_uten_verdi():
    innhold = (PROSJEKTROT / ".env.example").read_text(encoding="utf-8")
    assert innhold == "ANTHROPIC_API_KEY=\n"


def test_gitattributes_beskytter_data_mot_linjeskiftendring():
    linjer = (PROSJEKTROT / ".gitattributes").read_text(encoding="utf-8").splitlines()
    assert "data/** -text" in linjer


@pytest.mark.parametrize(
    "regel",
    [
        "app/** text=auto eol=lf",
        "tests/** text=auto eol=lf",
        "web/** text=auto eol=lf",
        "eval/** text=auto eol=lf",
        "/.env.example text eol=lf",
    ],
)
def test_gitattributes_gir_lf_i_prosjektfilene(regel: str):
    linjer = (PROSJEKTROT / ".gitattributes").read_text(encoding="utf-8").splitlines()
    assert regel in linjer


def test_env_og_venv_er_ignorert_av_git():
    linjer = (PROSJEKTROT / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert ".env" in linjer
    assert ".env.*" in linjer
    assert "!.env.example" in linjer
    assert ".venv/" in linjer


# --- AD-17 og PF-17 (Story 3.3, flyttet fra 3.2) ---------------------------------------
# Statisk kontroll: ingen fil i `app/` eller `web/` nevner mappene som bare evalueringen
# og utviklingskallene skal lese. Det viser ikke at kode aldri kan bygge stien på andre
# måter, men det fanger direkte referanser. `app/demo` får bare nevne de to datamappene
# den har lov til å lese.
FORBUDTE_DATAMAPPER = ("fasit", "utviklingseksempler")
TILLATTE_DEMOMAPPER = {"testdata", "lagrede-svar"}
# Unntak (Story 3.5): metadatalinjen skal ordrett starte med «Lagret svar, ikke fasit.»
# (EXPERIENCE.md, FR-15). Bare denne nøyaktige setningen, og bare i `tekster.js`, fjernes
# før kontrollen; alle andre forekomster av ordet feiler fortsatt. Unntaket er bevisst bundet
# til strengen slik den står i `tekster.js`, med doble anførselstegn: endres skrivemåten der,
# feiler testen og må oppdateres sammen med teksten.
TILLATT_TEKST = {"web/js/tekster.js": '"lagret svar, ikke fasit."'}


def _kildefiler(*mapper: str) -> list[Path]:
    filer = []
    for mappe in mapper:
        for fil in sorted((PROSJEKTROT / mappe).rglob("*")):
            if fil.is_file() and "__pycache__" not in fil.parts:
                filer.append(fil)
    return filer


@pytest.mark.parametrize(
    "fil", _kildefiler("app", "web"), ids=lambda f: str(f.relative_to(PROSJEKTROT))
)
def test_app_og_web_nevner_ikke_fasit_eller_utviklingseksempler(fil: Path):
    innhold = fil.read_bytes().decode("utf-8", errors="replace").lower()
    unntak = TILLATT_TEKST.get(fil.relative_to(PROSJEKTROT).as_posix())
    if unntak is not None:
        assert innhold.count(unntak) == 1, f"{fil.name}: unntaket skal stå nøyaktig én gang"
        innhold = innhold.replace(unntak, "")
    for navn in FORBUDTE_DATAMAPPER:
        assert navn not in innhold, f"{fil.relative_to(PROSJEKTROT)} nevner {navn}"


def test_app_demo_nevner_bare_tillatte_datamapper():
    kjente = {"fasit", "utviklingseksempler", "testdata", "lagrede-svar"}
    kjente |= {mappe.name for mappe in (PROSJEKTROT / "data").iterdir() if mappe.is_dir()}
    for fil in _kildefiler("app/demo"):
        innhold = fil.read_bytes().decode("utf-8")
        nevnt = {mappe for mappe in kjente if mappe in innhold}
        assert nevnt <= TILLATTE_DEMOMAPPER, f"{fil.name} nevner {nevnt - TILLATTE_DEMOMAPPER}"


# P6 (Story 3.3, steg 4): ingen tekst om testkombinasjonene i noen fil i `web/` (AD-17).
# Begrensning: kontrollen er statisk og finner bare titler og beskrivelser som står
# ordrett. Omskrevne, oppdelte eller kodede varianter fanges ikke, og den sier ingenting
# om hva nettleseren viser; det kontrollerer nettlesertestene.
def _testkombinasjonstekster() -> list[tuple[str, str]]:
    import json

    rader = json.loads(
        (PROSJEKTROT / "data" / "testdata" / "testkombinasjoner.json").read_text(encoding="utf-8")
    )
    return [(r["id"], r[felt]) for r in rader for felt in ("tittel", "beskrivelse")]


@pytest.mark.parametrize("fil", _kildefiler("web"), ids=lambda f: str(f.relative_to(PROSJEKTROT)))
def test_web_har_ingen_tekst_om_testkombinasjonene(fil: Path):
    innhold = fil.read_bytes().decode("utf-8", errors="replace")
    for id_, tekst in _testkombinasjonstekster():
        assert tekst not in innhold, f"{fil.relative_to(PROSJEKTROT)} har tekst om {id_}"
