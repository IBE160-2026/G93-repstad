---
type: review
reviewer: rubric
target: ARCHITECTURE-SPINE.md (status draft, 2026-11-27)
date: 2026-11-27
---

# Rubrikkgjennomgang – Architecture Spine

## Konklusjon

**Godkjent med endringer.** Spinen er solid: paradigmet er tydelig, AD-ene har konkrete og stort sett håndhevbare regler, memlog-beslutningene merket «(by user)» er fulgt, og de fleste divergenspunktene for E1–E6 er låst. Ingen kritiske funn. Fire funn med høy alvorlighet bør rettes før epics og stories brytes ned. De gjelder feilklassifisering, linjeskift og hash i demofilene på Windows, hvor nøkkelen leses, og hvilket forsøk demofilene hentes fra. De øvrige funnene er presiseringer.

| Alvorlighet | Antall |
| --- | --- |
| Kritisk | 0 |
| Høy | 4 |
| Middels | 8 |
| Lav | 9 |

## Sjekkliste

| Punkt | Vurdering |
| --- | --- |
| Låser de reelle divergenspunktene for E1–E6 | Stort sett. Mangler: avbildning fra SDK-unntak til feiltype og HTTP-status (H1), kontrakt for forespørsel og svar i API-et (M2), hvordan mock-porten settes inn (M5), lengdegrenser i frontend (M4) |
| Regler som kan håndheves og hindrer divergensen | Ja for AD-1, 2, 7, 8, 11–14, 19. Svakere for AD-4 (plassering, M1), AD-10 (ufullstendig typeliste, H1), AD-16 (utvalgsgrunnlag, H4) |
| Deferred kan ikke føre til divergens | OK. Ingen utsatt post berører grensesnitt mellom enheter |
| Navngitt teknologi er kontrollert som gjeldende | OK. Alle versjoner i Stack har en (version)-post i memlog datert 2026-11-27. Python 3.14 er bevisst valgt fremfor 3.15.2 (memlog l. 18–20) |
| Dekker PRD-ens evner | Ja for FR-1–FR-22. Huller i NFR-8 (kostnadsoverslag i kroner, M7) |
| Operasjonell ramme | Lokal drift, leverandørstrategi, logging og kommandoer er avgjort. **Støttede plattformer (Windows/macOS/Linux) mangler** (H2, M8) |
| Motstrid mellom AD-er | AD-11 mot AD-6 (M3), AD-3/konvensjon mot AD-1 for `eval/` (H3), AD-4 mot sekvensdiagrammet (M1) |
| Motstrid mot «(by user)» i memlog | Ingen. Mellomromssettet (AD-14/AD-8) er bare en «(by coach)»-beslutning og er bredere enn det brukeren godkjente for kildekontrollen (L3) |
| Skille mellom besluttet, antakelser, åpne spørsmål og utsatt | Godt skilt. Små unntak: `purpose` er fortsatt «avklares» i memlog (L9) |
| Mermaid-diagrammer | Alle fire er syntaktisk gyldige (flowchart med `-- "tekst" -->`, subgraph, sequenceDiagram med `alt/else`, classDiagram med kardinaliteter). Innholdsavvik: se M1 og L5 |
| Kortfattet og forståelig for faglærer og sensor | Ja. Strukturen og «Prevents»-linjene gjør spinen lett å lese. Lengden (ca. 410 linjer) er akseptabel |
| Ingen begrunnelser som hører hjemme i memlog | Stort sett oppfylt. Noen forbehold står i reglene, men de er presiseringer brukeren har bedt om (L9) |

## Funn

### Høy

#### H1 – Feiltypene dekker ikke alle utfall, og avbildningen fra unntak og HTTP-status er ikke låst (AD-10, AD-11, AD-12)

**Problem:** AD-10 har åtte feiltyper, men flere reelle utfall har ingen type:
- 5xx og «overloaded» (529) fra leverandøren
- 400 fra leverandøren, for eksempel ugyldig forespørsel eller tom kreditt
- 422, 415 og 400 fra FastAPI (AD-12 og AD-13 krever en global feilbehandler, men sier ikke hvilken `type` den returnerer)
- avvist Host
- uventet intern feil
- feilet SHA-256-kontroll i `app/demo` (AD-16)

