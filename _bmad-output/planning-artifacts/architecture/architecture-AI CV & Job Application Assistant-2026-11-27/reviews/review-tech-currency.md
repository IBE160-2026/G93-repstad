---
review: tech-currency
target: ARCHITECTURE-SPINE.md (+ .memlog.md)
date: 2026-11-27
lens: "Hver vedtatt beslutning skal være kontrollert mot nett, prosjektet eller faktisk pakke – ikke hentet fra treningsdata."
verdict: 'Godkjent med endringer – versjonene i Stack-tabellen stemmer, men to API-forutsetninger (tenking og JSON-skjema) og én avhengighet (httpx) er utdatert eller feil.'
---

# Gjennomgang: teknologisk aktualitet

## Konklusjon

Alle versjonsnumre i Stack-tabellen finnes på PyPI og er nyeste utgave per 2026-11-27. Hele stacken lar seg løse sammen for Python 3.14 (`uv pip compile`, 37 pakker, ingen konflikt). Modell-ID og pris for `claude-haiku-5-5` stemmer med platform.claude.com.

Tre forhold må likevel rettes før spinen låses:

1. **Haiku 5.5 tenker som standard.** «Ingen utvidet tenking» betyr i praksis at adaptiv tenking er *på*. Det påvirker kostnad, `max_tokens` og ventetid.
2. **API-et avviser deler av et vanlig Pydantic-skjema.** Hvis «samme JSON-skjema» sendes uendret, gir `minLength` og lignende 400-feil.
3. **httpx-raden er utdatert.** Starlette 1.10 bruker `httpx2` i `TestClient`, og httpx 0.29.0 ligger utenfor Starlettes testede område.

## Metode

- PyPI JSON API (`https://pypi.org/pypi/<pakke>/json`): versjon, opplastingsdato, `requires_python`, `requires_dist` og klassifikatorer for alle rader i Stack-tabellen, i tillegg til `httpx2`, `pydantic-core`, `jiter` og `greenlet` (hjul for cp314).
- Wheel-inspeksjon (lastet ned til scratchpad, ikke installert i prosjektet): `starlette 1.10.0`, `fastapi 0.165.0`, `anthropic 2.14.0`, `pytest-playwright 0.10.0`.
- Oppløsningstest: `uv pip compile --python-version 3.14` med alle pinnede versjoner.
- Røyktest i en midlertidig venv (Python 3.14.7): `TestClient` med bare `httpx2`, `TrustedHostMiddleware`, `AsyncAnthropic(max_retries=0, timeout=60)`.
- Offisielle dokumentasjonssider: platform.claude.com (pricing, models overview, haiku-5-5 overview, structured-outputs, thinking, effort, api-and-data-retention), fastapi.tiangolo.com (testing, release notes), docs.astral.sh/uv (project config), GitHub releases (uv), endoflife.date og python.org (Python).

## Stack-tabellen kontrollert

| Rad | Spine | Funnet 2026-11-27 | Status |
| --- | --- | --- | --- |
| Python | 3.14, `requires-python >=3.13` | 3.14.10 (2026-10-25) er nyeste 3.14. 3.15.2 er nyeste stabile. 3.14 har feilrettinger til 2027-10, og 3.13 får bare sikkerhetsrettinger fra 2026-10-01. Alle avhengigheter har cp314-hjul for macOS, Windows og Linux. | OK (se L1) |
| uv | 0.13.10 | 0.13.10 (PyPI og GitHub, 2026-11-24). **Lokalt installert: 0.12.12.** | OK (se L1) |
| FastAPI | 0.165.0 | 0.165.0 (2026-11-18). Krever `starlette>=1.6.0`, `pydantic>=2.9.0` og nå også `opentelemetry-api>=1.44.0` som kjerneavhengighet. | OK (se L5) |
| Starlette | 1.10.0 | 1.10.0 (2026-10-24). Oppfyller FastAPIs `>=1.6.0`. | OK |
| Pydantic | 2.14.4 | 2.14.4 (2026-11-19), `pydantic-core==2.50.5` med cp314-hjul. | OK |
| pydantic-settings | 2.16.3 | 2.16.3 (2026-11-13), `pydantic>=2.7.0`. | OK |
| Uvicorn | 0.54.0 | 0.54.0 (2026-09-25), klassifisert for 3.14. | OK |
| anthropic | 2.14.0 | 2.14.0 (2026-11-24). `httpx2>=2,<3`, `pydantic>=1.10,<3`. | OK |
| KI-modell | `claude-haiku-5-5` | Finnes som API-ID og alias. Status «Active (latest)». 1M kontekst, 128k maks output. Står i SDK-ens `Model`-literal og ikke på listen over utfasede modeller. | OK, men se H1 |
| Pris | 0,10 / 0,50 USD per MTok ≤100k | Bekreftet på pricing-siden. Over 100k: 0,50 / 2,50. `inference_geo=us` gir 1,1x. | OK |
| pytest | 9.2.0 | 9.2.0 (2026-10-27). | OK |
| httpx | 0.29.0 «for TestClient» | 0.29.0 finnes (2026-11-26, én dag gammel), men `TestClient` bruker den ikke. | **Feil, se M1** |
| Playwright / pytest-playwright | 1.65.2 / 0.10.0 | Begge er nyeste. pytest-playwright er bare klassifisert til 3.13, men er ren Python og løses fint på 3.14. | OK (se L4) |
| Ruff | 0.17.6 | 0.17.6 (2026-11-19). | OK |

