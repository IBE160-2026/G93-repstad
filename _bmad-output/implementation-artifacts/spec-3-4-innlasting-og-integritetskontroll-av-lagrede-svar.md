---
title: 'Story 3.4 – Innlasting og integritetskontroll av lagrede svar'
type: 'feature'
created: '2026-12-13'
status: 'done'
review_loop_iteration: 0
baseline_commit: 'f1294918cd0286a0e646a04eca88c5b3c04de486'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-3-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Listen fra 3.3 sier bare om `lagrede-svar/T{n}.json` finnes. Det finnes ingen innlasting eller kontroll av et lagret svar, og ingen `GET /api/demo/{id}`.

Kartlagt i koden (baseline `f129491`):

| Del | Finnes | Mangler |
| --- | --- | --- |
| Behandling | `behandle_rasvar(rasvar, cv, skjema, metadata)` (AD-4), `Rasvar`, `Metadata` med `kilde: "lagret"`, `SKJEMAVERSJON` (`app/core/modeller.py`), `PROMPTVERSJON` (`app/ki/prompts.py`) | `vis_lagret`, `Demofil` og `Manglerpost` |
| Demo | `app/demo/liste.py` med `_innenfor` (P2) og `les_demoliste` | `app/demo/innlaster.py` |
| API | `GET /api/demo`, og feiltypene `lagret_svar_mangler` (404) og `lagret_svar_ugyldig` (500) | `GET /api/demo/{id}` |
| Data | `data/lagrede-svar/` er tom fram til Epic 4 | Konstruerte demofiler i `tests/mockdata/` |

**Approach:** `vis_lagret(id, datamappe)` leser `Tn.json` som en streng `Demofil`. Deretter kontrolleres:
1. SHA-256 for råsvaret, CV-fila og annonsefila
2. at `skjemaversjon` og `promptversjon` er lik verdiene i koden
3. at `testkombinasjon` er lik den id-en som er bedt om

Til slutt kjøres `behandle_rasvar` med `AnalysesvarMedUtkast` og metadata der `kilde` er `"lagret"`. Alle avvik gir `lagret_svar_ugyldig`. En kombinasjon som står i `mangler.json`, eller som ikke har noen demofil, gir `lagret_svar_mangler`, og `tilgjengelig` er da `false` i listen. Det gjøres ingen KI-kall, og visningen i nettleseren kommer i 3.5.

## Boundaries & Constraints

**Always:**
- **AD-4:** samme `behandle_rasvar` som i vanlig modus. Et dekket krav med ugyldig sitat nedgraderes på samme måte (FR-6, AD-8). Råsvaret endres aldri (AD-9).
- **AD-16:**
  - SHA-256 beregnes over UTF-8-bytene til `rasvar_tekst` og over bytene i `cv_fil` og `annonse_fil`. Filene finnes fra `testkombinasjoner.json`, ikke fra demofilen.
  - Alle filer leses gjennom `_innenfor`, så de holder seg innenfor `testdata/` og `lagrede-svar/`, også ved symbolske lenker.
  - En bestått hashkontroll betyr bare at filene ikke er endret mot de registrerte referanseverdiene. Det dokumenteres i koden og i README.
- **AD-5 og FR-16:** demorutene er tilgjengelige i begge moduser og har ingen referanse til porten, adapteren eller `anthropic`. `app/demo` kan importere `app.ki.prompts`, men ikke `app.ki.port` eller `app.ki.anthropic_kilde`.
- **AD-17:** `app/demo` leser aldri `data/fasit/`.
- **AD-12 og AD-20:**
  - Feilsvarene inneholder ingen filstier, hasher, request-id, tokenbruk eller råsvar.
  - `Demofil` og `Manglerpost` er strenge modeller med `extra="forbid"` i `kontrakt.py`.
  - Svaret er et `Analyseresultat` med metadata der `kilde` er `"lagret"` og `testkombinasjon`, `kjoring`, `modell`, `promptversjon` og `dato` er satt.
