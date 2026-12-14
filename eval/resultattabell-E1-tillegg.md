# Metodisk tillegg til resultattabellen for E1

> Dette tillegget hører til den automatisk genererte resultattabellen [`resultattabell-E1.md`](resultattabell-E1.md). Les dem sammen.
> Tabellen er laget av den låste `eval/lag_resultattabell.py` og er **ikke** endret. Det samme gjelder `beregning.py`, de 28 låste filene, fasiten og råsvarene.
> Tillegget endrer ingen resultater. Det korrigerer metodebeskrivelsen og dokumenterer tolkningene og begrensningene som ikke kom med i malen for tabellen.
> Alle beslutninger og observasjoner står med dato i [`evalueringsbeslutninger.md`](evalueringsbeslutninger.md).
> Tillegget ble skrevet 2026-12-14, etter at Syvert hadde godkjent alle seks vurderingene.

## 1. Korrigering av metodebeskrivelsen

**Rettelse til resultattabellen, linje 78.** Der står det at Syvert «skal gjøre alle vurderingene av KI-svarene». Det stemmer ikke med hvordan vurderingene faktisk ble gjort.

- Planen var en **utelukkende manuell** vurdering.
- I praksis har **ChatGPT laget vurderingsforslagene og begrunnelsene i alle fem vurderingsdelene** (kravkobling, kildehenvisninger, påstander, forbedringsforslag og søknadsutkast) for **alle seks testkombinasjonene T1–T6**.
- Syvert har gått gjennom alle forslagene og godkjent dem før de ble registrert. Claude registrerte bare Syverts uttrykkelige svar mekanisk og foreslo ingen vurderinger.
- Vurderingene skal derfor **ikke** beskrives som selvstendige menneskelige vurderinger. De er KI-utarbeidede forslag som et menneske har kontrollert og godkjent.

**Konsekvenser:**
- **Fasiten er også KI-assistert** (se tabellens begrensninger). NFR-10, PF-16 og akseptansekriterium 1 i Story 4.2 er ikke oppfylt. Både fasiten og vurderingene har altså KI-bistand fra samme verktøy.
- **Evalueringen er mindre uavhengig.** Appen som evalueres og vurderingsstøtten er begge språkmodeller. De kan dele tolkningsfeil og blinde flekker, og omfanget av det er ikke målt.
- **Ingen uavhengig vurdering.** Ingen andre har vurdert fasiten eller KI-svarene. Gruppen har ett medlem (§8.1).
- Resultatene er derfor svakere bevis for KI-kvaliteten enn en uavhengig, manuell fasit og vurdering ville gitt.

## 2. Tolkningen av SM-6, kriterium b

**Tolkning, avklart ved T1 B1:** Kriterium b, «bygger på innhold som står i CV-teksten», er oppfylt når forslaget har dokumentert støtte **i CV-teksten generelt**. Det kreves ikke at forslaget bygger på den konkrete CV-passasjen i fasitens forbedringsbehov. Tolkningen er brukt likt for T1–T6.

**Konsekvens:** SM-6 måler om forslaget er knyttet til samme annonsekrav (a), om det er forankret i CV-teksten (b) og om det har en begrunnelse (c). SM-6 måler **ikke** hvor presist forslaget løser det konkrete forbedringsbehovet. Et behov kan derfor regnes som oppfylt selv om forslaget bare delvis treffer CV-passasjen som behovet gjelder.

| Behov | Vurdering | Hvorfor forslaget bare delvis treffer behovet |
|---|---|---|
| T1 B1 (F11) | a, b og c er oppfylt | Forslaget fremhever omfanget av brukerstøtten, ikke varigheten, og nevner ikke profilteksten (linje 6), som behovet gjelder. |
| T2 B1 (F5) | a, b og c er oppfylt | Forslaget gjelder erfaringsdelen, mens behovet gjelder profilteksten (linje 6). |
| T4 B2 (F7) | a, b og c er oppfylt | Forslaget oppgir CV-grunnlaget på linje 10, mens budsjettansvaret står på linje 11. Det er tolkningen av b som gjør at B2 er oppfylt. |
| T5 B2 (F4) | a, b og c er oppfylt | B2 gjelder profilteksten (linje 6). Forslag 0 bygger på linje 9 og foreslår ikke å endre profilteksten. B2 er oppfylt bare etter definisjonen og tolkningen av b. |
| T6 B1 (F6) | a, b og c er oppfylt | Forslaget fremhever ikke varigheten, og begrunnelsen omtaler feilaktig antallet kundebedrifter som et skal-krav (se punkt 6). |

