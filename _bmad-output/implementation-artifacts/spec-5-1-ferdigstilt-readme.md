---
title: 'Story 5.1: Ferdigstilt README'
type: 'docs'
created: '2026-12-14'
status: done
review_loop_iteration: 0
baseline_commit: 'd395c166a1a65eae74eca2281b30c4d9956358b0'
context:
  - '{project-root}/_bmad-output/planning-artifacts/epics.md'
  - '{project-root}/_bmad-output/planning-artifacts/architecture/architecture-AI CV & Job Application Assistant-2026-11-27/ARCHITECTURE-SPINE.md'
  - '{project-root}/README.md'
---

## Intent

**Problem:** README er skrevet fortløpende gjennom Epic 1–4 (PF-11). Den har derfor mye utviklingshistorikk og flere utdaterte utsagn:
- Statuslinjen sier «under utvikling» og «bare mot en mock-port».
- `data/lagrede-svar/` står som «kommer senere».
- `eval/` henviser til at resultattabellen «kommer i Story 4.5».
- Personvernavsnittet sier at demosvar «kommer i Epic 3».
- Under kjente begrensninger står det at «KI-adapteren er ikke prøvd mot den ekte tjenesten» og «Appen er under utvikling».

Flere punkter i akseptansekriteriene for 5.1 mangler også:
- oppdatert nettleser
- at kostnaden belastes kontoen som eier nøkkelen
- modellen og at bare Anthropic støttes, i tabellen over miljøvariabler
- én vurderer
- at appen ikke er publisert
- støttede plattformer og NFR-17
- hvor evalueringsskjemaene ligger

**Approach:** README omstruktureres til en leveranseversjon for sensor. Alt korrekt innhold beholdes, særlig de ærlige begrensningene og personvernet. Utviklingshistorikk og utdaterte utsagn fjernes, og alle punkter i akseptansekriteriene for 5.1 dekkes. Bare dokumentasjon endres: ingen kode, ingen tester og ingen data.

## Boundaries & Constraints

**Always:**
- Bare `README.md` endres, pluss status- og loggdokumenter.
- Ingen påstand om GDPR-samsvar og ingen absolutte garantier (NFR-4).
- Automatiske tester og KI-kvalitet skilles tydelig (NFR-9, SM-C3).
- FR-15 skilles fra KI-kvalitetsmålene, og README viser til `eval/resultattabell-E1.md` og `eval/resultattabell-E1-tillegg.md`.
- Grensesnittet viser til README (`web/js/tekster.js`). Overskriften «Vanlig modus» og henvisningene til `.env`, til resultattabellen og til ny innlasting av filene fra repoet må derfor stemme med README.
- Hver kommando i README kontrolleres manuelt (testkriteriet), unntatt dem som er unntatt under.

**Ask First:**
- Kommandoer som bruker nett, gjør KI-kall eller endrer lokal tilstand.

**Never:**
- Kjøre evalueringskommandoer med `--ekte-kall`.
- Gjøre API-kall.
- Endre resultattabellen, tillegget, fasiten, logger, kode eller `.env`.

## Planlagt struktur

1. Tittel, medlemmer og kort beskrivelse, med en statuslinje for leveransen.
2. **Forutsetninger:**
   - uv 0.13.10 eller nyere
   - Python via uv
   - Git
   - oppdatert nettleser på datamaskin
   - støttede plattformer
3. **Installasjon og oppstart:** `uv sync --locked`, `uv run cv-assistent` og løsningen når port 8000 er opptatt.
4. **Demomodus:** hva det er, de ekte svarene fra E1, utvalgsregelen og integritetskontrollen.
5. **Vanlig modus**, med overskriften fra grensesnittet:
   - egen nøkkel og `.env`
   - modellen `claude-haiku-5-5`, og at bare Anthropic støttes
   - kostnaden belastes kontoen som eier nøkkelen
   - hva som er prøvd med ekte kall
6. **Miljøvariabler og API-nøkler:** en tabell med alle feltene fra akseptansekriteriet.
7. **Automatiske tester og kodekontroll:**
   - kommandoene, også `-m "not browser"` og `playwright install chromium`
   - skillet mellom automatiske tester og evaluering
8. **Evaluering av KI-kvalitet:** hvor fasit, testdata, logger, vurderingsskjemaer, resultattabellen og tillegget ligger, et kort sammendrag av resultatet, og kommandoene for å kontrollere den (offline).
9. **Mappestruktur:** oppdatert.
10. **Personvern:**
    - (a) appens lokale håndtering
    - (b) KI-leverandørens behandling, med kilder og dato, og oppbevaringstiden etter den strengeste tolkningen med merknad om at kildene er motstridende (U-5)
11. **Kjente begrensninger:** sortert og oppdatert, med alle punktene i akseptansekriteriet.

## Acceptance Criteria

Kriteriene er de samme som i Story 5.1 i `epics.md`. I tillegg gjelder:
- Ingen utdaterte utsagn om status, adapteren, lagrede svar eller resultattabellen.
- Kommandoene i README er kontrollert manuelt, og resultatet er dokumentert.
- Hele testsuiten og `git diff --check` består.

## Arbeidsnotater

