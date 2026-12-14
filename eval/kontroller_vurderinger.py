"""Kontroll av Syverts vurderingsskjemaer mot loggen, råsvaret og fasiten (Story 4.5, D3).

Kjøres fra prosjektroten (krever Unix, som de andre evalueringsskriptene):

    uv run --offline --locked --no-sync python eval/kontroller_vurderinger.py

Kontrollen gjør ingen faglige vurderinger. Den sjekker bare at hvert skjema er bundet til
riktig evaluering, kjøring, forsøk, råsvar og låst fasit, og at det dekker hele råsvaret
(`eval/FORMAT.md`, «Fullstendighet mot råsvaret»). Ethvert avvik gir stopp: da lages ingen
resultattabell, og ingenting kan presenteres som bestått (§8.1).

Gjenbruker `formater.py` (skjemamodellen og fasitkontrollen), `forsokslogg.py` (loggen),
`laaskontroll.py` og appens `behandle_rasvar` (statusen etter validering, AD-4, AD-8).
"""

import json
import sys
from dataclasses import dataclass
from datetime import date
from pathlib import Path

EVAL = Path(__file__).resolve().parent
ROT = EVAL.parent
for _sti in (str(EVAL), str(ROT)):
    if _sti not in sys.path:
        sys.path.insert(0, _sti)

import formater  # noqa: E402
import forsokslogg as fl  # noqa: E402
import kjor_evaluering as ke  # noqa: E402
import laaskontroll  # noqa: E402

from app.core.feil import KIFeil  # noqa: E402
from app.core.kontrakt import Metadata, Rasvar  # noqa: E402
from app.core.modeller import AnalysesvarMedUtkast  # noqa: E402
from app.core.pipeline import behandle_rasvar  # noqa: E402

VURDERINGER = "eval/vurderinger"
# Commiten der fasiten ble låst (Story 4.2). Hashene står i `eval/fasit-laas.json`.
FASIT_COMMIT = "8d3c07f"
# Utfall i loggen som er tekniske feil (ikke vurdert, eget skjema bare for kjøringen).
VURDERBARE = ("ok", "ufullstendig_svar")


class Vurderingsfeil(Exception):
    """Evalueringen kan ikke vurderes ennå, eller grunnlaget er ikke til å stole på."""


@dataclass(frozen=True)
class Kjoringsgrunnlag:
    """Det mekaniske grunnlaget for ett skjema, hentet fra loggen, råsvaret og fasiten."""

    testkombinasjon: str
    kjoring: int
    forsok: list  # alle forsøk i kjøringen (siste post per forsøk), i rekkefølge
    utfall: str  # skjemaets utfall: ok, ufullstendig_svar eller ikke_gjennomfort
    siste_forsok: int
    request_id: str
    rasvar_sha256: str | None
    svar: dict | None  # tolket råsvar ved `ok`
    validert: dict[str, str] | None  # ki_id -> status etter appens validering, ved `ok`
    grunnlag: formater.Grunnlag

    @property
    def filnavn(self) -> str:
        return f"{self.testkombinasjon}-k{self.kjoring}.json"


@dataclass(frozen=True)
class Evaluering:
    plan: fl.Planpost
    poster: list
    stopp: fl.Stopppost | None
    kjoringer: list[Kjoringsgrunnlag]

    @property
    def mappe(self) -> str:
        return f"{VURDERINGER}/{self.plan.evaluering_id}"


def _validerte_statuser(post, plan: fl.Planpost, cv: str, kjoring: int) -> dict[str, str]:
    """Statusen per krav etter appens validering, med samme vei som i evalueringen."""
    rasvar = Rasvar(
        rasvar_tekst=post.rasvar_tekst,
        stop_reason=post.stop_reason,
        modell=plan.modell,
        promptversjon=plan.promptversjon,
        skjemaversjon=plan.skjemaversjon,
        innstillinger={},
        request_id=post.request_id,
        input_tokens=post.input_tokens,
        output_tokens=post.output_tokens,
    )
    resultat = behandle_rasvar(
        rasvar,
        cv,
        AnalysesvarMedUtkast,
        Metadata(
            kilde="ki",
            modell=plan.modell,
            promptversjon=plan.promptversjon,
            skjemaversjon=plan.skjemaversjon,
            testkombinasjon=post.testkombinasjon,
            kjoring=kjoring,
            dato=date.today().isoformat(),
        ),
    )
    return {k.id: k.status for k in resultat.krav}


