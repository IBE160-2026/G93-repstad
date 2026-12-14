"""Mekaniske beregninger etter PRD §8.1 (Story 4.1).

Regner **bare** på Syverts manuelle vurderinger i evalueringsskjemaet og på fasiten. Ingen
funksjon her gjør faglige vurderinger, kaller nett eller KI, eller leser råsvar. Reglene er
låst før evalueringen og endres ikke etter at resultatene er sett.

- SM-4 og SM-5 er andeler av de *funnede* annonsekravene. De rundes ikke av, og minst 4/5
  kreves. Er ingen krav funnet, er de *ikke vurderbare*, og kjøringen er ikke bestått.
- En kjøring er bestått når SM-1–SM-7 alle er oppfylt, en testkombinasjon når alle planlagte
  kjøringer er bestått, og evalueringen samlet når T1–T5 alle er bestått. T6 rapporteres
  separat og inngår ikke i samlet bestått.
- Resultater fra ulike evalueringer (`evaluering_id`) slås aldri sammen (AD-15).
- Den beste kjøringen velges aldri, og kjøringer slås ikke sammen (SM-C5).
"""

from dataclasses import dataclass
from fractions import Fraction

from formater import Evalueringsskjema, Grunnlag, kontroller_skjema_mot_fasit

TERSKEL = Fraction(4, 5)
GRUNNSETT = ("T1", "T2", "T3", "T4", "T5")
SPRAKSCENARIO = "T6"


@dataclass(frozen=True)
class Andel:
    """En andel som teller og nevner, uten forkorting og uten avrunding."""

    teller: int
    nevner: int

    def __post_init__(self):
        if self.nevner <= 0 or not 0 <= self.teller <= self.nevner:
            raise ValueError(f"ugyldig andel {self.teller}/{self.nevner}")

    @property
    def verdi(self) -> Fraction:
        return Fraction(self.teller, self.nevner)

    def vis(self) -> str:
        """«5/6». Prosenten er bare et tillegg til lesing, og brukes aldri i bestått.

        «≈» står bare når prosenten er avrundet: 4/5 vises som «4/5 (80 %)»."""
        prosent = self.verdi * 100
        if prosent.denominator == 1:
            return f"{self.teller}/{self.nevner} ({prosent.numerator} %)"
        return f"{self.teller}/{self.nevner} (≈ {float(prosent):.1f} %)".replace(".", ",")


def andel(teller: int, nevner: int) -> Andel | None:
    """`None` når nevneren er 0: andelen er da ikke vurderbar."""
    return None if nevner == 0 else Andel(teller, nevner)


def oppfylt(verdi: Andel | None) -> bool:
    """Minst 4/5 uten avrunding. En andel som ikke er vurderbar, er ikke oppfylt."""
    return verdi is not None and verdi.verdi >= TERSKEL


@dataclass(frozen=True)
class Kjoringsresultat:
    """Resultatet for én kjøring.

    Ved `utfall` ulik `ok` er ingenting vurdert: alle tellere og andeler er `None`
    («ikke vurdert»), ikke 0, og kjøringen er ikke bestått. `vurderbar` gjelder bare
    kjøringer med `ok`: den er usann når ingen fasitkrav ble funnet."""

    evaluering_id: str
    testkombinasjon: str
    kjoring: int
    utfall: str
    fasitkrav: int
    funnet: int | None
    ekstra: int | None
    duplikat: int | None
    oppdiktede_krav: int | None
    sm3: bool | None
    sm4: Andel | None
    sm4_validert: Andel | None
    sm5: Andel | None
    mangler_der_fasit_ikke_oppgitt: int | None
    oppdiktede_kvalifikasjoner: int | None
    ugyldige_kildehenvisninger: int | None
    fanget_av_appen: int | None
    gyldige_avvist_av_appen: int | None
    sm6: bool | None
    sm7: bool | None
    sm_c1: int | None
    sm_c2: Andel | None
    bestatt: bool

    @property
    def gjennomfort(self) -> bool:
        return self.utfall == "ok"

    @property
    def vurderbar(self) -> bool:
        """SM-4 og SM-5 kan bare beregnes når minst ett fasitkrav er funnet."""
        return self.gjennomfort and self.sm4 is not None


