"""Demotekstene i Story 3.5 er ordrett fra EXPERIENCE.md (sporbarhet, UX-DR25–27).

Nettlesertestene i `tests/browser/test_vis_lagret.py` kontrollerer at siden viser tekstene i
`tests/demotekster.py`; denne testen kontrollerer at de samme tekstene står i EXPERIENCE.md,
på riktig sted (fet skrift og plassholderne `T{n}` osv. tatt hensyn til). EXPERIENCE.md
leses bare.
"""

from pathlib import Path

import demotekster as d

PROSJEKTROT = Path(__file__).resolve().parents[2]
UX = (
    PROSJEKTROT
    / "_bmad-output"
    / "planning-artifacts"
    / "ux-designs"
    / "ux-AI CV & Job Application Assistant-2026-11-11"
    / "EXPERIENCE.md"
)


def experience() -> str:
    assert UX.is_file(), f"EXPERIENCE.md mangler: {UX}"
    return UX.read_text(encoding="utf-8").replace("**", "")


def rad(forste_celle: str) -> str:
    """Tabellraden i EXPERIENCE.md som starter med `forste_celle`."""
    treff = [
        linje for linje in experience().splitlines() if linje.startswith(f"| {forste_celle} |")
    ]
    assert len(treff) == 1, f"fant {len(treff)} rader for {forste_celle!r}"
    return treff[0]


def test_demofeiltekstene_er_ordrett():
    assert f"«{d.UGYLDIG_T3.replace('T3', 'T{n}')}»" in rad("Lagret svar kan ikke vises")
    assert f"«{d.MANGLER_T5.replace('T5', 'T{n}')}»" in rad("Ingen gyldig lagret svar")
    assert d.KREVER in rad("Deaktivert i demo")


def test_metadatalinjen_er_ordrett():
    mal = (
        d.METADATA_T1.replace("T1", "T{n}")
        .replace("Kjøring 1", "Kjøring {k}")
        .replace("testfixture-ikke-en-modell", "{modell}")
        .replace("Promptversjon: p2", "Promptversjon: {versjon}")
        .replace("2026-12-13", "{ÅÅÅÅ-MM-DD}")
    )
    assert f"«{mal}»" in rad("Metadata i demo")


def test_dialogteksten_er_den_samme_som_i_m2():
    """EXPERIENCE.md bruker dialog D både for nytt utkast og for «Vis analyse» i M2."""
    assert f"Tittel «{d.DIALOG_TITTEL}» · «{d.DIALOG_TEKST}»" in rad("Dialog (FR-11)")


def test_tekstene_uten_egen_demorad_er_andre_setning_i_riktig_rad():
    """Beslutningspunkt 3: ingen egen demotekst; andre setning i AD-10-raden for typen."""
    assert f"«Analysen ble ikke fullført. {d.INGEN_KONTAKT}»" in rad("Ingen kontakt med appen")
    assert f"«Analysen ble ikke fullført. {d.FEIL_I_APPEN}»" in rad("Feil i appen")
