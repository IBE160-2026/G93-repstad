---
title: 'Story 4.6: Ekte lagrede svar til demomodus'
type: 'feature'
created: '2026-12-14'
status: done
review_loop_iteration: 0
baseline_commit: '55287f52ebd11ddac058f81a65cc7423c9e73b08'
context:
  - '{project-root}/_bmad-output/planning-artifacts/epics.md'
  - '{project-root}/app/core/integritet.py'
  - '{project-root}/app/demo/innlaster.py'
  - '{project-root}/eval/forsokslogg.py'
  - '{project-root}/eval/resultattabell-E1.md'
  - '{project-root}/eval/resultattabell-E1-tillegg.md'
---

## Intent

**Problem:** Demomodus (Epic 3) er ferdig bygget, men har bare konstruerte testfixtures. `data/lagrede-svar/` inneholder bare `.gitkeep`. FR-15 er derfor ikke oppfylt (AR-28). Demoen skal vise de **faktiske** svarene fra den formelle evalueringen E1, valgt etter en fast regel og ikke etter kvalitet.

**Approach:** Et nytt skript, `eval/lag_demofiler.py`, skriver `data/lagrede-svar/Tn.json` som `Demofil` (AD-20) direkte fra `eval/logg/forsok.jsonl`. Utvalget er det **første** forsøket med `utfall == "ok"` i den aktive formelle evalueringen, i loggrekkefølge. Skriptet leser aldri fasit, vurderingsskjemaer eller resultattabeller. Den eksisterende innlasteren (`vis_lagret`), integritetskontrollen og `behandle_rasvar` brukes uendret. Nye tester kontrollerer utvalgsregelen og sporer hver ekte demofil tilbake til loggposten.

## Boundaries & Constraints

**Always:**
- **Utvalgsregelen (AD-16 og epics 4.6)** gjelder per testkombinasjon:
  - Kandidatene er forsøkene i den **aktive** formelle evalueringen (`fl.aktiv_plan`). Den har `formell: true` og samme modell, promptversjon, skjemaversjon og innstillinger som koden (`prompts.MODELL`, `PROMPTVERSJON`, `SKJEMAVERSJON` og `INNSTILLINGER`).
  - Av disse velges den første `fase: "fullfort"`-posten med `utfall == "ok"`, i loggrekkefølge.
  - Utviklingsloggen (`formell: false`) og eldre evalueringer leses aldri som kandidater.
- **Ingen avhengighet av resultatene:** skriptet leser bare forsøksloggen og testdataene. Det leser ikke `data/fasit/`, `eval/vurderinger/`, `eval/resultattabell*` eller `eval/fasit-laas.json`.
- **Uendret råsvar:**
  - `rasvar_tekst` kopieres byte for byte fra loggposten.
  - `sha256_rasvar` beregnes med `app/core/integritet.sha256_tekst` og må være lik verdien i loggen.
  - `sha256_cv` og `sha256_annonse` hentes fra loggposten og kontrolleres mot filene i `data/testdata/`.
- **Feltene i `Demofil`:**
  - `evaluering_id`, `testkombinasjon`, `kjoring`, `forsok`, `tidspunkt` (fra den fullførte posten), `stop_reason`, `request_id`, `input_tokens`, `output_tokens`, `rasvar_tekst` og de tre hashene kommer fra loggposten.
  - `modell`, `sdk_versjon`, `promptversjon`, `skjemaversjon` og `innstillinger` kommer fra plan-posten.
- **Ingen manuell redigering:**
  - Fila skrives deterministisk: JSON i UTF-8, `ensure_ascii=False`, `indent=2` og ett linjeskift på slutten. `data/** -text` gjelder allerede.
  - Skrivingen er atomisk: midlertidig fil, deretter `os.replace`.
  - Finnes fila fra før, skrives den bare hvis innholdet er byte for byte likt. Ellers stopper skriptet.
