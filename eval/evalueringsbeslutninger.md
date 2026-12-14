# Evalueringsbeslutninger

Denne fila samler beslutningene som gjelder den formelle evalueringen (Story 4.4, PF-4, NFR-12, NFR-13, §8.1). Den føres **før første formelle kjøring** og endres etterpå bare med nye, daterte linjer nederst. Arkitekturens `.memlog.md` er ikke endret.

Status 2026-12-14: utviklingskallene på U1 og U2 er gjort og godkjent av Syvert, og målingene er ført nedenfor. Syvert har bestemt at det ikke skal gjøres flere utviklingskall, og at modell, prompt, grenser og innstillinger ikke endres før den formelle evalueringen.

## Modell og innstillinger

| Hva | Verdi | Kilde |
|---|---|---|
| Modell | `claude-haiku-5-5` (Claude Haiku 5.5) | `app/ki/prompts.py` (`MODELL`) |
| Promptversjon | `p2` | `app/ki/prompts.py` (`PROMPTVERSJON`) |
| Skjemaversjon | `v1` | `app/core/modeller.py` (`SKJEMAVERSJON`) |
| Svarformat | Strukturert output (`output_config.format`, JSON-skjema for `AnalysesvarMedUtkast`) | `app/ki/anthropic_kilde.py` |
| `max_tokens` | 8000 | `app/ki/prompts.py` |
| Tenkning | `{"type": "disabled"}`. Ingen `effort` er satt, så API-ets standardnivå `medium` gjelder | `app/ki/prompts.py` |
| Frist | 60 s (`asyncio.timeout`), SDK-timeout 65 s | `app/ki/anthropic_kilde.py` |
| Nye forsøk i SDK-en | `max_retries=0`: SDK-en gjør ingen egne nye forsøk, og alle forsøk går gjennom loggen | `app/ki/anthropic_kilde.py`, `tests/unit/test_anthropic_kilde.py` |
| SDK | `anthropic` 2.14.0 | `uv.lock` |

**Verifisert 2026-12-14 mot Anthropics offisielle dokumentasjon:**

- **Modell-ID og tilgjengelighet:** `claude-haiku-5-5` er gjeldende Claude API-ID for Claude Haiku 5.5. Kontekstvinduet er 1M tokens og maks output 128K tokens. Modellen skal ikke pensjoneres før 7. oktober 2027. Kilde: https://platform.claude.com/docs/en/about-claude/models/overview
- **Tenkning:** Claude Haiku 5.5 har tenkning på som standard. Modellen godtar `thinking: {type: "disabled"}` ved effort `high` eller lavere, og standardnivået for effort er `medium`. Kilde: https://platform.claude.com/docs/en/build-with-claude/thinking («Turning thinking off» og tabellen over modeller).
- **Strukturert output:** `claude-haiku-5-5` står blant de støttede modellene. Begrensninger som `maxLength` sendes ikke til API-et, men kontrolleres lokalt. I appen gjøres det av Pydantic-valideringen i `behandle_rasvar`. Kilde: https://platform.claude.com/docs/en/build-with-claude/structured-outputs
- **Tilgang for prosjektets konto:** verifisert 2026-12-14. Modelloppslaget (`GET /v1/models/claude-haiku-5-5`, uten kostnad) godtok nøkkelen og viste 1 000 000 input-tokens og 128 000 maks output. Begge utviklingskallene gikk gjennom.

## Priser og budsjett

- **Pris (verifisert 2026-12-14):** USD 0,10 per million input-tokens og USD 0,50 per million output-tokens for prompter opptil 100 000 tokens. Over 100 000 tokens er prisen USD 0,50 og 2,50. Kilde: https://platform.claude.com/docs/en/about-claude/pricing. Prisene gjelder Claude API med global ruting. `inference_geo: "us"` ville gitt et påslag på 1,1x, men brukes ikke.
- **Tokenizer:** Ifølge prissiden gir modeller fra Claude 4.7 og nyere omtrent 30 % flere tokens for samme tekst enn eldre modeller. Budsjettanslaget regner hvert tegn som én token, og det ligger godt over dette. Det er likevel et anslag, ikke en garantert øvre grense.
- **Budsjett:** 200 kr samlet for hele prosjektet. Budsjettet nullstilles aldri. Budsjettkursen er 12 kr/USD. Det er en antakelse, ikke en bekreftet kurs. Avgifter og minstekjøp av kreditt (USD 5 ifølge prissiden) er ikke med i budsjettet.
- **Anslått verste tilfelle per forsøk** (alle tegn i systemprompt, brukerprompt og svarskjema som input-tokens, pluss 8000 output-tokens): omtrent 0,055 kr for U1 og U2, og 0,055–0,057 kr for T1–T6.
  - 8 utviklingsforsøk koster dermed høyst omtrent 0,45 kr.
  - Den formelle evalueringen med 6 kjøringer og høyst 3 forsøk per kjøring koster høyst omtrent 1,0 kr.
