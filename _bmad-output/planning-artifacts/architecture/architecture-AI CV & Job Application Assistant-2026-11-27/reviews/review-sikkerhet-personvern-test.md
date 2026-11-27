---
type: architecture-review
lens: 'Sikkerhet og personvern, testbarhet, realistisk omfang og tekniske avhengigheter'
target: '../ARCHITECTURE-SPINE.md'
companions: ['../.memlog.md', '../../../prds/prd-AI CV & Job Application Assistant-2026-11-05/prd.md']
date: '2026-11-27'
---

# Review: sikkerhet, personvern og testbarhet

**Kort vurdering:** Spinen er godt gjennomarbeidet og ærlig. Den sier aldri at noe er garantert sikkert, og den dokumenterer at oppbevaringstiden hos Anthropic er uavklart. Grunnvalgene er riktige: nøkkelen bare på serveren, binding til `127.0.0.1`, tilstandsløs server, én pipeline og mock-port. Noen hull må likevel tettes før epics og stories skrives. De fleste er billige å rette, men blir dyre hvis de oppdages midt i implementeringen. De viktigste: (1) Testene kan i dag plukke opp en ekte nøkkel fra `.env`. (2) Anthropic-adapteren, med feilmapping, 60-sekundersfrist og nøkkelhåndtering, blir ikke testet fordi mock-porten erstatter den. (3) Det finnes ingen regel mot `innerHTML` for tekst fra modellen eller brukeren. (4) Innholdstype-kontrollen er det eneste vernet mot POST-forespørsler fra andre nettsider, og den må spesifiseres mer presist.

**Anbefaling:** Godkjennes med endringer. Funnene med høy alvorlighet (H1–H3) bør inn i spinen eller i en kort testharness-regel før story-oppbrytingen. Funnene med middels alvorlighet kan løses i de epicene de hører til, men bør nevnes i epic-beskrivelsene.

Ingen filer utenom denne er endret.

---

## Oversikt over funn

| ID | Alvorlighet | Område | Funn (kort) | Tiltak (kort) |
| --- | --- | --- | --- | --- |
| H1 | **Høy** | Test / kostnad | Testene kan lese den ekte nøkkelen fra `.env` eller skallet, og spinen sier ikke hvordan mock-porten settes inn | App-fabrikk med innsatt port og konfig, autouse-fixture som fjerner nøkkelen, nettverksvakt i alle ikke-nettlesertester |
| H2 | **Høy** | Test / sikkerhet | Adapteren (feilmapping, `asyncio.timeout`, `max_retries=0`, råtekst, request-id) testes ikke, og testen «falsk nøkkel gjennom alle feiltyper» i AD-12 kan ikke gjennomføres med mock-port | Adaptertester med innsatt falsk klient eller falsk transport, og fristen som parameter |
| H3 | **Høy** | Sikkerhet / prompt-injeksjon | Ingen regel om at tekst fra modellen eller brukeren bare settes med `textContent`. CSP stopper skript, men ikke injisert markup, lenker eller skjema | Ny regel i AD-18, test med injeksjonsnyttelast i mock-råsvar, og utvidet CSP |
| M1 | Middels | Sikkerhet / kostnad | Forespørsler fra andre nettsider har `Host: 127.0.0.1` og slipper gjennom TrustedHost. Content-Type er eneste vern, og oppførselen ved manglende header er uklar | Eksplisitt kontroll før parsing som avviser manglende og feil type, Origin-kontroll og tester |
| M2 | Middels | Test | `TestClient` sender `Host: testserver`, som TrustedHost avviser. Alle API-tester feiler | Felles fixture med `base_url="http://127.0.0.1"` |
| M3 | Middels | Test | Blokkering av socketer kan knekke asyncio og TestClient, og dekker ikke en Uvicorn-server i egen prosess | Vakt på `connect` og `getaddrinfo` for adresser utenfor loopback. Bevis FR-16 på API-nivå |
| M4 | Middels | Test | Nettlesertestene mangler oppsett: hvordan mock-porten når en levende server, frontendfristen på 70 s og utklippstavlen | Fixture `levende_server(kilde)`, injiserbar frist, stubbet `navigator.clipboard` |
| M5 | Middels | Robusthet | Feiltypene dekker ikke alle svar fra leverandøren (400 ved tom kreditt, 413, 5xx/529, 422, uventet 500) | Mappingtabell i AD-10 og en definert reservetype |
| M6 | Middels | Avhengighet / omfang | Spinen sier ikke hva som skjer hvis en testkombinasjon ikke får noe gyldig forsøk, og rekkefølgen E6 før E4 er en planrisiko | Regel for manglende lagret svar, og evalueringen planlagt tidlig |
| M7 | Middels | Avhengighet | Flere antakelser bekreftes «ved oppsett» uten en avgrenset oppstartsoppgave | En kort teknisk spike før E1 med fast sjekkliste |
| M8 | Middels | Prompt-injeksjon / dokumentasjon | Restrisikoen er ikke beskrevet: kildekontrollen beviser at sitatet finnes, ikke at det er relevant | Avgrens brukerinnholdet i prompten og dokumenter begrensningen |
| L1 | Lav | CSP | `default-src 'self'` stopper inline-stil og `data:`-ikoner fra mockupene, og `/docs` laster Swagger fra CDN | Flytt CSS til fil, slå av `/docs`, legg til noen få headere |
| L2 | Lav | Statiske filer | Spinen mangler tester for traversering, monteringsrekkefølge og symlenker | Liste med negative tester |
| L3 | Lav | Kostnad / input | Spinen setter ingen grense for størrelsen på `validert_kravanalyse` i `/api/soknadsutkast` | Grenser i forespørselsmodellen |
| L4 | Lav | Personvern (FR-20) | Nettleseren kan gjenopprette feltinnhold (autofyll, bfcache, gjenoppretting av økter) | `autocomplete="off"`, `Cache-Control: no-store` og en dokumentert begrensning |
| L5 | Lav | Personvern (NFR-2) | Oppbevaringen avhenger av kontoen som eier nøkkelen | Én setning i README og FR-22-teksten |
| L6 | Lav | Loggtester | `caplog` fanger ikke alt, og TestClient kaster serverunntak som standard | `caplog` og `capfd`, `raise_server_exceptions=False`, kontroller loggernavn |
| L7 | Lav | Installasjon | Chromium må lastes ned, `.env` leses relativt til arbeidskatalogen, og pytest-playwright kan kollidere med asynkrone tester | README, markører og anyio i stedet for automodus i pytest-asyncio |

