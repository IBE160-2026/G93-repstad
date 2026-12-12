"""Mock-port for tester og utviklingsserveren (AD-5, AD-19).

Mock-porten finnes bare i `tests/` og er aldri en modus i appen. Den gjør ingen
KI-kall og trenger ingen nøkkel. Alle data er fiktive.

Mockdataene er skrevet for hånd og brukes bare til teknisk testing. Svarene får
`metadata.kilde = "ki"` fordi de går gjennom samme flyt som vanlig modus, men
`modell` og `promptversjon` er `"mock"`. De skal aldri brukes som KI-genererte
svar i den formelle evalueringen, i resultattabellen eller som lagrede demosvar.
"""

import asyncio
import threading
import time
from pathlib import Path

from app.core.feil import KIFeil
from app.core.kontrakt import Rasvar, ValidertKrav
from app.core.modeller import SKJEMAVERSJON

MOCKDATA = Path(__file__).resolve().parent / "mockdata"

# Falsk nøkkel som gir vanlig modus i tester og utviklingsserveren. Den brukes bare
# mot mock-porten eller mot falske klienter (en `AsyncAnthropic` byttet ut med
# monkeypatch). Den når aldri en ekte klient eller nettverket.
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


VENTEFRIST_S = 5.0


class MockKilde:
    """Styrbar mock-port med samme operasjoner som `KIKilde`.

    Uten argument: gyldig råsvar fra mockdata, med eller uten utkast etter `med_utkast`,
    og `soknadsutkastsvar.json` for nytt utkast. `kall` registrerer begge operasjonene.
    `rasvar` overstyrer svaret; `feil` gjør at porten kaster `KIFeil`.
    """

    def __init__(self, rasvar: Rasvar | None = None, feil: KIFeil | None = None) -> None:
        self.rasvar = rasvar
        self.feil = feil
        self.kall: list[dict] = []
        # Settes av en test for å holde svaret tilbake (UX-tilstand S1). `None` = svar straks.
        self.vent: threading.Event | None = None
        # Sann når `vent` ikke ble frigjort innen `VENTEFRIST_S` (se `_vent_og_svar`).
        self.tidsavbrudd = False

    async def _vent_og_svar(self, standardfil: str) -> Rasvar:
        """Felles for begge operasjonene: `vent`, så `feil`, så `rasvar` eller standardsvaret."""
        if self.vent is not None:
            # Venter uten å blokkere serverens hendelsesløkke. Fristen er kortere enn
            # testserverens nedstengningsfrist. Unntaket blir et sanert 500-svar i appen
            # (Story 1.7), så tidsavbruddet registreres også i `tidsavbrudd`, og
            # testserver-fixturen gjør testen rød ved teardown. Fixturen frigjør `vent`.
            frist = time.monotonic() + VENTEFRIST_S
            while not self.vent.is_set():
                if time.monotonic() > frist:
                    self.tidsavbrudd = True
                    raise AssertionError("MockKilde.vent ble ikke frigjort innen fristen")
                await asyncio.sleep(0.01)
        if self.feil is not None:
            # Nytt unntak for hvert kall, så tracebacks ikke hoper seg opp.
            raise KIFeil(self.feil.type, self.feil.felt, self.feil.grense, self.feil.lengde)
        if self.rasvar is not None:
            return self.rasvar
        return lag_rasvar(les_mockdata(standardfil))

    async def analyser(self, cv: str, annonse: str, med_utkast: bool) -> Rasvar:
        self.kall.append({"cv": cv, "annonse": annonse, "med_utkast": med_utkast})
        filnavn = "analysesvar_med_utkast.json" if med_utkast else "analysesvar_uten_utkast.json"
        return await self._vent_og_svar(filnavn)

    async def lag_soknadsutkast(self, cv: str, annonse: str, krav: list[ValidertKrav]) -> Rasvar:
        # Kravene lagres som JSON-data, slik testene kan sammenligne dem med det som ble sendt.
        self.kall.append(
            {"cv": cv, "annonse": annonse, "krav": [k.model_dump(mode="json") for k in krav]}
        )
        return await self._vent_og_svar("soknadsutkastsvar.json")
