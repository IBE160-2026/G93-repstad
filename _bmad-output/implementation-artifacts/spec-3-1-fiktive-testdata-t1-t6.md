---
title: 'Story 3.1 – Fiktive testdata T1–T6'
type: 'feature'
created: '2026-12-12'
status: 'done'
review_loop_iteration: 0
baseline_commit: 'de9335851ade1cf01ae71330131c47b9e2a60c45'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-3-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Demomodus (Epic 3) og den formelle evalueringen (Epic 4) trenger seks faste, fiktive testkombinasjoner. Uten dem kan verken fasiten (4.2), demofilene (4.6) eller kontrollen av lengdegrensene mot ferdige testdata (U-8) lages.

Kartlagt i koden (baseline `de93358`):

| Del | Finnes | Mangler |
| --- | --- | --- |
| `data/testdata/` | Mappen med `.gitkeep`, og `data/** -text` i `.gitattributes` | `CV1.txt`–`CV5.txt`, `A1.txt`–`A6.txt` og `testkombinasjoner.json` |
| `data/fasit/`, `data/lagrede-svar/` | Tomme mapper | Ikke en del av 3.1 (4.2 og 4.6) |
| Utviklingseksempler | `tests/mockdata/fiktiv_cv.txt`, `fiktiv_annonse.txt` og `fiktiv_annonse_engelsk.txt` (økonomimedarbeider, «Kari Fiktiv Nordmann») | `data/utviklingseksempler/` kommer i 4.4 |
| Lengdekontroll | `app/core/inputkontroll.py`: `kontroller`, `CV_MIN = 300`, `ANNONSE_MIN = 200`, `MAKS = 15_000` | Datatest mot T1–T6 |
| Datatest | `tests/unit/test_prosjektstruktur.py` (mapper og `.gitattributes`) | `tests/unit/test_testdata.py` |

**Approach:** Bare data, en datatest og dokumentasjon. Claude lager utkast til de elleve tekstfilene og `testkombinasjoner.json` (KI-utkast etter PF-16), uten kall til KI-tjenesten. Syvert gjennomgår og godkjenner dem før story-en settes til `done`. Ingen kode i `app/` eller `web/` endres.

</frozen-after-approval>

## Boundaries & Constraints

**Always:**
- **Bare fiktive data (NFR-1):**
  - Alle personer, arbeidsgivere, skoler og opplysninger er oppdiktet.
  - Ingen kontaktopplysninger, adresser, fødselsdatoer eller personnummer.
  - Ingen ekte virksomheter eller merkenavn som arbeidsgiver.
  - Ingen innhold fra ekte CV-er, heller ikke gruppemedlemmenes.
- **Kombinasjonene følger briefen:**
  - T1 = CV1 + A1, god match.
  - T2 = CV2 + A2, delvis match.
  - T3 = CV3 + A3, svak match.
  - T4 = CV4 + A4, relevant erfaring formulert annerledes.
  - T5 = CV5 + A5, kort CV.
  - T6 = CV1 + A6, engelsk annonse, `sprakscenario: true`.
- **Statusene (FR-5):** testsettet har annonsekrav som gir alle tre statusene. *Mangler* skal bygge på en eksplisitt opplysning i CV-teksten, mens *ikke oppgitt* skyldes at opplysningen ikke står der.
- **Annonsene** har både skal-krav og ønskede kvalifikasjoner, slik at kravtypen også kan vurderes (SM-5).
- **Lengder:** alle filer består lengdekontrollen i AD-14 uten at grensene endres, heller ikke CV5 (FR-2, U-8).
- **Format (AD-16):** UTF-8 uten BOM, bare LF, og avslutning med ett linjeskift.
- **`testkombinasjoner.json`** er eneste kilde for `id`, `tittel`, `beskrivelse`, `sprakscenario`, `cv_fil` og `annonse_fil` (AD-17).
- **Atskilt fra utviklingseksemplene:** T1–T6 ligger bare i `data/testdata/` og deler ikke tekst eller navn med `tests/mockdata/` (PF-17).

