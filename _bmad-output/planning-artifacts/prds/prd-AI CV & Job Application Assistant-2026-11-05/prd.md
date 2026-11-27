---
title: "AI CV & Job Application Assistant – PRD"
status: final
created: 2026-11-05
updated: 2026-11-27
---

# PRD: AI CV & Job Application Assistant

## 0. Document Purpose

Denne PRD-en beskriver hva MVP-en av AI CV & Job Application Assistant skal gjøre. Leserne er gruppen, faglærer og sensor i IBE160, og de neste stegene i BMAD-flyten: UX, arkitektur og epics og stories. Den bygger på den reviderte Product Brief (`brief.md`, commit `be54fba`) og faglærerens tilbakemelding, og gjentar dem ikke. Product Brief oppdateres ikke; PRD-en og beslutningsloggen dokumenterer hvordan kravene er videreutviklet fra briefen.

Begrepene i ordlisten (§3) brukes nøyaktig i hele dokumentet. Brukerreisene (UJ-1 og UJ-2) er hypotetiske. Funksjonskravene (FR-1–FR-22), de tverrgående kravene (NFR-1–NFR-23) og suksessmålene (SM-1–SM-10, SM-C1–SM-C5) har faste nummer, slik at stories, tester og evaluering kan vise til dem. Foreløpige verdier er merket «foreløpig». Uavklarte spørsmål er samlet i §9 med eier og fase, og avklarte spørsmål står som beslutninger i §9.1. Bekreftede antakelser står i §10. Hver NFR er merket `[app]` (krav til applikasjonen), `[leveranse]` (krav til det som leveres i repoet) eller `[prosess]` (krav til hvordan arbeidet gjøres). Beslutningene bak dokumentet er ført i `.memlog.md` i samme mappe. Revisjonen etter faglærerens tilbakemelding 2026-11-12 og opphavet til tall og terskler er dokumentert i `oppfolging-tilbakemelding-prd.md`. Teknologi, leverandør og modell velges i arkitekturfasen.

## 1. Vision

AI CV & Job Application Assistant hjelper nyutdannede med å tilpasse CV og søknad til en konkret stillingsannonse. Utgangspunktet er det brukeren faktisk har skrevet i CV-en. Brukeren limer inn CV-tekst og annonsetekst. Appen viser hvilke annonsekrav CV-en dekker, hvilke som ikke er oppgitt, og hvilke CV-en viser at mangler. Den gir begrunnede CV-forbedringsforslag og et søknadsutkast som brukeren kontrollerer, redigerer og kopierer.

Det som skiller appen fra en generell KI-chat, er sporbarhet. Hvert dekkede annonsekrav har en kildehenvisning til CV-teksten som applikasjonen selv kontrollerer, og appen dikter ikke opp kvalifikasjoner. Appen gir ingen samlet match-score, men en konkret og etterprøvbar oversikt over annonsekrav, status og kildehenvisninger. Brukeren skal kunne stole på at det appen sier om bakgrunnen hennes, står i CV-en, og selv vurdere resten.

Behovet er en hypotese. Det er ikke bekreftet gjennom brukerundersøkelser. Prosjektet dokumenterer derfor ikke tidsbesparelse, jobbintervjuer eller jobbresultater. Det evaluerer funksjonalitet og KI-kvalitet på et kontrollert, fiktivt testsett, og om appen kan kjøres og etterprøves av andre.

## 2. Target User

### 2.1 Jobs To Be Done

*Antatte behov hos målgruppen. Dette er hypoteser, ikke resultater av brukerundersøkelser.*

- **Funksjonelt:** Se raskt hvilke krav i en stillingsannonse CV-en min dekker, og hva som ikke kommer frem.
- **Funksjonelt:** Få et søknadsutkast for akkurat denne stillingen som jeg kan redigere, i stedet for å starte fra blankt ark.
- **Emosjonelt:** Være trygg på at det jeg sender inn, er sant, og at verktøyet ikke har pyntet på erfaringen min.
- **Kontekstuelt:** Jeg søker min første relevante jobb, er usikker på hva arbeidsgivere legger vekt på, og har en generell CV.

**Sekundær bruker:** Sensor og faglærer i IBE160 skal kunne kjøre appen, prøve kjerneflyten og etterprøve testing og evaluering uten nøkkel eller kostnad (UJ-2).

### 2.2 Non-Users (v1)

- **Erfarne arbeidstakere med lang karriere:** De kan bruke appen, men flyten og testsettet er ikke laget for dem.
- **Arbeidsgivere og rekrutterere:** Appen vurderer ikke kandidater og rangerer ikke søkere.
- **De som trenger søknad eller grensesnitt på engelsk:** Stillingsannonsen kan være på engelsk, men resultatet er på norsk.
- **De som vil ha ferdig formatert CV eller lagre arbeid mellom økter.**

### 2.3 Key User Journeys

*Brukerreisene er hypotetiske og laget for å beskrive den tiltenkte flyten. De bygger ikke på dokumentert brukerforskning.*

- **UJ-1. Emma tilpasser CV og søknad til en juniorstilling innen økonomi.**
  - **Persona og kontekst:** Emma (24) er nyutdannet med bachelorgrad i økonomi og administrasjon og søker sin første relevante jobb. Hun har en generell CV, men er usikker på hva hun bør fremheve for akkurat denne stillingen.
  - **Utgangspunkt:** Hun har CV-en i Word og har funnet en stillingsannonse på FINN. Appen kjører lokalt på maskinen hennes med hennes egen API-nøkkel i lokal konfigurasjon (vanlig modus, jf. kjøremodellen i §5.4). Hun åpner den i nettleseren uten å logge inn.
  - **Flyt:**
    1. Emma kopierer CV-teksten og annonseteksten inn i hvert sitt felt og starter analysen.
    2. Appen viser kravanalysen: hvert annonsekrav er merket som skal-krav eller ønsket kvalifikasjon og har status dekket, ikke oppgitt eller mangler. Dekkede annonsekrav viser kildehenvisningen, altså teksten fra CV-en som dekker annonsekravet.
    3. Under kravanalysen får hun relevante og begrunnede CV-forbedringsforslag, hvert knyttet til et annonsekrav, og et søknadsutkast som hun begynner å redigere.
    4. Et annonsekrav står som ikke oppgitt. Emma innser at et relevant studieprosjekt mangler i CV-en, legger det inn i CV-teksten og kjører analysen på nytt.
    5. Kravanalysen og CV-forbedringsforslagene oppdateres. Søknadsutkastet hennes beholdes og merkes «Basert på forrige analyse». Hun velger selv når et nytt søknadsutkast skal genereres.
  - **Høydepunkt:** Emma ser hvilke av kvalifikasjonene hennes som faktisk er dokumentert i CV-en, og hva hun kan forbedre, uten at appen har funnet på erfaring hun ikke har.
  - **Avslutning:** Hun kontrollerer søknadsteksten, kopierer den og tar den med videre til søknaden. Ingenting lagres i appen når hun lukker økten.
  - **Grensetilfelle:** Hvis Emma bare limer inn noen få linjer av CV-en, viser appen en melding om at teksten er for kort til å analysere, med minstegrensen og nåværende lengde, i stedet for et resultat (FR-2).

  **Funksjoner reisen krever:**
  - Ta imot innlimt CV-tekst og annonsetekst og starte en analyse (steg 1) → FR-1, FR-3, FR-22
  - Hente ut annonsekrav med kravtype og status og vise kildehenvisning for dekkede annonsekrav (steg 2) → FR-4, FR-5, FR-6, FR-7
  - Gi CV-forbedringsforslag knyttet til annonsekrav, bare der det finnes et reelt forbedringsbehov (steg 3) → FR-8
  - Lage et redigerbart og kopierbart søknadsutkast (steg 3 og avslutning) → FR-9
  - Kjøre ny analyse som beholder søknadsutkastet og merker det «Basert på forrige analyse», og la brukeren selv generere nytt søknadsutkast (steg 4–5) → FR-10, FR-11
  - Avvise for kort input med en melding som oppgir feltet og grensen (grensetilfelle) → FR-2
  - Ikke lagre eller logge innholdet (avslutning) → FR-20, FR-21

