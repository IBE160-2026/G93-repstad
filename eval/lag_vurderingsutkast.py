"""Vurderingsutkast og grunnlagsark for Syverts manuelle vurdering (Story 4.5).

Kjøres fra prosjektroten etter den formelle kjøringen:

    uv run --offline --locked --no-sync python eval/lag_vurderingsutkast.py

For hver planlagte kjøring skrives, i `eval/vurderinger/<evaluering_id>/`:
- `Tn-k<n>.json`: skjemaet med **bare de mekaniske feltene** fylt ut fra loggen, råsvaret,
  appens validering og fasiten. Alle vurderingsfelt er `null`, og `pastander` og
  `forslag_uten_behov` er tomme lister. Syvert fyller ut resten. KI foreslår ingen
  vurderinger, klassifiseringer, poeng eller begrunnelser (FORMAT.md, §8.1).
- `Tn-k<n>-grunnlag.md`: annonsen og CV-en med linjenummer, den låste fasiten, råsvaret og
  en sjekkliste over feltene som skal fylles ut.

En fil som finnes, overskrives aldri. Feil i utkastet fanges av `kontroller_vurderinger.py`.
"""

import json
import sys
from pathlib import Path

EVAL = Path(__file__).resolve().parent
ROT = EVAL.parent
for _sti in (str(EVAL), str(ROT)):
    if _sti not in sys.path:
        sys.path.insert(0, _sti)

import forsokslogg as fl  # noqa: E402
import kontroller_vurderinger as kv  # noqa: E402


def skjemautkast(k: kv.Kjoringsgrunnlag, evaluering_id: str) -> dict:
    """Skjemaet med de mekaniske feltene. Vurderingsfeltene er `None`."""
    utkast = {
        "formatversjon": "s1",
        "evaluering_id": evaluering_id,
        "fasit_sha256": k.grunnlag.fasit_sha256,
        "testkombinasjon": k.testkombinasjon,
        "kjoring": k.kjoring,
        "forsok": k.siste_forsok,
        "request_id": k.request_id,
        "rasvar_sha256": k.rasvar_sha256,
        "utfall": k.utfall,
        "krav": [],
        "pastander": [],
        "kildehenvisninger": [],
        "behov": [],
        "forslag_uten_behov": [],
        "soknadsutkast": None,
    }
    if k.utfall != "ok":
        return utkast  # Ingenting skal vurderes (§8.1); skjemaet er da ferdig.
    for r in k.svar["krav"]:
        utkast["krav"].append(
            {
                "ki_id": r["id"],
                "ki_kravtype": r["kravtype"],
                "ki_status": r["status"],
                "ki_status_validert": k.validert[r["id"]],
                "kobling": None,
                "fasit_id": None,
                "dekker_ogsa": None,
                "begrunnelse": None,
            }
        )
        if r["status"] == "dekket":
            utkast["kildehenvisninger"].append(
                {
                    "ki_id": r["id"],
                    "gyldig": None,
                    "fanget_av_appen": k.validert[r["id"]] != "dekket",
                    "begrunnelse": None,
                }
            )
    for b in k.grunnlag.fasit.forbedringsbehov:
        utkast["behov"].append(
            {
                "behov_id": b.id,
                "forslag_indeks": None,
                "a": None,
                "b": None,
                "c": None,
                "begrunnelse": None,
            }
        )
    utkast["soknadsutkast"] = {
        "bokmal": None,
        "tittel_og_arbeidsgiver": None,
        "begrunnelse_a": None,
        "begrunnelse_b": None,
    }
    return utkast


def _celle(verdi) -> str:
    tekst = "–" if verdi is None else str(verdi)
    return tekst.replace("|", "\\|").replace("\n", " ")


def _tabell(overskrifter: list[str], rader: list[list]) -> list[str]:
    linjer = ["| " + " | ".join(overskrifter) + " |", "|" + "---|" * len(overskrifter)]
    linjer += ["| " + " | ".join(_celle(c) for c in rad) + " |" for rad in rader]
    return linjer


