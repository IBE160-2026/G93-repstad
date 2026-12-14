# Utsatt arbeid

Funn fra kodegjennomganger som ikke hører til storyen der de ble funnet.

- source_spec: `_bmad-output/implementation-artifacts/spec-1-1-teknisk-spike-og-prosjektskjelett.md`
  summary: Appen forutsetter redigerbar installasjon (`uv sync`); ved `pip install .` eller `uv tool install` peker `PROSJEKTROT` inn i site-packages, og `web/` og `.env` finnes ikke.
  evidence: `PROSJEKTROT = Path(__file__).resolve().parent.parent` i `app/konfig.py`, og `web/` er ikke med i hjulet fra `uv_build`; må dokumenteres eller sikres med tydelig feilmelding senest i Epic 5.
- source_spec: `_bmad-output/implementation-artifacts/spec-1-1-teknisk-spike-og-prosjektskjelett.md`
  summary: Tester merket `browser` er unntatt nettverksvakten og har ennå ingen egen nettverkssperre.
  evidence: `nettverksvakt` i `tests/conftest.py` returnerer tidlig for markøren `browser`; må løses (f.eks. Playwright route-blokkering utenfor loopback) når nettlesertestene innføres.
- source_spec: `_bmad-output/implementation-artifacts/spec-1-1-teknisk-spike-og-prosjektskjelett.md`
  summary: Story-nøklene i `sprint-status.yaml` har æøå/é, er avkortet til 60 tegn, og datoene står som `MM-DD-ÅÅÅÅ`.
  evidence: Laget av BMAD-skriptet `sprint_plan.py` (som ikke skal endres); stemmer ikke med ASCII-konvensjonen i epic-konteksten eller med spec-filnavnet.
- source_spec: `_bmad-output/implementation-artifacts/spec-1-1-teknisk-spike-og-prosjektskjelett.md`
  summary: Unntaket for `DeprecationWarning` fra `opentelemetry._logs` i `pyproject.toml` må fjernes når FastAPI eller OpenTelemetry har rettet importen.
  evidence: FastAPI 0.165.0 importerer det utdaterte `opentelemetry._logs` (opentelemetry-api 1.46.1); unntaket er midlertidig og har ellers ingen oppfølging.
- source_spec: `_bmad-output/implementation-artifacts/spec-1-2-vertikal-skive-med-mock-port.md`
  summary: Nettlesertestene kjøres sist (`pytest_collection_finish` i `tests/conftest.py`) som midlertidig teknisk løsning; varig løsning er å kjøre dem i en egen pytest-kjøring eller prosess.
  evidence: pytest-playwrights `playwright`- og `browser`-fixturer varer hele økten og holder en asyncio-løkke i gang i hovedtråden, slik at AnyIO-tester og `asyncio.run` etter en nettlesertest feiler; en asynkron nettlesertest vil fortsatt feile.
- source_spec: `_bmad-output/implementation-artifacts/spec-1-2-vertikal-skive-med-mock-port.md`
  summary: AD-10-formatet gjelder ennå ikke uventede unntak (gir ren tekst 500), 405 på `/api/*`, ukjente `/api`-stier (faller til StaticFiles) eller kropp med ugyldig UTF-8.
  evidence: `app/api/feilbehandler.py` registrerer bare `KIFeil` og `RequestValidationError`; `web/js/api.js` gjør da `intern_feil` om til `server_utilgjengelig`. Hører til den globale feilbehandleren i Story 1.7/1.8.
- source_spec: `_bmad-output/implementation-artifacts/spec-1-2-vertikal-skive-med-mock-port.md`
  summary: `Rasvar.innstillinger` er en `dict` som kan endres selv om modellen er `frozen` (AD-9).
  evidence: `frozen=True` i Pydantic fryser ikke innholdet i `dict`; feltet fylles først av Anthropic-adapteren i Story 1.6, og bør da gjøres uforanderlig eller kopieres.
- source_spec: `_bmad-output/implementation-artifacts/spec-1-3-innliming-lengdekontroll-og-bekreftelse.md`
  summary: Tilbakeknappen kan gjenopprette siden fra nettleserens bfcache med tekst og bekreftelse i minnet; «alt forsvinner» er bare verifisert ved ny innlasting. Forespørsler har heller ingen øvre størrelse før JSON-parsing og trimming.
  evidence: Story 1.8. `Cache-Control: no-store` alene er ikke tilstrekkelig bevis på at tilbakefunksjonen ikke gjenoppretter tilstanden; det må testes i nettleseren (tilbake/frem etter en analyse). Størrelsesgrensen hører til sikkerhetsmellomvaren.
- source_spec: `_bmad-output/implementation-artifacts/spec-1-3-innliming-lengdekontroll-og-bekreftelse.md`
  summary: En enslig surrogathalvdel i JSON godtas av den strenge `str`-valideringen og kan gi `UnicodeEncodeError` senere i adapteren eller ved UTF-8-koding av svaret.
  evidence: Python og `Array.from` teller den likt (én), så lengdekontrollen er konsistent; bør gi 400 `ugyldig_foresporsel`. Story 1.6/1.8.
- source_spec: `_bmad-output/implementation-artifacts/spec-1-3-innliming-lengdekontroll-og-bekreftelse.md`
  summary: Skriving kan bli treg med flere MB innlimt tekst: hvert tastetrykk gir flere `Array.from` over begge felt og en `structuredClone` av tilstanden.
  evidence: `web/js/render/seksjon1.js`, `kanAnalysere` i `state.js`. Henger sammen med størrelsesgrensen i Story 1.8.
