---
title: 'Story 1.1 – Teknisk spike og prosjektskjelett som starter lokalt'
type: 'feature'
created: '2026-12-10'
status: 'done'
review_loop_iteration: 0
baseline_commit: '153226c8bd588b25d940791b0510abc909e14fb6'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-1-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Repoet har ingen applikasjonskode. Flere tekniske forutsetninger i arkitekturen (pakkeoppsett for `uv run cv-assistent`, `TestClient` med bare `httpx2`, `transform_schema`, POST uten Content-Type, loggernavn, AnyIO) er ikke bekreftet i praksis.

**Approach:** Først en isolert spike i scratchpaden som bekrefter eller avkrefter forutsetningene. Resultatet føres i arkitekturens memlog. Deretter et minimalt, testet skjelett etter spine-ens kildetre: konfigurasjon, app-fabrikk, `GET /api/status`, statisk `web/`, testinfrastruktur og README.

## Boundaries & Constraints

**Always:** Følg AD-1, AD-3 (konfig), AD-5 (startmodus), AD-13 (binding, statiske filer, `/docs` av), AD-17, AD-19 og AD-20. Bruk eksakte versjoner fra AR-21. Tester skrives før koden. Bare fiktive verdier og falske nøkler i tester. `.env` committes aldri. Ved motstrid gjelder de godkjente planleggingsdokumentene (PRD, ARCHITECTURE-SPINE.md, DESIGN.md, EXPERIENCE.md og AC-ene til Story 1.1 i `epics.md`) foran `epic-1-context.md` og denne spec-fila.

**Ask First:** Hver nett- eller installasjonshandling: `uv sync` i scratchpaden, `uv lock` og `uv sync` i repoet, nedlasting av byggebackend. Hvert avvik fra spine-en som spiken avdekker, før det tas i bruk. Enhver ny avhengighet utover AR-21. Endringer i arkitektur-memloggen (teksten vises først).

**Never:** Ekte API-kall eller lesing av ekte nøkkel. Installasjon av Chromium. Porten `KIKilde`, adapteren, pipeline, inputkontroll-logikk og sikkerhetsmellomvare (Story 1.2–1.8). Påstander i README om at demofunksjonaliteten er implementert. Overskriving eller sletting av en eksisterende `.env`. Endringer i BMAD-filer. Commit og push uten egen godkjenning.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Uten nøkkel | ingen `.env`, ingen miljøvariabel | `GET /api/status` → 200 `{"modus":"demo","grenser":{"cv_min":300,"annonse_min":200,"maks":15000}}` | N/A |
| Tom nøkkel | `ANTHROPIC_API_KEY=` | modus `demo` | N/A |
| Bare mellomrom | `ANTHROPIC_API_KEY="   "` | modus `demo` (K7) | N/A |
| Nøkkel i `.env` | `.env` med falsk nøkkel | modus `vanlig`; nøkkelen er `SecretStr` og finnes ikke i noe svar | N/A |
| Nøkkel i testprosessens miljø | `ANTHROPIC_API_KEY` satt før test | autouse-fixture fjerner den; modus `demo` | N/A |
| Statisk side | `GET /` | 200, `text/html`, `web/index.html` | N/A |
| API-dokumentasjon | `GET /docs`, `/redoc`, `/openapi.json` | 404 (K8) | N/A |
| Nettverk i test | tilkobling til adresse utenfor loopback | testen feiler | nettverksvakten kaster feil |
| Loopback i test | tilkobling til `127.0.0.1` / `localhost` | tillatt | N/A |

</frozen-after-approval>

## Code Map

- `.gitignore` -- har allerede `.env`, `.env.*`, `!.env.example`, `.venv/`, cacher; endres ikke.
- `_bmad-output/planning-artifacts/architecture/architecture-AI CV & Job Application Assistant-2026-11-27/.memlog.md` -- spikeresultater føres her (punktliste, `(event)`/`(decision)`).
- `ARCHITECTURE-SPINE.md` (samme mappe) -- AD-1/3/5/13/17/19/20, «Stack», «Strukturelt utgangspunkt»; skrivebeskyttet.
- `reviews/review-tech-currency.md` (samme mappe) -- L1 (uv), L2 (pakkeoppsett), L3 (httpcore2), M1 (httpx2): forventede spikefunn.
- `README.md` -- 9 linjer i dag; utvides.
- Ingen eksisterende Python-kode eller `pyproject.toml`.

## Tasks & Acceptance

