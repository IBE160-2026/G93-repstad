"""Forsøksloggen for den formelle evalueringen (AD-15, AD-20, Story 4.3).

`eval/logg/forsok.jsonl` får bare nye linjer og redigeres aldri for hånd. Hver linje er en
`Loggpost` med `posttype` `plan`, `startforbruk`, `forsok` eller `stopp`. Ukjente verdier
skrives som `"ukjent"`, aldri som `null` eller `0`.

Hvert forsøk gir to `forsok`-poster: `fase: "startet"` før kallet, med kostnaden i
verste tilfelle, og `fase: "fullfort"` etter kallet. Stopper skriptet midt i et forsøk,
står bare startposten igjen. Ved gjenopptakelse regnes et slikt forsøk som brukt, med
kostnaden i verste tilfelle (konservativt), og det teller mot grensen på tre forsøk.
"""

import os
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, TypeAdapter

Ukjent = Literal["ukjent"]
Utfall = Literal[
    "ok",
    "ukjent",
    "for_kort",
    "for_lang",
    "ugyldig_foresporsel",
    "ugyldig_nokkel",
    "kvote",
    "tidsavbrudd",
    "nettverksfeil",
    "tjenestefeil",
    "ufullstendig_svar",
    "intern_feil",
]

MAKS_FORSOK = 3
NYE_FORSOK = frozenset({"kvote", "tidsavbrudd", "nettverksfeil", "tjenestefeil"})
STOPPER_EVALUERINGEN = frozenset({"ugyldig_nokkel", "intern_feil"})

_Tekst = Annotated[str, Field(min_length=1)]
_Sha = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
_Kr = Annotated[float, Field(ge=0, allow_inf_nan=False)]


class _Post(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, frozen=True)

    evaluering_id: Annotated[str, Field(pattern=r"^E[1-9][0-9]*$")]
    formell: Literal[True]
    tidspunkt: _Tekst


class Planpost(_Post):
    posttype: Literal["plan"]
    modell: _Tekst
    sdk_versjon: _Tekst
    promptversjon: _Tekst
    skjemaversjon: _Tekst
    innstillinger: dict[str, str | int | float | bool]
    planlagte_kjoringer: Literal[1, 3]
    begrunnelse_kjoringer: _Tekst
    testkombinasjoner: list[_Tekst]
    fasit_laas_sha256: _Sha
    begrunnelse_ny_evaluering: _Tekst


class Startforbrukpost(_Post):
    posttype: Literal["startforbruk"]
    startforbruk_kr: _Kr
    budsjettgrunnlag_kr: _Kr
    kilde: _Tekst


class Forsokpost(_Post):
    posttype: Literal["forsok"]
    fase: Literal["startet", "fullfort"]
    testkombinasjon: _Tekst
    kjoring: Annotated[int, Field(ge=1)]
    forsok: Annotated[int, Field(ge=1, le=MAKS_FORSOK)]
    utfall: Utfall
    stop_reason: _Tekst
    request_id: _Tekst
    input_tokens: Annotated[int, Field(ge=0)] | Ukjent
    output_tokens: Annotated[int, Field(ge=0)] | Ukjent
    kostnad_kr: _Kr
    kostnad_kilde: Literal["faktisk", "anslag_verste_tilfelle"]
    rasvar_tekst: str
    sha256_rasvar: _Sha | Ukjent
    sha256_cv: _Sha
    sha256_annonse: _Sha
    sm2_ugyldige: Annotated[int, Field(ge=0)] | Ukjent
    sm2_fanget: Annotated[int, Field(ge=0)] | Ukjent


class Stopppost(_Post):
    posttype: Literal["stopp"]
    grunn: Literal["budsjett", "ugyldig_nokkel", "intern_feil"]
    gjenstaende_kr: float
    ikke_gjennomfort: list[_Tekst]


Loggpost = Annotated[
    Planpost | Startforbrukpost | Forsokpost | Stopppost, Field(discriminator="posttype")
]
_LOGGPOST = TypeAdapter(Loggpost)


