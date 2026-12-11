---
title: 'Story 1.3 – Innliming, lengdekontroll og bekreftelse'
type: 'feature'
created: '2026-12-11'
status: 'done'
review_loop_iteration: 0
baseline_commit: 'e9b756949b78a9c4267292ae05790fd963ba8460'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-1-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Seksjon 1 fra Story 1.2 er umerket og har ingen lengdekontroll eller personvernbekreftelse. Teksten kan sendes uten at brukeren har lest informasjonen, og selv om den er for kort eller for lang (FR-1–3, FR-22).

**Approach:** Lengdekontroll etter AD-14, i Python (autoritativ, 422 før porten) og speilet i `web/js/tegn.js`, med felles testvektorer. Seksjon 1 bygges etter UX-tilstand S0 og S0a, med designtokens, tegnteller, personvernboks og bekreftelse. Alt kobles inn i den eneste inngangen `startAnalyse()` fra 1.2.

## Boundaries & Constraints

**Always:**
- Følg AD-14, AD-2 (`autocomplete="off"`), AD-6, AD-10, AD-18, UX-DR1–8, 29, 31, 33 og 35, og EXPERIENCE.md ordrett. Tekster bare i `tekster.js`, og tekst settes med `textContent` eller `value`.
- Trimmingssettet er eksplisitt. Innebygde `strip()` og `trim()` brukes ikke til lengdekontroll.
- Grensene kommer fra `GET /api/status` og er foreløpige.
- Ingen eksterne ressurser, ingen inline stil eller skript. Bare falsk nøkkel og mock-port i tester.
- Ved motstrid gjelder planleggingsdokumentene.

**Ask First:**
- Ny avhengighet.
- Avvik fra spine-en, EXPERIENCE.md eller DESIGN.md.
- Endring av API-kontrakten i AD-20.

**Never:**
- Kildekontroll (1.4), tabeller og statusmerker (1.5), varselboks og «Prøv igjen» (1.7), sikkerhetsmellomvare og CSP (1.8), demovisning (Epic 3).
- Bekreftelse lagret utover minnet (AD-2), eller omtalt som «samtykke».
- Lengdekontroll mens brukeren skriver: telleren oppdateres løpende, men kontrollen gjøres bare ved «Analyser».
- Commit eller push uten godkjenning.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Grenser CV | 299 / 300 tegn etter trimming | 299 avvises, 300 godtas | 422 `for_kort`, `felt:"cv"`, `grense:300`, `lengde:299` |
| Grenser annonse | 199 / 200 tegn | 199 avvises, 200 godtas | 422 `for_kort`, `felt:"annonse"`, `grense:200` |
| Maks | 15 000 / 15 001 tegn i et felt | 15 001 avvises | 422 `for_lang`, `grense:15000`, `lengde:15001` |
| Begge feil | CV for kort og annonse for lang | Begge meldes i én respons, CV først | 422 med to elementer |
| Tomt felt eller bare trimmingstegn | `""`, `" \t 　"` | Lengde 0 | 422 `for_kort` |
| Tegn utenfor BMP | `"😀"` × n | Teller kodepunkter, ikke UTF-16 | — |
| Ingen kall ved lengdefeil | Ugyldig lengde | Porten kalles ikke, og frontend gjør ingen `fetch` | 422 / S0a |
| Uten bekreftelse | Tekst i begge felt, ingen avkrysning | «Analyser» er deaktivert med hjelpetekst, og ingen forespørsel sendes | — |
| Bekreftelse fjernet | Etter en analyse | Knappen deaktiveres, og resultatene står | — |
| Enter i tekstfelt | Fokus i feltet | Linjeskift, ingen analyse | — |

</frozen-after-approval>

## Code Map

- `web/js/state.js:56` -- `startAnalyse()` er eneste inngang til et kall. Bekreftelse og lengdekontroll legges inn her. `settFelt` finnes. `feil` har formen `{omrade, feil[]}` (AD-18), og S0a bruker `omrade:"seksjon1"` med elementer etter AD-10.
- `web/js/main.js`, `web/js/tekster.js`, `web/index.html` -- minimal seksjon 1 fra 1.2. Utvides etter `mockups/key-start.html`.
- `web/js/api.js` -- `hentStatus()` gir `grenser`. Endres ikke, utover at grensene brukes.
- `app/core/inputkontroll.py` -- har bare konstanter. Får trimmingssett og kontroll.
- `app/core/pipeline.py:84` -- `kjor_analyse`: inputkontrollen kobles inn foran `port.analyser` (AD-4).
- `app/core/feil.py`, `app/api/feilbehandler.py` -- `KIFeil` har ett element. 422 kan ha to.
- `tests/browser/test_vertikal_skive.py` -- må krysse av for bekreftelsen, og forventer nå trimmet tekst i `analysert_input`.
- DESIGN.md frontmatter (farger, typografi, avstander, radier, komponenter) og `mockups/key-start.html` -- kilden til tokens og oppbygging.
- UX-DR3: appnavnet i toppteksten er «AI CV-assistent».

