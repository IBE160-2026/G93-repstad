"""Låsing av fasit, testdata og regler (Story 4.2, NFR-10, PRD §8.1).

`eval/fasit-laas.json` registrerer SHA-256 over bytene i
- fasiten (`data/fasit/T1.json`–`T6.json`)
- testdataene (alle filer i `data/testdata/`)
- reglene (`eval/FORMAT.md`, `eval/formater.py` og `eval/beregning.py`), og fra Story 4.4
  evalueringsskriptene (`kjor_evaluering.py`, `forsokslogg.py`, `budsjett.py`,
  `laaskontroll.py` og `kjor_utvikling.py` i `eval/`)

Låsefila lages i steg 5 i Story 4.2, etter Syverts godkjenning. Hashene regnes ut med
`hashlib` direkte, slik at kontrollen ikke avhenger av `eval/formater.py`, som selv er låst.
Avviker en fil fra hashen, feiler testen. Mangler låsefila mens fasiten finnes, feiler testen
også (S1); den hopper bare over når verken fasit eller låsefil finnes. En retting etter
låsing skal legges fram for Syvert og dokumenteres; den gjøres aldri stille. Låsefila
oppdateres da synlig i diffen.
"""

import hashlib
import re
from datetime import date
from pathlib import Path

import pytest

from app.demo.filer import les_json

PROSJEKTROT = Path(__file__).resolve().parents[2]
LAAS = PROSJEKTROT / "eval" / "fasit-laas.json"
FASIT = PROSJEKTROT / "data" / "fasit"
TESTDATA = PROSJEKTROT / "data" / "testdata"
REGLER = (
    "eval/FORMAT.md",
    "eval/formater.py",
    "eval/beregning.py",
    # Utvidet i Story 4.4 (godkjent av Syvert 2026-12-14): evalueringsskriptene.
    "eval/kjor_evaluering.py",
    "eval/forsokslogg.py",
    "eval/budsjett.py",
    "eval/laaskontroll.py",
    "eval/kjor_utvikling.py",
    # Utvidet i Story 4.5 (godkjent av Syvert 2026-12-14): kontroll og resultattabell.
    "eval/kontroller_vurderinger.py",
    "eval/lag_resultattabell.py",
)
SEKSJONER = {"laast", "fasit", "testdata", "regler"}
LOKALE_FILER = re.compile(r"^(\.DS_Store|.*\.swp|.*~)$")
RETTING = "må legges fram for Syvert og dokumenteres før låsefila oppdateres (Story 4.2)"


def _relativ(sti: Path) -> str:
    return sti.relative_to(PROSJEKTROT).as_posix()


def forventede_filer() -> dict[str, set[str]]:
    """Filene som skal være låst, slik repoet ser ut nå."""
    return {
        "fasit": {_relativ(FASIT / f"T{n}.json") for n in range(1, 7)},
        "testdata": {
            _relativ(f)
            for f in TESTDATA.rglob("*")
            if f.is_file() and not LOKALE_FILER.match(f.name)
        },
        "regler": set(REGLER),
    }


def gyldig_dato(verdi: object) -> bool:
    """ÅÅÅÅ-MM-DD med ASCII-sifre og en dato som finnes."""
    if not isinstance(verdi, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", verdi):
        return False
    try:
        date.fromisoformat(verdi)
    except ValueError:
        return False
    return True


def les_laas() -> dict:
    if not LAAS.is_file():
        if list(FASIT.glob("T*.json")):
            pytest.fail(
                "eval/fasit-laas.json mangler, men fasiten finnes. Låsefila er påkrevd etter "
                f"låsing (Story 4.2); {RETTING}"
            )
        pytest.skip("eval/fasit-laas.json finnes ikke: fasiten er ikke laget ennå (Story 4.2)")
    data = LAAS.read_bytes()
    assert b"\r" not in data, "fasit-laas.json inneholder \\r (AD-16)"
    laas = les_json(data)
    assert isinstance(laas, dict) and set(laas) == SEKSJONER, (
        f"fasit-laas.json skal ha nøyaktig nøklene {sorted(SEKSJONER)}"
    )
    return laas


def test_laasefila_har_riktig_form():
    laas = les_laas()
    assert gyldig_dato(laas["laast"]), (
        f"laast er ikke en gyldig dato (ÅÅÅÅ-MM-DD): {laas['laast']!r}"
    )
    for seksjon in ("fasit", "testdata", "regler"):
        verdier = laas[seksjon]
        assert isinstance(verdier, dict) and verdier, f"{seksjon} er tom eller ikke et objekt"
        for sti, sha in verdier.items():
            assert isinstance(sha, str) and re.fullmatch(r"[0-9a-f]{64}", sha), f"{sti}: {sha!r}"


def test_laasefila_dekker_noyaktig_de_laaste_filene():
    laas = les_laas()
    for seksjon, forventet in forventede_filer().items():
        laast = set(laas[seksjon])
        assert laast == forventet, (
            f"{seksjon}: ikke låst {sorted(forventet - laast)}, "
            f"låst men finnes ikke lenger {sorted(laast - forventet)}; {RETTING}"
        )


@pytest.mark.parametrize("seksjon", ["fasit", "testdata", "regler"])
def test_laaste_filer_er_uendret(seksjon: str):
    laas = les_laas()
    endret = []
    for sti, sha in sorted(laas[seksjon].items()):
        fil = PROSJEKTROT / sti
        if not fil.is_file():
            endret.append(f"{sti} mangler")
        elif hashlib.sha256(fil.read_bytes()).hexdigest() != sha:
            endret.append(f"{sti} er endret etter låsing")
    assert not endret, "; ".join(endret) + f"; {RETTING}"
