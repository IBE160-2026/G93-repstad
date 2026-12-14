"""Skjelettet følger kildetreet i spine-en (Story 1.1, AD-16, AD-17, NFR-16)."""

import ast
import re
import subprocess
import sys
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


# --- AD-17 (Story 4.1): `app/` og `web/` bruker aldri `eval/` ---------------------------
# `eval/` inneholder formatet for fasiten og beregningene av evalueringen. Python-filene i
# `app/` får ikke importere modulene der (absolutte importer) eller ha stien som streng.
# Kommentarer og dokumentasjonsstrenger som omtaler `eval/` er tillatt. Kontrollen er statisk
# og fanger direkte bruk, ikke stier som settes sammen på andre måter.
EVALMODULER = {"eval", "formater", "beregning", "evalmoduler"}
# `eval` som eget sti- eller modulledd: ikke midt i et ord (`retrieval/`, `/evaluate`).
EVALSTI = re.compile(r"(?<![\w-])eval(?=/|$)|(?<![\w-])eval\.(?:formater|beregning)\b")
WEBSTI = re.compile(r"(?<![\w-])eval/")


def _er_dokumentasjon(node, foreldre) -> bool:
    return isinstance(foreldre.get(node), ast.Expr)


def _importerte_moduler(tre: ast.AST) -> list[tuple[int, str]]:
    """(linje, toppnivåmodul) for hver absolutt import. Relative importer (`from . import x`,
    `from .formater import x`) viser til pakker i `app/` og hoppes over."""
    moduler = []
    for node in ast.walk(tre):
        if isinstance(node, ast.Import):
            moduler += [(node.lineno, alias.name.split(".")[0]) for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            moduler.append((node.lineno, node.module.split(".")[0]))
    return moduler


@pytest.mark.parametrize(
    "fil",
    [f for f in _kildefiler("app") if f.suffix == ".py"],
    ids=lambda f: str(f.relative_to(PROSJEKTROT)),
)
def test_app_importerer_eller_peker_ikke_paa_eval(fil: Path):
    tre = ast.parse(fil.read_text(encoding="utf-8"))
    for linje, modul in _importerte_moduler(tre):
        assert modul not in EVALMODULER, f"{fil.name}:{linje} importerer {modul}"
    foreldre = {barn: node for node in ast.walk(tre) for barn in ast.iter_child_nodes(node)}
    for node in ast.walk(tre):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            if _er_dokumentasjon(node, foreldre):
                continue
            verdi = node.value.replace("\\", "/")
            assert not EVALSTI.search(verdi), f"{fil.name}:{node.lineno} peker på eval"


@pytest.mark.parametrize("fil", _kildefiler("web"), ids=lambda f: str(f.relative_to(PROSJEKTROT)))
def test_web_peker_ikke_paa_eval(fil: Path):
    innhold = fil.read_bytes().decode("utf-8", errors="replace")
    assert not WEBSTI.search(innhold), fil.name


@pytest.mark.parametrize(
    ("tekst", "treff"),
    [
        ("eval", True),
        ("eval/formater.py", True),
        ("../eval/beregning.py", True),
        ("eval.formater", True),
        ("retrieval/", False),
        ("/evaluate", False),
        ("evaluering", False),
        ("evalueringsloggen", False),
        ("pre-eval/", False),
    ],
)
def test_evalstien_gjenkjennes_bare_som_eget_ledd(tekst, treff):
    assert bool(EVALSTI.search(tekst)) is treff


def test_relative_importer_regnes_ikke_som_eval():
    tre = ast.parse("from .formater import x\nfrom . import beregning\nimport app.core\n")
    assert _importerte_moduler(tre) == [(3, "app")]


# --- Story 4.1 (P6): format- og beregningsmodulene bruker verken KI eller nett ----------
# Avgrenset til `eval/formater.py` og `eval/beregning.py`. Evalueringsskriptet i Story 4.3
# skal kalle KI-modellen og omfattes ikke. Kontrollen er dobbel: en hviteliste over direkte
# importer, og en kjøring i en egen prosess som viser at ingen KI- eller nettmodul blir
# lastet, heller ikke indirekte gjennom `app/`.
EVAL_FORMAT_OG_BEREGNING = ("eval/formater.py", "eval/beregning.py")
TILLATTE_EVALIMPORTER = {
    "dataclasses",
    "fractions",
    "hashlib",
    "pathlib",
    "re",
    "typing",
    "unicodedata",
    "pydantic",
    "app",
    "formater",
}
TILLATTE_APPMODULER = {"app.core.kildekontroll", "app.core.modeller", "app.demo.filer"}
FORBUDTE_LASTEDE = ("anthropic", "httpx", "app.ki", "requests", "urllib3", "socket")


@pytest.mark.parametrize("sti", EVAL_FORMAT_OG_BEREGNING)
def test_format_og_beregning_importerer_bare_tillatte_moduler(sti: str):
    tre = ast.parse((PROSJEKTROT / sti).read_text(encoding="utf-8"))
    for linje, modul in _importerte_moduler(tre):
        assert modul in TILLATTE_EVALIMPORTER, f"{sti}:{linje} importerer {modul}"
    for node in ast.walk(tre):
        if isinstance(node, ast.ImportFrom) and (node.module or "").startswith("app"):
            assert node.module in TILLATTE_APPMODULER, f"{sti}:{node.lineno} {node.module}"
        if isinstance(node, ast.Import):
            assert not any(a.name.startswith("app") for a in node.names), f"{sti}:{node.lineno}"


def test_format_og_beregning_laster_verken_ki_eller_nett():
    """Laster begge modulene i en ren prosess og ser på `sys.modules` etterpå."""
    kode = (
        "import importlib.util, sys\n"
        f"sys.path.insert(0, {str(PROSJEKTROT)!r})\n"
        "for navn in ('formater', 'beregning'):\n"
        "    spec = importlib.util.spec_from_file_location(navn, f'eval/{navn}.py')\n"
        "    modul = importlib.util.module_from_spec(spec)\n"
        "    sys.modules[navn] = modul\n"
        "    spec.loader.exec_module(modul)\n"
        "print('\\n'.join(sorted(sys.modules)))\n"
    )
    resultat = subprocess.run(
        [sys.executable, "-I", "-c", kode],
        cwd=PROSJEKTROT,
        env={"PATH": ""},
        capture_output=True,
        text=True,
        timeout=60,
        check=True,
    )
    lastet = set(resultat.stdout.split())
    assert {"formater", "beregning", "app.core.kildekontroll"} <= lastet
    for modul in lastet:
        forbudt = [f for f in FORBUDTE_LASTEDE if modul == f or modul.startswith(f + ".")]
        assert not forbudt, f"{modul} er lastet"
