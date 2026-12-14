"""Formell evaluering av T1–T6 (AD-15, §8.1, NFR-8, NFR-13, SM-2, Story 4.3).

Kjøres fra prosjektroten (D1):

    uv run --offline python eval/kjor_evaluering.py --ekte-kall \\
        --startforbruk <kr fra konsollen> --planlagte-kjoringer 1 \\
        --begrunnelse-kjoringer tid

Uten argumenter for plan og startforbruk gjenopptas den aktive evalueringen. Planen kan
ikke endres. En ny evaluering krever `--ny-evaluering "<begrunnelse>"`, Syverts
godkjenning og en begrunnelse i memlog (AD-15); budsjettet nullstilles aldri.

Ekte KI-kall gjøres bare fra `main()` med `--ekte-kall` (PF-7). `kjor()` tar porten
som argument og testes med falsk port. Skriptet leser aldri fasitinnhold: fasitfilene
leses bare som bytes for hashing i låsekontrollen (R4). Porten får bare CV- og
annonseteksten fra `testkombinasjoner.json`, aldri tittel, beskrivelse eller
`sprakscenario`.
"""

import argparse
import asyncio
import fcntl
import hashlib
import json
import os
import sys
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import UTC, date, datetime
from importlib import metadata
from pathlib import Path

EVAL = Path(__file__).resolve().parent
ROT = EVAL.parent
for _sti in (str(EVAL), str(ROT)):
    if _sti not in sys.path:
        sys.path.insert(0, _sti)

import budsjett  # noqa: E402
import forsokslogg as fl  # noqa: E402
import laaskontroll  # noqa: E402

from app.core.feil import KIFeil  # noqa: E402
from app.core.kildekontroll import er_bekreftet  # noqa: E402
from app.core.kontrakt import Metadata, Rasvar  # noqa: E402
from app.core.modeller import SKJEMAVERSJON, AnalysesvarMedUtkast  # noqa: E402
from app.core.pipeline import behandle_rasvar  # noqa: E402
from app.ki import prompts  # noqa: E402
from app.ki.anthropic_kilde import FRIST_S, leverandorskjema  # noqa: E402

LOGGFIL = "eval/logg/forsok.jsonl"
UTVIKLINGSLOGG = "eval/logg/utvikling.jsonl"
INNSTILLINGER = {
    "max_tokens": prompts.MAX_TOKENS,
    "thinking": prompts.THINKING["type"],
    "frist_s": FRIST_S,
}


class Evalueringsfeil(Exception):
    """Evalueringen kan ikke starte eller fortsette. Ingen post er skrevet for feilen."""


@dataclass(frozen=True)
class Testkombinasjon:
    id: str
    cv_fil: str
    annonse_fil: str


@dataclass(frozen=True)
class Kjoring:
    tk: Testkombinasjon
    nr: int

    @property
    def navn(self) -> str:
        return f"{self.tk.id}/{self.nr}"


def _na() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def les_testkombinasjoner(rot: Path) -> list[Testkombinasjon]:
    """Bare `id`, `cv_fil` og `annonse_fil` brukes (R4)."""
    rader = json.loads((rot / "data" / "testdata" / "testkombinasjoner.json").read_bytes())
    return [Testkombinasjon(r["id"], r["cv_fil"], r["annonse_fil"]) for r in rader]


def les_tekst(rot: Path, filnavn: str, mappe: str = "testdata") -> tuple[str, str]:
    """Teksten uendret (UTF-8, ingen linjeskiftoversettelse) og SHA-256 av bytene."""
    data = (rot / "data" / mappe / filnavn).read_bytes()
    return data.decode("utf-8", errors="strict"), _sha(data)


def verste_tilfelle_kr(cv: str, annonse: str) -> float:
    """Anslag (ikke garantert øvre grense) for hele forespørselen pluss `max_tokens`."""
    deler = (
        prompts.SYSTEMPROMPT,
        prompts.analyseprompt(cv, annonse, True),
        json.dumps(leverandorskjema(AnalysesvarMedUtkast), ensure_ascii=False),
    )
    return budsjett.verste_tilfelle_kr(budsjett.anslag_input_tokens(*deler), prompts.MAX_TOKENS)