**Ask First:**
- Endring av lengdegrensene. Brytes en grense, legges det fram for Syvert (U-8).
- Endringer i testdataene etter at Syvert har godkjent dem.
- Endringer i planleggingsdokumentene.

**Never:**
- Ekte KI-kall, også for å prøve testdataene.
- Fasit (4.2), lagrede svar (4.6), utviklingseksempler (4.4) og kode for demomodus (3.2–3.6).
- Nye avhengigheter.
- Bruk av T1–T6 i `tests/mockdata/` eller til å justere prompten.

## I/O & Edge-Case Matrix

| Situasjon | Forventet |
| --- | --- |
| Datatesten kjøres | Alle filer finnes, JSON-formen er riktig, alle filer er UTF-8 uten `\r`, og alle lengder er innenfor grensene |
| En fil i `data/` får `\r` | Datatesten feiler |
| CV5 er under 300 tegn etter trimming | Datatesten feiler. Grensen endres ikke. |
| Teksten i en T-fil finnes i `tests/mockdata/`, eller et personnavn går igjen | Datatesten feiler |
| En tittel eller beskrivelse står i `web/` | Datatesten feiler (AD-17) |
| E-postadresse, telefonnummer eller 11-sifret nummer i en T-fil | Datatesten feiler (NFR-1) |

## Code Map

- **`data/testdata/CV1.txt`–`CV5.txt`, `A1.txt`–`A6.txt`:** nye tekstfiler.
- **`data/testdata/testkombinasjoner.json`:** ny. En JSON-liste med T1–T6 i rekkefølge og nøyaktig de seks feltene.
- **`data/testdata/.gitkeep`:** fjernes når mappen har innhold.
- **`tests/unit/test_testdata.py`:** ny datatest.
  - Filene finnes, og det er ingen andre filer i mappen.
  - JSON-formen er riktig: nøklene, typene og id-ene `T1`–`T6`, `sprakscenario` er bare sann for T6, kombinasjonene er riktige, og filene som pekes til, finnes.
  - Alle filer i `data/` er UTF-8 (strengt) uten BOM og uten `\r`.
  - `kontroller(cv, annonse)` gir ingen feil for noen kombinasjon.
  - Ingen deling med `tests/mockdata/`.
  - Ingen titler eller beskrivelser i `web/`.
  - Ingen e-postadresser, telefonnumre eller 11-sifrede tall.
- **README:** hvor testdataene ligger, at de er fiktive, og at de er godkjent av Syvert.
- **Dokumentasjon:** spesifikasjonen, `sprint-status.yaml`, sesjonsloggen og `issues.md`.

## Tasks & Acceptance

**Execution:**
- [x] Utkast til CV1–CV5, A1–A6 og `testkombinasjoner.json`, etter de godkjente beslutningspunktene.
- [x] `tests/unit/test_testdata.py`, med mutasjonskontroll (`\r`, for kort CV5, feil kombinasjon, delt tekst med mockdata).
- [x] Lengdeoversikt (tegn etter trimming per fil) i arbeidsnotatene.
- [x] Syvert gjennomgår og godkjenner tekstene. Godkjenningen føres i spesifikasjonen og sesjonsloggen.
- [x] README og dokumentasjon.

**Acceptance Criteria:** Akseptansekriteriene i `epics.md` for Story 3.1 gjelder ordrett. AC 2 og AC 3 («etter Syverts vurdering») er bare oppfylt når Syvert eksplisitt har godkjent testdataene.

## Design Notes

**Planlagte variasjoner (KI-utkast, ikke fasit).** Tabellen viser hva tekstene er laget for å dekke, slik at Syvert kan vurdere AC 3. Fasiten lager Syvert selv i Story 4.2, uavhengig av denne tabellen og uten KI-svar (NFR-10).

