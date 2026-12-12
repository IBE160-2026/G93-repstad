---
title: 'Story 2.4 – Endepunkt for nytt søknadsutkast'
type: 'feature'
created: '2026-12-12'
status: 'done'
review_loop_iteration: 0
baseline_commit: 'dabd6bb84fdb870789360f67c2bc9d1e1af5cc0f'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-2-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** `POST /api/soknadsutkast` finnes ikke. Et nytt utkast må bygge på det som sist ble analysert (`analysert_input` og den validerte kravanalysen) og kontrolleres like strengt som analysen, før noe KI-kall.

Kartlagt i koden (baseline `dabd6bb`):

| Del | Finnes | Mangler |
| --- | --- | --- |
| Port (AD-3) | `KIKilde.lag_soknadsutkast(cv, annonse, krav)` og en test av signaturen | – |
| Adapter | `AnthropicKilde.lag_soknadsutkast` med `Soknadsutkastsvar` og felles `_kall`/`mapp_feil`. Testet med falsk klient for skjema og kravanalyse. | Test av at feilmappingen er den samme som for analysen (AC 5) |
| Prompt | `NYTT_UTKAST` med `_UTKASTREGLER` (samme regler mot oppdiktede opplysninger), systemprompten, `<kravanalyse>` nøytralisert, og dekket av hashtesten (p2) | README-teksten om at prompten ikke evalueres formelt (AD-15, U-6) og PF-15 |
| Skjema (AD-7) | `Soknadsutkastsvar`. `MAKS_KRAV` og `MAKS_KRAVFELT` i `app/core/inputkontroll.py`, håndhevet og testet på analysesvaret. | – |
| Kontrakt (AD-20) | `ValidertKrav`, `Metadata` | `UtkastForesporsel` og `Utkastresultat` |
| Pipeline (AD-4) | `behandle_rasvar` (bare analyseskjemaer), `kjor_analyse` og `kontroller` (AD-14) | `kjor_soknadsutkast`, inputkontroll av kravene, ny kildekontroll av `ValidertKrav`, og behandling av `Soknadsutkastsvar` |
| Rute | `/api/analyse`-mønsteret (demo → 409, ingen port → `intern_feil`) | `/api/soknadsutkast` |
| Mock-port | `MockKilde.analyser` | `MockKilde.lag_soknadsutkast` (i dag `AssertionError`) og et mocksvar |

**Approach:** Bare backend. Gjenbruk `kontroller`/`trim`, `er_bekreftet`, `_valider`, `KIFeil`/`Inputfeil`, feilbehandlerne og adapteren. `kjor_soknadsutkast` kjører kontrollene i denne rekkefølgen:
1. lengde på `cv` og `annonse` (AD-14)
2. antall krav
3. lengde på kravfeltene
4. ny kildekontroll (AD-8)
5. ett kall til porten
6. `behandle_rasvar` med `Soknadsutkastsvar`

</frozen-after-approval>

## Boundaries & Constraints

**Always:**
- Alle kontroller kjøres før porten. En ugyldig forespørsel (400 eller 422) og demomodus (409) gir ingen kall.
- Porten får trimmet `cv` og `annonse`, og kravene etter ny kildekontroll. Den får aldri kravene slik klienten sendte dem.
- **Grensene:** de samme konstantene som AD-7 (`MAKS_KRAV`, `MAKS_KRAVFELT`). Kravfeltene `id`, `tekst` og `kildehenvisning` telles i kodepunkter uten trimming, slik `max_length` i AD-7 gjør, så en gyldig kravanalyse alltid godtas.
- **Ny kildekontroll med `er_bekreftet` (samme treffregel):**
  - `dekket` med sitat som finnes i CV-teksten: uendret.
  - `dekket` uten treff: nedgraderes til `ikke_oppgitt` med `kildehenvisning=None` og `kildehenvisning_ubekreftet=True`.
  - `ikke_oppgitt` og `mangler`: `kildehenvisning=None`. **Et tidligere nedgradert krav beholder `kildehenvisning_ubekreftet=True`.**
- **Svaret** er `Utkastresultat {soknadsutkast, metadata}` (AD-20). Det inneholder ingen krav, filstier, hasher, request-id eller token.
- Feil følger AD-10, og feilsvar inneholder aldri brukertekst.

**Ask First:** endringer i AD-7-skjemaene, `PROMPTVERSJON` eller prompttekstene, nye feiltyper, endringer i planleggingsdokumentene.

**Never:**
- Frontend og generasjonsteller (2.5).
- Ekte KI-kall, nye avhengigheter, lesing av ekte nøkkel.
- Endringer i `/api/analyse`-oppførselen.

## I/O & Edge-Case Matrix

