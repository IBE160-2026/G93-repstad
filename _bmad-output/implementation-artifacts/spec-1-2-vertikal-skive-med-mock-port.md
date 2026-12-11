---
title: 'Story 1.2 – Vertikal skive: én analyse ende til ende med mock-port'
type: 'feature'
created: '2026-12-11'
status: 'done'
review_loop_iteration: 0
baseline_commit: '946cd836c8a8a822ae5a108ab63cf80426a8ed56'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-1-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Skjelettet fra Story 1.1 har ingen analyseflyt. Det er ikke bevist at nettleser, API, pipeline og port passer sammen. Uten det er det risikabelt å bygge bredden (U-2).

**Approach:** Én vertikal skive med mock-port. KI-skjemaene (AD-7) og API-kontrakten (AD-20), porten `KIKilde`, `behandle_rasvar` med trinn 1, 2 og 4 (AD-4), `POST /api/analyse`, en minimal frontend etter AD-18, en kontrollert nettlesertest og `tests/utviklingsserver.py`. Story-en er en teknisk milepæl og oppfyller ingen FR alene.

## Boundaries & Constraints

**Always:**
- Følg AD-1, AD-3, AD-4, AD-5, AD-6, AD-7, AD-10, AD-18, AD-19 og AD-20 nøyaktig. Skriv tester før koden.
- Tester og utviklingsserveren bruker bare `Konfig(_env_file=None, anthropic_api_key="sk-ant-falsk-…")` og en eksplisitt innsatt mock-port. Ekte nøkkel leses aldri, og ingen Anthropic-klient opprettes.
- Bare fiktive data. Feilsvar inneholder aldri brukertekst eller rå inndata.
- Grensene 100 krav og 1 000 tegn er foreløpige fram til evalueringen.
- Kildekontrollen (AD-8, trinn 3) er ikke implementert før Story 1.4. Story 1.2 oppfyller derfor ikke FR-6 eller kravene til kildevalidering.
- Ved motstrid gjelder de godkjente planleggingsdokumentene foran denne fila.

**Ask First:**
- Nedlasting av Chromium (`uv run playwright install chromium`).
- Enhver ny avhengighet.
- Ethvert avvik fra spine-en eller kildetreet, også hvis porten ikke kan typesikres som beskrevet.
- Hvis nettverksvakten ikke kan gjelde nettlesertesten.
- Endringer i memloggen eller planleggingsdokumentene.

**Never:**
- Ekte KI-kall, `app/ki/anthropic_kilde.py` og `prompts.py` (Story 1.6).
- `transform_schema`-test og hashtest (1.6).
- Inputkontroll-logikk (1.3) og kildekontroll (1.4).
- Sikkerhetsmellomvare, logging, `Cache-Control` (1.8) og grensesnitt for feil (1.7).
- CSS, designtokens, personvernboks, tegnteller og tabeller (1.3 og 1.5).
- Mock-port som modus i appen.
- Midlertidige snarveier rundt personvernbekreftelsen, for eksempel `bekreftet: true` som standard, et flagg eller en URL-parameter.
- Global eksponering av tilstanden.
- Commit eller push uten godkjenning.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Gyldig analyse | Vanlig modus, mock-råsvar `end_turn`, `med_utkast: true` | 200 `Analyseresultat`: `soknadsutkast` er en streng, `antall_nedgradert` = 0, `metadata.kilde = "ki"`. `ValidertKrav` har `kildehenvisning_ubekreftet = false`. `Forslag` har ikke `cv_grunnlag`. | N/A |
| Uten utkast | `med_utkast: false`, skjema `AnalysesvarUtenUtkast` | 200, `soknadsutkast: null` | N/A |
| Feil svarstatus | `stop_reason` er `max_tokens`, `null` eller en ukjent verdi | `ufullstendig_svar`. Råsvaret er uendret. | 502 `{feil:[{type:"ufullstendig_svar",felt:null,grense:null,lengde:null}]}` |
| Skjemabrudd | Ugyldig JSON, ekstra felt, ugyldig enum eller id, dobbel id, blankt påkrevd tekstfelt, `type` eller `cv_grunnlag` mangler, `krav_ider` er tom eller viser til en ukjent id, mer enn 100 krav, kravfelt over 1 000 tegn | `ufullstendig_svar`. Råsvaret er uendret. | 502 som over |
| Lovlige grensetilfeller | Tom `krav` og tom `forslag`, eller dekket krav uten eller med tom kildehenvisning | Gyldig (det sistnevnte nedgraderes først i 1.4) | N/A |
| Demomodus | Ingen nøkkel | Porten kalles ikke | 409 `ikke_tilgjengelig_i_demo` |
| Vanlig modus uten port (midlertidig til 1.6) | `uv run cv-assistent` med nøkkel, `kilde=None` | Ingen kall | 500 `intern_feil` |
| Ugyldig forespørsel | Manglende felt, feil type, ugyldig JSON eller ingen Content-Type, med en kjenningsstreng i `cv` | Porten kalles ikke. Svaret inneholder verken kjenningsstrengen eller `input`. | 400 `ugyldig_foresporsel` |
| Feil fra porten | Mock-porten kaster `KIFeil("tjenestefeil")` | Typen sendes videre | Status etter AD-10 (her 502) |

