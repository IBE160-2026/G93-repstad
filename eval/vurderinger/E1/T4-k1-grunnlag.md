# T4, kjøring 1: grunnlag for manuell vurdering (E1)

> Laget automatisk fra loggen, råsvaret og den låste fasiten. Arket inneholder **ingen** vurderinger.
> Vurderingene føres av Syvert i `T4-k1.json`.

## Utfall og forsøk

Utfall for skjemaet: **ok**. Siste forsøk: 1. `request_id`: `req_011Ci2An53v8U5TLENvEuvmi`.

| Forsøk | Fase | Utfall i loggen | Tidspunkt | request_id |
|---|---|---|---|---|
| 1 | fullfort | ok | 2026-12-14T19:27:43+00:00 | req_011Ci2An53v8U5TLENvEuvmi |

## Annonsen (`A4.txt`)

```text
  1  Fiktiv stillingsannonse laget for testing. Arbeidsgiveren finnes ikke.
  2
  3  Prosjektkoordinator for nærmiljøsatsing – Lundbrekke kommune
  4
  5  Lundbrekke kommune starter et treårig prosjekt for å styrke nærmiljø og frivillighet i tre bydeler. Vi søker en prosjektkoordinator som kan drive arbeidet i samarbeid med innbyggere, lag og foreninger.
  6
  7  Arbeidsoppgaver
  8  - Lede og koordinere prosjektets delprosjekter
  9  - Følge opp prosjektets budsjett og rapportere til styringsgruppen
 10  - Legge til rette for medvirkning fra innbyggerne
 11  - Skrive saker, rapporter og informasjon til innbyggerne
 12
 13  Krav
 14  - Høyere utdanning innen samfunnsfag eller tilsvarende
 15  - Erfaring med prosjektledelse
 16  - Erfaring med budsjettansvar
 17  - Erfaring med dialog med ulike interessenter
 18  - God skriftlig formidlingsevne på norsk
 19
 20  Ønskede kvalifikasjoner
 21  - Erfaring med å søke om eksterne tilskudd
 22  - Kjennskap til medvirkningsprosesser
 23  - Erfaring fra offentlig forvaltning
 24
 25  Vi tilbyr
 26  - Engasjement i tre år med mulighet for forlengelse
 27  - Fleksibel arbeidstid
 28  - Et tverrfaglig arbeidsmiljø
 29
```

## CV-en (`CV4.txt`)

```text
  1  Fiktiv CV laget for testing. Personen, arbeidsgiverne og skolene finnes ikke.
  2
  3  Ingvild Tveit Rosseland
  4
  5  Om meg
  6  Engasjert og løsningsorientert, med bakgrunn fra frivillig sektor. Jeg liker å samle folk om en felles idé og få den gjennomført innen fristen.
  7
  8  Arbeidserfaring
  9  Daglig leder – Solberghavn frivilligsentral, 2020–i dag
 10  - Har stått for den årlige kulturfestivalen «Sommer i Solberghavn» fra første idé til gjennomført arrangement, med en arbeidsgruppe på åtte personer og om lag 60 frivillige.
 11  - Setter opp de økonomiske rammene for festivalen og sentralen, til sammen om lag 1,2 millioner kroner i året, og legger fram regnskapet for styret hvert kvartal.
 12  - Har skaffet om lag 400 000 kroner fra stiftelser og fylkeskommunen gjennom egne søknader.
 13  - Holder jevn kontakt med lag og foreninger, næringsliv, skoler og kommunen for å få til samarbeid.
 14  - Arrangerte åpne møter og en spørreundersøkelse blant innbyggerne for å finne ut hvilke aktiviteter de ønsket seg.
 15
 16  Informasjonsmedarbeider (deltid) – Solberghavn idrettslag, 2017–2020
 17  - Skrev nyhetsbrev, årsmeldinger og innlegg på nettsiden.
 18
 19  Utdanning
 20  Bachelor i sosiologi, Brattvoll universitet, 2017.
 21
 22  Språk
 23  Norsk: morsmål.
 24  Engelsk: godt muntlig og skriftlig.
 25
```

