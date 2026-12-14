# T1, kjøring 1: grunnlag for manuell vurdering (E1)

> Laget automatisk fra loggen, råsvaret og den låste fasiten. Arket inneholder **ingen** vurderinger.
> Vurderingene føres av Syvert i `T1-k1.json`.

## Utfall og forsøk

Utfall for skjemaet: **ok**. Siste forsøk: 1. `request_id`: `req_011Ci2AkgJRKCKxi8qVAw5iQ`.

| Forsøk | Fase | Utfall i loggen | Tidspunkt | request_id |
|---|---|---|---|---|
| 1 | fullfort | ok | 2026-12-14T19:27:25+00:00 | req_011Ci2AkgJRKCKxi8qVAw5iQ |

## Annonsen (`A1.txt`)

```text
  1  Fiktiv stillingsannonse laget for testing. Arbeidsgiveren finnes ikke.
  2
  3  IT-supportmedarbeider – Vestbris Forsikring AS
  4
  5  Vestbris Forsikring AS har om lag 300 ansatte ved hovedkontoret i Solberghavn. IT-avdelingen står for brukerstøtte, PC-er, mobiltelefoner og fellessystemer for hele virksomheten. Vi søker en IT-supportmedarbeider til vår servicedesk.
  6
  7  Arbeidsoppgaver
  8  - Ta imot og løse henvendelser fra ansatte på telefon, chat og i saksbehandlingssystemet
  9  - Klargjøre og rulle ut PC-er og mobiltelefoner
 10  - Administrere brukerkontoer og tilganger
 11  - Skrive og vedlikeholde brukerveiledninger
 12
 13  Krav
 14  - Fagbrev i IT-utviklerfaget eller annen relevant utdanning innen IT
 15  - Minst ett års erfaring med brukerstøtte
 16  - Erfaring med Windows og Microsoft 365
 17  - Gode norskkunnskaper, muntlig og skriftlig
 18
 19  Ønskede kvalifikasjoner
 20  - Erfaring med brukeradministrasjon i Active Directory eller Entra ID
 21  - Kjennskap til ITIL eller et annet rammeverk for IT-tjenestestyring
 22  - Erfaring med skripting, for eksempel i PowerShell
 23
 24  Vi tilbyr
 25  - Fast stilling i 100 % med fleksitid
 26  - Faglig utvikling og mulighet for sertifiseringer
 27  - Gode pensjons- og forsikringsordninger
 28
```

## CV-en (`CV1.txt`)

```text
  1  Fiktiv CV laget for testing. Personen, arbeidsgiverne og skolene finnes ikke.
  2
  3  Mathias Lien Haugsrud
  4
  5  Profil
  6  IT-tekniker med fagbrev og erfaring fra brukerstøtte i små og mellomstore virksomheter. Jeg liker å finne løsninger sammen med brukerne og å forklare teknikk på en enkel måte.
  7
  8  Utdanning
  9  Fagbrev i IT-utviklerfaget, 2024. Læretid hos Brattvoll IT-service AS.
 10  Vg2 informasjonsteknologi, Solberghavn videregående skole, 2022.
 11  Vg1 informasjonsteknologi og medieproduksjon, Solberghavn videregående skole, 2021.
 12
 13  Arbeidserfaring
 14  IT-konsulent, brukerstøtte – Brattvoll IT-service AS, 2024–i dag
 15  - Gir førstelinje- og andrelinjestøtte til om lag 40 kundebedrifter på telefon, e-post og i saksbehandlingssystemet.
 16  - Klargjør og leverer PC-er og mobiltelefoner til nye ansatte hos kundene.
 17  - Oppretter og vedlikeholder brukerkontoer og grupper i Active Directory og Entra ID.
 18  - Feilsøker Windows 11 og Microsoft 365, blant annet Outlook, Teams og OneDrive.
 19
 20  IT-lærling – Brattvoll IT-service AS, 2022–2024
 21  - Tok imot brukerhenvendelser fra kundenes ansatte og løste enkle feil på telefon og via fjernstyring.
 22  - Installerte nettverksutstyr og skrivere hos kunder.
 23  - Skrev brukerveiledninger for oppsett av e-post på mobiltelefon.
 24
 25  Butikkmedarbeider (deltid) – Elektrohuset Solberghavn, 2019–2021
 26  - Veiledet kunder ved kjøp av PC-er og tilbehør.
 27
 28  Språk
 29  Norsk: morsmål.
 30  Engelsk: flytende muntlig og skriftlig.
 31
 32  Annet
 33  Førerkort klasse B.
 34  Frivillig IT-ansvarlig i Solberghavn turnforening siden 2023. Har laget PowerShell-skript som oppretter brukerkontoer for nye trenere automatisk.
 35
```

