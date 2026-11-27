---
type: review
lens: adversarial (to enheter som følger alle AD-er, men ikke passer sammen)
target: ARCHITECTURE-SPINE.md (draft, 2026-11-27)
reviewed: 2026-11-27
---

# Adversarial gjennomgang av arkitekturspinen

## Konklusjon

Spinen er sterk på *regler for oppførsel* (pipeline, kildekontroll, logging, modus, sikkerhet), men svak på *delte dataformer*. Fem API-endepunkter, det validerte resultatet, demofilene, evalueringsloggen og frontend-tilstanden er navngitt, men ikke formfestet. Feltnavn og nullregler er ikke fastsatt, og eierskap til typen er heller ikke avklart. To AI-assisterte økter som bygger E3 og E4, eller E4 og E6, hver for seg, kan følge alle AD-er og likevel levere deler som ikke virker sammen. Det finnes ingen enkeltfeil i reglene. Hullene ligger mellom dem. De fleste lukkes med én ny AD om kontrakter («én Pydantic-modell per delt form, ett eksplisitt sted») og noen få presiseringer.

| # | Funn | Alvor | Berører |
| --- | --- | --- | --- |
| F1 | Formen på validert resultat, metadata og endepunktene er ikke fastsatt | Kritisk | E2, E3, E4, E5 |
| F2 | Rasvar, loggpost og demofil er tre ulike former; AD-1 hindrer en felles modell; hashing er ikke definert på bytenivå | Høy | E2, E4, E6 |
| F3 | Formen på frontend-tilstanden og eierskapet til søknadsutkastet er ikke fastsatt (FR-10 kan brytes) | Høy | E1, E3, E4, E5 |
| F4 | Feiltype → HTTP-status og flere feiltilfeller er ikke kartlagt | Høy | E2, E4, E5 |
| F5 | Det er uavklart hvor nedgraderte kildehenvisninger fjernes, og hva som sendes tilbake til modellen | Middels | E2, E3, E4 |
| F6 | Skjemaversjonen ligger i `app/ki`, mens skjemaene ligger i `app/core`; ingen regel sier når den skal økes | Middels | E2, E3, E4, E6 |
| F7 | Tittel/beskrivelse for testkombinasjonene og koblingen T→CV/annonse har to eiere | Middels | E4, E6 |
| F8 | Id-format, rekkefølge og felles testvektorer er ikke spesifisert | Lav | E2, E1, E6 |

---

## F1 – Formen på validert resultat, metadata og endepunktene er ikke fastsatt (kritisk)

**Hull.** API-flaten i spinen sier bare «validert resultat», «søknadsutkast», «startmodus» og «T1–T6 med beskrivelse …». Kjernemodellen viser feltnavn uten typer og uten nullregler. `metadata` har ikke noe innhold. Ingen AD binder JSON-formen på ledningen.

**To kompatible, men inkompatible implementasjoner:**

- *Metadata.* E2 (core) lager `ValidertResultat.metadata` fra `Rasvar`: `{modell, promptversjon, skjemaversjon, request_id, tokenbruk}`. Det følger AD-4, fordi `behandle_rasvar(rasvar, cv_tekst, forventet_skjema)` bare har `Rasvar` å bygge fra. E4-frontend skriver metadatalinjen etter UX og leser `resultat.metadata.kjoring` og `resultat.metadata.dato`. Ingen av de to feltene finnes i `Rasvar`, så FR-15 feiler. Ruten i E4 kan også legge til `{"kjoringsnummer": …}` utenfor `metadata`. Begge følger spinen.
- *Søknadsutkast ved ny analyse.* Med `AnalysesvarUtenUtkast` utelater én økt `soknadsutkast` fra JSON, mens en annen sender `"soknadsutkast": null`. Render-modulen i E3 sjekker `"soknadsutkast" in r` og tolker null som «tomt utkast». Ingen av valgene bryter en AD.
- *Nytt søknadsutkast.* `POST /api/soknadsutkast` kan returnere `{"soknadsutkast": "…"}`, en ren streng eller et helt `ValidertResultat` med tomme `krav`/`forslag`. Alle tre følger AD-6.
- *Forespørselsfelt.* Porten bruker `cv`/`annonse`, pipelinen `cv_tekst`, AD-10 `felt: "cv | annonse"` og AD-6 `analysert_input`. E1-frontend sender `{cv_tekst, annonsetekst, med_utkast}`, mens E2-ruten venter `{cv, annonse, med_utkast}`. Svaret blir 422.
- *`/api/status`.* Svaret kan være `{"modus": "demo"}` eller `{"startmodus": "demo_modus"}`.
- *`/api/demo` og `/api/demo/{T}`.* Det er ikke bestemt om metadata ligger inne i resultatet eller ved siden av, eller om CV- og annonsetekst sendes med igjen.

