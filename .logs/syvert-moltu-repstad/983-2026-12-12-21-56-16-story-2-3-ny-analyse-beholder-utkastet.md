# Story 2.3 – Ny analyse beholder søknadsutkastet

## 2026-12-12 kl. 21:56 — Syvert Moltu Repstad

### Oppgave
Starte Story 2.3 etter bmad-build, steg 1 og 2. Ny analyse skal beholde brukerens gjeldende, også redigerte, søknadsutkast og erstatte kravanalysen og forslagene. Merket «Basert på forrige analyse» skal vises etter UX-designet, plasseringen av merket og kopistatusen fra 2.2 skal avklares, og alt skal beholdes ved feil. Det som finnes, kartlegges før ny kode foreslås.

### Plan
- Spesifikasjon: [spec-2-3-ny-analyse-beholder-soknadsutkastet.md](../../_bmad-output/implementation-artifacts/spec-2-3-ny-analyse-beholder-soknadsutkastet.md)
- Steg 3 starter først etter godkjenning.

### Resultat
- **Push av Story 2.2:** `b4bc7eb..01429a2` til `origin/main` (story-commit `96aae47`, loggcommit `01429a2`). HEAD, `origin/main` og GitHub pekte på `01429a2fa25c3c75380dc21f48f3dc3dd9cf3b7d`, og arbeidstreet var rent.
- **Kartlegging:**
  - `startAnalyse` sender allerede `med_utkast: utkast === null`.
  - `analyseFullfort` beholder utkastet og setter `basert_paa_forrige_analyse`.
  - `analyseFeilet` rører ikke resultatene.
  - Statusmeldingen «oppdatert» og fokus/rulling er testet.
  - **Mangler:** merket, plasseringen, en API-test av skjemavalget, og Playwright for S3 med redigert og uredigert utkast og for merket ved feil.
- **Spesifikasjonen** har tre beslutningspunkter: plassering, `aria-describedby` og demomodus.
- `sprint-status.yaml`: 2-3 står som `ready-for-dev`.

#### Steg 3: implementering (22:02)
Spesifikasjonen er godkjent med beslutningspunkt 1–3 som anbefalt.
- **Merket:** `<span id="utkast-merke" class="draft-tag">` står først i handlingsraden, og raden er `[merke] … [kopistatus] [Kopier søknadsutkast]`. Stilen bruker tokenene `status-not-stated`, `status-not-stated-bg` og `radius-full`. `tegnMerke` i `render/utkast.js` viser merket ut fra `utkast.basert_paa_forrige_analyse`, og setter teksten bare når merket vises. Feltet har `aria-describedby="utkast-merke utkast-hjelp"`.
- **`state.js` er uendret:** `med_utkast`, at utkastet beholdes og flagget fantes fra før (kartlagt i steg 1).
- **Tester:** 8 nye, totalt 701 med både `pytest` og `pytest --nf`.
  - `test_analyse.py` +2: skjemavalget, der et svar med feil form gir 502 `ufullstendig_svar`.
  - Ny `test_ny_analyse.py` (6):
    - S3 med uredigert og redigert utkast: nye krav og forslag, uendret utkast, merke, beskrivelse og `med_utkast` [True, False]
    - stil og plassering
    - feil etter første analyse (ingen merke) og etter vellykket ny analyse (merket står)
    - merket mens kallet pågår
- **Kontroll av testene:** de nye testene besto ved første kjøring. Med merket alltid skjult feilet 5 av 6 tester, og med merket alltid vist feilet alle 6. Koden ble gjenopprettet (`cmp`).
- **Kontroller:** Ruff, formatkontrollen og `git diff --check` var rene. `pyproject.toml`, `uv.lock` og planleggingsdokumentene er uendret mot `01429a2`.
- **Dokumentasjon:** README (status), `deferred-work.md` (plasseringen er avklart, demomodus utsatt til Epic 3), `issues.md` (plasseringspunktet fra 2.2 er lukket, og demotesten er lagt til), spesifikasjonen og `sprint-status.yaml` (`in-progress`).
- Ingen ekte KI-kall og ingen nye avhengigheter. Ingenting er committet.

#### Steg 4: gjennomgang og rettelser (22:11)
Tre agenter som bare kunne lese, gikk gjennom AC/UX, sikkerhet/tilstand og testkvalitet. De fant ingen funn med høy alvorlighet, og alle AC-ene var oppfylt. Etter godkjenning er R1–R9 rettet:
- **R1:** S3-testen måler fokus og rulleposisjon (±2 px), for både redigert og uredigert utkast.
- **R2:** merket står helt til venstre og knappen helt til høyre.
- **R3:** ny tilstandstest. Et utkast i svaret på `med_utkast: false` overskriver ikke utkastet.
- **R4:** feil og deretter vellykket ny analyse gir merke og «oppdatert».
- **R5:** merket er skjult mens den første nye analysen pågår.
- **R6:** alle krav er nye.
- **R7:** varselteksten for feiltypen sjekkes.
- **R8:** README-formuleringen om feil er presisert.
- **R9:** to formuleringer i spesifikasjonen er rettet.

**Mutasjonskontroll:** uten vernet `sendt.med_utkast &&` i `analyseFullfort` feilet R3-testen. Uten `margin-right: auto` på `.draft-tag` feilet stiltesten. Begge filene ble gjenopprettet (`cmp`).

**Utenfor 2.3, etter godkjenning:**
- README-linjen om vanlig modus er rettet. Anthropic-integrasjonen er implementert og testet med falsk klient, men ikke verifisert med ekte API-kall.
- Et kontraktstridig `soknadsutkast` fra serveren er ført i `deferred-work.md` og `issues.md`.
- Pausen i skjermleserbeskrivelsen og en test av skrifttypen er godtatt uten endring.

**Kontroller:**
- `pytest` og `pytest --nf`: 702 bestått (9 nye i 2.3: 2 API og 7 i nettleseren).
- Ruff, formatkontrollen og `git diff --check` var rene.
- `pyproject.toml`, `uv.lock` og planleggingsdokumentene er uendret mot `01429a2`.

Ingen ekte KI-kall og ingen nye avhengigheter.

#### Steg 5: ferdigstilling
- Status `done` i spesifikasjonen og `sprint-status.yaml`. Det stagede er kontrollert: ingen nøkler, `.env`, cacher eller personopplysninger (bare to falske treff på `@pytest.mark`).
- Story-commit `2608478` (11 filer). Pushen dokumenteres i neste sesjonslogg.

### Åpne punkter
- Epic 3: test at merket aldri vises i demomodus.
- `harAnalyseform` bør validere typen til `soknadsutkast` (kontraktstridig svar kan låse siden).
- Story 2.5: generasjonsteller (fra 2.2).