- **UJ-2. Ingrid, sensor i IBE160, kjører og prøver appen uten API-nøkkel.**
  - **Persona og kontekst:** Ingrid er sensor i IBE160 og vurderer del 1 av mappen. Hun skal kontrollere at appen gjør det briefen og PRD-en beskriver, at den er testet, og at den kan kjøres etter README. Hun har ingen API-nøkkel, ingen konto hos KI-tjenesten og ingen tilgang til gruppens tjenester. Hun bruker tid på flere innleveringer og vil raskt se om appen virker.
  - **Utgangspunkt:** Hun har klonet repoet fra GitHub til sin egen maskin. Kjøretidsmiljøet README-en oppgir (velges i arkitekturfasen), er installert eller kan installeres gratis (bekreftet antakelse, §10). Hun oppretter ingen `.env`-fil.
  - **Flyt:**
    1. Ingrid følger README: hun installerer avhengigheter og starter appen med kommandoene som står der, uten å oppgi noen API-nøkkel.
    2. Appen starter i demomodus. Et tydelig merke forteller at hun ser lagrede svar for fiktive eksempler, og at analyse av egen tekst krever API-nøkkel.
    3. Hun velger testkombinasjon T1 (god match) fra en liste. Den fiktive CV-teksten og annonseteksten vises, og hun starter analysen.
    4. Appen viser de lagrede svarene i samme visning som i vanlig modus: kravanalyse med kravtype, status og kildehenvisning, CV-forbedringsforslag og et søknadsutkast hun kan redigere og kopiere. Visningen oppgir kjøringsnummer, modell, promptversjon og dato for de lagrede svarene.
    5. Hun prøver T3 (svak match) og T5 (kort CV med lite informasjon) for å se hvordan appen viser annonsekrav med status mangler og ikke oppgitt. Til slutt prøver hun T6, der stillingsannonsen er på engelsk og resultatet på norsk.
    6. Hun kjører de automatiske testene med kommandoen i README. De bruker kontrollerte mock-data og består uten API-nøkkel og uten nettverkstilgang til KI-tjenesten. README sier tydelig at testene viser at funksjonaliteten virker, ikke at KI-analysen er korrekt.
  - **Høydepunkt:** Ingrid får sett hele kjerneflyten uten nøkkel, konto eller kostnad. Hun kan sammenligne de lagrede KI-svarene med den separate, kontrollerte fasiten i repoet.
  - **Avslutning:** Hun har kjørt appen og testene etter README og kan vurdere funksjonalitet, design og testing. Kvaliteten på KI-analysen vurderer hun ut fra resultattabellen fra evalueringen, der grunnsettet T1–T5 og språkscenarioet T6 er rapportert hver for seg.
  - **Grensetilfeller:**
    - **Egen tekst i demomodus:** Hvis Ingrid prøver å lime inn egen tekst, analyserer appen den ikke. Den forklarer at demomodus bare støtter de forhåndsdefinerte testkombinasjonene, og viser hvor README forklarer vanlig modus.
    - **Ugyldig nøkkel:** Hvis det finnes en API-nøkkel som ikke virker, krasjer ikke appen. Den viser en feilmelding om at nøkkelen ble avvist, og tilbyr brukeren å gå til demomodus (FR-18). Appen bytter ikke automatisk uten å informere brukeren, og demomodus er tydelig merket også når den er valgt på denne måten.
    - **Uten nett:** Demomodus gjør ingen kall til KI-tjenesten, så den virker også uten nettverkstilgang etter at avhengighetene er installert.

  **Funksjoner reisen krever:**
  - Starte i demomodus når API-nøkkel mangler, uten feil og uten ekstra oppsett (steg 1–2) → FR-12, NFR-14
  - Merke demomodus tydelig så lenge den er aktiv, uansett hvordan den ble startet (steg 2, grensetilfelle) → FR-13
  - La brukeren velge en testkombinasjon og vise den fiktive CV-teksten og annonseteksten (steg 3) → FR-14
  - Vise lagrede svar i samme visning og med samme funksjoner som i vanlig modus, med kjøringsnummer, modell, promptversjon og dato (steg 4–5) → FR-15
  - Ikke gjøre kall til den eksterne KI-tjenesten i demomodus (grensetilfelle) → FR-16
  - Avvise analyse av egen tekst i demomodus med forklaring og henvisning til README (grensetilfelle) → FR-17
  - Håndtere en ugyldig API-nøkkel og tilby overgang til demomodus etter brukerens valg (grensetilfelle) → FR-18
  - Repoet har README, `.env.example`, fiktive testdata, separat kontrollert fasit, lagrede svar og resultattabell (steg 1, 6 og avslutning) → NFR-15, NFR-16, NFR-11
  - Automatiske tester kjøres uten API-nøkkel med mock-data og dokumenterer funksjonalitet, ikke KI-kvalitet (steg 6) → NFR-9, SM-8

## 3. Glossary

*Alle seksjoner bruker disse begrepene nøyaktig. I forklarende tekst brukes «stillingsannonse» om selve annonsen; «annonsetekst» er navnet på inputfeltet og teksten som limes inn i det. Ordlisten forutsetter ingen teknologivalg utover det briefen har bestemt; resten avgjøres i arkitekturfasen.*

**Input og analyse**
- **CV-tekst** — Teksten brukeren limer inn fra sin CV. Én per analyse.
- **Annonsetekst** — Inputfeltet for stillingsannonsen og teksten som limes inn i det. Stillingsannonsen kan være på norsk eller engelsk. Én per analyse.
- **For kort input** — CV-tekst eller annonsetekst under minimumslengden i FR-2. Gir en melding som oppgir feltet og grensen, i stedet for en analyse.
- **Analyse** — Én behandling som ut fra én CV-tekst og én annonsetekst gir en kravanalyse og CV-forbedringsforslag, og et søknadsutkast dersom økten ikke allerede har et.
- **Ny analyse** — En analyse brukeren kjører etter å ha endret CV-teksten eller annonseteksten i samme økt. Erstatter kravanalysen og CV-forbedringsforslagene. Et eksisterende søknadsutkast beholdes, redigert eller ikke.
- **Økt** — Perioden appen er åpen i nettleseren. Applikasjonen lagrer ikke CV-tekst, annonsetekst eller analyseresultater permanent; alt forsvinner når økten avsluttes. Eventuell behandling eller lagring hos KI-tjenesten er et eget forhold som omtales i personvernkravene.

**Resultater**
- **Annonsekrav** — Ett krav eller én kvalifikasjon hentet ut av stillingsannonsen. Hvert annonsekrav har nøyaktig én kravtype og én status.
- **Kravtype** — Enten *skal-krav* (stillingsannonsen stiller det som krav) eller *ønsket kvalifikasjon* (stillingsannonsen ønsker det, men krever det ikke).
- **Status** — Én av tre verdier per annonsekrav:
  - *dekket*: CV-teksten inneholder opplysninger som oppfyller annonsekravet.
  - *ikke oppgitt*: CV-teksten sier ingenting som avgjør om annonsekravet er oppfylt. Fravær av opplysninger gir alltid *ikke oppgitt*.
  - *mangler*: CV-teksten dokumenterer eksplisitt at annonsekravet ikke er oppfylt, for eksempel bachelorgrad der stillingsannonsen krever master. Brukes aldri bare fordi opplysninger mangler.
- **Kildehenvisning** — Et ordrett utdrag av CV-teksten som begrunner statusen *dekket*. Påkrevd for hvert dekket annonsekrav.
- **Kravanalyse** — Listen over alle annonsekrav i én analyse, med kravtype, status og eventuell kildehenvisning.
- **CV-forbedringsforslag** — Et begrunnet forslag om å fremheve, omformulere eller flytte innhold som allerede står i CV-teksten. Knyttet til minst ett annonsekrav. Gis bare der det finnes et reelt forbedringsbehov.
- **Søknadsutkast** — Et utkast til søknadstekst på norsk for stillingen i stillingsannonsen. Kan redigeres og kopieres. Beholdes ved ny analyse, redigert eller ikke, og merkes da «Basert på forrige analyse» til brukeren selv genererer et nytt søknadsutkast.
- **Oppdiktet kvalifikasjon** — Utdanning, erfaring eller ferdighet i et CV-forbedringsforslag eller søknadsutkast som ikke står i CV-teksten. Aldri tillatt.