**Forslag – ny AD-20 «API-kontrakt»** (eller tabellen i API-flate gjøres bindende):

```text
GET  /api/status            → { "modus": "vanlig" | "demo" }
POST /api/analyse           ← { "cv": str, "annonse": str, "med_utkast": bool }
                            → ValidertResultat
POST /api/soknadsutkast     ← { "cv": str, "annonse": str, "krav": ValidertKrav[] }
                            → { "soknadsutkast": str, "metadata": KjoreMetadata }
GET  /api/demo              → { "testkombinasjoner": [ { "id": "T1", "tittel": str, "beskrivelse": str, "cv": str, "annonse": str } ] }
GET  /api/demo/{T}          → ValidertResultat   (metadata.kilde = "lagret")

ValidertResultat = { krav: ValidertKrav[], forslag: Forslag[],
                     soknadsutkast: str | null,      // alltid til stede; null ved AnalysesvarUtenUtkast
                     antall_nedgradert: int,         // ≥ 0, alltid til stede
                     metadata: KjoreMetadata }
KjoreMetadata    = { kilde: "ki" | "lagret", modell, promptversjon, skjemaversjon,
                     testkombinasjon: str|null, kjoring: int|null, dato: "ÅÅÅÅ-MM-DD"|null }
```

Regel: Formene er Pydantic-modeller i `app/core/kontrakt.py`. `behandle_rasvar` får parameteren `metadata: KjoreMetadata`, slik at inngangen eier metadataene. `kjor_analyse` bygger dem fra `Rasvar`, og `vis_lagret` bygger dem fra demofilen. FastAPI bruker modellene som `response_model`. En API-test sammenligner OpenAPI-utdraget med en lagret referanse, slik at endringer i formen blir synlige. Frontend leser bare feltene som står her.

---

## F2 – Rasvar, loggpost og demofil er tre former, og AD-1 hindrer én felles modell (høy)

**Hull.** AD-3 lister feltene i `Rasvar`. AD-15 lister feltene i loggposten, og AD-16 lister feltene i demofilen. De tre listene er nesten like, men bruker ulike ord: «råtekst», «råsvar» og «råsvar som tekst», og «dato» står mot «tidspunkt». Ingen eier felles feltnavn. AD-1 tillater `eval/` å importere `app/core` og `app/ki`, men **ikke `app/demo`**. `lag_demofiler.py` (E6) kan derfor ikke bruke datamodellen som innlasteren i `app/demo` (E4) leser med, uten å bryte AD-1. Formen må skrives to ganger.

**To kompatible, men inkompatible implementasjoner:**

