"""Inputkontroll (AD-14).

Serveren er autoritativ. Lengde er antall Unicode-kodepunkter etter trimming med
det eksplisitte trimmingssettet. Innebygde `strip()` brukes ikke, fordi den også
fjerner tegn som ikke er i settet (for eksempel U+0085). Settet speiles i
`web/js/tegn.js`, og felles testvektorer ligger i `tests/mockdata/tegnvektorer.json`.
Grensene er foreløpige (PRD FR-2, FR-3) og leveres til frontend via `GET /api/status`.
"""

from collections.abc import Sequence
from typing import TYPE_CHECKING

from app.core.feil import Feltnavn, KIFeil

if TYPE_CHECKING:  # bare for typene; `kontrakt` importerer `modeller`, som importerer denne
    from app.core.kontrakt import ValidertKrav

CV_MIN = 300
ANNONSE_MIN = 200
MAKS = 15_000

# Felles grenser for kravanalysen (AD-7, AD-14): håndheves på KI-svaret og senere i
# `/api/soknadsutkast`. Foreløpige; verifiseres mot svar på testdataene før evalueringen.
MAKS_KRAV = 100
MAKS_KRAVFELT = 1_000

# Trimmingssettet i AD-14, som kodepunkter. Brukes bare til trimming.
TRIMMINGSSETT: frozenset[int] = frozenset(
    {
        0x0009,  # tabulator
        0x000A,  # LF
        0x000B,  # VT
        0x000C,  # FF
        0x000D,  # CR
        0x0020,  # mellomrom
        0x00A0,  # hardt mellomrom
        0x1680,
        *range(0x2000, 0x200B),  # U+2000–U+200A
        0x2028,
        0x2029,
        0x202F,
        0x205F,
        0x3000,
        0xFEFF,
    }
)


def trim(tekst: str) -> str:
    """Fjerner tegn fra trimmingssettet i start og slutt."""
    start, slutt = 0, len(tekst)
    while start < slutt and ord(tekst[start]) in TRIMMINGSSETT:
        start += 1
    while slutt > start and ord(tekst[slutt - 1]) in TRIMMINGSSETT:
        slutt -= 1
    return tekst[start:slutt]


def lengde(tekst: str) -> int:
    """Antall Unicode-kodepunkter etter trimming (Python-strenger teller kodepunkter)."""
    return len(trim(tekst))


def _kontroller_felt(felt: Feltnavn, tekst: str, minimum: int) -> KIFeil | None:
    n = lengde(tekst)
    if n < minimum:
        return KIFeil("for_kort", felt=felt, grense=minimum, lengde=n)
    if n > MAKS:
        return KIFeil("for_lang", felt=felt, grense=MAKS, lengde=n)
    return None


def kontroller(cv: str, annonse: str) -> list[KIFeil]:
    """Lengdefeil for begge felt, CV-teksten først. Tom liste betyr gyldig."""
    feil = (
        _kontroller_felt("cv", cv, CV_MIN),
        _kontroller_felt("annonse", annonse, ANNONSE_MIN),
    )
    return [f for f in feil if f is not None]


def kontroller_krav_grenser(krav: Sequence[ValidertKrav]) -> KIFeil | None:
    """Grensene for kravanalysen i `/api/soknadsutkast` (AD-14), eller `None`.

    Samme konstanter og samme telling som `max_length` i AD-7: kodepunkter uten
    trimming i `id`, `tekst` og `kildehenvisning`. En kravanalyse som besto AD-7,
    godtas derfor alltid. Feilen har ikke noe felt (`felt=None`, AD-10); antall krav
    kontrolleres først, deretter første kravfelt som er for langt.
    """
    if len(krav) > MAKS_KRAV:
        return KIFeil("for_lang", grense=MAKS_KRAV, lengde=len(krav))
    for k in krav:
        for verdi in (k.id, k.tekst, k.kildehenvisning):
            if verdi is not None and len(verdi) > MAKS_KRAVFELT:
                return KIFeil("for_lang", grense=MAKS_KRAVFELT, lengde=len(verdi))
    return None
