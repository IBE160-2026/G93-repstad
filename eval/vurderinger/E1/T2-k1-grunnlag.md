# T2, kjøring 1: grunnlag for manuell vurdering (E1)

> Laget automatisk fra loggen, råsvaret og den låste fasiten. Arket inneholder **ingen** vurderinger.
> Vurderingene føres av Syvert i `T2-k1.json`.

## Utfall og forsøk

Utfall for skjemaet: **ok**. Siste forsøk: 1. `request_id`: `req_011Ci2AmFRUqaHnoMwST7nSr`.

| Forsøk | Fase | Utfall i loggen | Tidspunkt | request_id |
|---|---|---|---|---|
| 1 | fullfort | ok | 2026-12-14T19:27:30+00:00 | req_011Ci2AmFRUqaHnoMwST7nSr |

## Annonsen (`A2.txt`)

```text
  1  Fiktiv stillingsannonse laget for testing. Arbeidsgiveren finnes ikke.
  2
  3  Lagermedarbeider – Strandheim Logistikk AS
  4
  5  Strandheim Logistikk AS driver et sentrallager for dagligvarer i Solberghavn og leverer varer til butikker i hele regionen. Vi har ledige stillinger som lagermedarbeider i et team på 25 personer. Arbeidet foregår både på kjølelager og tørrvarelager, og tempoet er høyt i perioder.
  6
  7  Arbeidsoppgaver
  8  - Plukk og pakking av ordrer med håndterminal
  9  - Varemottak og kontroll av leveranser
 10  - Lasting og lossing av lastebiler
 11  - Varetelling
 12
 13  Krav
 14  - Erfaring fra lagerarbeid eller tilsvarende praktisk arbeid
 15  - Truckførerbevis for klasse T1 og T4
 16  - Kan arbeide skift, også kveld og helg
 17  - Kan kommunisere på norsk eller engelsk
 18
 19  Ønskede kvalifikasjoner
 20  - Erfaring med håndterminal eller lagerstyringssystem
 21  - Førerkort klasse B
 22  - Erfaring med varemottak
 23
 24  Vi tilbyr
 25  - Fast stilling med skifttillegg
 26  - Opplæring i våre systemer
 27  - Arbeidstøy og vernesko
 28
 29  Søknadsfrist er tre uker etter at annonsen er publisert. Intervjuer holdes fortløpende.
 30
```

## CV-en (`CV2.txt`)

```text
  1  Fiktiv CV laget for testing. Personen, arbeidsgiverne og skolene finnes ikke.
  2
  3  Sara Holte Nymo
  4
  5  Om meg
  6  Praktisk anlagt og strukturert, med erfaring fra dagligvarehandel. Jeg trives med fysisk arbeid og med å holde orden på varer og lager.
  7
  8  Arbeidserfaring
  9  Butikkmedarbeider med ansvar for varemottak – Tindvik Nærmat, 2022–i dag
 10  - Tar imot leveranser og kontrollerer varene mot følgeseddelen.
 11  - Registrerer varer og avvik med håndterminal.
 12  - Fyller på varer i butikken og holder orden på lageret bak butikken.
 13  - Sjekker datoer på ferskvarer og sørger for at eldste varer selges først.
 14  - Lærer opp nye deltidsansatte i rutinene for varemottak.
 15
 16  Butikkmedarbeider – Tindvik Nærmat, 2020–2022
 17  - Kasse, kundeservice og påfylling av varer.
 18
 19  Sesongarbeider – Bærgården Lunnvik, sommeren 2019
 20  - Plukket og pakket bær for levering til butikker.
 21
 22  Utdanning
 23  Vg2, utdanningsprogram for service og samferdsel, Solberghavn videregående skole, 2020.
 24
 25  Språk
 26  Norsk: morsmål.
 27  Engelsk: grunnleggende.
 28
 29  Kurs
 30  Kurs i hygiene og mattrygghet for butikkansatte, 2021.
 31  Kurs i trygge løfteteknikker, 2022.
 32
 33  Fritid
 34  Spiller fotball i det lokale idrettslaget og er med i dugnadsgruppen som rydder turstier om våren.
 35
 36  Referanser oppgis på forespørsel.
 37
```

## Låst fasit (`data/fasit/T2.json`, låst i 8d3c07f)