- *Feltnavn.* E4 lager mock-demofiler i `tests/mockdata/` med `{"rasvar": …, "sha256_rasvar": …, "cv_fil": "data/testdata/CV1.txt"}` og en innlaster som leser dem. E6 skriver senere `{"ra_svar": …, "sha256": {"rasvar": …, "cv": …}, "cv_sti": "CV1.txt"}`. Begge følger AD-16 ordrett. Demomodus slutter å virke først når E6 leverer, altså sent.
- *«Ukjent».* AD-15 sier at ukjente verdier skrives som `"ukjent"` og aldri som `null`. Feltet `feiltype` for et *vellykket* forsøk har ikke noen ukjent verdi. Den finnes ikke. Én økt skriver `"feiltype": "ingen"`, en annen utelater feltet, og en tredje skriver `null` og bryter dermed regelen. `lag_demofiler.py` velger «første gyldige og fullstendige» ut fra én av disse konvensjonene. AD-3 sier at `Rasvar` merker ukjente verdier «som ukjent», men typen er ikke fastsatt. `tokenbruk: int | "ukjent"` kan stå mot `{"input_tokens": …, "output_tokens": …}`.
- *«Gyldig og fullstendig».* E6 kan definere det som «ingen transportfeil og `stop_reason == end_turn`». En annen økt kan definere det som «`behandle_rasvar` gir ikke feil». Ved strukturfeil velges da ulike forsøk. Testen i AD-16 viser bare at filen er lik sin loggpost. Den viser ikke at riktig forsøk er valgt.
- *SHA-256 og linjeskift.* AD-16 krever SHA-256 av CV-fil og annonsefil, men sier ikke over hvilke bytes. E6 hasher råbytes i filen, mens E4 hasher `Path.read_text().encode()`. På Windows med `core.autocrlf=true` sjekker git ut `CV1.txt` med CRLF, og da feiler integritetskontrollen hos sensor. Hvis evalueringen sendte teksten med LF og demo viser CRLF, får kildekontrollen også ulikt grunnlag i evaluering og demo. AD-8 normaliserer mellomrom og redder treffet, men hashen feiler fortsatt. Råsvaret er en JSON-streng i filen, og det er ikke bestemt om hashen gjelder `str.encode("utf-8")` eller den serialiserte formen.

**Forslag – presiser AD-15 og AD-16 og flytt formene:**

1. `Forsokspost` og `Demofil` er Pydantic-modeller i `app/core/kontrakt.py`. Både `eval/` og `app/demo` bruker dem, så AD-1 brytes ikke. `Demofil` er en delmengde av `Forsokspost` med samme feltnavn, pluss `sha256_cv`, `sha256_annonse` og `sha256_rasvar`. Testen i AD-16 sammenligner disse feltene én for én.
2. Fast navn på råteksten er `rasvar_tekst` overalt, også i `Rasvar.tekst` → `rasvar_tekst`. Tidspunkt er `tidspunkt` (ISO 8601), og `dato` avledes.
3. `utfall: "ok" | <feiltype>` erstatter `feiltype`. «Gyldig og fullstendig» er definert som `utfall == "ok"`, og `utfall` settes av `behandle_rasvar`, ikke av adapteren. `tokenbruk = {"input": int | "ukjent", "output": int | "ukjent"}`.
4. Hasher tas over UTF-8-bytes av strengen etter `\r\n → \n`. Filer i `data/` merkes `-text` i `.gitattributes`. Den samme normaliserte teksten sendes til KI i evalueringen og vises i demo.
5. Mock-demofiler i `tests/mockdata/` valideres mot `Demofil` i en test.

---

## F3 – Formen på frontend-tilstanden og eierskapet til søknadsutkastet er ikke fastsatt (høy)

**Hull.** AD-18 sier at `state.js` eier én tilstand. Den sier ikke *hvilken*. E1, E3, E4 og E5 legger hver til felt. AD-18 fastsetter bare tre felt i søknadsutkastet, ikke hvor det ligger.

**To kompatible, men inkompatible implementasjoner:**

