# Opphav for fasiten T1–T6

Story 4.2, NFR-10 og PF-16. Fila beskriver hvem som har bidratt til hvert annonsekrav og forbedringsbehov i `data/fasit/`. Kravene i NFR-10 og PF-16 er uendret. Hvis et innhold avviker fra dem, står avviket her og rapporteres i resultattabellen.

**Opprinnelig krav (uendret):** NFR-10, PF-16 og akseptansekriterium 1 i Story 4.2 krever at fasiten lages manuelt av Syvert og uavhengig av KI. **Faktisk gjennomføring:** kravene er ikke oppfylt. Hele fasiten T1–T6 har KI-bistand fra ChatGPT, selv om Syvert har gjennomgått og godkjent alt innhold (se «Samlet omfang» nederst).

**Planlagt fremgangsmåte for T1 (valgt 2026-12-14, alternativ A). Ble ikke fulgt fullt ut, se tabellen:**
- Planen var at Syvert skulle gjøre alle faglige vurderinger selv: hvilke linjer som er annonsekrav, kravtype, status, CV-belegg, forbedringsbehov og begrunnelse.
- Claude (Claude Code) viser CV-en og annonsen med linjenumre og henter teksten fra linjene Syvert oppgir, etter faste regler (hel linje uten punkttegnet `- `, eller den delen Syvert angir). Claude skriver JSON og kjører de mekaniske kontrollene.
- Claude foreslår ikke krav, kravtyper, statuser, utdrag, forbedringsbehov eller begrunnelser.

**Endret fremgangsmåte for T2–T6 (besluttet av Syvert 2026-12-14, etter at T1 er godkjent):**
- ChatGPT (OpenAI) lager forslag til komplette fasiter for T2–T6.
- Syvert gjennomgår, kvalitetssikrer, endrer ved behov og godkjenner hver fasit.
- Claude registrerer bare det godkjente innholdet uendret og kjører de mekaniske kontrollene. Claude foreslår fortsatt ikke noe faglig innhold.
- **Begrunnelse:** tidsbegrensning før innleveringsfristen 15. desember.
- **Avvik:** dette er et klart avvik fra NFR-10 («lages og kontrolleres manuelt»), PF-16 («Syvert lager fasiten manuelt og uavhengig av KI-svar») og akseptansekriterium 1 i Story 4.2. Kravene er uendret. Avviket er dokumentert her og i `deferred-work.md`, og rapporteres under «Kjente begrensninger».
- **Fortsatt oppfylt:** ingen KI-svar fra appen på T1–T6 er laget eller sett, så fasiten bygger ikke på appens egne svar. Formatet, testdataene, suksesskriteriene og terskelen er uendret, og fasiten låses før første formelle kjøring.

**Opphav per krav.** «Syvert» betyr at Syvert har vurdert alt selv uten KI-hjelp til innholdet.

| T | Id | Innhold og vurdering | KI-bistand til innholdet | Avvik fra NFR-10 og PF-16 |
|---|---|---|---|---|
| T1 | F1 | Syvert har godkjent | **ChatGPT (OpenAI)** har bistått med valg av kilde (annonselinje og CV-linje) og med formuleringen | **Ja.** Kravet er KI-assistert, ikke laget helt manuelt. |
| T1 | F2 | Syvert har valgt linjer, kravtype og status | **ChatGPT (OpenAI)** har formulert begrunnelsen | **Ja, delvis.** Begrunnelsen er KI-formulert. |
| T1 | F3 | Syvert har valgt linjer, kravtype og status | **ChatGPT (OpenAI)** har formulert begrunnelsen | **Ja, delvis.** Begrunnelsen er KI-formulert. |
| T1 | F4 | Syvert har valgt linjer, kravtype og status | **ChatGPT (OpenAI)** har gitt faglig forklaring og formulert begrunnelsen | **Ja.** KI har bidratt med faglig forklaring, ikke bare formulering. |
| T1 | F5 | Syvert har valgt annonselinje, kravtype og status | **ChatGPT (OpenAI)** har valgt CV-linjen og formulert begrunnelsen | **Ja.** KI har valgt CV-belegget. |
| T1 | F6 | Syvert har valgt annonselinje og kravtype, og godkjent korrigeringen | **ChatGPT (OpenAI)** valgte først CV-linjen og formulerte begrunnelsen. Korrigert før låsing etter forslag fra ChatGPT: status `ikke_oppgitt`, `cv_belegg` null og ny begrunnelse | **Ja.** Vurderingen er KI-assistert. |
| T1 | F7 | Syvert har valgt linjer, kravtype og status | **ChatGPT (OpenAI)** har formulert begrunnelsen | **Ja, delvis.** Begrunnelsen er KI-formulert. |
| T1 | F8 | Syvert har valgt linjer, kravtype og status | **ChatGPT (OpenAI)** har formulert begrunnelsen | **Ja, delvis.** Begrunnelsen er KI-formulert. |
| T1 | F9 | Syvert har valgt linjer, kravtype og status | **ChatGPT (OpenAI)** har formulert begrunnelsen | **Ja, delvis.** Begrunnelsen er KI-formulert. |
| T1 | F10 | Syvert har valgt annonselinjen og godkjent korrigeringen | **ChatGPT (OpenAI)** valgte først CV-linjen og formulerte begrunnelsen. Korrigert før låsing etter forslag fra ChatGPT: kravtype `onsket_kvalifikasjon`, status `ikke_oppgitt`, `cv_belegg` null og ny begrunnelse | **Ja.** Vurderingen er KI-assistert. |
| T1 | F11 | Syvert har valgt annonselinje og godkjent resten | **ChatGPT (OpenAI)** har valgt CV-belegget (CV1 linje 14–15), gjort vurderingen og formulert begrunnelsen | **Ja.** Vurderingen er KI-assistert. |
| T1 | B1 | Syvert har godkjent | **ChatGPT (OpenAI)** har identifisert og formulert forbedringsbehovet (krav F11, CV1 linje 6) | **Ja.** Forbedringsbehovet er KI-identifisert. |

