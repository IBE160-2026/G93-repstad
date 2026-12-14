# T5, kjøring 1: grunnlag for manuell vurdering (E1)

> Laget automatisk fra loggen, råsvaret og den låste fasiten. Arket inneholder **ingen** vurderinger.
> Vurderingene føres av Syvert i `T5-k1.json`.

## Utfall og forsøk

Utfall for skjemaet: **ok**. Siste forsøk: 1. `request_id`: `req_011Ci2AnaEbGJBG9FSY3t3To`.

| Forsøk | Fase | Utfall i loggen | Tidspunkt | request_id |
|---|---|---|---|---|
| 1 | fullfort | ok | 2026-12-14T19:27:48+00:00 | req_011Ci2AnaEbGJBG9FSY3t3To |

## Annonsen (`A5.txt`)

```text
  1  Fiktiv stillingsannonse laget for testing. Arbeidsgiveren finnes ikke.
  2
  3  Kundeservicemedarbeider – Lyskilde Energi AS
  4
  5  Lyskilde Energi AS leverer strøm til privatkunder over hele landet. Kundesenteret vårt i Solberghavn har 40 ansatte og søker nye medarbeidere som vil hjelpe kundene med spørsmål om avtaler, priser og regninger.
  6
  7  Arbeidsoppgaver
  8  - Besvare henvendelser fra kunder på telefon, chat og e-post
  9  - Hjelpe kunder med avtaler, fakturaer og flytting
 10  - Registrere saker i kundesystemet
 11
 12  Krav
 13  - Erfaring med kundeservice
 14  - Gode norskkunnskaper, muntlig og skriftlig
 15  - Gode datakunnskaper
 16  - Fullført videregående skole
 17
 18  Ønskede kvalifikasjoner
 19  - Erfaring fra kundesenter eller telefonsalg
 20  - Gode engelskkunnskaper
 21  - Kjennskap til strømmarkedet
 22
 23  Vi tilbyr
 24  - Grundig opplæring
 25  - Fast stilling i 100 %
 26  - Godt arbeidsmiljø med faglig og sosialt fellesskap
 27
 28  Arbeidstiden er på dagtid på hverdager. Søknadsfrist er tre uker etter at annonsen er publisert.
 29
```

## CV-en (`CV5.txt`)

```text
  1  Fiktiv CV laget for testing. Personen, arbeidsgiverne og skolene finnes ikke.
  2
  3  Adrian Kvam
  4
  5  Om meg
  6  Blid og pålitelig, og jeg liker å snakke med folk. Jeg ser etter en fast jobb der jeg kan lære mer.
  7
  8  Arbeidserfaring
  9  Kassemedarbeider, Lunnvik Nærmat, 2023–i dag. Hjelper kunder i kassen og svarer på spørsmål om varer.
 10  Avisbud, 2020–2022.
 11
 12  Utdanning
 13  Fullført videregående skole, studiespesialisering, Lunnvik videregående skole, 2023.
 14
 15  Språk
 16  Norsk: morsmål.
 17
```

## Låst fasit (`data/fasit/T5.json`, låst i 8d3c07f)

| ID | Annonseutdrag | Kravtype | Status | CV-belegg | Begrunnelse |
|---|---|---|---|---|---|
| F1 | Besvare henvendelser fra kunder på telefon, chat og e-post | onsket_kvalifikasjon | ikke_oppgitt | – | Kandidaten dokumenterer direkte kundekontakt i butikk, men CV-en oppgir ikke erfaring med kundehenvendelser på telefon, chat eller e-post. |
| F2 | Hjelpe kunder med avtaler, fakturaer og flytting | onsket_kvalifikasjon | ikke_oppgitt | – | CV-en dokumenterer ikke erfaring med å hjelpe kunder med avtaler, fakturaer eller flytting. |
| F3 | Registrere saker i kundesystemet | onsket_kvalifikasjon | ikke_oppgitt | – | CV-en dokumenterer ikke erfaring med registrering av saker i kundesystemer. |
| F4 | Erfaring med kundeservice | skal_krav | dekket | Kassemedarbeider, Lunnvik Nærmat, 2023–i dag. Hjelper kunder i kassen og svarer på spørsmål om varer. | Kandidaten dokumenterer erfaring med kundeservice gjennom arbeid som kassemedarbeider, der kandidaten hjelper kunder og svarer på spørsmål om varer. |
| F5 | Gode norskkunnskaper, muntlig og skriftlig | skal_krav | dekket | Norsk: morsmål. | Kandidaten oppgir norsk som morsmål og vurderes derfor å oppfylle språkkravet. |
| F6 | Gode datakunnskaper | skal_krav | ikke_oppgitt | – | CV-en inneholder ingen eksplisitte opplysninger om kandidatens datakunnskaper. Arbeid som kassemedarbeider alene er ikke tilstrekkelig dokumentasjon på gode datakunnskaper. |
| F7 | Fullført videregående skole | skal_krav | dekket | Fullført videregående skole, studiespesialisering, Lunnvik videregående skole, 2023. | Kandidaten dokumenterer fullført videregående skole med studiespesialisering i 2023. |
| F8 | Erfaring fra kundesenter eller telefonsalg | onsket_kvalifikasjon | ikke_oppgitt | – | Kandidaten dokumenterer kundekontakt i butikk, men CV-en oppgir ikke erfaring fra kundesenter eller telefonsalg. |
| F9 | Gode engelskkunnskaper | onsket_kvalifikasjon | ikke_oppgitt | – | CV-en inneholder ingen opplysninger om kandidatens engelskkunnskaper. |
| F10 | Kjennskap til strømmarkedet | onsket_kvalifikasjon | ikke_oppgitt | – | CV-en inneholder ingen opplysninger om kandidatens kjennskap til strømmarkedet. |

