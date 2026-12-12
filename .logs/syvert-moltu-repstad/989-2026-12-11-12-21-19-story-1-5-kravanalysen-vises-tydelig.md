# Story 1.5 – Kravanalysen vises tydelig

## 2026-12-11 kl. 12:21 — Syvert Moltu Repstad

### Oppgave
Fullføre steg 5 for Story 1.4 (commit og push) og deretter bygge Story 1.5 med bmad-build. Seksjon 2 skal vise kravanalysen i to tabeller gruppert etter kravtype, med statusmerker, bekreftede sitater, tomtilstander, lastetilstand, fokus og rulling. Statusforklaringen for «Dekket» skal ikke love mer enn kildekontrollen bekrefter.

### Plan
- Spesifikasjon: [spec-1-5-kravanalysen-vises-tydelig.md](../../_bmad-output/implementation-artifacts/spec-1-5-kravanalysen-vises-tydelig.md), godkjent med Syverts tekst for «Dekket».
- Tester og implementering i `kravanalyse.js`, `seksjon1.js`, `main.js`, `tekster.js`, `index.html` og `app.css`, og en ventemekanisme i mock-porten.
- Steg 4: gjennomgang med tre agenter som bare kan lese.

### Resultat
- **Push av Story 1.4:** `100143b` (story) og `f59a1b4` (logg) er pushet til `origin/main` (`f1bf01b..f59a1b4`). HEAD, `origin/main` og GitHub pekte alle på `f59a1b46810943676a7c3a97582ecf88823e63c9`, og arbeidstreet var rent.
- **Avvik fra EXPERIENCE.md (godkjent av Syvert):** statusforklaringen for «Dekket» er «KI-en vurderer kravet som oppfylt, og kildehenvisningen er bekreftet i CV-teksten.» i stedet for «CV-teksten dokumenterer kravet». Teksten skiller KI-ens vurdering fra den tekniske kildekontrollen. EXPERIENCE.md er ikke endret.
- **Implementert:**
  - statusforklaringen og to tabeller («Skal-krav», «Ønskede kvalifikasjoner») med `th scope="col"` og kolonnebredder 34/16/resten
  - kravene i svarets rekkefølge innenfor hver kravtype, uten oversettelse
  - ett merke per krav, sitat i «» og kursiv, ellers «–», og ⚠-advarselen fra Story 1.4
  - tomtilstanden S2a, for en tom gruppe og for svar uten krav
  - lastetilstanden S1: ring, statuslinje med `aria-live="polite"`, knappen viser «Analyserer …», og feltene er låst
  - etter første analyse ruller siden til seksjon 2 og overskriften får fokus; etter senere analyser står fokus og rulleposisjon
- **Mock-porten:** fått en valgfri `vent` (`threading.Event`, venter i høyst 10 s) for å teste lastetilstanden. Ingen ny avhengighet.
- **Nye mockdata:** en fiktiv engelsk annonse og et engelsk svar der kravtypene blandes og sitatene står ordrett fra `fiktiv_cv.txt`.
- **Tester:** ny `tests/browser/test_kravanalyse.py` med 8 tester. Testene fra Story 1.2–1.4 bruker nå tabellene, med de samme kontrollene som før. Resultat: 410 bestått.
- **Testfeil under implementeringen:**
  1. `test_fokus_og_rulling…`: påstanden om at overskriften lå under 50 px fra toppen av vinduet feilet (60 px). Årsak: siden kan ikke rulle forbi bunnen, så overskriften havner ikke helt øverst. Retting: testen sjekker nå at overskriften ligger synlig i vinduet.
  2. Samme test: knappen hadde ikke fokus etter en senere analyse. Årsak: knappen deaktiveres under kallet, og Chromium flytter da fokus til `body`. Dette var en **reell feil i appen** (brudd på UX-DR30). Retting i `main.js`: elementet som hadde fokus, får det tilbake når en senere analyse er ferdig, men bare hvis fokuset har falt til `body`.
  3. Samme test: rulleposisjonen var 339 i stedet for 0. Årsak: testen kalte `knapp.focus()` etter `scrollTo(0, 0)`, og det ruller knappen inn i vinduet. Feilen lå i testen. Retting: testen registrerer posisjonen etter at knappen har fått fokus, og sjekker at den ikke endrer seg under analysen.
