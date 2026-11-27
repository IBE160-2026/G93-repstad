# Review: avstemming av ARCHITECTURE-SPINE mot PRD

| | |
|---|---|
| **Vurdert** | `ARCHITECTURE-SPINE.md` (draft, 2026-11-27) og `.memlog.md` i samme mappe |
| **Avstemt mot** | `prd.md` (final, oppdatert 2026-11-27), `tilbakemelding-prd.md`, `oppfolging-tilbakemelding-prd.md` |
| **Dato** | 2026-11-27 |
| **Type** | Uavhengig gjennomgang. Ingen filer er endret. |

## Samlet vurdering

Spinen dekker PRD-en godt. Kjøremodellen (§5.4), modusreglene (FR-12–FR-18), kildekontrollen (FR-6), personvern i appen (FR-20–FR-22), nøkkelhåndteringen (NFR-18) og skillet mellom råsvar og validert resultat (NFR-9, NFR-11) er fastsatt tydelig og kan testes. Ingen funn er kritiske. Hullene ligger der PRD-en er «stille»: §8.1-reglene for forsøk og budsjettstopp, kostnadssporing utenfor evalueringen (SM-10), hvordan lagrede svar velges ut etter ny evaluering (NFR-12), og tilfeller der en testkombinasjon ikke har noe gyldig svar. Det finnes også én intern motstrid (AD-11 mot AD-6) og noen hull i feiltypene. Under står bare funn. Det som er riktig dekket, er ikke nevnt.

| Alvorlighet | Antall |
|---|---|
| Kritisk | 0 |
| Høy | 2 |
| Medium | 7 |
| Lav | 8 |

---

## (a) Krav som ikke er landet, eller er landet ufullstendig

### A1. Kostnader fra utviklingen spores ikke. «Gjenværende budsjett» i AD-15 har ingen kilde. — **Høy**

- **PRD:** NFR-8 («200 kr for gruppens API-kostnader til utvikling (manuell prøving i vanlig modus) og evaluering, alle forsøk medregnet»), SM-10 («Samlede API-kostnader, alle forsøk medregnet, rapporteres»), §8.1 Budsjett («Forventet kostnad kontrolleres før hvert nytt API-forsøk»).
- **Spine:** AD-15 registrerer forsøk og kostnad bare i `eval/`. AD-12 sier at appens logger *bare* inneholder «feiltype, rute, statuskode og request-id». Tokenbruk og kostnad fra manuell prøving i vanlig modus registreres derfor ingen steder. AD-15 beregner verste tilfelle «mot gjenværende budsjett», men sier ikke hvor tallet kommer fra. Det må trekke fra utviklingskostnadene, som ingen komponent måler.
- **Konsekvens:** SM-10 kan ikke rapporteres fra repoet, og budsjettkontrollen i evalueringen bygger på et tall uten kilde.
- **Forslag:** Bestem kilden. Et alternativ er å lese faktisk forbruk i leverandørens konsoll før evalueringen starter og føre det i en egen startpost i `forsok.jsonl`. Et annet er å la appen logge tokenbruk per kall, som ikke er brukerinnhold, og utvide AD-12 eksplisitt med dette. Fastsett også valuta og vekslingskurs, siden budsjettet er i kroner og prisene i USD (se A2).

### A2. AD-15 mangler §8.1-reglene for nye forsøk, budsjettstopp og reserveplan. — **Høy**

