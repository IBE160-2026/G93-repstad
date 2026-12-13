# Story 3.4 – innlasting og integritetskontroll av lagrede svar

## 2026-12-13 kl. 14:58 — Syvert Moltu Repstad

### Oppgave
Steg 1 og 2 i bmad-build for Story 3.4: kartlegge innlasting og integritetskontroll av lagrede svar, og skrive spesifikasjonen med beslutningspunkter for Syverts godkjenning før steg 3.

### Plan
- Epic 3-konteksten og ARCHITECTURE-SPINE (AD-1, AD-4, AD-5, AD-15, AD-16, AD-17, AD-20), `behandle_rasvar`, `Rasvar` og `Metadata`, versjonskonstantene og avhengighetstesten.
- Spesifikasjon: [spec-3-4-innlasting-og-integritetskontroll-av-lagrede-svar.md](../../_bmad-output/implementation-artifacts/spec-3-4-innlasting-og-integritetskontroll-av-lagrede-svar.md)

### Resultat
- **Push av Story 3.3 (fra forrige økt):** `65b053f..f129491` til `origin/main`, med story-commit `27be36a` og loggcommit `f129491`. HEAD, `origin/main` og GitHub pekte på `f1294918cd0286a0e646a04eca88c5b3c04de486`, og arbeidstreet var rent.
- **Kartlegging:**
  - `vis_lagret`, `Demofil`, `Manglerpost` og `GET /api/demo/{id}` mangler.
  - `behandle_rasvar` kan brukes som den er.
  - `PROMPTVERSJON` ligger i `app/ki/prompts.py`.
- **Spesifikasjon:** `status: draft`, baseline `f129491`, med åtte beslutningspunkter. Den er større enn anbefalt.
- Ingen kode er endret. Ingen KI-kall, og ingenting er committet.

### Åpne punkter
- Syverts godkjenning av spesifikasjonen og beslutningspunkt 1–8 før steg 3.

## 2026-12-13 kl. 15:19 — Syvert Moltu Repstad

### Oppgave
Steg 3 i Story 3.4: implementere `vis_lagret` og `GET /api/demo/{id}` med integritetskontroll og tester. Syvert godkjente beslutningspunkt 1–8 med presiseringer.

### Plan
- Hashmetoden og modellene først, deretter fillesing, innlaster og rute, så konstruert fixture, tester og mutasjonskontroller.
- Detaljene står under «Arbeidsnotater (steg 3)» i spesifikasjonen.

### Resultat
- **Nye filer:**
  - `app/core/integritet.py` (hashmetoden, entydig definert)
  - `app/demo/filer.py` og `app/demo/innlaster.py`
  - `tests/mockdata/demofiler/T1.json` og `README.md`, en konstruert testfixture som ikke er et KI-svar
  - `tests/api/test_demo_lagret.py` (101 tester) og `tests/unit/test_innlaster.py`
- **Endret:** `kontrakt.py` (`Demofil` og `Manglerpost`), `liste.py`, `ruter.py`, `tests/demodata.py`, README og `tests/unit/test_testdata.py`.
- **PF-17:** `tests/unit/test_testdata.py` har fått et avgrenset unntak for `tests/mockdata/demofiler/`, med en vakttest. Uten unntaket feilet kontrollen av overlapp fordi T1.json siterer CV1, slik den må.
- **Kontroller:**
  - 1196 bestått og 2 hoppet over, også med `--nf`.
  - Ruff og `git diff --check` er rene. `data/`, `web/`, planleggingsdokumentene og avhengighetene er uendret.
  - Mutasjonene M1–M17 ble alle fanget, og koden er gjenopprettet.
- **issues.md:**
  - Punktet fra 3.3 om `tilgjengelig` er lukket.
  - Punktene om «Generer»-forklaringen og banneret i M1 og M2 er flyttet til 3.5.
  - Nye punkter for Epic 4 og 3.5.
- Ingen KI-kall, og ingenting er committet.

### Åpne punkter
- **Epic 4:**
  - `eval/lag_demofiler.py` må skrive formatene og bruke hashmetoden.
  - T1–T6-testen aktiveres og er obligatorisk i NFR-17.
  - De lagrede svarene skal spores mot evalueringsloggen.
