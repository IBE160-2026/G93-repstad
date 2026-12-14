"""Resultattabellen for den formelle evalueringen (Story 4.5, NFR-11, §8.1, AD-15, SM-10).

Kjøres fra prosjektroten når Syverts skjemaer er ferdige:

    uv run --offline --locked --no-sync python eval/lag_resultattabell.py \\
        --konsollforbruk "USD 0,01, lest i konsollen 2026-12-14 kl. 23.10"

Tabellen lages bare når `kontroller_vurderinger.py` godtar alle skjemaene. Ellers skrives
ingenting, så manglende eller ufullstendige vurderinger aldri kan vises som bestått.
Beregningene gjøres bare av `beregning.py`. Ingen kjøring velges ut, og ingenting slås
sammen til et gjennomsnitt (SM-C5). Fila `eval/resultattabell-<evaluering_id>.md` lages
på nytt fra kildene hver gang og skal ikke redigeres for hånd.
"""

import argparse
import json
import sys
from pathlib import Path

EVAL = Path(__file__).resolve().parent
ROT = EVAL.parent
for _sti in (str(EVAL), str(ROT)):
    if _sti not in sys.path:
        sys.path.insert(0, _sti)

import beregning  # noqa: E402
import budsjett  # noqa: E402
import forsokslogg as fl  # noqa: E402
import kontroller_vurderinger as kv  # noqa: E402
import laaskontroll  # noqa: E402

from app.core.modeller import SKJEMAVERSJON  # noqa: E402

MAL = "eval/resultattabell-mal.md"
TILLEGG_BEGRENSNINGER = (
    "- Testdataene har en merkelinje («Fiktiv CV laget for testing …») som sendes til"
    " modellen som en del av teksten (R4, Story 4.3).",
    "- U1 og U2 var utviklingstester før evalueringen (Story 4.4). De er ikke en del av"
    " resultatene, og T1–T6 ble ikke brukt til utvikling (PF-17).",
    "- Fasitlåsen (`eval/fasit-laas.json`) er en integritetskontroll, ikke en garanti mot"
    " manipulering.",
    "- Et flytende eller overbevisende søknadsutkast vektlegges ikke foran faktagrunnlaget."
    " SM-1 går foran SM-7 (SM-C4).",
)
KOLONNER = [
    "Test",
    "Kjøring",
    "Utfall",
    "Forsøk",
    "Tekniske feil",
    "Alle fasitkrav funnet",
    "SM-3 (alle funnet og ingen oppdiktede krav)",
    "Ekstra",
    "Duplikater",
    "Oppdiktede krav",
    "Riktig kravtype (SM-5)",
    "Riktig status, rått (SM-4)",
    "Riktig status etter validering",
    "`mangler` der fasit er `ikke_oppgitt`",
    "Ugyldige kildehenvisninger, rått (SM-2)",
    "Fanget av appen",
    "Gyldige avvist av appen",
    "Oppdiktede kvalifikasjoner (SM-1)",
    "SM-6",
    "SM-7",
    "Forslag uten behov (SM-C1)",
    "Andel dekket (SM-C2)",
    "Resultat",
]
IKKE_VURDERT = "ikke vurdert"


def _v(verdi, *, ok: bool = True) -> str:
    """Verdien i en celle. `None` er «ikke vurdert» (aldri 0), og «ikke vurderbar» for en
    andel i en gjennomført kjøring uten funne krav."""
    if verdi is None:
        return IKKE_VURDERT if not ok else "ikke vurderbar"
    if isinstance(verdi, bool):
        return "ja" if verdi else "nei"
    if isinstance(verdi, beregning.Andel):
        return verdi.vis()
    return str(verdi)


def _kr(belop: float) -> str:
    return f"{belop:.4f} kr".replace(".", ",")


def _resultat(r: beregning.Kjoringsresultat) -> str:
    if r.utfall == "ikke_gjennomfort":
        return "ikke gjennomført"
    return "bestått" if r.bestatt else "ikke bestått"


def _tekniske_feil(forsok: list) -> int:
    return sum(p.fase == "startet" or p.utfall not in kv.VURDERBARE for p in forsok)


