---
title: 'Story 3.6: Ugyldig API-nøkkel – brukeren velger demomodus selv'
type: 'feature'
created: '2026-12-13'
status: 'done'
review_loop_iteration: 0
baseline_commit: '2b0c2b69d2ff3f85fd76529260a08343e4810124'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-3-context.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-3-5-visning-av-lagrede-svar.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** E2 (`ugyldig_nokkel`) viser i dag bare «Lukk» i seksjon 1 (1.7) og 4 (2.5), så brukeren med en avvist nøkkel kommer ikke videre til demomodus (FR-18). Byttet må tømme all brukertilstand (D1, AD-5, AD-18), og ingen sene svar fra vanlig modus må kunne bringe den tilbake.

**Approach:** Ny handling i `state.js` som bare virker når modus er vanlig og E2 vises. Den nullstiller hele tilstanden til M0, setter modus `"demo"` og beholder `grenser`. `main.js` henter deretter demolisten én gang. Serveren er uendret og står fortsatt i vanlig modus. Demorutene er alltid tilgjengelige (AD-5).

## Boundaries & Constraints

**Always:**
- `state.js` er eneste sted som endrer tilstanden. Bare `api.js` kaller `fetch`, tekst settes med `textContent`, og faste tekster står i `tekster.js` (AD-18).
- Handlingen gir `true` bare når `modus === "vanlig"` og `feil` har typen `ugyldig_nokkel` i `seksjon1` eller `seksjon4`. Ellers gir den `false` og endrer ingenting.
- Nullstillingen omfatter `felter`, `bekreftet`, `feil`, `pagaende`, `analysert_input`, `siste_analyse_feilet`, `sist_fullfort`, `analyse`, `utkast` og `demo` (`liste`, `valgt`, `vist` og `henter`). `modus` blir `"demo"`, og `grenser` beholdes.
- **Utdaterte svar:** analysesvar, analysefeil, nytt utkast og feil ved nytt utkast endrer ingenting, verken tilstand, visning eller fokus, når handlingen ikke lenger pågår. `analyseFullfort`, `analyseFeilet`, `utkastFullfort` og `utkastFeilet` gir `true` eller `false`. `main.js` ruller og flytter fokus bare ved `true`.
- Kopistatusen nullstilles ved byttet. En kopiering som ennå ikke er ferdig, kan ikke vise «Kopiert ✓» eller en feilmelding etterpå. Operativsystemets utklippstavle røres ikke, og det påstås heller ikke at den tømmes.
- Testene bruker bare mock-port, falsk nøkkel, `_env_file=None` og konstruerte testfixtures. Ingen ekte KI-kall.

**Ask First:**
- Endringer i `app/`, `data/`, avhengighetene eller planleggingsdokumentene.
- Nye endepunkter, ny modus på serveren, eller at valget huskes etter ny innlasting.
- Ny tekst som ikke står i EXPERIENCE.md.

**Never:**
- Bytte modus automatisk, enten når tiden går, ved en ny feil eller ved «Lukk».
- Dialog ved byttet, selv om utkastet er redigert. E2-teksten varsler om at innholdet ikke tas med.
- Ny henting av demolisten (Epic 5) eller merking av FR-15 som oppfylt.

## I/O & Edge-Case Matrix

| Scenario | Tilstand eller handling | Forventet | Feilhåndtering |
|---|---|---|---|
| E2 i seksjon 1 | Analysen gir 502 `ugyldig_nokkel` | Teksten fra EXPERIENCE.md og knappene «Gå til demomodus» og «Lukk». «Prøv igjen» er skjult. | – |
| E2 i seksjon 4 | Nytt utkast gir `ugyldig_nokkel` | Samme tekst og knapper i seksjon 4. Utkastet er beholdt. | – |
| Lukk | E2 vises | Bare meldingen forsvinner. Modus, tekst, bekreftelse, resultater og et redigert utkast er uendret. | – |
| Bytte etter første analyse | Ingen resultater | M0 med banner, tomme og låste felt, og ingen bekreftelse. Fokus på overskriften i seksjon 1, og siden står øverst. | – |
| Bytte med resultater | Krav, forslag, redigert og kopiert utkast | Alt er borte fra tilstanden og fra siden: CV, annonse, krav, forslag, utkast og kopistatus. Ingen dialog. | – |
| Demovisning etter bytte | Velg T1 og trykk «Vis analyse» | Lagret svar som i 3.5. Bare GET til demorutene, og mock-porten er ikke kalt etter byttet. | – |
| Listen feiler | `GET /api/demo` feiler | Modus forblir demo, og meldingen fra 3.3 vises med «Lukk». | Ingen ny henting |
| Gjentatte klikk | Flere klikk på «Gå til demomodus» | Ett bytte og én `GET /api/demo`. | – |
| Ingen E2 | Handlingen kalles uten E2, ved E1 eller i demomodus | `false`. Ingenting endres, og det hentes ingen liste. | – |
| Utdatert svar | Svar eller feil etter byttet | Ingen endring i tilstand, visning eller fokus. | Forkastes |
| Ingen knapp trykkes | Tiden går, eller det kommer nye feil | Modus forblir vanlig, og ingen demorute kalles. | – |