- **Tester:**
  - Bare konstruerte, fiktive demofiler i `tests/mockdata/`, og varianter av dem i `tmp_path`.
  - `_env_file=None`, ingen nøkkel eller en falsk nøkkel, og en eksplisitt innsatt mock-port som får testen til å feile hvis den kalles.
  - Nettverksvakten er aktiv.

**Ask First:** endringer i `behandle_rasvar`, `Metadata` eller `Analyseresultat`, nye feiltyper, endringer i `data/` og tekster i grensesnittet.

**Never:**
- Visning i nettleseren, metadatalinjen, M1, M2 eller dialogen (3.5).
- `eval/lag_demofiler.py` og ekte demofiler (Epic 4).
- Sporing mot evalueringsloggen (Epic 4).
- Endringer i testdataene, planleggingsdokumentene eller avhengighetene.
- Ekte KI-kall.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Gyldig demofil | `T1.json` med riktige hasher og versjoner | 200 `Analyseresultat`. `metadata` har `kilde: "lagret"`, `testkombinasjon: "T1"`, `kjoring` og `dato` fra `tidspunkt`. | – |
| Sitat som ikke finnes i CV-en | Et dekket krav har en kildehenvisning som ikke står i CV1 | Kravet blir `ikke_oppgitt`, `kildehenvisning_ubekreftet` er satt og `antall_nedgradert` er minst 1. Svaret er fortsatt 200. | – |
| Feil hash | `sha256_rasvar`, `sha256_cv` eller `sha256_annonse` stemmer ikke | 500 `lagret_svar_ugyldig` | Ingen detaljer i svaret |
| Feil versjon | `skjemaversjon` eller `promptversjon` er ulik verdien i koden | 500 `lagret_svar_ugyldig` | – |
| Ugyldig struktur | Ugyldig JSON, et felt mangler, et ekstra felt, feil type, `testkombinasjon` ulik id-en, eller et råsvar som ikke består trinn 1 og 2 i `behandle_rasvar` | 500 `lagret_svar_ugyldig` | `KIFeil` fra `behandle_rasvar` blir `lagret_svar_ugyldig` |
| Mangler | Id-en står i `mangler.json`, eller det finnes ingen `Tn.json` | 404 `lagret_svar_mangler`, og `tilgjengelig: false` i listen | – |
| Ukjent id | `GET /api/demo/T7` eller `/api/demo/x` | 404 `lagret_svar_mangler` | – |
| Begge moduser | Ingen nøkkel eller en falsk nøkkel | Samme svar. Porten kalles ikke. | – |

</frozen-after-approval>

## Code Map

- `app/core/kontrakt.py` -- `Demofil` med feltene fra AD-20, og `Manglerpost {testkombinasjon, evaluering_id, antall_forsok}`.
- `app/demo/innlaster.py` (ny) -- `vis_lagret(id, datamappe) -> Analyseresultat`. Kaster `LagretSvarMangler` (404), `LagretSvarUgyldig` (500) eller `Demodatafeil` (500 `intern_feil`, ødelagte testdata).
- `app/demo/filer.py` (ny) -- `innenfor` (tidligere `_innenfor` i `liste.py`), `er_tillatt_fil`, `les_bytes`, `les_tekst` og `les_json` (ingen like nøkler, ingen `NaN`).
- `app/demo/liste.py` -- `les_mangler`, og `har_demofil` som felles regel for listen og `vis_lagret`: `tilgjengelig` er sann når en vanlig fil `T{n}.json` finnes innenfor mappen og id-en ikke står i `mangler.json`.
- `app/api/ruter.py` -- `GET /api/demo/{id}` med `response_model=Analyseresultat`.
- `tests/mockdata/demofiler/T1.json` (ny) -- en konstruert, gyldig demofil for T1. Hashene er beregnet over `data/testdata/`, og ett dekket krav har et sitat som ikke står i CV1.
- `tests/demodata.py` -- `lag_datamappe` kan også kopiere konstruerte demofiler og skrive `mangler.json`.
- `tests/api/test_demo_lagret.py` og `tests/unit/test_innlaster.py` (nye).