## API-påstander kontrollert

| Påstand i spine/memlog | Kilde | Resultat |
| --- | --- | --- |
| SDK-ens standard er 2 nye forsøk og 10 min timeout; `max_retries=0` er mulig | `anthropic/_constants.py`, røyktest | Bekreftet (`DEFAULT_MAX_RETRIES = 2`, `Timeout(600, connect=5)`). `AsyncAnthropic(max_retries=0, timeout=60)` fungerer. |
| Asynkron klient + `asyncio.timeout` | SDK (`AsyncAnthropic`), Python ≥3.11 | Bekreftet. |
| Strukturert output via `output_config.format` (`type: json_schema`), `output_format` er utfaset | SDK `OutputConfigParam` / `JSONOutputFormatParam`, structured-outputs-siden | Bekreftet. `create()` tar bare `output_config`. Bare `parse()` tar `output_format` (Pydantic). |
| Strukturert output tilgjengelig for Haiku 5.5 | structured-outputs, «Availability» | Bekreftet (alle modeller). |
| `stop_reason` `refusal` / `max_tokens` kan gi svar som ikke følger skjemaet | structured-outputs, «Invalid outputs» | Bekreftet, men listen i spinen er ufullstendig (M2). |
| `_request_id` på svaret | SDK `_models.py` | Bekreftet. Bare toppnivåobjektet har den, ikke `usage`. |
| Loggerne heter `anthropic` og `httpx2` | SDK `_utils/_logs.py`, httpx2 | Bekreftet. httpcore2 har egne loggere (L3). |
| `TrustedHostMiddleware`, `StaticFiles`, egen behandler for `RequestValidationError` | fastapi 0.165.0 → starlette 1.10.0 | Alle finnes som re-eksport. Interaksjon med `TestClient`: se M3. |
| pytest-playwright-fiksturer (`page`, `context`, `browser`, `browser_context_args`) | wheel 0.10.0 | Finnes. Det finnes ingen fikstur for en kjørende server (L4). |
| FastAPI `TestClient` (httpx) og SDK (httpx2) kan installeres side om side | `uv pip compile`, røyktest | Bekreftet. Antakelsen kan lukkes, men med en annen konklusjon (M1). |
| «Ingen utvidet tenking» | haiku-5-5 overview, thinking, effort | **Utdatert begrep** (H1). |
| «Det samme JSON-skjemaet sendes til modellen» | structured-outputs, «JSON Schema limitations» | **Gir 400 med vanlige Pydantic-begrensninger** (H2). |

## Funn

### H1 – Høy: Haiku 5.5 har adaptiv tenking på som standard. «Ingen utvidet tenking» skrur den ikke av

