---
title: 'Story 5.2: Kontroll av kontrast og tilgjengelighet i den ferdige appen'
type: 'verification'
created: '2026-12-14'
status: done
review_loop_iteration: 0
baseline_commit: 'f8189dc7e3ec9ead4f093463fb2d9919a28a0caa'
context:
  - '{project-root}/_bmad-output/planning-artifacts/epics.md'
  - '{project-root}/_bmad-output/planning-artifacts/prds/prd-AI CV & Job Application Assistant-2026-11-05/prd.md'
  - '{project-root}/_bmad-output/planning-artifacts/ux-designs/ux-AI CV & Job Application Assistant-2026-11-11/DESIGN.md'
  - '{project-root}/web/css/tokens.css'
  - '{project-root}/web/css/app.css'
---

## Intent

**Problem:** I DESIGN.md er kontrasten bare beregnet for designtokenene (kommentarene i frontmatter). Den er ikke målt i den implementerte appen. Tastaturbruken er testet bit for bit i stories med Playwright (fokus etter første analyse, varselboks, dialog og radiogruppe), men det finnes ingen samlet, dokumentert gjennomgang av UJ-1 og UJ-2. NFR-20, UX-DR31 og UX-DR32 krever begge deler, og at dokumentasjonen ikke påstår samsvar med WCAG 2.1 AA.

**Approach:** Kontrasten måles i den rendrede appen i begge modusene. En reproduserbar tastaturgjennomgang dokumenteres. Avvik rettes bare i CSS-tokenene, og andre avvik legges fram for Syvert. Resultatet samles i ett kontrolldokument som README viser til, uten noen påstand om WCAG-samsvar.

## Krav (ordrett grunnlag)

- **Story 5.2 (epics.md):**
  - Kontrasten måles med et kontrastverktøy. Resultatet for tekst, statusmerker, feltkanter, fokusindikator og demobanner dokumenteres mot målene ≥ 4,5:1 for vanlig tekst og ≥ 3:1 for stor tekst og UI-komponenter.
  - Avvik rettes i CSS-tokenene eller legges fram for Syvert.
  - Manuell tastaturgjennomgang av UJ-1 og UJ-2: alt kan gjøres med Tab, Shift+Tab, mellomrom og Enter, fokus er synlig, og fokus flyttes riktig ved feltfeil, feil fra AI-tjenesten, første analyse og dialog. Resultatet dokumenteres.
  - Dokumentasjonen påstår ikke samsvar med WCAG 2.1 AA (NFR-20, NFR-4).
  - Tester: manuell kontroll med kontrastverktøy og tastatur, med dokumentert resultat.
- **NFR-20 [O]:** kjerneflyten kan brukes med tastatur, feltene har synlige etiketter, og status formidles med tekst og ikke bare med farge. Kontrastmålet er minst 4,5:1 og 3:1, kontrollert med et kontrastverktøy. Et kontrollert samsvar med WCAG 2.1 AA er bare et tilleggsmål [V].
- **UX-DR31:** Tab, Shift+Tab, mellomrom og Enter virker. Fokusindikatoren er alltid synlig. Tab-rekkefølgen følger leserekkefølgen. Forklaringer ved deaktiverte knapper er synlig tekst.
- **UX-DR32:** kontrasten måles på nytt i den implementerte appen og dokumenteres, uten påstand om WCAG.
- **UX-DR35:** designet er laget for skjermbredde ≥ 1024 px. Mobil er [V] og ikke en del av kontrollen.

## Boundaries & Constraints

**Always:**
- Ingen API-kall. Vanlig modus kontrolleres med mock-port (utviklingsserveren og testserveren), og demomodus med de ekte lagrede svarene.
- Endringer i `web/` er begrenset til fargeverdier i `web/css/tokens.css`, og bare når et kontrastmål ikke er nådd. Alle andre avvik legges fram før noe endres.
- Målingene bruker WCAG-formelen for relativ luminans på de **beregnede** fargene i nettleseren (`getComputedStyle`), med den faktiske bakgrunnen elementet ligger på. Hele kilden til måleskriptet vises før det kjøres.
- Deaktiverte knapper måles og rapporteres, men holdes utenfor målene, med begrunnelse. Det samme gjelder plassholdertekst, med mindre den er eneste etikett.
- Fokusindikatoren måles mot bakgrunnen den tegnes på (≥ 3:1).
- Dokumentasjonen sier «kontrollert mot designmålene i NFR-20» og aldri «WCAG-samsvar» eller «universelt utformet».
- En manuell kontroll står bare som gjennomført når Syvert faktisk har gjort den. Automatiske tastaturtester beskrives som automatiske.

**Ask First:**
- Fargeendringer som endrer utseendet tydelig, for eksempel en annen tone i statusmerkene eller demobanneret.
- Endringer i JavaScript, HTML eller fokuslogikk.
- Nye testavhengigheter. Det skal ikke trengs noen, fordi Playwright og pytest allerede finnes.

