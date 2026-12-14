"""Kontrollerte utviklingskall på de fiktive utviklingseksemplene (Story 4.4, PF-7, PF-17).

Kjøres fra prosjektroten (krever Unix: macOS eller Linux, på grunn av `fcntl`):

    uv run --offline --locked --no-sync python eval/kjor_utvikling.py --ekte-kall \\
        --eksempel U1 --startforbruk <kr fra konsollen>
    uv run --offline --locked --no-sync python eval/kjor_utvikling.py --rapport

- Bare `data/utviklingseksempler/` brukes; aldri T1–T6 eller fasiten (PF-17).
- Egen logg, `eval/logg/utvikling.jsonl`, med `formell: false`. Hver kjøring av skriptet er
  en ny økt (D1, D2, ...) med `startforbruk` fra konsollen.
- Budsjettet er det kumulative på 200 kr: grunnlaget er det høyeste (aldri summen) av
  oppgitt forbruk og det utviklingsloggen allerede viser, så ingen kostnad telles dobbelt
  eller går tapt når konsollen er forsinket.
- Utviklingskall er bare tillatt før første formelle evaluering (ingen `plan` i
  `eval/logg/forsok.jsonl`). Da inngår alle utviklingskostnader i budsjettgrunnlaget for
  den formelle evalueringen.
- Ett kall per eksempel er planlagt. Et nytt kall for samme eksempel krever
  `--nytt-kall "<begrunnelse>"` og Syverts godkjenning. Høyst 8 forsøk i alt i loggen.
  Nye forsøk og stopp følger reglene i 4.3. SDK-en har `max_retries=0`.
- `--rapport` gjør ingen kall og skriver ingenting.
"""

import argparse
import asyncio
import json
import sys
from dataclasses import dataclass
from pathlib import Path

EVAL = Path(__file__).resolve().parent
ROT = EVAL.parent
for _sti in (str(EVAL), str(ROT)):
    if _sti not in sys.path:
        sys.path.insert(0, _sti)

import budsjett  # noqa: E402
import forsokslogg as fl  # noqa: E402
import kjor_evaluering as ke  # noqa: E402

from app.ki import prompts  # noqa: E402

EKSEMPLER = ("U1", "U2")
MAPPE = "utviklingseksempler"
MAKS_FORSOK_TOTALT = 8


@dataclass
class Utviklingsresultat:
    okt: str
    nye_forsok: int = 0
    utfall: str | None = None
    stopp: str | None = None


def _forsoksnokler(poster: list) -> set[tuple]:
    return {
        (p.evaluering_id, p.testkombinasjon, p.kjoring, p.forsok)
        for p in poster
        if isinstance(p, fl.Forsokpost)
    }


def _kjoringer_for(poster: list, eksempel: str) -> list[int]:
    return sorted(
        {
            p.kjoring
            for p in poster
            if isinstance(p, fl.Forsokpost) and p.testkombinasjon == eksempel
        }
    )