- **Story 3.5:**
  - «Vis analyse» skal hente svaret med `GET /api/demo/{id}`, med demofeilmeldingene.
  - Forklaringen ved «Generer nytt søknadsutkast».
  - Banneret i M1 og M2.

## 2026-12-13 kl. 18:19 — Syvert Moltu Repstad

### Oppgave
Steg 4 i bmad-build for Story 3.4: gjennomgang med tre agenter som bare kunne lese, og deretter rettelsene P1–P11 som Syvert godkjente med presiseringer.

### Plan
- Tre agenter gikk gjennom diffen fra `f129491`. Funnene ble slått sammen, kontrollert mot koden og lagt fram før noe ble rettet.
- P1–P11 med Syverts presiseringer, mutasjoner for P1, P2, P3, P5 og P8, og hele kontrollrekken.
- Detaljene står under «Arbeidsnotater (steg 4)» i spesifikasjonen.

### Resultat
- **Kode:**
  - Felles regel for 404 og `tilgjengelig` (P1).
  - Mappene må ligge i datamappen (P2).
  - `mangler.json` kontrolleres først (P3).
  - Valideringsfeil fanges (P4).
  - Streng JSON uten like nøkler og uten NaN (P5).
  - Strengere `Demofil` (P6).
- **Tester:** `test_demo_lagret.py` er skrevet om (129 tester). Den har én klient per datamappe, ett kall per test og sammenligner hele svaret med og uten nøkkel. Vakttesten for PF-17 og den nye merkingstesten er også med (P7–P10).
- **Dokumentasjon:** hashmetoden, fixture-README, README med statuskodene, Code Map, og begrensningene i `deferred-work.md` (P11).
- **Kontroller:**
  - 1225 bestått og 2 hoppet over, også med `--nf`.
  - Ruff, format, `node --check` på 12 JS-filer og `git diff --check` er rene.
  - `data/`, `web/`, planleggingsdokumentene og avhengighetene er uendret.
  - Mutasjonene P1a, P1b, P2, P3, P5a, P5b og P8 ble alle fanget. P5b overlevde først, fordi NaN-testen traff et heltallsfelt, og testen ble flyttet til `innstillinger`.
- Ingen KI-kall. Ingenting er committet ennå, og steg 5 venter på godkjenning.

### Åpne punkter
- **Epic 4:** en dokumentert mangel regnes ikke som oppfylt FR-15, og NFR-17-sluttkontrollen må fange advarselen. Dette er ført inn i det eksisterende punktet om T1–T6-testen.
- **P4** er et forsvar uten egen test. Det er dokumentert i `deferred-work.md`.

## 2026-12-13 kl. 18:22 — Syvert Moltu Repstad

### Oppgave
Steg 5 i bmad-build for Story 3.4, godkjent av Syvert: status `done`, kontroll av det som er lagt klart til commit, story-commit, loggcommit og push.

### Plan
- La til «Suggested Review Order» og en statusseksjon i spesifikasjonen, og satte `status: 'done'`.
- Satte `sprint-status.yaml` til `done` og oppdaterte `last_updated`.
- Kontrollerte det som er lagt klart til commit, før commit.

### Resultat
- **Story-commit:** `08f016d` med 16 filer.
- **Kontrollen av det som er lagt klart til commit:**
  - Ingen API-nøkler, ingen `.env`, ingen virtuelle miljøer, cacher, mutasjonsfiler eller sikkerhetskopier.
  - Ingen personopplysninger. Navnene i `T1.json` er fra de fiktive testdataene.
  - `pyproject.toml`, `uv.lock`, `data/`, `web/` og planleggingsdokumentene er uendret.
- **FR-15 er ikke merket som oppfylt.** Det krever faktiske lagrede KI-svar, kontrollert i Epic 4.
- De dokumenterte begrensningene og de utsatte punktene står fortsatt i `deferred-work.md` og `issues.md`.
- Pushen dokumenteres i neste ordinære sesjonslogg.

### Åpne punkter
- Ingen nye. Punktene for Epic 4 og 3.5 står fortsatt i `issues.md`.