**Never:**
- Påstå samsvar med WCAG 2.1 AA eller universell utforming.
- Endre fasit, testdata, lagrede svar, logger, vurderinger, resultattabeller, prompt, modellinnstillinger eller avhengigheter.
- Hente kontrastverktøy eller utvidelser fra nett.

## Planlagt leveranse

1. **Måleskript** (`tests/browser/test_kontrast.py`, varig test):
   - Starter appen i vanlig modus med mock-port og i demomodus med et ekte lagret svar.
   - Fører appen gjennom de relevante tilstandene: tom side, feltfeil, varselboks, resultater med alle tre statusene og advarsel om kildehenvisning, «Basert på forrige analyse», dialog, demobanner og låste felt.
   - Måler kontrasten for hvert element i tabellen under og feiler hvis et mål ikke nås.
   - Skriver ingen filer i repoet. Resultattabellen skrives til stdout med `-s` og limes inn i kontrolldokumentet.
2. **Automatisk tastaturgjennomgang** (`tests/browser/test_tastatur_gjennomgang.py`): UJ-1 (vanlig modus med mock-port: innliming, bekreftelse, analyse, resultater, utkast, kopiering, ny analyse, nytt utkast og dialogen) og UJ-2 (demomodus: radiogruppen med piltaster, «Vis analyse» og bytte med dialog) bare med tastaturet. Testen kontrollerer Tab-rekkefølgen mot leserekkefølgen, at fokusringen er synlig (beregnet `outline`) og fokusflyttingen i de fire tilfellene i akseptansekriteriet.
3. **Sjekkliste for manuell gjennomgang** som Syvert fyller ut i en ekte nettleser (Chrome eller Safari på macOS). Resultatet føres i kontrolldokumentet med dato og nettleser.
4. **Kontrolldokument** `_bmad-output/implementation-artifacts/tilgjengelighetskontroll-5-2.md`:
   - metode, verktøy og versjoner
   - måletabellen
   - avvik og hva som er gjort med dem
   - tastaturresultatene, automatiske og manuelle hver for seg
   - det som ikke er kontrollert
5. **README:** et kort avsnitt «Tilgjengelighet» med det som er kontrollert, det som ikke er kontrollert og en lenke til kontrolldokumentet, uten påstand om WCAG. Oppfølgingspunktet fra 5.1 om testantallet tas med hvis antallet endres.
6. **Rettelser av tokens** bare ved avvik (se Ask First).

**Elementer som måles** (minst):

| Gruppe | Elementer | Mål |
|---|---|---|
| Tekst | brødtekst, dempet tekst, etiketter, tegnteller, hjelpetekst, metadatalinje, seksjons- og gruppetitler, lenker og kicker | 4,5:1 (3:1 for stor tekst ≥ 18,66 px fet eller ≥ 24 px) |
| Knapper | primær og sekundær (aktiv), deaktivert (rapporteres) | 4,5:1 for teksten, 3:1 for kanten eller flaten |
| Felt | feltkant (vanlig, feil og låst/stiplet), tekst i feltet | 3:1 for kanten, 4,5:1 for teksten |
| Statusmerker | Dekket, Ikke oppgitt og Mangler (tekst mot flate), advarselsteksten ⚠ og «Basert på forrige analyse» | 4,5:1 |
| Varsler | varselboksen (tekst), feltfeiltekst | 4,5:1 |
| Fokus | fokusring mot flaten, bakgrunnen og demobanneret | 3:1 |
| Demomodus | bannertekst og -kant, «Lagret svar, ikke fasit.», «Ikke tilgjengelig» og radiokortene | 4,5:1 for tekst, 3:1 for kanter |

## Avklaringer til Syvert

1. **Kontrastverktøy:** jeg foreslår WCAG-formelen kjørt i Playwright på de beregnede fargene i den rendrede appen. Det er reproduserbart, offline og blir en varig test. Er det godt nok som «kontrastverktøy», eller vil du i tillegg ta stikkprøver med et uavhengig verktøy, for eksempel kontrastvisningen i Chrome DevTools?
2. **Manuell tastaturgjennomgang:** jeg kan ikke bruke tastaturet i en ekte nettleser selv. Forslag: jeg lager den automatiske gjennomgangen og en kort sjekkliste (omtrent 15 minutter), og du gjennomfører den manuelt og melder resultatet, som jeg fører inn. Alternativet er at bare den automatiske gjennomgangen dokumenteres, og at den manuelle delen står som ikke gjennomført. Det oppfyller ikke akseptansekriteriet fullt ut.
3. **Åpne punkter som berører 5.2** (`issues.md` linje 56, 59 og 69, og `deferred-work.md`). Forslaget er:
   - **Ta inn** dersom de bryter et mål i akseptansekriteriet: kontrast og fokus i seksjon 1 og 2.
   - **Dokumenter, men ikke endre:**
     - Hjelpeteksten ved en deaktivert knapp nås ikke med Tab. Den er synlig tekst, slik UX-DR31 krever.
     - Feltfeil annonseres ikke aktivt.
     - Skjermlesere er ikke testet (utenfor akseptansekriteriet).
     - Mulig dobbel opplesning av varselboksen.
   - **Utsett som ikke gjort** (rent visuelt og utenfor akseptansekriteriet): dempede farger og luft i statusmerkene, `.env` som `<code>`, at en 2 px kant flytter innholdet 1 px, og linjebrudd i «15 000».
