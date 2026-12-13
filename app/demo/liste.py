"""Listen over testkombinasjoner i demomodus (Story 3.3, FR-14, AD-17, AD-20).

`id`, `tittel`, `beskrivelse` og `sprakscenario` kommer bare fra
`data/testdata/testkombinasjoner.json`. `cv` og `annonse` er hele innholdet i
tekstfilene, med merkelinjen, lest strengt som UTF-8 (AD-16). Modulen leser bare
`data/testdata/` og `data/lagrede-svar/`, aldri evalueringens egne mapper (AD-17).
All lesing går gjennom `app/demo/filer.py`, så heller ikke en symbolsk lenke kan føre
lesingen ut av mappen (P2, steg 4).

Listen må ha nøyaktig T1–T6 i rekkefølge, med tittel og beskrivelse (P1, steg 4).

`tilgjengelig` (Story 3.4, beslutningspunkt 3) betyr bare at `lagrede-svar/T{n}.json`
finnes som fil innenfor mappen og at testkombinasjonen ikke står i `mangler.json`. Det
betyr **ikke** at integriteten er kontrollert: det skjer først i `vis_lagret`
(`GET /api/demo/{id}`), som kan gi `lagret_svar_ugyldig`.
"""

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Annotated, get_args

from pydantic import AfterValidator, BaseModel, ConfigDict, TypeAdapter, ValidationError

from app.core.kontrakt import Demoliste, Manglerpost, Testkombinasjon, TestkombinasjonId
from app.demo.filer import Utenfor, er_tillatt_fil, finnes, les_bytes, les_json, les_tekst
from app.konfig import PROSJEKTROT

DATA_MAPPE = PROSJEKTROT / "data"
TESTDATA = "testdata"
LAGREDE_SVAR = "lagrede-svar"
KOMBINASJONER = "testkombinasjoner.json"
MANGLER = "mangler.json"
FORVENTEDE_IDER = list(get_args(TestkombinasjonId))


class Demodatafeil(Exception):
    """Testdataene eller `mangler.json` mangler eller er ugyldige. Detaljene sendes aldri
    til nettleseren."""


def _ikke_blank(verdi: str) -> str:
    if verdi.strip() == "":
        raise ValueError("tom eller blank tekst")
    return verdi


IkkeBlank = Annotated[str, AfterValidator(_ikke_blank)]


class _Oppforing(BaseModel):
    """Én post i `testkombinasjoner.json`, kontrollert strengt."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    id: TestkombinasjonId
    tittel: IkkeBlank
    beskrivelse: IkkeBlank
    sprakscenario: bool
    cv_fil: str
    annonse_fil: str


@dataclass(frozen=True)
class Kombinasjon:
    """En testkombinasjon med filinnholdet, både som bytes (for hashene) og tekst."""

    oppforing: _Oppforing
    cv_bytes: bytes
    annonse_bytes: bytes
    cv: str
    annonse: str


def _kombinasjon(testdata: Path, oppforing: _Oppforing) -> Kombinasjon:
    cv_bytes = les_bytes(testdata, _filnavn(oppforing.cv_fil))
    annonse_bytes = les_bytes(testdata, _filnavn(oppforing.annonse_fil))
    return Kombinasjon(
        oppforing=oppforing,
        cv_bytes=cv_bytes,
        annonse_bytes=annonse_bytes,
        # Strengt UTF-8 (AD-16); feil gir `UnicodeDecodeError`.
        cv=cv_bytes.decode("utf-8", errors="strict"),
        annonse=annonse_bytes.decode("utf-8", errors="strict"),
    )


def _filnavn(navn: str) -> str:
    """Bare rene filnavn i `data/testdata/`: ingen mapper, ingen `..` og ingen skjulte filer."""
    if navn == "" or "/" in navn or "\\" in navn or navn.startswith(".") or Path(navn).name != navn:
        raise Demodatafeil("ugyldig filnavn i testkombinasjoner.json")
    return navn


def les_kombinasjoner(datamappe: Path = DATA_MAPPE) -> list[Kombinasjon]:
    """T1–T6 med filinnhold, kontrollert. Kaster `Demodatafeil`."""
    testdata = datamappe / TESTDATA
    try:
        rader = json.loads(les_tekst(testdata, KOMBINASJONER))
        if not isinstance(rader, list):
            raise Demodatafeil("testkombinasjoner.json er ikke en liste")
        oppforinger = [_Oppforing.model_validate(rad) for rad in rader]
        if [oppforing.id for oppforing in oppforinger] != FORVENTEDE_IDER:
            raise Demodatafeil("testkombinasjoner.json har ikke nøyaktig T1–T6 i rekkefølge")
        kombinasjoner = [_kombinasjon(testdata, oppforing) for oppforing in oppforinger]
    except (OSError, ValueError, ValidationError, RecursionError, Utenfor) as feil:
        # `UnicodeDecodeError` og `json.JSONDecodeError` er også `ValueError`. Dypt nestet
        # JSON gir `RecursionError` (P4).
        raise Demodatafeil("testdataene kunne ikke leses") from feil
    return kombinasjoner


_MANGLERLISTE = TypeAdapter(list[Manglerpost])


def les_mangler(datamappe: Path = DATA_MAPPE) -> set[str]:
    """Testkombinasjonene i `lagrede-svar/mangler.json` (AD-16, beslutningspunkt 2).

    Finnes ikke fila, er ingen registrert som manglende. Er den ugyldig, har ukjente
    id-er eller duplikater, eller peker den ut av mappen, kastes `Demodatafeil`.
    """
    lagrede = datamappe / LAGREDE_SVAR
    if not finnes(lagrede, MANGLER):
        return set()
    try:
        poster = _MANGLERLISTE.validate_python(les_json(les_bytes(lagrede, MANGLER)), strict=True)
    except (OSError, ValueError, ValidationError, RecursionError, Utenfor) as feil:
        raise Demodatafeil("mangler.json kunne ikke leses") from feil
    ider = [post.testkombinasjon for post in poster]
    if len(set(ider)) != len(ider):
        raise Demodatafeil("samme testkombinasjon flere ganger i mangler.json")
    return set(ider)


def har_demofil(datamappe: Path, id_: str) -> bool:
    """En vanlig fil `lagrede-svar/T{n}.json` innenfor mappen (P1 i Story 3.4).

    Felles regel for listen og `vis_lagret`: en mappe, en lenke som ikke virker, eller en
    lenke ut av mappen er utilgjengelig (404 `lagret_svar_mangler`), ikke ugyldig.
    """
    return er_tillatt_fil(datamappe / LAGREDE_SVAR, f"{id_}.json")


def les_demoliste(datamappe: Path = DATA_MAPPE) -> Demoliste:
    kombinasjoner = les_kombinasjoner(datamappe)
    mangler = les_mangler(datamappe)
    return Demoliste(
        testkombinasjoner=[
            Testkombinasjon(
                id=k.oppforing.id,
                tittel=k.oppforing.tittel,
                beskrivelse=k.oppforing.beskrivelse,
                sprakscenario=k.oppforing.sprakscenario,
                cv=k.cv,
                annonse=k.annonse,
                # `mangler.json` har forrang foran en demofil (beslutningspunkt 3).
                tilgjengelig=k.oppforing.id not in mangler
                and har_demofil(datamappe, k.oppforing.id),
            )
            for k in kombinasjoner
        ]
    )
