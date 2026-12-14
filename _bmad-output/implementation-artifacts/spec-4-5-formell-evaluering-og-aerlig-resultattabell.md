---
title: 'Story 4.5: Formell evaluering og ærlig resultattabell'
type: 'feature'
created: '2026-12-14'
status: done
review_loop_iteration: 0
baseline_commit: 'cae98cb2f5c9cb3f7b5427a2fe002cd026d7a9ff'
context:
  - '{project-root}/_bmad-output/planning-artifacts/epics.md'
  - '{project-root}/eval/FORMAT.md'
  - '{project-root}/eval/resultattabell-mal.md'
  - '{project-root}/eval/evalueringsbeslutninger.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-4-4-klargjoring-for-formell-evaluering.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Den formelle evalueringen av T1–T6 skal kjøres én gang (reserveplan, «tid»), vurderes manuelt av Syvert etter §8.1 og rapporteres ærlig i en resultattabell. Det skal ikke være mulig å tilpasse reglene, verktøyene eller utvalget etter at svarene er kjent.

**Approach:** Alt verktøy lages og testes **offline med konstruerte data før** den formelle kjøringen. Det gjennomgås, låses (fra 26 til 28 filer) og committes som en ny godkjent baseline. Først etter det følger forhåndskontrollen, godkjenning og den formelle kjøringen. KI fyller bare ut mekaniske felt og presenterer grunnlaget, og alle faglige vurderinger gjør Syvert.

## Boundaries & Constraints

**Always:**
- **Rekkefølge:**
  1. Verktøy og tester (offline).
  2. Steg 4: gjennomgang av verktøyet.
  3. Låsen utvides fra 26 til 28 filer, og baselinen committes og pushes. Hver av delene krever godkjenning.
  4. Konsollavstemming for U1 og U2, og `startforbruk`.
  5. Forhåndskontrollen.
  6. Godkjenning av den formelle kjøringen.
  7. Syvert kjører `kjor_evaluering.py --ekte-kall --startforbruk <kr> --planlagte-kjoringer 1 --begrunnelse-kjoringer tid`.
  8. Vurderingsutkast og grunnlagsark.
  9. Syverts manuelle vurderinger.
  10. Kontroll av vurderingene.
  11. Resultattabellen.
  12. Steg 5.
- **Forhåndskontroll** (`eval/forhandskontroll.py`, bare lesing, uten nett). Den sammenligner med den **godkjente implementasjonscommiten** (baselinen), ikke med HEAD.
  - **Beskyttet omfang:** `app/`, `data/fasit/`, `data/testdata/`, `data/utviklingseksempler/`, `eval/*.py`, `eval/FORMAT.md`, `eval/fasit-laas.json`, `pyproject.toml` og `uv.lock`.
  - **Kontrollene:**
    - Ingen sporede eller usporede endringer i omfanget (`git status --porcelain --untracked-files=all`), og diffen mot baselinen er tom.
    - `HEAD` er lik `origin/main`, etter `git fetch` som Syvert gjør på forhånd.
    - Låsekontrollen er grønn.
    - **Installert `anthropic`-versjon** (`importlib.metadata`) er lik versjonen i `uv.lock`.
    - Formell logg: ikke startet ved ny start, eller samme plan ved gjenopptakelse.
  - **Utenfor omfanget:** dokumentasjon (`eval/*.md` utenom `FORMAT.md`, `.logs/`, `_bmad-output/`), `eval/logg/` og `eval/vurderinger/`. De gjennomgås og dokumenteres likevel. Resultatet føres som en ny, datert linje i `eval/evalueringsbeslutninger.md` med baseline-commit og HEAD.
  - Kontrollen gjentas ved hver gjenopptakelse.
