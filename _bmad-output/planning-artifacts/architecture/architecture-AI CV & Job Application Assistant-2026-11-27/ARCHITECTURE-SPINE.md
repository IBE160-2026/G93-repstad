---
name: 'AI CV & Job Application Assistant'
type: architecture-spine
purpose: build-substrate
altitude: feature
paradigm: 'Lett heksagonal arkitektur (porter og adaptere) med én felles valideringspipeline'
scope: 'MVP: lokal webapp med vanlig modus og demomodus, KI-integrasjon, validering og kildekontroll, automatiske tester og evalueringsoppsett'
status: final
created: '2026-11-27'
updated: '2026-11-27'
binds: [FR-1–FR-22, NFR-1–NFR-23, E1–E6]
sources:
  - '../../prds/prd-AI CV & Job Application Assistant-2026-11-05/prd.md'
  - '../../prds/prd-AI CV & Job Application Assistant-2026-11-05/tilbakemelding-prd.md'
  - '../../prds/prd-AI CV & Job Application Assistant-2026-11-05/oppfolging-tilbakemelding-prd.md'
  - '../../ux-designs/ux-AI CV & Job Application Assistant-2026-11-11/DESIGN.md'
  - '../../ux-designs/ux-AI CV & Job Application Assistant-2026-11-11/EXPERIENCE.md'
  - '../../briefs/brief-AI CV & Job Application Assistant-2026-09-26/brief.md'
companions:
  - '.memlog.md'
  - 'reviews/samlet-rapport.md'
---

# Architecture Spine – AI CV & Job Application Assistant

Dette dokumentet fastsetter reglene som alle epics, stories og all kode må følge, slik at deler som bygges hver for seg, passer sammen. Det beskriver *hva* som er bestemt. *Hvorfor* – begrunnelser, forkastede alternativer, kilder og versjonskontroller – står i beslutningsloggen [`.memlog.md`](.memlog.md). Kvalitetsgjennomgangen og hvordan hvert funn er håndtert, står i [`reviews/samlet-rapport.md`](reviews/samlet-rapport.md). Begrepene følger ordlisten i PRD §3. Krav-ID-er (FR, NFR, SM, UJ) viser til PRD-en, og E1–E6 er epic-kandidatene i PRD §7.7. UX-tilstander skrives som «UX-tilstand S0», «UX-tilstand E1» osv. for ikke å forveksles med epics.

## Designparadigme

**Lett heksagonal arkitektur (porter og adaptere).** Den faglige kjernen er ren Python uten nettverk, filer eller rammeverk. Alt som snakker med omverdenen, ligger i tynne lag rundt. All behandling av KI-svar – ekte, lagrede og mock – går gjennom én felles funksjon i kjernen.

| Lag | Mappe | Ansvar |
| --- | --- | --- |
| Kjerne | `app/core/` | KI-svarskjemaer (`modeller.py`), API-kontrakt og validert resultat (`kontrakt.py`), inputkontroll, kildekontroll, feiltyper, pipeline |
| Konfigurasjon | `app/konfig.py` | Eneste sted som leser miljø og `.env` |
| KI-port og adapter | `app/ki/` | Porten `KIKilde`, Anthropic-adapteren, prompter og modellinnstillinger |
| Demo | `app/demo/` | Innlasting av lagrede svar, integritetskontroll, `vis_lagret` |
| API | `app/api/` | App-fabrikk, ruter, feilbehandler, sikkerhetsmellomvare |
| Nettleser | `web/` | Én HTML-side med CSS og JavaScript-moduler |
| Evaluering | `eval/` | Evalueringsskript og generering av demofiler (ikke en del av appen) |

```mermaid
flowchart LR
  web["web/ (nettleser)"] -- "HTTP/JSON" --> api["app/api"]
  api --> core["app/core"]
  api --> ki["app/ki"]
  api --> demo["app/demo"]
  api --> konfig["app/konfig.py"]
  ki --> core
  demo --> core
  eval["eval/"] --> core
  eval --> ki
  eval --> konfig
  tests["tests/ (mock-port)"] --> api
  tests --> core
```

Piler betyr «kan importere / kalle». `app/core` importerer ingenting fra de andre lagene.

## Invarianter og regler

### AD-1 – Avhengigheter peker innover

- **Binds:** all Python-kode
- **Prevents:** at faglig logikk blir avhengig av FastAPI, SDK eller filsystem og dermed ikke kan testes isolert eller gjenbrukes av `eval/`
- **Rule:** `app/core` importerer aldri `fastapi`, `anthropic`, `app.api`, `app.ki`, `app.demo`, `app.konfig` eller `eval`, og gjør ingen nettverks- eller filoperasjoner. `app/api` er tynn og oversetter HTTP til kall i `core`, `ki` og `demo`. `eval/` kan importere `app/core`, `app/ki` og `app/konfig.py`; `app/` importerer aldri fra `eval/` eller `tests/`. Abstraksjoner holdes på minimumsnivå: porten er én `typing.Protocol`, adapteren er en modul med funksjoner, ingen klassehierarkier utover Pydantic-modellene.

### AD-2 – Serveren er tilstandsløs; brukertilstand finnes bare i nettleserens minne

- **Binds:** FR-10, FR-11, FR-20, FR-21, FR-22; `app/api`, `web/js/state.js`
- **Prevents:** at CV-tekst, resultater eller bekreftelser blir liggende igjen etter økten
- **Rule:** Serveren husker ingenting mellom forespørsler og lagrer ikke brukerinnhold i minne, filer eller database. All økttilstand ligger i JavaScript-variabler med formen i AD-18. `localStorage`, `sessionStorage`, IndexedDB, cookies og andre persistente lagringsmekanismer brukes aldri. Tekstfeltene har `autocomplete="off"`, og alle svar fra `/api/*` har `Cache-Control: no-store`. Omlasting tømmer alt. `web/js` skriver aldri tilstand, tekst eller svar til `console`.

### AD-3 – All kontakt med KI-tjenesten går gjennom én port og én adapter

- **Binds:** NFR-18, NFR-23, NFR-12; `app/ki`, `app/konfig.py`
- **Prevents:** at API-nøkkel, prompter eller nettverkskall spres i koden, og at SDK-en henter verdier fra miljøet uten at det er bestemt
- **Rule:**
  - Porten `KIKilde` har to asynkrone operasjoner: `analyser(cv, annonse, med_utkast)` og `lag_soknadsutkast(cv, annonse, krav)`. Begge returnerer `Rasvar` (AD-20) eller kaster `KIFeil` med en feiltype fra AD-10.
  - Eneste produksjonsadapter er `app/ki/anthropic_kilde.py`. Den får klienten og fristen inn som parametre, slik at tester kan sette inn en falsk klient. Klienten opprettes bare når konfigurasjonen har en nøkkel, aldri ved import, og alltid med eksplisitt `api_key`, `base_url`, `max_retries=0` og `timeout`.
  - Bare `app/konfig.py` leser miljøet. Nøkkelen er `SecretStr`, `.env` leses fra prosjektroten (avledet fra pakkestien), og nøkkelen sendes bare til adapteren. Den finnes aldri i `web/`, i svar til nettleseren eller i logger.
  - Prompter, modell-ID, `max_tokens`, tenking og promptversjon ligger samlet i `app/ki/prompts.py`. Brukerens tekst settes inn i prompten avgrenset med tydelige tagger (for eksempel `<cv>` og `<stillingsannonse>`) og beskrives som data, ikke instruksjoner; avsluttende tagger i brukerteksten nøytraliseres. Dette reduserer risikoen for prompt-injeksjon, men er ingen garanti.
  - Én leverandørintegrasjon i MVP; ingen automatisk leverandørbytte.