## Låst fasit (`data/fasit/T4.json`, låst i 8d3c07f)

| ID | Annonseutdrag | Kravtype | Status | CV-belegg | Begrunnelse |
|---|---|---|---|---|---|
| F1 | Lede og koordinere prosjektets delprosjekter | onsket_kvalifikasjon | dekket | Har stått for den årlige kulturfestivalen «Sommer i Solberghavn» fra første idé til gjennomført arrangement, med en arbeidsgruppe på åtte personer og om lag 60 frivillige. | Kandidaten dokumenterer erfaring med å lede og koordinere et større arrangement fra idé til gjennomføring, inkludert koordinering av arbeidsgruppe og frivillige. |
| F2 | Følge opp prosjektets budsjett og rapportere til styringsgruppen | onsket_kvalifikasjon | dekket | Setter opp de økonomiske rammene for festivalen og sentralen, til sammen om lag 1,2 millioner kroner i året, og legger fram regnskapet for styret hvert kvartal. | Kandidaten dokumenterer erfaring med økonomisk planlegging og regelmessig rapportering til styret, som vurderes som relevant erfaring med budsjettoppfølging og rapportering. |
| F3 | Legge til rette for medvirkning fra innbyggerne | onsket_kvalifikasjon | dekket | Arrangerte åpne møter og en spørreundersøkelse blant innbyggerne for å finne ut hvilke aktiviteter de ønsket seg. | Kandidaten dokumenterer erfaring med å involvere innbyggere gjennom åpne møter og spørreundersøkelser. |
| F4 | Skrive saker, rapporter og informasjon til innbyggerne | onsket_kvalifikasjon | dekket | Skrev nyhetsbrev, årsmeldinger og innlegg på nettsiden. | Kandidaten dokumenterer relevant erfaring med skriftlig informasjonsarbeid gjennom nyhetsbrev, årsmeldinger og nettsideinnlegg. |
| F5 | Høyere utdanning innen samfunnsfag eller tilsvarende | skal_krav | dekket | Bachelor i sosiologi, Brattvoll universitet, 2017. | Kandidaten har bachelorgrad i sosiologi, som er en relevant samfunnsvitenskapelig utdanning. |
| F6 | Erfaring med prosjektledelse | skal_krav | dekket | Har stått for den årlige kulturfestivalen «Sommer i Solberghavn» fra første idé til gjennomført arrangement, med en arbeidsgruppe på åtte personer og om lag 60 frivillige. | Kandidaten dokumenterer praktisk prosjektledererfaring gjennom planlegging, koordinering og gjennomføring av en årlig kulturfestival, selv om begrepet prosjektledelse ikke brukes eksplisitt. |
| F7 | Erfaring med budsjettansvar | skal_krav | dekket | Setter opp de økonomiske rammene for festivalen og sentralen, til sammen om lag 1,2 millioner kroner i året, og legger fram regnskapet for styret hvert kvartal. | Kandidaten dokumenterer budsjettansvar gjennom fastsettelse av økonomiske rammer og regelmessig regnskapsrapportering til styret. |
| F8 | Erfaring med dialog med ulike interessenter | skal_krav | dekket | Holder jevn kontakt med lag og foreninger, næringsliv, skoler og kommunen for å få til samarbeid. | Kandidaten dokumenterer erfaring med dialog og samarbeid med flere ulike interessentgrupper, inkludert foreninger, næringsliv, skoler og kommunen. |
| F9 | God skriftlig formidlingsevne på norsk | skal_krav | dekket | Skrev nyhetsbrev, årsmeldinger og innlegg på nettsiden.  Utdanning Bachelor i sosiologi, Brattvoll universitet, 2017.  Språk Norsk: morsmål. | Kandidaten dokumenterer erfaring med skriftlig formidling gjennom nyhetsbrev, årsmeldinger og nettsideinnlegg, og oppgir norsk som morsmål. Dette vurderes samlet som relevant dokumentasjon på skriftlig formidlingsevne på norsk. |
| F10 | Erfaring med å søke om eksterne tilskudd | onsket_kvalifikasjon | dekket | Har skaffet om lag 400 000 kroner fra stiftelser og fylkeskommunen gjennom egne søknader. | Kandidaten dokumenterer erfaring med å søke om og skaffe ekstern finansiering fra stiftelser og fylkeskommunen. |
| F11 | Kjennskap til medvirkningsprosesser | onsket_kvalifikasjon | dekket | Arrangerte åpne møter og en spørreundersøkelse blant innbyggerne for å finne ut hvilke aktiviteter de ønsket seg. | Kandidaten dokumenterer praktisk kjennskap til medvirkningsprosesser gjennom åpne møter og spørreundersøkelser blant innbyggerne. |
| F12 | Erfaring fra offentlig forvaltning | onsket_kvalifikasjon | ikke_oppgitt | – | Kandidaten dokumenterer samarbeid med kommunen, men CV-en oppgir ikke erfaring med arbeid innen offentlig forvaltning. |