- source_spec: `_bmad-output/implementation-artifacts/spec-1-3-innliming-lengdekontroll-og-bekreftelse.md`
  summary: Visuelle og tilgjengelighetsdetaljer i seksjon 1 som ikke kreves av AC-ene.
  evidence: Story 5.2: hjelpeteksten nås ikke med Tab fordi deaktivert knapp ikke får fokus (teksten er synlig ved knappen); feltfeil annonseres ikke aktivt (bare via `aria-describedby` og fokus); 2 px feilkant flytter innholdet 1 px; tall som «15 000» kan brytes over linjer; visuell kontroll av fokusring, rød kant, rød teller og deaktivert knapp; små mål mot mockupen.

## Fra Story 1.5 (gjennomgang i steg 4, 2026-12-11)

- **Visuelle finjusteringer i seksjon 2 → Story 5.2:** dempet tekstfarge (`text-muted`, som `#374151` i mockupen) på kolonneoverskrifter og gruppeoverskrifter, dempet farge på «–» i kildekolonnen (som `.dash` i mockupen) og at innvendig luft i statusmerkene (`2px` vertikalt) følger mockupen (`2px 10px`). Ingen av dem bryter AC-ene.

## Fra Story 1.6 (gjennomgang i steg 4, 2026-12-12)

Disse punktene må være avklart **før første ekte KI-kall** (PF-7):

- **Global `Exception`-behandler i API-et → Story 1.7.** Adapteren gjør allerede uventede unntak om til `intern_feil`. Et unntak andre steder i en forespørsel gir fortsatt 500 som ren tekst, og Uvicorn logger tracebacken.
- **Vern mot `ANTHROPIC_CUSTOM_HEADERS` og proxy-variabler → Story 1.8.** SDK-en legger headere fra `ANTHROPIC_CUSTOM_HEADERS` til etter autorisasjonsheaderne, så de kan overstyre `x-api-key`, `Authorization` og `anthropic-version`. HTTP-klienten følger `HTTPS_PROXY` og lignende (`trust_env`). Aktuelle tiltak:
  - eksplisitte `default_headers`
  - en egen HTTP-klient med `trust_env=False`
  - å avvise oppstart når slike variabler er satt
  Velg tiltak i 1.8.

Lavere prioritet:

- **Nøytralisering av åpnende tagger og Unicode-varianter** (nullbreddetegn, fullbredde `＜`). Risikoen er liten, fordi brukerteksten ikke kan lukke sin egen blokk. Vurder det sammen med prompt-evalueringen i Epic 4.
- **Bredere AST-kontroll** av at modelloppsettet bare finnes i `prompts.py`: dict-literaler, posisjonelle argumenter og skript utenfor `app/`. Tas når evalueringen bygges i Epic 4.

## Fra Story 1.7 (gjennomgang i steg 4, 2026-12-12)

Disse punktene må være kontrollert **før første ekte KI-kall** (PF-7), i Story 1.8:

- **Rekkefølgen på mellomvaren.** `app.add_middleware` legger nye lag ytterst. Mellomvare som legges til etter `registrer_feilbehandlere(app)` (f.eks. TrustedHost eller en headermellomvare i 1.8), havner utenfor `FangUventet`, og unntak derfra når `ServerErrorMiddleware` og Uvicorn med full traceback. Tiltak: legg `FangUventet` til sist i `lag_app`, og test at den er ytterst av appens egne lag (`app.user_middleware[0]`).
- **Sikkerhetsheadere på alle svar.** I dag har bare det sanerte 500-svaret CSP, nosniff, `no-referrer` og `no-store` (`SIKKERHETSHEADERE` i `app/api/feilbehandler.py`). I 1.8 skal én mellomvare sette dem på alle svar (`no-store` bare på `/api`), fra samme konstant, så det ikke blir to kilder.

Lavere prioritet (1.8):

- **`BaseExceptionGroup`** som blander `CancelledError` og et vanlig unntak, er ingen `Exception` og slipper forbi `FangUventet`. Kan bare oppstå med task groups, som appen ikke har. Tiltak: `split(Exception)` og kast bare resten videre.
- **Avkortet svar etter påbegynt respons:** mellomvaren kan ikke erstatte et svar som er startet. Frontend må tolke et avkortet svar som feil. Ingen ruter strømmer svar i dag.

Visuelt (Story 5.2): `.env` som `<code>` i E2-meldingen slik mockupen viser, og kontroll med skjermleser av dobbel opplesning når varselboksen både har `role="alert"` og får fokus.

## Fra Story 1.8 (steg 3 og 4, 2026-12-12)

Løst i 1.8:
- rekkefølgen på mellomvaren (`FangUventet` ytterst, testet)
- sikkerhetsheadere på alle svar fra `SIKKERHETSHEADERE` i `app/api/sikkerhet.py`; `no-store` er endret fra «bare `/api`» til alle svar (beslutningspunkt 2)
- vern mot `ANTHROPIC_CUSTOM_HEADERS` (oppstarten stoppes), proxy-variabler (`trust_env=False`) og OpenTelemetry-spans (`open_telemetry=False`)
- `BaseExceptionGroup`, også nestede grupper uten tekst i tracebacken
- øvre størrelse på forespørsler (1 MiB, også uten `Content-Length`, testet direkte via ASGI med kropp i flere meldinger)
- enslig surrogathalvdel og ugyldig UTF-8 (400 `ugyldig_foresporsel`)