### AD-4 – Én felles behandling av råsvar for alle moduser og for evalueringen

- **Binds:** FR-6, FR-15, FR-19, NFR-9, NFR-11; `app/core/pipeline.py`, `app/demo`
- **Prevents:** at vanlig modus, demomodus, tester og evaluering bruker forskjellige valideringsregler
- **Rule:** `behandle_rasvar(rasvar, cv, skjema, metadata)` i `app/core/pipeline.py` er den eneste veien fra råsvar til resultat. Trinnene og rekkefølgen er faste:
  1. **Svarstatus (hvitliste):** bare `stop_reason == "end_turn"` går videre. Alle andre verdier, også ukjente, gir `ufullstendig_svar`.
  2. **Strukturell validering** med Pydantic mot forventet skjema (AD-7). Feil gir `ufullstendig_svar` for hele svaret.
  3. **Kildekontroll** (AD-8).
  4. **Validert resultat** som et nytt objekt med metadata fra inngangen. Råsvaret endres aldri.

  Inngangene: `kjor_analyse(port, foresporsel)` og `kjor_soknadsutkast(port, foresporsel)` ligger i `app/core/pipeline.py`, er `async` og tar porten som argument (inputkontroll → port → behandling). `vis_lagret(testkombinasjon)` ligger i `app/demo/innlaster.py` (lesing → integritetskontroll → behandling). `eval/` kaller porten og `behandle_rasvar` direkte. Et svar er **gyldig og fullstendig** når trinn 1 og 2 er bestått; nedgradering i trinn 3 gjør det ikke ugyldig. Gyldig og fullstendig betyr ikke at svaret består evalueringen.

### AD-5 – Modus bestemmes ved oppstart og av brukeren, aldri automatisk; demomodus kan ikke nå KI-tjenesten

- **Binds:** FR-12–FR-18, NFR-14; `app/api`, `app/demo`, `web/js/state.js`
- **Prevents:** at demomodus gjør kall eller koster penger, at appen bytter modus uten at brukeren vet det, og at innhold fra vanlig modus blandes med lagrede svar
- **Rule:** Ved oppstart gir ingen eller tom `ANTHROPIC_API_KEY` demomodus (FR-12), ellers vanlig modus. Gyldigheten til nøkkelen oppdages først ved et kall (FR-18). Demorutene er alltid tilgjengelige og har ingen referanse til porten eller adapteren. Rutene for analyse og nytt utkast gir `ikke_tilgjengelig_i_demo` når appen er startet uten nøkkel. Appen bytter aldri modus selv. Når brukeren velger demomodus etter UX-tilstand E2, tømmer frontend innlimt tekst og resultater før demo vises. Mock-porten finnes bare i `tests/` og brukes bare av testene og utviklingsskriptet (AD-19); den er aldri en modus i appen.

### AD-6 – Ett KI-kall per brukerhandling; nytt søknadsutkast bygger på det som sist ble analysert

- **Binds:** NFR-7, FR-1, FR-9, FR-10, FR-11; `app/api`, `web/js/state.js`
- **Prevents:** uforutsigbar kostnad og ventetid, og et søknadsutkast som bygger på tekst som aldri er analysert
- **Rule:**

  | Handling | Kall | KI-skjema |
  | --- | --- | --- |
  | Analyse når tilstanden ikke har noe søknadsutkast | 1 | `AnalysesvarMedUtkast` |
  | Analyse når et søknadsutkast finnes (ny analyse) | 1 | `AnalysesvarUtenUtkast` (utkastet beholdes, FR-10) |
  | Nytt søknadsutkast | 1 | `Soknadsutkastsvar` |
  | Demomodus | 0 | lagret råsvar (`AnalysesvarMedUtkast`) |

  `med_utkast` er `true` når tilstanden ikke har noe søknadsutkast. `analysert_input` settes bare etter en **vellykket** analyse, til nøyaktig den teksten som ble sendt. Nytt søknadsutkast sender `analysert_input` og den validerte kravanalysen, aldri nåværende feltinnhold. Informasjonslinjen om endret tekst vises når feltene, trimmet etter AD-14, avviker fra `analysert_input`; knappen deaktiveres ikke. Én KI-handling om gangen.

### AD-7 – KI-svarskjemaer med faste nøkler

- **Binds:** FR-4–FR-9, FR-19, SM-6; `app/core/modeller.py`
- **Prevents:** at modul, test, evaluering og frontend tolker feltene ulikt, og at ufullstendige svar vises som resultater
- **Rule:** De tre skjemaene beskriver hva KI-tjenesten skal svare. De er Pydantic-modeller i streng modus som forbyr ekstra felt, og er den autoritative valideringen. Strukturerte svar fra leverandøren regnes aldri som garanti for riktig innhold.

  ```text
  Annonsekrav:        id, tekst, kravtype, status, kildehenvisning (str | null)
  Forbedringsforslag: type, krav_ider (minst én, må finnes i krav), forslag, begrunnelse, cv_grunnlag
  AnalysesvarMedUtkast:  krav[], forslag[], soknadsutkast
  AnalysesvarUtenUtkast: krav[], forslag[]
  Soknadsutkastsvar:     soknadsutkast

  kravtype: skal_krav | onsket_kvalifikasjon
  status:   dekket | ikke_oppgitt | mangler
  type:     fremhev | omformuler | flytt
  id:       mønster ^K[1-9][0-9]*$, unik i svaret (løpende nummerering kreves ikke)
  ```

  - Krav står i stillingsannonsens rekkefølge, og forslag vises i modellens rekkefølge; frontend sorterer aldri. Tom `krav` og tom `forslag` er lovlig (UX-tilstand S2a, FR-8).
  - Påkrevde tekstfelt (`tekst`, `forslag`, `begrunnelse`, `cv_grunnlag`, `soknadsutkast`) må inneholde minst ett tegn som ikke er mellomrom. `kildehenvisning` er unntatt: et dekket krav uten eller med tom kildehenvisning er **ikke** en strukturfeil. Det nedgraderes av kildekontrollen (AD-8, FR-6) og telles som ugyldig kildehenvisning i evalueringen (SM-2, PRD §8.1).
  - Antall krav og lengden på kravfeltene begrenses av de samme konstantene som `/api/soknadsutkast` bruker (AD-14).
  - `type` er obligatorisk (PRD B-8). Et forslag uten gyldig type gjør hele svaret ugyldig.
  - `cv_grunnlag` er et ordrett utdrag fra CV-teksten som forslaget bygger på, for sporbarhet og evaluering av SM-6 (b). Det er en bevisst avveining at et tomt `cv_grunnlag` gjør svaret ugyldig. Feltet vises ikke og fører ikke til nedgradering i MVP, og det fastslår ikke alene at forslaget er relevant eller riktig.
  - Skjemaet som sendes til leverandøren, lages med `anthropic.transform_schema(...)` fra Pydantic-modellene; begrensninger leverandøren ikke støtter, håndheves bare av Pydantic. En enhetstest kontrollerer at det sendte skjemaet ikke inneholder `minLength`, `maxLength`, `minimum`, `maximum`, `pattern`, `oneOf` eller `not`, og at alle objekter har `additionalProperties: false`.
  - `SKJEMAVERSJON` ligger i `app/core/modeller.py`, `PROMPTVERSJON` i `app/ki/prompts.py`. En enhetstest lagrer SHA-256 av de tre JSON-skjemaene og av prompttekstene per versjon og feiler hvis innholdet endres uten ny versjon.
  - Regelen om at *mangler* bare brukes når CV-teksten eksplisitt viser at kravet ikke er oppfylt, kan ikke kontrolleres maskinelt. Den ivaretas i prompten og måles i evalueringen (SM-4).

