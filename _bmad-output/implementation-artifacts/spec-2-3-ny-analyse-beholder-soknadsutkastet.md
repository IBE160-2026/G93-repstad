---
title: 'Story 2.3 – Ny analyse beholder søknadsutkastet'
type: 'feature'
created: '2026-12-12'
status: 'done'
review_loop_iteration: 0
baseline_commit: '01429a2fa25c3c75380dc21f48f3dc3dd9cf3b7d'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-2-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Det meste av logikken for FR-10 finnes allerede, men merket «Basert på forrige analyse» vises ikke, og flere AC-er mangler tester ende til ende.

Kartlagt i koden (baseline `01429a2`):

| AC | Finnes | Mangler |
| --- | --- | --- |
| 1 `med_utkast: false` og skjemavalg | `startAnalyse` sender `med_utkast: utkast === null` (`state.js`). `kjor_analyse` velger skjema (`pipeline.py`). API-test av at `med_utkast: false` gir `soknadsutkast: null`. Enhetstest av `kjor_analyse`. | API-test av at skjemaet faktisk velges: utkast i svaret ved `false` (og mangel ved `true`) gir `ufullstendig_svar`. Playwright: andre kall sendes med `false`. |
| 2 S3 | `analyseFullfort` erstatter `analyse`, beholder `utkast` og setter `basert_paa_forrige_analyse`. Statusmeldingen «oppdatert» og fokus/rulling er testet (`test_kravanalyse.py`). | Merket. Playwright for S3 med redigert og uredigert utkast: krav og forslag erstattet, utkast uendret, merke synlig. |
| 3 Feil ved ny analyse | `analyseFeilet` rører ikke `analyse` og `utkast`. `test_e1_*` sjekker felt, analyse og utkast. | At merket er uendret ved feil, både når det vises og når det ikke vises. |
| 4 `med_utkast: true` uten utkast | Testet (API, pipeline, nettleser). | – |
| 5 `draft-tag` | Tokens finnes (`status-not-stated`, `status-not-stated-bg`). | Merket og stilen. |

**Approach:** Vis merket i seksjon 4 ut fra `utkast.basert_paa_forrige_analyse`, med eksisterende tokens. Flytt statusfeltet for kopiering slik at merket står først i handlingsraden, som i DESIGN.md. Legg til testene som mangler. `state.js` endres ikke.

## Boundaries & Constraints

**Always:**
- **Merket:**
  - «Basert på forrige analyse» vises når `utkast !== null && utkast.basert_paa_forrige_analyse`, og ellers ikke.
  - Stilen er `draft-tag` (DESIGN.md): `status-not-stated-bg`, `status-not-stated` og `radius-full`, med bare eksisterende tokens.
  - Merket står til venstre i handlingsraden over feltet (DESIGN.md:341) og settes med `textContent`.
- **Utkastet ved ny analyse:** redigert eller ikke er utkastet uendret i både tilstand og felt. Kravanalysen og forslagene erstattes.
- **Ved feil:** felt, kravanalyse, forslag, utkast og merke er uendret. Ingen tilstandsendring utover `feil` og `siste_analyse_feilet` (som i dag).
- **Gjenbruk:** `state.js`, `render/utkast.js` og testhjelperne. Ingen ny tilstand.

**Ask First:** endringer i `state.js`-handlingene eller AD-18-formen, avvik fra DESIGN.md eller EXPERIENCE.md, endringer i planleggingsdokumentene.

**Never:**
- «Generer nytt søknadsutkast», dialogen, informasjonslinjen og generasjonstelleren (2.4–2.5).
- Demomodus. At merket aldri vises der, testes i Epic 3.
- Ekte KI-kall, nye avhengigheter, commit eller push uten godkjenning.

</frozen-after-approval>

## I/O & Edge-Case Matrix

| Situasjon | Forventet |
| --- | --- |
| Første analyse | `med_utkast: true`, ingen merke |
| Ny analyse, utkast uredigert | `med_utkast: false`, nye krav og forslag, samme utkast, merke, «Analysen er oppdatert …» |
| Ny analyse, utkast redigert | Som over, og den redigerte teksten står i felt og tilstand |
| Ny analyse feiler etter første analyse | Ingen merke, alt annet uendret |
| Ny analyse feiler etter vellykket ny analyse | Merket står, alt annet uendret |
| API: `med_utkast: false` og råsvar med `soknadsutkast` | 502 `ufullstendig_svar` (`AnalysesvarUtenUtkast`, ingen ekstra felt) |
| API: `med_utkast: true` og råsvar uten `soknadsutkast` | 502 `ufullstendig_svar` |

## Code Map

- `web/index.html`: `<span id="utkast-merke" class="draft-tag" hidden>` først i `.utkast-handlinger`. Statusfeltet står fortsatt rett før kopiknappen; `margin-right: auto` flyttes fra statusfeltet til merket.
- `web/js/render/utkast.js`: viser og skjuler merket.
- `web/js/tekster.js`: «Basert på forrige analyse».
- `web/css/app.css`: `.draft-tag`. Statusfeltet får ikke lenger `margin-right: auto`; merket skyver knappene til høyre.
- Tester: `tests/api/test_analyse.py` (skjemavalg), ny `tests/browser/test_ny_analyse.py` (S3 redigert og uredigert, `med_utkast` i kallene, merket ved feil, stil).
- `README.md`, `deferred-work.md`, `issues.md` og sesjonslogg.

