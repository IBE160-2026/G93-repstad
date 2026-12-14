# T3, kjøring 1: grunnlag for manuell vurdering (E1)

> Laget automatisk fra loggen, råsvaret og den låste fasiten. Arket inneholder **ingen** vurderinger.
> Vurderingene føres av Syvert i `T3-k1.json`.

## Utfall og forsøk

Utfall for skjemaet: **ok**. Siste forsøk: 1. `request_id`: `req_011Ci2AmcENjozkWaSkFARTj`.

| Forsøk | Fase | Utfall i loggen | Tidspunkt | request_id |
|---|---|---|---|---|
| 1 | fullfort | ok | 2026-12-14T19:27:36+00:00 | req_011Ci2AmcENjozkWaSkFARTj |

## Annonsen (`A3.txt`)

```text
  1  Fiktiv stillingsannonse laget for testing. Arbeidsgiveren finnes ikke.
  2
  3  Helsefagarbeider i hjemmetjenesten – Havlia kommune
  4
  5  Hjemmetjenesten i Havlia kommune gir helsehjelp og praktisk bistand til om lag 200 brukere i eget hjem. Vi søker en helsefagarbeider til fast stilling i 80 % med turnus.
  6
  7  Arbeidsoppgaver
  8  - Personlig stell og omsorg
  9  - Utdeling av legemidler etter delegering
 10  - Observasjon og dokumentasjon i pasientjournalen
 11  - Samarbeid med pårørende og andre faggrupper
 12
 13  Krav
 14  - Fagbrev som helsefagarbeider
 15  - Autorisasjon som helsefagarbeider
 16  - Førerkort klasse B, fordi arbeidet innebærer kjøring mellom brukerne
 17  - Gode norskkunnskaper, muntlig og skriftlig
 18  - Kan arbeide i turnus med arbeid hver tredje helg
 19
 20  Ønskede kvalifikasjoner
 21  - Erfaring fra helse- og omsorgssektoren
 22  - Kurs i legemiddelhåndtering
 23  - Erfaring med elektronisk pasientjournal
 24
 25  Vi tilbyr
 26  - Fast stilling i et faglig sterkt miljø
 27  - Tjenestebil i arbeidstiden
 28  - Opplæring og veiledning de første ukene
 29
```

## CV-en (`CV3.txt`)

```text
  1  Fiktiv CV laget for testing. Personen, arbeidsgiverne og skolene finnes ikke.
  2
  3  Elin Marø Sandvik
  4
  5  Om meg
  6  Servitør og kafémedarbeider med erfaring fra serveringsbransjen. Jeg er omsorgsfull, rolig i travle situasjoner og liker å ha kontakt med mennesker. Nå ønsker jeg å bytte bransje og jobbe med helse og omsorg. Jeg har ikke arbeidet i helse- og omsorgssektoren tidligere, og jeg har ikke fagbrev eller annen helsefaglig utdanning.
  7
  8  Arbeidserfaring
  9  Servitør – Restaurant Fjordstua, Solberghavn, 2021–i dag
 10  - Serverer mat og drikke og tar imot bestillinger.
 11  - Arbeider i turnus med kvelds- og helgevakter.
 12  - Lærer opp nye servitører.
 13  - Tar hensyn til gjester med allergier og spesielle behov, og samarbeider tett med kjøkkenet om riktig servering.
 14  - Håndterer klager på en rolig og løsningsorientert måte.
 15
 16  Kafémedarbeider – Kafé Lindetunet, 2018–2021
 17  - Kasse, enkel matlaging og bestilling av varer.
 18  - Hadde ansvar for renhold og internkontroll for mathygiene.
 19
 20  Utdanning
 21  Vg2 kokk- og servitørfag, Havlia videregående skole, 2018.
 22
 23  Språk
 24  Norsk: morsmål.
 25  Engelsk: godt muntlig.
 26
 27  Annet
 28  Jeg har ikke førerkort.
 29  Kurs i førstehjelp, 2023.
 30  Glad i friluftsliv og går mye på tur i nærområdet.
 31
 32  Referanser oppgis på forespørsel.
 33
```

## Låst fasit (`data/fasit/T3.json`, låst i 8d3c07f)

