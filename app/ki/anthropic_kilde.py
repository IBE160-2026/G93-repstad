"""Anthropic-adapteren: eneste produksjonsadapter bak porten `KIKilde` (AD-3).

Adapteren får klienten og fristen inn som parametre, slik at tester kan sette inn
en falsk klient. Den gjør nøyaktig ett kall per operasjon, uten nye forsøk (AD-11),
med en total frist rundt kallet. SDK-feil mappes til feiltypene i AD-10. Råsvaret
returneres uendret som `Rasvar` (AD-9, AD-20); validering skjer i AD-4-pipelinen.

Klienten opprettes bare i `lag_klient`, bare når konfigurasjonen har en nøkkel, og
alltid med eksplisitt `api_key`, `base_url`, `max_retries=0` og `timeout`. Da leser
SDK-en verken nøkkel, `ANTHROPIC_AUTH_TOKEN` eller `ANTHROPIC_BASE_URL` fra miljøet.
`lag_klient` setter SDK- og HTTP-loggerne til WARNING, slik at `ANTHROPIC_LOG=debug`
ikke logger forespørsler med brukertekst (AD-12).

Vern mot miljøet (Story 1.8):
- SDK-en leser `ANTHROPIC_CUSTOM_HEADERS`, og headerne derfra kan overstyre
  `x-api-key`, `Authorization` og `anthropic-version`. Er variabelen satt, lager
  `lag_klient` ingen klient og kaster `Oppsettfeil`.
- Klienten får en egen HTTP-klient med `trust_env=False`, så proxy-variabler som
  `HTTPS_PROXY` og `.netrc` ikke brukes. OpenTelemetry-spans er slått av.
Den som styrer miljøet eller maskinen appen kjører på, kan likevel påvirke den.

Unntak fra AD-4: adapteren gir selv `ufullstendig_svar` når svaret ikke har nøyaktig
én tekstblokk, fordi `Rasvar` krever en råtekst. All annen validering skjer i pipelinen.

Fristen avbryter det lokale kallet. Det garanterer ikke at leverandøren stopper
behandlingen eller lar være å fakturere den (AD-11).
"""

import asyncio
import logging
from typing import Any

import anthropic
from anthropic import AsyncAnthropic, DefaultAsyncHttpxClient, transform_schema
from pydantic import BaseModel

from app.core.feil import KIFeil
from app.core.kontrakt import Rasvar, ValidertKrav
from app.core.modeller import (
    SKJEMAVERSJON,
    AnalysesvarMedUtkast,
    AnalysesvarUtenUtkast,
    Soknadsutkastsvar,
)
from app.ki import prompts
from app.konfig import Konfig

BASE_URL = "https://api.anthropic.com"
FRIST_S = 60.0
# SDK-ens egen timeout er bare en ekstra sikring bak `asyncio.timeout(FRIST_S)` (AD-11).
SDK_TIMEOUT_S = 65.0
# Kredittfeil (400) gjenkjennes på teksten i feilmeldingen; Anthropic har ingen egen
# feilkode for det. Endres ordlyden, blir feilen `intern_feil` (ingen nye forsøk uansett).
_KREDITTORD = ("credit balance", "billing")
# Loggere som med `ANTHROPIC_LOG=debug` kan logge forespørsler med brukertekst.
CUSTOM_HEADERS_VARIABEL = "ANTHROPIC_CUSTOM_HEADERS"
SDK_LOGGERE = ("anthropic", "httpx2", "httpcore2", "httpx", "httpcore")


def demp_sdk_logging() -> None:
    """Setter SDK- og HTTP-loggerne til WARNING (AD-12), uansett `ANTHROPIC_LOG`."""
    for navn in SDK_LOGGERE:
        logging.getLogger(navn).setLevel(logging.WARNING)


def leverandorskjema(modell: type[BaseModel]) -> dict[str, Any]:
    """Skjemaet som sendes til leverandøren (AD-7). Pydantic er den autoritative valideringen."""
    return transform_schema(modell)


class Oppsettfeil(RuntimeError):
    """Miljøet hindrer en trygg klient. Meldingen inneholder aldri verdier fra miljøet."""


def lag_klient(konfig: Konfig) -> AsyncAnthropic | None:
    """Lager SDK-klienten, eller `None` uten nøkkel (demomodus). Aldri ved import.

    - `ANTHROPIC_CUSTOM_HEADERS` kan overstyre autorisasjonsheaderne i SDK-en; er den
      satt (lest av `Konfig`, AD-3), lages ingen klient (`Oppsettfeil`, Story 1.8).
    - Klienten får en egen HTTP-klient med `trust_env=False`, så proxy-variabler og
      `.netrc` i miljøet ikke brukes, og `open_telemetry=False` (ingen spans med tekst).
    """
    if konfig.anthropic_api_key is None:
        return None
    if konfig.anthropic_custom_headers is not None:
        raise Oppsettfeil(
            f"{CUSTOM_HEADERS_VARIABEL} er satt i miljøet eller i .env. "
            "Appen starter ikke med den, "
            "fordi den kan overstyre autorisasjonen mot AI-tjenesten. Fjern variabelen "
            "og start appen på nytt."
        )
    demp_sdk_logging()
    return AsyncAnthropic(
        api_key=konfig.anthropic_api_key.get_secret_value(),
        base_url=BASE_URL,
        max_retries=0,
        timeout=SDK_TIMEOUT_S,
        http_client=DefaultAsyncHttpxClient(trust_env=False),
        # AD-12: ingen tracing-spans med CV- eller annonsetekst, uansett
        # `ANTHROPIC_OPEN_TELEMETRY_*` eller en tracer-provider i miljøet (Story 1.8).
        open_telemetry=False,
    )


