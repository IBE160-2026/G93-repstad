---
title: 'Story 4.2: Fasit T1–T6 (manuelt arbeid, Syvert)'
type: 'feature'
created: '2026-12-14'
status: done
review_loop_iteration: 0
baseline_commit: 'cbe4d2b5bcd3c58acccd4dce5fc83eb245b502c6'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-4-context.md'
  - '{project-root}/eval/FORMAT.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Evalueringen krever en fasit for T1–T6 som er laget manuelt og uavhengig av KI-svar (NFR-10, PF-16). Den skal være kontrollert mekanisk og låst før første formelle kjøring, slik at den verken kan tilpasses svarene eller endres i det stille.

**Approach:** Arbeidet deles i to. Claude lager testene og låsingen (steg 3a). Syvert skriver hele innholdet i `data/fasit/T1.json`–`T6.json` selv (steg 3b) og kontrollerer filene med pytest. Fasitfilene og hashene for fasiten, testdataene og reglene committes i steg 5 etter Syverts godkjenning.

## Boundaries & Constraints

**Always:**
- Alt innhold i fasiten skrives av Syvert. Claude og gjennomgangsagentene foreslår aldri annonsekrav, kravtyper, statuser, CV-belegg eller forbedringsbehov, og gir ingen faglige vurderinger av fasiten. De rapporterer bare mekaniske feil: form, ordrette utdrag, id-er og regelen om at både `mangler`, `ikke_oppgitt` og et forbedringsbehov må finnes.
- Fasiten følger formatet `f1` og leses med `les_grunnlag` fra Story 4.1. CV- og annonsefila hentes fra `testkombinasjoner.json`.
- Fasittestene hoppes over synlig så lenge `data/fasit/` bare har `.gitkeep`. Finnes én fasitfil, kreves alle seks.
- Låsefila registrerer SHA-256 over bytene i fasiten, testdataene og reglene. Et avvik gjør at testen feiler, og en retting må legges fram og dokumenteres.

**Ask First:**
- Endringer i `data/testdata/`, i formatet fra 4.1 (`eval/formater.py`, `eval/FORMAT.md`), i `eval/beregning.py`, i `pyproject.toml` eller i planleggingsdokumentene.
- Enhver endring i fasiten etter at den er låst.
- Å ta i bruk faglige innspill fra KI til fasiten, som i så fall er et avvik fra NFR-10.

**Never:**
- Ekte KI-kall, eller fasitfiler skrevet eller forhåndsutfylt av Claude.
- Å bruke som grunnlag for fasiten: dekningsoversikten i spesifikasjonen for Story 3.1, `tests/mockdata/demofiler/T1.json` eller de konstruerte eksemplene i `tests/mockdata/eval/`.
- Utviklingseksempler (Story 4.4), evalueringsskript (Story 4.3) eller beslutningen om reserveplan (Story 4.4).

## I/O & Edge-Case Matrix

| Scenario | Input | Forventet | Feilhåndtering |
|---|---|---|---|
| Ingen fasit ennå | `data/fasit/` har bare `.gitkeep` | Fasittestene og låsetesten hoppes over synlig, med grunnen oppgitt | – |
| Delvis fasit | Én til fem fasitfiler | Testen feiler og nevner filene som mangler | – |
| Gyldig fasit | T1–T6 består `les_grunnlag` | Testene består | – |
| Feil i en fil | Et utdrag som ikke står ordrett, et ukjent felt eller `\r` | Testen for den filen feiler | Meldingen nevner testkombinasjonen og feltet, for eksempel «T3: F4: cv_belegg …» |
| Feil filnavn eller fremmed fil | `T2.json` med `testkombinasjon` T1, eller `notat.txt` i `data/fasit/` | Testen feiler | Meldingen nevner fila |
| Krav til fasiten samlet | Ingen `mangler`, ingen `ikke_oppgitt` eller ingen forbedringsbehov i T1–T6 | Testen feiler | Meldingen sier hva som mangler |
| Låst og uendret | Hashene stemmer med låsefila | Testen består | – |
| Endret etter låsing | En fasitfil, en testdatafil, `FORMAT.md` eller `beregning.py` er endret | Låsetesten feiler | Meldingen nevner fila og at endringen må legges fram for Syvert og dokumenteres |
| Låsefila mangler, men fasiten finnes | Ingen `eval/fasit-laas.json` | Låsetesten hoppes over synlig fram til steg 5 | Grunnen står i skip-meldingen |