Står igjen:
- **Tilbake/fram (bfcache):** Playwright slår av bfcache som standard. Med bfcache slått på gjenoppretter Chromium ikke siden (grunn: `response-cache-control-no-store`, og «masked» selv uten `no-store`). Reell gjenoppretting er ikke observert. `pageshow`-behandleren er bare prøvd med en kunstig hendelse. Andre nettlesere er ikke testet.
- **404 og 405 under `/api`** følger ikke AD-10-formatet. Svarene har ingen brukerdata, og AD-10 har ingen feiltype for dem.
- **Avkortet svar etter påbegynt respons:** ugyldig JSON er testet i grensesnittet, en faktisk avbrutt HTTP-overføring er ikke. Ingen ruter strømmer svar i dag.
- **Samtidige forespørsler (kjent begrensning):** vakten bufrer inntil 1 MiB per forespørsel, og antall samtidige forespørsler er ikke begrenset. Det er akseptert fordi serveren bare lytter på `127.0.0.1`.
- **Injeksjonstesten** dekker kravtekst og sitat (1.8), forslag og begrunnelse (2.1) og søknadsutkastet (2.2). Løst.

## Fra Story 2.1 (steg 3, 2026-12-12)

- **`cv_grunnlag` kontrolleres ikke maskinelt** mot CV-teksten (utsatt i arkitekturen). Om forslagene bygger på CV-en, måles i evalueringen (SM-6, Epic 4).
- **Prompt `p2`:** forslagsreglene er skjerpet. Om modellen følger dem, er ikke målt (ingen ekte kall ennå).
- **Dobbel kravid i ett forslag** godtas av skjemaet og vises som én kravtekst i «Knyttet til» (beslutningspunkt 3).

## Fra Story 2.2 (steg 3 og 4, 2026-12-12)

- **Nytt utkast med samme tekst (Story 2.5):** tilbakemeldingen etter kopiering nullstilles når `generert_tekst` endres. Gir et nytt utkast nøyaktig samme tekst, nullstilles den ikke, og et kopisvar som henger kan gi «Kopiert ✓» for det nye utkastet. Løses med en generasjonsteller i 2.5 (utsatt etter beslutning i steg 4).
- **Ingen synlig `<label>` på utkastfeltet:** godkjent avvik (beslutningspunkt 3). Feltet er koblet til seksjonstittelen med `aria-labelledby`, mens EXPERIENCE.md ber om synlige etiketter på alle felt.
- **Statusfeltet og merket:** avklart i Story 2.3. Handlingsraden er `[merke] … [kopistatus] [Kopier søknadsutkast]`.
- **Stavekontroll:** bevisst slått på i utkastfeltet. Ekstern behandling ved utvidet stavekontroll og lagring i historikk for utklippstavlen er dokumentert i README.
- **Hele siden tegnes på nytt ved hvert tastetrykk** (fra før, også i seksjon 1). Ikke en feil; kan bli tregt ved store analyser.
- **Utklippstavlen** er bare testet med stubbet `navigator.clipboard.writeText` i Chromium, ikke med systemets utklippstavle eller andre nettlesere.

## Fra Story 2.3 (steg 3, 2026-12-12)

- **Merket i demomodus:** ingen egen sjekk av modus. Epic 3 tester at merket aldri vises i demomodus (beslutningspunkt 3).
- **Kontraktstridig `soknadsutkast` fra serveren (funnet i steg 4, fantes før 2.3):** `harAnalyseform` i `web/js/api.js` sjekker bare at feltet finnes, ikke at det er `null` eller tekst. Ved `med_utkast: true` og et `soknadsutkast` som ikke er tekst, kaster `tilLf` i `analyseFullfort` etter at `analyse` er byttet. Da står `pagaende` igjen, og siden blir låst. Serveren hindrer dette i dag (strengt skjema), men frontend bør validere typen før tilstanden endres.

## Fra Story 2.4 (steg 3, 2026-12-12)

- **Resultattabellen:** AC 6 krever at resultattabellen dokumenterer at prompten for nytt utkast ikke evalueres formelt (AD-15, U-6), og PF-15. Tabellen finnes ikke ennå (`eval/`). Merknaden står i README og føres inn når tabellen lages (beslutningspunkt 5).
- **Typen til `soknadsutkast` i `harAnalyseform`:** løses i Story 2.5 sammen med svarkontrollen for `/api/soknadsutkast` (beslutningspunkt 4).
- **Grensene 100 krav / 1 000 tegn er foreløpige [F]:** de skal kontrolleres mot svar på testdataene før de låses (U-7). Allerede åpent i `issues.md` fra arkitekturen.
- **Minstelengde på sitater (steg 4):** kildekontrollen (AD-8) godtar et sitat på ett tegn, for eksempel «a», som nesten alltid står i CV-teksten. Dette gjelder både KI-svar og krav fra klienten. En minstelengde ville endre AD-8 (planleggingsdokument) og er ikke gjort. README sier at kontrollen bare bekrefter at sitatet står i CV-teksten.
- **Story 2.5:** 422 `for_lang` for kravgrensene har `felt: null`. Frontend må vise den uten feltnavn (beslutningspunkt 1).

## Fra Story 2.5 (steg 3, 2026-12-12)

- **Avvik fra AD-18: tilstandsfeltet `sist_fullfort`** (`"analyse"`, `"utkast"` eller `null`). AD-18 har ingen fast form for hvilken handling som ble fullført sist, og den trengs for å vise «Nytt søknadsutkast er laget.» (beslutningspunkt 1). Feltet endres bare i `state.js`. ARCHITECTURE-SPINE er ikke endret.
- **Løst i 2.5:** typen til `soknadsutkast` i `harAnalyseform` (fra 2.3/2.4), `for_lang` med `felt: null` (fra 2.4, vises som `intern_feil` i seksjon 4, beslutningspunkt 6) og nullstilling av kopistatus ved nytt utkast med samme tekst (fra 2.2, `nullstillKopistatus` kalles etter `utkastFullfort`).
- **Feiltyper uten egen tekst i seksjon 4** (lengdefeil, 400, 409 og ukjente typer) får teksten for `intern_feil` (beslutningspunkt 6). Demomodus (409) kan ikke nås fra grensesnittet før Epic 3.