- **PRD §8.1, «Tekniske feil og ugyldige svar»:** Bare tidsavbrudd, nettverksfeil og kvote- eller kostnadsfeil gir nye forsøk. Et svar som ikke kan tolkes eller er ufullstendig, gir *ingen* nye forsøk og teller som en kjøring som ikke er bestått.
- **Spine AD-15:** sier bare «høyst tre per kjøring». Spinen sier ikke hvilke feiltyper (AD-10) som gir nytt forsøk. `ufullstendig_svar`, som også omfatter `refusal` og `max_tokens` (AD-4 trinn 1), skal aldri gi nytt forsøk. Det står ikke i spinen, så et evalueringsskript kan lett prøve på nytt og gjøre resultatet bedre enn det er. Det bryter SM-C5.
- **PRD §8.1, «Budsjett under evalueringen»:** Når budsjettet ikke tillater flere forsøk, stoppes evalueringen, og resterende kjøringer registreres som *ikke gjennomført*. AD-15 sjekker kostnaden før hvert forsøk, men sier ikke hva som skjer når sjekken slår ut, eller at resterende kjøringer skal registreres som ikke gjennomført.
- **PRD §8.1 og NFR-13, reserveplanen:** Antall planlagte kjøringer (3 eller 1) skal besluttes og loggføres *før* første evalueringskjøring og kan ikke reduseres etterpå. AD-15 har ingen regel om at planen skrives i loggen før start, og ingenting hindrer en endring etterpå.
- **Forslag:** Legg til en tabell over feiltyper og forsøk i AD-15 (`tidsavbrudd`, `nettverksfeil` og `kvote` gir nytt forsøk; `ufullstendig_svar` gir ikke bestått uten nytt forsøk; `ugyldig_nokkel` stopper evalueringen). Legg også til tre regler: en planpost i loggen før første forsøk, stopp ved oppbrukt budsjett, og at resterende kjøringer registreres som `ikke_gjennomfort`.

### A3. Utvelgelsen av lagrede svar filtrerer ikke på versjon eller formell evaluering. — **Medium**

- **PRD:** NFR-12 (de lagrede svarene oppdateres slik at de samsvarer med dokumentert modell og promptversjon) og ordlisten «Lagret svar» (det første gyldige og fullstendige svaret *fra evalueringen*).
- **Spine:** AD-15 sier at `forsok.jsonl` bare får nye linjer og aldri redigeres. Ved ny evaluering (NFR-12) vil loggen derfor inneholde forsøk fra flere kombinasjoner av modell, promptversjon og skjemaversjon. Den kan også inneholde prøvekjøringer fra før den formelle evalueringen. AD-16 velger «det første gyldige og fullstendige forsøket i tidsrekkefølge» uten å filtrere på kombinasjon eller formell evaluering. Da velges et gammelt svar.
- Spinen har heller ingen kontroll av at demofilenes `promptversjon`, `skjemaversjon` og modell stemmer med det som står i `app/ki/prompts.py`. Etter en promptendring uten ny evaluering vil demomodus fortsatt vise svar for den gamle promptversjonen, og ingen test oppdager det.
- **Forslag:** Gi hver formelle evaluering en id i loggen, og la AD-16 velge innenfor siste formelle evaluering for kombinasjonen i `prompts.py`. Legg til en automatisk test av at metadataene i demofilene samsvarer med `prompts.py`.

### A4. Ingen regel for en testkombinasjon uten gyldig svar. — **Medium**

- **PRD:** §7.1 krever lagrede svar for T1–T6. FR-15 krever en test som viser at hver av T1–T6 har et lagret svar. Samtidig tillater §8.1 at T6, eller hvilken som helst kombinasjon, blir *ikke gjennomført* ved budsjettstopp, og at alle kjøringer av en kombinasjon er ufullstendige.
- **Spine:** AD-16 forutsetter at det finnes et gyldig forsøk for hver T. Spinen sier ikke hva `lag_demofiler.py` og demomodus gjør når det ikke finnes noe gyldig svar. Det er heller ikke sagt om svaret da hentes fra en ny kjøring utenfor evalueringen, noe som ville bryte definisjonen av lagret svar.
- **Forslag:** Fastsett oppførselen. Ett alternativ er at kombinasjonen vises i listen som «ikke tilgjengelig, se resultattabellen» uten resultat, og at testen i FR-15 skal feile synlig. Løft PRD-konflikten til Syvert.

### A5. To av tre promptvarianter evalueres aldri. — **Medium**