### AD-8 – Kildekontroll med fast normalisering

- **Binds:** FR-6, FR-7, FR-15, SM-2; `app/core/kildekontroll.py`
- **Prevents:** at et krav vises som dekket uten at teksten finnes i CV-teksten, og at app og evaluering bruker forskjellige treffregler
- **Rule:** Bare krav med status `dekket` kontrolleres. Kildehenvisning og CV-tekst normaliseres likt: (1) Unicode NFC, (2) sammenhengende tegn fra **kildekontrollens mellomromssett** – U+0020, tabulator, LF, CR, U+00A0 og U+202F – slås sammen til ett mellomrom, (3) mellomrom i start og slutt fjernes. Andre tegn, også U+FEFF, behandles som vanlige tegn. Deretter kreves eksakt delstrengtreff, der store og små bokstaver og tegnsetting teller. Mangler kildehenvisningen, er den tom eller gir den ikke treff: status settes til `ikke_oppgitt`, `kildehenvisning_ubekreftet` settes, og `kildehenvisning` settes til `null` i det validerte resultatet. Den ubekreftede teksten finnes bare i råsvaret og sendes aldri videre til nettleseren eller tilbake til modellen. Krav som ikke er dekket, får alltid `kildehenvisning: null`. Grensesnittet viser KI-ens kildehenvisning slik den ble bekreftet. Samme funksjon brukes av evalueringen for SM-2.

### AD-9 – Råsvaret bevares uendret

- **Binds:** NFR-11, NFR-12, SM-2, SM-C5; `app/ki`, `app/core`, `eval/`, `data/lagrede-svar/`
- **Prevents:** at evalueringen vurderer et svar appen allerede har rettet på, og at lagrede svar kan endres i etterkant
- **Rule:** Råsvaret er teksten i svarets eneste blokk med `type == "text"`, tegn for tegn. Adapteren leser aldri `content[0]` og bruker ikke SDK-ens parse-hjelpere. Validering, nedgradering og andre korrigeringer skjer bare på det validerte resultatet. KI-kvalitet vurderes på råsvaret etter PRD §8.1; validert resultat rapporteres separat.

### AD-10 – Feiltyper, HTTP-status og feilformat

- **Binds:** FR-2, FR-3, FR-11, FR-15, FR-18, FR-19, FR-21, §8.1; `app/core/feil.py`, `app/ki/anthropic_kilde.py`, `app/api`, `web/js`
- **Prevents:** at adapter, feilbehandler, frontend, tester og evaluering klassifiserer samme feil ulikt, og at delresultater eller brukertekst vises i feil
- **Rule:** Alle feil fra `/api/*` har formen

  ```json
  { "feil": [ { "type": "…", "felt": "cv | annonse | null", "grense": "int | null", "lengde": "int | null" } ] }
  ```

  Listen har ett element, unntatt lengdefeil der begge feltene kan meldes (UX-tilstand S0a). Feilsvar inneholder aldri brukerens tekst.

  | Type | HTTP | Oppstår når | Brukerhandling | Nytt forsøk i evaluering (§8.1) |
  | --- | --- | --- | --- | --- |
  | `for_kort`, `for_lang` | 422 | inputkontroll (AD-14) | rett feltet | – |
  | `ugyldig_foresporsel` | 400 | FastAPI-validering, manglende/feil Content-Type, fremmed Origin, ukjent testkombinasjon | ingen (programfeil); frontend viser teksten for `intern_feil` | – |
  | `ikke_tilgjengelig_i_demo` | 409 | analyse eller nytt utkast uten nøkkel | forklaring «Krever vanlig modus med API-nøkkel.» | – |
  | `ugyldig_nokkel` | 502 | Anthropic 401/403 | UX-tilstand E2 | nei – evalueringen stoppes |
  | `kvote` | 502 | Anthropic 429, og 400 om kreditt- eller betalingsgrense | prøv igjen senere | ja (kostnadsfeil) |
  | `tidsavbrudd` | 504 | fristen på 60 s (AD-11) | prøv igjen | ja |
  | `nettverksfeil` | 502 | tilkoblingsfeil mot Anthropic | prøv igjen | ja |
  | `tjenestefeil` | 502 | Anthropic 5xx og 529 (overbelastet) | vent og prøv igjen | ja (teknisk feil, sier ikke noe om KI-kvaliteten) |
  | `ufullstendig_svar` | 502 | AD-4 trinn 1–2 | prøv igjen | **nei** – kjøringen er ikke bestått |
  | `intern_feil` | 500 | uventet unntak, og andre 4xx fra Anthropic (programfeil) | prøv igjen / start appen på nytt | nei – evalueringen stoppes |
  | `lagret_svar_mangler` | 404 | testkombinasjonen har ikke noe gyldig lagret svar (AD-16) | velg en annen testkombinasjon | – |
  | `lagret_svar_ugyldig` | 500 | integritetskontroll, versjonskontroll eller strukturell validering av demofil feiler | velg en annen testkombinasjon | – |
  | `server_utilgjengelig` | – (bare frontend) | `fetch` feiler, ingen respons, eller svaret er ikke gyldig JSON | sjekk at appen kjører | – |

  Mappingen fra SDK-unntak til type ligger bare i `anthropic_kilde.py`. `web/js/api.js` leser alltid kroppen og bruker `feil` når den finnes, uavhengig av status. Frontendfristen på 70 s gir `tidsavbrudd`. Svar uten gyldig JSON eller med ukjent form gir `server_utilgjengelig`; ukjent `type` vises med teksten for `intern_feil`. Avvisning fra `TrustedHostMiddleware` er ren tekst og et dokumentert unntak fra formatet. Meldingstekstene finnes bare i `web/js/tekster.js` og følger EXPERIENCE.md. Ved feil beholder frontend tekst, tidligere resultater og søknadsutkast uendret (FR-19, FR-11).

### AD-11 – Ingen automatiske nye forsøk; fast tidsfrist; «Prøv igjen» gjentar samme handling

- **Binds:** NFR-22, FR-11, FR-19, §8.1, NFR-8; `app/ki/anthropic_kilde.py`, `web/js/api.js`, `eval/`
- **Prevents:** skjulte, uregistrerte og betalte forsøk, ventetid ut over det UX-designet lover, og et «Prøv igjen» som sender feil grunnlag
- **Rule:** SDK-klienten har `max_retries=0`. Adapteren legger en total frist rundt hele kallet med `asyncio.timeout(frist_s)`, der `frist_s` er 60 s og kan settes lavere i tester. SDK-ens egen timeout er bare en ekstra sikring. Frontend avbryter etter 70 s; fristen er en konstant i `api.js` som tester kan overstyre. Appen gjør aldri automatiske nye forsøk. «Prøv igjen» gjentar handlingen som feilet med handlingens egen input-regel: analyse sender feltene nå etter ny lengdekontroll; nytt søknadsutkast sender `analysert_input` og validert kravanalyse (AD-6). Et avbrutt kall kan likevel være behandlet og fakturert hos leverandøren.

### AD-12 – Innhold og nøkler havner aldri i logger

