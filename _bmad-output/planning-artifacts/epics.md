---
stepsCompleted: ['step-01-validate-prerequisites', 'step-02-design-epics', 'step-03-create-stories', 'step-04-final-validation']
inputDocuments:
  - '_bmad-output/planning-artifacts/prds/prd-AI CV & Job Application Assistant-2026-11-05/prd.md'
  - '_bmad-output/planning-artifacts/architecture/architecture-AI CV & Job Application Assistant-2026-11-27/ARCHITECTURE-SPINE.md'
  - '_bmad-output/planning-artifacts/ux-designs/ux-AI CV & Job Application Assistant-2026-11-11/DESIGN.md'
  - '_bmad-output/planning-artifacts/ux-designs/ux-AI CV & Job Application Assistant-2026-11-11/EXPERIENCE.md'
  - '_bmad-output/planning-artifacts/briefs/brief-AI CV & Job Application Assistant-2026-09-26/brief.md'
  - '_bmad-output/planning-artifacts/prds/prd-AI CV & Job Application Assistant-2026-11-05/oppfolging-tilbakemelding-prd.md'
  - '_bmad-output/planning-artifacts/architecture/architecture-AI CV & Job Application Assistant-2026-11-27/reviews/samlet-rapport.md'
  - '_bmad-output/planning-artifacts/architecture/architecture-AI CV & Job Application Assistant-2026-11-27/.memlog.md'
  - '.logs/syvert-moltu-repstad/issues.md'
  - 'Presiseringer fra emneansvarlig, mottatt 2026-12-09 (i samtalen)'
status: final
created: 2026-12-09
updated: 2026-12-09
---

# AI CV & Job Application Assistant – oppdeling i epics og stories

## Oversikt

Dette dokumentet deler kravene fra PRD-en, UX-designet (DESIGN.md og EXPERIENCE.md) og arkitekturen (ARCHITECTURE-SPINE.md) inn i epics og stories som kan implementeres.

**Kildeprioritet.** Ved avvik mellom dette dokumentet og kildene gjelder kildene. PRD-en eier krav-ID-ene og formuleringene, §8.1 i PRD-en er hovedkilden for evalueringsreglene, spine-en eier AD-1–AD-20, og EXPERIENCE.md eier tekster, tilstander og oppførsel. Kravtekstene under er gjengitt ordrett fra PRD-en. Konsekvensene er tatt med fordi de blir akseptansekriterier i stories. Dette dokumentet endrer ingen tidligere godkjente krav, terskler eller beslutninger.

**Merking.** Hvert krav er klassifisert slik:

| Merke | Betydning |
|---|---|
| **[O]** | Obligatorisk MVP-krav (PRD §7.1) |
| **[F]** | Foreløpig verdi eller antakelse. Kravet er obligatorisk, men tallet kan justeres etter reglene som er oppgitt. |
| **[U]** | Utsatt oppgave med ansvar, tidspunkt og lukkekriterium |
| **[V]** | Valgfri forbedring: tilleggsmål (§7.3), utvidelse (§7.4) eller arkitekturens «Deferred». Skal ikke forsinke [O]. |

## Kravoversikt

### Leveranseføringer fra emneansvarlig (LF)

Mottatt 2026-12-09. Føringene er eksterne og gjelder hele planen.

- **LF-1 Frist:** Innleveringsfristen er 15. desember 2026.
- **LF-2 Kodebasen bare på GitHub:** Kodebasen utgjør 70 % av karakteren og skal bare ligge på GitHub. Emneansvarlig oppretter automatisk en tag av repoet 15. desember. *(Vår tolkning: det som ikke er pushet når taggen lages, er ikke levert.)*
- **LF-3 Refleksjonsrapport:** Rapporten utgjør 30 % av karakteren og leveres som Markdown (.md) i WISEflow 15. desember. Den skal være personlig og skrevet med egne ord.
- **LF-4 Publisering:** Det er ikke nødvendig å publisere appen, og det gir ingen fordel i karakteren. Dette samsvarer med B-5 og §7.5.
- **LF-5 API-nøkler:** API-nøkler skal ikke lastes opp til GitHub. README skal dokumentere hvilke API-nøkler som trengs for lokal kjøring. Emneansvarlig bruker egne nøkler ved testing. Dette samsvarer med NFR-15, NFR-16 og AD-17.
- **LF-6 Prioritet:** Det viktigste er at applikasjonen fungerer korrekt i henhold til PRD-en.

### Prosjektføringer fra Syvert (PF)

Egne føringer og beslutninger, 2026-12-09. De er ikke krav fra emneansvarlig.

- **PF-1 Ambisjon:** Vi sikter mot karakter A.
- **PF-2 Arbeidsform:** Effektiv gjennomføring, realistisk omfang, målbare akseptansekriterier og sporbarhet mot PRD og arkitektur. Arbeidet er stegvis og dialogbasert, og Syvert godkjenner sentrale beslutninger. Ingen implementering, installasjon, kjøp av API-kreditt, commit eller push uten eksplisitt godkjenning.
- **PF-3 Internt tidsmål (A-5):** Kodebasen er ferdig og pushet **14. desember 2026**. Dette er vårt eget mål, ikke den offisielle fristen (LF-1).
- **PF-4 Kjøringer (A-1):** Hovedplanen er tre kjøringer per testkombinasjon, med én som reserveplan (NFR-13, §8.1). Det endelige valget dokumenteres før første formelle evaluering. Den vertikale skiven (U-2) prioriteres tidlig.
- **PF-5 Én KI-leverandør (A-2):** Anthropic er eneste implementerte leverandør. README dokumenterer tydelig `ANTHROPIC_API_KEY` og hvordan nøkkelen skaffes. Ingen ekstra KI-integrasjon, og vi venter ikke på avklaring fra emneansvarlig.
- **PF-6 Røyktest med ekte nøkkel (A-3):** Før innlevering, i tillegg til NFR-17, gjøres en manuell røyktest av vanlig modus med ekte API-nøkkel og fiktive data. Kostnaden inngår i det samlede API-budsjettet (NFR-8).
- **PF-7 API-kreditt (A-4):** Avklares tidlig i implementeringsfasen. Ingen kjøp uten Syverts eksplisitte godkjenning.
- **PF-8 Tidsfrister (A-6):** AD-11 beholdes: 60 s i backend og 70 s i frontend.
- **PF-9 uv (A-7):** uv kontrolleres og eventuelt oppdateres under den tekniske spiken (U-1), etter Syverts godkjenning.
- **PF-10 Refleksjonsrapport (A-8):** Syvert skriver rapporten selv, separat og med egne ord. Den er ikke en story, og KI skriver den ikke. Kildemateriale samles fortløpende (memlogger, sesjonslogger, evalueringsskjema, opphavstabeller U-9). Rapporten tas med som egen eksamensleveranse i den endelige leveransekontrollen. Internt mål: Syvert har et ferdig utkast innen **14. desember 2026**, slik at 15. desember brukes som buffer og til sluttkontroll.
- **PF-11 Fortløpende dokumentasjon:** README og relevant prosessdokumentasjon (memlogger, sesjonslogger) oppdateres i storyen som endrer det de beskriver. Epic 5 ferdigstiller og verifiserer dokumentasjonen, men starter den ikke.
- **PF-12 Personvernformuleringer:** All tekst om personvern (README, grensesnitt, dokumentasjon) skiller mellom (a) **appens lokale håndtering**: ingen permanent lagring, ingen logging av innhold og tilstand bare i nettleserens minne (FR-20, FR-21, AD-2, AD-12), og (b) **KI-leverandørens behandling og eventuelle oppbevaring** av data som sendes i vanlig modus, etter leverandørens vilkår og med uavklarte punkter merket som uavklarte (NFR-2, NFR-4, U-5).
- **PF-13 Tidsplan:** Rekkefølgen og dagsplanen i epic-listen er et foreløpig arbeidsestimat, ikke en garanti.
- **PF-14 Bekreftelse før alle KI-kall:** En gyldig personvernbekreftelse (FR-22) kontrolleres før **alle** nye KI-kall i vanlig modus: analyse, ny analyse, nytt søknadsutkast og «Prøv igjen». Høyst én KI-forespørsel pågår om gangen. *Merknad:* EXPERIENCE.md sier uttrykkelig bare at «Analyser»/«Analyser på nytt» deaktiveres når avkrysningen fjernes. For nytt utkast er dette en presisering Syvert besluttet 2026-12-09. Den gjennomføres uten å endre de godkjente UX-tekstene: det gjøres ikke noe kall, og den eksisterende hjelpeteksten om bekreftelse vises.
- **PF-15 Teknisk validering og KI-kvalitet:** Teknisk validering (skjema, kildekontroll, grenser) viser at et svar har riktig form og at sitatene finnes i CV-teksten. Den viser ikke at KI-generert innhold er faktisk riktig, relevant eller uten oppdikting. Det vurderes bare i evalueringen (NFR-9, SM-1–SM-7, SM-C3).
- **PF-16 Testdata og fasit:** KI kan lage utkast til de fiktive CV-ene og stillingsannonsene. Syvert kontrollerer og godkjenner dem. Fasiten lager Syvert manuelt og uavhengig av KI-svar (NFR-10). Testdata og fasit låses før formell evaluering (AD-17).
- **PF-17 Separate utviklingseksempler:** Kontrollerte utviklingskall og justering av prompten bruker separate, fiktive utviklingseksempler i `data/utviklingseksempler/`, ikke T1–T6. T1–T6 er reservert for formell evaluering. Ferdig og committet fasit (4.2) er obligatorisk før første formelle kjøring. Mappen er et tillegg til kildetreet i spine-en, er adskilt fra applikasjonskoden (NFR-16) og leses ikke av `app/`.

### Funksjonelle krav (FR) – 22 stk.

*Ordrett utdrag av PRD §4.1–§4.7 (prd.md linje 142–379). Bare overskriftsnivåene er senket.*

##### 4.1 Innliming og start av analyse

**Description:** Brukeren limer inn CV-tekst og annonsetekst i hvert sitt felt og starter en analyse. Realiserer UJ-1 steg 1 og grensetilfellet med for kort input.

###### FR-1: Innliming av CV-tekst og annonsetekst

Brukeren kan lime inn CV-tekst og annonsetekst i to separate felt og starte en analyse i vanlig modus. Realiserer UJ-1.

**Consequences (testable):**
- Analysen kan bare startes når begge feltene har tekst.
- Mens analysen pågår, vises en lasteindikator, og analysen kan ikke startes på nytt samtidig.
- Innlimt tekst blir stående i feltene etter analysen, slik at brukeren kan endre den og kjøre ny analyse.

###### FR-2: For kort input

Systemet avviser for kort input med en melding i stedet for å analysere. Realiserer UJ-1 (grensetilfelle).

**Consequences (testable):**
- CV-tekst under 300 tegn eller annonsetekst under 200 tegn, regnet uten mellomrom i start og slutt, er for kort input. Grensene er foreløpige.
- Ved for kort input sendes ingenting til KI-tjenesten. Meldingen oppgir hvilket felt som er for kort, minstegrensen og nåværende antall tegn, og sier at ingenting er sendt.
- Tomt felt behandles som for kort input.
- Automatiske tester verifiserer oppførselen rett under og rett over hver grense.
- Ingen av de fiktive CV-ene eller stillingsannonsene i testsettet, heller ikke den korte CV5, avvises av grensene. Dette kontrolleres når testdataene er laget.

###### FR-3: Maksimal lengde

Systemet begrenser lengden på CV-tekst og annonsetekst for å holde kostnaden per analyse lav. Støtter UJ-1 (steg 1) og kostnadsrammen (NFR-7, NFR-8).

**Consequences (testable):**
- Maksimalt 15 000 tegn per felt. Grensen er foreløpig.
- Tekst over grensen avvises med en melding som oppgir feltet, grensen og hvor mange tegn som må kortes ned, og som sier at ingenting er sendt. Teksten kuttes ikke uten at brukeren vet det.
- Automatiske tester verifiserer oppførselen rett under og rett over grensen.

**Notes:** Grensen vurderes i arkitektur- og implementeringsfasen opp mot valgt modell, API-kostnad og de reelle testdataene.

##### 4.2 Kravanalyse

**Description:** Systemet henter ut annonsekravene fra stillingsannonsen, gir hvert annonsekrav kravtype og status, og begrunner statusen *dekket* med kildehenvisning. Realiserer UJ-1 steg 2.

###### FR-4: Uttrekk av annonsekrav med kravtype

Systemet henter ut annonsekravene fra annonseteksten og gir hvert annonsekrav nøyaktig én kravtype: skal-krav eller ønsket kvalifikasjon. Realiserer UJ-1.

**Consequences (testable):**
- Hvert annonsekrav har nøyaktig én kravtype.
- Skal-krav og ønskede kvalifikasjoner vises tydelig adskilt eller merket, slik at brukeren ser hvilke som er skal-krav.
- **Uttrekk og kravtype måles hver for seg** i evalueringen: alle fasitkrav funnet og 0 oppdiktede annonsekrav (SM-3), og minst 80 % riktig kravtype (SM-5). Product Brief har ingen kravtype-terskel, fordi kravtype ble innført i PRD-arbeidet. Reglene står i §8.1.

###### FR-5: Klassifisering av status

Systemet gir hvert annonsekrav nøyaktig én status: dekket, ikke oppgitt eller mangler. Realiserer UJ-1 (steg 2).

**Consequences (testable):**
- *Mangler* brukes bare når CV-teksten eksplisitt dokumenterer at annonsekravet ikke er oppfylt. Fravær av opplysninger gir *ikke oppgitt*. Fasiten for testsettet inneholder annonsekrav av begge slag, og evalueringen kontrollerer dette skillet.
- **Status måles for seg** i evalueringen: minst 80 % riktig status blant funnede annonsekrav (SM-4). Andelen dokumenterer ikke at alle annonsekrav er funnet (SM-3). Status etter applikasjonens validering rapporteres i tillegg (NFR-11), men avgjør ikke bestått.

###### FR-6: Kildehenvisning for dekkede annonsekrav

Hvert annonsekrav med status *dekket* viser en kildehenvisning: et ordrett utdrag av CV-teksten. Realiserer UJ-1 (steg 2).

**Consequences (testable):**
- Systemet kontrollerer automatisk at kildehenvisningen finnes ordrett i CV-teksten. Forskjeller i mellomrom og linjeskift, også tabulator og hardt mellomrom, godtas. Tegn som er kanonisk ekvivalente i Unicode, regnes som samme tegn, for eksempel «é» lagret som ett tegn eller som «e» med påsatt aksent (NFC-normalisering). Dette gjelder bare kanonisk ekvivalente tegn. Alle andre tekstlige forskjeller, også store/små bokstaver, tegnsetting, omskriving og oversettelse, gir ikke ordrett treff.
- Kildehenvisningen vises slik den står i CV-teksten, uten omskriving eller oversettelse.
- Et annonsekrav der kildehenvisningen ikke kan bekreftes, presenteres aldri som dekket. Det får status *ikke oppgitt* og en tydelig advarsel om at kildehenvisningen ikke kunne bekreftes. Den ugyldige henvisningen vises ikke som dokumentasjon.
- I evalueringen skilles det mellom rått KI-svar og resultatet etter applikasjonens validering. En ugyldig kildehenvisning i det rå KI-svaret teller som feil i evalueringen av KI-kvalitet (sjekkliste punkt 2), også når applikasjonen oppdager den. Antallet ugyldige kildehenvisninger som applikasjonen fanget opp, rapporteres i resultattabellen.
- Automatiske tester med mock-data verifiserer at en kildehenvisning som ikke finnes i CV-teksten, blir oppdaget, og at en kildehenvisning som bare skiller seg i mellomrom, linjeskift eller Unicode-representasjon av kanonisk ekvivalente tegn, godtas.

###### FR-7: Stillingsannonse på engelsk

Systemet analyserer en stillingsannonse på engelsk og leverer kravanalyse, CV-forbedringsforslag og søknadsutkast på norsk. Realiserer UJ-2 (steg 5, T6).

**Consequences (testable):**
- T6 (CV1 + A6) evalueres etter de samme reglene som grunnsettet (§8.1) og rapporteres separat.
- Kildehenvisninger er fortsatt ordrette utdrag av CV-teksten. De oversettes ikke.

##### 4.3 CV-forbedringsforslag

**Description:** Systemet gir begrunnede CV-forbedringsforslag om hvordan innhold som allerede står i CV-teksten kan fremheves, omformuleres eller flyttes. Realiserer UJ-1 steg 3.

###### FR-8: CV-forbedringsforslag

Systemet gir CV-forbedringsforslag der det finnes et reelt forbedringsbehov. Realiserer UJ-1 (steg 3).

**Consequences (testable):**
- Hvert CV-forbedringsforslag er knyttet til minst ett annonsekrav, har en kort begrunnelse og har én type: fremhev, omformuler eller flytt (jf. ordlisten).
- Ingen CV-forbedringsforslag inneholder en oppdiktet kvalifikasjon (sjekkliste punkt 4, SM-1).
- Der fasiten viser et reelt forbedringsbehov, gir systemet et relevant CV-forbedringsforslag etter kriteriene i SM-6 (sjekkliste punkt 5). Der fasiten ikke viser noe behov, er det ikke en feil at det ikke gis CV-forbedringsforslag.

**Notes:** Typen samsvarer med ordlisten og forslagskortene i UX-designet. Typen er obligatorisk, og reservevisningen uten type er fjernet fra UX-designet (§9.1 B-8).

##### 4.4 Søknadsutkast og ny analyse

**Description:** Systemet lager et søknadsutkast på norsk som brukeren kan redigere og kopiere. Ved ny analyse beholdes søknadsutkastet, og brukeren bestemmer selv når et nytt skal genereres. Realiserer UJ-1 steg 3–5 og avslutningen.

###### FR-9: Søknadsutkast

Systemet lager et søknadsutkast på norsk ved første analyse i økten. Realiserer UJ-1 (steg 3 og avslutning).

**Consequences (testable):**
- Søknadsutkastet gjelder stillingen i stillingsannonsen og inneholder ingen oppdiktet kvalifikasjon (sjekkliste punkt 4 og 6). Det vurderes i evalueringen (SM-1, SM-7).
- Brukeren kan redigere søknadsutkastet direkte og kopiere hele teksten med én handling (automatiske tester, SM-8).

###### FR-10: Ny analyse beholder søknadsutkastet

Brukeren kan kjøre ny analyse etter å ha endret CV-teksten eller annonseteksten. Realiserer UJ-1 steg 4–5.

**Consequences (testable):**
- Kravanalysen og CV-forbedringsforslagene erstattes med resultatene fra den nye analysen.
- Et eksisterende søknadsutkast, redigert eller ikke, beholdes uendret og merkes «Basert på forrige analyse».
- Automatiske tester med mock-data verifiserer begge punktene.

###### FR-11: Generere nytt søknadsutkast

Brukeren kan selv velge å generere et nytt søknadsutkast basert på siste analyse. Realiserer UJ-1 (steg 5).

**Consequences (testable):**
- Har brukeren redigert søknadsutkastet manuelt, ber systemet om bekreftelse før det blir erstattet. Avbryter brukeren, beholdes søknadsutkastet uendret.
- Mens genereringen pågår, vises en lasteindikator, og ny generering kan ikke startes samtidig.
- Lykkes genereringen, erstatter det nye søknadsutkastet det gamle, og merket «Basert på forrige analyse» fjernes.
- Feiler genereringen, beholdes det eksisterende søknadsutkastet uendret, med eventuelt merke. Feilmeldingen følger FR-19 og sier at utkastet er beholdt. Avvises API-nøkkelen, gjelder FR-18.
- Er CV-teksten eller annonseteksten endret etter siste analyse, får brukeren vite at det nye søknadsutkastet bygger på teksten fra siste analyse.
- Automatiske tester med mock-data verifiserer bekreftelse, vellykket generering, at merket forsvinner, og at søknadsutkastet beholdes ved feil.

**Notes:** I vanlig modus gir generering av nytt søknadsutkast et ekstra kall til KI-tjenesten og dermed en ekstra kostnad.

##### 4.5 Demomodus

**Description:** Uten API-nøkkel viser appen lagrede svar for de forhåndsdefinerte testkombinasjonene T1–T6, slik at sensor og andre kan prøve hele flyten uten nøkkel, konto eller kostnad. Realiserer UJ-2.

###### FR-12: Oppstart i demomodus

