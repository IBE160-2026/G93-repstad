# Story 3.6: Ugyldig API-nøkkel – brukeren velger demomodus selv

## 2026-12-13 kl. 20:17 — Syvert Moltu Repstad

### Oppgave
Story 3.6 i bmad-build, steg 1–3. Ved E2 (`ugyldig_nokkel`) skal brukeren selv kunne velge «Gå til demomodus» eller «Lukk». Byttet skal nullstille hele brukertilstanden (D1), hente demolisten og aldri skje automatisk. Sene svar fra vanlig modus skal ikke kunne gjeninnføre data. Story 3.5 ble pushet ved starten av økten.

### Plan
- **Steg 1:** beslutningspunkt 1–9, godkjent som anbefalt.
- **Steg 2:** spesifikasjonen, godkjent med [K] og [A] sammen med Syverts presiseringer: utdaterte svar for alle fire handlingene, innhold fjernet fra både tilstand og visning, kopistatus uten påstand om utklippstavlen, gjentatte klikk, ingen bytte uten E2, og at byttet gjelder nettleseren.
- **Spesifikasjon:** [spec-3-6](../../_bmad-output/implementation-artifacts/spec-3-6-ugyldig-api-nokkel-brukeren-velger-demomodus-selv.md)

### Resultat
- **Push av Story 3.5:** `9fdb873..2b0c2b6` til `origin/main`. Lokal HEAD, `origin/main` og GitHub var på `2b0c2b6`, og arbeidstreet var rent.
- **Story 3.5:** sluttresultatet er dokumentert i spesifikasjonen og i loggen for 3.5: 1277 bestått og 2 hoppet over, og 22 mutasjoner fanget.
- **Kode:** `state.js` har fått `gaaTilDemomodus` og `viserUgyldigNokkel`, og fire handlinger sjekker nå om handlingen fortsatt pågår. `main.js` har fått `velgDemomodus` og `lastDemoliste`. Knappen er lagt inn i begge varselboksene, og teksten står i `tekster.js`.
- **Tester:** `test_demobytte.py` har 29 tester og bruker mock-port, falsk nøkkel og konstruert T1. E2-testene fra 1.7 og 2.5 er oppdatert, og hjelpefunksjonen i `test_utkast.py` starter analysen først.
- **Kontroller:**
  - 1306 bestått og 2 hoppet over, også med `--nf`.
  - Ruff, format, JS og `git diff --check` er rene.
  - `app/`, `data/`, avhengighetene og planleggingsdokumentene er uendret.
- **Mutasjoner:** 16 av 17 fanget. K1 er ekvivalent fordi `tegnUtkast` nullstiller selv, og K2, som fjerner begge nullstillingene, er fanget. `web/` er gjenopprettet.
- **Dokumentasjon:** README beskriver E2, at byttet gjelder nettleseren og at ny innlasting gir vanlig modus. I `deferred-work.md` er D1 lukket. I `issues.md` er tre punkter for 3.6 lukket: fra 1.7, 3.2 og 3.3.
- Ingen KI-kall. Ingenting er committet. Steg 4, gjennomgangen, gjenstår.

### Åpne punkter
- Ingen nye. FR-15 (Epic 4), PF-7 (ekte nøkkel) og ny henting av demolisten (Epic 5) står fortsatt åpne.

## 2026-12-13 kl. 20:46 — Syvert Moltu Repstad

### Oppgave
Steg 4 i bmad-build for Story 3.6: gjennomgang med tre agenter som bare kunne lese, og deretter rettelsene P1–P10 som Syvert godkjente sammen med avvisningene.

### Plan
- Funnene ble slått sammen, kontrollert mot koden og lagt fram før noe ble rettet. Ingen høye funn, og ingen av typen intent_gap eller bad_spec.
- Detaljene står under «Arbeidsnotater (steg 4)» i spesifikasjonen.

### Resultat
- **Kode:** Knappen og byttet følger nå samme regel, `viserUgyldigNokkel`, som velger feilen slik varselboksen gjør (P1).
- **Tester:**
  - `test_demobytte.py` har nå 36 tester. Nye eller strengere sjekker: knappen ved E1 og ved lister med flere feil, rulling i lavt vindu, venting med kontrolltest, klikk som når lytteren, forklaringen på deaktiverte knapper, alle feltverdier, ny innlasting, og tastatur og stil.
  - E1-testene i `test_varselboks.py` og `test_nytt_utkast.py` sjekker de synlige knappene.
- **Dokumentasjon:** spesifikasjonen (Design Notes, Code Map og Verification) og README (sikkerhet og modustabell).
- **Kontroller:**
  - 1313 bestått og 2 hoppet over, også med `--nf`.
  - Ruff, format, JS og `git diff --check` er rene. `app/`, `data/`, avhengighetene og planleggingsdokumentene er uendret.
- **Mutasjoner:** 19 av 20 fanget. K1 er ekvivalent. `web/` er bekreftet gjenopprettet før den endelige kjøringen.
- Ingen KI-kall. Ingenting er committet, og steg 5 venter på godkjenning.

### Åpne punkter
- Ingen nye. FR-15 (Epic 4), PF-7 (ekte nøkkel) og ny henting av demolisten (Epic 5) står fortsatt åpne.

## 2026-12-13 kl. 20:48 — Syvert Moltu Repstad

### Oppgave
Steg 5 i bmad-build for Story 3.6, godkjent av Syvert: status `done`, kontroll av det som er lagt klart til commit, story-commit, loggcommit og push.

### Plan
- La til «Suggested Review Order» og en statusseksjon i spesifikasjonen, og satte `status: 'done'`.
- Satte `sprint-status.yaml` til `done`. `epic-3` står fortsatt som `in-progress` til retrospektiven eller til den markeres som ferdig.
- Kontrollerte det som er lagt klart til commit, før commit.

### Resultat
- **Story-commit:** `7a595f9` med 14 filer.
- **Kontrollen av det som er lagt klart til commit:**
  - Ingen API-nøkler (bare `FALSK_NOKKEL`), ingen `.env`, ingen virtuelle miljøer, cacher, mutasjonsfiler eller sikkerhetskopier.
  - Ingen personopplysninger.
  - `app/`, `data/`, `pyproject.toml`, `uv.lock` og planleggingsdokumentene er uendret.
- **FR-15 er ikke merket som oppfylt.**
- Pushen dokumenteres i neste ordinære sesjonslogg.

### Åpne punkter
- Ingen nye. FR-15 (Epic 4), PF-7 (ekte nøkkel) og ny henting av demolisten (Epic 5) står fortsatt åpne.
