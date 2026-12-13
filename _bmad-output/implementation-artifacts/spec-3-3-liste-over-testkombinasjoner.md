---
title: 'Story 3.3 – Liste over testkombinasjoner'
type: 'feature'
created: '2026-12-13'
status: 'done'
review_loop_iteration: 0
baseline_commit: '65b053f4c0815cae60f54d4819c5e7d23d7906c9'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-3-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** I M0 (3.2) står seksjon 1 med låste, tomme felt og en «Vis analyse» som alltid er deaktivert. Ingrid kan ikke velge T1–T6 eller se de fiktive tekstene.

Kartlagt i koden (baseline `65b053f`):

| Del | Finnes | Mangler |
| --- | --- | --- |
| Data | `data/testdata/` (T1–T6, godkjent i 3.1). `data/lagrede-svar/` har bare `.gitkeep`. | – |
| Backend | `app/demo/__init__.py` (tom). Feiltypene `lagret_svar_*` og `intern_feil` (`app/core/feil.py`). `lag_app(konfig, kilde)` og `app.state` | `GET /api/demo`, modellene `Testkombinasjon` og `Demoliste` i `kontrakt.py`, innlesing i `app/demo/`, og en datamappe som kan settes inn i tester |
| Tilstand | `demo: { liste: [], valgt: null, vist: null }`, og feltene settes fra tilstanden i demomodus (3.2) | Handlingene for listen og valget, og regelen for når «Vis analyse» er aktiv |
| Grensesnitt | M0 med forklaring, låste felt og knapper. Tokenene `test-option` og `test-option-selected` (DESIGN.md) | Radiogruppe 3 × 2, «Ikke tilgjengelig» og meldingen om at det ikke finnes noe gyldig lagret svar |

**Approach:** `GET /api/demo` leser `testkombinasjoner.json` og tekstfilene i `data/testdata/` og avgjør `tilgjengelig` ut fra `data/lagrede-svar/`. Frontend henter listen bare i demomodus. Et valg fyller bare de låste feltene gjennom `state.js`. Innlasting, integritetskontroll og visning av lagrede svar hører til 3.4 og 3.5.

## Boundaries & Constraints

**Always:**
- **AD-17:**
  - `id`, `tittel`, `beskrivelse` og `sprakscenario` kommer bare fra `testkombinasjoner.json`. `cv` og `annonse` er hele innholdet i `cv_fil` og `annonse_fil`, lest strengt som UTF-8, med merkelinjen.
  - `tekster.js` har ingen tekst om testkombinasjonene. `app/demo` leser bare `data/testdata/` og `data/lagrede-svar/`, aldri `data/fasit/`.