- *Utkastet inne i resultatet.* E3 lagrer svaret som `state.resultat = svar`, og utkastet leses fra `state.resultat.soknadsutkast`. E3s handling `nyAnalyseFullfort(svar)` gjør `state.resultat = svar`. Med `AnalysesvarUtenUtkast` mangler `soknadsutkast`, så det redigerte utkastet forsvinner og FR-10 brytes. En annen økt lagrer `state.utkast = {generert_tekst, tekst, basert_paa_forrige_analyse}` separat. Begge følger AD-18.
- *`basert_paa_forrige_analyse`.* E3 setter flagget til `true` i handlingen for ny analyse. E4 bygger demo-resultatet med sin egen handling `visLagret`, som oppretter `utkast` uten flagget, og render tolker `undefined` som falsy. Det virker til en økt bytter rekkefølge eller bruker `!== false`. Spinen sier heller ikke at flagget *må* være `false` i demomodus, eller at det nullstilles ved modusbytte.
- *`analysert_input`.* «Slik de ble sendt» kan bety rå feltverdi eller trimmet verdi. E1 trimmer før sending, mens E3 sammenligner rå feltverdi med `analysert_input` for informasjonslinjen. Da vises linjen etter et mellomrom på slutten, eller rett etter første analyse. Det er heller ikke bestemt om `analysert_input` oppdateres når analysen *feiler*. AD-6 sier «vellykket», men E5s feilhåndtering kan nullstille den.
- *Én KI-handling om gangen.* Det er ikke sagt hvilket felt som låser handlingen. `state.laster: bool` kan stå mot `state.pagaende: "analyse" | "utkast" | null`, og E5s tidsavbrudd nullstiller feil felt.

**Forslag – presiser AD-18 med en fast tilstandsform og liste over handlinger:**

```text
state = {
  modus: "vanlig" | "demo",
  felter:   { cv: str, annonse: str },              // rå feltverdi
  bekreftet: bool,                                  // FR-22
  pagaende: null | "analyse" | "utkast",
  feil:     null | Feil,                            // AD-10-form
  analysert_input: null | { cv: str, annonse: str },// nøyaktig det som ble sendt, rått; settes bare ved suksess
  analyse:  null | { krav, forslag, antall_nedgradert, metadata },
  utkast:   null | { generert_tekst, tekst, basert_paa_forrige_analyse: bool },
  demo:     { valgt: null | "T1"…"T6", liste: [...] }
}
```

Regler: Bare `analyseFullfort(svar)` og `utkastFullfort(svar)` skriver `utkast`. Ny analyse setter `basert_paa_forrige_analyse = true` bare når `utkast !== null`. Lagret svar og modusbytte setter alltid `false`. `analyse` og `utkast` er aldri samme objekt. Sammenligningen for informasjonslinjen bruker samme trimming som AD-14 på begge sider.

---

## F4 – Feiltype → HTTP-status og flere feiltilfeller er ikke kartlagt (høy)

**Hull.** AD-10 fastsetter feilformen og åtte typer, men ikke statuskoder. Den sier heller ikke hvilken type nedenstående tilfeller gir.

**To kompatible, men inkompatible implementasjoner:**

- *Statuskode.* E5-backend returnerer alle feil som HTTP 200 med `{feil}`. `api.js` fra E1 bruker `if (!res.ok)` og tolker derfor feil som suksess, så render krasjer på manglende `krav`. Omvendt kan backend bruke 4xx/5xx mens `api.js` parser kroppen bare når `res.ok`.
- *Tilfeller uten type:* (a) 422 fra FastAPI ved manglende eller feil felt (AD-12 krever egen behandler, men ikke hvilken `type`); (b) avvist Host eller Content-Type (AD-13), der Starlette sender ren tekst; (c) SHA-256 som feiler eller demofil som mangler (AD-16), som gir ukjent T eller ingen type; (d) Anthropic 5xx/529 «overloaded», som kan bli `nettverksfeil` i én økt og `kvote` i en annen; (e) 400 for lite kreditt, som kan bli `kvote` eller `ugyldig_nokkel`; (f) frontends egen 70-sekundersfrist (AD-11) og `fetch` som feiler mot localhost. Det er uklart om de skal få `tidsavbrudd` og `nettverksfeil`, altså samme tekst som når leverandøren feiler. Avklaringene påvirker brukerens råd i UX.
- *Begge felt for korte.* Formen har ett `felt`. Én økt rapporterer `cv` først, mens en annen rapporterer feltet med størst avvik. UX viser feil per felt.

**Forslag – presiser AD-10 med en tabell:**