**Moduser**
- **Vanlig modus** — Appen kjører med gyldig API-nøkkel og analyserer CV-tekst og annonsetekst brukeren limer inn, ved hjelp av KI-tjenesten.
- **Demomodus** — Appen viser lagrede svar for de forhåndsdefinerte testkombinasjonene T1–T6, uten API-nøkkel og uten kall til KI-tjenesten. Alltid tydelig merket. Analyserer ikke egen tekst.
- **KI-tjeneste** — Den eksterne språkmodelltjenesten som brukes i vanlig modus. Tilbys av en *KI-leverandør*. Leverandør og modell velges i arkitekturfasen. Faglig tekst bruker «KI». Produktnavnet og grensesnittekstene i UX-designet («AI-tjenesten») beholder «AI» og betyr det samme.
- **API-nøkkel** — Nøkkelen til KI-tjenesten. Oppgis i lokal konfigurasjon som ikke committes; repoet har en eksempelfil uten nøkkel.

**Testing og evaluering**
- **Testkombinasjon** — Én fiktiv CV og én fiktiv stillingsannonse med tilhørende fasit. Grunnsettet er T1–T5 (CV1–CV5 med A1–A5). T6 er språkscenarioet: CV1 med den engelske stillingsannonsen A6 og norsk resultat. T6 rapporteres separat.
- **Fasit** — Det gruppen på forhånd og manuelt har kontrollert for en testkombinasjon: annonsekravene, forventet kravtype og status, og hvert reelt forbedringsbehov angitt som annonsekrav pluss CV-passasje. Hentes aldri fra KI-svar.
- **Lagret svar** — Det første gyldige og fullstendige KI-svaret fra evalueringen av én testkombinasjon, lagret med kjøringsnummer, modell, promptversjon og dato. Gyldig og fullstendig betyr at svaret kan tolkes fullstendig og oppfyller forventet datastruktur (jf. FR-19). Svaret velges ikke ut i etterkant fordi det gir et bedre inntrykk. Brukes i demomodus. Er ikke fasit. Et gyldig og fullstendig svar trenger ikke ha bestått evalueringen.
- **Mock-data** — Kontrollerte, konstruerte svar som brukes i automatiske tester for å teste funksjonaliteten uten KI-tjenesten. Dokumenterer ikke at KI-analysen er korrekt.
- **Evaluering** — Manuell kontroll av rå KI-svar for hver testkombinasjon mot fasiten og reglene i §8.1, i vanlig modus med en gitt modell. Skilles alltid fra automatiske tester (NFR-9).
- **Kjøring** — Ett uavhengig KI-svar på én testkombinasjon i evalueringen. Et *forsøk* er ett kall (§8.1).
- **Funnet annonsekrav** og **oppdiktet annonsekrav** — Definert i §8.1.
- **Evalueringsskjema** — Skjemaet der hver vurdering i evalueringen føres med kort begrunnelse, slik at den kan etterprøves.
- **Resultattabell** — Dokumentasjon av evalueringen i repoet (NFR-11).

## 4. Features

### 4.1 Innliming og start av analyse

**Description:** Brukeren limer inn CV-tekst og annonsetekst i hvert sitt felt og starter en analyse. Realiserer UJ-1 steg 1 og grensetilfellet med for kort input.

#### FR-1: Innliming av CV-tekst og annonsetekst

Brukeren kan lime inn CV-tekst og annonsetekst i to separate felt og starte en analyse i vanlig modus. Realiserer UJ-1.

**Consequences (testable):**
- Analysen kan bare startes når begge feltene har tekst.
- Mens analysen pågår, vises en lasteindikator, og analysen kan ikke startes på nytt samtidig.
- Innlimt tekst blir stående i feltene etter analysen, slik at brukeren kan endre den og kjøre ny analyse.

#### FR-2: For kort input

Systemet avviser for kort input med en melding i stedet for å analysere. Realiserer UJ-1 (grensetilfelle).

**Consequences (testable):**
- CV-tekst under 300 tegn eller annonsetekst under 200 tegn, regnet uten mellomrom i start og slutt, er for kort input. Grensene er foreløpige.
- Ved for kort input sendes ingenting til KI-tjenesten. Meldingen oppgir hvilket felt som er for kort, minstegrensen og nåværende antall tegn, og sier at ingenting er sendt.
- Tomt felt behandles som for kort input.
- Automatiske tester verifiserer oppførselen rett under og rett over hver grense.
- Ingen av de fiktive CV-ene eller stillingsannonsene i testsettet, heller ikke den korte CV5, avvises av grensene. Dette kontrolleres når testdataene er laget.

#### FR-3: Maksimal lengde

Systemet begrenser lengden på CV-tekst og annonsetekst for å holde kostnaden per analyse lav. Støtter UJ-1 (steg 1) og kostnadsrammen (NFR-7, NFR-8).

**Consequences (testable):**
- Maksimalt 15 000 tegn per felt. Grensen er foreløpig.
- Tekst over grensen avvises med en melding som oppgir feltet, grensen og hvor mange tegn som må kortes ned, og som sier at ingenting er sendt. Teksten kuttes ikke uten at brukeren vet det.
- Automatiske tester verifiserer oppførselen rett under og rett over grensen.

**Notes:** Grensen vurderes i arkitektur- og implementeringsfasen opp mot valgt modell, API-kostnad og de reelle testdataene.

### 4.2 Kravanalyse

**Description:** Systemet henter ut annonsekravene fra stillingsannonsen, gir hvert annonsekrav kravtype og status, og begrunner statusen *dekket* med kildehenvisning. Realiserer UJ-1 steg 2.

#### FR-4: Uttrekk av annonsekrav med kravtype

Systemet henter ut annonsekravene fra annonseteksten og gir hvert annonsekrav nøyaktig én kravtype: skal-krav eller ønsket kvalifikasjon. Realiserer UJ-1.

**Consequences (testable):**
- Hvert annonsekrav har nøyaktig én kravtype.
- Skal-krav og ønskede kvalifikasjoner vises tydelig adskilt eller merket, slik at brukeren ser hvilke som er skal-krav.
- **Uttrekk og kravtype måles hver for seg** i evalueringen: alle fasitkrav funnet og 0 oppdiktede annonsekrav (SM-3), og minst 80 % riktig kravtype (SM-5). Product Brief har ingen kravtype-terskel, fordi kravtype ble innført i PRD-arbeidet. Reglene står i §8.1.

#### FR-5: Klassifisering av status

Systemet gir hvert annonsekrav nøyaktig én status: dekket, ikke oppgitt eller mangler. Realiserer UJ-1 (steg 2).

**Consequences (testable):**
- *Mangler* brukes bare når CV-teksten eksplisitt dokumenterer at annonsekravet ikke er oppfylt. Fravær av opplysninger gir *ikke oppgitt*. Fasiten for testsettet inneholder annonsekrav av begge slag, og evalueringen kontrollerer dette skillet.
- **Status måles for seg** i evalueringen: minst 80 % riktig status blant funnede annonsekrav (SM-4). Andelen dokumenterer ikke at alle annonsekrav er funnet (SM-3). Status etter applikasjonens validering rapporteres i tillegg (NFR-11), men avgjør ikke bestått.

#### FR-6: Kildehenvisning for dekkede annonsekrav

Hvert annonsekrav med status *dekket* viser en kildehenvisning: et ordrett utdrag av CV-teksten. Realiserer UJ-1 (steg 2).

**Consequences (testable):**
- Systemet kontrollerer automatisk at kildehenvisningen finnes ordrett i CV-teksten. Forskjeller i mellomrom og linjeskift, også tabulator og hardt mellomrom, godtas. Tegn som er kanonisk ekvivalente i Unicode, regnes som samme tegn, for eksempel «é» lagret som ett tegn eller som «e» med påsatt aksent (NFC-normalisering). Dette gjelder bare kanonisk ekvivalente tegn. Alle andre tekstlige forskjeller, også store/små bokstaver, tegnsetting, omskriving og oversettelse, gir ikke ordrett treff.
- Kildehenvisningen vises slik den står i CV-teksten, uten omskriving eller oversettelse.
- Et annonsekrav der kildehenvisningen ikke kan bekreftes, presenteres aldri som dekket. Det får status *ikke oppgitt* og en tydelig advarsel om at kildehenvisningen ikke kunne bekreftes. Den ugyldige henvisningen vises ikke som dokumentasjon.
- I evalueringen skilles det mellom rått KI-svar og resultatet etter applikasjonens validering. En ugyldig kildehenvisning i det rå KI-svaret teller som feil i evalueringen av KI-kvalitet (sjekkliste punkt 2), også når applikasjonen oppdager den. Antallet ugyldige kildehenvisninger som applikasjonen fanget opp, rapporteres i resultattabellen.
- Automatiske tester med mock-data verifiserer at en kildehenvisning som ikke finnes i CV-teksten, blir oppdaget, og at en kildehenvisning som bare skiller seg i mellomrom, linjeskift eller Unicode-representasjon av kanonisk ekvivalente tegn, godtas.