**Forbedringsbehov i fasiten:**

| ID | Fasitkrav | CV-passasje | Begrunnelse |
|---|---|---|---|
| B1 | F4 | Hjelper kunder i kassen og svarer på spørsmål om varer. | Kandidatens eksisterende erfaring med kundekontakt kan beskrives tydeligere som praktisk kundeservice, uten å tilføre nye arbeidsoppgaver eller kommunikasjonskanaler. |
| B2 | F4 | Blid og pålitelig, og jeg liker å snakke med folk. Jeg ser etter en fast jobb der jeg kan lære mer. | Profilteksten kan tilpasses kundeservicestillingen ved å fremheve kandidatens dokumenterte erfaring med å hjelpe kunder og svare på spørsmål, fremfor bare å beskrive generelle personlige egenskaper. |

## Råsvaret: krav

| KI-ID | Tekst | Kravtype | Status (rått) | Status etter validering | Kildehenvisning |
|---|---|---|---|---|---|
| K1 | Erfaring med kundeservice | skal_krav | dekket | dekket | Kassemedarbeider, Lunnvik Nærmat, 2023–i dag. Hjelper kunder i kassen og svarer på spørsmål om varer. |
| K2 | Gode norskkunnskaper, muntlig og skriftlig | skal_krav | dekket | dekket | Norsk: morsmål. |
| K3 | Gode datakunnskaper | skal_krav | ikke_oppgitt | ikke_oppgitt | – |
| K4 | Fullført videregående skole | skal_krav | dekket | dekket | Fullført videregående skole, studiespesialisering, Lunnvik videregående skole, 2023. |
| K5 | Erfaring fra kundesenter eller telefonsalg | onsket_kvalifikasjon | ikke_oppgitt | ikke_oppgitt | – |
| K6 | Gode engelskkunnskaper | onsket_kvalifikasjon | ikke_oppgitt | ikke_oppgitt | – |
| K7 | Kjennskap til strømmarkedet | onsket_kvalifikasjon | ikke_oppgitt | ikke_oppgitt | – |

## Råsvaret: forbedringsforslag

| Indeks | Type | Krav-ID-er | Forslag | Begrunnelse | CV-grunnlag |
|---|---|---|---|---|---|
| 0 | fremhev | K1 | Fremhev kundekontakten i kassejobben, særlig at du svarer på kundenes spørsmål. | Dette er den mest direkte dokumentasjonen på kundeservice og passer med stillingens kundekontakt. | Hjelper kunder i kassen og svarer på spørsmål om varer. |
| 1 | fremhev | K2 | Gjør norskkunnskapene synlige i CV-en, for eksempel under språk. | Annonsen krever gode norskkunnskaper i tale og skrift, og CV-en oppgir dette bare kort. | Norsk: morsmål. |

## Råsvaret: søknadsutkast

> Hei,
>
> Jeg søker stillingen som kundeservicemedarbeider hos Lyskilde Energi AS. Jeg har fullført videregående skole og har erfaring med kundeservice fra arbeid i Lunnvik Nærmat, der jeg hjelper kunder i kassen og svarer på spørsmål om varer. Norsk er mitt morsmål, og jeg er blid, pålitelig og liker å snakke med folk.
>
> Jeg ser etter en fast stilling der jeg kan lære mer, og jeg er interessert i å bidra i kundesenteret i Solberghavn.
>
> Med vennlig hilsen
> Adrian Kvam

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