- **`mangler.json`:** lages bare hvis minst én testkombinasjon mangler et `ok`-forsøk. Formatet er `[{testkombinasjon, evaluering_id, antall_forsok}]`, og da lages det ingen demofil for den testkombinasjonen. I E1 har alle seks `ok`, så det forventes ingen `mangler.json`.
- **Uendret skal være:** alle 28 låste filer, `eval/logg/*.jsonl`, `eval/vurderinger/`, `eval/resultattabell-E1*.md`, `app/` (unntatt det som står under), prompten, modellen og innstillingene.
- Ingen API-kall. Skriptet bruker ingen nettverk og importerer verken porten eller SDK-en.

**Ask First:**
- Om `eval/lag_demofiler.py` skal låses. Forslaget er nei, fordi låsen skal være uendret på 28 filer. Integriteten sikres i stedet av sporingstesten mot loggen.
- Endringer i `app/` eller `web/`. Forventet er ingen. Visningen har allerede «Lagret svar, ikke fasit.», kjøringsnummer, modell, promptversjon og dato.

**Never:**
- Velge et annet svar enn det første `ok`-svaret.
- Bruke fasiten som demosvar.
- Endre, forkorte eller «rette» KI-svaret.
- Lage nye svar.
- Endre konstruerte testfixtures, slik at de framstår som ekte.

## Plan (filer)

| Fil | Endring |
|---|---|
| `eval/lag_demofiler.py` (ny) | `velg(poster, kode) -> dict[id, Forsokpost \| None]` (ren funksjon), `demofil(post, plan) -> Demofil`, `lag(rot) -> (skrevet, mangler)` og `main()`. Bruker `fl.Forsokslogg(…).les()`, `fl.aktiv_plan` og `ke.eneste_kjoring` (den felles låsen). |
| `data/lagrede-svar/T1.json` … `T6.json` (nye, genererte) | Ekte demofiler fra E1. `.gitkeep` beholdes. |
| `tests/unit/test_eval_demofiler.py` (ny) | Tester av utvalgsregelen og skrivingen med konstruerte logger, pluss sporing av de ekte filene. |
| `tests/unit/test_innlaster.py` | Ingen kodeendring. `test_hver_testkombinasjon_har_demofil_eller_mangelpost` blir aktiv av seg selv og er obligatorisk. |
| `tests/api/test_demo_ekte.py` (ny) | `GET /api/demo` og `GET /api/demo/{id}` for T1–T6 med de ekte filene, uten nøkkel, uten port, `kilde: "lagret"`. |
| `tests/browser/test_demo_ekte.py` (ny) | T1–T6 med de ekte filene: kravanalyse, forslag og utkast vises. Utkastet kan redigeres og kopieres. Metadatalinjen viser «Lagret svar, ikke fasit.», kjøring 1, modell, `p2` og 2026-12-14. Ny analyse og nytt utkast er deaktivert. |
| `README.md` | Bare det som gjelder demo: statuslinjen og avsnittene «Demomodus» og «Lagrede svar». De ekte svarene fra E1, valgt etter fast regel. FR-15 er oppfylt for T1–T6. Demosvarene kan ha svakheter (vist i evalueringen). Lenker til **både** `eval/resultattabell-E1.md` og `eval/resultattabell-E1-tillegg.md`. U1/U2-observasjonene står kort. Resten av README hører til Epic 5. |
| `tests/mockdata/demofiler/README.md` | Den siste setningen blir faktisk: ekte demofiler ligger i `data/lagrede-svar/`, laget av `eval/lag_demofiler.py`. |
| `eval/evalueringsbeslutninger.md` | Datert linje om at demofilene er generert: kommando, utvalg (første `ok` = forsøk 1 for alle) og hashene til de seks filene. |

## Acceptance Criteria