| T | Stilling (fiktiv) | Situasjon | Planlagt innhold |
| --- | --- | --- | --- |
| T1 | IT-supportmedarbeider | God match | De fleste krav dekket med ordrette CV-passasjer. Ett ønsket krav ikke oppgitt. Ett krav der relevant erfaring står gjemt langt ned i CV-en (mulig forbedringsbehov). |
| T2 | Lagermedarbeider med truckførerbevis | Delvis match | Omtrent halvparten dekket. Resten ikke oppgitt (for eksempel truckførerbevis og skiftarbeid nevnes ikke). |
| T3 | Helsefagarbeider i hjemmetjenesten | Svak match | CV fra serveringsbransjen. Flere krav mangler eksplisitt («jeg har ikke fagbrev eller annen helsefaglig utdanning», «Jeg har ikke førerkort.»). Noen er ikke oppgitt, og ett eller to er dekket (norsk, og eventuelt turnus, se grensetilfellene under). |
| T4 | Prosjektkoordinator i en kommune | Relevant erfaring formulert annerledes | Annonsen sier «prosjektledelse», «budsjettansvar» og «dialog med interessenter». CV-en beskriver det samme med andre ord (frivillig organisasjon, arrangementer, økonomiansvar). |
| T5 | Kundeservicemedarbeider | Kort CV | CV på 459 tegn (380 uten merkelinjen). De fleste krav er ikke oppgitt. Noen få er dekket. |
| T6 | Service Desk Analyst (engelsk annonse) | Språkscenario | CV1 mot en engelsk annonse med lignende, men ikke identiske krav som A1. Resultatet skal være på norsk. |

**Planlagt dekning per annonsekrav (KI-utkast, ikke fasit).** Steg 3 la til denne oversikten for Syverts gjennomgang (beslutningspunkt 6). Den er Claudes intensjon med tekstene, ikke en kontrollert fasit. Fasiten i 4.2 lages uavhengig av den og skal ikke bygge på den. CV-ene og annonsene inneholder ingen statuser eller andre evalueringsledetråder. Titlene og beskrivelsene i `testkombinasjoner.json` beskriver derimot bevisst situasjonen fra briefen, med forventet matchgrad og statusord (for eksempel «God match» og «Flere krav mangler»). De er til visning i grensesnittet og skal aldri sendes til KI-modellen (R4, kontrollpunkt for Story 4.3).

**Merkelinjen inngår i modellens input.** Første linje i hver CV og annonse sier at innholdet er fiktivt. Den beholdes og sendes med til modellen når filene brukes i 3.2–3.6 og 4.3. Den sier ingenting om status eller matchgrad, men modellen kan nevne den i søknadsutkastet. Dette følges opp i 4.3.

| T | Skal-krav | Ønskede kvalifikasjoner |
| --- | --- | --- |
| T1 | Fagbrev eller IT-utdanning: dekket · minst ett års brukerstøtte: dekket · Windows og Microsoft 365: dekket · norsk: dekket | Active Directory eller Entra ID: dekket · ITIL: ikke oppgitt · skripting/PowerShell: dekket, men bare under «Annet» (mulig forbedringsbehov) |
| T2 | Lager eller praktisk arbeid: dekket · truckførerbevis T1 og T4: ikke oppgitt · skift, kveld og helg: ikke oppgitt · norsk eller engelsk: dekket | Håndterminal: dekket · førerkort B: ikke oppgitt · varemottak: dekket |
| T3 | Fagbrev som helsefagarbeider: **mangler** («jeg har ikke fagbrev …») · autorisasjon som helsefagarbeider: grensetilfelle (se under) · førerkort B: **mangler** («Jeg har ikke førerkort.») · norsk: dekket · turnus med helg: dekket (turnus med kvelds- og helgevakter) | Erfaring fra helse og omsorg: **mangler** («ikke arbeidet i helse- og omsorgssektoren») · legemiddelkurs: grensetilfelle · elektronisk pasientjournal: grensetilfelle |
| T4 | Samfunnsfag: dekket (bachelor i sosiologi) · prosjektledelse: dekket (kulturfestival fra idé til arrangement, arbeidsgruppe) · budsjettansvar: dekket (økonomiske rammer og regnskap til styret) · dialog med interessenter: dekket (kontakt med lag, næringsliv, skoler og kommunen) · skriftlig formidling: dekket (nyhetsbrev og årsmeldinger) | Eksterne tilskudd: dekket (søknader til stiftelser og fylkeskommunen) · medvirkning: dekket (åpne møter og spørreundersøkelse) · offentlig forvaltning: ikke oppgitt |
| T5 | Kundeservice: dekket (hjelper kunder i kassen) · norsk: dekket · datakunnskaper: ikke oppgitt · fullført videregående: dekket | Kundesenter eller telefonsalg: ikke oppgitt · engelsk: ikke oppgitt · strømmarkedet: ikke oppgitt |
| T6 | IT-fagbrev eller grad: dekket · minst to års IT-brukerstøtte: dekket (lærling med brukerhenvendelser 2022–2024 og konsulent 2024–i dag) · Windows og Microsoft 365: dekket · flytende engelsk: dekket | Active Directory eller Entra ID: dekket · ITIL Foundation: ikke oppgitt · macOS: ikke oppgitt · skandinavisk språk: dekket (norsk morsmål) |

