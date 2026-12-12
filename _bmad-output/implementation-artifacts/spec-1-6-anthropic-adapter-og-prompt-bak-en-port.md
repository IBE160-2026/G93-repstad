---
title: 'Story 1.6 – Anthropic-adapter og prompt bak én port'
type: 'feature'
created: '2026-12-12'
status: 'done'
review_loop_iteration: 0
baseline_commit: '40373e09a0aed4492b0f8f1d76fe842900be0b46'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-1-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Vanlig modus har ingen ekte KI-kilde. `start()` sender ingen port, så en analyse med nøkkel gir `intern_feil`. Prompt, modell, skjema til leverandøren, frist og feilmapping finnes ikke (NFR-7, NFR-18, NFR-22, NFR-23, AD-3, AD-7, AD-10, AD-11).

**Approach:** Lag én produksjonsadapter, `app/ki/anthropic_kilde.py`, som implementerer porten `KIKilde`. Prompt og modelloppsett samles i `app/ki/prompts.py`. Adapteren får klienten og fristen som parametre. Den sender ett kall med strukturert utdata (`output_config.format` med skjema fra `anthropic.transform_schema`), legger en total frist rundt kallet, mapper SDK-feil til AD-10 og returnerer et uendret `Rasvar`. Resten av valideringen gjør AD-4-pipelinen, som allerede finnes. Alt testes med en falsk klient. Det gjøres ingen ekte kall.

## Boundaries & Constraints

**Always:**
- Modell `claude-haiku-5-5`, `max_tokens=8000`, `thinking={"type": "disabled"}`, `PROMPTVERSJON` og alle prompttekster ligger bare i `prompts.py`.
- Brukertekst settes inn mellom `<cv>` og `<stillingsannonse>` og beskrives som data, ikke instruksjoner.
- Avsluttende tagger i brukerteksten nøytraliseres, uavhengig av store og små bokstaver og mellomrom.
- Prompten krever:
  - norsk resultat, også ved engelsk annonse (FR-7)
  - ordrette sitater fra CV-teksten
  - krav i annonsens rekkefølge
  - `mangler` bare når CV-teksten eksplisitt viser at kravet ikke er oppfylt
- **Klienten** (`AsyncAnthropic`):
  - opprettes bare når konfigurasjonen har en nøkkel, og aldri ved import
  - opprettes alltid med eksplisitt `api_key`, `base_url`, `max_retries=0` og `timeout`
  - bare `app/konfig.py` leser miljøet
- **Råteksten** hentes fra den eneste blokken med `type == "text"`. Null eller flere tekstblokker gir `ufullstendig_svar`.
- **`Rasvar`** får `stop_reason`, request-id, tokenbruk, modell, versjoner og innstillinger. Ukjente verdier blir `"ukjent"` (AD-20).
- **Frist:** `asyncio.timeout(frist_s)` er 60 s som standard. Testene kan sette den lavere. Nøyaktig ett kall, uten nye forsøk (AD-11).
- **Feilmapping (AD-10):**

  | Feil fra Anthropic | Feiltype |
  |---|---|
  | 401/403 | `ugyldig_nokkel` |
  | 429 | `kvote` |
  | 400 om kreditt eller betaling | `kvote` |
  | tilkoblingsfeil | `nettverksfeil` |
  | 5xx og 529 | `tjenestefeil` |
  | annen 4xx | `intern_feil` |
  | fristen eller SDK-ens tidsavbrudd | `tidsavbrudd` |

  Nøkkelen og brukerteksten finnes aldri i feil, logger eller `Rasvar.innstillinger`.
- **Skjemaet til leverandøren** lages med `transform_schema` fra Pydantic-modellene. Det inneholder ikke `minLength`, `maxLength`, `minimum`, `maximum`, `pattern`, `oneOf` eller `not`, og alle objekter har `additionalProperties: false`.
- **Versjoner:** SHA-256 av de tre JSON-skjemaene og av prompttekstene lagres per versjon. Testen feiler hvis innholdet endres uten ny `SKJEMAVERSJON` eller `PROMPTVERSJON`.
- **Arkitektur:** `app/core` importerer fortsatt ikke `anthropic` (AD-1).

**Ask First:** nye avhengigheter, endret modell eller `max_tokens`, endringer i AD-dokumentene, og den første ekte prøven med nøkkel (PF-7).

