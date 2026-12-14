# Epic 4 Context: Etterprøvbar evaluering av KI-kvaliteten

<!-- Compiled from planning artifacts. Edit freely. Regenerate with compile-epic-context if planning docs change. -->

> Sammendrag til bruk under implementering. Ved motstrid gjelder de godkjente planleggingsdokumentene (PRD, ARCHITECTURE-SPINE.md og AC-ene i `epics.md`) foran denne fila.

## Goal

Ingrid skal kunne sammenligne ekte KI-svar med en fasit som er laget manuelt på forhånd, og lese en ærlig resultattabell der hver vurdering kan etterprøves mot faste regler. Epicen leverer formatene, fasiten, et evalueringsskript med forsøkslogg og budsjettkontroll, den formelle evalueringen og ekte lagrede svar til demomodus. Først da er FR-15 oppfylt.

## Stories

- Story 4.1: Format for fasit, evalueringsskjema og resultattabell
- Story 4.2: Fasit T1–T6 (manuelt arbeid, Syvert)
- Story 4.3: Evalueringsskript med forsøkslogg og budsjettkontroll
- Story 4.4: Klargjøring for formell evaluering med separate utviklingseksempler
- Story 4.5: Formell evaluering og ærlig resultattabell
- Story 4.6: Ekte lagrede svar til demomodus

## Requirements & Constraints

- **Evalueringsreglene er låst** før evalueringen og endres ikke etter at resultatene er sett:
  - Koblingen mellom KI-krav og fasitkrav er én til én, med faste regler for sammenslått, oppsplittet, duplikat, ekstra og oppdiktet.
  - SM-4 og SM-5 er andeler av de *funnede* kravene, rundes ikke av, og krever minst 0,80.
  - Er ingen krav funnet, er andelene ikke vurderbare, og kjøringen er ikke bestått.
  - En kjøring er bestått når SM-1–SM-7 alle er oppfylt. En testkombinasjon er bestått når alle kjøringene av den er bestått. Evalueringen er samlet bestått når T1–T5 alle er bestått. T6 rapporteres separat.
- **Manuell faglig vurdering:** Syvert lager fasiten selv, uavhengig av KI-svar, og vurderer KI-svarene manuelt. Hjelpeskript gjør bare mekaniske beregninger og kildekontroll. KI vurderer aldri KI-svar.
- **Hver vurdering** føres i evalueringsskjemaet med kort begrunnelse, også delkriteriene i SM-6 (a, b og c) og SM-7 (a og b). Gruppen har ett medlem, så uavhengig dobbeltvurdering er ikke mulig. Det rapporteres som begrensning.
- **Fasiten** angir annonsekravene med forventet kravtype og status, og hvert reelt forbedringsbehov som annonsekrav pluss CV-passasje.
- **Resultattabellen** oppgir modell, promptversjon og dato. Den rapporterer per testkombinasjon og per kjøring:
  - funnede krav, og antall ekstra, dupliserte og oppdiktede krav
  - andel riktig kravtype
  - andel riktig status i rått svar og etter validering
  - ugyldige kildehenvisninger, og hvor mange appen fanget opp
  - oppdiktede kvalifikasjoner
  - antall forsøk og tekniske feil
  - bestått, ikke bestått eller ikke gjennomført

  T1–T5 og T6 står adskilt. Tabellen viser også variasjon mellom kjøringene, tidligere evalueringer og kjente begrensninger. Den beste kjøringen velges aldri ut, og kjøringene slås ikke sammen til et gjennomsnitt.
- **Kjøringer:** tre per testkombinasjon, med én som reserveplan. Reserveplanen besluttes og loggføres før første formelle kjøring, aldri ut fra resultatene. En kjøring får høyst tre forsøk i alt, og nye forsøk gis bare ved tekniske feil.
- **Budsjett:** 200 kr gjelder samlet API-forbruk i hele prosjektet og nullstilles aldri. Forventet kostnad i verste tilfelle kontrolleres før hvert forsøk. Er budsjettet brukt opp, stoppes evalueringen, og resten registreres som ikke gjennomført.
- **Formelle testkombinasjoner og utviklingseksempler holdes adskilt:** T1–T6 er reservert for den formelle evalueringen. Utviklingskall og justering av prompten bruker separate, fiktive utviklingseksempler i `data/utviklingseksempler/`. Fasiten må være ferdig og committet før første formelle kjøring.
- **Ingen ekte KI-kall** uten Syverts eksplisitte godkjenning. Automatiske tester bruker aldri nøkkel eller nett.

## Technical Decisions

- **Mapper:**
  - `data/fasit/` (T1–T6, bare for evalueringen)
  - `eval/` (evalueringsskript, `lag_demofiler.py`, `logg/forsok.jsonl`, evalueringsskjema og resultattabell)
  - `data/lagrede-svar/` (genereres fra loggen)
- **Atskillelse:** Fasiten leses bare av evalueringen og sendes aldri til modellen. `app/` og `web/` leser eller nevner aldri `data/fasit/` eller `data/utviklingseksempler/`, og dette er testet.
- **Byte for byte:** Filene i `data/` lagres uendret (`-text`), leses som UTF-8, og en test feiler hvis de inneholder `\r`. SHA-256 beregnes over UTF-8-bytene.
- **Forsøksloggen** `eval/logg/forsok.jsonl` får bare nye linjer. Posttypene er `plan`, `startforbruk`, `forsok` og `stopp`. Ukjente verdier skrives som `"ukjent"`. `utfall` settes av `behandle_rasvar`.
- **Én evaluering** gjelder én kombinasjon av modell, promptversjon, skjemaversjon og modellinnstillinger. Resultater fra ulike evalueringer slås aldri sammen, og tidligere evalueringer beholdes og rapporteres.
- **Kodeverdiene:**
  - kravtype: `skal_krav`, `onsket_kvalifikasjon`
  - status: `dekket`, `ikke_oppgitt`, `mangler`
  - forslagstype: `fremhev`, `omformuler`, `flytt`
  - versjoner i dag: skjemaversjon `v1`, promptversjon `p2`
  - `cv_grunnlag` finnes i råsvaret og er til evalueringen av SM-6 (b)
- **Bare analyse med utkast evalueres.** Promptene for ny analyse og nytt utkast evalueres ikke, og det oppgis som kjent begrensning.
- **Foreløpig modell:** `claude-haiku-5-5`, `max_tokens=8000`, tenking av. Innstillingene låses før den formelle evalueringen. Budsjettkursen er 12 kr/USD, som er en antakelse.

## Cross-Story Dependencies

- **4.1 → 4.2:** Formatet committes etter Syverts godkjenning, før fasiten lages.
- **4.5 krever** ferdig og committet fasit (4.2) og låste innstillinger (4.4).
- **4.6 krever** forsøk fra den formelle evalueringen. Demovisningen fra Epic 3 regnes ikke som levert før det finnes ekte lagrede svar.
- **Testen for T1–T6** i demomodus aktiveres når de første lagrede svarene finnes.
