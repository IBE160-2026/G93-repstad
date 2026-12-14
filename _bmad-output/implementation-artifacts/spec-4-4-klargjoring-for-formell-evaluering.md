---
title: 'Story 4.4: Klargjøring for formell evaluering med separate utviklingseksempler'
type: 'feature'
created: '2026-12-14'
status: done
review_loop_iteration: 0
baseline_commit: '316eb7d7f5cd407ab72d13f92fb76cdb7b8f59aa'
context:
  - '{project-root}/_bmad-output/planning-artifacts/epics.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-4-3-evalueringsskript-med-forsokslogg-og-budsjettkontroll.md'
  - '{project-root}/_bmad-output/implementation-artifacts/deferred-work.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Før den formelle evalueringen må prompt, grenser, kostnad, modell-ID og priser være prøvd og dokumentert. Det må skje uten at T1–T6 blir brukt på forhånd (PF-17), og uten at utviklingskall blandes med den formelle loggen eller omgår det kumulative budsjettet på 200 kr.

**Approach:**
- To fiktive utviklingseksempler (U1, U2). Claude skriver KI-utkast, og Syvert kontrollerer dem (NFR-1).
- Et lite utviklingsskript, `eval/kjor_utvikling.py`, med egen logg (`formell: false`). Det bruker samme port, samme budsjettmodul og samme lås mot samtidige kjøringer som det formelle skriptet.
- Modell-ID, tilgjengelighet og priser verifiseres mot Anthropics offisielle kilder.
- Kontrollerte ekte kall gjøres bare etter Syverts godkjenning.
- Beslutningene dokumenteres i `eval/evalueringsbeslutninger.md` før første formelle kjøring.
- Den konkrete utvidelsen av fasitlåsen legges fram etter utviklingskallene og gjøres bare med egen godkjenning.

## Boundaries & Constraints

**Always:**
- Utviklingskall bruker bare `data/utviklingseksempler/`, aldri T1–T6, `testkombinasjoner.json` eller fasiten. De logges i `eval/logg/utvikling.jsonl` med `formell: false` og loggtypene fra 4.3 (`startforbruk`, `forsok`, `stopp`; ingen `plan`). Loggen får bare nye linjer, og hele loggen kontrolleres for sammenheng.
- Budsjettet er kumulativt for hele prosjektet. En utviklingsøkt starter med `startforbruk` fra konsollen. Gjenværende = 200 kr − budsjettgrunnlaget − kostnadene i økten.
  - Budsjettgrunnlaget er det høyeste (aldri summen) av oppgitt forbruk og det loggene allerede viser. Kostnader som allerede ligger i konsollens tall, telles dermed ikke dobbelt, og kostnader som mangler i konsollen, går ikke tapt.
  - Det samme gulvet, med utviklingskostnadene, gjelder for det formelle skriptet.
- Høyst 8 forsøk i alt i utviklingsloggen. Planen er 2 vellykkede kall, ett per eksempel. Et nytt kall for et eksempel som allerede har et kall i loggen (vellykket eller ikke), og ethvert kall etter en stopp i en tidligere økt, krever `--nytt-kall "<begrunnelse>"`, som forutsetter at Syvert har godkjent det. Reglene for nye forsøk er de samme som i 4.3.
- Samme `fcntl`-lås på `eval/` som det formelle skriptet. Evalueringsskriptene krever foreløpig Unix (macOS eller Linux). Windows støttes ikke.
- Målingene (antall krav, lengste kravfelt, tokenbruk og kostnad mot anslaget) rapporteres som en **indikasjon**, ikke som en fullstendig validering av grensene.
- Hvert forsøk gir én `request_id` i loggen. Antall kall sammenlignes med konsollen. SDK-en har `max_retries=0`.

**Ask First:**
- Hvert sett med ekte kall (PF-7), kjøp av kreditt, kall utover de to planlagte, og endring av priser, prompt, grenser, modell eller innstillinger. En endret prompt eller et endret skjema gir ny versjon (AD-7).
- Den konkrete endringen av `eval/fasit-laas.json` og `REGLER`.

**Never:**
- Endre de 21 låste filene eller arkitekturens `.memlog.md`. Bruke T1–T6 til utvikling. Ekte kall i testene. Framstille to eksempler som full validering.

</frozen-after-approval>

## I/O & Edge-Case Matrix

