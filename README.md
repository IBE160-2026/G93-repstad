# G93 — SMR

Gruppeprosjekt i **IBE160 Programmering med KI** ved Høgskolen i Molde, høsten 2026 (15 studiepoeng).

Repoet inneholder gruppens applikasjon og dokumentasjon av utvikling, testing og kvalitetssikring med KI.

## Medlemmer

- Syvert Moltu Repstad

## AI CV & Job Application Assistant

En lokal webapp som skal sammenligne en CV med en stillingsannonse ved hjelp av KI og hjelpe brukeren med et søknadsutkast. Appen kjører bare på din egen maskin, på `http://127.0.0.1:8000`.

> **Status:** Prosjektet er under utvikling. Appen starter, rapporterer modus via `GET /api/status`, og én analyse kan kjøres ende til ende **bare mot en mock-port** i tester og i utviklingsserveren (se under). Seksjon 1 har tegnteller, lengdekontroll (i nettleseren og på serveren) og personvernbekreftelse. Bekreftelsen er ikke et juridisk samtykke og lagres bare i minnet. Kildekontrollen (AD-8) er implementert: et krav vises bare som dekket når sitatet står i CV-teksten. Det bekrefter bare at teksten står der, ikke at den er faglig relevant eller sann. Kravanalysen vises i to tabeller (skal-krav og ønskede kvalifikasjoner) med statusforklaring, statusmerker, lastetilstand og fokus etter første analyse. CV-forbedringsforslagene vises som kort i modellens rekkefølge (type, forslag, begrunnelse og hvilke annonsekrav de gjelder), med en fast tekst når det ikke er noen forslag. Prompten ber om forslag bare ved reelt behov og bare basert på CV-teksten, men om modellen følger dette, er ikke kontrollert i appen; det skal måles i evalueringen (Epic 4). Utdraget fra CV-en som forslaget bygger på (`cv_grunnlag`), sendes ikke til nettleseren. Anthropic-adapteren (`app/ki/anthropic_kilde.py`) og promptene (`app/ki/prompts.py`) er implementert og testet med falsk klient, og analysekallet (kravanalyse, forslag og første søknadsutkast) er kjørt med ekte API-nøkkel gjennom evalueringsskriptene: utviklingstestene U1 og U2 og den formelle evalueringen E1 (åtte kall). Nytt søknadsutkast og flyten i nettleseren i vanlig modus er **ennå ikke prøvd med ekte API-kall**. Feil ved analyse vises i en varselboks med «Prøv igjen» og «Lukk»; teksten og resultatene beholdes, og uventede feil i API-et gir et sanert feilsvar uten logging av unntaket. Ved ugyldig API-nøkkel vises foreløpig bare «Lukk» (overgang til demomodus kommer i Story 3.6). Serveren er begrenset til egen maskin og egen side, og appen er laget for ikke å lagre eller logge innholdet ditt. Tiltakene reduserer risiko, men er ingen garanti (se Personvern). Søknadsutkastet fra første analyse vises i et redigerbart felt med «Kopier søknadsutkast» (skrivebeskyttet mens et KI-kall pågår; kopieringen er testet med stubbet utklippstavle i Chromium). Ved ny analyse erstattes kravanalysen og forslagene, mens søknadsutkastet, også med dine endringer, beholdes og merkes «Basert på forrige analyse». Feiler den nye analysen, vises en feilmelding, mens feltene, resultatene, søknadsutkastet og merket beholdes. Endepunktet for nytt søknadsutkast (`POST /api/soknadsutkast`) er implementert i backend og testet mot mock-porten: det kontrollerer teksten og kravanalysen på nytt (lengder, antall krav og kildehenvisninger) før KI-kallet. Knappen «Generer nytt søknadsutkast» i seksjon 4 lager et nytt utkast fra teksten i siste vellykkede analyse (testet mot mock-porten). Har du endret utkastet, spør appen først om det skal erstattes. Har du endret CV-teksten eller annonseteksten etter analysen, vises en informasjonslinje om at endringene ikke er med. Lasteteksten og meldingen «Nytt søknadsutkast er laget.» vises i seksjon 4. Feiler genereringen, beholdes utkastet uendret. Demomodus viser de faktiske, uredigerte KI-svarene fra den formelle evalueringen E1 for T1–T6 (se «Lagrede svar og integritetskontroll»). README oppdateres når funksjonene kommer.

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