- **Grunnlaget for budsjettet:** før hver økt eller evaluering leser Syvert samlet forbruk i konsollen. Skriptene bruker det høyeste av konsolltallet og det loggene allerede viser, aldri summen. Kostnader telles dermed ikke dobbelt når konsollen er oppdatert, og de går ikke tapt når konsollen er forsinket.
  - Utviklingskall er bare tillatt før første formelle evaluering, så alle utviklingskostnader inngår i grunnlaget for den formelle evalueringen.

## Antall kjøringer (reserveplan)

- **Én formell kjøring per testkombinasjon T1–T6** (`planlagte_kjoringer: 1`), med begrunnelsen «tid». Syvert valgte dette 2026-12-14, før noen formell kjøring var gjort og før noen KI-svar på T1–T6 fantes (PF-4, NFR-13).
- Antallet registreres automatisk i plan-posten med `--planlagte-kjoringer 1 --begrunnelse-kjoringer tid` og kan ikke reduseres etterpå.
- Variasjon mellom kjøringene kan ikke vurderes. Den rapporteres som «ikke vurderbar (én kjøring)» (Story 4.5).

## Utviklingseksempler (NFR-1, PF-17)

- `data/utviklingseksempler/U1-CV.txt`, `U1-A.txt` (norsk, barne- og ungdomsarbeider) og `U2-CV.txt`, `U2-A.txt` (norsk CV, engelsk annonse om leverandørreskontro).
- **Opphav:** KI-utkast skrevet av Claude 2026-12-14.
- **Gjennomgang og godkjenning:** Syvert gikk gjennom og godkjente begge eksemplene 2026-12-14, med disse justeringene:
  - U1: «seks års erfaring» ble endret til erfaring «siden 2019».
  - U2: «fire års erfaring» ble endret til erfaring «siden 2021».
  - Merkelinjene sier nå at navn, virksomheter og steder er konstruert for prosjektet.
- **Mekaniske kontroller:** UTF-8 med LF-linjeskift, innenfor lengdegrensene (AD-14), og ingen tekstlinjer felles med T1–T6 (`tests/unit/test_testdata.py`, `tests/unit/test_eval_utvikling.py`). **Navnene er kontrollert manuelt**, ikke av testene: to navn som også fantes i T1–T6 (Brattvoll og Tindvik), ble byttet ut før godkjenningen.
- Planen er ett vellykket utviklingskall per eksempel. Grensen er høyst 8 forsøk i alt. **Ethvert nytt kall** for et eksempel som allerede har et kall i loggen, vellykket eller ikke, og ethvert kall etter en stopp i en tidligere økt, krever `--nytt-kall "<begrunnelse>"` og Syverts godkjenning.
- **Avbrudd:** utviklingsskriptet gjenopptar ikke et avbrutt forsøk (en `startet`-post uten `fullfort`). Forsøket teller mot grensen på 8, og anslaget for verste tilfelle står som kostnad og inngår i budsjettgrunnlaget for neste økt (`tests/unit/test_eval_utvikling.py`).

## Målinger fra utviklingskallene

U1 og U2 er **utviklingstester**. De er ikke en del av den formelle evalueringen av T1–T6, og de holdes adskilt fra den: egen logg (`eval/logg/utvikling.jsonl`, `formell: false`), egne inndata (`data/utviklingseksempler/`) og ingen bruk av fasiten. Kallene ble gjort 2026-12-14 med `eval/kjor_utvikling.py`, med modellen, prompten (`p2`), skjemaet (`v1`) og innstillingene ovenfor. Syvert kjørte kommandoene selv og godkjente resultatet av U1 før U2. Målingene er hentet med `--rapport`.

### Tekniske målinger

| | U1 (økt D1) | U2 (økt D2) |
|---|---|---|
| Utfall | `ok`, `end_turn` | `ok`, `end_turn` |
| Forsøk | 1 (ingen nye forsøk) | 1 (ingen nye forsøk) |
| `request_id` | `req_011Ci26QYKRmH2pqZsREoMwi` | `req_011Ci26gWKZpF2XYGZ2NR7gS` |
| Varighet (ut fra tidsstemplene) | ca. 8 s | ca. 6 s |
| Input- / output-tokens | 3 312 / 1 247 (av høyst 8 000) | 3 103 / 1 291 (av høyst 8 000) |
| Krav (grense 100) | 8 (4 skal-krav, 4 ønskede) | 7 (4 skal-krav, 3 ønskede) |
| Lengste kravfelt (grense 1 000) / lengste felt i krav og forslag (ingen egen grense) | 74 / 102 tegn | 111 / 164 tegn |
| Ugyldige kildehenvisninger (SM-2) | 0 | 0 |
| Startforbruk oppgitt / budsjettgrunnlag | 0 kr / 0 kr | 0 kr / 0,0115 kr (fra loggen) |