- **Godkjenning 2026-12-14:** Syvert godkjente spesifikasjonen og avklaring 1–5:
  1. README omstruktureres.
  2. U-5 beholder den strengeste tolkningen, med kontrolldatoen 27.11.2026, og sidene kontrolleres ikke på nytt.
  3. Kommandoer som er utrygge å kjøre, dokumenteres i stedet for å kjøres.
  4. Appen er laget for macOS, Linux og Windows, men bare verifisert på macOS.
  5. README får et kort sammendrag av E1.

  Syverts presiseringer er tatt inn: fasiten og vurderingene er KI-assistert, det er ingen uavhengig menneskelig evaluering, NFR-10, PF-16 og akseptansekriteriet i Story 4.2 står som ikke oppfylt, det er én kjøring per testkombinasjon, og README gir råd om å fjerne personopplysninger.
- **Kontroll av kommandoene i README (2026-12-14):**

  | Kommando | Hvordan kontrollert | Resultat |
  |---|---|---|
  | `uv --version` | Kjørt | 0.13.10 |
  | `uv sync --locked` | Kjørt | OK; `uv.lock` er uendret, og bare appen selv er installert på nytt i `.venv` |
  | `ANTHROPIC_API_KEY= uv run cv-assistent` | Kjørt og stoppet | Modusen er `demo`, og `/api/demo/T1` og `/api/demo/T6` gir 200 |
  | `uv run cv-assistent` med `.env` | **Ikke kjørt.** Den lokale `.env` har en ekte nøkkel og ville gitt vanlig modus. Samme inngang er kontrollert med tom nøkkel | Utsatt til Story 5.4 (vanlig modus) og 5.5 (ny klone) |
  | `lsof -i :8000` | Kjørt | Ingen bruker porten |
  | `netstat -ano \| findstr :8000` og PowerShell-kopieringen | **Ikke kjørt** (krever Windows) | Ikke verifisert |
  | `cp -n .env.example .env` | Kjørt i en midlertidig mappe, ikke i prosjektet | Kopierer når `.env` mangler, og overskriver ikke en eksisterende `.env` |
  | `uv run playwright install chromium` | **Ikke kjørt** (laster ned fra nett), men `--dry-run` er kjørt | Chromium-bygget som trengs, er allerede installert |
  | `uv run pytest` | Kjørt | 1817 består, ingen hoppes over |
  | `uv run pytest -m "not browser"` | Kjørt | 1509 består, 308 er valgt bort |
  | `uv run ruff check` og `uv run ruff format --check` | Kjørt | Rene |
  | `uv run python tests/utviklingsserver.py` | Kjørt og stoppet | Modusen er `vanlig` med mock-port |
  | `eval/kontroller_vurderinger.py`, `eval/lag_demofiler.py` og pytest-utvalget | Kjørt | OK, «Uendret» for alle seks, og 64 består |
  | `git clone …` og `cd` | **Ikke kjørt** | Utsatt til Story 5.5 (ny klone, NFR-17) |
  | `git checkout -- data/` | **Ikke kjørt.** Det er et råd ved feil, og `data/` er uendret | — |
  | `eval/kjor_evaluering.py` og `eval/kjor_utvikling.py` med `--ekte-kall` | **Aldri kjørt.** De gjør API-kall og står i README bare som en henvisning | — |
- **Bindingen til grensesnittet:** `web/js/tekster.js` viser til følgende i README, og alle finnes:
  - overskriften «Vanlig modus» (`### Vanlig modus`)
  - `.env` og nøkkelen (Vanlig modus og miljøvariablene)
  - resultattabellen (Evaluering og resultater)
  - å hente filene på nytt fra repoet (`git checkout -- data/`)
  - å starte appen på nytt (Hurtigstart)
- **Interne lenker:** fem ankre og tre fillenker er kontrollert, og ingen er brutte.
- **Presiseringer etter Syverts gjennomgang (2026-12-14):**
  1. «FR-1–FR-22 er implementert og testet» er omformulert. Funksjonaliteten er implementert og dekket av automatiske tester, men det betyr ikke at hvert krav er verifisert hver for seg. Den endelige kravkontrollen gjøres i Story 5.5.
  2. Omtrent 0,10 kr er den lokalt beregnede API-kostnaden hittil, ikke et bekreftet fakturert beløp. Avstemmingen mot konsollen er foreløpig og delvis.
  3. Kildehenvisningene: bare dekkede krav har et sitat fra CV-en. Krav med status «Ikke oppgitt» har ikke det.
  4. Målgruppen er tatt ordrett fra produktbriefen («Who This Serves»): nyutdannede som søker sin første relevante jobb i Norge.
  5. SM-1-funnene i T3 og T6 bygger på dokumenterte metodiske tolkninger: den negative påstanden i T3 og den tvetydige formuleringen i T6. README viser til avsnitt 3 og 4 i `eval/resultattabell-E1-tillegg.md`. Vurderingene og resultatene er uendret.
  6. «Uredigerte KI-svar» er erstattet. Råsvaret er lagret uendret, men når det vises, går det gjennom samme validering og kildekontroll som i vanlig modus. I E1 ble ingen krav nedgradert.
- **Oppfølging etter senere stories:** README oppdateres etter Story 5.4 (vanlig modus med ekte nøkkel), etter Story 5.5 (ny klone, NFR-17, plattformer, endelig kravkontroll og testantall) og etter den endelige konsollavstemmingen (kostnaden). Punktene står i `issues.md`.