**Execution:**
- [x] Spike (scratchpad, utenfor repoet) -- isolert uv-prosjekt med AR-21-versjonene; små skript (vises før kjøring) sjekker: (1) `uv_build` med `module-name = "app"`, `module-root = ""` og `[project.scripts] cv-assistent`, (2) `TestClient` med bare `httpx2` og advarsler som feil, (3) `anthropic.transform_schema` på en foreløpig AD-7-modell offline: ingen `minLength`, `maxLength`, `minimum`, `maximum`, `pattern`, `oneOf`, `not`; alle objekter `additionalProperties: false`, (4) FastAPI 0.165-rute med Pydantic-kropp og POST uten Content-Type, (5) faktiske loggernavn etter import av `anthropic` og `httpx2`, (6) AnyIO-pluginen med asyncio-backend, (7) cp314-hjul for macOS x86_64 og at Python 3.14.7 brukes -- bekrefte U-1 før repoet endres.
- [x] `.memlog.md` -- før resultat per spikepunkt, avvik og K2-begrensningen (API-godkjenning av skjemaet verifiseres ved første godkjente utviklingskall) -- U-1 lukkes.
- [x] `pyproject.toml`, `.python-version`, `uv.lock` -- prosjekt `cv-assistent`, `requires-python = ">=3.13"`, eksakte `==`-versjoner fra AR-21 (`httpx2`, pytest, Ruff og Playwright i dev-gruppen), `[tool.uv] required-version = ">=0.13.10"`, byggebackend og skript etter spiken, enkel Ruff-konfig, pytest-markøren `browser` og `--strict-markers` -- AR-21, AR-23.
- [x] `.env.example`, `.gitattributes` -- bare `ANTHROPIC_API_KEY=`; `data/** -text` -- AD-16, AD-17.
- [x] `app/__init__.py`, `app/core/__init__.py`, `app/ki/__init__.py`, `app/demo/__init__.py`, `app/api/__init__.py` -- pakkestruktur.
- [x] `app/konfig.py` -- `Konfig(BaseSettings)`: `anthropic_api_key: SecretStr | None`, `.env` fra prosjektroten avledet fra pakkestien, UTF-8; tom eller bare mellomrom → `None`; egenskapen `modus` -- AD-3, AD-5.
- [x] `app/core/inputkontroll.py`, `app/core/kontrakt.py` -- bare grensekonstantene 300/200/15 000; modellene `Grenser` og `Status` -- AD-14, AD-20.
- [x] `app/api/ruter.py`, `app/api/main.py` -- `GET /api/status` med `response_model=Status`; `lag_app(konfig, kilde=None)` med `docs_url`, `redoc_url` og `openapi_url` satt til `None` og `web/` montert etter rutene; `start()` skriver ut `http://127.0.0.1:8000` og kjører Uvicorn på `127.0.0.1:8000` -- AD-13, AD-19, K3, K8.
- [x] `web/index.html` -- minimal side (`lang="nb"`, `charset utf-8`, tittel og overskrift; ingen inline skript eller stil).
- [x] `data/testdata/`, `data/fasit/`, `data/lagrede-svar/`, `eval/`, `web/css/`, `web/js/`, `tests/mockdata/`, `tests/browser/` -- `.gitkeep` (K6).
- [x] `tests/conftest.py` -- autouse: fjerner `ANTHROPIC_API_KEY`; nettverksvakt (blokkerer `socket.socket.connect`, `socket.socket.connect_ex`, `socket.create_connection` og `socket.getaddrinfo` utenfor loopback, unntatt tester merket `browser`); fixture som lager klient med `Konfig(_env_file=None)` og `lag_app` -- AD-19.
- [x] `tests/unit/test_avhengigheter.py` -- AST-sjekk av alle `app/core/*.py`: ingen import av `fastapi`, `anthropic`, `app.api`, `app.ki`, `app.demo`, `app.konfig`, `eval`, heller ikke som relativ import -- AD-1.
- [x] `tests/unit/test_konfig.py`, `tests/unit/test_nettverksvakt.py`, `tests/api/test_status.py`, `tests/api/test_statiske_filer.py` -- dekker hver rad i I/O-matrisen og `start()` med `uvicorn.run` byttet ut (host og port, utskrift av adressen).
- [x] `README.md` -- forutsetninger (uv ≥ 0.13.10, Python 3.14 via uv), installasjon (`uv sync`), oppstart, testkommandoer, tabell over miljøvariabler (`ANTHROPIC_API_KEY`: valgfri, hemmelig, hentes i Anthropic Console). README kan si at appen starter i demomodus uten nøkkel, men påstår ikke at demofunksjonaliteten er implementert. Personvern formuleres etter PF-12 -- NFR-14, NFR-15 (delvis), K5.