Systemet starter i demomodus når API-nøkkel mangler. Realiserer UJ-2 steg 1–2.

**Consequences (testable):**
- Uten API-nøkkel starter appen uten feil og uten annet oppsett enn det README beskriver.
- Automatiske tester verifiserer at appen velger demomodus når API-nøkkel mangler.

###### FR-13: Merking av demomodus

Systemet merker demomodus tydelig så lenge den er aktiv. Realiserer UJ-2 steg 2.

**Consequences (testable):**
- Merket er synlig på alle skjermbilder i demomodus, også når demomodus er valgt etter feil med API-nøkkelen (FR-18).
- Merket forteller at resultatene er lagrede svar for fiktive eksempler, og at analyse av egen tekst krever vanlig modus og API-nøkkel.

###### FR-14: Valg av testkombinasjon

Brukeren kan velge en av testkombinasjonene T1–T6 i demomodus. Realiserer UJ-2 steg 3 og 5.

**Consequences (testable):**
- Listen viser T1–T6 med en kort beskrivelse av situasjonen. T6 er merket som språkscenario (engelsk stillingsannonse, norsk resultat).
- Når en testkombinasjon er valgt, vises den fiktive CV-teksten og annonseteksten.

###### FR-15: Visning av lagrede svar

Systemet viser lagrede svar i samme visning og med samme funksjoner som i vanlig modus, med unntakene under. Realiserer UJ-2 steg 4–5.

**Consequences (testable):**
- Kravanalyse, CV-forbedringsforslag og søknadsutkast vises på samme måte som i vanlig modus. Kontrollen av kildehenvisninger (FR-6) gjelder også lagrede svar.
- Det eksisterende søknadsutkastet kan redigeres og kopieres.
- Visningen oppgir kjøringsnummer, modell, promptversjon og dato for det lagrede svaret og kaller det ikke fasit.
- Ny analyse og generering av nytt søknadsutkast er deaktivert, med en tydelig forklaring om at funksjonene krever vanlig modus og API-nøkkel.
- Automatiske tester verifiserer at hver av T1–T6 har et lagret svar som kan vises, og at ny analyse og nytt søknadsutkast er deaktivert.
- Finnes det etter evalueringen ikke noe gyldig og fullstendig lagret svar for en testkombinasjon, viser demomodus testkombinasjonen som utilgjengelig og henviser til resultattabellen. Det lages ikke nye svar utenfor evalueringen. FR-15 er da ikke oppfylt for den testkombinasjonen, og mangelen rapporteres som en begrensning i resultattabellen og README.

###### FR-16: Ingen kall til KI-tjenesten i demomodus

Systemet gjør ingen kall til KI-tjenesten i demomodus. Realiserer UJ-2 (grensetilfelle).

**Consequences (testable):**
- Automatiske tester verifiserer at det ikke gjøres noe kall til KI-tjenesten i demomodus.
- Demomodus virker uten nettverkstilgang etter at avhengighetene er installert.

###### FR-17: Skrivebeskyttede felt i demomodus

Feltene for CV-tekst og annonsetekst er skrivebeskyttet i demomodus. Realiserer UJ-2 (grensetilfelle).

**Consequences (testable):**
- Brukeren kan ikke endre teksten i feltene i demomodus.
- Grensesnittet forklarer at demomodus bare støtter de forhåndsdefinerte testkombinasjonene, og viser hvor README forklarer vanlig modus.

##### 4.6 Feilhåndtering mot KI-tjenesten

**Description:** Feil mot KI-tjenesten skal aldri krasje appen eller slette det brukeren har lagt inn. Realiserer UJ-2 (grensetilfelle) og beskytter UJ-1.

###### FR-18: Ugyldig API-nøkkel

Systemet håndterer en API-nøkkel som avvises av KI-tjenesten. Realiserer UJ-2.

**Consequences (testable):**
- Feilmeldingen sier at KI-tjenesten avviste API-nøkkelen, og viser hvor README forklarer hvordan nøkkelen rettes. Den har et valg for å gå til demomodus og et valg for å lukke meldingen.
- Meldingen sier at innlimt tekst og eventuelle resultater ikke tas med hvis brukeren går til demomodus. Lukker brukeren meldingen, beholdes teksten og resultatene uendret.
- Appen går ikke over i demomodus før brukeren har valgt det. Når brukeren velger det, er demomodus merket som i FR-13.
- Automatiske tester med mock-data verifiserer melding, tilbud og at det ikke byttes modus automatisk.

###### FR-19: Andre feil fra KI-tjenesten

Systemet håndterer tidsavbrudd, nettverksfeil, kvote- eller kostnadsgrenser og KI-svar som ikke kan tolkes. Støtter UJ-1 (beskytter teksten og resultatene ved feil under analyse).

**Consequences (testable):**
- Feilmeldingen oppgir feiltypen (tidsavbrudd, nettverksfeil, kvote- eller kostnadsgrense, eller ufullstendig svar), sier at teksten og eventuelle tidligere resultater er beholdt, og har et valg for å prøve igjen.
- CV-teksten, annonseteksten og eventuelle tidligere resultater, også søknadsutkastet, beholdes uendret.
- Et KI-svar som ikke kan tolkes fullstendig, eller som ikke oppfyller forventet datastruktur, behandles som feil. Ufullstendige resultater vises ikke som en fullført analyse.
- Automatiske tester med mock-data verifiserer hver feiltype, også et ufullstendig KI-svar.

##### 4.7 Personvern i applikasjonen

**Description:** Applikasjonen lagrer ikke CV-tekst, annonsetekst eller resultater permanent, og brukeren får vite at tekst sendes til KI-tjenesten. Hvordan KI-leverandøren behandler data, omtales i personvernkravene, ikke her.

###### FR-20: Ingen permanent lagring

Applikasjonen lagrer ikke CV-tekst, annonsetekst eller analyseresultater permanent. Realiserer UJ-1 (avslutning).

**Consequences (testable):**
- Ingenting av dette lagres i database, i filer eller i nettleserens lagring.
- Når siden lastes på nytt eller lukkes, er innholdet borte.

**Notes:** Varsel før brukeren forlater siden med innhold er et tilleggsmål, ikke et MVP-krav, fordi nettlesere kan begrense slike varsler.

###### FR-21: Ingen logging av innhold

Applikasjonen skriver ikke CV-tekst, annonsetekst eller analyseresultater til egne logger. Støtter UJ-1 (avslutning).

**Consequences (testable):**
- Feilmeldinger og logger inneholder feiltype, men ikke innholdet brukeren har lagt inn.
- Automatiske tester verifiserer at en feil under analyse ikke skriver innholdet til loggen.

###### FR-22: Informasjon og bekreftelse før tekst sendes til KI-tjenesten

Brukeren får tydelig informasjon om at CV-teksten og annonseteksten sendes til en ekstern KI-tjeneste, og må aktivt bekrefte at informasjonen er lest før første analyse i vanlig modus. Støtter UJ-1 (steg 1).

**Consequences (testable):**
- Analysen kan ikke startes i vanlig modus før brukeren har bekreftet informasjonen.
- Informasjonen oppfordrer brukeren til å fjerne unødvendige personopplysninger, som telefonnummer, e-postadresse og adresse, før innliming.
- Bekreftelsen omtales som bekreftelse på at informasjonen er lest, ikke som juridisk samtykke etter GDPR.
- Informasjonen og bekreftelsen vises ikke i demomodus, der ingenting sendes.
- Bekreftelsen gjelder for resten av økten, men lagres ikke permanent (jf. FR-20).
- Automatiske tester verifiserer at analysen ikke kan startes før bekreftelsen er gitt.

**Klassifisering av FR.** Alle FR-1–FR-22 er **[O]** (PRD §7.1). **[F]**: grensene 300/200 tegn (FR-2) og 15 000 tegn (FR-3). **[V]**: varselet før man forlater siden (FR-20 Notes, tilleggsmål §7.3).

### Ikke-funksjonelle krav (NFR) – 23 stk.

*Ordrett utdrag av PRD §5 (prd.md linje 383–451). Bare overskriftsnivåene er senket.*

*Kravene gjelder hele applikasjonen. De beskriver hva som må oppfylles, ikke hvordan. Teknologi, leverandør og modell velges i arkitekturfasen.*

##### 5.1 Personvern hos KI-leverandøren

- **NFR-1 Fiktive data** `[prosess]`**:** Utvikling, automatiske tester, evaluering og demomodus bruker bare fiktive data. Ingen ekte CV-er, heller ikke gruppemedlemmenes egne, legges i repoet.
- **NFR-2 Dokumentasjon av leverandør** `[leveranse]`**:** Når KI-tjenesten er valgt, dokumenteres følgende i arkitekturen og kortfattet i README, med henvisning til leverandørens egne vilkår:
  - hvilke data som sendes
  - om API-data brukes til modelltrening
  - hvor lenge data lagres hos leverandøren
  - hvor data behandles

  Står noe av dette ikke i vilkårene, skrives det at det er uavklart. Det skal ikke antas.
- **NFR-3 Utvalgskriterium** `[prosess]`**:** En leverandør som dokumenterer at API-data ikke brukes til modelltrening, foretrekkes, så langt det er forenlig med budsjettet (NFR-8).
- **NFR-4 Ingen juridiske påstander** `[leveranse]`**:** PRD, grensesnitt og README påstår ikke at løsningen er GDPR-kompatibel. Personvernvalgene beskrives som det de er: valg gjort i et studentprosjekt med fiktive testdata.

##### 5.2 API-kostnad

- **NFR-5 Utvalgskriterium** `[prosess]`**:** KI-tjenesten velges med mål om lavest mulig kostnad, helst en rimelig modell eller et gratisnivå.
- **NFR-6 Kall bare der det trengs** `[prosess]`**:** Under utvikling og i automatiske tester brukes mock-data. Reelle kall skjer bare ved manuell prøving i vanlig modus og ved evaluering. Demomodus gjør ingen kall (FR-16).
- **NFR-7 Begrensede kall** `[app]`**:** Lengden på input er begrenset (FR-3). Hver analyse og hver generering av nytt søknadsutkast gir et avgrenset antall kall, som fastsettes i arkitekturen.
- **NFR-8 Budsjett og kostnadsoverslag** `[prosess]`**:** Budsjettrammen er 200 kr for gruppens API-kostnader til utvikling (manuell prøving i vanlig modus) og evaluering, alle forsøk medregnet. Abonnement på KI-baserte utviklingsverktøy og kostnader for andre som kjører appen med egen nøkkel (§5.4), er ikke med. Når modell er valgt, dokumenteres et overslag over kostnad per analyse og for en full evaluering (NFR-13). Hva som skjer hvis budsjettet ikke strekker til under evalueringen, står i §8.1 (B-4).

##### 5.3 Testing og kvalitetssikring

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

##### 5.4 Kjørbarhet for sensor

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

##### 5.5 Generelle krav

- **NFR-18 API-nøkkel aldri i nettleseren** `[app]`**:** API-nøkkelen er aldri tilgjengelig i nettleseren eller i kode som sendes til nettleseren. Den tekniske løsningen bestemmes i arkitekturfasen.
- **NFR-19 Språk** `[app]`**:** Grensesnitt og resultater er på norsk bokmål.
- **NFR-20 Grunnleggende tilgjengelighet** `[app]`**:** Kjerneflyten kan brukes med tastatur. Felt har synlige etiketter, og status formidles med tekst og ikke bare med farge. Designmålet for kontrast i kjerneflyten er minst 4,5:1 for vanlig tekst og minst 3:1 for stor tekst, og kontrastforholdet kontrolleres med et kontrastverktøy. PRD-en og dokumentasjonen påstår ikke samsvar med WCAG 2.1 AA uten at det faktisk er kontrollert.
- **NFR-21 Plattform** `[app]`**:** Webapp som fungerer godt i oppdaterte nettlesere på datamaskin. Mobiltilpasning er ikke et MVP-krav.
- **NFR-22 Ventetid** `[app]`**:** Analyser kan ta tid, så lasteindikator vises (FR-1, FR-11). Etter 60 sekunder uten svar behandles kallet som tidsavbrudd (FR-19). Grensen er foreløpig og kan justeres i implementeringsfasen dersom testing viser behov for det.
- **NFR-23 Prompts og KI-kall samlet** `[app]`**:** Prompts og kall til KI-tjenesten samles på ett sted i koden, slik at modell og prompt kan byttes og evalueres samlet. Dette er tatt med fra briefen.

**Klassifisering og status for NFR.** Alle NFR-1–NFR-23 er **[O]**, unntatt det som er merket som tilleggsmål i §7.3 (**[V]**: kontrollert WCAG 2.1 AA under NFR-20 og mobiltilpasning under NFR-21). **[F]**: 60 s i NFR-22.

| NFR | Status etter arkitekturfasen |
|---|---|
| NFR-3, NFR-5 | Ivaretatt gjennom et dokumentert arkitekturvalg (B-9: Anthropic Claude Haiku 5.5; spine «Stack» og «Personvern hos KI-leverandøren»). At valget faktisk holder innenfor kost og vilkår, bekreftes først gjennom implementering, faktisk forbruk (SM-10) og evaluering. |
| NFR-7 | Ivaretatt gjennom et dokumentert arkitekturvalg (AD-6: ett KI-kall per brukerhandling; AD-14: lengdegrenser). Faktisk oppfyllelse bekreftes først gjennom implementering og automatiske tester. |
| NFR-2 | Arkitekturdelen er dokumentert. README-delen gjenstår (E6, U-5). |
| NFR-8 | Budsjettet gjelder hele prosjektet og nullstilles aldri (AD-15). |
| Øvrige | Oppfylles og verifiseres i epicene. |

### Suksessmål og evalueringsregler (SM, §8.1)

*Ordrett utdrag av PRD §8 og §8.1 (prd.md linje 534–612). Bare overskriftsnivåene er senket.*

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

##### 8.1 Evalueringsregler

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

**Klassifisering av SM.** At evalueringen gjennomføres og rapporteres ærlig, er **[O]** (§7.2). SM-1–SM-7 er kvalitetsmål som måles; utfallet rapporteres slik det er. SM-8–SM-10 er **[O]** leveransekontroller. Evalueringsreglene i §8.1 er låst og gjengitt ordrett over. De endres ikke i epic- og story-arbeidet.

### Tilleggskrav fra arkitekturen (AR)

**Startmal.** Arkitekturen bruker **ingen startmal**. Første story i E1 setter opp prosjektskjelettet etter «Strukturelt utgangspunkt» i spine-en: `.python-version`, `pyproject.toml` med Ruff, `uv.lock`, `.env.example`, `.gitattributes`, mappene `app/`, `web/`, `data/`, `eval/` og `tests/`, og kommandoen `uv run cv-assistent`. Før den skal den tekniske spiken gjennomføres (U-1).

**Arkitekturbeslutninger som stories skal spore til** (spine-en er autoritativ. Her står bare hva som binder.)

| AD | Regel (kort) | Binder |
|---|---|---|
| AR-1 / AD-1 | Avhengigheter peker innover. `app/core` er ren Python uten FastAPI, SDK, filer eller nett. Porten er én `Protocol`. | All Python-kode |
| AR-2 / AD-2 | Tilstandsløs server. Brukertilstand bare i JS-minnet. Aldri localStorage, sessionStorage, IndexedDB eller cookies. `autocomplete="off"`, `Cache-Control: no-store`, ingen `console`-logging av innhold. | FR-10, FR-11, FR-20–22 |
| AR-3 / AD-3 | Porten `KIKilde` (`analyser`, `lag_soknadsutkast`, asynkrone) har én adapter, `anthropic_kilde.py`. Klient og frist sendes inn. `max_retries=0`. Bare `app/konfig.py` leser miljøet (`SecretStr`). Prompter, modell, `max_tokens`, tenking og promptversjon ligger i `prompts.py`. Brukertekst avgrenses med tagger. | NFR-18, NFR-23, NFR-12 |
| AR-4 / AD-4 | `behandle_rasvar` er eneste vei fra råsvar til resultat: svarstatus (`end_turn`) → Pydantic → kildekontroll → validert resultat. Inngangene er `kjor_analyse`, `kjor_soknadsutkast` og `vis_lagret`. | FR-6, FR-15, FR-19, NFR-9, NFR-11 |
| AR-5 / AD-5 | Modus bestemmes ved oppstart eller av brukeren, aldri automatisk. Demorutene har ingen referanse til porten. `ikke_tilgjengelig_i_demo`. Mock-porten finnes bare i `tests/`. | FR-12–18, NFR-14 |
| AR-6 / AD-6 | Ett KI-kall per brukerhandling (`AnalysesvarMedUtkast` / `UtenUtkast` / `Soknadsutkastsvar`, 0 i demo). `analysert_input` settes bare ved suksess. Informasjonslinje om endret tekst. | NFR-7, FR-1, FR-9–11 |
| AR-7 / AD-7 | Strenge Pydantic-skjemaer uten ekstra felt. Id-er `^K[1-9][0-9]*$`. `type` og `cv_grunnlag` er obligatoriske. `transform_schema` med test av sendt skjema. `SKJEMAVERSJON`/`PROMPTVERSJON` med SHA-256-test. | FR-4–9, FR-19, SM-6 |
| AR-8 / AD-8 | Kildekontroll: NFC, eget mellomromssett (U+0020, tab, LF, CR, U+00A0, U+202F) og eksakt delstreng. Avvik gir `ikke_oppgitt`, `kildehenvisning_ubekreftet` og `null`. Samme funksjon brukes i evalueringen. | FR-6, FR-7, FR-15, SM-2 |
| AR-9 / AD-9 | Råsvaret bevares tegn for tegn (eneste `text`-blokk). Ingen parse-hjelpere. | NFR-11, NFR-12, SM-2, SM-C5 |
| AR-10 / AD-10 | Feilformatet `{feil:[{type,felt,grense,lengde}]}` med 13 feiltyper og fast HTTP-status. Tekstene finnes bare i `tekster.js`. Brukertekst er aldri med i feil. | FR-2, FR-3, FR-11, FR-15, FR-18, FR-19, FR-21 |
| AR-11 / AD-11 | Ingen automatiske nye forsøk. Frist 60 s i adapteren og 70 s i frontend. «Prøv igjen» gjentar samme handling med sin egen input-regel. | NFR-22, FR-11, FR-19 |
| AR-12 / AD-12 | Logger inneholder bare feiltype, rute, status og request-id. Egen global feilbehandler. Loggerne `anthropic`/`httpx2`/`httpcore2` står på WARNING. Lekkasjetest med kjenningsstreng gjennom den ekte adapteren. | FR-21, NFR-18 |
| AR-13 / AD-13 | Bare `127.0.0.1`, TrustedHost, ingen CORS. Kontroll av Content-Type, Origin og Sec-Fetch-Site. CSP og sikkerhetsheadere. `/docs` av. Bare `web/` serveres statisk. Ingen eksterne ressurser. | NFR-14, NFR-18, FR-16 |
| AR-14 / AD-14 | Serveren er autoritativ. Kodepunkter etter eksplisitt trimmingssett. Speilet i `tegn.js`. Grensene leveres via `GET /api/status`. Felles testvektorer. `/api/soknadsutkast`: høyst 100 krav og 1 000 tegn per felt **[F]**. | FR-2, FR-3, NFR-7 |
| AR-15 / AD-15 | Evalueringsloggen `forsok.jsonl` skrives bare med tillegg (`plan`, `startforbruk`, `forsok`, `stopp`). Høyst tre forsøk i alt. Budsjettet på 200 kr gjelder hele prosjektet. Ny formell evaluering eller modellbytte krever Syverts godkjenning. | NFR-8, NFR-11–13, SM-10, SM-C5 |
| AR-16 / AD-16 | Lagrede svar genereres av `lag_demofiler.py` fra det første `ok`-forsøket i den aktive formelle evalueringen. Mangler registreres i `mangler.json`. SHA-256, `.gitattributes data/** -text`, CRLF-test. | FR-14, FR-15, NFR-12, SM-C5 |
| AR-17 / AD-17 | `testkombinasjoner.json` er eneste kilde. `app/demo` leser aldri `data/fasit/`. Fasit og regler committes før første formelle kjøring. `.env.example` har bare `ANTHROPIC_API_KEY`. | NFR-1, NFR-10, NFR-16, FR-14 |
| AR-18 / AD-18 | Ingen rammeverk og intet byggesteg. `state.js` eier tilstanden med fast form, og `api.js` er eneste `fetch`. `textContent`/`value`, aldri `innerHTML`. Ingen inline-skript eller -stil. «Redigert» = `tekst !== generert_tekst`. | FR-1, FR-9–11, FR-13–18, FR-22, NFR-20 |
| AR-19 / AD-19 | `lag_app(konfig, kilde)`. Nøkkelen fjernes fra miljøet i tester, med `_env_file=None` og nettverksvakt. Tre testnivåer (unit, api, browser). Adaptertester med falsk klient. Sikkerhetstester. `tests/utviklingsserver.py`. Hver FR testes i sin egen epic. | NFR-6, NFR-9, SM-8, NFR-17 |
| AR-20 / AD-20 | API-kontrakt i `kontrakt.py`: `GET /api/status`, `POST /api/analyse`, `POST /api/soknadsutkast`, `GET /api/demo`, `GET /api/demo/{id}` og de delte formene. | Alle endepunkter, E1–E6 |

