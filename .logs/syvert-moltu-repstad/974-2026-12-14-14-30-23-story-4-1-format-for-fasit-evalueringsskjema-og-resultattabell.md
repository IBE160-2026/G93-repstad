# Story 4.1: Format for fasit, evalueringsskjema og resultattabell

## 2026-12-14 kl. 14:30 — Syvert Moltu Repstad

### Oppgave
Gå videre til Epic 4 uten omfattende retrospektiv for Epic 3, og gjennomføre Story 4.1 med bmad-build steg 1–5. Formatet for fasit, evalueringsskjema og resultattabell skal være fastsatt og committet før fasiten lages (U-4, NFR-10, NFR-11, PRD §8.1). Det skal ikke gjøres ekte KI-kall og ikke lages fasit. Formelle testkombinasjoner og utviklingseksempler skal holdes adskilt.

### Plan
- Spesifikasjon: [spec-4-1-format-for-fasit-evalueringsskjema-og-resultattabell.md](../../_bmad-output/implementation-artifacts/spec-4-1-format-for-fasit-evalueringsskjema-og-resultattabell.md). Godkjent med [K] og [A].
- Epic-kontekst: [epic-4-context.md](../../_bmad-output/implementation-artifacts/epic-4-context.md), laget inline i steg 1.
- **Steg 1:** beslutningspunkt 1–10 godkjent som anbefalt:
  - JSON med Pydantic i streng modus
  - fasitfelt med ordrette utdrag
  - skjemaet bindes til et formelt forsøk
  - manuelle vurderinger og mekaniske beregninger
  - `Fraction` uten avrunding
  - koden i `eval/` uten å endre `pyproject.toml`
  - mal og FORMAT.md
  - konstruerte testdata
  - grensetester
  - låsing ved commit
- **Steg 2–3:** implementering direkte. Mutasjonstest med godkjent skript: 19 av 19 fanget.
- **Steg 4:** tre gjennomgangsagenter som bare kunne lese. Funnene ga 29 punkter: P1–P18 rettet, D1–D5 utsatt og R1–R6 avvist. Den første rapporten sa 28, og tellefeilen er rettet. Godkjent med presiseringer:
  - P4 gjelder også på tvers av testkombinasjonene.
  - P5 skal følge PRD og arkitekturen, uten nye regler.
  - P6 avgrenses til format- og beregningsmodulene.
  - R1 kontrolleres mot AD-8.
  - Bindingen til fasitversjonen og kontrollen av fullstendighet skal dokumenteres.
- **Steg 5:** kontroll av det stagede, story-commit, loggcommit og push. Epic 3 markeres som done.

### Resultat
- **Story-commit `3d463b8`** (18 filer, 2330 linjer lagt til og 7 fjernet):
  - `eval/formater.py`: formatene `f1` og `s1`, `Grunnlag`, `les_grunnlag`, `les_fasit` og `les_skjema`. «Ordrett» følger AD-8 via `app.core.kildekontroll.normaliser`.
  - `eval/beregning.py`: SM-1–SM-7, SM-C1 og SM-C2, `vurder_testkombinasjon` og `samlet`. T6 rapporteres separat, og ulike `evaluering_id` slås aldri sammen.
  - `eval/FORMAT.md` og `eval/resultattabell-mal.md`.
  - `tests/evalmoduler.py` og konstruerte testdata i `tests/mockdata/eval/`.
  - `tests/unit/test_eval_formater.py` og `tests/unit/test_eval_beregning.py` (166 tester), og nye kontroller i `tests/unit/test_prosjektstruktur.py`: AD-17, og at format- og beregningsmodulene ikke laster KI- eller nettmoduler.
  - Oppdatert `README.md`, `deferred-work.md`, `epic-4-context.md`, spesifikasjonen og `sprint-status.yaml`. Story 4.1 og Epic 3 er `done`, og Epic 4 er `in-progress`.
- **Tillegg i `s1`:** det påkrevde feltet `fasit_sha256`, som binder skjemaet til den låste fasitfila.
- **Kontroller:**
  - 1530 tester bestått og 2 hoppet over, også med `--nf`
  - Ruff check og format er rene, og `git diff --check` er ren
  - mutasjonstest i steg 4: 36 av 36 fanget, og SHA-256 for de fem filene som ble endret midlertidig, er identisk før og etter
  - `pyproject.toml`, `uv.lock`, `app/`, `web/`, `data/` og planleggingsdokumentene er uendret
  - `data/fasit/` har bare `.gitkeep`
  - ingen nøkler, personopplysninger eller midlertidige filer i det stagede
- **Ingen KI-kall og ingen fasit.**
- **Push fra forrige økt (3.6):** `2b0c2b6..8bf3900` til `origin/main`. HEAD, origin og GitHub var like (`8bf3900`), og arbeidstreet var rent.
- **Avvik:** én kommando inneholdt en tom Python-heredoc, i strid med minneregelen. Den kjørte ingen kode.
- **`issues.md`:** U-4-punktet fra 2026-11-27 er lukket.

### Åpne punkter
- Story 4.3 (D1–D3): hvordan `eval/` kjøres utenfor testene, planlagt antall kjøringer fra plan-posten, og maskinell kontroll av skjemaene mot råsvaret og forsøksloggen.
- Story 4.5 (D4–D5): forsøk, tekniske feil og kostnad fra loggen; fremheving av SM-1/SM-2-brudd i T6; «planlagt evaluering ikke fullført» og budsjettstopp; kontroll av at fasiten er uendret siden den låste commiten.
- Formatene `f1` og `s1` er låst når fasiten (4.2) er påbegynt. Endring krever godkjenning, dokumentert grunn og ny formatversjon.
- Fortsatt åpent fra før: FR-15 (4.5–4.6), PF-7 (første prøve med ekte nøkkel) og ny henting av demolisten (Epic 5).
