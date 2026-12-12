# Story 1.8 – Ingen lagring, ingen logging og en lukket lokal server

## 2026-12-12 kl. 17:17 — Syvert Moltu Repstad

### Oppgave
Lukke den lokale serveren for andre nettsider og maskiner, sette sikkerhetsheadere på alle svar, verne SDK-klienten mot `ANTHROPIC_CUSTOM_HEADERS` og proxy-variabler, og vise med tester at innhold og nøkkel ikke lagres eller logges. Ingen ekte KI-kall.

### Plan
- Spesifikasjon: [spec-1-8-ingen-lagring-ingen-logging-lukket-server.md](../../_bmad-output/implementation-artifacts/spec-1-8-ingen-lagring-ingen-logging-lukket-server.md).
- **Godkjent med presiseringer:**
  - beslutningspunkt 1 (oppstarten stoppes ved `ANTHROPIC_CUSTOM_HEADERS`) og 2 (`no-store` på alle svar) som anbefalt
  - beslutningspunkt 3 endret av brukeren: Uvicorns tilgangslogg slås av (`access_log=False`)
  - størrelsesgrensen testes også uten `Content-Length`, og sikkerheten bygger ikke på en uverifisert rammeverksfunksjon
  - `no-store` regnes ikke som garanti mot bfcache
  - et avkortet svar lukkes ikke uten testgrunnlag
- Steg 3 (implementering). Steg 4 venter.

### Resultat
- **Push av Story 1.7:** `dc9d201` («Story 1.7: feil ved analyse – teksten beholdes, og brukeren kan prøve igjen») og `c65b1e2` («Logg: story-1-7-feil-ved-analyse») er pushet til `origin/main` (`77b9f0e..c65b1e2`). HEAD, `origin/main` og GitHub pekte alle på `c65b1e287224ffaf452fd47ec9734327feed360c`, og arbeidstreet var rent.
- **`app/api/sikkerhet.py` (ny):**
  - `SIKKERHETSHEADERE` er den eneste kilden til sikkerhetsheaderne (CSP, `nosniff` og `no-referrer` etter AD-13, og `no-store` på alle svar).
  - `Sikkerhetsheadere`: mellomvare som setter dem.
  - `Foresporselsvakt`: gjelder alle metoder utenom GET, HEAD og OPTIONS. Den avviser med 400 `ugyldig_foresporsel` før parsing ved feil `Content-Type`, et fremmed eller `null`-`Origin`, `Sec-Fetch-Site: cross-site`, en kropp over 1 MiB (også uten `Content-Length`, fordi vakten teller bytene selv) og ugyldig UTF-8.
  - Vakten bygger ikke på FastAPIs `max_body_size`. Den finnes i 0.165 (verifisert i kildekoden), men svarer 413 utenfor AD-10.
- **`app/api/main.py`:**
  - Lagene, fra ytterst: `FangUventet`, `Sikkerhetsheadere`, `TrustedHostMiddleware` (`127.0.0.1`, `localhost`), `Foresporselsvakt`, rutene. Rekkefølgen er testet.
  - `start()` stopper med en melding uten verdien når `ANTHROPIC_CUSTOM_HEADERS` er satt, og kjører Uvicorn med `access_log=False`.
- **`app/api/feilbehandler.py`:**
  - `FangUventet` gjør vanlige unntak i en `BaseExceptionGroup` om til 500. Resten (f.eks. `CancelledError`) kastes videre uten de vanlige unntakene.
  - Det sanerte svaret får headerne fra `SIKKERHETSHEADERE` (testet).
- **`app/konfig.py` og `app/ki/anthropic_kilde.py`:**
  - `Konfig` leser `ANTHROPIC_CUSTOM_HEADERS` (som `SecretStr`), så bare konfigurasjonen leser miljøet (AD-3).
  - `lag_klient` kaster `Oppsettfeil` når variabelen er satt, også når den er tom, og lager da ingen klient.
  - Klienten får `DefaultAsyncHttpxClient(trust_env=False)`. En test viser at den ikke får proxy-ruter fra miljøet, mens en kontrollklient med standardinnstillinger gjør det.