def les_evaluering(rot: Path = ROT) -> Evaluering:
    """Den aktive formelle evalueringen, klar til vurdering. Kaster `Vurderingsfeil`."""
    feil = laaskontroll.kontroller_laas(rot)
    if feil:
        raise Vurderingsfeil("Låsekontrollen feilet: " + "; ".join(feil))
    poster = fl.Forsokslogg(rot / ke.LOGGFIL).les()
    plan = fl.aktiv_plan(poster)
    if plan is None:
        raise Vurderingsfeil("Den formelle evalueringen er ikke startet (ingen plan i loggen).")
    if plan.fasit_laas_sha256 != laaskontroll.laas_sha256(rot):
        raise Vurderingsfeil("Fasitlåsen er endret etter at planen ble skrevet.")
    eid = plan.evaluering_id
    stopp = fl.stopp(poster, eid)
    tk = {t.id: t for t in ke.les_testkombinasjoner(rot)}
    kjoringer = []
    uferdige = []
    for navn in plan.testkombinasjoner:
        t = tk[navn]
        cv, sha_cv = ke.les_tekst(rot, t.cv_fil)
        annonse, sha_annonse = ke.les_tekst(rot, t.annonse_fil)
        grunnlag = formater.les_grunnlag(
            rot / "data" / "fasit" / f"{navn}.json",
            rot / "data" / "testdata" / t.cv_fil,
            rot / "data" / "testdata" / t.annonse_fil,
        )
        for nr in range(1, plan.planlagte_kjoringer + 1):
            forsok = fl.forsok_i_kjoring(poster, eid, navn, nr)
            if not fl.kjoring_er_ferdig(forsok) and stopp is None:
                uferdige.append(f"{navn}/{nr}")
                continue
            for p in forsok:
                if (p.sha256_cv, p.sha256_annonse) != (sha_cv, sha_annonse):
                    raise Vurderingsfeil(f"{navn}/{nr}: testdataene er endret etter kjøringen")
            siste = forsok[-1] if forsok else None
            utfall = "ikke_gjennomfort"
            if siste is not None and siste.fase == "fullfort" and siste.utfall in VURDERBARE:
                utfall = siste.utfall
            svar = validert = None
            rasvar_sha = None
            if utfall in VURDERBARE:
                if siste.sha256_rasvar == "ukjent":
                    raise Vurderingsfeil(f"{navn}/{nr}: råsvaret mangler i loggen")
                rasvar_sha = siste.sha256_rasvar
                if formater.sha256(siste.rasvar_tekst.encode("utf-8")) != rasvar_sha:
                    raise Vurderingsfeil(f"{navn}/{nr}: råsvaret stemmer ikke med hashen")
            if utfall == "ok":
                svar = json.loads(siste.rasvar_tekst)
                try:
                    validert = _validerte_statuser(siste, plan, cv, nr)
                except KIFeil as feil_:
                    raise Vurderingsfeil(
                        f"{navn}/{nr}: råsvaret med utfall ok består ikke valideringen ({feil_})"
                    ) from None
            kjoringer.append(
                Kjoringsgrunnlag(
                    testkombinasjon=navn,
                    kjoring=nr,
                    forsok=forsok,
                    utfall=utfall,
                    siste_forsok=siste.forsok if siste else 1,
                    request_id=siste.request_id if siste else "ukjent",
                    rasvar_sha256=rasvar_sha,
                    svar=svar,
                    validert=validert,
                    grunnlag=grunnlag,
                )
            )
    if uferdige:
        raise Vurderingsfeil(
            "Evalueringen er ikke ferdig, gjenoppta den før vurdering: " + ", ".join(uferdige)
        )
    return Evaluering(plan, poster, stopp, kjoringer)