- **Binds:** FR-21, NFR-18; `app/api`, `app/ki`, `app/core`, `web/js`
- **Prevents:** at CV-tekst, annonsetekst, resultater eller API-nøkkel skrives til logger via unntak, rammeverk eller SDK
- **Rule:** Serverlogger inneholder bare feiltype, rute, statuskode og request-id. Unntak fanges og oversettes til feiltype; teksten i et unntak logges aldri (Pydantic `ValidationError` inneholder inndata). En egen global feilbehandler, også for 422, verken logger eller returnerer inndata. Loggerne `anthropic`, `httpx2` og `httpcore2` settes til `WARNING`, og `ANTHROPIC_LOG` brukes ikke. Loggnivået alene regnes ikke som vern: tester sender en kjenningsstreng i CV-teksten og en falsk nøkkel gjennom **den ekte adapteren med falsk klient** og alle feiltyper, og kontrollerer svar, `caplog` og `capfd` (med `raise_server_exceptions=False` for uventede unntak).

### AD-13 – Lokal server med begrenset flate

- **Binds:** NFR-14, NFR-18, FR-16; `app/api`, `web/`
- **Prevents:** at andre maskiner eller andre nettsider bruker den lokale serveren og API-nøkkelen, at siden henter ressurser fra nettet, og at injisert innhold påvirker siden
- **Rule:**
  - Serveren bindes til `127.0.0.1` og skriver ut `http://127.0.0.1:8000` ved oppstart. `TrustedHostMiddleware` godtar bare `127.0.0.1` og `localhost`. Ingen CORS-mellomvare.
  - Mellomvare avviser POST før parsing når `Content-Type` mangler eller ikke er `application/json` (parametre som `charset` tillates), når `Origin` finnes og ikke er appens eget opphav, eller når `Sec-Fetch-Site` er `cross-site`. Avvisningen gir `ugyldig_foresporsel`.
  - Alle svar har `Content-Security-Policy: default-src 'self'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'; object-src 'none'`, `X-Content-Type-Options: nosniff` og `Referrer-Policy: no-referrer`. `/docs`, `/redoc` og `/openapi.json` er slått av.
  - Bare `web/` serveres statisk, fra en absolutt sti avledet fra pakken og montert etter API-rutene, uten å følge symlenker. `data/`, `eval/`, `.env` og konfigurasjon eksponeres aldri. Siden laster ingen eksterne ressurser.
  - Tiltakene reduserer kjente risikoer og er ikke en garanti.

### AD-14 – Lengdekontroll og tegntelling

- **Binds:** FR-2, FR-3, NFR-7; `app/core/inputkontroll.py`, `web/js/tegn.js`
- **Prevents:** at telleren i nettleseren og serverens kontroll gir forskjellige tall eller ulik avgjørelse
- **Rule:** Serveren er autoritativ. Lengde = antall Unicode-kodepunkter etter trimming. **Trimmingssettet** er eksplisitt og brukes bare til trimming: tabulator, LF, VT, FF, CR, U+0020, U+00A0, U+1680, U+2000–U+200A, U+2028, U+2029, U+202F, U+205F, U+3000, U+FEFF. Innebygde `strip()` og `trim()` brukes ikke. Settet ligger i `app/core/inputkontroll.py` og speiles i `web/js/tegn.js`; JavaScript teller med `Array.from(s).length`. Grensene (foreløpige: minst 300 tegn CV-tekst og 200 tegn annonsetekst, høyst 15 000 per felt) er konstanter i `app/core` og leveres til frontend via `GET /api/status`. Frontend kjører samme kontroll på begge felt før kall og viser UX-tilstand S0a uten å kontakte serveren; serverens kontroll er sikringen. Tomt felt gir `for_kort` på serveren, mens «Analyser» er deaktivert i grensesnittet (FR-1, FR-2). Felles testvektorer i `tests/mockdata/tegnvektorer.json`, også med tegn utenfor BMP, kjøres mot Python og mot JavaScript via Playwright, og en test sammenligner settene i de to språkene. For kort eller for lang input sender ingenting til KI-tjenesten. `/api/soknadsutkast` kjører samme kontroll på `analysert_input` og avviser mer enn 100 krav eller kravfelt over 1 000 tegn (foreløpige grenser). For at en gyldig kravanalyse alltid skal kunne brukes til nytt utkast, er dette de samme konstantene i `app/core` som den strukturelle valideringen i AD-7 håndhever på KI-svaret: et svar som overskrider dem, er `ufullstendig_svar` og blir aldri en validert kravanalyse. Grensene verifiseres i spiken og under implementeringen ved å måle antall krav og feltlengder i svar på testdataene, og justeres før modellinnstillingene låses for formell evaluering.

### AD-15 – Evalueringen registrerer hvert forsøk og holder budsjettet

- **Binds:** NFR-8, NFR-11, NFR-12, NFR-13, SM-10, SM-C5, §8.1; `eval/`
- **Prevents:** uregistrerte forsøk, nye forsøk som gjør resultatet bedre enn det er, budsjettoverskridelse og blanding av resultater fra ulike evalueringer
- **Rule:**
  - `eval/logg/forsok.jsonl` får bare nye linjer og redigeres aldri for hånd. Hver linje er en `Loggpost` (AD-20) med `posttype`: `plan`, `startforbruk`, `forsok` eller `stopp`. Ukjente verdier skrives som `"ukjent"`, aldri som `null` eller `0`.
  - Før første kjøring i en formell evaluering skrives en `plan`-post med `evaluering_id`, modell, SDK-versjon, promptversjon, skjemaversjon, modellinnstillinger og planlagt antall kjøringer (3 eller 1, NFR-13), og en `startforbruk`-post med faktisk forbruk lest fra Anthropics konsoll. Planen kan ikke endres etterpå.
  - Hvert forsøk logges i det øyeblikket det skjer, også ved feil, med `evaluering_id`, `formell`, tidspunkt, testkombinasjon, kjøring, forsøk, `utfall` (`ok` eller feiltype), `stop_reason`, request-id, tokenbruk, kostnad, `kostnad_kilde` (`faktisk` eller `anslag_verste_tilfelle`) og råsvar. `utfall` settes av `behandle_rasvar`, ikke av adapteren.
  - En kjøring får høyst tre forsøk **i alt**, det første medregnet (§8.1). Nye forsøk gis bare for de tekniske feiltypene merket «ja» i AD-10, og bare når gjenværende budsjett tillater det. `ufullstendig_svar` gir ikke bestått uten nytt forsøk. `ugyldig_nokkel` og `intern_feil` stopper evalueringen.
  - **Aktiv evaluering** er den formelle evalueringen med den siste `plan`-posten. En ny formell evaluering krever Syverts godkjenning og en dokumentert begrunnelse i memlog før `plan`-posten skrives. Den kan ikke brukes til å redusere antall kjøringer, skjule et dårligere resultat eller omgå de forhåndsbestemte evalueringsreglene. Tidligere evalueringer beholdes i loggen og rapporteres (§8.1, SM-C5).
  - **Budsjettet på 200 kr gjelder samlet API-forbruk gjennom hele prosjektet** og nullstilles aldri. `startforbruk` er det samlede faktiske forbruket i Anthropics konsoll når en evaluering starter, og omfatter dermed utvikling og alle tidligere evalueringer. Gjenværende budsjett = 200 kr − `startforbruk` − kostnadene som er registrert i den aktive evalueringen, omregnet med budsjettkursen i `eval/`. Tidligere evalueringers kostnader ligger allerede i `startforbruk` og legges ikke til på nytt. Før hvert forsøk beregnes verste tilfelle (input fra faktisk tokentelling når den er tilgjengelig, ellers et konservativt anslag, pluss `max_tokens` som output) mot gjenværende budsjett. Tillater ikke budsjettet neste forsøk, skrives en `stopp`-post, og alle resterende planlagte kjøringer registreres som `ikke_gjennomfort` (§8.1).
  - Én evaluering gjelder én kombinasjon av modell, promptversjon, skjemaversjon og modellinnstillinger; resultater fra ulike evalueringer slås aldri sammen. Evalueringen dekker analyse med utkast (`AnalysesvarMedUtkast`); promptene for ny analyse og nytt utkast evalueres ikke og oppgis som kjent begrensning. Modellbytte krever Syverts godkjenning og ny evaluering (NFR-12).