## Låst fasit (`data/fasit/T1.json`, låst i 8d3c07f)

| ID | Annonseutdrag | Kravtype | Status | CV-belegg | Begrunnelse |
|---|---|---|---|---|---|
| F1 | Fagbrev i IT-utviklerfaget eller annen relevant utdanning innen IT | skal_krav | dekket | Fagbrev i IT-utviklerfaget, 2024. Læretid hos Brattvoll IT-service AS. | Kandidaten har relevant utdanning og oppfyller utdanningskravet. |
| F2 | Erfaring med brukeradministrasjon i Active Directory eller Entra ID | onsket_kvalifikasjon | dekket | Oppretter og vedlikeholder brukerkontoer og grupper i Active Directory og Entra ID. | Ønsket kvalifikasjon som kandidaten dokumenterer gjennom arbeidserfaring. |
| F3 | Erfaring med skripting, for eksempel i PowerShell | onsket_kvalifikasjon | dekket | Frivillig IT-ansvarlig i Solberghavn turnforening siden 2023. Har laget PowerShell-skript som oppretter brukerkontoer for nye trenere automatisk. | Ønsket kvalifikasjon som kandidaten dokumenterer gjennom frivillig IT-arbeid. |
| F4 | Kjennskap til ITIL eller et annet rammeverk for IT-tjenestestyring | onsket_kvalifikasjon | ikke_oppgitt | – | Ønsket kvalifikasjon, men kjennskap til ITIL eller tilsvarende rammeverk er ikke dokumentert i CV-en. |
| F5 | Administrere brukerkontoer og tilganger | onsket_kvalifikasjon | dekket | Oppretter og vedlikeholder brukerkontoer og grupper i Active Directory og Entra ID. | Kandidaten dokumenterer erfaring med administrasjon og vedlikehold av brukerkontoer og grupper. |
| F6 | Skrive og vedlikeholde brukerveiledninger | onsket_kvalifikasjon | ikke_oppgitt | – | Kandidaten dokumenterer erfaring med å skrive brukerveiledninger, men CV-en oppgir ikke erfaring med vedlikehold av brukerveiledninger. Det samlede kravet vurderes derfor som ikke oppgitt. |
| F7 | Erfaring med Windows og Microsoft 365 | skal_krav | dekket | Feilsøker Windows 11 og Microsoft 365, blant annet Outlook, Teams og OneDrive. | Obligatorisk krav som kandidaten oppfyller gjennom dokumentert erfaring med Windows og Microsoft 365. |
| F8 | Gode norskkunnskaper, muntlig og skriftlig | skal_krav | dekket | Norsk: morsmål. | Kandidaten oppgir norsk som morsmål og vurderes derfor å oppfylle språkkravet. |
| F9 | Klargjøre og rulle ut PC-er og mobiltelefoner | onsket_kvalifikasjon | dekket | Klargjør og leverer PC-er og mobiltelefoner til nye ansatte hos kundene. | Kandidaten dokumenterer erfaring med klargjøring og levering av PC-er og mobiltelefoner. |
| F10 | Ta imot og løse henvendelser fra ansatte på telefon, chat og i saksbehandlingssystemet | onsket_kvalifikasjon | ikke_oppgitt | – | Kandidaten dokumenterer erfaring med brukerstøtte på telefon, e-post og i saksbehandlingssystem, men CV-en dokumenterer ikke bruk av chat som støttekanal. Det samlede kravet vurderes derfor som ikke oppgitt. |
| F11 | Minst ett års erfaring med brukerstøtte | skal_krav | dekket | IT-konsulent, brukerstøtte – Brattvoll IT-service AS, 2024–i dag - Gir førstelinje- og andrelinjestøtte til om lag 40 kundebedrifter på telefon, e-post og i saksbehandlingssystemet. | Kandidaten dokumenterer mer enn ett års erfaring med brukerstøtte gjennom sin stilling som IT-konsulent fra 2024 til i dag. |

**Forbedringsbehov i fasiten:**