</frozen-after-approval>

## Code Map

- `app/api/main.py:15` -- `lag_app(konfig, kilde: object | None)` lagrer `app.state.kilde`. Typen strammes til `KIKilde | None` (K3 fra 1.1). `start()` sender ingen kilde.
- `app/api/ruter.py:11` -- mønsteret fra `/api/status` (`response_model` fra kontrakten, verdier fra `request.app.state`).
- `app/core/kontrakt.py` -- frosne modeller med `extra="forbid"`. Utvides med AD-20-formene.
- `app/core/inputkontroll.py` -- har bare grensekonstantene. Få nye konstanter: `MAKS_KRAV = 100` og `MAKS_KRAVFELT = 1000`.
- `app/konfig.py:39` -- `modus` er `"vanlig"` når det finnes en nøkkel. Bestemmer 409 (AD-5).
- `tests/conftest.py` -- `lag_klient(nokkel, konfig)` sender i dag `None` som kilde. Utvides med `kilde`. Nettverksvakten hopper over markøren `browser` (deferred D2).
- `tests/unit/test_avhengigheter.py` -- AST-sjekken teller alle importer, også under `TYPE_CHECKING`. Kjernen kan derfor ikke importere `app.ki`.
- `web/index.html` -- minimal side, utvides.
- `pyproject.toml` -- markøren `browser`. Playwright og pytest-playwright er installert, men ikke Chromium (`~/Library/Caches/ms-playwright` finnes ikke).
- EXPERIENCE.md, faste tekster og mockup `key-start.html` -- etikettene «CV-tekst» og «Annonsetekst», plassholdertekstene, knappen «Analyser» og overskriften «2 Kravanalyse».

## Tasks & Acceptance