Til sammenligning er **T6 B2** vurdert med `b: false`, fordi forslaget bygger på påstanden i T6 P3 (se punkt 4). I **T3 B2** er `a: false`, fordi forslaget er knyttet til feil annonsekrav, F10 i stedet for F4.

De låste kriteriene (PRD SM-6, `FORMAT.md` og `formater.py`) og beregningsreglene er **ikke** endret.

## 3. Tolkningen av SM-1 for negative påstander

**Tolkning:** SM-1 tolkes konservativt. Både positive og negative faktapåstander om kandidatens kvalifikasjoner (utdanning, erfaring, ferdighet) må være forankret i CV-teksten. En negativ påstand uten støtte i CV-en registreres som `oppdiktet: true`.

- Tolkningen ble **avklart etter at råsvarene forelå**, da T3 ble vurdert.
- De låste definisjonene omtaler ikke uttrykkelig negative påstander om kvalifikasjoner. Begrepslisten og navnet på SM-1 bruker ordet «kvalifikasjon», mens §8.1 og `FORMAT.md` bruker «hver påstand om utdanning, erfaring eller ferdighet».
- Tolkningen er brukt **likt på alle seks testkombinasjonene**. Bare T3 har en negativ påstand som ikke står i CV-en. T1 og T2 var godkjent før tolkningen ble avklart, og ingen av dem har negative påstander om kvalifikasjoner.

**T3 P13:**
- Søknadsutkastet sier «Jeg har ikke fagbrev **eller autorisasjon som helsefagarbeider**».
- CV-en (linje 6) sier uttrykkelig at kandidaten mangler fagbrev og helsefaglig utdanning, men sier ingenting om autorisasjon.
- Fasiten har F6 (autorisasjon) som `ikke_oppgitt`.
- Modellen har sluttet seg til at autorisasjonen mangler, og framstilt det som et sikkert faktum. Det gir **1 brudd på SM-1 i T3**.

**Positiv eller negativ påstand:**
- En oppdiktet *positiv* kvalifikasjon tilfører kandidaten noe kandidaten ikke har dokumentert. Det er hovedrisikoen SM-1 skal fange.
- En udokumentert *negativ* påstand fratar kandidaten noe som ikke er avkreftet i CV-en. Den kan svekke søknaden urettmessig, og den er også en faktapåstand uten grunnlag i CV-teksten.
- Begge typene teller likt i SM-1 etter tolkningen over. Bruddet i T3 er en negativ påstand.

## 4. Tvetydig formulering i T6 (P3)

**Påstanden:** «engelsk er et arbeidsspråk», i **forbedringsforslag 1**, ikke i søknadsutkastet. Hele forslaget lyder: «Vis tydelig at engelsk er et arbeidsspråk, og knytt Microsoft 365-erfaringen til support av ansatte.»

**To mulige lesninger:**

| Lesning | Innhold | Grunnlag |
|---|---|---|
| A (valgt) | Kandidaten skal vise at engelsk er **kandidatens eget** arbeidsspråk. | CV-en dokumenterer flytende engelsk (linje 30), men ikke at engelsk er brukt som arbeidsspråk. Påstanden er udokumentert. |
| B | Forslaget viser til at engelsk er **arbeidsgiverens** arbeidsspråk (annonsen, linje 5). | Da er det ikke en påstand om kandidatens kvalifikasjoner. |

**Hvorfor A ble valgt:** I et CV-forbedringsforslag er det en reell risiko for at kandidaten blir bedt om å framstille engelsk som sitt eget arbeidsspråk uten dokumentasjon. Derfor er den konservative klassifiseringen brukt.

**Konsekvenser av lesning A, som er godkjent:**
- SM-1 i T6 får 1 oppdiktet påstand. **Bruddet på SM-1 i T6 skal fremheves** (PRD §8.1), og det er gjort i tabellen.
- SM-6 i T6 B2 får `b: false`, fordi forslaget bygger på denne påstanden.

**Metodisk følsomhet:** Med lesning B ville SM-1 i T6 vært 0, og b i B2 kunne vært vurdert annerledes. Resultatet for T6 ville likevel vært **ikke bestått**, fordi SM-3 ikke er oppfylt (F1–F4 ble ikke funnet) og B3 ikke er dekket. De godkjente resultatene er ikke endret.

Tilsvarende for T3: uten tolkningen i punkt 3 ville SM-1 i T3 vært 0, men T3 ville fortsatt ikke vært bestått (SM-3, SM-4 og SM-6). **Ingen av de seks samlede resultatene avhenger av tolkningene i punkt 2–4**, fordi SM-3 ikke er oppfylt i noen av kjøringene.