1. **Gitt** E1 i `forsok.jsonl`, **når** `lag_demofiler.py` kjøres, **så** skrives `T1.json`–`T6.json` fra det første `ok`-forsøket. I E1 er det forsøk 1 i kjøring 1 for alle seks. Det lages ingen `mangler.json`.
2. **Gitt** en konstruert logg med en eldre evaluering, utviklingsposter, et forsøk med andre versjoner, en teknisk feil før `ok`, eller `ufullstendig_svar` før `ok`, **så** velges likevel det første gyldige `ok`-forsøket i den aktive evalueringen.
3. **Gitt** en testkombinasjon uten `ok`, **så** lages ingen demofil, og den skrives til `mangler.json` med `evaluering_id` og `antall_forsok`.
4. **Gitt** at en demofil finnes med et annet innhold, **så** stopper skriptet uten å skrive. Ved likt innhold er kjøringen idempotent.
5. **Gitt** de ekte demofilene:
   - **så** er hver fil identisk med den som lages fra loggposten (sporing): `request_id`, `tidspunkt`, `rasvar_tekst` og hashene stemmer med loggen.
   - **og** metadataene stemmer med koden og plan-posten.
   - **og** alle seks går gjennom `vis_lagret` og pipelinen.
   - **og** den obligatoriske testen for T1–T6 består.
6. **Gitt** demomodus uten `ANTHROPIC_API_KEY`, **så** viser T1–T6 analysen, forslagene og utkastet. Utkastet kan redigeres og kopieres, og metadatalinjen sier «Lagret svar, ikke fasit.». Ingen port eller SDK brukes (FR-15 og FR-16).
7. **Skriptet:**
   - Det refererer ikke til fasit, vurderinger eller resultattabeller. En statisk test kontrollerer dette.
   - Det importerer ikke porten, adapteren eller SDK-en.
8. **Uendret:** de 28 låste filene, loggene, vurderingene, resultattabellene, `app/`, prompten og innstillingene.
9. **README** viser til både `resultattabell-E1.md` og `resultattabell-E1-tillegg.md` og sier at demosvarene kan ha svakheter.

## Test Plan

- **Enhetstester** (`test_eval_demofiler.py`, konstruerte logger i `tmp_path`, falsk rot):
  - utvalget: første `ok`, rekkefølgen, eldre evaluering, `formell: false`, versjonsavvik, teknisk feil eller ufullstendig svar før `ok`, og alle uten `ok`, som gir `mangler.json`
  - feltkopiering og hashkontroll, også ved avvik mellom `sha256_rasvar` og teksten og ved endret CV
  - ingen overskriving ved ulikt innhold, idempotens og atomisk skriving
  - en statisk test av hva skriptet leser
- **Sporing** (ekte filer, bare lesing): `demofil(post, plan)` fra den ekte loggen er lik `data/lagrede-svar/Tn.json`, byte for byte. Alle seks består `vis_lagret`.
- **API** (`test_demo_ekte.py`): T1–T6 med den ekte datamappen og uten nøkkel. Listen har seks tilgjengelige, og ingen post i `mangler.json`.
- **Nettleser** (`test_demo_ekte.py`): parametrisert over T1–T6, med visning, redigering, kopiering, metadata og deaktiverte KI-handlinger.
- **Resten:** hele suiten, Ruff og `git diff --check`. Lås 28/0. Loggene har uendret SHA. En manuell røyktest: appen startes uten nøkkel og T1–T6 åpnes (`/api/demo/{id}`).

## Risks

- **Svakheter i demosvarene:** de ekte svarene har svakheter, for eksempel T3 P13, T6 P3 og manglende arbeidsoppgaver. Det er tilsiktet (SM-C5), men må stå tydelig i README.
- **Om skriptet skal låses:** uten lås beskyttes demofilene av sporingstesten mot den uendrede loggen. En endring i skriptet som gir andre filer, får testen til å feile.
- **Innstillingene i koden:** hvis `INNSTILLINGER` eller prompten endres senere, avviser `vis_lagret` filene på grunn av versjonskontrollen. Det er ønsket oppførsel.
- **Ingen ny funksjonalitet i `app/`** er forventet. Hvis visningen mangler noe, stopper jeg og spør.

## Arbeidsnotater