def sdk_versjon() -> str:
    try:
        return metadata.version("anthropic")
    except metadata.PackageNotFoundError:
        return "ukjent"


def _ugyldige_kildehenvisninger(rasvar: Rasvar, cv: str) -> int:
    """SM-2: `dekket` uten bekreftet kildehenvisning i råsvaret (samme kontroll som appen)."""
    svar = AnalysesvarMedUtkast.model_validate_json(rasvar.rasvar_tekst)
    return sum(k.status == "dekket" and not er_bekreftet(k.kildehenvisning, cv) for k in svar.krav)


async def _ett_forsok(port, cv: str, annonse: str, kjoring: Kjoring) -> dict:
    """Ett kall gjennom porten og `behandle_rasvar`. Gir feltene som avhenger av svaret."""
    rasvar = None
    sm2: tuple[int | str, int | str] = ("ukjent", "ukjent")
    try:
        rasvar = await port.analyser(cv, annonse, True)
        if not isinstance(rasvar, Rasvar):
            rasvar = None
            raise KIFeil("intern_feil")
        resultat = behandle_rasvar(
            rasvar,
            cv,
            AnalysesvarMedUtkast,
            Metadata(
                kilde="ki",
                modell=rasvar.modell,
                promptversjon=rasvar.promptversjon,
                skjemaversjon=rasvar.skjemaversjon,
                testkombinasjon=kjoring.tk.id,
                kjoring=kjoring.nr,
                dato=date.today().isoformat(),
            ),
        )
        utfall = "ok"
        sm2 = (_ugyldige_kildehenvisninger(rasvar, cv), resultat.antall_nedgradert)
    except KIFeil as feil:
        utfall = feil.type
    except Exception:
        utfall = "intern_feil"
    if utfall not in fl.Utfall.__args__:
        utfall = "intern_feil"
    return {"utfall": utfall, "rasvar": rasvar, "sm2": sm2}


@dataclass
class Sammendrag:
    evaluering_id: str
    nye_forsok: int = 0
    stopp: str | None = None


async def kjor(
    port,
    rot: Path = ROT,
    *,
    startforbruk: float | None = None,
    planlagte: int | None = None,
    begrunnelse_kjoringer: str | None = None,
    ny_evaluering: str | None = None,
) -> Sammendrag:
    """Starter eller gjenopptar den formelle evalueringen med `port` (AD-15)."""
    feil = laaskontroll.kontroller_laas(rot)
    if feil:
        raise Evalueringsfeil("Låsekontrollen feilet: " + "; ".join(feil))
    with eneste_kjoring(rot):
        return await _kjor(port, rot, startforbruk, planlagte, begrunnelse_kjoringer, ny_evaluering)