- **AD-20:** `Testkombinasjon` og `Demoliste` er strenge Pydantic-modeller som forbyr ekstra felt, og brukes som `response_model`. Filstier, filnavn og hasher sendes aldri til nettleseren.
- **Filnavn:** `cv_fil` og `annonse_fil` må være rene filnavn i `data/testdata/`. Stier med `/`, `\` eller `..` avvises. En feil i dataene gir 500 `intern_feil` uten detaljer.
- **Demorutene:** er tilgjengelige i begge moduser og har ingen referanse til porten (AD-5).
- **Listen:**
  - Den er en radiogruppe med native radioknapper, `name="testkombinasjon"`, i et rutenett på 3 × 2.
  - Hvert alternativ har den fete tittelen «T{n} – {tittel}» og beskrivelsen under.
  - Ingen er valgt ved oppstart.
  - Valg med klikk, mellomrom eller piltast fyller **bare** feltene (FR-14). Seksjon 2–4, `analyse`, `utkast` og `demo.vist` endres ikke.
- **«Vis analyse»** er aktiv bare når en tilgjengelig testkombinasjon er valgt og ikke allerede vises.
- **Utilgjengelig kombinasjon:**
  - Alternativet viser «Ikke tilgjengelig» under beskrivelsen.
  - Er den valgt, står denne meldingen synlig i seksjon 1 og er knyttet til «Vis analyse» med `aria-describedby`: «**Det finnes ikke noe gyldig lagret svar for T{n}.** Evalueringen ga ikke et gyldig og fullstendig svar for denne testkombinasjonen. Se resultattabellen i repoet.» (EXPERIENCE.md, ordrett).
- `state.js` er fortsatt eneste sted tilstanden endres. Tekst settes bare med `textContent` eller `createElement`.
- I tester brukes bare ingen nøkkel eller en falsk nøkkel, `_env_file=None` og en eksplisitt innsatt mock-port. Ingen ekte KI-kall.

**Ask First:** endringer i API-kontrakten utover `Testkombinasjon` og `Demoliste`, tekster som avviker fra EXPERIENCE.md, endringer i `data/`, og nye felt i AD-18-formen.

**Never:**
- `GET /api/demo/{id}`, `vis_lagret`, hashkontroll og tolking av `mangler.json` (3.4).
- Visning av lagrede svar, metadatalinjen og dialogen (3.5).
- Endringer i testdataene, planleggingsdokumentene eller avhengighetene.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Listen hentes | `GET /api/demo`, uansett modus | 200 med T1–T6 i rekkefølge og nøyaktig de sju feltene. `cv` og `annonse` er lik filinnholdet. | – |
| Demofil finnes | `lagrede-svar/T1.json` finnes | T1 har `tilgjengelig: true`, de andre `false` | – |
| Ingen demofiler | Som i repoet nå | Alle har `tilgjengelig: false` | – |
| Ødelagte data | JSON mangler eller er ugyldig, en sti med `..` eller `/`, eller ugyldig UTF-8 | 500 `intern_feil` uten filsti i svaret | Frontend viser feilmeldingen, og listen vises ikke |
| Valg | Klikk, mellomrom eller piltast i M0 | Feltene får CV-tekst og annonsetekst. Seksjon 2–4 er uendret, og «Vis analyse» er aktiv hvis kombinasjonen er tilgjengelig. | – |
| Valg av en utilgjengelig kombinasjon | `tilgjengelig: false` | Feltene fylles, «Vis analyse» er deaktivert, og meldingen står i seksjon 1 | – |
| Vanlig modus | Status gir `vanlig` | Listen hentes ikke og vises ikke | – |

</frozen-after-approval>

## Code Map

- `app/core/kontrakt.py:42` -- `Testkombinasjon` og `Demoliste` (`extra="forbid"`) ved siden av `Status`.
- `app/demo/liste.py` (ny) -- `les_demoliste(datamappe: Path) -> Demoliste`, med `DATA_MAPPE = PROSJEKTROT / "data"`. Leser JSON-fila og tekstfilene strengt, kontrollerer filnavnene, og setter `tilgjengelig = (datamappe / "lagrede-svar" / f"{id}.json").is_file()`. Avvik gir `Demodatafeil`.
- `app/api/main.py:23` `lag_app` -- ny parameter `datamappe: Path = DATA_MAPPE`, lagret i `app.state.datamappe`.
- `app/api/ruter.py` -- `GET /api/demo` med `response_model=Demoliste`. `Demodatafeil` gir `feilsvar("intern_feil")`. Ingen referanse til porten.
- `web/js/api.js:195` -- `hentDemoliste()` med formkontroll (sju felt med riktige typer, ellers `server_utilgjengelig`).
- `web/js/state.js` -- `settDemoliste(liste)`, `velgTestkombinasjon(id)` (setter `felter` og `demo.valgt`, endrer ingenting annet) og `kanViseAnalyse(t)`.
- `web/js/render/demoliste.js` (ny) -- bygger radiogruppen fra `demo.liste` og markerer valget.
- `web/js/render/seksjon1.js:80` -- «Vis analyse» styres av `kanViseAnalyse`. Meldingen om utilgjengelig kombinasjon vises og knyttes til knappen.
- `web/js/main.js:381` `start` -- henter listen etter status når modus er demo. Feil vises i den eksisterende varselboksen uten «Prøv igjen».
- `web/js/tekster.js` -- `ikkeTilgjengelig`, `ingenLagretSvar(id)` (uthevet del og resten). Ingen titler eller beskrivelser.
- `web/index.html` og `web/css/app.css` -- `<fieldset>` med listen mellom forklaringen og feltene, og stilene `test-option` og `test-option-selected`.
- `tests/browser/conftest.py:115` -- `demoserver` får en valgfri datamappe (fixture `demodatamappe`, som en testmodul kan overstyre; kopien av `data/testdata/` med plassholderfiler i `lagrede-svar/` lages av `tests/demodata.py`).
- `tests/api/test_demo.py` og `tests/browser/test_demoliste.py` (nye).
- `tests/unit/test_prosjektstruktur.py` -- testen for AD-17 og PF-17 (flyttet fra 3.2).

## Tasks & Acceptance

**Execution:**
- [x] `app/core/kontrakt.py`, `app/demo/liste.py`, `app/api/main.py` og `app/api/ruter.py` -- endepunktet og innlesingen.
- [x] `tests/api/test_demo.py`:
  - formen og rekkefølgen, og at `cv` og `annonse` er lik filene
  - ingen stier, filnavn, `_fil` eller `sha` i svaret
  - `tilgjengelig` med og uten plassholderfil
  - ødelagte data gir 500 uten sti
  - begge moduser, og at porten ikke kalles
- [x] `tests/unit/test_prosjektstruktur.py`:
  - ingen fil i `app/` eller `web/` nevner `fasit` eller `utviklingseksempler`
  - `app/demo` nevner bare `testdata` og `lagrede-svar`
- [x] `web/js/api.js`, `state.js`, `render/demoliste.js`, `render/seksjon1.js`, `main.js`, `tekster.js`, `index.html` og `app.css`.
- [x] `tests/browser/test_demoliste.py`:
  - 3 × 2 (posisjon), og ingen valgt
  - tittel, beskrivelse og T6 som språkscenario
  - klikk, mellomrom og piltaster fyller feltene
  - seksjon 2–4 og `analyse`/`utkast` er uendret
  - «Vis analyse» aktiv eller deaktivert
  - «Ikke tilgjengelig» med meldingen og `aria-describedby`
  - ingen KI-forespørsler, og feil ved henting av listen
- [x] Mutasjonskontroll: en filsti i svaret, valg som endrer seksjon 2–4, feil `tilgjengelig`, og manglende melding.
- [x] README, `deferred-work.md`, spesifikasjonen, sesjonsloggen og `issues.md`.

**Acceptance Criteria:** Akseptansekriteriene i `epics.md` for Story 3.3 gjelder ordrett.

## Design Notes

**Beslutningspunkter (anbefaling først):**
1. **T6 som språkscenario:** tittelen fra JSON («Språkscenario: engelsk annonse») er merkingen, slik at all tekst om kombinasjonene kommer fra JSON (AD-17). Testen kontrollerer at `sprakscenario` bare er `true` for T6, og at merkingen er synlig. Alternativ: et eget merke «Språkscenario» fra `tekster.js`, styrt av flagget.
2. **`tilgjengelig` i 3.3:** bare om `lagrede-svar/T{n}.json` finnes. `mangler.json` og integritetskontrollen kommer i 3.4, der 404 og 500 avgjøres per kombinasjon. I repoet nå er derfor alle seks «Ikke tilgjengelig» fram til Epic 4, og det skrives i README. Alternativ: tolke `mangler.json` allerede nå.
3. **«Vis analyse» i 3.3:** knappen blir aktiv etter reglene, men et klikk gjør ingenting før 3.5. Det dokumenteres og testes (ingen forespørsel). Alternativ: la knappen være deaktivert til 3.5. Det bryter med AC 3.
4. **Meldingen ved utilgjengelig kombinasjon:** en fast informasjonslinje i seksjon 1 (stilen `metadata-line`, ikke `role="alert"`), knyttet til «Vis analyse» med `aria-describedby`. Alternativ: varselboksen.
5. **Feil ved henting av listen:** den eksisterende varselboksen i seksjon 1 med AD-10-teksten (`server_utilgjengelig` eller `intern_feil`) og bare «Lukk». Alternativ: ingen melding.
6. **Plassering:** forklaring, så listen, så de låste feltene og til slutt knappene. Alternativ: listen under feltene.
7. **Testdata for «tilgjengelig» i nettlesertestene:** en kopi av `data/testdata/` i `tmp_path` med tomme plassholderfiler `T1.json`–`T5.json` i `lagrede-svar/`, så T6 er utilgjengelig. Ekte konstruerte demofiler kommer i 3.4. Alternativ: legge plassholdere i `tests/mockdata/`.

## Verification

**Commands:**
- `uv run --offline --locked --no-sync pytest` og `pytest --nf` -- alt grønt uten nøkkel og nett.
- `ruff check`, `ruff format --check`, `git diff --check` og `node --check` på de endrede JS-filene.
- `git diff --quiet 65b053f -- pyproject.toml uv.lock _bmad-output/planning-artifacts data` -- ingen endringer.

**Manual checks:** ingen ekte KI-kall. Ingen lesing av en ekte nøkkel.

## Arbeidsnotater (steg 3, 2026-12-13)

Beslutningspunkt 1–7 er godkjent som anbefalt.

**Backend**
- `app/demo/liste.py`: `les_demoliste` leser JSON-fila og tekstfilene strengt (bytes → UTF-8 med `errors="strict"`). Postene valideres med en streng intern modell `_Oppforing` med `extra="forbid"`. Filnavn med `/`, `\`, ledende `.` eller tomt navn avvises, og det samme gjør like id-er. Alle avvik gir `Demodatafeil` og deretter 500 `intern_feil` uten detaljer.
- `lag_app(konfig, kilde, datamappe=DATA_MAPPE)` og `app.state.datamappe`. Ruten `GET /api/demo` har ingen referanse til porten.

**Frontend**
- **`state.js`:**
  - `settDemoliste`, `demolisteFeilet` (feilen får `omrade: "demoliste"`) og `velgTestkombinasjon`, som bare endrer `felter` og `demo.valgt`.
  - `valgtTestkombinasjon` og `kanViseAnalyse`. `lukkFeil` fjerner også feilen ved henting av listen.
  - `omrade` har fått en ny verdi, men AD-18-formen har ingen nye felt.
- **`api.js`:** `hentDemoliste` kontrollerer formen (nøyaktig sju felt, riktige typer, `T1`–`T6` og ingen like id-er).
- **Listen:**
  - `render/demoliste.js` bruker vanlige radioknapper i `<fieldset role="radiogroup">`, med `aria-labelledby` på seksjonstittelen.
  - Navnet på hvert alternativ er «T{n} – {tittel}». Beskrivelsen og «Ikke tilgjengelig» kobles til med `aria-describedby`.
  - Listen bygges på nytt bare når innholdet endres.
- **`render/seksjon1.js`:** «Vis analyse» styres av `kanViseAnalyse`. Meldingen `#ingen-lagret` (stilen `metadata-line`) vises for en valgt kombinasjon uten lagret svar og kobles til knappen.
- **`render/varsel.js`:**
  - Feil ved henting av listen vises i varselboksen i seksjon 1 med bare den andre setningen fra AD-10 og bare «Lukk». Avviket er ført i `deferred-work.md`.
  - «Lukk» flytter fokus til overskriften i seksjon 1, som har fått `tabindex="-1"`.