## Fra Story 2.5 (steg 4, 2026-12-12)

- **E1 i seksjon 4 har bare «Prøv igjen» (A2, godkjent):** følger EXPERIENCE.md ordrett. Fjernes bekreftelsen mens boksen vises, står den med en deaktivert «Prøv igjen» til neste handling (ny analyse eller nytt utkast). Seksjon 1 har også «Lukk».
- **Fokus ved feil:** varselboksen i seksjon 4 får fokus bare når fokus står på `body` eller på knappen. Har brukeren flyttet fokus selv mens kallet pågikk, flyttes det ikke. Samme regel som i seksjon 1.
- **Demomodus:** «Generer nytt søknadsutkast» er deaktivert uten forklaring i demomodus. Teksten «Krever vanlig modus …» kommer i Epic 3.
- **Feltfeil når genereringen feiler (følge av R5):** lengdefeil ved feltene (S0a) står når et nytt utkast startes. Feiler genereringen, erstatter feilen i seksjon 4 dem, fordi tilstanden har ett feilområde (AD-18). De kommer tilbake ved neste «Analyser».
- **Godtatt uten endring:** varselboksen har `role="alert"` og får fokus, så noen skjermlesere kan lese meldingen to ganger (samme mønster som i seksjon 1). Hjelpeteksten om bekreftelse står i seksjon 1, langt fra knappen i seksjon 4 (beslutningspunkt 2).

## Fra Story 3.1 (steg 3–4, 2026-12-12 og 2026-12-13)

- **Godkjenning av T1–T6:** testdataene er KI-utkast (PF-16), godkjent av Syvert 2026-12-13 etter R1–R5 og D1–D5. Endringer krever ny godkjenning. Låsing før formell evaluering skjer i Epic 4.
- **Atskillelse fra utviklingseksemplene (Story 4.4):** `tests/unit/test_testdata.py` hopper synlig over `data/utviklingseksempler/` (`skip`) så lenge mappen ikke finnes. Når 4.4 lager eksemplene, skal testen kjøres og ikke lenger hoppes over: ingen felles setning på minst 30 tegn i noen retning, og ingen fulle navn eller etternavn fra T1–T6. Kontrollen reduserer risikoen for overlapp, men beviser ikke uavhengighet.
- **Grensetilfeller for fasiten (4.2):** turnus (R2), autorisasjon som helsefagarbeider, legemiddelkurs og elektronisk pasientjournal i T3, og kassearbeid som kundeservice i T5. Status avgjøres bare i fasiten. Fasiten lages uavhengig av oversikten over planlagt dekning i spesifikasjonen. Den er et KI-utkast og skal ikke brukes som grunnlag (NFR-10).
- **Kontrollpunkt for Story 4.3 (R4, 2026-12-13):** prompten til KI-modellen bygges bare av innholdet i `cv_fil` og `annonse_fil`, og for nytt utkast av den validerte kravanalysen. `tittel`, `beskrivelse`, forventet matchgrad, `sprakscenario` og fasiten skal aldri inngå. Evalueringsskriptet i 4.3 bør ha en test som bekrefter dette. I dag leser ingen kode i `app/` `testkombinasjoner.json`, og `eval/` finnes ikke.
- **Merkelinjen sendes med (4.3):** første linje i hver CV og annonse sier at innholdet er fiktivt, og den er en del av modellens input. 4.3 bør følge med på om modellen nevner den i søknadsutkastet.
- **Test for AD-17 og PF-17 (Story 3.2 eller 4.2):** ingen `.py`-fil i `app/` og ingen fil i `web/` skal lese `data/fasit/` eller `data/utviklingseksempler/`. I dag gir `grep` ingen treff. Testen er utsatt for ikke å utvide omfanget av 3.1.
- **Kjent begrensning (evalueringsrapporten):** alle eksplisitte *mangler* står i T3 og bygger på at CV-en sier «jeg har ikke …». Andre former, som et dokumentert lavere nivå enn kravet, er ikke med i settet. ITIL i T1 og offentlig forvaltning i T4 er skjønnspunkter der modellen kan trekke for sterke slutninger.

## Fra Story 3.2 (steg 3, 2026-12-13)

- **Banneret i M1 og M2 (AC 5, beslutningspunkt 3):** nettlesertestene viser banneret i M0. Når «Vis analyse» og bytte av testkombinasjon finnes, skal 3.4 og 3.5 teste at banneret fortsatt er synlig i M1 og M2.
- **«Generer nytt søknadsutkast» i demomodus (beslutningspunkt 4):** knappen er deaktivert, men mangler forklaringen «Krever vanlig modus med API-nøkkel.». Seksjon 4 vises først med lagrede svar, så dette legges inn og testes i 3.4.
- **Test for AD-17 og PF-17 (beslutningspunkt 5):** testen for at `app/` og `web/` ikke leser `data/fasit/` eller `data/utviklingseksempler/` er flyttet fra 3.2 til 3.3, der `app/demo` begynner å lese `data/`.
- **«Vis analyse» er alltid deaktivert:** til listen over testkombinasjoner finnes (3.3).
- **AC 5 er foreløpig bare verifisert for M0 (steg 4):** banneret er testet synlig i M0 (`test_demomodus.py`). M1 og M2 finnes ikke før 3.4 og 3.5, og testene for banneret der skal legges til i de storyene.
- **D1, nullstilling ved bytte til demomodus (Story 3.6, AD-5):** i 3.2 skjer overgangen til demo bare ved oppstart, og `settStatus` nullstiller da `felter`, `bekreftet` og `feil`. Når brukeren velger demomodus etter E2 (3.6), må hele tilstanden fra vanlig modus nullstilles, med en regresjonstest per felt som setter feltet før byttet og kontrollerer verdien etter:
  - `felter` → `{ cv: "", annonse: "" }`, også verdiene på siden
  - `bekreftet` → `false`
  - `feil` → `null`, også varselboksene i seksjon 1 og 4
  - `pagaende` → `null`. Et kall som pågår, må ikke kunne skrive resultatet inn etter byttet.
  - `analysert_input` → `null`
  - `siste_analyse_feilet` → `false`
  - `sist_fullfort` → `null`, så statuslinjen ikke viser en melding fra vanlig modus
  - `analyse` → `null`, så seksjon 2 og 3 skjules
  - `utkast` → `null`, så seksjon 4 skjules, uten dialog (AD-5: modusbytte tømmer utkastet)
  - `demo` → `{ liste: [...], valgt: null, vist: null }` (M0)
  - `modus` → `"demo"`, og `grenser` beholdes
  - **Løst i 3.6:** `gaaTilDemomodus` i `state.js` nullstiller alle feltene over, også `demo.henter` fra 3.5. Det er én regresjonstest per felt i `tests/browser/test_demobytte.py`. `pagaende`, `sist_fullfort` og `demo` har alltid utgangsverdien når E2 vises, så for dem kontrolleres bare verdien etter byttet.