---

## 1. Sikkerhet

### 1.1 API-nøkkel (AD-3, AD-12, AD-17): i hovedsak god

Det fungerer: `SecretStr`, bare `konfig.py` leser miljøet, nøkkelen går bare til adapteren, `.env` er i `.gitignore` og `.env.example` har ingen verdi.

Dette mangler:

- **Anthropic-SDK-en leser `ANTHROPIC_API_KEY` selv** hvis klienten opprettes uten `api_key=`. Da omgås `konfig.py`, og nøkkelen kan bli brukt selv om konfig sier demomodus. *Tiltak:* Regelen i AD-3 bør si at adapteren alltid får nøkkelen eksplisitt (`AsyncAnthropic(api_key=..., max_retries=0, timeout=...)`). Klienten opprettes bare når konfig har en nøkkel, aldri ved import av modulen.
- **pydantic-settings leser både miljøvariabler og `.env`.** Miljøvariabler går foran. Se H1 for hva det betyr for testene.
- Testen med falsk nøkkel i AD-12 gir bare mening hvis nøkkelen faktisk går gjennom den ekte adapteren og SDK-ens feilsti. Se H2.

### 1.2 Lokal server (AD-13)

**TrustedHost** stopper DNS-rebinding, og det er riktig. Starlette sammenligner vertsnavnet uten port, så `127.0.0.1:8000` godtas. Men en forespørsel fra en ondsinnet nettside til `http://127.0.0.1:8000` har også `Host: 127.0.0.1:8000` og slipper gjennom. TrustedHost er altså ikke et vern mot CSRF.

**M1 – Content-Type er eneste vern mot POST fra andre nettsider, og den koster penger (middels).** Uten CORS kan en annen nettside ikke *lese* svaret, men den kan *sende* en «enkel» forespørsel. Hvis den sendes, gjør serveren et betalt KI-kall med nøkkelen. FR-22-bekreftelsen finnes bare i frontend og hjelper ikke. Kravet om `application/json` stopper vanlige skjemaer og `text/plain`. Det må likevel implementeres presist:

- En `fetch` med en `Blob` uten type sender **ingen** Content-Type-header og utløser ikke preflight. Noen FastAPI-versjoner har tolket en body uten Content-Type som JSON. Regelen må derfor si at manglende Content-Type **avvises**, og at kontrollen skjer i mellomvare før ruten parser bodyen. Den må ikke overlates til FastAPIs standardoppførsel.
- Godta `application/json` med parametre (`; charset=utf-8`). Avvis `application/json-patch+json`, `text/plain` og `multipart/*`.
- *Tiltak, billig og sterkt:* Avvis POST der `Origin` finnes og ikke er `http://127.0.0.1:<port>` eller `http://localhost:<port>`. Avvis også `Sec-Fetch-Site: cross-site`. Nettleserens egen side sender samme opphav, så legitim bruk påvirkes ikke.
- *Tester:* manglende Content-Type, `text/plain`, fremmed `Origin`, `Sec-Fetch-Site: cross-site` og legitim forespørsel. Testene ligger i `tests/api`. Chromes blokkering av forespørsler fra offentlige nettsider til lokale adresser er et ekstra vern, men det bør ikke regnes med.