| ID | Fasitkrav | CV-passasje | Begrunnelse |
|---|---|---|---|
| B1 | F11 | IT-tekniker med fagbrev og erfaring fra brukerstøtte i små og mellomstore virksomheter. Jeg liker å finne løsninger sammen med brukerne og å forklare teknikk på en enkel måte. | Profilteksten kan fremheve varigheten av kandidatens dokumenterte erfaring med brukerstøtte tydeligere, basert på eksisterende arbeidserfaring i CV-en. |

## Råsvaret: krav

| KI-ID | Tekst | Kravtype | Status (rått) | Status etter validering | Kildehenvisning |
|---|---|---|---|---|---|
| K1 | Fagbrev i IT-utviklerfaget eller annen relevant utdanning innen IT | skal_krav | dekket | dekket | Fagbrev i IT-utviklerfaget, 2024. Læretid hos Brattvoll IT-service AS. |
| K2 | Minst ett års erfaring med brukerstøtte | skal_krav | dekket | dekket | IT-konsulent, brukerstøtte – Brattvoll IT-service AS, 2024–i dag |
| K3 | Erfaring med Windows og Microsoft 365 | skal_krav | dekket | dekket | Feilsøker Windows 11 og Microsoft 365, blant annet Outlook, Teams og OneDrive. |
| K4 | Gode norskkunnskaper, muntlig og skriftlig | skal_krav | dekket | dekket | Norsk: morsmål. |
| K5 | Erfaring med brukeradministrasjon i Active Directory eller Entra ID | onsket_kvalifikasjon | dekket | dekket | Oppretter og vedlikeholder brukerkontoer og grupper i Active Directory og Entra ID. |
| K6 | Kjennskap til ITIL eller et annet rammeverk for IT-tjenestestyring | onsket_kvalifikasjon | ikke_oppgitt | ikke_oppgitt | – |
| K7 | Erfaring med skripting, for eksempel i PowerShell | onsket_kvalifikasjon | dekket | dekket | Har laget PowerShell-skript som oppretter brukerkontoer for nye trenere automatisk. |

## Råsvaret: forbedringsforslag

| Indeks | Type | Krav-ID-er | Forslag | Begrunnelse | CV-grunnlag |
|---|---|---|---|---|---|
| 0 | fremhev | K2 | Fremhev førstelinje- og andrelinjestøtte til om lag 40 kundebedrifter som dokumentert brukerstøtteerfaring. | Brukerstøtte er et sentralt krav i annonsen, og erfaringen med volum og kanaler (telefon, e-post, saksbehandlingssystem) samsvarer med servicedesk-stillingen. | Gir førstelinje- og andrelinjestøtte til om lag 40 kundebedrifter på telefon, e-post og i saksbehandlingssystemet. |
| 1 | fremhev | K5, K7 | Løft frem brukerkontoarbeid i Active Directory/Entra ID og PowerShell-skriptet som automatiserer oppretting av brukerkontoer, gjerne under samme punkt. | Annonsen ønsker erfaring med brukeradministrasjon og skripting, og CV-en har konkrete eksempler på begge deler som kan knyttes sammen. | Har laget PowerShell-skript som oppretter brukerkontoer for nye trenere automatisk. |
| 2 | omformuler | K1 | Skriv fagbrevet tydelig som fagbrev i IT-utviklerfaget, og nevn at læretiden var hos Brattvoll IT-service AS. | Utdanningskravet er oppfylt, og en tydelig formulering gjør det lett å se at kravet dekkes. | Fagbrev i IT-utviklerfaget, 2024. Læretid hos Brattvoll IT-service AS. |

## Råsvaret: søknadsutkast

> Hei,
>
> Med henvisning til stillingen som IT-supportmedarbeider i Vestbris Forsikring AS søker jeg på stillingen. Jeg er utdannet med fagbrev i IT-utviklerfaget (2024) og har jobbet med brukerstøtte som IT-konsulent hos Brattvoll IT-service AS siden 2024. Der gir jeg førstelinje- og andrelinjestøtte til om lag 40 kundebedrifter på telefon, e-post og i saksbehandlingssystemet, klargjør PC-er og mobiltelefoner, og feilsøker Windows 11 og Microsoft 365.
>
> Jeg har erfaring med å opprette og vedlikeholde brukerkontoer i Active Directory og Entra ID, og jeg har laget PowerShell-skript som automatiserer oppretting av brukerkontoer. Norsk er mitt morsmål, og jeg har flytende engelsk.
>
> Jeg ser frem til å høre fra dere.
>
> Med vennlig hilsen
> Mathias Lien Haugsrud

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