</frozen-after-approval>

## Code Map

Linjenumrene gjelder `baseline_commit` (`2b0c2b6`).

- `web/js/state.js` -- `settStatus` (l. 56) nullstiller bare tre felt ved oppstart. Ny handling for byttet etter D1. `analyseFullfort` og `analyseFeilet` (l. 184 og 211) mangler kontroll av `pagaende`. `utkastFullfort` og `utkastFeilet` (l. 333 og 346) har den, men gir ingen returverdi.
- `web/js/main.js` -- `kjorAnalyse` (l. 194) og `genererNa` (l. 251) ruller og flytter fokus uansett. Hentingen av listen i `start` (l. 506) trekkes ut til en egen funksjon og brukes også ved byttet. `lukkVarsel` (l. 163) viser fokusmålet i demomodus.
- `web/js/render/varsel.js` -- `tegnVarsel` (l. 86). Den nye knappen er synlig bare ved E2, og kommentaren om den midlertidige løsningen (l. 5) byttes ut.
- `web/js/render/utkast.js` -- `nullstillKopistatus` (l. 51) øker `forsok`, så et kopiresultat som kommer sent, blir forkastet.
- `web/index.html` -- varselboksene (l. 48 og 78) får knappen «Gå til demomodus» før «Lukk».
- `web/js/tekster.js` -- `ugyldigNokkel` (l. 150) finnes. Etiketten «Gå til demomodus» legges til.
- `tests/browser/conftest.py` -- `_kjor_server` (l. 75) tar inn `datamappe`. Ny fixture: vanlig modus, mock-port og konstruert datamappe.
- `tests/browser/test_varselboks.py` (l. 115) -- testen `test_e2_ugyldig_nokkel_bare_lukk` erstattes.
- Bare lesing: `app/` (demorutene har ingen kontroll av modus), `data/` og planleggingsdokumentene.

## Tasks & Acceptance

**Execution:**
- [x] `web/js/state.js` -- handlingen for byttet, og retur `true` eller `false` med kontroll av `pagaende` i de fire handlingene for fullført og feilet -- D1 og utdaterte svar
- [x] `web/js/main.js` -- klikk med `true`, nullstilt kopistatus, rulling til toppen, fokus på overskriften i seksjon 1 og én henting av listen. Rulling og fokus bare ved `true`. -- FR-18, AD-18
- [x] `web/index.html`, `web/js/tekster.js`, `web/js/render/varsel.js` -- knappen i begge boksene, synlig bare ved E2, sekundærstil som i mockupen -- UX-DR21
- [x] `tests/browser/conftest.py` og `tests/browser/test_demobytte.py` -- matrisen, én D1-test per felt (tilstand og visning), utdaterte svar for alle fire handlingene, sen kopiering, ingen KI-kall etter byttet (nettverket og mock-porten), bytte uten E2 og gjentatte klikk -- FR-18, FR-13, FR-16
- [x] `tests/browser/test_varselboks.py` -- E2-testene oppdateres til to knapper -- erstatter løsningen fra 1.7 og 2.5
- [x] `README.md`, `deferred-work.md` og `issues.md` -- byttet gjelder nettleseren, ikke serveren. Ny innlasting gir vanlig modus igjen. FR-15 er fortsatt åpent. D1 og punktene om 3.6 lukkes. -- dokumentasjon