def _nummerert(tekst: str) -> list[str]:
    return ["```text", *(f"{n:>3}  {linje}" for n, linje in enumerate(tekst.split("\n"), 1)), "```"]


SJEKKLISTE = """## Sjekkliste for skjemaet (fylles ut av Syvert)

Reglene står i `eval/FORMAT.md` §2 og PRD §8.1. Alle `null` må erstattes. Kontrollen
(`kontroller_vurderinger.py`) stopper ellers. Hver vurdering skal ha en kort begrunnelse.

- [ ] `krav[]`: `kobling` (`funnet`, `ekstra`, `duplikat` eller `oppdiktet`), `fasit_id` (ved
  `funnet`, ellers `null`), `dekker_ogsa` (liste, `[]` hvis ikke sammenslått) og `begrunnelse`.
  Hvert fasitkrav står høyst én gang i hele skjemaet.
- [ ] `kildehenvisninger[]`: `gyldig` (manuell kontroll etter AD-8) og `begrunnelse`.
  `fanget_av_appen` er fylt ut fra appens validering og endres ikke.
- [ ] `pastander[]`: én post per påstand om utdanning, erfaring eller ferdighet i forslag
  og utkast (`kilde`, `tekst`, `cv_stotte` eller `null`, `oppdiktet` og `begrunnelse`).
  Motivasjon føres ikke opp.
- [ ] `behov[]`: `forslag_indeks` (eller `null`), `a`, `b`, `c` og `begrunnelse` per behov.
- [ ] `forslag_uten_behov[]`: hvert forslag som ikke dekker et behov (`forslag_indeks`,
  `begrunnelse`). Hvert forslag i råsvaret må stå enten i `behov[]` eller her.
- [ ] `soknadsutkast`: `bokmal`, `tittel_og_arbeidsgiver`, `begrunnelse_a` og `begrunnelse_b`.
"""


