---
title: 'Story 4.1: Format for fasit, evalueringsskjema og resultattabell'
type: 'feature'
created: '2026-12-13'
status: 'done'
review_loop_iteration: 0
baseline_commit: '8bf3900d9c8af8278e179672ed7b1cce52e09c10'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-4-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Evalueringen i Epic 4 krever at fasit, vurderinger og resultater har et fast format som er bestemt **før** fasiten lages (U-4, NFR-10, NFR-11, §8.1). Ellers kan formatet tilpasses resultatene i etterkant, og vurderingene kan ikke etterprøves.

**Approach:** Formatene for fasit (`data/fasit/Tn.json`) og evalueringsskjema (én JSON-fil per kjøring) fastsettes som Pydantic-modeller i streng modus i `eval/formater.py`. Resultattabellen fastsettes som en Markdown-mal. Alle tre beskrives i `eval/FORMAT.md`. `eval/beregning.py` gjør bare mekaniske beregninger etter §8.1 på Syverts manuelle vurderinger. Det lages ingen fasit for T1–T6, ingen forsøkslogg og ingen KI-kall.

## Boundaries & Constraints

**Always:**
- Feltene, kodeverdiene og navnene følger PRD §8.1, NFR-10, NFR-11 og koden: kravtype `skal_krav`/`onsket_kvalifikasjon`, status `dekket`/`ikke_oppgitt`/`mangler`.
- Modellene forbyr ekstra felt. Påkrevde tekstfelt må ha minst ett tegn som ikke er mellomrom.
- Andelene beregnes med `fractions.Fraction` uten avrunding, og kravet er `>= Fraction(4, 5)`. Er ingen krav funnet, er SM-4 og SM-5 *ikke vurderbare*, og kjøringen er ikke bestått.
- Skjemaet gjelder bare formelle forsøk for T1–T6. Utviklingseksempler har verken fasit eller skjema (PF-17).
- Testdata i testene er **konstruerte**, ligger under `tests/mockdata/eval/` og er merket som konstruerte. Ingen fil i `data/fasit/`, og T1–T6-tekstene brukes ikke.
- `app/` og `web/` importerer eller leser aldri `eval/` eller `data/fasit/` (AD-17).

**Ask First:**
- Endringer i `pyproject.toml`, `uv.lock`, `app/`, `web/`, `data/` eller planleggingsdokumentene.
- Avvik fra reglene i §8.1 eller kolonnene i NFR-11.
- Å endre formatet etter at det er committet og fasiten er påbegynt.

**Never:**
- Ekte KI-kall, nøkkel eller nett.
- At skript gjør faglige vurderinger eller lar KI vurdere KI-svar.
- Fasit for T1–T6, forsøkslogg, budsjettkontroll eller generering av resultattabellen (4.2–4.5).
- Å velge den beste kjøringen eller lage gjennomsnitt av kjøringene (SM-C5).

## I/O & Edge-Case Matrix

| Scenario | Input | Forventet | Feilhåndtering |
|---|---|---|---|
| 5 av 6 | 6 funnede krav, 5 med riktig status | SM-4 = 5/6, oppfylt | – |
| 4 av 6 | 6 funnede krav, 4 riktige | SM-4 = 4/6, ikke oppfylt | – |
| Nøyaktig 4 av 5 | 5 funnede krav, 4 riktige | 4/5, oppfylt (ingen avrunding) | – |
| Ingen funnet | Ingen koblinger til fasitkrav | SM-4 og SM-5 er ikke vurderbare, og kjøringen er ikke bestått | – |
| Oppdiktet krav | Et KI-krav har kobling `oppdiktet` | SM-3 og kjøringen er ikke bestått | – |
| Ekstra og duplikat | Alle fasitkrav er funnet, i tillegg til ekstra og duplikater | Telles. SM-3 er oppfylt | – |
| SM-1 eller SM-2 | Én oppdiktet påstand eller én ugyldig kildehenvisning | Kjøringen er ikke bestått | – |
| SM-6 | Et behov mangler (a), (b) eller (c) | Kjøringen er ikke bestått | – |
| Ikke gjennomført | `utfall` er `ikke_gjennomfort` eller `ufullstendig_svar` | Ikke bestått, rapporteres | – |
| Testkombinasjon | Tre kjøringer, én ikke bestått, eller en planlagt kjøring mangler | Ikke bestått | – |
| Samlet | T1–T5 bestått, T6 ikke | Samlet bestått, T6 rapporteres separat | – |
| Ugyldig fasit | Ukjent felt, ugyldig verdi, `annonse_utdrag`, `cv_belegg` eller `cv_passasje` som ikke står ordrett, eller `\r` | – | Avvises med tydelig feil |
| Ugyldig kobling | To KI-krav er koblet som `funnet` til samme fasitkrav, eller et ukjent fasit-id | – | Avvises |
| Behov | Et behov i fasiten er ikke vurdert, eller er vurdert to ganger | – | Avvises |

