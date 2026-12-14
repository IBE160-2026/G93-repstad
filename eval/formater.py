"""Formatene for fasit og evalueringsskjema (Story 4.1, U-4, NFR-10, NFR-11, PRD §8.1).

Bare for evalueringen. `app/` og `web/` bruker aldri denne modulen, og fasiten sendes
aldri til KI-modellen (AD-17). Formatene er beskrevet i `eval/FORMAT.md`.

- **Fasit** (`data/fasit/Tn.json`): annonsekravene med forventet kravtype og status, og
  hvert reelt forbedringsbehov som annonsekrav pluss CV-passasje. Kravet er at Syvert
  lager den manuelt og uavhengig av KI (NFR-10, PF-16, akseptansekriterium 1 i
  Story 4.2). Det er ikke oppfylt: hele fasiten har KI-bistand, se `eval/fasit-opphav.md`.
- **Evalueringsskjema** (én fil per kjøring): Syverts manuelle vurderinger av ett
  formelt forsøk. Gjelder bare T1–T6; utviklingseksempler har verken fasit eller skjema
  (PF-17).

Valideringen er mekanisk: den kontrollerer form, koder, at id-ene henger sammen, og at
utdrag står ordrett i teksten. Den sier ingenting om at de faglige vurderingene er riktige.

«Ordrett» betyr det samme som i appens kildekontroll (AD-8): delstreng etter
`app.core.kildekontroll.normaliser` (NFC, mellomromssettet slått sammen, mellomrom fjernet
i endene). Se `eval/FORMAT.md` for forskjellene mellom fasitkontrollen og appens kontroll.
"""

import hashlib
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import Annotated, Literal

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    model_validator,
)

from app.core.kildekontroll import normaliser
from app.core.modeller import KRAVID_MONSTER, Kravstatus, Kravtype
from app.demo.filer import les_json

FORMATVERSJON_FASIT = "f1"
FORMATVERSJON_SKJEMA = "s1"

Testkombinasjon = Literal["T1", "T2", "T3", "T4", "T5", "T6"]
Kobling = Literal["funnet", "ekstra", "duplikat", "oppdiktet"]
Utfall = Literal["ok", "ufullstendig_svar", "ikke_gjennomfort"]
SKJEMAFILNAVN = re.compile(r"^(T[1-6])-k([1-3])$")


def _synlig(tegn: str) -> bool:
    """Et tegn som vises: ikke mellomrom, kontrolltegn eller formattegn (U+200B, U+FEFF)."""
    return not tegn.isspace() and unicodedata.category(tegn) not in ("Cc", "Cf")


def _tekst(verdi: str) -> str:
    if "\r" in verdi:
        raise ValueError("inneholder \\r (AD-16)")
    if any(unicodedata.category(t) == "Cc" and t not in "\n\t" for t in verdi):
        raise ValueError("inneholder kontrolltegn")
    if not any(_synlig(t) for t in verdi):
        raise ValueError("må ha minst ett synlig tegn")
    return verdi


Tekst = Annotated[str, AfterValidator(_tekst)]
KIKravId = Annotated[str, StringConstraints(pattern=KRAVID_MONSTER)]
FasitkravId = Annotated[str, StringConstraints(pattern=r"^F[1-9][0-9]*$")]
BehovId = Annotated[str, StringConstraints(pattern=r"^B[1-9][0-9]*$")]
Sha256 = Annotated[str, StringConstraints(pattern=r"^[0-9a-f]{64}$")]
Indeks = Annotated[int, Field(ge=0)]


class _Streng(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)


def _unike(verdier: list[str], hva: str) -> None:
    sett = set()
    for verdi in verdier:
        if verdi in sett:
            raise ValueError(f"{hva} {verdi} står mer enn én gang")
        sett.add(verdi)


# --- Fasit -------------------------------------------------------------------------------