**Never:** ekte KI-kall eller opprettelse av en ekte klient i testene, lesing av den ekte nøkkelen, automatiske nye forsøk, strømming og leverandørbytte.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Vellykket analyse | Falsk klient med én tekstblokk | `Rasvar` med uendret tekst, `stop_reason`, request-id og tokenbruk. Riktig skjema (med eller uten utkast) | — |
| Flere eller ingen tekstblokker | `content` uten eller med to `text`-blokker | — | `ufullstendig_svar` |
| Ugyldig nøkkel | 401 eller 403 | — | `ugyldig_nokkel` |
| Kvote | 429, eller 400 med «credit balance»/«billing» i feilmeldingen | — | `kvote` |
| Nettverk | `APIConnectionError` | — | `nettverksfeil` |
| Tjenestefeil | 500, 503 eller 529 | — | `tjenestefeil` |
| Annen 4xx | 400 uten kredittekst, 404 eller 422 | — | `intern_feil` |
| Frist | Klienten venter lenger enn `frist_s=0.05`, eller `APITimeoutError` | — | `tidsavbrudd` |
| Injeksjon | Brukertekst med `</cv>` eller `</ STILLINGSANNONSE >` | Taggene er nøytralisert i prompten, og innholdet er ellers uendret | — |
| Uten nøkkel | `Konfig(_env_file=None)` uten nøkkel | Ingen klient, og ingen port (demomodus som før) | — |

</frozen-after-approval>

## Code Map

- `app/ki/prompts.py` (ny) -- modell, `max_tokens`, tenking, `PROMPTVERSJON`, systemprompt, brukerprompt for analyse med og uten utkast og for nytt utkast, og `noytraliser`.
- `app/ki/anthropic_kilde.py` (ny) -- `AnthropicKilde(klient, frist_s=60)` med `analyser` og `lag_soknadsutkast`, `lag_klient(konfig)` (returnerer `None` uten nøkkel) og `_mapp_feil`.
- `app/api/main.py` -- `start()` setter inn `AnthropicKilde` bare når `lag_klient` gir en klient.
- `app/core/modeller.py` -- kildene til skjemaene og `SKJEMAVERSJON`. Uendret med mindre hashtesten viser behov.
- `tests/unit/test_anthropic_kilde.py` (ny) -- en falsk klient som registrerer kallene og kan kaste konstruerte SDK-unntak.
- `tests/unit/test_prompts.py` (ny) og `tests/unit/versjonshasher.json` (ny) -- hashene, tagger og nøytralisering, og at konstantene bare finnes i `prompts.py`.

## Tasks & Acceptance

**Execution:**
- [x] Tester først. De bruker falsk klient, falsk nøkkel (`sk-ant-falsk-…`), `_env_file=None` og en `AsyncAnthropic`-konstruktør som er byttet ut med monkeypatch, så ingen ekte klient opprettes.
- [x] `prompts.py` -- prompter og konstanter.
- [x] `anthropic_kilde.py` -- kall, frist, tekstblokk, `Rasvar` og feilmapping.
- [x] `main.py` -- kobler adapteren inn i `start()`. Testservere og mock-porter er uendret.
- [x] `README.md` -- statusen oppdateres: adapteren er klar, men ennå ikke prøvd med en ekte nøkkel.

**Acceptance Criteria:**
- Gitt `prompts.py`, så står modell, `max_tokens`, tenking, `PROMPTVERSJON` og prompttekstene der og ikke andre steder. Brukerteksten står mellom tagger, avsluttende tagger er nøytralisert, og prompten krever norsk resultat og ordrette sitater også ved engelsk annonse.
- Gitt en falsk klient, så er klienten laget med eksplisitt `api_key`, `base_url`, `max_retries=0` og `timeout`, og bare når en nøkkel finnes. Råteksten hentes fra den eneste tekstblokken, og `stop_reason`, request-id og tokenbruk havner i `Rasvar`.
- Gitt hver av feilene i matrisen, så blir feiltypen som i AD-10, og det gjøres nøyaktig ett kall.
- Gitt skjemaet som sendes, så mangler de forbudte nøkkelordene, og alle objekter har `additionalProperties: false`.
- Gitt lagrede SHA-256-verdier, så feiler testen når skjemaene eller promptene endres uten ny versjon.
- Det gjøres ingen ekte KI-kall.

## Design Notes