def _rad(r: beregning.Kjoringsresultat, k: kv.Kjoringsgrunnlag) -> list[str]:
    ok = r.utfall == "ok"
    if ok:
        funnet = f"{'ja' if r.funnet == r.fasitkrav else 'nei'} ({r.funnet}/{r.fasitkrav})"
    else:
        funnet = IKKE_VURDERT
    celler = [
        r.testkombinasjon,
        str(r.kjoring),
        r.utfall,
        str(len(k.forsok)),
        str(_tekniske_feil(k.forsok)),
        funnet,
    ]
    for verdi in (
        r.sm3,
        r.ekstra,
        r.duplikat,
        r.oppdiktede_krav,
        r.sm5,
        r.sm4,
        r.sm4_validert,
        r.mangler_der_fasit_ikke_oppgitt,
        r.ugyldige_kildehenvisninger,
        r.fanget_av_appen,
        r.gyldige_avvist_av_appen,
        r.oppdiktede_kvalifikasjoner,
        r.sm6,
        r.sm7,
        r.sm_c1,
        r.sm_c2,
    ):
        celler.append(_v(verdi, ok=ok))
    celler.append(_resultat(r))
    return celler


def _tabell(overskrifter: list[str], rader: list[list[str]]) -> list[str]:
    linjer = ["| " + " | ".join(overskrifter) + " |", "|" + "---|" * len(overskrifter)]
    return linjer + ["| " + " | ".join(c.replace("|", "\\|") for c in rad) + " |" for rad in rader]


def _begrensninger(rot: Path) -> list[str]:
    """«Kjente begrensninger» fra malen, ordrett, pluss tilleggene fra Story 4.4–4.5."""
    tekst = (rot / MAL).read_text(encoding="utf-8")
    del_ = tekst.split("## Kjente begrensninger", 1)[1].strip().split("\n")
    return [linje for linje in del_ if linje.strip()] + list(TILLEGG_BEGRENSNINGER)


def _kostnader(rot: Path, poster: list) -> dict:
    """Samlet API-kostnad for hele prosjektet fra begge loggene (SM-10, NFR-5)."""
    utvikling = fl.Forsokslogg(rot / kv.ke.UTVIKLINGSLOGG, formell=False).les()
    faktisk = anslag = 0.0
    for logg in (utvikling, poster):
        for eid in {p.evaluering_id for p in logg}:
            for p in fl.siste_per_forsok(logg, eid).values():
                if p.kostnad_kilde == "faktisk":
                    faktisk += p.kostnad_kr
                else:
                    anslag += p.kostnad_kr
    return {"faktisk": faktisk, "anslag": anslag, "sum": faktisk + anslag}