**Øvrige tekniske krav**
- **AR-21 Stack [O]:** Python 3.14 (`requires-python >=3.13`), uv ≥ 0.13.10 (`required-version`), FastAPI 0.165.0, Starlette 1.10.0, Pydantic 2.14.4, pydantic-settings 2.16.3, Uvicorn 0.54.0, anthropic 2.14.0, httpx2 2.16.2, pytest 9.2.0, Playwright 1.65.2 / pytest-playwright 0.10.0, Ruff 0.17.6. Låses i `uv.lock`. Ingen oppgradering uten at alle tester kjøres.
- **AR-22 Modell [O]/[F]:** `claude-haiku-5-5`, `max_tokens=8000`, tenking av, standard sampling. Innstillingene er foreløpige og låses før formell evaluering.
- **AR-23 Kommandoer [O]:** `uv run cv-assistent`, `uv run pytest`, `uv run pytest -m "not browser"`, `uv run playwright install chromium`.
- **AR-24 Konvensjoner [O]:** ASCII-navn med norske domeneord, `snake_case`/`camelCase`, UTF-8 og LF, dato `ÅÅÅÅ-MM-DD`, versjonene `v1`, `v2` …, og bare `ANTHROPIC_API_KEY` som miljøvariabel.
- **AR-25 Plattformer [O]:** macOS, Windows 10/11 og Linux. NFR-17-kontrollen skal gjøres på minst ett annet operativsystem, eller det skal dokumenteres som kjent begrensning. Løsningen for opptatt port 8000 står i README.
- **AR-26 Personvern i README [O]:** Tabellen fra spine-en (data som sendes, trening, oppbevaring (uavklart), behandlingssted, hvem vilkårene gjelder for) overføres kortfattet til README. Personvernboksen i grensesnittet endres ikke.
- **AR-27 Kostnadsoverslag [O]/[F]:** USD 0,10/0,50 per million tokens. 12 kr/USD er en budsjettantakelse. Anslaget er under 10 kr for full evaluering og ca. 100 utviklingskall. Faktisk forbruk følges i konsollen.
- **AR-28 Avhengighet mellom E4 og E6 [O]:** Demomodus kan bygges med mockdata, men regnes ikke som levert før ekte lagrede svar er generert i E6.

### UX-designkrav (UX-DR)

*Fra DESIGN.md (visuelt) og EXPERIENCE.md (oppførsel og tekster). Alle faste tekster ligger i `web/js/tekster.js` og følger EXPERIENCE.md ordrett.*

**Grunnlag og designtokens**
- **UX-DR1 Designtokens:** Alle farger, typografi, avstander og radier fra DESIGN.md-frontmatter implementeres som CSS-variabler i `web/css/`. Systemfont, bare lyst tema og ingen nettfonter.
- **UX-DR2 Sideoppbygging:** Én kolonne med maksbredde 1180 px og sidemarg 28 px. Fire nummererte seksjonskort (`section-card` med `step-number`): 1 Lim inn tekst / Velg testkombinasjon, 2 Kravanalyse, 3 CV-forbedringsforslag og 4 Søknadsutkast. Seksjon 2–4 vises først etter første analyse eller «Vis analyse». Siden er flat, og bare dialogen har skygge.
- **UX-DR3 Topptekst:** `app-header` med appnavnet «AI CV-assistent» og den faste setningen fra EXPERIENCE.md.
- **UX-DR4 Knappevarianter:** Fast variant per knapp etter tabellen i DESIGN.md (primary, secondary, ghost, disabled, copied), med høyst én primærknapp per seksjon og i dialogen.

**Seksjon 1, vanlig modus**
- **UX-DR5 Inndatafelt:** To flerlinjede felt side om side, med `<label>`, plassholdertekst og tegnteller «{antall} / 15 000 tegn» (`aria-describedby`). Telleren blir rød over 15 000. Varianter: låst (stiplet) og feil (rød kant, `aria-invalid`). Teksten blir stående etter analysen.
- **UX-DR6 Personvernboks:** Fast tekst og avkrysningen «Jeg har lest informasjonen». Den gjelder resten av økten og lagres ikke. Fjernes avkrysningen, deaktiveres «Analyser», mens resultatene står. Boksen vises ikke i demomodus.
- **UX-DR7 Analyser-knapp:** Deaktivert til begge feltene har tekst og bekreftelsen er gitt, med hjelpeteksten synlig. Heter «Analyser» før første analyse og «Analyser på nytt» etterpå. Låst under kall.
- **UX-DR8 Feltfeil (S0a):** Meldingene for for kort og for lang tekst står under feltet. Begge feltene kan ha feil samtidig. Fokus går til det første feltet med feil, og ingenting sendes. Meldingen forsvinner når feltet endres.
- **UX-DR9 Lasteindikator og statuslinje:** `spinner` og `status-line` med `aria-live="polite"` og de faste tekstene («Analyserer …», «Analysen er ferdig.», «Analysen er oppdatert. Søknadsutkastet ditt er beholdt.», «Genererer nytt søknadsutkast …», «Nytt søknadsutkast er laget.»).

**Seksjon 2–4: resultater**
- **UX-DR10 Statusforklaring:** Fast linje under tittelen med de tre merkene og den faste teksten. Den genereres aldri per krav.
- **UX-DR11 Statusmerker:** Piller med ikon, tekst og farge (✓ Dekket, ? Ikke oppgitt, ✕ Mangler). Teksten brytes ikke.
- **UX-DR12 Kravtabeller:** To ekte tabeller, «Skal-krav» og «Ønskede kvalifikasjoner», med kolonneoverskrifter (Annonsekrav 34 %, Status 16 %, Kildehenvisning resten). Kravene står i annonsens rekkefølge. Kildehenvisningen står ordrett i «» og kursiv, og ellers vises «–». Ingen sortering, filtrering, poengsum eller opptelling. Tomme grupper og «Ingen annonsekrav funnet» (S2a) får faste tekster.
- **UX-DR13 Ubekreftet kildehenvisning:** Status «Ikke oppgitt» og advarselen med ⚠ i kildekolonnen. Den ugyldige teksten vises aldri. Gjelder også lagrede svar.
- **UX-DR14 Forslagskort:** Kicker med typen (FREMHEV, OMFORMULER, FLYTT), `forslag` som tittel, `begrunnelse` som brødtekst og «Knyttet til: …» kommaseparert. Kortene kan bare leses. Tom-tekst når det ikke finnes forslag.
- **UX-DR15 Søknadsutkast:** Redigerbart felt (minst 170 px) med hjelpeteksten under. Skrivebeskyttet under kall.
- **UX-DR16 Merket «Basert på forrige analyse»:** Vises etter ny analyse når et utkast finnes, og fjernes bare når et nytt utkast er laget. Vises aldri i demomodus.
- **UX-DR17 Kopier søknadsutkast:** Kopierer den nåværende teksten med ett klikk. «Kopiert ✓» vises i ca. 2 s og meldes til skjermleser. Ved feil vises meldingen om manuell kopiering.
- **UX-DR18 Generer nytt søknadsutkast og informasjonslinje:** Knappen vises når et utkast finnes. Er utkastet redigert, kommer dialogen først. «Genererer …» står og er låst mens den pågår. Informasjonslinjen om endret tekst bruker stilen `metadata-line` og deaktiverer ikke knappen.
- **UX-DR19 Bekreftelsesdialog:** `<dialog>` med de faste tekstene. Fokus starter på «Behold mitt utkast», og Esc eller klikk utenfor betyr behold. Fokus holdes inne i dialogen og går tilbake etterpå. Dialogen brukes også ved bytte av testkombinasjon i demomodus.

**Feil**
- **UX-DR20 Varselboks (UX-tilstand E1):** `alert-error` med `role="alert"` over handlingsraden i seksjon 1 eller 4, med fokus til boksen. Den står til brukeren prøver igjen, lukker den eller starter en ny handling. Den inneholder aldri brukertekst. De sju meldingene om analysefeil og variantene for nytt utkast følges ordrett.
- **UX-DR21 Ugyldig API-nøkkel (UX-tilstand E2):** Varselboks med «Gå til demomodus» og «Lukk» i seksjon 1 eller 4. Modus byttes aldri automatisk. Velger brukeren demomodus, tømmes innhold og resultater, og siden går til M0.

**Demomodus**
- **UX-DR22 Demobanner:** Øverst og først i dokumentet, `role="status"`, kan ikke lukkes, med fast tekst. Vises også etter E2.
- **UX-DR23 Testkombinasjonsliste:** Radiogruppe 3 × 2 med tittel og beskrivelse fra `testkombinasjoner.json`. Ingen er valgt ved oppstart, og piltastene virker. Et valg fyller bare de låste feltene. «Ikke tilgjengelig» vises for kombinasjoner uten gyldig svar.
- **UX-DR24 Låste felt og deaktiverte handlinger:** Feltene er låst med forklaring og henvisning til README. «Analyser på nytt» og «Generer nytt søknadsutkast» er synlige, men deaktivert, med «Krever vanlig modus med API-nøkkel.».
- **UX-DR25 Vis analyse og bytte (M1/M2):** Resultatene vises umiddelbart, uten lasting og uten kall. Dialogen vises hvis utkastet er redigert. «Behold» setter valget og feltene tilbake.
- **UX-DR26 Metadatalinje:** «**Lagret svar, ikke fasit.** T{n} · Kjøring {k} · Modell · Promptversjon · Dato» øverst i seksjon 2.
- **UX-DR27 Feilmeldinger i demomodus:** «Ingen gyldig lagret svar» og «Lagret svar kan ikke vises» vises i seksjon 1 uten «Prøv igjen».

**Samspill og tilgjengelighet**
- **UX-DR28 Én AI-handling om gangen:** Under et kall er begge AI-knappene låst, og CV-feltet, annonsefeltet og utkastet er skrivebeskyttet. Kopiering virker. Ingen kø.
- **UX-DR29 Ingen automatiske handlinger:** Enter i et felt gir linjeskift. Appen analyserer aldri mens brukeren skriver og bytter aldri modus selv.
- **UX-DR30 Rulling og fokus:** Etter første analyse ruller siden og fokus går til «2 Kravanalyse» (`tabindex="-1"`). Etter ny analyse blir posisjonen og fokuset stående.
- **UX-DR31 Tastatur og fokus:** Alt virker med Tab, Shift+Tab, mellomrom og Enter. Fokusindikatoren er alltid synlig, og Tab-rekkefølgen følger leserekkefølgen. Forklaringer ved deaktiverte knapper er synlig tekst.
- **UX-DR32 Kontrastkontroll:** Kontrasten måles på nytt i den implementerte appen med et kontrastverktøy, og resultatet dokumenteres. Ingen påstand om WCAG.
- **UX-DR33 Tone og ord:** Ordlisten fra PRD-en brukes nøyaktig. Det står «informasjon» og «bekreftelse», aldri «samtykke». Ingen løfter om jobb, ingen match-score og ikke noe chat-grensesnitt.
- **UX-DR34 Omlasting:** Ved omlasting er alt borte, og siden starter i S0 eller M0. Det finnes ikke noe varsel før man forlater siden **[V]**.
- **UX-DR35 Skjermbredde:** Designet er laget for ≥ 1024 px. Under det kan feltene legges under hverandre. Mobil er **[V]**.

### Utsatte oppgaver (U) som skal inn i stories

| # | Oppgave | Kilde | Når / lukkes når |
|---|---|---|---|
| U-1 | Teknisk spike: pakkeoppsett for `uv run cv-assistent`, `httpx2` i `TestClient`, `transform_schema` med ekte skjema, POST uten Content-Type, loggernavn, `uv self update` (lokal uv er 0.12.12, kravet er ≥ 0.13.10), anyio-valg | Spine «Overlevering», L12, L13, L15 | Før første story i E1. Sjekklisten er gjennomført og ført i memlog. |
| U-2 | Vertikal skive først: én analyse ende til ende med mock-port, én API-test og én nettlesertest | Spine «Overlevering», M10 | Første stories i E1–E2. Skiven kjører grønt før bredden bygges. |
| U-3 | Tabell over beskyttede og forenklbare arkitekturtiltak etter PRD §7.6 | Spine «Overlevering», M10 | Står i dette dokumentet (steg 2–3) |
| U-4 | Format for fasit, evalueringsskjema og resultattabell | Spine «Overlevering», M12 | Første story i E6, committet før fasiten lages |
| U-5 | Oppbevaringstid hos Anthropic (motstridende kilder) | Spine «Åpne spørsmål» | Før README ferdigstilles. Ellers oppgis strengeste tolkning og at kildene er motstridende. |
| U-6 | README: kjente begrensninger (promptene for ny analyse og nytt utkast evalueres ikke; kildekontrollen sjekker at sitatet finnes, ikke relevans; eventuelle T i `mangler.json` → FR-15 ikke oppfylt) | Spine, M11, issues | README-story i E6 |
| U-7 | Verifisere grensene 100 krav / 1 000 tegn og tokenanslag mot testdata, og låse modellinnstillingene | AD-14, AR-22, issues | Før formell evaluering |
| U-8 | Kontrollere grensene 300/200/15 000 mot ferdige testdata (særlig CV5) | PRD §9 spm. 6, FR-2 | Når testdataene er laget, før evaluering |
| U-9 | Opphavstabell for tall innført i arkitekturen (70 s, 8000, 12 kr/USD, tokenanslag, 100/1 000) | Spine «Overlevering», L7 | Før refleksjonsrapporten (kildemateriale, LF-3) |
| U-10 | Lage fiktive CV-er (CV1–CV5) og annonser (A1–A6) med `testkombinasjoner.json` | issues 2026-11-05, NFR-1 | E6, før fasit og evaluering |

### Valgfrie forbedringer (V) – kuttes først etter PRD §7.6

- **Tilleggsmål (§7.3):** varsel før man forlater siden (FR-20), mobiltilpasning (NFR-21), kontrollert WCAG 2.1 AA (NFR-20).
- **Utvidelser (§7.4):** opplasting av PDF/DOCX og flere søknadsutkast i økten.
- **Arkitekturens «Deferred»:** CI (GitHub Actions), OpenAI-adapter (reserve), strømming, EU-behandling/ZDR, innlogging og rate limiting, maskinell kontroll av `cv_grunnlag`, evaluering av promptene for ny analyse og nytt utkast, offentlig drift.
- **Øvrig:** brukerutprøving med målgruppen (PRD §9 spm. 7), visuell kontroll av Excalidraw-skissene.

### Prosjektavgrensninger som beholdes

- **Utenfor scope (PRD §6 og §7.5):** ATS-optimalisering og match-score, chat og oppfølgingsspørsmål, oppdiktede kvalifikasjoner (også som «kunne ha»), CV-bygger og eksport, lagring av brukerdata og kontoer, løfter om jobb, juridisk personvernvurdering, analyse av egen tekst uten nøkkel, offentlig drift med gruppens nøkkel.
- **Beskyttet ved tidsnød (PRD §7.6):** sporbarhet og kildevalidering (FR-6), ingen oppdiktede kvalifikasjoner (FR-8, FR-9, SM-1), demomodus (FR-12–FR-17), automatiske tester (NFR-9, SM-8) og nødvendig dokumentasjon (README, fasit, resultattabell).
- **Kuttrekkefølge (PRD §7.6):** 1 tilleggsmål → 2 utvidelser → 3 visuell finpuss utover UX-kravene → reserve: én kjøring per testkombinasjon.
- **Budsjett:** 200 kr samlet for hele prosjektet (B-4, AD-15).
- **Endringer som krever Syverts godkjenning:** modellbytte, ny formell evaluering, kjøp av API-kreditt og endring av godkjente krav.

### Funn fra steg 1 og beslutninger

*Funnene endret ingen tidligere godkjente krav. Syvert besluttet håndteringen 2026-12-09, og beslutningene står som PF-3–PF-10 under «Prosjektføringer fra Syvert». A-1 → PF-4, A-2 → PF-5, A-3 → PF-6, A-4 → PF-7, A-5 → PF-3, A-6 → PF-8, A-7 → PF-9, A-8 → PF-10. Tabellen under viser funnene slik de ble lagt fram.*

| # | Type | Funn | Konsekvens slik den ble lagt fram |
|---|---|---|---|
| A-1 | Tidsrisiko | Det er 6 dager til fristen (2026-12-09 → 2026-12-15), og ingen kode er skrevet. Planen omfatter hele MVP-en, testdata, fasit, 18 evalueringskjøringer, README og NFR-17-kontroll. Refleksjonsrapporten skal også skrives samme uke. | Epic-rekkefølgen må gi en leverbar app tidlig. Reserveplanen (én kjøring) må eventuelt besluttes og loggføres **før** første evalueringskjøring (§8.1), ikke etter. |
| A-2 | Uklarhet | Emneansvarlig tester med «egne nøkler». Arkitekturen støtter bare Anthropic (`ANTHROPIC_API_KEY`), og OpenAI er en reserve som ikke er implementert. Har emneansvarlig ikke en Anthropic-nøkkel, kan vanlig modus ikke prøves. | Ingen endring foreslås nå. README må si tydelig at det trengs en Anthropic-nøkkel og hvor den hentes. Bør avklares med emneansvarlig om mulig. |
| A-3 | Nytt vektlagt behov | Vanlig modus blir trolig prøvd med ekte nøkkel av emneansvarlig (LF-5, LF-6). NFR-17 kontrollerer bare demomodus og tester uten nøkkel. | Forslag: en manuell røyktest av vanlig modus med ekte nøkkel før innlevering, som et akseptansekriterium i leveransestorien. Det koster noen få kall innenfor budsjettet. Dette er et tillegg, ikke en endring av NFR-17. |
| A-4 | Avhengighet / godkjenning | Evalueringen (E6) og FR-15 (ekte lagrede svar) krever ekte API-kall, altså API-kreditt hos Anthropic, og `startforbruk` lest fra konsollen. | Kjøp av kreditt krever din godkjenning og bør planlegges tidlig, ikke siste dag. |
| A-5 | Uklarhet | Taggen lages automatisk 15. desember, men tidspunktet er ikke oppgitt. | Planlegg at alt er pushet senest 14. desember om kvelden. |
| A-6 | Liten inkonsistens | EXPERIENCE.md sier «Etter 60 sekunder regnes kallet som tidsavbrudd» for lasteindikatoren, mens AD-11 har 60 s i adapteren og 70 s som sikring i frontend. | Ingen endring. Story-AC-er følger AD-11. Brukeren ser tidsavbrudd etter ca. 60 s via serverens svar. |
| A-7 | Verktøy | Lokal uv er 0.12.12. Stacken krever ≥ 0.13.10 (`required-version`). | `uv self update` er en del av spiken (U-1) og krever din godkjenning, fordi det er en installasjon. |
| A-8 | Avgrensning | Refleksjonsrapporten står som leveranse i PRD §7.1, men skal leveres i WISEflow og være skrevet med egne ord (LF-3). | Den blir ikke en story. Stories leverer bare kildematerialet (U-9, logger, evalueringsskjema). |

### Kravdekning per epic

*Godkjent av Syvert 2026-12-09 (steg 2). Dekningen ned på story-nivå står i hver story og i sporbarhetsmatrisen etter Epic 5. Ingen krav er fjernet ved omorganiseringen fra PRD §7.7 (E1–E6) til Epic 1–5.*

**FR**