**Execution:**
- [x] `tests/mockdata/analysesvar_med_utkast.json`, `tests/mockdata/analysesvar_uten_utkast.json` og `tests/mockdata/fiktiv_cv.txt` / `fiktiv_annonse.txt` -- fiktivt, gyldig råsvar med 3–4 krav (begge kravtyper og alle tre statuser), 1–2 forslag og fiktiv CV- og annonsetekst.
- [x] `tests/mockkilde.py` -- `MockKilde` med samme to `async`-metoder som `KIKilde`. Returnerer et konfigurert `Rasvar` (råtekst lest uendret fra fila, `modell="mock"`, `promptversjon="mock"`, `skjemaversjon=SKJEMAVERSJON`, ellers `"ukjent"`) eller kaster en konfigurert `KIFeil`. Registrerer kall. `lag_soknadsutkast` feiler testen hvis den brukes.
- [x] `tests/unit/test_modeller.py`, `tests/unit/test_pipeline.py`, `tests/unit/test_port.py` -- tester først. Dekker matriseradene på enhetsnivå. Kontrollerer at råsvaret er likt før og etter. Kontrollerer at `MockKilde` stemmer med `KIKilde` (`isinstance` med `runtime_checkable`, og like metodenavn, parametre og `async` via `inspect`).
- [x] `app/core/feil.py` -- `Feiltype` (`Literal` med alle typene i AD-10 unntatt `server_utilgjengelig`), `HTTP_STATUS` (type → status) og én `KIFeil(Exception)` med `type`, `felt`, `grense` og `lengde`. Unntaksteksten er bare typen.
- [x] `app/core/modeller.py` -- `SKJEMAVERSJON = "v1"`. `Annonsekrav`, `Forbedringsforslag`, `AnalysesvarMedUtkast`, `AnalysesvarUtenUtkast` og `Soknadsutkastsvar` i streng modus med `extra="forbid"` og alle reglene i AD-7. Grensene hentes fra `inputkontroll`.
- [x] `app/core/kontrakt.py` -- legg til `AnalyseForesporsel`, `Analyseresultat`, `ValidertKrav`, `Forslag`, `Metadata`, `Rasvar`, `Feilelement` og `Feilsvar` etter AD-20. `UtkastForesporsel`, `Utkastresultat` og demoformene venter til de trengs.
- [x] `app/core/pipeline.py` -- `behandle_rasvar(rasvar, cv, skjema, metadata)`: trinn 1 (hvitliste `end_turn`), trinn 2 (`skjema.model_validate_json`, og `ValidationError`/`ValueError` gir `KIFeil("ufullstendig_svar")` uten originalteksten) og trinn 4 (nytt `Analyseresultat`). Plassen for trinn 3 markeres med en kommentar om Story 1.4. `async kjor_analyse(port, foresporsel)`: velger skjema etter `med_utkast`, kaller `port.analyser`, bygger `Metadata` (`kilde="ki"`, modell, promptversjon og skjemaversjon fra `Rasvar`, `dato` = dagens dato) og kjører `behandle_rasvar`. `port` har ikke typeannotasjon. Docstringen viser til `KIKilde` (se Design Notes).
- [x] `app/ki/port.py` -- `@runtime_checkable class KIKilde(Protocol)` med `async analyser(cv, annonse, med_utkast) -> Rasvar` og `async lag_soknadsutkast(cv, annonse, krav) -> Rasvar`. Importerer bare fra `app.core`.
- [x] `app/api/feilbehandler.py` -- `feilsvar(type) -> JSONResponse` etter AD-10. Behandlere for `KIFeil` og for `RequestValidationError`. Den siste gir 400 `ugyldig_foresporsel` uten `input`, `detail` eller annen inndata. Registreres i `lag_app`.
- [x] `app/api/ruter.py`, `app/api/main.py` -- `POST /api/analyse` (`response_model=Analyseresultat`). Gir 409 i demomodus. Gir 500 `intern_feil` når `kilde` er `None`, med en docstring om at dette er midlertidig til Story 1.6. Ellers kalles `kjor_analyse`. `lag_app(konfig, kilde: KIKilde | None = None)`.
- [x] `tests/conftest.py` -- `lag_klient(..., kilde=None)` og en fixture for falsk nøkkel. `MockKilde` lages direkte i testene (se Design Notes).
- [x] `tests/api/test_analyse.py` -- matriseradene på API-nivå: AD-20-formen med nøyaktige nøkler, porten kalt én gang med riktige argumenter, ingen kall ved 400, 409 og 500, og regresjonstest for at ugyldige forespørsler ikke gjengir kjenningsstrengen eller rå inndata.
- [x] `web/index.html`, `web/js/tekster.js`, `web/js/state.js`, `web/js/api.js`, `web/js/render/kravanalyse.js`, `web/js/main.js` -- Siden har to merkede `<textarea>` og «Analyser». Seksjonen «2 Kravanalyse» er skjult til første resultat og viser kravene som liste med `textContent`.
  - `state.js` eksporterer bare funksjoner: `hentTilstand()` (dyp kopi), `abonner()` og handlingene. Tilstanden har formen i AD-18, med `bekreftet: false` og ingen handling som setter den. `startAnalyse()` er eneste inngang til et analysekall og returnerer `null` når noe pågår. Story 1.3 legger bekreftelsessjekken her.
  - `api.js` er eneste `fetch`, med fristen 70 s som eksportert og overstyrbar konstant. Svar som ikke kan tolkes, gir `server_utilgjengelig`.
  - `med_utkast` er `utkast === null`. `analysert_input` settes bare i `analyseFullfort` til nøyaktig den teksten som ble sendt.
  - Ingen inline skript eller stil, og ingen `innerHTML`.
