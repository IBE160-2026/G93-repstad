# G93 — SMR

Gruppeprosjekt i **IBE160 Programmering med KI** ved Høgskolen i Molde, høsten 2026 (15 studiepoeng).

Repoet inneholder gruppens applikasjon og dokumentasjon av utvikling, testing og kvalitetssikring med KI.

## Medlemmer

- Syvert Moltu Repstad

## AI CV & Job Application Assistant

En lokal webapp som skal sammenligne en CV med en stillingsannonse ved hjelp av KI og hjelpe brukeren med et søknadsutkast. Appen kjører bare på din egen maskin, på `http://127.0.0.1:8000`.

> **Status:** Prosjektet er under utvikling. Foreløpig finnes bare prosjektskjelettet: appen starter, viser en forside og rapporterer modus via `GET /api/status`. Analyse, søknadsutkast og demosvar er **ikke implementert ennå**. README oppdateres når funksjonene kommer.

## Forutsetninger

- [uv](https://docs.astral.sh/uv/) versjon 0.13.10 eller nyere (`uv --version`).
- Python 3.14. Har du det ikke, laster uv det ned ved `uv sync`.
- Git.
- Ingen API-nøkkel eller betalt konto er nødvendig for å installere og starte appen.

Testet med Python 3.14.7 og uv 0.13.10 på macOS (x86_64).

## Installasjon

```bash
git clone https://github.com/IBE160-2026/G93-repstad.git
cd G93-repstad
uv sync --locked
```

`uv sync --locked` installerer nøyaktig de versjonene som står i `uv.lock`, også utviklingsverktøyene (pytest, Ruff og Playwright). Nettlesertester med Playwright finnes ikke ennå; når de kommer, beskrives det her hvordan nettleseren installeres.

## Oppstart

```bash
uv run cv-assistent
```

Åpne `http://127.0.0.1:8000` i nettleseren. Stopp appen med `Ctrl+C`.

### Demomodus og vanlig modus

| Situasjon | Modus |
|---|---|
| Ingen `ANTHROPIC_API_KEY`, eller verdien er tom eller bare mellomrom | Demomodus |
| `ANTHROPIC_API_KEY` er satt | Vanlig modus |

- **Demomodus** skal vise lagrede svar for forhåndsdefinerte testkombinasjoner, uten KI-kall. Foreløpig rapporterer appen bare at den er i demomodus; demosvarene er ikke implementert ennå.
- **Vanlig modus** skal sende CV og annonse til KI-tjenesten (Anthropic). Foreløpig rapporterer appen bare at den er i vanlig modus; KI-kall er ikke implementert ennå. Om nøkkelen er gyldig, kan først sjekkes når KI-kallene finnes.

### Aktivere vanlig modus med egen nøkkel

1. Lag en API-nøkkel i [Anthropic Console](https://console.anthropic.com/).
2. Kopier eksempelfila uten å overskrive en eksisterende `.env`:
   macOS/Linux:
   ```bash
   cp -n .env.example .env
   ```
   Windows (PowerShell):
   ```powershell
   if (-not (Test-Path .env)) { Copy-Item .env.example .env }
   ```
   Begge kommandoene kopierer bare hvis `.env` ikke finnes, slik at en eksisterende `.env` aldri overskrives. Har du allerede en `.env`, legger du heller inn linjen under i den.
3. Legg inn nøkkelen i `.env`:
   ```
   ANTHROPIC_API_KEY=din-nøkkel-her
   ```
4. Start appen på nytt.

`.env` står i `.gitignore` og skal aldri committes. Nøkkelen kan også settes som miljøvariabel i stedet for i `.env`. En miljøvariabel går foran `.env`, også når den er tom: `ANTHROPIC_API_KEY=` i miljøet gir demomodus selv om `.env` har en nøkkel. Mellomrom og linjeskift rundt nøkkelen fjernes.

### Miljøvariabler og API-nøkler

| Navn | Hemmelig | Påkrevd | Hvor den hentes |
|---|---|---|---|
| `ANTHROPIC_API_KEY` | Ja | Nei, valgfri | Anthropic Console |

Appen kjører uten nøkler, i demomodus.

## Automatiske tester og kodekontroll

```bash
uv run pytest
uv run ruff check
uv run ruff format --check
```

- Testene bruker aldri en ekte API-nøkkel. En nettverksvakt i `tests/conftest.py` stopper tilkoblinger og navneoppslag utenfor maskinen (loopback) gjennom de fire socket-funksjonene den erstatter (`connect`, `connect_ex`, `create_connection` og `getaddrinfo`). Den blokkerer ikke all mulig nettverkstrafikk, for eksempel fra underprosesser eller C-utvidelser. Den reduserer risikoen for utilsiktede eksterne kall, men er ingen absolutt garanti.
- Advarsler behandles som feil i testene. Det eneste unntaket er en midlertidig advarsel om det utdaterte `opentelemetry._logs`, som FastAPI 0.165.0 utløser ved import. Unntaket gjelder bare den meldingen og fjernes når feilen er rettet i FastAPI eller OpenTelemetry.
- Ruff kontrollerer bare prosjektkoden (`app/`, `tests/`, senere `eval/`). Unntatt er `.agents/`, `.claude/` og `_bmad/`, som er installerte BMAD-verktøy, og `_bmad-output/`, som inneholder prosjektets egne planleggings- og implementeringsdokumenter, ikke applikasjonskode.
- **Automatiske tester dokumenterer ikke KI-kvalitet.** De kontrollerer teknisk oppførsel. KI-kvaliteten vurderes separat gjennom evalueringen.

## Mappestruktur

| Mappe | Innhold |
|---|---|
| `app/` | Applikasjonskoden (`core/` faglig kjerne, `api/` HTTP-lag, `ki/` KI-tilkobling, `demo/` demomodus) |
| `web/` | Forsiden og statiske filer |
| `data/testdata/` | Fiktive CV-er og annonser (kommer senere) |
| `data/fasit/` | Fasit for evalueringen (kommer senere) |
| `data/lagrede-svar/` | Lagrede svar for demomodus (kommer senere) |
| `eval/` | Evalueringsskript og resultattabell (kommer senere) |
| `tests/` | Automatiske tester |

## Personvern

- **Appens lokale håndtering:** Appen kjører bare lokalt. Hvordan appen håndterer CV- og annonsetekst, dokumenteres her når funksjonene er implementert.
- **KI-leverandørens behandling:** I vanlig modus vil tekst sendes til Anthropic og behandles etter Anthropics egne vilkår. Dette dokumenteres nærmere når KI-kallene er implementert.
- Bruk bare fiktive testdata. Prosjektet er et studentprosjekt og gir ingen juridiske garantier.

## Kjente begrensninger

- Appen er under utvikling. Se status øverst.
- Porten er fast: 8000. Er den opptatt, starter ikke appen. Finn ut hvilken prosess som bruker porten (macOS/Linux: `lsof -i :8000`; Windows: `netstat -ano | findstr :8000`). Avslutt den bare hvis du vet hva den er og at det er trygt, og start appen på nytt.
- Foreløpig bare testet på macOS (x86_64).
