"""API-kontrakt og delte dataformer (AD-20). Utvides i senere stories.

Tre nivåer holdes atskilt: KI-svarskjemaene (`modeller.py`), validert resultat og
API-kontrakt (her), og logg- og demoformene (senere stories). Frontend leser bare
feltene som står her.
"""

import re
from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, field_validator

from app.core.feil import Feiltype, Feltnavn
from app.core.modeller import KRAVID_MONSTER, Forslagstype, Kravstatus, Kravtype, _ikke_blank

Modus = Literal["vanlig", "demo"]
Ukjent = Literal["ukjent"]

_KONTRAKT = ConfigDict(extra="forbid", frozen=True)
# `fullmatch`, så en avsluttende linjeskift ikke godtas (`$` i Python matcher før `\n`).
_KRAVID = re.compile(KRAVID_MONSTER)


class Grenser(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    cv_min: int
    annonse_min: int
    maks: int


class Status(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    modus: Modus
    grenser: Grenser


TestkombinasjonId = Literal["T1", "T2", "T3", "T4", "T5", "T6"]


class Testkombinasjon(BaseModel):
    """Én testkombinasjon i demolisten (AD-20). Filstier og hasher er bevisst ikke med."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    id: TestkombinasjonId
    tittel: str
    beskrivelse: str
    sprakscenario: bool
    cv: str
    annonse: str
    tilgjengelig: bool


class Demoliste(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    testkombinasjoner: list[Testkombinasjon]


def _ingen_enslig_surrogat(verdi: str | None) -> str | None:
    # JSON tillater `\ud800` alene; teksten kan da ikke kodes som UTF-8 senere
    # (Story 1.8). Avvises som valideringsfeil, altså 400 `ugyldig_foresporsel`.
    if verdi is not None and any("\ud800" <= tegn <= "\udfff" for tegn in verdi):
        raise ValueError("ugyldig tegn")
    return verdi


class AnalyseForesporsel(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    cv: str
    annonse: str
    med_utkast: bool

    _surrogat = field_validator("cv", "annonse")(_ingen_enslig_surrogat)


class ValidertKrav(BaseModel):
    """Krav etter kildekontrollen (AD-8). Også inndata i `UtkastForesporsel`, derfor
    streng modus: typer konverteres ikke (`"true"` er ikke `bool`). Lengdene
    kontrolleres i pipelinen (422, AD-14), ikke her."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    id: str
    tekst: str
    kravtype: Kravtype
    status: Kravstatus
    kildehenvisning: str | None
    kildehenvisning_ubekreftet: bool


class Forslag(BaseModel):
    """Forslag slik nettleseren får det: uten `cv_grunnlag`, som bare finnes i råsvaret."""

    model_config = _KONTRAKT

    type: Forslagstype
    krav_ider: list[str]
    forslag: str
    begrunnelse: str


class Metadata(BaseModel):
    model_config = _KONTRAKT

    kilde: Literal["ki", "lagret"]
    modell: str
    promptversjon: str
    skjemaversjon: str
    testkombinasjon: str | None
    kjoring: int | None
    dato: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$")


class Analyseresultat(BaseModel):
    model_config = _KONTRAKT

    krav: list[ValidertKrav]
    forslag: list[Forslag]
    soknadsutkast: str | None
    antall_nedgradert: int = Field(ge=0)
    metadata: Metadata


class UtkastForesporsel(BaseModel):
    """Nytt søknadsutkast (AD-6): `analysert_input` og den validerte kravanalysen,
    aldri nåværende feltinnhold. Kontrolleres på nytt før kallet (AD-14, AD-8)."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    cv: str
    annonse: str
    krav: list[ValidertKrav]

    _surrogat = field_validator("cv", "annonse")(_ingen_enslig_surrogat)

    @field_validator("krav")
    @classmethod
    def _kontroller_krav(cls, krav: list[ValidertKrav]) -> list[ValidertKrav]:
        """Samme strukturkrav som AD-7 setter på kravanalysen (bortsett fra lengdene, som
        gir 422 i pipelinen): id etter `KRAVID_MONSTER`, unike id-er og `tekst` som ikke
        er blank. Brudd gir 400. Bare for inndata; analysesvaret valideres av AD-7."""
        for k in krav:
            for verdi in (k.id, k.tekst, k.kildehenvisning):
                _ingen_enslig_surrogat(verdi)
            if _KRAVID.fullmatch(k.id) is None:
                raise ValueError("ugyldig krav-id")
            _ikke_blank(k.tekst)
        if len({k.id for k in krav}) != len(krav):
            raise ValueError("id-ene til kravene må være unike")
        return krav


class Utkastresultat(BaseModel):
    model_config = _KONTRAKT

    soknadsutkast: str
    metadata: Metadata


class Rasvar(BaseModel):
    """Råsvaret fra porten (AD-9, AD-20). Endres aldri; ukjente verdier er `"ukjent"`."""

    model_config = _KONTRAKT

    rasvar_tekst: str
    stop_reason: str | None
    modell: str
    promptversjon: str
    skjemaversjon: str
    innstillinger: dict[str, str | int | float | bool | None]
    request_id: str
    input_tokens: int | Ukjent
    output_tokens: int | Ukjent


class Feilelement(BaseModel):
    model_config = _KONTRAKT

    type: Feiltype
    felt: Feltnavn | None = None
    grense: int | None = None
    lengde: int | None = None


class Feilsvar(BaseModel):
    """Feilformatet for alle `/api/*` (AD-10). Inneholder aldri brukerens tekst."""

    model_config = _KONTRAKT

    feil: list[Feilelement]


# --- Logg- og demoformene (AD-15, AD-16, AD-20, Story 3.4) ----------------------------
# Brukes av `app/demo` og senere av `eval/`. Sendes aldri til nettleseren.

Sha256 = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]


class Demofil(BaseModel):
    """Ett lagret svar i `data/lagrede-svar/Tn.json`. Feltene følger `Demofil` i AD-20, med
    samme feltnavn som forsøksposten i evalueringsloggen (AD-15, Epic 4).

    CV- og annonsefila finnes fra `testkombinasjoner.json`, ikke fra demofilen. Hashmetoden
    står i `app/core/integritet.py`.
    """

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    evaluering_id: Annotated[str, AfterValidator(_ikke_blank)]
    testkombinasjon: TestkombinasjonId
    # NFR-13 og AD-15: en evaluering planlegger 3 kjøringer (eller 1), så 1–3 (P6).
    kjoring: int = Field(ge=1, le=3)
    forsok: int = Field(ge=1, le=3)
    tidspunkt: Annotated[str, AfterValidator(_ikke_blank)]
    modell: Annotated[str, AfterValidator(_ikke_blank)]
    sdk_versjon: Annotated[str, AfterValidator(_ikke_blank)]
    promptversjon: Annotated[str, AfterValidator(_ikke_blank)]
    skjemaversjon: Annotated[str, AfterValidator(_ikke_blank)]
    innstillinger: dict[str, str | int | float | bool | None]
    stop_reason: str | None
    # Ukjente verdier skrives som `"ukjent"` (AD-15), ikke som tom tekst eller negative tall.
    request_id: Annotated[str, AfterValidator(_ikke_blank)]
    input_tokens: Annotated[int, Field(ge=0)] | Ukjent
    output_tokens: Annotated[int, Field(ge=0)] | Ukjent
    rasvar_tekst: str
    sha256_rasvar: Sha256
    sha256_cv: Sha256
    sha256_annonse: Sha256


class Manglerpost(BaseModel):
    """Én testkombinasjon uten gyldig og fullstendig forsøk (AD-16, `mangler.json`).

    `mangler.json` er en JSON-liste med slike poster, høyst én per testkombinasjon.
    """

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    testkombinasjon: TestkombinasjonId
    evaluering_id: Annotated[str, AfterValidator(_ikke_blank)]
    antall_forsok: int = Field(ge=0)