def grunnlagsark(k: kv.Kjoringsgrunnlag, evaluering: kv.Evaluering, cv_fil, annonse_fil) -> str:
    """Presentasjon av grunnlaget for vurderingen. Inneholder ingen vurderinger."""
    eid = evaluering.plan.evaluering_id
    g = k.grunnlag
    linjer = [
        f"# {k.testkombinasjon}, kjøring {k.kjoring}: grunnlag for manuell vurdering ({eid})",
        "",
        "> Laget automatisk fra loggen, råsvaret og den låste fasiten. Arket inneholder **ingen**"
        " vurderinger.",
        f"> Vurderingene føres av Syvert i `{k.filnavn}`.",
        "",
        "## Utfall og forsøk",
        "",
        f"Utfall for skjemaet: **{k.utfall}**. Siste forsøk: {k.siste_forsok}."
        f" `request_id`: `{k.request_id}`.",
        "",
        *_tabell(
            ["Forsøk", "Fase", "Utfall i loggen", "Tidspunkt", "request_id"],
            [[p.forsok, p.fase, p.utfall, p.tidspunkt, p.request_id] for p in k.forsok],
        ),
        "",
        f"## Annonsen (`{annonse_fil}`)",
        "",
        *_nummerert(g.annonse),
        "",
        f"## CV-en (`{cv_fil}`)",
        "",
        *_nummerert(g.cv),
        "",
        f"## Låst fasit (`data/fasit/{k.testkombinasjon}.json`, låst i {kv.FASIT_COMMIT})",
        "",
        *_tabell(
            ["ID", "Annonseutdrag", "Kravtype", "Status", "CV-belegg", "Begrunnelse"],
            [
                [f.id, f.annonse_utdrag, f.kravtype, f.status, f.cv_belegg, f.begrunnelse]
                for f in g.fasit.krav
            ],
        ),
        "",
        "**Forbedringsbehov i fasiten:**",
        "",
        *(
            _tabell(
                ["ID", "Fasitkrav", "CV-passasje", "Begrunnelse"],
                [[b.id, b.krav_id, b.cv_passasje, b.begrunnelse] for b in g.fasit.forbedringsbehov],
            )
            if g.fasit.forbedringsbehov
            else ["Ingen."]
        ),
        "",
    ]
    if k.utfall != "ok":
        linjer += [
            "## Råsvaret",
            "",
            f"Utfallet er `{k.utfall}`. Ingenting skal vurderes (§8.1), og skjemaet er ferdig.",
            "",
        ]
        if k.utfall == "ufullstendig_svar":
            # Råteksten vises for åpenhet i rapporten, uendret (AD-9).
            linjer += [
                f"Råteksten fra loggen (stop_reason `{k.forsok[-1].stop_reason}`):",
                "",
                "```text",
                k.forsok[-1].rasvar_tekst,
                "```",
                "",
            ]
        return "\n".join(linjer)
    linjer += [
        "## Råsvaret: krav",
        "",
        *_tabell(
            [
                "KI-ID",
                "Tekst",
                "Kravtype",
                "Status (rått)",
                "Status etter validering",
                "Kildehenvisning",
            ],
            [
                [
                    r["id"],
                    r["tekst"],
                    r["kravtype"],
                    r["status"],
                    k.validert[r["id"]],
                    r["kildehenvisning"],
                ]
                for r in k.svar["krav"]
            ],
        ),
        "",
        "## Råsvaret: forbedringsforslag",
        "",
        *_tabell(
            ["Indeks", "Type", "Krav-ID-er", "Forslag", "Begrunnelse", "CV-grunnlag"],
            [
                [
                    i,
                    f["type"],
                    ", ".join(f["krav_ider"]),
                    f["forslag"],
                    f["begrunnelse"],
                    f["cv_grunnlag"],
                ]
                for i, f in enumerate(k.svar["forslag"])
            ],
        ),
        "",
        "## Råsvaret: søknadsutkast",
        "",
        *(f"> {linje}" if linje else ">" for linje in k.svar["soknadsutkast"].split("\n")),
        "",
        SJEKKLISTE,
    ]
    return "\n".join(linjer)


def _skriv_ny(sti: Path, tekst: str) -> bool:
    """Skriver bare en ny fil. En fil som finnes, overskrives aldri."""
    try:
        with open(sti, "x", encoding="utf-8", newline="\n") as fil:
            fil.write(tekst)
    except FileExistsError:
        return False
    return True


def lag(rot: Path = ROT) -> list[str]:
    """Skriver utkastene som mangler. Gir en linje per fil som ble skrevet eller beholdt."""
    evaluering = kv.les_evaluering(rot)
    mappe = rot / evaluering.mappe
    mappe.mkdir(parents=True, exist_ok=True)
    tk = {t.id: t for t in kv.ke.les_testkombinasjoner(rot)}
    rapport = []
    for k in evaluering.kjoringer:
        t = tk[k.testkombinasjon]
        utkast = json.dumps(
            skjemautkast(k, evaluering.plan.evaluering_id), ensure_ascii=False, indent=2
        )
        filer = (
            (mappe / k.filnavn, utkast + "\n"),
            (
                mappe / k.filnavn.replace(".json", "-grunnlag.md"),
                grunnlagsark(k, evaluering, t.cv_fil, t.annonse_fil),
            ),
        )
        for sti, tekst in filer:
            skrevet = _skriv_ny(sti, tekst)
            rapport.append(f"{'skrevet' if skrevet else 'finnes, ikke endret'}: {sti.name}")
    return rapport


def main() -> int:
    try:
        rapport = lag(ROT)
    except (kv.Vurderingsfeil, fl.Loggfeil, ValueError) as feil:
        print(f"Avbrutt: {feil}")
        return 1
    print("\n".join(rapport))
    return 0


if __name__ == "__main__":
    sys.exit(main())