**Acceptance Criteria:**
- Gitt at serveren er startet i vanlig modus, når E2 vises, så er `GET /api/status` fortsatt `vanlig`, og det kalles ingen demorute før knappen er trykket.
- Gitt demomodus etter E2, når brukeren arbeider videre, så gjøres det ingen `POST` og sendes ikke noe brukerinnhold. «Analyser på nytt» og «Generer» er deaktivert med forklaring, som i 3.5.
- Gitt byttet, når siden lastes inn på nytt, så er modusen vanlig igjen (AD-2). Dette er dokumentert, ikke en feil.

## Design Notes

- Byttet gjelder bare tilstanden i nettleseren. Serveren har fortsatt nøkkelen og vanlig modus, så sikkerheten mot KI-kall i demomodus ligger i frontend: `kanAnalysere` og `kanGenerere` krever vanlig modus. Testene viser at mock-porten ikke er kalt.
- E2 vises bare når ingen handling pågår, fordi en ny handling fjerner meldingen. Kontrollen i de fire handlingene er derfor et forsvar. Den testes ved at E2 settes inn med `evaluate` mens mock-porten holder svaret tilbake. Linjen `pagaende = null` i `gaaTilDemomodus` kan ikke nås fra grensesnittet, fordi `pagaende` alltid er `null` når E2 vises. Den er en ekstra sikring og er ikke testet for seg (P10, steg 4).
- **API-testen for 502:** `test_feilformat.py` og `test_soknadsutkast.py` dekker `ugyldig_nokkel`. I steg 3 kontrolleres det at analyseruten er med. Mangler den, legges en API-test til.

## Verification

**Commands:**
- `uv run --offline --locked --no-sync pytest -q` (også med `--nf`) -- alt består
- `ruff check .`, `ruff format --check .`, `node --check` på `web/js`, `git diff --check` -- rene
- `git diff --quiet 2b0c2b6 -- pyproject.toml uv.lock data app _bmad-output/planning-artifacts` -- uendret
- Mutasjoner (vis skriptet først): kontrollen av E2 fjernet, et felt utelatt fra nullstillingen, kontrollen av `pagaende` fjernet i én av de fire handlingene, kopistatusen ikke nullstilt, og låsen for én henting av listen fjernet -- alle skal fanges, unntatt mutasjoner som er ekvivalente (se arbeidsnotatene)

## Arbeidsnotater (steg 3, 2026-12-13)

- **Implementert direkte, uten underagent,** slik at sikkerhetsreglene (mock-port, falsk nøkkel, ingen ekte KI-kall) ble håndhevet i samme økt.
- **`state.js`:**
  - `viserUgyldigNokkel(t)` og `gaaTilDemomodus()` følger D1.
  - De fire handlingene `analyseFullfort`, `analyseFeilet`, `utkastFullfort` og `utkastFeilet` gir `true` eller `false`. `analyseFullfort` og `analyseFeilet` har fått kontroll av `pagaende`, som `utkastFullfort` og `utkastFeilet` allerede hadde.
- **`main.js`:**
  - `velgDemomodus` nullstiller kopistatusen, ruller til toppen, flytter fokus til overskriften i seksjon 1 og henter listen én gang.
  - `lastDemoliste` brukes både ved oppstart og ved byttet.
  - `kjorAnalyse` og `genererNa` avslutter uten rulling eller fokus når svaret er avvist.
- **Knappen:** `#gaa-til-demo` og `#gaa-til-demo-utkast` er sekundærknapper før «Lukk», og de er synlige bare ved E2.
- **Tester:**
  - **`test_demobytte.py`:** 29 tester. Fixturen `vanlig_datamappe` lar `testserver` bruke en konstruert datamappe med T1.
  - **E2-testene i `test_varselboks.py` og `test_nytt_utkast.py`** venter nå to knapper.
  - **`test_utkast.py`:** `NYTT_UTKAST` kaller `startAnalyse()` før `analyseFullfort`, fordi den nye kontrollen ellers avviser svaret. Testen sjekker det samme som før.
