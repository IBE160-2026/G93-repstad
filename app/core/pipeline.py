"""Felles behandling av råsvar (AD-4).

`behandle_rasvar` er den eneste veien fra råsvar til resultat. Trinnene er faste:
1. svarstatus (bare `end_turn`), 2. streng validering mot skjemaet (AD-7),
3. kildekontroll (AD-8, kommer i Story 1.4), 4. nytt validert resultat.
Råsvaret endres aldri (AD-9).

Story 1.2: trinn 3 er ikke implementert ennå. Kravene sendes videre med statusen
og kildehenvisningen fra svaret, og ingenting nedgraderes. Det betyr at
kildevalideringen (FR-6) ikke er oppfylt før Story 1.4.
"""

from datetime import date

from pydantic import BaseModel, ValidationError

from app.core.feil import Inputfeil, KIFeil
from app.core.inputkontroll import kontroller, trim
from app.core.kontrakt import (
    AnalyseForesporsel,
    Analyseresultat,
    Forslag,
    Metadata,
    Rasvar,
    ValidertKrav,
)
from app.core.modeller import AnalysesvarMedUtkast, AnalysesvarUtenUtkast

Analyseskjema = type[AnalysesvarMedUtkast] | type[AnalysesvarUtenUtkast]


def _valider(rasvar: Rasvar, skjema: type[BaseModel]) -> BaseModel:
    try:
        return skjema.model_validate_json(rasvar.rasvar_tekst)
    except (ValidationError, ValueError):
        # `ValidationError` inneholder inndata; den kastes derfor ikke videre (AD-12).
        pass
    raise KIFeil("ufullstendig_svar")


def behandle_rasvar(
    rasvar: Rasvar, cv: str, skjema: Analyseskjema, metadata: Metadata
) -> Analyseresultat:
    """Gjør et råsvar om til et validert analyseresultat, eller kaster `KIFeil`.

    `cv` brukes av kildekontrollen i trinn 3 (Story 1.4).
    """
    # Trinn 1: svarstatus (hvitliste). Ukjente verdier og `None` avvises også.
    if rasvar.stop_reason != "end_turn":
        raise KIFeil("ufullstendig_svar")

    # Trinn 2: strukturell validering.
    svar = _valider(rasvar, skjema)

    # Trinn 3: kildekontroll (AD-8) kobles inn her i Story 1.4.

    # Trinn 4: nytt validert resultat med metadata fra inngangen.
    return Analyseresultat(
        krav=[
            ValidertKrav(
                id=krav.id,
                tekst=krav.tekst,
                kravtype=krav.kravtype,
                status=krav.status,
                kildehenvisning=krav.kildehenvisning,
                kildehenvisning_ubekreftet=False,
            )
            for krav in svar.krav
        ],
        forslag=[
            Forslag(
                type=forslag.type,
                krav_ider=list(forslag.krav_ider),
                forslag=forslag.forslag,
                begrunnelse=forslag.begrunnelse,
            )
            for forslag in svar.forslag
        ],
        soknadsutkast=getattr(svar, "soknadsutkast", None),
        antall_nedgradert=0,
        metadata=metadata,
    )


async def kjor_analyse(port, foresporsel: AnalyseForesporsel) -> Analyseresultat:
    """Kjører én analyse: port → behandling (AD-4, AD-6).

    `port` er en `KIKilde` (`app/ki/port.py`). Kjernen importerer ikke `app.ki`
    (AD-1), så porten brukes strukturelt; samsvaret kontrolleres i `test_port.py`.
    Backend trimmer og kontrollerer selv (AD-14), uavhengig av frontend. Ved
    lengdefeil kastes `Inputfeil` før porten kalles, og bare trimmet tekst går videre.
    """
    cv = trim(foresporsel.cv)
    annonse = trim(foresporsel.annonse)
    lengdefeil = kontroller(cv, annonse)
    if lengdefeil:
        raise Inputfeil(lengdefeil)
    skjema = AnalysesvarMedUtkast if foresporsel.med_utkast else AnalysesvarUtenUtkast
    rasvar = await port.analyser(cv, annonse, foresporsel.med_utkast)
    metadata = Metadata(
        kilde="ki",
        modell=rasvar.modell,
        promptversjon=rasvar.promptversjon,
        skjemaversjon=rasvar.skjemaversjon,
        testkombinasjon=None,
        kjoring=None,
        dato=date.today().isoformat(),
    )
    return behandle_rasvar(rasvar, cv, skjema, metadata)