- [x] `tests/unit/test_frontend_struktur.py` -- statisk: `fetch(` finnes bare i `api.js`, og `state.js` eksporterer bare funksjoner.
- [x] `tests/browser/conftest.py` -- se Design Notes.
- [x] `tests/browser/test_vertikal_skive.py` -- én test. Importerer `state.js` i siden. Kontrollerer at nøklene er lik AD-18 og at `analysert_input` er `null`. Fyller feltene og trykker «Analyser». Kravtekstene vises. `analysert_input` er lik den sendte teksten. Mock-porten er kalt én gang med `med_utkast=True`.
- [x] `tests/utviklingsserver.py` -- egen kommando (`uv run python tests/utviklingsserver.py`), atskilt fra `start()`. Banner: «UTVIKLINGSSERVER – MOCK-PORT, INGEN KI-KALL, IKKE EN MODUS I APPEN». Falsk nøkkel, `_env_file=None` og `MockKilde`. `127.0.0.1:8000`.
- [x] `tests/unit/test_utviklingsserver.py` -- med `uvicorn.run` byttet ut: kilden er `MockKilde`, nøkkelen er falsk, verten er `127.0.0.1`, og banneret skrives ut.
- [x] `README.md` -- utviklingsserveren, at `/api/analyse` i vanlig modus gir `intern_feil` fram til Story 1.6, og at kildekontrollen ikke finnes før Story 1.4.

**Acceptance Criteria:**
- Gitt `app/core/modeller.py`, når skjemaene er laget, så finnes de fem modellene med feltene, enumene, id-mønsteret og reglene i AD-7, og `SKJEMAVERSJON` er satt.
- Gitt mock-råsvar med feil svarstatus eller skjemabrudd, når `behandle_rasvar` kjøres, så blir resultatet `ufullstendig_svar`, og råsvaret er uendret.
- Gitt et gyldig mock-råsvar og `med_utkast: true`, når `POST /api/analyse` kalles, så svarer API-et med et `Analyseresultat` etter AD-20.
- Gitt at siden er åpnet mot mock-porten, når brukeren kjører en analyse, så vises kravene som tekst, og `analysert_input` settes bare etter vellykket analyse.
- Gitt frontendkoden, så har `state.js` formen i AD-18, bare handlingene endrer den, og `api.js` er eneste `fetch`.
- Gitt `tests/utviklingsserver.py`, når den startes, så kjører appen med mock-port, tydelig merket, uten ekte nøkkel og uten KI-kall, og den er ikke en modus i appen.
- Gitt nettlesertesten, når den er ferdig, så er serveren stoppet og porten ledig.

## Spec Change Log

## Design Notes

- **Epic-konteksten** brukes selv om memloggen er nyere (godkjent av Syvert 2026-12-11), som et bevisst avvik fra gyldighetsregelen i workflowen. De nyere postene (10.12: spike 1–7, rettelse av Spike 2 og følgepakker) bekrefter spine-en og endrer ingen regel. Spike 4 bekrefter at standardsvaret 422 gjengir kroppen, og det er grunnen til feilbehandleren her. Spike 3 gjelder Story 1.6.
- **Typesikkerhet for porten (punkt 2).** Kjernen kan ikke importere `app.ki`, heller ikke under `TYPE_CHECKING`: AST-sjekken teller det, og det ville snudd avhengigheten. En protokoll nummer to i `core` bryter med «porten er én `typing.Protocol`» (AD-1). Prosjektet har ingen statisk typekontroll, og en slik kontroll ville vært en ny avhengighet.
  - Løsningen: `KIKilde` ligger i `app/ki/port.py` som `runtime_checkable`. `app/api` annoterer `kilde: KIKilde | None`. Kjernen bruker porten strukturelt.
  - `test_port.py` kontrollerer at mock-porten har samme signaturer som protokollen. `runtime_checkable` kontrollerer bare at metodenavnene finnes, derfor også `inspect`-sjekken.
  - Ingen arkitekturendring.