Det er heller ikke bestemt hvilket SDK-unntak som gir hvilken type (`AuthenticationError`, `PermissionDeniedError`, `RateLimitError`, `APIConnectionError`, `APITimeoutError`/`TimeoutError`, `InternalServerError`, `BadRequestError`) eller hvilken HTTP-statuskode hver type får. Adapteren, feilbehandleren, `web/js/api.js` og testene for FR-19 vil dermed velge hver sin løsning.

**Forslag:** Legg til en tabell i AD-10 med kolonnene *utfall eller unntak → `type` → HTTP-status*. Utvid typelisten med for eksempel `tjenestefeil` (5xx, 529, uventet 4xx fra leverandøren), `ugyldig_foresporsel` (422, 415, 400 og Host) og `intern_feil` (inkludert feilet integritetskontroll av demofil). Bestem også at tom kreditt eller betalingsfeil gir `kvote`. Hvis 5xx skal vises som `nettverksfeil`, må det stå eksplisitt.

#### H2 – Linjeskift og tegnkoding kan bryte SHA-256-kontrollen og demomodus på Windows (AD-16, AD-17, operasjonell ramme)

**Problem:** AD-16 hasher CV- og annonsefilene. Repoet har ingen `.gitattributes`. Git for Windows har som standard `core.autocrlf=true` og sjekker ut tekstfiler med CRLF. Da feiler integritetskontrollen, og demomodus virker ikke for en sensor på Windows (NFR-14, NFR-17, UJ-2). Python 3.14 bruker dessuten ikke UTF-8 som standardkoding på Windows, så `open()` uten `encoding` kan gi feil tekst med æ, ø og å.

**Forslag:**
1. Legg til i AD-16 eller AD-17: `.gitattributes` med `data/** -text` (eller `eol=lf`), slik at filene hashes byte for byte uansett operativsystem.
2. Legg til en konvensjon: all fillesing og -skriving bruker `encoding="utf-8"` (og `newline=""` der byte-identitet er viktig).
3. Legg til en test som feiler hvis en fil i `data/` inneholder `\r\n`.

#### H3 – Hvor API-nøkkelen leses, er i strid med AD-1 for `eval/`, og SDK-en leser miljøet selv (AD-3, AD-1, Konsistenskonvensjoner/Konfigurasjon)

**Problem:** AD-3 og konvensjonen sier at bare `app/api/konfig.py` leser miljøet. Ifølge AD-1 importerer `eval/` bare fra `app/core` og `app/ki`, men evalueringen trenger nøkkelen. Den må da enten bryte AD-1 eller lese miljøet selv, noe som bryter konvensjonen. I tillegg leser Anthropic-SDK-en selv `ANTHROPIC_API_KEY`, `ANTHROPIC_BASE_URL` og `ANTHROPIC_LOG` når klienten opprettes uten argumenter. Da er det i praksis ikke lenger bare `konfig.py` som leser miljøet.

**Forslag:** Flytt konfigurasjonen til et lag både `app/api` og `eval/` kan bruke, for eksempel `app/konfig.py` eller `app/ki/konfig.py`, og oppdater AD-1, AD-3, kildetreet og konvensjonen. Legg til i AD-3 at adapteren alltid oppretter klienten med eksplisitt `api_key=` og `base_url=`, slik at SDK-en ikke henter verdier fra miljøet uten at det er bestemt.

#### H4 – `lag_demofiler.py` kan velge forsøk fra feil evaluering (AD-15, AD-16)

**Problem:** `forsok.jsonl` er en logg der poster bare legges til. Den vil etter hvert inneholde forsøk fra flere kombinasjoner av modell, promptversjon og skjemaversjon, og trolig også prøvekjøringer under utvikling. AD-16 sier «det første gyldige og fullstendige forsøket i tidsrekkefølge», men ikke *innenfor hvilken evaluering*. Da kan demofilen komme fra en gammel promptversjon, noe som bryter NFR-12 og SM-C5. Det er heller ikke definert hva som er et «gyldig og fullstendig» forsøk.

**Forslag:**
1. Legg til feltet `evaluering_id` (og `formell: true/false`) i hver post i AD-15.
2. Bestem i AD-16 at utvalget bare gjelder den aktive formelle evalueringen, altså samme modell, promptversjon og skjemaversjon som i `prompts.py`.
3. Definer «gyldig og fullstendig» som: ingen feiltype, `stop_reason` er ikke `refusal` eller `max_tokens`, og svaret består strukturell validering. Nedgradering i kildekontrollen gjør ikke svaret ugyldig.

