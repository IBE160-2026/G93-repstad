"""Forhåndskontroll før formell kjøring og før hver gjenopptakelse (Story 4.4–4.5, M2).

Kjøres fra prosjektroten etter `git fetch` (skriptet bruker ikke nett selv):

    uv run --offline --locked --no-sync python eval/forhandskontroll.py --baseline <commit>

Sammenligner med den **godkjente implementasjonscommiten** (baselinen), ikke med HEAD, så
senere commits med bare dokumentasjon og logger er tillatt. Skriptet bare leser. Det
kontrollerer:
- ingen sporede eller usporede endringer i det beskyttede omfanget, og ingen diff mot
  baselinen der
- `HEAD` er lik `origin/main`, og baselinen er en forfar av HEAD
- låsekontrollen er grønn
- installert `anthropic`-versjon er lik versjonen i `uv.lock`
- den formelle loggen: ikke startet, eller samme lås og SDK som i planen ved gjenopptakelse

Dokumentasjon (`eval/*.md` utenom `FORMAT.md`, `.logs/`, `_bmad-output/`), `eval/logg/` og
`eval/vurderinger/` er utenfor omfanget. De gjennomgås og dokumenteres for seg.
"""

import argparse
import re
import subprocess
import sys
from importlib import metadata
from pathlib import Path

EVAL = Path(__file__).resolve().parent
ROT = EVAL.parent
for _sti in (str(EVAL), str(ROT)):
    if _sti not in sys.path:
        sys.path.insert(0, _sti)

import forsokslogg as fl  # noqa: E402
import kjor_evaluering as ke  # noqa: E402
import laaskontroll  # noqa: E402

OMFANG = (
    "app",
    "data/fasit",
    "data/testdata",
    "data/utviklingseksempler",
    ":(glob)eval/*.py",
    "eval/FORMAT.md",
    "eval/fasit-laas.json",
    "pyproject.toml",
    "uv.lock",
)


def _git(rot: Path, *args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=rot, check=True, capture_output=True, text=True
    ).stdout.strip()


def sdk_i_uv_lock(rot: Path) -> str | None:
    tekst = (rot / "uv.lock").read_text(encoding="utf-8")
    treff = re.search(r'^name = "anthropic"\nversion = "([^"]+)"', tekst, re.MULTILINE)
    return treff.group(1) if treff else None


def kontroller(rot: Path, baseline: str, installert_sdk: str | None = None) -> list[str]:
    """Alle avvik. Tom liste betyr at kontrollen er grønn."""
    feil = []
    try:
        base = _git(rot, "rev-parse", "--verify", f"{baseline}^{{commit}}")
    except subprocess.CalledProcessError:
        return [f"baselinen {baseline} finnes ikke"]
    head = _git(rot, "rev-parse", "HEAD")
    try:
        origin = _git(rot, "rev-parse", "origin/main")
    except subprocess.CalledProcessError:
        origin = None
    if head != origin:
        feil.append(f"HEAD ({head[:7]}) er ikke lik origin/main ({(origin or 'mangler')[:7]})")
    if subprocess.run(["git", "merge-base", "--is-ancestor", base, head], cwd=rot).returncode != 0:
        feil.append("baselinen er ikke en forfar av HEAD")
    status = _git(rot, "status", "--porcelain", "--untracked-files=all", "--", *OMFANG)
    for linje in status.splitlines():
        feil.append(f"endret eller usporet i omfanget: {linje.strip()}")
    diff = _git(rot, "diff", "--name-only", base, "--", *OMFANG)
    for navn in diff.splitlines():
        feil.append(f"avviker fra baselinen: {navn}")
    feil += [f"låsen: {f}" for f in laaskontroll.kontroller_laas(rot)]
    installert = installert_sdk or metadata.version("anthropic")
    lasen = sdk_i_uv_lock(rot)
    if installert != lasen:
        feil.append(f"installert anthropic {installert} er ikke lik uv.lock ({lasen})")
    logg = rot / ke.LOGGFIL
    if logg.exists():
        try:
            plan = fl.aktiv_plan(fl.Forsokslogg(logg).les())
        except fl.Loggfeil as feil_:
            return [*feil, f"den formelle loggen: {feil_}"]
        if plan is not None:
            if plan.sdk_versjon != installert:
                feil.append(f"planen har SDK {plan.sdk_versjon}, installert er {installert}")
            if plan.fasit_laas_sha256 != laaskontroll.laas_sha256(rot):
                feil.append("fasitlåsen er endret etter at planen ble skrevet")
    return feil


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Forhåndskontroll (Story 4.5).")
    parser.add_argument("--baseline", required=True, help="godkjent implementasjonscommit")
    args = parser.parse_args(argv)
    feil = kontroller(ROT, args.baseline)
    head = _git(ROT, "rev-parse", "HEAD")
    logg = ROT / ke.LOGGFIL
    tilstand = "startet (gjenopptakelse)" if logg.exists() else "ikke startet"
    print(f"Baseline: {args.baseline}  HEAD: {head}  Formell logg: {tilstand}")
    print(f"anthropic installert: {metadata.version('anthropic')}, uv.lock: {sdk_i_uv_lock(ROT)}")
    if feil:
        print("STOPP: forhåndskontrollen feilet:")
        for f in feil:
            print(f"  - {f}")
        return 1
    print("OK: forhåndskontrollen er grønn.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
