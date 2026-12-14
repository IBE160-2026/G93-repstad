# Story 5.1: Ferdigstilt README

## 2026-12-14 kl. 22:31 — Syvert Moltu Repstad

### Oppgave
Ferdigstille README som en leveranseversjon for sensor og nye brukere, slik at den dekker NFR-15 og akseptansekriteriene for Story 5.1. Utdatert status og unødvendig utviklingshistorikk skal bort, mens faglig åpenhet om evalueringen, personvernet og begrensningene beholdes. Bare dokumentasjon endres.

### Plan
- Spesifikasjon: [spec-5-1-ferdigstilt-readme.md](../../_bmad-output/implementation-artifacts/spec-5-1-ferdigstilt-readme.md). Syvert godkjente avklaring 1–5:
  1. README omstruktureres.
  2. U-5 får den strengeste tolkningen, med kontrolldatoen 27.11.2026.
  3. Kommandoer som er utrygge å kjøre, dokumenteres i stedet for å kjøres.
  4. Appen er laget for macOS, Linux og Windows, men bare verifisert på macOS.
  5. README får et kort sammendrag av E1.
- README skrives om etter strukturen i spesifikasjonen. Faktapåstandene kontrolleres mot koden, tekstene i grensesnittet, planleggingsdokumentene og resultatfilene.
- Kommandoene i README kontrolleres manuelt, uten API-kall og uten at den lokale `.env` røres.

### Resultat
- **`README.md` er omskrevet,** med disse delene:
  - beskrivelse, målgruppen fra briefen og funksjonalitet
  - forutsetninger, plattformer og versjoner
  - installasjon og hurtigstart i demomodus
  - modusene og «Vanlig modus», som grensesnittet viser til
  - miljøvariabler, kostnader og ansvar
  - testing
  - evaluering og resultater, rapportert på tre nivåer
  - personvern og sikkerhet
  - kjente begrensninger
  - prosjektstruktur
- **Seks presiseringer etter Syverts gjennomgang:**
  1. Ingen kategorisk påstand om at FR-1–FR-22 er oppfylt. Den endelige kravkontrollen gjøres i Story 5.5.
  2. Omtrent 0,10 kr er en lokalt beregnet kostnad hittil.
  3. Bare dekkede krav har et sitat fra CV-en.
  4. Målgruppen: nyutdannede som søker sin første relevante jobb i Norge.
  5. SM-1 i T3 og T6 bygger på tolkningene i avsnitt 3 og 4 i tillegget.
  6. Råsvaret er lagret uendret, men vises etter validering og kildekontroll.
- **Kommandokontroll:**
  - Kjørt: `uv sync --locked`, demostarten med tom nøkkel, utviklingsserveren, `lsof`, `cp -n` i en midlertidig mappe og testkommandoene. `uv run pytest` ga 1817 beståtte, og `-m "not browser"` ga 1509. Også Ruff og de tre evalueringskontrollene ble kjørt.
  - Ikke kjørt, med begrunnelse i spesifikasjonen: `git clone` (Story 5.5), vanlig modus med `.env` (Story 5.4), Windows-kommandoene, `playwright install` (bare `--dry-run`), `git checkout -- data/` og evalueringsskriptene med `--ekte-kall`.
- **Lenker og grensesnitt:** fem ankre og tre fillenker er kontrollert, og ingen er brutte. Henvisningene fra `web/js/tekster.js` til README stemmer.
- **Status:** spesifikasjonen er `done`, 5-1 er satt til `done` og epic-5 til `in-progress` i `sprint-status.yaml`.
- **Lukket i `issues.md`:**
  - oppbevaringstiden hos Anthropic (U-5)
  - kjente begrensninger i README (U-6)
  - dokumentasjonen av installasjonen i redigerbar modus
  - punktet fra 4.6 om en helhetlig gjennomgang av README
- **Uendret:** app, web, prompt, innstillinger og avhengigheter. Låsen har 28 filer og 0 avvik, og loggene, vurderingene, resultatfilene og demofilene er uendret.

### Åpne punkter
- README skal oppdateres etter Story 5.4 (vanlig modus med ekte nøkkel), etter Story 5.5 (ny klone, NFR-17, plattformer, kravkontroll og testantall) og etter den endelige konsollavstemmingen (kostnaden).
- Lenken til Anthropic Console i README er fortsatt ikke kontrollert, fordi det krever nett.
