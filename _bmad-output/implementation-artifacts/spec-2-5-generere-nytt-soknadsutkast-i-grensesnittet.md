---
title: 'Story 2.5 – Generere nytt søknadsutkast i grensesnittet'
type: 'feature'
created: '2026-12-12'
status: 'done'
review_loop_iteration: 0
baseline_commit: '64aa6e63837f5f3522c0617ff1bbc7973224e569'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-2-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** `POST /api/soknadsutkast` finnes (2.4), men grensesnittet kan ikke bruke det. Brukeren må kunne lage et nytt utkast fra siste analyse uten å miste redigert tekst uten å ha valgt det.

Kartlagt i koden (baseline `64aa6e6`):

| Del | Finnes | Mangler |
| --- | --- | --- |
| Tilstand (AD-18) | `pagaende: "utkast"` og `feil.omrade: "seksjon4"` er definert, men brukes ikke. `analysert_input`, `analyse.krav`, `utkast`, «redigert» (avledet), `redigerUtkast` og låsingen under `pagaende !== null` (felt, utkast, «Analyser») finnes. | `startUtkast`, `utkastFullfort`, `utkastFeilet`, `kanGenerere`, avledning av informasjonslinjen, og statusmeldingen «Nytt søknadsutkast er laget.» |
| API (`api.js`) | `kall`, `harFeilform`, `harAnalyseform` | `lagSoknadsutkast` og svarkontroll. `soknadsutkast` er `null` eller tekst i `harAnalyseform` (åpent fra 2.3). Lengdefeil med `felt: null` (åpent fra 2.4). |
| Seksjon 4 | Felt, kopiering, merke og lås | Knappen «Generer nytt søknadsutkast», informasjonslinjen, varselboks (E1/E2) og `<dialog>` |
| Statuslinje og spinner | I seksjon 1, for analysen | Egen statuslinje og spinner i seksjon 4 for lasteteksten og S4-meldingen (A1, steg 4); seksjon 1 viser da ingenting |
| Varselboks | `render/varsel.js`, bare seksjon 1 | Samme logikk for seksjon 4 med egne tekster |
| Tekster og stil | `knapp-sekundar`, `knapp-ghost`, `knapp-primar`, tokenene `meta-bg` og `dialog-*` | Tekster for knapp, dialog, informasjonslinje og feil, samt CSS for `metadata-line` og `dialog` |
| Testserver | `MockKilde.lag_soknadsutkast` med `kall`, `vent`, `feil` og `rasvar` | – |

**Approach:** Bare frontend. Utvid `state.js` med handlingene for nytt utkast (eneste sted tilstanden endres). Gjenbruk `kall`, varsel- og fokuslogikken, låsingen og hjelperne fra testene for 2.2 og 2.3. Utkastet endres bare ved vellykket generering eller ved redigering.

</frozen-after-approval>

## Boundaries & Constraints

**Always:**
- **Knappen «Generer nytt søknadsutkast»:** `button-secondary`, vist når et utkast finnes. Den følger samme regler som de andre KI-handlingene:
  - vanlig modus
  - ingen handling pågår
  - gyldig bekreftelse (PF-14)
- **Uredigert utkast** gir kall direkte. **Redigert utkast** (`tekst !== generert_tekst`) åpner dialogen først.
- **Forespørselen** er `{cv, annonse}` fra `analysert_input` og `krav` fra `analyse.krav`, med bare de seks kravfeltene. Den inneholder aldri feltene slik de står nå.
- **Under kallet:**
  - Knappen viser «Genererer …» og er låst.
  - «Analyser på nytt», CV-feltet, annonsefeltet og utkastet er låst.
  - Statuslinjen viser «Genererer nytt søknadsutkast …» med spinner.
  - Kopiering virker.
- **Ved suksess:** `generert_tekst = tekst =` svaret (LF), merket fjernes, og statuslinjen viser «Nytt søknadsutkast er laget.». Rulleposisjonen står, og fokus går tilbake til knappen.
- **Ved feil:** utkast, merke, analyse og `analysert_input` er uendret.
  - **E1** i seksjon 4: «**Det nye søknadsutkastet ble ikke laget.** Utkastet ditt er beholdt uendret.», andre setning for feiltypen, og «Prøv igjen». Fokus går til boksen.
- **Informasjonslinjen:** vises når det finnes et utkast og trimmede felt avviker fra `analysert_input`. Den er avledet, ikke lagret, og står over knappen i stilen `metadata-line`. Knappen er fortsatt aktiv.
- **Dialogen** (`<dialog>`, `showModal`) har de faste tekstene:
  - Fokus starter på «Behold mitt utkast», og fokus holdes inne i dialogen.
  - Esc og klikk utenfor virker som «Behold» og gir ingen kall.
  - Fokus går tilbake til knappen som åpnet dialogen.