## Tasks & Acceptance

**Execution:**
- [x] `kontrakt.py`, `app/demo/innlaster.py`, `liste.py` og `ruter.py`.
- [x] `tests/mockdata/demofiler/T1.json` og utvidelsen av `tests/demodata.py`.
- [x] **Tester:**
  - gyldig demofil, med metadata og nedgradering
  - feil hash (tre felt)
  - feil versjon (to felt)
  - ugyldig struktur (flere varianter)
  - mangler (tre varianter: står i `mangler.json`, ingen demofil, ukjent id)
  - `tilgjengelig` i listen
  - begge moduser uten kall til porten
  - statisk kontroll av importene i `app/demo` og at `fasit` ikke leses
  - ingen stier eller hasher i feilsvarene
- [x] **T1–T6-testen (AD-16):** for hver T kreves enten en gyldig demofil eller en post i `mangler.json`. En dokumentert mangel gir en advarsel. Testen hoppes over med en tydelig grunn så lenge `data/lagrede-svar/` verken har demofiler eller `mangler.json` (fram til Epic 4).
- [x] Mutasjonskontroll.
- [x] README, `deferred-work.md`, spesifikasjonen, sesjonsloggen og `issues.md`.

**Acceptance Criteria:** Akseptansekriteriene i `epics.md` for Story 3.4 gjelder ordrett.

## Design Notes

**Beslutningspunkter (anbefaling først):**
1. **Promptversjonen** importeres fra `app.ki.prompts` (én kilde). En statisk test viser at `app/demo` ikke importerer porten, adapteren eller `anthropic`. Alternativ: en kopi av konstanten i `app/demo`.
2. **Formatet på `mangler.json`:** en liste med `{testkombinasjon, evaluering_id, antall_forsok}`, validert strengt. Epic 4 må skrive dette formatet. En ugyldig `mangler.json` gir `intern_feil` i listen og `lagret_svar_ugyldig` for enkeltsvar. Finnes ikke fila, regnes ingen som manglende.
3. **`tilgjengelig` i listen:** sann når fila finnes og id-en ikke står i `mangler.json`. Integritetskontrollen gjøres først ved `GET /api/demo/{id}`, så meldingen «Lagret svar kan ikke vises» i 3.5 kan nås. Står en id både i `mangler.json` og har en demofil, gjelder `mangler.json`. Alternativ: full kontroll også i listen.
4. **CV-teksten til kildekontrollen** er `trim(cv_fil)`, på samme måte som `kjor_analyse` trimmer før porten (AD-14). Skjemaet er `AnalysesvarMedUtkast`, fordi evalueringen bruker analyse med utkast (AD-15).
5. **Ukjent id** gir 404 `lagret_svar_mangler`. Alternativ: 400 `ugyldig_foresporsel`.
6. **`dato`** er datodelen av `tidspunkt`, som må være ISO 8601 med tidssone. Alt annet gir `lagret_svar_ugyldig`.
7. **Konstruerte demofiler:**
   - Én statisk og gyldig `T1.json` i `tests/mockdata/demofiler/`.
   - Variantene med feil hash, feil versjon og ugyldig struktur lages i `tmp_path` av testene.
   - Nettlesertestene fra 3.3 bruker fortsatt plassholderne for T2–T5, fordi de bare tester listen. Klikk på «Vis analyse» bruker `T1.json` i 3.5.
   - En test bekrefter at hashene i `T1.json` stemmer med `data/testdata/`.
   - Alternativ: generere alle demofilene i testene.
8. **Frontend:** 3.4 endrer ikke frontend. Forklaringen ved «Generer nytt søknadsutkast» og banneret i M1 og M2 flyttes fra 3.4 til 3.5, fordi seksjon 4 først vises med lagrede svar i 3.5.

## Verification

**Commands:**
- `uv run --offline --locked --no-sync pytest` og `pytest --nf` -- alt grønt uten nøkkel og nett. T1–T6-testen hoppes over med en tydelig grunn.
- `ruff check`, `ruff format --check` og `git diff --check`.
- `git diff --quiet f129491 -- pyproject.toml uv.lock _bmad-output/planning-artifacts data web` -- ingen endringer.

