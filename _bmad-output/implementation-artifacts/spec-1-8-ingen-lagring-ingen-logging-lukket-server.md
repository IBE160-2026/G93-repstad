---
title: 'Story 1.8 – Ingen lagring, ingen logging og en lukket lokal server'
type: 'feature'
created: '2026-12-12'
status: 'done'
review_loop_iteration: 0
baseline_commit: 'c65b1e287224ffaf452fd47ec9734327feed360c'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-1-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:**
- **Serveren:** bare det sanerte 500-svaret har sikkerhetsheaderne. Det finnes ingen kontroll av Host, `Content-Type`, `Origin` eller `Sec-Fetch-Site`, og ingen øvre grense for størrelsen på forespørsler. En annen nettside kan dermed prøve å bruke den lokale serveren og nøkkelen (AD-13).
- **SDK-en:** leser `ANTHROPIC_CUSTOM_HEADERS`, som kan overstyre autorisasjonsheaderne, og følger proxy-variabler (`trust_env`). Begge må være avklart før første ekte KI-kall (fra Story 1.6).
- **Rekkefølgen:** `FangUventet` må ligge ytterst av appens egne mellomvarelag (fra Story 1.7).
- **Tester mangler for:** lekkasje gjennom den ekte adapteren, lagring i nettleseren, tilbake og fram (bfcache), og injeksjonstekst.

**Approach:**
- **Én modul, `app/api/sikkerhet.py`:**
  - den felles konstanten `SIKKERHETSHEADERE`
  - mellomvaren `Sikkerhetsheadere`
  - forespørselsvakten `Foresporselsvakt` (Content-Type, Origin, Sec-Fetch-Site og størrelse)
  - en funksjon som registrerer lagene i fast rekkefølge, med `FangUventet` sist, altså ytterst
- **`lag_klient`:** gir SDK-en en egen HTTP-klient med `trust_env=False`, og nekter å lage klienten når `ANTHROPIC_CUSTOM_HEADERS` er satt.
- **Tester:** samlet i `tests/api/test_sikkerhet.py` og `tests/browser/test_lagring.py`. Det statiske søket utvides.
- **README:** beskriver appens lokale håndtering atskilt fra KI-leverandørens behandling (PF-12), som risikoreduserende tiltak og ikke garantier.

## Boundaries & Constraints

**Always:**
- **Lag, fra ytterst til innerst:**
  1. `FangUventet`
  2. `Sikkerhetsheadere`
  3. `TrustedHostMiddleware` (godtar `127.0.0.1` og `localhost`, fra Starlette, ingen ny avhengighet)
  4. `Foresporselsvakt`
  5. rutene

  En test kontrollerer rekkefølgen (`app.user_middleware`).
- **Headere på alle svar:** alle svar, også 404, 400 for ugyldig Host og det sanerte 500-svaret, får CSP, `nosniff` og `no-referrer` etter AD-13, og `Cache-Control: no-store` (se beslutningspunkt 2). Verdiene hentes fra én konstant.
- **Forespørselsvakten:** gjelder alle metoder utenom GET, HEAD og OPTIONS. Den avviser med 400 `ugyldig_foresporsel` (AD-10-form) før kroppen leses når
  - `Content-Type` mangler eller ikke er `application/json` (parametre som `charset` er tillatt)
  - `Origin` finnes og ikke er `http://<Host>`
  - `Sec-Fetch-Site` er `cross-site`
  - `Content-Length` er over `MAKS_BYTE` (1 MiB, mange ganger det største gyldige innholdet)

  Vakten teller også bytene i selve kroppen, så grensen gjelder uten `Content-Length` (chunked). Sikkerheten bygger ikke på FastAPIs `max_body_size` (den finnes i 0.165, men svarer 413 utenfor AD-10).
- **Ugyldig Host:** gir ren tekst etter AD-13. Legitim bruk fra `http://127.0.0.1:<port>` og `http://localhost:<port>` virker, og det gjør også `TestClient`.
- **SDK-en:**
  - klienten får `http_client=DefaultAsyncHttpxClient(trust_env=False)`, så proxy-variabler og `.netrc` ignoreres
  - er `ANTHROPIC_CUSTOM_HEADERS` satt, stopper `start()` med en kort melding uten verdien (beslutningspunkt 1)
  - `ANTHROPIC_BASE_URL` og `ANTHROPIC_AUTH_TOKEN` er allerede uten virkning