- **Visning:** alle tekster kommer fra `tekster.js` og settes med `textContent`.

**Ask First:** endringer i backend og API-kontrakten, tekster som avviker fra EXPERIENCE.md, andre endringer i AD-18-formen enn beslutningspunkt 1.

**Never:**
- Demomodus (deaktivert knapp med forklaring og dialog ved bytte av testkombinasjon, Epic 3).
- «Gå til demomodus» i E2 (3.6).
- Nye avhengigheter, ekte KI-kall.

## I/O & Edge-Case Matrix

| Situasjon | Forventet |
| --- | --- |
| Uredigert utkast, klikk | Ett kall med `analysert_input` og `krav`, S4 og deretter «Nytt søknadsutkast er laget.», og merket er fjernet |
| Redigert utkast, klikk | Dialogen åpnes uten kall. Behold, Esc eller klikk utenfor gir ingen kall og uendret utkast. «Erstatt» gir ett kall. |
| Feltene endret etter analysen | Informasjonslinjen vises, og kallet sender likevel `analysert_input` |
| Ny vellykket analyse | Informasjonslinjen forsvinner |
| Bekreftelsen fjernet | Knappen og «Prøv igjen» i seksjon 4 er deaktivert med den eksisterende hjelpeteksten, og det gjøres ingen kall |
| Feil (tidsavbrudd, tjenestefeil, ufullstendig svar osv.) | E1 i seksjon 4 med riktig andre setning. Utkastet og merket er uendret. |
| `ugyldig_nokkel` | E2-teksten i seksjon 4 med bare «Lukk» (midlertidig til 3.6). Utkastet er uendret. |
| Lengdefeil, 400, 409 eller ukjent type i seksjon 4 | E1 med teksten for `intern_feil` |
| Svar med feil form (ikke tekst, tomt, ekstra felt) | E1 `server_utilgjengelig`. Utkastet er uendret. |
| «Prøv igjen» i seksjon 4 | Sender `analysert_input` og `krav` på nytt, etter kontroll av bekreftelsen, med samme regel om dialog ved redigert utkast |
| Ny generering eller analyse startes | Varselboksen i seksjon 4 forsvinner |

## Code Map

- **`web/js/state.js`:**
  - `kanGenerere(t)`, `startUtkast()` → forespørsel eller `null`, `utkastFullfort(resultat)`, `utkastFeilet(feil)`, `lukkUtkastfeil()`, og `tekstEndretEtterAnalyse(t)` (avledet).
  - `statusmelding` får «nytt_utkast» (beslutningspunkt 1).
  - `startAnalyse` og `startUtkast` tømmer feil i begge områdene. Unntak (R5, steg 4): `startUtkast` beholder lengdefeil ved feltene (UX-DR8).
- **`web/js/api.js`:**
  - `lagSoknadsutkast(foresporsel)` med `harUtkastform` (`soknadsutkast` er en ikke-tom tekst, og `metadata` er et objekt).
  - `harAnalyseform`: `soknadsutkast` er `null` eller tekst.
  - `harFeilform`: én lengdefeil med `felt: null` godtas.
- **`web/js/render/varsel.js`:** samme logikk for `seksjon1` og `seksjon4`, med tekster per område.
- **`web/js/render/utkast.js`:** knappen, informasjonslinjen, aria-koblingen til hjelpeteksten og nullstilling av kopistatus ved nytt utkast.
- **`web/js/render/seksjon1.js`:** lastetekst og spinner også for `pagaende === "utkast"`, og S4-meldingen.
- **`web/js/main.js`:** `kjorUtkast` (dialog → kall → fokus), dialoghendelser og «Prøv igjen» og «Lukk» i seksjon 4.
- **`web/index.html`:** knappen, informasjonslinjen og varselboksen i seksjon 4, og `<dialog>`.
- **`web/js/tekster.js`:** de faste tekstene fra EXPERIENCE.md, ordrett.
- **`web/css/app.css`:** `.metadata-line`, `dialog` og `::backdrop`, med eksisterende tokens.
- **Tester:**
  - Ny `tests/browser/test_nytt_utkast.py`.
  - `test_api_svarform.py`: svarform for utkast, typen til `soknadsutkast`, og lengdefeil med `felt: null`.
- **Dokumentasjon:** README, `deferred-work.md`, `issues.md` og sesjonslogg.