**Manual checks:** ingen ekte KI-kall. Ingen lesing av en ekte nøkkel.

## Arbeidsnotater (steg 3, 2026-12-13)

Beslutningspunkt 1–8 er godkjent som anbefalt, sammen med Syverts presiseringer.

**Backend**
- **`app/core/integritet.py` (ny):** hashmetoden, entydig definert for Epic 4.
  - `sha256_rasvar` beregnes over `rasvar_tekst.encode("utf-8")`, uten trimming eller normalisering.
  - `sha256_cv` og `sha256_annonse` beregnes over bytene i fila slik den ligger, uten dekoding.
  - Alle hasher skrives som 64 små heksadesimale tegn og sammenlignes med `hmac.compare_digest`.
- **`app/core/kontrakt.py`:** `Demofil`, med feltene fra AD-20, strenge typer og `extra="forbid"`, og `Manglerpost`.
- **`app/demo/filer.py` (ny):** `innenfor`, `finnes`, `les_bytes` og `les_tekst`. All fillesing i `app/demo` går herfra, så kontrollen fra P2 i 3.3 gjelder også demofilene og `mangler.json`.
- **`app/demo/liste.py`:**
  - `les_kombinasjoner` gir både bytes og tekst. `les_mangler` avviser ugyldig innhold, ukjente id-er, duplikater og lenker ut av mappen.
  - `tilgjengelig` er sann når id-en ikke står i `mangler.json` og har en demofil (`har_demofil`).
- **`app/demo/innlaster.py` (ny):** `vis_lagret` kontrollerer i fast rekkefølge, dokumentert i modulen.
  - Kontrollrekkefølgen: ukjent id, `mangler.json` (har forrang) og manglende fil, deretter streng `Demofil`, testkombinasjon, versjoner, tidspunkt med tidssone og de tre hashene.
  - Til slutt kjøres `behandle_rasvar` med `AnalysesvarMedUtkast` og `trim(cv)`.
  - `KIFeil` blir `LagretSvarUgyldig`. Fra `app.ki` brukes bare `PROMPTVERSJON`.
- **`app/api/ruter.py`:** `GET /api/demo/{id_}`, der `LagretSvarMangler` gir 404, `LagretSvarUgyldig` gir 500 `lagret_svar_ugyldig`, og `Demodatafeil` gir 500 `intern_feil`.

**Tester**
- **`tests/mockdata/demofiler/T1.json`:** konstruert testfixture, merket «testfixture» i flere felt og i søknadsutkastet, og dokumentert i `README.md` i samme mappe.
  - Hashene er beregnet med `shasum -a 256` over `data/testdata/` og råsvaret. `rasvar_tekst` ble escapet med `sed`.
  - K6 har et sitat som ikke står i CV1.
- **`tests/demodata.py`:** nye parametere `demofiler` og `mangler`.
- **`tests/api/test_demo_lagret.py`, 101 tester:**
  - gyldig svar med metadata og nedgradering av K6, der de andre kravene beholdes
  - likhet med `behandle_rasvar` direkte
  - tre hashfelt hver for seg, endret råsvar og endrede CV- og annonsefiler
  - feil skjemaversjon, promptversjon og testkombinasjon
  - sju ugyldige tidspunkter
  - hvert av de 18 obligatoriske feltene mangler
  - 19 ugyldige verdier og 9 varianter av ugyldig JSON
  - mangler: ingen demofil, forrang for `mangler.json`, ukjente id-er og 11 varianter av ugyldig `mangler.json`
  - `tilgjengelig` uten kontroll
  - symbolske lenker for demofilen, `mangler.json` og CV-fila, og en lenke som ikke virker
  - begge moduser uten kall til porten, og ingen detaljer i feilsvarene