- **Vurderingsutkast** (`eval/lag_vurderingsutkast.py`). For hver planlagte kjøring skriver det, uten å overskrive noe:
  - `eval/vurderinger/E1/Tn-k1.json`, med bare de mekaniske feltene fylt ut: `formatversjon`, `evaluering_id`, `fasit_sha256`, `testkombinasjon`, `kjoring`, `forsok` (det siste forsøket), `request_id`, `rasvar_sha256`, `utfall`, `ki_id`/`ki_kravtype`/`ki_status` fra råsvaret, `ki_status_validert` og `fanget_av_appen` fra `behandle_rasvar`, én kildehenvisningspost per `dekket`, og én behovspost per behov i fasiten med `behov_id`.
  - **Alle vurderingsfeltene er `null`:** `kobling`, `fasit_id`, `dekker_ogsa`, `gyldig`, `forslag_indeks`, `a`/`b`/`c`, `bokmal`, `tittel_og_arbeidsgiver` og alle `begrunnelse`. `pastander` og `forslag_uten_behov` er tomme lister.
  - `eval/vurderinger/E1/Tn-k1-grunnlag.md`: et oversiktlig ark med annonsen og CV-en (med linjenummer), den låste fasiten, råsvaret (krav, forslag med indeks, søknadsutkast) og en sjekkliste over feltene som skal fylles ut. Arket inneholder ingen forslag til vurderinger.
- **Kontroll av vurderingene** (`eval/kontroller_vurderinger.py`) gjøres før hver beregning. Avvik gir stopp og ingen tabell. Den kontrollerer:
  - Låsekontrollen.
  - At hver planlagte kjøring har nøyaktig ett skjema (`les_skjema`, `kontroller_skjema_mot_fasit`).
  - Bindingen til loggen: siste forsøk, `request_id`, `rasvar_sha256` og `utfall`. `ikke_gjennomfort` gjelder ved tre tekniske feil eller budsjettstopp.
  - Fullstendighet mot råsvaret etter FORMAT.md (D3): hvert krav nøyaktig én gang med samme ID, kravtype og status, `ki_status_validert` lik `behandle_rasvar`, hvert forslag nøyaktig ett sted, og at søknadsutkastet er vurdert.
  - At fasitfila stemmer med låsen. Låsen er laget i commit `8d3c07f`.
  - At ingen vurderingsfelt står igjen som `null`. Skjemamodellen avviser dem.
- **Resultattabell** (`eval/lag_resultattabell.py` lager `eval/resultattabell-E1.md`). Den kjører kontrollen først, regner bare med `beregning.py` og følger malen og rapporteringsreglene i FORMAT.md §3 og §4:
  - Alle kolonnene i NFR-11 per kjøring.
  - T1–T5 og T6 hver for seg, og brudd på SM-1 eller SM-2 i T6 fremheves.
  - Variasjon: «ikke vurderbar (én kjøring)».
  - Tekniske feil, forsøk og kostnad per kjøring fra loggen (D4).
  - «Planlagt evaluering ikke fullført» og `ikke_gjennomfort` (D5).
  - Låst fasit: commit `8d3c07f` og SHA-256 per fil.
  - SM-C1 og SM-C2 som motmål.
  - Samlet kostnad for hele prosjektet fra begge loggene mot 200 kr (SM-10). Konsolltallet oppgis som argument og vises ved siden av.
  - Kjente begrensninger fra malen, pluss: merkelinjen i testdataene sendes til modellen, U1 og U2 var utviklingstester, og fasitlåsen er en integritetskontroll.
  - Fila lages på nytt fra kildene ved hver kjøring og redigeres ikke for hånd.