Modusen bestemmes ved oppstart. Avviser AI-tjenesten nøkkelen, kan du selv velge demomodus i nettleseren (se «Ugyldig API-nøkkel» under «Kjente begrensninger»).

- **Demomodus** viser lagrede svar for de forhåndsdefinerte testkombinasjonene T1–T6, uten KI-kall og uten API-nøkkel. Appen viser et gult demobanner øverst, listen over T1–T6 og låste felt i seksjon 1. Et valg i listen fyller feltene med den fiktive CV-teksten og annonseteksten. Alle seks har et lagret svar (se «Lagrede svar og integritetskontroll» under). «Vis analyse» henter svaret med `GET /api/demo/{id}` og viser det med en gang i seksjon 2–4, i samme visning som i vanlig modus, med metadatalinjen «Lagret svar, ikke fasit.» og kjøringsnummer, modell, promptversjon og dato. Søknadsutkastet kan redigeres og kopieres, mens «Analyser på nytt» og «Generer nytt søknadsutkast» er deaktivert med forklaringen «Krever vanlig modus med API-nøkkel.». Har du redigert utkastet og velger en annen testkombinasjon, spør appen først om utkastet skal erstattes. «Behold mitt utkast» setter valget tilbake. Kan et lagret svar ikke vises, står en melding i seksjon 1: «Det finnes ikke noe gyldig lagret svar for T{n}.» når svaret mangler, og «Det lagrede svaret for T{n} kan ikke vises …» med «Lukk» når fila ikke består kontrollen. Det som allerede vises, og et redigert utkast, beholdes uendret. Visningen er testet automatisk i API-et og i nettleseren med de seks ekte lagrede svarene, uten nøkkel og med kontroll av at ingen KI-kall gjøres.
- **Vanlig modus** sender CV og annonse til KI-tjenesten (Anthropic). Integrasjonen med Anthropic er testet med en falsk klient, og analysekallet er kjørt med ekte API-nøkkel i U1, U2 og E1 via evalueringsskriptene. Ikke alle funksjoner i vanlig modus er prøvd med ekte API-kall: nytt søknadsutkast og bruk fra nettleseren er bare testet mot mock-porten. Om nøkkelen er gyldig, vises først ved et ekte kall.

#### Lagrede svar og integritetskontroll

De seks lagrede svarene i `data/lagrede-svar/T1.json`–`T6.json` er **faktiske, uredigerte KI-svar** fra den formelle evalueringen E1 (14.12.2026, modell `claude-haiku-5-5`, promptversjon `p2`, skjemaversjon `v1`). De er **ikke fasit** og ikke manuelt forbedret.

