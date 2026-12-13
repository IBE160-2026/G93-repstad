# Story 3.2 – oppstart og merking av demomodus

## 2026-12-13 kl. 13:51 — Syvert Moltu Repstad

### Oppgave
Steg 1 og 2 i bmad-build for Story 3.2: kartlegge hva som finnes for demomodus, og skrive spesifikasjonen med beslutningspunkter for Syverts godkjenning før steg 3.

### Plan
- Epic 3-konteksten (gyldig) og de relevante delene av EXPERIENCE.md, DESIGN.md, PRD og ARCHITECTURE-SPINE (FR-12–17, FR-22, AD-5, UX-DR22 og 24).
- Kartlegging av backend, `state.js`, `render/seksjon1.js`, `main.js`, `index.html` og nettleserfixturene.
- Spesifikasjon: [spec-3-2-oppstart-og-merking-av-demomodus.md](../../_bmad-output/implementation-artifacts/spec-3-2-oppstart-og-merking-av-demomodus.md)

### Resultat
- **Push av Story 3.1 (fra forrige økt):** `de93358..eadce96` til `origin/main`, med story-commit `1d5d169` og loggcommit `eadce96`. HEAD, `origin/main` og GitHub pekte på `eadce96d444fa13c31b893174ad61e8b48408b18`, og arbeidstreet var rent.
- **Kartlegging:** API-delen av 3.2 finnes og er testet. Uten nøkkel gir `GET /api/status` `demo`, og `/api/analyse` og `/api/soknadsutkast` gir 409 `ikke_tilgjengelig_i_demo` uten å kalle porten. Det som gjenstår, er frontend (banner, M0, låste felt, forklaring og knapper) og nettlesertester i demomodus.
- **Spesifikasjon:** `status: draft`, baseline `eadce96`, med seks beslutningspunkter. Den er større enn anbefalt (om lag 2 600 tokens).
- Ingen kode er endret, og `sprint-status.yaml` er uendret. Ingen KI-kall er gjort, og ingenting er committet.

### Åpne punkter
- Syverts godkjenning av spesifikasjonen og beslutningspunkt 1–6 før steg 3.

## 2026-12-13 kl. 14:03 — Syvert Moltu Repstad

### Oppgave
Steg 3 i Story 3.2: implementere demomodus i UX-tilstand M0 etter den godkjente spesifikasjonen (beslutningspunkt 1–6 som anbefalt).

### Plan
- Spesifikasjonen er satt til `in-progress`, og `sprint-status.yaml` har `3-2: in-progress`. Detaljene står under «Arbeidsnotater (steg 3)» i spesifikasjonen.

### Resultat
- **Frontend:**
  - Banner først i `<body>` (`role="status"`, ordrett tekst, ingen lukkeknapp).
  - Seksjon 1 heter «Velg testkombinasjon». Feltene er låst, tomme og har stiplet kant, uten plassholder og teller. Forklaringen viser til README.
  - «Vis analyse» og «Analyser på nytt» er deaktivert, med «Krever vanlig modus med API-nøkkel.».
  - Ingen personvernboks i demomodus.
- **`state.js`:** `settStatus` tømmer feltene i demomodus, og `settFelt` endrer ingenting der.
- **Tester:**
  - Nye fixturer `demoserver` og `demoside` (ingen nøkkel, `_env_file=None`, eksplisitt `MockKilde`, feiler hvis porten kalles).
  - Ny `tests/browser/test_demomodus.py` med 8 tester.
  - 8 mutasjoner er fanget.
- **Kontroller:** 947 bestått og 1 hoppet over, også med `--nf`. Ruff, formatkontrollen, `node --check` og `git diff --check` er rene. `pyproject.toml`, `uv.lock`, planleggingsdokumentene, `app/` og `data/` er uendret.
- **README:** setningen om demomodus er oppdatert. `deferred-work.md` har fått seksjonen «Fra Story 3.2». I `issues.md` er AD-17-testen flyttet til 3.3, og to nye punkter er lagt til.
- **Avvik:** under arbeidet kjørte jeg ved en feil en tom `uv run python -` med heredoc. Den inneholdt ingen kode og endret ingenting, men brøt regelen om ikke å bruke heredoc med Python.
- Ingen KI-kall og ingen nye avhengigheter. Ingenting er committet.

### Åpne punkter
- Story 3.4 og 3.5: test at banneret er synlig i M1 og M2.
- Story 3.4: «Generer nytt søknadsutkast» i demomodus med forklaring.
- Story 3.3: testen for AD-17 og PF-17 (fra 3.1).

## 2026-12-13 kl. 14:16 — Syvert Moltu Repstad

### Oppgave
Steg 4 i Story 3.2: gjennomgang med tre read-only-agenter, og deretter rettelsene P1–P7 og D1 som Syvert godkjente.

### Plan
- Funnene ble lagt fram samlet før noe ble rettet. Detaljene står under «Arbeidsnotater (steg 4)» i spesifikasjonen.

### Resultat
- **Gjennomgang:** ingen høye funn. Agenten for hull i verifiseringen fant ingen hull. Funnene i den åpne gjennomgangen som falt bort ved kontroll mot koden, er avvist med begrunnelse, og Syvert godtok begrunnelsene.
- **Rettelser:**
  - **P1:** reell oppstartstest der `GET /api/status` holdes tilbake, og egen test for at bekreftelsen og feilen nullstilles.
  - **P2:** ukjent modus ignoreres i `settStatus`, med test.
  - **P3:** eksakt bannertekst.
  - **P4:** portkontrollen kjøres før serveren stoppes.
  - **P5:** testnavnet har bare ASCII.
  - **P6:** kommentaren i `settFelt` er presisert.
  - **P7:** 🔒 står med `aria-hidden`.
- **Utsatt:** D1 (full nullstilling ved bytte til demomodus i 3.6) er ført i `deferred-work.md` og `issues.md` med alle tilstandsfeltene. AC 5 er foreløpig bare verifisert for M0.
- **Mutasjoner:** alle fanget, også en deterministisk P4-mutasjon (feil ved nedrigging, og neste server startet normalt). `app/` og `web/` er gjenopprettet, og den midlertidige testfila er fjernet.
- **Kontroller:**
  - 949 bestått og 1 hoppet over, også med `--nf`. `test_demomodus.py` har nå 10 tester.
  - Ruff, formatkontrollen, `node --check` og `git diff --check` er rene.
  - `pyproject.toml`, `uv.lock`, planleggingsdokumentene, `app/` og `data/` er uendret.
- Godkjent av Syvert for steg 5. Spesifikasjonen og `sprint-status.yaml` er satt til `done`, og spesifikasjonen har fått «Suggested Review Order». Story-commit `955bcb4` (13 filer). Ingen KI-kall.

### Åpne punkter
- Story 3.6: D1, full nullstilling ved bytte til demomodus.
- Story 3.4 og 3.5: test at banneret er synlig i M1 og M2.