@contextmanager
def eneste_kjoring(rot: Path):
    """Bare én kjøring om gangen, formell eller utvikling (Story 4.3–4.4).

    En eksklusiv flock på `eval/` hindrer at to samtidige kjøringer leser loggene og sammen
    går forbi budsjettet eller forsøksgrensen. Låsen slippes automatisk hvis prosessen
    stopper. Ingen fil opprettes. `fcntl` finnes bare på Unix: evalueringsskriptene krever
    foreløpig macOS eller Linux, og Windows støttes ikke.
    """
    mappe = os.open(rot / "eval", os.O_RDONLY)
    try:
        try:
            fcntl.flock(mappe, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise Evalueringsfeil("En annen evaluering kjører allerede.") from None
        yield
    finally:
        os.close(mappe)


async def _kjor(
    port,
    rot: Path,
    startforbruk: float | None,
    planlagte: int | None,
    begrunnelse_kjoringer: str | None,
    ny_evaluering: str | None,
) -> Sammendrag:
    logg = fl.Forsokslogg(rot / LOGGFIL)
    poster = logg.les()
    plan = fl.aktiv_plan(poster)
    laas_sha = laaskontroll.laas_sha256(rot)
    testkombinasjoner = les_testkombinasjoner(rot)

    def skriv(post) -> None:
        logg.skriv(post)
        poster.append(post)

    felles = {"formell": True}

    if plan is not None and ny_evaluering is None:
        if startforbruk is not None or planlagte is not None or begrunnelse_kjoringer is not None:
            raise Evalueringsfeil(
                f"Planen for {plan.evaluering_id} kan ikke endres. Gjenoppta uten plan- og "
                "startforbruksargumenter, eller start en ny evaluering med --ny-evaluering."
            )
        eid = plan.evaluering_id
        if fl.stopp(poster, eid) is not None:
            raise Evalueringsfeil(f"{eid} er stoppet og kan ikke fortsette.")
        # M1: et forsøk som skulle stoppe evalueringen, men der stopp-posten mangler
        # (krasj mellom de to postene). Stopp-posten skrives før noe nytt kall.
        manglende_stopp = next(
            (
                p
                for p in fl.siste_per_forsok(poster, eid).values()
                if p.fase == "fullfort" and p.utfall in fl.STOPPER_EVALUERINGEN
            ),
            None,
        )
        start = fl.startforbruk(poster, eid)
        if start is None:
            raise Evalueringsfeil(f"{eid} mangler startforbruk; start en ny evaluering.")
        gjeldende = (prompts.MODELL, prompts.PROMPTVERSJON, SKJEMAVERSJON, INNSTILLINGER)
        if (plan.modell, plan.promptversjon, plan.skjemaversjon, plan.innstillinger) != gjeldende:
            raise Evalueringsfeil(
                f"Modell, prompt, skjema eller innstillinger er endret etter {eid}."
            )
        if plan.fasit_laas_sha256 != laas_sha:
            raise Evalueringsfeil(f"Låsefila er endret etter planen for {eid}.")
        if plan.testkombinasjoner != [t.id for t in testkombinasjoner]:
            raise Evalueringsfeil(f"Testkombinasjonene er endret etter planen for {eid}.")
        grunnlag = start.budsjettgrunnlag_kr
    else:
        if ny_evaluering is not None and plan is None:
            raise Evalueringsfeil("--ny-evaluering brukes bare når loggen har en evaluering.")
        if ny_evaluering is not None and not ny_evaluering.strip():
            raise Evalueringsfeil("--ny-evaluering krever en begrunnelse.")
        if planlagte not in (1, 3):
            raise Evalueringsfeil("Planlagt antall kjøringer må være 1 eller 3 (NFR-13).")
        if not begrunnelse_kjoringer or not begrunnelse_kjoringer.strip():
            raise Evalueringsfeil("Begrunnelse for antall kjøringer mangler.")
        if startforbruk is None:
            raise Evalueringsfeil("startforbruk fra Anthropics konsoll mangler.")
        try:
            oppgitt = budsjett.gyldig_startforbruk(startforbruk)
        except ValueError as feil_:
            raise Evalueringsfeil(str(feil_)) from None
        # Kumulativt budsjett: det høyeste (aldri summen) av konsollens tall og det loggene
        # viser, også utviklingsloggen (Story 4.4). Ingen dobbelttelling, ingen tapte kostnader.
        utvikling = fl.Forsokslogg(rot / UTVIKLINGSLOGG, formell=False).les()
        grunnlag = max(oppgitt, fl.budsjettgulv(poster), fl.budsjettgulv(utvikling))
        manglende_stopp = None
        eid = fl.neste_evaluering_id(poster)
        skriv(
            fl.Planpost(
                posttype="plan",
                evaluering_id=eid,
                tidspunkt=_na(),
                modell=prompts.MODELL,
                sdk_versjon=sdk_versjon(),
                promptversjon=prompts.PROMPTVERSJON,
                skjemaversjon=SKJEMAVERSJON,
                innstillinger=INNSTILLINGER,
                planlagte_kjoringer=planlagte,
                begrunnelse_kjoringer=begrunnelse_kjoringer,
                testkombinasjoner=[t.id for t in testkombinasjoner],
                fasit_laas_sha256=laas_sha,
                begrunnelse_ny_evaluering=ny_evaluering or "første evaluering i loggen",
                **felles,
            )
        )
        skriv(
            fl.Startforbrukpost(
                posttype="startforbruk",
                evaluering_id=eid,
                tidspunkt=_na(),
                startforbruk_kr=oppgitt,
                budsjettgrunnlag_kr=grunnlag,
                kilde="Anthropics konsoll, oppgitt av Syvert",
                **felles,
            )
        )

    sammendrag = Sammendrag(eid)
    antall = fl.planlagte_kjoringer(poster)
    kjoringer = [Kjoring(tk, nr) for tk in testkombinasjoner for nr in range(1, antall + 1)]

    def gjenstar(fra: int) -> list[str]:
        return [
            k.navn
            for k in kjoringer[fra:]
            if not fl.kjoring_er_ferdig(fl.forsok_i_kjoring(poster, eid, k.tk.id, k.nr))
        ]

    if manglende_stopp is not None:
        navn = f"{manglende_stopp.testkombinasjon}/{manglende_stopp.kjoring}"
        skriv(
            fl.Stopppost(
                posttype="stopp",
                evaluering_id=eid,
                tidspunkt=_na(),
                grunn=manglende_stopp.utfall,
                gjenstaende_kr=budsjett.gjenstaende_kr(
                    grunnlag, fl.registrerte_kostnader(poster, eid)
                ),
                ikke_gjennomfort=[navn, *(n for n in gjenstar(0) if n != navn)],
                **felles,
            )
        )
        sammendrag.stopp = manglende_stopp.utfall
        return sammendrag

    for indeks, kjoring in enumerate(kjoringer):
        cv, sha_cv = les_tekst(rot, kjoring.tk.cv_fil)
        annonse, sha_annonse = les_tekst(rot, kjoring.tk.annonse_fil)
        while True:
            forsok = fl.forsok_i_kjoring(poster, eid, kjoring.tk.id, kjoring.nr)
            if fl.kjoring_er_ferdig(forsok):
                break
            verste = verste_tilfelle_kr(cv, annonse)
            gjenstaende = budsjett.gjenstaende_kr(grunnlag, fl.registrerte_kostnader(poster, eid))
            if not budsjett.rekker(gjenstaende, verste):
                skriv(
                    fl.Stopppost(
                        posttype="stopp",
                        evaluering_id=eid,
                        tidspunkt=_na(),
                        grunn="budsjett",
                        gjenstaende_kr=gjenstaende,
                        ikke_gjennomfort=gjenstar(indeks),
                        **felles,
                    )
                )
                sammendrag.stopp = "budsjett"
                return sammendrag

            ukjent_svar = {
                "stop_reason": "ukjent",
                "request_id": "ukjent",
                "input_tokens": "ukjent",
                "output_tokens": "ukjent",
                "rasvar_tekst": "ukjent",
                "sha256_rasvar": "ukjent",
                "sm2_ugyldige": "ukjent",
                "sm2_fanget": "ukjent",
            }
            felt = {
                "posttype": "forsok",
                "evaluering_id": eid,
                "testkombinasjon": kjoring.tk.id,
                "kjoring": kjoring.nr,
                "forsok": len(forsok) + 1,
                "sha256_cv": sha_cv,
                "sha256_annonse": sha_annonse,
                **felles,
            }
            skriv(
                fl.Forsokpost(
                    **felt,
                    **ukjent_svar,
                    fase="startet",
                    tidspunkt=_na(),
                    utfall="ukjent",
                    kostnad_kr=verste,
                    kostnad_kilde="anslag_verste_tilfelle",
                )
            )
            svar = await _ett_forsok(port, cv, annonse, kjoring)
            rasvar: Rasvar | None = svar["rasvar"]
            detaljer = dict(ukjent_svar)
            kostnad, kilde = verste, "anslag_verste_tilfelle"
            if rasvar is not None:
                detaljer.update(
                    stop_reason=rasvar.stop_reason or "ukjent",
                    request_id=rasvar.request_id or "ukjent",
                    input_tokens=rasvar.input_tokens,
                    output_tokens=rasvar.output_tokens,
                    rasvar_tekst=rasvar.rasvar_tekst,
                    sha256_rasvar=_sha(rasvar.rasvar_tekst.encode("utf-8")),
                )
                if isinstance(rasvar.input_tokens, int) and isinstance(rasvar.output_tokens, int):
                    kostnad = budsjett.kostnad_kr(rasvar.input_tokens, rasvar.output_tokens)
                    kilde = "faktisk"
            detaljer["sm2_ugyldige"], detaljer["sm2_fanget"] = svar["sm2"]
            skriv(
                fl.Forsokpost(
                    **felt,
                    **detaljer,
                    fase="fullfort",
                    tidspunkt=_na(),
                    utfall=svar["utfall"],
                    kostnad_kr=kostnad,
                    kostnad_kilde=kilde,
                )
            )
            sammendrag.nye_forsok += 1
            if svar["utfall"] in fl.STOPPER_EVALUERINGEN:
                skriv(
                    fl.Stopppost(
                        posttype="stopp",
                        evaluering_id=eid,
                        tidspunkt=_na(),
                        grunn=svar["utfall"],
                        gjenstaende_kr=budsjett.gjenstaende_kr(
                            grunnlag, fl.registrerte_kostnader(poster, eid)
                        ),
                        ikke_gjennomfort=[kjoring.navn, *gjenstar(indeks + 1)],
                        **felles,
                    )
                )
                sammendrag.stopp = svar["utfall"]
                return sammendrag
    return sammendrag


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Formell evaluering av T1–T6 (Story 4.3).")
    parser.add_argument("--ekte-kall", action="store_true", help="påkrevd: gjør ekte KI-kall")
    parser.add_argument("--startforbruk", type=float, help="samlet forbruk i kr fra konsollen")
    parser.add_argument("--planlagte-kjoringer", type=int, choices=(1, 3))
    parser.add_argument("--begrunnelse-kjoringer")
    parser.add_argument("--ny-evaluering", metavar="BEGRUNNELSE")
    args = parser.parse_args(argv)

    if not args.ekte_kall:
        print("Avbrutt: formell evaluering gjør ekte KI-kall og krever --ekte-kall (PF-7).")
        return 2
    feil = laaskontroll.kontroller_laas(ROT)
    if feil:
        print("Avbrutt: låsekontrollen feilet: " + "; ".join(feil))
        return 2

    from app.ki.anthropic_kilde import AnthropicKilde, Oppsettfeil, lag_klient
    from app.konfig import Konfig

    try:
        klient = lag_klient(Konfig())
    except Oppsettfeil as feil_:
        print(f"Avbrutt: {feil_}")
        return 2
    if klient is None:
        print("Avbrutt: ANTHROPIC_API_KEY mangler.")
        return 2
    try:
        sammendrag = asyncio.run(
            kjor(
                AnthropicKilde(klient),
                ROT,
                startforbruk=args.startforbruk,
                planlagte=args.planlagte_kjoringer,
                begrunnelse_kjoringer=args.begrunnelse_kjoringer,
                ny_evaluering=args.ny_evaluering,
            )
        )
    except (Evalueringsfeil, fl.Loggfeil) as feil_:
        print(f"Avbrutt: {feil_}")
        return 2
    print(
        f"{sammendrag.evaluering_id}: {sammendrag.nye_forsok} nye forsøk"
        + (f", stoppet ({sammendrag.stopp})" if sammendrag.stopp else ", ingen stopp")
    )
    return 1 if sammendrag.stopp in fl.STOPPER_EVALUERINGEN else 0


if __name__ == "__main__":
    sys.exit(main())