### AD-16 – Lagrede svar genereres fra evalueringsloggen og kontrolleres med SHA-256

- **Binds:** FR-14, FR-15, NFR-12, SM-C5; `eval/lag_demofiler.py`, `data/lagrede-svar/`, `app/demo`
- **Prevents:** selektiv utvelgelse av de beste svarene, manuell redigering, svar fra en gammel evaluering, og at demomodus feiler på andre operativsystemer
- **Rule:**
  - `eval/lag_demofiler.py` velger for hver testkombinasjon det første forsøket med `utfall == "ok"` i tidsrekkefølge, bare blant forsøk med `formell: true` i den aktive evalueringen (samme modell, promptversjon, skjemaversjon og innstillinger som i koden). Valget avhenger aldri av evalueringsresultatet. Svaret skrives som `data/lagrede-svar/Tn.json` med formen `Demofil` (AD-20).
  - Har en testkombinasjon ingen gyldig og fullstendig forsøk, lages ingen fil og ingen nye svar utenfor evalueringen. `lag_demofiler.py` skriver i stedet testkombinasjonen til `data/lagrede-svar/mangler.json` med `evaluering_id` og antall forsøk. Demomodus viser den som utilgjengelig (`lagret_svar_mangler`). FR-15 er da **ikke oppfylt** for den testkombinasjonen, og mangelen rapporteres i resultattabellen og README.
  - Testen for T1–T6 krever at hver testkombinasjon har enten en gyldig demofil eller en post i `mangler.json` som kan spores til loggen. Mangler begge, feiler testen. En dokumentert mangel får testen ikke til å feile, men testen skriver den ut som advarsel, slik at mangelen er synlig og ikke skjules (NFR-17, SM-9). Bestått integritetskontroll betyr ikke at FR-15 er oppfylt: den endelige leveransekontrollen (NFR-17) og README lister uttrykkelig FR-15 som ikke oppfylt for hver testkombinasjon i `mangler.json`.
  - SHA-256 beregnes over UTF-8-bytene til råsvaret og til CV- og annonsefilene. `.gitattributes` har `data/** -text`, all fillesing bruker `encoding="utf-8"`, og en test feiler hvis en fil i `data/` inneholder `\r`.
  - `app/demo` kontrollerer hashene, at skjemaversjon og promptversjon stemmer med koden, og kjører `behandle_rasvar`. Avvik gir `lagret_svar_ugyldig`. Automatiske tester kontrollerer at hver demofil er identisk med sin loggpost, at metadata samsvarer med koden, og at alle T1–T6 går gjennom pipelinen. Testene som krever ekte demofiler, hoppes over med tydelig grunn til filene finnes (E6), og er obligatoriske i NFR-17-kontrollen.
  - SHA-256 er en integritetskontroll mot registrerte referanseverdier, ikke et uavhengig bevis på at svaret kom fra leverandøren.

### AD-17 – Data holdes atskilt fra koden, og fasiten forlater aldri evalueringen

- **Binds:** NFR-1, NFR-10, NFR-16, FR-14; `data/`, `eval/`, `app/`
- **Prevents:** at fasiten påvirker KI-svarene eller appen, at testkombinasjonene får to eiere, og at ekte persondata kommer inn i repoet
- **Rule:** `data/testdata/testkombinasjoner.json` er eneste kilde for `id`, `tittel`, `beskrivelse`, `sprakscenario`, `cv_fil` og `annonse_fil`; `tekster.js` inneholder ikke tekst om testkombinasjonene. `app/demo` kan lese `data/testdata/` og `data/lagrede-svar/`, men aldri `data/fasit/`. Fasiten leses bare av evalueringen og sendes aldri til KI-modellen. Fasit og låste evalueringsregler committes før første formelle evalueringskjøring. Alle ekte API-kall i utvikling, testing og evaluering bruker bare fiktive data. `.env` committes aldri; `.env.example` inneholder bare navnet `ANTHROPIC_API_KEY` uten verdi.

### AD-18 – Frontend med enveis dataflyt og trygg visning

- **Binds:** FR-1, FR-9–FR-11, FR-13–FR-18, FR-22, NFR-20; `web/`
- **Prevents:** at flere moduler endrer tilstanden hver for seg, at søknadsutkastet forsvinner ved ny analyse, og at tekst fra KI eller bruker tolkes som HTML
- **Rule:** Ingen rammeverk og ingen byggesteg; ES-moduler direkte i nettleseren. `state.js` eier én tilstand med fast form, og bare handlingene i `state.js` endrer den. `api.js` er det eneste stedet som kaller `fetch`. Moduler i `render/` tegner fra tilstanden.

  ```text
  modus:            "vanlig" | "demo"
  grenser:          fra GET /api/status
  felter:           { cv, annonse }                      rå feltverdi
  bekreftet:        bool                                 FR-22
  pagaende:         null | "analyse" | "utkast"          én KI-handling om gangen
  feil:             null | { omrade: "seksjon1" | "seksjon4", feil: [...] }
  analysert_input:  null | { cv, annonse }               settes bare ved vellykket analyse
  analyse:          null | { krav, forslag, antall_nedgradert, metadata }
  utkast:           null | { generert_tekst, tekst, basert_paa_forrige_analyse }
  demo:             { liste, valgt, vist }               valgt og vist testkombinasjon
  ```

  - `utkast` endres bare av disse handlingene i `state.js`: fullført analyse og fullført utkast (som setter `generert_tekst` og `tekst`), visning av lagret svar (som erstatter utkastet med det lagrede), modusbytte (som tømmer det), og `redigerUtkast(tekst)`, som brukeren utløser ved manuell redigering (FR-9) og som bare endrer `utkast.tekst`. `analyse` og `utkast` er aldri samme objekt. Ny analyse setter `basert_paa_forrige_analyse = true` bare når `utkast` finnes. Lagrede svar og modusbytte setter den alltid til `false`.
  - `generert_tekst` lagres med linjeskift normalisert til LF. «Redigert» er avledet som `tekst !== generert_tekst` og lagres ikke.
  - All tekst fra KI-svar, lagrede svar og brukerinput settes med `textContent` eller `value`, aldri med `innerHTML`, `outerHTML`, `insertAdjacentHTML` eller `document.write`. Ingen inline `<script>`, `<style>`, `style=` eller `on*=`; all stil ligger i `web/css/`, alle hendelser kobles med `addEventListener`. En test søker etter forbudte API-er i `web/js`.
  - Norske etiketter og alle faste tekster ligger i `tekster.js`.

### AD-19 – Automatiske tester krever aldri nøkkel eller nett