def beregn_kjoring(skjema: Evalueringsskjema, grunnlag: Grunnlag) -> Kjoringsresultat:
    """Resultatet for én kjøring. `grunnlag` er fasiten, kontrollert mot CV- og
    annonseteksten. Kaster `ValueError` når skjemaet ikke passer til fasiten."""
    feil = kontroller_skjema_mot_fasit(skjema, grunnlag)
    if feil:
        raise ValueError("; ".join(feil))
    fasitkrav = {k.id: k for k in grunnlag.fasit.krav}
    felles = {
        "evaluering_id": skjema.evaluering_id,
        "testkombinasjon": skjema.testkombinasjon,
        "kjoring": skjema.kjoring,
        "utfall": skjema.utfall,
        "fasitkrav": len(fasitkrav),
    }
    if skjema.utfall != "ok":
        # Ikke gjennomført eller ufullstendig svar: ikke bestått, ingenting vurdert (§8.1).
        tomme = {
            felt: None
            for felt in Kjoringsresultat.__dataclass_fields__
            if felt not in felles and felt != "bestatt"
        }
        return Kjoringsresultat(**felles, **tomme, bestatt=False)
    funnede = [k for k in skjema.krav if k.kobling == "funnet"]
    antall = {
        kobling: sum(k.kobling == kobling for k in skjema.krav)
        for kobling in ("ekstra", "duplikat", "oppdiktet")
    }
    alle_funnet = {k.fasit_id for k in funnede} == set(fasitkrav)
    sm3 = alle_funnet and antall["oppdiktet"] == 0
    sm4 = andel(sum(k.ki_status == fasitkrav[k.fasit_id].status for k in funnede), len(funnede))
    sm4_validert = andel(
        sum(k.ki_status_validert == fasitkrav[k.fasit_id].status for k in funnede), len(funnede)
    )
    sm5 = andel(sum(k.ki_kravtype == fasitkrav[k.fasit_id].kravtype for k in funnede), len(funnede))
    mangler = sum(
        k.ki_status == "mangler" and fasitkrav[k.fasit_id].status == "ikke_oppgitt" for k in funnede
    )
    oppdiktede = sum(p.oppdiktet for p in skjema.pastander)
    ugyldige = [h for h in skjema.kildehenvisninger if not h.gyldig]
    gyldige_avvist = sum(h.gyldig and h.fanget_av_appen for h in skjema.kildehenvisninger)
    # SM-6 er oppfylt når fasiten ikke har noen behov: da er det ingenting å oppfylle.
    sm6 = all(b.a and b.b and b.c for b in skjema.behov)
    utkast = skjema.soknadsutkast
    sm7 = utkast.bokmal and utkast.tittel_og_arbeidsgiver
    sm_c2 = andel(sum(k.ki_status == "dekket" for k in skjema.krav), len(skjema.krav))
    bestatt = (
        oppdiktede == 0  # SM-1
        and not ugyldige  # SM-2
        and sm3
        and oppfylt(sm4)
        and oppfylt(sm5)
        and sm6
        and sm7
    )
    return Kjoringsresultat(
        **felles,
        funnet=len(funnede),
        ekstra=antall["ekstra"],
        duplikat=antall["duplikat"],
        oppdiktede_krav=antall["oppdiktet"],
        sm3=sm3,
        sm4=sm4,
        sm4_validert=sm4_validert,
        sm5=sm5,
        mangler_der_fasit_ikke_oppgitt=mangler,
        oppdiktede_kvalifikasjoner=oppdiktede,
        ugyldige_kildehenvisninger=len(ugyldige),
        fanget_av_appen=sum(h.fanget_av_appen for h in ugyldige),
        gyldige_avvist_av_appen=gyldige_avvist,
        sm6=sm6,
        sm7=sm7,
        sm_c1=len(skjema.forslag_uten_behov),
        sm_c2=sm_c2,
        bestatt=bestatt,
    )