- **`app/core/kontrakt.py`:** en enslig surrogathalvdel i `cv` eller `annonse` gir 400.
- **`web/js/main.js`:** en `pageshow`-behandler laster siden på nytt når den gjenopprettes fra bfcache.
- **Tester:** 591 bestått (`pytest` og `pytest --nf`), 77 flere enn i Story 1.7:
  - ny `tests/api/test_sikkerhet.py` (62): rekkefølgen på lagene, headere på alle svar (også det sanerte 500-svaret), Host, Content-Type, Origin, Sec-Fetch-Site, legitim bruk, størrelse med og uten `Content-Length` (og en kontroll med gyldig kropp i biter), surrogat og UTF-8, statiske stier, unntaksgrupper, og lekkasje gjennom den ekte adapteren med falsk klient for alle feiltyper, uventet unntak og inputfeil (svar, headere, `caplog` og `capfd`, med `raise_server_exceptions=False`), samt SDK-loggerne på WARNING
  - ny `tests/browser/test_lagring.py` (6): omlasting, tilbake og fram (med bfcache slått av av Playwright, se R1), `pageshow`, `no-store`, `autocomplete` og injeksjon
  - utvidet statisk søk (+4)
  - adaptertester for proxy og custom headers (+4)
  - test av oppstarten (+1)
- **Testendringer underveis:**
  1. `test_klient_lages_bare_med_nokkel…` forventet de gamle argumentene. Den sjekker nå også `trust_env`.
  2. `test_bare_konfig_leser_miljoet` (AD-3) avviste `os.environ` i adapteren. Kontrollen er derfor flyttet til `Konfig`.
  3. `test_utviklingsserver` hadde en falsk `uvicorn.run` uten `**kw`.
  4. **Ugyldig UTF-8:** ga FastAPIs eget svar `{"detail": …}`, utenfor AD-10. Nå avviser vakten det.
  5. **`test_rutekontrollen_avbryter_fremmed_opphav`:** CSP-en stopper nå fetch til fremmede opphav før Playwrights rutekontroll ser den. Testen sjekker begge vernene hver for seg: CSP på appens side, og rutekontrollen på `about:blank`.
- **Injeksjon:** kravteksten og sitatet vises bokstavelig. Forslag og søknadsutkast vises ikke i grensesnittet ennå (Epic 2), men har også injeksjonstekst i testsvaret.
- **README:** personvernseksjonen skiller appens lokale håndtering fra Anthropics behandling (PF-12) og beskriver tiltakene som risikoreduserende. Statuslinjen og kjente begrensninger er oppdatert.
- **`issues.md`:** følgende punkter er lukket:
  - bfcache
  - surrogathalvdel
  - `ANTHROPIC_CUSTOM_HEADERS` og proxy
  - rekkefølgen på mellomvaren og headerne
  - AD-10 for ugyldig UTF-8 (404 og 405 står igjen)
  - `BaseExceptionGroup` (avkortet svar står igjen)
- **Kontroller:** Ruff, formatkontroll og `git diff --check` er rene. `pyproject.toml`, `uv.lock` og planleggingsdokumentene er uendret mot `c65b1e2`.

#### Steg 4: gjennomgang og rettelser
Tre read-only-agenter: AC/arkitektur, sikkerhet (kontrollert mot bibliotekkoden) og testkvalitet/dokumentasjon. Ett høyt funn. R1–R11 er godkjent med presiseringer og rettet (detaljer i spesifikasjonen, «Review Findings»):
- **R1 (høy):** Playwright starter Chromium med `--disable-back-forward-cache` (sett i Playwrights `coreBundle.js`). Tilbake/fram-testen viste derfor bare en vanlig ny innlasting.
  - Den nye fixturen `side_med_bfcache` starter Chromium uten flagget.
  - Observert: siden gjenopprettes ikke fra bfcache. Navigasjonstypen er `back_forward`, og `notRestoredReasons` oppgir `response-cache-control-no-store`. Med standardoppsettet er grunnene `null`, så flagget er faktisk fjernet.
  - En utforskende kontroll uten `no-store` (fjernet i testen via rute) ga heller ingen gjenoppretting (grunn «masked», trolig automatisering eller rutekontroll). Utforskningsfila er slettet.
  - **Reell gjenoppretting fra bfcache er ikke observert eller verifisert.** `pageshow`-testen med kunstig hendelse er beholdt som separat kontroll.
  - Påstanden «testet i Chromium» i README er rettet.