</frozen-after-approval>

## Code Map

- `eval/formater.py`: `les_grunnlag`, `Fasit` og `sha256` (Story 4.1). Uendret.
- `data/testdata/testkombinasjoner.json`: `id`, `cv_fil` og `annonse_fil` for T1–T6.
- `data/fasit/`: har bare `.gitkeep` i dag. Fasitfilene skrives av Syvert. `data/** -text`.
- `tests/evalmoduler.py`: laster `eval/`-modulene for testene.
- `tests/unit/test_testdata.py`: kontrollerer allerede UTF-8, `\r` og BOM i `data/`.
- `tests/unit/test_prosjektstruktur.py`: AD-17. `app/` og `web/` viser ikke til `fasit` eller `eval`.

## Tasks & Acceptance

**Execution:**
- [ ] `tests/unit/test_fasit.py` (steg 3a): skip når fasiten mangler; alle seks filer kreves når én finnes; én parametrisert test per T med `les_grunnlag` og tydelig melding; bare tillatte filer i `data/fasit/`; samlet krav om `mangler`, `ikke_oppgitt` og forbedringsbehov -- beslutningspunkt 3–4
- [ ] `tests/unit/test_fasitlaas.py` og formatet for `eval/fasit-laas.json` (steg 3a): `{fasit: {sti: sha256}, testdata: {...}, regler: {"eval/FORMAT.md": ..., "eval/beregning.py": ...}}`; testen skal feile ved avvik og hoppes over synlig når låsefila mangler -- beslutningspunkt 5 og 8
- [ ] `eval/FORMAT.md`, `README.md` og `deferred-work.md` (steg 3a): kommandoen for kontrollen, låseprosedyren, rollefordelingen og hva som ikke skal brukes som grunnlag. Bare tillegg i `FORMAT.md`, ingen endring av formatet -- beslutningspunkt 1, 2, 5 og 6
- [ ] `data/fasit/T1.json`–`T6.json` (steg 3b, **Syvert**): skrevet manuelt -- NFR-10. *Gjennomført med KI-bistand, så NFR-10 er ikke oppfylt. Se arbeidsnotatene for steg 3b.*
- [ ] `eval/fasit-laas.json` (steg 5, etter godkjenning): hashene lages fra filene og vises før commit -- beslutningspunkt 5 og 8

**Acceptance Criteria:**
- Gitt at fasiten mangler, når testsuiten kjøres, så er den grønn, og fasittestene står som hoppet over.
- Gitt Syverts fasit, når `pytest tests/unit/test_fasit.py` kjøres, så består den bare når alle seks filene er gyldige og kravene til fasiten samlet er oppfylt.
- Gitt den låste fasiten, når en låst fil endres, så feiler låsetesten.
- Gitt Story 4.2, når den er ferdig, så er hvert tegn i `data/fasit/T*.json` skrevet av Syvert, og ingen KI-kall er gjort.
  *Avvik (2026-12-14): kriteriet er ikke oppfylt for «skrevet av Syvert». Hele fasiten har KI-bistand fra ChatGPT, og det samme gjelder akseptansekriterium 1 i Story 4.2. Kriteriet er uendret. Appen har ikke gjort noen KI-kall. Se arbeidsnotatene.*

## Design Notes

- **Kontroll under arbeidet:** `uv run --offline --locked --no-sync pytest tests/unit/test_fasit.py -q`. Meldingene samler alle feil i en fil, ikke bare den første.
- **Låsefila** genereres i steg 5 med et lite hjelpeskript, som vises og godkjennes før det kjøres. Det skrives ikke av hånd.
- **Hvordan låsefila ser ut:**

  ```json
  {"laast": "2026-12-..", "fasit": {"data/fasit/T1.json": "<sha256>"},
   "testdata": {"data/testdata/A1.txt": "<sha256>"},
   "regler": {"eval/FORMAT.md": "<sha256>"}}
  ```

