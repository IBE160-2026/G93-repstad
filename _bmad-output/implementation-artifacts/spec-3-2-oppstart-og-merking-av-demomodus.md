---
title: 'Story 3.2 – Oppstart og merking av demomodus'
type: 'feature'
created: '2026-12-13'
status: 'done'
review_loop_iteration: 0
baseline_commit: 'eadce96d444fa13c31b893174ad61e8b48408b18'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-3-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Uten nøkkel svarer serveren allerede `modus: "demo"` og 409 `ikke_tilgjengelig_i_demo`, men siden ser ut som vanlig modus: ingen banner, redigerbare felt med plassholder for innliming og ingen forklaring. Ingrid ser ikke at hun er i demomodus.

Kartlagt i koden (baseline `eadce96`):

| Del | Finnes | Mangler |
| --- | --- | --- |
| API (AD-5) | `Konfig.modus`, `GET /api/status` gir `demo` uten nøkkel, og begge KI-rutene gir 409 uten å kalle porten. Testene er `tests/api/test_status.py:18–27`, `test_analyse.py:63` og `test_soknadsutkast.py:90, 358`. | – |
| Tilstand | `modus`, `demo: { liste, valgt, vist }`. `kanAnalysere` krever vanlig modus. | En vakt i `settFelt` i demomodus, og tømming av feltene når status sier demo |
| Grensesnitt | Personvernboksen skjules allerede når modus ikke er vanlig. Låst feltstil (`.input-field:read-only`, stiplet kant) og tokenene `demo-*` finnes. | Banner, demotittel, låste felt, forklaring, «Vis analyse», «Analyser på nytt» med «Krever vanlig modus …» og demotekstene |
| Nettlesertester | `testserver` og `side` i vanlig modus med falsk nøkkel og `MockKilde` | En fixture for demomodus |

**Approach:** Bare frontend og nettlesertester. Modus avgjøres bare av `GET /api/status`. `state.js` er fortsatt eneste sted tilstanden endres. Rendringen viser M0 når `modus === "demo"`. Vanlig modus skal se ut og oppføre seg som før.

## Boundaries & Constraints

**Always:**
- Tekstene står ordrett som i EXPERIENCE.md og ligger bare i `tekster.js`:
  - **Banner:** «**Demomodus** – du ser lagrede svar for fiktive eksempler. Ingenting sendes til en AI-tjeneste. Vil du analysere egen tekst, trenger du vanlig modus med API-nøkkel (se README).»
  - **Låste felt:** «🔒 Feltene er låst i demomodus. Demomodus viser bare de forhåndsdefinerte testkombinasjonene. Slik analyserer du egen tekst: se «Vanlig modus» i README.»
  - **Deaktivert:** «Krever vanlig modus med API-nøkkel.»
- **Banneret:**
  - Det er første element i `<body>`, over toppteksten, med `role="status"`.
  - Det har ingen lukkeknapp og står i full bredde i stilen `demo-banner`.
  - Det er skjult når modus ikke er demo.
- **Seksjon 1 i M0:**
  - Tittelen er «Velg testkombinasjon».
  - Feltene er tomme, har `readonly` og stiplet kant, og har ingen plassholder.
  - Forklaringen står over feltene.
  - Personvernboksen, varselboksen for analyse og hjelpeteksten for «Analyser» vises ikke.
  - «Vis analyse» er synlig og deaktivert.
  - «Analyser på nytt» er synlig og deaktivert, med «Krever vanlig modus med API-nøkkel.» knyttet til knappen med `aria-describedby`.
- **FR-17:**
  - Teksten kan ikke endres ved skriving, innliming, sletting eller dra og slipp.
  - `settFelt` gjør ingenting i demomodus, i tillegg til `readonly`.
- **FR-16:** ingen forespørsel til `/api/analyse` eller `/api/soknadsutkast` fra siden, og `MockKilde.kall == []`.
- Bare falsk nøkkel eller ingen nøkkel, `_env_file=None` og eksplisitt innsatt mock-port i testene.

**Ask First:** endringer i backend og API-kontrakten, tekster som avviker fra EXPERIENCE.md, endringer i README-overskrifter, og nye felt i AD-18-formen.