## Fra Story 3.3 (steg 3, 2026-12-13)

- **`tilgjengelig` (beslutningspunkt 2):** avgjøres foreløpig bare av om `data/lagrede-svar/T{n}.json` finnes som fil. I 3.4 skal `tilgjengelig` også ta hensyn til `mangler.json` og integritetskontrollen, slik at listen og `GET /api/demo/{id}` (404 eller 500) stemmer overens. Repoet har ingen demofiler før Epic 4, så alle seks er «Ikke tilgjengelig» nå.
- **«Vis analyse» (beslutningspunkt 3):** knappen blir aktiv for en tilgjengelig kombinasjon, men har ingen handling. Handlingen, M1 og M2 med dialogen og testene av dem kommer i 3.5.
- **Meldingen når listen ikke kan hentes (beslutningspunkt 5):** EXPERIENCE.md har ingen egen tekst for dette. Varselboksen viser bare den andre setningen fra AD-10-teksten for `server_utilgjengelig` eller `intern_feil`, uten fet første setning, og bare med «Lukk». Teksten bør avklares mot EXPERIENCE.md, sammen med demofeilmeldingene i 3.5.
- **D1 (3.6):** ved overgang til demomodus må listen også hentes (`GET /api/demo`), siden den bare hentes ved oppstart i demomodus nå. Løst i 3.6: listen hentes én gang ved byttet.
- **Plassholderfiler i testene (beslutningspunkt 7):** `tests/demodata.py` lager tomme `T{n}.json`. Når 3.4 innfører integritetskontroll i listen, må testene bytte til konstruerte demofiler i `tests/mockdata/`.
- source_spec: `_bmad-output/implementation-artifacts/spec-3-3-liste-over-testkombinasjoner.md`
  summary: Når `GET /api/demo` feiler, finnes det ingen vei tilbake. Etter «Lukk» står brukeren uten liste og uten melding, og teksten sier «prøv igjen» uten at det finnes en knapp. Teksten og muligheten for nytt forsøk skal avklares senest i Epic 5, før sluttlevering.
  evidence: Funnet i den åpne gjennomgangen i steg 4. `main.js` kaller `hentDemoliste` bare én gang i `start()`, og `lukkFeil` fjerner feilen uten å hente listen på nytt.

## Fra Story 3.4 (steg 3, 2026-12-13)

- **Flyttet til 3.5 (beslutningspunkt 8):** forklaringen «Krever vanlig modus med API-nøkkel.» ved «Generer nytt søknadsutkast» og testen av at banneret er synlig i M1 og M2. Begge krever at seksjon 4 vises med lagrede svar, og det kommer i 3.5.
- **3.5:** «Vis analyse» skal kalle `GET /api/demo/{id}` og vise demofeilmeldingene for `lagret_svar_ugyldig` og `lagret_svar_mangler` fra EXPERIENCE.md. Klikk på «Vis analyse» skal bruke den konstruerte `tests/mockdata/demofiler/T1.json`.
- **`tilgjengelig` (beslutningspunkt 3):** betyr foreløpig at en demofil finnes innenfor `lagrede-svar/` og at testkombinasjonen ikke står i `mangler.json`. Det betyr ikke at integriteten er kontrollert. Det skjer i `vis_lagret`.
- **Epic 4, formatet:** `eval/lag_demofiler.py` må skrive `Tn.json` som `Demofil` og `mangler.json` som en liste med `{testkombinasjon, evaluering_id, antall_forsok}` (beslutningspunkt 2). Hashene skal lages med `app/core/integritet.py`.
- **Epic 4, T1–T6-testen:** `test_hver_testkombinasjon_har_demofil_eller_mangelpost` hoppes over så lenge `data/lagrede-svar/` verken har demofiler eller `mangler.json`. Når de første filene finnes, kjøres testen og krever en gyldig demofil eller en mangelpost for hver T. Den er obligatorisk i NFR-17-sluttkontrollen og kan ikke skjule en manglende leveranse. Utsatt fra steg 4: en dokumentert mangel gir bare en `UserWarning` og regnes **ikke** som oppfylt FR-15, selv om `mangler.json` er gyldig og testen teknisk består. Epic 4 bestemmer hvordan NFR-17-sluttkontrollen fanger advarselen (for eksempel `-W error::UserWarning` eller en egen rapport) og rapporterer hver mangel som ikke oppfylt FR-15.
- **Epic 4, opphav:** SHA-256 er en integritetskontroll mot registrerte referanseverdier, ikke alene et bevis på at svaret kommer fra en ekte KI-kjøring. Sporingen mot evalueringsloggen gjøres i Epic 4.
- **PF-17-unntak:** `test_testdataene_deler_ikke_tekst_med_utviklingseksemplene[mockdata]` ser bort fra `tests/mockdata/demofiler/`, fordi demofilene må sitere CV1. Testen `test_demofilene_brukes_ikke_av_mockporten` viser at verken mock-porten, utviklingsserveren eller `app/ki` viser til dem.