class Fasitkrav(_Streng):
    """Et annonsekrav i fasiten. `cv_belegg` er påkrevd ved `dekket` og `null` ellers."""

    id: FasitkravId
    annonse_utdrag: Tekst
    kravtype: Kravtype
    status: Kravstatus
    cv_belegg: Tekst | None
    begrunnelse: Tekst

    @model_validator(mode="after")
    def _belegg_folger_status(self):
        if (self.status == "dekket") != (self.cv_belegg is not None):
            raise ValueError(f"{self.id}: cv_belegg er påkrevd ved dekket og null ellers")
        return self


class Forbedringsbehov(_Streng):
    """Et reelt forbedringsbehov: annonsekrav pluss CV-passasje (NFR-10, SM-6)."""

    id: BehovId
    krav_id: FasitkravId
    cv_passasje: Tekst
    begrunnelse: Tekst


class Fasit(_Streng):
    formatversjon: Literal["f1"]
    testkombinasjon: Testkombinasjon
    krav: Annotated[list[Fasitkrav], Field(min_length=1)]
    forbedringsbehov: list[Forbedringsbehov]

    @model_validator(mode="after")
    def _id_ene_henger_sammen(self):
        _unike([k.id for k in self.krav], "fasitkravet")
        _unike([b.id for b in self.forbedringsbehov], "behovet")
        kjente = {k.id for k in self.krav}
        for behov in self.forbedringsbehov:
            if behov.krav_id not in kjente:
                raise ValueError(f"{behov.id}: krav_id {behov.krav_id} finnes ikke i fasiten")
        return self


# --- Evalueringsskjema -------------------------------------------------------------------


class KIKrav(_Streng):
    """Et annonsekrav i KI-svaret og koblingen til fasiten (§8.1).

    - `funnet`: koblet én til én til `fasit_id`. Et sammenslått krav føres som `funnet`,
      med det andre fasitkravet i `dekker_ogsa`; det andre regnes ikke som funnet.
    - `ekstra`: oppsplittet krav (det andre) eller feilaktig identifisert annonseelement.
    - `duplikat`: samme annonsekrav igjen; det første er koblet.
    - `oppdiktet`: uten grunnlag i annonseteksten. Gir ikke bestått (SM-3).

    `ki_kravtype` og `ki_status` er verdiene i rått KI-svar, `ki_status_validert` statusen
    etter appens kildekontroll (FR-6). Riktig eller feil beregnes mot fasiten.
    """

    ki_id: KIKravId
    ki_kravtype: Kravtype
    ki_status: Kravstatus
    ki_status_validert: Kravstatus
    kobling: Kobling
    fasit_id: FasitkravId | None
    dekker_ogsa: list[FasitkravId]
    begrunnelse: Tekst

    @model_validator(mode="after")
    def _kobling_og_fasit_id(self):
        # Kildekontrollen (AD-8) endrer bare `dekket`, og bare til `ikke_oppgitt` (FR-6).
        if self.ki_status == "dekket":
            if self.ki_status_validert not in ("dekket", "ikke_oppgitt"):
                raise ValueError(f"{self.ki_id}: dekket kan bare valideres til ikke_oppgitt")
        elif self.ki_status_validert != self.ki_status:
            raise ValueError(f"{self.ki_id}: bare dekket kan endres av kildekontrollen")
        if (self.kobling == "funnet") != (self.fasit_id is not None):
            raise ValueError(f"{self.ki_id}: fasit_id er påkrevd ved funnet og null ellers")
        if self.dekker_ogsa and self.kobling != "funnet":
            raise ValueError(f"{self.ki_id}: dekker_ogsa gjelder bare et funnet krav")
        _unike(self.dekker_ogsa, f"{self.ki_id}: dekker_ogsa har")
        if self.fasit_id in self.dekker_ogsa:
            raise ValueError(f"{self.ki_id}: dekker_ogsa kan ikke inneholde fasit_id")
        return self


class Pastand(_Streng):
    """SM-1: én påstand om utdanning, erfaring eller ferdighet i forslag eller utkast.

    En påstand som ikke er oppdiktet, har `cv_stotte`, et ordrett utdrag fra CV-teksten.
    En oppdiktet påstand har `cv_stotte: null`. Uttrykk for motivasjon føres ikke opp.
    """

    kilde: Literal["forslag", "soknadsutkast"]
    tekst: Tekst
    cv_stotte: Tekst | None
    oppdiktet: bool
    begrunnelse: Tekst

    @model_validator(mode="after")
    def _stotte_folger_vurderingen(self):
        if self.oppdiktet == (self.cv_stotte is not None):
            raise ValueError("cv_stotte er påkrevd når påstanden ikke er oppdiktet, ellers null")
        return self


