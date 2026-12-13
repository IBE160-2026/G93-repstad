"""Innlasting og integritetskontroll av lagrede svar (Story 3.4, AD-4, AD-16, FR-16).

`vis_lagret` er inngangen for demomodus: lesing → integritetskontroll → behandling.
Behandlingen er den samme `behandle_rasvar` som i vanlig modus (AD-4), så et dekket
krav med et sitat som ikke står i CV-en, nedgraderes på samme måte (FR-6, AD-8).

Rekkefølgen er fast:
1. Ukjent id, en post i `mangler.json` (har forrang), eller ingen tillatt demofil (ingen
   fil, en mappe, en lenke som ikke virker eller en lenke ut av mappen) →
   `LagretSvarMangler` (404 `lagret_svar_mangler`). En ugyldig `mangler.json` gir
   `LagretSvarUgyldig`.
2. `Tn.json` leses innenfor `lagrede-svar/` og valideres strengt som `Demofil`. JSON med
   like nøkler, `NaN` eller ugyldig UTF-8 avvises (`app/demo/filer.py`).
3. `testkombinasjon` må være id-en det er bedt om; `skjemaversjon` og `promptversjon`
   må være lik verdiene i koden; `tidspunkt` må være ISO 8601 med tidssone.
4. SHA-256 for råsvaret, CV-fila og annonsefila (`app/core/integritet.py`). CV- og
   annonsefila finnes fra `testkombinasjoner.json`, ikke fra demofilen. Er testdataene
   selv ødelagt, kastes `Demodatafeil` (`intern_feil`, som i listen).
5. `behandle_rasvar` med `AnalysesvarMedUtkast` og CV-teksten trimmet som i
   `kjor_analyse` (AD-14, AD-15). `dato` i metadataene er datodelen av `tidspunkt` i
   tidssonen tidspunktet er skrevet med.
Alle avvik i 2–5 gir `LagretSvarUgyldig` (500 `lagret_svar_ugyldig`).

Bestått kontroll betyr bare at filene ikke er endret mot de registrerte
referanseverdiene. Den er ikke alene bevis på at svaret kommer fra en ekte KI-kjøring;
opphavet kontrolleres mot evalueringsloggen i Epic 4.

Modulen har ingen referanse til porten, adapteren eller SDK-en (AD-5). Fra `app.ki`
brukes bare `PROMPTVERSJON` (beslutningspunkt 1).
"""

from datetime import datetime
from pathlib import Path

from pydantic import ValidationError

from app.core.feil import KIFeil
from app.core.inputkontroll import trim
from app.core.integritet import lik_hash
from app.core.kontrakt import Analyseresultat, Demofil, Metadata, Rasvar
from app.core.modeller import SKJEMAVERSJON, AnalysesvarMedUtkast
from app.core.pipeline import behandle_rasvar
from app.demo.filer import Utenfor, les_bytes, les_json
from app.demo.liste import (
    DATA_MAPPE,
    FORVENTEDE_IDER,
    LAGREDE_SVAR,
    Demodatafeil,
    har_demofil,
    les_kombinasjoner,
    les_mangler,
)
from app.ki.prompts import PROMPTVERSJON


class LagretSvarMangler(Exception):
    """Ingen gyldig lagret svar for testkombinasjonen (AD-16)."""


class LagretSvarUgyldig(Exception):
    """Demofilen besto ikke integritets-, versjons- eller strukturkontrollen."""


def _les_demofil(datamappe: Path, id_: str) -> Demofil:
    try:
        innhold = les_json(les_bytes(datamappe / LAGREDE_SVAR, f"{id_}.json"))
        return Demofil.model_validate(innhold, strict=True)
    except (OSError, ValueError, ValidationError, RecursionError, Utenfor) as feil:
        raise LagretSvarUgyldig("demofilen kunne ikke leses") from feil


def _dato(tidspunkt: str) -> str:
    try:
        verdi = datetime.fromisoformat(tidspunkt)
    except ValueError as feil:
        raise LagretSvarUgyldig("ugyldig tidspunkt") from feil
    if verdi.tzinfo is None or verdi.utcoffset() is None:
        raise LagretSvarUgyldig("tidspunkt uten tidssone")
    return verdi.date().isoformat()


def _kontroller_hash(forventet: str, data: bytes) -> None:
    if not lik_hash(forventet, data):
        raise LagretSvarUgyldig("hashen stemmer ikke")


def vis_lagret(id_: str, datamappe: Path = DATA_MAPPE) -> Analyseresultat:
    """Det lagrede svaret for `id_` som `Analyseresultat` med `metadata.kilde = "lagret"`.

    Kaster `LagretSvarMangler`, `LagretSvarUgyldig` eller `Demodatafeil` (testdataene
    selv er ødelagt; gir `intern_feil` som i listen).
    """
    if id_ not in FORVENTEDE_IDER:
        raise LagretSvarMangler("ukjent testkombinasjon")
    try:
        mangler = les_mangler(datamappe)
    except Demodatafeil as feil:
        raise LagretSvarUgyldig("mangler.json er ugyldig") from feil
    # 404 for en manglende eller utilgjengelig fil (P1); en tillatt fil med ugyldig
    # innhold eller integritet gir 500 nedenfor. Testdataene leses først etter dette (P3).
    if id_ in mangler or not har_demofil(datamappe, id_):
        raise LagretSvarMangler("ingen demofil")

    demofil = _les_demofil(datamappe, id_)
    if demofil.testkombinasjon != id_:
        raise LagretSvarUgyldig("feil testkombinasjon i demofilen")
    if demofil.skjemaversjon != SKJEMAVERSJON or demofil.promptversjon != PROMPTVERSJON:
        raise LagretSvarUgyldig("versjonen stemmer ikke med koden")
    dato = _dato(demofil.tidspunkt)

    try:
        rasvar_bytes = demofil.rasvar_tekst.encode("utf-8", errors="strict")
    except UnicodeEncodeError as feil:
        raise LagretSvarUgyldig("råsvaret kan ikke kodes som UTF-8") from feil
    _kontroller_hash(demofil.sha256_rasvar, rasvar_bytes)
    kombinasjon = next(k for k in les_kombinasjoner(datamappe) if k.oppforing.id == id_)
    _kontroller_hash(demofil.sha256_cv, kombinasjon.cv_bytes)
    _kontroller_hash(demofil.sha256_annonse, kombinasjon.annonse_bytes)

    try:
        rasvar = Rasvar(
            rasvar_tekst=demofil.rasvar_tekst,
            stop_reason=demofil.stop_reason,
            modell=demofil.modell,
            promptversjon=demofil.promptversjon,
            skjemaversjon=demofil.skjemaversjon,
            innstillinger=dict(demofil.innstillinger),
            request_id=demofil.request_id,
            input_tokens=demofil.input_tokens,
            output_tokens=demofil.output_tokens,
        )
        metadata = Metadata(
            kilde="lagret",
            modell=demofil.modell,
            promptversjon=demofil.promptversjon,
            skjemaversjon=demofil.skjemaversjon,
            testkombinasjon=id_,
            kjoring=demofil.kjoring,
            dato=dato,
        )
        return behandle_rasvar(rasvar, trim(kombinasjon.cv), AnalysesvarMedUtkast, metadata)
    except (KIFeil, ValidationError, ValueError) as feil:
        # Et lagret råsvar som ikke består trinn 1 og 2, er en ugyldig demofil, ikke en
        # feil hos AI-tjenesten.
        raise LagretSvarUgyldig("råsvaret besto ikke behandlingen") from feil
