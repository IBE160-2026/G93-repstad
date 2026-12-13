# Story 3.1 – Fiktive testdata T1–T6

## 2026-12-12 kl. 23:31 — Syvert Moltu Repstad

### Oppgave
Avslutte Epic 2 og starte Story 3.1 (fiktive testdata T1–T6) med steg 1 og 2 i bmad-build. Spesifikasjonen skal følge brief, PRD, arkitektur, `epics.md` og evalueringsreglene (PRD §8.1). Testdataene skal være helt fiktive, dekke de planlagte variasjonene, holdes adskilt fra utviklingseksemplene og godkjennes av Syvert før formell evaluering.

### Plan
- Spesifikasjon: [spec-3-1-fiktive-testdata-t1-t6.md](../../_bmad-output/implementation-artifacts/spec-3-1-fiktive-testdata-t1-t6.md)
- Epic-kontekst: [epic-3-context.md](../../_bmad-output/implementation-artifacts/epic-3-context.md)
- Steg 3 starter først etter godkjenning.

### Resultat
- **Push av Story 2.5:** `64aa6e6..de93358` til `origin/main` (story-commit `8607ea1`, loggcommit `de93358`). HEAD, `origin/main` og GitHub pekte på `de9335851ade1cf01ae71330131c47b9e2a60c45`, og arbeidstreet var rent.
- **Epic 2:** Story 2.6 finnes ikke. `epic-2` er satt til `done`, og det valgfrie retrospektivet er hoppet over på grunn av fristen (godkjent av Syvert).
- **`sprint-status.yaml`:** `epic-3` står som `in-progress`, og 3-1 som `ready-for-dev`.
- **Kartlegging:** `data/testdata/` har bare `.gitkeep`. Utviklingseksemplene ligger i `tests/mockdata/` (økonomimedarbeider). Grensene er `CV_MIN = 300`, `ANNONSE_MIN = 200` og `MAKS = 15_000`.
- **Spesifikasjonen** har seks beslutningspunkter:
  1. godkjenningen av testdataene
  2. merking av at innholdet er fiktivt
  3. stillinger og innhold
  4. lengder (CV5)
  5. atskillelse fra utviklingseksemplene
  6. tabellen over planlagte variasjoner, merket som ikke fasit
- Ingen KI-kall er gjort, og ingen planleggingsdokumenter eller avhengigheter er endret.

### Åpne punkter
- Testdataene T1–T6 må gjennomgås og godkjennes av Syvert før de brukes i den formelle evalueringen (PF-16).

## 2026-12-13 kl. 13:30 — Syvert Moltu Repstad

### Oppgave
Steg 3 i Story 3.1: lage de fiktive testdataene T1–T6 og datatesten etter de godkjente beslutningspunktene 1–6, få dem gjennomgått og godkjent av Syvert, og starte steg 4.

### Plan
- Arbeidsnotatene for steg 3 står i spesifikasjonen, sammen med oversikten over planlagt dekning per annonsekrav (KI-utkast, ikke fasit).

### Resultat
- **Data:** `data/testdata/CV1.txt`–`CV5.txt`, `A1.txt`–`A6.txt` (A6 på engelsk) og `testkombinasjoner.json`. `data/testdata/.gitkeep` er fjernet. Alle personer, arbeidsgivere og skoler er oppdiktet, og første linje i hver fil sier det.
- **Datatest:** `tests/unit/test_testdata.py` (62 tester).
  - Filene og JSON-formen, med T6 = CV1 + A6.
  - UTF-8 uten BOM og uten `\r` i hele `data/`.
  - Lengdekontrollen per kombinasjon, og CV5 også uten merkelinjen.
  - Merkelinje, ingen kontaktopplysninger og unike personnavn.
  - Ingen titler eller beskrivelser i `web/`.
  - Ingen delt tekst eller personnavn med `tests/mockdata/` eller `data/utviklingseksempler/`.
- **Justert før første gjennomgang:** CV2, CV3, A2 og A5 er utvidet til lengdene i beslutningspunkt 4. En linje om besøksvenn i CV3 er fjernet fordi den gjorde helseerfaringen uklar.
- **Syverts gjennomgang (R1–R5):**
  - **R1:** antall år er fjernet fra profiltekstene i CV1–CV3.
  - **R2:** turnuskravet i T3 er dokumentert som et bevisst grensetilfelle.
  - **R3:** CV5 sier «Fullført videregående skole».
  - **R4:** kontrollpunkt for 4.3 om at titler, beskrivelser, matchgrad, `sprakscenario` og fasit aldri går inn i prompten.
  - **R5:** CV1 er flyttet til strukturen fra 2020-reformen, med fagbrev i 2023, og CV3 har fått «Vg2 kokk- og servitørfag».
