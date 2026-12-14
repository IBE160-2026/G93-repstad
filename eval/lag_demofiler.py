"""Ekte lagrede svar til demomodus fra den formelle evalueringen (Story 4.6, AD-16).

Kjøres fra prosjektroten (krever Unix, som de andre evalueringsskriptene):

    uv run --offline --locked --no-sync python eval/lag_demofiler.py

Utvalgsregelen er fast og avhenger aldri av evalueringsresultatet:

- Bare den aktive formelle evalueringen (siste `plan` i `eval/logg/forsok.jsonl`) er med.
  Planens modell, promptversjon, skjemaversjon og innstillinger må være de samme som i
  koden. Ellers stopper skriptet. Utviklingsloggen og eldre evalueringer leses aldri.
- Per testkombinasjon velges den **første** `fullfort`-posten med `utfall == "ok"`, i
  loggrekkefølge. Senere svar velges aldri, uansett kvalitet.
- Består det valgte svaret ikke integritetskontrollen (hashen for råsvaret, CV-fila eller
  annonsefila) eller appens kontroll og pipeline (`vis_lagret`), stopper skriptet med en
  feil. Det hopper aldri videre til et senere svar.
- En testkombinasjon uten `ok` når evalueringen er ferdig, skrives til `mangler.json` med
  `evaluering_id` og `antall_forsok`, og får ingen demofil. Er evalueringen ikke ferdig,
  stopper skriptet.

Skriptet leser bare forsøksloggen og `data/testdata/`. Det leser ikke fasiten,
vurderingsskjemaene, resultattabellene eller fasitlåsen, og importerer verken porten,
adapteren eller SDK-en. Råsvaret kopieres uendret (`rasvar_tekst` er samme streng som i
loggen; JSON-escaping i fila endrer ikke den dekodede teksten).

Skrivingen skjer i to trinn. Først lages alle filene i en midlertidig kopi av datamappen,
der hver demofil kontrolleres med `vis_lagret`, og eksisterende filer sammenlignes byte for
byte. Ved enhver konflikt eller feil stopper skriptet før noe skrives. Deretter skrives hver
fil atomisk (midlertidig fil og `os.replace`). Det er atomisk per fil, **ikke** en samlet
transaksjon for alle filene: avbrytes prosessen midt i andre trinn, kan noen filer være nye
og andre mangle. En ny kjøring fullfører da, fordi innholdet er deterministisk.

Demofilene redigeres aldri manuelt. Sporing mot loggen testes i
`tests/unit/test_eval_demofiler.py`.
"""

import fcntl
import json
import os
import shutil
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path

EVAL = Path(__file__).resolve().parent
ROT = EVAL.parent
for _sti in (str(EVAL), str(ROT)):
    if _sti not in sys.path:
        sys.path.insert(0, _sti)

import forsokslogg as fl  # noqa: E402

from app.core.integritet import sha256_hex, sha256_tekst  # noqa: E402
from app.core.kontrakt import Demofil, Manglerpost  # noqa: E402
from app.core.modeller import SKJEMAVERSJON  # noqa: E402
from app.demo.innlaster import vis_lagret  # noqa: E402
from app.demo.liste import LAGREDE_SVAR, TESTDATA, Demodatafeil, les_kombinasjoner  # noqa: E402
from app.ki import prompts  # noqa: E402

LOGGFIL = "eval/logg/forsok.jsonl"
MANGLER = "mangler.json"
# Samme verdi som `FRIST_S` i adapteren. Kopien finnes fordi skriptet ikke skal importere
# adapteren eller SDK-en; en test kontrollerer at innstillingene er lik
# `kjor_evaluering.INNSTILLINGER`.
FRIST_S = 60.0


class Demofilfeil(Exception):
    """Demofilene kan ikke lages. Ingen fil er skrevet for feilen."""


def kodeversjon() -> tuple[str, str, str, dict]:
    """Modell, promptversjon, skjemaversjon og innstillinger slik de står i koden."""
    innstillinger = {
        "max_tokens": prompts.MAX_TOKENS,
        "thinking": prompts.THINKING["type"],
        "frist_s": FRIST_S,
    }
    return prompts.MODELL, prompts.PROMPTVERSJON, SKJEMAVERSJON, innstillinger