- **Retting etter låsing:** gjelder hele låsefila, også `regler`. Syvert godkjenner, låsefila oppdateres synlig i diffen, og grunnen dokumenteres i `deferred-work.md` og i resultattabellen.

## Verification

**Commands:**
- `uv run --offline --locked --no-sync pytest -q` (også med `--nf`): grønn både før og etter at fasiten finnes
- `ruff check .`, `ruff format --check .` og `git diff --check`: rene
- `git diff --quiet cbe4d2b -- pyproject.toml uv.lock app web data/testdata eval/formater.py eval/beregning.py _bmad-output/planning-artifacts`: uendret
- Mutasjoner (skriptet vises før det kjøres): skip også når fasitfiler finnes, delvis fasit godtatt, kravet om `mangler` eller `ikke_oppgitt` fjernet, fremmed fil godtatt, og låsetesten ignorerer en endret hash

## Arbeidsnotater (steg 3a, 2026-12-14)

- **Levert:**
  - `tests/unit/test_fasit.py` og `tests/unit/test_fasitlaas.py`, som hoppes over synlig til fasiten og låsefila finnes
  - `tests/unit/test_fasit_kontroll.py`: 36 tester av kontrollene med konstruerte filer i `tmp_path`
  - tillegg i `eval/FORMAT.md` (avsnittet «Arbeidsflyt og låsing»), `README.md` og `deferred-work.md`
- **Avvik fra Tasks:** `eval/formater.py` låses i tillegg til `FORMAT.md` og `beregning.py`, fordi formatvalideringen også er en del av reglene.
- **Mutasjoner (`mutasjoner-4-2.sh`, godkjent):** 13 av 15 ble fanget i første kjøring.
  - F1 overlevde fordi et `pytest.skip` inne i en kontroll som ble kalt direkte, ga «skipped» og ikke feil. Rettet med hjelperen `uten_hopp`.
  - L4 ble bare fanget indirekte, via hashsammenligningen. Rettet med egne tester av formkontrollen.
  - Det samme, uendrede skriptet ble kjørt på nytt: 15 av 15 fanget, og SHA-256 for de to filene er identisk før og etter.
- **Kontroller:** 1567 tester bestått og 15 hoppet over. Ruff er rent. `data/fasit/` har bare `.gitkeep`. Ingen KI-kall.
- **Neste:** steg 3b, der Syvert skriver `data/fasit/T1.json`–`T6.json`.

## Arbeidsnotater (steg 3b, 2026-12-14)

- **T1:** registrert ut fra linjenumre som Syvert oppga, og godkjent av Syvert: 11 krav (F1–F11) og 1 forbedringsbehov (B1). Den mekaniske kontrollen er grønn. Alle kravene har bidrag fra ChatGPT, se `eval/fasit-opphav.md`.
- **Avvik fra Intent («alt innhold i fasiten skrives av Syvert»):** for T2–T6 lager ChatGPT forslag til komplette fasiter, og Syvert kvalitetssikrer og godkjenner dem. Begrunnelsen er tid. Avviket fra NFR-10, PF-16 og akseptansekriterium 1 er dokumentert i `eval/fasit-opphav.md`, `eval/FORMAT.md`, README og `eval/resultattabell-mal.md`. Intent-delen og kravene er ikke endret.
- **Reserveplanen** (én formell kjøring per testkombinasjon) er besluttet og står i `deferred-work.md`. Den loggføres formelt i Story 4.3–4.4.
- Claude foreslår fortsatt ikke faglig innhold. Claude registrerer innholdet uendret og kontrollerer det mekanisk.

## Arbeidsnotater (konsistenskontroll og korrigeringer før låsing, 2026-12-14)