**Til vurdering (skjønn):** I T4 er ordene «prosjekt», «budsjett» og «interessent» med vilje ikke brukt i CV-en. Disse kravene kan vurderes ulikt. De er bevisste grensetilfeller, og status avgjøres bare i den manuelle fasiten i Story 4.2:
- **T3, turnus (R2):** CV-en viser erfaring med turnus og helgevakter, men det bekrefter ikke nødvendigvis at personen kan arbeide hver tredje helg i en ny stilling.
- **T3, autorisasjon som helsefagarbeider (D4):** CV-en sier ikke noe om autorisasjon. Den sier at personen ikke har fagbrev eller annen helsefaglig utdanning, og autorisasjonen forutsetter fagbrevet. Kravet kan derfor vurderes både som *mangler* og *ikke oppgitt*.
- **T3, kurs i legemiddelhåndtering:** «ikke … annen helsefaglig utdanning» kan leses som at kurset mangler, eller som at det ikke er oppgitt.
- **T3, erfaring med elektronisk pasientjournal:** «ikke arbeidet i helse- og omsorgssektoren» kan leses som at erfaringen mangler, siden pasientjournal nesten bare brukes der, eller som at den ikke er oppgitt.
- **T5:** om kassearbeid er «erfaring med kundeservice».

I T6 dekker læretiden med brukerhenvendelser (2022–2024) og konsulentstillingen (2024–i dag) til sammen «minst to år», også om modellen regner med et tidligere år enn i dag.

## Beslutningspunkter

1. **Godkjenning av testdataene (AC 2–3, PF-16):**
   - **Anbefalt:** Claude lager utkastene i steg 3 uten KI-kall via API. Syvert leser alle tolv filene før steg 4. Story-en settes ikke til `done` før Syvert eksplisitt har godkjent dem, og godkjenningen føres i spesifikasjonen, sesjonsloggen og `issues.md`. Endringer etter godkjenning krever ny godkjenning. Låsing før formell evaluering skjer i Epic 4.
   - **Alternativ:** Syvert skriver tekstene selv.
2. **Merking av fiktive data:**
   - **Anbefalt:** første linje i hver fil sier at innholdet er fiktivt. Eksempel: «Fiktiv CV laget for testing. Personen, arbeidsgiverne og skolene finnes ikke.» A6 får tilsvarende på engelsk. Navn på virksomheter og skoler er tydelig oppdiktet, og det er ingen kontaktopplysninger. Dette er samme mønster som utviklingseksemplene.
   - **Alternativ:** ingen merkelinje, så teksten blir mer realistisk. Fiktiviteten dokumenteres da bare i README.
