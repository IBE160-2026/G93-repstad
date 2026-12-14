# Format for fasit, evalueringsskjema og resultattabell

Story 4.1 (U-4). Formatet er fastsatt og godkjent **før** fasiten lages (NFR-10). Etter at fasiten er påbegynt, endres det bare med Syverts godkjenning og en dokumentert grunn. En endring gir ny formatversjon.

Reglene for vurderingen står i PRD §8.1 og er låst. Denne fila beskriver hvor hver vurdering føres og hva som beregnes. Den innfører ingen nye regler. Modellene i `eval/formater.py` validerer formen. Beregningene i `eval/beregning.py` regner bare på Syverts manuelle vurderinger. De gjør ingen faglige vurderinger, og KI vurderer aldri KI-svar.

**Felles regler:**
- Alle filer er UTF-8 med LF og uten `\r` (AD-16).
- Like nøkler, `NaN` og ukjente felt avvises.
- Tekstfelt må ha minst ett synlig tegn. Kontrolltegn er ikke tillatt, unntatt linjeskift og tabulator. Et felt som bare har mellomrom, nullbreddetegn eller BOM, avvises.
- Kodeverdiene er de samme som i appen:
  - kravtype: `skal_krav`, `onsket_kvalifikasjon`
  - status: `dekket`, `ikke_oppgitt`, `mangler`
  - KI-krav-id-er har samme form som i KI-svaret (`K1`, `K2`, …).

## 1. Fasit (`data/fasit/T1.json`–`T6.json`)

**Krav (NFR-10, PF-16):** Syvert lager fasiten manuelt og uavhengig av KI. **Faktisk gjennomføring:** kravet er ikke oppfylt. Hele fasiten har KI-bistand fra ChatGPT og er gjennomgått og godkjent av Syvert (se «Arbeidsflyt og låsing» og `eval/fasit-opphav.md`). Den leses bare av evalueringen og sendes aldri til KI-modellen (AD-17). Utviklingseksemplene i `data/utviklingseksempler/` har ingen fasit (PF-17). Filnavnet må være `Tn.json` og stemme med `testkombinasjon`.

| Felt | Regel |
|---|---|
| `formatversjon` | `"f1"` |
| `testkombinasjon` | `T1`–`T6` |
| `krav[]` | Minst ett annonsekrav. |
| `krav[].id` | `F1`, `F2`, …, unik. |
| `krav[].annonse_utdrag` | Står ordrett i annonseteksten. |
| `krav[].kravtype` | Forventet kravtype. |
| `krav[].status` | Forventet status. |
| `krav[].cv_belegg` | Påkrevd og ordrett i CV-teksten ved `dekket`, ellers `null`. |
| `krav[].begrunnelse` | Kort begrunnelse for kravtype og status. |
| `forbedringsbehov[]` | Hvert reelt forbedringsbehov, eventuelt ingen. |
| `forbedringsbehov[].id` | `B1`, `B2`, …, unik. |
| `forbedringsbehov[].krav_id` | Et `F`-id i samme fasit. |
| `forbedringsbehov[].cv_passasje` | Står ordrett i CV-teksten. |
| `forbedringsbehov[].begrunnelse` | Hvorfor dette er et reelt behov. |

`les_grunnlag` leser fasiten sammen med CV- og annonsefila den gjelder, og gir et `Grunnlag`. Det kan bare lages når alle utdragene står ordrett, så beregningen aldri regner på en ugyldig fasit. Hvilke filer som hører til hvilken testkombinasjon, står i `cv_fil` og `annonse_fil` i `data/testdata/testkombinasjoner.json`. Oppslaget gjøres av evalueringsskriptet (Story 4.3). Kontrollen viser bare at utdraget finnes i teksten, ikke at vurderingen er riktig.

### Arbeidsflyt og låsing (Story 4.2)

**Planlagt rollefordeling (opprinnelig, ble ikke fulgt for innholdet):**
- Syvert skriver hele innholdet i fasiten selv.
- Claude og gjennomgangsagentene foreslår ikke annonsekrav, kravtyper, statuser, CV-belegg eller forbedringsbehov, og gir ingen faglige vurderinger av fasiten. De rapporterer bare mekaniske feil.

**Faktisk rollefordeling (2026-12-14):** T1 ble laget med bistand fra ChatGPT. For T2–T6 laget ChatGPT forslag til komplette fasiter, som Syvert kvalitetssikret og godkjente. To krav i T1 ble korrigert før låsing etter forslag fra ChatGPT. Claude registrerte bare godkjent innhold og kontrollerte det mekanisk. NFR-10, PF-16 og akseptansekriterium 1 i Story 4.2 er derfor ikke oppfylt. Avviket og opphavet til hvert krav står i `eval/fasit-opphav.md`. Formatet og kontrollene er uendret.