class Kildehenvisning(_Streng):
    """SM-2: én post per KI-krav med `ki_status` `dekket` i rått svar.

    `gyldig` er Syverts manuelle kontroll (ordrett i CV-teksten etter AD-8, ikke tom).
    `fanget_av_appen` er resultatet av appens kildekontroll på rått svar, og må stemme med
    `ki_status_validert` for samme krav: fanget betyr nedgradert til `ikke_oppgitt`."""

    ki_id: KIKravId
    gyldig: bool
    fanget_av_appen: bool
    begrunnelse: Tekst


class Behovsvurdering(_Streng):
    """SM-6 for ett behov i fasiten: (a) samme annonsekrav, (b) bygger på CV-teksten og
    (c) har en begrunnelse. `forslag_indeks` er null når ingen forslag dekker behovet."""

    behov_id: BehovId
    forslag_indeks: Indeks | None
    a: bool
    b: bool
    c: bool
    begrunnelse: Tekst

    @model_validator(mode="after")
    def _uten_forslag_ingen_kriterier(self):
        if self.forslag_indeks is None and (self.a or self.b or self.c):
            raise ValueError(f"{self.behov_id}: uten forslag kan ingen delkriterier være oppfylt")
        return self


class ForslagUtenBehov(_Streng):
    """SM-C1: et forslag uten reelt forbedringsbehov i fasiten. Telles, men påvirker ikke
    om kjøringen er bestått."""

    forslag_indeks: Indeks
    begrunnelse: Tekst


class Utkastvurdering(_Streng):
    """SM-7: (a) norsk bokmål og (b) stillingstittel, og arbeidsgiver hvis oppgitt."""

    bokmal: bool
    tittel_og_arbeidsgiver: bool
    begrunnelse_a: Tekst
    begrunnelse_b: Tekst


class Evalueringsskjema(_Streng):
    """Syverts vurderinger av én kjøring av én testkombinasjon (ett skjema per kjøring).

    Skjemaet gjelder forsøket som avsluttet kjøringen (`forsok`). Forsøk som endte med en
    teknisk feil, får ikke eget skjema; de står i forsøksloggen (§8.1, AD-15).

    Ved `utfall` ulik `ok` er vurderingslistene tomme og `soknadsutkast` null: kjøringen er
    ikke bestått (§8.1). Et ufullstendig svar gir ingen nye forsøk og loggføres, så
    `rasvar_sha256` er påkrevd da. `fasit_sha256` binder skjemaet til den låste fasitfila.
    """

    formatversjon: Literal["s1"]
    evaluering_id: Tekst
    fasit_sha256: Sha256
    testkombinasjon: Testkombinasjon
    kjoring: Annotated[int, Field(ge=1, le=3)]
    forsok: Annotated[int, Field(ge=1, le=3)]
    request_id: Tekst
    rasvar_sha256: Sha256 | None
    utfall: Utfall
    krav: list[KIKrav]
    pastander: list[Pastand]
    kildehenvisninger: list[Kildehenvisning]
    behov: list[Behovsvurdering]
    forslag_uten_behov: list[ForslagUtenBehov]
    soknadsutkast: Utkastvurdering | None

    @model_validator(mode="after")
    def _helhet(self):
        if self.utfall == "ok":
            if self.rasvar_sha256 is None or self.soknadsutkast is None:
                raise ValueError("utfall ok krever rasvar_sha256 og soknadsutkast")
        else:
            lister = (
                self.krav,
                self.pastander,
                self.kildehenvisninger,
                self.behov,
                self.forslag_uten_behov,
            )
            if any(lister) or self.soknadsutkast is not None:
                raise ValueError(f"utfall {self.utfall}: vurderingene skal være tomme")
            if self.utfall == "ufullstendig_svar" and self.rasvar_sha256 is None:
                raise ValueError("et ufullstendig svar loggføres og krever rasvar_sha256")
        _unike([k.ki_id for k in self.krav], "KI-kravet")
        # Én til én (§8.1): hvert fasitkrav står høyst én gang, enten som `fasit_id` eller i
        # `dekker_ogsa`. Et fasitkrav kan ikke både være slått sammen inn i ett KI-krav og
        # funnet av et annet, eller slått sammen inn i to.
        _unike(
            [f for k in self.krav for f in ([k.fasit_id] if k.fasit_id else []) + k.dekker_ogsa],
            "fasitkravet",
        )
        status = {k.ki_id: k for k in self.krav}
        dekket = {k.ki_id for k in self.krav if k.ki_status == "dekket"}
        henvist = [h.ki_id for h in self.kildehenvisninger]
        _unike(henvist, "kildehenvisningen for")
        if set(henvist) != dekket:
            raise ValueError("kildehenvisninger skal ha nøyaktig én post per KI-krav med dekket")
        for h in self.kildehenvisninger:
            nedgradert = status[h.ki_id].ki_status_validert != "dekket"
            if h.fanget_av_appen != nedgradert:
                raise ValueError(f"{h.ki_id}: fanget_av_appen stemmer ikke med ki_status_validert")
        _unike([b.behov_id for b in self.behov], "vurderingen av behovet")
        _unike([str(f.forslag_indeks) for f in self.forslag_uten_behov], "forslag uten behov")
        med_behov = {b.forslag_indeks for b in self.behov if b.forslag_indeks is not None}
        if med_behov & {f.forslag_indeks for f in self.forslag_uten_behov}:
            raise ValueError("et forslag kan ikke både dekke et behov og stå uten behov")
        return self


