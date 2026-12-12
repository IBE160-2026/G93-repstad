"""KI-svarskjemaer (AD-7).

Skjemaene beskriver hva KI-tjenesten skal svare. De er Pydantic-modeller i streng
modus uten ekstra felt, og de er den autoritative valideringen. Strukturerte svar
fra leverandøren regnes aldri som garanti for riktig innhold.

Grensene for antall krav og lengde på kravfelt er de samme konstantene som
`/api/soknadsutkast` skal bruke (AD-14). De er foreløpige. Grensen på 1 000 tegn
gjelder alle tekstfeltene i `Annonsekrav` (`id`, `tekst` og `kildehenvisning`),
talt som Unicode-kodepunkter.

Et dekket krav uten eller med tom kildehenvisning er ikke en strukturfeil; det
nedgraderes av kildekontrollen (AD-8, `app/core/kildekontroll.py`).
"""

from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, model_validator

from app.core.inputkontroll import MAKS_KRAV, MAKS_KRAVFELT

SKJEMAVERSJON = "v1"

Kravtype = Literal["skal_krav", "onsket_kvalifikasjon"]
Kravstatus = Literal["dekket", "ikke_oppgitt", "mangler"]
Forslagstype = Literal["fremhev", "omformuler", "flytt"]


def _ikke_blank(verdi: str) -> str:
    if not verdi.strip():
        raise ValueError("feltet må inneholde minst ett tegn som ikke er mellomrom")
    return verdi


IkkeBlank = Annotated[str, AfterValidator(_ikke_blank)]
# Mønsteret for krav-id-er. Brukes også på kravene klienten sender til
# `/api/soknadsutkast` (`app/core/kontrakt.py`), så kravene kontrolleres like strengt.
KRAVID_MONSTER = r"^K[1-9][0-9]*$"
Kravid = Annotated[str, Field(pattern=KRAVID_MONSTER, max_length=MAKS_KRAVFELT)]

_STRENG = ConfigDict(strict=True, extra="forbid", frozen=True)


class Annonsekrav(BaseModel):
    model_config = _STRENG

    id: Kravid
    tekst: Annotated[IkkeBlank, Field(max_length=MAKS_KRAVFELT)]
    kravtype: Kravtype
    status: Kravstatus
    kildehenvisning: Annotated[str | None, Field(max_length=MAKS_KRAVFELT)]


class Forbedringsforslag(BaseModel):
    model_config = _STRENG

    type: Forslagstype
    krav_ider: Annotated[list[Kravid], Field(min_length=1)]
    forslag: IkkeBlank
    begrunnelse: IkkeBlank
    cv_grunnlag: IkkeBlank


class AnalysesvarUtenUtkast(BaseModel):
    model_config = _STRENG

    krav: Annotated[list[Annonsekrav], Field(max_length=MAKS_KRAV)]
    forslag: list[Forbedringsforslag]

    @model_validator(mode="after")
    def _kontroller_id_er(self):
        ider = [krav.id for krav in self.krav]
        if len(ider) != len(set(ider)):
            raise ValueError("id-ene til kravene må være unike")
        kjente = set(ider)
        for forslag in self.forslag:
            if not set(forslag.krav_ider) <= kjente:
                raise ValueError("forslag viser til et krav som ikke finnes")
        return self


class AnalysesvarMedUtkast(AnalysesvarUtenUtkast):
    soknadsutkast: IkkeBlank


class Soknadsutkastsvar(BaseModel):
    model_config = _STRENG

    soknadsutkast: IkkeBlank