| type | HTTP | Kilde |
| --- | --- | --- |
| `for_kort`, `for_lang` | 422 | inputkontroll; `feil` kan være en liste (én per felt) eller fast rekkefølge `cv` før `annonse` |
| `ugyldig_foresporsel` (ny) | 400 | 422 fra FastAPI, feil Content-Type; aldri brukertekst |
| `ikke_tilgjengelig_i_demo` | 409 | rute uten nøkkel |
| `ugyldig_nokkel` | 502 | Anthropic 401/403 |
| `kvote` | 502 | Anthropic 429, og 400 for lite kreditt |
| `nettverksfeil` | 502 | tilkoblingsfeil, Anthropic 5xx/529 |
| `tidsavbrudd` | 504 | `asyncio.timeout` |
| `ufullstendig_svar` | 502 | AD-4 trinn 1–2 |
| `lagret_svar_ugyldig` (ny) | 500 | hash eller fil i demo |

`api.js` mapper sin egen 70-sekundersfrist til `tidsavbrudd` og `fetch`-feil til `nettverksfeil`. Den leser alltid kroppen og bruker `feil` når feltet finnes, uavhengig av `res.ok`. Mappingen fra Anthropic-unntak til feiltype ligger bare i `anthropic_kilde.py`.

---

## F5 – Nedgradert kildehenvisning og kravanalysen som sendes tilbake til modellen (middels)

**Hull.** AD-8 sier at henvisningen «vises ikke», men ikke *hvor* den fjernes. AD-6 og AD-3 sender «validert kravanalyse» fra klienten til `lag_soknadsutkast`. Formen er ikke fastsatt, og det er ikke sagt om serveren stoler på den.

**To kompatible, men inkompatible implementasjoner:**

- E2-core beholder den ubekreftede teksten i `ValidertKrav.kildehenvisning` og setter `kildehenvisning_ubekreftet = true`. Render-modulen fra E2 skjuler den. E4 skriver en egen render for demo, eller en senere økt viser `kildehenvisning` når den ikke er `null`, og den oppdiktede henvisningen vises. Når frontend sender `krav` tilbake via `/api/soknadsutkast`, går den ubekreftede henvisningen også inn i prompten for søknadsutkast. Den kan da havne i utkastet som et påstått CV-sitat. Dette er nettopp risikoen kildekontrollen skal hindre.
- E3-ruten validerer innkommende `krav` mot `ValidertKrav` i streng modus. E3-frontend sender hele `state.analyse`, med `forslag`, `antall_nedgradert` og `metadata`. Ekstra felt blir avvist med 422. En annen økt sender bare `krav`. Det er uklart hva som er riktig.
- Én rute kjører inputkontroll (AD-14) på `analysert_input`, en annen gjør det ikke. En klient kan dermed sende 100 000 tegn eller `status: "dekket"` med egen henvisning forbi kildekontrollen.

**Forslag – presiser AD-8 og AD-6:** `ValidertKrav.kildehenvisning` er `null` med mindre status er `dekket` *og* henvisningen er bekreftet. Råteksten finnes bare i råsvaret. `/api/soknadsutkast` tar imot `{cv, annonse, krav: ValidertKrav[]}`, kjører inputkontrollen på nytt og kjører kildekontrollen på nytt på `krav` mot `cv` før kallet. Dette er billig, siden det skjer uten KI, og det holder serveren tilstandsløs.

---

## F6 – Skjemaversjonen eies av `app/ki`, mens skjemaene eies av `app/core` (middels)

**Hull.** Skjemaene ligger i `app/core/modeller.py` (AD-7), mens `skjemaversjon` ligger i `app/ki/prompts.py` (AD-3). Ingen regel sier når versjonen skal økes, eller hva `vis_lagret` gjør med en demofil som har en annen skjemaversjon.

