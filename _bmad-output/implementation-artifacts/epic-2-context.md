# Epic 2 Context: CV-forbedringsforslag og søknadsutkast som brukeren eier

<!-- Compiled from planning artifacts. Edit freely. Regenerate with compile-epic-context if planning docs change. -->

> Sammendrag til bruk under implementering. Ved motstrid gjelder de godkjente planleggingsdokumentene (PRD, ARCHITECTURE-SPINE.md, DESIGN.md, EXPERIENCE.md og AC-ene i `epics.md`) foran denne fila.

## Goal

Emma får begrunnede forslag knyttet til annonsekrav og et søknadsutkast hun kan redigere og kopiere. Ved ny analyse beholdes utkastet hennes, og hun bestemmer selv når et nytt skal lages. Skjemaene for forslag og utkast og prompten for første analyse finnes fra Story 1.2 og 1.6. Epic 2 lager visningen, utkastlogikken og det nye utkastkallet.

## Stories

- Story 2.1: CV-forbedringsforslag som forslagskort (FR-8, UX-DR14)
- Story 2.2: Søknadsutkast som kan redigeres og kopieres (FR-9)
- Story 2.3: Ny analyse beholder søknadsutkastet (FR-10)
- Story 2.4: Endepunkt for nytt søknadsutkast (FR-11)
- Story 2.5: Generere nytt søknadsutkast i grensesnittet (FR-11)

Rekkefølge: 2.1 → 2.2 → 2.3 → 2.4 → 2.5.

## Bindende regler som berører Epic 2

- **AD-7 (skjema):** `Forbedringsforslag` har `type` (fremhev, omformuler, flytt), `krav_ider` (minst én, må finnes i `krav`), `forslag`, `begrunnelse` og `cv_grunnlag`. Påkrevde tekstfelt må ha minst ett tegn som ikke er mellomrom. Brudd gir `ufullstendig_svar` for hele svaret.
- **AD-7 (rekkefølge):** krav vises i annonsens rekkefølge, forslag i modellens. Frontend sorterer aldri. Tom `forslag` er lovlig.
- **AD-20:** `Forslag` til nettleseren er `{type, krav_ider, forslag, begrunnelse}`. `cv_grunnlag` finnes bare i råsvaret (sporbarhet og SM-6 i evalueringen).
- **Utsatt i arkitekturen:** maskinell kontroll av `cv_grunnlag` mot CV-teksten.
- **AD-18:** tekst fra KI-svaret settes bare med `textContent`. Tilstanden har fast form; `utkast` har `generert_tekst`, `tekst` og `basert_paa_forrige_analyse`, og et eksisterende utkast overskrives aldri av en ny analyse.
- **Prompt:** endret innhold krever ny `PROMPTVERSJON` og hash i `tests/unit/versjonshasher.json`. Promptene for ny analyse og nytt utkast evalueres ikke formelt (U-6, kjent begrensning).
- **Ekte KI-kall:** ikke i automatiske tester. Første ekte kall krever egen godkjenning og avklart kreditt (PF-7).

## UX (EXPERIENCE.md, DESIGN.md)

- Seksjon 3 «CV-forbedringsforslag»: ett `suggestion-card` per forslag med blå venstrekant, kicker med type (store bokstaver), fet tittel, begrunnelse og «Knyttet til: <annonsekrav>» i liten, dempet tekst; flere krav kommaseparert. Kortene kan bare leses.
- Ingen forslag: «Ingen CV-forbedringsforslag for denne stillingsannonsen. Analysen fant ikke noe i CV-teksten som bør fremheves, omformuleres eller flyttes.» Det er ikke en feil.
- Seksjon 4 «Søknadsutkast»: redigerbart felt, kopiering og merke ved eldre utkast (2.2–2.5).

## Fra Epic 1 som gjelder videre

- Injeksjonstesten fra 1.8 skal utvides til forslag og begrunnelse (2.1) og søknadsutkast (2.2).
- Feil ved ny analyse beholder forrige resultat (1.7).
