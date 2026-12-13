---
title: 'Story 3.5 – Visning av lagrede svar'
type: 'feature'
created: '2026-12-13'
status: 'done'
review_loop_iteration: 0
baseline_commit: '9fdb873a779310f34c752c811c9901e6372a912d'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-3-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** «Vis analyse» er aktiv i demomodus, men gjør ingenting. Lagrede svar fra `GET /api/demo/{id}` (Story 3.4) vises derfor ikke, og M1, M2 og demofeilmeldingene fra EXPERIENCE.md mangler.

**Approach:** «Vis analyse» henter svaret via `api.js`, validerer det og erstatter seksjon 2–4 gjennom én handling i `state.js`, med de eksisterende visningskomponentene. Metadatalinjen, de deaktiverte KI-handlingene med forklaring, dialogen fra Story 2.5 og demofeilmeldingene i seksjon 1 kommer i tillegg. Akseptansekriteriene i `epics.md` for Story 3.5 gjelder ordrett.

## Boundaries & Constraints

**Always:**
- **Ingen KI-kall i demomodus (FR-16):** bare `/api/status`, `/api/demo` og `/api/demo/T{n}` kalles, og ingen brukertekst sendes. Ingen lasteindikator og ingen KI-ventetekst.
- **Erstatning først etter gyldig svar:** `analyse`, `utkast` og `demo.vist` byttes bare etter et vellykket og validert svar. Ved feil, også etter «Erstatt», er resultatene og et redigert utkast uendret.
- **To lag mot utdaterte svar (punkt 6):**
  - Første lag: «Vis analyse» og listen er låst mens svaret hentes (`demo.henter`).
  - Andre lag: svaret tas bare inn når `modus === "demo"`, `demo.henter === id` og `demo.valgt === id`. Ellers forkastes det stille.
  - Gjentatte klikk gir aldri mer enn én forespørsel samtidig.
- **Validering (punkt 5):** `hentLagret` krever formen til `Analyseresultat`, med `soknadsutkast` som tekst som ikke er blank. I `metadata` kreves:
  - `kilde === "lagret"` og `testkombinasjon` lik id-en som ble bedt om
  - `kjoring` som heltall ≥ 1
  - `modell`, `promptversjon` og `dato` som tekst som ikke er blank, med `dato` på formen `ÅÅÅÅ-MM-DD`
  Er noe av dette feil eller mangler, gir det `intern_feil`. Metadatalinjen viser aldri `undefined` eller `null`.
- **Utkastet (AD-18):** et lagret svar erstatter utkastet med `generert_tekst === tekst` og `basert_paa_forrige_analyse = false`. `analysert_input` forblir `null` i demomodus.
- **Tekster:** alle faste tekster står i `tekster.js` og settes med `textContent` eller `value`. Tekstene er ordrett fra EXPERIENCE.md, også metadatalinjen.
- **State:** `state.js` er det eneste stedet tilstanden endres.

**Ask First:**
- endringer i backend, `data/` eller planleggingsdokumentene
- nye avhengigheter
- en ny tekst som ikke står i EXPERIENCE.md
- endringer i oppførselen i vanlig modus

**Never:**
- ekte KI-kall eller ekte nøkkel
- en konstruert fixture presentert som et KI-svar
- påstand i README eller logg om at FR-15 er oppfylt (det skjer først i Epic 4)
- automatisk nytt forsøk
- ny henting av demolisten (åpent punkt til Epic 5)
- endringer i teksten fra 3.3 for når demolisten feiler

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| M1 | T1 er valgt og tilgjengelig, klikk på «Vis analyse» | Seksjon 2–4 byttes, med metadatalinjen øverst i seksjon 2. Siden ruller og fokus går til «2 Kravanalyse». Statuslinjen er tom. «Analyser på nytt» og «Generer» er deaktivert med forklaring, merket vises ikke, og redigering og kopiering virker. | – |
| M2, uredigert | T1 vises, T2 er valgt | T2 vises med en gang, uten dialog | – |
| M2, redigert, «Behold» | Utkastet er redigert, T2 er valgt, klikk på «Vis analyse» | Dialogen vises. Etter «Behold» er T1 valgt igjen, feltene viser T1, og resultatene og utkastet er uendret. Det gjøres ingen forespørsel. | – |
| M2, redigert, «Erstatt» | Som over, «Erstatt» | T2 vises etter et gyldig svar | Feiler hentingen, er T1-resultatene og det redigerte utkastet uendret |
| Mangler | 404 `lagret_svar_mangler` | «**Det finnes ikke noe gyldig lagret svar for T{n}.** …», uten knapp | Fjernes ved nytt valg eller vellykket visning |
| Ugyldig | 500 `lagret_svar_ugyldig` | «**Det lagrede svaret for T{n} kan ikke vises** …» med «Lukk» | Som over, og «Lukk» |
| Ingen kontakt | Nettverksfeil eller tidsavbrudd | Andre setning for `server_utilgjengelig`, med «Lukk» | Resultatene beholdes |
| Uventet form | `intern_feil`, ugyldig form eller metadata | Andre setning for `intern_feil`, med «Lukk» | Resultatene beholdes |
| Dobbeltklikk | To klikk raskt etter hverandre | Én forespørsel | – |
| Utdatert svar | Svaret kommer når tilstanden ikke lenger stemmer | Svaret forkastes, og ingenting endres | – |