- **Dekning av I/O-matrisen:**

  | Rad | Test |
  |---|---|
  | E2 i seksjon 1 og 4 | `test_varselboks.py`, `test_nytt_utkast.py`, `test_lukk_beholder_alt_og_vanlig_modus` |
  | Lukk | `test_lukk_beholder_alt_og_vanlig_modus` (begge boksene) |
  | Bytte etter første analyse og demovisning | `test_bytte_etter_mislykket_forste_analyse` |
  | Bytte med resultater | `test_bytte_med_resultater_redigert_og_kopiert_utkast` og `test_d1_hvert_felt_nullstilles` (11 felt) |
  | Listen feiler | `test_listen_feiler_etter_bytte` |
  | Gjentatte klikk | `test_gjentatte_klikk_gir_en_henting_av_listen` |
  | Ingen E2 | `test_ingen_bytte_uten_aktiv_e2` (ingen feil, E1, E2 lukket) og kall i demomodus |
  | Utdatert svar | `test_utdatert_svar_endrer_ingenting_etter_bytte` (fire handlinger) og `test_kopistatus_kommer_ikke_tilbake_etter_bytte` |
  | Ingen knapp trykkes | `test_ingen_automatisk_bytte_naar_tiden_gaar_eller_nye_feil` |
  | AC om ny innlasting | `test_ny_innlasting_gir_vanlig_modus` |

  Serveren svarer fortsatt `vanlig`, og det gjøres ingen `POST` etter byttet. Begge deler kontrolleres i testene for byttet.
- **API-testen for 502:** `test_hver_feiltype_fra_porten` dekker allerede `ugyldig_nokkel` på analyseruten. Ingen ny API-test.
- **`pagaende`, `sist_fullfort` og `demo`** har alltid utgangsverdien når E2 vises, fordi en ny handling fjerner E2. For dem kontrolleres bare verdien etter byttet. Utdaterte svar prøves ved at E2 settes inn med `evaluate` mens mock-porten holder svaret tilbake.
- **Kontroller:**
  - 1306 bestått og 2 hoppet over, også med `--nf`.
  - Ruff, format, `node --check` på 12 filer og `git diff --check` er rene.
  - `app/`, `data/`, avhengighetene og planleggingsdokumentene er uendret.
- **Mutasjoner:** 17 kjørt i skriptet. 16 er fanget (E1–E2, N1–N6, U1–U5, L1, V1 og F1), og K1 er ekvivalent. K2 ble kjørt for seg og er fanget, så 18 er kjørt i alt. Kodene: E er E2-kontrollen, N er nullstillingen, U er utdaterte svar, K er kopistatusen, L er låsen for én henting, V er synligheten til knappen og F er fokus.
  - **U5 overlevde først.** Rulling og fokus til en skjult seksjon er ikke synlig, så testen for utdaterte svar viser nå T1 og kopierer før det gamle svaret slippes. Deretter ble U5 fanget.
  - **K1 er en ekvivalent mutant.** `tegnUtkast` nullstiller allerede kopistatusen når `utkast` blir `null`. Kallet i `velgDemomodus` er en ekstra sikring.
  - **K2 er fanget.** Den fjerner begge nullstillingene.
  - **`web/` er gjenopprettet** og sammenlignet med `diff -r` før den endelige kjøringen.

## Arbeidsnotater (steg 4, 2026-12-13)

Tre gjennomgangsagenter som bare kunne lese (Blind Hunter, Edge Case Hunter og Verification Gap), ga ingen høye funn og ingen funn av typen intent_gap eller bad_spec. Syvert godkjente P1–P10 og avvisningene.