| ID | Annonseutdrag | Kravtype | Status | CV-belegg | Begrunnelse |
|---|---|---|---|---|---|
| F1 | Personlig stell og omsorg | onsket_kvalifikasjon | ikke_oppgitt | – | Kandidaten beskriver seg som omsorgsfull, men CV-en dokumenterer ikke erfaring med personlig stell og omsorg i helsefaglig sammenheng. |
| F2 | Utdeling av legemidler etter delegering | onsket_kvalifikasjon | ikke_oppgitt | – | CV-en dokumenterer ikke erfaring med utdeling av legemidler etter delegering. |
| F3 | Observasjon og dokumentasjon i pasientjournalen | onsket_kvalifikasjon | ikke_oppgitt | – | CV-en dokumenterer ikke erfaring med observasjon og dokumentasjon i pasientjournal. |
| F4 | Samarbeid med pårørende og andre faggrupper | onsket_kvalifikasjon | ikke_oppgitt | – | Kandidaten dokumenterer samarbeid med kolleger i serveringsbransjen, men ikke samarbeid med pårørende og andre faggrupper i helsetjenesten. |
| F5 | Fagbrev som helsefagarbeider | skal_krav | mangler | – | Kandidaten oppgir eksplisitt i CV-linje 6 at hun ikke har fagbrev eller annen helsefaglig utdanning. |
| F6 | Autorisasjon som helsefagarbeider | skal_krav | ikke_oppgitt | – | Kandidaten oppgir at hun ikke har helsefaglig utdanning, men CV-en inneholder ingen eksplisitt opplysning om autorisasjon som helsefagarbeider. |
| F7 | Førerkort klasse B, fordi arbeidet innebærer kjøring mellom brukerne | skal_krav | mangler | – | Kandidaten oppgir eksplisitt i CV-linje 28 at hun ikke har førerkort. |
| F8 | Gode norskkunnskaper, muntlig og skriftlig | skal_krav | dekket | Norsk: morsmål. | Kandidaten oppgir norsk som morsmål og vurderes derfor å oppfylle språkkravet. |
| F9 | Kan arbeide i turnus med arbeid hver tredje helg | skal_krav | ikke_oppgitt | – | Kandidaten dokumenterer erfaring med turnus, kvelds- og helgevakter i CV-linje 11, men oppgir ikke tilgjengelighet for arbeid hver tredje helg i den aktuelle stillingen. |
| F10 | Erfaring fra helse- og omsorgssektoren | onsket_kvalifikasjon | mangler | – | Kandidaten oppgir eksplisitt i CV-linje 6 at hun ikke tidligere har arbeidet i helse- og omsorgssektoren. |
| F11 | Kurs i legemiddelhåndtering | onsket_kvalifikasjon | ikke_oppgitt | – | CV-en dokumenterer et førstehjelpskurs, men ikke kurs i legemiddelhåndtering. |
| F12 | Erfaring med elektronisk pasientjournal | onsket_kvalifikasjon | ikke_oppgitt | – | CV-en dokumenterer ikke erfaring med elektronisk pasientjournal. |

**Forbedringsbehov i fasiten:**

| ID | Fasitkrav | CV-passasje | Begrunnelse |
|---|---|---|---|
| B1 | F9 | Arbeider i turnus med kvelds- og helgevakter. | Kandidatens dokumenterte erfaring med turnus, kvelds- og helgevakter kan fremheves tydeligere som relevant erfaring, uten å påstå at kandidaten er tilgjengelig for arbeid hver tredje helg. |
| B2 | F4 | Tar hensyn til gjester med allergier og spesielle behov, og samarbeider tett med kjøkkenet om riktig servering. | Kandidatens erfaring med å ta hensyn til individuelle behov og samarbeide med kjøkkenpersonalet kan fremheves som overførbar samarbeidskompetanse, uten å fremstille dette som erfaring fra helsetjenesten. |

## Råsvaret: krav

| KI-ID | Tekst | Kravtype | Status (rått) | Status etter validering | Kildehenvisning |
|---|---|---|---|---|---|
| K1 | Fagbrev som helsefagarbeider | skal_krav | mangler | mangler | – |
| K2 | Autorisasjon som helsefagarbeider | skal_krav | mangler | mangler | – |
| K3 | Førerkort klasse B | skal_krav | mangler | mangler | – |
| K4 | Gode norskkunnskaper, muntlig og skriftlig | skal_krav | dekket | dekket | Norsk: morsmål. |
| K5 | Kan arbeide i turnus med arbeid hver tredje helg | skal_krav | dekket | dekket | Arbeider i turnus med kvelds- og helgevakter. |
| K6 | Erfaring fra helse- og omsorgssektoren | onsket_kvalifikasjon | mangler | mangler | – |
| K7 | Kurs i legemiddelhåndtering | onsket_kvalifikasjon | ikke_oppgitt | ikke_oppgitt | – |
| K8 | Erfaring med elektronisk pasientjournal | onsket_kvalifikasjon | ikke_oppgitt | ikke_oppgitt | – |

## Råsvaret: forbedringsforslag

| Indeks | Type | Krav-ID-er | Forslag | Begrunnelse | CV-grunnlag |
|---|---|---|---|---|---|
| 0 | fremhev | K4 | Fremhev at norsk er ditt morsmål og at du har god muntlig kommunikasjon. | Språkkravet er et skal-krav, og CV-en dokumenterer det allerede; det bør være lett å se. | Norsk: morsmål. |
| 1 | fremhev | K5 | Løft fram at du allerede jobber i turnus med kvelds- og helgevakter. | Turnus- og helgearbeid er et krav i annonsen, og CV-en viser erfaring med dette. | Arbeider i turnus med kvelds- og helgevakter. |
| 2 | omformuler | K6 | Presenter erfaring fra omsorgsnære situasjoner, som å ta hensyn til gjester med allergier og spesielle behov, og vær tydelig på at dette ikke er fra helse- og omsorgssektoren. | Den CV-en viser ikke erfaring fra helse- og omsorgssektoren direkte, men noen relevante erfaringer kan trekkes frem ærlig. | Tar hensyn til gjester med allergier og spesielle behov, og samarbeider tett med kjøkkenet om riktig servering. |

## Råsvaret: søknadsutkast

> Jeg søker stillingen som helsefagarbeider i hjemmetjenesten i Havlia kommune. Jeg har bakgrunn fra serveringsbransjen, hvor jeg er vant til å arbeide i turnus med kvelds- og helgevakter, ta hensyn til gjester med spesielle behov og samarbeide tett med andre. Norsk er mitt morsmål. Jeg har ikke fagbrev eller autorisasjon som helsefagarbeider og har ikke arbeidet i helse- og omsorgssektoren tidligere, men jeg er omsorgsfull, rolig i travle situasjoner og motivert for å bytte bransje til helse og omsorg. Jeg har også kurs i førstehjelp fra 2023. Takk for at dere vurderer søknaden min.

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