## Tasks & Acceptance

**Execution:**
- [x] `tests/mockdata/tegnvektorer.json` -- vektorer `{navn, tekst, lengde}`: hvert tegn i trimmingssettet foran og bak, innebygde mellomrom som teller, tegn utenfor BMP, kombinerende tegn (NFC telles ikke om) og grensetilfeller 299/300, 199/200 og 15 000/15 001 (genereres med en fast oppskrift i fila, ikke med tekst på mange MB).
- [x] `tests/unit/test_inputkontroll.py`, `tests/api/test_analyse.py` -- tester først. Grenseverdier, begge feil samtidig, tom tekst og bare mellomrom, vektorene og 422 uten kall til porten og uten brukertekst i svaret.
- [x] `app/core/inputkontroll.py` -- `TRIMMINGSSETT` (AD-14, som `frozenset` av kodepunkter), `trim(tekst)`, `lengde(tekst)` og `kontroller(cv, annonse) -> list[KIFeil]` med CV-feltet først.
- [x] `app/core/feil.py` -- `Inputfeil(Exception)` med `feil: list[KIFeil]` (ikke en underklasse, AD-1). Unntaksteksten er bare typene.
- [x] `app/core/pipeline.py` -- `kjor_analyse` kaller `kontroller` og kaster `Inputfeil` før porten.
- [x] `app/api/feilbehandler.py` -- `Inputfeil` gir 422 med alle elementene.
- [x] `web/js/tegn.js` -- `TRIMMINGSSETT` (eksportert liste med kodepunkter), `trim`, `lengde` (`Array.from`) og `kontroller(cv, annonse, grenser)` med samme elementer som Python.
- [x] `web/js/state.js` -- `settBekreftet(bool)`.
  - `startAnalyse()` returnerer `null` uten kall når noe pågår, når bekreftelsen mangler, når et felt er tomt eller når lengdekontrollen gir feil. Lengdefeil legges i `feil` (S0a).
  - Forespørselen inneholder de **trimmede** tekstene (AD-6: `analysert_input` er teksten som ble sendt, og sammenlignes trimmet).
  - `settFelt(navn)` fjerner feltets egne feil.
  - Hjelpefunksjonen `kanAnalysere(tilstand)` brukes til knappen.
- [x] `web/css/tokens.css`, `web/css/app.css`, `web/index.html` -- alle tokens fra DESIGN.md som CSS-variabler (UX-DR1), lastet med `<link>`.
  - Topptekst (UX-DR3), seksjonskort med nummer (UX-DR2), felt side om side med `<label>` og tegnteller (`aria-describedby`, rød over maks), personvernboks med avkrysning, hjelpetekst og knapp (primær eller deaktivert), feiltilstand (`aria-invalid`, rød kant, melding under) og synlig fokus.
  - Under 1024 px legges feltene under hverandre (UX-DR35).
- [x] `web/js/tekster.js`, `web/js/main.js`, `web/js/render/seksjon1.js` -- de faste tekstene ordrett, med funksjoner for teller og feilmeldinger og tall formatert med mellomrom («15 000»).
  - Seksjon 1 tegnes fra tilstanden: teller, knappetekst («Analyser» / «Analyser på nytt»), hjelpetekst, feltfeil og personvernboks (bare i vanlig modus).
  - Fokus går til det første feltet med feil.
- [x] `tests/browser/test_seksjon1.py` -- S0 (tekster, tellere «0 / 15 000 tegn», boksen ikke krysset av, knappen deaktivert med hjelpetekst), avkrysning av og på, og S0a (begge feil, fokus, `aria-invalid`, meldingen forsvinner ved endring, ingen kall). Testen kontrollerer også at bekreftelsen fjernet etter en analyse lar resultatene stå, at Enter gir linjeskift, og at siden ikke laster eksterne ressurser.
- [x] `tests/browser/test_tegn.py` -- vektorene gjennom `tegn.js` gir samme lengde og avgjørelse som Python, og trimmingssettene er like.
- [x] `tests/browser/test_vertikal_skive.py` -- kryss av for bekreftelsen og forvent trimmet tekst.
- [x] `README.md` -- statuslinjen oppdateres (lengdekontroll og bekreftelse er implementert).

**Acceptance Criteria:**
- Gitt vanlig modus og første besøk, når siden lastes, så vises S0 etter EXPERIENCE.md, med designtokens som CSS-variabler og uten eksterne ressurser.
- Gitt personvernboksen, så er teksten ordrett, avkrysningen heter «Jeg har lest informasjonen», og «samtykke» står ingen steder i `web/`.
- Gitt verdiene i matrisen, når de sendes via grensesnittet eller direkte til API-et, så får de samme avgjørelse og de samme tallene, og ingen port kalles.
- Gitt `tegnvektorer.json`, når den kjøres mot Python og `tegn.js`, så er lengdene og avgjørelsene like, og settene er like.