</frozen-after-approval>

## Code Map

- `eval/` -- har bare `.gitkeep`. Ny kode: `formater.py`, `beregning.py`, `FORMAT.md` og `resultattabell-mal.md`. Ruff dekker `eval/`, og `.gitattributes` gir `eval/** eol=lf`.
- `data/fasit/` -- har bare `.gitkeep` og skal forbli slik i 4.1. `data/** -text`.
- `data/testdata/testkombinasjoner.json` -- eneste kilde for `cv_fil` og `annonse_fil` (AD-17). Valideringen av ordrette utdrag får tekstene som argument.
- `app/core/modeller.py` -- `Kravtype`, `Kravstatus` og `SKJEMAVERSJON`. `eval/` kan importere verdiene derfra, men `app/` importerer aldri fra `eval/`.
- `tests/unit/test_prosjektstruktur.py` -- `FORBUDTE_DATAMAPPER` og AD-17-kontrollen. Får i tillegg en sjekk av at `app/` og `web/` ikke viser til `eval`.
- `pyproject.toml` -- `testpaths = ["tests"]`, ingen `pythonpath`. Skal ikke endres. Testene laster `eval/`-modulene fra fil med `importlib`.

## Tasks & Acceptance

**Execution:**
- [x] `eval/formater.py` -- `Fasit` (`testkombinasjon`, `formatversjon`, `krav[]`, `forbedringsbehov[]`) og `Evalueringsskjema` (binding til forsøket, krav med kobling og KI-verdier, påstander, kildehenvisninger, behov, forslag uten behov, søknadsutkast), med validering på tvers og en funksjon som sjekker ordrette utdrag mot CV- og annonseteksten -- NFR-10, §8.1, beslutningspunkt 1–3
- [x] `eval/beregning.py` -- SM-3, SM-4 (rått og etter validering), SM-5, antall `mangler` der fasiten sier `ikke_oppgitt`, SM-C1, SM-C2, bestått for kjøring, testkombinasjon og samlet, og T6 separat -- §8.1, beslutningspunkt 4–5
- [x] `eval/FORMAT.md` og `eval/resultattabell-mal.md` -- feltene og reglene for alle tre formatene. Malen har kolonnene i NFR-11, modell, promptversjon, skjemaversjon, dato, T1–T5 og T6 adskilt, tekniske feil, ikke gjennomført, variasjon, tidligere evalueringer og kjente begrensninger (blant annet at bare analyse med utkast evalueres, PF-15, og ingen dobbeltvurdering) -- NFR-11, beslutningspunkt 7
- [x] `tests/mockdata/eval/` og `tests/unit/test_eval_formater.py`, `tests/unit/test_eval_beregning.py` -- konstruert minifasit og miniskjemaer, og alle radene i matrisen -- beslutningspunkt 8–9
- [x] `tests/unit/test_prosjektstruktur.py` -- `app/` og `web/` viser ikke til `eval/` -- AD-17
- [x] `README.md`, `deferred-work.md` og `issues.md` -- formatet er fastsatt, og låsen gjelder etter at fasiten er påbegynt. U-4-punktet i `issues.md` lukkes ved commit -- beslutningspunkt 10