- **Utvalget** er fast og uavhengig av evalueringsresultatene: `eval/lag_demofiler.py` tar for hver testkombinasjon det **første** forsøket med `utfall: "ok"` i den aktive formelle evalueringen, i den rekkefølgen forsøkene står i `eval/logg/forsok.jsonl`. Skriptet leser verken fasiten, vurderingene eller resultattabellene. I E1 var første forsøk i kjøring 1 `ok` for alle seks, så det er disse som vises. Ingen nye svar er laget utenfor evalueringen, og `mangler.json` finnes ikke, fordi ingen testkombinasjon mangler svar.
- **Opphav og sporbarhet:** hver fil har `evaluering_id`, `kjoring`, `forsok`, `tidspunkt`, `request_id`, modell, SDK-versjon, promptversjon, skjemaversjon, innstillinger og SHA-256 for råsvaret, CV-fila og annonsefila, kopiert uendret fra loggposten. `tests/unit/test_eval_demofiler.py` lager filene på nytt fra loggen og sammenligner dem byte for byte. Råsvaret i fila (`rasvar_tekst`) er etter JSON-dekoding nøyaktig samme tekst som i loggen. Hashene til de seks filene står i `eval/evalueringsbeslutninger.md`.
- Filene lages på nytt med `uv run --offline --locked --no-sync python eval/lag_demofiler.py` og redigeres aldri for hånd. Skriptet overskriver ingen fil med annet innhold. Hver fil skrives atomisk, men de seks filene skrives ikke som én samlet transaksjon. Kjent teknisk begrensning: en uventet valideringsfeil i en loggpost (for eksempel et kjøringsnummer utenfor 1–3) gir en Python-feilmelding i stedet for en kort feilmelding fra skriptet. Heller ikke da skrives noen fil.
- **FR-15 er oppfylt for T1–T6:** alle seks har et gyldig, ekte lagret svar som vises, kan redigeres og kopieres, og er merket som lagret svar, ikke fasit. Det sier bare at **demomodus virker**. Det sier ingenting om at KI-svarene er gode.
- **KI-kvalitetsmålene er ikke oppfylt.** Den formelle evalueringen ga «ikke bestått» for alle seks. Ingen av svarene fant alle annonsekravene (SM-3), og ingen av arbeidsoppgavene i annonsene ble tatt med som krav. T3 og T6 har én oppdiktet påstand hver (SM-1). Forbedringsforslagene dekker ikke alle behov i T2, T3, T4 og T6 (SM-6), og T3 har feil status på to av åtte krav (SM-4). Demosvarene har derfor de samme svakhetene. Se `eval/resultattabell-E1.md` og det metodiske tillegget `eval/resultattabell-E1-tillegg.md`, som beskriver at ChatGPT har utarbeidet vurderingsforslagene og begrunnelsene, og hvilke tolkninger som er brukt.
- **Observasjoner fra utviklingstestene U1 og U2** (ikke demosvarene, men samme modell og prompt): søknadsutkastene kan bli korte, et norsk utkast kan komme til en engelsk annonse, forbedringsforslag kan forutsette erfaring kandidaten ikke har oppgitt, og et ordrett sitat fra CV-en er ikke bevis på at kravet faglig sett er dekket.

Før et lagret svar vises, kontrollerer appen SHA-256 for råsvaret, CV-fila og annonsefila, at skjemaversjonen og promptversjonen stemmer med koden, og at fila gjelder riktig testkombinasjon. Deretter går svaret gjennom samme behandling som i vanlig modus, så et sitat som ikke står i CV-teksten, nedgraderes på samme måte. Hashmetoden står i `app/core/integritet.py`.

- En bestått kontroll betyr bare at filene ikke er endret mot de registrerte referanseverdiene. Den er ikke alene bevis på at svaret kommer fra en ekte KI-kjøring. Opphavet kontrolleres mot evalueringsloggen av testene (se over). Heller ikke hashkontrollen og sporingen mot forsøksloggen til sammen er et kryptografisk bevis på opphav: loggen er ikke signert, og sporingen viser bare at demofilene stemmer med loggen slik den ligger i repoet.
- «Tilgjengelig» i listen betyr foreløpig bare at en vanlig fil `T{n}.json` finnes i `data/lagrede-svar/` og at testkombinasjonen ikke står i `mangler.json`. Integriteten kontrolleres først når svaret hentes.
- `GET /api/demo/{id}` svarer:
  - 200 med analyseresultatet, merket `metadata.kilde = "lagret"`, likt med og uten API-nøkkel.
  - 404 `lagret_svar_mangler` for en ukjent id, en testkombinasjon i `mangler.json`, eller når det ikke finnes noen tillatt fil (ingen fil, en mappe, en lenke som ikke virker eller en lenke ut av mappen).
  - 500 `lagret_svar_ugyldig` når fila finnes, men innholdet eller integriteten ikke består kontrollen, og når `mangler.json` er ugyldig.
  - 500 `intern_feil` når selve testdataene i `data/testdata/` er ødelagt.
  Feilsvarene inneholder ingen stier, hasher eller filinnhold.