- **Binds:** NFR-6, NFR-9, SM-8, NFR-17; `tests/`
- **Prevents:** at testene koster penger, leser den ekte nøkkelen, avhenger av leverandøren, eller blir presentert som bevis for KI-kvalitet
- **Rule:**
  - Appen lages med fabrikken `lag_app(konfig, kilde)` i `app/api/main.py`. Testene bygger appen med egen `Konfig` (uten nøkkel eller med falsk nøkkel, alltid `_env_file=None`) og en mock-port. En autouse-fixture fjerner `ANTHROPIC_API_KEY` fra miljøet. En nettverksvakt i alle tester utenom nettlesertestene blokkerer `connect`, `create_connection` og `getaddrinfo` mot adresser utenfor loopback, slik at et utilsiktet ekte kall feiler testen.
  - Tre nivåer: enhet (`tests/unit`), API med `TestClient(app, base_url="http://127.0.0.1")` (`tests/api`) og nettleser med pytest-playwright (`tests/browser`, markør `browser`). Nettlesertestene bruker en fixture som starter Uvicorn på `127.0.0.1` med ledig port i en tråd med styrbar mock-port, blokkerer alle forespørsler som ikke går til `127.0.0.1`, stubber `navigator.clipboard.writeText` og bruker aldri `bypass_csp`.
  - Adaptertester kjører den ekte Anthropic-adapteren med falsk klient for alle feiltyper i AD-10, fristen med lav `frist_s`, `max_retries=0`, uthenting av råtekst og request-id, og lekkasjetesten i AD-12.
  - Demomodus testes på API-nivå med nettverksvakt og en port som feiler testen hvis den kalles (FR-16). Sikkerhetstester dekker ugyldig Host, manglende og feil Content-Type, fremmed `Origin`, `Sec-Fetch-Site: cross-site`, at statiske stier som `/.env`, `/data/fasit/T1.json` og `/../.env` gir 404, at sikkerhetsheaderne er satt, og at legitim bruk virker. En test med injeksjonstekst i alle tekstfelt i et mock-råsvar viser at teksten vises bokstavelig.
  - `tests/utviklingsserver.py` starter appen med mock-port for manuell utvikling av vanlig modus. Den er tydelig merket, bruker ingen nøkkel, gjør ingen KI-kall og er ikke en modus i appen.
  - Hver FR testes i samme epic som FR-en. Evalueringen (`eval/`) er ikke en del av testkjøringen.

### AD-20 – API-kontrakt og delte dataformer

- **Binds:** alle endepunkter, E1–E6; `app/core/kontrakt.py`
- **Prevents:** at frontend, ruter, demo, evaluering og tester bruker ulike feltnavn, nullregler eller former
- **Rule:** Alle delte former er Pydantic-modeller i `app/core/kontrakt.py` og brukes som `response_model` i rutene. Tre nivåer holdes atskilt: **KI-svarskjemaene** (AD-7, hva modellen svarer), **validert resultat og API-kontrakt** (hva appen viser og sender) og **logg- og demoformene** (hva evalueringen lagrer). Frontend leser bare feltene som står her.

  ```text
  GET  /api/status          -> Status { modus: "vanlig" | "demo", grenser: { cv_min, annonse_min, maks } }
  POST /api/analyse         <- AnalyseForesporsel { cv, annonse, med_utkast: bool }
                            -> Analyseresultat
  POST /api/soknadsutkast   <- UtkastForesporsel { cv, annonse, krav: ValidertKrav[] }
                            -> Utkastresultat { soknadsutkast, metadata: Metadata }
  GET  /api/demo            -> Demoliste { testkombinasjoner: Testkombinasjon[] }
  GET  /api/demo/{id}       -> Analyseresultat   (metadata.kilde = "lagret")

  Analyseresultat = { krav: ValidertKrav[], forslag: Forslag[],
                      soknadsutkast: str | null,        alltid til stede; null når det ikke er bedt om
                      antall_nedgradert: int,           alltid til stede, >= 0
                      metadata: Metadata }
  ValidertKrav    = { id, tekst, kravtype, status, kildehenvisning: str | null, kildehenvisning_ubekreftet: bool }
  Forslag         = { type, krav_ider, forslag, begrunnelse }          (cv_grunnlag bare i råsvaret)
  Metadata        = { kilde: "ki" | "lagret", modell, promptversjon, skjemaversjon,
                      testkombinasjon: str | null, kjoring: int | null, dato: "ÅÅÅÅ-MM-DD" }
  Testkombinasjon = { id: "T1"–"T6", tittel, beskrivelse, sprakscenario: bool, cv, annonse, tilgjengelig: bool }

  Rasvar     = { rasvar_tekst, stop_reason, modell, promptversjon, skjemaversjon, innstillinger,
                 request_id, input_tokens, output_tokens }              ukjent = "ukjent"
  Loggpost   = { posttype, evaluering_id, formell, tidspunkt, ... }      felt per posttype i AD-15
  Demofil    = { evaluering_id, testkombinasjon, kjoring, forsok, tidspunkt, modell, sdk_versjon,
                 promptversjon, skjemaversjon, innstillinger, stop_reason, request_id,
                 input_tokens, output_tokens, rasvar_tekst, sha256_rasvar, sha256_cv, sha256_annonse }
  ```

  - `Demofil` bruker samme feltnavn som `Loggpost`. CV- og annonsefil hentes fra `testkombinasjoner.json`, ikke fra demofilen.
  - `/api/soknadsutkast` kjører inputkontrollen (AD-14) og kildekontrollen (AD-8) på nytt på det klienten sender, før kallet.
  - Filstier, hasher, request-id og tokenbruk sendes aldri til nettleseren.
  - Feil følger AD-10.

## Konsistenskonvensjoner

| Område | Konvensjon |
| --- | --- |
| Navn i kode og filer | ASCII: norske domeneord med æ→ae, ø→o, å→a (`soknadsutkast`, `kjor_evaluering.py`). Python `snake_case`, JavaScript `camelCase` for funksjoner og variabler. Begrepene følger PRD-ordlisten. |
| Verdier i JSON og API | `snake_case`-felt. Faste enum-verdier i ASCII (AD-7). Norske etiketter bare i `web/js/tekster.js`. Former i AD-20. |
| Id-er og nøkler | Annonsekrav `^K[1-9][0-9]*$`; testkombinasjoner `T1`–`T6`; filer `CV1.txt`, `A1.txt`, `Tn.json`. |
| Datoer og versjoner | Dato `ÅÅÅÅ-MM-DD`, tidspunkt ISO 8601 med tidssone. Promptversjon og skjemaversjon som `v1`, `v2`, … |
| Filer og tegnkoding | All tekst er UTF-8 med LF. `encoding="utf-8"` ved all lesing og skriving. |
| Feil | AD-10. Ingen brukertekst i feil eller logger (AD-12). |
| Konfigurasjon | Bare `app/konfig.py` leser miljøet. Eneste variabel: `ANTHROPIC_API_KEY` (valgfri). Modellinnstillinger bare i `app/ki/prompts.py`; budsjett og budsjettkurs bare i `eval/`. |
| Språk | Grensesnitt, resultater og dokumentasjon på norsk bokmål (NFR-19). «KI» i faglig tekst, «AI» i produktnavn og grensesnitt (PRD B-7). |
| Kodekvalitet | Ruff for lint og formatering med enkel konfigurasjon i `pyproject.toml`. |

## Stack

Versjoner kontrollert mot PyPI, python.org og platform.claude.com 2026-11-27; hele stacken er løst sammen for Python 3.14 uten konflikt. Eksakte versjoner låses i `uv.lock`. Avhengigheter oppgraderes ikke i prosjektperioden uten at alle tester kjøres etterpå.

| Name | Version |
| --- | --- |
| Python (`.python-version`; `requires-python >=3.13`) | 3.14 |
| uv (minste versjon i README og `required-version`) | 0.13.10 |
| FastAPI | 0.165.0 |
| Starlette | 1.10.0 |
| Pydantic | 2.14.4 |
| pydantic-settings | 2.16.3 |
| Uvicorn | 0.54.0 |
| anthropic (Python SDK) | 2.14.0 |
| httpx2 (SDK og `TestClient`; eksplisitt i utviklingsavhengigheter) | 2.16.2 |
| KI-modell | `claude-haiku-5-5` |
| pytest | 9.2.0 |
| Playwright / pytest-playwright | 1.65.2 / 0.10.0 |
| Ruff | 0.17.6 |