### Middels

#### M1 – Det er uklart hvor `kjor_analyse` og `vis_lagret` ligger, og om porten er asynkron (AD-4, AD-1, AD-3, diagrammet «Flyt for én analyse»)

**Problem:**
- AD-4 legger begge inngangene til «pipelinen» (`app/core/pipeline.py`). `vis_lagret` leser filer, og det forbyr AD-1 i `core`.
- Sekvensdiagrammet viser at det er `app/api` som kaller inputkontrollen, `ki` og `behandle_rasvar`, ikke `kjor_analyse`.
- AD-11 krever asynkron klient, men porten `KIKilde` er ikke definert som `async`. Mock-porten kan dermed bli synkron.

**Forslag:** Bestem eksplisitt:
- `kjor_analyse` ligger i `app/core/pipeline.py`, er `async` og tar porten som argument.
- `vis_lagret` ligger i `app/demo/innlaster.py`: den leser filer, kontrollerer hash og kaller deretter `behandle_rasvar`.
- Begge metodene i `KIKilde` er `async def`.

Oppdater sekvensdiagrammet slik at `A->>C: kjor_analyse(port, input)` erstatter de tre separate kallene.

#### M2 – Det mangler en kontrakt for forespørsler og svar i API-et (API-flate, AD-6, AD-14)

**Problem:** Kolonnene «Inn» og «Ut» i tabellen over API-flaten er prosa. Det er ikke bestemt:
- hvilke felt svaret på `POST /api/analyse` og `GET /api/demo/{T}` har (`ValidertResultat`: `antall_nedgradert`, `metadata`, valgfritt `soknadsutkast`)
- hvordan `analysert_input` og den validerte kravanalysen ser ut i `POST /api/soknadsutkast`
- om serveren validerer kravanalysen fra nettleseren og kjører lengdekontroll på `analysert_input`

Serveren er tilstandsløs, så alt dette kommer fra nettleseren, og frontend og backend vil divergere.

**Forslag:** Legg til en ny AD eller en underseksjon med Pydantic-modeller for forespørsler og svar i `app/api` (navn og felt). Bestem at:
- `POST /api/soknadsutkast` validerer kravanalysen mot `Annonsekrav`-skjemaet og kjører AD-14-kontrollen på `analysert_input`
- `GET /api/status` også returnerer lengdegrensene (se M4)

#### M3 – «Prøv igjen» er i strid med «nytt søknadsutkast bruker analysert_input» (AD-11 mot AD-6)

**Problem:** AD-11 sier at «Prøv igjen» alltid sender det som står i feltene nå. AD-6 sier at nytt søknadsutkast aldri sender nåværende feltinnhold, men `analysert_input`. Når genereringen av et nytt utkast feiler og brukeren trykker «Prøv igjen», sier reglene to forskjellige ting.

**Forslag:** Endre AD-11 til: «Prøv igjen gjentar den samme handlingen med de samme inndataene som handlingen bruker (analyse: nåværende felt etter ny lengdekontroll; nytt søknadsutkast: `analysert_input` og validert kravanalyse).»

#### M4 – Lengdegrensene og tellemetoden er ikke låst for frontend (AD-14)

**Problem:** Mellomromssettet skal speiles i `web/js`, men det står ikke hvordan grensene 300/200/15 000 kommer til frontend. Det står heller ikke eksplisitt at JavaScript må telle kodepunkter (`[...s].length`) og ikke UTF-16-enheter (`s.length`). Det er heller ikke bestemt hvordan testvektorene kjøres mot JavaScript (memlog: via Playwright).

**Forslag:** Legg til i AD-14:
- Grensene leveres til frontend via `GET /api/status`, eller blir duplisert med en test som sammenligner verdiene.
- JavaScript teller med `Array.from(s).length`.
- Testvektorene i `tests/mockdata/` kjøres mot JavaScript i en Playwright-test.
- Hvis begge feltene er for korte, bestem om svaret gir én eller to feil (`felt` er ett felt i AD-10).

#### M5 – Hvordan mock-porten og startmodus settes inn i testene, er ikke bestemt (AD-19, AD-5)

**Problem:** API- og nettlesertestene må starte appen med mock-porten og med eller uten nøkkel. Uten en fast mekanisme vil ulike tester bruke `monkeypatch`, `dependency_overrides` eller globale variabler.

