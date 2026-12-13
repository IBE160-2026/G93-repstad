"""Kopi av `data/testdata/` for tester av demomodus (Story 3.3 og 3.4).

`lagrede-svar/` får tomme plassholderfiler for testkombinasjoner som bare skal vises som
tilgjengelige i listen (beslutningspunkt 7 i 3.3), og eventuelt konstruerte demofiler fra
`tests/mockdata/demofiler/` og en `mangler.json`. Konstruerte demofiler er testfixtures,
ikke KI-svar (se README der).
"""

import hashlib
import json
import shutil
from pathlib import Path

PROSJEKTROT = Path(__file__).resolve().parents[1]
TESTDATA = PROSJEKTROT / "data" / "testdata"
DEMOFILER = Path(__file__).resolve().parent / "mockdata" / "demofiler"


def lag_datamappe(
    mal: Path,
    tilgjengelige: tuple[str, ...] = (),
    demofiler: tuple[str, ...] = (),
    mangler: list[dict] | None = None,
) -> Path:
    """Lager `mal/data/` med `testdata/` (kopi) og `lagrede-svar/`.

    `tilgjengelige` gir tomme plassholdere, `demofiler` kopierer konstruerte demofiler,
    og `mangler` skrives som `mangler.json` når den er gitt.
    """
    datamappe = mal / "data"
    shutil.copytree(TESTDATA, datamappe / "testdata")
    lagrede = datamappe / "lagrede-svar"
    lagrede.mkdir()
    for id_ in tilgjengelige:
        (lagrede / f"{id_}.json").write_bytes(b"")
    for id_ in demofiler:
        shutil.copyfile(DEMOFILER / f"{id_}.json", lagrede / f"{id_}.json")
    if mangler is not None:
        (lagrede / "mangler.json").write_text(json.dumps(mangler), encoding="utf-8")
    return datamappe


def skriv_konstruert_variant(datamappe: Path, id_: str) -> None:
    """Skriver en **konstruert** variant av `T1.json` for `id_` i `lagrede-svar/` (Story 3.5).

    Bare `testkombinasjon` og hashene for CV- og annonsefila endres, beregnet over filene i
    `datamappe/testdata/`. Merkingen som testfixture beholdes; varianten er ikke et KI-svar
    og sjekkes aldri inn. Sitatene fra CV1 står ikke i de andre CV-ene, så kildekontrollen
    nedgraderer dem, slik den gjør i vanlig modus.
    """
    testdata = datamappe / "testdata"
    rader = json.loads((testdata / "testkombinasjoner.json").read_text(encoding="utf-8"))
    rad = next((r for r in rader if r["id"] == id_), None)
    if rad is None:
        raise ValueError(f"ukjent testkombinasjon: {id_}")
    demofil = json.loads((DEMOFILER / "T1.json").read_text(encoding="utf-8"))
    demofil["testkombinasjon"] = id_
    demofil["sha256_cv"] = hashlib.sha256((testdata / rad["cv_fil"]).read_bytes()).hexdigest()
    demofil["sha256_annonse"] = hashlib.sha256(
        (testdata / rad["annonse_fil"]).read_bytes()
    ).hexdigest()
    (datamappe / "lagrede-svar" / f"{id_}.json").write_text(
        json.dumps(demofil, ensure_ascii=False), encoding="utf-8"
    )