def velg(poster: list) -> tuple[fl.Planpost, dict[str, fl.Forsokpost | None]]:
    """Det første `ok`-forsøket per testkombinasjon i den aktive evalueringen, eller `None`.

    Ren funksjon av loggpostene. Kaster `Demofilfeil` når det ikke finnes noen plan, når
    koden er endret etter planen, eller når en testkombinasjon uten `ok` ikke er ferdig.
    """
    plan = fl.aktiv_plan(poster)
    if plan is None:
        raise Demofilfeil("Ingen formell evaluering i loggen (ingen plan).")
    planens = (plan.modell, plan.promptversjon, plan.skjemaversjon, plan.innstillinger)
    if planens != kodeversjon():
        raise Demofilfeil(
            f"Modell, prompt, skjema eller innstillinger i koden er endret etter "
            f"{plan.evaluering_id}. Demofilene ville bli avvist av appen."
        )
    eid = plan.evaluering_id
    stoppet = fl.stopp(poster, eid) is not None
    valgt: dict[str, fl.Forsokpost | None] = {}
    for tk in plan.testkombinasjoner:
        valgt[tk] = next(
            (
                p
                for p in fl.poster_for(poster, eid)
                if isinstance(p, fl.Forsokpost)
                and p.testkombinasjon == tk
                and p.fase == "fullfort"
                and p.utfall == "ok"
            ),
            None,
        )
        if valgt[tk] is None and not stoppet:
            for nr in range(1, plan.planlagte_kjoringer + 1):
                if not fl.kjoring_er_ferdig(fl.forsok_i_kjoring(poster, eid, tk, nr)):
                    raise Demofilfeil(f"{eid} er ikke ferdig for {tk}/{nr}.")
    return plan, valgt


def antall_forsok(poster: list, eid: str, tk: str) -> int:
    return sum(1 for (t, _k, _f) in fl.siste_per_forsok(poster, eid) if t == tk)


def demofil(post: fl.Forsokpost, plan: fl.Planpost) -> Demofil:
    """Demofilen for forsøket: loggfeltene uendret, versjonene fra planen."""
    return Demofil(
        evaluering_id=post.evaluering_id,
        testkombinasjon=post.testkombinasjon,
        kjoring=post.kjoring,
        forsok=post.forsok,
        tidspunkt=post.tidspunkt,
        modell=plan.modell,
        sdk_versjon=plan.sdk_versjon,
        promptversjon=plan.promptversjon,
        skjemaversjon=plan.skjemaversjon,
        innstillinger=dict(plan.innstillinger),
        stop_reason=post.stop_reason,
        request_id=post.request_id,
        input_tokens=post.input_tokens,
        output_tokens=post.output_tokens,
        rasvar_tekst=post.rasvar_tekst,
        sha256_rasvar=post.sha256_rasvar,
        sha256_cv=post.sha256_cv,
        sha256_annonse=post.sha256_annonse,
    )


