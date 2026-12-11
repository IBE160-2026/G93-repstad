"""Porten `KIKilde` (AD-3): eneste vei til KI-tjenesten.

Begge operasjonene er asynkrone og returnerer `Rasvar`, eller kaster `KIFeil`
med en feiltype fra AD-10. Eneste produksjonsadapter blir
`app/ki/anthropic_kilde.py` (Story 1.6). Mock-porten finnes bare i `tests/`.
"""

from typing import Protocol, runtime_checkable

from app.core.kontrakt import Rasvar, ValidertKrav


@runtime_checkable
class KIKilde(Protocol):
    async def analyser(self, cv: str, annonse: str, med_utkast: bool) -> Rasvar: ...

    async def lag_soknadsutkast(
        self, cv: str, annonse: str, krav: list[ValidertKrav]
    ) -> Rasvar: ...