def kontroller_skjema(skjema: formater.Evalueringsskjema, k: Kjoringsgrunnlag, eid: str) -> list:
    """Bindingen og fullstendigheten for ett skjema. Tom liste betyr i orden."""
    feil = list(formater.kontroller_skjema_mot_fasit(skjema, k.grunnlag))
    forventet = {
        "evaluering_id": eid,
        "forsok": k.siste_forsok,
        "request_id": k.request_id,
        "rasvar_sha256": k.rasvar_sha256,
        "utfall": k.utfall,
    }
    for felt, verdi in forventet.items():
        if getattr(skjema, felt) != verdi:
            feil.append(f"{felt} er {getattr(skjema, felt)!r}, loggen gir {verdi!r}")
    if k.utfall != "ok" or skjema.utfall != "ok":
        return feil
    ra_krav = {r["id"]: r for r in k.svar["krav"]}
    vurdert = {v.ki_id: v for v in skjema.krav}
    for ki_id in sorted(set(ra_krav) - set(vurdert)):
        feil.append(f"kravet {ki_id} i råsvaret er ikke vurdert")
    for ki_id in sorted(set(vurdert) - set(ra_krav)):
        feil.append(f"kravet {ki_id} finnes ikke i råsvaret")
    for ki_id in sorted(set(vurdert) & set(ra_krav)):
        v, r = vurdert[ki_id], ra_krav[ki_id]
        if v.ki_kravtype != r["kravtype"] or v.ki_status != r["status"]:
            feil.append(f"{ki_id}: ki_kravtype eller ki_status er ikke som i råsvaret")
        if v.ki_status_validert != k.validert[ki_id]:
            feil.append(f"{ki_id}: ki_status_validert er ikke som etter appens validering")
    antall = len(k.svar["forslag"])
    plassert = [b.forslag_indeks for b in skjema.behov if b.forslag_indeks is not None]
    plassert += [f.forslag_indeks for f in skjema.forslag_uten_behov]
    for indeks in sorted(set(plassert)):
        if indeks >= antall:
            feil.append(f"forslag {indeks} finnes ikke (råsvaret har {antall} forslag)")
    for indeks in sorted(set(range(antall)) - set(plassert)):
        feil.append(f"forslag {indeks} er verken knyttet til et behov eller ført uten behov")
    return feil


def kontroller(rot: Path = ROT) -> tuple[list[str], Evaluering | None, dict]:
    """Alle avvik, evalueringen og de godkjente skjemaene (`Tn-k<n>` -> skjema)."""
    try:
        evaluering = les_evaluering(rot)
    except (Vurderingsfeil, fl.Loggfeil, ValueError) as feil:
        return [str(feil)], None, {}
    mappe = rot / evaluering.mappe
    feil: list[str] = []
    skjemaer = {}
    forventet = {k.filnavn: k for k in evaluering.kjoringer}
    funnet = sorted(p.name for p in mappe.glob("*.json")) if mappe.is_dir() else []
    for navn in funnet:
        if navn not in forventet:
            feil.append(f"{navn}: uventet skjema (ikke en planlagt kjøring)")
    for navn, k in forventet.items():
        sti = mappe / navn
        if not sti.is_file():
            feil.append(f"{navn}: skjemaet mangler")
            continue
        try:
            skjema = formater.les_skjema(sti)
        except ValueError as feil_:
            # Også `null` igjen i et vurderingsfelt: skjemaet er ikke ferdig utfylt. Bare
            # feltstiene vises, ikke verdiene.
            if hasattr(feil_, "errors"):
                steder = sorted(
                    {
                        f"{'.'.join(map(str, e['loc'])) or 'skjemaet'} ({e['msg']})"
                        for e in feil_.errors()
                    }
                )
                detalj = "; ".join(steder)
            else:
                detalj = str(feil_)
            feil.append(f"{navn}: ikke ferdig utfylt eller ugyldig: {detalj}")
            continue
        avvik = kontroller_skjema(skjema, k, evaluering.plan.evaluering_id)
        feil.extend(f"{navn}: {a}" for a in avvik)
        if not avvik:
            skjemaer[navn] = skjema
    return feil, evaluering, skjemaer


def main() -> int:
    feil, evaluering, skjemaer = kontroller(ROT)
    if feil:
        print("STOPP: vurderingene kan ikke brukes ennå:")
        for f in feil:
            print(f"  - {f}")
        return 1
    print(
        f"OK: {len(skjemaer)} skjemaer for {evaluering.plan.evaluering_id}"
        " er bundet og fullstendige."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
