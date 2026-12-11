---
title: 'Story 1.4 – Kildekontroll: bare bekreftede sitater vises som dekket'
type: 'feature'
created: '2026-12-11'
status: 'done'
review_loop_iteration: 0
baseline_commit: 'f1bf01bacbe17521a2cbf404c48e0416fc64bb8f'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-1-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Trinn 3 i `behandle_rasvar` mangler. Et krav med status `dekket` vises i dag med KI-ens sitat uten kontroll. Et oppdiktet sitat ser derfor bekreftet ut (FR-6 er ikke oppfylt).

**Approach:** Lag `app/core/kildekontroll.py` etter AD-8, med fast normalisering og eksakt delstrengtreff, og koble den inn som trinn 3. Ubekreftede `dekket`-krav nedgraderes og telles. Den ubekreftede teksten finnes bare i råsvaret, som aldri endres (AD-9). Funksjonen er offentlig, slik at evalueringen kan bruke den samme (SM-2). Seksjon 2 viser nedgraderingen minimalt med «Ikke oppgitt» og den faste ⚠-advarselen.

## Boundaries & Constraints

**Always:**
- **Normalisering etter AD-8, i denne rekkefølgen:**
  1. Unicode NFC.
  2. Sammenhengende tegn fra mellomromssettet {U+0020, U+0009, U+000A, U+000D, U+00A0, U+202F} slås sammen til ett U+0020.
  3. Mellomrom i start og slutt fjernes.
- **Treff:** andre tegn (også U+FEFF) er vanlige tegn. Treffet må være en eksakt delstreng, der store og små bokstaver og tegnsetting teller.
- **Krav med status `dekket`:**
  - Bekreftet sitat: status og den opprinnelige `kildehenvisning` (KI-ens tekst, ikke den normaliserte) beholdes, og `kildehenvisning_ubekreftet=false`.
  - Sitat som mangler, er tomt, er tomt etter normalisering eller ikke gir treff: `status="ikke_oppgitt"`, `kildehenvisning=null`, `kildehenvisning_ubekreftet=true`, og `antall_nedgradert` øker med 1.
- **Andre statuser:** `ikke_oppgitt` og `mangler` får alltid `kildehenvisning=null`, `ubekreftet=false`, og telles ikke.
- **Råsvaret** (`Rasvar`) endres aldri (AD-9), og den ubekreftede teksten finnes aldri i API-svaret.
- **CV-teksten:** kontrollen bruker den trimmede CV-teksten som `kjor_analyse` sendte til porten.
- **Tekster** settes bare med `textContent`, og alle faste tekster ligger i `tekster.js`.

**Ask First:**
- Avvik fra AD-8, AD-4 eller kontrakten i AD-20.
- Ny avhengighet.

**Never:**
- Tabell, statusmerker, gruppering og statusforklaring i seksjon 2 (Story 1.5).
- `/api/soknadsutkast` (Story 2.x).
- Demovisning (Epic 3) og evalueringskode (Epic 4).
- Fuzzy-treff, oversettelse av sitater (FR-7) eller fjerning av U+FEFF.
- Ekte KI-kall, commit eller push uten godkjenning.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Eksakt sitat | `dekket`, sitatet finnes i CV-teksten | `dekket`, opprinnelig sitat, `ubekreftet=false` | — |
| Mellomrom og NFC | Sitatet skiller seg bare i U+0020, tab, LF, CR, U+00A0, U+202F, i antall mellomrom eller i NFC-/NFD-form | Treff | — |
| Ingen treff | Forskjell i store og små bokstaver, tegnsetting, ordlyd eller språk, U+FEFF eller U+2009 inne i teksten | `ikke_oppgitt`, `null`, `ubekreftet=true`, +1 | — |
| Mangler eller tomt | `null`, `""`, `"  \n"` | Som ingen treff | — |
| Andre statuser med sitat | `ikke_oppgitt` eller `mangler` med tekst | `kildehenvisning=null`, `ubekreftet=false`, telles ikke | — |
| Flere nedgraderinger | 2 av 3 `dekket` er ubekreftet | `antall_nedgradert=2` | — |
| Lekkasje | Ubekreftet sitat med kjenningsstreng | Strengen finnes i `Rasvar.rasvar_tekst`, aldri i API-svaret | — |

</frozen-after-approval>

## Code Map