| Forespørsel | Forventet |
| --- | --- |
| Gyldig, mock-svar `{soknadsutkast}` | 200 `{soknadsutkast, metadata}`, ett kall med trimmet tekst og kontrollerte krav |
| Demomodus (gyldig kropp) | 409 `ikke_tilgjengelig_i_demo`, ingen kall |
| `cv` eller `annonse` for kort eller for lang | 422 `for_kort`/`for_lang` med felt (som i `/api/analyse`), ingen kall |
| 100 krav / 101 krav | 200 / 422 `for_lang`, `felt: null`, `grense: 100`, `lengde: 101`, ingen kall |
| Kravfelt på 1 000 / 1 001 kodepunkter (`id`, `tekst`, `kildehenvisning`, også utenfor BMP) | 200 / 422 `for_lang`, `felt: null`, `grense: 1000`, `lengde: 1001`, ingen kall |
| `krav: []` | 200 (tom kravanalyse er lovlig, S2a) |
| Ukjent felt, feil type, ukjent `status`/`kravtype`, `"true"` som bool, enslig surrogat | 400 `ugyldig_foresporsel`, ingen kall |
| `dekket` med sitat som ikke står i CV-teksten | Porten får `ikke_oppgitt`, `null` og `ubekreftet: true` |
| `ikke_oppgitt` med `ubekreftet: true` | Porten får det uendret (informasjonen bevares) |
| `mangler`/`ikke_oppgitt` med `kildehenvisning` | Porten får `kildehenvisning: null` |
| Råsvar som ikke er `end_turn`, er ugyldig JSON, har ekstra felt eller tomt utkast | 502 `ufullstendig_svar` |
| `KIFeil` fra porten | Samme type og status som for analysen |

## Code Map

- **`app/core/kontrakt.py`:**
  - `UtkastForesporsel {cv, annonse, krav: list[ValidertKrav]}`: streng, `extra="forbid"`, og avviser enslige surrogater i alle tekstfelt.
  - `Utkastresultat {soknadsutkast, metadata}`.
  - `ValidertKrav` får `strict=True`.
- **`app/core/kildekontroll.py`:** `kontroller_validerte_krav(krav, cv)`, bygd på `_er_bekreftet_normalisert`.
- **`app/core/inputkontroll.py`:** `kontroller_krav_grenser(krav) -> KIFeil | None`.
- **`app/core/pipeline.py`:**
  - `kjor_soknadsutkast(port, foresporsel)`.
  - `behandle_rasvar` utvides med `Soknadsutkastsvar` → `Utkastresultat`. Trinn 1–2 er felles, og trinn 3 gjelder ikke fordi svaret ikke har krav.
  - Metadata lages med en felles hjelper.
- **`app/api/ruter.py`:** `POST /soknadsutkast` med samme mønster som `/analyse`.
- **`tests/mockkilde.py`:** `lag_soknadsutkast` med `kall`, `vent`, `feil` og `rasvar` (felles ventehjelper). Ny fiktiv `tests/mockdata/soknadsutkastsvar.json`.
- **Tester:**
  - API: ny `tests/api/test_soknadsutkast.py`.
  - Enhet: `test_kildekontroll.py`, `test_pipeline.py`, `test_anthropic_kilde.py` (felles feilmapping for begge operasjoner) og `test_inputkontroll.py`.
- **Dokumentasjon:** `README.md`, `deferred-work.md`, `issues.md` og sesjonslogg.

## Tasks & Acceptance

**Execution:**
- [x] Kontrakt: `UtkastForesporsel`, `Utkastresultat`, streng `ValidertKrav`.
- [x] Inputkontroll og ny kildekontroll av kravene.
- [x] `kjor_soknadsutkast`, `behandle_rasvar` for utkast, og ruten.
- [x] Mock-port og mocksvar.
- [x] API- og enhetstester etter matrisen, og adaptertesten for feilmapping.
- [x] README (prompten evalueres ikke formelt, og PF-15), `deferred-work.md` og `issues.md`.

**Acceptance Criteria:** Akseptansekriteriene i epics.md for Story 2.4 gjelder ordrett. Resultattabellen finnes ikke ennå (`eval/`, senere epic). Merknaden om prompten føres der når tabellen lages (se beslutningspunkt 5).

## Design Notes

**Beslutningspunkter (anbefaling først):**
1. **Feilformen for kravgrensene:**
   - **Anbefalt:** 422 `for_lang` med `felt: null`, `grense` og `lengde`, i ett element. Det følger AD-10 (`felt` kan være `null`) uten ny feiltype eller nytt feltnavn.
   - **Alternativ:** et nytt feltnavn `krav`. Det krever en endring av AD-10-formen.
2. **Inkonsistente kravkombinasjoner fra klienten** (for eksempel `dekket` med `ubekreftet: true`, eller `mangler` med sitat):
   - **Anbefalt:** normaliser i kildekontrollen. `dekket` bekreftes eller nedgraderes, ikke-dekkede krav får alltid `kildehenvisning=None`, og `ubekreftet` beholdes når den er satt på et ikke-dekket krav. Et bekreftet `dekket`-krav får `ubekreftet=False`.
   - **Alternativ:** avvis med 400. Det er strengere, men da kan et svar som var gyldig, blokkeres av en liten klientfeil.
3. **Utvide `behandle_rasvar` eller lage en egen funksjon:**
   - **Anbefalt:** utvid `behandle_rasvar`, så den forblir den eneste veien fra råsvar til resultat (AD-4).
   - **Alternativ:** en egen `behandle_utkastsvar` som gjenbruker `_valider`.