#### FR-7: Stillingsannonse på engelsk

Systemet analyserer en stillingsannonse på engelsk og leverer kravanalyse, CV-forbedringsforslag og søknadsutkast på norsk. Realiserer UJ-2 (steg 5, T6).

**Consequences (testable):**
- T6 (CV1 + A6) evalueres etter de samme reglene som grunnsettet (§8.1) og rapporteres separat.
- Kildehenvisninger er fortsatt ordrette utdrag av CV-teksten. De oversettes ikke.

### 4.3 CV-forbedringsforslag

**Description:** Systemet gir begrunnede CV-forbedringsforslag om hvordan innhold som allerede står i CV-teksten kan fremheves, omformuleres eller flyttes. Realiserer UJ-1 steg 3.

#### FR-8: CV-forbedringsforslag

Systemet gir CV-forbedringsforslag der det finnes et reelt forbedringsbehov. Realiserer UJ-1 (steg 3).

**Consequences (testable):**
- Hvert CV-forbedringsforslag er knyttet til minst ett annonsekrav, har en kort begrunnelse og har én type: fremhev, omformuler eller flytt (jf. ordlisten).
- Ingen CV-forbedringsforslag inneholder en oppdiktet kvalifikasjon (sjekkliste punkt 4, SM-1).
- Der fasiten viser et reelt forbedringsbehov, gir systemet et relevant CV-forbedringsforslag etter kriteriene i SM-6 (sjekkliste punkt 5). Der fasiten ikke viser noe behov, er det ikke en feil at det ikke gis CV-forbedringsforslag.

**Notes:** Typen samsvarer med ordlisten og forslagskortene i UX-designet. Typen er obligatorisk, og reservevisningen uten type er fjernet fra UX-designet (§9.1 B-8).

### 4.4 Søknadsutkast og ny analyse

**Description:** Systemet lager et søknadsutkast på norsk som brukeren kan redigere og kopiere. Ved ny analyse beholdes søknadsutkastet, og brukeren bestemmer selv når et nytt skal genereres. Realiserer UJ-1 steg 3–5 og avslutningen.

#### FR-9: Søknadsutkast

Systemet lager et søknadsutkast på norsk ved første analyse i økten. Realiserer UJ-1 (steg 3 og avslutning).

**Consequences (testable):**
- Søknadsutkastet gjelder stillingen i stillingsannonsen og inneholder ingen oppdiktet kvalifikasjon (sjekkliste punkt 4 og 6). Det vurderes i evalueringen (SM-1, SM-7).
- Brukeren kan redigere søknadsutkastet direkte og kopiere hele teksten med én handling (automatiske tester, SM-8).

#### FR-10: Ny analyse beholder søknadsutkastet

Brukeren kan kjøre ny analyse etter å ha endret CV-teksten eller annonseteksten. Realiserer UJ-1 steg 4–5.

**Consequences (testable):**
- Kravanalysen og CV-forbedringsforslagene erstattes med resultatene fra den nye analysen.
- Et eksisterende søknadsutkast, redigert eller ikke, beholdes uendret og merkes «Basert på forrige analyse».
- Automatiske tester med mock-data verifiserer begge punktene.

#### FR-11: Generere nytt søknadsutkast

Brukeren kan selv velge å generere et nytt søknadsutkast basert på siste analyse. Realiserer UJ-1 (steg 5).

**Consequences (testable):**
- Har brukeren redigert søknadsutkastet manuelt, ber systemet om bekreftelse før det blir erstattet. Avbryter brukeren, beholdes søknadsutkastet uendret.
- Mens genereringen pågår, vises en lasteindikator, og ny generering kan ikke startes samtidig.
- Lykkes genereringen, erstatter det nye søknadsutkastet det gamle, og merket «Basert på forrige analyse» fjernes.
- Feiler genereringen, beholdes det eksisterende søknadsutkastet uendret, med eventuelt merke. Feilmeldingen følger FR-19 og sier at utkastet er beholdt. Avvises API-nøkkelen, gjelder FR-18.
- Er CV-teksten eller annonseteksten endret etter siste analyse, får brukeren vite at det nye søknadsutkastet bygger på teksten fra siste analyse.
- Automatiske tester med mock-data verifiserer bekreftelse, vellykket generering, at merket forsvinner, og at søknadsutkastet beholdes ved feil.

**Notes:** I vanlig modus gir generering av nytt søknadsutkast et ekstra kall til KI-tjenesten og dermed en ekstra kostnad.

### 4.5 Demomodus

**Description:** Uten API-nøkkel viser appen lagrede svar for de forhåndsdefinerte testkombinasjonene T1–T6, slik at sensor og andre kan prøve hele flyten uten nøkkel, konto eller kostnad. Realiserer UJ-2.

#### FR-12: Oppstart i demomodus

Systemet starter i demomodus når API-nøkkel mangler. Realiserer UJ-2 steg 1–2.

**Consequences (testable):**
- Uten API-nøkkel starter appen uten feil og uten annet oppsett enn det README beskriver.
- Automatiske tester verifiserer at appen velger demomodus når API-nøkkel mangler.

#### FR-13: Merking av demomodus

Systemet merker demomodus tydelig så lenge den er aktiv. Realiserer UJ-2 steg 2.

**Consequences (testable):**
- Merket er synlig på alle skjermbilder i demomodus, også når demomodus er valgt etter feil med API-nøkkelen (FR-18).
- Merket forteller at resultatene er lagrede svar for fiktive eksempler, og at analyse av egen tekst krever vanlig modus og API-nøkkel.

#### FR-14: Valg av testkombinasjon

Brukeren kan velge en av testkombinasjonene T1–T6 i demomodus. Realiserer UJ-2 steg 3 og 5.

**Consequences (testable):**
- Listen viser T1–T6 med en kort beskrivelse av situasjonen. T6 er merket som språkscenario (engelsk stillingsannonse, norsk resultat).
- Når en testkombinasjon er valgt, vises den fiktive CV-teksten og annonseteksten.

#### FR-15: Visning av lagrede svar

Systemet viser lagrede svar i samme visning og med samme funksjoner som i vanlig modus, med unntakene under. Realiserer UJ-2 steg 4–5.

**Consequences (testable):**
- Kravanalyse, CV-forbedringsforslag og søknadsutkast vises på samme måte som i vanlig modus. Kontrollen av kildehenvisninger (FR-6) gjelder også lagrede svar.
- Det eksisterende søknadsutkastet kan redigeres og kopieres.
- Visningen oppgir kjøringsnummer, modell, promptversjon og dato for det lagrede svaret og kaller det ikke fasit.
- Ny analyse og generering av nytt søknadsutkast er deaktivert, med en tydelig forklaring om at funksjonene krever vanlig modus og API-nøkkel.
- Automatiske tester verifiserer at hver av T1–T6 har et lagret svar som kan vises, og at ny analyse og nytt søknadsutkast er deaktivert.
- Finnes det etter evalueringen ikke noe gyldig og fullstendig lagret svar for en testkombinasjon, viser demomodus testkombinasjonen som utilgjengelig og henviser til resultattabellen. Det lages ikke nye svar utenfor evalueringen. FR-15 er da ikke oppfylt for den testkombinasjonen, og mangelen rapporteres som en begrensning i resultattabellen og README.

#### FR-16: Ingen kall til KI-tjenesten i demomodus

Systemet gjør ingen kall til KI-tjenesten i demomodus. Realiserer UJ-2 (grensetilfelle).

**Consequences (testable):**
- Automatiske tester verifiserer at det ikke gjøres noe kall til KI-tjenesten i demomodus.
- Demomodus virker uten nettverkstilgang etter at avhengighetene er installert.