- `app/core/pipeline.py` -- `behandle_rasvar`: trinn 3 kobles inn mellom trinn 2 og 4. `antall_nedgradert` er i dag fast satt til 0.
- `app/core/kontrakt.py` -- `ValidertKrav` og `Analyseresultat` (`antall_nedgradert ≥ 0`). Ingen endring.
- `app/core/modeller.py` -- `Annonsekrav.kildehenvisning: str | None`, høyst 1 000 tegn. Ingen endring.
- `web/js/render/kravanalyse.js` -- viser i dag bare `krav.tekst` i en liste.
- `web/js/tekster.js` -- de faste tekstene fra EXPERIENCE.md.
- `tests/mockkilde.py` -- `MockKilde(rasvar=…)` og `lag_rasvar`. Sitatene i mockdataene finnes ordrett i `fiktiv_cv.txt`, så eksisterende tester beholder `antall_nedgradert=0`.

## Tasks & Acceptance

**Execution:**
- [x] `tests/unit/test_kildekontroll.py` -- tester først, parametrisert etter matrisen: hvert tegn i mellomromssettet, NFD mot NFC, tegn utenfor settet (U+FEFF, U+2009, U+0085, U+3000), store og små bokstaver, tegnsetting, tomme sitater og sitater med bare mellomrom. En test bekrefter at CV-teksten med bare mellomrom aldri gir treff.
- [x] `app/core/kildekontroll.py`:
  - `MELLOMROMSSETT` (en `frozenset` med kodepunkter) og `normaliser(tekst) -> str`.
  - `er_bekreftet(kildehenvisning: str | None, cv: str) -> bool`. Den er offentlig og brukes også av evalueringen.
  - `kontroller_krav(krav, cv) -> tuple[list[ValidertKrav], int]`. CV-teksten normaliseres én gang per kall.
- [x] `app/core/pipeline.py` -- trinn 3 kalles i `behandle_rasvar`, og trinn 4 bruker kravene og antallet derfra. Docstringen oppdateres, og merknaden om at trinn 3 ikke er implementert, fjernes.
- [x] `tests/unit/test_pipeline.py` -- et råsvar med tre `dekket`-krav, der to er ubekreftet, gir `antall_nedgradert=2` og riktige felt. Råsvaret er uendret etterpå, og sitatet finnes bare i `rasvar_tekst`.
- [x] `tests/api/test_analyse.py` -- en mock-port med et ubekreftet sitat som inneholder en kjenningsstreng. Svaret er 200 med det nedgraderte kravet, og strengen står ikke i svarteksten.
- [x] `web/js/tekster.js`, `web/js/render/kravanalyse.js` -- hvert krav vises som tekst og status. For `kildehenvisning_ubekreftet` vises «Ikke oppgitt» og advarselen ordrett fra EXPERIENCE.md, og bekreftede sitater vises som tekst. Visningen er minimal, og strukturen kommer i 1.5.
- [x] `tests/browser/test_kildevisning.py` (eget navn: `test_kildekontroll.py` finnes i `unit/`, og pytest godtar ikke to testmoduler med samme navn) -- mock-porten gir et ubekreftet sitat. Testen sjekker at det nedgraderte kravet viser «Ikke oppgitt» og ⚠-advarselen, og at den ugyldige teksten ikke finnes på siden.
- [x] `README.md` -- statuslinjen sier at kildekontrollen er implementert.

**Acceptance Criteria:**
- Gitt et `dekket`-krav der sitatet bare skiller seg i mellomromssettet eller i NFC-form, når kildekontrollen kjøres, så blir kravet stående som dekket med KI-ens sitat.
- Gitt et sitat som skiller seg i store og små bokstaver, tegnsetting, ordlyd eller språk, eller har U+FEFF inne i teksten, så gir det ikke treff.
- Gitt et `dekket`-krav uten treff eller med tomt sitat, så blir status `ikke_oppgitt` med `null`, `ubekreftet=true` og +1 i `antall_nedgradert`, og den ubekreftede teksten finnes bare i råsvaret.
- Gitt `ikke_oppgitt` eller `mangler`, så er `kildehenvisning` alltid `null`.
- Gitt at analysen vises i nettleseren, så viser et nedgradert krav «Ikke oppgitt» og ⚠-advarselen, og den ugyldige teksten vises aldri.

## Design Notes