## Tasks & Acceptance

**Execution:**
- [x] Tilstand og API (inkludert de to åpne punktene fra 2.3 og 2.4).
- [x] HTML, tekster og CSS for knapp, informasjonslinje, varselboks og dialog.
- [x] Rendering og `main.js` (generering, dialog, fokus, feil og «Prøv igjen»).
- [x] Playwright-tester:
  - direkte generering
  - dialogen (behold, erstatt, Esc, klikk utenfor, fokus inne i dialogen og tilbake etterpå)
  - S4 (lås, lastetekst og melding)
  - informasjonslinjen
  - feil med beholdt utkast (E1 og E2)
  - bekreftelse før kall
  - at grunnlaget er `analysert_input`
  - nullstilling av kopistatus ved nytt utkast med samme tekst
- [x] Dokumentasjon og lukking av de åpne punktene.

**Acceptance Criteria:** Akseptansekriteriene i epics.md for Story 2.5 gjelder ordrett.

## Design Notes

**Beslutningspunkter (anbefaling først):**
1. **Statusmeldingen «Nytt søknadsutkast er laget.»:** den kan ikke avledes av den faste AD-18-formen, fordi et utkast fra første analyse og et nytt utkast ser like ut.
   - **Anbefalt:** nytt tilstandsfelt `sist_fullfort: null | "analyse" | "utkast"`, satt av `analyseFullfort` og `utkastFullfort`. Det dokumenteres som avvik fra AD-18 på samme måte som `siste_analyse_feilet`. Meldingen vises til neste handling eller feil, også når feltene er endret, fordi utkastet bygger på `analysert_input`.
   - **Alternativ:** flyktig melding i `main.js`/render utenfor tilstanden. Den gir dårligere samspill med reglene i `statusmelding`.
2. **PF-14 i seksjon 4:**
   - **Anbefalt:** knappen og «Prøv igjen» i seksjon 4 deaktiveres når bekreftelsen mangler, slik «Analyser» gjør. De peker med `aria-describedby` til den eksisterende hjelpeteksten (`#analyser-hjelp`), som allerede vises i seksjon 1. `startUtkast` avviser også uten bekreftelse. Det er ingen ny tekst.
   - **Alternativ:** knappen er aktiv, og klikk viser hjelpeteksten uten kall.
3. **«Prøv igjen» når utkastet er redigert etter feilen:**
   - **Anbefalt:** samme vei som knappen, med dialog først (FR-11: et redigert utkast overskrives aldri uten å spørre).
   - **Alternativ:** send direkte, slik AC-en kan leses. Da kan redigert tekst gå tapt.
4. **E2 i seksjon 4:**
   - **Anbefalt:** samme midlertidige E2 som i seksjon 1 (bare «Lukk»), vist i seksjon 4 med utkastet beholdt. «Gå til demomodus» kommer i 3.6.
   - **Alternativ:** E1 med teksten for `ugyldig_nokkel`.
5. **Kopistatus ved nytt utkast med samme tekst** (åpent punkt fra 2.2):
   - **Anbefalt:** `main.js` nullstiller kopistatusen i `render/utkast.js` etter `utkastFullfort`. AD-18-formen endres ikke.
   - **Alternativ:** et generasjonsfelt i `utkast` (avvik fra AD-18).
6. **Feiltyper uten egen tekst i seksjon 4** (lengdefeil med `felt: null`, 400, 409, ukjent):
   - **Anbefalt:** teksten for `intern_feil`, siden grunnlaget allerede er kontrollert og dette er en programfeil (AD-10). `harFeilform` godtar én lengdefeil med `felt: null`, så den ikke feilaktig blir «ingen kontakt med appen».
   - **Alternativ:** `server_utilgjengelig`.

**Utenfor:** alt i «Never».

## Verification

**Commands:**
- `uv run --offline --locked --no-sync pytest` og `pytest --nf`: alt grønt uten nøkkel og nett.
- `ruff check`, `ruff format --check` og `git diff --check`.
- `node --check` på endrede JS-moduler.
- `git diff --quiet 64aa6e6 -- pyproject.toml uv.lock _bmad-output/planning-artifacts app`.

**Manual checks:** ingen ekte KI-kall.

## Arbeidsnotater (steg 3, 2026-12-12)