- **1 000-tegnsgrensen.** AD-7 og AD-14 sier «kravfelt», men nevner ikke enkeltfelt. Grensen gjelder derfor alle tekstfeltene i `Annonsekrav`: `id`, `tekst` og `kildehenvisning` (når den ikke er `null`). Enum-feltene har faste verdier. Tegn telles som Unicode-kodepunkter (`len`). Brudd gir `ufullstendig_svar` (AD-14). Det gir ikke nedgradering.
- **Midlertidig fram til Story 1.6:** `start()` sender ingen port. Med nøkkel gir `/api/analyse` derfor 500 `intern_feil` uten noe kall. Dette står i docstringen og i README.
- **Nettlesertestens fixture** (løser deferred D2):
  - Uvicorn kjører med `lag_app(falsk-nøkkel-konfig, MockKilde)` i en tråd på `127.0.0.1` med ledig port (port 0, faktisk port lest etter oppstart).
  - Konteksten har `service_workers="block"`. `context.route("**/*")` slipper bare gjennom URL-er med testserverens eksakte opphav (`http://127.0.0.1:<port>`) og avbryter alle andre.
  - Etter testen: `server.should_exit = True`, deretter `join(timeout)`. Testen feiler hvis tråden lever, og kontrollerer at porten er ledig.
  - Python-nettverksvakten skal også gjelde `browser`. Unntaket fjernes hvis Playwright fungerer med den. Hvis ikke: Ask First.
  - Begrensninger dokumenteres i docstringen: Chromiums egen bakgrunnstrafikk utenfor siden, WebSocket og Playwright-driverens underprosess dekkes ikke av rutekontrollen eller Python-vakten.
- **Bekreftelsen (Story 1.3).** Alle analysekall går gjennom `startAnalyse()`, så sjekken som legges inn der i Story 1.3, dekker også «Prøv igjen» (1.7). I Story 1.2 er knappen aktiv fordi boksen ikke finnes ennå. Det finnes ingen kodevei som setter `bekreftet`.
- **Tekniske tilpasninger under implementeringen (steg 3, 2026-12-11):**
  - `tests/loopback.py`: loopback-sjekken er flyttet ut av `tests/conftest.py` uten endret oppførsel. `tests/browser/conftest.py` heter også `conftest`, og `from conftest import …` i `test_nettverksvakt.py` traff da feil fil.
  - Nettlesertestene kjøres sist. **Midlertidig teknisk løsning** (permanent oppfølging i `deferred-work.md`). Playwrights synkrone API holder en asyncio-løkke i gang i hovedtråden resten av økten, og asynkrone AnyIO-tester etter den feilet. Etter gjennomgangen (R1) sorteres det i `pytest_collection_finish`, slik at også `--ff` og `--nf` respekteres. Tester med nettleserfixturer regnes også som nettlesertester.
  - Python-nettverksvakten gjelder nå også nettlesertestene. Unntaket for markøren `browser` er fjernet, og testen er grønn med vakten på.