async def kjor(
    port,
    rot: Path = ROT,
    *,
    eksempel: str,
    startforbruk: float,
    nytt_kall: str | None = None,
) -> Utviklingsresultat:
    """Ett utviklingskall (med nye forsøk etter 4.3) for `eksempel` med `port`."""
    if eksempel not in EKSEMPLER:
        raise ke.Evalueringsfeil(f"Ukjent utviklingseksempel: {eksempel!r}.")
    try:
        oppgitt = budsjett.gyldig_startforbruk(startforbruk)
    except ValueError as feil:
        raise ke.Evalueringsfeil(str(feil)) from None
    with ke.eneste_kjoring(rot):
        if fl.aktiv_plan(fl.Forsokslogg(rot / ke.LOGGFIL).les()) is not None:
            raise ke.Evalueringsfeil(
                "Den formelle evalueringen er startet; utviklingskall er ikke tillatt (PF-17)."
            )
        logg = fl.Forsokslogg(rot / ke.UTVIKLINGSLOGG, formell=False)
        poster = logg.les()
        tidligere = _kjoringer_for(poster, eksempel)
        uten_begrunnelse = nytt_kall is None or not nytt_kall.strip()
        if tidligere and uten_begrunnelse:
            raise ke.Evalueringsfeil(
                f"{eksempel} har allerede et utviklingskall. Et nytt kall krever "
                '--nytt-kall "<begrunnelse>" og Syverts godkjenning.'
            )
        # En stopp i en tidligere økt (budsjett, nøkkelfeil, intern feil) kan ikke omgås ved
        # å starte en ny økt: neste kall krever også da en dokumentert, godkjent begrunnelse.
        stoppet = [p for p in poster if isinstance(p, fl.Stopppost)]
        if stoppet and uten_begrunnelse:
            raise ke.Evalueringsfeil(
                f"Utviklingsøkt {stoppet[-1].evaluering_id} stoppet ({stoppet[-1].grunn}). Et nytt "
                'kall krever --nytt-kall "<begrunnelse>" og Syverts godkjenning.'
            )
        if len(_forsoksnokler(poster)) >= MAKS_FORSOK_TOTALT:
            raise ke.Evalueringsfeil(f"Grensen på {MAKS_FORSOK_TOTALT} utviklingsforsøk er nådd.")

        cv, sha_cv = ke.les_tekst(rot, f"{eksempel}-CV.txt", MAPPE)
        annonse, sha_annonse = ke.les_tekst(rot, f"{eksempel}-A.txt", MAPPE)

        def skriv(post) -> None:
            logg.skriv(post)
            poster.append(post)

        okt = f"D{sum(isinstance(p, fl.Startforbrukpost) for p in poster) + 1}"
        grunnlag = max(oppgitt, fl.budsjettgulv(poster))
        kilde = "Anthropics konsoll, oppgitt av Syvert"
        if nytt_kall:
            kilde += f"; nytt kall for {eksempel}: {nytt_kall.strip()}"
        skriv(
            fl.Startforbrukpost(
                posttype="startforbruk",
                evaluering_id=okt,
                formell=False,
                tidspunkt=ke._na(),
                startforbruk_kr=oppgitt,
                budsjettgrunnlag_kr=grunnlag,
                kilde=kilde,
            )
        )
        resultat = Utviklingsresultat(okt)
        kjoring = ke.Kjoring(
            ke.Testkombinasjon(eksempel, f"{eksempel}-CV.txt", f"{eksempel}-A.txt"),
            (tidligere[-1] if tidligere else 0) + 1,
        )
        felles = {"evaluering_id": okt, "formell": False}

        while True:
            forsok = fl.forsok_i_kjoring(poster, okt, eksempel, kjoring.nr)
            if fl.kjoring_er_ferdig(forsok):
                return resultat
            if len(_forsoksnokler(poster)) >= MAKS_FORSOK_TOTALT:
                resultat.stopp = "maks_forsok"
                return resultat
            verste = ke.verste_tilfelle_kr(cv, annonse)
            gjenstaende = budsjett.gjenstaende_kr(grunnlag, fl.registrerte_kostnader(poster, okt))
            if not budsjett.rekker(gjenstaende, verste):
                skriv(
                    fl.Stopppost(
                        posttype="stopp",
                        tidspunkt=ke._na(),
                        grunn="budsjett",
                        gjenstaende_kr=gjenstaende,
                        ikke_gjennomfort=[kjoring.navn],
                        **felles,
                    )
                )
                resultat.stopp = "budsjett"
                return resultat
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
                "testkombinasjon": eksempel,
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
                    tidspunkt=ke._na(),
                    utfall="ukjent",
                    kostnad_kr=verste,
                    kostnad_kilde="anslag_verste_tilfelle",
                )
            )
            svar = await ke._ett_forsok(port, cv, annonse, kjoring)
            rasvar = svar["rasvar"]
            detaljer = dict(ukjent_svar)
            kostnad, kostnadskilde = verste, "anslag_verste_tilfelle"
            if rasvar is not None:
                detaljer.update(
                    stop_reason=rasvar.stop_reason or "ukjent",
                    request_id=rasvar.request_id or "ukjent",
                    input_tokens=rasvar.input_tokens,
                    output_tokens=rasvar.output_tokens,
                    rasvar_tekst=rasvar.rasvar_tekst,
                    sha256_rasvar=ke._sha(rasvar.rasvar_tekst.encode("utf-8")),
                )
                if isinstance(rasvar.input_tokens, int) and isinstance(rasvar.output_tokens, int):
                    kostnad = budsjett.kostnad_kr(rasvar.input_tokens, rasvar.output_tokens)
                    kostnadskilde = "faktisk"
            detaljer["sm2_ugyldige"], detaljer["sm2_fanget"] = svar["sm2"]
            skriv(
                fl.Forsokpost(
                    **felt,
                    **detaljer,
                    fase="fullfort",
                    tidspunkt=ke._na(),
                    utfall=svar["utfall"],
                    kostnad_kr=kostnad,
                    kostnad_kilde=kostnadskilde,
                )
            )
            resultat.nye_forsok += 1
            resultat.utfall = svar["utfall"]
            if svar["utfall"] in fl.STOPPER_EVALUERINGEN:
                skriv(
                    fl.Stopppost(
                        posttype="stopp",
                        tidspunkt=ke._na(),
                        grunn=svar["utfall"],
                        gjenstaende_kr=budsjett.gjenstaende_kr(
                            grunnlag, fl.registrerte_kostnader(poster, okt)
                        ),
                        ikke_gjennomfort=[kjoring.navn],
                        **felles,
                    )
                )
                resultat.stopp = svar["utfall"]
                return resultat