- **Låsen utvides fra 26 til 28 filer:** `eval/kontroller_vurderinger.py` og `eval/lag_resultattabell.py` legges under `regler`, med samme skript og framgangsmåte som i 4.4 (atomisk, de 26 hashene og datoen uendret, ingen formell logg). `lag_vurderingsutkast.py` og `forhandskontroll.py` låses ikke. Feil i utkastet fanges av kontrollen, og forhåndskontrollen er dekket av baselinediffen.
- **Tester** med konstruerte data og falsk port, uten ekte kall. De dekker kontrollen (hvert avvik gir stopp), resultattabellen (bestått og ikke bestått, `ikke_gjennomfort`, `ufullstendig_svar`, T6-brudd, budsjettstopp, kostnad), utkastet (mekaniske felt riktige, vurderingsfelt `null`, ingen overskriving) og forhåndskontrollen (rent, endret, usporet fil, SDK-avvik).

**Ask First:**
- Låsendringen og hver commit eller push.
- Den formelle kjøringen.
- Enhver ny formell evaluering (E2). Den er bare aktuell ved teknisk stopp, og begrunnelsen føres i `evalueringsbeslutninger.md`, ikke i `.memlog.md`.

**Never:**
- KI foreslår eller fyller ut faglige vurderinger, klassifiseringer, poeng eller begrunnelser.
- Endre beregningsreglene, fasiten, testdataene, appen, prompten, kvalitetsgrensene eller de 26 låste filene.
- Tilpasse vurderingsreglene eller verktøyet etter at formelle svar er kjent.
- Velge ut svar, gjøre nye kjøringer på grunn av svake faglige resultater, eller ta gjennomsnitt.
- Ekte kall i testene.

</frozen-after-approval>

## I/O & Edge-Case Matrix

| Scenario | Tilstand | Forventet |
|---|---|---|
| Forhåndskontroll, rent | Omfanget er lik baselinen, HEAD er lik origin, SDK stemmer | `OK` og kode 0 |
| Forhåndskontroll, avvik | Endret eller usporet fil i omfanget, HEAD ulik origin, SDK ulik `uv.lock` | Hvert avvik listes, kode 1 |
| Utkast | Kjøring med `ok` | Mekaniske felt riktige, vurderingsfelt `null`. Fila overskrives aldri |
| Utkast | `ikke_gjennomfort` eller `ufullstendig_svar` | Tomme vurderingslister, som skjemaet krever |
| Kontroll | `null` igjen, manglende krav eller forslag, feil hash eller forsøk | Stopp med liste over avvik, ingen tabell |
| Tabell | Alle bestått, eller én ikke bestått | Riktig per kjøring, per testkombinasjon og samlet. T6 separat |
| Tabell | Budsjettstopp eller manglende T1–T5 | Ikke bestått, «planlagt evaluering ikke fullført» |
| Tabell | Brudd på SM-1 eller SM-2 i T6 | Fremhevet i den samlede rapporteringen |

## Code Map

- `eval/forhandskontroll.py` -- ny: forhåndskontroll mot baselinen, bare lesing
- `eval/lag_vurderingsutkast.py` -- ny: mekaniske felt og grunnlagsark
- `eval/kontroller_vurderinger.py` -- ny, låses: binding og fullstendighet (D3)
- `eval/lag_resultattabell.py` -- ny, låses: tabellen fra skjemaene, loggene og `beregning.py`
- Gjenbrukes: `eval/formater.py` (`les_skjema`, `les_grunnlag`, `kontroller_skjema_mot_fasit`), `eval/beregning.py`, `eval/forsokslogg.py` (`siste_per_forsok`, `registrerte_kostnader`, `aktiv_plan`), `app/core/pipeline.py` (`behandle_rasvar`, som i `kjor_evaluering._ett_forsok`) og `eval/laaskontroll.py`
- `eval/laaskontroll.py` og `tests/unit/test_fasitlaas.py` -- `REGLER` med 28 filer (låsendringen)
- `tests/unit/test_eval_vurdering.py` -- ny
- `eval/evalueringsbeslutninger.md` -- revidert forhåndskontroll, baselinen og resultatet av kontrollen

## Tasks & Acceptance