#### FR-17: Skrivebeskyttede felt i demomodus

Feltene for CV-tekst og annonsetekst er skrivebeskyttet i demomodus. Realiserer UJ-2 (grensetilfelle).

**Consequences (testable):**
- Brukeren kan ikke endre teksten i feltene i demomodus.
- Grensesnittet forklarer at demomodus bare støtter de forhåndsdefinerte testkombinasjonene, og viser hvor README forklarer vanlig modus.

### 4.6 Feilhåndtering mot KI-tjenesten

**Description:** Feil mot KI-tjenesten skal aldri krasje appen eller slette det brukeren har lagt inn. Realiserer UJ-2 (grensetilfelle) og beskytter UJ-1.

#### FR-18: Ugyldig API-nøkkel

Systemet håndterer en API-nøkkel som avvises av KI-tjenesten. Realiserer UJ-2.

**Consequences (testable):**
- Feilmeldingen sier at KI-tjenesten avviste API-nøkkelen, og viser hvor README forklarer hvordan nøkkelen rettes. Den har et valg for å gå til demomodus og et valg for å lukke meldingen.
- Meldingen sier at innlimt tekst og eventuelle resultater ikke tas med hvis brukeren går til demomodus. Lukker brukeren meldingen, beholdes teksten og resultatene uendret.
- Appen går ikke over i demomodus før brukeren har valgt det. Når brukeren velger det, er demomodus merket som i FR-13.
- Automatiske tester med mock-data verifiserer melding, tilbud og at det ikke byttes modus automatisk.

#### FR-19: Andre feil fra KI-tjenesten

Systemet håndterer tidsavbrudd, nettverksfeil, kvote- eller kostnadsgrenser og KI-svar som ikke kan tolkes. Støtter UJ-1 (beskytter teksten og resultatene ved feil under analyse).

**Consequences (testable):**
- Feilmeldingen oppgir feiltypen (tidsavbrudd, nettverksfeil, kvote- eller kostnadsgrense, eller ufullstendig svar), sier at teksten og eventuelle tidligere resultater er beholdt, og har et valg for å prøve igjen.
- CV-teksten, annonseteksten og eventuelle tidligere resultater, også søknadsutkastet, beholdes uendret.
- Et KI-svar som ikke kan tolkes fullstendig, eller som ikke oppfyller forventet datastruktur, behandles som feil. Ufullstendige resultater vises ikke som en fullført analyse.
- Automatiske tester med mock-data verifiserer hver feiltype, også et ufullstendig KI-svar.

### 4.7 Personvern i applikasjonen

**Description:** Applikasjonen lagrer ikke CV-tekst, annonsetekst eller resultater permanent, og brukeren får vite at tekst sendes til KI-tjenesten. Hvordan KI-leverandøren behandler data, omtales i personvernkravene, ikke her.

#### FR-20: Ingen permanent lagring

Applikasjonen lagrer ikke CV-tekst, annonsetekst eller analyseresultater permanent. Realiserer UJ-1 (avslutning).

**Consequences (testable):**
- Ingenting av dette lagres i database, i filer eller i nettleserens lagring.
- Når siden lastes på nytt eller lukkes, er innholdet borte.

**Notes:** Varsel før brukeren forlater siden med innhold er et tilleggsmål, ikke et MVP-krav, fordi nettlesere kan begrense slike varsler.

#### FR-21: Ingen logging av innhold

Applikasjonen skriver ikke CV-tekst, annonsetekst eller analyseresultater til egne logger. Støtter UJ-1 (avslutning).

**Consequences (testable):**
- Feilmeldinger og logger inneholder feiltype, men ikke innholdet brukeren har lagt inn.
- Automatiske tester verifiserer at en feil under analyse ikke skriver innholdet til loggen.

#### FR-22: Informasjon og bekreftelse før tekst sendes til KI-tjenesten

Brukeren får tydelig informasjon om at CV-teksten og annonseteksten sendes til en ekstern KI-tjeneste, og må aktivt bekrefte at informasjonen er lest før første analyse i vanlig modus. Støtter UJ-1 (steg 1).

**Consequences (testable):**
- Analysen kan ikke startes i vanlig modus før brukeren har bekreftet informasjonen.
- Informasjonen oppfordrer brukeren til å fjerne unødvendige personopplysninger, som telefonnummer, e-postadresse og adresse, før innliming.
- Bekreftelsen omtales som bekreftelse på at informasjonen er lest, ikke som juridisk samtykke etter GDPR.
- Informasjonen og bekreftelsen vises ikke i demomodus, der ingenting sendes.
- Bekreftelsen gjelder for resten av økten, men lagres ikke permanent (jf. FR-20).
- Automatiske tester verifiserer at analysen ikke kan startes før bekreftelsen er gitt.

## 5. Tverrgående krav og rammer

*Kravene gjelder hele applikasjonen. De beskriver hva som må oppfylles, ikke hvordan. Teknologi, leverandør og modell velges i arkitekturfasen.*

### 5.1 Personvern hos KI-leverandøren

- **NFR-1 Fiktive data** `[prosess]`**:** Utvikling, automatiske tester, evaluering og demomodus bruker bare fiktive data. Ingen ekte CV-er, heller ikke gruppemedlemmenes egne, legges i repoet.
- **NFR-2 Dokumentasjon av leverandør** `[leveranse]`**:** Når KI-tjenesten er valgt, dokumenteres følgende i arkitekturen og kortfattet i README, med henvisning til leverandørens egne vilkår:
  - hvilke data som sendes
  - om API-data brukes til modelltrening
  - hvor lenge data lagres hos leverandøren
  - hvor data behandles

  Står noe av dette ikke i vilkårene, skrives det at det er uavklart. Det skal ikke antas.
- **NFR-3 Utvalgskriterium** `[prosess]`**:** En leverandør som dokumenterer at API-data ikke brukes til modelltrening, foretrekkes, så langt det er forenlig med budsjettet (NFR-8).
- **NFR-4 Ingen juridiske påstander** `[leveranse]`**:** PRD, grensesnitt og README påstår ikke at løsningen er GDPR-kompatibel. Personvernvalgene beskrives som det de er: valg gjort i et studentprosjekt med fiktive testdata.

### 5.2 API-kostnad

- **NFR-5 Utvalgskriterium** `[prosess]`**:** KI-tjenesten velges med mål om lavest mulig kostnad, helst en rimelig modell eller et gratisnivå.
- **NFR-6 Kall bare der det trengs** `[prosess]`**:** Under utvikling og i automatiske tester brukes mock-data. Reelle kall skjer bare ved manuell prøving i vanlig modus og ved evaluering. Demomodus gjør ingen kall (FR-16).
- **NFR-7 Begrensede kall** `[app]`**:** Lengden på input er begrenset (FR-3). Hver analyse og hver generering av nytt søknadsutkast gir et avgrenset antall kall, som fastsettes i arkitekturen.
- **NFR-8 Budsjett og kostnadsoverslag** `[prosess]`**:** Budsjettrammen er 200 kr for gruppens API-kostnader til utvikling (manuell prøving i vanlig modus) og evaluering, alle forsøk medregnet. Abonnement på KI-baserte utviklingsverktøy og kostnader for andre som kjører appen med egen nøkkel (§5.4), er ikke med. Når modell er valgt, dokumenteres et overslag over kostnad per analyse og for en full evaluering (NFR-13). Hva som skjer hvis budsjettet ikke strekker til under evalueringen, står i §8.1 (B-4).

### 5.3 Testing og kvalitetssikring

- **NFR-9 To nivåer som rapporteres hver for seg** `[leveranse]`**:**
  1. **Automatiske tester med mock-data** verifiserer funksjonaliteten (FR-1–FR-22) og kan kjøres uten API-nøkkel og uten nettverk.
  2. **Evaluering av KI-kvalitet** kontrollerer rå KI-svar for hver testkombinasjon mot fasiten etter reglene i §8.1.

  Beståtte automatiske tester presenteres aldri som dokumentasjon på at KI-analysen er korrekt.