**Acceptance Criteria:**
- Gitt spike-sjekklisten, når spiken er gjennomført, så er resultatet for hvert punkt ført i memloggen, og avvik er godkjent av Syvert før bruk.
- Gitt et repo uten `.env`, når `uv run cv-assistent` kjøres, så starter serveren på `127.0.0.1:8000`, skriver ut adressen og serverer `web/index.html`.
- Gitt testoppsettet, når `uv run pytest` kjøres uten nøkkel og nett, så er alle tester grønne, og `ruff check` og `ruff format --check` er rene.
- Gitt kildetreet i spine-en, når skjelettet er laget, så finnes alle mappene og rotfilene, og `git status` viser verken `.env` eller `.venv`.

## Design Notes

- **Pakkeoppsett (forventet, bekreftes i spiken):** `uv_build` med `module-root = ""` installeres som redigerbar pakke av `uv sync`. Da peker `Path(app.__file__).parent.parent` på prosjektroten, slik at `web/` og `.env` finnes uten egen konfigurasjon. Hvis spiken viser noe annet, er reserven `uv run python -m app`. Det er et avvik og legges fram.
- **`kilde` i 1.1:** `lag_app(konfig, kilde=None)` lagrer kilden i `app.state`. Typen `KIKilde` innføres i 1.2 (K3).
- **Nettverksvakten** tillater `127.0.0.0/8`, `::1` og `localhost`. Den testes med en tilkobling til en dokumentasjonsadresse (`192.0.2.1`, RFC 5737). Ingen pakker sendes, fordi vakten stopper kallet før det går ut.
- **Avvik fra oppgavelisten (godkjent av Syvert 2026-12-10):** to ekstra testfiler (`tests/unit/test_oppstart.py`, `tests/unit/test_prosjektstruktur.py`) og `filterwarnings = ["error"]` i pytest.
- **OpenTelemetry-unntak (godkjent av Syvert 2026-12-10):** FastAPI 0.165.0 importerer det utdaterte `opentelemetry._logs` (opentelemetry-api 1.46.1, følgepakke via fastapi og anthropic) og utløser `DeprecationWarning` ved import. `pyproject.toml` har derfor `"ignore:The opentelemetry._logs module is deprecated:DeprecationWarning"` etter `"error"`. Unntaket gjelder bare denne ene meldingen; alle andre advarsler er fortsatt feil. Det fjernes når FastAPI eller OpenTelemetry har rettet det. Spike 2 fanget ikke dette fordi FastAPI ble importert før advarsler ble behandlet som feil (rettelse i memloggen).
- **Ruff-avgrensning (godkjent av Syvert 2026-12-10):** `extend-exclude = [".agents", ".claude", "_bmad", "_bmad-output"]`. `.agents/`, `.claude/` og `_bmad/` er installerte BMAD-verktøy som ikke endres. `_bmad-output/` inneholder prosjektets egne planleggings- og implementeringsdokumenter, ikke applikasjonskode. «Ruff er ren» gjelder derfor bare prosjektkoden (`app/`, `tests/`, senere `eval/`).
- **Etter gjennomgang i steg 4 (godkjent av Syvert 2026-12-10):** nøkkelen renses for mellomrom foran og bak; `.env` leses som `utf-8-sig` (med eller uten BOM); en miljøvariabel går foran `.env`, også når den er tom (gir demomodus – bevisst, ikke `env_ignore_empty`); oppstartsteksten sier «Starter … på» fordi Uvicorn selv bekrefter at serveren lytter; nettverksvakten godtar `localhost` uansett store/små bokstaver og med avsluttende punktum, men ikke tom vert eller `ip6-localhost`; målrettede LF-regler i `.gitattributes`, forankret til prosjektfilene.
- **Kjente begrensninger ved testene:**
  - Nettverksvakten erstatter fire socket-funksjoner i testprosessen. Den dekker ikke underprosesser, C-utvidelser med egne forbindelser eller andre lavnivå-API-er. Den reduserer risiko, men er ingen garanti.
  - Beskyttelsen av nøkkelen i testene forutsetter at testene bruker fixturene (`_env_file=None`). Kontrollen av at nøkkelen ikke vises, gjelder `repr`, `str`, JSON-dump og svarene fra de testede rutene. Logger og feilsvar kontrolleres i Story 1.8.
  - Importkontrollen (AD-1) er statisk (AST). Den fanger direkte, relative og `from app import modul`-importer, `importlib` og `__import__`/`import_module`, men ikke indirekte importer via tillatte moduler eller kode som kjøres fra tekst. Den håndhever lagdelingen og er ikke en fullstendig sikkerhetskontroll.
  - `test_bare_konfig_leser_miljoet` er et tekstsøk etter kjente mønstre, ikke en fullstendig analyse eller sikkerhetskontroll.
  - Testene viser teknisk oppførsel for Story 1.1. De sier ingenting om KI-kvalitet (PF-15).

