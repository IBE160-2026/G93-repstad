---
title: 'Story 1.7 – Feil ved analyse: teksten beholdes, og brukeren kan prøve igjen'
type: 'feature'
created: '2026-12-12'
status: 'done'
review_loop_iteration: 0
baseline_commit: '77b9f0e3d1c53643ec5e0b73c2541fe86260600a'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-1-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:**
- **I grensesnittet:** en feil ved analyse tømmer i dag bare statuslinjen. Brukeren får ingen melding og ingen «Prøv igjen» (FR-19, UX-DR20).
- **I API-et:** et uventet unntak utenfor adapteren gir 500 som ren tekst. Uvicorn logger da hele tracebacken, og den kan inneholde brukerdata (AD-10, AD-12, punktet utsatt fra Story 1.6).

**Approach:**
- **Backend:** en ASGI-mellomvare ytterst i appen fanger alle uventede `Exception` og svarer `500 {"feil":[{"type":"intern_feil",…}]}`. Den logger verken unntaket eller teksten, og sender det ikke videre.
- **Frontend:** en varselboks i seksjon 1 (`alert-error`, `role="alert"`, med fokus) viser den faste meldingen for feiltypen ordrett fra EXPERIENCE.md, sammen med «Prøv igjen» og «Lukk».
- **«Prøv igjen»:** bruker den samme inngangen som «Analyser» (`startAnalyse`), så lengdekontrollen, personvernbekreftelsen og regelen om én handling om gangen gjelder uendret.
- **`ugyldig_nokkel`:** viser midlertidig E2-teksten med bare «Lukk».

## Boundaries & Constraints

**Always:**
- **Feilformatet** følger AD-10, med HTTP-statusen fra `HTTP_STATUS`. Feilsvaret inneholder aldri brukerens tekst.
- **Mellomvaren:**
  - logger ingenting fra unntaket, verken melding, traceback eller forespørselskropp
  - sender ikke unntaket videre til Starlette eller Uvicorn, så det ikke logges der
  - lukker bare forbindelsen når svaret allerede er påbegynt
  - lar `CancelledError` og andre unntak som ikke er `Exception`, slippe gjennom
- **Meldingene** står bare i `tekster.js` og er ordrett lik EXPERIENCE.md, med første setning i fet skrift.
  - Etter hver analysemelding står «Teksten din og eventuelle tidligere resultater er beholdt.».
  - `ugyldig_foresporsel` og ukjente typer gir meldingen for `intern_feil`.
  - `server_utilgjengelig` gir meldingen om ingen kontakt med appen.
- **Varselboksen** settes bare med `textContent` (AD-18) og inneholder aldri brukertekst. Den står til brukeren trykker «Prøv igjen», «Lukk» eller starter en ny analyse.
- **Ved feil:**
  - feltene, tidligere resultater og utkastet i tilstanden er uendret
  - et ufullstendig svar vises aldri
  - fokus går til varselboksen
- **«Prøv igjen»:**
  - sender feltene slik de er nå
  - en lengdefeil gir S0a uten kall
  - uten personvernbekreftelse gjøres ikke noe kall, og hjelpeteksten vises
  - mens en analyse pågår, er knappen låst, og ingen ny forespørsel startes
  - appen gjør aldri automatiske nye forsøk

**Ask First:** endrede meldingstekster eller feiltyper, endringer i planleggingsdokumentene, og at E2 får «Gå til demomodus» før Story 3.6.