**Modellinnstillinger** (foreløpige, testes under utvikling og låses før formell evaluering): `max_tokens=8000`, `thinking={"type": "disabled"}`, leverandørens standard samplingparametre. Innstillingene logges per forsøk og per demofil.

**Kostnad og budsjett (NFR-8).** Pris: USD 0,10 per million input-tokens og 0,50 per million output-tokens for prompter opptil 100 000 tokens. Budsjettkurs: **12 kr/USD** – en dokumentert, foreløpig budsjettantakelse, ikke en bekreftet valutakurs. Konservative **estimater**, ikke garanterte øvre grenser: ca. USD 0,002 per typisk kall og ca. USD 0,006 per kall i anslått verste tilfelle; full evaluering (høyst 54 forsøk) og ca. 100 utviklingskall gir til sammen anslagsvis under 10 kr. Budsjettet er ikke risikofritt: tokenbruk (den nye tokenizeren gir flere tokens enn antatt), valutakurs, eventuelle avgifter og minstekjøp av kreditt er usikre. Følgende holdes atskilt: faktisk utviklingsforbruk (konsollen), faktisk evalueringsforbruk (loggen), konservative anslag og eventuelt forhåndskjøp av kreditt. Utviklingsforbruket følges i konsollen underveis.

**Reserve, ikke implementert:** OpenAI `gpt-5.4-mini`. Må kontrolleres på nytt før den eventuelt tas i bruk.

## Strukturelt utgangspunkt

### Kildetre

```text
.python-version · pyproject.toml · uv.lock · .env.example · .gitattributes · README.md
app/
  konfig.py      # eneste sted som leser miljø og .env
  core/          # modeller.py, kontrakt.py, inputkontroll.py, kildekontroll.py, pipeline.py, feil.py
  ki/            # port.py, anthropic_kilde.py, prompts.py
  demo/          # innlaster.py (vis_lagret)
  api/           # main.py (lag_app), ruter.py, feilbehandler.py, sikkerhet.py
web/             # index.html, css/, js/ (state.js, api.js, main.js, tekster.js, tegn.js, render/)
data/
  testdata/      # CV1–CV5.txt, A1–A6.txt, testkombinasjoner.json
  fasit/         # T1–T6 (bare for evalueringen)
  lagrede-svar/  # T1–T6.json og mangler.json (genereres av eval/)
eval/            # kjor_evaluering.py, lag_demofiler.py, logg/forsok.jsonl, evalueringsskjema, resultattabell
tests/           # unit/, api/, browser/, mockdata/, conftest.py, utviklingsserver.py
```

Kommandoer: `uv run cv-assistent` (starter på `127.0.0.1:8000`; pakkeoppsettet for `app/` på toppnivå bekreftes i spiken), `uv run pytest` (alle tester), `uv run pytest -m "not browser"` (uten Chromium), `uv run playwright install chromium` (én gang, krever nett). Mangler Chromium, gir nettlesertestene en tydelig melding. Eksisterende `_bmad/`, `_bmad-output/`, `.agents/`, `.claude/` og `.logs/` beholdes.

### Kjøremiljø og tjenester

```mermaid
flowchart LR
  subgraph maskin["Brukerens maskin (lokalt)"]
    nettleser["Nettleser<br/>web/ + tilstand i minnet"]
    server["Uvicorn + FastAPI<br/>127.0.0.1:8000"]
    filer["data/testdata<br/>data/lagrede-svar"]
    env[".env i prosjektroten<br/>ANTHROPIC_API_KEY (valgfri)"]
  end
  anthropic["Anthropic API<br/>claude-haiku-5-5"]
  nettleser -- "HTTP/JSON, samme opphav" --> server
  server -- "leser (demomodus)" --> filer
  server -- "leser ved oppstart" --> env
  server -- "HTTPS, bare vanlig modus" --> anthropic
```

Støttede plattformer: macOS, Windows 10/11 og Linux med uv og en oppdatert nettleser på datamaskin. NFR-17-kontrollen gjøres på minst ett annet operativsystem enn utviklerens, eller det dokumenteres som kjent begrensning. Er port 8000 opptatt, står løsningen i README. Ingen database, ingen Docker, ingen offentlig drift (PRD §5.4, B-5).

### Flyt for én analyse

```mermaid
sequenceDiagram
  participant N as Nettleser (state.js)
  participant A as app/api
  participant C as app/core (kjor_analyse)
  participant K as app/ki (Anthropic)
  N->>N: lengdekontroll (AD-14)
  N->>A: POST /api/analyse
  A->>C: kjor_analyse(port, foresporsel)
  C->>C: inputkontroll (AD-14)
  alt for kort / for lang
    C-->>A: feil
    A-->>N: 422 feil (ingen kall)
  else gyldig
    C->>K: analyser(...) med frist 60 s
    K-->>C: Rasvar eller KIFeil
    C->>C: behandle_rasvar (AD-4)
    C-->>A: Analyseresultat eller feil
    A-->>N: JSON (AD-20 / AD-10)
  end
```

### Kjernemodell

```mermaid
classDiagram
  class Rasvar {
    rasvar_tekst
    stop_reason
    modell
    promptversjon
    skjemaversjon
    request_id
  }
  class Analyseresultat {
    krav
    forslag
    soknadsutkast_eller_null
    antall_nedgradert
    metadata
  }
  class ValidertKrav {
    id
    tekst
    kravtype
    status
    kildehenvisning_eller_null
    kildehenvisning_ubekreftet
  }
  class Forslag {
    type
    krav_ider
    forslag
    begrunnelse
  }
  class Metadata {
    kilde
    modell
    promptversjon
    skjemaversjon
    testkombinasjon
    kjoring
    dato
  }
  Rasvar ..> Analyseresultat : behandle_rasvar
  Analyseresultat "1" --> "*" ValidertKrav
  Analyseresultat "1" --> "*" Forslag
  Analyseresultat "1" --> "1" Metadata
  Forslag "*" --> "1..*" ValidertKrav : krav_ider
```

## Kobling mellom epics og arkitektur

| Epic-kandidat (PRD §7.7) | Ligger i | Styres av |
| --- | --- | --- |
| E1 Innliming, validering og bekreftelse (FR-1–3, FR-22). Første story setter opp prosjektskjelettet etter Strukturelt utgangspunkt. | `app/konfig.py`, `app/api`, `app/core/inputkontroll.py`, `web/` | AD-1, AD-2, AD-13, AD-14, AD-18, AD-19, AD-20 |
| E2 Kravanalyse og kildekontroll (FR-4–7) | `app/core`, `app/ki` | AD-3, AD-4, AD-7, AD-8, AD-9, AD-10, AD-11, AD-20 |
| E3 Forslag og søknadsutkast (FR-8–11) | `app/core`, `app/ki`, `web/js` | AD-3, AD-4, AD-6, AD-7, AD-10, AD-11, AD-18, AD-20 |
| E4 Demomodus (FR-12–17) | `app/demo`, `app/api`, `web/js` | AD-4, AD-5, AD-8, AD-13, AD-16, AD-17, AD-19, AD-20 |
| E5 Feilhåndtering og personvern (FR-18–21) | `app/core/feil.py`, `app/ki`, `app/api`, `web/js` | AD-2, AD-10, AD-11, AD-12, AD-13 |
| E6 Testdata, evaluering og leveranse | `data/`, `eval/`, `tests/`, README | AD-3, AD-8, AD-9, AD-15, AD-16, AD-17, AD-19, AD-20 |