## Verification

**Commands:**
- `uv run pytest` -- forventet: alle tester grønne, ingen hoppet over
- `uv run ruff check` og `uv run ruff format --check` -- forventet: ingen funn
- `uv run cv-assistent` med `curl -s http://127.0.0.1:8000/api/status` -- forventet: `{"modus":"demo",…}`; deretter stopp av serveren

**Manual checks:**
- Isolert kontroll av `.env` i prosjektroten. Finnes det allerede en `.env`, avbrytes kontrollen uten endringer, og dette rapporteres. Ellers lages fila med `noclobber` (overskriver aldri) og en falsk nøkkel. `/api/status` skal gi `"vanlig"`, og nøkkelen skal ikke finnes i svaret. Etterpå slettes fila bare hvis innholdet er nøyaktig det som ble skrevet. De automatiske testene bruker bare `.env`-filer i `tmp_path`.
- `git status` viser ikke `.env`, `.venv` eller cacher.

## Suggested Review Order

**App-fabrikk og oppstart**

- Inngangspunktet: én fabrikk; dokumentasjon av, `web/` montert etter `/api`.
  [`main.py:15`](../../app/api/main.py#L15)

- Statiske filer sist, så de aldri skygger API-rutene (AD-13).
  [`main.py:31`](../../app/api/main.py#L31)

- Fast binding til 127.0.0.1:8000; Uvicorn bekrefter selv at den lytter.
  [`main.py:35`](../../app/api/main.py#L35)

- Kommandoen `cv-assistent` kobles til `start()` via pakkeoppsettet.
  [`pyproject.toml:17`](../../pyproject.toml#L17)

**Konfigurasjon og startmodus**

- Eneste sted som leser miljø og `.env` (AD-3); prioritet dokumentert i docstring.
  [`konfig.py:24`](../../app/konfig.py#L24)

- Nøkkel renses; tom eller bare mellomrom blir `None` → demomodus (K7).
  [`konfig.py:33`](../../app/konfig.py#L33)

- `.env` finnes via pakkestien; forutsetter redigerbar installasjon (deferred D1).
  [`konfig.py:20`](../../app/konfig.py#L20)

**API-kontrakt**

- `GET /api/status` gir modus og grenser, aldri nøkkelen.
  [`ruter.py:11`](../../app/api/ruter.py#L11)

- Frosne kontraktmodeller uten ekstra felter (AD-20).
  [`kontrakt.py:18`](../../app/core/kontrakt.py#L18)

- Grensene er bare konstanter i 1.1; logikken kommer i 1.3.
  [`inputkontroll.py:7`](../../app/core/inputkontroll.py#L7)

**Testinfrastruktur (AD-19)**

- Nettverksvakt: fire socket-funksjoner, loopback-avgrensning bevisst snever.
  [`conftest.py:32`](../../tests/conftest.py#L32)

- Fjerner nøkkelen fra testprosessen før hver test.
  [`conftest.py:50`](../../tests/conftest.py#L50)

- Klientfabrikk uten `.env`, lukker klientene etter testen.
  [`conftest.py:91`](../../tests/conftest.py#L91)

- Lagdelingen i kjernen håndheves statisk; ikke en sikkerhetskontroll.
  [`test_avhengigheter.py:17`](../../tests/unit/test_avhengigheter.py#L17)

**Tester for oppførsel**

- Prioritet miljø foran `.env`, også tom verdi (bevisst valg).
  [`test_konfig.py:84`](../../tests/unit/test_konfig.py#L84)

- Nøkkelen finnes ikke i kropp eller headere på testede ruter.
  [`test_status.py:44`](../../tests/api/test_status.py#L44)

- Installert kommando peker faktisk på `start()`.
  [`test_oppstart.py:30`](../../tests/unit/test_oppstart.py#L30)

- API-dokumentasjon av og ukjente `/api`-stier gir 404.
  [`test_statiske_filer.py:14`](../../tests/api/test_statiske_filer.py#L14)

**Konfigurasjon og dokumentasjon**

- Advarsler er feil; ett snevert, midlertidig OpenTelemetry-unntak (deferred D4).
  [`pyproject.toml:54`](../../pyproject.toml#L54)

- Ruff bare på prosjektkoden; BMAD-verktøy og egne dokumenter unntatt.
  [`pyproject.toml:44`](../../pyproject.toml#L44)

- LF-regler forankret til prosjektfilene; `data/` byte for byte.
  [`.gitattributes:6`](../../.gitattributes#L6)

- README beskriver bare det som virker; demo og KI merket som ikke implementert.
  [`README.md:11`](../../README.md#L11)
