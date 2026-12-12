"""API-kontrakt og delte dataformer (AD-20). Utvides i senere stories.

Tre nivåer holdes atskilt: KI-svarskjemaene (`modeller.py`), validert resultat og
API-kontrakt (her), og logg- og demoformene (senere stories). Frontend leser bare
feltene som står her.
"""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.core.feil import Feiltype, Feltnavn
from app.core.modeller import Forslagstype, Kravstatus, Kravtype

Modus = Literal["vanlig", "demo"]
Ukjent = Literal["ukjent"]

_KONTRAKT = ConfigDict(extra="forbid", frozen=True)


class Grenser(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    cv_min: int
    annonse_min: int
    maks: int


class Status(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    modus: Modus
    grenser: Grenser


class AnalyseForesporsel(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    cv: str
    annonse: str
    med_utkast: bool

    @field_validator("cv", "annonse")
    @classmethod
    def _ingen_enslig_surrogat(cls, verdi: str) -> str:
        # JSON tillater `\ud800` alene; teksten kan da ikke kodes som UTF-8 senere
        # (Story 1.8). Avvises som valideringsfeil, altså 400 `ugyldig_foresporsel`.
        if any("\ud800" <= tegn <= "\udfff" for tegn in verdi):
            raise ValueError("ugyldig tegn")
        return verdi


class ValidertKrav(BaseModel):
    model_config = _KONTRAKT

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
