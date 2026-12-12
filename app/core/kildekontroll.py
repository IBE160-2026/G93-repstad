"""Kildekontroll med fast normalisering (AD-8, FR-6, FR-7, SM-2).

Et krav med status `dekket` beholder statusen bare når KI-ens kildehenvisning
finnes som eksakt delstreng i CV-teksten etter lik normalisering av begge:

1. Unicode NFC.
2. Sammenhengende tegn fra mellomromssettet i AD-8 (U+0020, tabulator, LF, CR,
   U+00A0, U+202F) blir ett U+0020. Bare dette settet: ikke trimmingssettet i
   AD-14 og ikke generell whitespace. Andre tegn, også U+FEFF, er vanlige tegn.
3. U+0020 i start og slutt fjernes.

Store og små bokstaver og tegnsetting teller. Et bekreftet sitat viser bare at
teksten står i CV-teksten. Det sier ingenting om faglig relevans eller om CV-en er
sann.

`er_bekreftet` er den ene treffregelen. Den brukes av `kontroller_krav` (analysen), av
`kontroller_validerte_krav` (`/api/soknadsutkast`) og senere av evalueringen (SM-2),
slik at logikken ikke dupliseres.
"""

import unicodedata
from collections.abc import Iterable

from app.core.kontrakt import ValidertKrav
from app.core.modeller import Annonsekrav

MELLOMROMSSETT: frozenset[int] = frozenset(
    {
        0x0020,  # mellomrom
        0x0009,  # tabulator
        0x000A,  # LF
        0x000D,  # CR
        0x00A0,  # hardt mellomrom
        0x202F,  # smalt hardt mellomrom
    }
)


def normaliser(tekst: str) -> str:
    """NFC, mellomromssettet slått sammen til ett mellomrom, og mellomrom fjernet i endene."""
    deler: list[str] = []
    i_mellomrom = False
    for tegn in unicodedata.normalize("NFC", tekst):
        if ord(tegn) in MELLOMROMSSETT:
            i_mellomrom = True
            continue
        if i_mellomrom and deler:
            deler.append(" ")
        i_mellomrom = False
        deler.append(tegn)
    return "".join(deler)


def _er_bekreftet_normalisert(kildehenvisning: str | None, normalisert_cv: str) -> bool:
    if kildehenvisning is None:
        return False
    sitat = normaliser(kildehenvisning)
    # Et sitat som er tomt etter normalisering, regnes som manglende.
    return sitat != "" and sitat in normalisert_cv


def er_bekreftet(kildehenvisning: str | None, cv: str) -> bool:
    """Om kildehenvisningen finnes i CV-teksten etter normaliseringen i AD-8."""
    return _er_bekreftet_normalisert(kildehenvisning, normaliser(cv))


def kontroller_krav(krav: Iterable[Annonsekrav], cv: str) -> tuple[list[ValidertKrav], int]:
    """Trinn 3 i `behandle_rasvar` (AD-4): validerte krav og antall nedgraderte.

    - `dekket` med bekreftet sitat: beholdes med KI-ens sitat slik det ble skrevet.
    - `dekket` uten sitat, med tomt sitat eller uten treff: `ikke_oppgitt`,
      `kildehenvisning=None`, `kildehenvisning_ubekreftet=True`, og telles.
    - `ikke_oppgitt` og `mangler`: alltid `kildehenvisning=None`, telles ikke.

    Inndata endres ikke. Den ubekreftede teksten finnes bare i råsvaret (AD-9).
    """
    normalisert_cv = normaliser(cv)
    resultat: list[ValidertKrav] = []
    nedgradert = 0
    for k in krav:
        status = k.status
        kildehenvisning = None
        ubekreftet = False
        if k.status == "dekket":
            if _er_bekreftet_normalisert(k.kildehenvisning, normalisert_cv):
                kildehenvisning = k.kildehenvisning
            else:
                status = "ikke_oppgitt"
                ubekreftet = True
                nedgradert += 1
        resultat.append(
            ValidertKrav(
                id=k.id,
                tekst=k.tekst,
                kravtype=k.kravtype,
                status=status,
                kildehenvisning=kildehenvisning,
                kildehenvisning_ubekreftet=ubekreftet,
            )
        )
    return resultat, nedgradert


def kontroller_validerte_krav(krav: Iterable[ValidertKrav], cv: str) -> list[ValidertKrav]:
    """Ny kildekontroll av kravanalysen klienten sender til `/api/soknadsutkast`.

    Klienten er ikke autoritativ, så samme treffregel kjøres på nytt mot CV-teksten:
    - `dekket` med bekreftet sitat: beholdes, `kildehenvisning_ubekreftet=False`.
    - `dekket` uten sitat eller treff: `ikke_oppgitt`, `kildehenvisning=None`,
      `kildehenvisning_ubekreftet=True`.
    - `ikke_oppgitt` og `mangler`: `kildehenvisning=None`; en tidligere nedgradering
      (`kildehenvisning_ubekreftet=True`) bevares.
    Inkonsistente kombinasjoner fra klienten normaliseres slik, i stedet for å avvises.
    """
    normalisert_cv = normaliser(cv)
    resultat: list[ValidertKrav] = []
    for k in krav:
        status = k.status
        kildehenvisning = None
        ubekreftet = k.kildehenvisning_ubekreftet
        if k.status == "dekket":
            if _er_bekreftet_normalisert(k.kildehenvisning, normalisert_cv):
                kildehenvisning = k.kildehenvisning
                ubekreftet = False
            else:
                status = "ikke_oppgitt"
                ubekreftet = True
        resultat.append(
            k.model_copy(
                update={
                    "status": status,
                    "kildehenvisning": kildehenvisning,
                    "kildehenvisning_ubekreftet": ubekreftet,
                }
            )
        )
    return resultat