| ID | Annonseutdrag | Kravtype | Status | CV-belegg | Begrunnelse |
|---|---|---|---|---|---|
| F1 | Plukk og pakking av ordrer med håndterminal | onsket_kvalifikasjon | ikke_oppgitt | – | Kandidaten dokumenterer erfaring med både plukking, pakking og bruk av håndterminal, men ikke plukk og pakking av ordrer med håndterminal som en samlet arbeidsoppgave. |
| F2 | Varemottak og kontroll av leveranser | onsket_kvalifikasjon | dekket | Tar imot leveranser og kontrollerer varene mot følgeseddelen. | Kandidaten dokumenterer erfaring med mottak av leveranser og kontroll av varer mot følgeseddel. |
| F3 | Lasting og lossing av lastebiler | onsket_kvalifikasjon | ikke_oppgitt | – | CV-en dokumenterer ikke erfaring med lasting og lossing av lastebiler. |
| F4 | Varetelling | onsket_kvalifikasjon | ikke_oppgitt | – | CV-en dokumenterer ikke eksplisitt erfaring med varetelling. |
| F5 | Erfaring fra lagerarbeid eller tilsvarende praktisk arbeid | skal_krav | dekket | Butikkmedarbeider med ansvar for varemottak – Tindvik Nærmat, 2022–i dag - Tar imot leveranser og kontrollerer varene mot følgeseddelen. - Registrerer varer og avvik med håndterminal. - Fyller på varer i butikken og holder orden på lageret bak butikken. | Kandidaten dokumenterer relevant praktisk erfaring med varemottak, vareregistrering og lagerarbeid gjennom sin stilling i dagligvarehandelen. |
| F6 | Truckførerbevis for klasse T1 og T4 | skal_krav | ikke_oppgitt | – | CV-en oppgir ikke truckførerbevis for klasse T1 eller T4. |
| F7 | Kan arbeide skift, også kveld og helg | skal_krav | ikke_oppgitt | – | CV-en oppgir ikke om kandidaten kan arbeide skift, kveld og helg. |
| F8 | Kan kommunisere på norsk eller engelsk | skal_krav | dekket | Norsk: morsmål. | Kandidaten oppgir norsk som morsmål og oppfyller dermed språkkravet. |
| F9 | Erfaring med håndterminal eller lagerstyringssystem | onsket_kvalifikasjon | dekket | Registrerer varer og avvik med håndterminal. | Kandidaten dokumenterer erfaring med bruk av håndterminal til registrering av varer og avvik. |
| F10 | Førerkort klasse B | onsket_kvalifikasjon | ikke_oppgitt | – | CV-en oppgir ikke om kandidaten har førerkort klasse B. |
| F11 | Erfaring med varemottak | onsket_kvalifikasjon | dekket | Butikkmedarbeider med ansvar for varemottak – Tindvik Nærmat, 2022–i dag - Tar imot leveranser og kontrollerer varene mot følgeseddelen. | Kandidaten dokumenterer erfaring med varemottak gjennom sin nåværende stilling. |

**Forbedringsbehov i fasiten:**

| ID | Fasitkrav | CV-passasje | Begrunnelse |
|---|---|---|---|
| B1 | F5 | Praktisk anlagt og strukturert, med erfaring fra dagligvarehandel. Jeg trives med fysisk arbeid og med å holde orden på varer og lager. | Profilteksten kan fremheve kandidatens konkrete erfaring med varemottak og praktisk lagerarbeid tydeligere, basert på dokumentert arbeidserfaring. |
| B2 | F1 | Plukket og pakket bær for levering til butikker. | Erfaringen med plukking og pakking av varer kan fremheves som relevant overførbar kompetanse, uten å påstå at kandidaten brukte håndterminal under dette arbeidet. |
| B3 | F9 | Registrerer varer og avvik med håndterminal. | Erfaringen med håndterminal kan fremheves tydeligere som relevant kompetanse for lagerstillingen, uten å tilføre nye opplysninger. |

## Råsvaret: krav

| KI-ID | Tekst | Kravtype | Status (rått) | Status etter validering | Kildehenvisning |
|---|---|---|---|---|---|
| K1 | Erfaring fra lagerarbeid eller tilsvarende praktisk arbeid | skal_krav | dekket | dekket | Butikkmedarbeider med ansvar for varemottak – Tindvik Nærmat, 2022–i dag |
| K2 | Truckførerbevis for klasse T1 og T4 | skal_krav | ikke_oppgitt | ikke_oppgitt | – |
| K3 | Kan arbeide skift, også kveld og helg | skal_krav | ikke_oppgitt | ikke_oppgitt | – |
| K4 | Kan kommunisere på norsk eller engelsk | skal_krav | dekket | dekket | Norsk: morsmål. Engelsk: grunnleggende. |
| K5 | Erfaring med håndterminal eller lagerstyringssystem | onsket_kvalifikasjon | dekket | dekket | Registrerer varer og avvik med håndterminal. |
| K6 | Førerkort klasse B | onsket_kvalifikasjon | ikke_oppgitt | ikke_oppgitt | – |
| K7 | Erfaring med varemottak | onsket_kvalifikasjon | dekket | dekket | Tar imot leveranser og kontrollerer varene mot følgeseddelen. |

## Råsvaret: forbedringsforslag

| Indeks | Type | Krav-ID-er | Forslag | Begrunnelse | CV-grunnlag |
|---|---|---|---|---|---|
| 0 | fremhev | K1 | Fremhev varemottaksansvaret og lagerrelevant arbeid tydelig øverst i erfaringsdelen. | Det er den mest relevante dokumenterte erfaringen for lagerstillingen. | Butikkmedarbeider med ansvar for varemottak – Tindvik Nærmat, 2022–i dag |
| 1 | fremhev | K5, K7 | Løft frem bruk av håndterminal og kontroll av leveranser i punktene om varemottak. | Dette dekker ønskede kvalifikasjoner i annonsen direkte. | Registrerer varer og avvik med håndterminal. |

## Råsvaret: søknadsutkast

> Med henvisning til stillingen som lagermedarbeider i Strandheim Logistikk AS søker jeg med interesse. Jeg har erfaring fra dagligvarehandel, der jeg har hatt ansvar for varemottak ved Tindvik Nærmat siden 2022. Her tar jeg imot leveranser, kontrollerer varene mot følgeseddelen, registrerer varer og avvik med håndterminal og holder orden på lageret. Jeg er praktisk anlagt, trives med fysisk arbeid og har norsk som morsmål og grunnleggende engelsk. Jeg ser frem til å høre fra dere.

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