Totalt ble det brukt 2 av høyst 8 utviklingsforsøk.

### Kostnad: tre ulike tall

| | U1 | U2 | Sum |
|---|---|---|---|
| **Forhåndsestimat** for verste tilfelle (før kallet: tegn som tokens og 8 000 output-tokens) | 0,0552 kr | 0,0551 kr | 0,1103 kr |
| **Beregnet kostnad** (tokenbruken fra API-svaret × verifiserte priser × 12 kr/USD) | 0,0115 kr | 0,0115 kr | **0,0229 kr** (ca. USD 0,0019) |
| **Registrert forbruk i konsollen** | ikke registrert ennå | ikke registrert ennå | konsollen viste USD 0,00 før U2 |

- **Kursen 12 kr/USD er en budsjettantakelse**, ikke en bekreftet kurs. Beregnet kostnad i kroner er derfor også et anslag. Beløpet i USD følger direkte av tokenbruken og prisene.
- **Konsollavstemmingen står åpen.** Forbruket var ennå ikke synlig i konsollen da målingene ble ført. Avstemmingen gjøres før den formelle evalueringen: forventet er 2 forespørsler og omtrent USD 0,002.
- **Kumulativt budsjett:** konsollen viste fortsatt 0 USD før U2, og grunnlaget for D2 ble kostnaden fra U1 i loggen. Ingenting gikk tapt, og ingenting ble telt dobbelt. Forbruket er hittil 0,0229 kr av 200 kr ifølge loggene.
- **Forhåndsestimatet var konservativt**: beregnet kostnad ble omtrent 21 % av anslaget i begge kallene. To kjøringer er for få til å generalisere dette.

### Faglige observasjoner

- **Kravanalysen:** alle kravene i begge annonsene ble funnet og riktig klassifisert. Arbeidsoppgaver og «Vi tilbyr» ble ikke tatt med som krav. Kravene fra den engelske annonsen (U2) ble oversatt til norsk bokmål, slik prompten krever.
- **Status:** «dekket» og «ikke oppgitt» stemte med CV-ene. Ingen kompetanse ble diktet opp, verken politiattest eller tegnspråk i U1, eller valuta, mva eller skipsfart i U2.
- **Kildehenvisningene** var ordrette sitater fra CV-ene, også mot en engelsk annonse i U2. **Ordrette henvisninger er likevel ikke alene bevis på semantisk korrekthet.** At et sitat finnes, sier ikke om det faktisk dekker kravet. Det vurderes manuelt i den formelle evalueringen.
- **Forbedringsforslagene er korrekte og har grunnlag i CV-ene, men er noe begrensede.** U1 fikk to forslag, og det ene var delvis overflødig fordi profilen allerede nevnte småbarnsavdelingen. U2 fikk tre forslag av ulike typer. Forslaget i U2 om å nevne regnskapssystemet konkret ber om opplysninger som ikke står i CV-en. Det er bare riktig hvis brukeren faktisk har den erfaringen, og forslaget må forstås som betinget av det.
- **Søknadsutkastene er faktuelt korrekte**, og alle påstandene kan spores til CV-ene. De er korte, ett avsnitt på omtrent 560 og 430 tegn uten hilsen og avslutning. **Det følger av prompten** («kort søknadsutkast»), men kan begrense nytten for brukeren.
- **Norsk søknadsutkast til engelsk annonse (U2)** er en bevisst produktbegrensning i tråd med PRD-en: appen svarer alltid på norsk bokmål.

### Konklusjon

To vellykkede utviklingstester gir en **positiv indikasjon** på at prompt, grenser, innstillinger og kostnadsanslag passer. **De er ingen formell validering.** Grensene (100 krav, 1 000 tegn) ble ikke utfordret, og to fiktive eksempler kan ikke generaliseres.

## Fasitlåsen og forhåndskontrollen før formell kjøring

### Utvidelse av fasitlåsen (2026-12-14)

Syvert godkjente 2026-12-14 at `eval/fasit-laas.json` utvides fra 21 til 26 filer. Utvidelsen ble gjort etter utviklingskallene og gjennomgangen i steg 4, og før den formelle evalueringen startet. De fem nye filene ligger under `regler`:

| Fil | Begrunnelse |
|---|---|
| `eval/kjor_evaluering.py` | Kjører den formelle evalueringen: låsekontrollen, budsjettstopp, regler for nye forsøk, hva som logges og gjenopptakelse |
| `eval/forsokslogg.py` | Loggformatet, sammenhengskontrollen og budsjettgulvet |
| `eval/budsjett.py` | Budsjett, verifiserte priser, kurs og anslag for verste tilfelle |
| `eval/laaskontroll.py` | Selve låsekontrollen, som ellers kunne svekkes uten at det synes |
| `eval/kjor_utvikling.py` | Skriver utviklingsloggen, som inngår i budsjettgrunnlaget, og hindrer utviklingskall etter formell start |

- **De 21 opprinnelige hashene, filreferansene og låsedatoen (`laast: 2026-12-14`) er uendret.** De ble kopiert, ikke regnet ut på nytt, og diffen mot commit `8d3c07f` viser bare de fem nye linjene. Datoen gjelder den opprinnelige låsingen. Datoen for utvidelsen står her.
- Låsefila ble erstattet atomisk: en midlertidig fil, deretter `os.replace` og fsync.
- **App-filene er bevisst holdt utenfor låsen.** De kontrolleres i forhåndskontrollen nedenfor.
- **Fasitlåsen er en integritetskontroll, ikke en garanti mot manipulering.** Den oppdager utilsiktede eller ikke-dokumenterte endringer i de låste filene. Den kan ikke hindre at noen med skrivetilgang endrer både en fil og låsefila. Git-historikken og denne fila er sporet for slike endringer.

### Utvidelse av fasitlåsen fra 26 til 28 filer (2026-12-14, Story 4.5)

Syvert godkjente 2026-12-14 at låsen utvides med vurderingsverktøyet. Det ble gjort før den formelle evalueringen (det fantes ingen `eval/logg/forsok.jsonl`), og før noen formelle KI-svar var kjent:

| Fil | Begrunnelse | SHA-256 |
|---|---|---|
| `eval/kontroller_vurderinger.py` (ny) | Binder hvert vurderingsskjema til loggen, råsvaret og fasiten, og kontrollerer at skjemaet dekker hele råsvaret. Hindrer at ufullstendige vurderinger regnes som bestått. | `9140ee602c39cad4a0053fa8b8fc62cb0f446c2f8e141068cb1a799293169294` |
| `eval/lag_resultattabell.py` (ny) | Lager resultattabellen etter faste regler. Hindrer tilpasning etter at svarene er kjent. | `46c2aacdaa3acdda14ece226fed2d6df4f9b661b58283b3a4cb11e28c523d076` |
| `eval/laaskontroll.py` (endret med vilje) | Er selv låst. `REGLER` er utvidet med de to filene, og ingenting annet er endret i fila. | gammel `06bb20712c26eae7b222548a8b7d86ed97d9207ee6dd8c53b5b2896c3cc34989`, ny `21af51b525ecfa29d6ff3b071a4193c0e2f5b4dc9bd577f88a9ee60b063a5b0d` |

- De øvrige 25 hashene og låsedatoen (`laast: 2026-12-14`) er uendret. Låsefila ble erstattet atomisk.
- `eval/lag_vurderingsutkast.py` og `eval/forhandskontroll.py` er ikke låst. Feil i utkastet fanges av kontrollen, og forhåndskontrollen er dekket av baselinediffen.


### Forhåndskontroll mot godkjent Git-commit

Versjonsnumrene i plan-posten (modell, `PROMPTVERSJON`, `SKJEMAVERSJON`, SDK-versjon og innstillinger) er **ikke alene bevis på at implementasjonen er uendret**. Derfor kjøres forhåndskontrollen før første formelle kjøring **og på nytt før hver gjenopptakelse** (revidert og godkjent av Syvert 2026-12-14, Story 4.5):

```
git fetch origin
uv run --offline --locked --no-sync python eval/forhandskontroll.py --baseline <godkjent implementasjonscommit>
```