class Loggfeil(Exception):
    """Loggfila er ikke lesbar som en gyldig, fullstendig logg. Rettes aldri automatisk."""


class Forsokslogg:
    """Logg som bare får nye linjer. Hver linje lagres på disk før neste steg."""

    def __init__(self, sti: Path) -> None:
        self.sti = sti

    def les(self) -> list[Planpost | Startforbrukpost | Forsokpost | Stopppost]:
        if not self.sti.exists():
            return []
        data = self.sti.read_bytes()
        if not data:
            return []
        if b"\r" in data:
            raise Loggfeil(f"{self.sti} inneholder \\r")
        if not data.endswith(b"\n"):
            raise Loggfeil(f"{self.sti}: siste linje er ufullstendig")
        try:
            tekst = data.decode("utf-8")
        except UnicodeDecodeError:
            raise Loggfeil(f"{self.sti} er ikke gyldig UTF-8") from None
        poster = []
        for nr, linje in enumerate(tekst.split("\n")[:-1], start=1):
            try:
                poster.append(_LOGGPOST.validate_json(linje))
            except ValueError as feil:
                raise Loggfeil(f"{self.sti}, linje {nr}: ugyldig loggpost") from feil
        kontroller_sammenheng(poster)
        return poster

    def skriv(self, post: Planpost | Startforbrukpost | Forsokpost | Stopppost) -> None:
        linje = post.model_dump_json() + "\n"
        self.sti.parent.mkdir(parents=True, exist_ok=True)
        with open(self.sti, "a", encoding="utf-8", newline="\n") as fil:
            fil.write(linje)
            fil.flush()
            os.fsync(fil.fileno())


def kontroller_sammenheng(poster: list) -> None:
    """M3: loggen som helhet. Avvik gir `Loggfeil` (hard stopp), aldri en automatisk retting.

    - Planene er nummerert E1, E2, ... og hver annen post hører til den siste planen.
    - Én `startforbruk` per evaluering, før første forsøk; ingen poster etter `stopp`.
    - Forsøket er innenfor planen (testkombinasjon og kjøring).
    - Per kjøring er forsøksnumrene sammenhengende fra 1, `startet` kommer før
      `fullfort`, og det finnes høyst én `startet` og én `fullfort` per forsøk.
    """
    aktiv: Planpost | None = None
    antall_planer = 0
    med_start: set[str] = set()
    stoppet: set[str] = set()
    faser: dict[tuple, set[str]] = {}
    siste_nr: dict[tuple, int] = {}
    for nr, p in enumerate(poster, start=1):

        def feil(melding: str, nr: int = nr) -> Loggfeil:
            return Loggfeil(f"loggen, post {nr}: {melding}")

        if isinstance(p, Planpost):
            antall_planer += 1
            if p.evaluering_id != f"E{antall_planer}":
                raise feil("uventet evaluering_id for planen")
            aktiv = p
            continue
        if aktiv is None or p.evaluering_id != aktiv.evaluering_id:
            raise feil("posten hører ikke til den aktive planen")
        eid = p.evaluering_id
        if eid in stoppet:
            raise feil("post etter stopp")
        if isinstance(p, Startforbrukpost):
            if eid in med_start:
                raise feil("mer enn én startforbruk")
            med_start.add(eid)
        elif isinstance(p, Stopppost):
            stoppet.add(eid)
        else:
            if eid not in med_start:
                raise feil("forsøk før startforbruk")
            if (
                p.testkombinasjon not in aktiv.testkombinasjoner
                or p.kjoring > aktiv.planlagte_kjoringer
            ):
                raise feil("forsøket er utenfor planen")
            kjoring = (eid, p.testkombinasjon, p.kjoring)
            sett = faser.setdefault((*kjoring, p.forsok), set())
            if p.fase in sett:
                raise feil(f"dobbel {p.fase}-post for samme forsøk")
            if p.fase == "startet":
                if p.forsok != siste_nr.get(kjoring, 0) + 1:
                    raise feil("forsøksnumrene er ikke sammenhengende")
                siste_nr[kjoring] = p.forsok
            elif "startet" not in sett or p.forsok != siste_nr.get(kjoring):
                raise feil("fullfort uten tilhørende startet")
            sett.add(p.fase)


