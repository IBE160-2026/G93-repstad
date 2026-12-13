# Story 3.3 – liste over testkombinasjoner

## 2026-12-13 kl. 14:21 — Syvert Moltu Repstad

### Oppgave
Steg 1 og 2 i bmad-build for Story 3.3: kartlegge hva som finnes for listen over testkombinasjoner, og skrive spesifikasjonen med beslutningspunkter for Syverts godkjenning før steg 3.

### Plan
- Epic 3-konteksten (gyldig) og de relevante delene av ARCHITECTURE-SPINE (AD-5, AD-10, AD-16, AD-17, AD-20), EXPERIENCE.md og DESIGN.md (testkombinasjonslisten og «Ingen gyldig lagret svar»), og Story 3.4–3.5 for avgrensningen.
- Spesifikasjon: [spec-3-3-liste-over-testkombinasjoner.md](../../_bmad-output/implementation-artifacts/spec-3-3-liste-over-testkombinasjoner.md)

### Resultat
- **Push av Story 3.2 (fra forrige økt):** `eadce96..65b053f` til `origin/main`, med story-commit `955bcb4` og loggcommit `65b053f`. HEAD, `origin/main` og GitHub pekte på `65b053f4c0815cae60f54d4819c5e7d23d7906c9`, og arbeidstreet var rent.
- **Kartlegging:**
  - `GET /api/demo`, `Testkombinasjon`, `Demoliste` og innlesingen i `app/demo` mangler.
  - Tilstanden har `demo: { liste, valgt, vist }`. Seksjon 1 i M0 finnes fra 3.2.
  - `data/lagrede-svar/` er tom, så alle kombinasjoner er utilgjengelige fram til Epic 4.
- **Spesifikasjon:** `status: draft`, baseline `65b053f`, med sju beslutningspunkter. Den er større enn anbefalt.
- Ingen kode er endret. Ingen KI-kall, og ingenting er committet.

### Åpne punkter
- Syverts godkjenning av spesifikasjonen og beslutningspunkt 1–7 før steg 3.

## 2026-12-13 kl. 14:38 — Syvert Moltu Repstad

### Oppgave
Steg 3 i Story 3.3: implementere `GET /api/demo` og listen over testkombinasjoner. Syvert godkjente beslutningspunkt 1–7 som anbefalt.

### Plan
- Backend først, med API-tester. Deretter AD-17-testen, frontend og nettlesertester, og til slutt mutasjonskontroller.
- Detaljene står under «Arbeidsnotater (steg 3)» i spesifikasjonen.

### Resultat
- **Backend:**
  - Nye modeller `Testkombinasjon` og `Demoliste` i `app/core/kontrakt.py`.
  - Ny modul `app/demo/liste.py` med streng lesing og kontroll av filnavn.
  - Ny rute `GET /api/demo`. `lag_app` tar `datamappe`.
- **Frontend:**
  - Listen er en radiogruppe på 3 × 2 i `web/js/render/demoliste.js`.
  - Handlingene ligger i `state.js`, og `hentDemoliste` i `api.js`.
  - «Vis analyse» og meldingen ved utilgjengelig kombinasjon styres fra `seksjon1.js`.
  - Feil ved henting av listen vises i `varsel.js`.
  - `index.html`, `app.css` og `tekster.js` er oppdatert. Det er ingen tekst om testkombinasjonene i `web/`.
- **Tester:**
  - `tests/demodata.py`
  - `tests/api/test_demo.py` (26 tester) og `tests/browser/test_demoliste.py` (16 tester)
  - AD-17- og PF-17-testen i `tests/unit/test_prosjektstruktur.py`. Punktet om den er lukket i `issues.md`.
  - `datamappe` i `lag_klient` og `_kjor_server`, og den nye fixturen `demodatamappe`.