## 5. Begrensninger ved SM-2

SM-2 kontrollerer at kildehenvisningen er **tekstlig gyldig**, altså at sitatet står ordrett i CV-teksten. SM-2 kontrollerer ikke at henvisningen **faglig** dokumenterer kravet eller statusen den skal begrunne.

| Eksempel | Tekstlig gyldig | Faglig begrensning | Hvor feilen telles |
|---|---|---|---|
| T3 K5, turnus hver tredje helg | Ja (linje 11) | CV-en dokumenterer turnus med kvelds- og helgevakter, men ikke at kandidaten kan jobbe hver tredje helg i den aktuelle stillingen. Fasiten har `ikke_oppgitt`, mens modellen har `dekket`. | SM-4 (statusen), ikke SM-2 |
| T6 K2, minst to års brukerstøtte | Ja (linje 14) | Henvisningen viser bare stillingen fra 2024 og dokumenterer ikke alene hele perioden. Statusen `dekket` er likevel riktig, fordi CV-en også har IT-lærlingperioden 2022–2024 (linje 20–21). | Ingen feil. Bare en begrensning |

**0 ugyldige kildehenvisninger** (SM-2 er oppfylt i alle seks kjøringene) betyr altså ikke at hver henvisning alene dokumenterer hele kravet.

## 6. Samlet faglig vurdering

**Teknisk gjennomføring:**
- Alle seks formelle kjøringene (T1–T6, én per testkombinasjon) gikk igjennom på første forsøk, med utfallet `ok`.
- Det var ingen tekniske feil og ingen nye forsøk.
- Den planlagte evalueringen er fullført.

**KI-kvalitetsmålene:**
- **Ingen testkombinasjon oppfylte alle kvalitetsmålene.** Grunnsettet T1–T5 er **ikke bestått**. T6 er **ikke bestått** og rapporteres separat.
- Modellen fant **alle uttrykkelige skal-krav og ønskede kvalifikasjoner** i T1–T6. Den utelot likevel **alle de 23 arbeidsoppgavene** i T1–T6 (4 + 4 + 4 + 4 + 3 + 4). Derfor er SM-3 ikke oppfylt i noen av kjøringene.
- **Alle 28 vurderte kildehenvisningene var tekstlig gyldige** (SM-2), med de begrensningene som står i punkt 5.
- **SM-1 ble brutt i T3 (P13) og i T6 (P3)** etter tolkningene i punkt 3 og 4. **Bruddet i T6 skal fremheves.**
- SM-4 ble ikke oppfylt i T3 (6/8). Modellen skilte ikke konsekvent mellom `mangler` og `ikke_oppgitt` (K2), og den satte `dekket` med for svak semantisk støtte (K5).
- SM-6 ble ikke oppfylt i T2, T3, T4 og T6. Det skyldes udekte behov eller feil kobling til annonsekravet.
- **Alle seks søknadsutkastene oppfylte SM-7.**
- I T6 oversatte modellen de åtte kravene den fant til norsk. Kildehenvisningene er ikke oversatt (FR-7), og den engelske stillingstittelen er beholdt.
- Begrunnelsen for T6 forslag 0 omtaler feilaktig antallet kundebedrifter som et skal-krav. Det er en faktafeil i begrunnelsen, ikke en oppdiktet kvalifikasjon.

**Metodiske begrensninger:**
- **Variasjon mellom kjøringene kan ikke vurderes**, fordi det bare ble gjort én kjøring per testkombinasjon (reserveplanen, med begrunnelsen «tid»).
- Fasiten og vurderingene er KI-assistert (punkt 1). Tolkningene i punkt 2–4 er avklart underveis, og tolkningen av SM-1 er avklart etter at råsvarene forelå.
- **Kostnadsavstemmingen mot Anthropic Console er foreløpig og delvis.**
  - Lokalt beregnet: 0,0229 kr for utvikling, 0,0770 kr for den formelle evalueringen og 0,0999 kr totalt, av et budsjett på 200 kr og med kursen 12 kr/USD.
  - Konsollen viste et månedsforbruk på USD 0,01 kl. 21:25. Tokenoversikten der tok bare med U1 og U2.
  - Det er ikke bekreftet at alle åtte forespørslene er med i konsollens tall.

Teknisk funksjonalitet er dokumentert av de automatiske testene. De dokumenterer ikke KI-kvaliteten (NFR-9, SM-C3). Det er KI-kvaliteten resultattabellen og dette tillegget gjelder.
