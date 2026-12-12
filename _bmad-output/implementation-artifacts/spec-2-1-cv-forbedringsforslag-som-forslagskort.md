---
title: 'Story 2.1 – CV-forbedringsforslag som forslagskort'
type: 'feature'
created: '2026-12-12'
status: 'done'
review_loop_iteration: 0
baseline_commit: '842e56dc4758c01b32234010adcb3f59d481ffd1'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-2-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Backend validerer og leverer allerede forslag (AD-7, `Forslag` uten `cv_grunnlag` fra Story 1.2), men grensesnittet viser dem ikke. Seksjon 3 finnes ikke, og prompten sier ikke uttrykkelig at forslag bare gis ved reelt behov og aldri inneholder oppdiktede kvalifikasjoner (FR-8, PF-15).

**Approach:** Bygg seksjon 3 etter `mockups/key-resultater.html`, UX-DR14 og DESIGN.md `suggestion-card`, med samme mønster som seksjon 2 (`render/forslag.js`, `tekster.js`, `textContent`). Stram inn forslagsreglene i prompten (ny `PROMPTVERSJON`). Supplér de eksisterende valideringstestene der AC-en ikke er dekket gjennom `behandle_rasvar`, og utvid injeksjonstesten fra 1.8 til forslag og begrunnelse.

## Boundaries & Constraints

**Always:**
- **Validering (AC 1):** skjemaet i `app/core/modeller.py` er uendret og autoritativt. Tom eller ukjent `krav_ider`, manglende eller ugyldig `type` og tom eller blank `forslag`, `begrunnelse` eller `cv_grunnlag` gir `ufullstendig_svar` for hele svaret. Det testes gjennom `behandle_rasvar`, ikke bare modellen.
- **`cv_grunnlag` (AC 3):** finnes bare i råsvaret. API-svaret og frontend-tilstanden har det ikke. Testen sjekker at hverken feltnavnet eller verdien finnes noe sted i JSON-teksten.
- **Visning (AC 2, UX-DR14):**
  - seksjon 3 med stegnummer 3 og tittelen «CV-forbedringsforslag», etter seksjon 2
  - ett kort per forslag i modellens rekkefølge; frontend sorterer, filtrerer eller grupperer aldri
  - kicker med typen (Fremhev, Omformuler, Flytt), `forslag` som tittel, `begrunnelse` som brødtekst og «Knyttet til: …» med kravtekstene kommaseparert i `krav_ider`-rekkefølge
  - kortene kan bare leses: ingen knapper, felt eller `contenteditable`
  - blå venstrekant, kant og radius fra designtokenene; ingen nye farger
- **Tom liste (AC 4):** den faste teksten fra EXPERIENCE.md, ordrett: «Ingen CV-forbedringsforslag for denne stillingsannonsen. Analysen fant ikke noe i CV-teksten som bør fremheves, omformuleres eller flyttes.» Ingen feil, ingen varselboks.
- **Synlighet:** seksjon 3 følger `tilstand.analyse` som seksjon 2: skjult i S0, vist etter analyse, beholdt når en ny analyse feiler (1.7).
- **Sikker visning:** all tekst fra svaret settes med `textContent` (AD-18). Injeksjonstekst i `forslag`, `begrunnelse` og `cv_grunnlag` vises bokstavelig eller ikke i det hele tatt (`cv_grunnlag`).
- **Prompt (AC 5):** forslagsreglene sier uttrykkelig at forslag bare gis ved reelt behov, bare bygger på innhold i CV-teksten og aldri inneholder oppdiktede kvalifikasjoner. Ny `PROMPTVERSJON = "p2"` med hash i `versjonshasher.json`. Om modellen faktisk følger dette, måles bare i evalueringen (SM-1, SM-6, PF-15).

**Ask First:** endringer i skjema, feiltyper eller UX-tekster; maskinell kontroll av `cv_grunnlag` mot CV-teksten (utsatt i arkitekturen); endringer i planleggingsdokumentene.

**Never:** seksjon 4, søknadsutkast, knappen for nytt utkast (2.2–2.5); ekte KI-kall; nye avhengigheter; `innerHTML`; commit eller push uten godkjenning.

</frozen-after-approval>