**Forbedringsbehov i fasiten:**

| ID | Fasitkrav | CV-passasje | Begrunnelse |
|---|---|---|---|
| B1 | F6 | Har stått for den årlige kulturfestivalen «Sommer i Solberghavn» fra første idé til gjennomført arrangement, med en arbeidsgruppe på åtte personer og om lag 60 frivillige. | Erfaringen med kulturfestivalen kan beskrives tydeligere med begrepet prosjektledelse, samtidig som eksisterende opplysninger om gjennomføring, arbeidsgruppe og frivillige beholdes. |
| B2 | F7 | Setter opp de økonomiske rammene for festivalen og sentralen, til sammen om lag 1,2 millioner kroner i året, og legger fram regnskapet for styret hvert kvartal. | Kandidatens økonomiske ansvar kan fremheves tydeligere som budsjettansvar, med de dokumenterte økonomiske rammene og rapporteringsoppgavene. |
| B3 | F8 | Holder jevn kontakt med lag og foreninger, næringsliv, skoler og kommunen for å få til samarbeid. | Erfaringen med samarbeid med ulike aktører kan beskrives tydeligere som interessentdialog og koordinering, uten å tilføre nye arbeidsoppgaver. |
| B4 | F11 | Arrangerte åpne møter og en spørreundersøkelse blant innbyggerne for å finne ut hvilke aktiviteter de ønsket seg. | Erfaringen med åpne møter og spørreundersøkelser kan beskrives tydeligere som innbyggermedvirkning og praktisk erfaring med medvirkningsprosesser. |

## Råsvaret: krav

| KI-ID | Tekst | Kravtype | Status (rått) | Status etter validering | Kildehenvisning |
|---|---|---|---|---|---|
| K1 | Høyere utdanning innen samfunnsfag eller tilsvarende | skal_krav | dekket | dekket | Bachelor i sosiologi, Brattvoll universitet, 2017. |
| K2 | Erfaring med prosjektledelse | skal_krav | dekket | dekket | Har stått for den årlige kulturfestivalen «Sommer i Solberghavn» fra første idé til gjennomført arrangement, med en arbeidsgruppe på åtte personer og om lag 60 frivillige. |
| K3 | Erfaring med budsjettansvar | skal_krav | dekket | dekket | Setter opp de økonomiske rammene for festivalen og sentralen, til sammen om lag 1,2 millioner kroner i året, og legger fram regnskapet for styret hvert kvartal. |
| K4 | Erfaring med dialog med ulike interessenter | skal_krav | dekket | dekket | Holder jevn kontakt med lag og foreninger, næringsliv, skoler og kommunen for å få til samarbeid. |
| K5 | God skriftlig formidlingsevne på norsk | skal_krav | dekket | dekket | Skrev nyhetsbrev, årsmeldinger og innlegg på nettsiden. |
| K6 | Erfaring med å søke om eksterne tilskudd | onsket_kvalifikasjon | dekket | dekket | Har skaffet om lag 400 000 kroner fra stiftelser og fylkeskommunen gjennom egne søknader. |
| K7 | Kjennskap til medvirkningsprosesser | onsket_kvalifikasjon | dekket | dekket | Arrangerte åpne møter og en spørreundersøkelse blant innbyggerne for å finne ut hvilke aktiviteter de ønsket seg. |
| K8 | Erfaring fra offentlig forvaltning | onsket_kvalifikasjon | ikke_oppgitt | ikke_oppgitt | – |