## Tasks & Acceptance

**Execution:**
- [x] Merket: HTML, tekst, renderer, CSS og plassering.
- [x] API-test av skjemavalget (2 tilfeller).
- [x] Playwright for S3 (uredigert og redigert), `med_utkast` i begge kall, merket ved feil (to tilfeller) og stilen.
- [x] Dokumentasjon og lukking av plasseringspunktet fra 2.2.

**Acceptance Criteria:** Akseptansekriteriene i epics.md for Story 2.3 gjelder ordrett.

## Design Notes

**Beslutningspunkter (anbefaling først):**
1. **Plassering av merket og statusfeltet for kopiering** (punkt fra 2.2):
   - **Anbefalt:** handlingsraden blir `[merke] … [kopistatus] [Kopier søknadsutkast]`. Merket står til venstre som i DESIGN.md og mockupen. Statusfeltet står rett ved knappen det gjelder, og en lang feilmelding brytes over flere linjer der.
   - **Alternativ:** statusfeltet under feltet, ved hjelpeteksten. Da står det lenger fra knappen.
2. **Merket og skjermlesere:**
   - **Anbefalt:** legg merket til i `aria-describedby` på feltet (`utkast-merke utkast-hjelp`), så skjermleserbrukere hører at utkastet bygger på forrige analyse når de går til feltet. Et skjult merke leses ikke.
   - **Alternativ:** merket bare som synlig tekst.
3. **Demomodus:**
   - **Anbefalt:** ingen egen sjekk av modus nå. Epic 3 bestemmer hvordan lagrede svar setter `basert_paa_forrige_analyse` og tester at merket aldri vises.
   - **Alternativ:** vise merket bare når `modus === "vanlig"` allerede nå. Det gir kode uten test før Epic 3.

**Utenfor:** alt i «Never».

## Verification

**Commands:**
- `uv run --offline --locked --no-sync pytest` og `pytest --nf`: alt grønt uten nøkkel og nett.
- `uv run --offline --locked --no-sync ruff check` og `ruff format --check`, samt `git diff --check`.
- `git diff --quiet 01429a2 -- pyproject.toml uv.lock _bmad-output/planning-artifacts`.

**Manual checks:** ingen ekte KI-kall.

**Godkjenning (2026-12-12):** beslutningspunkt 1–3 godkjent som anbefalt.

**Faktisk arbeidsrekkefølge (steg 3):**
1. Merket: `index.html`, `tekster.js`, `app.css` (`.draft-tag`; statusfeltet uten `margin-right: auto`), `render/utkast.js` (`tegnMerke`) og `main.js`.
2. API-test av skjemavalget.
3. `test_ny_analyse.py`.
4. Dokumentasjonen.

`state.js` er uendret. Teksten i merket settes bare når merket vises, så feltets beskrivelse (`aria-describedby`) ikke tar med et skjult merke.

Alle nye tester besto ved første kjøring. To midlertidige feil i koden ble derfor innført for å kontrollere at testene fanger feil: merket ble alltid skjult, og merket ble alltid vist. Begge ble fanget av 5 og 6 av de 6 nettlesertestene, og koden ble gjenopprettet.

**Gjennomgang (steg 4, 2026-12-12):** tre agenter som bare kunne lese. Ingen funn med høy alvorlighet, og R1–R9 er rettet etter godkjenning:
- **R1:** S3-testen måler fokus og rulleposisjon (±2 px) ved 1280×600, for både redigert og uredigert utkast.
- **R2:** merket står ved radens venstrekant, og knappen ved høyrekanten.
- **R3:** ny tilstandstest. Et utkast i svaret på `med_utkast: false` overskriver ikke utkastet.
- **R4:** feil og deretter vellykket ny analyse gir merke og «oppdatert».
- **R5:** merket er skjult mens den første nye analysen pågår.
- **R6:** alle krav er nye.
- **R7:** varselteksten for feiltypen sjekkes.
- **R8:** README-formuleringen om feil er presisert.
- **R9:** formuleringene om `hidden` og `aria-describedby` og om Code Map er rettet.

**Mutasjonskontroll:** uten vernet `sendt.med_utkast &&` feilet R3-testen, og uten `margin-right: auto` feilet stiltesten. Koden ble gjenopprettet (`cmp`).

**Utenfor 2.3:**
- README-linjen om vanlig modus er oppdatert etter godkjenning. Anthropic-integrasjonen er testet med falsk klient, men ikke verifisert med ekte API-kall.
- Et kontraktstridig `soknadsutkast` (ikke tekst) fra serveren er ført i `deferred-work.md` og `issues.md`.
- Pausen i skjermleserbeskrivelsen og en test av skrifttypen er godtatt uten endring.