- **PRD:** SM-1 gjelder *alle* søknadsutkast og CV-forbedringsforslag. NFR-12 sier at evalueringen gjelder «én kombinasjon av promptversjon og modell».
- **Spine:** AD-6 og AD-7 innfører tre skjemaer og to portoperasjoner (`analyser` med og uten utkast, og `lag_soknadsutkast`). §8.1-evalueringen, og dermed de lagrede svarene, dekker i praksis bare `AnalysesvarMedUtkast`. Prompten for nytt søknadsutkast (FR-11) og varianten for ny analyse (FR-10) blir aldri vurdert mot SM-1, SM-6 eller SM-7. Spinen sier ikke at dette er en avgrensning.
- **Forslag:** Skriv i AD-15 hvilken variant evalueringen dekker, og før de ikke-evaluerte variantene opp som kjent begrensning i README og resultattabellen. Alternativt kan variantene dele promptteksten, slik at bare skjemaet er forskjellig.

### A6. Feiltypene mangler vanlige feil fra leverandøren og interne feil. — **Medium**

- **PRD:** FR-19 (andre feil fra KI-tjenesten) og §8.1 (tekniske feil gir nye forsøk).
- **Spine AD-10:** Listen er lukket, og «alle feil» skal bruke den. Spinen sier ikke hva HTTP 500 eller 529 (overbelastet) fra leverandøren, 400 (for eksempel et skjema leverandøren avviser), 403 eller en uventet intern feil (programfeil) skal bli. Uten en slik regel lager koden og evalueringsskriptet hver sin tolkning. Det påvirker også hvilke feil som gir nytt forsøk i A2.
- **Forslag:** Legg til en tabell fra HTTP-status eller unntak til feiltype, med en oppsamlingskategori for alt annet (for eksempel «tjenestefeil» eller «ukjent feil») og tilhørende tekst i `tekster.js`.

### A7. Formatet for fasit og evaluering er ikke fastsatt. — **Medium**

- **PRD:** NFR-10 (fasiten angir annonsekravene med kravtype og status, og hvert forbedringsbehov som annonsekrav pluss CV-passasje), NFR-11 (feltene i resultattabellen per kjøring) og §8.1 (hver vurdering føres i evalueringsskjemaet).
- **Spine:** AD-15 og AD-17 fastsetter forsøksloggen og hvor fasiten ligger, men ikke formatet på fasiten, evalueringsskjemaet eller resultattabellen. Spinen sier heller ikke hvilke tall i NFR-11 som beregnes maskinelt fra loggen og pipelinen, og hvilke som vurderes manuelt. Maskinelle tall er SM-2, antall som ble fanget opp, status etter validering, antall forsøk og kostnad. Manuelle vurderinger er koblingen av fasitkrav, SM-1, SM-3–SM-7 og antall ekstra og dupliserte krav. E6 er den største epicen (jf. tilbakemelding 4.4), men får minst arkitektur.
- **Forslag:** En kort regel i AD-15: fasiten lagres som JSON per T med faste nøkler, skriptet skriver de maskinelle feltene, og evalueringsskjemaet har én rad per kjøring med kolonner for de manuelle vurderingene.

### A8. Hva som vises som kildehenvisning, er ikke fastsatt. — **Lav**

- **PRD FR-6:** «Kildehenvisningen vises slik den står i CV-teksten, uten omskriving eller oversettelse.»
- **Spine AD-8:** Kildehenvisningen godtas når den treffer etter normalisering. Spinen sier ikke om grensesnittet viser KI-ens tekst (som kan avvike i mellomrom og Unicode-form) eller det tilsvarende utdraget av CV-teksten.
- **Forslag:** Bestem det ene, helst KI-ens tekst uendret, eller utdraget fra CV-teksten hvis det er enkelt å finne.

### A9. NFR-2 mangler henvisninger, og oversikten over oppbevaring er ufullstendig. — **Lav**

- **PRD NFR-2:** Personverntabellen skal ha «henvisning til leverandørens egne vilkår».
- **Spine:** Tabellen «Personvern hos KI-leverandøren» har ingen lenker eller dokumentnavn. De står bare i `.memlog.md` (privacy.claude.com artikkel 7996866, platform.claude.com api-and-data-retention, Commercial Terms). Raden om oppbevaring utelater at klassifiseringsscore kan lagres i inntil 7 år, som står i memlog.
- **Forslag:** Legg kildene og datoene inn i tabellen.