- **Steg 4 (gjennomgang med tre agenter som bare kunne lese):** ingen AC-brudd. Agentene fant ingen svekkede tester, ingen bruk av `innerHTML`, og et ubekreftet sitat kan ikke vises. R1–R8 ble godkjent av Syvert og rettet:
  - **R1:** fokuset gikk tapt ved feil uten feltfeil. Nå gis det tilbake, men feltfeil har forrang, og fokus som brukeren selv har flyttet, overstyres ikke.
  - **R2:** statuslinjen sa «utkastet er beholdt» også når utkastet var nytt. Nå skilles et beholdt utkast fra et nytt.
  - **R3:** statusmeldingen lå i `main.js`, i strid med AD-18, og kunne bli stående etter at feltene var endret. Nå avledes den i `state.js` (`statusmelding`) uten noen ny nøkkel i tilstanden.
  - **R4:** mock-porten har en frist på 5 s med en tydelig feil, og fixturen frigjør ventingen ved teardown.
  - **R5:** testen teller nå både HTTP-forespørsler og kall til porten, og prøver også med et ekte klikk og Enter.
  - **R6:** `animation: none` ved redusert bevegelse, med en test.
  - **R7:** advarselen står i halvfet.
  - **R8:** `h3` avgrenses til seksjon 2, rulleposisjonen sammenlignes med toleranse, og det er lagt til en test for tom statuslinje ved lengdefeil og `role="list"`.
- **Beslutninger fra Syvert:** punktumet i «Dekket» beholdes. Statusforklaringen vises også i S2a, og det er presisert i spesifikasjonen.
- **Utsatt til Story 5.2:** dempede farger på overskriftene og «–», og innvendig luft i statusmerkene (`deferred-work.md`).
- **Tester:** 413 bestått.
- **Status:** spesifikasjonen og Story 1.5 står som `in-progress` til steg 5.

## 2026-12-12 kl. 16:10 — Syvert Moltu Repstad

### Oppgave
Fullføre de to gjenstående presiseringene fra Syvert. Deretter steg 5 for Story 1.5, med commit og push, og så steg 1–2 for Story 1.6.

### Plan
- Rette `statusmelding` og `issues.md`, kjøre sluttkontrollene, lage to commits og pushe.

### Resultat
- **R3 utvidet:** `statusmelding` gir `null` når personvernbekreftelsen er fjernet i vanlig modus. Ny test: `test_fjernet_bekreftelse_tommer_statuslinjen`. Den kontrollerer at statuslinjen tømmes, at knappen blir deaktivert og at resultatene står.
- **`issues.md`:** det samlede punktet fra Story 1.3 er åpnet igjen. Bare fokusdelen (1.5) er løst. Tjenestefeil og seksjon 4 (1.7) og demomodus (Epic 3) står fortsatt åpne.
- **Sluttkontroller:** 414 bestått med både `pytest` og `--nf`. Ruff fant ingen feil, og formateringen er i orden. `git diff --check` fant ingenting. Avhengighetene og planleggingsdokumentene er uendret.
- **Steg 5 (godkjent):** spesifikasjonen og Story 1.5 står som `done`, og `epic-1` er fortsatt `in-progress`. Story-commiten har meldingen «Story 1.5: kravanalysen vises tydelig». Pushen føres i neste sesjonslogg.

### Åpne punkter
- Se punktene over (EXPERIENCE.md, Story 5.2 og statuslinjen i Epic 2).

### Åpne punkter
- Seksjon 3 og 4, knappen for nytt utkast og låsing av utkastet under kall kommer i Epic 2. AC-ene i 1.5 gjelder foreløpig bare elementene som finnes.
- Avviket i statusforklaringen for «Dekket» bør tas inn i EXPERIENCE.md når planleggingsdokumentene oppdateres.
- Visuelle finjusteringer i seksjon 2 (dempede farger og innvendig luft i statusmerkene) er utsatt til Story 5.2.
- Når Epic 2 lager nye utkast, må statuslinjen få egne meldinger. `statusmelding` dekker i dag bare analysen.