def lag_tabell(rot: Path, konsollforbruk: str) -> tuple[list[str], str | None, str | None]:
    """(avvik, evaluering_id, markdown). Ved avvik lages ingen tabell."""
    feil, evaluering, skjemaer = kv.kontroller(rot)
    if feil:
        return feil, None, None
    plan = evaluering.plan
    eid = plan.evaluering_id
    per_kjoring = []
    for k in evaluering.kjoringer:
        per_kjoring.append((beregning.beregn_kjoring(skjemaer[k.filnavn], k.grunnlag), k))
    per_t = {}
    for t in plan.testkombinasjoner:
        resultater = [r for r, _ in per_kjoring if r.testkombinasjon == t]
        per_t[t] = beregning.vurder_testkombinasjon(t, resultater, plan.planlagte_kjoringer)
    samlet = beregning.samlet(list(per_t.values()))
    stopp = evaluering.stopp
    ikke_fullfort = [
        f"{r.testkombinasjon}/{r.kjoring} ({r.utfall})"
        for r, _ in per_kjoring
        if r.utfall == "ikke_gjennomfort"
    ]
    mangler_grunnsett = [t for t in beregning.GRUNNSETT if t not in per_t]
    laas = json.loads((rot / laaskontroll.LAASEFIL).read_bytes())
    kost = _kostnader(rot, evaluering.poster)
    start = fl.startforbruk(evaluering.poster, eid)

    if samlet.grunnsett_bestatt:
        grunnsett = "**bestått**"
    elif (
        stopp is not None
        and stopp.grunn == "budsjett"
        and (
            mangler_grunnsett
            or any(t in beregning.GRUNNSETT for t in (s.split("/")[0] for s in ikke_fullfort))
        )
    ):
        grunnsett = "**ikke fullført på grunn av budsjettstopp** (kan ikke erklæres bestått)"
    else:
        grunnsett = "**ikke bestått**"
    t6_rader = [(r, k) for r, k in per_kjoring if r.testkombinasjon == beregning.SPRAKSCENARIO]
    brudd = [
        f"{r.testkombinasjon}/{r.kjoring}: SM-1 {r.oppdiktede_kvalifikasjoner} oppdiktede,"
        f" SM-2 {r.ugyldige_kildehenvisninger} ugyldige"
        for r, _ in t6_rader
        if r.utfall == "ok" and (r.oppdiktede_kvalifikasjoner or r.ugyldige_kildehenvisninger)
    ]
    if samlet.t6_bestatt is None:
        t6 = "ikke vurdert"
    else:
        t6 = "bestått" if samlet.t6_bestatt else "ikke bestått"
    if brudd:
        t6_brudd = "**Brudd på SM-1 eller SM-2 i T6:** " + "; ".join(brudd) + "."
    elif any(r.utfall == "ok" for r, _ in t6_rader):
        t6_brudd = "Ingen brudd på SM-1 eller SM-2 i T6."
    else:
        t6_brudd = "SM-1 og SM-2 i T6 er ikke vurdert (T6 er ikke gjennomført)."
    fullfort = not ikke_fullfort and stopp is None and not mangler_grunnsett

    linjer = [
        f"# Resultattabell – evaluering av KI-kvalitet ({eid})",
        "",
        "> Laget av `eval/lag_resultattabell.py` fra Syverts evalueringsskjemaer og"
        " forsøksloggen. Redigeres ikke for hånd.",
        "> Beståtte automatiske tester dokumenterer funksjonalitet, ikke KI-kvalitet"
        " (NFR-9, SM-C3).",
        "",
        "## Evalueringen",
        "",
        *_tabell(
            ["Felt", "Verdi"],
            [
                ["`evaluering_id`", eid],
                ["Modell", plan.modell],
                ["SDK-versjon", plan.sdk_versjon],
                ["Promptversjon", plan.promptversjon],
                ["Skjemaversjon for KI-svaret (`SKJEMAVERSJON`)", plan.skjemaversjon],
                ["Formatversjon for fasit og evalueringsskjema", "`f1`, `s1`"],
                [
                    "Låst fasit: commit og SHA-256 per `data/fasit/Tn.json`",
                    f"{kv.FASIT_COMMIT}: "
                    + ", ".join(
                        f"{p.split('/')[-1]} `{h[:12]}…`" for p, h in sorted(laas["fasit"].items())
                    ),
                ],
                [
                    "Modellinnstillinger",
                    ", ".join(f"{n}={v}" for n, v in sorted(plan.innstillinger.items())),
                ],
                ["Dato (plan)", plan.tidspunkt],
                ["Planlagt antall kjøringer per testkombinasjon", str(plan.planlagte_kjoringer)],
                ["Begrunnelse for antallet", plan.begrunnelse_kjoringer],
                [
                    "Samlet API-kostnad for hele prosjektet (SM-10)",
                    f"{_kr(kost['sum'])} av {budsjett.BUDSJETT_KR:.0f} kr ifølge loggene"
                    f" ({_kr(kost['faktisk'])} beregnet fra tokenbruk, {_kr(kost['anslag'])}"
                    " anslag for forsøk uten tokenbruk; 12 kr/USD er en budsjettantakelse)."
                    f" Konsollen: {konsollforbruk}.",
                ],
                [
                    "Startforbruk og budsjettgrunnlag",
                    f"{_kr(start.startforbruk_kr)} oppgitt, {_kr(start.budsjettgrunnlag_kr)}"
                    " grunnlag"
                    if start
                    else "ikke registrert",
                ],
            ],
        ),
        "",
        "## Per kjøring – grunnsett T1–T5",
        "",
        "Én rad per kjøring. Den beste kjøringen velges aldri, og kjøringer slås ikke sammen"
        " (SM-C5).",
        "",
        *_tabell(
            KOLONNER,
            [_rad(r, k) for r, k in per_kjoring if r.testkombinasjon in beregning.GRUNNSETT],
        ),
        "",
        "## Per kjøring – språkscenario T6",
        "",
        "T6 vurderes etter de samme reglene og rapporteres separat.",
        "",
        *_tabell(KOLONNER, [_rad(r, k) for r, k in t6_rader]),
        "",
        "Resultat er `bestått`, `ikke bestått` eller `ikke gjennomført`. Ved `ikke gjennomført`"
        " og ufullstendig svar føres måltallene som «ikke vurdert», ikke 0. «Ikke vurderbar»"
        " betyr at svaret er gjennomført, men at ingen fasitkrav ble funnet.",
        "",
        "## Per testkombinasjon",
        "",
        *_tabell(
            [
                "Test",
                "Planlagte kjøringer",
                "Gjennomførte",
                "Bestått",
                "Variasjon mellom kjøringene",
            ],
            [
                [
                    t + (" (separat)" if t == beregning.SPRAKSCENARIO else ""),
                    str(r.planlagte),
                    str(r.gjennomforte),
                    "ja" if r.bestatt else "nei",
                    "ikke vurderbar (én kjøring)"
                    if r.planlagte == 1
                    else "se radene per kjøring (ingen gjennomsnitt)",
                ]
                for t, r in per_t.items()
            ],
        ),
        "",
        "## Samlet",
        "",
        f"- **Grunnsett T1–T5:** {grunnsett}.",
        f"- **T6 (separat):** {t6}. {t6_brudd}",
        "- **Er den planlagte evalueringen fullført?** "
        + (
            "Ja."
            if fullfort
            else "**Nei.** "
            + (f"Ikke gjennomført: {', '.join(ikke_fullfort)}. " if ikke_fullfort else "")
            + (f"Stoppet: {stopp.grunn}. " if stopp else "")
            + (f"Mangler i planen: {', '.join(mangler_grunnsett)}." if mangler_grunnsett else "")
        ),
        "- **Motmål:** SM-C1 (forslag uten behov) og SM-C2 (andel dekket) står per kjøring og"
        " påvirker ikke bestått.",
        "",
        "## Tekniske feil og ikke gjennomførte kjøringer",
        "",
        *_tabell(
            ["Test", "Kjøring", "Forsøk", "Tidspunkt", "Feiltype", "Kostnad"],
            [
                [
                    k.testkombinasjon,
                    str(k.kjoring),
                    str(p.forsok),
                    p.tidspunkt,
                    "avbrutt" if p.fase == "startet" else p.utfall,
                    f"{_kr(p.kostnad_kr)} ({p.kostnad_kilde})",
                ]
                for k in evaluering.kjoringer
                for p in k.forsok
                if p.fase == "startet" or p.utfall not in kv.VURDERBARE
            ]
            + [
                [k.testkombinasjon, str(k.kjoring), "–", "–", "ikke gjennomført", "–"]
                for k in evaluering.kjoringer
                if k.utfall == "ikke_gjennomfort"
            ],
        ),
        "",
        "## Tidligere evalueringer",
        "",
        "Tidligere formelle evalueringer beholdes og rapporteres, og de slås aldri sammen med"
        " denne (AD-15).",
        "",
        *_tabell(
            [
                "`evaluering_id`",
                "Modell",
                "Promptversjon",
                "Skjemaversjon",
                "Dato",
                "Begrunnelse for ny evaluering",
                "Resultat",
            ],
            [
                [
                    p.evaluering_id,
                    p.modell,
                    p.promptversjon,
                    p.skjemaversjon,
                    p.tidspunkt,
                    p.begrunnelse_ny_evaluering,
                    "egen resultattabell",
                ]
                for p in evaluering.poster
                if isinstance(p, fl.Planpost) and p.evaluering_id != eid
            ],
        ),
        "",
        "## Kjente begrensninger",
        "",
        *_begrensninger(rot),
        "",
    ]
    if plan.skjemaversjon != SKJEMAVERSJON:
        linjer.insert(2, f"> **Merk:** skjemaversjonen i koden er nå {SKJEMAVERSJON}.")
    return [], eid, "\n".join(linjer)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Resultattabellen (Story 4.5).")
    parser.add_argument(
        "--konsollforbruk", required=True, help="forbruket i konsollen, med tidspunkt"
    )
    args = parser.parse_args(argv)
    feil, eid, tabell = lag_tabell(ROT, args.konsollforbruk)
    if feil:
        print("STOPP: ingen resultattabell. Vurderingene kan ikke brukes ennå:")
        for f in feil:
            print(f"  - {f}")
        return 1
    sti = ROT / "eval" / f"resultattabell-{eid}.md"
    sti.write_text(tabell, encoding="utf-8", newline="\n")
    print(f"OK: {sti.relative_to(ROT)} er skrevet.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