</frozen-after-approval>

## Code Map

- `web/js/state.js` -- har `demo: { liste, valgt, vist }`, `velgTestkombinasjon` og `kanViseAnalyse`. Nytt: `demo.henter`, `startVisLagret`, `lagretVist`, `lagretFeilet`, `forkastValg` (Behold) og demofeil med `omrade: "demo"`.
- `web/js/api.js` -- `kall()` gir `{ok, data|feil}` med `tidsavbrudd` og `server_utilgjengelig`. `harAnalyseform`, `harForslagsform` og `erTekst` brukes på nytt. Nytt: `hentLagret(id)` og `harLagretform`.
- `web/js/main.js` -- dialogen (`kjorUtkast`, `lukkDialog`, `dialogApner` og `koblDialog`) gjenbrukes, med en egen handling for «Erstatt». Lytteren for «Vis analyse» mangler. Fokus og rulling skjer som i `kjorAnalyse` (første analyse).
- `web/js/render/varsel.js` -- `varselType` og `meldingstekst`. Har allerede område `demoliste`. Nytt: området `demo`, med tekster per type og «Lukk» bare der EXPERIENCE.md har det.
- `web/js/render/kravanalyse.js` -- tegner seksjon 2. Nytt: metadatalinjen (`metadata-line`) når `modus === "demo"`.
- `web/js/render/utkast.js` -- `tegnGenerering` og `tegnMerke`. Nytt: forklaringen ved «Generer» i demomodus, og merket aldri i demo.
- `web/js/render/demoliste.js` -- radioknappene er låst mens `demo.henter` er satt. `seksjon1.js` er uendret; «Vis analyse» låses gjennom `kanViseAnalyse`.
- `web/js/tekster.js` -- demofeiltekstene og formatet for metadatalinjen.
- `web/index.html` -- `#metadata` i seksjon 2 og `#generer-demo-hjelp` i seksjon 4.
- `tests/browser/conftest.py` -- `demodatamappe`, `demoserver`, `demoside` og `blokkerte`, som er nettverksvakten.
- `tests/demodata.py` -- `lag_datamappe(..., demofiler, mangler)`. Variant for T2 i `tmp_path`, med hasher beregnet på nytt.
- `tests/mockdata/demofiler/T1.json` -- konstruert fixture fra 3.4. Leses bare.

## Tasks & Acceptance

**Execution:**
- [x] `web/js/state.js` -- handlingene og vaktene over, og kommentarer om utvidelsene av AD-18 -- én kilde til endringer
- [x] `web/js/api.js` -- `hentLagret(id)` med valideringen i punkt 5 -- bare gyldige data når state
- [x] `web/js/main.js` -- «Vis analyse», dialogen for M2, «Lukk» for demofeil og fokus -- kobling
- [x] `web/js/render/*.js`, `web/js/tekster.js` og `web/index.html` -- metadatalinjen, forklaringen ved «Generer», demofeilene og låsing -- UX
- [x] `tests/browser/test_vis_lagret.py` (ny) -- hele matrisen, banneret i M1 og M2, ingen merke, redigering og kopiering, nettverksvakt, én forespørsel ved dobbeltklikk, utdatert svar, metadata som mangler og ugyldig, feil etter «Erstatt» -- AC
- [x] `tests/unit/test_tegn.py` eller tilsvarende -- tekstene er ordrett fra EXPERIENCE.md -- sporbarhet
- [x] `README.md`, `deferred-work.md` og `issues.md` -- «Vis analyse» er bare testet med konstruerte fixtures, FR-15 er åpent til Epic 4, og punktene for 3.5 lukkes -- dokumentasjon