- **`main.js`:** listen hentes etter status, bare i demomodus. Hendelsen `change` på rutenettet kaller `velgTestkombinasjon`.

**Tester**
- `tests/demodata.py` lager en kopi av `data/testdata/` med tomme plassholdere for de lagrede svarene.
- `lag_klient` og `_kjor_server` tar `datamappe`, og den nye fixturen `demodatamappe` kan overstyres per modul.
- **`tests/api/test_demo.py`, 26 tester:**
  - form, rekkefølge og at innholdet er likt filene
  - ingen stier eller hasher i svaret
  - `tilgjengelig`, også en mappe som har navnet til en demofil
  - begge moduser uten kall til porten
  - 16 typer ødelagte data
  - at filnavnkontrollen hindrer lesing utenfor `testdata/`
- **`tests/browser/test_demoliste.py`, 16 tester:**
  - posisjonene i 3 × 2, og at ingenting er valgt
  - tittel og beskrivelse med tilgjengelig navn og beskrivelse
  - T6 som språkscenario og «Ikke tilgjengelig» under beskrivelsen
  - valg med klikk, mellomrom og piltaster, der bare feltene endres og seksjon 2–4 og resten av tilstanden er uendret
  - «Vis analyse» aktiv og deaktivert, og at et klikk ikke gjør noe
  - meldingen og `aria-describedby`
  - ukjent id, AD-17-tekst i `web/`, tre feil ved henting av listen, ingen kontakt, og at listen ikke hentes i vanlig modus