- En ugyldig `mangler.json` stopper hele listen med `intern_feil` (`GET /api/demo`).
- Fillesingen godtar bare filer innenfor `data/testdata/` og `data/lagrede-svar/`, og mappene selv må ligge i datamappen. Kontrollen gjelder stien når den løses opp, og er et vern mot feil i dataene, ikke mot noen som kan endre filsystemet samtidig.
- I tillegg til de ekte svarene bruker de automatiske testene konstruerte demofiler i `tests/mockdata/demofiler/` til feiltilfeller. Det er testfixtures, ikke KI-svar, og de ligger aldri i `data/lagrede-svar/`.

### Utviklingsserver med mock-port (bare for utvikling)

```bash
uv run python tests/utviklingsserver.py
```

Starter appen på `http://127.0.0.1:8000` med en mock-port som svarer med fiktive data fra `tests/mockdata/`. Den er tydelig merket i terminalen, bruker en falsk nøkkel, leser verken miljøet eller `.env`, gjør ingen KI-kall og er ikke en modus i appen. Analysen vises i to kravtabeller med statusmerke og sitat, og CV-forbedringsforslagene som kort. Søknadsutkastet vises i et redigerbart felt og kan kopieres (kopieringen er testet med stubbet utklippstavle i Chromium, ikke med systemets utklippstavle). Kildekontrollen kjører også på mock-svarene, så et sitat som ikke står i CV-teksten, vises som «Ikke oppgitt» med advarsel. Mock-svarene er skrevet for hånd til teknisk testing. De er merket `metadata.kilde = "ki"` fordi de går gjennom samme flyt som vanlig modus, med `modell` og `promptversjon` lik `"mock"`. De er ikke KI-genererte svar og skal aldri inngå i evalueringen eller som lagrede demosvar.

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
- Ruff kontrollerer bare prosjektkoden (`app/`, `tests/` og `eval/`). Unntatt er `.agents/`, `.claude/` og `_bmad/`, som er installerte BMAD-verktøy, og `_bmad-output/`, som inneholder prosjektets egne planleggings- og implementeringsdokumenter, ikke applikasjonskode.
- **Automatiske tester dokumenterer ikke KI-kvalitet.** De kontrollerer teknisk oppførsel. KI-kvaliteten vurderes separat gjennom evalueringen.

## Mappestruktur

| Mappe | Innhold |
|---|---|
| `app/` | Applikasjonskoden (`core/` faglig kjerne, `api/` HTTP-lag, `ki/` KI-tilkobling, `demo/` demomodus) |
| `web/` | Forsiden og statiske filer |
| `data/testdata/` | Fiktive testdata T1–T6: CV1–CV5, A1–A6 (A6 på engelsk) og `testkombinasjoner.json`. Personer, arbeidsgivere og skoler er oppdiktet. Tekstene er KI-utkast (PF-16), kontrollert og godkjent av Syvert før den formelle evalueringen. Endringer krever ny godkjenning. Titlene og beskrivelsene i `testkombinasjoner.json` sier forventet matchgrad og sendes aldri til KI-modellen. Dataene holdes atskilt fra utviklingseksemplene i `tests/mockdata/` |
| `data/fasit/` | Fasit for evalueringen (Story 4.2). Kravet er at den lages manuelt og uavhengig av KI (NFR-10, PF-16). Det er ikke oppfylt: hele fasiten har KI-bistand fra ChatGPT og er gjennomgått og godkjent av Syvert. Se `eval/fasit-opphav.md` og «Kjente begrensninger». Leses bare av evalueringen og sendes aldri til KI-modellen. Formatet står i `eval/FORMAT.md`. Kontroll: `uv run --offline --locked --no-sync pytest tests/unit/test_fasit.py -q`. Fasiten, testdataene og reglene låses med SHA-256 i `eval/fasit-laas.json` før første formelle kjøring |
| `data/lagrede-svar/` | Lagrede svar for demomodus (kommer senere) |
| `eval/` | Formatet for fasit, evalueringsskjema og resultattabell (`FORMAT.md`, `formater.py`, `resultattabell-mal.md`) og beregningene etter PRD §8.1 (`beregning.py`). Beregningene regner bare på manuelle vurderinger. Evalueringsskriptet `kjor_evaluering.py` (Story 4.3) med forsøkslogg (`forsokslogg.py`, loggen `eval/logg/forsok.jsonl`), budsjettkontroll (`budsjett.py`) og låsekontroll (`laaskontroll.py`) gjør ekte KI-kall bare med `--ekte-kall`, og stopper før første post hvis låsen er ugyldig. Bare én kjøring om gangen (eksklusiv `fcntl`-lås). **Evalueringsskriptene krever foreløpig Unix (macOS eller Linux); Windows støttes ikke.** Utviklingskall på de fiktive utviklingseksemplene i `data/utviklingseksempler/` (Story 4.4) gjøres med `eval/kjor_utvikling.py` (egen logg med `formell: false`, høyst 8 forsøk, målinger med `--rapport`). Modell, versjoner, innstillinger, verifiserte priser, budsjett, reserveplan og metodiske begrensninger står i `eval/evalueringsbeslutninger.md`. Kjøres fra prosjektroten: `uv run --offline --locked --no-sync python eval/kjor_evaluering.py --ekte-kall --startforbruk <kr fra konsollen> --planlagte-kjoringer 1 --begrunnelse-kjoringer tid`. Uten plan- og forbruksargumenter gjenopptas den aktive evalueringen. Resultattabellen kommer i Story 4.5 |
| `tests/` | Automatiske tester |