4. **Hvor dokumentasjonen ligger:** kontrolldokumentet i `_bmad-output/implementation-artifacts/`, med et kort avsnitt og en lenke i README. Er det greit?

## Akseptansekriterier for denne leveransen

- [x] Kontrasten for alle elementene i tabellen er målt i begge modusene og dokumentert med verdier.
- [x] Hvert avvik er rettet i `tokens.css` (målt på nytt) eller lagt fram for Syvert og dokumentert.
- [x] Den automatiske tastaturgjennomgangen av UJ-1 og UJ-2 består, med de fire fokustilfellene.
- [x] Den manuelle tastaturgjennomgangen er gjennomført av Syvert og dokumentert (avsnitt 5), med punktene som bare er kontrollert automatisk, angitt hver for seg.
- [x] README og kontrolldokumentet påstår ikke WCAG-samsvar, og det som ikke er kontrollert, er nevnt: skjermlesere, andre nettlesere, mobil og zoom.
- [x] Hele suiten består, Ruff er ren, og `git diff --check` er ren.
- [x] Låsen har 28 filer og 0 avvik, og loggene, demofilene, vurderingene og resultattabellene er uendret. Ingen API-kall er gjort.
- [x] Ingen endringer i `app/`, prompt, innstillinger eller avhengigheter. `web/` er endret bare i `tokens.css` og bare ved avvik. I tillegg er det én godkjent linje i `web/js/main.js` for dialogfunnet (Syverts beslutning 2026-12-14).

## Arbeidsnotater

- **Godkjenning 2026-12-14:** Syvert godkjente spesifikasjonen og avklaring 1–4.
  1. Måling med Playwright og WCAG-formelen, uten stikkprøver i DevTools. Gjennomsiktighet, bakgrunn og tilstander skal tas hensyn til, og elementer som ikke kan måles, skal dokumenteres.
  2. Syvert gjennomfører den manuelle tastaturgjennomgangen før storyen avsluttes. Den registreres ikke som bestått før Syvert har bekreftet den.
  3. Prioriteringen av tidligere punkter er godkjent, men brudd på obligatoriske krav skal legges fram eksplisitt.
  4. Dokumentasjonen ligger i `tilgjengelighetskontroll-5-2.md`, med lenke fra README.
- **Leveranse:**
  - `tests/kontrast.py`: målemodul med WCAG-formel, alfa-blanding og merking av elementer som ikke kan måles.
  - `tests/unit/test_kontrastmaaling.py`: 15 tester mot kjente verdier.
  - `tests/browser/test_kontrast.py`: tre måletester (vanlig modus, demo med ekte svar og demo med feiltilstander), oppsettet ved 1024 px i begge modusene, og status uten bare farge.
  - `tests/browser/test_tastatur_gjennomgang.py`: UJ-1 (to tester) og UJ-2, pluss en `xfail(strict)`-test for funnet i dialogen.
  - `tilgjengelighetskontroll-5-2.md` og avsnittet «Tilgjengelighet» i README.
- **Avvik rettet i `tokens.css`:** `--farge-success-border` er endret fra #86EFAC (1,40:1) til #16A34A (3,30:1). Avviket fra DESIGN.md er registrert i `AVVIK_FRA_DESIGN` i `tests/unit/test_frontend_struktur.py`. DESIGN.md er ikke endret.
- **Beslutninger 2026-12-14 (Syvert):**
  - Kappløpet i dialogen er rettet med én linje i `web/js/main.js` (`&& !dialog.open`). `xfail` er fjernet og regresjonstesten består. Mutasjonskontrollen viser at testen feiler uten rettingen. Ventetiden etter Esc er fjernet.
  - Utkastfeltets etikett beholdes. Feltet har et programmatisk tilgjengelig navn, og avviket fra ordlyden i NFR-20 er dokumentert.
  - DESIGN.md beholdes, og fargeavviket er dokumentert.
- **Manuell tastaturgjennomgang:** gjennomført av Syvert 2026-12-14 i Chrome på macOS, med veiledning fra ChatGPT. 15 av 19 punkter er bekreftet, 2 delvis (12 og 15) og 2 bare automatisk (17 og 19). Tilleggskontrollen 2026-12-15 kl. 00:31 bekreftet manuelt fokus ved en simulert nettverksfeil (stoppet server). Fokus ved feil fra AI-tjenesten er bare kontrollert automatisk. Den eksakte bredden på 1024 px, tekstlengdene ved grensene, innholdet på utklippstavlen og skjermlesere er ikke kontrollert manuelt. Se avsnitt 5 i `tilgjengelighetskontroll-5-2.md`.