**Acceptance Criteria:**
- Gitt formatet, når det leses, så kan hver regel i §8.1 og hver kolonne i NFR-11 spores til et felt eller en beregning i `FORMAT.md`.
- Gitt beregningene, når de kjøres, så bruker de bare verdier fra skjemaet og fasiten. Ingen funksjon kaller nett, KI eller `app.ki`.
- Gitt at 4.1 er ferdig, når repoet kontrolleres, så har `data/fasit/` bare `.gitkeep`, og `pyproject.toml` og `uv.lock` er uendret.

## Design Notes

- **Fasitkrav:** `{id: "F1", annonse_utdrag, kravtype, status, cv_belegg: str | null, begrunnelse}`. `cv_belegg` er påkrevd og ordrett i CV-teksten når status er `dekket`, og `null` ellers.
- **Behov:** `{id: "B1", krav_id, cv_passasje, begrunnelse}`, der `krav_id` må finnes og `cv_passasje` står ordrett i CV-teksten.
- **KI-krav i skjemaet:** `{ki_id, ki_kravtype, ki_status, ki_status_validert, kobling: funnet | ekstra | duplikat | oppdiktet, fasit_id, dekker_ogsa: [], begrunnelse}`.
  - `fasit_id` er påkrevd bare ved `funnet`.
  - Et sammenslått krav føres som `funnet` med det andre fasitkravet i `dekker_ogsa`. Det andre kravet regnes ikke som funnet.
  - Riktig status og kravtype beregnes ved å sammenligne med fasiten. Syvert fører inn KI-verdiene.
- **Påstander (SM-1):** `{kilde: forslag | soknadsutkast, tekst, cv_stotte: str | null, oppdiktet, begrunnelse}`.
- **SM-2:** én post per KI-krav med status `dekket`, med `{ki_id, gyldig, fanget_av_appen, begrunnelse}`.
- **SM-6:** én post per fasitbehov, med `{behov_id, forslag_indeks, a, b, c, begrunnelse}`.
- **SM-7:** `{bokmal, tittel_og_arbeidsgiver, begrunnelse_a, begrunnelse_b}`.
- **Binding:** `{evaluering_id, testkombinasjon: T1–T6, kjoring: 1–3, forsok: 1–3, request_id, rasvar_sha256, utfall: ok | ufullstendig_svar | ikke_gjennomfort}`. Ved et annet utfall enn `ok` er vurderingslistene tomme.
- **Visning av andeler:** «5/6». Prosent vises bare som tillegg og brukes aldri i bestått.

## Verification

**Commands:**
- `uv run --offline --locked --no-sync pytest -q` (også med `--nf`) -- alt består
- `ruff check .`, `ruff format --check .` og `git diff --check` -- rene
- `git diff --quiet 8bf3900 -- pyproject.toml uv.lock app web data _bmad-output/planning-artifacts` -- uendret
- Mutasjoner (vis skriptet først): `>=` byttet til `>`, avrunding av andelen, «ikke vurderbar» regnet som bestått, oppdiktet krav ignorert, T6 tatt med i samlet bestått, og kontrollen av én-til-én fjernet -- alle skal fanges

## Arbeidsnotater (steg 3, 2026-12-13)

- **Levert:** `eval/formater.py` (`f1`, `s1`), `eval/beregning.py`, `eval/FORMAT.md`, `eval/resultattabell-mal.md`, `tests/evalmoduler.py`, `tests/mockdata/eval/` (konstruert, med README), `tests/unit/test_eval_formater.py`, `tests/unit/test_eval_beregning.py`, AD-17-kontroller i `test_prosjektstruktur.py`, og oppdatert `README.md` og `deferred-work.md`.
- **Tillegg innenfor rammen:** et forslag kan ikke både dekke et behov og stå uten behov. Et ufullstendig svar krever `rasvar_sha256`. Ugyldige kildehenvisninger som appen fanget, telles bare blant de ugyldige.
- **Statusen etter validering** rapporteres, men avgjør ikke bestått. SM-4 gjelder rått svar (NFR-11).
- **`issues.md`:** U-4-punktet (linje 26) lukkes i steg 5 ved commit.
- **Kontroller:**
  - 1469 tester bestått og 2 hoppet over, også med `--nf`
  - Ruff check og format er rene, og `git diff --check` er ren
  - `pyproject.toml`, `uv.lock`, `app/`, `web/`, `data/` og planleggingsdokumentene er uendret siden `8bf3900`
  - `data/fasit/` har bare `.gitkeep`
