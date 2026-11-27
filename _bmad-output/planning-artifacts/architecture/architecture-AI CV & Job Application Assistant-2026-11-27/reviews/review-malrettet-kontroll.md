---
type: review
lens: målrettet kontroll etter rettelser (ikke ny full gjennomgang)
target: ARCHITECTURE-SPINE.md (revidert 2026-11-27)
reviewed: 2026-11-27
forutsetning: 'Ventende PRD-endringer (FR-15-konsekvens, ordlisten «Lagret svar», FR-8 Notes) og EXPERIENCE.md-endringer (nye feiltekster, «Ikke tilgjengelig», E1-presisering) regnes som gjennomført'
---

# Målrettet kontroll av revidert spine

## Konklusjon

**Godkjent med små rettelser.** Ingen kritiske eller høye funn gjenstår. Av 56 kontrollerte funn er 53 løst og 3 delvis løst. Ingen er uløst. Rettelsene har ført til tre nye funn med middels alvorlighet, alle i evaluerings- og demoreglene (AD-15 og AD-16). Hvert av dem kan rettes med én setning. Alle fire mermaid-diagrammene er gyldige.

| Status | Antall |
| --- | --- |
| Løst | 53 |
| Delvis løst | 3 (rubrikk H4, PRD A2, PRD A4) |
| Ikke løst | 0 |

## 1. Status per funn

| Rapport | Funn | Status | Merknad |
| --- | --- | --- | --- |
| Adversarial | F1–F7 | Løst | AD-20 (kontrakt, metadata eid av inngangen), AD-18 (tilstandsform), AD-10 (tabell), AD-8 (`null` + ny kontroll i `/api/soknadsutkast`), AD-7 (`SKJEMAVERSJON` i core + hash-test), AD-17 (én eier) |
| Rubrikk | H1–H3, M1–M8 | Løst | `app/konfig.py`, eksplisitt `api_key`/`base_url`, `.gitattributes`, UTF-8, plattformer, overslag i kroner, `lag_app`, sekvensdiagram oppdatert |
| Rubrikk | H4 | Delvis | `evaluering_id`, `formell` og `utfall == "ok"` er på plass. Det er ikke sagt hvilken evaluering som er «aktiv» når flere formelle evalueringer har samme konfigurasjon (N1) |
| Tech-currency | H1, H2, M1–M4 | Løst | `thinking` disabled, `transform_schema` + test, `httpx2`, hvitliste for `stop_reason`, `base_url` i TestClient, structured-outputs-kilden i tabellen |
| Sikkerhet/personvern/test | H1–H3, M1–M5 | Løst | Autouse-fixture + `_env_file=None` + nettverksvakt; adaptertester med falsk klient; `textContent`-regel + utvidet CSP; Origin/`Sec-Fetch-Site`; fixture for levende server; feiltabell |
| Avstemming PRD | A1, A3, A5, A6, A10, A12, B1, B2 | Løst | Startforbruk-post, filter på aktiv evaluering, kjent begrensning, nye feiltyper, feilliste, `lagret_svar_ugyldig`, AD-11, smalt mellomromssett |
| Avstemming PRD | A2 | Delvis | Reglene for plan, stopp og `ikke_gjennomfort` er på plass. Ordlyden om antall forsøk er tvetydig, og `tjenestefeil` gir nye forsøk uten støtte i §8.1 (N2) |
| Avstemming PRD | A4 | Delvis | Oppførselen er fastsatt (`lagret_svar_mangler`, FR-15 ikke oppfylt). Det er ikke sagt hvordan T1–T6-testen skal oppføre seg når en fil med vilje mangler (N3) |
| Avstemming UX/brief | A1–A3, A5, B1–B4, C1, C2, L2, L3, L4 | Løst | Med de ventende UX-tekstene på plass. `Testkombinasjon.tilgjengelig` gjør «Ikke tilgjengelig» mulig. Teksten for `ikke_tilgjengelig_i_demo` finnes allerede i EXPERIENCE.md |

## 2. Nye eller gjenværende funn

### N1 – «Aktiv evaluering» er ikke entydig (middels)

**Hvor:** AD-15 og AD-16.

**Problem:** AD-16 velger demofiler fra «den aktive evalueringen (samme modell, promptversjon, skjemaversjon og innstillinger som i koden)». Startes en ny formell evaluering med samme konfigurasjon, finnes det to kandidater, for eksempel etter budsjettstopp eller etter en avbrutt kjøring. Ingenting sier hvilken som gjelder. Ingenting hindrer heller at en ny evaluering med samme konfigurasjon brukes til å omgå §8.1 («antallet kan ikke reduseres») og SM-C5.