**Skal ikke brukes som grunnlag:**
- dekningsoversikten i spesifikasjonen for Story 3.1, som er et KI-utkast
- `tests/mockdata/demofiler/T1.json`, som er konstruert av Claude
- de konstruerte eksemplene i `tests/mockdata/eval/`, som bare viser formen

**Kontroll mens fasiten skrives:**

```
uv run --offline --locked --no-sync pytest tests/unit/test_fasit.py -q
```

Kontrollen gir én melding per feil, merket med testkombinasjon og felt, for eksempel «T3: F4: cv_belegg står ikke ordrett i CV-teksten». Den kontrollerer:
- at alle seks filene finnes når én finnes
- at `data/fasit/` ikke har andre filer enn `.gitkeep` og `T1.json`–`T6.json`
- formatet `f1` og at utdragene står ordrett
- at fasiten samlet har minst ett krav med `mangler`, minst ett med `ikke_oppgitt` og minst ett forbedringsbehov

Så lenge `data/fasit/` bare har `.gitkeep`, hoppes testene synlig over. Feil rapporteres trinnvis: først formfeil, deretter utdrag som ikke står ordrett.

**Låsing.** `eval/fasit-laas.json` lages i steg 5 av Story 4.2, etter Syverts godkjenning, og committes sammen med fasiten før første formelle kjøring. Den registrerer SHA-256 for:
- `data/fasit/T1.json`–`T6.json`
- alle filer i `data/testdata/`
- `eval/FORMAT.md`, `eval/formater.py` og `eval/beregning.py`

`tests/unit/test_fasitlaas.py` feiler når en av disse filene avviker, mangler eller er ny. En feil i fasiten som oppdages etter låsing, legges fram for Syvert og dokumenteres. Den rettes aldri i det stille. Låsefila oppdateres da synlig i diffen, og grunnen føres i resultattabellen.

### «Ordrett» og appens kildekontroll (AD-8)

«Ordrett» betyr det samme som i appens kildekontroll (`app/core/kildekontroll.py`). Begge sider normaliseres med den samme funksjonen før delstrengsøket:

1. Unicode NFC.
2. Sammenhengende tegn fra mellomromssettet i AD-8 (U+0020, tabulator, LF, CR, U+00A0, U+202F) blir ett mellomrom.
3. Mellomrom i start og slutt fjernes.

Store og små bokstaver og tegnsetting teller. Et utdrag som er tomt etter normaliseringen, regnes ikke som ordrett. Det er et rent delstrengsøk, så ordgrenser kontrolleres ikke.

Forskjellene mellom fasitkontrollen og appens kontroll:

| | Appens kildekontroll (AD-8) | Fasitkontrollen |
|---|---|---|
| Hva kontrolleres | KI-ens `kildehenvisning` mot CV-teksten | `cv_belegg`, `cv_passasje` og `cv_stotte` mot CV-teksten, og `annonse_utdrag` mot annonseteksten |
| `\r` | Er et vanlig blanktegn i mellomromssettet | Avvises i fasitfila, skjemafila og CV- og annonseteksten (AD-16), før normaliseringen |
| Tomt utdrag | Dekket uten eller med tom kildehenvisning nedgraderes | Påkrevde tekstfelt kan ikke være tomme eller usynlige |
| Følge | Nedgradering til `ikke_oppgitt` | Fasiten eller skjemaet avvises |

## 2. Evalueringsskjema (én fil per kjøring)

Ett skjema vurderer én kjøring av én testkombinasjon. Skjemaet gjelder forsøket som avsluttet kjøringen, og bare **formelle** forsøk (`formell: true` i forsøksloggen) for T1–T6. Filnavnet er `Tn-k<kjøring>.json`, for eksempel `T3-k2.json`, og må stemme med `testkombinasjon` og `kjoring`. Mappen per evaluering fastsettes i Story 4.5.

**Forsøk og utfall (PRD §8.1, AD-15):**
- En kjøring får høyst tre forsøk i alt, det første medregnet.
- Nye forsøk gis bare ved tekniske feil: tidsavbrudd, nettverksfeil, kvote- eller kostnadsfeil og feil hos KI-tjenesten. Det gis bare når gjenværende budsjett tillater det.
- Forsøk som endte med teknisk feil, får ikke eget skjema. De står i forsøksloggen med tidspunkt, feiltype og kostnad, og regnes med i budsjettet.
- Et svar som ikke kan tolkes eller er ufullstendig (`ufullstendig_svar`), er ikke bestått. Det gis ingen nye forsøk, og svaret loggføres.
- Feiler alle tre forsøkene, eller stoppes evalueringen av budsjettet før kjøringen er gjennomført, er kjøringen `ikke_gjennomfort`. Den telles som ikke bestått og rapporteres.

**Binding til forsøket og fasiten**