**Never:**
- seksjon 4 og varianter for nytt utkast (Epic 2), modusbytte og demomodus (Epic 3)
- ekte KI-kall
- commit eller push uten godkjenning

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Feil fra porten | `tidsavbrudd`, `nettverksfeil`, `kvote`, `ufullstendig_svar`, `tjenestefeil` eller `intern_feil` | Status etter AD-10. Varselboks med typens melding, setningen om at teksten er beholdt, og «Prøv igjen» | — |
| Uventet unntak i API-et | Porten eller pipelinen kaster `RuntimeError` med en kjenningsstreng | 500 med `intern_feil` i JSON. Kjenningsstrengen finnes ikke i svaret eller i loggutdata | — |
| Ugyldig nøkkel | `ugyldig_nokkel` (502) | E2-teksten med bare «Lukk». Tekst og resultater er uendret | — |
| Ingen kontakt | `fetch` feiler, svaret er ikke JSON, eller formen er ukjent | Meldingen «Nettleseren fikk ikke kontakt med appen …» | — |
| Ukjent feiltype | `{"feil":[{"type":"noe_nytt",…}]}` | Meldingen for `intern_feil` | — |
| Frontendfrist | Fristen er satt lavt i testen, og porten holder svaret tilbake | Meldingen for tidsavbrudd | — |
| Prøv igjen, gyldig | Felt og bekreftelse i orden | Ett nytt kall med feltene slik de er nå. Boksen forsvinner | — |
| Prøv igjen, lengdefeil | CV-teksten er kortet ned | S0a og fokus til feltet. Ingen forespørsel | — |
| Prøv igjen, bekreftelsen fjernet | `bekreftet=false` | Knappen er deaktivert og hjelpeteksten vises. Ingen forespørsel | — |
| Prøv igjen under kall | En analyse pågår | Knappen er låst. Ingen ny forespørsel | — |
| Lukk | Varselboksen vises | Boksen forsvinner, og fokus går til «Analyser på nytt»/«Analyser». Tilstanden er ellers uendret | — |

</frozen-after-approval>

## Code Map

- `app/api/feilbehandler.py` -- ASGI-mellomvaren `FangUventet` (eller tilsvarende), registrert ytterst i `lag_app`.
- `web/js/tekster.js` -- de sju analysemeldingene, setningen om at teksten er beholdt, E2-teksten, «Prøv igjen» og «Lukk».
- `web/js/state.js` -- `lukkFeil()`. `startAnalyse` fjerner allerede den gamle feilen når et kall faktisk starter.
- `web/js/render/varsel.js` (ny) -- varselboksen fra tilstanden: melding etter type, og knapper etter type.
- `web/js/main.js`, `web/index.html`, `web/css/app.css` -- boksen over handlingsraden, knappene, fokus til boksen ved ny feil, og stilen `alert-error`.
- `tests/api/test_feilformat.py` (ny) -- alle feiltypene fra porten, uventet unntak og logglekkasje.
- `tests/browser/test_varselboks.py` (ny) -- E1 for hver type, E2, ingen kontakt, frontendfristen, «Prøv igjen» med de fire variantene, og «Lukk».

## Tasks & Acceptance

**Execution:**
- [x] API-tester: hver feiltype fra porten gir riktig status og form uten kjenningsstreng. Et uventet unntak gir 500 `intern_feil` uten kjenningsstreng i svaret og i `caplog`, også fra Uvicorn- og Starlette-loggerne.
- [x] Mellomvare og registrering, og oppdatert docstring i `feilbehandler.py`.
- [x] Nettlesertester først: hver type, at feltene og resultatene er beholdt, at boksen får fokus og `role="alert"`, «Prøv igjen» med de fire variantene, «Lukk», E2, ingen kontakt (ruten avbrytes) og frontendfristen (`settFrist` lav).
- [x] Tekster, tilstandshandling, varselboksen, markup og CSS.
- [x] README: statuslinjen, og feil ved analyse under kjente begrensninger.

**Acceptance Criteria:**
- Gitt hver feiltype fra porten, så har svaret AD-10-formen og AD-10-statusen og inneholder ikke brukerens tekst.
- Gitt et uventet unntak, så blir svaret 500 `intern_feil` i AD-10-form, og hverken svaret eller loggutdataene inneholder brukerdata eller unntaksteksten.
- Gitt en feil ved analyse, så vises varselboksen med fokus, den faste meldingen, setningen om at teksten er beholdt, og «Prøv igjen». Feltene, resultatene og utkastet er uendret.
- Gitt at kontakten svikter, at svaret ikke er gyldig JSON eller at feiltypen er ukjent, så vises henholdsvis meldingen om ingen kontakt og meldingen for `intern_feil`.
- Gitt at frontendfristen utløper, så vises meldingen for tidsavbrudd.
- Gitt «Prøv igjen», så gjelder lengdekontrollen og bekreftelsen. Ved feil i dem gjøres ingen forespørsel. Ingen forespørsel sendes mens en annen pågår, og appen gjør aldri automatiske nye forsøk.
- Gitt `ugyldig_nokkel`, så vises E2-teksten med bare «Lukk», og FR-18 rapporteres ikke som oppfylt.