| Scenario | Tilstand | Forventet |
|---|---|---|
| Første utviklingskall | Tom utviklingslogg, `--startforbruk` og `--eksempel U1` | `startforbruk` (D1) og `forsok`-poster med `formell: false` |
| Eksemplet har allerede et kall | U1 har et kall i loggen, vellykket eller ikke, eller en tidligere økt har stoppet | Avvist uten `--nytt-kall "<begrunnelse>"` |
| 8 forsøk er brukt | 8 forsøksnumre i loggen | Avvist før kall |
| Budsjettet rekker ikke | Gjenværende < verste tilfelle | `stopp` (`budsjett`), ingen kall |
| Formell evaluering etter utviklingskall | Utviklingsloggen har kostnader | Budsjettgrunnlaget er det høyeste av konsoll, formelt gulv og utviklingsgulv |
| Samtidige skript | Det ene holder låsen | Det andre avvises uten poster |
| `--rapport` | Loggen finnes | Målinger per vellykket forsøk. Ingen kall og ingen skriving |

## Code Map

- `data/utviklingseksempler/U1-CV.txt`, `U1-A.txt`, `U2-CV.txt`, `U2-A.txt` -- de fiktive utviklingseksemplene (U2 har engelsk annonse)
- `eval/forsokslogg.py` -- `formell: bool`. Loggen kontrollerer at alle poster har forventet `formell`. Evaluerings-ID er `E<n>` (formell) eller `D<n>` (utvikling). `plan` finnes bare i den formelle loggen
- `eval/kjor_evaluering.py` -- felles hjelpere (`_ett_forsok`, verste tilfelle, lås). Budsjettgulvet tar med utviklingsloggen
- `eval/kjor_utvikling.py` -- nytt: utviklingskall, `--rapport`, grenser og budsjett
- `eval/budsjett.py` -- priser med kilde og dato etter verifisering
- `eval/evalueringsbeslutninger.md` -- nytt: modell, versjoner, innstillinger, priser, budsjett, reserveplan, målinger og metodiske begrensninger
- `tests/unit/test_eval_utvikling.py` -- nytt: datatest av eksemplene og skriptet med falsk port
- `README.md`, `deferred-work.md` -- Unix-krav, kjørekommando og henvisning til beslutningsfila

## Tasks & Acceptance

**Execution:**
- [ ] U1 og U2 godkjent av Syvert, med datatest (fiktive, UTF-8 uten `\r`, innenfor lengdegrensene, ingen overlapp med T1–T6)
- [ ] Utvidelse av loggmodellen og `kjor_utvikling.py`, med tester (falsk port, egen logg, ingen dobbelttelling, grense på 8, ingen nytt kall uten begrunnelse, lås, rapport, ingen tilgang til T1–T6 eller fasiten)
- [ ] Verifisering av modell-ID, tilgjengelighet og priser mot offisielle kilder. Kilde og dato føres inn, og avvik legges fram
- [ ] Ekte utviklingskall etter egen godkjenning: Syvert oppgir forbruket fra konsollen, deretter U1 og U2, så måling og rapport
- [ ] `eval/evalueringsbeslutninger.md`, README og `deferred-work.md`
- [ ] Forslag til utvidelse av fasitlåsen legges fram (ikke utført uten godkjenning)

**Acceptance Criteria:**
- Gitt testsuiten, når den kjøres offline, så består alt uten ekte kall.
- Gitt utviklingskall, når de logges, så har de `formell: false`, ligger i en egen logg og regnes med i det kumulative budsjettet uten dobbelttelling.
- Gitt klargjøringen, når den er ferdig, så er modell, versjoner, innstillinger, priser (med kilde og dato), reserveplan og begrensninger dokumentert før første formelle kjøring.

## Verification

**Commands:**
- `uv run --offline --locked --no-sync pytest -q` -- alt består offline
- `uv run --offline --locked --no-sync ruff check . && uv run --offline --locked --no-sync ruff format --check .`
- `uv run --offline --locked --no-sync python eval/kjor_utvikling.py --rapport` -- etter utviklingskallene

## Arbeidsnotater (steg 2–3, 2026-12-14)

- **Godkjenning:** spesifikasjonen og utviklingseksemplene U1 og U2 ble godkjent av Syvert 2026-12-14 (NFR-1: KI-utkast fra Claude, gjennomgått og godkjent av Syvert). Justeringene:
  - U1: «seks års erfaring» ble endret til «siden 2019».
  - U2: «fire års erfaring» ble endret til «siden 2021».
  - Merkelinjene sier nå at navn, virksomheter og steder er konstruert for prosjektet.
  - Godkjenningen er ført i `eval/evalueringsbeslutninger.md`.
- **Verifisering 2026-12-14** mot Anthropics offisielle dokumentasjon (prisside, modelloversikt, sidene om tenkning og strukturert output):
  - `claude-haiku-5-5` er gjeldende ID og er tilgjengelig.
  - Prisen er USD 0,10/0,50 per million tokens for prompter opptil 100 000 tokens, og den stemmer med `budsjett.py`.
  - `thinking: disabled` godtas ved standardnivået for effort, `medium`.
  - Strukturert output støttes.
  - Tilgang for prosjektets konto verifiseres ved første utviklingskall.
