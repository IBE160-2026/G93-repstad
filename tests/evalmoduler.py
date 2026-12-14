"""Laster `eval/formater.py` og `eval/beregning.py` for testene (Story 4.1).

`eval/` er ikke en pakke og ligger ikke på `pythonpath` (beslutningspunkt 6), slik at
`app/` aldri kan importere den. Testene laster modulene fra fil og registrerer dem i
`sys.modules` under navnene `beregning.py` importerer.
"""

import importlib.util
import json
import sys
from pathlib import Path

PROSJEKTROT = Path(__file__).resolve().parent.parent
EVAL = PROSJEKTROT / "eval"
EKSEMPLER = PROSJEKTROT / "tests" / "mockdata" / "eval"


def _last(navn: str):
    if navn in sys.modules:
        return sys.modules[navn]
    spec = importlib.util.spec_from_file_location(navn, EVAL / f"{navn}.py")
    modul = importlib.util.module_from_spec(spec)
    sys.modules[navn] = modul
    spec.loader.exec_module(modul)
    return modul


formater = _last("formater")
beregning = _last("beregning")


def tekst(navn: str) -> str:
    """Leser en tekstfil som bytes og dekoder den uten å oversette linjeskift (P17)."""
    return (EKSEMPLER / navn).read_bytes().decode("utf-8", errors="strict")


CV = tekst("konstruert-cv.txt")
ANNONSE = tekst("konstruert-annonse.txt")
FASIT_SHA256 = formater.sha256((EKSEMPLER / "konstruert-fasit.json").read_bytes())


def ra_fasit() -> dict:
    """Den konstruerte minifasiten som dict, så testene kan endre den."""
    return json.loads(tekst("konstruert-fasit.json"))


def ra_skjema() -> dict:
    """Det konstruerte miniskjemaet som dict, så testene kan endre det."""
    return json.loads(tekst("konstruert-skjema.json"))


def grunnlag(fasit=None, *, cv: str = CV, annonse: str = ANNONSE, sha: str = FASIT_SHA256):
    """`Grunnlag` for den konstruerte fasiten, eller for `fasit` (modell eller dict)."""
    if fasit is None or isinstance(fasit, dict):
        fasit = formater.Fasit.model_validate(fasit if fasit is not None else ra_fasit())
    return formater.Grunnlag(fasit, sha, cv, annonse)