**Funn.** Ifølge modellsiden for Haiku 5.5 er adaptiv tenking på som standard, og `effort` er `medium` som standard. Tenkesiden sier at «extended thinking» er den manuelle `budget_tokens`-modusen på *eldre* modeller. På Haiku 5.5 gir `thinking: {type: "enabled", budget_tokens}` 400-feil. Uten `thinking`-felt tenker modellen adaptivt. Bare `thinking: {"type": "disabled"}` (ved effort `high` eller lavere) skrur tenking av. Spinens innstilling «ingen utvidet tenking, leverandørens standard» gir derfor *tenking på*. Det har disse følgene:

- Tenketokens faktureres som output og teller mot `max_tokens=8000`. Det gir økt risiko for `stop_reason: max_tokens` og dermed `ufullstendig_svar`.
- Kostnadsanslaget på 2 500 output-tokens per kall og budsjettkontrollen i AD-15 bygger på at modellen ikke tenker.
- Ventetiden øker mot fristen på 60 sekunder (AD-11).
- `content` kan inneholde en `thinking`-blokk før tekstblokken. Adapteren må velge blokken med `type == "text"`, ikke `content[0]` (AD-9).
- Hvis innstillingen ikke registreres, kan ikke evalueringen gjentas (NFR-12, AD-15).

**Retting.** Gjør valget eksplisitt i `app/ki/prompts.py` og i Stack-avsnittet. Anbefalt er `thinking={"type": "disabled"}`, fordi det gir lavest kostnad og forutsigbar output. Alternativet er adaptiv tenking med eksplisitt `output_config.effort` (for eksempel `"low"`) og høyere `max_tokens`. Erstatt «ingen utvidet tenking» med den faktiske parameteren. Legg `thinking` og `effort` til i modellinnstillingene som logges per forsøk (AD-15) og per demofil (AD-16). Skriv i AD-9 at råteksten er den (eneste) blokken med `type == "text"`. Oppdater verste tilfelle i budsjettkontrollen hvis tenking beholdes.

### H2 – Høy: API-et godtar ikke alle JSON Schema-begrensninger som Pydantic lager

**Funn.** AD-7 sier at «det samme JSON-skjemaet sendes til modellen». Ifølge «JSON Schema limitations» på structured-outputs-siden støtter API-et *ikke* `minLength`/`maxLength`, numeriske grenser eller `minItems` over 1. Bruk av en funksjon som ikke støttes, gir 400-feil. Pydantic-modellene med kravet «minst ett tegn som ikke er mellomrom» vil naturlig bruke `min_length=1` eller `pattern`, og `model_json_schema()` tar da med `minLength`. Spinen velger dessuten bort SDK-ens `parse()` (AD-9), som ellers ville transformert skjemaet automatisk. Resultatet kan bli at hvert ekte kall feiler med 400, og at feilen først oppdages ved første ekte kall.

Andre forhold på samme side:

- `additionalProperties` må være `false`. Pydantics `extra="forbid"` gir det, så her er det i orden.
- `str | None` gir `anyOf` med `null`, og det støttes.
- `krav_ider` med minst ett element (`minItems: 1`) er tillatt.
- Enum-verdier kan komme tilbake med feil store og små bokstaver uten at `stop_reason` viser det. Streng Pydantic fanger det som `ufullstendig_svar`, og det er riktig, men det bør være kjent.
- JSON-skjemaet bufres hos Anthropic i opptil 24 timer. Skjemaet skal derfor ikke inneholde persondata, og det gjør det ikke i dag.

**Retting.** Skriv i AD-7: «Skjemaet som sendes, lages med `anthropic.transform_schema(Modell)`. Begrensninger API-et ikke støtter, flyttes til beskrivelser. Pydantic-modellen er fortsatt den autoritative valideringen.» Legg til en enhetstest som sjekker at det sendte skjemaet ikke inneholder `minLength`, `maxLength`, `minimum`, `maximum`, `oneOf` eller `not`, og at alle objekter har `additionalProperties: false`. Velg enum-verdier som ikke bare skiller seg på store og små bokstaver (det gjør de allerede).

### M1 – Middels: httpx-raden er utdatert. `TestClient` bruker httpx2

