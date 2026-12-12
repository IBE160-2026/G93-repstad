"""Felles behandling av råsvar (AD-4).

`behandle_rasvar` er den eneste veien fra råsvar til resultat. Trinnene er faste:
1. svarstatus (bare `end_turn`), 2. streng validering mot skjemaet (AD-7),
3. kildekontroll (AD-8, `app/core/kildekontroll.py`), 4. nytt validert resultat.
Råsvaret endres aldri (AD-9): nedgraderinger skjer bare i det validerte resultatet.
"""

from datetime import date
from typing import overload

from pydantic import BaseModel, ValidationError

from app.core.feil import Inputfeil, KIFeil
from app.core.inputkontroll import kontroller, kontroller_krav_grenser, trim
from app.core.kildekontroll import kontroller_krav, kontroller_validerte_krav
from app.core.kontrakt import (
    AnalyseForesporsel,
    Analyseresultat,
    Forslag,
    Metadata,
    Rasvar,
    UtkastForesporsel,
    Utkastresultat,
)
from app.core.modeller import AnalysesvarMedUtkast, AnalysesvarUtenUtkast, Soknadsutkastsvar

Analyseskjema = type[AnalysesvarMedUtkast] | type[AnalysesvarUtenUtkast]
Svarskjema = Analyseskjema | type[Soknadsutkastsvar]


def _valider(rasvar: Rasvar, skjema: type[BaseModel]) -> BaseModel:
    try:
        return skjema.model_validate_json(rasvar.rasvar_tekst)
    except (ValidationError, ValueError):
        # `ValidationError` inneholder inndata; den kastes derfor ikke videre (AD-12).
        pass
    raise KIFeil("ufullstendig_svar")


@overload
def behandle_rasvar(
    rasvar: Rasvar, cv: str, skjema: Analyseskjema, metadata: Metadata
) -> Analyseresultat: ...
@overload
def behandle_rasvar(
    rasvar: Rasvar, cv: str, skjema: type[Soknadsutkastsvar], metadata: Metadata
) -> Utkastresultat: ...
def behandle_rasvar(
    rasvar: Rasvar, cv: str, skjema: Svarskjema, metadata: Metadata
) -> Analyseresultat | Utkastresultat:
    """Gjør et råsvar om til et validert resultat, eller kaster `KIFeil`.

    `cv` er CV-teksten som ble sendt til porten; kildekontrollen sammenligner mot den.
    Med `Soknadsutkastsvar` gir den `Utkastresultat`: trinn 1 og 2 er de samme, og
    trinn 3 gjelder ikke, fordi svaret ikke har krav (kravene ble kontrollert før kallet).
    """
    # Trinn 1: svarstatus (hvitliste). Ukjente verdier og `None` avvises også.
    if rasvar.stop_reason != "end_turn":
        raise KIFeil("ufullstendig_svar")

    # Trinn 2: strukturell validering.
    svar = _valider(rasvar, skjema)

    if isinstance(svar, Soknadsutkastsvar):
        return Utkastresultat(soknadsutkast=svar.soknadsutkast, metadata=metadata)

    # Trinn 3: kildekontroll (AD-8). Nedgradering gjør ikke svaret ugyldig.
    krav, antall_nedgradert = kontroller_krav(svar.krav, cv)

    # Trinn 4: nytt validert resultat med metadata fra inngangen.
    return Analyseresultat(
        krav=krav,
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
        antall_nedgradert=antall_nedgradert,
        metadata=metadata,
    )


def _ki_metadata(rasvar: Rasvar) -> Metadata:
    return Metadata(
        kilde="ki",
        modell=rasvar.modell,
        promptversjon=rasvar.promptversjon,
        skjemaversjon=rasvar.skjemaversjon,
        testkombinasjon=None,
        kjoring=None,
        dato=date.today().isoformat(),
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
    return behandle_rasvar(rasvar, cv, skjema, _ki_metadata(rasvar))


async def kjor_soknadsutkast(port, foresporsel: UtkastForesporsel) -> Utkastresultat:
    """Lager ett nytt søknadsutkast (AD-4, AD-6, FR-11).

    Alt klienten sender, kontrolleres på nytt før porten kalles: lengden på `cv` og
    `annonse` (AD-14), antall krav og lengden på kravfeltene (AD-14), og
    kildehenvisningene (AD-8). Porten får bare trimmet tekst og kontrollerte krav.
    """
    cv = trim(foresporsel.cv)
    annonse = trim(foresporsel.annonse)
    lengdefeil = kontroller(cv, annonse)
    if lengdefeil:
        raise Inputfeil(lengdefeil)
    kravfeil = kontroller_krav_grenser(foresporsel.krav)
    if kravfeil is not None:
        raise kravfeil
    krav = kontroller_validerte_krav(foresporsel.krav, cv)
    rasvar = await port.lag_soknadsutkast(cv, annonse, krav)
    return behandle_rasvar(rasvar, cv, Soknadsutkastsvar, _ki_metadata(rasvar))