- **`tests/unit/test_prosjektstruktur.py`:** ingen fil i `app/` eller `web/` nevner `fasit` eller `utviklingseksempler`, og `app/demo` nevner bare `testdata` og `lagrede-svar` (AD-17, PF-17).

**Kontroller**
- 1027 bestått og 1 hoppet over, også med `--nf`.
- Ruff check og format, `node --check` på alle JS-filer og `git diff --check` er rene. `pyproject.toml`, `uv.lock`, planleggingsdokumentene og `data/` er uendret.
- **Mutasjoner, alle fanget:**
  - **M1:** filsti i svaret.
  - **M2:** filnavnkontrollen er fjernet.
  - **M3:** `tilgjengelig` er alltid sann.
  - **M4:** `exists` i stedet for `is_file`.
  - **M5:** valget endrer annen tilstand.
  - **M6:** valget setter `vist`.
  - **M7:** «Vis analyse» ignorerer `tilgjengelig`.
  - **M8:** meldingen mangler.
  - **M9:** `aria-describedby` mangler.
  - **M10:** «Ikke tilgjengelig» mangler.
  - **M11:** listen hentes i vanlig modus.
  - **M12:** formkontrollen er av.
  - **M13:** «Prøv igjen» vises.
  - **M14:** feltene fylles ikke for en utilgjengelig kombinasjon.
  - **AD-17:** `fasit` i `app/demo` gir 2 røde, og `utviklingseksempler` i `web/` gir 1 rød.