## Design Notes

**Beslutningspunkter (anbefaling først):**
1. **«Lukk» også i E1.** EXPERIENCE.md viser bare «Prøv igjen» i tabellen, men UX-DR20 sier at boksen står «til brukeren prøver igjen, lukker den eller starter en ny handling», og DESIGN.md knytter `Lukk` (`button-ghost`) til varselboksen. Jeg anbefaler «Prøv igjen» og «Lukk» i E1, og bare «Lukk» i E2.
2. **Mellomvare framfor `add_exception_handler(Exception)`.** Starlettes `ServerErrorMiddleware` sender unntaket videre etter at behandleren har svart, så Uvicorn logger det likevel. En egen ytterste mellomvare unngår det.
3. **Endring i et felt fjerner ikke varselboksen.** En endring i et felt er ingen ny handling. Bare lengdefeilen for det feltet fjernes, som i dag. Boksen forsvinner ved «Prøv igjen», ved «Lukk» eller når en ny analyse starter.

**Utenfor:**
- varianter i seksjon 4 og «Gå til demomodus» (Story 3.6)
- vern mot proxy og `ANTHROPIC_CUSTOM_HEADERS`, og Uvicorns tilgangslogg (Story 1.8)

## Verification

**Commands:**
- `uv run --offline --locked --no-sync pytest` og `pytest --nf` -- forventet: alt grønt, exit 0
- `uv run --offline --locked --no-sync ruff check` og `ruff format --check` -- forventet: exit 0
- `git diff --quiet 77b9f0e -- pyproject.toml uv.lock _bmad-output/planning-artifacts` -- forventet: exit 0

## Review Findings (steg 4, 2026-12-12)

Tre read-only-agenter: AC/UX/arkitektur, sikkerhet/mellomvare/logging, testkvalitet/dokumentasjon. Ingen høye funn. R1–R9 godkjent og rettet:

- [x] **R1 (middels):** etter en mislykket analyse og «Lukk» meldte statuslinjen forrige vellykkede analyse som ferdig. Rettet i `state.js` med det nye tilstandsfeltet `siste_analyse_feilet` (settes i `analyseFeilet`, nullstilles i `analyseFullfort`), som `statusmelding` leser. Resultater og `analysert_input` beholdes. **Avvik fra AD-18:** tilstanden har én nøkkel mer enn spine-listen; dokumentert her og i sesjonsloggen, planleggingsdokumentene er ikke endret.
- [x] **R2 (middels):** mock-portens tidsavbrudd ble et stille 500-svar. `MockKilde.tidsavbrudd` registrerer det, og testserver-fixturen feiler ved teardown.
- [x] **R3–R5:** klikk på deaktiverte knapper når ikke lytterne i Chromium. Testene tvinger klikket fram (`disabled` av under klikket), teller både HTTP-forespørsler og portkall etter at et kontrollkall er ferdig, og viser med et kontrollklikk at klikket når lytteren. Dobbeltklikket er fjernet.
- [x] **R6:** målt at Uvicorns logg når `caplog` (handleren er bundet til pytests fangstfil, ikke fd 2). Kontrollen sjekker `caplog`, og testen sjekker i tillegg at ingen loggpost har `exc_info`. Agentens forslag om å sjekke bare stderr var feil.
- [x] **R7:** API-testene av uventede unntak sjekker også stdout/stderr (`capfd`).
- [x] **R8:** nye tester: ny analyse fjerner varselboksen, fokus etter «Lukk» i E2, ufullstendig svar fra den ekte pipelinen.
- [x] **R9:** README (kjente begrensninger), docstring om påbegynt svar, kommentar om `lagret_svar_*` i `varsel.js`.

Utsatt til Story 1.8, men må kontrolleres før første ekte KI-kall: rekkefølgen på mellomvaren og sikkerhetsheadere på alle svar. Også utsatt: `BaseExceptionGroup`, avkortet svar etter påbegynt respons. Visuelt til 5.2: `.env` som kode, dobbel opplesning. Se `deferred-work.md`.