## Fra Story 3.4 (steg 4, 2026-12-13)

- **Gjenværende begrensninger, akseptert innenfor prosjektets avgrensning:**
  - Stikontrollen i `app/demo/filer.py` gjelder stien i det øyeblikket den løses opp. Den verner mot lenker og stier i dataene, ikke mot noen som kan endre filsystemet samtidig. Forsvinner en demofil mellom kontrollen og lesingen, blir svaret `lagret_svar_ugyldig` i stedet for `lagret_svar_mangler`.
  - `_dato` godtar alle ISO 8601-former som `datetime.fromisoformat` godtar, også basisformatet, så lenge tidssonen er med.
  - `forsok`, `evaluering_id` og `sdk_versjon` valideres, men sammenlignes ikke med `mangler.json` eller evalueringsloggen. Det hører til sporingen i Epic 4.
  - Kontrollene reduserer risikoen for at endrede eller feilplasserte filer vises, men de er ingen absolutt garanti.
- **P4:** at `ValidationError` og `ValueError` fra `Rasvar`, `Metadata` og `behandle_rasvar` blir `lagret_svar_ugyldig`, er et forsvar uten egen test. Med de strenge kontrollene i `Demofil` er det ikke funnet noen demofil som når dit.

## Fra Story 3.5 (steg 3, 2026-12-13)

- **FR-15 er fortsatt ikke oppfylt:** «Vis analyse», M1, M2 og demofeilmeldingene er bare testet med konstruerte testfixtures (`T1.json` og varianter laget i `tmp_path`). Repoet har ingen lagrede svar, så i appen står alle kombinasjonene som «Ikke tilgjengelig» fram til Epic 4.
- **Godkjente avvik og utvidelser av AD-18** står i spesifikasjonen (Design Notes), ikke her: de er ikke utsatt arbeid.
- **Ny henting av demolisten** er ikke en del av 3.5, og punktet om den står åpent til Epic 5 (`issues.md`).

## Fra Story 3.6 (steg 3, 2026-12-13)

- **FR-15 er fortsatt ikke oppfylt:** demovisningen etter byttet er bare testet med den konstruerte testfixturen T1, ikke med ekte lagrede svar. Det kontrolleres i Epic 4.
- **Ekte avvist nøkkel:** at Anthropic svarer 401 og at det blir `ugyldig_nokkel`, er testet med en falsk SDK-klient. En prøve med ekte nøkkel krever egen godkjenning (PF-7).

## Fra Story 4.1 (steg 3, 2026-12-13)

- **Formatet er låst når fasiten er påbegynt:** formatene `f1` (fasit) og `s1` (evalueringsskjema), malen for resultattabellen og reglene i `eval/beregning.py` endres etter det bare med Syverts godkjenning og en dokumentert grunn (U-4, NFR-10). En endring gir ny formatversjon.
- **Koblingen til forsøksloggen (Story 4.3):** `evaluering_id`, `request_id`, `rasvar_sha256` og at forsøket har `formell: true`, kontrolleres mot `eval/logg/forsok.jsonl` når loggen finnes. Formatet kontrollerer bare formen i dag.
- **Generering av resultattabellen (Story 4.5):** malen er fastsatt, men skriptet som fyller den ut fra skjemaene og loggen, lages når det finnes ekte data. Tekniske feil, kostnad og variasjon mellom kjøringene hentes da fra loggen.
- **Kjente begrensninger i formatet:** valideringen viser at utdragene står ordrett i CV- og annonseteksten, ikke at de faglige vurderingene er riktige. Alle vurderinger gjøres av én person.

## Fra Story 4.1 (steg 4, 2026-12-13)

- **D1 Kjøring av `eval/` utenfor testene (Story 4.3):** `beregning.py` importerer `formater` med modulnavn og virker i dag bare når `eval/` står på `sys.path` (testene laster modulene med `importlib`). Evalueringsskriptet i 4.3 bestemmer hvordan skriptene startes, uten å legge `eval` inn i `app/` eller endre `pyproject.toml` uten godkjenning.
- **D2 Plan og forsøk (Story 4.3):**
  - Det planlagte antallet kjøringer (`planlagte` i `vurder_testkombinasjon`) skal hentes fra plan-posten i forsøksloggen, ikke angis fritt.
  - Sammenhengen mellom `forsok` og `utfall` skal kontrolleres mot loggen, og om `ikke_gjennomfort` kan ha `rasvar_sha256`. Det samme gjelder at `ikke_gjennomfort` skyldes tre tekniske feil eller budsjettstopp.
- **D3 Fullstendighet mot råsvaret (Story 4.3–4.5):** kontrollene i `eval/FORMAT.md` under «Fullstendighet mot råsvaret» skal gjøres maskinelt, også den øvre grensen for `forslag_indeks`.
- **D4 Tall per testkombinasjon (Story 4.5):** antall forsøk, tekniske feil og kostnad per kjøring og per testkombinasjon hentes fra forsøksloggen. `Kjoringsresultat` har dem ikke.
- **D5 Rapportering i resultattabellen (Story 4.5):**
  - fremheving av brudd på SM-1 og SM-2 i T6
  - om den planlagte evalueringen er fullført
  - skillet mellom budsjettstopp og ikke bestått
  - kontroll av at fasitfila er uendret siden den låste commiten, og at commiten oppgis i tabellen

  `samlet()` gir bare bestått for T1–T5 og `t6_bestatt`.