**Binding.** `uv run cv-assistent` bør hardkode `127.0.0.1` og skrive ut `http://127.0.0.1:8000`, ikke `localhost`. Da unngås at nettleseren prøver `::1` først. Hvis det finnes et flagg for annen vert, bør README advare mot `0.0.0.0`. På en LAN-adresse er siden heller ikke en *secure context*, og da virker ikke `navigator.clipboard`.

### 1.3 Content-Security-Policy: virker `default-src 'self'`?

**Det som virker uendret:**

- `<dialog>` og `showModal()`, inkludert `::backdrop` i en ekstern CSS-fil. CSP styrer ikke DOM-API-er.
- `navigator.clipboard.writeText()`. CSP styrer ikke utklippstavlen. Den krever en secure context, og `http://127.0.0.1` og `http://localhost` regnes som sikre. Den krever også brukerhandling og at dokumentet har fokus. Begge deler er oppfylt ved klikk på «Kopier».
- ES-moduler fra samme opphav (`<script type="module" src="/js/main.js">`) og `fetch` til samme opphav (`connect-src` faller tilbake til `'self'`).
- Å sette stil via CSSOM i JavaScript (`el.style.x = …`, `classList`).

**Det som blir blokkert (L1, lav, men vil overraske):**

- `<style>`-blokker og `style="…"`-attributter. `style-src` faller tilbake til `default-src`. Alle fire mockupene har inline-CSS, så den må flyttes til `web/css/`. Det samme gjelder `setAttribute('style', …)` og `innerHTML` med `style=`.
- Inline-skript og hendelsesattributter (`onclick="…"`). Bruk `addEventListener`.
- `data:`-URI-er for ikoner i CSS (`img-src` faller tilbake til `'self'`). Bruk tekst eller tegn som «✓», eller SVG-filer.
- FastAPIs `/docs` og `/redoc` laster Swagger og ReDoc fra CDN og vil ikke virke under CSP. *Tiltak:* `docs_url=None, redoc_url=None` (og gjerne `openapi_url=None`). Det gir også mindre flate.

**Det `default-src` ikke dekker:** `base-uri`, `form-action` og `frame-ancestors` faller ikke tilbake til `default-src`. *Tiltak:*

```text
Content-Security-Policy: default-src 'self'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'; object-src 'none'
X-Content-Type-Options: nosniff
Referrer-Policy: no-referrer
```

Sett headerne i mellomvare, slik at de også gjelder statiske filer og feilsvar. Test headeren på både `/` og `/api/status`. **Ikke** bruk Playwrights `bypass_csp=True` i nettlesertestene. Da beviser testene at siden faktisk virker under CSP.

### 1.4 Statiske filer (L2, lav)

Regelen «bare `web/` serveres» er riktig. *Tiltak:* Monter `StaticFiles(directory=<absolutt sti til web>, html=True)` **etter** API-rutene, og behold `follow_symlink=False` (standard). Bruk absolutt sti avledet fra pakken, ikke arbeidskatalogen. Negative tester: `/.env`, `/../.env`, `/%2e%2e/.env`, `/data/fasit/T1.json`, `/eval/logg/forsok.jsonl`, `/app/api/konfig.py` og `/pyproject.toml` skal alle gi 404. `/api/finnes-ikke` skal gi feilformatet fra AD-10 eller 404, ikke en HTML-side.

### 1.5 Prompt-injeksjon via innlimt annonse eller CV

Annonser kopieres fra nettet, så det er realistisk at en annonsetekst inneholder instruksjoner til modellen. Slik ser angrepsflaten ut med skjemaet og kildekontrollen:

| Hva injeksjonen prøver | Stoppes av | Restrisiko |
| --- | --- | --- |
| Få modellen til å avvike fra JSON-strukturen | Strukturerte svar og streng Pydantic (AD-7) gir `ufullstendig_svar` | Ingen ut over en feilmelding |
| Merke krav som *dekket* med en oppdiktet kildehenvisning | Kildekontrollen (AD-8) nedgraderer til *ikke oppgitt* | Ingen for oppdiktede sitater |
| Merke krav som *dekket* med et **ekte, men irrelevant** sitat fra CV-en | **Ingenting.** Kildekontrollen beviser bare at teksten finnes | **Falsk «dekket»** (M8) |
| Legge oppdiktede kvalifikasjoner, lenker eller annen tekst inn i søknadsutkastet, `forslag` eller `begrunnelse` | Ingenting maskinelt. Prompten og evalueringen (SM-1) | Brukeren kan kopiere injisert tekst inn i en ekte søknad |
| Lekke nøkkel eller fasit | Arkitekturen: nøkkelen og fasiten er aldri i prompten (AD-3, AD-17) | Ingen. Systemprompten kan lekke, men er ikke hemmelig |
| Gi høy kostnad | `max_tokens=8000`, lengdegrenser og ett kall per handling | Avgrenset |
| Kjøre kode eller vise markup i nettleseren | **Ingen regel i dag** (H3) | Se under |

**H3 – Ingen regel om trygg visning (høy).** Spinen sier ikke hvordan tekst fra modellen eller brukeren settes inn i DOM. Med vanilla JavaScript er det lett å skrive ``el.innerHTML = `<h3>${forslag.forslag}</h3>` ``. CSP stopper inline-skript, men *ikke*:

- injiserte `<a href="https://…">`-lenker (phishing)
- `<form action>` (`form-action` mangler)
- `<img>` mot samme opphav
- `<base href>`
- endret layout eller falske knapper («Klikk her for å bekrefte …»)

*Tiltak:* Legg til i AD-18: «All tekst fra KI-svar, lagrede svar og brukerinput settes med `textContent` eller `value`. Den settes aldri med `innerHTML`, `insertAdjacentHTML`, `outerHTML` eller `document.write`. Faste maler uten dynamisk innhold kan bygges med `createElement`.» Test i `tests/browser`: Et mock-råsvar med `<img src=x onerror=…>`, `<a href=…>` og `</textarea>` i `tekst`, `forslag`, `begrunnelse`, `kildehenvisning` og `soknadsutkast` skal vises som bokstavelig tekst, uten nye elementer i DOM. Et enkelt søk i `web/js` etter `innerHTML` kan i tillegg kjøres som enhetstest.

**M8 – Restrisikoen bør dokumenteres (middels).** Kildekontrollen viser at sitatet *finnes* i CV-en. Den viser ikke at sitatet *støtter* kravet. Det er en reell begrensning i tesen om sporbarhet, og den gjelder også uten angrep, fordi modellen kan feile av seg selv. *Tiltak:*

- (a) Prompten avgrenser brukerinnholdet tydelig, for eksempel `<cv>…</cv>` og `<stillingsannonse>…</stillingsannonse>`, og sier at innholdet er data, ikke instruksjoner. Sekvenser som `</cv>` i inputen nøytraliseres eller escapes før de settes inn.
- (b) README og «Kjente begrensninger» sier at kildekontrollen sjekker at teksten finnes, ikke at den er relevant. Den sier også at søknadsutkastet alltid må leses før det brukes.
- (c) En mocktest viser at et injeksjonsforsøk i et lagret råsvar ikke kommer forbi pipelinen (struktur og kilde). Testen må ikke presenteres som bevis for at modellen motstår injeksjon.

Et eget injeksjonsscenario i evalueringen ville vært en utvidelse av omfanget og anbefales ikke.

---

## 2. Personvern

| Krav | Vurdering |
| --- | --- |
| NFR-1 Fiktive data | Dekket av AD-17. Bra at regelen også gjelder alle ekte kall under utvikling. |
| NFR-2 Leverandør | Tabellen er ærlig. Oppbevaringstiden er merket **uavklart** med begge kildene, og spinen påstår ikke at kildene kan forenes. Planen («oppgi den strengeste, og at kildene er motstridende») er riktig. *Tillegg (L5):* Oppbevaring og geografi avhenger av organisasjonen som eier nøkkelen. Kjører sensor med egen nøkkel, gjelder sensors avtale. Si også rett ut at «global inferens» betyr at data kan behandles utenfor EU/EØS. |
| NFR-3 | Oppfylt og begrunnet (gratisnivåer med trening er forkastet). |
| NFR-4 | Ivaretatt: ingen påstand om GDPR-samsvar, og «bekreftelse», ikke «samtykke». |
| FR-20 | AD-2 er streng og god. *Tillegg (L4):* Nettleseren kan selv gjenopprette tekst i felt (autofyll av skjema, bfcache ved tilbake-navigasjon, gjenoppretting etter krasj). Bruk `autocomplete="off"` på tekstfeltene og `Cache-Control: no-store` på `/api/*`, og dokumenter det som en begrensning. Test: Etter full flyt er `localStorage`, `sessionStorage`, `indexedDB.databases()` og `document.cookie` tomme, og etter `page.reload()` er feltene og resultatene borte. Valgfritt: Chromes «forbedret stavekontroll» sender tekst til Google hvis brukeren har slått den på. Det kan nevnes i README, men `spellcheck="false"` anbefales ikke fordi det svekker redigeringen. |
| FR-21 | AD-12 er god, særlig at loggnivå alene ikke regnes som vern. Se L6 og H2 for hva som skal til for at testen faktisk beviser noe. |
| FR-22 | Bekreftelsen håndheves bare i frontend. Det er i tråd med PRD, men gjør M1 viktigere: serveren kan ikke vite om bekreftelsen er gitt. Teksten bør nevne at flagget innhold kan lagres i inntil 2 år. |