| FR | Epic | Kort |
|---|---|---|
| FR-1 | Epic 1 | Innliming og start av analyse |
| FR-2 | Epic 1 | For kort input |
| FR-3 | Epic 1 | Maksimal lengde |
| FR-4 | Epic 1 | Annonsekrav med kravtype |
| FR-5 | Epic 1 | Status |
| FR-6 | Epic 1 | Kildehenvisning og kildekontroll (også brukt i Epic 3 og Epic 4) |
| FR-7 | Epic 1 | Engelsk stillingsannonse (T6 evalueres i Epic 4) |
| FR-8 | Epic 2 | CV-forbedringsforslag (skjemaet lages i Epic 1) |
| FR-9 | Epic 2 | Søknadsutkast (skjemaet lages i Epic 1) |
| FR-10 | Epic 2 | Ny analyse beholder utkastet |
| FR-11 | Epic 2 | Nytt søknadsutkast |
| FR-12 | Epic 3 | Oppstart i demomodus |
| FR-13 | Epic 3 | Merking av demomodus |
| FR-14 | Epic 3 | Valg av testkombinasjon |
| FR-15 | Epic 3 (teknisk) → Epic 4 (oppfyllelse) | Lagrede svar. **Rapporteres ikke som oppfylt før ekte evalueringssvar finnes** (se under). |
| FR-16 | Epic 3 | Ingen KI-kall i demomodus |
| FR-17 | Epic 3 | Skrivebeskyttede felt |
| FR-18 | Epic 3 | Ugyldig API-nøkkel og valg av demomodus |
| FR-19 | Epic 1 | Andre feil (gjenbrukes i Epic 2 for nytt utkast) |
| FR-20 | Epic 1 | Ingen permanent lagring (tverrgående regel) |
| FR-21 | Epic 1 | Ingen logging av innhold (tverrgående regel) |
| FR-22 | Epic 1 | Informasjon og bekreftelse |

**NFR, SM og øvrige**

| Krav | Epic / sted |
|---|---|
| NFR-1 | Epic 3 (testdata), Epic 4 (evaluering); tverrgående regel |
| NFR-2, NFR-4 | Fortløpende i README (PF-11); ferdigstilles i Epic 5 |
| NFR-3, NFR-5 | Ivaretatt i arkitekturen (B-9). Bekreftes ved faktisk forbruk (SM-10, Epic 4) og leveransekontroll (Epic 5). |
| NFR-6 | Tverrgående (mock i utvikling og tester, AD-19); Epic 1 |
| NFR-7 | Epic 1 (AD-6, AD-14), Epic 2 (nytt utkast) |
| NFR-8, NFR-10–NFR-13 | Epic 4 |
| NFR-9 | Alle epics (tester), Epic 4 (evaluering), Epic 5 (README-skillet) |
| NFR-14, NFR-16 | Epic 1 (skjelett, `.env.example`), Epic 3 (demo, datamapper) |
| NFR-15 | Fortløpende; ferdigstilles i Epic 5 |
| NFR-17 | Epic 5 |
| NFR-18–NFR-23 | Epic 1 (tverrgående for senere epics) |
| SM-1–SM-7, SM-10, SM-C1–SM-C5 | Epic 4 (evaluering og rapportering); SM-C5 også Epic 4 (demofiler) |
| SM-8 | Alle epics; kontrolleres samlet i Epic 5 |
| SM-9 | Epic 5 |
| AD-1–AD-14, AD-18–AD-20 | Epic 1 (innført); tverrgående for senere epics |
| AD-6, AD-7, AD-18, AD-20 (utkast) | Epic 2 |
| AD-5, AD-13, AD-16 (innlaster), AD-17 | Epic 3 |
| AD-15, AD-16 (generering), AD-17 (fasit) | Epic 4 |
| AR-21–AR-24 | Epic 1 · AR-25, AR-26 Epic 5 · AR-27 Epic 4 · AR-28 Epic 3/4 |
| UX-DR1–13, 20, 28–31, 33–35 | Epic 1 |
| UX-DR14–19 | Epic 2 |
| UX-DR21–27 | Epic 3 |
| UX-DR32 | Epic 5 |
| U-1, U-2 | Epic 1 · U-3 dette dokumentet · U-4, U-7 Epic 4 · U-5, U-6 fortløpende og Epic 5 · U-8, U-10 Epic 3 · U-9 Epic 5 |
| LF-1–LF-6 | Epic 5 (leveransekontroll); LF-5 og LF-6 også tverrgående |
| PF-1–PF-13 | Tverrgående; PF-4 og PF-7 Epic 4, PF-3, PF-6 og PF-10 Epic 5, PF-9 Epic 1 |

### Prioritering ved tidsnød (U-3)

*Godkjent av Syvert 2026-12-09, med disse presiseringene:* Ingen obligatoriske krav, arkitekturregler, tester eller akseptansekriterier fjernes ved tidsnød. Forenklinger gjøres bare innenfor de godkjente avgrensningene i PRD §7.6 (1 tilleggsmål → 2 utvidelser → 3 visuell finpuss utover UX-kravene → reserve: én kjøring per testkombinasjon, besluttet før start).

| Beskyttet (kuttes ikke) | Kan forenkles innenfor §7.6 |
|---|---|
| AD-4 felles pipeline · AD-8 kildekontroll · AD-9 råsvar uendret | Visuell finpuss utover kravene i DESIGN.md og EXPERIENCE.md (§7.6 nivå 3) |
| AD-5 demo uten port · AD-16 demofiler fra loggen · AD-17 fasit adskilt | Rekkefølge og innsats i testarbeidet. Alle AC-er og testkravene i AD-19 beholdes, men kantvarianter testes der det er billigst (API-nivå før nettleser), så lenge AD-19 sier hvilket nivå som kreves. |
| AD-15 forsøkslogg og budsjettkontroll | NFR-17 på et annet operativsystem: dokumenteres som kjent begrensning hvis det ikke rekkes (spine, AR-25) |
| AD-19 tester uten nøkkel og nett · AD-2/AD-12 ingen lagring eller logging · AD-3/AD-13 nøkkel aldri i nettleseren, bare 127.0.0.1 | Reserve: én kjøring per T (PF-4, NFR-13). Besluttes og loggføres før første formelle kjøring. |
| Røyktest med ekte nøkkel (PF-6) · README, fasit og resultattabell | Tilleggsmål og utvidelser (§7.3, §7.4) gjøres ikke |

### Demomodus (Epic 3) og FR-15 (Epic 4)

- **Teknisk ferdig (Epic 3):** Demomodus er implementert og testet med konstruerte demofiler i `tests/mockdata/` og med `mangler.json`-mekanismen. Testene som krever ekte demofiler, hoppes over med tydelig grunn (AD-16).
- **Oppfylt (Epic 4):** FR-15 rapporteres **ikke** som oppfylt før ekte lagrede svar er generert av `eval/lag_demofiler.py` fra den aktive formelle evalueringen, og de obligatoriske testene på de ekte filene består. T-er i `mangler.json` rapporteres som at FR-15 ikke er oppfylt for den testkombinasjonen (resultattabell og README).
- **Kontrollert (Epic 5):** NFR-17-kontrollen kjører de obligatoriske testene på ekte demofiler og lister uttrykkelig mangler etter FR-15.

## Epic-liste

*Godkjent av Syvert 2026-12-09. Erstatter epic-kandidatene E1–E6 i PRD §7.7 og spine-ens tabell «Kobling mellom epics og arkitektur». Koblingen: E1+E2 → Epic 1 (med FR-19–21); E3 → Epic 2; E4 (med FR-18 og testdata) → Epic 3; E6 → Epic 4 (evaluering) og Epic 5 (leveranse). UX-tilstandene skrives fortsatt «UX-tilstand E1/E2».*

**Rekkefølge:** Epic 1 → Epic 2 → Epic 3 → Epic 4 → Epic 5. Ingen epic krever en senere epic for å fungere. Syvert kan lage testdata (Epic 3) og fasit (Epic 4) parallelt med Epic 1–2.

**Ferdig-kriterium for hver epic:** `uv run pytest` er grønn uten API-nøkkel og uten nettverk. Hver FR i epicen har automatiske tester i samme epic (AD-19). README og prosessdokumentasjon er oppdatert for det epicen endrer (PF-11).

**Foreløpig arbeidsestimat (PF-13):** 10.12 spike, skjelett, vertikal skive og Epic 1 · 11.12 Epic 1–2 · 12.12 Epic 3 og justering av prompt · 13.12 Epic 4 (formell evaluering og manuell vurdering) · 14.12 Epic 5, push og utkast til refleksjonsrapport · 15.12 buffer og sluttkontroll.

### Epic 1: Sporbar kravanalyse av egen tekst
Emma limer inn CV-tekst og annonsetekst, bekrefter informasjonen og får en kravanalyse der hvert dekket annonsekrav har en kildehenvisning som appen selv har kontrollert. Teksten og resultatene hennes beholdes ved feil, og ingenting lagres eller logges. Epicen starter med teknisk spike, prosjektskjelett og en vertikal skive.
**FR:** FR-1, FR-2, FR-3, FR-4, FR-5, FR-6, FR-7, FR-19, FR-20, FR-21, FR-22

### Epic 2: CV-forbedringsforslag og søknadsutkast som brukeren eier
Emma får begrunnede forslag knyttet til annonsekrav og et søknadsutkast hun kan redigere og kopiere. Ved ny analyse beholdes utkastet hennes, og hun bestemmer selv når et nytt skal lages.
**FR:** FR-8, FR-9, FR-10, FR-11

### Epic 3: Demomodus – sensor prøver hele flyten uten nøkkel
Ingrid starter appen uten nøkkel og ser T1–T6 med lagrede svar i samme visning, tydelig merket, uten kall og uten kostnad. Får Emma nøkkelen avvist, kan hun selv velge demomodus. Teknisk ferdig med konstruerte svar. FR-15 oppfylles først i Epic 4.
**FR:** FR-12, FR-13, FR-14, FR-15 (teknisk), FR-16, FR-17, FR-18

### Epic 4: Etterprøvbar evaluering av KI-kvaliteten
Ingrid kan sammenligne de ekte KI-svarene med en fasit laget på forhånd og lese en ærlig resultattabell. Demomodus får ekte lagrede svar.
**FR:** FR-15 (oppfyllelse), FR-6/FR-7 (evaluert) · **NFR/SM:** NFR-8, NFR-10–13, SM-1–7, SM-10, SM-C1–C5

### Epic 5: Leveranse sensor kan stole på
Sensor og emneansvarlig kan følge README fra en ny klone, kjøre testene, bruke egen Anthropic-nøkkel og finne alle leveransene. Dokumentasjonen ferdigstilles og verifiseres, og alt er pushet innen 14. desember.
**NFR/SM:** NFR-2, NFR-4, NFR-9, NFR-15, NFR-17, SM-8, SM-9 · **LF/PF:** LF-1–6, PF-3, PF-6, PF-10

## Felles regler for alle stories

*Gjelder alle stories i Epic 1–5 og gjentas ikke i hver story. Godkjent av Syvert 2026-12-09.*

- **Bindende kilder:** Arkitekturregler (AD-1–AD-20), UX-tekster og -tilstander (EXPERIENCE.md, DESIGN.md) og PRD-krav som en story viser til, er bindende i sin helhet, også detaljer som ikke er gjentatt ordrett i story-en. Ved avvik gjelder originaldokumentet.
- **Ferdig når:**
  1. `uv run pytest` er grønn uten ekte API-nøkkel og uten eksterne nettverkskall.
  2. `ruff check` og `ruff format --check` er rene.
  3. Automatiske tester for story-ens FR-er og AC-er ligger i story-en (AD-19).
  4. README og prosessdokumentasjon er oppdatert for det story-en endrer (PF-11).
  5. Ingen midlertidige omgåelser (for eksempel av validering eller kildekontroll) blir stående.
  6. Ingen funksjonalitet utenfor godkjent scope.
- **Ekte KI-kall:** Under utvikling og i automatiske tester brukes mock-data (NFR-6, AD-19). Regelen om tester uten nøkkel og nett gjelder de automatiske testene. Den hindrer ikke kontrollerte utviklingskall, den godkjente formelle evalueringen (Epic 4) eller den manuelle røyktesten (PF-6). Alle ekte kall bruker bare fiktive data (NFR-1), regnes med i budsjettet på 200 kr (NFR-8, AD-15) og krever avklart API-kreditt (PF-7).
- **Rapportering av oppfyllelse:** Et krav rapporteres som oppfylt først når story-en som realiserer det, er implementert og testet. En teknisk milepæl er ikke oppfyllelse av et krav.
- **Formuleringer:** Ingen absolutte garantier om sikkerhet, personvern eller leverandørens datalagring. Tiltak beskrives som risikoreduserende (AD-3, AD-13, NFR-4, PF-12).

## Epic 1: Sporbar kravanalyse av egen tekst

Emma limer inn CV-tekst og annonsetekst, bekrefter informasjonen og får en kravanalyse der hvert dekket annonsekrav har en kildehenvisning som appen selv har kontrollert. Teksten og resultatene hennes beholdes ved feil, og ingenting lagres eller logges.

**Dekker:** FR-1–FR-7, FR-19–FR-22 · NFR-6, -7, -14, -16, -18–23 · AD-1–4, 6–14, 18–20 · AR-21–24 · UX-DR1–13, 20, 28–31, 33–35 · U-1, U-2 · PF-8, PF-9, PF-11, PF-12
**Rekkefølge:** 1.1 → 1.2 → 1.3, 1.4 og 1.6 i vilkårlig rekkefølge → 1.5 → 1.7 → 1.8

### Story 1.1: Teknisk spike og et prosjektskjelett som starter lokalt

Som sensor og utvikler,
vil jeg kunne installere og starte appen og kjøre testene med uv,
slik at alt videre arbeid bygger på et oppsett som er kontrollert og kan kjøres.

**Sporbarhet:** U-1, PF-9, AR-21–24, AD-1, AD-3 (konfigurasjon), AD-5 (startmodus), AD-13 (binding, statiske filer), AD-17 (`.env.example`), AD-19 (testinfrastruktur), AD-20 (`/api/status`), NFR-14, NFR-16, NFR-23
**Avhengigheter:** ingen
**Tester:** `tests/unit/test_avhengigheter.py`, `tests/api/test_status.py`, test av nettverksvakten og konfigurasjonen

**Acceptance Criteria:**

**Gitt** spike-sjekklisten (pakkeoppsett for `uv run cv-assistent`, `httpx2` i `TestClient`, `transform_schema` med ekte skjema, POST uten Content-Type, loggernavn, uv-versjon og anyio-valg)
**Når** spiken er gjennomført
**Så** er resultatet for hvert punkt ført i memloggen for arkitekturen
**Og** avvik fra spine-en legges fram for Syvert før de tas i bruk, og `uv self update` og installasjon av avhengigheter skjer bare etter Syverts godkjenning

**Gitt** et repo uten applikasjonskode
**Når** skjelettet er laget
**Så** finnes `.python-version` (3.14), `pyproject.toml` med versjonene fra AR-21, `required-version` og Ruff, `uv.lock`, `.gitattributes` med `data/** -text`, `.env.example` med bare `ANTHROPIC_API_KEY=`, og mappene i kildetreet
**Og** `.env` står i `.gitignore`

**Gitt** ingen `.env` og ingen `ANTHROPIC_API_KEY`
**Når** `uv run cv-assistent` kjøres
**Så** starter serveren på `127.0.0.1:8000`, skriver ut adressen og serverer `web/index.html`
**Og** `GET /api/status` gir `{ "modus": "demo", "grenser": {...} }` etter AD-20

**Gitt** en `.env` i prosjektroten med en nøkkel
**Når** appen starter
**Så** er modus `"vanlig"`, nøkkelen er `SecretStr` og leses bare av `app/konfig.py`
**Og** nøkkelen finnes ikke i noe HTTP-svar

**Gitt** testoppsettet
**Når** testene kjører
**Så** fjerner en autouse-fixture `ANTHROPIC_API_KEY`, `Konfig` lages med `_env_file=None`, og appen bygges med `lag_app(konfig, kilde)`
**Og** et forsøk på å koble til en adresse utenfor loopback får testen til å feile

**Gitt** modulene i `app/core`
**Når** importtesten kjøres
**Så** importerer ingen av dem `fastapi`, `anthropic`, `app.api`, `app.ki`, `app.demo`, `app.konfig` eller `eval`

**Gitt** README
**Når** story-en er ferdig
**Så** beskriver README forutsetninger, installasjon, oppstart og testkommandoer, og har tabellen over miljøvariabler med `ANTHROPIC_API_KEY` (valgfri, hemmelig, hvor den hentes), og sier at appen kjører uten nøkkel

### Story 1.2: Vertikal skive – én analyse ende til ende med mock-port

Som utvikler,
vil jeg ha én analyse som går fra nettleser via API, pipeline og port og tilbake,
slik at alle lag er bevist å passe sammen før bredden bygges.

**Sporbarhet:** U-2, PF-4, AD-3 (porten `KIKilde`), AD-4 (trinn 1, 2 og 4), AD-6, AD-7, AD-18 (`state.js`, `api.js`), AD-19, AD-20
**Avhengigheter:** 1.1
**Tester:** enhetstester av skjemaer og pipeline, én API-test og én Playwright-test
**Avgrensning:** Story-en er en **teknisk milepæl** med mock-port. Den oppfyller ingen FR alene. FR-6 og kildekontrollen rapporteres ikke som oppfylt før Story 1.4 er implementert og testet. Trinn 3 i AD-4 kobles inn i Story 1.4, og det blir ikke stående noen midlertidig omgåelse av kildekontrollen i den ferdige appen.

**Acceptance Criteria:**

**Gitt** `app/core/modeller.py`
**Når** skjemaene er laget
**Så** finnes `Annonsekrav`, `Forbedringsforslag`, `AnalysesvarMedUtkast`, `AnalysesvarUtenUtkast` og `Soknadsutkastsvar` med feltene, enumene, id-mønsteret og reglene i AD-7 (streng modus, ingen ekstra felt, obligatorisk `type` og `cv_grunnlag`, tomme lister tillatt)
**Og** `SKJEMAVERSJON` er satt

**Gitt** et mock-råsvar med `stop_reason` ulik `end_turn`, eller som bryter skjemaet
**Når** `behandle_rasvar` kjøres
**Så** blir resultatet feiltypen `ufullstendig_svar`
**Og** råsvaret er uendret

**Gitt** et gyldig mock-råsvar og `med_utkast: true`
**Når** `POST /api/analyse` kalles
**Så** svarer API-et med et `Analyseresultat` etter AD-20, med `soknadsutkast` til stede, `antall_nedgradert` ≥ 0 og `metadata.kilde = "ki"`

**Gitt** at siden er åpnet i nettleseren mot mock-porten
**Når** brukeren kjører en analyse
**Så** vises kravene som tekst på siden
**Og** `analysert_input` settes bare etter vellykket analyse (AD-6)

**Gitt** frontendkoden
**Når** story-en er ferdig
**Så** har `state.js` tilstandsformen fra AD-18, og bare handlinger i `state.js` endrer den
**Og** `api.js` er eneste sted med `fetch`

**Gitt** `tests/utviklingsserver.py`
**Når** den startes
**Så** kjører appen med mock-port, tydelig merket, uten nøkkel og uten KI-kall, og den er ikke en modus i appen (AD-5)

### Story 1.3: Innliming, lengdekontroll og bekreftelse

Som Emma,
vil jeg lime inn tekstene mine, se hvor lange de er og bekrefte personverninformasjonen før noe sendes,
slik at jeg vet hva som sendes, og aldri sender for kort eller for lang tekst.

**Sporbarhet:** FR-1, FR-2, FR-3, FR-22, NFR-7, NFR-19, NFR-20, NFR-21, AD-2 (`autocomplete="off"`), AD-14, UX-DR1–8, 29, 31, 33, 35, PF-12
**Avhengigheter:** 1.2
**Tester:** enhetstester av `inputkontroll.py` (grenseverdier), API-tester (422), Playwright-tester av UX-tilstand S0 og S0a, avkrysning og tegnvektorer

**Acceptance Criteria:**

**Gitt** vanlig modus og første besøk
**Når** siden lastes
**Så** vises topptekst og seksjon 1 med to merkede felt (`<label>`), plassholdere, tegntellere «0 / 15 000 tegn», personvernboksen uten avkrysning og en deaktivert «Analyser» med hjelpeteksten (UX-tilstand S0)
**Og** designtokens fra DESIGN.md ligger som CSS-variabler, og siden laster ingen eksterne ressurser