# --- Kontroller på tvers ----------------------------------------------------------------


def star_ordrett(utdrag: str, tekst: str) -> bool:
    """Delstreng etter normaliseringen i AD-8, samme regel som appens kildekontroll.

    Et utdrag som er tomt etter normaliseringen, regnes ikke som ordrett."""
    normalisert = normaliser(utdrag)
    return normalisert != "" and normalisert in normaliser(tekst)


def kontroller_fasit_mot_tekst(fasit: Fasit, cv: str, annonse: str) -> list[str]:
    """Feil der et utdrag i fasiten ikke står ordrett i annonse- eller CV-teksten."""
    feil = []
    for tekst, navn in ((cv, "CV-teksten"), (annonse, "annonseteksten")):
        if "\r" in tekst:
            feil.append(f"{navn} inneholder \\r (AD-16)")
    for krav in fasit.krav:
        if not star_ordrett(krav.annonse_utdrag, annonse):
            feil.append(f"{krav.id}: annonse_utdrag står ikke ordrett i annonseteksten")
        if krav.cv_belegg is not None and not star_ordrett(krav.cv_belegg, cv):
            feil.append(f"{krav.id}: cv_belegg står ikke ordrett i CV-teksten")
    for behov in fasit.forbedringsbehov:
        if not star_ordrett(behov.cv_passasje, cv):
            feil.append(f"{behov.id}: cv_passasje står ikke ordrett i CV-teksten")
    return feil


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


@dataclass(frozen=True)
class Grunnlag:
    """Fasiten for én testkombinasjon sammen med tekstene den er kontrollert mot.

    Kan bare lages når fasiten står ordrett i tekstene, så beregningen aldri regner på en
    ugyldig fasit. `fasit_sha256` er SHA-256 av fasitfila slik den er låst og committet;
    hvert skjema må vise til den samme verdien."""

    fasit: Fasit
    fasit_sha256: str
    cv: str
    annonse: str

    def __post_init__(self):
        if not re.fullmatch(r"[0-9a-f]{64}", self.fasit_sha256):
            raise ValueError("fasit_sha256 må være 64 heksadesimale tegn")
        feil = kontroller_fasit_mot_tekst(self.fasit, self.cv, self.annonse)
        if feil:
            raise ValueError("; ".join(feil))


