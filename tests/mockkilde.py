"""Mock-port for tester og utviklingsserveren (AD-5, AD-19).

Mock-porten finnes bare i `tests/` og er aldri en modus i appen. Den gjør ingen
KI-kall og trenger ingen nøkkel. Alle data er fiktive.

Mockdataene er skrevet for hånd og brukes bare til teknisk testing. Svarene får
`metadata.kilde = "ki"` fordi de går gjennom samme flyt som vanlig modus, men
`modell` og `promptversjon` er `"mock"`. De skal aldri brukes som KI-genererte
svar i den formelle evalueringen, i resultattabellen eller som lagrede demosvar.
"""

from pathlib import Path

from app.core.feil import KIFeil
from app.core.kontrakt import Rasvar, ValidertKrav
from app.core.modeller import SKJEMAVERSJON

MOCKDATA = Path(__file__).resolve().parent / "mockdata"

# Falsk nøkkel som gir vanlig modus i tester og utviklingsserveren. Den går aldri
# videre, fordi mock-porten settes inn eksplisitt og ingen adapter lages.
FALSK_NOKKEL = "sk-ant-falsk-testnokkel-0000"


def les_mockdata(filnavn: str) -> str:
    """Leser en mockfil uendret (UTF-8, ingen linjeskiftoversettelse)."""
    with open(MOCKDATA / filnavn, encoding="utf-8", newline="") as fil:
        return fil.read()


def lag_rasvar(rasvar_tekst: str, stop_reason: str | None = "end_turn") -> Rasvar:
    return Rasvar(
        rasvar_tekst=rasvar_tekst,
        stop_reason=stop_reason,
        modell="mock",
        promptversjon="mock",
        skjemaversjon=SKJEMAVERSJON,
        innstillinger={},
        request_id="ukjent",
        input_tokens="ukjent",
        output_tokens="ukjent",
    )


class MockKilde:
    """Styrbar mock-port med samme operasjoner som `KIKilde`.

    Uten argument: gyldig råsvar fra mockdata, med eller uten utkast etter `med_utkast`.
    `rasvar` overstyrer svaret; `feil` gjør at porten kaster `KIFeil`.
    """

    def __init__(self, rasvar: Rasvar | None = None, feil: KIFeil | None = None) -> None:
        self.rasvar = rasvar
        self.feil = feil
        self.kall: list[dict] = []

    async def analyser(self, cv: str, annonse: str, med_utkast: bool) -> Rasvar:
        self.kall.append({"cv": cv, "annonse": annonse, "med_utkast": med_utkast})
        if self.feil is not None:
            # Nytt unntak for hvert kall, så tracebacks ikke hoper seg opp.
            raise KIFeil(self.feil.type, self.feil.felt, self.feil.grense, self.feil.lengde)
        if self.rasvar is not None:
            return self.rasvar
        filnavn = "analysesvar_med_utkast.json" if med_utkast else "analysesvar_uten_utkast.json"
        return lag_rasvar(les_mockdata(filnavn))

    async def lag_soknadsutkast(self, cv: str, annonse: str, krav: list[ValidertKrav]) -> Rasvar:
        raise AssertionError("lag_soknadsutkast brukes ikke i Story 1.2")