- **Faktisk gjennomføring sammenlignet med kravene:** NFR-10, PF-16 og akseptansekriterium 1 er ikke oppfylt. Hele fasiten T1–T6 har KI-bistand fra ChatGPT, selv om Syvert har gjennomgått og godkjent alt innhold. Intent-delen og de tidligere arbeidsnotatene er uendret.
- **Konsistenskontrollen** var mekanisk og omfattet:
  - T1 mot T6, sammenlignet etter linjeposisjon
  - identiske annonsekrav
  - gjenbrukte CV-belegg
  - kravtype sammenlignet med seksjonen i annonsen
  - utdaterte formuleringer i dokumentasjonen
- **Korrigeringer i T1:** etter forslag fra ChatGPT og godkjenning fra Syvert.
  - F10 er endret til `onsket_kvalifikasjon` / `ikke_oppgitt`.
  - F6 er endret til `ikke_oppgitt`.
  - Begge har `cv_belegg` null og ny begrunnelse.

  Dokumentert i `eval/fasit-opphav.md`.
- **Overlappende CV-belegg** er beholdt med vilje. Risikoen for at én-til-én-koblingen påvirkes, er beskrevet under «Kjente begrensninger» i `eval/resultattabell-mal.md`. Beregningsreglene er uendret.
- **Utdaterte formuleringer er rettet** i README, `eval/FORMAT.md`, `eval/resultattabell-mal.md`, `tests/unit/test_fasit.py`, docstringen i `eval/formater.py`, `eval/fasit-opphav.md` og `deferred-work.md`. Hvert sted skiller mellom det opprinnelige kravet og den faktiske gjennomføringen.

## Arbeidsnotater (steg 4 og 5, 2026-12-14)

- **Gjennomgang (steg 4):** tre agenter som bare leste, fant ingen kritiske feil. Syvert godkjente rettingene S1–S7 og D1–D11. Tre punkter er ført videre til Story 4.3–4.6 i `deferred-work.md` og `issues.md`:
  - Evalueringsskriptet skal avvise kjøringer med manglende eller ugyldig lås.
  - Utvidelser av regelfilene må godkjennes før første kjøring.
  - Variasjon rapporteres som «ikke vurderbar (én kjøring)».
- **Mutasjoner for S2–S7** (`mutasjoner-4-2-steg4.sh`, godkjent):
  - I første kjøring ble 10 av 11 fanget, og S4b (datoformen ukontrollert) overlevde. Den var ikke ekvivalent. Python 3.14 godtar `"20261214"` og ukeformen `"2026-W50-1"` i `date.fromisoformat`, så det er bare regexen som avviser dem, og datotesten manglet disse tilfellene.
  - Begge er lagt til i `test_formkontrollen_avviser_ugyldig_dato`. Etter det ga det samme, uendrede skriptet 11 av 11 fanget, med 0 overlevende, 0 tekniske feil og 0 uttrykk som ikke traff.
  - SHA-256 for testfilene og de 53 vernede filene var uendret.
- **S1 (steg 5):** manglende `eval/fasit-laas.json` gir nå feil og ikke en skip når fasiten finnes. Testen hopper bare over når verken fasit eller låsefil finnes. Dette erstatter raden «Låsefila mangler, men fasiten finnes» i I/O-matrisen etter steg 5.
- **Låsing:** `eval/fasit-laas.json` ble laget med hjelpeskriptet `lag_fasit_laas.py` (godkjent; eksklusiv opprettelse med `open("xb")`). Lås: 2026-12-14, 21 filer (6 fasit, 12 testdata, 3 regler). Etter låsingen gjennomføres og består alle fem låsetestene.
- **Mutasjoner for S1** (`mutasjoner-4-2-s1.sh`, godkjent, med samme sikkerhetsmekanismer som skriptet for steg 4):
  - I første kjøring ble 1 av 3 fanget. S1a og S1b overlevde fordi kontrolltesten kalte låsetestene direkte inne i `pytest.raises(pytest.fail.Exception)`, og en `pytest.skip` gjorde da selve kontrolltesten til «skipped». Det er samme svakhet som F1 i steg 3a.
  - Kontrolltesten gjør nå en skip om til feil og krever feilen «mangler, men fasiten finnes». Etter det ga det samme, uendrede skriptet 3 av 3 fanget.
  - SHA-256 var uendret for testfilene og de 54 vernede filene, også `eval/fasit-laas.json`.