@dataclass(frozen=True)
class Testkombinasjonsresultat:
    """`evaluering_id` er `None` bare når ingen kjøring av testkombinasjonen finnes."""

    testkombinasjon: str
    evaluering_id: str | None
    planlagte: int
    gjennomforte: int
    bestatt: bool


def vurder_testkombinasjon(
    testkombinasjon: str, resultater: list[Kjoringsresultat], planlagte: int
) -> Testkombinasjonsresultat:
    """Bestått bare når hver planlagt kjøring (1–`planlagte`) finnes én gang og er bestått.

    En manglende kjøring regnes som ikke gjennomført og dermed ikke bestått (§8.1). Alle
    kjøringene må gjelde samme testkombinasjon og samme evaluering (AD-15)."""
    if planlagte not in (1, 3):
        raise ValueError("planlagt antall kjøringer er 3 eller 1 (NFR-13)")
    if testkombinasjon not in (*GRUNNSETT, SPRAKSCENARIO):
        raise ValueError(f"ukjent testkombinasjon {testkombinasjon}")
    if any(r.testkombinasjon != testkombinasjon for r in resultater):
        raise ValueError(f"resultatene gjelder ikke bare {testkombinasjon}")
    evalueringer = {r.evaluering_id for r in resultater}
    if len(evalueringer) > 1:
        raise ValueError(f"resultatene kommer fra flere evalueringer: {sorted(evalueringer)}")
    kjoringer = [r.kjoring for r in resultater]
    if len(kjoringer) != len(set(kjoringer)):
        raise ValueError("samme kjøring står mer enn én gang")
    if any(not 1 <= k <= planlagte for k in kjoringer):
        raise ValueError("en kjøring er utenfor det planlagte antallet")
    per_kjoring = {r.kjoring: r for r in resultater}
    return Testkombinasjonsresultat(
        testkombinasjon=testkombinasjon,
        evaluering_id=next(iter(evalueringer), None),
        planlagte=planlagte,
        gjennomforte=sum(r.gjennomfort for r in resultater),
        bestatt=all(k in per_kjoring and per_kjoring[k].bestatt for k in range(1, planlagte + 1)),
    )


@dataclass(frozen=True)
class Samlet:
    """`grunnsett_bestatt` gjelder T1–T5. `t6_bestatt` rapporteres separat og er `None`
    når T6 ikke er vurdert. En manglende T1–T5 gir derimot ikke bestått."""

    evaluering_id: str | None
    grunnsett_bestatt: bool
    t6_bestatt: bool | None


def samlet(resultater: list[Testkombinasjonsresultat]) -> Samlet:
    """Samlet bestått når T1–T5 alle er bestått. Alle testkombinasjonene må komme fra samme
    evaluering (AD-15), og hver testkombinasjon kan bare stå én gang."""
    navn = [r.testkombinasjon for r in resultater]
    ukjente = set(navn) - {*GRUNNSETT, SPRAKSCENARIO}
    if ukjente:
        raise ValueError(f"ukjente testkombinasjoner: {sorted(ukjente)}")
    if len(navn) != len(set(navn)):
        raise ValueError("samme testkombinasjon står mer enn én gang")
    evalueringer = {r.evaluering_id for r in resultater if r.evaluering_id is not None}
    if len(evalueringer) > 1:
        raise ValueError(
            f"testkombinasjonene kommer fra flere evalueringer: {sorted(evalueringer)}"
        )
    per_t = {r.testkombinasjon: r for r in resultater}
    t6 = per_t.get(SPRAKSCENARIO)
    return Samlet(
        evaluering_id=next(iter(evalueringer), None),
        grunnsett_bestatt=all(t in per_t and per_t[t].bestatt for t in GRUNNSETT),
        t6_bestatt=None if t6 is None else t6.bestatt,
    )