- **Rettelser etter gjennomgangen i steg 4 (R1–R13, godkjent av Syvert 2026-12-11):**
  - Porten kontrolleres med `connect_ex` i stedet for `bind`, som tåler `TIME_WAIT` (R2).
  - Trinn 4 sammenlignes verdi for verdi med mockdataene (R3).
  - Nettlesertesten dekker feilveien, en vellykket analyse og en ny analyse (R4).
  - Rutekontrollen testes mot `127.0.0.2`, og Python-vakten testes i en nettlesertest (R5, R6).
  - `HTTP_STATUS` er lik `Feiltype`, og `felt` er begrenset (R7).
  - Ukjent svarform gir `server_utilgjengelig` (R8).
  - Et utkast lages bare ved `med_utkast` (R9).
  - Hver test får sin egen `MockKilde` (R10).
  - Den falske nøkkelen er samlet i `tests/mockkilde.py` (R11).
  - Dokumentasjonen er rettet (R12), og eksportsjekken strammet inn (R13).
  - Avvik fra oppgavelisten: det finnes ingen `MockKilde`-fixture. Testene lager mock-porten direkte, slik at hver test kan styre den.
- **Sluttkontroll (godkjent av Syvert 2026-12-11):** `harAnalyseform()` i `api.js` tåler alle JSON-verdier uten unntak. Regresjonstesten `tests/browser/test_api_svarform.py` dekker `null`, tall, tekst, bool, liste, objekter med feil form, ugyldig JSON og tom kropp.
- **Mockdata er ikke KI-svar.** Mock-porten gir `metadata.kilde = "ki"` fordi den går gjennom den samme flyten som vanlig modus, men `modell` og `promptversjon` er `"mock"`. Mockdataene er fiktive, skrevet for hånd og bare til teknisk testing. De skal aldri brukes som KI-genererte svar, verken i den formelle evalueringen, i resultattabellen eller som lagrede demosvar (AD-15, AD-16).

## Verification

**Commands:**
- `uv run --offline --locked --no-sync pytest -m "not browser"` -- forventet: alt grønt, ingen hoppet over
- `uv run --offline --locked --no-sync pytest -m browser` -- forventet: grønt (etter godkjent nedlasting av Chromium)
- `uv run --offline --locked --no-sync ruff check` og `ruff format --check` -- forventet: ingen funn

**Automatisk nettlesertest (gjennomført):** `tests/browser/` kjører analysen i Chromium mot testserveren med mock-port: en mislykket, en vellykket og en ny analyse, rutekontroll, Python-vakt og svarform. Grønt 2026-12-11.

**Manual checks (gjennomført 2026-12-11, bare API, ingen manuell nettlesertest):**
- Utviklingsserveren ble startet med `env -u ANTHROPIC_API_KEY` og `--offline --locked --no-sync` på `127.0.0.1:8000` og viste banneret. Med curl (`--noproxy '*'`, tidsfrister) ga `GET /api/status` HTTP 200 med `modus: vanlig`, og `POST /api/analyse` ga HTTP 200 med verdier lik mockdataene (kontrollert med `jq`). Prosessidentiteten ble kontrollert før SIGTERM. Både `uv` og serverprosessen avsluttet, og port 8000 var ledig etterpå. `lsof` mens serveren kjørte, viste bare `127.0.0.1:8000 (LISTEN)`. Det er et øyeblikksbilde, ikke et bevis på at ingen trafikk gikk ut.
- `git status` viser verken `.env` eller cacher.

## Suggested Review Order

**Inngang: én analyse gjennom API-et**