- **Beslutningspunkt 1–6** er godkjent og gjennomført som anbefalt.
- **Tilstand (`state.js`):** `sist_fullfort` (avvik fra AD-18, ført i `deferred-work.md`), `kanGenerere`, `utkastErRedigert`, `tekstEndretEtterAnalyse`, `startUtkast`, `utkastFullfort`, `utkastFeilet` og `lukkUtkastfeil`. `state.js` er fortsatt eneste sted tilstanden endres.
- **API (`api.js`):** `lagSoknadsutkast` med `harUtkastform` (ikke-tom tekst og metadata). `harAnalyseform` krever at `soknadsutkast` er `null` eller tekst. `harFeilform` godtar én `for_lang` med `felt: null` og heltall, aldri sammen med andre feil og aldri `for_kort`.
- **Grensesnitt:** knappen (`knapp-sekundar`) står før «Kopier», informasjonslinjen (`metadata-line`) over handlingsraden, varselboksen i seksjon 4 øverst, og `<dialog>` med `showModal`. Esc og klikk utenfor betyr «Behold». Fokus holdes inne i dialogen og går tilbake til knappen som åpnet den. Bare eksisterende tokens er brukt.
- **`varsel.js`** er generalisert til seksjon 1 og 4. E1 i seksjon 4 har bare «Prøv igjen», og E2 har bare «Lukk».
- **Tester:** ny `tests/browser/test_nytt_utkast.py` med 21 tester og nye tilfeller i `test_api_svarform.py`. `test_utkast.py` og `test_vertikal_skive.py` er oppdatert for den nye knappen og `sist_fullfort`.
- **Mutasjoner fanget:** grunnlaget fra feltene i stedet for `analysert_input` (1 rød), ingen dialog (6), ingen nullstilling av kopistatus (1) og ingen bekreftelseskrav i `kanGenerere` (1).
- **Kontroller:** 844 tester bestått. Ruff check og format, `git diff --check` og `node --check` er rene. `pyproject.toml`, `uv.lock`, planleggingsdokumentene og `app/` er uendret siden `64aa6e6`.

## Arbeidsnotater (steg 4, 2026-12-12)

Tre gjennomgangsagenter (read-only). Funnene ble lagt fram samlet, og R1–R7, T1–T4, A1 og A2 er godkjent og rettet:

- **R1:** `statusmelding` lar `siste_analyse_feilet` og feil i seksjon 1 gjelde bare analysemeldingene. «Nytt søknadsutkast er laget.» vises også etter en mislykket analyse. Et forsøk på analyse med lengdefeil fjerner meldingen om nytt utkast.
- **R2:** `for_lang` med `felt: null` godtas bare fra `/api/soknadsutkast` (`kall(..., kravgrense)`). Fra `/api/analyse` gir den `server_utilgjengelig`.
- **R3:** dialogen lukkes ved klikk utenfor bare når både trykk og slipp er utenfor, og aldri av andre klikk i et dobbeltklikk (`detail > 1`). Det gjelder også «Behold» og «Erstatt». Gjentatt Enter og mellomrom (`repeat`) ignoreres. Et klikk som ikke lukker, holder fokus på knappene. En `close`-lytter rydder og gir fokus tilbake.
- **R4:** `startUtkast` bygger forespørselen før tilstanden endres. `harAnalyseform` krever at hvert krav er et objekt. Gir `startUtkast` `null`, får knappen fokus (eller bekreftelsen når knappen er deaktivert).
- **R5:** lengdefeil ved feltene står når et nytt utkast startes.
- **R6:** `harAnalyseform` krever at `soknadsutkast` er `null` eller tekst som ikke er blank.
- **R7:** `harUtkastform` godtar bare `soknadsutkast` og `metadata`.
- **A1:** egen statuslinje (`#statuslinje-utkast`, `role="status"`) og spinner i seksjon 4. Seksjon 1 viser bare analysens tekster, så ingen melding finnes i to statuslinjer.
- **A2:** E1 i seksjon 4 har bare «Prøv igjen» som i EXPERIENCE.md. Ført i `deferred-work.md`.
- **T1–T4:** nye tester for de seks kravfeltene (felt med gjenkjennelig verdi), lås under analyse, at et nytt utkast fjerner E1 i seksjon 1, fokus etter «Lukk» i E2, modus etter E2, fokus ved intern feil, ekstra linjeskift og rulleposisjon. Påstanden som alltid var sann, er fjernet, og kommentaren i `test_utkast.py` er oppdatert.
- **Mutasjoner fanget:** R1 (1 rød), R2 (1) og T1 med ufiltrerte krav (1, `test_t1_…`).
- **Kontroller:** 861 tester bestått. Ruff, formatkontrollen, `git diff --check` og `node --check` er rene. `pyproject.toml`, `uv.lock`, planleggingsdokumentene og `app/` er uendret.