- **Lekkasjetest (AD-12):** en kjenningsstreng i CV-teksten og en falsk nøkkel sendes gjennom den ekte adapteren med falsk klient, for alle feiltypene i AD-10, uventet unntak og 422. Testen kontrollerer svar, `caplog` og `capfd`. Den kontrollerer også at loggerne `anthropic`, `httpx2` og `httpcore2` står på WARNING.
- **Nettleseren:**
  - etter omlasting og etter tilbake/fram til siden er tekst, resultater og bekreftelse borte (S0)
  - `localStorage`, `sessionStorage`, IndexedDB og cookies er tomme
  - injeksjonstekst i alle tekstfelt i et mock-råsvar vises bokstavelig
- **Statisk søk i `web/`:**
  - ingen `innerHTML`, `outerHTML`, `insertAdjacentHTML` eller `document.write`
  - ingen `console.`
  - ingen lagrings-API-er (`localStorage`, `sessionStorage`, `indexedDB`, `document.cookie`)
  - ingen inline-skript, inline-stil eller `on*=`
- **Små restpunkter som tas med:**
  - **Enslig surrogathalvdel:** gir 400 `ugyldig_foresporsel`.
  - **`BaseExceptionGroup`:** vanlige unntak i en gruppe gir 500 `intern_feil`. Kansellering og andre `BaseException` kastes videre, så nedstengning virker.
  - **Ugyldig UTF-8 i kroppen:** gir 400.
  - **Avkortet svar:** ugyldig JSON er testet, en faktisk avkortet HTTP-respons er ikke. Punktet står åpent.

**Ask First:** endring av grenser eller feiltyper, nye avhengigheter, endringer i planleggingsdokumentene.

**Never:** ekte KI-kall, lesing av en ekte nøkkel, CORS-mellomvare, `bypass_csp` i tester, og påstander i README om garantier for sikkerhet eller personvern.

## I/O & Edge-Case Matrix

| Scenario | Input | Forventet |
|---|---|---|
| Ugyldig Host | `Host: evil.example` | 400 i ren tekst, med sikkerhetsheadere |
| Feil Content-Type | POST med `text/plain` eller uten `Content-Type` | 400 `ugyldig_foresporsel`, og porten kalles ikke |
| Fremmed Origin | `Origin: http://evil.example` eller `null` | 400 `ugyldig_foresporsel` |
| Cross-site | `Sec-Fetch-Site: cross-site` | 400 `ugyldig_foresporsel` |
| Legitim bruk | `application/json; charset=utf-8`, eget opphav, `same-origin` | 200 |
| For stor kropp | `Content-Length` over 1 MiB | 400 `ugyldig_foresporsel` før kroppen leses |
| Statiske stier | `/.env`, `/data/fasit/T1.json`, `/../.env`, `/%2e%2e/.env` | 404 |
| Custom headers | `ANTHROPIC_CUSTOM_HEADERS` satt ved oppstart | `start()` stopper med en melding uten verdien. Ingen klient lages |
| Proxy | `HTTPS_PROXY` satt | Klientens transport har ingen proxy (`trust_env=False`) |
| Tilbake/fram | analyse → annen side → tilbake | S0: tomme felt, bekreftelsen fjernet, ingen resultater |

</frozen-after-approval>

## Code Map

- `app/api/sikkerhet.py` (ny): `SIKKERHETSHEADERE`, `MAKS_BYTE`, `Sikkerhetsheadere`, `Foresporselsvakt` og `registrer_sikkerhet(app)`.
- `app/api/feilbehandler.py`: importerer konstanten, `FangUventet` håndterer `BaseExceptionGroup`, sanerte 500-svar får headerne fra konstanten, og registreringen flyttes til `lag_app`.
- `app/api/main.py`: `lag_app` registrerer lagene i fast rekkefølge. `start()` fanger avvisningen av custom headers. Uvicorn startes med `access_log=False`.
- `app/ki/anthropic_kilde.py`: `lag_klient` med `http_client` (`trust_env=False`) og stopp ved `ANTHROPIC_CUSTOM_HEADERS`.
- `app/core/kontrakt.py` eller `inputkontroll.py`: avvisning av surrogathalvdeler.
- `web/js/main.js`: `pageshow` med `persisted` gir omlasting (lagt inn uansett, fordi `no-store` ikke er en garanti).
- **Tester:**
  - `tests/api/test_sikkerhet.py` (ny)
  - `tests/unit/test_anthropic_kilde.py` (proxy og custom headers)
  - `tests/unit/test_frontend_struktur.py` (det utvidede søket)
  - `tests/browser/test_lagring.py` (ny: omlasting, bfcache, lagring og injeksjon)