**Forslag:** Bestem i AD-19 eller AD-1 at det finnes en fabrikkfunksjon `lag_app(konfig, port)` i `app/api/main.py`, og at porten hentes via en FastAPI-avhengighet (`Depends`). Testene bruker `dependency_overrides` eller fabrikken. Nettlesertestene starter Uvicorn i en fixture med mock-porten. Bestem også at `TestClient` bruker `base_url="http://127.0.0.1"`, så `TrustedHostMiddleware` ikke avviser testene.

#### M6 – Ingenting sikrer at promptversjonen og skjemaversjonen endres når innholdet endres (AD-3, AD-7, AD-15)

**Problem:** Skjemaene ligger i `app/core/modeller.py`, mens skjemaversjonen ligger i `app/ki/prompts.py`. Hvis noen endrer en prompt eller et skjema uten å øke versjonen, blandes resultater fra ulike versjoner (NFR-12, SM-C5), og AD-15 og AD-16 kan ikke oppdage det.

**Forslag:** Legg til i AD-3: `prompts.py` registrerer SHA-256 av prompttekstene og av det genererte JSON-skjemaet for hver versjon. En enhetstest feiler hvis hashen ikke stemmer med den registrerte versjonen. Hashen tas med i metadataene i AD-15 og AD-16.

#### M7 – Kostnadsoverslaget i kroner og vekslingskursen mangler (NFR-8, AD-15)

**Problem:** NFR-8 krever et dokumentert overslag over kostnaden per analyse og for en full evaluering. Spinen har bare antakelser om tokenbruk. Budsjettkontrollen i AD-15 sammenligner kostnader i USD med et budsjett på 200 kr, men vekslingskursen og budsjettkonstanten er ikke fastsatt.

**Forslag:** Legg inn under Stack eller Foreløpige antakelser:
- per kall: ca. USD 0,00165 (4 000 × 0,10 + 2 500 × 0,50 per million tokens)
- verste tilfelle: ca. USD 0,0044 (`max_tokens=8000`)
- full evaluering: høyst 54 forsøk
- totalt: ca. 150 kall
- en fast, konservativ vekslingskurs (kr per USD) med dato

Legg til i AD-15 at budsjettet (200 kr) og kursen er konstanter i `eval/`.

#### M8 – Støttede plattformer er ikke bestemt (operasjonell ramme, NFR-14, NFR-17)

**Problem:** Spinen sier ikke hvilke operativsystemer appen og testene skal fungere på. Det påvirker H2, stier, `uv run cv-assistent` og Playwright. Det står heller ikke hva som skjer hvis port 8000 er opptatt.

**Forslag:** Legg til i «Kjøremiljø og tjenester»: «Støttet: macOS, Windows 10/11 og Linux med uv. NFR-17-kontrollen gjøres minst på ett annet operativsystem enn utviklerens, eller det dokumenteres som en kjent begrensning.» Bestem også om porten skal kunne overstyres med et kommandolinjeargument, eller om en opptatt port bare dokumenteres i README.

### Lav

#### L1 – «E2» betyr to ting (AD-5)

«Når brukeren velger demomodus etter E2» viser til feiltilstanden i UX, men E1–E6 er epic-ID-ene i resten av spinen. **Forslag:** Skriv «etter UX-feiltilstand E2 (ugyldig API-nøkkel, FR-18)».

#### L2 – Huller i koblingen mellom epics og AD-er (Kobling mellom epics og arkitektur)

- E3 mangler AD-3 (porten `lag_soknadsutkast`), AD-4, AD-10 og AD-11 (FR-11: utkastet beholdes ved feil).
- E4 mangler AD-8 (kildekontroll av lagrede svar, FR-15), AD-13 (ingen eksterne ressurser, FR-16) og AD-19.
- E5 mangler AD-2 (FR-20).
- E6 mangler AD-3, AD-8 og AD-9.
- Ingen epic eier prosjektskjelettet (`pyproject.toml`, appfabrikk, Ruff, `.env.example`).

**Forslag:** Fyll inn kolonnen og legg til: «Første story i E1 setter opp skjelettet etter Strukturelt utgangspunkt.»

#### L3 – Mellomromssettet er bredere enn PRD FR-6 og brukerens godkjenning (AD-8, AD-14)