def som_bytes(verdi: Demofil | list[Manglerpost]) -> bytes:
    """Fast form: JSON i UTF-8, `indent=2`, felt i modellens rekkefølge, ett linjeskift."""
    if isinstance(verdi, list):
        data = [p.model_dump(mode="json") for p in verdi]
    else:
        data = verdi.model_dump(mode="json")
    return (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def kontroller_integritet(post: fl.Forsokpost, datamappe: Path) -> None:
    """Hashene i det valgte forsøket mot råsvaret og testdataene. Avvik gir stopp."""
    navn = f"{post.testkombinasjon}/{post.kjoring}/{post.forsok}"
    if post.sha256_rasvar == "ukjent" or post.sha256_rasvar != sha256_tekst(post.rasvar_tekst):
        raise Demofilfeil(f"Hashen for råsvaret i {navn} stemmer ikke med loggen.")
    try:
        kombinasjon = next(
            k for k in les_kombinasjoner(datamappe) if k.oppforing.id == post.testkombinasjon
        )
    except (Demodatafeil, StopIteration) as feil:
        raise Demofilfeil(f"Testdataene for {post.testkombinasjon} kan ikke leses.") from feil
    if post.sha256_cv != sha256_hex(kombinasjon.cv_bytes):
        raise Demofilfeil(f"CV-fila for {navn} er endret etter evalueringen.")
    if post.sha256_annonse != sha256_hex(kombinasjon.annonse_bytes):
        raise Demofilfeil(f"Annonsefila for {navn} er endret etter evalueringen.")


def planlegg(rot: Path) -> dict[str, bytes]:
    """Alle filene som skal ligge i `data/lagrede-svar/`, som bytes. Skriver ingenting."""
    poster = fl.Forsokslogg(rot / LOGGFIL).les()
    plan, valgt = velg(poster)
    datamappe = rot / "data"
    filer: dict[str, bytes] = {}
    mangler: list[Manglerpost] = []
    for tk, post in valgt.items():
        if post is None:
            mangler.append(
                Manglerpost(
                    testkombinasjon=tk,
                    evaluering_id=plan.evaluering_id,
                    antall_forsok=antall_forsok(poster, plan.evaluering_id, tk),
                )
            )
            continue
        kontroller_integritet(post, datamappe)
        filer[f"{tk}.json"] = som_bytes(demofil(post, plan))
    if mangler:
        filer[MANGLER] = som_bytes(mangler)
    _kontroller_i_appen(datamappe, filer, [tk for tk, p in valgt.items() if p is not None])
    return filer


def _kontroller_i_appen(datamappe: Path, filer: dict[str, bytes], ider: list[str]) -> None:
    """Hver planlagte demofil gjennom appens egen kontroll og pipeline (`vis_lagret`) i en
    midlertidig kopi av datamappen, før noe skrives i den ekte."""
    with tempfile.TemporaryDirectory() as midlertidig:
        kopi = Path(midlertidig) / "data"
        shutil.copytree(datamappe / TESTDATA, kopi / TESTDATA)
        (kopi / LAGREDE_SVAR).mkdir()
        for navn, data in filer.items():
            (kopi / LAGREDE_SVAR / navn).write_bytes(data)
        for tk in ider:
            try:
                resultat = vis_lagret(tk, kopi)
            except Exception as feil:
                raise Demofilfeil(
                    f"{tk} består ikke appens kontroll ({type(feil).__name__})."
                ) from feil
            if resultat.metadata.kilde != "lagret" or resultat.metadata.testkombinasjon != tk:
                raise Demofilfeil(f"{tk} gir uventede metadata i appen.")


def kontroller_eksisterende(mappe: Path, filer: dict[str, bytes]) -> list[str]:
    """Konflikter med det som allerede ligger i mappen. Bare `.gitkeep` og like filer er
    lov; en annen fil med samme navn, eller en `T*.json`/`mangler.json` som ikke skal
    finnes, er en konflikt."""
    konflikter = []
    for sti in sorted(mappe.iterdir()) if mappe.exists() else []:
        if sti.name == ".gitkeep":
            continue
        if sti.is_symlink() or not sti.is_file():
            konflikter.append(f"{sti.name}: ikke en vanlig fil")
        elif sti.name not in filer:
            konflikter.append(f"{sti.name}: skal ikke finnes")
        elif sti.read_bytes() != filer[sti.name]:
            konflikter.append(f"{sti.name}: annet innhold")
    return konflikter


def _skriv_atomisk(sti: Path, data: bytes) -> None:
    fd, midlertidig = tempfile.mkstemp(dir=sti.parent, prefix=f".{sti.name}.", suffix=".tmp")
    try:
        os.fchmod(fd, 0o644)
        with os.fdopen(fd, "wb") as fil:
            fil.write(data)
            fil.flush()
            os.fsync(fil.fileno())
        os.replace(midlertidig, sti)
    except BaseException:
        Path(midlertidig).unlink(missing_ok=True)
        raise


@contextmanager
def _eneste_kjoring(rot: Path):
    """Samme lås som evalueringsskriptet (flock på `eval/`): demofilene lages aldri mens en
    evaluering skriver i loggen."""
    mappe = os.open(rot / "eval", os.O_RDONLY)
    try:
        try:
            fcntl.flock(mappe, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise Demofilfeil("En evaluering kjører. Prøv igjen når den er ferdig.") from None
        yield
    finally:
        os.close(mappe)


def lag(rot: Path = ROT) -> tuple[list[str], list[str]]:
    """Lager demofilene. Gir (skrevne filer, uendrede filer). Kaster `Demofilfeil`."""
    with _eneste_kjoring(rot):
        filer = planlegg(rot)
        mappe = rot / "data" / LAGREDE_SVAR
        konflikter = kontroller_eksisterende(mappe, filer)
        if konflikter:
            raise Demofilfeil("Eksisterende filer stemmer ikke: " + "; ".join(konflikter))
        mappe.mkdir(parents=True, exist_ok=True)
        skrevet, uendret = [], []
        for navn, data in filer.items():
            sti = mappe / navn
            if sti.exists():
                uendret.append(navn)
                continue
            _skriv_atomisk(sti, data)
            skrevet.append(navn)
        return skrevet, uendret


def main() -> int:
    try:
        skrevet, uendret = lag(ROT)
    except (Demofilfeil, fl.Loggfeil) as feil:
        print(f"Avbrutt: {feil}")
        return 2
    for navn in skrevet:
        print(f"Skrevet: data/lagrede-svar/{navn}")
    for navn in uendret:
        print(f"Uendret: data/lagrede-svar/{navn}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