Avhengighet: demomodus (E4) kan utvikles og testes med mockdata før evalueringen, men regnes ikke som levert før ekte lagrede svar er generert og kontrollert i E6.

## Overlevering til epic- og story-planlegging

Funn fra kvalitetsgjennomgangen som bevisst er utsatt. Fullstendig status står i `reviews/samlet-rapport.md`.

| Utsatt | Ansvar | Når | Lukkes når |
| --- | --- | --- | --- |
| Teknisk spike: pakkeoppsett for `uv run cv-assistent`, `httpx2` i `TestClient`, `transform_schema` med ekte skjema, Content-Type uten header, loggernavn, `uv self update` | Syvert | Før første story i E1 | Sjekklisten er gjennomført og resultatet ført i memlog |
| Vertikal skive først: én analyse ende til ende med mock-port, én API-test og én nettlesertest | Syvert | Første stories i E1–E2 | Skiven kjører grønt før bredden bygges |
| Hvilke arkitekturtiltak som er beskyttet og hvilke som kan forenkles ved tidsnød, etter kriteriet i PRD §7.6 | Syvert, epic-planlegging | Ved epic-oppbrytingen | Tabellen står i epic-dokumentet |
| Format for fasit, evalueringsskjema og resultattabell | Syvert | Første story i E6, før fasiten lages | Formatet er fastsatt og committet før fasiten |
| Kjent begrensning: promptene for ny analyse og nytt utkast evalueres ikke | Syvert | README i E6 | Står i README og resultattabellen |
| Opphavstabell for tall innført i arkitekturen (70 s, 8000, 12 kr/USD, tokenanslag, 100 krav / 1 000 tegn) | Syvert | Før refleksjonsrapporten | Tabellen finnes i memlog eller oppfølgingsfil |

## Dokumentert nå eller bekreftet først i implementeringen

Arkitekturen fastsetter reglene. Noe kan bare bekreftes når koden og testene finnes:

| Bekreftes i spiken før E1 | Bekreftes gjennom implementering og tester | Bekreftes gjennom evalueringen |
| --- | --- | --- |
| Pakkeoppsett for `uv run cv-assistent`; at `TestClient` virker med bare `httpx2`; at `transform_schema` gir et skjema API-et godtar; hvordan Starlette behandler POST uten Content-Type; faktiske loggernavn | At sikkerhetsmellomvaren, CSP og nettverksvakten virker uten å hindre legitim bruk; at ingen innhold eller nøkkel havner i logger; at tegntellingen er lik i Python og JavaScript; at frister og feilmapping virker; at grensene for krav og feltlengder passer svarene på testdataene | Kvaliteten på norsk kravanalyse; faktisk tokenbruk og kostnad; om modellinnstillingene gir fullstendige svar innen fristen; om alle T1–T6 får et gyldig lagret svar |

## Personvern hos KI-leverandøren (NFR-2)

Kontrollert mot Anthropics offisielle sider 2026-11-27. README beskriver dette. Personvernboksen i grensesnittet (FR-22) beholder den godkjente UX-teksten og nevner ikke leverandørdetaljer. Ingenting påstår GDPR-samsvar (NFR-4).

| Spørsmål | Status | Kilde |
| --- | --- | --- |
| Hvilke data sendes | CV-tekst, annonsetekst, prompt og skjema; ved nytt utkast også validert kravanalyse | Arkitekturen (AD-3, AD-20) |
| Brukes API-data til trening | Nei som standard | privacy.claude.com «Is my data used for model training» (2026-08-18); Anthropic Commercial Terms |
| Hvor lenge lagres data | **Uavklart.** Personvernsiden sier at input og output slettes innen 30 dager. Plattformdokumentasjonen sier at innhold ikke lagres som standard, og siden om strukturerte svar sier at de behandles med nullagring; bare JSON-skjemaet bufres i inntil 24 timer. Flagget innhold kan lagres i inntil 2 år og klassifiseringsscore i inntil 7 år. | privacy.claude.com artikkel 7996866 (2026-07-01); platform.claude.com «API and data retention» og «Structured outputs» (udatert) |
| Hvor behandles data | Global inferens som standard, altså også utenfor EU/EØS (valgfritt bare USA). Ikke noe EU-alternativ funnet. | platform.claude.com «Data residency» |
| Hvem vilkårene gjelder for | Avtalen til kontoen som eier API-nøkkelen; kjører noen appen med egen nøkkel, gjelder deres avtale | Anthropic Commercial Terms |

## Foreløpige antakelser

- Lengdegrensene 300/200/15 000 tegn er foreløpige (PRD FR-2, FR-3). Grensene for `/api/soknadsutkast` (100 krav, 1 000 tegn per kravfelt) er foreløpige.
- Modellinnstillingene (`max_tokens=8000`, tenking av, standard sampling) er foreløpige og låses før formell evaluering.
- Kostnadsanslaget bygger på ca. 4 000 input-tokens og 2 500 output-tokens per kall og ca. 150 kall totalt. Tegn per token er et estimat og kontrolleres med tokentelling på testdataene før formell evaluering.
- 12 kr/USD er en budsjettantakelse, ikke en bekreftet kurs.
- Tidsfristene 60 s (PRD NFR-22) og 70 s i frontend er foreløpige.
- `tjenestefeil` (Anthropic 5xx/529) regnes som teknisk feil med nytt forsøk etter §8.1, fordi den ikke sier noe om KI-kvaliteten. Presiseringen er godkjent og innarbeidet i PRD §8.1.

## Åpne spørsmål

| Spørsmål | Avklares |
| --- | --- |
| Oppbevaringstid hos Anthropic: kildene er motstridende | Før README ferdigstilles; ellers oppgis den strengeste tolkningen og at kildene er motstridende |
| Minimumsgrensene 300/200 mot ferdige testdata, særlig CV5 (PRD §9 spm. 6) | Når testdataene er laget |
| Kvaliteten til `claude-haiku-5-5` på norsk kravanalyse | Gjennom evalueringen etter §8.1 |

## Deferred

| Utsatt | Vurderes på nytt når |
| --- | --- |
| Offentlig drift og hosting (PRD §7.5) | Faglærer eller gruppen ønsker publisering; krever egen vurdering av nøkkel, kostnad og misbruk (NFR-18) |
| CI (for eksempel GitHub Actions) | Kjerne og tester er ferdige og det er tid igjen; NFR-17 dekkes av manuell kontroll fra ny klone |
| OpenAI-adapter (reserve) | Evalueringen viser at hovedmodellen ikke holder kravene, og Syvert godkjenner bytte (AD-15) |
| EU-behandling og nullagring etter avtale (ZDR) | Ekte persondata skal behandles, noe som er utenfor MVP |
| Strømming av svar | Ventetiden viser seg å være et reelt problem i testing |
| Innlogging og rate limiting | Appen skal brukes av andre enn den som kjører den lokalt |
| Mobiltilpasning og kontrollert WCAG 2.1 AA (tilleggsmål, PRD §7.3) | Obligatoriske krav er ferdige. Obligatorisk tilgjengelighet i NFR-20 utsettes ikke. |
| Varsel før man forlater siden (tilleggsmål) | Obligatoriske krav er ferdige |
| Opplasting av PDF/DOCX og flere søknadsutkast (utvidelser, PRD §7.4) | Kjerneflyten er implementert og har bestått de avtalte testene |
| Maskinell kontroll av `cv_grunnlag` i appen | PRD utvides med regel for hva som skal skje ved avvik |
| Evaluering av promptene for ny analyse og nytt utkast | Tid og budsjett tillater det etter formell evaluering; krever egen beslutning |
