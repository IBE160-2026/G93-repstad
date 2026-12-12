---
title: 'Story 2.2 – Søknadsutkast som kan redigeres og kopieres'
type: 'feature'
created: '2026-12-12'
status: 'done'
review_loop_iteration: 0
baseline_commit: 'b4bc7ebafdc379953eb631e6aa357c18b6b9272b'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-2-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Første analyse lager allerede et søknadsutkast, og `state.js` lagrer det med LF-normalisert `generert_tekst` og `tekst`. Men utkastet vises ikke, det kan ikke redigeres eller kopieres, og `redigerUtkast` finnes ikke (FR-9, UX-DR15, UX-DR17, UX-DR28).

**Approach:** Lag seksjon 4 etter `mockups/key-resultater.html` og DESIGN.md (`draft-field`): et redigerbart felt med hjelpetekst og knappen «Kopier søknadsutkast». Legg `redigerUtkast(tekst)` i `state.js` og kopier fra tilstanden. Gjenbruk renderer-mønsteret, `tekster.js`, `.input-field` og testserveren. Fullfør injeksjonstesten fra 1.8 for søknadsutkastet.

## Boundaries & Constraints

**Always:**
- **Visning (AC 1):**
  - Seksjon 4 med stegnummer 4 og tittelen «Søknadsutkast» vises når `tilstand.utkast !== null`. Den er skjult i S0 og ved feilet første analyse.
  - Feltet er en `<textarea class="input-field draft-field">` med minst 170 px høyde.
  - Hjelpeteksten står ordrett under feltet: «Du kan redigere teksten direkte. Kontroller alltid innholdet før du bruker det.»
  - Ingen merker.
- **LF (AC 1):** `generert_tekst` og `tekst` lagres med LF. Det gjelder også tekst fra `redigerUtkast` (`tilLf` finnes).
- **Redigering (AC 2):**
  - Bare `redigerUtkast(tekst)` i `state.js` endrer `utkast.tekst`. Funksjonen gjør ingenting når `pagaende !== null` eller `utkast === null`.
  - «Redigert» avledes som `tekst !== generert_tekst` og lagres ikke. Tilstanden for `utkast` har fortsatt bare `generert_tekst`, `tekst` og `basert_paa_forrige_analyse`.
  - Feltets verdi settes bare når den avviker fra tilstanden, så markøren ikke hopper ved omtegning.
- **Kopiering (AC 3–4):**
  - «Kopier søknadsutkast» kopierer `utkast.tekst` fra tilstanden med `navigator.clipboard.writeText`, også med endringene.
  - Når kopieringen lykkes, viser knappen «Kopiert ✓» i 2 s. Samme tekst meldes i et `role="status"`/`aria-live="polite"`-element.
  - Når kopieringen feiler (kastet unntak, avvist løfte, eller `navigator.clipboard` mangler), vises «Kunne ikke kopiere. Marker teksten og kopier den manuelt.» i samme element.
  - Tekstene står ordrett i `tekster.js`.
- **Låsing (AC 5, UX-DR28):** feltet er `readOnly` når `pagaende !== null`. Kopiknappen er aldri deaktivert.
- **Injeksjon (fra 1.8):** injeksjonsteksten i `soknadsutkast` står bokstavelig som feltverdi, og det lages ingen nye elementer. All tekst settes med `textContent` eller `value`.

**Ask First:** avvik fra UX-tekstene eller DESIGN.md, nye felt i AD-18-tilstanden, endringer i planleggingsdokumentene.

**Never:**
- Merket «Basert på forrige analyse» (2.3).
- «Generer nytt søknadsutkast», dialogen, informasjonslinjen og varselboksen i seksjon 4 (2.4–2.5).
- Demomodus (Epic 3), ekte KI-kall, nye avhengigheter, `innerHTML`, lagring i nettleseren.
- Commit eller push uten godkjenning.

</frozen-after-approval>

## I/O & Edge-Case Matrix

