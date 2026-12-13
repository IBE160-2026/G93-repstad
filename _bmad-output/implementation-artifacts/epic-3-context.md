# Epic 3 Context: Demomodus – sensor prøver hele flyten uten nøkkel

<!-- Compiled from planning artifacts. Edit freely. Regenerate with compile-epic-context if planning docs change. -->

> Sammendrag til bruk under implementering. Ved motstrid gjelder de godkjente planleggingsdokumentene (brief, PRD, ARCHITECTURE-SPINE.md, DESIGN.md, EXPERIENCE.md og AC-ene i `epics.md`) foran denne fila.

## Goal

Ingrid starter appen uten nøkkel og ser T1–T6 med lagrede svar i samme visning, tydelig merket, uten KI-kall og uten kostnad. Får Emma nøkkelen avvist, kan hun selv velge demomodus. Epicen gjør demomodus **teknisk ferdig** og tester den med konstruerte demofiler i `tests/mockdata/`. FR-15 rapporteres ikke som oppfylt før Epic 4 har laget ekte lagrede svar.

## Stories

- Story 3.1: Fiktive testdata T1–T6 (U-10, U-8, NFR-1, PF-16)
- Story 3.2: Oppstart og merking av demomodus
- Story 3.3–3.5: valg av testkombinasjon, lagrede svar og integritet (se `epics.md`)
- Story 3.6: Bytte til demomodus etter E2

Rekkefølge: 3.1 → 3.2 → 3.3 → 3.4 → 3.5 → 3.6.

## Bindende regler som berører Epic 3

- **Testsettet (brief, PRD §3):** CV1–CV5 og A1–A5 gir grunnsettet T1–T5: god match, delvis match, svak match, relevant erfaring formulert annerledes, og kort CV. T6 er språkscenarioet: CV1 med den engelske annonsen A6 og norsk resultat. T6 rapporteres separat.
- **NFR-1, PF-16:** bare fiktive data. KI kan lage utkast til CV-er og annonser, men Syvert kontrollerer og godkjenner dem. Ingen ekte CV-er, heller ikke gruppemedlemmenes egne.
- **NFR-10, PF-16, Story 4.2:** fasiten lager Syvert manuelt, uavhengig av KI-svar. Den ligger i `data/fasit/` og er ikke en del av Epic 3.
- **PF-17, Story 4.4:** T1–T6 brukes ikke til utviklingskall eller justering av prompten. Utviklingseksemplene ligger separat i `data/utviklingseksempler/`.
- **AD-17:** `data/testdata/testkombinasjoner.json` er eneste kilde for `id`, `tittel`, `beskrivelse`, `sprakscenario`, `cv_fil` og `annonse_fil`. `tekster.js` har ingen tekst om testkombinasjonene. `app/demo` leser aldri `data/fasit/`.
- **AD-16:** filene i `data/` lagres byte for byte (`data/** -text`), leses med `encoding="utf-8"`, og en test feiler hvis en fil i `data/` inneholder `\r`. SHA-256 beregnes over UTF-8-bytene.
- **AD-14, U-8:** lengdegrensene (foreløpige: 300 tegn CV, 200 tegn annonse, høyst 15 000) kontrolleres mot de ferdige testdataene, særlig CV5. Grensene endres ikke uten godkjenning.
- **AD-20:** `Testkombinasjon` til nettleseren er `{id, tittel, beskrivelse, sprakscenario, cv, annonse, tilgjengelig}` (Story 3.2 og senere).
- **Ekte KI-kall:** ikke i automatiske tester. Demomodus gjør ingen kall (FR-16).

## UX (EXPERIENCE.md)

- Seksjon 1 i demomodus: radioknapper T1–T6 med tittel og beskrivelse fra `testkombinasjoner.json`. T6 er merket som språkscenario.
- Låste felt med den fiktive CV-teksten og annonseteksten.