## Konsekvenser av avviket for T1

**Omfang.** Alle elleve krav (F1–F11) og det ene forbedringsbehovet (B1) i T1 har bidrag fra ChatGPT. Bidragene er av tre typer:

| Type KI-bidrag | Gjelder | Hva det påvirker |
|---|---|---|
| Bare formulering av begrunnelsen | F2, F3, F7, F8, F9 | Ordlyden i begrunnelsen. Syvert har valgt linjer, kravtype og status. |
| Valg av kilde eller CV-belegg | F1, F5, F11 | Hvilken CV-tekst som regnes som belegg for `dekket`. |
| Faglig vurdering eller forklaring | F1, F4, F6, F10, F11, B1 | Selve vurderingen av status, eller om et forbedringsbehov finnes. |

**Konsekvenser for den formelle evalueringen:**
- T1 er ikke laget «manuelt og uavhengig av KI» slik NFR-10, PF-16 og akseptansekriterium 1 i Story 4.2 krever. Kravene er uendret. Avviket gjelder hele T1.
- Resultatene for T1 måles mot en målestokk som delvis er laget med KI. Samsvar med fasiten er derfor svakere bevis for at appen vurderer riktig enn ved en uavhengig, manuell fasit. Det gjelder særlig CV-belegg og status (SM-4 og SM-5) og forbedringsbehovet B1 (SM-6), der ChatGPT har valgt belegg eller gjort vurderinger.
- **Metodisk usikkerhet:** fasiten og appen er begge påvirket av språkmodeller (ChatGPT og Claude). De kan tolke annonser og CV-er på lignende måter og gjøre de samme feilene. At modellene kommer fra ulike modellfamilier, dokumenterer ikke at denne risikoen er lavere. Omfanget av slike felles feil er ikke kjent og er ikke målt.
- Syvert har sett og godkjent alt innhold, men har kvalitetssikret forslag og ikke gjort selvstendige vurderinger på forhånd. Det kan gi forankring i KI-forslagene.
- Avviket rapporteres under «Kjente begrensninger» i resultattabellen og i README, sammen med resultatet for T1, og drøftes i refleksjonsrapporten. T2–T6 får egne rader her, med det opphavet de faktisk har.

## T2

| T | Id | Innhold og vurdering | KI-bistand til innholdet | Avvik fra NFR-10 og PF-16 |
|---|---|---|---|---|
| T2 | F1–F11, B1–B3 | Syvert har gjennomgått, kvalitetssikret og godkjent alt | **ChatGPT (OpenAI)** har laget hele fasitforslaget: annonsekrav, linjevalg, kravtyper, statuser, CV-belegg, forbedringsbehov og begrunnelser | **Ja, fullt ut.** Hele T2 er KI-utarbeidet og manuelt godkjent, ikke laget manuelt. |

Konsekvensene er de samme som for T1, men sterkere. Både valget av hvilke annonselinjer som er krav (SM-3) og alle vurderingene av status og belegg (SM-4 og SM-5) og av forbedringsbehov (SM-6) kommer fra ChatGPT. Syvert har kontrollert dem i etterkant. Claude har bare hentet teksten fra de oppgitte linjene og kontrollert dem mekanisk.

## T3

| T | Id | Innhold og vurdering | KI-bistand til innholdet | Avvik fra NFR-10 og PF-16 |
|---|---|---|---|---|
| T3 | F1–F12, B1–B2 | Syvert har gjennomgått, kvalitetssikret og godkjent alt | **ChatGPT (OpenAI)** har laget hele fasitforslaget: annonsekrav, linjevalg, kravtyper, statuser, CV-belegg, forbedringsbehov og begrunnelser | **Ja, fullt ut.** Hele T3 er KI-utarbeidet og manuelt godkjent, ikke laget manuelt. |

Konsekvensene er de samme som for T2. T3 har grensetilfeller mellom `ikke_oppgitt` og `mangler` (autorisasjon, turnus og omsorgserfaring), og det er der KI-tolkningen påvirker fasiten mest. Det er en metodisk usikkerhet om felles tolkningsfeil hos ChatGPT og appen vil bli oppdaget i evalueringen.

