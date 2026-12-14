# Story 4.6: Ekte lagrede svar til demomodus

## 2026-12-14 kl. 22:11 — Syvert Moltu Repstad

### Oppgave
Demomodus skal vise de faktiske KI-svarene fra den formelle evalueringen E1 i stedet for konstruerte testfixtures. Svarene skal velges etter en fast regel, uavhengig av evalueringsresultatene, uten manuell redigering og med full sporbarhet til forsøksloggen. Ingen nye API-kall.

### Plan
- Spesifikasjon: [spec-4-6-ekte-lagrede-svar-til-demomodus.md](../../_bmad-output/implementation-artifacts/spec-4-6-ekte-lagrede-svar-til-demomodus.md). Syvert godkjente den med tre beslutninger: skriptet låses ikke, README endres bare i delene om demo, og alt gjøres offline. Presiseringene til implementeringen er også godkjent.
- **Nytt skript `eval/lag_demofiler.py`:**
  - Velger det første `ok`-forsøket i den aktive formelle evalueringen.
  - Stopper ved integritetsfeil, og hopper aldri videre til et senere svar.
  - Kontrollerer alle filene med appens `vis_lagret` i en midlertidig kopi og stopper ved konflikt før noe skrives.
  - Skriver hver fil atomisk.
- Enhetstester, API-tester og nettlesertester. Mutasjonstester. Én samlet gjennomgang med seks funn.

### Resultat
- **Nye filer:**
  - `eval/lag_demofiler.py`
  - `data/lagrede-svar/T1.json`–`T6.json`. Alle er fra E1, kjøring 1, forsøk 1. Det finnes ingen `mangler.json`.
  - `tests/unit/test_eval_demofiler.py` (49 tester), `tests/api/test_demo_ekte.py` (19) og `tests/browser/test_vis_ekte_lagret.py` (7)
- **Hashene for demofilene** (SHA-256) står med `request_id` i `eval/evalueringsbeslutninger.md`:

  | Fil | Hash (forkortet) |
  |---|---|
  | `T1.json` | `8d55c1df…` |
  | `T2.json` | `9ec588cc…` |
  | `T3.json` | `17e70f2c…` |
  | `T4.json` | `5bd7dbd8…` |
  | `T5.json` | `3d478a24…` |
  | `T6.json` | `4c286132…` |

- **FR-15 er oppfylt for T1–T6.** Vurderingen av KI-kvalitetsmålene er uendret: alle seks er «ikke bestått» i `eval/resultattabell-E1.md`.
- **Avvik fra spesifikasjonen og begrunnelser:**
  - **Kopi av innstillinger og lås:** skriptet importerer ikke `kjor_evaluering`, som drar inn adapteren og SDK-en. Derfor er `FRIST_S` og flock-låsen kopiert inn. En test holder innstillingene lik `kjor_evaluering.INNSTILLINGER`.
  - **T1–T6-testen:** grenen med `pytest.skip` i `test_innlaster.py` er fjernet etter Syverts presisering, selv om spesifikasjonen sa at koden ikke skulle endres.
  - **Egen datamappe:** to eksisterende tester forutsatte at repoet ikke hadde lagrede svar. `test_demo.py` bruker nå en tom datamappe. `test_demomodus.py` bruker en datamappe der alle seks står i `mangler.json`, via en indirekte parameter.
  - **Filnavn:** nettlesertesten fikk navnet `test_vis_ekte_lagret.py`, fordi pytest krever unike filnavn.
  - **Filrettigheter:** filene får rettighetene 0644.
- **Mutasjonstester:**
  - **Skriptet:** 15 målrettede mutanter. 14 ble fanget med en gang. Mutanten der kravet `fase == "fullfort"` var fjernet, overlevde. Den nye testen `test_bare_fullforte_poster_velges` fanger den, og ved ny kontroll ble alle 15 fanget.
  - **De ekte filene:** fire mutasjoner ble fanget. Originalene ble lagt tilbake med kontrollert hash.
- **Gjennomgangen:**
  - Funn 1: to utdaterte setninger i README er rettet. Analysekallet er kjørt med ekte nøkkel i U1, U2 og E1. Nytt søknadsutkast og bruk fra nettleseren er ikke prøvd med ekte kall.
  - Funn 2, 3 og 6 er akseptert.
  - Funn 4 (teknisk) og funn 5 (metodisk: ikke kryptografisk bevis på opphav) er dokumentert i README og `deferred-work.md`.
- **Status:** spesifikasjonen er satt til `done`, 4-6 og epic-4 er satt til `done` i `sprint-status.yaml`, og `deferred-work.md` har en egen seksjon for Story 4.6.
- **Sluttkontroll:**
  - 1817 tester består, og ingen hoppes over. Ruff, `git diff --check` og `git diff --cached --check` er rene.
  - Låsen har 28 filer og 0 avvik. `forsok.jsonl` og `utvikling.jsonl` har uendret SHA-256.
  - Vurderinger, resultattabeller, `app/`, `web/`, `pyproject.toml` og `uv.lock` er uendret mot HEAD.
  - `kontroller_vurderinger` gir OK. En ny kjøring av skriptet gir «Uendret» for alle seks.
  - Røyktest uten nøkkel: T1–T6 svarer 200 med kilde `lagret`.
- **Lukket i `issues.md`:** de tre punktene fra Story 3.4 om Epic 4, punktet om at 4.6 og README skal vise til begge resultatfilene, og punktet om U1/U2 for README-delen.
- Committes i en egen implementasjonscommit etter Syverts godkjenning.

### Åpne punkter
- Refleksjonsrapporten skal skille mellom FR-15 og KI-kvalitetsmålene, og ta med U1/U2-observasjonene og at sporingen mot loggen ikke er et kryptografisk bevis.
- Epic 5: nytt søknadsutkast og bruk fra nettleseren i vanlig modus er ikke prøvd med ekte API-kall (Story 5.4), og README er ikke gjennomgått helhetlig.
- Fortsatt åpne fra tidligere: P4 i 3.4, at fasiten er KI-assistert (refleksjonsrapporten), konsollavstemmingen og deaktiveringen av nøkkelen.