## Personvern

Tiltakene under reduserer kjente risikoer. De er ingen garanti, og appen er et studentprosjekt uten juridiske garantier. Bruk bare fiktive testdata.

**Appens lokale håndtering**
- **Ingen permanent lagring:** serveren lagrer ikke CV-tekst, annonsetekst, resultater eller søknadsutkast i filer eller database, og husker ingenting mellom forespørsler. All tilstand ligger bare i nettleserens minne. Appen bruker ikke `localStorage`, `sessionStorage`, IndexedDB eller cookies. Når siden lastes på nytt, eller du går tilbake til den, er tekst, resultater og personvernbekreftelse borte. Dette er testet i Chromium ved omlasting og tilbake/fram; reell gjenoppretting fra nettleserens tilbake/fram-cache er ikke observert (se Kjente begrensninger).
- **Ingen logging av innhold:** appen logger verken tekst, unntaksmeldinger eller API-nøkkelen. Uvicorns tilgangslogg er slått av, og SDK- og HTTP-loggerne står på WARNING. Uventede feil gir et kort, sanert feilsvar.
- **Ingen mellomlagring:** alle svar har `Cache-Control: no-store`, og tekstfeltene har `autocomplete="off"`.
- **Lukket lokal server:** appen lytter bare på `127.0.0.1` og godtar bare vertsnavnene `127.0.0.1` og `localhost`. Forespørsler med innhold avvises hvis de ikke er JSON, kommer fra et annet opphav eller er større enn 4 MiB (det største gyldige innholdet, et nytt søknadsutkast med full kravanalyse, får plass). Alle svar har en streng Content-Security-Policy, og siden laster ingen eksterne ressurser. Bare mappa `web/` serveres. `.env`, `data/` og konfigurasjon er ikke tilgjengelige.
- **API-nøkkelen:** leses bare fra miljøet eller `.env` og sendes bare til den faste adressen `https://api.anthropic.com`. Appen viser eller logger den ikke (testet med falsk klient, ikke med et ekte kall). Appen starter ikke i vanlig modus hvis `ANTHROPIC_CUSTOM_HEADERS` er satt, og den ignorerer proxy-variabler som `HTTPS_PROXY`.
- **Det appen ikke beskytter mot:** skadevare eller andre brukere på maskinen, nettleserutvidelser, skjermdeling, og at du selv kopierer tekst ut av appen.
- **Stavekontroll i nettleseren:** søknadsutkastet har nettleserens stavekontroll slått på, så det skal være lett å redigere (CV- og annonsefeltet har den slått av). Er en utvidet eller skybasert stavekontroll slått på i nettleseren, kan teksten i utkastfeltet bli sendt til nettleserleverandøren og behandlet der, utenfor appens kontroll.
- **Utklippstavlen:** «Kopier søknadsutkast» legger teksten på operativsystemets utklippstavle. Historikk eller synkronisering av utklippstavlen (for eksempel i operativsystemet eller i egne utklippsprogrammer) kan lagre teksten eller overføre den til andre enheter, utenfor appens kontroll.