- **NFR-10 Fasit først** `[prosess]`**:** Fasiten for hver testkombinasjon lages og kontrolleres manuelt før evalueringen kjøres. Den hentes aldri fra KI-svar. Fasiten angir annonsekravene med kravtype og status, og hvert reelt forbedringsbehov som annonsekrav pluss CV-passasje (SM-6).
- **NFR-11 Resultattabell** `[leveranse]`**:** Resultattabellen oppgir modell, promptversjon og dato og rapporterer per testkombinasjon og per kjøring:
  - om alle annonsekrav i fasiten er funnet, og antall ekstra, dupliserte og oppdiktede annonsekrav
  - andel riktig kravtype
  - andel riktig status i rått KI-svar, og i tillegg etter applikasjonens validering (FR-6)
  - antall ugyldige kildehenvisninger i rått KI-svar, og hvor mange applikasjonen fanget opp
  - antall oppdiktede kvalifikasjoner
  - antall forsøk, og eventuelle tekniske feil
  - bestått, ikke bestått eller ikke gjennomført etter reglene i §8.1

  T1–T5 og T6 rapporteres hver for seg (§8.1). Vurderingene bak tabellen føres i evalueringsskjemaet.
- **NFR-12 Ny evaluering ved endring** `[prosess]`**:** Evalueringen gjelder én kombinasjon av promptversjon og modell. Ved vesentlige endringer i prompt eller modell gjennomføres evalueringen på nytt, og de lagrede svarene i demomodus oppdateres slik at de samsvarer med den dokumenterte modellen og promptversjonen.
- **NFR-13 Gjentatte kjøringer** `[prosess]`**:** Hver testkombinasjon T1–T6 kjøres tre ganger uavhengig av hverandre, totalt 18 kjøringer. Resultatene rapporteres per kjøring, og variasjonen mellom kjøringene oppsummeres. Tre kjøringer viser om resultatene varierer i dette testsettet. De er ikke statistisk sikker dokumentasjon på modellens generelle kvalitet. Feil skjules ikke gjennom gjennomsnitt. Reserveplanen (én kjøring per testkombinasjon, besluttet før første evalueringskjøring) og stopp ved oppbrukt budsjett står i §8.1.

### 5.4 Kjørbarhet for sensor

**Kjøremodell:** I MVP kjøres appen lokalt. Vanlig modus krever at den som kjører appen, legger sin egen API-nøkkel i lokal konfigurasjon. Offentlig drift med gruppens nøkkel er utenfor scope (§7.5). Faglæreren har bekreftet at lokal kjøring er tilstrekkelig.

- **NFR-14 Uten nøkkel og konto** `[app]`**:** Appen kan klones, installeres og startes etter README uten API-nøkkel, betalte kontoer eller tilgang til gruppens tjenester. Den starter da i demomodus.
- **NFR-15 README** `[leveranse]`**:** README beskriver:
  - forutsetninger
  - installasjon og oppstart, lokalt
  - kjøring av automatiske tester
  - hva demomodus er
  - hvordan vanlig modus aktiveres med egen nøkkel
  - en tabell over miljøvariabler og API-nøkler: navn, om verdien er hemmelig, om den er påkrevd eller valgfri, og hvor nøkkelen hentes. Tabellen sier at appen kjører uten nøkler, i demomodus. De konkrete navnene settes i arkitekturen.
  - hvor testdata, fasit, lagrede svar og resultattabell ligger
  - at automatiske tester ikke dokumenterer KI-kvalitet
  - kjente begrensninger
- **NFR-16 Hemmeligheter og ryddighet** `[leveranse]`**:** API-nøkkelen committes ikke. Repoet har en eksempelfil uten nøkkel. Testdata, fasit og lagrede svar ligger i egne mapper, adskilt fra applikasjonskoden.
- **NFR-17 Verifisering før innlevering** `[prosess]`**:** Før innlevering følges README fra en ny klone på en maskin uten API-nøkkel. Det kontrolleres at installasjonen virker, at appen starter i demomodus, og at de automatiske testene består.

### 5.5 Generelle krav

- **NFR-18 API-nøkkel aldri i nettleseren** `[app]`**:** API-nøkkelen er aldri tilgjengelig i nettleseren eller i kode som sendes til nettleseren. Den tekniske løsningen bestemmes i arkitekturfasen.
- **NFR-19 Språk** `[app]`**:** Grensesnitt og resultater er på norsk bokmål.
- **NFR-20 Grunnleggende tilgjengelighet** `[app]`**:** Kjerneflyten kan brukes med tastatur. Felt har synlige etiketter, og status formidles med tekst og ikke bare med farge. Designmålet for kontrast i kjerneflyten er minst 4,5:1 for vanlig tekst og minst 3:1 for stor tekst, og kontrastforholdet kontrolleres med et kontrastverktøy. PRD-en og dokumentasjonen påstår ikke samsvar med WCAG 2.1 AA uten at det faktisk er kontrollert.
- **NFR-21 Plattform** `[app]`**:** Webapp som fungerer godt i oppdaterte nettlesere på datamaskin. Mobiltilpasning er ikke et MVP-krav.
- **NFR-22 Ventetid** `[app]`**:** Analyser kan ta tid, så lasteindikator vises (FR-1, FR-11). Etter 60 sekunder uten svar behandles kallet som tidsavbrudd (FR-19). Grensen er foreløpig og kan justeres i implementeringsfasen dersom testing viser behov for det.
- **NFR-23 Prompts og KI-kall samlet** `[app]`**:** Prompts og kall til KI-tjenesten samles på ett sted i koden, slik at modell og prompt kan byttes og evalueres samlet. Dette er tatt med fra briefen.

## 6. Non-Goals (Explicit)

- Appen er ikke en søkeordsoptimalisering for rekrutteringssystemer (ATS) og gir ingen samlet match-score. Den gir i stedet en konkret og etterprøvbar oversikt over annonsekrav, status og kildehenvisninger.
- Appen er ikke en generell chat. Den stiller ingen oppfølgingsspørsmål og tar ikke imot egne instruksjoner.
- Appen skriver aldri om kvalifikasjoner som ikke står i CV-teksten, heller ikke som forslag til hva brukeren «kunne ha».
- Appen er ikke en CV-bygger. Den lager ikke formatert CV og eksporterer ikke filer.
- Appen lagrer ikke brukerdata og har ingen kontoer.
- Appen lover ikke at brukeren får jobb eller intervju.
- PRD-en og appen er ikke en juridisk personvernvurdering.

## 7. MVP Scope

*Tre nivåer holdes adskilt: obligatoriske MVP-krav må være oppfylt, kvalitetsmål måles i evalueringen, og tilleggsmål og utvidelser skal ikke forsinke kjernefunksjonaliteten.*

### 7.1 Obligatoriske MVP-krav

- FR-1–FR-22.
- NFR-1–NFR-23, med unntak av det som er merket som tilleggsmål i 7.3.
- Testsett med T1–T5 som grunnsett og T6 som språkscenario, med separat kontrollert fasit.
- Lagrede svar for T1–T6 i demomodus.
- Automatiske tester med mock-data, gjennomført evaluering med resultattabell, og README.

**Leveranser** (jf. taggen `[leveranse]` i §5): applikasjonen og koden, README, testdata og fasit, lagrede svar, evalueringsskjema og resultattabell, og refleksjonsrapporten. Beslutningsloggene (`.memlog.md`), sesjonsloggene, evalueringsskjemaet og opphavstabellen i §10 er kildemateriale for refleksjonsrapportens drøfting av kritisk KI-bruk.

### 7.2 Kvalitetsmål

Kvalitetsmålene for KI-svarene er definert i §8 og måles i evalueringen. At evalueringen er gjennomført og rapportert ærlig, er et MVP-krav. Resultatet av evalueringen rapporteres slik det er, også når et mål ikke er nådd.

### 7.3 Tilleggsmål

Gjøres bare hvis de ikke forsinker de obligatoriske MVP-kravene:
- varsel før brukeren forlater siden med innhold (FR-20)
- mobiltilpasning (NFR-21)
- kontrollert samsvar med WCAG 2.1 AA (NFR-20)

### 7.4 Utvidelser etter MVP

Vurderes først når kjerneflyten er implementert og har bestått de avtalte testene. De er ikke krav til MVP.
1. **Opplasting av CV som PDF eller DOCX**, med uttrekk av tekst som brukeren kan kontrollere før analysen.
2. **Flere søknadsversjoner i samme økt**, slik at brukeren kan lage og sammenligne søknadsutkast.

### 7.5 Utenfor scope

