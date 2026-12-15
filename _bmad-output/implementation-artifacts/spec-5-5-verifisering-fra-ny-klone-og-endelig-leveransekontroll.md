---
title: 'Story 5.5: Verifisering fra ny klone og endelig leveransekontroll'
type: chore
created: '2026-12-15'
status: done
review_loop_iteration: 0
baseline_commit: '8151a6bf58112824d4f99b3960727b6c272ff42a'
completed_at: '2026-12-15 07:52 CET'
context:
  - '{project-root}/_bmad-output/planning-artifacts/epics.md'
  - '{project-root}/_bmad-output/planning-artifacts/prds/prd-AI CV & Job Application Assistant-2026-11-05/prd.md'
  - '{project-root}/_bmad-output/planning-artifacts/architecture/architecture-AI CV & Job Application Assistant-2026-11-27/ARCHITECTURE-SPINE.md'
  - '{project-root}/README.md'
---

<frozen-after-approval reason="Syvert godkjente planen og presiseringene 2026-12-15">

## Intent

**Problem:** leveransen er ennå ikke kontrollert fra en fersk GitHub-klone. Implementerte funksjoner og ferdige historier er ikke bevis på at alle krav er oppfylt.

**Approach:** følge Story 5.5 i epics.md uten å endre opprinnelige krav; dokumentere faktisk oppsett, tester og en individuell matrise for alle 60 FR/NFR/SM/SM-C. Beholde baseline som sammenligningsgrunnlag. Kontrollen omfatter kodeleveransen; refleksjonsrapporten håndteres separat av Syvert.

## Boundaries & Constraints

**Always:** fersk klone med full historikk i unik mappe under `/private/tmp`, eget prosjektmiljø og ingen `.env` eller arvede API-nøkler. Dokumenter cache-/Chromium-gjenbruk og faktisk OS. Kontroller mock-klienter og nettverksvern; UV_OFFLINE blokkerer bare uv sin nettbruk. Bruk ledig loopback-port og stopp bare kontrollens egen server. Kjør hele testsuiten én gang; gjenta bare ved begrunnet behov. Rapporter bestått, feilet, errors, skipped, xfail, xpass og fravalg. Status per krav: oppfylt, delvis oppfylt, ikke oppfylt, ikke verifisert eller informativt målekriterium; bruk konkrete evidenshenvisninger.

**Ask First:** stopp berørt del ved uventet testfeil, integritetsavvik, mulig hemmelighet eller behov for kodeendring. Legg frem problemet før korrigering. Be Syvert om konsollavlesning. Commit og push krever ny godkjenning.

**Never:** nye KI-kall, oppgradering, unødvendig installasjon, manuell eksamenstag, omskriving av historikk, endring av PRD/arkitektur/UX eller beskyttede evalueringsfiler. Ikke les eller endre refleksjonsrapporten. Ikke skjul E1-resultater, KI-assistert fasit/vurdering eller manglende uavhengighet. Ingen sensitiv verdi i utdata.

</frozen-after-approval>

## Code Map

- `epics.md`, Story 5.5: opprinnelige akseptansekriterier; kravstatus dokumenteres i egen rapport uten å endre kravtekstene.
- PRD §4–5 og §8: 22 FR, 23 NFR, 10 SM og 5 SM-C.
- `app/api/main.py:start`: README-inngang, fast port 8000. Dersom porten er opptatt, dokumenteres avviket og eksisterende fabrikk brukes med ledig port uten kodeendring.
- `app/api/ruter.py`: GET `/api/status`, `/api/demo` og `/api/demo/{id}`. Ingen POST til KI-endepunkter i oppstartskontrollen.
- `tests/conftest.py`, `tests/browser/conftest.py`: falske klienter, `_env_file=None`, socket-vakt og loopback-begrenset nettleserruting; underprosesser/bakgrunnstrafikk er ikke fullstendig dekket.
- `tests/browser/test_vis_ekte_lagret.py`, `tests/unit/test_eval_demofiler.py`: ekte T1–T6, visning/redigering/kopiering, loggsporing og integritet.
- `eval/fasit-laas.json`, `eval/logg/`, `eval/vurderinger/`, E1-tabell og tillegg: leses, endres aldri. `data/lagrede-svar/`: seks beskyttede svar.
- `royktest-5-4.md`, tilgjengelighetskontroll 5.2, opphav 5.3, tidligere spesifikasjoner og logger: eksisterende evidens med angitt kilde og begrensning.