- **U1/U2-observasjonene (issues, 4.4):** de nevnes kort i README som en del av «kjente svakheter»: korte utkast, norsk utkast til engelsk annonse, forslag som forutsetter faktisk erfaring, og at ordrette sitater ikke beviser at noe er semantisk riktig. Det presiseres at U1 og U2 var utviklingstester og ikke er demosvarene.
- **Godkjenning 2026-12-14:** spesifikasjonen og de tre beslutningene er godkjent: skriptet låses ikke, README endres bare i delene om demo, og implementeringen skjer offline. Presiseringene fra Syvert er tatt inn: stopp ved integritetsfeil (aldri neste svar), alle filer kontrolleres før skriving, atomisk skriving per fil (ikke en samlet transaksjon), det dekodede råsvaret er identisk med loggen, det gjøres mutasjonstester, og T1–T6-testen hoppes ikke over.
- **Avvik fra planen og presiseringer i implementeringen:**
  - `eval/lag_demofiler.py` importerer ikke `kjor_evaluering`, fordi den laster adapteren og SDK-en. Innstillingene bygges fra `prompts` og en kopi av `FRIST_S` (60,0). En test kontrollerer at de er lik `kjor_evaluering.INNSTILLINGER`. Låsen (flock på `eval/`) er en liten kopi av den i evalueringsskriptet og utelukker samtidige kjøringer på samme måte.
  - Før noe skrives, kontrolleres hver planlagt demofil med appens egen `vis_lagret` i en midlertidig kopi av datamappen, slik at pipelinen og integritetskontrollen gjenbrukes uendret.
  - Testen i `tests/unit/test_innlaster.py` som ble hoppet over, er gjort ubetinget: grenen med `pytest.skip` er fjernet etter Syverts presisering. Spesifikasjonen sa at koden ellers ikke skulle endres.
  - To eksisterende tester forutsatte at repoet ikke hadde lagrede svar. De tester nå det samme med en egen datamappe: `tests/api/test_demo.py` bruker en tom datamappe, og `tests/browser/test_demomodus.py` bruker en datamappe der alle seks står i `mangler.json`, via en indirekte parameter. Docstrings som sa «FR-15 er ikke oppfylt før Epic 4», er oppdatert.
  - Nettlesertesten heter `tests/browser/test_vis_ekte_lagret.py` og ikke `test_demo_ekte.py`, fordi pytest krever unike filnavn på tvers av mappene.
  - Filrettighetene settes til 0644 (`mkstemp` gir ellers 0600).
- **Mutasjonstester:** 15 målrettede mutanter av `eval/lag_demofiler.py`. 14 ble fanget med en gang. Mutanten der kravet `fase == "fullfort"` var fjernet, overlevde, fordi `startet`-poster vanligvis har `utfall: "ukjent"`. Loggmodellen håndhever likevel ikke det. Den nye testen `test_bare_fullforte_poster_velges` (en `startet`-post med `utfall: "ok"`) fanger mutanten, og ved ny kontroll ble alle 15 fanget. Fire mutasjoner av de ekte demofilene ble også fanget: endret råsvar med ny hash, slettet T6, T4 i `mangler.json` og endret kjøring. Originalene ble lagt tilbake med kontrollert hash.
- **Gjennomgang (Syvert 2026-12-14):**
  - **Funn 1:** to utdaterte setninger i README er rettet. Analysekallet er kjørt med ekte nøkkel i U1, U2 og E1, mens nytt søknadsutkast og bruk fra nettleseren i vanlig modus ennå ikke er prøvd med ekte kall.
  - **Funn 2 og 3:** akseptert (kopiert `FRIST_S` og lås; `.DS_Store` regnes som konflikt).
  - **Funn 4:** dokumentert i README og `deferred-work.md` som en mindre teknisk begrensning.
  - **Funn 5:** dokumentert i README og `deferred-work.md` som en metodisk begrensning. Sporingen er ikke et kryptografisk bevis på opphav.
  - **Funn 6:** akseptert. Resultattabellen og tillegget er ikke endret.
- **FR-15** er oppfylt for T1–T6. Vurderingen av KI-kvalitetsmålene i E1 er uendret (alle seks «ikke bestått»).