## I/O & Edge-Case Matrix

| Situasjon | Forventet |
| --- | --- |
| 3 gyldige forslag, typer omformuler, flytt, fremhev og tekster B, C, A (verken alfabetisk, omvendt eller i enum-rekkefølge) | 3 kort i nøyaktig den rekkefølgen |
| Forslag med `krav_ider: ["K3", "K1"]` | «Knyttet til: <tekst K3>, <tekst K1>» |
| Samme id to ganger i `krav_ider` | Kravteksten vises én gang (beslutningspunkt 3) |
| `forslag: []` (også når `krav: []`) | Fast tom-tekst i seksjon 3, ingen feil |
| `krav_ider: []`, `["K9"]`, `["K1","K9"]` eller manglende felt | `ufullstendig_svar` |
| `type` mangler, er `null` eller `"fjern"` | `ufullstendig_svar` |
| `forslag`, `begrunnelse` eller `cv_grunnlag` tom eller bare mellomrom | `ufullstendig_svar` |
| `<img src=x onerror=…>` og `</cv>` i forslag og begrunnelse | Vises som tekst, ingen nye elementer |
| Ny analyse feiler etter vellykket analyse | Seksjon 3 beholder de forrige kortene |

## Code Map

- `web/index.html` – ny `<section id="seksjon3">` etter seksjon 2.
- `web/js/render/forslag.js` (ny) – `tegnForslag(tilstand, el)`.
- `web/js/main.js` – kobler inn seksjon 3 i `tegn`.
- `web/js/tekster.js` – tittel, typenavn, «Knyttet til:» og tom-tekst.
- `web/css/app.css` – `suggestion-card` og `kicker` med eksisterende tokens.
- `app/ki/prompts.py` – forslagsregler og `PROMPTVERSJON = "p2"`; `tests/unit/versjonshasher.json`.
- Tester: `tests/unit/test_pipeline.py`, `tests/unit/test_prompts.py`, `tests/api/test_analyse.py`, ny `tests/browser/test_forslag.py`, `tests/browser/test_lagring.py` (injeksjon).
- `README.md` (status og funksjoner), `deferred-work.md`, `epic-2-context.md` (ny, sammendrag).

## Tasks & Acceptance

**Execution:**
- [x] Prompt p2 og hash, med en test som finner de tre reglene i forslagsdelen.
- [x] Pipeline-tester for AC 1 gjennom `behandle_rasvar`, der de eksisterende modelltestene ikke dekker (`["K1","K9"]`, manglende `krav_ider`, `type: null`).
- [x] API-test: `cv_grunnlag` og verdien finnes ikke i svarteksten; rekkefølgen er modellens.
- [x] Seksjon 3: HTML, renderer, tekster, CSS.
- [x] Playwright: kortene (rekkefølge, kicker, tittel, brødtekst, «Knyttet til»), tom-tilstand, bare lesing, skjult i S0, beholdt ved feilet ny analyse.
- [x] Injeksjonstesten utvidet til forslag og begrunnelse (R11 fra 1.8; søknadsutkast gjenstår til 2.2).
- [x] README, `deferred-work.md`, `issues.md`, sesjonslogg.

**Acceptance Criteria:** Akseptansekriteriene i epics.md for Story 2.1 gjelder ordrett.

## Design Notes

**Beslutningspunkter (anbefaling først):**
1. **Prompt:** legg reglene inn eksplisitt og bump til `p2` (anbefalt). Ingen formelle evalueringskjøringer finnes ennå, så ingen data blir ugyldige. Alternativ: behold `p1` og la dagens tekst («Foreslå aldri å legge til noe som ikke står i CV-teksten», «Listen kan være tom») stå. Den dekker ikke «reelt behov» og «oppdiktede kvalifikasjoner» ordrett.
2. **Kicker:** teksten er «Fremhev/Omformuler/Flytt», og CSS (`text-transform: uppercase`) viser FREMHEV osv. (anbefalt, leses riktig av skjermlesere). Alternativ: store bokstaver i selve teksten.
3. **Dobbel id i `krav_ider`:** vis hver kravtekst én gang i første forekomsts rekkefølge (anbefalt). Alternativ: vis som modellen sendte, eller gjør det til `ufullstendig_svar` (skjemaendring, krever godkjenning).
4. **`epic-2-context.md`:** filen fantes ikke. Den er laget som et kort sammendrag i `implementation-artifacts` etter mønsteret fra Epic 1 (ikke et planleggingsdokument).