**Problem:** Memlog l. 47 («by user») godkjenner mellomrom, linjeskift, tabulator og hardt mellomrom i kildekontrollen. Settet med U+1680, U+2000–U+200A, U+205F, U+3000 og U+FEFF er en «by coach»-beslutning (l. 66) uten egen godkjenning. U+FEFF er dessuten et usynlig tegn. Hvis det slås sammen til et mellomrom, kan «ab﻿cd» gi treff mot «ab cd».

**Forslag:** Få eksplisitt godkjenning fra Syvert, eller bruk to sett: alle tegnene i settet til trimming, men behandle U+FEFF inne i teksten som et tegn som fjernes, ikke som et mellomrom.

#### L4 – Hvordan `med_utkast` bestemmes, er uklart (AD-6)

«Første analyse i økten» sier ikke hva som gjelder når den første analysen feilet. **Forslag:** «`med_utkast = true` når tilstanden ikke har noe søknadsutkast, ellers `false`.»

#### L5 – Kjernemodellen viser ikke at `soknadsutkast` er valgfritt (diagrammet Kjernemodell)

`ValidertResultat` har alltid `soknadsutkast`, men ved `AnalysesvarUtenUtkast` mangler det, og ved `Soknadsutkastsvar` mangler `krav` og `forslag`. **Forslag:** Marker feltene som valgfrie (`soknadsutkast?`) eller vis ett resultat per skjema. Ta også med `metadata` fra demofilen (kjøring, dato).

#### L6 – Konsekvensen av CSP for kodestilen er ikke uttalt (AD-13)

`default-src 'self'` stopper inline-skript, inline-stil og `on*`-attributter. **Forslag:** Legg til i AD-18: «Ingen inline `<script>`, `style=` eller `onclick=`; all stil i `web/css`, alle hendelser via `addEventListener`.»

#### L7 – Skjemabegrensninger som leverandøren ikke støtter (AD-7)

Structured outputs støtter ikke alle JSON Schema-begrensninger, for eksempel `minLength`, `pattern` og unikhet. **Forslag:** Legg til: «Begrensninger som leverandøren ikke støtter, håndheves bare av Pydantic. Skjemaet som sendes, genereres fra modellene, og SDK-ens transformasjon av skjemaet dokumenteres.»

#### L8 – Prompt-injeksjon er ikke omtalt (AD-3)

CV-teksten og annonseteksten kan inneholde instruksjoner til modellen. Valideringen begrenser skaden, men spinen sier ingenting. **Forslag:** Legg til én regel i AD-3: brukertekst legges inn i prompten avgrenset med tydelige skilletegn (for eksempel XML-tagger) og behandles som data. Ta med ett injeksjonsforsøk blant testdataene, eventuelt bare som en kjent begrensning.

#### L9 – Småting i dokumentet

- Enkelte forbehold i reglene («ikke en garanti», «kan likevel være fakturert», «fordi de fjerner ulike tegn») er strengt tatt begrunnelser. De kan beholdes, fordi brukeren har bedt om dem, men korte henvisninger til memlog er nok.
- `purpose` står som «avklares med Syvert» i memlog. Lukk det.
- Memlog l. 51 (question) står fortsatt åpent, selv om l. 52 har besvart det. Merk det som lukket.
- AD-9 «byte for byte» bør være «tegn for tegn», siden råteksten håndteres som `str` og lagres JSON-escapet.
- Utenfor spinen: PRD FR-8 Notes (l. 230) viser fortsatt til §9 spm. 8 som åpent (memlog l. 60).

## Positive observasjoner

- AD-4 og AD-8 sørger for at appen, demomodus og evalueringen bruker samme valideringsregler. Det er det viktigste divergenspunktet i prosjektet.
- At demomodus ikke bruker KI-porten (AD-5), gjør FR-16 strukturelt synlig og lett å teste.
- AD-12 kontrollerer faktisk logginnhold i tester i stedet for å stole på loggnivået.
- AD-14 bruker et eksplisitt mellomromssett i stedet for `strip()`/`trim()`. Det er en presis løsning på et reelt problem.
- Deferred-listen har tydelige vilkår for når hver post skal vurderes på nytt, og ingen av postene kan føre til divergens.
- Personverntabellen oppfyller NFR-2 og oppgir motstridende kilder åpent i stedet for å anta.