def _lengste_tekst(verdi) -> int:
    if isinstance(verdi, str):
        return len(verdi)
    if isinstance(verdi, dict):
        return max((_lengste_tekst(v) for v in verdi.values()), default=0)
    if isinstance(verdi, list):
        return max((_lengste_tekst(v) for v in verdi), default=0)
    return 0


def rapport(rot: Path = ROT) -> list[dict]:
    """Målinger per forsøk (U-7): en indikasjon, ikke en validering av grensene."""
    poster = fl.Forsokslogg(rot / ke.UTVIKLINGSLOGG, formell=False).les()
    anslag = {
        (p.evaluering_id, p.testkombinasjon, p.kjoring, p.forsok): p.kostnad_kr
        for p in poster
        if isinstance(p, fl.Forsokpost) and p.fase == "startet"
    }
    rader = []
    for (eid, eks, k, f), p in sorted(
        {
            (p.evaluering_id, p.testkombinasjon, p.kjoring, p.forsok): p
            for p in poster
            if isinstance(p, fl.Forsokpost)
        }.items()
    ):
        rad = {
            "okt": eid,
            "eksempel": eks,
            "kjoring": k,
            "forsok": f,
            "fase": p.fase,
            "utfall": p.utfall,
            "request_id": p.request_id,
            "input_tokens": p.input_tokens,
            "output_tokens": p.output_tokens,
            "kostnad_kr": round(p.kostnad_kr, 6),
            "kostnad_kilde": p.kostnad_kilde,
            "anslag_kr": round(anslag.get((eid, eks, k, f), 0.0), 6),
            "antall_krav": "ukjent",
            "lengste_kravfelt": "ukjent",
            "lengste_felt": "ukjent",
            "sm2_ugyldige": p.sm2_ugyldige,
        }
        if p.utfall == "ok":
            data = json.loads(p.rasvar_tekst)
            rad["antall_krav"] = len(data.get("krav", []))
            rad["lengste_kravfelt"] = _lengste_tekst(data.get("krav", []))
            rad["lengste_felt"] = _lengste_tekst(
                {"krav": data.get("krav"), "forslag": data.get("forslag")}
            )
        rader.append(rad)
    return rader


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Utviklingskall (Story 4.4).")
    parser.add_argument("--rapport", action="store_true", help="vis målinger; ingen kall")
    parser.add_argument("--ekte-kall", action="store_true", help="påkrevd: gjør ekte KI-kall")
    parser.add_argument("--eksempel", choices=EKSEMPLER)
    parser.add_argument("--startforbruk", type=float, help="samlet forbruk i kr fra konsollen")
    parser.add_argument("--nytt-kall", metavar="BEGRUNNELSE")
    args = parser.parse_args(argv)

    if args.rapport:
        try:
            rader = rapport(ROT)
        except fl.Loggfeil as feil:
            print(f"Avbrutt: {feil}")
            return 2
        for rad in rader:
            print(json.dumps(rad, ensure_ascii=False))
        print(f"{len(rader)} forsøk; grenser: {prompts.MAX_TOKENS} max_tokens, 100 krav, 1000 tegn")
        return 0
    if not args.ekte_kall:
        print("Avbrutt: utviklingskall er ekte KI-kall og krever --ekte-kall (PF-7).")
        return 2
    if args.eksempel is None or args.startforbruk is None:
        print("Avbrutt: --eksempel og --startforbruk er påkrevd.")
        return 2

    from app.ki.anthropic_kilde import AnthropicKilde, Oppsettfeil, lag_klient
    from app.konfig import Konfig

    try:
        klient = lag_klient(Konfig())
    except Oppsettfeil as feil:
        print(f"Avbrutt: {feil}")
        return 2
    if klient is None:
        print("Avbrutt: ANTHROPIC_API_KEY mangler.")
        return 2
    try:
        resultat = asyncio.run(
            kjor(
                AnthropicKilde(klient),
                ROT,
                eksempel=args.eksempel,
                startforbruk=args.startforbruk,
                nytt_kall=args.nytt_kall,
            )
        )
    except (ke.Evalueringsfeil, fl.Loggfeil) as feil:
        print(f"Avbrutt: {feil}")
        return 2
    print(
        f"{resultat.okt}: {resultat.nye_forsok} forsøk, siste utfall {resultat.utfall}"
        + (f", stoppet ({resultat.stopp})" if resultat.stopp else "")
    )
    return avslutningskode(resultat)


def avslutningskode(resultat: Utviklingsresultat) -> int:
    """0 bare når kjøringen ble fullført uten stopp; 1 ved enhver stopp (budsjett, nøkkelfeil,
    intern feil eller grensen på 8 forsøk)."""
    return 1 if resultat.stopp else 0


if __name__ == "__main__":
    sys.exit(main())