- **Sitatet slik det ble bekreftet:** et bekreftet sitat sendes videre slik KI-en skrev det, ikke i normalisert form. Normaliseringen brukes bare til sammenligningen (AD-8: «viser KI-ens kildehenvisning slik den ble bekreftet»).
- **Tomt etter normalisering** regnes som manglende. Ellers ville en tom delstreng alltid gitt treff.
- **Gjenbruk:** `er_bekreftet` er funksjonen som evalueringen (SM-2) og `/api/soknadsutkast` (AD-14) skal bruke senere.
- **Epic-konteksten** brukes med det samme dokumenterte avviket som i 1.2 og 1.3.
- **Presiseringer fra Syvert (2026-12-11):**
  - Bare det eksakte mellomromssettet i AD-8 brukes. Trimmingssettet i AD-14 eller generell normalisering av mellomrom (`str.split`, `\s`) brukes ikke.
  - Et bekreftet sitat viser bare at teksten står i CV-teksten. Det beviser ikke faglig relevans eller at CV-en er sann, og det skal ikke framstilles slik i kode, tekster eller dokumentasjon.
  - Visningen i seksjon 2 forblir minimal.
- **Hva kildekontrollen bekrefter:** at sitatet finnes i CV-teksten etter normaliseringen i AD-8. Den bekrefter ikke at kompetansen er sann eller faglig relevant. Den gjelder bare `kildehenvisning` i kravanalysen og sier ingenting om forbedringsforslag eller søknadsutkast. KI-en kan gjenta oppdiktet tekst der, og den teksten kontrolleres ikke.
- **Kjente begrensninger ved delstrengregelen (AD-8 er uendret, beslutning 2026-12-11):**
  - Det finnes ingen minstelengde og ingen krav om hele ord. Svært korte sitater («Power», «Pyth») gir derfor treff.
  - NFC av hele CV-teksten kan slå sammen tegn på tvers av sitatgrensen. Sitatet «Kafe» gir da ikke treff i en NFD-CV med «Kafé». Feilen går i trygg retning: kravet nedgraderes.
  - Begge begrensningene låses av tester og vurderes på nytt med faktiske data fra evalueringen i Epic 4.
- **Story 2.x (`/api/soknadsutkast`):** `kontroller_krav` tar `Annonsekrav`. Når kravene fra klienten kontrolleres på nytt, må et allerede nedgradert krav (`ikke_oppgitt`, `kildehenvisning_ubekreftet=true`) beholde merket. Bare `dekket` skal kontrolleres på nytt.
- **Story 1.5:** statusforklaringen i EXPERIENCE.md («✓ Dekket – CV-teksten dokumenterer kravet») skal vurderes mot presiseringen om at sitatkontroll ikke beviser relevans eller sannhet. Planleggingsdokumentene endres ikke i 1.4.

### Gjennomgang (steg 4, 2026-12-11)

Tre agenter som bare kunne lese, gikk gjennom den komplette diffen (11 filer). Ingen funn med høy eller middels alvorlighet. AD-8, nedgraderingen, telleren, AD-9, rekkefølgen, lekkasjevernet og den felles treffregelen er bekreftet. Rettet etter godkjenning:

- R1: kommentaren i `kravanalyse.js` gjelder bare `kildehenvisning`.
- R2: utdaterte kommentarer i `test_pipeline.py` og `modeller.py` er rettet.
- R3: nye grensetilfeller er testet: NFD mot NFC, hele CV-en, sitat lengre enn CV-en, U+FEFF i endene, deling av sammensatte tegn og korte sitater.
- R4: test av at mellomrom i endene fjernes.
- R5: test av at kildekontrollen bruker den trimmede CV-teksten.
- R6: et bekreftet sitat går videre uendret, og `ikke_oppgitt` og `mangler` med tekst blir `null` uten lekkasje via API-et.
- R7: AST-test mot en annen variant av treffregelen i `app/` og `eval/`. Den ser bare etter treffregelens navn og forbyr ikke annen Unicode-normalisering.
- R8: dokumentasjonen over.

Avvist etter kontroll: den delte mock-porten (fixturen `testserver` lages på nytt for hver test), at mengdesammenligningen er skjør (begge er `frozenset[int]`), og at `KJENNING` finnes i mockdataene (den gjør ikke det).

## Verification

**Commands:**
- `uv run --offline --locked --no-sync pytest` og `pytest --nf` -- forventet: alt grønt, exit 0
- `uv run --offline --locked --no-sync ruff check` og `ruff format --check` -- forventet: exit 0