**Gitt** personvernboksen
**Når** den vises
**Så** er teksten ordrett lik den godkjente i EXPERIENCE.md. Den sier at CV-teksten og annonseteksten sendes til en ekstern AI-tjeneste, anbefaler å fjerne unødvendige personopplysninger og sier at appen ikke lagrer teksten (FR-22)
**Og** avkrysningen heter «Jeg har lest informasjonen» og omtales aldri som samtykke. Leverandørens behandling og oppbevaring beskrives i README, ikke i boksen (PF-12, spine)

**Gitt** tekst i begge feltene, men uten bekreftelse
**Når** brukeren ser på handlingsraden
**Så** er «Analyser» deaktivert med hjelpeteksten
**Og** først etter avkrysning aktiveres knappen. Fjernes avkrysningen, deaktiveres den igjen, og eventuelle resultater blir stående

**Gitt** CV-tekst med 299 og 300 tegn, annonsetekst med 199 og 200 tegn, og felt med 15 000 og 15 001 tegn etter trimming
**Når** brukeren trykker «Analyser»
**Så** avvises bare verdiene under eller over grensene, uten kall, med de faste tekstene for for kort og for lang (felt, grense, nåværende lengde eller antall tegn som må kortes ned, «Ingenting er sendt»)
**Og** begge feltene kan ha feil samtidig, fokus går til det første feltet med feil, feltet får `aria-invalid`, og meldingen forsvinner når feltet endres (UX-tilstand S0a)

**Gitt** de samme verdiene, og et tomt felt, sendt direkte til `POST /api/analyse`
**Når** serveren kontrollerer dem
**Så** svarer den 422 med `for_kort` eller `for_lang` og de samme tallene, og ingen port kalles

**Gitt** testvektorene i `tests/mockdata/tegnvektorer.json`, også tegn utenfor BMP og alle tegnene i trimmingssettet
**Når** de kjøres mot Python og mot `web/js/tegn.js` via Playwright
**Så** gir begge samme lengde og samme avgjørelse
**Og** en test sammenligner trimmingssettene i de to språkene

**Gitt** et tekstfelt med fokus
**Når** brukeren trykker Enter
**Så** settes det inn et linjeskift, og ingen analyse startes

### Story 1.4: Kildekontroll – bare bekreftede sitater vises som dekket

Som Emma,
vil jeg at et krav bare vises som dekket når sitatet faktisk står i CV-teksten min,
slik at jeg kan stole på at appen ikke dikter opp.

**Sporbarhet:** FR-6, FR-7 (sitater oversettes ikke), SM-2 (samme funksjon brukes i evalueringen), AD-4 (trinn 3), AD-8, UX-DR13
**Avhengigheter:** 1.2
**Tester:** parametriserte enhetstester av `kildekontroll.py`, en API-test som viser at den ubekreftede teksten ikke lekker, og en Playwright-test av advarselen

**Acceptance Criteria:**

**Gitt** et dekket krav med et sitat som bare skiller seg fra CV-teksten i U+0020, tabulator, LF, CR, U+00A0, U+202F eller NFC-form
**Når** kildekontrollen kjøres
**Så** blir kravet stående som dekket, med sitatet slik det ble bekreftet

**Gitt** et sitat som skiller seg i store og små bokstaver, tegnsetting, ordlyd, språk eller med U+FEFF inne i teksten
**Når** kildekontrollen kjøres
**Så** blir det ikke treff

**Gitt** et dekket krav uten sitat, med tomt sitat eller uten treff
**Når** kildekontrollen kjøres
**Så** blir status `ikke_oppgitt`, `kildehenvisning_ubekreftet = true` og `kildehenvisning = null`, og `antall_nedgradert` øker med én
**Og** den ubekreftede teksten finnes bare i råsvaret og aldri i API-svaret

**Gitt** krav med status `ikke_oppgitt` eller `mangler` i råsvaret
**Når** resultatet valideres
**Så** er `kildehenvisning` alltid `null`

**Gitt** at kildekontrollen er koblet inn som trinn 3 i `behandle_rasvar`
**Når** et analyseresultat vises i nettleseren
**Så** vises et nedgradert krav med «Ikke oppgitt» og den faste ⚠-advarselen i kildekolonnen, og den ugyldige teksten vises aldri

### Story 1.5: Kravanalysen vises tydelig

Som Emma,
vil jeg se annonsekravene gruppert etter kravtype, med status og sitat,
slik at jeg ser hva CV-en min dekker, hva som ikke er oppgitt, og hva som mangler.

**Sporbarhet:** FR-4, FR-5, FR-7, NFR-19, NFR-20, NFR-22 (lasteindikator), AD-18 (`textContent`), UX-DR2, 9–12, 28, 30, 31, 33
**Avhengigheter:** 1.3, 1.4
**Tester:** Playwright-tester av UX-tilstand S1, S2 og S2a, fokus og rulling, og tastaturflyt gjennom kjerneflyten

**Acceptance Criteria:**

**Gitt** et vellykket analyseresultat
**Når** det vises
**Så** vises seksjon 2 med den faste statusforklaringen og to ekte tabeller med kolonneoverskrifter, «Skal-krav» og «Ønskede kvalifikasjoner», med kravene i svarets rekkefølge
**Og** hvert krav har ett statusmerke med ikon og tekst. Dekkede krav viser sitatet ordrett i «» og kursiv, og de andre viser «–». Det finnes ingen poengsum, opptelling, prosent, sortering eller filtrering

**Gitt** en kravgruppe uten krav, eller et svar med tom `krav`
**Når** resultatet vises
**Så** vises de faste tom-tekstene (UX-tilstand S2a), og seksjon 3 og 4 vises som vanlig

**Gitt** en analyse som pågår
**Når** brukeren ser på siden
**Så** vises lasteindikatoren og statuslinjen (`aria-live="polite"`). Begge AI-knappene, CV-feltet, annonsefeltet og utkastet er låst, og tidligere resultater står uendret (UX-tilstand S1)
**Og** en ny analyse kan ikke startes samtidig

**Gitt** første vellykkede analyse
**Når** resultatet er vist
**Så** ruller siden til «2 Kravanalyse», som får fokus (`tabindex="-1"`), og statuslinjen sier «Analysen er ferdig.»
**Og** ved en senere analyse blir rulleposisjon og fokus stående

**Gitt** en vellykket analyse
**Når** resultatet er vist
**Så** står CV-teksten og annonseteksten uendret i feltene og kan endres, slik at brukeren kan kjøre ny analyse (FR-1)

**Gitt** et mock-svar for en engelsk stillingsannonse
**Når** det vises
**Så** vises resultatet på samme måte, og sitatene er ordrette fra CV-teksten

**Gitt** tekst fra KI-svaret
**Når** den settes inn på siden
**Så** brukes `textContent` eller `value`

### Story 1.6: Anthropic-adapter og prompt bak én port

Som Emma,
vil jeg at appen analyserer teksten min med KI-tjenesten på en kontrollert måte,
slik at vanlig modus virker med min egen nøkkel, uten skjulte forsøk eller ubegrenset ventetid.

**Sporbarhet:** NFR-7, NFR-18, NFR-22, NFR-23, FR-7 (norsk resultat), AD-3, AD-7 (`transform_schema`, versjonshash), AD-9, AD-10 (mapping), AD-11, AR-22, PF-5, PF-8
**Avhengigheter:** 1.2
**Tester:** `tests/unit/test_anthropic_kilde.py` med falsk klient, test av sendt skjema og hashtest av versjoner

**Acceptance Criteria:**

**Gitt** `app/ki/prompts.py`
**Når** den leses
**Så** ligger modell-ID `claude-haiku-5-5`, `max_tokens=8000`, `thinking={"type": "disabled"}`, `PROMPTVERSJON` og prompttekstene der og ikke andre steder
**Og** brukertekst står mellom tagger, avsluttende tagger i brukerteksten nøytraliseres, og prompten krever norsk resultat og ordrette sitater, også når stillingsannonsen er på engelsk

**Gitt** en falsk klient
**Når** adapteren kalles
**Så** er klienten laget med eksplisitt `api_key`, `base_url`, `max_retries=0` og `timeout`, og bare når en nøkkel finnes
**Og** råteksten hentes fra den eneste blokken med `type == "text"` (ikke `content[0]`), og `stop_reason`, request-id og tokenbruk havner i `Rasvar`

**Gitt** at den falske klienten gir 401/403, 429, 400 om kreditt- eller betalingsgrense, tilkoblingsfeil, 5xx, 529, en annen 4xx, eller overskrider fristen (lav `frist_s`)
**Når** adapteren kalles
**Så** blir feiltypen henholdsvis `ugyldig_nokkel`, `kvote`, `kvote`, `nettverksfeil`, `tjenestefeil`, `tjenestefeil`, `intern_feil` og `tidsavbrudd`
**Og** det gjøres nøyaktig ett kall, uten automatiske nye forsøk

**Gitt** skjemaet som sendes til leverandøren
**Når** det er laget med `transform_schema`
**Så** inneholder det ikke `minLength`, `maxLength`, `minimum`, `maximum`, `pattern`, `oneOf` eller `not`, og alle objekter har `additionalProperties: false`

**Gitt** lagrede SHA-256-verdier for de tre JSON-skjemaene og prompttekstene per versjon
**Når** innholdet endres uten ny `SKJEMAVERSJON` eller `PROMPTVERSJON`
**Så** feiler testen

**Gitt** story-en
**Når** den gjennomføres
**Så** gjøres det ingen ekte KI-kall. Første manuelle prøve med ekte nøkkel gjøres først når kreditten er avklart (PF-7) og regnes med i budsjettet

### Story 1.7: Feil ved analyse – teksten beholdes, og brukeren kan prøve igjen

Som Emma,
vil jeg få en forståelig melding når analysen feiler, og beholde teksten og resultatene mine,
slik at jeg aldri mister arbeid og vet hva jeg kan gjøre.

**Sporbarhet:** FR-19, FR-22 (bekreftelse ved nytt forsøk), NFR-22, AD-6 (én handling om gangen), AD-10, AD-11, UX-DR20, 28, PF-8
**Avhengigheter:** 1.5, 1.6
**Tester:** API-tester av alle feiltyper, og Playwright-tester av UX-tilstand E1 (hver type, at teksten beholdes, «Prøv igjen», ingen kontakt med appen, frontendfrist)

**Acceptance Criteria:**

**Gitt** hver feiltype fra porten
**Når** `POST /api/analyse` feiler
**Så** har svaret formatet `{ "feil": [...] }` og HTTP-statusen fra AD-10
**Og** svaret inneholder ikke brukerens tekst

**Gitt** en feil ved analyse i vanlig modus
**Når** svaret kommer
**Så** vises en varselboks i seksjon 1 (`role="alert"`, med fokus) med den faste meldingen for feiltypen, setningen om at teksten og resultatene er beholdt, og «Prøv igjen»
**Og** feltene, tidligere resultater og utkastet er uendret, og et ufullstendig svar vises aldri som resultat

**Gitt** at `fetch` feiler, at serveren ikke svarer, eller at svaret ikke er gyldig JSON
**Når** feilen behandles
**Så** vises meldingen om at nettleseren ikke fikk kontakt med appen
**Og** en ukjent feiltype gir meldingen for `intern_feil`

**Gitt** at frontendfristen (70 s, overstyrt til lav verdi i testen) utløper
**Når** feilen behandles
**Så** vises meldingen for tidsavbrudd

**Gitt** en varselboks med «Prøv igjen»
**Når** brukeren trykker «Prøv igjen»
**Så** sendes feltene slik de er nå, først etter ny lengdekontroll **og** kontroll av at personvernbekreftelsen fortsatt er gitt
**Og** er lengden ugyldig, vises UX-tilstand S0a uten kall. Er bekreftelsen fjernet, gjøres ikke noe kall, og hjelpeteksten om bekreftelse vises

**Gitt** at en analyse pågår
**Når** brukeren prøver å starte en ny handling, også via «Prøv igjen»
**Så** startes ingen ny forespørsel. Det er høyst én pågående KI-handling
**Og** appen gjør aldri automatiske nye forsøk

**Gitt** meldingstekstene
**Når** de vises
**Så** kommer de bare fra `web/js/tekster.js` og er ordrett lik EXPERIENCE.md

**Gitt** feiltypen `ugyldig_nokkel` ved analyse, før Story 3.6 er implementert (midlertidig trinn, godkjent 2026-12-09)
**Når** feilen vises
**Så** vises E2-teksten fra EXPERIENCE.md i seksjon 1 med bare «Lukk», uten «Prøv igjen» og uten modusbytte, og teksten og resultatene er uendret
**Og** FR-18 rapporteres ikke som oppfylt. Den fullstendige E2-løsningen med «Gå til demomodus», både for analyse og nytt søknadsutkast, implementeres og testes i Story 3.6 og skal da samsvare med EXPERIENCE.md

### Story 1.8: Ingen lagring, ingen logging og en lukket lokal server

Som Emma,
vil jeg kunne stole på at appen ikke lagrer eller logger teksten min, og at andre nettsider eller maskiner ikke kan bruke den,
slik at risikoen for at CV-en og nøkkelen min kommer på avveie, er redusert.

**Sporbarhet:** FR-20, FR-21, NFR-18, AD-2, AD-12, AD-13, AD-18 (forbudte API-er), AD-19 (sikkerhetstester), UX-DR34, PF-12
**Avhengigheter:** 1.6, 1.7
**Tester:** `tests/api/test_sikkerhet.py`, lekkasjetest etter AD-12, Playwright-test av lagring og omlasting, og statisk søk etter forbudte API-er i `web/js`

**Acceptance Criteria:**

**Gitt** en kjenningsstreng i CV-teksten og en falsk nøkkel sendt gjennom den ekte adapteren med falsk klient, for alle feiltyper, også uventet unntak og 422
**Når** forespørslene er behandlet
**Så** finnes verken strengen eller nøkkelen i svar, `caplog` eller `capfd` (med `raise_server_exceptions=False`)
**Og** loggerne `anthropic`, `httpx2` og `httpcore2` står på WARNING, og serverlogger inneholder bare feiltype, rute, statuskode og request-id

**Gitt** at siden er brukt med tekst, resultater og bekreftelse
**Når** siden lastes på nytt
**Så** er alt innhold og bekreftelsen borte, og siden starter i UX-tilstand S0
**Og** ingenting er skrevet til `localStorage`, `sessionStorage`, IndexedDB eller cookies, tekstfeltene har `autocomplete="off"`, og alle svar fra `/api/*` har `Cache-Control: no-store`

**Gitt** en POST med ugyldig Host, manglende eller feil `Content-Type`, fremmed `Origin` eller `Sec-Fetch-Site: cross-site`
**Når** den mottas
**Så** avvises den før parsing med `ugyldig_foresporsel` (ugyldig Host gir ren tekst etter AD-13)
**Og** legitim bruk fra appens eget opphav virker

**Gitt** forespørsler til `/.env`, `/data/fasit/T1.json` og `/../.env`
**Når** de sendes
**Så** gir de 404, `/docs`, `/redoc` og `/openapi.json` er slått av, og CSP, `X-Content-Type-Options` og `Referrer-Policy` er satt etter AD-13