- **`tests/unit/test_innlaster.py`:**
  - kjente testvektorer for hashene, at teksten ikke normaliseres, og at fixturens hasher og merking stemmer
  - statisk kontroll av importene i `app/demo` (bare `app.ki.prompts`) og at `prompts.py` ikke importerer SDK-en
  - at demorutene ikke bruker `kilde`
  - T1–T6-testen, som hoppes over fram til Epic 4, og logikken i den testet med midlertidige mapper
- **PF-17-unntak i `tests/unit/test_testdata.py`:** `tests/mockdata/demofiler/` er unntatt fra kontrollen av overlapp, fordi demofilene må sitere CV1. En ny vakttest viser at mock-porten, utviklingsserveren og `app/ki` ikke viser til demofilene.

**Kontroller**
- 1196 bestått og 2 hoppet over (T1–T6-testen og utviklingseksemplene), også med `--nf`.
- Ruff check og format og `git diff --check` er rene.
- `pyproject.toml`, `uv.lock`, planleggingsdokumentene, `data/` og `web/` er uendret.
- **Mutasjoner, alle fanget:**
  - **M1–M3:** én av de tre hashkontrollene er fjernet.
  - **M4 og M5:** én av versjonskontrollene er fjernet.
  - **M6:** kontrollen av testkombinasjonen er fjernet.
  - **M7:** kravet om tidssone er fjernet.
  - **M8:** `mangler.json` har ikke lenger forrang.
  - **M9:** duplikater i `mangler.json` godtas.
  - **M10:** kildekontrollen kjøres mot en tom CV.
  - **M11:** `kilde` er `"ki"`.
  - **M12:** `KIFeil` fanges ikke.
  - **M13 og M14:** demofilen og `mangler.json` leses uten `innenfor`.
  - **M15:** listen ignorerer `mangler.json`.
  - **M16:** ukjent id kontrolleres ikke.
  - **M17:** fast dato.

## Arbeidsnotater (steg 4, 2026-12-13)

Tre gjennomgangsagenter som bare kunne lese (Blind Hunter, Edge Case Hunter og Verification Gap), ga ingen høye funn og ingen funn av typen intent_gap eller bad_spec. Syvert godkjente P1–P11 med presiseringer, én utsatt sak og de avviste funnene.

- **P1:** listen og `vis_lagret` bruker samme regel (`har_demofil`). En manglende eller utilgjengelig fil (ingen fil, en mappe, en lenke som ikke virker eller en lenke ut av mappen) gir 404 `lagret_svar_mangler` og `tilgjengelig: false`. En tillatt fil med ugyldig innhold eller integritet gir 500 `lagret_svar_ugyldig`. Dette presiserer raden «Mangler» i den frosne matrisen.
- **P2:** `innenfor` krever også at selve mappen (`testdata/` eller `lagrede-svar/`), løst opp, ligger rett i datamappen. `_innenfor` i den frosne delen er nå `app/demo/filer.innenfor`.
- **P3:** `mangler.json` og demofilen kontrolleres før testdataene leses.
- **P4:** `ValidationError` og `ValueError` blir `lagret_svar_ugyldig` (forsvar uten egen test, se `deferred-work.md`).
- **P5:** `les_json` avviser like nøkler i alle objekter, også nestede (`innstillinger`), og `NaN` eller `Infinity`. Gjelder demofilene og `mangler.json`.
- **P6:** `kjoring` er 1–3 (NFR-13 og AD-15). Tokenverdiene er ≥ 0 eller `"ukjent"`, og `request_id` kan ikke være blank (`"ukjent"` godtas).
- **P7:** vakttesten søker uten skille mellom store og små bokstaver i hjelperne og hele `app/`. En egen test godtar nye fixtures `T{n}.json` for T1–T6, krever merkingen i hver av dem, ignorerer skjulte filer og krever at `data/lagrede-svar/` aldri har merkingen.
- **P8:** testen lager et ekte enslig surrogat.
- **P9:** `hent` har én klient per nøkkel og datamappe, hver test gjør ett kall, og alle feiltestene sjekker statuskode, kropp og at svaret er uten detaljer.
- **P10:** hele svaret sammenlignes med og uten nøkkel for 200, 404 (to varianter) og 500, uten kall til porten.
- **P11:** hashmetoden er presisert (strengverdien etter JSON-dekoding og bytene i filene), og README for fixturen beskriver hvordan hashene beregnes på nytt. Code Map, `Demofil`-docstringen, `dato` og README med statuskodene er oppdatert.
- **Utsatt:** en dokumentert mangel regnes ikke som oppfylt FR-15. Den er ført i `issues.md` og `deferred-work.md` for Epic 4.