**Ærlighet:** Spinen og memlogen omtaler SHA-256, strukturerte svar, loggnivå og sikkerhetstiltak som risikoreduserende, ikke som garantier. Det er en styrke ved muntlig forsvar og bør beholdes i README.

---

## 3. Testbarhet

### 3.1 Kan hver FR testes uten nøkkel og nett på oppgitt nivå?

| FR | Nivå | Mulig uten nøkkel og nett? | Merknad |
| --- | --- | --- | --- |
| FR-1–3 | enhet + nettleser | Ja | Felles testvektorer i Python og JavaScript via `page.evaluate` på modulen er greit |
| FR-4–8 (struktur) | enhet + API | Ja | Referanseintegritet (`krav_ider` finnes, `id` er unike) krever `model_validator`, og bør testes eksplisitt. Innholdskvalitet hører til evalueringen, ikke testene. |
| FR-9 kopier | nettleser | Ja, men se M4 | Ekte utklippstavle i headless Chromium er ustabil |
| FR-10, FR-11 | nettleser | Ja, men se M4 | Krever at mock-porten kan styres per test |
| FR-12 | enhet/API | **Bare med H1** | Ellers leser testen den ekte `.env` |
| FR-13–15, FR-17 | API + nettleser | Ja | Testen av ekte demofiler kan først gå grønt etter E6 (M6) |
| FR-16 | API + nettleser | Ja, se M3 | |
| FR-18, FR-19 | API + nettleser | Delvis. Mapping fra SDK-unntak til feiltype krever H2 | |
| FR-20 | nettleser | Ja | Se L4 |
| FR-21 | API | **Bare med H2 og L6** | |
| FR-22 | nettleser | Ja | |

### 3.2 H1 – Testene kan bruke den ekte nøkkelen (høy)

Mens Syvert utvikler, ligger det en ekte nøkkel i `.env` i rotmappen, og kanskje i skallet. Hvis `konfig.py` bruker `env_file=".env"` og testene oppretter appen på vanlig måte, vil `uv run pytest`

- starte i vanlig modus, slik at FR-12-testen feiler eller blir falsk grønn
- i verste fall opprette den ekte adapteren, slik at ekte, betalte kall skjer i strid med AD-19 og NFR-6.

Spinen sier dessuten ikke *hvordan* mock-porten settes inn. Det er en arkitekturbeslutning, ikke en detalj.

*Tiltak (inn i AD-19):*

1. App-fabrikk: `lag_app(konfig: Konfig, kilde: KIKilde | None) -> FastAPI`. `main.py` bygger den ekte versjonen, og testene bygger sin egen. Alternativt `app.dependency_overrides`. Én metode velges og brukes overalt.
2. Autouse-fixture i `tests/conftest.py`: `monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)` og `Konfig(_env_file=None)`.
3. Nettverksvakt i alle tester utenom nettlesertestene (se M3), slik at et utilsiktet ekte kall *feiler* testen i stedet for å koste penger.
4. En test som bekrefter at `tests/` aldri importerer `app.ki.anthropic_kilde` uten falsk klient.

### 3.3 H2 – Adapteren er utestet, og AD-12-testen kan ikke gjennomføres (høy)

Mock-porten erstatter hele `app/ki/anthropic_kilde.py`. Da testes ikke:

- mapping fra SDK-unntak til feiltyper: `AuthenticationError` → `ugyldig_nokkel`, `RateLimitError` og «credit balance too low» → `kvote`, `APIConnectionError` → `nettverksfeil`, `APITimeoutError` og `TimeoutError` → `tidsavbrudd`
- fristen `asyncio.timeout(60)`
- at `max_retries=0` faktisk er satt
- at råteksten hentes byte for byte fra tekstblokken (AD-9), og at request-id og tokenbruk hentes ut eller merkes som ukjent
- at en falsk nøkkel ikke havner i logger eller feilsvar