**To kompatible, men inkompatible implementasjoner:** En E3-story strammer `Forbedringsforslag`, for eksempel med maks lengde eller nytt felt, i `modeller.py` uten å røre `prompts.py`. Dette følger AD-7. Lagrede T1–T6 med `skjemaversjon: v1` valideres nå mot det nye, strenge skjemaet og gir `ufullstendig_svar` i demo. En annen økt lar `vis_lagret` velge skjema etter filens `skjemaversjon`, men bare én versjon finnes i koden. Evalueringsloggen kan få to forsøk med lik `skjemaversjon` og ulikt skjema, noe som bryter intensjonen i AD-15 uten å bryte ordlyden.

**Forslag – presiser AD-7:** `SKJEMAVERSJON` ligger i `app/core/modeller.py` ved siden av skjemaene, og `prompts.py` importerer den. En enhetstest lagrer SHA-256 av `model_json_schema()` for hvert av de tre skjemaene sammen med versjonen. Hvis skjemaet endres uten ny versjon, feiler testen. `vis_lagret` avviser en demofil med en annen skjemaversjon med `lagret_svar_ugyldig`. Dermed må demofilene lages på nytt, og det krever ny evaluering etter AD-15.

---

## F7 – Testkombinasjonene har to eiere av tittel, beskrivelse og T→CV/annonse (middels)

**Hull.** UX krever «T1 – God match» med tittel og beskrivelse. Spinen plasserer `testkombinasjoner.json` i `data/testdata/` (E6), sier at `/api/demo` returnerer «beskrivelse», og sier at «Norske etiketter … bare i `tekster.js`». Koblingen T→CV/annonse finnes både i `testkombinasjoner.json` og som «sti til CV- og annonsefil» i hver `Tn.json` (AD-16).

**To kompatible, men inkompatible implementasjoner:** E4-frontend legger «God match» i `tekster.js` som en norsk etikett, mens E6 legger `tittel`/`beskrivelse` i `testkombinasjoner.json` og `/api/demo` sender dem. Teksten får to kilder som kan gi motstridende innhold. E4-`/api/demo` leser CV-tekst via `testkombinasjoner.json`, mens `/api/demo/{T}` kjører kildekontrollen mot CV-filen fra stien i `Tn.json`. Hvis de peker på ulike filer, viser demo én CV og validerer mot en annen. Det er også uklart om `app/` får lese `data/testdata/`. AD-17 sier bare at fasiten ikke leses av `app/`.

**Forslag – presiser AD-16 og AD-17:** `data/testdata/testkombinasjoner.json` er eneste kilde for `id`, `tittel`, `beskrivelse`, `cv_fil` og `annonse_fil`. `app/demo` kan lese `data/testdata/` og `data/lagrede-svar/`, men aldri `data/fasit/`. Stiene i `Tn.json` er bare til kontroll. Innlasteren avviser filen hvis de avviker fra `testkombinasjoner.json`. `tekster.js` inneholder ikke tekst for testkombinasjonene.

---

## F8 – Id-format, rekkefølge og testvektorer (lav)

- `id` er «unik, "K1", "K2", …», men formatet er ikke håndhevet. Én økt avviser `K1, K3` eller `k1` som `ufullstendig_svar`, mens en annen godtar dem. Det påvirker hvilket forsøk som regnes som «gyldig og fullstendig» (F2). **Forslag:** mønsteret `^K[1-9][0-9]*$`, unikt, og ingen krav om løpende nummerering. `forslag` vises i rekkefølgen fra modellen, og frontend sorterer aldri.
- AD-14 krever felles testvektorer, men ikke format eller eier. **Forslag:** `tests/mockdata/tegnvektorer.json` med `[{inn, trimmet_lengde}]`, også for tegn utenfor BMP. Mellomromssettet ligger bare i `app/core/inputkontroll.py` og `web/js/tegn.js`, og en test sammenligner de to settene direkte.

---

## Det som holder

AD-4, AD-9 og AD-12 er presise nok til at to økter ikke kan gå i hver sin retning. Én felles funksjon, råsvaret byte for byte og et konkret testkrav for logging gjør dette. AD-5 med egen demovei uten port er en god strukturell sikring av FR-16. Hullene over handler om data mellom enhetene, ikke om oppførselen i dem.