# Innlesing av loggen (brukes ved start, gjenopptakelse og i Story 4.5).


def aktiv_plan(poster: list) -> Planpost | None:
    """Den aktive evalueringen er den med den siste `plan`-posten (AD-15)."""
    planer = [p for p in poster if isinstance(p, Planpost)]
    return planer[-1] if planer else None


def planlagte_kjoringer(poster: list) -> int:
    """Planlagt antall kjøringer fra den aktive planen (D2), aldri angitt fritt."""
    plan = aktiv_plan(poster)
    if plan is None:
        raise Loggfeil("ingen plan i loggen")
    return plan.planlagte_kjoringer


def poster_for(poster: list, evaluering_id: str) -> list:
    return [p for p in poster if p.evaluering_id == evaluering_id]


def startforbruk(poster: list, evaluering_id: str) -> Startforbrukpost | None:
    funnet = [p for p in poster_for(poster, evaluering_id) if isinstance(p, Startforbrukpost)]
    return funnet[-1] if funnet else None


def stopp(poster: list, evaluering_id: str) -> Stopppost | None:
    funnet = [p for p in poster_for(poster, evaluering_id) if isinstance(p, Stopppost)]
    return funnet[-1] if funnet else None


def siste_per_forsok(poster: list, evaluering_id: str) -> dict[tuple[str, int, int], Forsokpost]:
    """Siste `forsok`-post per (testkombinasjon, kjøring, forsøk)."""
    siste: dict[tuple[str, int, int], Forsokpost] = {}
    for p in poster_for(poster, evaluering_id):
        if isinstance(p, Forsokpost):
            siste[(p.testkombinasjon, p.kjoring, p.forsok)] = p
    return siste


def registrerte_kostnader(poster: list, evaluering_id: str) -> list[float]:
    """Kostnaden per forsøk i evalueringen. Et avbrutt forsøk teller med verste tilfelle."""
    return [p.kostnad_kr for p in siste_per_forsok(poster, evaluering_id).values()]


def forsok_i_kjoring(
    poster: list, evaluering_id: str, testkombinasjon: str, kjoring: int
) -> list[Forsokpost]:
    """Forsøkene i én kjøring, i rekkefølge (siste post per forsøk)."""
    siste = siste_per_forsok(poster, evaluering_id)
    return [
        siste[(testkombinasjon, kjoring, n)]
        for n in sorted(f for (t, k, f) in siste if t == testkombinasjon and k == kjoring)
    ]


def kjoring_er_ferdig(forsok: list[Forsokpost]) -> bool:
    """Ferdig: tre forsøk er brukt, eller siste forsøk ga et utfall uten nytt forsøk.

    Et avbrutt forsøk (bare `startet`) gir nytt forsøk innenfor grensen.
    """
    if len(forsok) >= MAKS_FORSOK:
        return True
    if not forsok:
        return False
    siste = forsok[-1]
    if siste.fase == "startet":
        return False
    return siste.utfall not in NYE_FORSOK


def budsjettgulv(poster: list) -> float:
    """Laveste budsjettgrunnlag en ny evaluering kan ha: det loggen allerede viser.

    For hver tidligere evaluering: budsjettgrunnlaget pluss kostnadene registrert i den.
    Sikrer at budsjettet aldri nullstilles, selv om konsollen viser et for lavt tall.
    """
    gulv = 0.0
    for plan in (p for p in poster if isinstance(p, Planpost)):
        start = startforbruk(poster, plan.evaluering_id)
        grunnlag = start.budsjettgrunnlag_kr if start else 0.0
        gulv = max(gulv, grunnlag + sum(registrerte_kostnader(poster, plan.evaluering_id)))
    return gulv


def neste_evaluering_id(poster: list) -> str:
    return f"E{sum(isinstance(p, Planpost) for p in poster) + 1}"