## Fra Story 4.2 (steg 3a, 2026-12-14)

- **Fasiten skrives av Syvert (steg 3b).** *(Utdatert: se «Status per 2026-12-14» nederst.)* Testene i `tests/unit/test_fasit.py` og `tests/unit/test_fasitlaas.py` hoppes synlig over til fasiten og låsefila finnes. Logikken er testet med konstruerte filer i `tests/unit/test_fasit_kontroll.py`.
- **Låsefila `eval/fasit-laas.json`** lages i steg 5 med et hjelpeskript. Skriptet vises og godkjennes før det kjøres. `eval/formater.py` er låst sammen med `FORMAT.md` og `beregning.py`, fordi formatvalideringen også er en del av reglene. Spesifikasjonen nevnte bare de to siste.
- **Story 4.3** skal teste at prompten aldri inneholder noe fra `data/fasit/` (R4).
- **Story 4.5** skal oppgi commiten for den låste fasiten i resultattabellen.

## Fra Story 4.2 (steg 3b, 2026-12-14)

- **Fremgangsmåte for fasiten: alternativ A (helt manuelt). *Utdatert: ble ikke fulgt fullt ut, se «Status per 2026-12-14» nederst.*** Syvert valgte A etter en gjennomgang av konsekvensene av en KI-assistert fasit for NFR-10, PF-16, akseptansekriterium 1 i 4.2 og den formelle evalueringen. Konsekvensene er:
  - Feilene i fasiten og i svaret går sannsynligvis i samme retning (Claude mot Claude).
  - Målestokken kommer fra samme kilde som testdataene.
  - Kvalitetssikring av et utkast gir forankring.
  - Den som lager listen over krav, avgjør også hva som telles som funnet.

  Alternativene B–D er ikke tatt i bruk.
- **Avvik for T1 F1** *(utdatert: avviket gjelder hele fasiten, se «Status per 2026-12-14» nederst)*: ChatGPT har bistått med valg av kilde og med formuleringen. Avviket er dokumentert i `eval/fasit-opphav.md` og skal stå under «Kjente begrensninger» i resultattabellen og i README. Kravene er uendret.
- **Reserveplan (NFR-13): én formell kjøring per testkombinasjon.** Syvert valgte dette 2026-12-14 av tidshensyn, før noen formell kjøring er gjort og før noen KI-svar på T1–T6 er sett. Ifølge PRD §8.1 må beslutningen loggføres før første evalueringskjøring. Det skjer i plan-posten i `eval/logg/forsok.jsonl` (`planlagte_kjoringer: 1`, Story 4.3–4.4), med begrunnelsen «tid», og føres i resultattabellen. Antallet kan ikke reduseres eller økes ut fra resultatene etter at evalueringen har startet. T1–T6 beholdes. Begrensningen er at én kjøring ikke viser hvor mye resultatene varierer (NFR-13).
- **Endret fremgangsmåte for T2–T6 (Syvert, 2026-12-14, etter at T1 er godkjent):** ChatGPT lager forslag til komplette fasiter. Syvert kvalitetssikrer og godkjenner dem, og Claude registrerer og kontrollerer dem mekanisk.
  - Begrunnelse: tidsbegrensning før fristen.
  - Dette erstatter alternativ A for T2–T6, og det er et klart avvik fra NFR-10, PF-16 og akseptansekriterium 1. Kravene er uendret.
  - Avviket er dokumentert i `eval/fasit-opphav.md`, `eval/FORMAT.md` og under «Kjente begrensninger» i `eval/resultattabell-mal.md` og README.
  - Formatet, testdataene og suksesskriteriene er uendret. Alle seks fasitene låses før den formelle evalueringen.
- **Status per 2026-12-14, før låsing.** Denne listen erstatter punktene over om alternativ A og «Avvik for T1 F1», som nå er utdatert.
  - Hele fasiten T1–T6 har KI-bistand fra ChatGPT. NFR-10, PF-16 og akseptansekriterium 1 er ikke oppfylt, selv om Syvert har gjennomgått og godkjent alt innhold.
  - T1 F10 og T1 F6 er korrigert før låsing etter forslag fra ChatGPT (se `eval/fasit-opphav.md`).
  - Overlappende CV-belegg er beholdt. Nært beslektede krav kan påvirke én-til-én-koblingen hvis appen slår sammen krav. Dette er beskrevet under «Kjente begrensninger».
  - Det er en metodisk usikkerhet at fasiten og appen kan dele tolkningsfeil. At modellene kommer fra ulike modellfamilier, dokumenterer ikke lavere risiko.
  - **Reserveplanen** med én formell kjøring per testkombinasjon er valgt før formelle KI-kjøringer. Den skal registreres i evalueringsplanen (plan-posten, `planlagte_kjoringer: 1`) før første formelle kjøring. Én kjøring gir ikke grunnlag for å vurdere variasjon mellom gjentatte kjøringer.

## Fra Story 4.2 (steg 4, 2026-12-14)

- **Story 4.3–4.4:** evalueringsskriptet må selv kontrollere `eval/fasit-laas.json` og avvise formelle kjøringer ved manglende eller ugyldig lås, som en hard feil og ikke en skip. Låsetesten i `tests/unit/test_fasitlaas.py` feiler fra steg 5 i Story 4.2 når låsefila mangler. Den er likevel ikke en sperre i selve kjøringen.
- **Story 4.3:** utvidelser av låsens regelfiler, for eksempel et nytt vurderingsskript i `eval/`, må godkjennes av Syvert og dokumenteres før første formelle kjøring.
- **Story 4.5:** med reserveplanen (én kjøring) rapporteres «Variasjon mellom kjøringene» som «ikke vurderbar (én kjøring)».

