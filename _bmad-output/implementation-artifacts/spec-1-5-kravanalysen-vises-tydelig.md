---
title: 'Story 1.5 – Kravanalysen vises tydelig'
type: 'feature'
created: '2026-12-11'
status: 'done'
review_loop_iteration: 0
baseline_commit: 'f59a1b46810943676a7c3a97582ecf88823e63c9'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-1-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Seksjon 2 viser i dag en minimal liste (fra Story 1.4). Det finnes ingen tabeller, gruppering, statusforklaring eller tomtilstander. Det er heller ingen lasteindikator, statuslinje eller fokushåndtering når en analyse pågår eller er ferdig (FR-4, FR-5, FR-7, NFR-22).

**Approach:** Bygg seksjon 2 etter `mockups/key-resultater.html` og UX-DR9–12, 28, 30 og 31. Den skal ha en fast statusforklaring, to ekte tabeller gruppert etter `kravtype` i svarets rekkefølge, statusmerker med ikon og tekst, sitat i «» og kursiv eller «–», advarselen fra 1.4 og tomtilstanden S2a. Lasteindikator og statuslinje (S1), med rulling og fokus etter første analyse, kommer i seksjon 1. Den gjenbruker `state.js`, `tekster.js`, CSS-tokenene og testserveren.

## Boundaries & Constraints

**Always:**
- Tekstene står ordrett som i EXPERIENCE.md, med det godkjente avviket i statusforklaringen for «Dekket» (Design Notes). Alle faste tekster ligger i `tekster.js`.
- Tekst fra KI-svaret settes bare med `textContent` (AD-18). `innerHTML` brukes ikke.
- Hvert krav har nøyaktig ett statusmerke (FR-5), og kravene vises i svarets rekkefølge innenfor gruppen.
- Visningen har ingen poengsum, opptelling, prosent, sortering eller filtrering.
- Den ubekreftede kildehenvisningen vises aldri (FR-6). Den finnes ikke i tilstanden.
- Kravtabellene har ekte `<table>`, `<caption>` eller overskrift, `<th scope="col">` og kolonnebredder 34/16/resten.
- `aria-live="polite"` på statuslinjen. Fokus og rulling følger UX-DR30.
- Bare designtokens fra `tokens.css`. Ingen nye avhengigheter.

**Ask First:**
- Andre avvik fra EXPERIENCE.md, DESIGN.md eller AD-18 og AD-20.
- Endringer i planleggingsdokumentene.

**Never:**
- Seksjon 3 og 4, søknadsutkastet og knappen for nytt utkast (Epic 2).
- Varselboks og «Prøv igjen» (1.7). Demomodus og metadatalinje (Epic 3). Ekte KI-kall (1.6).
- Commit eller push uten godkjenning.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Vanlig resultat | Mocksvar med skal-krav og ønskede krav | Statusforklaring og to tabeller i svarets rekkefølge, ett merke per rad, sitat i «» og kursiv, ellers «–» | — |
| Nedgradert krav | `kildehenvisning_ubekreftet=true` | «? Ikke oppgitt» og ⚠-advarselen i kildekolonnen | — |
| Tom gruppe | Ingen `onsket_kvalifikasjon` | «Stillingsannonsen har ingen ønskede kvalifikasjoner.» i stedet for tabellen, og tilsvarende for skal-krav | — |
| Ingen krav | `krav: []` | Statusforklaringen og S2a-teksten «Fant ingen annonsekrav …» i stedet for tabellene (presisert etter gjennomgangen, godkjent av Syvert) | — |
| Analyse pågår | `pagaende="analyse"` | Ringen og statuslinjen med lasteteksten, knappen viser «Analyserer …» og er låst, feltene er skrivebeskyttet, og tidligere resultater står | Et nytt kall startes ikke |
| Første analyse ferdig | `analyse` var `null` | Statuslinjen sier «Analysen er ferdig.», siden ruller til «2 Kravanalyse», og den får fokus | — |
| Senere analyse | `analyse` fantes | «Analysen er oppdatert. Søknadsutkastet ditt er beholdt.» når et utkast finnes i tilstanden, ellers «Analysen er ferdig.». Fokus og rulling står | — |
| Feil under analyse | `analyseFeilet` | Statuslinjen tømmes, ringen skjules, og tidligere resultater står (varselboksen kommer i 1.7) | — |
| Engelsk annonse | Mocksvar med engelske krav og norske CV-sitater | Samme visning, med sitatene ordrett | — |