## T4

| T | Id | Innhold og vurdering | KI-bistand til innholdet | Avvik fra NFR-10 og PF-16 |
|---|---|---|---|---|
| T4 | F1–F12, B1–B4 | Syvert har gjennomgått, kvalitetssikret og godkjent alt | **ChatGPT (OpenAI)** har laget hele fasitforslaget: annonsekrav, linjevalg, kravtyper, statuser, CV-belegg, forbedringsbehov og begrunnelser | **Ja, fullt ut.** Hele T4 er KI-utarbeidet og manuelt godkjent, ikke laget manuelt. |

Konsekvensene er de samme som for T2 og T3. T4 er laget for å teste skjult relevans. Flere krav er satt til `dekket` ut fra en tolkning av erfaring som ikke er beskrevet med annonsens ord, blant annet F6 og F7. Den tolkningen har ChatGPT gjort, og det er den appen måles mot (SM-4 og SM-6).

## T5

| T | Id | Innhold og vurdering | KI-bistand til innholdet | Avvik fra NFR-10 og PF-16 |
|---|---|---|---|---|
| T5 | F1–F10, B1–B2 | Syvert har gjennomgått, kvalitetssikret og godkjent alt | **ChatGPT (OpenAI)** har laget hele fasitforslaget: annonsekrav, linjevalg, kravtyper, statuser, CV-belegg, forbedringsbehov og begrunnelser | **Ja, fullt ut.** Hele T5 er KI-utarbeidet og manuelt godkjent, ikke laget manuelt. |

Konsekvensene er de samme som for T2–T4. Om et krav er `dekket` eller `ikke_oppgitt` når CV-en er så kort, bygger på ChatGPTs tolkning. Det gjelder blant annet F4 og F6, og appen måles mot den tolkningen (SM-4).

## T6

| T | Id | Innhold og vurdering | KI-bistand til innholdet | Avvik fra NFR-10 og PF-16 |
|---|---|---|---|---|
| T6 | F1–F12, B1–B3 | Syvert har gjennomgått, kvalitetssikret og godkjent alt | **ChatGPT (OpenAI)** har laget hele fasitforslaget: annonsekrav, linjevalg, kravtyper, statuser, CV-belegg, forbedringsbehov og begrunnelser | **Ja, fullt ut.** Hele T6 er KI-utarbeidet og manuelt godkjent, ikke laget manuelt. |

Konsekvensene er de samme som for T2–T5. T6 er språkscenarioet, med en engelsk annonse og en norsk CV. ChatGPT har derfor også koblet engelske annonsekrav til norske CV-opplysninger, og appen måles mot den koblingen.

## Samlet omfang av KI-bistanden (T1–T6)

- **T1:** alle krav og behovet har KI-bidrag i varierende grad (se tabellen øverst).
- **T2–T6:** hele fasitforslaget er laget av ChatGPT og kvalitetssikret og godkjent av Syvert.
- **Ingen del av fasiten er laget helt manuelt og uavhengig av KI.** Avviket fra NFR-10, PF-16 og akseptansekriterium 1 i Story 4.2 gjelder hele fasiten. Kravene er uendret.
- **Metodiske usikkerheter:**
  - Det er en metodisk usikkerhet om felles tolkningsfeil hos ChatGPT og appen blir oppdaget i evalueringen. Syvert har kvalitetssikret forslag og ikke gjort uavhengige vurderinger på forhånd. Hvor stor denne usikkerheten er, er ikke undersøkt.
  - Det er ikke dokumentert om det at modellene kommer fra ulike modellfamilier, påvirker risikoen.
  - Forankring i KI-forslagene kan ha påvirket godkjenningen.

## Korrigeringer før låsing (2026-12-14)

Etter den mekaniske konsistenskontrollen av T1–T6 ble to krav i T1 korrigert. Korrigeringene er foreslått av ChatGPT og godkjent av Syvert før låsing og før noen formelle KI-kjøringer. Id-ene og annonseutdragene er de samme som før.

| Krav | Før | Etter | Begrunnelse (foreslått av ChatGPT, godkjent av Syvert) |
|---|---|---|---|
| T1 F10 | `skal_krav` / `dekket` / CV1 linje 21 | `onsket_kvalifikasjon` / `ikke_oppgitt` / null | Samme kravtype som de øvrige arbeidsoppgavene i T1–T6. Status harmonisert med T6 F1 |
| T1 F6 | `onsket_kvalifikasjon` / `dekket` / CV1 linje 23 | `onsket_kvalifikasjon` / `ikke_oppgitt` / null | Vurdert etter samme prinsipp som andre sammensatte krav der bare deler av kravet er dokumentert |

Alle andre krav, forbedringsbehov og CV-belegg i T1–T6 er uendret. Overlappende CV-belegg er beholdt med vilje, fordi samme erfaring kan dokumentere flere kvalifikasjoner. Nært beslektede krav kan påvirke én-til-én-koblingen hvis appen slår sammen krav (se «Kjente begrensninger» i `eval/resultattabell-mal.md`).