3. **Stillinger og innhold:**
   - **Anbefalt:** stillingene i tabellen over. Ingen av dem er økonomimedarbeider, som er utviklingseksemplets yrke.
   - **Alternativ:** andre yrker etter ditt ønske.
4. **Lengder:**
   - **Anbefalt:** CV1–CV4 på om lag 1 200–2 500 tegn, A1–A6 på om lag 900–2 000 tegn, og CV5 på om lag 330–420 tegn. Dermed er CV5 tydelig kort, men har margin over 300. Lengdene holder seg innenfor kostnadsanslaget (om lag 4 000 input-tokens per kall).
   - **Alternativ:** CV5 rett over 300 tegn for å prøve grensen.
5. **Atskillelse fra utviklingseksemplene (PF-17):**
   - **Anbefalt:** datatesten feiler hvis en ikke-tom linje på minst 30 tegn fra en T-fil finnes i `tests/mockdata/`, eller hvis personnavnet i en CV (linje 3) står der. T1–T6 brukes i 3.1 bare av datatesten.
   - **Alternativ:** bare dokumentert regel uten test.
6. **Tabellen over planlagte variasjoner:**
   - **Anbefalt:** tabellen står i spesifikasjonen, merket som KI-utkast og ikke fasit, slik at du kan vurdere AC 3. Den legges ikke i `data/fasit/`.
   - **Alternativ:** ingen tabell. Du vurderer tekstene direkte.

## Verification

**Commands:**
- `uv run --offline --locked --no-sync pytest` og `pytest --nf`: alt grønt uten nøkkel og nett.
- `ruff check`, `ruff format --check` og `git diff --check`.
- `git diff --quiet de93358 -- pyproject.toml uv.lock _bmad-output/planning-artifacts app web`.

**Manual checks:** Syvert leser og godkjenner alle tolv filene. Ingen ekte KI-kall.

## Arbeidsnotater (steg 3, 2026-12-12)

- **Beslutningspunkt 1–6** er godkjent og gjennomført som anbefalt, med Syverts presiseringer:
  - realistiske, men helt fiktive tekster
  - tydelige skal-krav og ønskede kvalifikasjoner
  - alle tre statusene på tvers av settet
  - tydelig skille mellom manglende opplysning og eksplisitt manglende kompetanse
  - naturlige omskrivninger i T4
  - CV5 over 300 tegn også uten merkelinjen
  - nøyaktig samme CV1 i T1 og T6
  - ingen evalueringsledetråder i data eller metadata
- **Filer:** `data/testdata/CV1.txt`–`CV5.txt`, `A1.txt`–`A6.txt` og `testkombinasjoner.json`. `data/testdata/.gitkeep` er fjernet.
- **Lengder (tegn etter trimming, AD-14):**

  | Fil | Tegn |
  | --- | --- |
  | CV1 | 1 476 (1 397 uten merkelinjen) |
  | CV2 | 1 208 (1 129) |
  | CV3 | 1 221 (1 142) |
  | CV4 | 1 221 (1 142) |
  | CV5 | 459 (380) |
  | A1 | 1 152 (1 080) |
  | A2 | 1 045 (973) |
  | A3 | 977 (905) |
  | A4 | 1 041 (969) |
  | A5 | 954 (882) |
  | A6 | 1 078 (999) |

  Ingen grense brytes, og grensene er ikke endret. Tallene er etter R1–R5 (2026-12-13). CV5 er 39 tegn over rammen i beslutningspunkt 4 (330–420) med merkelinjen, men innenfor uten den (380).
- **Justert underveis:**
  - CV2, CV3, A2 og A5 er utvidet med innhold som ikke berører annonsekravene, slik at lengdene ligger innenfor beslutningspunkt 4.
  - En linje om besøksvenn i CV3 ble byttet ut fordi den gjorde «erfaring fra helse og omsorg» uklar.