- **Kontroller:**
  - 1027 bestått og 1 hoppet over, også med `--nf`.
  - Ruff, `node --check` og `git diff --check` er rene. `pyproject.toml`, `uv.lock`, planleggingsdokumentene og `data/` er uendret.
  - Mutasjonene M1–M14 og AD-17 ble alle fanget, og koden er gjenopprettet.
- **Avvik:** EXPERIENCE.md har ingen tekst for feil ved henting av listen. Den løsningen som er valgt, er ført i `deferred-work.md` og `issues.md` til avklaring.
- README er oppdatert. Ingen KI-kall, og ingenting er committet.

### Åpne punkter
- Story 3.4: `tilgjengelig` skal følge `mangler.json` og integritetskontrollen, og testene skal bruke konstruerte demofiler.
- Story 3.5: handlingen for «Vis analyse».
- Avklar teksten når listen ikke kan hentes.
- Story 3.6 (D1): hent listen ved overgang til demomodus.

## 2026-12-13 kl. 14:53 — Syvert Moltu Repstad

### Oppgave
Steg 4 i Story 3.3: gjennomgang med tre agenter som bare kunne lese, og deretter rettelsene P1–P7 som Syvert godkjente.

### Plan
- Funnene ble lagt fram samlet før noe ble rettet. Detaljene står under «Arbeidsnotater (steg 4)» i spesifikasjonen.

### Resultat
- **Gjennomgang:** ingen høye funn. Agenten for hull i verifiseringen fant ingen hull. Syvert godtok avvisningene.
- **Rettelser:**
  - **P1:** nøyaktig T1–T6 i rekkefølge, og ingen tomme eller blanke titler eller beskrivelser, i backend og frontend.
  - **P2:** filene leses bare etter at stien er løst opp, også ved symbolske lenker. Testene bruker bare midlertidige, fiktive filer.
  - **P3:** tidsavbrudd ved henting av listen vises som `server_utilgjengelig`.
  - **P4:** `RecursionError` blir `Demodatafeil`.
  - **P5:** informasjonslinjen er en høflig levende region. Bare DOM og ARIA er testet, ikke opplesning i en skjermleser.
  - **P6:** en statisk AD-17-test går gjennom hele `web/`. Begrensningene er dokumentert.
  - **P7:** Code Map i spesifikasjonen er rettet.
- **Utsatt:** at det ikke finnes noen vei tilbake når listen ikke kan hentes. Saken er ført i `deferred-work.md` og i det eksisterende punktet i `issues.md` (senest Epic 5).
- **Mutasjoner:** 13 mutasjoner for P1–P5, alle fanget. Koden er gjenopprettet.
- **Kontroller:** 1074 bestått og 1 hoppet over, også med `--nf`. Ruff, `node --check` og `git diff --check` er rene, og `data/` og planleggingsdokumentene er uendret.
- **Avvik i arbeidsmåten:** to perl-erstatninger feilet på grunn av skilletegnene (`#` og `{}` i teksten) og endret ingenting. De ble gjort på nytt med Edit.
- Ingen KI-kall, og ingenting er committet.

### Åpne punkter
- Teksten og muligheten for nytt forsøk når listen ikke kan hentes, senest i Epic 5. Punktet i `issues.md` er utvidet.

## 2026-12-13 kl. 14:56 — Syvert Moltu Repstad

### Oppgave
Steg 5 i Story 3.3: commit og push, etter Syverts godkjenning.

### Plan
- Legge til «Suggested Review Order» i spesifikasjonen og sette spesifikasjonen og `sprint-status.yaml` til `done`.
- Kontrollere det stagede, og så ta story-commit, loggcommit og push.

### Resultat
- **Story-commit:** `27be36a` (24 filer).
- **Kontroll av det stagede:** ingen nøkler, `.env`, virtuelle miljøer, cacher, personopplysninger eller midlertidige filer. `pyproject.toml`, `uv.lock`, planleggingsdokumentene og `data/` er uendret, og `git diff --check` er ren.
- Ingen KI-kall.

### Åpne punkter
- Ingen nye. De åpne punktene fra steg 3 og 4 står i `issues.md`.