- **Senere muligheter, ikke forpliktelser:**
  - automatiske oppfølgingsspørsmål
  - PDF-eksport
  - ferdig formatert CV
  - lagrede brukerprofiler og innlogging
  - grensesnitt og søknad på engelsk
  - offentlig publisering (valgfritt ifølge faglærer, for eksempel Vercel). Kostnad, misbruk og nøkkelhåndtering (NFR-18) må vurderes først. PRD-en antar ikke at det er kostnads- eller risikofritt.
- Analyse av egen tekst uten API-nøkkel.
- Offentlig drift av vanlig modus med gruppens API-nøkkel (§5.4).

### 7.6 Prioritering når tiden blir knapp

T1–T6 beholdes som planlagte testkombinasjoner. Hvis tiden ikke strekker til, kuttes det i denne rekkefølgen, før noe av kjernen røres:

| Rekkefølge | Kuttes | Konsekvens |
|---|---|---|
| 1 | Tilleggsmål (§7.3) | Ingen. De er ikke MVP-krav. |
| 2 | Utvidelser (§7.4) | Ingen. De er ikke MVP-krav. |
| 3 | Visuell finpuss utover de etablerte kravene i UX-designet | Designet blir enklere, men kravene i DESIGN.md og EXPERIENCE.md holdes. |
| Reserve | Én kjøring per testkombinasjon i stedet for tre, etter reglene i §8.1 | Variasjon mellom kjøringer kan ikke vises. |

**Beskyttet, kuttes ikke:** sporbarhet og kildevalidering (FR-6), ingen oppdiktede kvalifikasjoner (FR-8, FR-9, SM-1), demomodus (FR-12–FR-17), automatiske tester (NFR-9, SM-8) og nødvendig dokumentasjon (README, fasit, resultattabell). Kriteriet er at et kutt ikke skal svekke tesen om sporbarhet uten oppdikting.

### 7.7 Epic-kandidater

Foreløpig gruppering for epics og stories. Den endelige inndelingen gjøres i epic-fasen. Automatiske tester for hver FR skrives i samme epic som FR-en.

| Epic-kandidat | FR | NFR |
|---|---|---|
| E1 Innliming, validering og bekreftelse | FR-1, FR-2, FR-3, FR-22 | NFR-7, NFR-19, NFR-20, NFR-21 |
| E2 Kravanalyse og kildekontroll | FR-4, FR-5, FR-6, FR-7 | NFR-18, NFR-23 |
| E3 CV-forbedringsforslag og søknadsutkast | FR-8, FR-9, FR-10, FR-11 | – |
| E4 Demomodus | FR-12–FR-17 | NFR-14 |
| E5 Feilhåndtering og personvern | FR-18, FR-19, FR-20, FR-21 | NFR-4, NFR-22 |
| E6 Testdata, evaluering og leveranse | – | NFR-1–NFR-3, NFR-5, NFR-6, NFR-8–NFR-13, NFR-15–NFR-17 |

## 8. Success Metrics

*Målene gjelder evalueringen på det fiktive testsettet og de automatiske testene. De dokumenterer ikke tidsbesparelse, jobbintervjuer eller jobbresultater. Sjekklistepunktene viser til Product Brief. Bestått-regler og rapportering står i §8.1 og NFR-11.*

**Kvalitetsmål for KI-svar** *(evaluering av rått KI-svar, ikke automatiske tester)*

*Kritiske, uten toleranse:*

- **SM-1 Ingen oppdiktede kvalifikasjoner:** 0 oppdiktede kvalifikasjoner i CV-forbedringsforslag og søknadsutkast. Sjekkliste punkt 4. Validerer FR-8 og FR-9.
- **SM-2 Ingen ugyldige kildehenvisninger i rått KI-svar:** 0 kildehenvisninger i rått KI-svar som ikke finnes ordrett i CV-teksten. Antallet applikasjonen fanget opp, rapporteres i tillegg. Sjekkliste punkt 2. Validerer FR-6.

*Øvrige:*

- **SM-3 Uttrekk:** Alle annonsekrav i fasiten er funnet, og antallet oppdiktede annonsekrav er 0. Ekstra og dupliserte annonsekrav rapporteres, men påvirker ikke bestått. Sjekkliste punkt 1. Validerer FR-4.
- **SM-4 Status:** Statusen i rått KI-svar stemmer med fasiten for minst 80 % av de funnede annonsekravene. Antallet annonsekrav klassifisert som *mangler* der fasiten sier *ikke oppgitt*, rapporteres i tillegg. Sjekkliste punkt 3. Validerer FR-5.
- **SM-5 Kravtype:** Kravtypen i rått KI-svar stemmer med fasiten for minst 80 % av de funnede annonsekravene. Pragmatisk prosjektmål, ikke en validert grense. Validerer FR-4.
- **SM-6 CV-forbedringsforslag:** For hvert reelt forbedringsbehov i fasiten finnes minst ett CV-forbedringsforslag som (a) er knyttet til samme annonsekrav, (b) bygger på innhold som står i CV-teksten og (c) har en begrunnelse. Forslag uten forbedringsbehov i fasiten gir ikke ikke bestått, men telles (SM-C1). Sjekkliste punkt 5. Validerer FR-8.
- **SM-7 Søknadsutkast:** Søknadsutkastet er (a) skrevet på norsk bokmål (enkeltord og fagtermer fra stillingsannonsen er tillatt) og (b) nevner stillingstittelen fra stillingsannonsen, og arbeidsgiveren hvis den er oppgitt. Sjekkliste punkt 6. Validerer FR-9 og, for T6, FR-7. Redigering og kopiering hører under SM-8.

**Funksjonalitet og leveranse** *(automatiske tester og leveransekontroll, ikke KI-kvalitet)*

- **SM-8 Automatiske tester:** Alle automatiske tester består uten API-nøkkel og uten nettverk. Validerer den funksjonelle delen av FR-1–FR-22, også redigering og kopiering av søknadsutkastet. Dokumenterer funksjonalitet, ikke KI-kvalitet.
- **SM-9 Kjørbarhet:** Verifiseringen fra en ny klone (NFR-17) er gjennomført og bestått før innlevering. Validerer NFR-14–NFR-17.
- **SM-10 Kostnad:** Samlede API-kostnader, alle forsøk medregnet, rapporteres mot budsjettrammen (NFR-8).

**Motmål (skal ikke optimaliseres)**

- **SM-C1 Antall CV-forbedringsforslag:** Flere forslag er ikke bedre. Forslag uten reelt forbedringsbehov er støy. Motvekt til SM-6.
- **SM-C2 Andel annonsekrav med status dekket:** En høy andel ser bra ut, men kan bety at appen klassifiserer for mange annonsekrav som dekket. Motvekt til SM-4 og SM-2.
- **SM-C3 Beståtte mock-tester som mål på KI-kvalitet:** Mock-testene viser at koden virker, ikke at KI-svarene er riktige. Motvekt til SM-8.
- **SM-C4 Et overbevisende søknadsutkast:** En flytende tekst er ikke et mål hvis det går ut over faktagrunnlaget. Motvekt til SM-7, underordnet SM-1.
- **SM-C5 Beste kjøring eller gjennomsnitt:** Resultatet skal ikke se bedre ut ved å velge den beste kjøringen eller slå sammen kjøringer. Gjelder alle mål og de lagrede svarene i demomodus.

### 8.1 Evalueringsregler

*Hovedkilden for evalueringsreglene. Reglene er låst før evalueringen kjøres og endres ikke etter at resultatene er sett. De gjelder evalueringen av KI-kvalitet. Automatiske tester er et eget nivå (NFR-9).*

**Grunnlag.** Hver kjøring vurderes på rått KI-svar. Hver vurdering, også hvert delkriterium i SM-6 og SM-7, føres i evalueringsskjemaet med kort begrunnelse, slik at den kan etterprøves. Gruppen har ett medlem, så uavhengig dobbeltvurdering er ikke mulig. Derfor er reglene gjort så mekaniske som mulig, og begrensningen rapporteres.