**Funn.** `starlette/testclient.py` i 1.10.0 importerer `httpx2` først. Den faller bare tilbake til `httpx` med `StarletteDeprecationWarning` («Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead»). Starlettes `full`-ekstra pinner `httpx<0.29.0,>=0.27.0`, og spinen velger 0.29.0, som kom ut 2026-11-26. Den versjonen er altså utenfor det Starlette tester mot. FastAPIs egen testside sier fortsatt «uv add httpx». Dokumentasjonen henger etter koden, og det er sannsynligvis derfor raden ble skrevet slik. Fordi `anthropic` allerede drar inn `httpx2`, ble `httpx` aldri brukt i røyktesten: `TestClient` fungerte med bare `httpx2` og uten advarsler, også med `warnings` satt til `error`.

**Retting.** Fjern raden «httpx (for FastAPI `TestClient`) 0.29.0». Legg `httpx2` (2.16.2) eksplisitt i utviklingsgruppen, slik at testene ikke er avhengige av at SDK-en tilfeldigvis drar den inn. Lukk den foreløpige antakelsen om httpx/httpx2 side om side, med konklusjonen «bare httpx2 trengs». Endre AD-19 til «`TestClient` (httpx2)».

### M2 – Middels: `stop_reason` har flere verdier enn `refusal` og `max_tokens`

**Funn.** SDK 2.14.0 definerer `StopReason = end_turn | max_tokens | stop_sequence | tool_use | pause_turn | refusal | model_context_window_exceeded`. `model_context_window_exceeded` betyr også at svaret er avkortet. AD-4 trinn 1 sjekker bare `refusal` og `max_tokens`, så et avkortet svar av den andre typen vil gå videre til Pydantic. Der vil det trolig feile, men med feil årsak registrert i evalueringen.

**Retting.** Gjør trinn 1 til en hvitliste: bare `stop_reason == "end_turn"` går videre. Alle andre verdier, også ukjente fremtidige verdier, gir `ufullstendig_svar`, og den faktiske verdien logges i `forsok.jsonl`.

### M3 – Middels: `TrustedHostMiddleware` avviser `TestClient` som standard. Feilformatet følger ikke AD-10

**Funn.** `TestClient` bruker `base_url="http://testserver"`. Med `allowed_hosts=["127.0.0.1", "localhost"]` gir alle API-tester 400 «Invalid host header» (bekreftet i røyktest: 400 med standardverdi, 200 med `base_url="http://127.0.0.1"`). Mellomvaren svarer dessuten med ren tekst, ikke med AD-10-formatet. Det gjelder også Starlettes standardsvar for 404 og 405.

**Retting.** Skriv i AD-19 at `TestClient` opprettes med `base_url="http://127.0.0.1"` i `conftest.py`, og at testen for ugyldig Host bruker en annen vert. Avgrens AD-10 til «feil fra API-rutene (`/api/*`)», eller legg til behandlere for `StarletteHTTPException`, slik at 404 og 405 får AD-10-format. Avvisning av Host fra mellomvaren kan stå som et dokumentert unntak.

### M4 – Middels: Ny kilde om oppbevaring er ikke tatt med i personverntabellen

**Funn.** Tabellen setter oppbevaringstid til «Uavklart». Structured-outputs-siden sier at «Prompts and responses are processed with ZDR when using structured outputs». Bare JSON-skjemaet bufres, i opptil 24 timer. Retention-siden sier at innhold ikke lagres som standard, med unntak for Covered Models. Ifølge memlog er Haiku 5.5 ikke en Covered Model. Begge kildene peker mot «ikke lagret», men privacy.claude.com sier fortsatt 30 dager. Motstriden er altså ikke borte, men spinen bygger på et ufullstendig kildegrunnlag.

**Retting.** Legg structured-outputs-sidens «Data handling»-avsnitt til som kilde i tabellen og i memlog. Behold den forsiktige formuleringen: oppgi den strengeste tolkningen og at kildene er motstridende, slik spinen allerede gjør.

### L1 – Lav: Lokal uv og Python er eldre enn det spinen oppgir

**Funn.** Lokalt er uv 0.12.12 installert (2026-09-09), mens spinen oppgir 0.13.10. uv 0.12.12 tilbyr bare CPython 3.14.7, mens nyeste 3.14 er 3.14.10 (2026-10-25). Memlog sier at «3.14.7 er nyeste i uv 0.12.12 lokalt», men det viser hva den lokale uv-versjonen kjenner til, ikke hva som faktisk er nyeste.