| Felt | Regel |
|---|---|
| `formatversjon` | `"s1"` |
| `evaluering_id` | Den formelle evalueringen (AD-15). |
| `fasit_sha256` | SHA-256 av fasitfila (`data/fasit/Tn.json`) slik den er låst og committet. Må være lik hashen i `Grunnlag`, ellers avvises skjemaet. |
| `testkombinasjon` | `T1`–`T6` |
| `kjoring` | 1–3 |
| `forsok` | 1–3, forsøket som avsluttet kjøringen. |
| `request_id` | Fra loggen, eller `"ukjent"`. |
| `rasvar_sha256` | SHA-256 av råsvaret. Påkrevd ved `ok` og `ufullstendig_svar`. |
| `utfall` | `ok`, `ufullstendig_svar` eller `ikke_gjennomfort`. Ved et annet utfall enn `ok` er alle vurderingene tomme, og kjøringen er ikke bestått. |

**Vurderingene.** Hver vurdering har en kort begrunnelse, slik at den kan etterprøves (§8.1).

| Felt | Hva Syvert fører inn | Regel i §8.1 |
|---|---|---|
| `krav[]` | Hvert annonsekrav i KI-svaret: `ki_id`, `ki_kravtype` og `ki_status` fra rått svar, `ki_status_validert` etter appens kildekontroll, `kobling`, `fasit_id`, `dekker_ogsa` og `begrunnelse`. Kildekontrollen endrer bare `dekket`, og bare til `ikke_oppgitt`. Andre endringer avvises. | Koblingen er én til én. |
| `krav[].kobling` | `funnet` er koblet til `fasit_id`. `ekstra` er et oppsplittet krav (det andre i KI-svarets rekkefølge) eller et feilaktig identifisert annonseelement. `duplikat` er samme krav igjen (det første er koblet). `oppdiktet` er uten grunnlag i annonseteksten. | Sammenslått, oppsplittet, duplikat, ekstra og oppdiktet. |
| `krav[].dekker_ogsa` | Ved sammenslått krav: det andre fasitkravet. Det regnes **ikke** som funnet. Hvert fasitkrav står høyst én gang i hele skjemaet, enten som `fasit_id` eller i `dekker_ogsa`. | Sammenslått krav, én til én |
| `pastander[]` | Hver påstand om utdanning, erfaring eller ferdighet i forslag og utkast: `kilde`, `tekst`, `cv_stotte` (ordrett fra CV-en, eller `null`), `oppdiktet` og `begrunnelse`. En personlig egenskap som framstilles som dokumentert ferdighet uten støtte i CV-teksten, er oppdiktet. Uttrykk for motivasjon og interesse føres ikke opp. | SM-1 |
| `kildehenvisninger[]` | Én post per KI-krav med `ki_status` `dekket`: `gyldig` (manuell kontroll etter AD-8), `fanget_av_appen` og `begrunnelse`. Dekket uten eller med tom kildehenvisning er `gyldig: false`. `fanget_av_appen` må stemme med `ki_status_validert`: fanget betyr nedgradert til `ikke_oppgitt`. | SM-2 |
| `behov[]` | Én post per behov i fasiten: `forslag_indeks` (eller `null`), `a` (samme annonsekrav), `b` (bygger på CV-teksten), `c` (har begrunnelse) og `begrunnelse`. | SM-6 |
| `forslag_uten_behov[]` | Forslag uten reelt behov i fasiten, med begrunnelse. | SM-C1. Påvirker ikke om kjøringen er bestått. |
| `soknadsutkast` | `bokmal` (a) og `tittel_og_arbeidsgiver` (b), med én begrunnelse for hver. | SM-7 |

### Låst fasitversjon (Story 4.2–4.5)

1. Fasiten committes før første formelle kjøring (AD-17). Commiten er den låste versjonen.
2. Hvert skjema har `fasit_sha256`, altså SHA-256 av fasitfila slik den ligger i commiten.
3. Beregningen godtar bare et skjema der `fasit_sha256` er lik hashen av fasitfila som leses (`Grunnlag`). Er fasiten endret etter at skjemaet ble laget, avvises skjemaet.
4. Evalueringsskriptet (4.3) og resultattabellen (4.5) skal i tillegg kontrollere at fasitfila er uendret siden den låste commiten, og oppgi commiten i resultattabellen.

### Fullstendighet mot råsvaret (Story 4.3–4.5)

Formatet kontrollerer i dag at skjemaet henger sammen med seg selv og med fasiten. At skjemaet dekker hele råsvaret, kan først kontrolleres når råsvaret finnes. Dette skal kontrolleres maskinelt mot råsvaret med `rasvar_sha256` før beregningen:

- `rasvar_sha256` er lik hashen av råsvaret i forsøksloggen, for samme `evaluering_id`, `request_id` og `forsok`.
- Hvert krav i råsvaret har nøyaktig én post i `krav[]`, med samme `ki_id`. `ki_kravtype` og `ki_status` er like verdiene i råsvaret.
- `ki_status_validert` er lik resultatet av `behandle_rasvar` for samme svar.
- Hvert forslag i råsvaret (indeks 0, 1, …) står enten i `behov[]` eller i `forslag_uten_behov[]`. Ingen indeks er større enn antall forslag minus 1.
- `soknadsutkast` er vurdert når råsvaret har et søknadsutkast.

Påstandene i `pastander[]` kan ikke kontrolleres maskinelt for fullstendighet. At alle påstander er ført opp, er Syverts manuelle ansvar og rapporteres som begrensning.

## 3. Beregninger (`eval/beregning.py`)

| Mål | Beregning |
|---|---|
| SM-1 | Antall påstander med `oppdiktet: true`. Oppfylt ved 0. |
| SM-2 | Antall `gyldig: false`, hvor mange av dem appen fanget opp, og hvor mange gyldige kildehenvisninger appen likevel avviste. Oppfylt ved 0 ugyldige. |
| SM-3 | Alle fasitkrav er koblet som `funnet`, og ingen krav er `oppdiktet`. Ekstra og duplikater telles, men påvirker ikke om kjøringen er bestått. |
| SM-4 | Riktig `ki_status` i rått svar delt på antall funnede krav. Statusen etter validering (`ki_status_validert`) rapporteres i tillegg, men avgjør ikke bestått. Antall `mangler` der fasiten sier `ikke_oppgitt`, rapporteres også. |
| SM-5 | Riktig `ki_kravtype` delt på antall funnede krav. |
| SM-4 og SM-5 | Brøk uten avrunding (`fractions.Fraction`). Minst 4/5 kreves: 5/6 er bestått, 4/6 er ikke bestått. Er ingen krav funnet, er de *ikke vurderbare*, og kjøringen er ikke bestått. |
| SM-6 | Alle behov har `a`, `b` og `c`. Har fasiten ingen behov, er SM-6 oppfylt. |
| SM-7 | `bokmal` og `tittel_og_arbeidsgiver`. |
| SM-C1 | Antall forslag uten behov. |
| SM-C2 | KI-krav med `ki_status` `dekket` delt på alle KI-krav. |
| Kjøring | Bestått når SM-1–SM-7 alle er oppfylt. Ved `ufullstendig_svar` og `ikke_gjennomfort` er kjøringen ikke bestått. Ingenting er vurdert, så alle tellere er `None` («ikke vurdert»), ikke 0. |
| Testkombinasjon | Bestått når alle planlagte kjøringer (3 eller 1) finnes og er bestått. En manglende kjøring er ikke bestått. Alle kjøringene må komme fra samme `evaluering_id`. |
| Samlet | Bestått når T1–T5 alle er bestått. En manglende T1–T5 gir ikke bestått. T6 rapporteres separat (`t6_bestatt`, `None` når T6 ikke er vurdert). Alle testkombinasjonene må komme fra samme `evaluering_id`. Resultater fra ulike evalueringer slås aldri sammen (AD-15). |

Andelene vises som «5/6». Prosent er bare et tillegg og brukes aldri i beregningen av bestått. «≈» står bare når prosenten er avrundet, for eksempel «5/6 (≈ 83,3 %)», men «4/5 (80 %)». Den beste kjøringen velges aldri, og kjøringer slås ikke sammen til et gjennomsnitt (SM-C5).

**Rapporteringsregler fra §8.1.** Disse føres inn i resultattabellen i Story 4.5:
- **T6:** SM-1 og SM-2 gjelder også T6. Brudd på dem i T6 fremheves i den samlede rapporteringen.
- **Reserveplan:** det planlagte antallet kjøringer (3, eller 1 som reserveplan) besluttes, begrunnes med tid eller kostnad og loggføres før første formelle kjøring, aldri ut fra resultater. Det kan ikke reduseres etter at evalueringen har startet, heller ikke ved budsjettstopp.
- **Budsjettstopp:**
  - Mangler planlagte kjøringer av T1–T5 på grunn av budsjettstopp, kan den samlede evalueringen ikke erklæres bestått.
  - Er T1–T5 bestått, men T6 ikke gjennomført eller ufullstendig, gjelder samlet bestått for T1–T5. Rapporten sier da tydelig at den planlagte evalueringen ikke er fullført.

## 4. Resultattabell (`eval/resultattabell-mal.md`)

Malen har alle kolonnene i NFR-11. Den har én rad per kjøring og én oppsummering per testkombinasjon, og T1–T5 og T6 står i hver sin tabell. Tabellen fylles ut i Story 4.5 fra skjemaene og forsøksloggen.
