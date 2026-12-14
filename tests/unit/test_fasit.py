"""Datatest for fasiten T1–T6 (Story 4.2, NFR-10, AD-17, PF-16).

Kravet er at fasiten skrives manuelt av Syvert (NFR-10, PF-16, akseptansekriterium 1 i
Story 4.2). Det er ikke oppfylt: hele fasiten har KI-bistand, se `eval/fasit-opphav.md`.
Testen kontrollerer bare formen mekanisk:
- formatet `f1` fra Story 4.1
- at utdragene står ordrett i CV- og annonseteksten (AD-8)
- filnavn og id-er
- kravene til fasiten samlet

Den sier ingenting om at de faglige vurderingene er riktige.

Kontroll mens fasiten skrives:

    uv run --offline --locked --no-sync pytest tests/unit/test_fasit.py -q

Så lenge `data/fasit/` bare har `.gitkeep`, hoppes testene synlig over. Finnes én fasitfil,
kreves alle seks. Testen leser bare filer; den gjør ingen KI-kall og bruker ingen nøkkel.
"""

import json
import re
from pathlib import Path

import pytest
from evalmoduler import formater
from pydantic import ValidationError

PROSJEKTROT = Path(__file__).resolve().parents[2]
FASIT = PROSJEKTROT / "data" / "fasit"
TESTDATA = PROSJEKTROT / "data" / "testdata"
TESTKOMBINASJONER = [f"T{n}" for n in range(1, 7)]
TILLATTE = {".gitkeep"} | {f"{t}.json" for t in TESTKOMBINASJONER}
# Lokale filer fra operativsystem og editor. De er ignorert i git og er ikke data.
LOKALE_FILER = re.compile(r"^(\.DS_Store|.*\.swp|.*~)$")
IKKE_LAGET = "Fasiten er ikke laget ennå: data/fasit/ har bare .gitkeep (Story 4.2, Syvert)"
# Den forventede koblingen fra testkombinasjon til CV og annonse (testkombinasjoner.json, U-10).
KOBLING = {
    "T1": ("CV1.txt", "A1.txt"),
    "T2": ("CV2.txt", "A2.txt"),
    "T3": ("CV3.txt", "A3.txt"),
    "T4": ("CV4.txt", "A4.txt"),
    "T5": ("CV5.txt", "A5.txt"),
    "T6": ("CV1.txt", "A6.txt"),
}


def filer_i_fasitmappen() -> list[str]:
    return sorted(
        f.relative_to(FASIT).as_posix()
        for f in FASIT.rglob("*")
        if f.is_file() and not LOKALE_FILER.match(f.name)
    )


def fasitfiler() -> list[str]:
    return [navn for navn in filer_i_fasitmappen() if navn != ".gitkeep"]


def krev_fasit() -> None:
    """Hopper synlig over så lenge fasiten ikke er påbegynt."""
    if not fasitfiler():
        pytest.skip(IKKE_LAGET)


def les_testkombinasjoner() -> list[dict]:
    return json.loads((TESTDATA / "testkombinasjoner.json").read_text(encoding="utf-8"))


def koblingsfeil(rader: list[dict]) -> list[str]:
    """Avvik fra nøyaktig T1–T6 med forventet CV og annonse: ekstra, manglende og like id-er,
    og feil kobling."""
    ider = [r.get("id") for r in rader]
    feil = [
        f"{i}: står flere ganger" for i in sorted({i for i in ider if ider.count(i) > 1}, key=str)
    ]
    feil += [f"{i}: ukjent testkombinasjon" for i in sorted(set(ider) - set(KOBLING), key=str)]
    feil += [f"{t}: mangler" for t in sorted(set(KOBLING) - set(ider))]
    for r in rader:
        forventet = KOBLING.get(r.get("id"))
        faktisk = (r.get("cv_fil"), r.get("annonse_fil"))
        if forventet and faktisk != forventet:
            feil.append(f"{r['id']}: {faktisk} skal være {forventet}")
    return feil


def tekstfiler() -> dict[str, tuple[Path, Path]]:
    rader = les_testkombinasjoner()
    return {r["id"]: (TESTDATA / r["cv_fil"], TESTDATA / r["annonse_fil"]) for r in rader}


def les(testkombinasjon: str) -> formater.Grunnlag:
    """`Grunnlag` for én testkombinasjon. Feilmeldingen samler alle feil i samme trinn."""
    sti = FASIT / f"{testkombinasjon}.json"
    if not sti.is_file():
        pytest.fail(f"{testkombinasjon}: {sti.name} mangler i data/fasit/")
    cv, annonse = tekstfiler()[testkombinasjon]
    try:
        return formater.les_grunnlag(sti, cv, annonse)
    except ValidationError as feil:
        linjer = [
            f"{testkombinasjon}: {'.'.join(str(d) for d in e['loc']) or '(fila)'}: {e['msg']}"
            for e in feil.errors()
        ]
        pytest.fail("\n".join(linjer), pytrace=False)
    except (ValueError, UnicodeDecodeError) as feil:
        linjer = [f"{testkombinasjon}: {del_}" for del_ in str(feil).split("; ")]
        pytest.fail("\n".join(linjer), pytrace=False)


# --- Testkombinasjonene --------------------------------------------------------------


def test_testkombinasjonene_er_noyaktig_t1_t6_med_forventet_kobling():
    """Kjøres alltid. Fasiten kontrolleres mot tekstene denne koblingen peker på."""
    feil = koblingsfeil(les_testkombinasjoner())
    assert not feil, "testkombinasjoner.json: " + "; ".join(feil)
    assert {t: (cv.name, annonse.name) for t, (cv, annonse) in tekstfiler().items()} == KOBLING


# --- Mappen ----------------------------------------------------------------------------


def test_fasitmappen_har_bare_tillatte_filer():
    """Kjøres alltid, også før fasiten er påbegynt: en fremmed fil feiler med en gang."""
    fremmede = [navn for navn in filer_i_fasitmappen() if navn not in TILLATTE]
    assert not fremmede, f"filer som ikke hører hjemme i data/fasit/: {fremmede}"


def test_alle_seks_fasitfilene_finnes_naar_fasiten_er_paabegynt():
    krev_fasit()
    mangler = [f"{t}.json" for t in TESTKOMBINASJONER if not (FASIT / f"{t}.json").is_file()]
    assert not mangler, f"fasiten er påbegynt, men disse mangler: {mangler}"


# --- Hver fasitfil ---------------------------------------------------------------------


@pytest.mark.parametrize("testkombinasjon", TESTKOMBINASJONER)
def test_fasiten_er_gyldig_og_ordrett(testkombinasjon: str):
    krev_fasit()
    grunnlag = les(testkombinasjon)
    assert grunnlag.fasit.testkombinasjon == testkombinasjon


# --- Fasiten samlet --------------------------------------------------------------------


def test_fasiten_samlet_har_mangler_ikke_oppgitt_og_forbedringsbehov():
    """Akseptansekriterium 2 i Story 4.2."""
    krev_fasit()
    fasiter = [les(t).fasit for t in TESTKOMBINASJONER]
    statuser = {k.status for f in fasiter for k in f.krav}
    feil = []
    if "mangler" not in statuser:
        feil.append("ingen annonsekrav har status mangler")
    if "ikke_oppgitt" not in statuser:
        feil.append("ingen annonsekrav har status ikke_oppgitt")
    if not any(f.forbedringsbehov for f in fasiter):
        feil.append("fasiten har ingen reelle forbedringsbehov")
    assert not feil, "; ".join(feil)