**Forslag:** Legg én regel i AD-15: en ny formell evaluering med samme konfigurasjon krever ny `plan`-post med begrunnelse og godkjenning fra Syvert, og den forrige rapporteres. AD-16 velger den evalueringen med siste `plan`-post for konfigurasjonen. Alternativt: `lag_demofiler.py` tar `evaluering_id` som eksplisitt argument, og valget logges.

### N2 – Forsøksregelen i AD-15 avviker fra §8.1 (middels)

**Hvor:** AD-15, AD-10 (`tjenestefeil` = «ja») og Foreløpige antakelser.

**Problem:** Det er to avvik:

- «Nye forsøk (høyst tre per kjøring)» kan leses som tre *nye* forsøk, altså fire i alt. §8.1 sier høyst tre forsøk i alt: det første og to nye.
- `tjenestefeil` gir nytt forsøk. §8.1 lister bare tidsavbrudd, nettverksfeil og kvote- eller kostnadsfeil. Tolkningen står som antakelse i spinen, men ikke i PRD-en eller de ventende PRD-endringene. Evalueringsreglene skal være låst og committet før første formelle kjøring (AD-17).

**Forslag:** Skriv «høyst tre forsøk per kjøring (det første og to nye, §8.1)». Før `tjenestefeil` inn i §8.1 sammen med de andre ventende PRD-endringene, eller i de låste evalueringsreglene, med Syverts godkjenning. Ellers må den ikke gi nytt forsøk.

### N3 – T1–T6-testen mot manglende demofil er udefinert (middels)

**Hvor:** AD-16 og NFR-17 i PRD-en.

**Problem:** Spinen sier tre ting som ikke passer sammen:

- Testene skal kontrollere at «alle T1–T6 går gjennom pipelinen».
- Testene skal hoppes over «til filene finnes».
- En testkombinasjon uten gyldig forsøk skal ikke få noen fil.

Mangler T*n* med vilje, kan testen enten feile, slik at NFR-17 («testene består») og SM-9 ikke kan oppfylles, eller hoppe over, slik at mangelen skjules. Det står i strid med den ventende FR-15-konsekvensen om at mangelen skal rapporteres.

**Forslag:** Testen leser listen over forventet manglende testkombinasjoner fra resultatet av evalueringen (`lag_demofiler.py` skriver den). For dem kontrollerer den at `/api/demo` gir `tilgjengelig: false`, og at `/api/demo/Tn` gir `lagret_svar_mangler`. For alle andre krever den gyldig visning. Testen hoppes bare over før E6.

### Lave merknader, bare til informasjon

- Spinen bruker ikke de samme feltnavnene i loggposten og demofilen. AD-15 beskriver forsøksposten med «tokenbruk» og «råsvar», mens `Demofil` bruker `input_tokens`, `output_tokens` og `rasvar_tekst` og «samme feltnavn som `Loggpost`». `sdk_versjon` og `innstillinger` står bare i `plan`-posten. Testen «demofil identisk med loggpost» må derfor slå sammen to poster. Bruk feltnavnene fra AD-20 i AD-15.
- AD-13: «appens eget opphav» bør nevne både `http://127.0.0.1:<port>` og `http://localhost:<port>`, siden TrustedHost godtar begge.

## 3. Motstrid

- **Mellom AD-ene:** ingen ny motstrid ut over N1–N3. AD-4 («gyldig og fullstendig»), AD-15 (`utfall`) og AD-16 (utvalg) bruker samme definisjon. AD-6 og AD-11 er avstemt. AD-1, AD-3 og konvensjonen om konfigurasjon er avstemt.
- **Mot «(by user)» i memlog:** ingen. B1–B4 (l. 75–78), AD-20 (l. 73), `thinking` (l. 74), Origin og utviklingsskriptet (l. 79) og personvernboksen (l. 80) er fulgt. Coach-beslutningen i l. 66 om ett felles mellomromssett er erstattet av B4 (l. 78), og spinen følger B4.
- **Mot PRD:** N2. Med de ventende endringene stemmer FR-15 med AD-16.
- **Mot UX og brief:** ingen. Teksten «Krever vanlig modus med API-nøkkel.» i AD-10 finnes i EXPERIENCE.md. Personvernboksen er uendret.

## 4. Mermaid

Alle fire diagrammene er syntaktisk gyldige:

| Diagram | Innhold som er kontrollert |
| --- | --- |
| Flowchart for lagene | Etiketter på kanter |
| Kjøremiljø | `subgraph` og `<br/>` i siterte etiketter |
| Sekvensdiagram | `alt`/`else`/`end` og parenteser i meldinger |
| Klassediagram | `..>`, kardinaliteter som `"1..*"` og etiketter på relasjoner |

Innholdet stemmer med AD-1, AD-4 og AD-20. En liten mangel: lagdiagrammet viser ikke at `tests/` også importerer `app/ki` (adaptertester) og `app/demo`.