- **Dokumentasjon:** README (personvern og kjente begrensninger), `deferred-work.md` og `issues.md`.

## Tasks & Acceptance

**Execution:**
- [x] Sikkerhetstester: `test_sikkerhet.py` (Host, Content-Type, Origin, Sec-Fetch-Site, størrelse, statiske stier, headere på alle svar, rekkefølgen på lagene, lekkasje gjennom den ekte adapteren, surrogathalvdel og ugyldig UTF-8).
- [x] `sikkerhet.py` og registreringen. `FangUventet` med `BaseExceptionGroup`.
- [x] `lag_klient`: `trust_env=False` og stopp ved custom headers, med enhetstester.
- [x] Nettlesertester for omlasting, tilbake/fram, lagring og injeksjon. `pageshow`-behandler (presisering ved godkjenning).
- [x] Det utvidede statiske søket.
- [x] README (PF-12, kjente begrensninger), `deferred-work.md` og `issues.md`.

**Faktisk arbeidsrekkefølge (steg 3):** testene ble ikke skrevet først. Rekkefølgen var: `sikkerhet.py`, endringene i `feilbehandler.py` og `main.py`, SDK-vernet i `anthropic_kilde.py` og `konfig.py` med enhetstester, surrogatkontrollen i `kontrakt.py`, `test_sikkerhet.py` (som avdekket at ugyldig UTF-8 ga et svar utenfor AD-10, rettet i vakten), nettlesertestene og `pageshow`, det statiske søket og til slutt README. Rettelsene fra steg 4 (R1–R11) kom etterpå.

**Acceptance Criteria:** Akseptansekriteriene i epics.md for Story 1.8 gjelder ordrett (lekkasje, omlasting og lagring, Host/Content-Type/Origin/Sec-Fetch-Site, statiske stier og headere, injeksjon og statisk søk, README). I tillegg:
- Gitt `ANTHROPIC_CUSTOM_HEADERS` eller en proxy-variabel, så sendes verken custom headers eller trafikk via proxy.
- Gitt mellomvarelagene, så er `FangUventet` ytterst av appens egne lag, og alle svar får headerne fra én konstant.

## Design Notes

**Beslutningspunkter (anbefaling først):**
1. **`ANTHROPIC_CUSTOM_HEADERS`: stopp oppstarten (anbefalt).** Alternativet er å ignorere variabelen stille. Det krever privat SDK-API eller endring av `os.environ`, og det er skjørt. Et tydelig stopp er enkelt å teste, og variabelen har ingen legitim bruk i appen. Proxy-variabler ignoreres derimot stille (`trust_env=False`), fordi de ofte er satt globalt på maskinen av andre grunner.
2. **`Cache-Control: no-store` på alle svar (anbefalt).** AD-2 krever det bare for `/api`, men med én konstant for alle svar blir det ingen avvik mellom kildene. Ved lokal kjøring har mindre caching av CSS og JS ingen praktisk kostnad, og det gjør at Chromium normalt ikke legger siden i bfcache. Den endelige vurderingen gjøres av tilbake/fram-testen, ikke av headeren. Gjenoppretter Chromium likevel siden, legges en `pageshow`-behandler inn (`event.persisted` gir omlasting). Alternativ: `no-store` bare på `/api`, og `pageshow` alltid.
3. **Uvicorns tilgangslogg slås av (`access_log=False`, valgt av brukeren).** URL-er og query-parametre kan inneholde sensitive opplysninger. Oppstartsmeldinger og sanerte feilmeldinger beholdes.