**Never:**
- Listen over testkombinasjoner og `GET /api/demo` (3.3), og lagrede svar og M1/M2 (3.4–3.5).
- Bytte til demomodus etter E2 (3.6).
- Lesing av `data/`.
- Ekte KI-kall og nye avhengigheter.
- Endringer i planleggingsdokumentene.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Start uten nøkkel | `GET /api/status` gir `demo` | M0: banner, demotittel, låste og tomme felt, forklaring, to deaktiverte knapper, ingen personvernboks | – |
| Start med nøkkel | `vanlig` | S0 som før: ingen banner, forklaring eller «Vis analyse» | – |
| Tekst i feltene før status | Nettleseren har fylt inn tekst, deretter `demo` | Feltene tømmes, og tilstanden har tomme felt | – |
| Skrive, lime inn, slette, slippe tekst | M0 | Verdien og tilstanden er uendret | – |
| Klikk på deaktiverte knapper | M0 | Ingen forespørsel, og ingen endring | – |
| Status feiler | Nettverksfeil | Som før (utenfor 3.2), ingen banner | – |

</frozen-after-approval>

## Code Map

- `web/index.html` -- banner først i `<body>`. Forklaring i seksjon 1. «Vis analyse» og demohjelpetekst i `.handlingsrad`.
- `web/js/tekster.js` -- `demobannerUthevet`, `demobanner`, `seksjon1Demo`, `lasteForklaring`, `visAnalyse`, `kreverVanligModus`. Kommentaren på linje 2 oppdateres.
- `web/js/state.js:47` `settStatus` -- ved `demo` tømmes `felter`, og `bekreftet` settes til `false` (AD-5). `settFelt:54` returnerer i demomodus. `kanAnalysere:74` er uendret.
- `web/js/render/seksjon1.js:68` `tegnSeksjon1` -- greiner på modus:
  - tittel og plassholdere
  - `readOnly` (`pagaende !== null` eller demo)
  - feltverdien settes fra tilstanden i demomodus
  - tegnteller skjules i demomodus
  - knappetekster og `aria-describedby`
- `web/js/render/demobanner.js` (ny) -- `tegnDemobanner(tilstand, el)`: viser eller skjuler banneret. Teksten settes med `textContent`.
- `web/js/main.js:87` `settTekster`, `:116` `tegn` -- nye elementer og tekster. Ingen nye hendelser som endrer tilstand.
- `web/css/app.css` -- `.demo-banner` (tokenene `demo-*`, `borderBottom` 2 px) og forklaringslinjen. `.input-field:read-only:112` gjenbrukes.
- `tests/browser/conftest.py:71` -- ny `demoserver` med `Konfig(_env_file=None, anthropic_api_key=None)` og `MockKilde()`, og `demoside` med samme nettverksvern som `side`.
- `tests/browser/test_demomodus.py` (ny) -- M0, FR-17, FR-16 og regresjon i vanlig modus.
- `tests/unit/test_frontend_struktur.py` -- skal fortsatt være grønn (ingen inline skript, `samtykke`, fargetokens).
- `README.md:48–57` -- setningen «Foreløpig rapporterer appen bare at den er i demomodus» oppdateres.

## Tasks & Acceptance

**Execution:**
- [x] `web/js/tekster.js`, `web/index.html` og `web/css/app.css` -- tekster, elementer og stil.
- [x] `web/js/state.js` -- demovakt i `settFelt`, og tømming i `settStatus`.
- [x] `web/js/render/demobanner.js`, `web/js/render/seksjon1.js` og `web/js/main.js` -- rendring av M0.
- [x] `tests/browser/conftest.py` og `tests/browser/test_demomodus.py`:
  - banneret er første element, med `role="status"`, ordrett tekst, uten knapp og synlig
  - tittelen, de låste feltene (`readonly`, stiplet kant, tomme, uten plassholder) og forklaringen
  - knappene og `aria-describedby`, og at personvernboksen ikke vises
  - skriving, innliming, `Delete` og dra og slipp
  - ingen KI-forespørsler, og `kall == []`
  - tekst i feltene før status tømmes
  - vanlig modus er uendret
- [x] Mutasjonskontroll: banneret ikke først, felt som kan redigeres, personvernboks synlig, og en forespørsel fra demomodus.
- [x] `README.md`, spesifikasjonen, `sprint-status.yaml`, sesjonsloggen og `issues.md`.

**Acceptance Criteria:** Akseptansekriteriene i `epics.md` for Story 3.2 gjelder ordrett. API-kriteriet (409 uten kall) er dekket av de eksisterende testene i tabellen over, og de skal fortsatt være grønne.

## Design Notes