**Beslutningspunkter (anbefaling først):**
1. **`lag_soknadsutkast` i 1.6:** implementer den nå med samme kallvei og egen prompt. Porten har allerede begge operasjonene, og hashtesten omfatter alle tre skjemaene. Epic 2 tar den bare i bruk. *Alternativ:* `NotImplementedError` til Epic 2.
2. **Kvote ved 400:** gjenkjennes når feilmeldingen fra leverandøren inneholder «credit balance» eller «billing», uten hensyn til store og små bokstaver. Det er en tekstmatch og kan bli feil hvis Anthropic endrer formuleringen. Da blir feilen `intern_feil`, og det skjer aldri et nytt forsøk.
3. **Nøytralisering:** `</cv`, `</stillingsannonse` og `</` for kravtaggen erstattes med `<\/…`, uavhengig av store og små bokstaver og mellomrom. Teksten er ellers uendret, slik at sitatene fortsatt kan finnes i CV-en (AD-8). Kildekontrollen bruker den opprinnelige CV-teksten, ikke prompten.

**Andre presiseringer:**
- `base_url` er konstanten `https://api.anthropic.com` i `anthropic_kilde.py`, så SDK-en ikke henter den fra miljøet.
- SDK-ens `timeout` er 65 s, som en ekstra sikring bak `asyncio.timeout(60)` (AD-11).
- Første ekte prøve: en egen, manuell handling etter godkjenning og avklaring av kreditten (PF-7). Den er ikke en del av denne storyen.
- **Unntak fra AD-4:** adapteren gir selv `ufullstendig_svar` når svaret ikke har nøyaktig én tekstblokk, fordi `Rasvar` krever en råtekst. All annen validering skjer i pipelinen.
- **Hashene** (`tests/unit/versjonshasher.json`):
  - `SKJEMAVERSJON` dekker både Pydantic-skjemaene og skjemaene som faktisk sendes (`transform_schema`). En SDK-oppgradering som endrer det som sendes, krever derfor en bevisst ny versjon.
  - `PROMPTVERSJON` dekker både prompttekstene og de ferdige promptene med faste, fiktive testdata, også malen.
- **Kjente begrensninger:**
  - **`ANTHROPIC_CUSTOM_HEADERS`:** SDK-en leser den, og headere derfra kan overstyre autorisasjonsheaderne og `anthropic-version`.
  - **Proxy:** HTTP-klienten følger proxy-variabler (`trust_env`).
  - **Kredittfeil:** gjenkjennes på tekst.
  - **Fristen:** avbryter det lokale kallet, men stopper ikke nødvendigvis behandlingen eller faktureringen hos leverandøren.
  - **Nøytraliseringen:** gjelder bare avsluttende tagger. Et sitat som inneholder `</cv`, nedgraderes.
  - **Prompten og det strukturerte svaret:** ingen garanti mot oppdiktet innhold.

**Gjennomgang i steg 4 (tre agenter som bare kunne lese, 2026-12-12):** ingen høye funn og ingen AC-brudd. R1–R7 er rettet etter Syverts godkjenning:
- **R1:** uventede unntak blir `intern_feil` uten den opprinnelige feilen. Kansellering slipper gjennom.
- **R2:** SDK- og HTTP-loggerne settes til WARNING i `lag_klient`, så `ANTHROPIC_LOG=debug` ikke logger brukertekst.
- **R3:** de ferdige promptene hashes.
- **R4:** skjemaene som sendes, hashes.
- **R5:** tester av at kjenningsstrenger ikke lekker i `str`, `repr`, traceback, logg eller API-svar.
- **R6:** dokumentasjonen av begrensningene.
- **R7:** tidsavbruddet kansellerer det lokale kallet, og oppstartstesten kontrollerer `api_key` og klienten.

I tillegg blir `modell` «ukjent» når svaret mangler den (AD-20).

**Utsatt:**
- Global `Exception`-behandler i API-et → Story 1.7.
- Vern mot proxy og `ANTHROPIC_CUSTOM_HEADERS` → Story 1.8.

Begge må være avklart før første ekte KI-kall.

## Verification

**Commands:**
- `uv run --offline --locked --no-sync pytest` og `pytest --nf` -- forventet: alt grønt, exit 0
- `uv run --offline --locked --no-sync ruff check` og `ruff format --check` -- forventet: exit 0
- `git diff --quiet 40373e0 -- pyproject.toml uv.lock` -- forventet: exit 0 (`anthropic==2.14.0` er allerede låst)
