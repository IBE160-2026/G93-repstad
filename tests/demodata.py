"""Kopi av `data/testdata/` for tester av demolisten (Story 3.3).

`lagrede-svar/` får tomme plassholderfiler for de testkombinasjonene som skal være
tilgjengelige. I 3.3 avgjøres `tilgjengelig` bare av om fila finnes; ekte
konstruerte demofiler kommer i Story 3.4 (beslutningspunkt 2 og 7).
"""

import shutil
from pathlib import Path

PROSJEKTROT = Path(__file__).resolve().parents[1]
TESTDATA = PROSJEKTROT / "data" / "testdata"


def lag_datamappe(mal: Path, tilgjengelige: tuple[str, ...] = ()) -> Path:
    """Lager `mal/data/` med `testdata/` (kopi) og `lagrede-svar/` med plassholdere."""
    datamappe = mal / "data"
    shutil.copytree(TESTDATA, datamappe / "testdata")
    lagrede = datamappe / "lagrede-svar"
    lagrede.mkdir()
    for id_ in tilgjengelige:
        (lagrede / f"{id_}.json").write_bytes(b"")
    return datamappe