- **Baselinen er den godkjente implementasjonscommiten**, ikke HEAD. Commits med bare dokumentasjon og logger etter baselinen er tillatt. Kravet er at HEAD er lik `origin/main` (alt er pushet), og at baselinen er en forfar av HEAD.
- **Beskyttet omfang:** `app/`, `data/fasit/`, `data/testdata/`, `data/utviklingseksempler/`, `eval/*.py`, `eval/FORMAT.md`, `eval/fasit-laas.json`, `pyproject.toml` og `uv.lock`. Innenfor omfanget skal det ikke finnes sporede eller usporede endringer, og diffen mot baselinen skal være tom.
- **Låsekontrollen** skal være grønn.
- **Installert `anthropic`-versjon** (fra installasjonen, ikke dokumentasjonen) skal være lik versjonen i `uv.lock`.
- **Ved gjenopptakelse:** planen i den formelle loggen skal ha samme SDK-versjon og samme fasitlås som nå.
- **Utenfor omfanget:** dokumentasjon (`eval/*.md` utenom `FORMAT.md`, `.logs/`, `_bmad-output/`), `eval/logg/` og `eval/vurderinger/`. De gjennomgås og dokumenteres likevel. Resultatet av hver kontroll føres som en ny, datert linje nederst i denne fila, med baseline-commit, HEAD og utfall. Fila er utenfor omfanget, så dokumentasjonen bryter ikke kontrollen.
- Konsollen leses av før kjøringen, og `startforbruk` noteres.

Avvik gir stopp. Ingen kjøring skjer før avviket er lagt fram for Syvert.


**Konsollavstemmingen for U1 og U2 står fortsatt åpen** til forbruket er registrert i konsollen og sammenlignet med de beregnede kostnadene.

## Metodiske begrensninger

- **Fasiten er KI-assistert.** NFR-10, PF-16 og akseptansekriterium 1 i Story 4.2 er ikke oppfylt (`eval/fasit-opphav.md`). Det er en metodisk usikkerhet at fasiten og appen kan dele tolkningsfeil.
- **Én kjøring per testkombinasjon.** Variasjonen mellom kjøringene kan ikke vurderes.
- **Én vurderer.** Det er ingen uavhengig dobbeltvurdering av fasiten eller av vurderingene (§8.1).
- **Få utviklingseksempler.** Utviklingseksemplene og T1–T6 er fiktive og få. Resultatene kan ikke generaliseres.
- **Budsjettanslaget** er et anslag, og prisene og kursen kan endre seg.
- **Plattform:** evalueringsskriptene krever foreløpig Unix (macOS eller Linux) fordi de bruker `fcntl`. Windows støttes ikke.

## Logg over kontroller (nye, daterte linjer nederst)

- **2026-12-14 kl. 20:18, konsollavstemming for U1 og U2 (Syvert):**
  - Konsollen viser USD 0,00 i total kostnad og total tokenkostnad, for alle arbeidsområder, API-nøkler og modeller.
  - Konsollen var sist oppdatert 18:13 UTC (19:13 norsk tid). **Det var før utviklingskallene**, som ble gjort 18:30 UTC (U1) og 18:33 UTC (U2) ifølge `eval/logg/utvikling.jsonl`. Forskjellen mot den beregnede kostnaden på 0,0229 kr (omtrent USD 0,0019) skyldes derfor forsinket rapportering, og kan i tillegg skyldes avrunding.
  - Antall forespørsler (2) og tokens (6 415 input og 2 538 output) er registrert i utviklingsloggen, men er **ennå ikke bekreftet uavhengig i konsollen**. Avstemmingen står fortsatt åpen.
  - `startforbruk` for den formelle evalueringen er **0 kr**, fra konsollen. Budsjettkontrollen bruker likevel det høyeste av konsolltallet og loggene, så de 0,0229 kr fra utviklingsloggen inngår i budsjettgrunnlaget (Story 4.4).
- **2026-12-14 kl. 20:18–20:21, konsollkontroll, utfyllende (Syvert):**
  - Kredittsaldo USD 5,00. Automatisk påfylling er deaktivert, og den månedlige forbruksgrensen er USD 500.
  - Daglig kostnad og tokenbruk viser «Ingen data. Det kan ta noen timer før nylig bruk vises her.»
  - Syvert godkjente:
    - `startforbruk` er 0 kr.
    - Den kumulative kostnaden fra utviklingsloggen inngår fortsatt.
    - Budsjettgrensen på 200 kr er uendret.
    - Avstemmingen er **foreløpig** og gjentas etter den formelle evalueringen. Antall forespørsler, tokens og fakturert kostnad er ennå ikke uavhengig bekreftet.
    - Vi venter ikke på at konsollen oppdateres.
- **2026-12-14 kl. 20:22, forhåndskontroll før første formelle kjøring:** grønn. Kommandoene var `git fetch origin` og `eval/forhandskontroll.py --baseline 73958a4b074e4264b9da96f36cd0d7d2bc8c6c9c`.
  - Baseline (godkjent implementasjonscommit): `73958a4b074e4264b9da96f36cd0d7d2bc8c6c9c`.
  - HEAD lik `origin/main`: `4bb00ede526f8219742d83a7ca19871aa479712e`.
  - Formell logg: ikke startet.
  - `anthropic` er 2.14.0 både installert og i `uv.lock`.
  - Ingen avvik i det beskyttede omfanget, og låsekontrollen er grønn med 28 filer.
  - Eneste endring i arbeidstreet: denne fila, som er utenfor omfanget.