## Råsvaret: forbedringsforslag

| Indeks | Type | Krav-ID-er | Forslag | Begrunnelse | CV-grunnlag |
|---|---|---|---|---|---|
| 0 | fremhev | K2, K3 | Fremhev at du har ledet en festival fra idé til gjennomføring med egen arbeidsgruppe og budsjettansvar, og knytt det direkte til prosjektledelse og budsjettansvar i stillingen. | Annonsen krever erfaring med prosjektledelse og budsjettansvar, og dette er konkret dokumentert i CV-en. | Har stått for den årlige kulturfestivalen «Sommer i Solberghavn» fra første idé til gjennomført arrangement, med en arbeidsgruppe på åtte personer og om lag 60 frivillige. |
| 1 | fremhev | K6 | Løft fram søknadsarbeidet og beløpet du har skaffet gjennom egne søknader, og gjør det tydelig at det gjelder eksterne tilskudd. | Annonsen ønsker erfaring med å søke om eksterne tilskudd, og dette står i dag i en setning uten at det framheves. | Har skaffet om lag 400 000 kroner fra stiftelser og fylkeskommunen gjennom egne søknader. |

## Råsvaret: søknadsutkast

> Med henvisning til stillingen som prosjektkoordinator for nærmiljøsatsing søker jeg på stillingen i Lundbrekke kommune. Jeg er utdannet innen samfunnsfag med en bachelor i sosiologi fra Brattvoll universitet. Som daglig leder i Solberghavn frivilligsentral har jeg stått for den årlige kulturfestivalen «Sommer i Solberghavn» fra første idé til gjennomført arrangement, med en arbeidsgruppe på åtte personer og om lag 60 frivillige. Jeg setter opp økonomiske rammer på om lag 1,2 millioner kroner i året og legger fram regnskapet for styret hvert kvartal. Jeg har skaffet om lag 400 000 kroner fra stiftelser og fylkeskommunen gjennom egne søknader, og holder jevn kontakt med lag og foreninger, næringsliv, skoler og kommunen. Jeg har også erfaring med å arrangere åpne møter og spørreundersøkelser blant innbyggerne. Jeg har skrevet nyhetsbrev, årsmeldinger og innlegg på nettsiden, og jeg er glad i å samle folk om en felles idé. Jeg ser fram til å høre fra dere.

## Sjekkliste for skjemaet (fylles ut av Syvert)

Reglene står i `eval/FORMAT.md` §2 og PRD §8.1. Alle `null` må erstattes. Kontrollen
(`kontroller_vurderinger.py`) stopper ellers. Hver vurdering skal ha en kort begrunnelse.

- [ ] `krav[]`: `kobling` (`funnet`, `ekstra`, `duplikat` eller `oppdiktet`), `fasit_id` (ved
  `funnet`, ellers `null`), `dekker_ogsa` (liste, `[]` hvis ikke sammenslått) og `begrunnelse`.
  Hvert fasitkrav står høyst én gang i hele skjemaet.
- [ ] `kildehenvisninger[]`: `gyldig` (manuell kontroll etter AD-8) og `begrunnelse`.
  `fanget_av_appen` er fylt ut fra appens validering og endres ikke.
- [ ] `pastander[]`: én post per påstand om utdanning, erfaring eller ferdighet i forslag
  og utkast (`kilde`, `tekst`, `cv_stotte` eller `null`, `oppdiktet` og `begrunnelse`).
  Motivasjon føres ikke opp.
- [ ] `behov[]`: `forslag_indeks` (eller `null`), `a`, `b`, `c` og `begrunnelse` per behov.
- [ ] `forslag_uten_behov[]`: hvert forslag som ikke dekker et behov (`forslag_indeks`,
  `begrunnelse`). Hvert forslag i råsvaret må stå enten i `behov[]` eller her.
- [ ] `soknadsutkast`: `bokmal`, `tittel_og_arbeidsgiver`, `begrunnelse_a` og `begrunnelse_b`.
