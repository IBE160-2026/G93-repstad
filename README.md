# G93 — SMR

Gruppeprosjekt i **IBE160 Programmering med KI** ved Høgskolen i Molde, høsten 2026 (15 studiepoeng).

Repoet inneholder gruppens applikasjon og dokumentasjon av utvikling, testing og kvalitetssikring med KI.

## Medlemmer

- Syvert Moltu Repstad

## AI CV & Job Application Assistant

En lokal webapp som skal sammenligne en CV med en stillingsannonse ved hjelp av KI og hjelpe brukeren med et søknadsutkast. Appen kjører bare på din egen maskin, på `http://127.0.0.1:8000`.

> **Status:** Prosjektet er under utvikling. Appen starter, rapporterer modus via `GET /api/status`, og én analyse kan kjøres ende til ende **bare mot en mock-port** i tester og i utviklingsserveren (se under). Seksjon 1 har tegnteller, lengdekontroll (i nettleseren og på serveren) og personvernbekreftelse. Bekreftelsen er ikke et juridisk samtykke og lagres bare i minnet. Kildekontrollen (AD-8) er implementert: et krav vises bare som dekket når sitatet står i CV-teksten. Det bekrefter bare at teksten står der, ikke at den er faglig relevant eller sann. Kravanalysen vises i to tabeller (skal-krav og ønskede kvalifikasjoner) med statusforklaring, statusmerker, lastetilstand og fokus etter første analyse. Anthropic-adapteren (`app/ki/anthropic_kilde.py`) og promptene (`app/ki/prompts.py`) er implementert og testet med falsk klient, men **ennå ikke prøvd med en ekte nøkkel**. Feil ved analyse vises i en varselboks med «Prøv igjen» og «Lukk»; teksten og resultatene beholdes, og uventede feil i API-et gir et sanert feilsvar uten logging av unntaket. Ved ugyldig API-nøkkel vises foreløpig bare «Lukk» (overgang til demomodus kommer i Story 3.6). Søknadsutkast i grensesnittet og demosvar er **ikke implementert ennå**. README oppdateres når funksjonene kommer.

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

`uv sync --locked` installerer nøyaktig de versjonene som står i `uv.lock`, også utviklingsverktøyene (pytest, Ruff og Playwright). Nettlesertestene trenger i tillegg Chromium, som lastes ned én gang (krever nett, legges utenfor repoet):

```bash
uv run playwright install chromium
```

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
- **Vanlig modus** skal sende CV og annonse til KI-tjenesten (Anthropic). KI-kall er ikke implementert ennå: fram til Anthropic-adapteren finnes, svarer `POST /api/analyse` i vanlig modus med feiltypen `intern_feil` uten å kontakte noen tjeneste. Om nøkkelen er gyldig, kan først sjekkes når KI-kallene finnes.

### Utviklingsserver med mock-port (bare for utvikling)

```bash
uv run python tests/utviklingsserver.py
```

Starter appen på `http://127.0.0.1:8000` med en mock-port som svarer med fiktive data fra `tests/mockdata/`. Den er tydelig merket i terminalen, bruker en falsk nøkkel, leser verken miljøet eller `.env`, gjør ingen KI-kall og er ikke en modus i appen. Analysen vises i to kravtabeller med statusmerke og sitat. Kildekontrollen kjører også på mock-svarene, så et sitat som ikke står i CV-teksten, vises som «Ikke oppgitt» med advarsel. Mock-svarene er skrevet for hånd til teknisk testing. De er merket `metadata.kilde = "ki"` fordi de går gjennom samme flyt som vanlig modus, med `modell` og `promptversjon` lik `"mock"`. De er ikke KI-genererte svar og skal aldri inngå i evalueringen eller som lagrede demosvar.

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
uv run pytest                    # alle tester (nettlesertestene krever Chromium)
uv run pytest -m "not browser"   # uten nettlesertestene
uv run ruff check
uv run ruff format --check
```

- Nettlesertestene (`tests/browser/`) starter appen med mock-port på en ledig port på `127.0.0.1`. Nettleseren får bare kontakte testserverens eksakte adresse; alle andre forespørsler fra siden avbrytes, og testen feiler da med mindre den selv forventer blokkeringen. Service workers er blokkert. Dette dekker ikke Chromiums egen bakgrunnstrafikk utenfor siden, WebSocket eller lokale `data:`- og `blob:`-URL-er.
- Nettlesertestene kjøres alltid sist. Det er en midlertidig teknisk løsning: Playwrights synkrone API holder en asyncio-løkke i gang resten av testøkten, slik at asynkrone tester etter en nettlesertest ellers feiler.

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
- **KI-adapteren er ikke prøvd mot den ekte tjenesten.** Den er bare testet med falsk klient. Den første prøven med ekte nøkkel krever egen godkjenning og at kreditten er avklart.
- **Miljøvariabler:** nøkkel og adresse sendes eksplisitt til SDK-en, så `ANTHROPIC_API_KEY` leses bare via appens konfigurasjon, og `ANTHROPIC_AUTH_TOKEN` og `ANTHROPIC_BASE_URL` brukes ikke. SDK-en leser likevel `ANTHROPIC_CUSTOM_HEADERS`, og headere derfra kan overstyre autorisasjonsheaderne og `anthropic-version`. HTTP-klienten følger proxy-variabler som `HTTPS_PROXY`, så teksten kan gå via en proxy som er satt i miljøet. Hardere vern er planlagt i Story 1.8, før første ekte kall. Ikke start appen med slike variabler satt.
- **Logging:** SDK- og HTTP-loggerne settes til WARNING når klienten lages, slik at `ANTHROPIC_LOG=debug` ikke logger forespørsler med CV- eller annonsetekst. Dette er testet med SDK-ens egne loggere, ikke med et ekte kall.
- **Kredittfeil** (HTTP 400) gjenkjennes på teksten i Anthropics feilmelding («credit balance» eller «billing»). Endrer Anthropic ordlyden, vises feilen som intern feil. Appen gjør aldri automatiske nye forsøk.
- **Tidsfrist:** etter 60 sekunder avbrytes kallet lokalt. Det betyr ikke nødvendigvis at Anthropic stopper behandlingen eller lar være å fakturere den.
- **Feil ved analyse:** ved ugyldig API-nøkkel viser varselboksen foreløpig bare «Lukk». Overgangen til demomodus kommer i Story 3.6, så FR-18 er ikke oppfylt ennå. Varselboksen finnes bare for analysen i seksjon 1; feil ved nytt søknadsutkast (seksjon 4) kommer i Epic 2.
- **Prompt injection:** brukerteksten settes inn mellom tagger og beskrives som data, og avsluttende tagger nøytraliseres. Det reduserer risikoen, men er ingen garanti. Prompten og det strukturerte svaret hindrer heller ikke oppdiktet innhold. Kildekontrollen bekrefter bare at et sitat står i CV-teksten.
- Porten er fast: 8000. Er den opptatt, starter ikke appen. Finn ut hvilken prosess som bruker porten (macOS/Linux: `lsof -i :8000`; Windows: `netstat -ano | findstr :8000`). Avslutt den bare hvis du vet hva den er og at det er trygt, og start appen på nytt.
- Foreløpig bare testet på macOS (x86_64).
