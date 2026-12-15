# Story 5.2: Kontroll av kontrast og tilgjengelighet

## 2026-12-15 kl. 00:45 — Syvert Moltu Repstad

### Oppgave
Måle kontrasten i den ferdige appen i begge modusene og kontrollere tastaturbruk og fokus (NFR-20, UX-DR31, UX-DR32 og UX-DR35), uten påstand om WCAG-samsvar.

### Plan
- Spesifikasjon: [spec-5-2](../../_bmad-output/implementation-artifacts/spec-5-2-kontroll-av-kontrast-og-tilgjengelighet.md). Rapport: [tilgjengelighetskontroll-5-2](../../_bmad-output/implementation-artifacts/tilgjengelighetskontroll-5-2.md).
- Kontrasten måles med WCAG-formelen på fargene nettleseren beregner, i Playwright og Chromium ved 1024 px.
- Tastaturgjennomgangen gjøres både automatisk og manuelt (av Syvert).

### Resultat
- **Nye tester:**
  - `tests/kontrast.py`: målemodul med alfa-blanding og merking av elementer som ikke kan måles.
  - `tests/unit/test_kontrastmaaling.py`: 15 tester.
  - `tests/browser/test_kontrast.py`: 5 tester av kontrast, oppsett ved 1024 px og status uten bare farge.
  - `tests/browser/test_tastatur_gjennomgang.py`: UJ-1 og UJ-2 bare med tastaturet, pluss en regresjonstest for dialogen.
- **Avvik rettet:** `--farge-success-border` er endret fra #86EFAC (1,40:1) til #16A34A (3,30:1). Avviket fra DESIGN.md er registrert i `test_frontend_struktur.py`, og DESIGN.md er uendret.
- **Funn rettet (godkjent):** en forsinket `close`-hendelse kunne lukke en dialog som var åpnet på nytt. Rettet med én linje i `web/js/main.js` (`&& !dialog.open`). Regresjonstesten feiler uten rettingen.
- **Etiketten på utkastfeltet beholdes.** Feltet har et programmatisk tilgjengelig navn, og avviket fra ordlyden i NFR-20 er dokumentert.
- **Manuell kontroll (Syvert, Chrome, macOS):**
  - 2026-12-14: 15 av 19 punkter bekreftet, 2 delvis og 2 bare automatisk.
  - 2026-12-15 kl. 00:31: fokus ved en simulert nettverksfeil (stoppet server). Det er ikke en faktisk feil fra KI-leverandøren.
- **README:** nytt avsnitt «Tilgjengelighet».
- **Kontroller:**
  - Hele suiten: 1841 besto, ingen ble hoppet over.
  - Ruff og `git diff --check` er rene.
  - Låsen har 28 filer og 0 avvik. Loggene og demofilene er uendret.
  - Ingen API-kall er gjort.
- **Lukket i `issues.md` som ferdig vurdert (ikke nødvendigvis teknisk løst):** tre punkter fra 1.3, 1.5 og 1.7. Ingen brudd på obligatoriske krav, og de visuelle detaljene er bevisst utsatt. Mulig dobbel opplesning med skjermleser er ikke verifisert.

### Åpne punkter
- Skjermlesere, andre nettlesere, zoom og mobil er ikke kontrollert. Dette er dokumentert som en begrensning, og det er ingen oppfølging før leveransen.

## 2026-12-15 kl. 00:47 — Syvert Moltu Repstad (korrigering)

**Korrigering av tidsstempelet:** tidspunktet 00:45 i filnavnet og i overskriften over var anslått, ikke det faktiske tidspunktet da loggen ble skrevet. Loggcommiten `b409215` har tidsstempelet 2026-12-15 kl. 00:35:03, så loggen ble skrevet før det. Filnavnet beholdes, så lenker og Git-historikk ikke endres.