**Execution:**
- [ ] De fire skriptene og testene, offline
- [ ] Steg 4: gjennomgang av verktøyet, og godkjente rettinger
- [ ] Låsen utvides fra 26 til 28 filer, og baselinen committes og pushes (godkjenning)
- [ ] Konsollavstemming, forhåndskontroll og godkjenning, og så den formelle kjøringen (Syvert)
- [ ] Utkast og grunnlagsark, deretter Syverts vurderinger, kontrollen og resultattabellen
- [ ] Steg 5

**Acceptance Criteria:**
- Gitt den låste planen, når evalueringen kjøres, så har alle T1–T6 en kjøring med `formell: true`, og alle forsøk står i loggen.
- Gitt Syverts skjemaer, når kontrollen kjøres, så avvises ethvert skjema som ikke er bundet til loggen og fasiten eller ikke er fullstendig mot råsvaret.
- Gitt godkjente skjemaer, når tabellen lages, så følger den malen og NFR-11, rapporterer T6 separat, all kostnad mot 200 kr og alle begrensningene, og velger ingenting ut.
- Gitt testsuiten, når den kjøres offline, så består alt uten ekte kall.

## Verification

**Commands:**
- `uv run --offline --locked --no-sync pytest -q` -- alt består offline
- `uv run --offline --locked --no-sync ruff check . && uv run --offline --locked --no-sync ruff format --check .`
- `uv run --offline --locked --no-sync python eval/forhandskontroll.py --baseline <commit>` -- før formell start og ved gjenopptakelse

## Arbeidsnotater (2026-12-14)

- **Spesifikasjonen** ble godkjent av Syvert 2026-12-14.
- **Verktøyet** er implementert offline: `forhandskontroll.py`, `lag_vurderingsutkast.py`, `kontroller_vurderinger.py` og `lag_resultattabell.py`, med 33 tester i `tests/unit/test_eval_vurdering.py`.
- **Steg 4:** ingen kritiske eller alvorlige funn. L1 (råteksten vises ved `ufullstendig_svar`) og L2 (negativ test for SDK-versjonen i planen) er rettet etter godkjenning. L3 (`dekker_ogsa: null` i utkastet) er beholdt med vilje.
- **Låsen** er utvidet fra 26 til 28 filer etter godkjenning: `REGLER` er utvidet i `eval/laaskontroll.py` og `tests/unit/test_fasitlaas.py`, og hashen for `laaskontroll.py` er endret med vilje. Hashene står i `eval/evalueringsbeslutninger.md`. De øvrige 25 og datoen er uendret.
- **Status:** `in-progress` til den formelle evalueringen, Syverts vurderinger og resultattabellen er ferdige.
- **Formell evaluering E1 (2026-12-14):**
  - Planen og startforbruket var 0 kr, med budsjettgrunnlag 0,0229 kr. T1–T6 ble kjørt én gang hver, alle `ok` på første forsøk, med 0,0770 kr i beregnet kostnad.
  - Syvert har vurdert alle seks med bistand fra ChatGPT (metodeavvik) og godkjent dem.
  - Resultattabellen `eval/resultattabell-E1.md` er laget med den låste `lag_resultattabell.py`. Grunnsettet T1–T5 er **ikke bestått**. T6 er **ikke bestått**, med brudd på SM-1 fremhevet.
- **Metodisk tillegg:** `eval/resultattabell-E1-tillegg.md` (ikke låst, godkjent som alternativ A) **skal leses sammen med resultattabellen**, og omtales sammen med den i Story 4.6 og i README. Det korrigerer metodebeskrivelsen (ChatGPT i vurderingene) og dokumenterer tolkningene av SM-6 b og SM-1 (negative påstander), T6 P3, begrensningene ved SM-2 og en samlet vurdering.
- **Status `done` (2026-12-14):** Storyen er ferdig fordi den planlagte evalueringen er gjennomført og dokumentert, **ikke** fordi appen har oppfylt kvalitetsmålene. Konsollavstemmingen er foreløpig og delvis og står som et åpent punkt.