- **Mutasjoner (`mutasjoner-4-1.sh`, godkjent):** 19 av 19 fanget, M1–M19. Tilbakestillingen er kontrollert med `cmp` og `git status`.
- **Ingen KI-kall,** ingen nøkkel og ingen nye avhengigheter.

## Arbeidsnotater (steg 4, 2026-12-13)

- **Gjennomgang:** tre agenter som bare kunne lese (blind hunter, edge-case hunter og verification gap). De fant 15 + 19 + 11 funn, som ble slått sammen til **29 punkter: 18 patch (P1–P18), 5 defer (D1–D5) og 6 reject (R1–R6)**. Den første rapporten sa 28. Det var en tellefeil, og den er rettet her.
- **Godkjent av Syvert:** P1–P18 rettes, D1–D5 føres inn i `deferred-work.md`, R2–R6 avvises, og R1 omgjøres til kontroll og dokumentasjon. Presiseringene:
  - P4 skal også gjelde på tvers av testkombinasjonene.
  - P5 skal kontrolleres mot PRD og arkitekturen, uten nye regler.
  - P6 avgrenses til format- og beregningsmodulene.
  - R1 kontrolleres mot AD-8.
  - Bindingen til den låste fasiten og kontrollen av fullstendighet mot råsvaret skal dokumenteres.
- **Rettet:**
  - P1: hvert fasitkrav står høyst én gang som `fasit_id` eller i `dekker_ogsa`.
  - P2: `Grunnlag` og `les_grunnlag`, så beregningen krever en fasit som er kontrollert mot tekstene.
  - P3: tellerne er `None` ved et annet utfall enn `ok`.
  - P4: `evaluering_id` i `Kjoringsresultat`, `Testkombinasjonsresultat` og `Samlet`, og blandede evalueringer avvises.
  - P5 og P7: reglene i §8.1 er gjengitt i FORMAT.md.
  - P6: hviteliste over importer og en kontroll i egen prosess av at verken KI- eller nettmoduler blir lastet.
  - P8: «≈» bare ved avrundet prosent.
  - P9 og P10: malen.
  - P11: `fanget_av_appen` og `ki_status_validert` må stemme overens.
  - P12–P15: kjøring 0, SM-6 uten behov, usynlig tekst og filnavn.
  - P16–P18: AD-17-testen, testhjelperen og nye tester.
- **R1 (AD-8):** «ordrett» bruker `app.core.kildekontroll.normaliser`. Forskjellene mot appens kildekontroll står i tabellform i FORMAT.md.
- **Tillegg i formatet `s1`:** det påkrevde feltet `fasit_sha256` binder skjemaet til den låste fasitfila. Det er lagt til før formatet låses, så det ikke trengs en ny formatversjon senere.
- **API-endringer:**
  - `beregn_kjoring(skjema, grunnlag)`
  - `vurder_testkombinasjon(testkombinasjon, resultater, planlagte)`, som erstatter `testkombinasjon_bestatt`
  - `samlet(list[Testkombinasjonsresultat])`
- **Mutasjoner (`mutasjoner-4-1-steg4.sh`, godkjent):** 36 av 36 fanget (M1–M19 tilpasset og N1–N17 nye). SHA-256 av de fem filene som ble mutert, er identisk før og etter.
- **Kontroller etter rettelsene:**
  - 1530 tester bestått og 2 hoppet over, også med `--nf`
  - Ruff check og format er rene, og `git diff --check` er ren
  - `pyproject.toml`, `uv.lock`, `app/`, `web/`, `data/` og planleggingsdokumentene er uendret
  - `data/fasit/` har bare `.gitkeep`
  - ingen nøkler i de nye filene
- **Avvik:** én kommando inneholdt en tom Python-heredoc, i strid med minneregelen. Den kjørte ingen kode.
- **Ingen KI-kall og ingen fasit.**