**Beslutningspunkter (anbefaling først):**
1. **Seksjon 1 uten liste:** listen T1–T6 er Story 3.3. I 3.2 viser M0 tittel, forklaring, tomme låste felt og knapper, men ingen liste. Alternativ: en tom plassholder for listen.
2. **Tegnteller og plassholdere i demomodus:** skjules, fordi feltene ikke er til innliming. Alternativ: vis «0 / 15 000 tegn».
3. **AC 5 (banneret i M0, M1 og M2):** testes for M0 nå. Testene for M1 og M2 legges til i 3.4 og 3.5 og føres i `deferred-work.md`. Alternativ: ingen oppfølging.
4. **«Generer nytt søknadsutkast» med forklaring i demomodus:** seksjon 4 vises ikke før lagrede svar finnes, så dette utsettes til 3.4. Alternativ: legge det inn nå uten at det kan testes synlig.
5. **Test for at `app/` og `web/` ikke leser `data/fasit/` eller utviklingseksemplene (fra 3.1):** flyttes til 3.3, der `app/demo` begynner å lese `data/`. Alternativ: legge den inn nå.
6. **Henvisningen til «Vanlig modus» i README:** README har overskriftene «Demomodus og vanlig modus» og «Aktivere vanlig modus med egen nøkkel». Teksten beholdes ordrett, og README endres ikke. Alternativ: legge til en overskrift «Vanlig modus».

## Verification

**Commands:**
- `uv run --offline --locked --no-sync pytest` og `pytest --nf` -- alt grønt uten nøkkel og nett.
- `ruff check`, `ruff format --check`, `git diff --check` og `node --check` på de endrede JS-filene.
- `git diff --quiet eadce96 -- pyproject.toml uv.lock _bmad-output/planning-artifacts app data` -- ingen endringer.

**Manual checks:** ingen ekte KI-kall. Ingen lesing av en ekte nøkkel.

## Arbeidsnotater (steg 3, 2026-12-13)

- **Beslutningspunkt 1–6** er godkjent og gjennomført som anbefalt.
- **Frontend:**
  - `index.html` har fått banneret som første element i `<body>`, forklaringen i seksjon 1, «Vis analyse» og `#demo-hjelp`.
  - `tekster.js` har fått demotekstene ordrett fra EXPERIENCE.md.
  - `app.css` har fått `.demo-banner` (tokenene `demo-*` og 2 px kant under) og `.laast-forklaring`.
  - Det nye `render/demobanner.js` viser banneret.
  - `render/seksjon1.js` tegner M0: tittel, plassholdere og tittelen for vanlig modus settes nå også ved tegning, så de følger modus.
- **Tilstand (`state.js`):**
  - `settStatus` tømmer feltene, bekreftelsen og feil når status sier demo.
  - `settFelt` endrer ingenting i demomodus, men tegner siden på nytt. En endring som likevel skulle nå feltet, settes da tilbake.
- **Tester:**
  - Fixturene `demoserver` og `demoside` i `tests/browser/conftest.py` starter appen uten nøkkel, med `_env_file=None` og en eksplisitt innsatt `MockKilde`. `demoserver` feiler hvis porten blir kalt. Serverstarten og nettverksvernet er felles med `testserver` og `side`.
  - `tests/browser/test_demomodus.py` har 8 tester:
    - status `demo`
    - banneret: første element, `role="status"`, ordrett tekst, ingen knapp, over toppteksten, gul flate og 2 px kant
    - M0: tittel, låste og tomme felt med stiplet kant uten plassholder og teller, forklaring, knappene, beskrivelse via `aria-describedby`, ingen personvernboks
    - FR-17: skriving, innliming (`insert_text`), `Backspace`, `Delete`, `insertText` (som ved innliming og slipp), og en endring som omgår `readonly`
    - FR-16: klikk og tastetrykk på de deaktiverte knappene gir ingen forespørsel
    - autofylt tekst tømmes når status sier demo
    - vanlig modus er uendret
    - en feilet status gir ingen demoelementer
  - Ekte dra og slipp fra et annet program er ikke testet. `insertText` er standardhandlingen ved slipp av tekst.
- **API-kriteriet** er dekket av de eksisterende testene `test_status.py:18–27`, `test_analyse.py:63` og `test_soknadsutkast.py:90, 358`, som fortsatt er grønne.
- **Mutasjoner, alle fanget:**

  | Mutasjon | Røde tester |
  | --- | --- |
  | Banneret etter headeren | 1 |
  | Feltene uten `readonly` | 1 |
  | Feltene uten `readonly` og uten vakt i `settFelt` | 2 |
  | Personvernboksen synlig | 1 |
  | `POST /api/analyse` fra demomodus | 3 |
  | Feltene tømmes ikke | 1 |
  | Tegnteller synlig | 1 |
  | Forklaringen ikke knyttet til knappen | 1 |
