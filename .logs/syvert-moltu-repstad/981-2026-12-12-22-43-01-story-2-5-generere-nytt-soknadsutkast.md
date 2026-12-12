# Story 2.5 – Generere nytt søknadsutkast i grensesnittet

## 2026-12-12 kl. 22:43 — Syvert Moltu Repstad

### Oppgave
Starte Story 2.5 etter bmad-build, steg 1 og 2. Story 2.5 er grensesnittet for nytt søknadsutkast: knapp, dialog ved redigert utkast, S4, informasjonslinje, feil i seksjon 4 med beholdt utkast, bekreftelse før kall, og at grunnlaget er `analysert_input`.

### Plan
- Spesifikasjon: [spec-2-5-generere-nytt-soknadsutkast-i-grensesnittet.md](../../_bmad-output/implementation-artifacts/spec-2-5-generere-nytt-soknadsutkast-i-grensesnittet.md)
- Steg 3 starter først etter godkjenning.

### Resultat
- **Push av Story 2.4:** `dabd6bb..64aa6e6` til `origin/main` (story-commit `d623d90`, loggcommit `64aa6e6`). HEAD, `origin/main` og GitHub pekte på `64aa6e63837f5f3522c0617ff1bbc7973224e569`, og arbeidstreet var rent.
- **Kartlegging:**
  - **Finnes:** `pagaende: "utkast"` og `feil.omrade: "seksjon4"` er definert, men brukes ikke. Lås, redigering, merke, kopiering, varsellogikk (bare seksjon 1) og `MockKilde.lag_soknadsutkast` finnes.
  - **Mangler:** tilstandshandlinger, API-kall og svarkontroll, knapp, informasjonslinje, varselboks i seksjon 4, dialog, tekster og CSS.
- **Spesifikasjonen** har seks beslutningspunkter:
  1. statusmeldingen (`sist_fullfort`, avvik fra AD-18)
  2. PF-14
  3. «Prøv igjen» ved redigert utkast
  4. E2 i seksjon 4
  5. kopistatus
  6. feiltyper uten egen tekst
- **Åpne punkter fra 2.2, 2.3 og 2.4** er tatt med: generasjonstelleren og kopistatusen, typen til `soknadsutkast` i `harAnalyseform`, og lengdefeil med `felt: null`.
- `sprint-status.yaml`: 2-5 står som `ready-for-dev`.

## 2026-12-12 kl. 22:58 — Syvert Moltu Repstad

### Oppgave
Steg 3 i Story 2.5: implementere grensesnittet for nytt søknadsutkast etter de godkjente beslutningspunktene 1–6.

### Plan
- Tilstand og API, deretter HTML, tekster og CSS, rendering og `main.js`, så Playwright-tester og mutasjonskontroller.
- Arbeidsnotatene står i spesifikasjonen.

### Resultat
- **Endrede filer:** `web/js/state.js`, `api.js`, `main.js`, `tekster.js`, `render/varsel.js`, `render/utkast.js`, `render/seksjon1.js`, `web/index.html` og `web/css/app.css`.
- **Tester:** ny `tests/browser/test_nytt_utkast.py` (21 tester). `test_api_svarform.py`, `test_utkast.py` og `test_vertikal_skive.py` er oppdatert.
- **Dokumentasjon:** README-status, `deferred-work.md` (avviket `sist_fullfort`), spesifikasjonen (`in-progress` og arbeidsnotater) og `sprint-status.yaml` (`in-progress`).
- **Mutasjoner fanget:** grunnlaget fra feltene, ingen dialog, ingen nullstilling av kopistatus og ingen bekreftelseskrav.
- **Kontroller:** 844 tester bestått, og Ruff, `git diff --check` og `node --check` er rene. `pyproject.toml`, `uv.lock`, planleggingsdokumentene og `app/` er uendret.
- **Lukket i `issues.md`:** generasjonstelleren og kopistatusen (2.2), `harAnalyseform` (2.3) og `for_lang` med `felt: null` (2.4).
- Ingenting er committet. Steg 4 (gjennomgang) gjenstår.

### Åpne punkter
- Avviket fra AD-18 (`sist_fullfort`) er dokumentert i `deferred-work.md`; arkitekturdokumentet er ikke endret.

## 2026-12-12 kl. 23:20 — Syvert Moltu Repstad

### Oppgave
Steg 4 i Story 2.5: gjennomgang med tre read-only-agenter og rettelse av de godkjente funnene (R1–R7, T1–T4, A1 og A2), med målrettet mutasjonstesting av R1, R2 og T1.

### Plan
- Funnene ble lagt fram samlet før rettelsene. Detaljene står i arbeidsnotatene for steg 4 i spesifikasjonen.

### Resultat
- **R1:** «Nytt søknadsutkast er laget.» vises også etter en mislykket analyse.
- **R2:** lengdefeil uten feltnavn godtas bare fra `/api/soknadsutkast`.
- **R3:** dialogen tåler dobbeltklikk, gjentatt Enter og dra og slipp utenfor. Fokus holdes inne, og en `close`-lytter rydder.
- **R4:** `startUtkast` bygger forespørselen før tilstanden endres, og kravene kontrolleres i `harAnalyseform`. Appen blir ikke låst.
- **R5:** feltfeil står når et nytt utkast startes.
- **R6/R7:** strengere svarformer.
- **A1:** egen statuslinje og spinner i seksjon 4, uten doble meldinger.
- **A2:** dokumentert i `deferred-work.md`.
- **Tester:** 12 nye i `test_nytt_utkast.py`, nye tilfeller i `test_api_svarform.py` og kontroller i eksisterende tester (T2). Påstanden som alltid var sann, er fjernet, og kommentaren i `test_utkast.py` er oppdatert.
- **Mutasjoner fanget:** R1, R2 og T1 med ufiltrerte krav, hver med én rød test.
- **Kontroller:** 861 tester bestått (også med `--nf`). Ruff, formatkontrollen, `git diff --check` og `node --check` er rene. `pyproject.toml`, `uv.lock`, planleggingsdokumentene og `app/` er uendret.
- **README:** statusen sier at lasteteksten og meldingen vises i seksjon 4.
- **Steg 5:** status `done` i spesifikasjonen og `sprint-status.yaml`. Det stagede er kontrollert (ingen nøkler, `.env`, miljøer, cacher eller personopplysninger, og `pyproject.toml`, `uv.lock`, planleggingsdokumentene og `app/` er uendret). Story-commit `8607ea1` (17 filer).

### Åpne punkter
- Epic 3: forklaring på den deaktiverte knappen i demomodus.
- Feltfeil forsvinner når et nytt utkast feiler (ett feilområde i AD-18).
