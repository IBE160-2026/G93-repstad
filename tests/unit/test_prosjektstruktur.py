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
