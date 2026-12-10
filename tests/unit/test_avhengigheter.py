"""AD-1: `app/core` importerer aldri rammeverk, SDK eller ytre lag.

Kontrollen leser kildekoden statisk (AST). Den fanger vanlige, relative og
`from pakke import modul`-importer og kall til `__import__`/`import_module`.
Den fanger ikke importer som skjer indirekte, for eksempel via en tillatt modul
som selv importerer et forbudt lag, eller kode som bygges som tekst og kjøres.
Kontrollen håndhever lagdelingen; den er ikke en fullstendig sikkerhetskontroll.
"""

import ast
from pathlib import Path

import pytest

PROSJEKTROT = Path(__file__).resolve().parents[2]
KJERNE = PROSJEKTROT / "app" / "core"
FORBUDT = (
    # Rammeverk, server og HTTP
    "fastapi",
    "starlette",
    "uvicorn",
    "httpx",
    "httpx2",
    "httpcore",
    "httpcore2",
    # KI-SDK, konfigurasjon, nett og dynamisk import
    "anthropic",
    "pydantic_settings",
    "socket",
    "importlib",
    # Ytre lag i prosjektet
    "app.api",
    "app.ki",
    "app.demo",
    "app.konfig",
    "eval",
)


def importerte_moduler(kildekode: str, pakke: str) -> list[str]:
    """Alle moduler kildekoden importerer, med relative importer løst opp fra `pakke`.

    For `from X import Y` tas både `X` og `X.Y` med, fordi `Y` kan være en
    undermodul (for eksempel `from app import konfig` → `app.konfig`).
    """
    moduler: list[str] = []
    for node in ast.walk(ast.parse(kildekode)):
        if isinstance(node, ast.Import):
            moduler.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            grunn: list[str] = []
            if node.level:
                deler = pakke.split(".")
                grunn = deler[: max(0, len(deler) - (node.level - 1))]
            if node.module:
                grunn = [*grunn, *node.module.split(".")]
                moduler.append(".".join(grunn))
            moduler.extend(".".join([*grunn, alias.name]) for alias in node.names)
    return moduler


def dynamiske_importer(kildekode: str) -> list[str]:
    """Kall til `__import__` eller `import_module`, som omgår vanlig import."""
    funnet = []
    for node in ast.walk(ast.parse(kildekode)):
        if isinstance(node, ast.Call):
            navn = getattr(node.func, "id", None) or getattr(node.func, "attr", None)
            if navn in {"__import__", "import_module"}:
                funnet.append(navn)
    return funnet


def er_forbudt(modul: str) -> bool:
    return any(modul == f or modul.startswith(f + ".") for f in FORBUDT)


def kjernefiler() -> list[Path]:
    return sorted(KJERNE.rglob("*.py"))


def pakkenavn(fil: Path) -> str:
    return ".".join(fil.relative_to(PROSJEKTROT).with_suffix("").parts[:-1])


def test_kjernen_har_moduler_a_kontrollere():
    assert kjernefiler(), (
        "fant ingen filer i app/core – testen ville bestått uten å kontrollere noe"
    )


@pytest.mark.parametrize("fil", kjernefiler(), ids=lambda f: f.name)
def test_kjernen_importerer_ikke_forbudte_moduler(fil: Path):
    kildekode = fil.read_text(encoding="utf-8")
    forbudte = [m for m in importerte_moduler(kildekode, pakkenavn(fil)) if er_forbudt(m)]
    assert forbudte == []
    assert dynamiske_importer(kildekode) == []


@pytest.mark.parametrize(
    ("kildekode", "forventet"),
    [
        ("import fastapi", ["fastapi"]),
        ("from anthropic import Anthropic", ["anthropic", "anthropic.Anthropic"]),
        ("from app.api.main import lag_app", ["app.api.main", "app.api.main.lag_app"]),
        ("from app import konfig", ["app", "app.konfig"]),
        ("from app import api, ki", ["app", "app.api", "app.ki"]),
        ("from .. import konfig", ["app.konfig"]),
        ("from ..ki import port", ["app.ki", "app.ki.port"]),
        ("from . import kontrakt", ["app.core.kontrakt"]),
        ("import eval.kjor_evaluering", ["eval.kjor_evaluering"]),
    ],
)
def test_importsjekken_finner_importer(kildekode: str, forventet: list[str]):
    assert importerte_moduler(kildekode, "app.core") == forventet


@pytest.mark.parametrize(
    "kildekode",
    [
        "from app import konfig",
        "from app import api",
        "from app import demo, ki",
        "from .. import konfig",
        "from fastapi import FastAPI",
        "import anthropic",
        "from starlette.requests import Request",
        "import httpx2",
        "from pydantic_settings import BaseSettings",
        "import socket",
        "from importlib import import_module as im",
    ],
)
def test_importsjekken_stopper_forbudte_importer(kildekode: str):
    assert any(er_forbudt(m) for m in importerte_moduler(kildekode, "app.core"))


@pytest.mark.parametrize(
    "kildekode",
    [
        "from app.core import kontrakt",
        "from app.core.kontrakt import Status",
        "from . import inputkontroll",
        "from pydantic import BaseModel",
        "from typing import Literal",
    ],
)
def test_importsjekken_godtar_tillatte_importer(kildekode: str):
    assert not any(er_forbudt(m) for m in importerte_moduler(kildekode, "app.core"))


def test_importsjekken_skiller_forbudte_fra_tillatte():
    assert er_forbudt("app.konfig")
    assert er_forbudt("fastapi.testclient")
    assert not er_forbudt("app.core.kontrakt")
    assert not er_forbudt("evaluering")
    assert not er_forbudt("pydantic")


def test_importsjekken_finner_dynamiske_importer():
    assert dynamiske_importer("import importlib\nimportlib.import_module('fastapi')") == [
        "import_module"
    ]
    assert dynamiske_importer("__import__('anthropic')") == ["__import__"]