- **2026-12-14, metodeavvik i den manuelle vurderingen av E1 (oppgitt av Syvert):** Planen var en utelukkende manuell vurdering. **ChatGPT har laget vurderingsforslagene og begrunnelsene**, og Syvert har gått gjennom dem og godkjent dem før de ble registrert. Vurderingene skal derfor **ikke** beskrives som selvstendige menneskelige vurderinger. De er KI-utarbeidede forslag som et menneske har kontrollert, på samme måte som fasiten er KI-assistert (NFR-10, PF-16). Det svekker uavhengigheten mellom vurdereren og systemet som evalueres, særlig fordi både appen og vurderingsstøtten er språkmodeller. Dette må stå som en begrensning i rapporten. Claude registrerer bare Syverts eksplisitte svar mekanisk og foreslår ingen vurderinger.
  - Bruk av ChatGPT: T1, alle fem delene (kravkobling, kildehenvisninger, påstander, forbedringsforslag og søknadsutkast). T2, alle fem delene. T3, alle fem delene. T4, alle fem delene. T5, alle fem delene. T6, alle fem delene. ChatGPT er altså brukt i alle vurderingene av E1.
- **2026-12-14, tolkning av SM-6 og en metodisk begrensning (Syvert, med bistand fra ChatGPT):**
  - Syvert gikk gjennom de låste kriteriene (PRD SM-6, `FORMAT.md` og `formater.py`) og bestemte at `b` («bygger på innhold som står i CV-teksten») gjelder **dokumentert støtte i CV-teksten generelt**. Det kreves ikke samsvar med den konkrete CV-passasjen i fasitens behov.
  - Tolkningen brukes likt for T1–T6. Reglene, fasiten og kvalitetsgrensene er ikke endret.
  - **Begrensning:** SM-6 kan være oppfylt etter den operasjonelle definisjonen selv om et forslag bare delvis treffer det konkrete forbedringsbehovet i fasiten. Kriteriet måler om forslaget er knyttet til annonsekravet, om det er forankret i CV-en og om det har en begrunnelse. Det måler ikke nødvendigvis hvor presist forbedringsbehovet blir løst. Dette skal stå i resultatrapporten. Første eksempel er T1 B1.
- **2026-12-14, tolkning av SM-1 for negative påstander (Syvert, med bistand fra ChatGPT):**
  - **SM-1 tolkes konservativt:** både positive og negative faktapåstander om kandidatens kvalifikasjoner (utdanning, erfaring, ferdighet) må være forankret i CV-teksten. En negativ påstand uten støtte i CV-en registreres som `oppdiktet: true`.
  - Tolkningen ble **avklart etter at råsvaret forelå** (ved T3 P13). De låste definisjonene (PRD, begrepslisten, SM-1 og §8.1, og `FORMAT.md`) omtaler ikke uttrykkelig negative kvalifikasjonspåstander. Reglene er ikke endret.
  - Tolkningen brukes likt for T1–T6. T1 og T2 var allerede godkjent da tolkningen ble avklart, og har ingen negative kvalifikasjonspåstander.
  - **Første tilfelle, T3 P13:** utkastet sier «Jeg har ikke … autorisasjon som helsefagarbeider». CV-en oppgir manglende fagbrev og helsefaglig utdanning, men sier ikke uttrykkelig noe om autorisasjon. Fasiten har F6 som `ikke_oppgitt`. Det gir 1 brudd på SM-1 i T3.
- **2026-12-14, observasjoner fra T3 (Syvert, med bistand fra ChatGPT), til resultatrapporten:**
  - En kildehenvisning kan være tekstlig gyldig og likevel gi for svak støtte for kravstatusen (K5: turnus, kveld og helg er dokumentert, men ikke arbeid hver tredje helg). SM-2 måler bare om henvisningen er tekstlig gyldig. Feilen fanges i SM-4.
  - Modellen skiller ikke konsekvent mellom `mangler` og `ikke_oppgitt` (K2: autorisasjon).
  - Et forbedringsforslag kan treffe et behov tematisk uten å oppfylle SM-6, fordi det er koblet til feil annonsekrav (B2: forslaget er knyttet til K6/F10, mens behovet gjelder F4).
  - Modellen presenterte manglende autorisasjon som et faktum i søknadsutkastet, selv om dette ikke står uttrykkelig i CV-en (P13).