**KI-leverandørens behandling** (kontrollert mot Anthropics offisielle sider 2026-11-27, se «Personvern hos KI-leverandøren» i arkitekturen; ikke kontrollert på nytt siden)
- **Hva som sendes:** i vanlig modus sendes CV-teksten, annonseteksten, prompten og svarskjemaet til den faste adressen `https://api.anthropic.com`. Appen har ingen kontroll over lagring, logging eller sletting hos Anthropic.
- **Trening:** ifølge Anthropic brukes API-data ikke til trening som standard.
- **Oppbevaringstid: uavklart, fordi kildene er motstridende.**
  - Anthropics personvernside (artikkel 7996866, 2026-07-01) sier at input og output slettes innen 30 dager.
  - Plattformdokumentasjonen sier at innhold ikke lagres som standard, og at strukturerte svar behandles med nullagring, der bare JSON-skjemaet bufres i inntil 24 timer.
  - Innhold som flagges, kan lagres i inntil 2 år, og klassifiseringsscore i inntil 7 år.
  - Den strengeste tolkningen er at teksten kan lagres hos Anthropic i inntil 30 dager, og lenger hvis den flagges.
- **Hvor:** global inferens som standard, altså også utenfor EU/EØS.
- **Hvem vilkårene gjelder for:** avtalen til kontoen som eier API-nøkkelen. Kjører noen appen med sin egen nøkkel, gjelder deres avtale.
- **Uten nøkkel (demomodus)** lager appen ingen KI-klient og sender ingenting til Anthropic. Visningen av lagrede demosvar kommer i Epic 3.
- **Demomodus valgt etter avvist nøkkel** gjelder bare nettleseren. Sperren mot KI-kall ligger da i frontend: knappene for analyse og nytt utkast er deaktivert, og appen sender ingen `POST`. Serveren kjører fortsatt i vanlig modus med nøkkelen og godtar fortsatt `POST /api/analyse` og `POST /api/soknadsutkast` fra andre klienter, for eksempel et skript på samme maskin.
- Appen påstår ikke at behandlingen er i samsvar med GDPR.

## Kjente begrensninger