## Arbeidsnotater (steg 4, 2026-12-13)

**Gjennomgangen:**
- Tre agenter som bare kunne lese: åpen gjennomgang, grensetilfeller og hull i verifiseringen.
- Ingen høye funn, og ingen funn av typen `intent_gap` eller `bad_spec`. `review_loop_iteration` er fortsatt 0.
- Syvert godkjente P1–P7 og godtok begrunnelsene for de avviste funnene.

**Rettelsene:**
- **P1 (middels):** listen må ha nøyaktig T1–T6 i rekkefølge, og `tittel` og `beskrivelse` kan ikke være tomme eller blanke.
  - Backend gir ellers 500 `intern_feil`.
  - Frontend (`harDemolisteform`) gir ellers `server_utilgjengelig`, og listen vises ikke.
  - Tester for tom liste, manglende og ekstra kombinasjoner, duplikater, feil rekkefølge og tomme eller blanke tekster, både i API-et og i nettleseren.
- **P2 (middels):** alle filer leses etter at stien er løst opp (`_innenfor`). Det gjelder både `testkombinasjoner.json`, tekstfilene og `lagrede-svar/T{n}.json`.
  - En symbolsk lenke ut av mappen gir 500 uten innhold eller sti for tekstfilene og JSON-fila. For lagrede svar gir den `tilgjengelig: false`.
  - En lenke innenfor mappen godtas.
  - Testene bruker bare midlertidige, fiktive filer i `tmp_path`.
- **P3 (lav):** tidsavbrudd ved henting av listen vises som `server_utilgjengelig`.
- **P4 (lav):** `RecursionError` gjøres om til `Demodatafeil`. Det er testet direkte på `les_demoliste`.
- **P5 (lav):** `#ingen-lagret` står alltid i DOM-en med `aria-live="polite"` og er tom når ingen melding gjelder. Stilen `metadata-line` settes bare når meldingen har innhold.
  - Testene viser at meldingen oppdateres ved bytte mellom tilgjengelig og utilgjengelig, og mellom flere utilgjengelige kombinasjoner med riktig T{n}.
  - Bare DOM og ARIA er kontrollert. Det er ikke verifisert at en skjermleser faktisk leser meldingen opp.
- **P6 (lav):** en statisk test går gjennom alle filene i `web/` etter titler og beskrivelser fra JSON-fila.
  - Begrensning: den finner bare tekst som står ordrett, ikke omskrevne eller kodede varianter. Hva nettleseren faktisk viser, dekkes av nettlesertestene.
  - Kontrollen av at `app/` og `web/` ikke nevner `fasit` eller `utviklingseksempler`, er beholdt. Test-id-ene er nå relative stier.
