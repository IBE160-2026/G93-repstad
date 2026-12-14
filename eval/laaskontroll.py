"""Låsekontroll før formell evaluering (Story 4.3, NFR-10, §8.1).

`kontroller_laas(rot)` gir en liste med feil; en tom liste betyr at låsen er gyldig.
Kontrollen er uavhengig av testene og av de låste regelfilene, og bruker `hashlib`
direkte. Fasitfilene leses bare som bytes for hashing; innholdet tolkes eller sendes
aldri videre (AD-17, R4).
"""

import hashlib
import json
import re
from datetime import date
from pathlib import Path

LAASEFIL = "eval/fasit-laas.json"
REGLER = (
    "eval/FORMAT.md",
    "eval/formater.py",
    "eval/beregning.py",
    # Utvidet i Story 4.4 (godkjent av Syvert 2026-12-14): evalueringsskriptene.
    "eval/kjor_evaluering.py",
    "eval/forsokslogg.py",
    "eval/budsjett.py",
    "eval/laaskontroll.py",
    "eval/kjor_utvikling.py",
    # Utvidet i Story 4.5 (godkjent av Syvert 2026-12-14): kontroll og resultattabell.
    "eval/kontroller_vurderinger.py",
    "eval/lag_resultattabell.py",
)
SEKSJONER = {"laast", "fasit", "testdata", "regler"}
_LOKALE_FILER = re.compile(r"^(\.DS_Store|.*\.swp|.*~)$")
_SHA = re.compile(r"[0-9a-f]{64}")


def forventede_filer(rot: Path) -> dict[str, set[str]]:
    """Filene som skal være låst: fasit T1–T6, alle testdatafiler og regelfilene."""
    testdata = rot / "data" / "testdata"
    return {
        "fasit": {f"data/fasit/T{n}.json" for n in range(1, 7)},
        "testdata": {
            f.relative_to(rot).as_posix()
            for f in testdata.rglob("*")
            if f.is_file() and not _LOKALE_FILER.match(f.name)
        },
        "regler": set(REGLER),
    }


def _gyldig_dato(verdi: object) -> bool:
    if not isinstance(verdi, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", verdi):
        return False
    try:
        date.fromisoformat(verdi)
    except ValueError:
        return False
    return True


def _avvis_like_nokler(par: list[tuple[str, object]]) -> dict:
    nokler = [n for n, _ in par]
    if len(nokler) != len(set(nokler)):
        raise ValueError("like nøkler")
    return dict(par)


def kontroller_laas(rot: Path) -> list[str]:
    """Kontrollerer låsefila mot filene under `rot`. Tom liste = gyldig lås."""
    laasefil = rot / LAASEFIL
    if not laasefil.is_file():
        return [f"{LAASEFIL} mangler"]
    data = laasefil.read_bytes()
    if b"\r" in data:
        return [f"{LAASEFIL} inneholder \\r"]
    try:
        laas = json.loads(data.decode("utf-8"), object_pairs_hook=_avvis_like_nokler)
    except (UnicodeDecodeError, ValueError):
        return [f"{LAASEFIL} er ikke gyldig JSON uten like nøkler"]
    if not isinstance(laas, dict) or set(laas) != SEKSJONER:
        return [f"{LAASEFIL} skal ha nøyaktig nøklene {sorted(SEKSJONER)}"]

    feil: list[str] = []
    if not _gyldig_dato(laas["laast"]):
        feil.append("laast er ikke en gyldig dato")
    for seksjon, forventet in forventede_filer(rot).items():
        verdier = laas[seksjon]
        if not isinstance(verdier, dict):
            feil.append(f"{seksjon} er ikke et objekt")
            continue
        laast = set(verdier)
        for sti in sorted(forventet - laast):
            feil.append(f"{sti} er ikke låst")
        for sti in sorted(laast - forventet):
            feil.append(f"{sti} er låst, men hører ikke til låsen")
        for sti in sorted(laast & forventet):
            sha = verdier[sti]
            fil = rot / sti
            if not isinstance(sha, str) or not _SHA.fullmatch(sha):
                feil.append(f"{sti}: ugyldig hash")
            elif not fil.is_file():
                feil.append(f"{sti} mangler")
            elif hashlib.sha256(fil.read_bytes()).hexdigest() != sha:
                feil.append(f"{sti} er endret etter låsing")
    return feil


def laas_sha256(rot: Path) -> str:
    """SHA-256 av selve låsefila, som binder evalueringen til den låste fasiten."""
    return hashlib.sha256((rot / LAASEFIL).read_bytes()).hexdigest()
