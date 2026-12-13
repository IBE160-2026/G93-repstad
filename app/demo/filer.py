"""Sikker fillesing for demomodus (AD-16, AD-17; P2 i Story 3.3 og 3.4).

Alle filer i `app/demo` leses herfra. Både selve mappen (`data/testdata/` eller
`data/lagrede-svar/`) og fila løses opp før lesing: mappen må ligge rett innenfor
datamappen, og fila må ligge innenfor mappen. Heller ikke en symbolsk lenke, verken for
mappen eller for fila, kan da føre lesingen ut av de tillatte mappene.

Begrensning: kontrollen gjelder stien i det øyeblikket den løses opp. Den beskytter mot
lenker og stier i dataene, ikke mot en angriper som kan endre filsystemet samtidig.
"""

import json
from pathlib import Path


class Utenfor(Exception):
    """Stien havner utenfor den tillatte mappen. Detaljene sendes aldri videre."""


def innenfor(mappe: Path, navn: str) -> Path:
    """Stien til `navn` i `mappe`, løst opp. Kaster `Utenfor` for alt utenfor mappen eller
    når mappen selv er en lenke ut av datamappen (`mappe.parent`), og `OSError` når fila
    eller mappen ikke finnes."""
    datamappe = mappe.parent.resolve(strict=True)
    rot = mappe.resolve(strict=True)
    if rot.parent != datamappe:
        raise Utenfor("mappe utenfor datamappen")
    sti = (mappe / navn).resolve(strict=True)
    if not sti.is_relative_to(rot) or sti == rot:
        raise Utenfor("fil utenfor tillatt datamappe")
    return sti


def er_tillatt_fil(mappe: Path, navn: str) -> bool:
    """En vanlig fil innenfor mappen. En mappe, en lenke som ikke virker, eller en lenke ut
    av den tillatte mappen regnes som utilgjengelig."""
    try:
        return innenfor(mappe, navn).is_file()
    except (OSError, Utenfor):
        return False


def finnes(mappe: Path, navn: str) -> bool:
    """Om det står noe med navnet i mappen, også en lenke som ikke virker."""
    sti = mappe / navn
    return sti.is_symlink() or sti.exists()


def les_bytes(mappe: Path, navn: str) -> bytes:
    return innenfor(mappe, navn).read_bytes()


def les_tekst(mappe: Path, navn: str) -> str:
    """Hele fila som UTF-8, strengt (AD-16)."""
    return les_bytes(mappe, navn).decode("utf-8", errors="strict")


def _uten_like_nokler(par: list[tuple[str, object]]) -> dict:
    nokler = [nokkel for nokkel, _ in par]
    if len(set(nokler)) != len(nokler):
        raise ValueError("samme nøkkel flere ganger i et JSON-objekt")
    return dict(par)


def _ingen_konstant(navn: str) -> object:
    raise ValueError(f"{navn} er ikke gyldig JSON")


def les_json(data: bytes) -> object:
    """Streng JSON (P5 i Story 3.4): UTF-8, ingen like nøkler i noe objekt, også nestede,
    og ingen `NaN` eller `Infinity`. Kaster `ValueError`."""
    return json.loads(
        data.decode("utf-8", errors="strict"),
        object_pairs_hook=_uten_like_nokler,
        parse_constant=_ingen_konstant,
    )