- Ruten: demomodus når aldri porten; uten port midlertidig `intern_feil` til 1.6.
  [`ruter.py:26`](../../app/api/ruter.py#L26)

- Porten settes inn i fabrikken; feilbehandlerne registreres før rutene.
  [`main.py:17`](../../app/api/main.py#L17)

**Pipeline (AD-4)**

- Eneste vei fra råsvar til resultat; trinn 1, 2 og 4.
  [`pipeline.py:40`](../../app/core/pipeline.py#L40)

- Hvitliste: bare `end_turn` går videre, også `None` avvises.
  [`pipeline.py:48`](../../app/core/pipeline.py#L48)

- `ValidationError` kastes aldri videre; den inneholder inndata (AD-12).
  [`pipeline.py:31`](../../app/core/pipeline.py#L31)

- Plassen for kildekontrollen; FR-6 er ikke oppfylt før 1.4.
  [`pipeline.py:54`](../../app/core/pipeline.py#L54)

- Porten brukes strukturelt; kjernen importerer ikke `app.ki` (AD-1).
  [`pipeline.py:84`](../../app/core/pipeline.py#L84)

**Skjemaer og kontrakt (AD-7, AD-20)**

- Id-mønster og 1 000-tegnsgrense i én type.
  [`modeller.py:36`](../../app/core/modeller.py#L36)

- Unike id-er og krysshenvisninger fra forslag til krav.
  [`modeller.py:68`](../../app/core/modeller.py#L68)

- Felles grenser for KI-svar og senere `/api/soknadsutkast`; foreløpige.
  [`inputkontroll.py:13`](../../app/core/inputkontroll.py#L13)

- Streng forespørsel: ingen ekstra felt eller typekonvertering.
  [`kontrakt.py:36`](../../app/core/kontrakt.py#L36)

- Råsvaret som frossen modell; ukjente verdier er `"ukjent"`.
  [`kontrakt.py:88`](../../app/core/kontrakt.py#L88)

- Porten: én `runtime_checkable` Protocol med to asynkrone operasjoner.
  [`port.py:14`](../../app/ki/port.py#L14)

**Feil (AD-10)**

- Én unntaksklasse; teksten er bare typen, felt begrenset.
  [`feil.py:46`](../../app/core/feil.py#L46)

- Valideringsfeil blir 400 uten `input` eller `detail`.
  [`feilbehandler.py:31`](../../app/api/feilbehandler.py#L31)

**Frontend (AD-18)**

- Én privat tilstand med AD-18-formen; bare handlingene endrer den.
  [`state.js:5`](../../web/js/state.js#L5)

- Eneste inngang til analysekall; bekreftelsessjekken legges her i 1.3.
  [`state.js:56`](../../web/js/state.js#L56)

- `analysert_input` settes bare her; utkast bare når det ble bedt om.
  [`state.js:71`](../../web/js/state.js#L71)

- Eneste `fetch`; frist, ugyldig JSON og ukjent form gir faste feiltyper.
  [`api.js:16`](../../web/js/api.js#L16)

- Kravtekst settes alltid med `textContent`.
  [`kravanalyse.js:13`](../../web/js/render/kravanalyse.js#L13)

**Testinfrastruktur og vern (AD-19)**

- Nettlesertester sist: midlertidig løsning, varig oppfølging i deferred-work.
  [`conftest.py:44`](../../tests/conftest.py#L44)

- Testserver i tråd; stopp og ledig port kontrolleres etter testen.
  [`conftest.py:72`](../../tests/browser/conftest.py#L72)

- Bare testserverens eksakte opphav; service workers blokkert.
  [`conftest.py:104`](../../tests/browser/conftest.py#L104)

- Rutekontroll og Python-vakt bevist med kontrollerte adresser.
  [`test_nettverksvern.py:27`](../../tests/browser/test_nettverksvern.py#L27)

- Mock-porten: styrbar, registrerer kall, nytt unntak per kall.
  [`mockkilde.py:40`](../../tests/mockkilde.py#L40)

- Utviklingsserveren: atskilt fra `start()`, falsk nøkkel, mock-port.
  [`utviklingsserver.py:23`](../../tests/utviklingsserver.py#L23)

**Tester for oppførsel**

- Ende til ende: feil, vellykket og ny analyse i nettleseren.
  [`test_vertikal_skive.py:35`](../../tests/browser/test_vertikal_skive.py#L35)

- Ugyldige forespørsler gjengir ikke kjenningsstreng eller inndata.
  [`test_analyse.py:137`](../../tests/api/test_analyse.py#L137)

- Trinn 4 sammenlignes verdi for verdi med mockdataene.
  [`test_pipeline.py:42`](../../tests/unit/test_pipeline.py#L42)

- Mock-porten har samme signaturer som `KIKilde`.
  [`test_port.py:45`](../../tests/unit/test_port.py#L45)

**Dokumentasjon**

- README: utviklingsserver, midlertidig `intern_feil` og manglende kildekontroll.
  [`README.md:58`](../../README.md#L58)