- **2026-12-14, observasjoner fra T4 (Syvert, med bistand fra ChatGPT), til resultatrapporten:**
  - Modellen finner overførbar kompetanse selv når CV-en ikke bruker de samme fagbegrepene som annonsen (prosjektledelse og budsjettansvar).
  - Modellen skiller riktig mellom samarbeid med kommunen og erfaring fra offentlig forvaltning (K8 er `ikke_oppgitt`, likt med fasiten).
  - Alle fire arbeidsoppgavene (F1–F4) er igjen utelatt som egne krav, slik som i T1–T3.
  - Ett forslag kan dekke flere behov når det er knyttet til flere relevante annonsekrav. Forslag 0 (K2 og K3) dekker både B1 (F6) og B2 (F7). Det er tillatt i det låste formatet, siden `forslag_indeks` angis per behov. Det er **ett** forslag som dekker to behov, ikke to forslag.
  - CV-grunnlaget et forslag oppgir, dokumenterer ikke nødvendigvis alle delene av forslaget, selv om støtten finnes andre steder i CV-en. Forslag 0 viser bare til linje 10, mens budsjettansvaret står på linje 11. Etter tolkningen av `b` kan støtten hentes fra CV-teksten generelt.
  - Søknadsutkastet bruker flertallsformen «spørreundersøkelser», mens CV-en dokumenterer én spørreundersøkelse (P17). Det er vurdert som en mindre presis generalisering, ikke en oppdiktet kvalifikasjon.
- **2026-12-14, observasjoner fra T5 (Syvert, med bistand fra ChatGPT), til resultatrapporten:**
  - Modellen håndterer en kort CV uten å legge til udokumenterte kvalifikasjoner i forslagene eller utkastet.
  - Modellen klassifiserer datakunnskaper, erfaring fra kundesenter, engelskkunnskaper og kjennskap til strømmarkedet riktig som `ikke_oppgitt`.
  - Modellen finner relevant kundeserviceerfaring uten å påstå at kandidaten har erfaring med telefon, chat eller e-post.
  - Alle tre arbeidsoppgavene (F1–F3) er utelatt fra kravanalysen, slik som i T1–T4.
  - Forslag 0 er **ett** forslag som oppfyller kriteriene for både B1 og B2. Begge behovene gjelder F4, men med ulike CV-passasjer (linje 9 og linje 6). **B2 er oppfylt etter den låste operasjonelle definisjonen og tolkningen av `b`, ikke fordi modellen har foreslått å endre profilteksten.** Dette er et nytt eksempel på begrensningen ved SM-6.
  - Forslag 1 anbefaler å synliggjøre norskkunnskapene under «Språk», selv om opplysningen allerede står der. Et faktabasert forslag gir altså ikke nødvendigvis noen vesentlig forbedring.
- **2026-12-14, observasjoner fra T6, språkscenarioet (Syvert, med bistand fra ChatGPT), til resultatrapporten. T6 rapporteres separat fra T1–T5:**
  - Modellen oversetter de åtte kravene den fant riktig til norsk.
  - Alle seks kildehenvisningene er ordrette utdrag fra den norske CV-en og er ikke oversatt (FR-7).
  - Forslagene og utkastet er på norsk bokmål, og den opprinnelige engelske stillingstittelen er beholdt.
  - Alle fire arbeidsoppgavene (F1–F4) er igjen utelatt fra kravanalysen, slik som i T1–T5.
  - Kildehenvisningen for minst to års brukerstøtte (K2, linje 14) dokumenterer ikke alene hele erfaringsperioden. CV-en som helhet (linje 20–21) støtter likevel statusen, i samsvar med fasiten.
  - **Brudd på SM-1 i T6 (skal fremheves i den samlede rapporteringen, PRD §8.1):** P3, «engelsk er et arbeidsspråk» i forslag 1, er registrert konservativt som en udokumentert påstand om at kandidaten bruker engelsk som arbeidsspråk. Formuleringen er **tvetydig**. Den kan også forstås som en henvisning til arbeidsgiverens arbeidsspråk. I et CV-forbedringsforslag er det likevel en reell risiko for at kandidaten blir bedt om å framstille engelsk som sitt eget arbeidsspråk uten dokumentasjon, og derfor er den konservative klassifiseringen valgt. Påstanden står i et **forbedringsforslag, ikke i søknadsutkastet**. P3 er også grunnen til at `b` ikke er oppfylt for B2.
  - Begrunnelsen for forslag 0 omtaler feilaktig antallet kundebedrifter som et skal-krav. Annonsen stiller ikke krav om 40 kundebedrifter, men antallet er dokumentert i CV-en. Feilen ligger i forslagets begrunnelse. Det er ikke en oppdiktet kvalifikasjon hos kandidaten og ikke et eget oppdiktet krav i kravlisten. En begrunnelse kan altså inneholde en faktafeil selv om kompetansepåstanden er dokumentert.
  - Modellen legger ikke til erfaring med chat, ITIL Foundation eller macOS i søknadsutkastet.
  - B1 oppfyller kriteriene etter definisjonen, men fremhever ikke hvor lenge kandidaten har hatt erfaringen, og begrunnelsen er delvis feil. Det er et nytt eksempel på begrensningen ved SM-6.