**Gitt** injeksjonstekst i alle tekstfelt i et mock-råsvar
**Når** resultatet vises
**Så** vises teksten bokstavelig
**Og** det statiske søket finner ingen `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `console`-logging av tilstand eller tekst, inline-skript, inline-stil eller `on*=` i `web/`

**Gitt** README
**Når** story-en er ferdig
**Så** beskriver README appens lokale håndtering (ingen permanent lagring, ingen logging av innhold, tilstand bare i nettleserens minne) **adskilt fra** KI-leverandørens behandling (PF-12)
**Og** tiltakene beskrives som risikoreduserende, ikke som garantier

## Epic 2: CV-forbedringsforslag og søknadsutkast som brukeren eier

Emma får begrunnede forslag knyttet til annonsekrav og et søknadsutkast hun kan redigere og kopiere. Ved ny analyse beholdes utkastet hennes, og hun bestemmer selv når et nytt skal lages. Skjemaene for forslag og utkast og prompten for første analyse finnes fra Story 1.2 og 1.6. Epic 2 lager visningen, utkastlogikken og det nye utkastkallet.

**Dekker:** FR-8–FR-11 · NFR-7, -19, -20, -22 · AD-3, -4, -6, -7, -8, -10, -11, -14, -18, -20 · UX-DR14–19 · PF-14, PF-15 · U-6 (kjent begrensning)
**Rekkefølge:** 2.1 → 2.2 → 2.3 → 2.4 → 2.5
**Kjent begrensning (AD-15, U-6):** Promptene for ny analyse (`AnalysesvarUtenUtkast`) og nytt søknadsutkast (`Soknadsutkastsvar`) inngår ikke i den formelle KI-evalueringen, som dekker analyse med utkast (`AnalysesvarMedUtkast`). Dette dokumenteres i README og resultattabellen.

### Story 2.1: CV-forbedringsforslag som forslagskort

Som Emma,
vil jeg se begrunnede forslag knyttet til konkrete annonsekrav,
slik at jeg vet hva i CV-en min jeg bør fremheve, omformulere eller flytte.

**Sporbarhet:** FR-8, SM-6 (`cv_grunnlag` til evalueringen), SM-C1, AD-7, AD-20 (`Forslag` uten `cv_grunnlag`), UX-DR14, PF-15
**Avhengigheter:** 1.5
**Tester:** enhetstester av validering av krysshenvisninger og typer, og Playwright-tester av kortene og tom-tilstanden

**Acceptance Criteria:**

**Gitt** et forslag der `krav_ider` er tom eller viser til en id som ikke finnes i `krav`, eller der `type` mangler eller er ugyldig, eller der `forslag`, `begrunnelse` eller `cv_grunnlag` er tom
**Når** `behandle_rasvar` kjøres
**Så** blir hele svaret `ufullstendig_svar` (AD-7, B-8)

**Gitt** et gyldig svar med forslag
**Når** det vises
**Så** vises seksjon 3 med ett kort per forslag i modellens rekkefølge, med kicker (FREMHEV, OMFORMULER eller FLYTT), `forslag` som tittel, `begrunnelse` som brødtekst og «Knyttet til: …» med kravtekstene, kommaseparert
**Og** kortene kan bare leses

**Gitt** API-svaret
**Når** det sendes til nettleseren
**Så** inneholder det ikke `cv_grunnlag`. Feltet finnes bare i råsvaret

**Gitt** `forslag: []`
**Når** resultatet vises
**Så** vises den faste teksten for ingen forslag, og det er ikke en feil

**Gitt** prompten for analyse
**Når** den leses
**Så** sier den at forslag bare gis ved reelt behov, bare bygger på innhold fra CV-teksten og aldri inneholder oppdiktede kvalifikasjoner
**Og** om dette faktisk skjer, måles bare i evalueringen (SM-1, SM-6, PF-15), ikke i de automatiske testene

### Story 2.2: Søknadsutkast som kan redigeres og kopieres

Som Emma,
vil jeg få et søknadsutkast jeg kan endre direkte og kopiere med ett klikk,
slik at jeg slipper å starte fra blankt ark og har kontroll over teksten.

**Sporbarhet:** FR-9, SM-8, AD-18 (`utkast`, `redigerUtkast`, LF-normalisering), UX-DR15, 17, 28
**Avhengigheter:** 2.1
**Tester:** Playwright-tester av redigering, kopiering (vellykket og feil, med stubbet `navigator.clipboard.writeText`) og låsing

**Acceptance Criteria:**

**Gitt** første vellykkede analyse
**Når** resultatet vises
**Så** vises seksjon 4 med et redigerbart felt (minst 170 px) med søknadsutkastet, hjelpeteksten under og ikke noe merke
**Og** `generert_tekst` og `tekst` settes med linjeskift normalisert til LF

**Gitt** at brukeren redigerer utkastet
**Når** teksten endres
**Så** endrer bare `redigerUtkast(tekst)` `utkast.tekst`, og «redigert» er avledet som `tekst !== generert_tekst` og lagres ikke

**Gitt** «Kopier søknadsutkast»
**Når** brukeren trykker på knappen
**Så** kopieres hele den nåværende teksten, også endringene. Knappen viser «Kopiert ✓» i ca. 2 s, og det meldes via `aria-live="polite"`

**Gitt** at kopieringen feiler
**Når** brukeren trykker på knappen
**Så** vises «Kunne ikke kopiere. Marker teksten og kopier den manuelt.»

**Gitt** et pågående KI-kall
**Når** brukeren prøver å redigere utkastet
**Så** er feltet skrivebeskyttet, mens kopiering fortsatt virker

### Story 2.3: Ny analyse beholder søknadsutkastet

Som Emma,
vil jeg kunne endre CV-teksten og analysere på nytt uten å miste utkastet jeg har jobbet med,
slik at jeg kan forbedre CV-en trinnvis.

**Sporbarhet:** FR-10, FR-19, AD-6 (`med_utkast`), AD-18, UX-DR7, 16, 30, PF-14
**Avhengigheter:** 2.2
**Tester:** API-test av `med_utkast` og skjemavalg, og Playwright-tester av UX-tilstand S3 med redigert og uredigert utkast, og feil ved ny analyse

**Acceptance Criteria:**

**Gitt** at et søknadsutkast finnes og bekreftelsen er gitt
**Når** brukeren trykker «Analyser på nytt»
**Så** sendes `med_utkast: false`, serveren bruker `AnalysesvarUtenUtkast` og svarer med `soknadsutkast: null`

**Gitt** en vellykket ny analyse
**Når** resultatet vises
**Så** er kravanalysen og forslagene erstattet, og utkastet, redigert eller ikke, er uendret og merket «Basert på forrige analyse»
**Og** statuslinjen sier «Analysen er oppdatert. Søknadsutkastet ditt er beholdt.», og rulleposisjon og fokus blir stående (UX-tilstand S3)

**Gitt** en ny analyse som feiler
**Når** feilen vises
**Så** er felt, kravanalyse, forslag, utkast og merke uendret (FR-19)

**Gitt** at det ikke finnes noe utkast
**Når** en analyse startes
**Så** sendes `med_utkast: true`

**Gitt** merket «Basert på forrige analyse»
**Når** det vises
**Så** bruker det stilen `draft-tag` (at merket aldri vises i demomodus, testes i Epic 3)

### Story 2.4: Endepunkt for nytt søknadsutkast

Som Emma,
vil jeg at et nytt utkast bygger på det som sist ble analysert, og kontrolleres like strengt som analysen,
slik at utkastet aldri bygger på tekst eller krav som ikke er kontrollert.

**Sporbarhet:** FR-11, NFR-7, AD-3 (`lag_soknadsutkast`), AD-4 (`kjor_soknadsutkast`), AD-6, AD-7 (`Soknadsutkastsvar`), AD-8, AD-10, AD-14 (100 krav / 1 000 tegn **[F]**), AD-20, U-6, U-7, PF-15
**Avhengigheter:** 1.6, 2.3
**Tester:** API-tester av inputkontroll, kildekontroll, grenseverdier, 409 og mock-svar, og adaptertest med falsk klient

**Acceptance Criteria:**

**Gitt** `POST /api/soknadsutkast` med `{cv, annonse, krav}`
**Når** forespørselen mottas
**Så** kjøres inputkontrollen (AD-14) og kildekontrollen (AD-8) på nytt før porten kalles

**Gitt** 100 og 101 krav, og kravfelt med 1 000 og 1 001 tegn
**Når** de sendes
**Så** godtas 100 krav og 1 000 tegn, mens 101 krav og 1 001 tegn gir 422 uten kall
**Og** grensene er de samme konstantene i `app/core` som den strukturelle valideringen i AD-7 bruker, slik at et analysesvar som overskrider dem, blir `ufullstendig_svar`
**Og** grensene er foreløpige **[F]** og kontrolleres mot svar på testdataene før de låses (U-7)

**Gitt** et gyldig mock-svar
**Når** ruten svarer
**Så** er svaret `Utkastresultat {soknadsutkast, metadata}` etter AD-20

**Gitt** at appen er startet uten nøkkel
**Når** ruten kalles
**Så** svarer den 409 `ikke_tilgjengelig_i_demo`, og porten kalles ikke

**Gitt** den ekte adapteren med falsk klient
**Når** `lag_soknadsutkast` kalles
**Så** gjøres ett kall med `Soknadsutkastsvar`-skjemaet og samme feilmapping som for analysen (AD-10)

**Gitt** prompten for nytt utkast i `app/ki/prompts.py`
**Når** den leses
**Så** har den de samme reglene mot oppdiktede kvalifikasjoner som analyseprompten og er dekket av hashtesten for versjoner
**Og** README og resultattabellen dokumenterer at denne prompten ikke evalueres formelt (AD-15, U-6), og at kildekontroll og validering ikke viser at innholdet er faktisk riktig (PF-15)

### Story 2.5: Generere nytt søknadsutkast i grensesnittet

Som Emma,
vil jeg selv velge når et nytt utkast skal lages, og bli spurt før endringene mine overskrives,
slik at jeg aldri mister tekst uten å ha valgt det.

**Sporbarhet:** FR-11, FR-19, FR-22, AD-6 (`analysert_input`, informasjonslinje), AD-11 («Prøv igjen»), AD-18, UX-DR18, 19, 20, 28, PF-14
**Avhengigheter:** 2.4
**Tester:** Playwright-tester av direkte generering, dialogen (behold, erstatt, Esc, fokus), UX-tilstand S4, informasjonslinjen, feil med beholdt utkast, bekreftelse før kall, og at grunnlaget er `analysert_input`

**Acceptance Criteria:**

**Gitt** at et utkast finnes
**Når** seksjon 4 vises
**Så** vises «Generer nytt søknadsutkast» som `button-secondary`

**Gitt** et uredigert utkast og en gyldig bekreftelse
**Når** knappen trykkes
**Så** starter genereringen direkte. Knappen viser «Genererer …» og er låst, alle AI-handlinger, felt og utkastet er låst, og statuslinjen viser lasteteksten

**Gitt** et redigert utkast
**Når** knappen trykkes
**Så** åpnes `<dialog>` med de faste tekstene. Fokus står på «Behold mitt utkast», og Esc eller klikk utenfor virker som «Behold mitt utkast»
**Og** «Behold mitt utkast» gir et uendret utkast og ikke noe kall, og «Erstatt» starter genereringen. Fokus holdes inne i dialogen og går tilbake til knappen når den lukkes

**Gitt** at bekreftelsen er fjernet
**Når** brukeren trykker «Generer nytt søknadsutkast» eller «Prøv igjen» i seksjon 4
**Så** gjøres ikke noe kall, og den eksisterende hjelpeteksten om bekreftelse vises (PF-14)

**Gitt** vellykket generering
**Når** svaret er vist
**Så** er teksten byttet (`generert_tekst` = `tekst`), merket «Basert på forrige analyse» er fjernet, og statuslinjen sier «Nytt søknadsutkast er laget.» (UX-tilstand S4)

**Gitt** at feltene, trimmet etter AD-14, avviker fra `analysert_input`
**Når** seksjon 4 vises
**Så** vises informasjonslinjen om endret tekst over knappen med den faste teksten og i stilen `metadata-line`. Knappen er fortsatt aktiv
**Og** linjen forsvinner etter neste vellykkede analyse

**Gitt** et kall for nytt utkast
**Når** forespørselen sendes
**Så** inneholder den `analysert_input` og den validerte kravanalysen, aldri feltene slik de står nå

**Gitt** at genereringen feiler med en annen feiltype enn `ugyldig_nokkel`
**Når** feilen vises
**Så** vises en varselboks i seksjon 4 med «Det nye søknadsutkastet ble ikke laget. Utkastet ditt er beholdt uendret.», andre setning for feiltypen og «Prøv igjen», og utkastet og merket er uendret
**Og** «Prøv igjen» sender `analysert_input` og den validerte kravanalysen på nytt, etter kontroll av bekreftelsen

**Gitt** feiltypen `ugyldig_nokkel` ved nytt utkast, før Story 3.6 er implementert (midlertidig trinn)
**Når** feilen vises
**Så** vises E2-teksten i seksjon 4 med bare «Lukk», og utkastet er beholdt uten modusbytte
**Og** den endelige løsningen etter EXPERIENCE.md kommer i Story 3.6

**Gitt** at en KI-handling pågår
**Når** brukeren prøver å starte en ny
**Så** startes ingen ny forespørsel, og appen gjør aldri automatiske nye forsøk

## Epic 3: Demomodus – sensor prøver hele flyten uten nøkkel

Ingrid starter appen uten nøkkel og ser T1–T6 med lagrede svar i samme visning, tydelig merket, uten KI-kall og uten kostnad. Får Emma nøkkelen avvist, kan hun selv velge demomodus.

**Dekker:** FR-12–FR-18 (FR-15 bare teknisk) · NFR-1, -14, -16 · AD-4 (`vis_lagret`), -5, -13, -16 (innlaster og integritet), -17, -18, -19, -20 · UX-DR16, 19, 21–27 · U-8, U-10 · PF-16
**Rekkefølge:** 3.1 → 3.2 → 3.3 → 3.4 → 3.5 → 3.6. Story 3.1 kan gjøres parallelt med Epic 1–2.
**FR-15:** Epicen gjør demomodus **teknisk ferdig** og tester den med konstruerte demofiler i `tests/mockdata/`. FR-15 rapporteres **ikke** som oppfylt før Epic 4 har generert ekte lagrede svar fra den formelle evalueringen (se «Demomodus (Epic 3) og FR-15 (Epic 4)»).

### Story 3.1: Fiktive testdata T1–T6

Som Ingrid (sensor),
vil jeg ha seks faste, fiktive testkombinasjoner som dekker ulike situasjoner,
slik at demomodus og evalueringen bygger på de samme kontrollerte dataene.

**Sporbarhet:** U-10, U-8, NFR-1, NFR-16, AD-16 (UTF-8, LF), AD-17, FR-2 (testdata avvises ikke), FR-5 (begge statusene i fasiten), FR-14, PF-16
**Avhengigheter:** 1.3
**Tester:** datatest (filene finnes, JSON-form, ingen `\r`, alle lengder innenfor grensene i AD-14)

**Acceptance Criteria:**

**Gitt** `data/testdata/`
**Når** story-en er ferdig
**Så** finnes `CV1.txt`–`CV5.txt`, `A1.txt`–`A6.txt` og `testkombinasjoner.json` med `id`, `tittel`, `beskrivelse`, `sprakscenario`, `cv_fil` og `annonse_fil` for T1–T6 etter situasjonene i briefen (T1 god match, T2 delvis match, T3 svak match, T4 relevant erfaring formulert annerledes, T5 kort CV)
**Og** T6 er CV1 + A6 (engelsk stillingsannonse) med `sprakscenario: true`

**Gitt** utkast laget av KI
**Når** Syvert har kontrollert og godkjent dem
**Så** er alle personer, arbeidsgivere og opplysninger fiktive, og ingen ekte CV-er brukes, heller ikke gruppemedlemmenes egne (NFR-1, PF-16)

**Gitt** testsettet samlet
**Når** det kontrolleres
**Så** inneholder det annonsekrav som etter Syverts vurdering gir alle tre statusene, også både *mangler* og *ikke oppgitt* (FR-5)

**Gitt** lengdekontrollen i AD-14
**Når** alle CV-er og annonser kontrolleres
**Så** avvises ingen av dem, heller ikke CV5 (FR-2, U-8)
**Og** brytes en grense, legges det fram for Syvert. Grensene endres ikke uten godkjenning

**Gitt** filene i `data/`
**Når** datatesten kjøres
**Så** er de UTF-8 uten `\r`, og testen feiler hvis `\r` finnes

**Gitt** titler og beskrivelser av testkombinasjonene
**Når** de brukes i appen
**Så** kommer de bare fra `testkombinasjoner.json`, og `tekster.js` har ingen tekst om testkombinasjonene (AD-17)

### Story 3.2: Oppstart og merking av demomodus

Som Ingrid,
vil jeg at appen starter i en tydelig merket demomodus når jeg ikke har nøkkel,
slik at jeg ser med en gang at dette er lagrede svar for fiktive eksempler.

**Sporbarhet:** FR-12, FR-13, FR-16, FR-17, FR-22 (ingen personvernboks i demo), NFR-14, AD-5, UX-DR22, 24
**Avhengigheter:** 1.8
**Tester:** API-tester av status og 409, og Playwright-tester av UX-tilstand M0, banner, låste felt og at personvernboksen ikke vises

**Acceptance Criteria:**

**Gitt** at appen er startet uten nøkkel
**Når** siden lastes
**Så** gir `GET /api/status` `modus: "demo"`, og siden viser UX-tilstand M0 med demobanneret først i dokumentet (`role="status"`, kan ikke lukkes, fast tekst) over toppteksten

**Gitt** M0
**Når** seksjon 1 vises
**Så** står «Velg testkombinasjon» med skrivebeskyttede felt med stiplet kant, den faste forklaringen med henvisning til «Vanlig modus» i README, «Vis analyse» deaktivert og «Analyser på nytt» deaktivert med «Krever vanlig modus med API-nøkkel.»
**Og** personvernboksen vises ikke

**Gitt** demomodus
**Når** brukeren prøver å skrive i feltene
**Så** kan teksten ikke endres (FR-17)

**Gitt** at appen er startet uten nøkkel
**Når** `POST /api/analyse` eller `POST /api/soknadsutkast` kalles
**Så** svarer serveren 409 `ikke_tilgjengelig_i_demo`, og porten kalles ikke

**Gitt** demomodus
**Når** brukeren er i UX-tilstand M0, M1 eller M2
**Så** er demobanneret alltid synlig

### Story 3.3: Liste over testkombinasjoner

Som Ingrid,
vil jeg velge en testkombinasjon og se den fiktive CV-en og annonsen,
slik at jeg vet hva svarene gjelder før jeg ser dem.

**Sporbarhet:** FR-14, AD-17, AD-20 (`GET /api/demo`, `Testkombinasjon`), UX-DR23
**Avhengigheter:** 3.1, 3.2
**Tester:** API-test av demolisten, og Playwright-tester av valg med tastatur og mus og av «Ikke tilgjengelig»

**Acceptance Criteria:**

**Gitt** `GET /api/demo`
**Når** listen hentes
**Så** inneholder den T1–T6 med `id`, `tittel`, `beskrivelse`, `sprakscenario`, `cv`, `annonse` og `tilgjengelig`, hentet bare fra `testkombinasjoner.json` og tekstfilene
**Og** filstier og hasher sendes ikke til nettleseren

**Gitt** M0
**Når** listen vises
**Så** er den en radiogruppe 3 × 2 med tittel og beskrivelse, uten noe valgt, og T6 er merket som språkscenario

**Gitt** at brukeren velger en testkombinasjon med klikk, mellomrom eller piltast
**Når** valget er gjort
**Så** fylles **bare** de låste feltene med CV-tekst og annonsetekst, seksjon 2–4 endres ikke, og «Vis analyse» blir aktiv

**Gitt** en testkombinasjon med `tilgjengelig: false`
**Når** listen vises
**Så** står «Ikke tilgjengelig» under beskrivelsen
**Og** når den er valgt, er «Vis analyse» deaktivert, og meldingen om at det ikke finnes noe gyldig lagret svar står i seksjon 1

### Story 3.4: Innlasting og integritetskontroll av lagrede svar

Som Ingrid,
vil jeg at lagrede svar kontrolleres og behandles nøyaktig som ekte svar,
slik at det demomodus viser, ikke er endret i etterkant og følger de samme reglene som vanlig modus.

**Sporbarhet:** FR-15 (teknisk), FR-16, FR-6, AD-4 (`vis_lagret`), AD-5, AD-16, AD-17, AD-19, AD-20 (`Demofil`, `GET /api/demo/{id}`), SM-C5
**Avhengigheter:** 3.3
**Tester:** enhets- og API-tester med konstruerte demofiler (gyldig, feil hash, feil versjon, ugyldig struktur, mangler), FR-16-test og test av at fasiten ikke leses

**Acceptance Criteria:**

**Gitt** en konstruert `Tn.json` i formatet `Demofil` i `tests/mockdata/`
**Når** `GET /api/demo/{id}` kalles
**Så** kontrollerer `vis_lagret` SHA-256 for råsvar, CV-fil og annonsefil og at skjema- og promptversjon stemmer med koden, og kjører `behandle_rasvar`
**Og** svaret er et `Analyseresultat` med `metadata.kilde = "lagret"`, testkombinasjon, kjøring, modell, promptversjon og dato

**Gitt** en demofil med feil hash, feil versjon eller ugyldig struktur
**Når** den lastes
**Så** svarer API-et 500 `lagret_svar_ugyldig`

**Gitt** en testkombinasjon i `mangler.json` eller uten demofil
**Når** den hentes
**Så** svarer API-et 404 `lagret_svar_mangler`, og `tilgjengelig` er `false` i listen

**Gitt** et dekket krav med ugyldig sitat i en demofil
**Når** svaret behandles
**Så** nedgraderes kravet som i vanlig modus (FR-6, AD-8)

**Gitt** demorutene
**Når** de testes med nettverksvakten og en port som feiler testen hvis den kalles
**Så** gjøres ingen KI-kall (FR-16), demorutene har ingen referanse til porten eller adapteren, og `app/demo` leser aldri `data/fasit/`

**Gitt** T1–T6-testen
**Når** den kjøres
**Så** krever den for hver T enten en gyldig demofil eller en post i `mangler.json`, og en dokumentert mangel gir en advarsel
**Og** testene som krever ekte demofiler, kan hoppes over med tydelig grunn fram til Epic 4. **Etter Epic 4 og i den endelige leveransekontrollen er de obligatoriske** (AD-16, NFR-17)

**Gitt** hashkontrollen
**Når** den er bestått
**Så** bekrefter den bare at filene ikke er endret mot de registrerte referanseverdiene. Den er ikke alene bevis på at svaret kommer fra en ekte KI-kjøring. Opphavet kontrolleres mot evalueringsloggen i Epic 4 (AD-16)

### Story 3.5: Visning av lagrede svar

Som Ingrid,
vil jeg se lagrede svar i samme visning som i vanlig modus, med tydelig opphav,
slik at jeg kan vurdere hele kjerneflyten uten nøkkel og uten å forveksle svarene med fasit.

**Sporbarhet:** FR-15 (teknisk), FR-16, FR-17, AD-18 (lagret svar erstatter utkastet, `basert_paa_forrige_analyse = false`), UX-DR16, 19, 25–27
**Avhengigheter:** 3.4, 2.5
**Tester:** Playwright-tester av UX-tilstand M1, M2 med dialog, at merket ikke vises i demo, deaktiverte knapper med forklaring, at redigering og kopiering virker, feil under innlasting og demofeilmeldinger. Alt med konstruerte demofiler.

**Acceptance Criteria:**

**Gitt** en valgt tilgjengelig testkombinasjon
**Når** brukeren trykker «Vis analyse»
**Så** byttes seksjon 2–4 med en gang **uten KI-ventetid og uten KI-lasteindikator**. Det gjøres en lokal API-forespørsel, men ingen KI-kall (UX-tilstand M1)
**Og** øverst i seksjon 2 står metadatalinjen «**Lagret svar, ikke fasit.** T{n} · Kjøring {k} · Modell: … · Promptversjon: … · Dato: …»

**Gitt** M1
**Når** brukeren arbeider med resultatet
**Så** kan utkastet redigeres og kopieres, «Generer nytt søknadsutkast» og «Analyser på nytt» er deaktivert med «Krever vanlig modus med API-nøkkel.», og merket «Basert på forrige analyse» vises aldri

**Gitt** et redigert utkast
**Når** brukeren velger en annen testkombinasjon og trykker «Vis analyse»
**Så** vises dialogen først (UX-tilstand M2). «Behold mitt utkast» setter valget og feltene tilbake til kombinasjonen som vises, med resultatene uendret, og «Erstatt» viser den nye kombinasjonen

**Gitt** at innlastingen feiler (`lagret_svar_ugyldig`, `lagret_svar_mangler` eller ingen kontakt med appen)
**Når** feilen vises
**Så** står demofeilmeldingen i seksjon 1 uten «Prøv igjen» (med «Lukk» der EXPERIENCE.md har det)
**Og** eksisterende resultater og et eventuelt redigert utkast beholdes uendret

### Story 3.6: Ugyldig API-nøkkel – brukeren velger demomodus selv

Som Emma,
vil jeg få beskjed når nøkkelen min avvises, og selv velge om jeg vil gå til demomodus,
slik at appen aldri bytter modus uten at jeg vet det.

**Sporbarhet:** FR-18, FR-13, FR-11 (nøkkel avvist ved nytt utkast), FR-16, AD-5 (demorutene alltid tilgjengelige), AD-18 (modusbytte tømmer tilstanden), UX-DR21
**Avhengigheter:** 3.5
**Tester:** Playwright-tester av E2 i seksjon 1 og 4, «Lukk», «Gå til demomodus» (tømt tilstand, banner, demovisning) og at det ikke byttes automatisk, alt med server startet i vanlig modus med mock-port. API-test av `ugyldig_nokkel` (502).

**Acceptance Criteria:**

**Gitt** `ugyldig_nokkel` ved analyse
**Når** feilen vises
**Så** vises en varselboks i seksjon 1 med E2-teksten fra EXPERIENCE.md og knappene «Gå til demomodus» og «Lukk», og den midlertidige løsningen fra Story 1.7 er erstattet

**Gitt** `ugyldig_nokkel` ved nytt søknadsutkast
**Når** feilen vises
**Så** vises samme E2 i seksjon 4 med utkastet beholdt, og den midlertidige løsningen fra Story 2.5 er erstattet

**Gitt** E2
**Når** brukeren trykker «Lukk»
**Så** er tekst, resultater og utkast uendret, og modusen er fortsatt vanlig

**Gitt** at serveren er startet i **vanlig modus** og E2 vises
**Når** brukeren trykker «Gå til demomodus»
**Så** tømmer frontend innlimt tekst, resultater, utkast og bekreftelse, og viser M0 med banner (FR-13)
**Og** testkombinasjonene kan velges og vises via de eksisterende demorutene (`GET /api/demo`, `GET /api/demo/{id}`), uten nye endepunkter eller moduser

**Gitt** demomodus valgt etter E2
**Når** brukeren arbeider i demomodus
**Så** sendes ingen KI-kall og ikke noe brukerinnhold fra nettleseren. Bare demorutene kalles, og «Analyser på nytt» og «Generer nytt søknadsutkast» er deaktivert som i Story 3.5

**Gitt** at ingen knapp trykkes
**Når** tiden går, eller nye feil oppstår
**Så** bytter appen aldri modus selv

## Epic 4: Etterprøvbar evaluering av KI-kvaliteten

Ingrid kan sammenligne de ekte KI-svarene med en fasit laget på forhånd og lese en ærlig resultattabell. Demomodus får ekte lagrede svar.

**Dekker:** FR-15 (oppfyllelse), FR-4–FR-9 og FR-7 (evaluert) · NFR-8, NFR-10–NFR-13 · SM-1–SM-7, SM-10, SM-C1–SM-C5 · §8.1 · AD-15, AD-16 (generering), AD-17 · AR-22, AR-27, AR-28 · U-4, U-7 · PF-4, PF-7, PF-15, PF-16, PF-17
**Rekkefølge:** 4.1 → 4.2 → 4.3 → 4.4 → 4.5 → 4.6. 4.1–4.3 og utviklingskallene i 4.4 kan gjøres parallelt med Epic 2–3. Formell evaluering (4.5) krever ferdig og committet fasit (4.2) og låste innstillinger (4.4).
**Grunnprinsipper:**
- Reglene i PRD §8.1 er låst og endres ikke.
- Den faglige vurderingen av KI-svarene gjør Syvert manuelt. Hjelpeskript gjør bare mekaniske beregninger og kildekontroll, og KI vurderer ikke KI-svar.
- T1–T6 er reservert for formell evaluering. Kontrollerte utviklingskall og justering av prompten bruker separate, fiktive utviklingseksempler (PF-17).
- Budsjettet på 200 kr er kumulativt for utvikling og alle evalueringer, nullstilles aldri, og kostnader telles ikke dobbelt (AD-15).

### Story 4.1: Format for fasit, evalueringsskjema og resultattabell

Som Ingrid,
vil jeg at fasit, vurderinger og resultater har et fast format som er bestemt på forhånd,
slik at jeg kan etterprøve hver vurdering mot reglene.

**Sporbarhet:** U-4, NFR-10, NFR-11, §8.1, SM-1–SM-7, SM-C1, SM-C2, AD-17
**Avhengigheter:** 3.1
**Tester:** enhetstester av eventuelle hjelpeskript, med grensetilfellene i §8.1

**Acceptance Criteria:**

**Gitt** `data/fasit/`
**Når** formatet er fastsatt
**Så** angir det per testkombinasjon annonsekravene med forventet kravtype og status, og hvert reelt forbedringsbehov som annonsekrav pluss CV-passasje (NFR-10, SM-6)

**Gitt** evalueringsskjemaet i `eval/`
**Når** formatet er fastsatt
**Så** har det per kjøring felt for koblingen mellom KI-krav og fasitkrav (én til én, med sammenslått, oppsplittet, duplikat, ekstra og oppdiktet etter §8.1), status og kravtype per funnet krav, SM-1 per påstand, SM-2, SM-6 (a, b og c per behov), SM-7 (a og b), antall forslag uten behov (SM-C1) og andel dekket (SM-C2)
**Og** hver vurdering har plass til en kort begrunnelse

**Gitt** resultattabellen
**Når** formatet er fastsatt
**Så** har den alle kolonnene i NFR-11, med modell, promptversjon, skjemaversjon og dato, per testkombinasjon og per kjøring, med T1–T5 og T6 adskilt
**Og** den har plass til tekniske feil, «ikke gjennomført», variasjon mellom kjøringene, tidligere evalueringer og kjente begrensninger

**Gitt** at formatet er ferdig
**Når** det legges fram for Syvert
**Så** committes det etter godkjenning, **før** fasiten lages (spine «Overlevering»)

**Gitt** eventuelle hjelpeskript (for eksempel beregning av SM-4 og SM-5 fra skjemaet)
**Når** de kjøres
**Så** regner de bare på Syverts manuelle vurderinger
**Og** enhetstester dekker grensetilfellene i §8.1: 5 av 6 = bestått, 4 av 6 = ikke bestått, ingen funnede krav = ikke vurderbar og ikke bestått, og ingen avrunding

### Story 4.2: Fasit T1–T6 (manuelt arbeid, Syvert)

Som Ingrid,
vil jeg at fasiten er laget manuelt før noen KI-svar på testsettet er sett,
slik at evalueringen ikke kan tilpasses svarene.

**Sporbarhet:** NFR-10, AD-17, PF-16, PF-17, FR-5, SM-6
**Avhengigheter:** 4.1
**Tester:** datatest av fasitformatet (gyldig form, ID-er som stemmer med T1–T6)

**Acceptance Criteria:**

**Gitt** testdataene fra Story 3.1
**Når** fasiten lages
**Så** lager Syvert fasit for T1–T6 manuelt i formatet fra 4.1, uten KI-svar på T1–T6 som grunnlag (NFR-10)

**Gitt** fasiten samlet
**Når** den kontrolleres
**Så** inneholder den annonsekrav med både *mangler* og *ikke oppgitt*, og minst ett reelt forbedringsbehov

**Gitt** fasit, testdata og de låste reglene
**Når** de er ferdige
**Så** committes de etter Syverts godkjenning **før** første formelle evalueringskjøring og endres ikke etterpå
**Og** oppdages en feil i fasiten etter start, legges det fram for Syvert og dokumenteres. Det rettes aldri stille

**Gitt** applikasjonskoden
**Når** testen fra Story 3.4 kjøres
**Så** viser den at `app/` aldri leser `data/fasit/`, og fasiten sendes aldri til modellen

### Story 4.3: Evalueringsskript med forsøkslogg og budsjettkontroll

Som Ingrid,
vil jeg at hvert eneste forsøk mot KI-tjenesten registreres, og at budsjettet holdes,
slik at ingen forsøk skjules og resultatet ikke kan pyntes med nye forsøk.

**Sporbarhet:** AD-15, AD-9, AD-4, AD-8 (SM-2), AD-10, AD-11 (nye forsøk per feiltype), NFR-8, NFR-13, SM-10, SM-C5, §8.1, AR-27
**Avhengigheter:** 1.6, 2.1
**Tester:** enhetstester med falsk port: loggformat, at bare nye linjer skrives, nye forsøk per feiltype, maks tre forsøk, budsjettberegning og stopp, at planen ikke kan endres, og SM-2-tellingen

**Acceptance Criteria:**

**Gitt** `eval/kjor_evaluering.py`
**Når** det kjøres
**Så** kaller det porten og `behandle_rasvar` direkte og skriver bare nye linjer til `eval/logg/forsok.jsonl` som `Loggpost` med `posttype` `plan`, `startforbruk`, `forsok` eller `stopp`
**Og** ukjente verdier skrives som `"ukjent"`, aldri som `null` eller `0`

**Gitt** en formell evaluering
**Når** den startes
**Så** kreves en `plan`-post (`evaluering_id`, modell, SDK-versjon, promptversjon, skjemaversjon, modellinnstillinger, planlagt antall kjøringer 3 eller 1) og en `startforbruk`-post med faktisk samlet forbruk fra Anthropics konsoll, før første kjøring
**Og** planen kan ikke endres etterpå

**Gitt** hvert forsøk
**Når** det skjer
**Så** logges det med en gang, også ved feil, med alle feltene i AD-15. Råsvaret lagres uendret, og `utfall` settes av `behandle_rasvar`

**Gitt** en teknisk feil
**Når** neste forsøk vurderes
**Så** gis nye forsøk bare for `kvote`, `tidsavbrudd`, `nettverksfeil` og `tjenestefeil`, med høyst tre forsøk i alt per kjøring
**Og** `ufullstendig_svar` gir ikke bestått uten nytt forsøk, mens `ugyldig_nokkel` og `intern_feil` stopper evalueringen

**Gitt** budsjettet
**Når** et nytt forsøk skal startes
**Så** beregnes gjenværende budsjett som 200 kr − `startforbruk` − kostnadene som er registrert i den aktive evalueringen (budsjettkurs 12 kr/USD), mot verste tilfelle (input + `max_tokens`)
**Og** budsjettet er kumulativt for utvikling og alle evalueringer og nullstilles aldri. Tidligere kostnader ligger i `startforbruk` og telles ikke dobbelt
**Og** tillater ikke budsjettet neste forsøk, skrives en `stopp`-post, og resterende planlagte kjøringer registreres som `ikke_gjennomfort`

**Gitt** SM-2
**Når** et forsøk behandles
**Så** registrerer skriptet automatisk antall ugyldige kildehenvisninger i råsvaret og antallet som ble fanget opp, med samme `kildekontroll`-funksjon som appen. Den faglige kontrollen gjøres manuelt i skjemaet

**Gitt** testkjøringen
**Når** `uv run pytest` kjøres
**Så** gjøres ingen ekte kall, og evalueringsskriptet er ikke en del av testkjøringen (AD-19)

### Story 4.4: Klargjøring for formell evaluering med separate utviklingseksempler

Som Syvert,
vil jeg kontrollere prompt, grenser og kostnad med noen få ekte kall på separate utviklingseksempler før evalueringen låses,
slik at den formelle evalueringen kjøres med innstillinger som er prøvd og dokumentert, uten at T1–T6 er brukt på forhånd.

**Sporbarhet:** PF-4, PF-7, PF-17, U-7, U-8, AR-22, AR-27, NFR-1, NFR-6, NFR-8, NFR-12, NFR-13, §8.1, AD-7, AD-14, AD-15
**Avhengigheter:** 4.3 (utviklingskall). Låsing av innstillinger for formell evaluering forutsetter i tillegg ferdig og committet fasit fra 4.2.
**Tester:** datatest av utviklingseksemplene (fiktive, UTF-8 uten `\r`, innenfor lengdegrensene)

**Acceptance Criteria:**

**Gitt** at det trengs API-kreditt
**Når** kreditt vurderes kjøpt
**Så** kjøpes det bare etter Syverts eksplisitte godkjenning (PF-7), og faktisk forbruk leses fra Anthropics konsoll

**Gitt** separate, fiktive utviklingseksempler i `data/utviklingseksempler/` (KI-utkast kontrollert av Syvert, NFR-1)
**Når** kontrollerte utviklingskall gjøres etter Syverts godkjenning
**Så** logges de med `formell: false` og regnes med i det kumulative budsjettet
**Og** T1–T6 brukes ikke til utviklingskall eller justering av prompten (PF-17)

**Gitt** svarene fra utviklingskallene
**Når** de måles
**Så** er antall krav, feltlengder og tokenbruk kontrollert mot grensene 100 krav / 1 000 tegn og kostnadsanslaget (U-7)
**Og** eventuelle justeringer av prompt, grenser eller modellinnstillinger legges fram for Syvert. Endret prompt eller skjema får ny versjon (AD-7), og grensene endres ikke uten godkjenning **[F]**

**Gitt** godkjente innstillinger og en ferdig og committet fasit (4.2)
**Når** klargjøringen avsluttes
**Så** er modellinnstillingene, promptversjonen og skjemaversjonen låst og ført i memlog

**Gitt** valget mellom tre og én kjøring per testkombinasjon
**Når** det besluttes
**Så** begrunnes det med tid eller kostnad og føres i memlog før første formelle kjøring (PF-4, §8.1), og antallet kan aldri reduseres etterpå

### Story 4.5: Formell evaluering og ærlig resultattabell

Som Ingrid,
vil jeg lese en resultattabell som viser hva KI-tjenesten faktisk klarte på testsettet, også det som ikke besto,
slik at jeg kan vurdere KI-kvaliteten uavhengig av de automatiske testene.

**Sporbarhet:** NFR-9, NFR-11, NFR-12, NFR-13, NFR-5 (bekreftes: faktisk kostnad mot budsjettet), SM-1–SM-7, SM-10, SM-C1–SM-C5, §8.1, FR-4–FR-9, FR-7 (T6), AD-15, PF-15, U-6
**Avhengigheter:** 4.2 (fasit committet), 4.4 (innstillinger og antall kjøringer låst)

**Acceptance Criteria:**

**Gitt** den låste planen
**Når** evalueringen kjøres
**Så** kjøres alle planlagte kjøringer av T1–T6 med `formell: true`, og alle forsøk står i loggen

**Gitt** hver kjøring
**Når** den vurderes
**Så** vurderer Syvert manuelt **rått KI-svar** mot fasiten etter §8.1 i evalueringsskjemaet, med begrunnelse for hver vurdering, og status etter applikasjonens validering føres i tillegg

**Gitt** vurderingene
**Når** resultattabellen fylles ut
**Så** har den alle kolonnene i NFR-11 per kjøring, med bestått per kjøring, per testkombinasjon og samlet for T1–T5
**Og** T6 rapporteres separat, og brudd på SM-1 eller SM-2 i T6 fremheves

**Gitt** flere kjøringer
**Når** resultatene oppsummeres
**Så** beskrives variasjonen uten gjennomsnitt som skjuler feil, og ingen kjøring velges ut som «beste» (SM-C5)

**Gitt** tallene
**Når** de rapporteres
**Så** rapporteres SM-C1 (forslag uten behov) og SM-C2 (andel dekket) som motmål, samlet API-kostnad for hele prosjektet mot 200 kr (SM-10), og at automatiske tester ikke dokumenterer KI-kvalitet (NFR-9, SM-C3)
**Og** et flytende eller overbevisende søknadsutkast vektlegges aldri foran faktagrunnlaget. SM-1 går foran SM-7 (SM-C4)

**Gitt** at et mål ikke nås
**Når** resultatet rapporteres
**Så** rapporteres det slik det er (§7.2), og krav eller regler endres ikke i etterkant

**Gitt** en ny formell evaluering (for eksempel etter endret prompt eller modell, NFR-12)
**Når** den vurderes
**Så** krever den Syverts godkjenning og en dokumentert begrunnelse i memlog før `plan`-posten skrives, og den kan ikke brukes til å redusere antall kjøringer eller skjule et dårligere resultat (AD-15)
**Og** tidligere evalueringer beholdes i loggen og rapporteres i resultattabellen, og resultater fra ulike evalueringer slås aldri sammen

**Gitt** resultattabellen
**Når** den er ferdig
**Så** står de kjente begrensningene der: én vurderer uten uavhengig dobbeltvurdering, at promptene for ny analyse og nytt utkast ikke er evaluert (U-6), at kildekontrollen sjekker at sitatet finnes, ikke at det er relevant (PF-15), og at testsettet er lite og fiktivt

### Story 4.6: Ekte lagrede svar til demomodus

Som Ingrid,
vil jeg at demomodus viser de faktiske svarene fra evalueringen, valgt etter en fast regel,
slik at demoen ikke er pyntet med utvalgte svar.

**Sporbarhet:** FR-15 (oppfyllelse), FR-14, AD-16, AD-20 (`Demofil`), NFR-12, SM-C5, AR-28
**Avhengigheter:** 4.5, 3.4
**Tester:** enhetstester av utvalgsregelen (første `ok`, ignorerer uformelle forsøk og gamle evalueringer) og av `mangler.json`, samt de nå obligatoriske testene på ekte demofiler

**Acceptance Criteria:**

**Gitt** den aktive formelle evalueringen
**Når** `eval/lag_demofiler.py` kjøres
**Så** skrives `data/lagrede-svar/Tn.json` fra det **første** forsøket med `utfall == "ok"` i tidsrekkefølge, bare blant forsøk med `formell: true` og samme modell, promptversjon, skjemaversjon og innstillinger som i koden
**Og** valget avhenger aldri av evalueringsresultatet

**Gitt** en testkombinasjon uten gyldig og fullstendig forsøk
**Når** skriptet kjøres
**Så** lages ingen fil og ingen nye svar, og testkombinasjonen skrives til `mangler.json` med `evaluering_id` og antall forsøk

**Gitt** de ekte demofilene
**Når** testene kjøres
**Så** er testene fra Story 3.4 obligatoriske og består: hver demofil er identisk med sin loggpost (opphavet er kontrollert mot evalueringsloggen), metadata samsvarer med koden, og alle T1–T6 med demofil går gjennom pipelinen

**Gitt** resultatet
**Når** FR-15 rapporteres
**Så** rapporteres FR-15 som oppfylt bare for testkombinasjoner med en gyldig ekte demofil
**Og** FR-15 rapporteres **ikke** som samlet oppfylt hvis én eller flere av T1–T6 mangler en gyldig ekte demofil. Hver mangel står i resultattabellen og README og skjules ikke av beståtte integritetstester

**Gitt** demofilene
**Når** de er generert
**Så** redigeres de aldri manuelt

## Epic 5: Leveranse sensor kan stole på

Sensor og emneansvarlig kan følge README fra en ny klone, kjøre testene, bruke egen Anthropic-nøkkel og finne alle leveransene. README og prosessdokumentasjonen er oppdatert fortløpende i Epic 1–4 (PF-11). Epic 5 ferdigstiller og verifiserer dem, og alt er pushet innen det interne målet 14. desember.

**Dekker:** NFR-2, NFR-4, NFR-9, NFR-14, NFR-15, NFR-16, NFR-17, NFR-20 · SM-8, SM-9, SM-10 · AR-25, AR-26 · UX-DR31, UX-DR32 · U-5, U-6, U-9 · LF-1–LF-6 · PF-3, PF-5, PF-6, PF-10, PF-11, PF-12, PF-17
**Rekkefølge:** 5.1, 5.2 og 5.3 i vilkårlig rekkefølge → 5.4 → 5.5

### Story 5.1: Ferdigstilt README

Som emneansvarlig og sensor,
vil jeg ha en README som forklarer alt jeg trenger for å installere, kjøre, teste og vurdere appen, med eller uten egen nøkkel,
slik at jeg kan etterprøve leveransen uten å spørre gruppen.

**Sporbarhet:** NFR-15 (alle punkter), NFR-2, NFR-3 (bekreftes: README dokumenterer at API-data ikke brukes til trening som standard), NFR-4, NFR-9, PF-5, PF-12, LF-4, LF-5, U-5, U-6, AR-25, AR-26, FR-15 (mangler), SM-C3
**Avhengigheter:** 4.6
**Tester:** alle kommandoer i README kjøres manuelt og virker

**Acceptance Criteria:**

**Gitt** README
**Når** den kontrolleres mot NFR-15
**Så** dekker den forutsetninger (uv ≥ 0.13.10, Python via uv, oppdatert nettleser på datamaskin), installasjon og oppstart lokalt, testkommandoene (også `uv run pytest -m "not browser"` og `uv run playwright install chromium`), hva demomodus er, hvordan vanlig modus aktiveres, hvor testdata, fasit, lagrede svar, evalueringsskjema og resultattabell ligger, og kjente begrensninger

**Gitt** tabellen over miljøvariabler og API-nøkler
**Når** den leses
**Så** står `ANTHROPIC_API_KEY` der med: hemmelig, valgfri, at den legges i `.env` i prosjektroten (kopi av `.env.example`), hvordan den skaffes (konto og nøkkel i Anthropics konsoll), at vanlig modus bruker `claude-haiku-5-5`, at bare Anthropic støttes, og at appen kjører uten nøkkel i demomodus
**Og** det står at kostnaden for kall med egen nøkkel belastes kontoen som eier nøkkelen (PF-5, LF-5)

**Gitt** personvernavsnittet
**Når** det leses
**Så** er det delt i (a) appens lokale håndtering (ingen permanent lagring, ingen logging av innhold, tilstand bare i nettleserens minne) og (b) KI-leverandørens behandling og eventuelle oppbevaring (hvilke data som sendes, trening, oppbevaring, behandlingssted), med kilder og dato (PF-12, AR-26)
**Og** oppbevaringstiden er avklart, eller oppgitt som den strengeste tolkningen med en merknad om at kildene er motstridende (U-5)
**Og** det står ingen påstand om GDPR-samsvar og ingen absolutte garantier om sikkerhet eller leverandørens datalagring (NFR-4)

**Gitt** avsnittet om testing
**Når** det leses
**Så** skiller det automatiske tester (funksjonalitet) fra evaluering (KI-kvalitet) og sier at beståtte tester ikke dokumenterer KI-kvalitet (NFR-9, SM-C3)

**Gitt** de kjente begrensningene
**Når** de leses
**Så** står disse der:
- promptene for ny analyse og nytt utkast er ikke evaluert (U-6)
- kildekontrollen sjekker at sitatet finnes, ikke at det er relevant (PF-15)
- én vurderer
- FR-15 er ikke oppfylt for hver testkombinasjon i `mangler.json`
- støttede plattformer, og eventuelt at NFR-17 ikke er kontrollert på et annet operativsystem (AR-25)
- løsningen når port 8000 er opptatt
- at appen ikke er publisert (LF-4)

### Story 5.2: Kontroll av kontrast og tilgjengelighet i den ferdige appen

Som Emma,
vil jeg at kjerneflyten kan brukes med tastatur og har lesbar kontrast,
slik at appen kan brukes av flere enn de som bruker mus og har godt syn.

**Sporbarhet:** NFR-20, UX-DR31, UX-DR32, DESIGN.md (kontrastverdier)
**Avhengigheter:** 3.6
**Tester:** manuell kontroll med kontrastverktøy og tastatur, med dokumentert resultat

**Acceptance Criteria:**

**Gitt** den implementerte appen i vanlig modus og demomodus
**Når** kontrasten måles med et kontrastverktøy
**Så** er resultatet for tekst, statusmerker, feltkanter, fokusindikator og demobanner dokumentert mot målene ≥ 4,5:1 for vanlig tekst og ≥ 3:1 for stor tekst og UI-komponenter

**Gitt** et avvik
**Når** det er funnet
**Så** rettes det i CSS-tokenene, eller det legges fram for Syvert

**Gitt** en manuell tastaturgjennomgang av UJ-1 og UJ-2
**Når** den gjennomføres
**Så** kan alt gjøres med Tab, Shift+Tab, mellomrom og Enter, med synlig fokus og fokus som flyttes riktig ved feltfeil, feil fra AI-tjenesten, første analyse og dialog, og resultatet er dokumentert

**Gitt** dokumentasjonen
**Når** den beskriver tilgjengelighet
**Så** påstår den ikke samsvar med WCAG 2.1 AA (NFR-20, NFR-4)

### Story 5.3: Opphavstabell og kildemateriale til refleksjonsrapporten

Som Syvert,
vil jeg ha opphavet til tallene og en oversikt over kildematerialet samlet,
slik at jeg kan skrive refleksjonsrapporten selv, med egne ord, på et etterprøvbart grunnlag.

**Sporbarhet:** U-9, PF-10, LF-3, PRD §7.1, `oppfolging-tilbakemelding-prd.md` («Opphav til tall og terskler»)
**Avhengigheter:** 4.4
**Tester:** ingen automatiske (dokumentasjon)

**Acceptance Criteria:**

**Gitt** tallene innført i arkitekturen og implementeringen (60 s og 70 s, `max_tokens=8000`, 12 kr/USD, tokenanslag, 100 krav / 1 000 tegn og eventuelle justerte grenser)
**Når** opphavstabellen er ferdig
**Så** står hvert tall i memlog eller oppfølgingsfila med hvem som foreslo (KI eller gruppen), hvem som besluttet, dato, kilde og hvordan tallet er kontrollert

**Gitt** kildematerialet til refleksjonsrapporten
**Når** oversikten er ferdig
**Så** finnes en kort liste med stier til memlogger, sesjonslogger, samlet rapport fra Reviewer Gate, evalueringsskjema, resultattabell og beslutninger der KI-forslag ble avvist eller endret

**Gitt** refleksjonsrapporten
**Når** story-en gjennomføres
**Så** skriver ikke KI noe av rapportteksten. Story-en leverer bare oversikten over kildematerialet, og Syvert skriver rapporten selv (PF-10, LF-3)

### Story 5.4: Manuell røyktest med ekte API-nøkkel

Som emneansvarlig,
vil jeg at vanlig modus er prøvd med en ekte nøkkel før innlevering,
slik at appen virker når jeg tester den med min egen nøkkel.

**Sporbarhet:** PF-6, PF-17, LF-5, LF-6, NFR-1, NFR-8, SM-10, FR-1, FR-9, FR-10, FR-11, FR-18, FR-22
**Avhengigheter:** 4.4 (kreditt og budsjettstatus), 3.6
**Tester:** manuell røyktest med dokumentert resultat

**Acceptance Criteria:**

**Gitt** det kumulative budsjettet (NFR-8, AD-15)
**Når** røyktesten planlegges
**Så** kontrolleres gjenværende budsjett mot anslått verste tilfelle for de planlagte kallene **før** kallene gjøres, og røyktesten gjennomføres bare etter Syverts godkjenning

**Gitt** en ekte nøkkel og et fiktivt utviklingseksempel fra `data/utviklingseksempler/` (ikke T1–T6)
**Når** røyktesten gjennomføres i vanlig modus
**Så** gjøres én analyse, én ny analyse og ett nytt søknadsutkast, og det kontrolleres at resultatene vises, at kildehenvisningene er bekreftet, og at utkastet kan redigeres og kopieres

**Gitt** en bevisst ugyldig nøkkel
**Når** en analyse startes
**Så** vises E2 med «Gå til demomodus» og «Lukk»
**Og** det antas ikke at avviste forespørsler er kostnadsfrie. Eventuell kostnad leses fra konsollen og regnes med

**Gitt** røyktesten
**Når** den er ferdig
**Så** er faktisk forbruk lest fra konsollen og tatt med i det kumulative budsjettet (SM-10), og resultat, dato, modell og promptversjon er ført i sesjonsloggen, uten nøkkelverdier

**Gitt** en feil
**Når** den oppdages
**Så** legges den fram for Syvert før innlevering

**Gitt** resultatet
**Når** det rapporteres
**Så** står det at røyktesten ikke er en del av evalueringen og ikke dokumenterer KI-kvalitet

### Story 5.5: Verifisering fra ny klone og endelig leveransekontroll

Som sensor,
vil jeg at leveransen er kontrollert fra en ny klone av den faktiske versjonen på GitHub,
slik at det som blir tagget, faktisk virker og er komplett.

**Sporbarhet:** NFR-17, NFR-14, NFR-16, SM-8, SM-9, AR-25, FR-15, AD-16, LF-1–LF-6, PF-3, PF-10
**Avhengigheter:** 5.1, 5.2, 5.3, 5.4
**Tester:** hele testsuiten fra ny klone, også de obligatoriske testene på ekte demofiler

**Acceptance Criteria:**

**Gitt** at siste push er gjort etter Syverts eksplisitte godkjenning
**Når** leveranseversjonen kontrolleres
**Så** er lokal `HEAD` lik `origin/main`, og klonekontrollen gjøres fra GitHub-repoet på denne versjonen

**Gitt** en ny klone uten `.env` og uten `ANTHROPIC_API_KEY`
**Når** README følges nøyaktig
**Så** virker installasjonen, appen starter i demomodus, og `uv run pytest` består, også de obligatoriske testene på ekte demofiler (AD-16)
**Og** kontrollen gjøres på et annet operativsystem enn utviklerens, eller det står som kjent begrensning (AR-25)

**Gitt** repoet og git-historikken
**Når** det søkes etter nøkkelmønstre, `.env`-filer og ekte persondata
**Så** finnes ingen treff, og `.env.example` inneholder bare variabelnavnet (NFR-16, LF-5)
**Og** søket beskrives som en risikoreduserende kontroll, ikke som bevis på fullstendig fravær, og eventuelle treff vises uten nøkkelverdier i logger og utdata

**Gitt** FR-15
**Når** leveransekontrollen gjøres
**Så** står hver testkombinasjon i `mangler.json` uttrykkelig oppført som at FR-15 ikke er oppfylt, og FR-15 rapporteres bare som samlet oppfylt når alle T1–T6 har gyldige ekte demofiler

**Gitt** sporbarhetsmatrisen i `epics.md`
**Når** leveransekontrollen gjøres
**Så** får hvert FR, NFR og SM faktisk status (oppfylt, ikke oppfylt eller begrensning) med henvisning til test, resultattabell eller README

**Gitt** leveransesjekklisten
**Når** den gjennomgås
**Så** er dette kontrollert:
- kode, README, testdata, fasit, lagrede svar, evalueringsskjema, resultattabell og logger ligger i repoet
- publisering kreves ikke (LF-4)
**Og** refleksjonsrapporten står som en egen WISEflow-leveranse i .md, skrevet av Syvert med egne ord, med utkast ferdig 14.12 (PF-10, LF-3). Den kontrolleres bare for at den finnes, ikke for innhold

**Gitt** at alt er godkjent
**Når** leveransen avsluttes
**Så** committes og pushes det bare etter Syverts eksplisitte godkjenning, med 14.12 som internt mål (PF-3) og frist og tag 15.12 (LF-1, LF-2), og sesjonsloggen er oppdatert

## Sporbarhetsmatrise (planlagt dekning)

*Laget i steg 4 (2026-12-09) ut fra sporbarheten i hver story. Matrisen viser **planlagt** dekning. Den påstår ikke at noe krav er implementert eller oppfylt. Statusen settes til oppfylt, ikke oppfylt eller begrensning først i leveransekontrollen (Story 5.5), med henvisning til test, resultattabell eller README. Storyen som står først, er der kravet hovedsakelig realiseres.*

**FR**

| Krav | Stories | Status |
|---|---|---|
| FR-1 | 1.3, 1.5, 5.4 | Planlagt |
| FR-2 | 1.3, 3.1 | Planlagt |
| FR-3 | 1.3 | Planlagt |
| FR-4 | 1.5, 4.5 | Planlagt |
| FR-5 | 1.5, 3.1, 4.2, 4.5 | Planlagt |
| FR-6 | 1.4, 1.2, 3.4, 4.5 | Planlagt |
| FR-7 | 1.6, 1.4, 1.5, 4.5 | Planlagt |
| FR-8 | 2.1, 4.5 | Planlagt |
| FR-9 | 2.2, 4.5, 5.4 | Planlagt |
| FR-10 | 2.3, 5.4 | Planlagt |
| FR-11 | 2.4, 2.5, 3.6, 5.4 | Planlagt |
| FR-12 | 3.2 | Planlagt |
| FR-13 | 3.2, 3.6 | Planlagt |
| FR-14 | 3.3, 3.1, 4.6 | Planlagt |
| FR-15 | 3.4, 3.5 (teknisk) → 4.6 (oppfyllelse), 5.1, 5.5 | Planlagt. Ikke oppfylt før ekte demofiler finnes for alle T1–T6 |
| FR-16 | 3.2, 3.4, 3.5, 3.6 | Planlagt |
| FR-17 | 3.2, 3.5 | Planlagt |
| FR-18 | 3.6 (midlertidig trinn i 1.7, 2.5), 5.4 | Planlagt |
| FR-19 | 1.7, 2.3, 2.5 | Planlagt |
| FR-20 | 1.8 | Planlagt |
| FR-21 | 1.8 | Planlagt |
| FR-22 | 1.3, 1.7, 2.5, 3.2, 5.4 | Planlagt |

**NFR**

| Krav | Stories | Status |
|---|---|---|
| NFR-1 | 3.1, 4.4, 5.4; felles regler | Planlagt |
| NFR-2 | 5.1 | Planlagt (arkitekturdelen er dokumentert) |
| NFR-3 | 5.1 | Ivaretatt i arkitekturen (B-9). Bekreftes i 5.1 |
| NFR-4 | 5.1, 5.2 | Planlagt |
| NFR-5 | 4.5 | Ivaretatt i arkitekturen (B-9). Bekreftes ved faktisk kostnad i 4.5 |
| NFR-6 | 4.4; felles regler | Planlagt |
| NFR-7 | 1.6, 1.3, 2.4 | Ivaretatt i arkitekturen (AD-6, AD-14). Bekreftes i 1.3, 1.6 og 2.4 |
| NFR-8 | 4.3, 4.4, 5.4 | Planlagt |
| NFR-9 | 4.5, 5.1 | Planlagt |
| NFR-10 | 4.1, 4.2 | Planlagt |
| NFR-11 | 4.1, 4.5 | Planlagt |
| NFR-12 | 4.4, 4.5, 4.6 | Planlagt |
| NFR-13 | 4.3, 4.4, 4.5 | Planlagt |
| NFR-14 | 1.1, 3.2, 5.5 | Planlagt |
| NFR-15 | 5.1 (fortløpende, PF-11) | Planlagt |
| NFR-16 | 1.1, 3.1, 5.5 | Planlagt |
| NFR-17 | 5.5, 3.4, 5.1 | Planlagt |
| NFR-18 | 1.6, 1.8 | Planlagt |
| NFR-19 | 1.3, 1.5 | Planlagt |
| NFR-20 | 1.3, 1.5, 5.2 | Planlagt |
| NFR-21 | 1.3 | Planlagt |
| NFR-22 | 1.6, 1.5, 1.7 | Planlagt |
| NFR-23 | 1.6, 1.1 | Planlagt |

**SM og SM-C**

| Krav | Stories | Status |
|---|---|---|
| SM-1 | 4.5, 4.1, 2.1 | Planlagt (måles i evalueringen) |
| SM-2 | 4.5, 4.3, 4.1, 1.4 | Planlagt (måles i evalueringen) |
| SM-3 | 4.5, 4.1 | Planlagt (måles i evalueringen) |
| SM-4 | 4.5, 4.1 | Planlagt (måles i evalueringen) |
| SM-5 | 4.5, 4.1 | Planlagt (måles i evalueringen) |
| SM-6 | 4.5, 4.1, 4.2, 2.1 | Planlagt (måles i evalueringen) |
| SM-7 | 4.5, 4.1 | Planlagt (måles i evalueringen) |
| SM-8 | 5.5, 2.2; alle stories (felles regler) | Planlagt |
| SM-9 | 5.5 | Planlagt |
| SM-10 | 4.5, 4.3, 5.4 | Planlagt |
| SM-C1 | 4.5, 4.1, 2.1 | Planlagt (rapporteres) |
| SM-C2 | 4.5, 4.1 | Planlagt (rapporteres) |
| SM-C3 | 4.5, 5.1 | Planlagt |
| SM-C4 | 4.5 | Planlagt |
| SM-C5 | 4.5, 4.6, 4.3, 3.4 | Planlagt |

**Arkitektur (AD, AR)**

| Krav | Stories |
|---|---|
| AD-1 | 1.1 |
| AD-2 | 1.8, 1.3 |
| AD-3 | 1.6, 1.1, 1.2, 2.4 |
| AD-4 | 1.2, 1.4, 2.4, 3.4, 4.3 |
| AD-5 | 3.2, 3.4, 3.6, 1.1, 1.2 |
| AD-6 | 1.2, 1.7, 2.3, 2.4, 2.5 |
| AD-7 | 1.2, 1.6, 2.1, 2.4, 4.4 |
| AD-8 | 1.4, 2.4, 3.4, 4.3 |
| AD-9 | 1.6, 4.3 |
| AD-10 | 1.6, 1.7, 2.4, 4.3 |
| AD-11 | 1.6, 1.7, 2.5, 4.3 |
| AD-12 | 1.8 |
| AD-13 | 1.8, 1.1 |
| AD-14 | 1.3, 2.4, 2.5, 3.1, 4.4 |
| AD-15 | 4.3, 4.4, 4.5, 2.4, 5.4 |
| AD-16 | 3.4, 4.6, 3.1, 5.5 |
| AD-17 | 3.1, 3.3, 3.4, 4.1, 4.2, 1.1 |
| AD-18 | 1.2, 1.5, 1.8, 2.2, 2.3, 2.5, 3.5, 3.6 |
| AD-19 | 1.1, 1.2, 1.8, 3.4, 4.3; felles regler |
| AD-20 | 1.1, 1.2, 2.1, 2.4, 3.3, 3.4, 4.6 |
| AR-21, AR-23, AR-24 | 1.1 |
| AR-22 | 1.6, 1.1, 4.4 |
| AR-25 | 5.1, 5.5 |
| AR-26 | 5.1 |
| AR-27 | 4.3, 4.4 |
| AR-28 | 4.6 (avhengigheten mellom Epic 3 og 4) |

**UX-DR**

| Krav | Stories |
|---|---|
| UX-DR1, 3, 4, 5, 6, 8, 29, 35 | 1.3 |
| UX-DR2 | 1.3, 1.5 |
| UX-DR7 | 1.3, 2.3 |
| UX-DR9, 10, 11, 12 | 1.5 |
| UX-DR13 | 1.4 |
| UX-DR14 | 2.1 |
| UX-DR15, 17 | 2.2 |
| UX-DR16 | 2.3, 3.5 |
| UX-DR18 | 2.5 |
| UX-DR19 | 2.5, 3.5 |
| UX-DR20 | 1.7, 2.5 |
| UX-DR21 | 3.6 |
| UX-DR22, 24 | 3.2 |
| UX-DR23 | 3.3 |
| UX-DR25, 26, 27 | 3.5 |
| UX-DR28 | 1.5, 1.7, 2.2, 2.5 |
| UX-DR30 | 1.5, 2.3 |
| UX-DR31 | 1.3, 1.5, 5.2 |
| UX-DR32 | 5.2 |
| UX-DR33 | 1.3, 1.5 |
| UX-DR34 | 1.8 |

**Utsatte oppgaver (U), leveranseføringer (LF) og prosjektføringer (PF)**

| Krav | Stories / sted |
|---|---|
| U-1 | 1.1 |
| U-2 | 1.2 |
| U-3 | Dokumentnivå: tabellen «Prioritering ved tidsnød» i dette dokumentet |
| U-4 | 4.1 |
| U-5 | 5.1 |
| U-6 | 2.4, 4.5, 5.1 |
| U-7 | 4.4, 2.4 |
| U-8 | 3.1, 4.4 |
| U-9 | 5.3 |
| U-10 | 3.1 |
| LF-1, LF-2 | 5.5 |
| LF-3 | 5.3, 5.5 |
| LF-4 | 5.1, 5.5 |
| LF-5 | 5.1, 5.4, 5.5 |
| LF-6 | 5.4, 5.5; tverrgående |
| PF-1, PF-2, PF-13 | Tverrgående (ambisjon, arbeidsform, tidsplan). Ingen egen story |
| PF-3 | 5.5 |
| PF-4 | 4.4, 1.2 |
| PF-5 | 1.6, 5.1 |
| PF-6 | 5.4 |
| PF-7 | 4.4, 1.6 |
| PF-8 | 1.6, 1.7 |
| PF-9 | 1.1 |
| PF-10 | 5.3, 5.5 |
| PF-11 | Felles regler (fortløpende dokumentasjon i alle stories) |
| PF-12 | 1.3, 1.8, 5.1 |
| PF-14 | 2.3, 2.5 (og 1.7) |
| PF-15 | 2.1, 2.4, 4.5, 5.1 |
| PF-16 | 3.1, 4.2 |
| PF-17 | 4.4, 4.2, 5.4 |