**Acceptance Criteria:**
- Gitt en vellykket visning, når nettverkstrafikken undersøkes, så er det bare demorutene som er kalt, med én forespørsel per klikk.
- Gitt M1 eller M2, når siden vises, så er demobanneret synlig og merket «Basert på forrige analyse» ikke vist.

## Design Notes

**Godkjente avvik og utvidelser av AD-18:**
1. `demo.henter: null | "T1"–"T6"` er en utvidelse av `demo` (punkt 1). `pagaende` gjelder fortsatt bare KI-handlinger.
2. `feil.omrade` får verdien `"demo"` i tillegg til `"demoliste"` fra 3.3.
3. Statuslinjen er tom i M1 (punkt 2). Det er et avvik fra «som S2», fordi ingen analyse er kjørt. Fokus og rulling følger S2 etter hver vellykket visning.
4. Feiltyper som EXPERIENCE.md ikke har en demotekst for, bruker den andre setningen fra AD-10, med «Lukk» (punkt 3).
5. Når et lagret svar vises, nullstiller `lagretVist` også `sist_fullfort` og `siste_analyse_feilet`. Ingen KI-handling er fullført, så statuslinjene i seksjon 1 og 4 er tomme i M1 (punkt 3 over).
6. Fokus etter «Behold» i M2 går til den valgte radioknappen, fordi «Vis analyse» da er deaktivert og ikke kan få fokus (UX-DR19).
7. Feiler hentingen etter «Erstatt», står valget og feltene i seksjon 1 på den nye kombinasjonen, mens seksjon 2–4 og metadatalinjen fortsatt gjelder den som vises. Det er samme tilstand som i M2 ellers, og «Vis analyse» er aktiv for et nytt forsøk (P1, steg 4).
8. Grenen i `gjelderHenting` der `henter === id`, men valget eller modusen er endret, kan ikke nås fra grensesnittet i 3.5: valget er låst, og modusen byttes ikke. Den er et forsvar til Story 3.6 (modusbytte). Låsen frigis da uten melding.
9. Vanlig modus er uendret. Den generelle `apneDialog` gir samme oppførsel som i 2.5: etter «Behold» er «Generer» aktiv og får fokus, og testene for 2.5 består uendret. «Lukk» i seksjon 1 var aldri skjult før, og settes nå uttrykkelig til synlig fordi boksen deles med demofeilene.

Valideringen og vakten mot utdaterte svar gjør at en feil aldri river ned det som vises. Rekkefølgen er: lås, hent, valider og kontroller tilstanden, og bare da erstatt.

## Verification

**Commands:**
- `uv run --offline --locked --no-sync pytest -q` og `--nf` -- forventet: alt bestått, unntatt de to kjente som hoppes over
- `ruff check .`, `ruff format --check .`, `node --check` på `web/js/**` og `git diff --check` -- forventet: rene
- `git diff --quiet 9fdb873 -- pyproject.toml uv.lock data app _bmad-output/planning-artifacts` -- forventet: uendret
- mutasjoner: låsen, tilstandsvakten, valideringen av metadata, erstatning før svaret er validert, og dialogen ved redigert utkast -- forventet: alle fanget

## Arbeidsnotater (steg 3, 2026-12-13)

Beslutningspunkt 1–10 er godkjent som anbefalt, sammen med Syverts tillegg til punkt 5, 6 og 10.

**Frontend**
- **`state.js`:**
  - `demo.henter` og `feil.omrade: "demo"` (med `id`).
  - `startVisLagret` setter låsen. `lagretVist` og `lagretFeilet` sjekker tilstanden (`gjelderHenting`). `forkastValg` brukes av «Behold».
  - `velgTestkombinasjon`, `redigerUtkast` og `kanViseAnalyse` respekterer låsen.
  - Et nytt valg eller en vellykket visning fjerner demofeilen.
- **`api.js`:** `hentLagret(id)` med `harLagretform`. Den sjekker formen til `Analyseresultat`, et utkast som ikke er blankt, `antall_nedgradert` ≥ 0, `kilde`, `testkombinasjon`, `kjoring` ≥ 1, `modell`, `promptversjon` og `dato` (`ÅÅÅÅ-MM-DD`). Er noe galt, gir det `intern_feil`.
- **`main.js`:**
  - Dialogen er gjort generell (`apneDialog` med `{erstatt, behold}`), og 2.5 bruker den uendret.
  - `visAnalyse` og `visLagretNa`. Ved suksess rulles siden og fokus går til «2 Kravanalyse». Ved feil går fokus til varselboksen.
  - Etter «Behold» i M2 går fokus til den valgte radioknappen, fordi «Vis analyse» da er deaktivert.