- **P1:** `viserUgyldigNokkel` velger feilen som `varselType` gjør: den første som ikke er en lengdefeil i seksjon 1, og den første i seksjon 4. `varsel.js` viser knappen bare når funksjonen gir sant, så knappen og byttet følger samme regel. E1-testene i seksjon 1 og 4 sjekker de synlige knappene. En ny test med feillister i begge rekkefølger og i begge seksjonene sjekker at knappen er skjult og byttet avvises når E2 ikke er feilen som vises.
- **P2:** Testen for bytte med resultater bruker et vindu på 900×400. Den sjekker at `scrollY > 0` før byttet, at `scrollY == 0` etter, og at banneret er i synsfeltet.
- **P3:** `vent_paa_behandling` venter på hele svarkroppen (`response.finished()`) og deretter på flere runder med mikrooppgaver. Kontrolltesten `test_ventingen_er_lang_nok_uten_bytte` viser at samme venting er nok til at svaret tas inn når det ikke byttes.
- **P4:** `tving_klikk` slår av `disabled` bare under klikket, så sperren i koden prøves. Etterpå sjekkes det at det ikke sendes noen `POST`, at mock-porten ikke får nye kall, og at ingen dialog åpnes.
- **P5:** Etter byttet sjekkes `aria-describedby` og teksten «Krever vanlig modus med API-nøkkel.» for begge knappene.
- **P6:** Kolonnen `verdi` er fjernet fra D1-tabellen. Hvert felt har nå en sjekk av visningen, også `analysert_input` (`#utkast-info`) og `siste_analyse_feilet` (`#statuslinje`).
- **P7:** Testen går gjennom verdiene i alle `input`- og `textarea`-felt, med tre utdrag på 80 tegn fra både CV og annonse.
- **P8:** Etter ny innlasting hentes bare status. `analyse`, `utkast`, `feil` og `demo` er i utgangsverdien, og serveren svarer `vanlig`.
- **P9:** Knappen har klassen `knapp-sekundar` og står før «Lukk». Tab fra den fokuserte varselboksen går til knappen, og Enter bytter modus.
- **P10:** Design Notes forklarer at `pagaende = null` er en ekstra sikring som ikke kan nås. Code Map sier at linjenumrene gjelder baseline. Verification forklarer ekvivalente mutasjoner. README forklarer at sperren mot KI-kall etter byttet bare finnes i frontend, og den nye tabellraden er erstattet med en setning.
- **Avvist med Syverts godkjenning:**
  - `issues.md` mangler i diffen (`.logs` er holdt utenfor med vilje)
  - ulik status under gjennomgangen
  - «D1 under ‹Står igjen›» (feillest)
  - `lastDemoliste` uten `catch` (`api.js` kaster aldri)
  - ingen kunngjøring til skjermlesere (beslutningspunkt 2)
  - kall som pågår, avbrytes ikke ved byttet (kan ikke nås fra grensesnittet)
  - D1-testen bare via seksjon 1

**Kontroller**
- 1313 bestått og 2 hoppet over, også med `--nf`. `test_demobytte.py` har 36 tester.
- Ruff, format, `node --check` på 12 filer og `git diff --check` er rene. `app/`, `data/`, avhengighetene og planleggingsdokumentene er uendret.
- **Mutasjoner:** 20 kjørt, 19 fanget.
  - Nye siden steg 3: E3 (`ugyldig_nokkel` hvor som helst i lista), V2 (knappen ved E1) og S1 (ingen rulling).
  - E2 og V1 har fått mønstre som passer den nye koden.
  - K1 er fortsatt ekvivalent.
  - V3, der knappen bare følger typen som vises, ble fjernet før kjøringen fordi den er ekvivalent med den nye regelen.
- `web/` er gjenopprettet og sammenlignet med `diff -r` før den endelige kjøringen.

## Suggested Review Order

**Byttet: E2 → brukerens valg → nullstilling → listen**

- Samme regel for knappen og byttet: feilen varselboksen viser.
  [`state.js:539`](../../web/js/state.js#L539)

- Nullstillingen etter D1, bare ved E2.
  [`state.js:558`](../../web/js/state.js#L558)

- Kopistatus, rulling, fokus og én henting av listen.
  [`main.js:485`](../../web/js/main.js#L485)

- Knappen er synlig bare ved E2.
  [`varsel.js:107`](../../web/js/render/varsel.js#L107)

**Utdaterte svar**

- Svaret avvises når analysen ikke lenger pågår.
  [`state.js:186`](../../web/js/state.js#L186)

- Uten rulling eller fokus når svaret avvises.
  [`main.js:215`](../../web/js/main.js#L215)

**Tester**

- Bytte med resultater, redigert og kopiert utkast, rulling og feltverdier.
  [`test_demobytte.py:272`](../../tests/browser/test_demobytte.py#L272)

- Én test per felt i D1.
  [`test_demobytte.py:328`](../../tests/browser/test_demobytte.py#L328)

- Utdaterte svar for alle fire handlingene.
  [`test_demobytte.py:362`](../../tests/browser/test_demobytte.py#L362)

- Appen bytter aldri modus av seg selv.
  [`test_demobytte.py:533`](../../tests/browser/test_demobytte.py#L533)

- Knappen og byttet følger feilen som vises (P1).
  [`test_demobytte.py:588`](../../tests/browser/test_demobytte.py#L588)

## Status

Story 3.6 er ferdig, og FR-18 er implementert og testet med mock-port. At en ekte avvist nøkkel gir `ugyldig_nokkel`, er testet med en falsk SDK-klient. En prøve med ekte nøkkel krever egen godkjenning (PF-7). **FR-15 er ikke oppfylt ennå:** demovisningen etter byttet er bare testet med den konstruerte T1-fixturen, og kravet er først oppfylt når Epic 4 har laget og kontrollert ekte lagrede svar.