**Kontroller**
- 1225 bestått og 2 hoppet over, også med `--nf`. `test_demo_lagret.py` har 129 tester.
- Ruff check og format, `node --check` på alle 12 JS-filene og `git diff --check` er rene. `pyproject.toml`, `uv.lock`, planleggingsdokumentene, `data/` og `web/` er uendret.
- **Mutasjoner, alle fanget:** P1a (`har_demofil` fjernet), P1b (`is_file` byttet med `exists`), P2 (mappekontrollen fjernet), P3 (testdataene leses først), P5a (like nøkler godtas), P5b (NaN godtas) og P8 (surrogatgrenen fjernet). `app/` ble gjenopprettet og kontrollert med `diff -r`.

## Suggested Review Order

**Inngangen og kontrollrekkefølgen (AD-4, AD-16)**

- `vis_lagret`: ukjent id, `mangler.json`, tillatt fil, streng `Demofil`, versjoner, tidspunkt, hasher og `behandle_rasvar`.
  [`innlaster.py:87`](../../app/demo/innlaster.py#L87)

- Ruten: 404 `lagret_svar_mangler`, 500 `lagret_svar_ugyldig` eller `intern_feil`, uten port (AD-5).
  [`ruter.py:80`](../../app/api/ruter.py#L80)

**Integritet og kontrakt (AD-16, AD-20)**

- Hashmetoden, entydig for Epic 4.
  [`integritet.py:1`](../../app/core/integritet.py#L1)

- `Demofil` og `Manglerpost`, strenge og uten ekstra felt (P6).
  [`kontrakt.py:203`](../../app/core/kontrakt.py#L203)

**Fillesing (P1, P2, P5)**

- Både mappen og fila må ligge innenfor datamappen.
  [`filer.py:20`](../../app/demo/filer.py#L20)

- Streng JSON: ingen like nøkler, ingen `NaN`.
  [`filer.py:69`](../../app/demo/filer.py#L69)

- Felles regel for listen og enkeltsvaret.
  [`liste.py:135`](../../app/demo/liste.py#L135)

- `mangler.json`: streng liste, ukjente id-er og duplikater avvises.
  [`liste.py:116`](../../app/demo/liste.py#L116)

**Tester**

- Hele svaret er likt med og uten nøkkel, og porten kalles ikke (P10).
  [`test_demo_lagret.py:215`](../../tests/api/test_demo_lagret.py#L215)

- Utilgjengelig fil gir 404 og «ikke tilgjengelig» (P1).
  [`test_demo_lagret.py:545`](../../tests/api/test_demo_lagret.py#L545)

- Mappen som lenke ut av datamappen (P2).
  [`test_demo_lagret.py:593`](../../tests/api/test_demo_lagret.py#L593)

- Fixturens hasher beregnes på nytt.
  [`test_innlaster.py:49`](../../tests/unit/test_innlaster.py#L49)

- T1–T6-testen, som hoppes over fram til Epic 4. En dokumentert mangel regnes ikke som oppfylt FR-15.
  [`test_innlaster.py:124`](../../tests/unit/test_innlaster.py#L124)

- Konstruerte fixtures holdes atskilt fra ekte svar (P7).
  [`test_testdata.py:295`](../../tests/unit/test_testdata.py#L295)

## Status

Story 3.4 er ferdig som teknisk grunnlag. **FR-15 er ikke oppfylt ennå:** det krever faktiske lagrede KI-svar, kontrollert i Epic 4, og T1–T6-testen er da obligatorisk (NFR-17). Utsatte punkter og begrensninger står i `deferred-work.md`.