- **Utsatt** (`deferred-work.md` og `issues.md`):
  - banneret i M1 og M2 (3.4 og 3.5)
  - «Generer nytt søknadsutkast» med forklaring (3.4)
  - testen for AD-17 og PF-17 (3.3)

## Arbeidsnotater (steg 4, 2026-12-13)

- **Gjennomgang:** tre uavhengige agenter som bare kunne lese: en åpen gjennomgang uten kontekst, en som lette etter grensetilfeller, og en som lette etter hull i verifiseringen. Den siste fant ingen hull. Ingen høye funn. Funnene i den åpne gjennomgangen som falt bort ved kontroll mot koden, er avvist med begrunnelse, og Syvert godtok begrunnelsene.
- **Rettelser (godkjent av Syvert):**
  - **P1:**
    - Den nye testen `test_tekst_fra_for_status_tommes_ved_oppstart` holder tilbake `GET /api/status` og fyller begge feltene mens modus er ukjent. Den kontrollerer teksten både på siden og i tilstanden, og at begge tømmes når svaret slippes gjennom (via `fallback()`, så nettverksvernet gjelder).
    - Den nye testen `test_demostatus_nullstiller_bekreftelse_og_feil` kontrollerer at bekreftelsen og feilen faktisk er satt før byttet.
  - **P2:** `settStatus` ignorerer en ukjent modus. Testen `test_ukjent_modus_gir_ingen_analyse` viser at det ikke vises demoelementer, at `kanAnalysere`, `kanGenerere` og `startAnalyse` ikke slipper noe gjennom, og at ingen KI-forespørsel sendes.
  - **P3:** den eksakte bannerteksten kontrolleres med `textContent`.
  - **P4:** kontrollen av mock-porten kjøres før serveren stoppes. Feiler den, stopper `_kjor_server` likevel serveren i `finally`.
  - **P5:** testnavnet `…_foresporsel` har bare ASCII.
  - **P6:** kommentaren i `settFelt` sier at vakten er et ekstra lag.
  - **P7:** 🔒 står i et eget element med `aria-hidden="true"`. Teksten som vises, er ordrett som før.
- **Utsatt (D1):** full nullstilling ved bytte til demomodus i 3.6, med liste over alle tilstandsfeltene og regresjonstester (`deferred-work.md` og `issues.md`).
- **AC 5:** er foreløpig bare verifisert for M0. M1 og M2 testes i 3.4 og 3.5.
- **Mutasjoner etter rettelsene, alle fanget:**
  - **P1:** feltene tømmes ikke i tilstanden (2 røde), bekreftelsen nullstilles ikke (1), feilen nullstilles ikke (1), og feltene på siden tømmes ikke (2).
  - **P2:** ukjent modus tas inn (1).
  - **P3:** mellomrommet før tankestreken mangler (1).
  - **P7:** ikonet mangler `aria-hidden` (1).
  - **P4:** porten ble kalt i demomodus. Den første mutasjonen var ikke deterministisk: siden sendte kallet uten å vente, og med feil argumentform. Den ble gjentatt med en midlertidig test som ventet på et gyldig kall. Det ga feil ved nedrigging («mock-porten ble kalt i demomodus»), og neste demoserver startet normalt. Den midlertidige testen og mutasjonen i `app/api/ruter.py` er fjernet, og `app/` er uendret mot `eadce96`.

## Suggested Review Order

**Tilstand: modus og låste felt**

- Demostatus nullstiller feltene; ukjent modus ignoreres (P2).
  [`state.js:49`](../../web/js/state.js#L49)

- Ekstra vakt mot endringer i demomodus (FR-17).
  [`state.js:69`](../../web/js/state.js#L69)

**Tegning av M0**

- Tittel, forklaring, knapper og `aria-describedby` greiner på modus.
  [`seksjon1.js:79`](../../web/js/render/seksjon1.js#L79)

- Låste felt uten plassholder og teller; verdien kommer fra tilstanden.
  [`seksjon1.js:35`](../../web/js/render/seksjon1.js#L35)

- Banneret først i `<body>`, `role="status"`, uten lukkeknapp.
  [`index.html:12`](../../web/index.html#L12)

- Ordrette tekster fra EXPERIENCE.md.
  [`tekster.js:30`](../../web/js/tekster.js#L30)

- Bannerstil med tokenene `demo-*`.
  [`app.css:529`](../../web/css/app.css#L529)

**Tester**

- Demoserver uten nøkkel; feiler hvis mock-porten kalles (P4).
  [`conftest.py:112`](../../tests/browser/conftest.py#L112)

- M0, FR-16, FR-17, oppstart og ukjent modus.
  [`test_demomodus.py:46`](../../tests/browser/test_demomodus.py#L46)
