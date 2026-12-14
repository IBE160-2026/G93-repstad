"""Budsjettkontroll for den formelle evalueringen (AD-15, NFR-8, Story 4.3).

Budsjettet på 200 kr gjelder samlet API-forbruk gjennom hele prosjektet og nullstilles
aldri. Gjenværende budsjett = 200 kr − budsjettgrunnlaget (oppgitt `startforbruk`, men
aldri lavere enn det loggen allerede viser) − kostnadene som er registrert i den aktive
evalueringen.

Verste tilfelle før hvert forsøk er et **anslag, ikke en garantert øvre grense**: antall
tegn i hele forespørselen (systemprompt, brukerprompt og svarskjema) regnes som
input-tokens, og `max_tokens` som output-tokens.

Prisene er verifisert 2026-12-14 (Story 4.4) mot Anthropics offisielle prisside,
https://platform.claude.com/docs/en/about-claude/pricing: Claude Haiku 5.5
(`claude-haiku-5-5`) koster USD 0,10 per million input-tokens og USD 0,50 per million
output-tokens for prompter opptil 100 000 tokens (over det: 0,50 og 2,50). Prompten i
evalueringen er langt under grensen. Gjelder Claude API med global ruting (ingen
`inference_geo`); avgifter og valutakurs er ikke med. Endring krever Syverts godkjenning.
"""

import math

BUDSJETT_KR = 200.0
KURS_KR_PER_USD = 12.0  # Budsjettantakelse fra arkitekturen, ikke en bekreftet kurs.
PRIS_INPUT_USD_PER_MTOK = 0.10  # Verifisert 2026-12-14 (prompt ≤ 100 000 tokens).
PRIS_OUTPUT_USD_PER_MTOK = 0.50  # Verifisert 2026-12-14 (prompt ≤ 100 000 tokens).


def kostnad_kr(input_tokens: int, output_tokens: int) -> float:
    """Kostnaden i kroner for et gitt tokenforbruk."""
    if input_tokens < 0 or output_tokens < 0:
        raise ValueError("tokenforbruket kan ikke være negativt")
    usd = (
        input_tokens * PRIS_INPUT_USD_PER_MTOK + output_tokens * PRIS_OUTPUT_USD_PER_MTOK
    ) / 1_000_000
    return usd * KURS_KR_PER_USD


def anslag_input_tokens(*deler: str) -> int:
    """Anslag for input-tokens: antall tegn i alle delene av forespørselen.

    Et anslag, ikke en garantert øvre grense.
    """
    return sum(len(del_) for del_ in deler)


def verste_tilfelle_kr(input_anslag: int, max_tokens: int) -> float:
    """Anslått kostnad i verste tilfelle: input-anslaget pluss `max_tokens` som output."""
    return kostnad_kr(input_anslag, max_tokens)


def gyldig_startforbruk(verdi: float) -> float:
    """Kontrollerer `startforbruk` (kr) fra Anthropics konsoll."""
    if not isinstance(verdi, (int, float)) or isinstance(verdi, bool):
        raise ValueError("startforbruk må være et tall i kroner")
    if not math.isfinite(verdi) or verdi < 0:
        raise ValueError("startforbruk må være et endelig tall ≥ 0")
    return float(verdi)


def gjenstaende_kr(budsjettgrunnlag: float, registrerte_kostnader: list[float]) -> float:
    """200 kr − budsjettgrunnlaget − kostnadene registrert i den aktive evalueringen."""
    return BUDSJETT_KR - budsjettgrunnlag - sum(registrerte_kostnader)


def rekker(gjenstaende: float, verste_tilfelle: float) -> bool:
    """Om gjenværende budsjett dekker neste forsøk i verste tilfelle."""
    return gjenstaende >= verste_tilfelle