4. **`harAnalyseform` og typen til `soknadsutkast`** (åpent punkt fra 2.3):
   - **Anbefalt:** løses i 2.5. Den storyen endrer uansett `web/js/api.js` med en svarkontroll for `/api/soknadsutkast`, og samme typekontroll bør gjelde begge svarene. 2.4 er bare backend.
5. **Resultattabellen:**
   - **Anbefalt:** README får merknaden nå. Kravet om at resultattabellen også skal ha den, føres i `deferred-work.md` og `issues.md` til `eval/` finnes.
   - **Alternativ:** lage en tom resultattabell nå. Det faller utenfor omfanget.

## Verification

**Commands:**
- `uv run --offline --locked --no-sync pytest` og `pytest --nf`: alt grønt uten nøkkel og nett.
- `ruff check`, `ruff format --check` og `git diff --check`.
- `git diff --quiet dabd6bb -- pyproject.toml uv.lock _bmad-output/planning-artifacts`.

**Manual checks:** ingen ekte KI-kall. `versjonshasher.json` og `PROMPTVERSJON` skal være uendret.

**Godkjenning (2026-12-12):** beslutningspunkt 1–5 godkjent som anbefalt.

**Faktisk arbeidsrekkefølge (steg 3):**
1. **Kontrakt:** `UtkastForesporsel`, `Utkastresultat`, og `ValidertKrav` i streng modus. Surrogatkontrollen for kravene ligger i `UtkastForesporsel`, ikke i `ValidertKrav`, så `/api/analyse` er uendret.
2. **Kontroller:** `kontroller_krav_grenser` og `kontroller_validerte_krav`.
3. **`pipeline.py`:** `kjor_soknadsutkast`. `behandle_rasvar` gir `Utkastresultat` for `Soknadsutkastsvar`, og `_ki_metadata` er felles.
4. **Rute:** `POST /api/soknadsutkast`.
5. **Mock-port:** `lag_soknadsutkast` med felles `_vent_og_svar`, og `tests/mockdata/soknadsutkastsvar.json`.
6. **Tester:**
   - ny `tests/api/test_soknadsutkast.py`
   - `test_kildekontroll.py`, `test_pipeline.py`
   - `test_anthropic_kilde.py`: feilmappingen er parametrisert over begge operasjonene.
7. **Dokumentasjon:** README (status og kjente begrensninger: prompten evalueres ikke formelt, og kontroll er ikke det samme som riktig innhold), `deferred-work.md` og `issues.md`.

**Avvik fra Code Map:** `test_inputkontroll.py` ble ikke utvidet. Grensekontrollen er testet gjennom API-testene for 100/101 krav og 1 000/1 001 kodepunkter i alle tre kravfeltene.

**Kontroll av testene:** fire feil ble innført midlertidig, og alle ble fanget:
- uten ny kildekontroll: 2 tester røde
- uten grensekontroll: 4 tester røde
- tidligere nedgradering glemt: 2 tester røde
- uten demosjekk: 1 test rød

Koden ble gjenopprettet (`cmp`). `PROMPTVERSJON`, prompttekstene og `versjonshasher.json` er uendret.

**Gjennomgang (steg 4, 2026-12-12):** tre agenter som bare kunne lese. Ingen funn med høy alvorlighet. R1–R10 er rettet etter godkjenning:
- **R1:** `UtkastForesporsel` krever `id` etter `KRAVID_MONSTER` (felles med AD-7, `fullmatch`), unike id-er og `tekst` som ikke er blank. Brudd gir 400. Lengden kontrolleres fortsatt i pipelinen og gir 422.
- **R2:** `ikke_oppgitt` med sitat er testet i enhets- og API-testen.
- **R3:** `MAKS_BYTE` er hevet fra 1 MiB til 4 MiB. Den største gyldige kroppen (330 000 kodepunkter, også ASCII-escapet utenfor BMP) godtas og er testet. Kommentaren og README er oppdatert.
- **R4:** sikkerhetstestene for Host, Content-Type, Origin, Sec-Fetch-Site og størrelse kjører for begge POST-rutene.
- **R5:** i demomodus gir en ugyldig kropp 400 (FastAPI validerer kroppen først), og en gyldig kropp gir 409 før inputkontrollen. Det gjelder begge rutene, er testet og gir ingen kall.
- **R6:** for mange krav meldes før et for langt kravfelt.
- **R7:** adaptertesten sjekker ett kall.
- **R8:** docstringen i grensetesten for `id` er presisert.
- **R9:** `@overload` på `behandle_rasvar`, og typeannotasjon på `kontroller_krav_grenser`.
- **R10:** kommentaren i `kildekontroll.py` er oppdatert.

**Mutasjonskontroll:** grensen på 1 MiB gjorde 2 tester røde, uten id-mønster ble 4 røde, og sitat beholdt for `ikke_oppgitt` gjorde 2 røde. Koden ble gjenopprettet (`cmp`).

**Ført som åpent punkt, ikke endret:** minstelengde på sitater (krever endring av AD-8), og at 2.5 må vise 422 `for_lang` med `felt: null`.