## Fra Story 4.3 (steg 3, 2026-12-14)

- **Story 4.4, før første ekte kall:** kontroller prisene i `eval/budsjett.py` (USD 0,10 og 0,50 per million tokens, fra arkitekturen) mot Anthropics gjeldende prisliste for `claude-haiku-5-5`. Prisene er merket «ikke verifisert». En endring krever Syverts godkjenning.
- **Story 4.4:** foreslå at `eval/kjor_evaluering.py`, `eval/forsokslogg.py`, `eval/budsjett.py` og `eval/laaskontroll.py` legges inn under `regler` i `eval/fasit-laas.json` før første formelle kjøring. Det krever Syverts godkjenning og en synlig oppdatering av låsefila og av `REGLER` i låsetesten og låsekontrollen.
- **Anslaget for verste tilfelle er ikke en garantert øvre grense.** Input-tokens anslås som antall tegn i systemprompt, brukerprompt og svarskjema. Ukjent tokenforbruk registreres som kostnaden i verste tilfelle, aldri som 0.
- **Avbrutte forsøk:** et forsøk som bare har posten `fase: "startet"` (skriptet stoppet midt i kallet), regnes som brukt, med kostnaden i verste tilfelle. Det teller mot grensen på tre forsøk og gir et nytt forsøk ved gjenopptakelse.
- **Budsjettgulv ved ny evaluering:** budsjettgrunnlaget er det høyeste av oppgitt `startforbruk` og det loggen allerede viser (tidligere grunnlag pluss registrerte kostnader), slik at budsjettet aldri nullstilles.
- **D3 (fullstendighet mot råsvaret)** er flyttet til Story 4.5, der skjemaene kontrolleres mot loggen.
- **Plattform:** låsen mot samtidige kjøringer bruker `fcntl.flock`, som bare finnes på Unix (macOS og Linux). Windows-støtte for evalueringsskriptet er ikke verifisert og implementeres ikke i 4.3.

## Fra Story 4.4 (steg 3, 2026-12-14)

- **Plattform (presisert):** evalueringsskriptene (`eval/kjor_evaluering.py` og `eval/kjor_utvikling.py`) krever foreløpig Unix (macOS eller Linux) fordi de bruker `fcntl`. Windows støttes ikke, og Windows-støtte implementeres ikke i Story 4.4.
- **Prisene er verifisert** 2026-12-14 mot https://platform.claude.com/docs/en/about-claude/pricing. Punktet fra 4.3 om at prisene må kontrolleres, er løst. Kilden er ført i `eval/budsjett.py` og `eval/evalueringsbeslutninger.md`.
- **Utviklingskall er bare tillatt før første formelle evaluering.** Da inngår alle utviklingskostnader i budsjettgrunnlaget for den formelle evalueringen, uten dobbelttelling.
- **Utvidelse av fasitlåsen:** den konkrete endringen legges fram etter utviklingskallene og gjøres bare med Syverts godkjenning. De 21 opprinnelige låste filene står urørt.
- **D3 (fullstendighet mot råsvaret)** er fortsatt åpent for Story 4.5.

## Fra Story 4.6 (2026-12-14)

- **Løst: punktene fra Story 3.4 om Epic 4.**
  - **Formatet:** `eval/lag_demofiler.py` skriver `Tn.json` som `Demofil`, og ved behov `mangler.json` som `Manglerpost`-liste, med hashmetoden i `app/core/integritet.py`.
  - **T1–T6-testen:** testen er ubetinget og hoppes ikke over. `test_ekte_t1_t6_kontrollen_uten_advarsler` gjør advarsler om til feil for repoets egne data, så en framtidig mangelpost kan ikke passere sluttkontrollen ubemerket. Den viser da at FR-15 ikke er oppfylt for den testkombinasjonen.
  - **Opphavet:** `test_ekte_demofiler_er_identiske_med_det_loggen_gir` lager demofilene på nytt fra `eval/logg/forsok.jsonl` og sammenligner dem byte for byte. `forsok`, `evaluering_id`, `request_id` og `sdk_versjon` kontrolleres mot loggposten og planen.
- **Løst: FR-15 er oppfylt for T1–T6** (punktene fra Story 3.5 og 3.6). Alle seks har en gyldig, ekte demofil fra E1, og visningen er testet i API-et og nettleseren med de ekte filene. Det gjelder bare demomodus. KI-kvalitetsmålene i `eval/resultattabell-E1.md` er uendret: alle seks er «ikke bestått».
- **Metodisk begrensning (akseptert):** hashkontrollen og sporingen mot forsøksloggen er ikke et kryptografisk bevis på opphav. Loggen er ikke signert. Sporingen viser bare at demofilene stemmer med loggen slik den ligger i repoet.
- **Teknisk begrensning (akseptert):** en uventet valideringsfeil når `Demofil` bygges, for eksempel et kjøringsnummer utenfor 1–3, gir en Python-feilmelding i stedet for en kort feilmelding fra skriptet. Ingen fil skrives.
- **Akseptert:**
  - `FRIST_S` og flock-låsen er kopiert inn i skriptet, slik at det ikke importerer adapteren eller SDK-en. En test holder innstillingene lik `kjor_evaluering.INNSTILLINGER`.
  - Alle andre filer i `data/lagrede-svar/` enn `.gitkeep`, også `.DS_Store`, regnes som konflikt.
- **Fortsatt åpent:** P4 fra Story 3.4 (forsvaret uten egen test).