| Situasjon | Forventet |
| --- | --- |
| Første analyse, `soknadsutkast` med `\r\n` og `\r` | Feltet og tilstanden har bare `\n`; `generert_tekst === tekst` |
| Brukeren skriver i feltet | `tekst` endres, `generert_tekst` er uendret, ingen ny nøkkel i `utkast` |
| Kopier etter redigering | Utklippstavlen får den redigerte teksten; «Kopiert ✓» på knappen og i statusfeltet, borte etter 2 s |
| `writeText` avviser, eller `navigator.clipboard` mangler | Feilmeldingen vises; knappen er uendret; teksten er urørt |
| Ny analyse pågår (S1) | Feltet er `readOnly`, og skriving endrer ikke tilstanden; kopiering virker |
| Analyse ferdig eller feilet | Feltet er redigerbart igjen |
| Første analyse feiler | Seksjon 4 er skjult |
| Injeksjonstekst i `soknadsutkast` | Står bokstavelig i feltet, ingen nye elementer, `window.__xss` er udefinert |

## Code Map

- `web/index.html`: ny `<section id="seksjon4">` med tittel, handlingsrad (kopiknapp og statusfelt), `<textarea>` og hjelpetekst.
- `web/js/state.js`: `redigerUtkast(tekst)`.
- `web/js/render/utkast.js` (ny): `tegnUtkast(tilstand, el)` og kopieringen med lokal tilbakemelding.
- `web/js/main.js`: kobler inn seksjon 4 og `input`-hendelsen.
- `web/js/tekster.js`: tittel, hjelpetekst, knappetekst, «Kopiert ✓» og feiltekst.
- `web/css/app.css`: `draft-field` (min-høyde 170 px) og handlingsraden, med eksisterende tokens.
- Tester: ny `tests/browser/test_utkast.py`, og injeksjonstesten i `tests/browser/test_lagring.py`.
- `README.md`, `deferred-work.md`, `issues.md`, sesjonslogg.

## Tasks & Acceptance

**Execution:**
- [x] `redigerUtkast` i `state.js`.
- [x] Seksjon 4: HTML, renderer, tekster og CSS.
- [x] Kopiering med tilbakemelding og feilmelding.
- [x] Playwright:
  - visning og LF
  - redigering og avledet «redigert»
  - kopiering som lykkes, med stubbet `writeText` og Playwrights klokke for 2 s
  - feil (avvist løfte, og `clipboard` mangler)
  - låsing i S1, der kopiering virker
  - seksjon 4 skjult ved feilet første analyse
- [x] Injeksjonstesten fra 1.8 utvidet til søknadsutkastet, og punktet lukkes.
- [x] README, `deferred-work.md`, `issues.md` og sesjonslogg.

**Acceptance Criteria:** Akseptansekriteriene i epics.md for Story 2.2 gjelder ordrett.

## Design Notes

**Beslutningspunkter (anbefaling først):**
1. **Hvor tilbakemeldingen ved kopiering ligger:**
   - **Anbefalt:** som lokal visningstilstand i `render/utkast.js` (tidtaker og melding). Den er flyktig, er ikke data i appen, og gjør at tilstanden i AD-18 beholder fast form.
   - **Alternativ:** et nytt felt i `state.js`. Det blir et nytt avvik fra AD-18, slik `siste_analyse_feilet` var.
2. **Hvor feilmeldingen ved kopiering vises:**
   - **Anbefalt:** som synlig tekst i statusfeltet ved knappen (`role="status"`, i `metadata-line`-stil). Den står til neste kopiering eller til et nytt utkast tegnes.
   - **Alternativ:** som varselboks. UX bruker den bare for KI-feil.
3. **Etikett på feltet:**
   - **Anbefalt:** `aria-labelledby` til tittelen «Søknadsutkast» og `aria-describedby` til hjelpeteksten. Det gir ingen ekstra synlig etikett, og følger mockupen.
4. **Kopiknappen:** følger mockupen med primærknapp, til høyre i handlingsraden. Plassen til «Generer nytt» og til merket står tom til 2.3–2.5.

**Merk:** `state.js` setter allerede `basert_paa_forrige_analyse` ved ny analyse (fra 1.2/1.7). Merket vises først i 2.3.

**Utenfor:** alt i «Never».

## Verification

**Commands:**
- `uv run --offline --locked --no-sync pytest` og `pytest --nf`: alt grønt uten nøkkel og nett.
- `uv run --offline --locked --no-sync ruff check` og `ruff format --check`, samt `git diff --check`.
- `git diff --quiet b4bc7eb -- pyproject.toml uv.lock _bmad-output/planning-artifacts`.

**Manual checks:** ingen ekte KI-kall.