**Retting.** Kjør `uv self update` før oppsett. Oppgi en minste uv-versjon i README, og eventuelt `required-version` under `[tool.uv]`. `.python-version = 3.14` er riktig, fordi uv da velger nyeste 3.14 det kjenner.

### L2 – Lav: `uv run cv-assistent` krever pakking, og standardoppsettet passer ikke med `app/` på toppnivå

**Funn.** Ifølge uv-dokumentasjonen installeres prosjektet med kommandoskript bare når det har et byggesystem eller `tool.uv.package = true`. uv init lager som standard et pakket prosjekt med uv_build, og der forventes modulen etter mitt kjennskap under `src/<prosjektnavn>/`. Det siste er ikke bekreftet mot dokumentasjonen i denne gjennomgangen. Spinen bruker `app/` på toppnivå.

**Retting.** Bekreft ved oppsett. Sett for eksempel `[tool.uv.build-backend] module-name = "app"` og `module-root = ""`, eller bruk `uv run python -m app` og dropp skriptnavnet. Skriv valget i kildetreavsnittet.

### L3 – Lav: httpcore2-loggerne er ikke nevnt i AD-12

**Funn.** httpx2 bruker `httpcore2` med egne loggere (`httpcore2.connection`, `httpcore2.http11` osv.). AD-12 setter bare `anthropic` og `httpx2` til `WARNING`.

**Retting.** Legg til `httpcore2` i AD-12, eller sett rotloggeren til `WARNING`. Sentinel-testen fanger uansett lekkasjer.

### L4 – Lav: pytest-playwright gir ingen fikstur for en kjørende server

**Funn.** Fiksturene `page`, `context` og `browser` finnes, men ingen som starter Uvicorn. `base_url` krever ekstraen `pytest-base-url` eller en egen fikstur. Pakken er bare klassifisert til Python 3.13, men den løses og importeres på 3.14.

**Retting.** Skriv i AD-19 at `tests/browser/conftest.py` starter Uvicorn på 127.0.0.1 med en ledig port i egen tråd eller prosess, og overstyrer `browser_context_args`/`base_url`.

### L5 – Lav: FastAPI endres raskt

**Funn.** I utgivelsesnotatene er 0.145–0.162 (oktober–november 2026) merket «Breaking Changes» flere ganger. 0.165.0 er ni dager gammel. Fra og med 0.143.4 er `httpx2` en valgfri avhengighet.

**Retting.** Spinen låser allerede versjonene i `uv.lock`. Legg til at FastAPI ikke oppgraderes i prosjektperioden uten at testene kjøres, og at `uv lock --upgrade` er et bevisst valg.

### L6 – Lav: Tokenanslaget bør kontrolleres mot Haiku 5.5-tokenizeren

**Funn.** Haiku 5.5 bruker den nyere tokenizeren, som gir om lag 30 % flere tokens enn Haiku 4.5 for samme tekst. «3–4 tegn per token» er derfor trolig optimistisk for norsk tekst.

**Retting.** Bruk token-telling (`messages.count_tokens`, som fungerer med strukturert output) på testdataene før formell evaluering, og oppdater anslaget.

### L7 – Lav: Reservemodellen er ikke kontrollert i denne gjennomgangen

OpenAI `gpt-5.4-mini` er ikke kontrollert i denne gjennomgangen. Reserven er bare dokumentert, så det har liten betydning. Merk i spinen at reserven må kontrolleres på nytt før den eventuelt tas i bruk.

## Kontrollert uten avvik

Versjonene i Stack-tabellen, unntatt httpx, er kontrollert uten avvik. Det samme gjelder disse forholdene:

- Hele stacken lar seg løse sammen for Python 3.14.
- Alle C-utvidelser har cp314-hjul for macOS, Windows og Linux.
- Modell-ID-en finnes, og prisen og 100k-grensen stemmer.
- `max_retries`, standard timeout og asynkron klient fungerer som beskrevet.
- `output_config.format` er riktig parameter, og `output_format` er utfaset.
- `_request_id` finnes på svaret.
- Loggernavnene `anthropic` og `httpx2` er riktige.
- `TrustedHostMiddleware`, `StaticFiles` og egen behandler for `RequestValidationError` finnes i FastAPI 0.165.0.
- Playwright har hjul for alle plattformer.
