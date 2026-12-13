"""Listen over testkombinasjoner i demomodus (Story 3.3, FR-14, AD-17, AD-20).

`id`, `tittel`, `beskrivelse` og `sprakscenario` kommer bare fra
`data/testdata/testkombinasjoner.json`. `cv` og `annonse` er hele innholdet i
tekstfilene, med merkelinjen, lest strengt som UTF-8 (AD-16). Modulen leser bare
`data/testdata/` og `data/lagrede-svar/`, aldri evalueringens egne mapper (AD-17).
Hver fil kontrolleres etter at stien er løst opp, så heller ikke en symbolsk lenke
kan føre lesingen ut av mappen (P2, steg 4).

Listen må ha nøyaktig T1–T6 i rekkefølge, med tittel og beskrivelse (P1, steg 4).

`tilgjengelig` avgjøres foreløpig bare av om `lagrede-svar/T{n}.json` finnes
(beslutningspunkt 2). Integritetskontroll og `mangler.json` kommer i Story 3.4.
"""

import json
from pathlib import Path
from typing import Annotated, get_args

from pydantic import AfterValidator, BaseModel, ConfigDict, ValidationError

from app.core.kontrakt import Demoliste, Testkombinasjon, TestkombinasjonId
from app.konfig import PROSJEKTROT

DATA_MAPPE = PROSJEKTROT / "data"
TESTDATA = "testdata"
LAGREDE_SVAR = "lagrede-svar"
KOMBINASJONER = "testkombinasjoner.json"
FORVENTEDE_IDER = list(get_args(TestkombinasjonId))


class Demodatafeil(Exception):
    """Testdataene mangler eller er ugyldige. Detaljene sendes aldri til nettleseren."""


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


def _innenfor(mappe: Path, navn: str) -> Path:
    """Stien til `navn` i `mappe`, løst opp. Avviser alt som havner utenfor mappen,
    også via en symbolsk lenke."""
    rot = mappe.resolve(strict=True)
    sti = (mappe / navn).resolve(strict=True)
    if not sti.is_relative_to(rot) or sti == rot:
        raise Demodatafeil("fil utenfor tillatt datamappe")
    return sti


def _les_tekst(mappe: Path, navn: str) -> str:
    return _innenfor(mappe, navn).read_bytes().decode("utf-8", errors="strict")


def _filnavn(navn: str) -> str:
    """Bare rene filnavn i `data/testdata/`: ingen mapper, ingen `..` og ingen skjulte filer."""
    if navn == "" or "/" in navn or "\\" in navn or navn.startswith(".") or Path(navn).name != navn:
        raise Demodatafeil("ugyldig filnavn i testkombinasjoner.json")
    return navn


def _har_lagret_svar(lagrede: Path, id_: str) -> bool:
    """En vanlig fil i `lagrede-svar/`. En lenke ut av mappen teller ikke."""
    try:
        return _innenfor(lagrede, f"{id_}.json").is_file()
    except (OSError, Demodatafeil):
        return False


def les_demoliste(datamappe: Path = DATA_MAPPE) -> Demoliste:
    testdata = datamappe / TESTDATA
    lagrede = datamappe / LAGREDE_SVAR
    try:
        rader = json.loads(_les_tekst(testdata, KOMBINASJONER))
        if not isinstance(rader, list):
            raise Demodatafeil("testkombinasjoner.json er ikke en liste")
        oppforinger = [_Oppforing.model_validate(rad) for rad in rader]
        if [oppforing.id for oppforing in oppforinger] != FORVENTEDE_IDER:
            raise Demodatafeil("testkombinasjoner.json har ikke nøyaktig T1–T6 i rekkefølge")
        liste = [
            Testkombinasjon(
                id=oppforing.id,
                tittel=oppforing.tittel,
                beskrivelse=oppforing.beskrivelse,
                sprakscenario=oppforing.sprakscenario,
                cv=_les_tekst(testdata, _filnavn(oppforing.cv_fil)),
                annonse=_les_tekst(testdata, _filnavn(oppforing.annonse_fil)),
                tilgjengelig=_har_lagret_svar(lagrede, oppforing.id),
            )
            for oppforing in oppforinger
        ]
    except (OSError, ValueError, ValidationError, RecursionError) as feil:
        # `UnicodeDecodeError` og `json.JSONDecodeError` er også `ValueError`. Dypt nestet
        # JSON gir `RecursionError` (P4).
        raise Demodatafeil("testdataene kunne ikke leses") from feil
    return Demoliste(testkombinasjoner=liste)