AD-12 sier at «en falsk nøkkel» skal sendes «gjennom alle feiltyper». Med mock-port kommer nøkkelen aldri dit, så testen beviser ingenting.

*Tiltak:*

- Adapteren tar inn klienten, eller en `http_client`, som parameter. Testene bruker enten en falsk klient med en asynkron `messages.create`, eller SDK-en med en falsk HTTP-transport som returnerer 401, 429, 400 (kreditt), 529 og 500, samt et forsinket svar. Bekreft ved oppsett om `httpx2` har en `MockTransport` som `httpx`. Hvis ikke, er en falsk klient enklest.
- **Fristen må kunne injiseres:** `frist_s: float = FRIST_S` som parameter. Testen bruker 0,05 s og en falsk klient som sover lenger. En test som venter 60 sekunder blir ikke kjørt, og den gjør kjøringen treg.
- Test at klienten er opprettet med `max_retries=0`: Den falske transporten skal få nøyaktig én forespørsel ved 529 eller 500.
- Testen med falsk nøkkel og kjenningsstreng (AD-12) kjøres gjennom *denne* adapteren og kontrollerer logger og svar.

### 3.4 M2 – TrustedHost knekker TestClient (middels)

`TestClient(app)` sender `Host: testserver`. Med `allowed_hosts=["127.0.0.1", "localhost"]` får *alle* API-tester 400. *Tiltak:* felles fixture `TestClient(app, base_url="http://127.0.0.1")`. Ikke legg `testserver` til i produksjonskonfigurasjonen. Legg også inn en test som bekrefter at `Host: testserver` og `Host: evil.example` avvises.

### 3.5 M3 – Blokkering av nettverk i testene (middels)

- `TestClient` bruker ingen ekte socketer (ASGI i samme prosess), så blokkering av utgående tilkoblinger fungerer med den. **Men:** Å blokkere *opprettelse* av socketer, slik `pytest-socket --disable-socket` gjør som standard, knekker asyncio-løkken som TestClient og anyio starter, fordi den bruker `socket.socketpair()` (AF_UNIX på macOS). *Tiltak:* Blokker `socket.socket.connect`, `socket.create_connection` og `socket.getaddrinfo` for adresser utenfor loopback, med egen monkeypatch eller `pytest-socket` med `--allow-unix-socket --allow-hosts=127.0.0.1,::1`.
- I nettlesertestene kjører serveren som en levende Uvicorn-server. Startes den i en egen *prosess*, gjelder ikke monkeypatching av socketer der. *Tiltak:* FR-16 på serversiden bevises på API-nivå (TestClient, nettverksvakt og en port som feiler testen hvis den kalles, mot de ekte demorutene). Nettlesertesten beviser nettlesersiden med `page.route` som avbryter alt utenfor `127.0.0.1`. Hvis serveren i nettlesertester kjører i en *tråd* i samme prosess, kan vakten også gjelde der. Velg én modell og skriv den ned.

### 3.6 M4 – Oppsett for nettlesertestene (middels)

Spinen sier «pytest-playwright», men ikke:

- **Hvordan mock-porten når serveren.** *Tiltak:* fixture `levende_server(kilde)` som starter `uvicorn.Server(Config(lag_app(...), host="127.0.0.1", port=0))` i en tråd, venter på `started` og gir tilbake URL-en. Mock-porten må kunne styres per test: hvilket råsvar, hvilken feil og eventuelt hvilken forsinkelse. Alternativet `page.route(...).fulfill()` er enklere, men tester ikke servergrensen og bør bare brukes til frontendfristen.
- **Frontendfristen på 70 s.** Bruk `setTimeout` og `AbortController` med fristen som en konstant som kan overstyres i testen (for eksempel en `data-`-attributt eller eksportert konfig i `api.js`). Alternativet er Playwrights `page.clock` sammen med en route som aldri svarer. Ikke bruk `AbortSignal.timeout()` hvis klokkestyring er planen. Kontroller at Playwrights klokke styrer den før den tas i bruk.
- **Utklippstavlen (FR-9, FR-15).** Ekte lesing krever `context.grant_permissions(["clipboard-read", "clipboard-write"])` og er kjent for å være ustabil i headless Chromium og på tvers av operativsystemer. *Tiltak:* `page.add_init_script` som erstatter `navigator.clipboard.writeText` med en funksjon som lagrer argumentet i en variabel. Kontroller deretter teksten, inkludert redigeringer, og «Kopiert ✓». Kjør én test der stubben avviser, for å vise meldingen om manuell kopiering. Init-skript fra Playwright går utenom CSP uten `bypass_csp`.
- `<dialog>`: Esc, fokus tilbake og «Behold mitt utkast» kan testes direkte med `keyboard.press("Escape")` og `expect(...).to_be_focused()`. Det er ingen kjente problemer med det.