- **`render/`:**
  - Metadatalinjen (`#metadata`) vises bare for `kilde: "lagret"` i demomodus.
  - `#generer-demo-hjelp`, merket vises aldri i demo, og utkastet er låst mens svaret hentes.
  - Radioknappene er låst mens svaret hentes.
  - `varsel.js` har området `demo`, der «mangler» er uten knapp og de andre har «Lukk».
- **`tekster.js`:** `lagretUgyldig` og `metadataLagret`, ordrett fra EXPERIENCE.md.

**Tester**
- **`tests/browser/test_vis_lagret.py`, 34 tester:** dekker alle radene i matrisen. I tillegg:
  - banneret i M1 og M2, deaktiverte knapper med forklaring, redigering og kopiering (stubbet utklippstavle)
  - 15 varianter av uventet form og metadata, uten `undefined`, `null` eller `NaN` på siden
  - feil etter «Erstatt» (500 og avbrutt), tidsavbrudd, én forespørsel ved gjentatte klikk, låsen mens svaret hentes, og at utdaterte svar forkastes
- **`tests/demodata.py`:** `skriv_konstruert_variant` lager en T-variant av `T1.json` i `tmp_path`, med hasher beregnet på nytt. Den er konstruert og sjekkes ikke inn.
- **`tests/unit/test_demotekster.py`:** de forventede tekstene står ordrett i EXPERIENCE.md, som bare leses.
- **`tests/browser/test_demoliste.py`:** testen fra 3.3 om at klikket ikke gjorde noe, er oppdatert. Klikket henter nå svaret og viser «kan ikke vises» for den tomme plassholderen.
- **AD-17-vakten (`tests/unit/test_prosjektstruktur.py`):** et smalt unntak for den nøyaktige setningen «Lagret svar, ikke fasit.» i `tekster.js`, som må stå ordrett. Alle andre forekomster av ordet «fasit» i `app/` og `web/` feiler fortsatt.

**Kontroller**
- 1262 bestått og 2 hoppet over, også med `--nf`.
- Ruff check og format, `node --check` på 12 JS-filer og `git diff --check` er rene.
- `pyproject.toml`, `uv.lock`, `data/`, `app/` og planleggingsdokumentene er uendret.
- **Mutasjoner, alle fanget:** L1 (lås), L2 (låst liste), V1 (sjekk av tilstand), M1–M3 (metadata), E1 (uvalidert svar), E2 (feil tømmer utkastet), D1 (ingen dialog), D2 («Behold» setter ikke tilbake), U1 (merke i demo) og F1 («Lukk» ved mangler). `web/` er gjenopprettet og kontrollert med `diff -r`.

## Arbeidsnotater (steg 4, 2026-12-13)

Tre gjennomgangsagenter som bare kunne lese (Blind Hunter, Edge Case Hunter og Verification Gap), ga ingen høye funn og ingen funn av typen intent_gap eller bad_spec. Syvert godkjente P1–P9 med tillegg.

- **P1:** feiler hentingen etter «Erstatt», viser metadatalinjen fortsatt T1. Resultatene og det redigerte utkastet er uendret. Valget og feltene står på T2, og «Vis analyse» er aktiv for et nytt forsøk. Dette er testet og dokumentert (Design Notes, punkt 7).
- **P2:** metadatalinjen og forklaringen ved «Generer» er skjult i vanlig modus etter en analyse og et nytt utkast.
- **P3:** kopistatusen nullstilles når et nytt lagret svar vises. Testen holder klokken stille.
- **P4:** utkastet er skrivebeskyttet mens svaret hentes, og `redigerUtkast` avvises da.
- **P5:**
  - `dato` må være en faktisk kalenderdato.
  - `kjoring` må være 1–3, som i `Demofil`.
  - `antall_nedgradert` må være et heltall ≥ 0.
  - 13 nye varianter er lagt til.