## Tasks & Acceptance

**Execution:**
- [x] Fersk kontrollklone: baseline, selvstendig miljø, README-oppsett, demostart og alle seks svar.
- [x] Full pytest og Ruff: nøyaktige resultater og testmiljø, ingen nye KI-kall.
- [x] Integritet og maskert sikkerhetskontroll: beskyttede filer, repo og historikk.
- [x] `leveransekontroll-5-5.md`: gjennomføringsrapport og alle 60 individuelle kravstatuser med evidens.
- [x] `README.md`: faktisk klone-/plattform-/teststatus, begrensninger og rapportlenke.
- [x] `sprint-status.yaml`: Epic 1 til done fordi alle åtte historier er done; 5.5/Epic 5 avsluttes først etter godkjent sluttdiff og push.
- [x] `.logs/syvert-moltu-repstad/`: sesjonslogg og datert vedlikehold av issues; behold historikk.
- [x] Kostnad: konsollavlesning uten KI-kall; eksakt kostnad per kall beholdes som begrensning.
- [x] Refleksjonsrapport: Syverts opplysning om separat Markdown-utkast er registrert; ikke ferdig eller innlevert, og ikke lest.
- [ ] Etter separat godkjenning: siste commit/push og GitHub-samsvar, rent arbeidsområde og kontrollklone på sluttversjonen.

**Acceptance Criteria:**
De opprinnelige kriteriene i [Story 5.5](../planning-artifacts/epics.md#story-55-verifisering-fra-ny-klone-og-endelig-leveransekontroll) gjelder uendret. Kontrollpunktene nedenfor følger dem:
1. Gitt godkjent push, når klonen kontrolleres, så er baseline identisk med lokal HEAD, origin/main og GitHub.
2. Gitt ny klone uten nøkkel, når README følges, så virker installasjon, demostart og hele testsuiten inkludert ekte demofiler; annet OS testes eller begrensningen dokumenteres.
3. Gitt repo og historikk, når hemmeligheter/persondata kontrolleres, så klassifiseres treff uten sensitive verdier; `.env.example` har bare nøkkelnavn uten verdi. Ingen uavklarte treff erklæres trygge.
4. Gitt FR-15, når T1–T6 kontrolleres, så oppgis hver eventuell mangel; samlet oppfylt krever seks gyldige ekte svar.
5. Gitt alle krav-ID-er, når matrisen ferdigstilles, så har hvert krav status, evidens og begrunnelse; testbestått likestilles ikke med KI-kvalitet.
6. Gitt leveransesjekklisten, når innhold kontrolleres, så finnes alle kode-/evaluerings-/dokumentasjonsartefakter; publisering kreves ikke og refleksjonsrapporten registreres separat uten innholdslesing.
7. Gitt godkjenning, når leveransen avsluttes, så skjer commit/push og sluttverifisering; internt mål 14.12 omtales historisk, frist 15.12 kl. 15 og nytt mål kl. 10 etter Syverts opplysninger. Tag håndteres av faglærer.

## Spec Change Log

- 2026-12-15: spesifikasjonen registrerer allerede godkjent plan og presiseringer. Ingen nye krav eller endrede evalueringsregler.

## Verification

- `uv sync --locked`, `uv run cv-assistent`, full `uv run pytest -ra`, `uv run ruff check`, `uv run ruff format --check` i klonens rensede miljø, offline der mulig.
- SHA-256 mot låsmanifest og byte-/Git-sammenligning mot baseline før og etter.
- Lokale lenker/ankre og `git diff --check`; sluttkontroll av Git-referanser etter godkjent push.

## Arbeidsnotater

- BMAD-spesifikasjonen og statusflyten brukes innenfor Syverts godkjente omfang. Eksisterende målrettet innlest prosjektkontekst gjenbrukes; ingen redundant epic-kontekstfil eller ny planleggingsrunde. Kontrollarbeidet fordeles avgrenset for å unngå gjentatt analyse. Ingen automatisk commit/push eller GUI-åpning.