</frozen-after-approval>

## Code Map

- `web/js/render/kravanalyse.js` -- den minimale listen fra 1.4 erstattes av statusforklaring, tabeller og tomtilstander.
- `web/js/render/seksjon1.js`, `web/js/main.js` -- knappetekst, låsing, ring og statuslinje, og fokus og rulling etter første analyse.
- `web/js/state.js` -- `analyseFullfort` vet om analysen var den første (`analyse === null` før). Statuslinjens tekst avledes av tilstanden og lagres ikke.
- `web/js/tekster.js` -- statusforklaringen, overskriftene, kolonnene, tomtekstene, lastetekstene og statuslinjen.
- `web/index.html`, `web/css/app.css` -- seksjon 2 med tabeller, merker, spinner og statuslinje (DESIGN.md: `status-badge-*`, `requirement-table`, `spinner`, `status-line`, `status-legend`).
- `tests/browser/test_vertikal_skive.py`, `tests/browser/test_kildevisning.py` -- lokatorene fra 1.4 (`#krav-liste`, `.krav-*`) må oppdateres til tabellene.
- `tests/mockdata/` -- ny `fiktiv_annonse_engelsk.txt` og `analysesvar_engelsk.json` (fiktive, med sitater ordrett fra `fiktiv_cv.txt`).

## Tasks & Acceptance

**Execution:**
- [x] `tests/browser/test_kravanalyse.py` -- tester først:
  - S2: tabellene, overskriftene og kolonnene, rekkefølgen, ett merke per rad, «» og kursiv, «–», og ingen tall, prosent eller sortering.
  - S2a: tom gruppe og ingen krav.
  - S1: ringen, statuslinjen, «Analyserer …», låste felt og ingen ny analyse mens kallet pågår. Mock-porten holdes tilbake med en hendelse fra testen.
  - Fokus og rulling etter første analyse, og ingen endring ved den neste.
  - Statuslinjen ved første og senere analyse.
  - Engelsk mocksvar.
  - Tastaturflyt: Tab gjennom felt, avkrysning og knapp, og Enter eller mellomrom starter analysen.
  - Statusforklaringen står ordrett.
- [x] `tests/mockkilde.py` -- en valgfri `vent: threading.Event` som `analyser` venter på (for å teste S1). Ingen ny avhengighet.
- [x] `web/js/tekster.js`, `web/js/render/kravanalyse.js`, `web/index.html` -- statusforklaringen og to tabeller med `textContent`, og tomtilstandene.
- [x] `web/js/state.js`, `web/js/render/seksjon1.js`, `web/js/main.js` -- S1, statuslinjen, og fokus og rulling (`scrollIntoView` og `focus()` på `#kravanalyse-overskrift` bare etter første analyse).
- [x] `web/css/app.css` -- merker, tabell, spinner og statuslinje fra DESIGN.md-tokenene. Merketeksten brytes ikke.
- [x] Oppdatere testene fra 1.2 og 1.4 til tabellene, uten å svekke dem.
- [x] `README.md` -- statuslinjen oppdateres.