- **Kode:**
  - `eval/kjor_utvikling.py` er ny.
  - `forsokslogg.py`: `formell` er nå `bool`, ID-ene er `E<n>` eller `D<n>`, og sammenhengskontrollen har en egen utviklingsmodus. `budsjettgulv` går nå per `startforbruk`.
  - `kjor_evaluering.py`: den felles låsen `eneste_kjoring`, utviklingsgulvet i grunnlaget og `les_tekst(…, mappe)`.
  - Utviklingskall er bare tillatt før første formelle evaluering.
- **Avvik fra arbeidsreglene:** en redigering av `eval/forsokslogg.py` ble gjort med et innebygd Python-skript via heredoc, i strid med Syverts regel om å ikke bruke heredoc med Python. Endringen er vist i diffen og dekket av testene. Videre redigeringer er gjort med Edit-verktøyet.
- **Tester:** `tests/unit/test_eval_utvikling.py` har 22 tester, og sammen med `test_eval_kjoring.py` er det 83.
- **Stopp kan ikke omgås (2026-12-14, etter Syverts betingelse):** har en tidligere utviklingsøkt en `stopp`-post (budsjett, nøkkelfeil eller intern feil), avvises neste økt uten `--nytt-kall "<begrunnelse>"`. Budsjettgulvet gjelder fortsatt. `request_id` er `"ukjent"` når porten feiler, og verdien konstrueres aldri. Det er lagt til 4 tester, og `test_eval_utvikling.py` har nå 26.
- **Utviklingskall (2026-12-14):**
  - Nøkkelen og modelltilgangen ble kontrollert uten kostnad (formatkontroll lokalt og modelloppslag). Syvert kontrollerte konsollen: saldo USD 5,00 og forbruk USD 0,00.
  - U1 (D1) og U2 (D2) ble kjørt av Syvert med `--startforbruk 0`. Begge ga `ok` på første forsøk.
  - Beregnet kostnad var 0,0115 kr per kall, til sammen 0,0229 kr, mot et forhåndsestimat på 0,055 kr per kall.
  - Det kumulative budsjettgrunnlaget fungerte: D2 brukte 0,0115 kr fra loggen.
  - Syvert godkjente begge resultatene og avsluttet utviklingskallene. Modell, prompt, grenser og innstillinger endres ikke.
  - Målingene og de faglige observasjonene står i `eval/evalueringsbeslutninger.md`. Konsollavstemmingen står åpen.
- **Steg 4 (2026-12-14):** én samlet gjennomgang, bare lesing. Ingen kritiske eller alvorlige funn. Syvert godkjente alle fem rettingene:
  - **M1:** test for et avbrutt forsøk. Det teller mot grensen på 8, og anslaget inngår i budsjettgrunnlaget.
  - **M2:** forhåndskontroll mot godkjent Git-commit før formell start og før hver gjenopptakelse, ført i `eval/evalueringsbeslutninger.md`.
  - **L1:** avslutningskode 1 ved enhver stopp (`avslutningskode`), med tester.
  - **L2 og L3:** ordlyden i dokumentasjonen er rettet.
  - **Den strengere regelen for nye utviklingskall** (etter ethvert kall og etter en stopp) er ført inn i avgrensningene og i tabellen over kanttilfeller over. Endringen i den frosne delen er godkjent av Syvert 2026-12-14.
- **Utvidelsen av fasitlåsen (2026-12-14, godkjent av Syvert):**
  - Fra 21 til 26 filer. De fem evalueringsskriptene er lagt til under `regler`, og `REGLER` er oppdatert i `eval/laaskontroll.py` og `tests/unit/test_fasitlaas.py`.
  - Kontrollert før utvidelsen: ingen evalueringsprosesser kjørte, og `eval/logg/forsok.jsonl` fantes ikke.
  - Kontrollert etter utvidelsen:
    - Datoen og de 21 hashene er uendret, og alle 26 stemmer med fila på disk.
    - Diffen mot `8d3c07f` viser bare de fem nye linjene. Linjen for `beregning.py` vises som endret bare fordi den har fått et komma etter seg. Hashen er uendret.
    - App, prompt, avhengigheter, fasit og testdata er uendret mot HEAD.
    - Utviklingsloggen er uendret (SHA-256 kontrollert), og den formelle loggen er ikke opprettet.
  - Tester: de målrettede testene ga 189 bestått. Hele suiten ga 1702 bestått og 1 hoppet over. Ruff og `git diff --check` er rene.
- **Konsollavstemmingen står åpen.**