- **Lengder etter R1–R5:** CV1 1 476, CV2 1 208, CV3 1 221, CV4 1 221, CV5 459 (380 uten merkelinjen), A1 1 152, A2 1 045, A3 977, A4 1 041, A5 954 og A6 1 078. Ingen grense brytes.
- **Mutasjoner fanget (også etter R1–R5):** `\r` (2 røde), for kort CV5 (1), T6 med CV2 (2), delt linje med mockdata (1) og delt personnavn (1).
- **Kontroller:** 923 tester bestått, også med `--nf`. Ruff, formatkontrollen og `git diff --check` er rene. `pyproject.toml`, `uv.lock`, planleggingsdokumentene, `app/` og `web/` er uendret.
- **Hva sendes til modellen:** prompten bygges bare av CV- og annonseteksten (`app/ki/prompts.py`), og ingen kode leser `testkombinasjoner.json`.
- **Godkjent av Syvert 2026-12-13:** de endelige testdataene T1–T6 etter R1–R5. CV5 på 459 tegn med merkelinjen (380 uten) er akseptert.
- Steg 4 er startet med tre read-only-gjennomgangsagenter. Status i `sprint-status.yaml` og spesifikasjonen er `in-progress`. Ingenting er committet.

### Åpne punkter
- Story 4.3: test at prompten bare inneholder CV- og annonseteksten (R4).
- Story 4.4: bekreft atskillelsen mot `data/utviklingseksempler/`.

## 2026-12-13 kl. 13:44 — Syvert Moltu Repstad

### Oppgave
Steg 4 i Story 3.1: gjennomgang med tre uavhengige read-only-agenter, deretter rettelsene Syvert godkjente (D1–D5, K1–K2, T1–T3 og de lave funnene).

### Plan
- Funnene ble lagt fram samlet etter alvorlighetsgrad før noe ble rettet. Detaljene står i spesifikasjonen under «Arbeidsnotater (steg 4, 2026-12-13)».

### Resultat
- **Gjennomgang:** ingen høye funn. Agentene vurderte alle seks akseptansekriteriene som oppfylt.
- **Testdata (D1–D5):**
  - D1: «Matkroken» → «Tindvik Nærmat» (CV2) og «Lunnvik Nærmat» (CV5).
  - D2: CV1 er flyttet ett år fram, med fagbrev 2024 og konsulent 2024–i dag.
  - D3: CV1 har fått brukerstøtte under læretiden (2022–2024).
  - D4: A3-kravet er delt i «Fagbrev som helsefagarbeider» og «Autorisasjon som helsefagarbeider».
  - D5: CV2 har fått «Vg2, utdanningsprogram for service og samferdsel».
- **Nye lengder:** CV1 1 579/1 500, CV2 1 221/1 142, CV5 456/377, A3 978/906 (med/uten merkelinjen). Resten er uendret.
- **Dokumentasjon (K1, K2 og de lave funnene):**
  - Titlene og beskrivelsene beskriver forventet matchgrad og sendes aldri til modellen. Merkelinjen inngår i modellens input.
  - README og `deferred-work.md` sier at dataene er godkjent.
  - Grensetilfellene i T3 (turnus, autorisasjon, legemiddelkurs og pasientjournal) er dokumentert uten fasit.
  - T3-raden i variasjonstabellen er rettet.
- **Datatest (T1–T3 og de lave funnene):**
  - Atskillelsen sammenligner normaliserte setninger i begge retninger, sjekker etternavn med ordgrenser og hopper synlig over så lenge `data/utviklingseksempler/` mangler. Uventede filtyper gir rød test.
  - Testen fanger nå også duplikatnøkler, filer i undermapper, flere telefonformater og usynlige tegn. Alle filtyper i `web/` kontrolleres.
  - Den har 78 tester og 1 skip.
- **Mutasjoner:** 25 kjøringer. 22 feil som ble lagt inn med vilje, ble fanget, og tre negative kontroller er grønne som forventet: «Kvamme» treffer ikke «Kvam», `.DS_Store` ignoreres, og en tom utviklingsmappe gir kjøring, ikke skip. Ugyldig JSON stopper ikke lenger innsamlingen. Alt er gjenopprettet og kontrollert med `diff -r`.
- **Kontroller:**
  - Hele testpakken: 939 bestått og 1 hoppet over, også med `--nf`.
  - Ruff, formatkontrollen og `git diff --check` er rene.
  - `pyproject.toml`, `uv.lock`, planleggingsdokumentene, `app/` og `web/` er uendret.
  - Ingen kode i `app/` eller `web/` viser til `testkombinasjoner`, `data/fasit` eller `utviklingseksempler`.
- **Godkjent av Syvert 2026-12-13:** de endrede testdataene (CV1, CV2, CV5 og A3) etter D1–D5. Status er satt til `done` i spesifikasjonen og `sprint-status.yaml`, og steg 5 er gjennomført: story-commit `1d5d169` (19 filer). Ingen KI-kall er gjort.

### Åpne punkter
- Story 3.2 eller 4.2: test at `app/` og `web/` ikke leser `data/fasit/` eller `data/utviklingseksempler/`.
- Story 4.3: R4-kontrollpunktet, og følg med på merkelinjen i modellens input.
- Story 4.4: atskillelsestesten skal kjøre, ikke hoppes over.