**Godkjenning (2026-12-12):** beslutningspunkt 1–4 er godkjent som anbefalt. Presiseringer:
- kopiering bruker alltid den gjeldende, redigerte teksten
- tilbakestilling gjør at utkastet ikke lenger regnes som redigert
- tidtakere håndteres ved gjentatt kopiering, feil og nytt utkast
- feltet er låst under kall, mens kopiering virker
- injeksjonspunktet lukkes når testen består

**Faktisk arbeidsrekkefølge (steg 3):**
1. `redigerUtkast` i `state.js`.
2. Seksjon 4: `index.html`, `tekster.js`, `app.css` og `render/utkast.js`.
3. Koblingen i `main.js`.
4. `test_utkast.py`. Alle 13 besto ved første kjøring. To midlertidige feil i koden ble derfor innført for å kontrollere at testene fanger feil: kopiering av `generert_tekst` i stedet for `tekst`, og en tidtaker som ikke nullstilles ved ny kopiering. Testene fanget begge, og koden ble satt tilbake.
5. Injeksjonstesten.
6. Dokumentasjonen.

**Gjennomføring:**
- **Tilbakemelding og tidtaker:** tilbakemeldingen etter kopiering har en teller. Et svar fra en eldre kopiering, eller en kopiering startet før et nytt utkast, ignoreres. Ny kopiering og feil stopper tidtakeren. Et nytt utkast, gjenkjent på endret `generert_tekst`, nullstiller tilbakemeldingen.
- **«Kopiert ✓»** står på knappen og i statusfeltet. I statusfeltet er teksten skjult visuelt, men leses opp. Feilmeldingen er synlig.
- **Nytt utkast i testene:** et nytt utkast kan ikke lages gjennom grensesnittet før Story 2.5. Testene lager det derfor med `analyseFullfort` i `state.js`, altså handlingen 2.5 skal bruke.

## Review Findings (steg 4, 2026-12-12)

Tre read-only-agenter: AC/arkitektur/UX, sikkerhet/personvern og testkvalitet/dokumentasjon. Ingen høye funn. R1–R9 er godkjent og rettet, med alternativ 1 for R5:

- [x] **R1 (middels):** testen for sent kopisvar etter nytt utkast ga falsk grønn, fordi tidtakeren på 2 s gikk i sanntid. Nå står klokken stille, og verdiene leses én gang. Kontrollert: når `forsok += 1` fjernes midlertidig fra `nullstillKopistatus`, feiler testen. Koden er gjenopprettet.
- [x] **R2 (middels):** `clock.install()` lar klokken gå i sanntid. Alle tidstester setter den nå på pause (`stopp_klokken`). Kontrollert: varighetene 1 s og 10 s blir fanget.
- [x] **R3 (middels):** DESIGN.md `button-copied`. Klassen `knapp-kopiert` gir grønn bakgrunn, tekst og kant i 2 s, med eksisterende tokens, og er testet.
- [x] **R4 (middels):** teksten i statusfeltet og på knappen skrives bare når den endres. Statusfeltet tømmes før en ny melding, så en ny kopiering meldes igjen. Testet med `MutationObserver`.
- [x] **R5 (middels):** stavekontrollen er beholdt (`spellcheck="true"`). README beskriver at utvidet stavekontroll og historikk eller synkronisering av utklippstavlen kan gi ekstern behandling eller lagring utenfor appens kontroll.
- [x] **R6 (lav):** ny test av `redigerUtkast` med `\r\n` og `\r` direkte, ny test av at feltet er redigerbart igjen etter feilet kall, og `#utkast` er tatt med i `autocomplete`-testen.
- [x] **R7 (lav):** injeksjonstesten sammenligner antall elementer i seksjon 4 med `index.html` fra serveren i stedet for et fast tall. Kontrollene av bokstavelig visning, ingen `img`/`script`/`b` og `window.__xss` er beholdt.
- [x] **R8 (lav):** `var(--draft-min-hoyde)`, hjelpeteksten høyrejustert som i mockupen, dempede kommentarer i `state.js` og testen, og forbeholdet om stubbet utklippstavle i README.
- [x] **R9 (lav):** i `deferred-work.md` og `issues.md`: feltet uten synlig `<label>`, plassen statusfeltet og merket deler (2.3), og generasjonstelleren (utsatt til 2.5).