- Appen er under utvikling. Se status øverst.
- **KI-adapteren er ikke prøvd mot den ekte tjenesten.** Den er bare testet med falsk klient. Den første prøven med ekte nøkkel krever egen godkjenning og at kreditten er avklart.
- **Miljøvariabler:** nøkkel og adresse sendes eksplisitt til SDK-en, så `ANTHROPIC_API_KEY` leses bare via appens konfigurasjon, og `ANTHROPIC_AUTH_TOKEN` og `ANTHROPIC_BASE_URL` brukes ikke. Er `ANTHROPIC_CUSTOM_HEADERS` satt, starter ikke appen med nøkkel, fordi headerne derfra kan overstyre autorisasjonen. Proxy-variabler og `.netrc` ignoreres (`trust_env=False`). Den som styrer miljøet eller maskinen, kan likevel påvirke appen.
- **Logging:** SDK- og HTTP-loggerne settes til WARNING når klienten lages, slik at `ANTHROPIC_LOG=debug` ikke logger forespørsler med CV- eller annonsetekst. Dette er testet med SDK-ens egne loggere, ikke med et ekte kall.
- **Kredittfeil** (HTTP 400) gjenkjennes på teksten i Anthropics feilmelding («credit balance» eller «billing»). Endrer Anthropic ordlyden, vises feilen som intern feil. Appen gjør aldri automatiske nye forsøk.
- **Tidsfrist:** etter 60 sekunder avbrytes kallet lokalt. Det betyr ikke nødvendigvis at Anthropic stopper behandlingen eller lar være å fakturere den.
- **Ugyldig API-nøkkel:** varselboksen har «Gå til demomodus» og «Lukk», ved analyse i seksjon 1 og ved nytt søknadsutkast i seksjon 4. «Lukk» fjerner bare meldingen. Appen bytter aldri modus av seg selv. «Gå til demomodus» tømmer innlimt tekst, bekreftelsen, resultatene og søknadsutkastet, også et redigert utkast, uten egen dialog fordi meldingen allerede sier fra om det. Deretter vises demomodus med banner og listen over testkombinasjoner. Byttet gjelder bare nettleseren: serveren kjører fortsatt i vanlig modus med nøkkelen, og laster du siden på nytt, er appen i vanlig modus igjen. Byttet tømmer ikke operativsystemets utklippstavle. Hvordan appen gjenkjenner en avvist nøkkel, er testet med en falsk klient, ikke med et ekte kall.
- **Prompt injection:** brukerteksten settes inn mellom tagger og beskrives som data, og avsluttende tagger nøytraliseres. Det reduserer risikoen, men er ingen garanti. Prompten og det strukturerte svaret hindrer heller ikke oppdiktet innhold. Kildekontrollen bekrefter bare at et sitat står i CV-teksten.
- **Prompten for nytt søknadsutkast evalueres ikke formelt.** Den formelle evalueringen dekker bare analyse med utkast (AD-15). Prompten for nytt utkast har de samme reglene mot oppdiktede opplysninger, men om modellen følger dem, er ikke målt. Det samme gjelder prompten for ny analyse uten utkast.
- **Fasiten er KI-assistert, og NFR-10, PF-16 og akseptansekriterium 1 i Story 4.2 er ikke oppfylt.** Kravet er at fasiten lages manuelt og uavhengig av KI. På grunn av tidsfristen er T1 laget med bistand fra ChatGPT, og T2–T6 er forslag fra ChatGPT. Syvert har gjennomgått og godkjent alt innhold, men hele fasiten har KI-bistand. Evalueringsresultatene er derfor svakere bevis enn ved en uavhengig fasit. Det er en metodisk usikkerhet at fasiten og appen kan dele tolkningsfeil, og omfanget er ikke målt. Opphavet per krav står i `eval/fasit-opphav.md`.
- **Én formell kjøring per testkombinasjon (reserveplanen i NFR-13).** Valgt før noen formelle KI-kjøringer. Én kjøring gir ikke grunnlag for å vurdere variasjon mellom gjentatte kjøringer.
- **Kontroll er ikke det samme som riktig innhold.** Kildekontrollen og valideringen viser at svaret har riktig form og at sitatene står i CV-teksten. De viser ikke at kravanalysen, forslagene eller søknadsutkastet er faktisk riktige eller dekkende.
- **Tilbake/fram og nettlesere:** bare Chromium er testet. Playwright slår av nettleserens tilbake/fram-cache (bfcache) som standard. Med cachen slått på i en egen test gjenoppretter Chromium ikke siden, og oppgir `Cache-Control: no-store` som grunn. Reell gjenoppretting fra cachen er derfor ikke observert. Appen har en `pageshow`-behandler som laster siden på nytt hvis den likevel gjenopprettes, men den er bare prøvd med en kunstig hendelse. Andre nettlesere kan oppføre seg annerledes.
- **Samtidige forespørsler:** forespørselsvakten leser inntil 4 MiB per forespørsel inn i minnet før den slipper den videre, og antall samtidige forespørsler er ikke begrenset. Serveren lytter bare på `127.0.0.1`, så bare programmer på samme maskin kan sende slike forespørsler.
- **Feilformat:** 404 og 405 under `/api` følger ikke AD-10-formatet. Grensesnittet viser dem som at appen ikke svarte, og svarene inneholder ikke brukerdata. Et svar som avbrytes midt i overføringen, er ikke testet i grensesnittet.
- Porten er fast: 8000. Er den opptatt, starter ikke appen. Finn ut hvilken prosess som bruker porten (macOS/Linux: `lsof -i :8000`; Windows: `netstat -ano | findstr :8000`). Avslutt den bare hvis du vet hva den er og at det er trygt, og start appen på nytt.
- Foreløpig bare testet på macOS (x86_64).