**Utenfor (dokumenteres, gjøres ikke nå):**
- **AD-10-form for 404 og 405 under `/api`:** svarene har ingen brukerdata, og AD-10 har ingen feiltype for dem. Frontend viser dem som `server_utilgjengelig`.
- **IPv6-loopback (`[::1]`) som Host:** appen binder bare til `127.0.0.1`.
- **Andre nettlesere enn Chromium:** bare Chromium testes for bfcache.
- **Garantier:** tiltakene reduserer kjente risikoer. De beskytter ikke mot skadevare på maskinen, nettleserutvidelser eller KI-leverandørens behandling.

## Verification

**Commands:**
- `uv run --offline --locked --no-sync pytest` og `pytest --nf`: alt grønt, exit 0
- `uv run --offline --locked --no-sync ruff check` og `ruff format --check`: exit 0
- `git diff --check`: ingen funn
- `git diff --quiet c65b1e2 -- pyproject.toml uv.lock _bmad-output/planning-artifacts`: exit 0

**Manual checks:** ingen ekte KI-kall. Oppstart med `ANTHROPIC_CUSTOM_HEADERS` satt testes bare i enhetstester med falsk nøkkel og `_env_file=None`.

**Presiseringer ved godkjenning (2026-12-12):** beslutningspunkt 1 og 2 som anbefalt, og 3 endret til `access_log=False`. Grensen for størrelse testes også uten `Content-Length`. Sanerte 500-svar fra `FangUventet` skal ha sikkerhetsheaderne, selv om den ligger utenfor headermellomvaren. Testene viser at `ANTHROPIC_CUSTOM_HEADERS` ikke kan overstyre autorisasjonen, og at HTTP-klienten faktisk har `trust_env=False`. `no-store` regnes ikke som garanti mot bfcache. Det er tilbake/fram-testen som avgjør.

## Review Findings (steg 4, 2026-12-12)

Tre read-only-agenter: AC/arkitektur, sikkerhet (kontrollert mot bibliotekkoden), testkvalitet/dokumentasjon. R1–R11 er godkjent med presiseringer og rettet:

- [x] **R1 (høy):** Playwright starter Chromium med `--disable-back-forward-cache`. En egen fixture (`side_med_bfcache`) starter Chromium uten flagget. Observert: siden gjenopprettes ikke, og grunnen er `response-cache-control-no-store` (og «masked» selv uten `no-store`). Reell gjenoppretting er ikke verifisert. `pageshow`-testen med kunstig hendelse er beholdt som separat kontroll.
- [x] **R2–R3 (middels):** rå stier og vakten testes direkte via ASGI: kropp i flere meldinger over og under grensen, avspilling, frakobling, og ugyldig eller for høy `Content-Length`. De eksisterende TestClient-testene er beholdt, med en kommentar om at klienten normaliserer stier.
- [x] **R4:** PUT, PATCH og DELETE (avvist før 405), GET, HEAD og OPTIONS (slippes gjennom uten lesing), og at `Sec-Fetch-Site: same-site` og `none` godtas med vilje.
- [x] **R5:** lekkasjetesten sjekker forventet feiltype, har med `for_lang` og demomodus, og har en dekningstest mot alle feiltypene i AD-10.
- [x] **R6:** alle `SDK_LOGGERE`.
- [x] **R7:** én HTML-test med mønstre avgrenset til tagger, og en kontrolltest av mønsteret.
- [x] **R8:** `open_telemetry=False` er verifisert mot SDK 2.14.0 (`resolve_open_telemetry` og `get_tracer`) og testet.
- [x] **R9:** `_rens` fjerner kontekst, årsak, notater og gruppemeldinger, også i nestede grupper. Unntaket kastes utenfor `except`. Kansellering og `KeyboardInterrupt` beholdes som samme objekt.
- [x] **R10:** README bruker kildene fra arkitekturen (NFR-2-tabellen): oppbevaringstiden er uavklart, den strengeste tolkningen er oppgitt, og absolutte formuleringer er dempet.
- [x] **R11:** injeksjonstest for forslag og søknadsutkast er ført som punkt for Epic 2. `deferred-work.md` er oppdatert med `no-store` på alle svar.

Kjent begrensning (godkjent): bufring på inntil 1 MiB per forespørsel uten grense på samtidige forespørsler.