def _er_kredittfeil(feil: anthropic.APIStatusError) -> bool:
    deler = [str(feil.message)]
    if isinstance(feil.body, dict):
        indre = feil.body.get("error")
        if isinstance(indre, dict):
            deler.append(str(indre.get("message", "")))
    tekst = " ".join(deler).lower()
    return any(ord_ in tekst for ord_ in _KREDITTORD)


def mapp_feil(feil: Exception) -> KIFeil:
    """SDK-feil → feiltype i AD-10. Ukjente feil blir `intern_feil`."""
    if isinstance(feil, anthropic.APITimeoutError):
        return KIFeil("tidsavbrudd")
    if isinstance(feil, anthropic.APIConnectionError):
        return KIFeil("nettverksfeil")
    if isinstance(feil, anthropic.APIStatusError):
        status = feil.status_code
        if status in (401, 403):
            return KIFeil("ugyldig_nokkel")
        if status == 429:
            return KIFeil("kvote")
        if status == 400 and _er_kredittfeil(feil):
            return KIFeil("kvote")
        if status >= 500:  # også 529 (overbelastet)
            return KIFeil("tjenestefeil")
    return KIFeil("intern_feil")


def _heltall_eller_ukjent(verdi: object) -> int | str:
    return verdi if isinstance(verdi, int) and not isinstance(verdi, bool) else "ukjent"


class AnthropicKilde:
    """Implementerer `KIKilde` mot Anthropic Messages API."""

    def __init__(self, klient: Any, frist_s: float = FRIST_S) -> None:
        self._klient = klient
        self._frist_s = frist_s

    async def analyser(self, cv: str, annonse: str, med_utkast: bool) -> Rasvar:
        skjema = AnalysesvarMedUtkast if med_utkast else AnalysesvarUtenUtkast
        return await self._kall(prompts.analyseprompt(cv, annonse, med_utkast), skjema)

    async def lag_soknadsutkast(self, cv: str, annonse: str, krav: list[ValidertKrav]) -> Rasvar:
        kravdata = [k.model_dump(mode="json") for k in krav]
        return await self._kall(prompts.utkastprompt(cv, annonse, kravdata), Soknadsutkastsvar)

    async def _kall(self, brukerprompt: str, skjema: type[BaseModel]) -> Rasvar:
        try:
            async with asyncio.timeout(self._frist_s):
                svar = await self._klient.messages.create(
                    model=prompts.MODELL,
                    max_tokens=prompts.MAX_TOKENS,
                    thinking=prompts.THINKING,
                    system=prompts.SYSTEMPROMPT,
                    messages=[{"role": "user", "content": brukerprompt}],
                    output_config={
                        "format": {"type": "json_schema", "schema": leverandorskjema(skjema)}
                    },
                )
        except TimeoutError:
            raise KIFeil("tidsavbrudd") from None
        except anthropic.AnthropicError as feil:
            # `from None`: SDK-feilen kan inneholde svartekst og følger ikke med (AD-12).
            raise mapp_feil(feil) from None
        except Exception:
            # Uventet feil fra klienten eller skjemaet: `intern_feil` uten den opprinnelige
            # meldingen (AD-10, AD-12). `CancelledError` er ingen `Exception` og slipper
            # gjennom, slik at kansellering virker som før.
            raise KIFeil("intern_feil") from None
        return self._til_rasvar(svar)

    def _til_rasvar(self, svar: Any) -> Rasvar:
        # Råteksten hentes fra den eneste tekstblokken, ikke fra `content[0]`.
        tekstblokker = [
            b for b in (getattr(svar, "content", None) or []) if getattr(b, "type", None) == "text"
        ]
        if len(tekstblokker) != 1 or not isinstance(getattr(tekstblokker[0], "text", None), str):
            raise KIFeil("ufullstendig_svar")
        stop_reason = getattr(svar, "stop_reason", None)
        modell = getattr(svar, "model", None)
        request_id = getattr(svar, "_request_id", None)
        bruk = getattr(svar, "usage", None)
        return Rasvar(
            rasvar_tekst=tekstblokker[0].text,
            stop_reason=stop_reason if isinstance(stop_reason, str) else None,
            # Bare modellen API-et oppgir; ellers "ukjent" (AD-20), ikke den forespurte.
            modell=modell if isinstance(modell, str) and modell else "ukjent",
            promptversjon=prompts.PROMPTVERSJON,
            skjemaversjon=SKJEMAVERSJON,
            innstillinger={
                "max_tokens": prompts.MAX_TOKENS,
                "thinking": prompts.THINKING["type"],
                "frist_s": self._frist_s,
            },
            request_id=request_id if isinstance(request_id, str) and request_id else "ukjent",
            input_tokens=_heltall_eller_ukjent(getattr(bruk, "input_tokens", None)),
            output_tokens=_heltall_eller_ukjent(getattr(bruk, "output_tokens", None)),
        )