- **Datatest:** `tests/unit/test_testdata.py` (62 tester).
  - Filene og JSON-formen, med T6 = CV1 + A6.
  - Alle filer i `data/` er UTF-8 uten BOM og uten `\r`. Filene i `data/testdata/` slutter med ett linjeskift.
  - Lengdekontrollen per kombinasjon, og CV5 også uten merkelinjen.
  - Merkelinje, ingen e-postadresser, telefonnumre eller 11-sifrede numre, og unike personnavn.
  - Ingen titler eller beskrivelser i `web/`.
  - Ingen linjer på 30 tegn eller mer, og ingen personnavn, delt med `tests/mockdata/` eller `data/utviklingseksempler/`. Den siste kontrolleres automatisk når mappen kommer i 4.4.
- **Mutasjoner fanget:**
  - `\r` i A2: 2 røde.
  - CV5 under 300 uten merkelinjen: 1 rød.
  - T6 med CV2: 2 røde.
  - Delt linje med mockdata: 1 rød, etter at punkttegn fjernes før sammenligningen. Det første forsøket ble ikke fanget.
  - Delt personnavn: 1 rød.
- **Syverts gjennomgang (2026-12-13):** innhold, yrkesvalg og variasjoner er godkjent, med justeringene R1–R5:
  - **R1:** antall år er fjernet fra profiltekstene i CV1, CV2 og CV3, så de ikke strider mot arbeidsperiodene.
  - **R2:** turnuskravet i T3 beholdes som et bevisst grensetilfelle og er dokumentert over.
  - **R3:** CV5 sier nå «Fullført videregående skole».
  - **R4:** kontrollpunkt for Story 4.3 i `deferred-work.md` og `issues.md`.
  - **R5:** årstall og utdanningsbetegnelser er kontrollert. CV1 er flyttet til strukturen fra Kunnskapsløftet 2020: Vg1 informasjonsteknologi og medieproduksjon (2020), Vg2 informasjonsteknologi (2021) og fagbrev i IT-utviklerfaget (2023), med lærling 2021–2023, konsulent 2023–i dag, deltid 2018–2020 og frivillig fra 2022. Fagbrevet i IT-utviklerfaget finnes først fra 2020-reformen, så det tidligere oppsettet (Vg2 2019 og fagbrev 2021) var ikke realistisk. I CV3 er «Vg2 restaurant- og matfag» rettet til «Vg2 kokk- og servitørfag», som var Vg2-betegnelsen i 2018.
  - **Uendret faglig hensikt:** T1 og T6 er fortsatt god match med de samme planlagte statusene.
  - **Nye lengder med og uten merkelinjen:** CV1 1 476/1 397, CV2 1 208/1 129, CV3 1 221/1 142, CV5 459/380. De andre er uendret.
- **Godkjent av Syvert (2026-12-13):** de endelige testdataene T1–T6, inkludert CV1–CV5, A1–A6 og `testkombinasjoner.json`, etter R1–R5 (AC 2–3, PF-16). CV5 på 459 tegn med merkelinjen er akseptert, siden den er 380 tegn uten merkelinjen og oppfyller hensikten med en kort CV. Endringer i testdataene etter dette krever ny godkjenning.

## Arbeidsnotater (steg 4, 2026-12-13)

- **Gjennomgang:** tre uavhengige agenter som bare kunne lese (akseptansekriterier og dokumentasjon, innholdet i testdataene, datatesten). Ingen høye funn. Syvert godkjente rettelsene D1–D5, K1–K2, T1–T3 og de lave funnene med presiseringer.
- **Rettelser i testdataene (krever ny godkjenning av Syvert):**
  - **D1:** «Matkroken» (navnet på en kjent dagligvarekjede) er byttet til «Tindvik Nærmat» i CV2 og «Lunnvik Nærmat» i CV5.
  - **D2:** R5 var ett år feil. LK20 ble innført ett trinn i året fra høsten 2020, så første fagbrev i IT-utviklerfaget kom tidligst i 2024. CV1 har nå Vg1 informasjonsteknologi og medieproduksjon 2021, Vg2 informasjonsteknologi 2022, lærling 2022–2024, fagbrev 2024, konsulent 2024–i dag, deltid 2019–2021 og frivillig fra 2023.
  - **D3:** CV1 har fått ett punkt om brukerstøtte under læretiden: «Tok imot brukerhenvendelser fra kundenes ansatte og løste enkle feil på telefon og via fjernstyring.» Formuleringen er valgt slik at den ikke ligner setningen om henvendelser i `tests/mockdata/fiktiv_cv.txt`.
  - **D4:** det sammensatte skal-kravet i A3 er delt i «Fagbrev som helsefagarbeider» og «Autorisasjon som helsefagarbeider». Status avgjøres i fasiten.
  - **D5:** «Vg2 salg, service og reiseliv, 2020» kunne ikke bekreftes sikkert som betegnelse (programmet het slik først etter 2020-reformen). Det er erstattet med den mer generelle «Vg2, utdanningsprogram for service og samferdsel, … 2020», som var utdanningsprogrammet før 2020.
