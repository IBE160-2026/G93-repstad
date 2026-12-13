"""Forventede demotekster for Story 3.5, ordrett fra EXPERIENCE.md (P8 i steg 4).

Brukes både av nettlesertestene (`tests/browser/test_vis_lagret.py`) og av enhetstesten
som kontrollerer tekstene mot EXPERIENCE.md (`tests/unit/test_demotekster.py`), uten at
enhetstestene trenger Playwright.
"""

METADATA_T1 = (
    "Lagret svar, ikke fasit. T1 · Kjøring 1 · Modell: testfixture-ikke-en-modell · "
    "Promptversjon: p2 · Dato: 2026-12-13"
)
KREVER = "Krever vanlig modus med API-nøkkel."
MANGLER_T5 = (
    "Det finnes ikke noe gyldig lagret svar for T5. Evalueringen ga ikke et gyldig og "
    "fullstendig svar for denne testkombinasjonen. Se resultattabellen i repoet."
)
UGYLDIG_T3 = (
    "Det lagrede svaret for T3 kan ikke vises fordi fila ikke bestod kontrollen. Velg en "
    "annen testkombinasjon, eller hent filene på nytt fra repoet (se README)."
)
INGEN_KONTAKT = (
    "Nettleseren fikk ikke kontakt med appen. Sjekk at appen fortsatt kjører i terminalen, "
    "og prøv igjen."
)
FEIL_I_APPEN = (
    "Det oppstod en feil i appen. Kommer feilen tilbake, start appen på nytt slik README beskriver."
)
DIALOG_TITTEL = "Erstatte søknadsutkastet ditt?"
DIALOG_TEKST = (
    "Du har endret søknadsutkastet. Et nytt utkast erstatter teksten din, og endringene "
    "dine går tapt."
)