### 3.7 L6 – Loggtester som faktisk fanger lekkasjer (lav)

- Bruk både `caplog` (Python-logging) og `capfd` (stdout og stderr, som fanger `print`, advarsler og Uvicorn/Starlette-tracebacks). Kjenningsstrengen skal ikke finnes i noen av dem, og heller ikke i svaret.
- `TestClient` kaster serverunntak videre som standard. For å teste stien med uventet unntak og 500 må `raise_server_exceptions=False` brukes.
- Kontroller loggernavnene ved oppsett. AD-12 bruker `httpx2`, men det faktiske navnet må leses fra pakken, og bør testes: `logging.getLogger(navn).getEffectiveLevel() >= WARNING`.
- Feilstiene som skal dekkes: inputkontroll, 422 (feil body), `ValidationError` fra råsvar, hver adapterfeil (H2) og uventet unntak.

### 3.8 M5 – Feiltypene er ikke uttømmende (middels)

AD-10 har åtte typer. Disse tilfellene har ingen type:

- 400 `invalid_request_error`: tom kreditt (bør bli `kvote`, men må gjenkjennes på feilteksten) og ugyldig skjema eller forespørsel (en programmeringsfeil)
- 413 (for stor forespørsel)
- 500 og 529 (`overloaded`)
- FastAPIs 422 ved feil body
- uventede unntak

*Tiltak:* En mappingtabell i AD-10 eller i adapterens docstring, og én definert reservetype. Enten en ny `ukjent_feil` med tekst i `tekster.js`, som krever en liten UX-avklaring, eller en dokumentert regel om at 5xx og 529 blir `nettverksfeil` og alt annet `ufullstendig_svar`. 422 bør bli `for_kort`/`for_lang` der det gjelder, og ellers reservetypen. Frontend må vise reservetypen når den får en type den ikke kjenner.

### 3.9 L3 – Inputgrenser for nytt søknadsutkast (lav)

AD-14 dekker CV-tekst og annonsetekst, men ikke `validert_kravanalyse` som klienten sender tilbake til `/api/soknadsutkast`. Den går inn i prompten og påvirker kostnaden (NFR-7). *Tiltak:* Forespørselsmodellen bruker samme strenge skjema som `krav` med `max_length` per felt og et øvre antall krav (for eksempel 50). `analysert_input` går gjennom den vanlige lengdekontrollen.

---

## 4. Realistisk omfang og tekniske avhengigheter

### 4.1 Overkonstruert?

Nei, ikke i en grad som gir risiko uten grunnlag i PRD-en. Hvert tyngre element kan føres tilbake til et krav:

- SHA-256 og demofiler generert fra loggen → SM-C5 og NFR-12
- budsjettkontroll med verste tilfelle → NFR-8 og §8.1
- felles mellomromssett i Python og JavaScript → FR-2, FR-3 og FR-6
- tre skjemaer → AD-6 og NFR-7

Den heksagonale varianten er bevisst lett. Den reelle risikoen er **samlet volum** for én person med begrenset erfaring: tre testnivåer, evalueringsløype og vanilla-JS-tilstand med fokus- og dialogregler. *Tiltak:* Bygg en vertikal skive først (en analyse ende til ende med mock-port, én API-test og én nettlesertest), før bredden. Ta testoppsettet (H1, M2, M3, M4) i den første storyen, ikke i E6.

### 4.2 M6 – Avhengigheten mellom E6 og E4, og manglende lagret svar (middels)

- **Spinen sier ikke hva som skjer når en testkombinasjon mangler gyldig svar.** AD-16 velger «det første gyldige og fullstendige forsøket». Etter §8.1 gir et ufullstendig svar ingen nye forsøk, og budsjettstopp kan etterlate kjøringer som ikke er gjennomført. Med reserveplanen på én kjøring per testkombinasjon kan en T stå uten gyldig svar. Da kan FR-15 («hver av T1–T6 har et lagret svar») ikke oppfylles uten å bryte SM-C5. *Tiltak:* Bestem nå, med Syverts godkjenning, hva demomodus viser for en T uten gyldig svar. Ett alternativ er en tydelig melding: «Ingen gyldig lagret svar for T*n* – se resultattabellen.» Testen skal da kontrollere *den* oppførselen. Generer ikke nye svar utenfor evalueringen.
- **Rekkefølgerisiko:** E4 er beskyttet omfang og grunnlaget for NFR-14 og NFR-17, men kan først leveres etter E6. E6 krever nøkkel, budsjett, ferdig fasit og en stabil prompt. *Tiltak:* Planlegg evalueringen tidlig nok til at forsinkelser hos leverandøren eller nye promptversjoner (NFR-12 krever ny evaluering) ikke stopper leveransen. Testen «demofil identisk med loggpost» bør hoppe over med `skip` og en tydelig grunn til filene finnes, og bli obligatorisk i NFR-17-kontrollen. Den bør ikke feile før E6 eller fjernes.