### A10. Feilformatet har bare plass til ett felt. — **Lav**

- **PRD FR-2 og FR-3:** Meldingen oppgir *hvilket* felt som er for kort eller for langt.
- **Spine AD-10:** `felt` er én verdi. Er begge feltene ugyldige, rapporteres bare det ene. Brukeren retter det, prøver igjen og får en ny feil.
- **Forslag:** Gjør `feil` til en liste, eller bestem eksplisitt at CV-feltet rapporteres først.

### A11. Maksgrensen på 15 000 tegn er ikke vurdert mot modell og kostnad. — **Lav**

- **PRD:** FR-3 Notes og §9 spm. 6 sier at grensen skal vurderes i arkitekturen opp mot modell og kostnad.
- **Spine:** «Åpne spørsmål» nevner bare minimumsgrensene. Det står ingen vurdering av 2 × 15 000 tegn mot kontekstvinduet, prisgrensen på 100 000 tokens og kostnaden, selv om tallene i stacken gjør vurderingen enkel. Det samme gjelder kostnadsoverslaget per analyse og for en full evaluering i NFR-8. Forutsetningene står i spinen, men selve overslaget i kroner gjør det ikke.
- **Forslag:** Legg til to linjer under «Foreløpige antakelser» med overslag i kroner og en konklusjon om 15 000-grensen.

### A12. Oppførselen ved feil SHA-256-kontroll er ikke fastsatt. — **Lav**

- **PRD:** FR-12 (appen starter uten feil uten nøkkel) og FR-15.
- **Spine AD-16:** `app/demo` kontrollerer hashene, men spinen sier ikke hva som skjer ved avvik. Det er ikke sagt om appen stopper, om kombinasjonen markeres som utilgjengelig, eller hvilken feiltype som brukes. AD-10 har ingen feiltype for dette.

---

## (b) Spine-regler som motsier eller svekker PRD-en

### B1. «Prøv igjen» i AD-11 motsier AD-6 og FR-11. — **Medium**

- **Spine AD-11:** «Prøv igjen» er alltid brukerens handling og «sender det som står i feltene nå».
- **Spine AD-6 og PRD FR-11:** Et nytt søknadsutkast bygger på `analysert_input`, aldri på nåværende feltinnhold.
- Når generering av nytt søknadsutkast feiler (FR-11, FR-19), vil «prøv igjen» etter AD-11 sende innholdet som står i feltene nå. Det bryter AD-6 og gir et søknadsutkast som bygger på tekst som ikke er analysert.
- **Forslag:** Avgrens AD-11. «Prøv igjen» gjentar den handlingen som feilet, med samme input-regel som handlingen har (analyse: feltene nå; nytt utkast: `analysert_input`).

### B2. Det felles mellomromssettet godtar flere tegn enn FR-6 tillater. — **Lav**

- **PRD FR-6:** Bare forskjeller i mellomrom og linjeskift (også tabulator og hardt mellomrom) og kanonisk ekvivalente tegn godtas. «Alle andre tekstlige forskjeller … gir ikke ordrett treff.»
- **Spine AD-8 og AD-14:** Kildekontrollen bruker samme tegnsett som trimmingen. Settet inneholder U+FEFF (BOM, et usynlig tegn uten bredde) og VT/FF. At usynlige tegn uten bredde gjøres om til mellomrom, er strengt tatt mer enn PRD-en tillater. Det gir liten praktisk risiko, men er et avvik fra en definisjon som PRD-en sier er låst for både appen og evalueringen (SM-2).
- **Forslag:** Enten la kildekontrollen bruke et snevrere sett, eller før presiseringen inn i FR-6, slik som med NFC.

---

## (c) Spine-innhold som utvider PRD-scope uten grunnlag

### C1. `cv_grunnlag` som obligatorisk felt gjør det lettere for svar å feile strukturelt. — **Lav**