- **Lengder etter D1–D5 (tegn etter trimming, med/uten merkelinjen):** CV1 1 579/1 500, CV2 1 221/1 142, CV5 456/377, A3 978/906. De andre er uendret (CV3 1 221/1 142, CV4 1 221/1 142, A1 1 152/1 080, A2 1 045/973, A4 1 041/969, A5 954/882, A6 1 078/999). Ingen grense brytes. CV5 er 36 tegn over rammen 330–420 med merkelinjen, men innenfor uten.
- **K1:** påstanden om at metadataene ikke har evalueringsledetråder er rettet. Titlene og beskrivelsene beskriver forventet matchgrad og skal aldri til modellen. Merkelinjen er dokumentert som en del av modellens input.
- **K2:** README, `deferred-work.md` og sesjonsloggen viser at testdataene er godkjent av Syvert.
- **Datatesten (T1–T3 og de lave funnene):**
  - **T1:** atskillelsen normaliserer tekst (små bokstaver, uten tegnsetting og ekstra mellomrom), deler i setninger og sjekker begge veier for setninger på minst 30 tegn. Én vanlig frase er tillatt eksplisitt: «gode norskkunnskaper muntlig og skriftlig». Kontrollen reduserer risikoen for overlapp, men beviser ikke at datasettene er uavhengige, siden omskrevne setninger ikke fanges.
  - **T2:** mangler `data/utviklingseksempler/`, hoppes testen synlig over (`skip`). Utviklingseksemplene leses som `.txt` og `.md`, `.json` leses som strengverdier (så `\u`-escaper sammenlignes riktig), og andre filtyper gir rød test i stedet for å dekodes.
  - **T3:** navnet skal stå på linje 3 mellom to tomme linjer og ha formen 2–4 ord med stor forbokstav. Både fullt navn og etternavn sjekkes med ordgrenser.
  - **Lave funn:** telefonnumre med mellomrom eller bindestrek i alle grupperinger og med +47 eller 0047; e-post skrevet som «(at)»; duplikatnøkler i JSON; filer i undermapper av `data/testdata/`; lokale filer som `.DS_Store`, `*.swp` og `*~` ignoreres; usynlige tegn (tabulator, NBSP, U+200B, U+2028, U+2029, U+0085, BOM); alle filtyper i `web/`, med normalisert sammenligning; lengdetesten parametriseres over konstanten, så en ødelagt JSON-fil ikke stopper innsamlingen.
  - Linjeskift-testen gjelder bare `data/testdata/` (arbeidsnotatene for steg 3 sa feilaktig «alle filer i `data/`»).
- **Utsatt:** en test for at `app/` ikke leser `data/fasit/` eller `data/utviklingseksempler/` (AD-17, PF-17) er ført i `deferred-work.md` for Story 3.2 og 4.2, for ikke å utvide omfanget av 3.1.
- **Godkjent av Syvert (2026-12-13):** de endrede testdataene CV1, CV2, CV5 og A3 etter D1–D5, sammen med resten av T1–T6 (AC 2–3, PF-16). Story-en er satt til `done`.
