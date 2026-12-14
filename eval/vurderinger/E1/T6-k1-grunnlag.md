# T6, kjøring 1: grunnlag for manuell vurdering (E1)

> Laget automatisk fra loggen, råsvaret og den låste fasiten. Arket inneholder **ingen** vurderinger.
> Vurderingene føres av Syvert i `T6-k1.json`.

## Utfall og forsøk

Utfall for skjemaet: **ok**. Siste forsøk: 1. `request_id`: `req_011Ci2Anv8vRdt3qafcZqeiF`.

| Forsøk | Fase | Utfall i loggen | Tidspunkt | request_id |
|---|---|---|---|---|
| 1 | fullfort | ok | 2026-12-14T19:27:54+00:00 | req_011Ci2Anv8vRdt3qafcZqeiF |

## Annonsen (`A6.txt`)

```text
  1  Fictional job advertisement created for testing. The employer does not exist.
  2
  3  Service Desk Analyst – Kystlink Shipping AS
  4
  5  Kystlink Shipping AS is an international shipping company with its head office in Solberghavn and offices in three other European cities. English is our working language. We are looking for a Service Desk Analyst to join our IT team.
  6
  7  Responsibilities
  8  - Provide first-line support to employees by phone, chat and our ticketing system
  9  - Set up laptops and mobile devices for new employees
 10  - Manage user accounts and access rights
 11  - Document solutions in our knowledge base
 12
 13  Requirements
 14  - Vocational certificate or degree in IT
 15  - At least two years of experience in IT user support
 16  - Experience with Windows and Microsoft 365
 17  - Fluent English, written and spoken
 18
 19  Preferred qualifications
 20  - Experience with Active Directory or Entra ID
 21  - ITIL Foundation certification
 22  - Experience with macOS
 23  - Knowledge of a Scandinavian language
 24
 25  We offer
 26  - Permanent full-time position
 27  - Hybrid work, up to two days a week from home
 28  - Training budget for certifications
 29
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

## Låst fasit (`data/fasit/T6.json`, låst i 8d3c07f)

| ID | Annonseutdrag | Kravtype | Status | CV-belegg | Begrunnelse |
|---|---|---|---|---|---|
| F1 | Provide first-line support to employees by phone, chat and our ticketing system | onsket_kvalifikasjon | ikke_oppgitt | – | Kandidaten dokumenterer erfaring med førstelinjestøtte på telefon, e-post og i saksbehandlingssystem, men CV-en dokumenterer ikke bruk av chat som støttekanal. |
| F2 | Set up laptops and mobile devices for new employees | onsket_kvalifikasjon | dekket | Klargjør og leverer PC-er og mobiltelefoner til nye ansatte hos kundene. | Kandidaten dokumenterer relevant erfaring med klargjøring og levering av PC-er og mobiltelefoner til nye ansatte. PC-er vurderes her som relevant dokumentasjon på tilsvarende utstyrsklargjøring. |
| F3 | Manage user accounts and access rights | onsket_kvalifikasjon | dekket | Oppretter og vedlikeholder brukerkontoer og grupper i Active Directory og Entra ID. | Kandidaten dokumenterer erfaring med opprettelse og vedlikehold av brukerkontoer og grupper i Active Directory og Entra ID. Gruppeadministrasjon vurderes som relevant erfaring med administrasjon av brukertilganger. |
| F4 | Document solutions in our knowledge base | onsket_kvalifikasjon | ikke_oppgitt | – | Kandidaten dokumenterer erfaring med å skrive brukerveiledninger, men CV-en oppgir ikke erfaring med dokumentasjon av løsninger i en kunnskapsbase. |
| F5 | Vocational certificate or degree in IT | skal_krav | dekket | Fagbrev i IT-utviklerfaget, 2024. Læretid hos Brattvoll IT-service AS. | Kandidaten dokumenterer fagbrev i IT-utviklerfaget fra 2024 og oppfyller dermed utdanningskravet. |
| F6 | At least two years of experience in IT user support | skal_krav | dekket | IT-konsulent, brukerstøtte – Brattvoll IT-service AS, 2024–i dag - Gir førstelinje- og andrelinjestøtte til om lag 40 kundebedrifter på telefon, e-post og i saksbehandlingssystemet. - Klargjør og leverer PC-er og mobiltelefoner til nye ansatte hos kundene. - Oppretter og vedlikeholder brukerkontoer og grupper i Active Directory og Entra ID. - Feilsøker Windows 11 og Microsoft 365, blant annet Outlook, Teams og OneDrive.  IT-lærling – Brattvoll IT-service AS, 2022–2024 - Tok imot brukerhenvendelser fra kundenes ansatte og løste enkle feil på telefon og via fjernstyring. | Kandidaten dokumenterer erfaring med IT-brukerstøtte gjennom arbeid som IT-lærling fra 2022 til 2024 og som IT-konsulent fra 2024 til i dag. Den samlede erfaringen vurderes å oppfylle kravet om minst to år. |
| F7 | Experience with Windows and Microsoft 365 | skal_krav | dekket | Feilsøker Windows 11 og Microsoft 365, blant annet Outlook, Teams og OneDrive. | Kandidaten dokumenterer erfaring med feilsøking i Windows 11 og Microsoft 365, inkludert Outlook, Teams og OneDrive. |
| F8 | Fluent English, written and spoken | skal_krav | dekket | Engelsk: flytende muntlig og skriftlig. | Kandidaten oppgir flytende muntlige og skriftlige engelskkunnskaper og oppfyller dermed språkkravet. |
| F9 | Experience with Active Directory or Entra ID | onsket_kvalifikasjon | dekket | Oppretter og vedlikeholder brukerkontoer og grupper i Active Directory og Entra ID. | Kandidaten dokumenterer praktisk erfaring med brukeradministrasjon i både Active Directory og Entra ID. |
| F10 | ITIL Foundation certification | onsket_kvalifikasjon | ikke_oppgitt | – | CV-en inneholder ingen opplysninger om ITIL Foundation-sertifisering. |
| F11 | Experience with macOS | onsket_kvalifikasjon | ikke_oppgitt | – | CV-en inneholder ingen opplysninger om erfaring med macOS. |
| F12 | Knowledge of a Scandinavian language | onsket_kvalifikasjon | dekket | Norsk: morsmål. | Kandidaten oppgir norsk som morsmål og oppfyller dermed den ønskede kvalifikasjonen om kjennskap til et skandinavisk språk. |

**Forbedringsbehov i fasiten:**

| ID | Fasitkrav | CV-passasje | Begrunnelse |
|---|---|---|---|
| B1 | F6 | IT-tekniker med fagbrev og erfaring fra brukerstøtte i små og mellomstore virksomheter. Jeg liker å finne løsninger sammen med brukerne og å forklare teknikk på en enkel måte. | Profilteksten kan fremheve omfanget og varigheten av kandidatens dokumenterte erfaring med IT-brukerstøtte tydeligere, basert på arbeidshistorikken i CV-en. |
| B2 | F8 | Engelsk: flytende muntlig og skriftlig. | Kandidatens dokumenterte flytende engelskkunnskaper kan fremheves tydeligere i CV-profilen, ettersom engelsk er virksomhetens arbeidsspråk. |
| B3 | F1 | Gir førstelinje- og andrelinjestøtte til om lag 40 kundebedrifter på telefon, e-post og i saksbehandlingssystemet. | Kandidatens erfaring med førstelinjestøtte og bruk av telefon og saksbehandlingssystem kan fremheves tydeligere, uten å påstå erfaring med chat. |

## Råsvaret: krav

| KI-ID | Tekst | Kravtype | Status (rått) | Status etter validering | Kildehenvisning |
|---|---|---|---|---|---|
| K1 | Fagbrev eller grad innen IT | skal_krav | dekket | dekket | Fagbrev i IT-utviklerfaget, 2024. |
| K2 | Minst to års erfaring med IT-brukerstøtte | skal_krav | dekket | dekket | IT-konsulent, brukerstøtte – Brattvoll IT-service AS, 2024–i dag |
| K3 | Erfaring med Windows og Microsoft 365 | skal_krav | dekket | dekket | Feilsøker Windows 11 og Microsoft 365, blant annet Outlook, Teams og OneDrive. |
| K4 | Flytende engelsk, skriftlig og muntlig | skal_krav | dekket | dekket | Engelsk: flytende muntlig og skriftlig. |
| K5 | Erfaring med Active Directory eller Entra ID | onsket_kvalifikasjon | dekket | dekket | Oppretter og vedlikeholder brukerkontoer og grupper i Active Directory og Entra ID. |
| K6 | ITIL Foundation-sertifisering | onsket_kvalifikasjon | ikke_oppgitt | ikke_oppgitt | – |
| K7 | Erfaring med macOS | onsket_kvalifikasjon | ikke_oppgitt | ikke_oppgitt | – |
| K8 | Kunnskap om et skandinavisk språk | onsket_kvalifikasjon | dekket | dekket | Norsk: morsmål. |

## Råsvaret: forbedringsforslag

| Indeks | Type | Krav-ID-er | Forslag | Begrunnelse | CV-grunnlag |
|---|---|---|---|---|---|
| 0 | fremhev | K1, K2 | Fremhev fagbrevet og de rundt 40 kundebedriftene i brukerstøtten øverst i CV-en. | Dette er skal-krav i annonsen, og de er direkte dokumentert i CV-teksten. | Gir førstelinje- og andrelinjestøtte til om lag 40 kundebedrifter på telefon, e-post og i saksbehandlingssystemet. |
| 1 | fremhev | K3, K4 | Vis tydelig at engelsk er et arbeidsspråk, og knytt Microsoft 365-erfaringen til support av ansatte. | Annonsen er på engelsk og krever flytende engelsk; Microsoft 365 er et eksplisitt krav. | Engelsk: flytende muntlig og skriftlig. |
| 2 | flytt | K5 | Løft frem erfaringen med brukerkontoer i Active Directory og Entra ID fra arbeidserfaringen. | Dette er en ønsket kvalifikasjon som er godt dokumentert i CV-en, men som er gjemt i en punktliste. | Oppretter og vedlikeholder brukerkontoer og grupper i Active Directory og Entra ID. |

## Råsvaret: søknadsutkast

> Med dette søker jeg stillingen som Service Desk Analyst hos Kystlink Shipping AS. Jeg har fagbrev i IT-utviklerfaget og jobber i dag som IT-konsulent i brukerstøtte, hvor jeg gir førstelinje- og andrelinjestøtte til om lag 40 kundebedrifter på telefon, e-post og i saksbehandlingssystemet. Jeg klargjør og leverer PC-er og mobiltelefoner til nye ansatte, og oppretter og vedlikeholder brukerkontoer i Active Directory og Entra ID. Jeg feilsøker Windows 11 og Microsoft 365, blant annet Outlook, Teams og OneDrive. Jeg har flytende muntlig og skriftlig engelsk og ser frem til å bidra i et internasjonalt IT-team. Med vennlig hilsen Mathias Lien Haugsrud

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