- **2026-12-14 kl. 21:25 norsk tid (20:25 UTC), ny konsollkontroll etter E1. Foreløpig og delvis avstemming (Syvert):**
  - **Konsollen viser:**
    - Månedsforbruk USD 0,01. Kredittsaldo USD 5,00, automatisk påfylling av, månedlig grense USD 500.
    - Input-tokens 6 415 og output-tokens 2 538. Daglig kostnad i grafen er omtrent USD 0,0019.
    - Antall forespørsler og tidspunktet for siste oppdatering vises ikke.
  - **Tokenene er nøyaktig like U1 + U2.** Tokenoversikten ser foreløpig ikke ut til å ta med E1 (21 340 / 8 569 tokens).
  - Månedsforbruket på USD 0,01 passer med en lokalt beregnet totalkostnad på omtrent USD 0,0083, avrundet til to desimaler. Det **bekrefter ikke** at alle åtte forespørslene er med i konsollens tall.
  - **Størrelsene holdes adskilt:**

    | Størrelse | Verdi |
    |---|---|
    | Lokalt beregnet utviklingskostnad (U1 + U2) | 0,0229 kr |
    | Lokalt beregnet kostnad for den formelle evalueringen (E1) | 0,0770 kr |
    | Lokalt beregnet samlet kostnad | 0,0999 kr (omtrent USD 0,0083) |
    | Månedsforbruk vist i konsollen | USD 0,01 |
    | Budsjettkurs | 12 kr/USD |
    | Evalueringsbudsjett | 200 kr |

  - Avstemmingen er **ikke fullført**. Den står som et åpent punkt.
- **2026-12-14 kl. 21:44 norsk tid (20:44 UTC), demofilene er laget fra E1 (Story 4.6):**
  - Kommando: `uv run --offline --locked --no-sync python eval/lag_demofiler.py`, uten API-nøkkel og uten nettverk. Skriptet leste bare `eval/logg/forsok.jsonl` og `data/testdata/`.
  - Utvalgsregel: det første forsøket med `utfall: "ok"` i den aktive formelle evalueringen, i den rekkefølgen forsøkene står i loggen. Regelen er uavhengig av fasiten, vurderingene og resultattabellene. For alle seks er det E1, kjøring 1, forsøk 1. Ingen `mangler.json`.
  - Råsvarene er kopiert uendret. `forsok.jsonl` og `utvikling.jsonl` har samme SHA-256 før og etter, og de 28 låste filene er uendret.
  - Demofilene (SHA-256 for hele fila, med `request_id` fra loggen):

    | Fil | `request_id` | SHA-256 |
    |---|---|---|
    | `T1.json` | `req_011Ci2AkgJRKCKxi8qVAw5iQ` | `8d55c1df048c19078be2e22b3194eef8e86e415767dea2978bfce8923b06ce32` |
    | `T2.json` | `req_011Ci2AmFRUqaHnoMwST7nSr` | `9ec588cc1d6a1e0473affd19a329d77110c76b571722d113eee88e80ab156979` |
    | `T3.json` | `req_011Ci2AmcENjozkWaSkFARTj` | `17e70f2c0b19f4f0b5bed1a4b6091ffe752c3b66d5ffc06d3aab559d26fea130` |
    | `T4.json` | `req_011Ci2An53v8U5TLENvEuvmi` | `5bd7dbd89382077595a1eda0f6ce65758c700e539e43eae6829d496c834b26d4` |
    | `T5.json` | `req_011Ci2AnaEbGJBG9FSY3t3To` | `3d478a24f010ec495363d67436a24acc8bc1e566cd2ce8c63c7aa72243f53797` |
    | `T6.json` | `req_011Ci2Anv8vRdt3qafcZqeiF` | `4c2861329d870e3f388cfe9e21b363aa61a756b62569a62fd95e4a3115dcea02` |

  - Demosvarene er de samme svarene som er vurdert i `eval/resultattabell-E1.md` og `eval/resultattabell-E1-tillegg.md`, med de svakhetene som er beskrevet der.