- **P6:** `sjekk_ingen_ki` sjekker at alle forespørsler er GET uten kropp, bare til demorutene, og at mock-porten på serveren ikke er kalt (`kilde.kall == []`). `demoserver` sjekker det samme når testen avsluttes.
- **P7:**
  - Den holdte forespørselen ventes på, ikke en fast ventetid.
  - Tidsavbrudd sjekker fokus, «Lukk» og at det ikke gjøres KI-kall. «Mangler» sjekker fokus.
  - Rullingen sjekker at overskriften står øverst.
  - Dialogteksten sjekkes ordrett i M2.
- **P8:** de forventede tekstene ligger i `tests/demotekster.py`. Enhetstesten bruker en fast sti til EXPERIENCE.md, finner riktig tabellrad og importerer ikke Playwright. `skriv_konstruert_variant` gir `ValueError` for ukjent id.
- **P9:** README (M2 og demofeilene), Design Notes punkt 5–9, Code Map, kommentarene i `varsel.js` og i unntaket for AD-17, og `deferred-work.md` med bare de reelt utsatte punktene.

**Kontroller**
- 1277 bestått og 2 hoppet over, også med `--nf`.
- Ruff check og format, `node --check` på 12 JS-filer og `git diff --check` er rene. `app/`, `data/`, avhengighetene og planleggingsdokumentene er uendret.
- **Mutasjoner, alle fanget:**
  - P2a (metadata i vanlig modus), P2b (forklaringen alltid synlig), P3 (kopistatus), P4a og P4b (redigering under henting), P5a (kalenderdato), P5b (kjøring > 3), P5c (`antall_nedgradert`) og P7 (rulling).
  - De 12 fra steg 3 er kjørt på nytt. M2-dato ble tilpasset den nye `erDato` og er også fanget.
  - Rullemutasjonen overlevde først, fordi mønsteret traff `scrollIntoView` i `kjorAnalyse`. Mønsteret ble gjort entydig, og mutasjonen er nå fanget.
- `web/` er gjenopprettet etter hver mutasjon og sammenlignet med sikkerhetskopien (`diff -r`) før den endelige testkjøringen.

## Suggested Review Order

**Flyten: lås → hent → valider → kontroller tilstanden → erstatt**

- «Vis analyse» med dialog først når utkastet er redigert (M2).
  [`main.js:346`](../../web/js/main.js#L346)

- Én henting. Fokus og rulling ved suksess, fokus på varselboksen ved feil.
  [`main.js:325`](../../web/js/main.js#L325)

- Låsen, eneste inngang til en henting.
  [`state.js:432`](../../web/js/state.js#L432)

- Andre beskyttelse mot utdaterte svar.
  [`state.js:447`](../../web/js/state.js#L447)

- Erstatning bare etter et gyldig svar (AD-18).
  [`state.js:455`](../../web/js/state.js#L455)

- Validering av svaret og alle metadatafeltene (punkt 5, P5).
  [`api.js:219`](../../web/js/api.js#L219)

**Visning**

- Metadatalinjen, bare for lagrede svar i demomodus.
  [`kravanalyse.js:88`](../../web/js/render/kravanalyse.js#L88)

- Feilmeldinger i demomodus og knappene for dem.
  [`varsel.js:32`](../../web/js/render/varsel.js#L32)

- «Behold» setter valget tilbake, og fokus går til radioknappen.
  [`main.js:297`](../../web/js/main.js#L297)

**Tester**

- M1 uten KI-kall (nettverket og mock-porten).
  [`test_vis_lagret.py:138`](../../tests/browser/test_vis_lagret.py#L138)

- Feil etter «Erstatt»: alt beholdes, og metadatalinjen viser T1 (P1).
  [`test_vis_lagret.py:319`](../../tests/browser/test_vis_lagret.py#L319)

- Uventet form og metadata vises aldri.
  [`test_vis_lagret.py:444`](../../tests/browser/test_vis_lagret.py#L444)

- Én forespørsel ved gjentatte klikk, og utdaterte svar forkastes.
  [`test_vis_lagret.py:493`](../../tests/browser/test_vis_lagret.py#L493)

- Smalt unntak i AD-17-vakten for «Lagret svar, ikke fasit.».
  [`test_prosjektstruktur.py:81`](../../tests/unit/test_prosjektstruktur.py#L81)

## Status

Story 3.5 er ferdig som teknisk grunnlag. **FR-15 er ikke oppfylt ennå:** visningen er bare testet med konstruerte testfixtures. Kravet er først oppfylt når Epic 4 har laget og kontrollert ekte lagrede svar. Ny henting av demolisten står åpen til Epic 5.
