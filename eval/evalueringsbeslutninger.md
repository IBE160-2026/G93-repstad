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