- **Spine AD-7:** `cv_grunnlag` er påkrevd og må inneholde minst ett tegn som ikke er mellomrom. Ellers blir hele svaret `ufullstendig_svar`.
- **PRD:** Feltet finnes ikke i FR-8. SM-6 (b) vurderes manuelt. Feltet er godkjent i memlog og har delvis grunnlag i SM-6 (b). Likevel betyr det at et svar som ellers er riktig, kan bli registrert som ikke bestått uten nytt forsøk (§8.1), bare fordi et felt PRD-en ikke krever, er tomt. Constrained decoding gjør risikoen liten, men den bør nevnes som en bevisst avveining i AD-7.

### C2. Sikkerhetsmellomvare og testene for den gir ekstra arbeid uten krav i PRD. — **Lav**

- **Spine AD-13 og AD-19:** `TrustedHostMiddleware`, krav om Content-Type, CSP og egne sikkerhetstester. Tiltakene har grunnlag i NFR-18 og er godt begrunnet i memlog (DNS-rebinding og forespørsler fra andre nettsider), men PRD-en krever ikke tiltakene. Se D1 om arbeidsmengde.

### C3. Informasjonslinje om endret tekst. — **Lav**

- **Spine AD-6:** Informasjonslinjen om endret tekst er ny funksjonalitet utover PRD-en (FR-10 og FR-11 nevner den ikke). Syvert har godkjent den, og den er ført i EXPERIENCE.md, men den mangler FR-dekning. Ingen test er knyttet til den i PRD-en. Den bør enten få en linje i FR-11 eller merkes som en UX-presisering uten krav.

---

## (d) Punkter fra faglærerens tilbakemelding som angår arkitekturen og ikke er fulgt opp

### D1. Arbeidsmengden og kuttelisten er ikke koblet til arkitekturen (tilbakemelding 4.4, refleksjonsspørsmål 2). — **Medium**

- **Tilbakemelding 4.4:** Evaluering, fasit, lagrede svar og versjonering er mer arbeid enn selve kjerneappen. **PRD §7.6** har en kutteliste og en liste over det som er beskyttet.
- **Spine:** Spinen legger til mye infrastruktur som én person skal bygge og vedlikeholde: Playwright-tester, felles testvektorer for Python og JavaScript, SHA-256-kjede fra logg til demofil, sikkerhetsmellomvare med tester, og en full forsøkslogg med budsjettberegning. Spinen sier ikke hvilke av disse arkitekturtiltakene som er beskyttet etter §7.6 (kildekontroll, demomodus, automatiske tester), og hvilke som kan forenkles hvis tiden blir knapp. Eksempler på det siste er antall nettlesertester, sikkerhetstester og automatisert sammenligning av hasher. «Deferred» dekker bare det som allerede er utsatt.
- **Forslag:** Legg til en kort tabell over hva som er beskyttet og hva som kan forenkles i arkitekturen, med kriteriet fra §7.6 (kuttet skal ikke svekke tesen om sporbarhet).

### D2. Opphavet til nye tall er ikke ført (refleksjonsspørsmål 1). — **Lav**

- **Tilbakemelding §7.1:** Hvilke tall kom fra KI, og hvilke har gruppen selv begrunnet? Oppfølgingen svarte med en opphavstabell for PRD-tallene.
- **Spine:** Spinen innfører nye tall: frontendfrist 70 s, `max_tokens=8000`, 4 000 og 2 500 tokens per kall, cirka 150 kall og 3–4 tegn per token. Memlog skiller delvis mellom «by coach» og «by user», men det finnes ingen samlet oversikt over hvem som foreslo hvert tall, og hvordan tallet kontrolleres, slik det ble gjort for PRD-tallene. Refleksjonsrapporten (30 %) vil trenge det.
- **Forslag:** Legg til en kort opphavstabell for arkitekturtallene i memlog eller i en egen oppfølgingsfil.

---

## Utenfor avstemmingen, men verdt å merke

- Spinens `sources` nevner ikke `oppfolging-tilbakemelding-prd.md`, selv om regelen om bestått og budsjett hentes fra den revisjonen.
- PRD-en har en indre spenning mellom FR-1 («Analysen kan bare startes når begge feltene har tekst») og FR-2 («Tomt felt behandles som for kort input»). Spinen arver den uten å avgjøre hvilken melding et tomt felt skal gi.