- **P7 (lav):** Code Map er rettet (fixturen heter `demodatamappe`, og linjehenvisningene er oppdatert), og det ikke-eksisterende unntaket i oppgaveteksten er fjernet.

**Utsatt:** når listen ikke kan hentes, finnes det ingen vei tilbake. Saken er ført i `deferred-work.md` og i det eksisterende punktet i `issues.md`, og skal avklares senest i Epic 5.

**Mutasjoner, alle fanget:**

| Mutasjon | Resultat |
|---|---|
| P1-a: backend uten kontroll av T1–T6 | 8 røde |
| P1-b: backend godtar blanke tekster | 4 røde |
| P1-c: frontend uten kontroll av id-er | 5 røde |
| P1-d: frontend godtar blanke tekster | 4 røde |
| P2-a: uten kontroll etter at stien er løst opp | 4 røde |
| P2-b: `lagrede-svar` uten kontroll | 1 rød |
| P2-c: JSON-fila uten kontroll | 1 rød |
| P3 | 1 rød |
| P4 | 1 rød |
| P5-a: `aria-live` mangler | 1 rød |
| P5-b: meldingen tømmes ikke | 1 rød |
| P5-c: feil T{n} i meldingen | 1 rød |
| P5-d: elementet byttes ut | 1 rød |

**Kontroller:**
- 1074 bestått og 1 hoppet over, også med `--nf`.
- Ruff check og format, `node --check` og `git diff --check` er rene.
- `pyproject.toml`, `uv.lock`, planleggingsdokumentene og `data/` er uendret.

## Suggested Review Order

**Innlesing og kontrakt (AD-17, AD-20)**

- Inngangen: streng lesing, nøyaktig T1–T6, stiene løses opp før lesing.
  [`liste.py:87`](../../app/demo/liste.py#L87)

- Hindrer at symbolske lenker fører lesingen ut av mappen (P2).
  [`liste.py:58`](../../app/demo/liste.py#L58)

- Svarmodellen uten filstier og hasher.
  [`kontrakt.py:42`](../../app/core/kontrakt.py#L42)

- Ruten gjør `Demodatafeil` om til `intern_feil`, uten port.
  [`ruter.py:67`](../../app/api/ruter.py#L67)

**Tilstand og valg (FR-14, AD-18)**

- Valget endrer bare `felter` og `demo.valgt`.
  [`state.js:375`](../../web/js/state.js#L375)

- Når «Vis analyse» er aktiv.
  [`state.js:395`](../../web/js/state.js#L395)

- Formkontroll i frontend, også nøyaktig T1–T6 (P1).
  [`api.js:183`](../../web/js/api.js#L183)

- Listen hentes bare i demomodus; feil går til varselboksen.
  [`main.js:431`](../../web/js/main.js#L431)

**Visning**

- Vanlige radioknapper; navn fra tittelen, beskrivelse via `aria-describedby`.
  [`demoliste.js:57`](../../web/js/render/demoliste.js#L57)

- Meldingen ved utilgjengelig kombinasjon som høflig levende region (P5).
  [`seksjon1.js:80`](../../web/js/render/seksjon1.js#L80)

- Feil ved henting av listen: bare «Lukk», egen typeavgjørelse.
  [`varsel.js:32`](../../web/js/render/varsel.js#L32)

- Radiogruppen i seksjon 1.
  [`index.html:23`](../../web/index.html#L23)

**Tester**

- Ødelagte data og ufullstendige lister gir 500 uten detaljer.
  [`test_demo.py:106`](../../tests/api/test_demo.py#L106)

- Symbolske lenker med midlertidige, fiktive filer.
  [`test_demo.py:187`](../../tests/api/test_demo.py#L187)

- Valg fyller bare feltene; resten av tilstanden er uendret.
  [`test_demoliste.py:121`](../../tests/browser/test_demoliste.py#L121)

- Statisk AD-17-kontroll av hele `web/`.
  [`test_prosjektstruktur.py:119`](../../tests/unit/test_prosjektstruktur.py#L119)

- Datamappen kan overstyres per testmodul.
  [`conftest.py:115`](../../tests/browser/conftest.py#L115)