## Design Notes

- **Trimmet tekst sendes** (tolkning av AD-6 og AD-14): `analysert_input` er «nøyaktig den teksten som ble sendt», og den sammenlignes med «feltene, trimmet etter AD-14». Frontend sender derfor de trimmede tekstene. Backend er uavhengig av frontend (presisering fra Syvert 2026-12-11): den trimmer selv med det samme settet, kontrollerer lengden på den trimmede teksten og sender bare trimmet tekst til porten og pipelinen.
- **`Inputfeil`** arver direkte fra `Exception` (presisering 2026-12-11). Den har ikke noe eget klassehierarki.
- **Personvernbekreftelsen** er ikke et juridisk samtykke etter GDPR. Den omtales aldri slik og lagres bare i minnet (AD-2).
- **To feil i ett svar:** AD-10 tillater to elementer bare ved lengdefeil. `KIFeil` beholder ett element, og `Inputfeil` samler lengdefeilene. Det er to separate klasser, ikke et hierarki.
- **Epic-konteksten** brukes med samme dokumenterte avvik som i 1.2. Ingen planleggingsfiler er endret siden.
- **CRLF (R13):** `textarea.value` normaliserer linjeskift til LF. Grensesnittet teller og sender derfor LF, mens et direkte API-kall med CRLF teller hver CRLF som to kodepunkter. Avgjørelsen er alltid riktig for teksten som faktisk sendes. AD-14 er ikke endret. Vektoren `crlf-inne-teller-to` låser oppførselen.
- **Avkrysning under kall (R13):** bekreftelsen kan endres mens en analyse pågår. Teksten er da allerede sendt, og knappen er deaktivert etterpå. Ingen låsing (spesifikasjonen krever det ikke).
- **Uten port (R14, midlertidig til Story 1.6):** `uv run cv-assistent` i vanlig modus har ennå ingen port, og ruten svarer 500 `intern_feil` før lengdekontrollen. Med port (tester og utviklingsserver) gir samme input 422.
- **Bekreftelse og feltverdier ved oppstart (R4, R8):** feltverdier som allerede står i DOM ved oppstart, leses inn i tilstanden. Bekreftelsen gjenopprettes aldri: den første tegningen setter avkrysningen til tilstandens `false`. Ingenting leses fra lagring (AD-2).
- **Ugyldige feildata (R7):** `api.js` godtar bare en feilliste i AD-10-form (ett element, eller to lengdefeil med felt i rekkefølgen CV, annonse og heltall). Alt annet blir `server_utilgjengelig`, samme vei som andre ukjente svar. `seksjon1.js` viser i tillegg bare gyldige lengdefeil.

### Gjennomgang (steg 4, 2026-12-11)

Tre agenter som bare kunne lese (Blind Hunter, Edge Case Hunter, Verification Gap) gikk gjennom den komplette diffen (22 filer). Ingen funn av typen `intent_gap` eller `bad_spec`, og ingen feil i avgjørelsene. Rettet etter godkjenning:

- R1 `Inputfeil` validerer høyst to feil, ett gyldig felt per feil, rekkefølgen CV–annonse og heltall ≥ 0.
- R2 422 hentes fra `HTTP_STATUS`.
- R3 Nettlesertestene kontrollerer både null HTTP-forespørsler til `/api/analyse` og null portkall ved ugyldig input, og nøyaktig ett kall etter retting.
- R4 Test av ny innlasting.
- R5 Grensene 301, 201 og 14 999, NUL og CRLF i vektorene, separate felt i JS-sammenligningen, og 200, 300 og 15 000 godkjent via grensesnittet.
- R6 Hjelpeteksten knyttes til knappen bare når den vises, og personvernteksten beskriver avkrysningen.
- R7 Feilformen valideres.
- R8 Feltverdier leses inn ved oppstart.
- R9 Varseltegnet leses ikke opp.
- R10 Statiske tester for tokens mot DESIGN.md, «samtykke» i `web/` og innebygd `trim` i `tegn.js`.
- R11 Topptekst, plassholder, beskrivelser, eksakt knappenavn, klikk på deaktivert knapp og oppsettet under 1024 px.
- R12 Avstanden mellom feltene er 16 px, og kicker-linjehøyden er fjernet.
- R13 og R14 er dokumentert over.

Utsatt: se `deferred-work.md` (Story 1.8, 1.6/1.8, 5.2). Ellers til 1.5 (fokus på kravanalysen), 1.7 (synlige tjenestefeil og feil i seksjon 4) og Epic 3 (forklaring og låste felt i demomodus).

## Verification

**Commands:**
- `uv run --offline --locked --no-sync pytest` -- forventet: alt grønt, exit 0
- `uv run --offline --locked --no-sync ruff check` og `ruff format --check` -- forventet: exit 0