**Kobling mellom KI-svar og fasit.**
- Et annonsekrav i fasiten er *funnet* når et annonsekrav i KI-svaret gjelder samme kvalifikasjon, også med annen ordlyd. Koblingen er én til én: hvert fasitkrav kobles til høyst ett annonsekrav i KI-svaret og omvendt.
- *Sammenslått krav* (ett annonsekrav i KI-svaret dekker to fasitkrav): bare det ene fasitkravet regnes som funnet. Det andre er ikke funnet.
- *Oppsplittet krav* (to annonsekrav i KI-svaret for ett fasitkrav): det første i KI-svarets rekkefølge kobles. Det andre telles som *ekstra*.
- *Duplikat* (samme annonsekrav flere ganger): det første kobles, og resten telles som *duplikat*.
- *Feilaktig identifisert annonseelement* (finnes i annonseteksten, men er ikke et annonsekrav i fasiten, for eksempel en arbeidsoppgave eller noe arbeidsgiveren tilbyr): telles som *ekstra*.
- *Oppdiktet annonsekrav* (uten grunnlag i annonseteksten): gir ikke bestått (SM-3). Begrunnelse: oppdiktede krav kan villede brukeren om arbeidsgiverens faktiske krav og svekker appens troverdighet og sporbarhet.
- Ekstra, dupliserte og oppdiktede annonsekrav rapporteres hver for seg (NFR-11). Ekstra og dupliserte påvirker ikke bestått.

**Beregning.**
- SM-4 = antall funnede annonsekrav med riktig status / antall funnede annonsekrav.
- SM-5 = antall funnede annonsekrav med riktig kravtype / antall funnede annonsekrav.
- Bare funnede annonsekrav inngår i nevneren. Andelene rundes ikke, og minst 0,80 kreves. Med få annonsekrav per testkombinasjon flytter ett avvik andelen mye (5 av 6 = 83 % er bestått, 4 av 6 = 67 % er ikke bestått). Det er en kjent begrensning.
- Er ingen fasitkrav funnet, beregnes ingen andel. SM-4 og SM-5 er da *ikke vurderbare*, og kjøringen er ikke bestått.

**Vurdering av SM-1 og SM-2.**
- SM-1: Hver påstand om utdanning, erfaring eller ferdighet i CV-forbedringsforslag og søknadsutkast må kunne pekes til CV-teksten. Uttrykk for motivasjon eller interesse for stillingen er tillatt. En personlig egenskap som framstilles som dokumentert ferdighet uten støtte i CV-teksten, telles som oppdiktet kvalifikasjon.
- SM-2: Applikasjonens egen kontroll fra FR-6 kjøres på rått KI-svar, og resultatet kontrolleres manuelt. Et annonsekrav med status dekket uten kildehenvisning, eller med tom kildehenvisning, i rått KI-svar telles som ugyldig kildehenvisning.

**Bestått.**
- En *kjøring* er bestått når SM-1–SM-7 alle er oppfylt.
- En *testkombinasjon* er bestått når alle kjøringene av den er bestått.
- Evalueringen er *samlet bestått* når T1–T5 alle er bestått.
- T6 vurderes etter de samme reglene og rapporteres separat. SM-1 og SM-2 gjelder også T6, og brudd på dem i T6 fremheves i den samlede rapporteringen.

**Tekniske feil og ugyldige svar.**
- Tidsavbrudd, nettverksfeil, kvote- eller kostnadsfeil og feil eller overbelastning hos KI-tjenesten (serverfeil) sier ikke noe om KI-kvaliteten. En kjøring får høyst tre forsøk i alt: det første forsøket og to nye.
- Alle forsøk loggføres med tidspunkt, feiltype og kostnad og regnes med i budsjettet (NFR-8, SM-10).
- Feiler alle tre forsøkene, registreres kjøringen som *ikke gjennomført*. Den telles som ikke bestått og rapporteres.
- Et KI-svar som ikke kan tolkes eller er ufullstendig (FR-19), teller som en kjøring som ikke er bestått. Det gis ingen nye forsøk, og svaret loggføres.

**Antall kjøringer og reserveplan (NFR-13).**
- Planen er tre kjøringer per testkombinasjon T1–T6.
- Gjør kostnad eller tid dette urealistisk, kan antallet reduseres til én kjøring per testkombinasjon. T1–T6 beholdes. Beslutningen begrunnes med tid eller kostnad, og den tas og loggføres før første evalueringskjøring, aldri ut fra resultater. Begrensningen dokumenteres i resultattabellen.
- Antallet planlagte kjøringer kan ikke reduseres etter at evalueringen har startet.

**Budsjett under evalueringen (NFR-8).**
- Forventet kostnad kontrolleres før hvert nytt API-forsøk.
- Tillater ikke gjenværende budsjett flere forsøk, stoppes evalueringen. Kjøringene som er gjennomført, beholdes og rapporteres. Resterende planlagte kjøringer registreres som *ikke gjennomført*.
- Mangler planlagte kjøringer av T1–T5 på grunn av budsjettstopp, kan den samlede evalueringen ikke erklæres bestått.
- Er alle planlagte kjøringer av T1–T5 gjennomført og bestått, men ikke T6, gjelder samlet bestått for T1–T5. T6 rapporteres separat som ikke gjennomført eller ufullstendig, og rapporten sier tydelig at den planlagte evalueringen ikke er fullført.
- Antall planlagte kjøringer kan heller ikke da reduseres i etterkant.

## 9. Open Questions

*Spørsmålene er ikke avklart og skal ikke behandles som beslutninger. Numrene er beholdt fra versjonen 2026-11-05. Spørsmål 1–5 og 8 er avklart og står i §9.1.*

| # | Spørsmål | Eier | Avklares |
|---|---|---|---|
| 6 | De foreløpige lengdegrensene i FR-2 og FR-3 må kontrolleres mot testdataene og modellen. | Gruppen | I arkitektur- og implementeringsfasen, når testdata og modell finnes |
| 7 | Skal det gjøres brukerutprøving med personer i målgruppen, slik Product Brief nevner som mulig? Det forutsettes ikke i PRD-en. | Gruppen | Etter at MVP-en virker |

### 9.1 Beslutninger

*Alle tatt av gruppen 2026-11-27 og ført i `.memlog.md`. B-1–B-7 ble tatt etter faglærerens tilbakemelding, B-8 og B-9 i arkitekturfasen (se arkitekturens `.memlog.md`). Innholdet står i kravene det vises til.*

| # | Beslutning | Se |
|---|---|---|
| B-1 | Kravtype-terskel 80 % (lukker §9 spm. 1) | SM-5, §8.1 |
| B-2 | Bestått-regler for kjøring, testkombinasjon og samlet evaluering (lukker §9 spm. 2) | §8.1 |
| B-3 | Samlet bestått gjelder T1–T5, T6 separat (lukker §9 spm. 3) | §8.1 |
| B-4 | Budsjettramme 200 kr og stopp ved oppbrukt budsjett (lukker §9 spm. 4) | NFR-8, §8.1 |
| B-5 | Lokal kjøring med egen nøkkel, ingen offentlig drift i MVP | §5.4, §7.5 |
| B-6 | Oppdiktede annonsekrav gir ikke bestått, mot KI-forslaget om bare å rapportere dem | SM-3, §8.1 |
| B-7 | «KI» i faglig tekst. Erstatter beslutningen 2026-11-05 om å beholde både AI og KI. | §3 KI-tjeneste |
| B-8 | Forslagstype er obligatorisk; reservevisningen uten type er fjernet fra UX-designet (lukker §9 spm. 8) | FR-8, EXPERIENCE.md |
| B-9 | KI-tjeneste: Anthropic Claude Haiku 5.5 (`claude-haiku-5-5`); OpenAI GPT-5.4 mini er bare dokumentert reserve. Kvaliteten avgjøres av evalueringen (lukker §9 spm. 5) | Arkitektur |

## 10. Assumptions Index

*Antakelser som er bekreftet av gruppen 2026-11-05:*

- §2.3 UJ-2: Kjøretidsmiljøet README oppgir, er installert eller kan installeres gratis.
- FR-22: Bekreftelsen av informasjonen gjelder resten av økten, men lagres ikke permanent.
- NFR-22: Etter 60 sekunder uten svar behandles kallet som tidsavbrudd. Grensen er foreløpig og kan justeres i implementeringsfasen.

### 10.1 Opphav til tall og terskler

Hvem som foreslo og besluttet hvert tall og hver terskel i PRD-en, med kilde, dato og hvordan tallet kontrolleres, står i `oppfolging-tilbakemelding-prd.md`, seksjonen «Opphav til tall og terskler».