**Markup:** kortene er `<li>` i en `<ul>`, med kicker som `<p>`, tittel som `<h3>` (navigerbar som overskrift, som gruppene i seksjon 2), brødtekst og «Knyttet til» som `<p>`.

**Utenfor:** maskinell kontroll av `cv_grunnlag` (arkitektur: Deferred), måling av om forslagene bygger på CV-en (Epic 4), seksjon 4 (2.2).

## Verification

**Commands:**
- `uv run --offline --locked --no-sync pytest` og `pytest --nf` – alt grønt uten nøkkel og nett.
- `uv run --offline --locked --no-sync ruff check` og `ruff format --check`; `git diff --check`.
- `git diff --quiet 842e56d -- pyproject.toml uv.lock _bmad-output/planning-artifacts`.

**Manual checks:** ingen ekte KI-kall.

**Godkjenning (2026-12-12):** beslutningspunkt 1–3 godkjent som anbefalt.

**Faktisk arbeidsrekkefølge (steg 3):** prompt `p2` og hash med test, pipeline-tester (AC 1), API-test (AC 3), seksjon 3 (HTML, tekster, CSS, `render/forslag.js`, `main.js`), nettlesertester og utvidet injeksjonstest, deretter README og dokumentasjon. Ingen produksjonskode i backend er endret utover prompten; valideringen fra Story 1.2 var allerede riktig, og alle nye backendtester besto ved første kjøring.

## Review Findings (steg 4, 2026-12-12)

Tre read-only-agenter: AC/arkitektur/UX, sikkerhet/personvern og testkvalitet/dokumentasjon. Ingen høye funn. R1–R9 er godkjent og rettet:

- [x] **R1 (middels):** rekkefølgetestene i pipeline og API brukte data som allerede var alfabetiske. Nå brukes tre forslag med typene omformuler, flytt, fremhev og tekstene B, C, A, som avslører sortering på type, tekst, kravid og omvendt rekkefølge.
- [x] **R2 (middels):** kickeren lå utenfor `<h3>`. Nå er den en `<span class="kicker">` inne i overskriften, foran tittelen, på samme linje som i mockupen, og tittelen er fet. Bare eksisterende tokens brukes.
- [x] **R3 (middels):** testen av feilet ny analyse sjekker nå at seksjon 3 er synlig og at porten ble kalt to ganger.
- [x] **R4 (lav):** `typenavn` bruker `Object.hasOwn`. `harAnalyseform` i `api.js` krever riktig form på hvert forslag. Et ugyldig svar gir `server_utilgjengelig`, og forrige resultat beholdes (testet). `state.js` er fortsatt eneste sted tilstanden endres.
- [x] **R5 (lav):** `analyseFullfort` lagrer bare `type`, `krav_ider`, `forslag` og `begrunnelse`.
- [x] **R6 (lav):** de gyldige grunnsvarene for begge skjemaene kontrolleres før de negative variantene. Nye tester: manglende `forslag` og `begrunnelse`, seksjon 3 i S1, feilet første analyse, og bytte mellom kort og tom liste.
- [x] **R7 (lav):** injeksjonsteksten har fått med `</cv>`.
- [x] **R8 (lav):** prompttesten søker bare i forslagsdelen.
- [x] **R9 (lav):** README-avsnittet om utviklingsserveren er oppdatert. Klassen for korttittelen har fått eget navn (`forslag-korttittel` og `forslag-korttekst`). Injeksjonspunktet fra 1.8 er åpnet igjen til Story 2.2.

**Oppdaget under rettingen:**
- En dobbel funksjonsdeklarasjon i `api.js` stoppet alle sidene. Nettlesertestene fanget den, og den er rettet.
- Ny analyse etter et utkast ber om svar uten utkast. Testene for ny analyse bruker derfor mocksvar uten `soknadsutkast`. Uten dette ville S1-testen bestått av feil grunn.