- **R2–R4:**
  - Nye direkte ASGI-tester av vakten:
    - kropp i flere meldinger over og under grensen, med avspilling
    - frakobling underveis
    - ugyldig og for høy `Content-Length`
    - rå stier som klienten ellers normaliserer
  - Metodetester: PUT, PATCH og DELETE avvises før 405. GET, HEAD og OPTIONS slipper gjennom uten at vakten leser kroppen.
  - `Sec-Fetch-Site: same-site` og `none` godtas med vilje, siden Origin-kontrollen stopper et annet opphav.
  - Eksisterende tester er beholdt.
- **R5:** forventet feiltype per tilfelle, `for_lang`, demomodus (`ikke_tilgjengelig_i_demo`), og en dekningstest mot alle feiltypene i AD-10 (bare `lagret_svar_*` står utenfor, Epic 3).
- **R6:** testen sjekker alle fem `SDK_LOGGERE`.
- **R7:** én samlet HTML-test der mønstrene for `on…=` og `style=` er avgrenset til tagger, med en kontrolltest av mønsteret.
- **R8:** `open_telemetry=False` i `lag_klient`. Verifisert mot SDK 2.14.0: med valget gir `resolve_open_telemetry` `traces.enabled=False`, og `get_tracer` gir `None`. Uten valget ville `ANTHROPIC_OPEN_TELEMETRY_TRACES_CONTENT_MODE=content` slått på innhold (kontroll i testen).
- **R9:** `_rens` i `feilbehandler.py` fjerner `__context__`, `__cause__` og `__notes__` og bygger grupper på nytt med fast melding, også nestede. Unntaket kastes utenfor `except`. `CancelledError` og `KeyboardInterrupt` beholdes som samme objekt. Testen formaterer tracebacken og finner ingen kjenningsstreng.
- **R10:** README-delen om KI-leverandøren bygger på NFR-2-tabellen i arkitekturen (kontrollert 2026-11-27, ikke på nytt nå):
  - Oppbevaringstiden er uavklart, og begge kildene er oppgitt.
  - Den strengeste tolkningen er inntil 30 dager, og lenger hvis innholdet flagges.
  - Den omtaler global inferens og hvilken avtale som gjelder.
  - «Vises aldri», «sendes bare til Anthropic» og «Demomodus sender ingenting» er erstattet med presise, avgrensede formuleringer.
- **R11:** injeksjonstesten for forbedringsforslag og søknadsutkast er ført som konkret punkt for Epic 2 (2.1/2.2). `deferred-work.md` er oppdatert, også med at `no-store` gjelder alle svar.
- **Kjent begrensning (godkjent):** bufring på inntil 1 MiB per forespørsel uten grense på samtidige forespørsler, ført i README, `deferred-work.md` og `issues.md`.
- **Spesifikasjonen:** «Tester først» er rettet. Testene ble skrevet etter mellomvaren og SDK-vernet, og den faktiske rekkefølgen står nå i spesifikasjonen.
- **Tester etter steg 4:** 622 bestått (`pytest` og `pytest --nf`), 31 flere enn etter steg 3: `test_sikkerhet.py` 88 (+26), `test_lagring.py` 7 (+1), `test_anthropic_kilde.py` 43 (+1) og `test_frontend_struktur.py` 15 (+3). Totalt 108 flere enn i Story 1.7. Ruff, formatkontroll og `git diff --check` er rene. `pyproject.toml`, `uv.lock` og planleggingsdokumentene er uendret mot `c65b1e2`.
- **Status:** Story 1.8 og spesifikasjonen står som `done`. Story-commit `d84110e` («Story 1.8: ingen lagring, ingen logging og en lukket lokal server»), deretter denne loggcommiten og push til `origin/main` (pushen dokumenteres i neste sesjonslogg). `epic-1` står fortsatt som `in-progress` i `sprint-status.yaml` (ikke endret uten godkjenning).

### Åpne punkter
- 404 og 405 under `/api` følger ikke AD-10-formatet.
- Et svar som avbrytes midt i overføringen, er ikke testet i grensesnittet.
- Tilbake/fram: reell gjenoppretting fra bfcache er ikke observert. `pageshow` er bare prøvd med en kunstig hendelse, og andre nettlesere enn Chromium er ikke testet.
- Epic 2 (2.1/2.2): injeksjonstesten skal utvides til forbedringsforslag og søknadsutkast.
- Kjent begrensning: bufring på 1 MiB per forespørsel uten grense på samtidige forespørsler.
- AD-18 i ARCHITECTURE-SPINE.md mangler `siste_analyse_feilet` (fra Story 1.7). Spine-dokumentet er ikke endret.