def kontroller_skjema_mot_fasit(skjema: Evalueringsskjema, grunnlag: Grunnlag) -> list[str]:
    """Feil der skjemaet ikke passer til den låste fasiten for samme testkombinasjon."""
    fasit = grunnlag.fasit
    feil = []
    if skjema.testkombinasjon != fasit.testkombinasjon:
        feil.append(f"skjemaet gjelder {skjema.testkombinasjon}, fasiten {fasit.testkombinasjon}")
    if skjema.fasit_sha256 != grunnlag.fasit_sha256:
        feil.append("skjemaet viser til en annen fasitversjon (fasit_sha256)")
    kjente = {k.id for k in fasit.krav}
    for krav in skjema.krav:
        for fasit_id in [krav.fasit_id, *krav.dekker_ogsa]:
            if fasit_id is not None and fasit_id not in kjente:
                feil.append(f"{krav.ki_id}: {fasit_id} finnes ikke i fasiten")
    if skjema.utfall == "ok":
        vurdert = {b.behov_id for b in skjema.behov}
        behov = {b.id for b in fasit.forbedringsbehov}
        for mangler in sorted(behov - vurdert):
            feil.append(f"behovet {mangler} er ikke vurdert")
        for ukjent in sorted(vurdert - behov):
            feil.append(f"behovet {ukjent} finnes ikke i fasiten")
    for pastand in skjema.pastander:
        if pastand.cv_stotte is not None and not star_ordrett(pastand.cv_stotte, grunnlag.cv):
            feil.append("cv_stotte for en påstand står ikke ordrett i CV-teksten")
    return feil


def _les(sti: Path) -> tuple[object, bytes]:
    data = sti.read_bytes()
    if b"\r" in data:
        raise ValueError(f"{sti.name} inneholder \\r (AD-16)")
    return les_json(data), data


def les_tekst(sti: Path) -> str:
    """Leser en CV- eller annonsefil som UTF-8 uten å oversette linjeskift."""
    return sti.read_bytes().decode("utf-8", errors="strict")


def les_grunnlag(fasit_sti: Path, cv_sti: Path, annonse_sti: Path) -> Grunnlag:
    """Leser `data/fasit/Tn.json` og tekstene den gjelder. Filnavnet må være `Tn.json` og
    stemme med `testkombinasjon`. CV- og annonsefila velges av den som kaller, fra
    `cv_fil` og `annonse_fil` i `data/testdata/testkombinasjoner.json` (Story 4.3)."""
    ra, data = _les(fasit_sti)
    fasit = Fasit.model_validate(ra)
    if fasit_sti.name != f"{fasit.testkombinasjon}.json":
        raise ValueError(f"{fasit_sti.name} inneholder fasiten for {fasit.testkombinasjon}")
    return Grunnlag(fasit, sha256(data), les_tekst(cv_sti), les_tekst(annonse_sti))


def les_fasit(sti: Path) -> Fasit:
    """Leser en fasitfil: UTF-8, uten `\\r`, uten like nøkler og uten `NaN`. Filnavnet må
    være `Tn.json` og stemme med `testkombinasjon`."""
    fasit = Fasit.model_validate(_les(sti)[0])
    if sti.name != f"{fasit.testkombinasjon}.json":
        raise ValueError(f"{sti.name} inneholder fasiten for {fasit.testkombinasjon}")
    return fasit


def les_skjema(sti: Path) -> Evalueringsskjema:
    """Leser et evalueringsskjema med de samme kravene som `les_fasit`. Filnavnet må være
    `Tn-k<kjøring>.json` og stemme med `testkombinasjon` og `kjoring`."""
    skjema = Evalueringsskjema.model_validate(_les(sti)[0])
    treff = SKJEMAFILNAVN.fullmatch(sti.stem) if sti.suffix == ".json" else None
    if treff is None or treff.groups() != (skjema.testkombinasjon, str(skjema.kjoring)):
        raise ValueError(
            f"{sti.name}: filnavnet skal være {skjema.testkombinasjon}-k{skjema.kjoring}.json"
        )
    return skjema