**Acceptance Criteria:**
- Gitt et vellykket analyseresultat, når det vises, så vises statusforklaringen og tabellene «Skal-krav» og «Ønskede kvalifikasjoner» med kolonneoverskrifter, kravene i svarets rekkefølge og ett merke med ikon og tekst per krav. Sitatet står i «» og kursiv, ellers «–». Det finnes ingen poengsum, opptelling, prosent, sortering eller filtrering.
- Gitt en tom gruppe eller `krav: []`, så vises de faste tomtekstene (S2a).
- Gitt en analyse som pågår, så vises ringen og statuslinjen (`aria-live="polite"`). Knappen og feltene er låst, tidligere resultater står, og en ny analyse kan ikke startes.
- Gitt første vellykkede analyse, så ruller siden til «2 Kravanalyse», som får fokus, og statuslinjen sier «Analysen er ferdig.». Ved en senere analyse står rulleposisjonen og fokuset.
- Gitt en vellykket analyse, så står tekstene i feltene uendret og kan endres (FR-1).
- Gitt et engelsk mocksvar, så vises det på samme måte med sitatene ordrett.

## Design Notes

- **Statusforklaringen for «Dekket» (beslutning fra Syvert, 2026-12-11):** teksten er «✓ Dekket – KI-en vurderer kravet som oppfylt, og kildehenvisningen er bekreftet i CV-teksten.». Dette er et bevisst avvik fra EXPERIENCE.md («✓ Dekket – CV-teksten dokumenterer kravet»). Den nye teksten skiller mellom KI-ens vurdering og den tekniske kildekontrollen, som bare bekrefter at sitatet står i CV-teksten (spec 1.4). EXPERIENCE.md endres ikke nå. «Ikke oppgitt» og «Mangler» står ordrett.
- **Ingen oversettelse (FR-7):** engelske kravtekster og sitater vises slik de står i svaret.
- **Utenfor rekkevidde:** seksjon 3 og 4, knappen for nytt utkast og selve utkastet finnes ikke ennå (Epic 2). AC-ene om at «begge AI-knappene» og «utkastet» er låst, og at «seksjon 3 og 4 vises som vanlig», gjelder elementene som finnes. De utvides når Epic 2 legger til resten.
- **Statuslinjen etter en senere analyse** bruker UX-teksten om at utkastet er beholdt når et utkast finnes i tilstanden. Det følger EXPERIENCE.md, selv om utkastet ikke vises før Epic 2.
- **Statusmeldingen** avledes i `state.js` (`statusmelding(t)`) av tilstanden i AD-18. Det trengs ingen ny nøkkel. Meldingen er `null` mens et kall pågår, før første analyse, ved feil og når feltene er endret etter siste analyse. Den er «oppdatert» bare når et eksisterende utkast ble beholdt (`basert_paa_forrige_analyse`).
- **Gjennomgang i steg 4:** tre agenter som bare kunne lese, fant ingen AC-brudd. R1–R8 er rettet:
  - R1: fokus ved feil uten feltfeil. Feltfeil har forrang, og fokus som brukeren selv har flyttet, overstyres ikke.
  - R2: «beholdt» skilles fra et nytt utkast.
  - R3: statusmeldingen ligger i `state.js` og tømmes når feltene endres eller personvernbekreftelsen fjernes.
  - R4: mock-portens frist er 5 s og gir en tydelig feil, og fixturen frigjør ventingen.
  - R5: både HTTP-forespørsler og kall til porten telles.
  - R6: `animation: none` ved redusert bevegelse.
  - R7: advarselen står i halvfet.
  - R8: smårettinger i testene og `role="list"`.
  Punktumet i «Dekket» beholdes. De rent visuelle punktene er utsatt til 5.2 (`deferred-work.md`).
- **Epic-konteksten** brukes med samme dokumenterte avvik som tidligere.

## Verification

**Commands:**
- `uv run --offline --locked --no-sync pytest` og `pytest --nf` -- forventet: alt grønt, exit 0
- `uv run --offline --locked --no-sync ruff check` og `ruff format --check` -- forventet: exit 0