### 4.3 M7 – Bekreft antakelsene ved oppstart (middels)

Spinen sier flere steder «bekreftes ved oppsett». Saml punktene i én spike (et halvt døgn) før E1:

1. `httpx` (TestClient) og `httpx2` (SDK) installeres side om side på Python 3.14. Kontroller importnavn og loggernavn.
2. pytest-playwright bruker sync-API-et og dermed `greenlet`. Kontroller at det finnes hjul for 3.14 på macOS, og at `uv run playwright install chromium` virker.
3. Strukturerte svar: Kontroller hvilke JSON Schema-begrensninger leverandøren godtar (`minLength`, `pattern`, `minItems`, `additionalProperties: false`). Pydantic-begrensninger som ikke støttes, kan gi 400 eller bli fjernet. Det er ufarlig fordi Pydantic validerer etterpå (AD-7), men skjemaet som sendes må fungere. Test dette offline mot skjemaet, og med ett ekte kall med fiktive data.
4. FastAPI og Starlette 1.x: Kontroller at TrustedHost, `StaticFiles` og TestClient har samme API som antatt, og hvordan en body uten Content-Type behandles (M1).
5. Hvordan SDK-en eksponerer request-id og `stop_reason` i versjonen som er låst.

### 4.4 L7 – Installasjon og verktøy (lav)

- **Chromium (~150 MB, krever nett).** NFR-17 sier at testene skal bestå fra en ny klone. Mangler Chromium, feiler nettlesertestene med en lite forståelig melding. *Tiltak:* README viser begge kommandoene (`uv run pytest -m "not browser"` uten Chromium, og hele kjøringen etter `playwright install`). Gjerne en `conftest`-sjekk som gir en tydelig melding om at du må kjøre `uv run playwright install chromium`. Hopp ikke stille over testene.
- **`.env` relativt til arbeidskatalogen.** Starter sensor appen fra en annen mappe, blir `.env` ikke funnet, og appen starter i demomodus uten forklaring. *Tiltak:* Les `.env` fra prosjektroten (avledet fra pakkestien), eller skriv ved oppstart hvilken modus appen startet i og hvorfor, uten å vise nøkkelen.
- **Asynkrone tester og Playwright.** Sync-API-et i pytest-playwright kan ikke kjøre inne i en aktiv asyncio-løkke. Hvis adaptertestene bruker `pytest-asyncio` i automodus, kan de kollidere. *Tiltak:* Bruk `anyio`-markøren, som følger med via Starlette, bare på adaptertestene. Unngå automodus.

---

## 5. Det som er bra og bør beholdes

- Nøkkelen er aldri i nettleseren, og bare én modul leser miljøet (NFR-18).
- Serveren er tilstandsløs, og nettleseren bruker ingen persistent lagring (FR-20).
- Demomodus har ingen referanse til porten, så FR-16 er synlig i strukturen, og FR-16 testes med nettverksblokkering, ikke bare med en mock-assert.
- Samme pipeline brukes i alle moduser og i evalueringen, og råsvaret bevares byte for byte (NFR-11).
- `max_retries=0`, og spinen forklarer at et avbrutt kall likevel kan faktureres.
- Feilformatet inneholder aldri brukertekst, og 422-behandleren er nevnt eksplisitt.
- Leverandørtabellen markerer usikkerhet som uavklart i stedet for å anta (NFR-2), og spinen påstår ikke GDPR-samsvar (NFR-4).
- Ordlyden «reduserer risiko» og «ikke en garanti» brukes konsekvent.

## 6. Forbehold

Denne gjennomgangen vurderer spinen, memlogen og PRD-en. Den beviser ikke at løsningen blir sikker. Påstander om oppførselen til FastAPI/Starlette 1.x, `httpx2`, Anthropic-SDK 2.14 og Playwright 1.65 er ikke kontrollert mot kildekoden til disse versjonene. De bør kontrolleres i spiken (M7). Funnene om CSP bygger på standardoppførselen i CSP nivå 3 i Chromium-baserte nettlesere.
