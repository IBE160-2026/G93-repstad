# G93 — SMR

Gruppeprosjekt i **IBE160 Programmering med KI** ved Høgskolen i Molde, høsten 2026 (15 studiepoeng).

## Medlemmer

- Syvert Moltu Repstad

## AI CV & Job Application Assistant

En lokal webapp som sammenligner en CV med en stillingsannonse ved hjelp av KI. Appen viser hvilke krav i annonsen CV-en dekker, foreslår forbedringer i CV-en og lager et søknadsutkast basert på det som faktisk står i CV-en. Appen kjører bare på din egen maskin, på `http://127.0.0.1:8000`.

- **Målgruppe:** først og fremst nyutdannede som søker sin første relevante jobb i Norge. De har en generell CV og trenger hjelp til å velge hva de bør fremheve for en bestemt stilling (produktbriefen, «Who This Serves»).
- **Formål i emnet:** vise utvikling, testing og kvalitetssikring av en KI-basert app. Det gjelder særlig at KI-kvaliteten evalueres for seg, mot en fasit, og ikke tas for gitt fordi programvaretestene består.

**Leveransestatus:**
- Funksjonaliteten som er beskrevet under, er implementert, og den er dekket av automatiske tester med mock-port og lagrede svar. Det betyr ikke at hvert enkelt krav (FR-1–FR-22) er verifisert og oppfylt hver for seg. Story 5.5 har nå gjennomført den endelige kravkontrollen; status og begrunnelser står i [leveransekontrollen](_bmad-output/implementation-artifacts/leveransekontroll-5-5.md).
- Demomodus viser de faktiske KI-svarene fra den formelle evalueringen, og appen kan brukes uten API-nøkkel.
- Den formelle evalueringen ga «ikke bestått» på KI-kvalitet for alle seks testkombinasjonene (se [Evaluering og resultater](#evaluering-og-resultater)).
- Hva som ikke er oppfylt eller verifisert, står i [Kjente begrensninger](#kjente-begrensninger).

### Implementert funksjonalitet

- **Innliming og kontroll:**
  - CV-teksten må ha minst 300 tegn og annonseteksten minst 200 tegn, og ingen av dem kan ha mer enn 15 000 tegn.
  - Feltene har tegnteller, og lengden kontrolleres både i nettleseren og på serveren.
  - Før analysen må du bekrefte at du har lest informasjonen om at teksten sendes til en ekstern AI-tjeneste. Bekreftelsen er ikke et juridisk samtykke.
- **Kravanalyse:** annonsekravene vises i to tabeller, skal-krav og ønskede kvalifikasjoner. Hvert krav har en status. Et dekket krav har et sitat fra CV-en som kildehenvisning. Krav med status «Ikke oppgitt» har ikke det.
- **Kildekontroll:** et krav vises bare som dekket når sitatet står ordrett i CV-teksten. Ellers nedgraderes kravet og merkes med en advarsel. Kontrollen bekrefter at teksten står der, ikke at den er faglig relevant eller riktig.
- **CV-forbedringsforslag:** vises som kort med type, forslag, begrunnelse og hvilke annonsekrav de gjelder.
- **Søknadsutkast:** vises i et redigerbart felt med «Kopier søknadsutkast».
  - «Analyser på nytt» beholder utkastet, også med dine endringer, og merker det «Basert på forrige analyse».
  - «Generer nytt søknadsutkast» lager et nytt utkast fra siste vellykkede analyse. Har du endret utkastet, spør appen først.
- **Feilhåndtering:** feil vises i en varselboks, og teksten og resultatene beholdes. Ved ugyldig API-nøkkel kan du selv gå til demomodus.
- **Demomodus:** lagrede svar for seks fiktive testkombinasjoner (T1–T6), uten nøkkel og uten KI-kall.
- **Personvern og sikkerhet:** serveren lagrer og logger ikke innhold, tilstanden ligger bare i nettleserens minne, og serveren kan bare nås fra egen maskin (se [Personvern og sikkerhet](#personvern-og-sikkerhet)).

## Forutsetninger

- [uv](https://docs.astral.sh/uv/) versjon 0.13.10 eller nyere (`uv --version`).
- Python 3.14. Har du det ikke, laster uv det ned ved `uv sync`.
- Git.
- En oppdatert nettleser på en datamaskin.
- Ingen API-nøkkel eller betalt konto trengs for å installere, starte og prøve appen i demomodus.

**Plattformer:** appen er laget med tanke på macOS, Linux og Windows, men er **bare verifisert på macOS** (x86_64), med Python 3.14.7 og uv 0.13.10. Evalueringsskriptene i `eval/` krever Unix (macOS eller Linux) og virker ikke på Windows. Det gjelder ikke selve appen.

**Teknologi (versjonene er låst i `uv.lock`):**

| Del | Teknologi og versjon |
|---|---|
| Backend | FastAPI 0.165.0, Starlette 1.10.0, Uvicorn 0.54.0, Pydantic 2.14.4, pydantic-settings 2.16.3 |
| KI | Anthropic Python SDK 2.14.0, modell `claude-haiku-5-5` |
| Frontend | HTML, CSS og JavaScript uten rammeverk og uten eksterne ressurser |
| Test og kodekontroll | pytest 9.2.0, Playwright 1.65.2 med pytest-playwright 0.10.0 (Chromium), Ruff 0.17.6 |

## Installasjon

```bash
git clone https://github.com/IBE160-2026/G93-repstad.git
cd G93-repstad
uv sync --locked
```

`uv sync --locked` installerer nøyaktig versjonene i `uv.lock`, også utviklingsverktøyene (pytest, Ruff og Playwright), og selve appen i prosjektmiljøet. Kjør alle kommandoene under med `uv run` fra prosjektroten.

## Hurtigstart i demomodus

Uten API-nøkkel starter appen i demomodus:

```bash
uv run cv-assistent
```

Åpne `http://127.0.0.1:8000` i nettleseren. Velg en testkombinasjon og klikk «Vis analyse». Stopp appen med `Ctrl+C`.

Har du allerede en `.env` med nøkkel, starter appen i vanlig modus. Vil du likevel se demomodus, kan du starte den med en tom nøkkel i miljøet (macOS/Linux), fordi en miljøvariabel går foran `.env`, også når den er tom:

```bash
ANTHROPIC_API_KEY= uv run cv-assistent
```

**Port 8000 er opptatt:** porten er fast, så appen starter ikke da. Finn prosessen som bruker porten (macOS/Linux: `lsof -i :8000`, Windows: `netstat -ano | findstr :8000`). Avslutt den bare hvis du vet hva den er og at det er trygt, og start appen på nytt.

## Modus

| Situasjon ved oppstart | Modus |
|---|---|
| Ingen `ANTHROPIC_API_KEY`, eller verdien er tom eller bare mellomrom | Demomodus |
| `ANTHROPIC_API_KEY` er satt | Vanlig modus |

Modusen bestemmes ved oppstart, og appen bytter aldri modus av seg selv. Avviser AI-tjenesten nøkkelen, kan du selv velge demomodus i nettleseren.

### Demomodus

Demomodus viser lagrede svar for seks forhåndsdefinerte, fiktive testkombinasjoner (T1–T6), uten KI-kall og uten API-nøkkel. Svarene er de **faktiske KI-svarene** fra den formelle evalueringen E1. Råsvaret er lagret uendret, slik modellen returnerte det. Når svaret vises, går det gjennom den samme valideringen og kildekontrollen som i vanlig modus, så et krav med et sitat som ikke står i CV-en, vises nedgradert. I E1 ble ingen krav nedgradert. De er ikke fasit og ikke manuelt forbedret, og de har de samme svakhetene som evalueringen viser.

**Slik bruker du demomodus:**
1. Et gult banner øverst viser at appen er i demomodus.
2. Velg en testkombinasjon i listen. Feltene fylles med den fiktive CV-teksten og annonseteksten, og feltene er låst.
3. Klikk «Vis analyse». Kravanalysen, forbedringsforslagene og søknadsutkastet vises i samme visning som i vanlig modus, med metadatalinjen «Lagret svar, ikke fasit.» og kjøringsnummer, modell, promptversjon og dato.
4. Søknadsutkastet kan redigeres og kopieres. «Analyser på nytt» og «Generer nytt søknadsutkast» er deaktivert med forklaringen «Krever vanlig modus med API-nøkkel.».
5. Har du redigert utkastet og velger en annen testkombinasjon, spør appen først om utkastet skal erstattes.

Kan et lagret svar ikke vises, står en melding i seksjon 1. Det som allerede vises, og et redigert utkast, beholdes.

#### Lagrede svar og integritetskontroll

- **Hvor:** de seks lagrede svarene ligger i `data/lagrede-svar/T1.json`–`T6.json`. De er fra E1 (14.12.2026, modell `claude-haiku-5-5`, promptversjon `p2`, skjemaversjon `v1`).
- **Utvalget** er fast og uavhengig av evalueringsresultatene:
  - `eval/lag_demofiler.py` tar for hver testkombinasjon det **første** forsøket med `utfall: "ok"` i den aktive formelle evalueringen, i den rekkefølgen forsøkene står i `eval/logg/forsok.jsonl`.
  - Skriptet leser verken fasiten, vurderingene eller resultattabellene.
  - I E1 var det første forsøket `ok` for alle seks. Ingen svar er laget utenfor evalueringen, og `data/lagrede-svar/mangler.json` finnes ikke, fordi ingen testkombinasjon mangler svar.
- **Sporbarhet:** hver fil har E1, kjøring, forsøk, tidspunkt, `request_id`, modell, SDK-versjon, promptversjon, skjemaversjon, innstillinger og SHA-256 for råsvaret, CV-fila og annonsefila, uendret fra loggposten. Testene lager filene på nytt fra loggen og sammenligner dem byte for byte. Hashene til de seks filene står i `eval/evalueringsbeslutninger.md`.
- **Filene redigeres aldri for hånd.** De lages med `uv run --offline --locked --no-sync python eval/lag_demofiler.py`. Skriptet overskriver ingen fil med annet innhold, og når filene er uendret, skriver det bare «Uendret».
  - Hver fil skrives atomisk, men de seks filene skrives ikke som én samlet transaksjon.
  - En uventet valideringsfeil i en loggpost, for eksempel et kjøringsnummer utenfor 1–3, gir en Python-feilmelding i stedet for en kort melding fra skriptet. Heller ikke da skrives noen fil.
- **Før et lagret svar vises,** kontrollerer appen
  - SHA-256 for råsvaret, CV-fila og annonsefila,
  - at skjemaversjonen og promptversjonen stemmer med koden, og
  - at fila gjelder riktig testkombinasjon.

  Deretter går svaret gjennom samme behandling og kildekontroll som i vanlig modus.
- **Hva kontrollen beviser:** en bestått kontroll viser bare at filene ikke er endret mot de registrerte referanseverdiene. Heller ikke hashkontrollen og sporingen mot forsøksloggen til sammen er et kryptografisk bevis på opphav. Loggen er ikke signert, og sporingen viser bare at demofilene stemmer med loggen slik den ligger i repoet.
- **Svarene fra `GET /api/demo/{id}`:**
  - 200 med analyseresultatet, merket `metadata.kilde = "lagret"`, likt med og uten API-nøkkel
  - 404 `lagret_svar_mangler` for en ukjent id, en testkombinasjon i `mangler.json`, eller når det ikke finnes noen tillatt fil
  - 500 `lagret_svar_ugyldig` når fila ikke består kontrollen, eller når `mangler.json` er ugyldig
  - 500 `intern_feil` når testdataene selv er ødelagt

  Feilsvarene inneholder ingen stier, hasher eller filinnhold. Står det at en fil ikke består kontrollen, henter du `data/` på nytt fra repoet, for eksempel med `git checkout -- data/`.
- **«Tilgjengelig» i listen** betyr at en vanlig fil `T{n}.json` finnes og at testkombinasjonen ikke står i `mangler.json`. Integriteten kontrolleres først når svaret hentes.

### Vanlig modus

I vanlig modus analyserer appen din egen tekst med Anthropics modell `claude-haiku-5-5`. Bare Anthropic støttes, og du trenger en egen API-nøkkel.

**Slik aktiverer du vanlig modus:**
1. Lag en konto og en API-nøkkel i [Anthropic Console](https://console.anthropic.com/). Kall med nøkkelen belastes kontoen som eier den (se [Kostnader og ansvar](#kostnader-og-ansvar)).
2. Kopier eksempelfila `.env.example` til `.env` i prosjektroten, uten å overskrive en eksisterende `.env`:
   - macOS/Linux:
     ```bash
     cp -n .env.example .env
     ```
   - Windows (PowerShell):
     ```powershell
     if (-not (Test-Path .env)) { Copy-Item .env.example .env }
     ```

   Begge kommandoene kopierer bare hvis `.env` ikke finnes. Har du allerede en `.env`, legger du heller inn linjen under i den.
3. Legg inn nøkkelen i `.env`. Verdien under er bare en plassholder:
   ```
   ANTHROPIC_API_KEY=din-nøkkel-her
   ```
4. Start appen på nytt med `uv run cv-assistent`.

`.env` står i `.gitignore` og skal aldri committes. Nøkkelen kan også settes som miljøvariabel. En miljøvariabel går foran `.env`, også når den er tom. Mellomrom og linjeskift rundt nøkkelen fjernes.

**Slik bruker du vanlig modus:**
1. Lim inn CV-teksten og annonseteksten under «Lim inn tekst». Annonsen kan være på norsk eller engelsk. Fjern unødvendige personopplysninger først (se [Personvern og sikkerhet](#personvern-og-sikkerhet)).
2. Les informasjonen om at teksten sendes til en ekstern AI-tjeneste, kryss av for «Jeg har lest informasjonen», og klikk «Analyser». Analysen kan ta opptil ett minutt.
3. Under «Kravanalyse» ser du hvert krav med status «Dekket», «Ikke oppgitt» eller «Mangler». Dekkede krav har et sitat fra CV-en som kildehenvisning, men det har ikke alle kravene.
4. Under «CV-forbedringsforslag» bygger forslagene på CV-teksten. Les dem kritisk, fordi et forslag kan forutsette erfaring du ikke har.
5. Under «Søknadsutkast» kan du redigere og kopiere utkastet, og bruke «Analyser på nytt» eller «Generer nytt søknadsutkast» ved behov.
6. Avvises nøkkelen, velger du «Gå til demomodus» eller «Lukk» i varselboksen. «Gå til demomodus» tømmer innlimt tekst, resultater og søknadsutkast.

**Hva som er prøvd med ekte API-kall:** analysekallet (kravanalyse, forslag og første søknadsutkast) er kjørt med ekte API-nøkkel gjennom evalueringsskriptene, i utviklingstestene U1 og U2 og i den formelle evalueringen E1, til sammen åtte kall. I tillegg ble vanlig modus prøvd manuelt fra nettleseren med ekte nøkkel 2026-12-15 (røyktest, Story 5.4). Røyktesten omfattet analyse, ny analyse, nytt søknadsutkast, redigering og kopiering, og ett forsøk med bevisst ugyldig nøkkel som ga feilmeldingen og overgang til demomodus. Syvert bekreftet at de funksjonelle stegene besto, inkludert eksplisitt bekreftelse før erstatning av redigert utkast. Utklippstavlekontrollen bekreftet bare markøren `RØYKTEST-REDIGERT`, ikke hele teksten. Eksakt E2-kode og leverandørrespons ble ikke uavhengig kontrollert; «Gå til demomodus» ble prøvd manuelt, mens «Lukk» bare er dekket av automatiske tester. Skjermbilder er oppgitt for analyse, ny analyse og overgangen til demomodus; de ligger ikke i repoet og er ikke kontrollert av Codex. Røyktesten er ikke en del av evalueringen og dokumenterer ikke KI-kvalitet. Se [røyktestrapporten](_bmad-output/implementation-artifacts/royktest-5-4.md).

### Miljøvariabler og API-nøkler

| Navn | Hemmelig | Påkrevd | Hvor | Hvordan den skaffes | Brukes til |
|---|---|---|---|---|---|
| `ANTHROPIC_API_KEY` | Ja | Nei, valgfri | `.env` i prosjektroten (kopi av `.env.example`) eller som miljøvariabel | Konto og API-nøkkel i Anthropic Console | Vanlig modus med `claude-haiku-5-5`. Bare Anthropic støttes |

Appen kjører uten nøkler, i demomodus. Andre miljøvariabler trengs ikke. `ANTHROPIC_AUTH_TOKEN` og `ANTHROPIC_BASE_URL` brukes ikke, og er `ANTHROPIC_CUSTOM_HEADERS` satt, starter ikke appen i vanlig modus (se [Kjente begrensninger](#kjente-begrensninger)).

### Kostnader og ansvar

- Kall med egen nøkkel **belastes kontoen som eier nøkkelen**. Gruppen betaler ikke for andres bruk.
- Kontoen som eier nøkkelen, har også avtalen med Anthropic, og dens vilkår gjelder for dataene som sendes.
- **Pris:** `claude-haiku-5-5` koster USD 0,10 per million input-tokens og USD 0,50 per million output-tokens, for prompter opp til 100 000 tokens. Prisene ble kontrollert mot Anthropics prisside 14.12.2026.
- **Erfaring fra E1:** seks analyser brukte til sammen 21 340 input- og 8 569 output-tokens. Det tilsvarer omtrent 0,08 kr, regnet lokalt med 12 kr/USD.
- **Ingen automatiske nye forsøk:** appen prøver aldri på nytt av seg selv. Etter 60 sekunder avbrytes et kall lokalt, men det betyr ikke nødvendigvis at Anthropic stopper behandlingen eller lar være å fakturere den.

## Testing og kodekontroll

Testene bruker aldri en ekte API-nøkkel og gjør ingen KI-kall. De kan kjøres uten nøkkel og uten nett, bortsett fra den første nedlastingen av Chromium.

```bash
uv run playwright install chromium   # én gang: laster ned Chromium til nettlesertestene (krever nett)
uv run pytest                        # alle tester (omtrent 1 800, tar noen minutter)
uv run pytest -m "not browser"       # uten nettlesertestene
uv run ruff check
uv run ruff format --check
```

- **Testnivåer:**
  - **Enhetstester** (`tests/unit/`): kjerne, kontroller og evalueringsverktøy.
  - **API-tester** (`tests/api/`): endepunkter, feilformat og sikkerhet.
  - **Nettlesertester** (`tests/browser/`): Playwright med Chromium. De starter appen med en mock-port på en ledig port på `127.0.0.1`. Nettleseren får bare kontakte testserveren, og service workers er blokkert. Dette dekker ikke Chromiums egen bakgrunnstrafikk, WebSocket eller lokale `data:`- og `blob:`-URL-er.
- **De ekte demosvarene** testes også: sporing mot forsøksloggen, integritet, visning, redigering og kopiering uten nøkkel, og at det ikke gjøres noen KI-kall.
- **Nettverksvakt:** `tests/conftest.py` stopper tilkoblinger og navneoppslag utenfor maskinen gjennom `connect`, `connect_ex`, `create_connection` og `getaddrinfo`. Den reduserer risikoen for utilsiktede kall, men er ingen absolutt garanti, for eksempel ikke for underprosesser eller C-utvidelser.
- **Advarsler er feil:** advarsler behandles som feil i testene. Unntaket er en kjent advarsel om `opentelemetry._logs`, som FastAPI 0.165.0 utløser ved import.
- **Nettlesertestene kjøres alltid sist.** Det er en teknisk løsning: Playwrights synkrone API holder en asyncio-løkke i gang resten av testøkten.
- **Ruff** kontrollerer `app/`, `tests/` og `eval/`. BMAD-verktøyene (`.agents/`, `.claude/`, `_bmad/`) og planleggingsdokumentene i `_bmad-output/` er unntatt.

### Utviklingsserver med mock-port (bare for utvikling)

```bash
uv run python tests/utviklingsserver.py
```

Starter appen på `http://127.0.0.1:8000` med en mock-port som svarer med fiktive data fra `tests/mockdata/`. Utviklingsserveren er tydelig merket i terminalen, bruker en falsk nøkkel, leser verken miljøet eller `.env` og gjør ingen KI-kall. Mock-svarene er skrevet for hånd til teknisk testing. De er merket `metadata.kilde = "ki"`, med `modell` og `promptversjon` lik `"mock"`, men de er ikke KI-svar. De brukes aldri i evalueringen eller som lagrede demosvar.

### Automatiske tester er ikke en evaluering av KI-kvalitet

Beståtte automatiske tester viser at **programvaren** virker: skjema, kildekontroll, grenser, feilhåndtering, visning og sikkerhetstiltak, testet med mock-port og lagrede svar. De dokumenterer **ikke** at KI-svarene er riktige, dekkende eller uten oppdikting. KI-kvaliteten er vurdert separat i den formelle evalueringen (under).

## Evaluering og resultater

Den formelle evalueringen E1 ble kjørt 14.12.2026 med `claude-haiku-5-5`, promptversjon `p2` og skjemaversjon `v1`. Hver av de seks fiktive testkombinasjonene T1–T6 ble analysert, og svarene ble vurdert mot en fasit etter reglene i PRD §8.1.

**Tre nivåer rapporteres hver for seg:**

| Nivå | Resultat |
|---|---|
| Automatiske programvaretester | Består |
| FR-15, visning av ekte lagrede svar i demomodus | Oppfylt for T1–T6 |
| KI-kvalitetsmålene i den formelle evalueringen | **Ikke oppfylt: alle seks testkombinasjonene fikk «ikke bestått»** |

**Sammendrag av E1:**
- **Annonsekravene:** ingen av svarene fant alle annonsekravene i fasiten (SM-3). Arbeidsoppgavene i annonsene ble ikke tatt med som krav i noen av dem.
- **Oppdiktede påstander:** T3 og T6 har én oppdiktet påstand hver (SM-1). Begge funnene bygger på dokumenterte metodiske tolkninger: i T3 er en negativ påstand regnet som oppdiktet, og i T6 er en tvetydig formulering klassifisert konservativt. Se avsnitt 3 og 4 i [`eval/resultattabell-E1-tillegg.md`](eval/resultattabell-E1-tillegg.md).
- **Forbedringsforslagene** dekker ikke alle forbedringsbehovene i T2, T3, T4 og T6 (SM-6). T3 har feil status på to av åtte krav (SM-4).
- **Det som var i orden:** det var ingen ugyldige kildehenvisninger (SM-2), og bokmål, stillingstittel og arbeidsgiver var riktige i alle utkastene (SM-7).
- **Kostnad:** Konsollavlesningen 15.12.2026 kl. 07:35 viste at oversiktene sist var oppdatert 07:06 CET. De registrerte siste-30-dagers-tallene var 36 697 input-tokens og 13 860 output-tokens. Før røyktesten var tilsvarende tall 27 755 og 11 107; differansen er 8 942 input og 2 753 output, som med forbehold om annen aktivitet kan knyttes til røyktesten. Lokalt beregnet kostnad for U1, U2 og E1 før røyktesten er omtrent 0,10 kr. Beregnet kostnad for differansen er 0,0022707 USD, omtrent 0,0272484 kr ved 12 kr/USD, og samlet beregnet kostnad er 0,0105997 USD, omtrent 0,1271964 kr. Dette er beregninger, ikke eksakt fakturering. Konsollen viste fortsatt 0,01 USD total kostnad og 0,01 USD tokenkostnad, avrundet. Røyktestens forbruk kan derfor knyttes til differansen med forbehold, men kan ikke avstemmes per enkeltkall eller som faktisk fakturert beløp. Kostnadsavstemmingen er delvis oppfylt.

**Metodiske begrensninger som påvirker hvor mye resultatene kan brukes til:**
- **Én formell kjøring per testkombinasjon** (reserveplanen i NFR-13, valgt før kjøringen). Variasjonen mellom kjøringer er derfor ikke undersøkt.
- **Fasiten er KI-assistert.** Den skulle lages manuelt og uavhengig av KI, så NFR-10, PF-16 og akseptansekriteriet om manuelt utarbeidet fasit i Story 4.2 er **ikke oppfylt**.
  - På grunn av tidsfristen er T1 laget med bistand fra ChatGPT, og T2–T6 er forslag fra ChatGPT. Syvert har gjennomgått og godkjent alt innhold.
  - Fasiten og appen kan dele tolkningsfeil, og omfanget av det er ikke målt.
  - Opphavet per krav står i `eval/fasit-opphav.md`.
- **Vurderingene er også KI-assistert.** ChatGPT har utarbeidet vurderingsforslagene og begrunnelsene, og Syvert har gjennomgått og godkjent dem. Evalueringen er altså **ikke en uavhengig menneskelig evaluering**.
- **Én vurderer:** det er ingen uavhengig kontroll av samsvar mellom vurderere.
- **Kildekontroll er ikke faglig korrekthet.** At et sitat står ordrett i CV-en, viser bare at teksten finnes. Det viser ikke at kravet faktisk er dekket, eller at forslaget og utkastet er riktige.
- **Observasjoner fra utviklingstestene U1 og U2** (samme modell og prompt, men ikke en del av E1):
  - Søknadsutkastene kan bli korte.
  - Et norsk utkast kan komme til en engelsk annonse.
  - Forbedringsforslag kan forutsette erfaring kandidaten ikke har oppgitt.
  - Et ordrett sitat er ikke bevis på at kravet er dekket.

**Dokumentasjonen:**
- [`eval/resultattabell-E1.md`](eval/resultattabell-E1.md): resultattabellen, generert fra vurderingsskjemaene og forsøksloggen.
- [`eval/resultattabell-E1-tillegg.md`](eval/resultattabell-E1-tillegg.md): det metodiske tillegget, om ChatGPT-bistanden i vurderingene, tolkningene av SM-6 og SM-1, en tvetydig formulering i T6 og begrensningene ved SM-2.
- [`eval/evalueringsbeslutninger.md`](eval/evalueringsbeslutninger.md): modell, innstillinger, priser, budsjett, plan, kontroller, observasjoner og hashene til demofilene.

**Kontroller du kan kjøre selv**, uten nøkkel og uten nett:

```bash
uv run --offline --locked --no-sync python eval/kontroller_vurderinger.py   # skjemaene er bundet til loggen, råsvarene og den låste fasiten
uv run --offline --locked --no-sync python eval/lag_demofiler.py            # demofilene stemmer med loggen (skriver «Uendret»)
uv run --offline --locked --no-sync pytest tests/unit/test_fasit.py tests/unit/test_fasitlaas.py tests/unit/test_eval_demofiler.py -q
```

Evalueringsskriptene `eval/kjor_evaluering.py` og `eval/kjor_utvikling.py` gjør ekte KI-kall bare med `--ekte-kall`, og det koster penger. De trengs ikke for å vurdere leveransen. Hvordan de brukes, står øverst i skriptene og i `eval/evalueringsbeslutninger.md`.

## Personvern og sikkerhet

Tiltakene under reduserer kjente risikoer, men de er ingen garanti. Appen er et studentprosjekt med fiktive testdata, og gruppen påstår ikke at behandlingen er i samsvar med GDPR. Bruk helst fiktive data.

**Slik reduserer du risikoen:**
- Fjern unødvendige personopplysninger før du limer inn, for eksempel navn, telefonnummer, e-postadresse, adresse, fødselsdato og personnummer.
- Ikke lim inn tekst om andre personer, for eksempel referanser.
- Bruk demomodus hvis du bare vil se hvordan appen virker. Da sendes ingenting til AI-tjenesten.

### Appens lokale håndtering

- **Ingen permanent lagring:**
  - Serveren lagrer ikke CV-tekst, annonsetekst, resultater eller søknadsutkast i filer eller database, og den husker ingenting mellom forespørslene.
  - All tilstand ligger bare i nettleserens minne. Appen bruker ikke `localStorage`, `sessionStorage`, IndexedDB eller cookies.
  - Laster du siden på nytt eller går tilbake til den, er teksten, resultatene og bekreftelsen borte.
- **Ingen logging av innhold:** appen logger verken tekst, unntaksmeldinger eller API-nøkkelen. Uvicorns tilgangslogg er slått av, og SDK- og HTTP-loggerne står på WARNING. Uventede feil gir et kort, sanert feilsvar.
- **Ingen mellomlagring:** alle svar har `Cache-Control: no-store`, og tekstfeltene har `autocomplete="off"`.
- **Lukket lokal server:**
  - Appen lytter bare på `127.0.0.1` og godtar bare vertsnavnene `127.0.0.1` og `localhost`.
  - Forespørsler med innhold avvises hvis de ikke er JSON, kommer fra et annet opphav eller er større enn 4 MiB.
  - Alle svar har en streng Content-Security-Policy, og siden laster ingen eksterne ressurser.
  - Bare mappa `web/` serveres. `.env`, `data/` og konfigurasjonen er ikke tilgjengelige via nettleseren.
- **API-nøkkelen:** den leses bare fra miljøet eller `.env` og sendes bare til den faste adressen `https://api.anthropic.com`. Appen viser eller logger den ikke. Appen starter ikke i vanlig modus hvis `ANTHROPIC_CUSTOM_HEADERS` er satt, og den ignorerer proxy-variabler som `HTTPS_PROXY`.
- **Det appen ikke beskytter mot:** skadevare eller andre brukere på maskinen, nettleserutvidelser, skjermdeling og at du selv kopierer tekst ut av appen.
- **Stavekontroll:** søknadsutkastet har nettleserens stavekontroll slått på. Er en utvidet eller skybasert stavekontroll aktiv, kan teksten bli sendt til nettleserleverandøren.
- **Utklippstavlen:** «Kopier søknadsutkast» legger teksten på operativsystemets utklippstavle. Historikk eller synkronisering av utklippstavlen kan lagre teksten eller overføre den til andre enheter.

### Data som sendes til KI-tjenesten (Anthropic)

Opplysningene under ble kontrollert mot Anthropics offisielle sider **27.11.2026** og er **ikke kontrollert på nytt** siden. Se også «Personvern hos KI-leverandøren» i arkitekturen (`_bmad-output/planning-artifacts/architecture/`).

- **Hva som sendes:** bare i vanlig modus sendes CV-teksten, annonseteksten, prompten og svarskjemaet, og ved nytt søknadsutkast også den validerte kravanalysen. Appen har ingen kontroll over lagring, logging eller sletting hos Anthropic.
- **Trening:** ifølge Anthropic brukes API-data ikke til modelltrening som standard (privacy.claude.com, «Is my data used for model training», 2026-08-18, og Anthropic Commercial Terms).
- **Oppbevaringstid: uavklart, fordi kildene er motstridende.**
  - Anthropics personvernside (privacy.claude.com, artikkel 7996866, 2026-07-01) sier at input og output slettes innen 30 dager.
  - Plattformdokumentasjonen (platform.claude.com, «API and data retention» og «Structured outputs», udatert) sier at innhold ikke lagres som standard. Strukturerte svar behandles med nullagring, der bare JSON-skjemaet bufres i inntil 24 timer.
  - Innhold som flagges, kan lagres i inntil 2 år, og klassifiseringsscore i inntil 7 år.
  - **Den strengeste tolkningen**, som legges til grunn her: teksten kan lagres hos Anthropic i inntil 30 dager, og lenger hvis den flagges.
- **Hvor:** global inferens som standard, altså også utenfor EU/EØS (platform.claude.com, «Data residency»). Ikke noe EU-alternativ er funnet.
- **Hvem vilkårene gjelder for:** avtalen til kontoen som eier API-nøkkelen.
- **Demomodus:** uten nøkkel lager appen ingen KI-klient og sender ingenting til Anthropic.
- **Demomodus valgt etter avvist nøkkel** gjelder bare nettleseren, og sperren mot KI-kall ligger da i frontend. Serveren kjører fortsatt i vanlig modus med nøkkelen og godtar `POST /api/analyse` og `POST /api/soknadsutkast` fra andre klienter på samme maskin.

## Tilgjengelighet

Appen er kontrollert mot designmålene i NFR-20: kontrast på minst 4,5:1 for vanlig tekst og minst 3:1 for stor tekst og UI-komponenter, tastaturbruk og synlig fokus. Det er **ikke** kontrollert om appen samsvarer med WCAG 2.1 AA, og det påstås ikke.

- **Kontrast:** målt i den ferdige appen i begge modusene og i alle relevante tilstander. Målingen bruker WCAG-formelen på fargene nettleseren faktisk har beregnet, i Chromium ved 1024 px (`tests/browser/test_kontrast.py`).
  - Alle obligatoriske målinger når målene.
  - Ett avvik er rettet: kanten på «Kopiert ✓».
  - Laveste margin er feltkanten med 3,06:1.
- **Tastatur:** en automatisk gjennomgang av begge brukerreisene, bare med tastaturet, kontrollerer synlig fokus, Tab-rekkefølge og at fokus flyttes riktig ved feltfeil, feil fra AI-tjenesten, første analyse og dialog (`tests/browser/test_tastatur_gjennomgang.py`). Sjekklisten for en manuell gjennomgang i ekte nettleser og resultatet av den står i kontrolldokumentet.
- **Status med tekst, ikke bare farge:** statusmerkene har symbol og tekst, og feltfeil og advarsler har tekst og ⚠.
- **Ikke kontrollert:** skjermlesere, andre nettlesere enn Chromium, zoom, høykontrastmodus, mobil og skjermbredder under 1024 px.

Metode, måletabeller, avvik og sjekkliste: [`tilgjengelighetskontroll-5-2.md`](_bmad-output/implementation-artifacts/tilgjengelighetskontroll-5-2.md).

## Kjente begrensninger

**Krav som ikke er oppfylt eller ikke verifisert:**
- **KI-kvaliteten er ikke god nok:** alle seks testkombinasjonene fikk «ikke bestått» i E1 (se [Evaluering og resultater](#evaluering-og-resultater)).
- **Fasiten er KI-assistert:** NFR-10, PF-16 og akseptansekriteriet om manuelt utarbeidet fasit i Story 4.2 er ikke oppfylt.
- **Vurderingene er KI-assistert:** vurderingsforslagene er utarbeidet av ChatGPT og godkjent av én vurderer, Syvert. Det er ingen uavhengig menneskelig evaluering.
- **Én formell kjøring per testkombinasjon:** variasjonen mellom kjøringer er ikke undersøkt.
- **Promptene for ny analyse og nytt søknadsutkast er ikke evaluert formelt.** Evalueringen dekker bare den første analysen med utkast.
- **Vanlig modus er bare delvis prøvd med ekte API-kall:** analysen, den nye analysen, nytt søknadsutkast og en avvist nøkkel er prøvd én gang hver i røyktesten (Story 5.4). Kredittfeil og loggingen er ikke prøvd med ekte kall, men er testet med en falsk klient.
- **FR-15 og `mangler.json`:** FR-15 er ikke oppfylt for en testkombinasjon som står i `data/lagrede-svar/mangler.json`. Fila finnes ikke nå, fordi alle seks har et gyldig lagret svar.
- **Plattformer og NFR-17:**
  - Appen er bare verifisert på macOS (x86_64).
  - NFR-17 er verifisert fra en fersk GitHub-klone på macOS. Kontroll på et annet operativsystem er ikke gjennomført.
  - Evalueringsskriptene krever Unix og virker ikke på Windows.
- **Appen er ikke publisert.** Den kjører bare lokalt, og det er ikke et krav i emnet å publisere den (LF-4).

**Faglige og tekniske begrensninger:**
- **Kontroll er ikke det samme som riktig innhold.** Kildekontrollen og valideringen viser at svaret har riktig form og at sitatene står i CV-teksten. De viser ikke at kravanalysen, forslagene eller søknadsutkastet er riktige eller relevante.
- **Kildekontrollen** godtar svært korte sitater og treff midt i ord.
- **Prompt injection:** brukerteksten settes inn mellom tagger og beskrives som data, og avsluttende tagger nøytraliseres. Det reduserer risikoen, men er ingen garanti. Det strukturerte svaret hindrer heller ikke oppdiktet innhold.
- **Miljøvariabler:** nøkkel og adresse sendes eksplisitt til SDK-en, så `ANTHROPIC_AUTH_TOKEN` og `ANTHROPIC_BASE_URL` brukes ikke. Er `ANTHROPIC_CUSTOM_HEADERS` satt, starter ikke appen med nøkkel. Proxy-variabler og `.netrc` ignoreres. Den som styrer miljøet eller maskinen, kan likevel påvirke appen.
- **Kredittfeil** (HTTP 400) gjenkjennes på teksten i Anthropics feilmelding. Endrer Anthropic ordlyden, vises feilen som intern feil.
- **Tidsfrist:** etter 60 sekunder avbrytes kallet lokalt.
- **Nettlesere:** bare Chromium er testet automatisk, og kopieringen er testet med en stubbet utklippstavle.
  - Reell gjenoppretting fra tilbake/fram-cachen (bfcache) er ikke observert, fordi Chromium ikke gjenoppretter siden med `Cache-Control: no-store`.
  - Appen har en `pageshow`-behandler som laster siden på nytt, men den er bare prøvd med en kunstig hendelse.
- **Samtidige forespørsler:** forespørselsvakten leser inntil 4 MiB per forespørsel inn i minnet, og antall samtidige forespørsler er ikke begrenset. Bare programmer på samme maskin kan sende slike forespørsler.
- **Feilformat:** 404 og 405 under `/api` følger ikke det felles feilformatet. Et svar som avbrytes midt i overføringen, er ikke testet i grensesnittet.
- **Porten er fast (8000).** Er den opptatt, se [Hurtigstart i demomodus](#hurtigstart-i-demomodus).

## Prosjektstruktur og dokumentasjon

| Mappe eller fil | Innhold |
|---|---|
| `app/` | Applikasjonskoden: `core/` (faglig kjerne, kildekontroll og integritet), `api/` (HTTP-lag og sikkerhet), `ki/` (Anthropic-adapter og prompter) og `demo/` (demomodus) |
| `web/` | Forsiden, stilark og JavaScript. Alle faste tekster står i `web/js/tekster.js` |
| `data/testdata/` | **Testdata:** fiktive testkombinasjoner T1–T6 med CV1–CV5, A1–A6 (A6 på engelsk) og `testkombinasjoner.json`. Personer, arbeidsgivere og skoler er oppdiktet. Tekstene er KI-utkast, kontrollert og godkjent av Syvert. Titlene og beskrivelsene sendes aldri til KI-modellen |
| `data/fasit/` | **Fasit** for evalueringen (KI-assistert, se over). Formatet står i `eval/FORMAT.md`. Fasiten leses bare av evalueringen og sendes aldri til KI-modellen |
| `data/lagrede-svar/` | **Lagrede svar** for demomodus: de ekte KI-svarene fra E1 |
| `data/utviklingseksempler/` | Fiktive eksempler til utviklingstestene U1 og U2, holdt atskilt fra testdataene |
| `eval/` | Evalueringsverktøyet: format og beregninger etter PRD §8.1, skript for evaluering og utvikling med forsøkslogg og budsjettkontroll, kontroll av vurderingene og generering av resultattabell og demofiler |
| `eval/fasit-laas.json` | SHA-256-låsen for fasiten, testdataene og reglene (28 filer), satt før den formelle kjøringen |
| `eval/logg/` | Forsøksloggene `forsok.jsonl` (formell) og `utvikling.jsonl` (U1 og U2), med råsvarene |
| `eval/vurderinger/E1/` | **Evalueringsskjemaene:** ett per testkombinasjon (`T{n}-k1.json`), med grunnlagsark (`T{n}-k1-grunnlag.md`) |
| `eval/resultattabell-E1.md`, `eval/resultattabell-E1-tillegg.md` | **Resultattabellen** og det metodiske tillegget |
| `eval/evalueringsbeslutninger.md`, `eval/fasit-opphav.md` | Beslutninger og kontroller i evalueringen, og opphavet til fasiten |
| `tests/` | Automatiske tester (`unit/`, `api/`, `browser/`), mockdata og konstruerte testfixtures (`tests/mockdata/demofiler/`, ikke KI-svar) |
| `_bmad-output/planning-artifacts/` | Planleggingsdokumentene: produktbrief, PRD, UX-design, arkitektur og epics |
| `_bmad-output/implementation-artifacts/` | Spesifikasjon per story, sprint-status og utsatte punkter |
| `.logs/` | Sesjonslogger og åpne punkter fra utviklingen med KI |
| `.env.example` | Eksempelfil uten nøkkel |
