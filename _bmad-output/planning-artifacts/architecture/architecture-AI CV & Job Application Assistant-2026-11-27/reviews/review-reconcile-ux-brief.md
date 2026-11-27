# Gjennomgang: arkitektur-spine mot UX og brief

| | |
|---|---|
| **Gjennomgått** | `ARCHITECTURE-SPINE.md` (draft 2026-11-27) med `.memlog.md` |
| **Avstemt mot** | `EXPERIENCE.md`, `DESIGN.md`, mockups (`key-demomodus.html` m.fl.), `brief.md`, `tilbakemelding-product-brief.md` |
| **Dato** | 2026-11-27 |
| **Type** | Uavhengig avstemming. Bare avvik og hull er tatt med; det som er riktig dekket, er ikke omtalt. |

## Samlet vurdering

Spine-en dekker UX-designet og briefen godt i hovedtrekk: tilstand bare i nettleserminnet, «redigert» og «Basert på forrige analyse», informasjonslinjen om endret tekst, én AI-handling om gangen, demomodus uten KI-kall, feilformat uten brukertekst, `.env`, testdata-mapper, mock i tester og dokumentert valg av KI-tjeneste. Ingen funn er kritiske. Hullene ligger hovedsakelig i **kanten mellom API og grensesnitt**: hvordan feil fra leverandøren og fra serveren selv mappes til UX-tekstene, hvilke felt API-et faktisk returnerer for demomodus, og noen tilstandsregler som er formulert slik at de kan tolkes i strid med UX eller med andre AD-er.

| Alvorlighet | Antall |
|---|---|
| Kritisk | 0 |
| Høy | 1 |
| Middels | 6 |
| Lav | 5 |

---

## (a) UX- og brief-behov som spine-en ikke støtter eller motsier

### A1 – Feiltypene dekker ikke alle feil som faktisk kan oppstå, og mappingen til UX-tekstene er ikke fastsatt · **Høy**

- **UX:** EXPERIENCE.md → «Feilmeldinger fra AI-tjenesten» har tekst for nøyaktig fem situasjoner (tidsavbrudd, nettverksfeil, kvote/kostnad, ufullstendig svar, ugyldig nøkkel). Voice and Tone krever at hver feil sier hva som skjedde, hva som er beholdt og hva brukeren kan gjøre. E1 skal alltid vise en melding etter type.
- **Spine:** AD-10 lister åtte typer, men sier ikke hvordan leverandørens feil oversettes til dem. AD-11 sier at frontend avbryter etter 70 s, men ikke hvilken type det gir.
- **Hull:**
  1. Anthropic-feil som 5xx, `overloaded` (529), 400 `invalid_request` og 400 «credit balance too low» har ingen fastsatt type. Havner overbelastning under `nettverksfeil`, ber UX-teksten brukeren «sjekke nettforbindelsen» – feil råd. Havner manglende kreditt under noe annet enn `kvote`, blir teksten misvisende.
  2. Feil i den lokale serveren selv (uventet unntak / 500, FastAPI 422 fra AD-12s globale feilbehandler, avvist Host eller Content-Type fra AD-13) har ingen type i AD-10 og ingen UX-tekst.
  3. Frontend-avbrudd etter 70 s (AD-11) og `fetch`-feil fordi den lokale serveren er stoppet har ingen fastsatt type. Den siste ville med `nettverksfeil` gi teksten «fikk ikke kontakt med AI-tjenesten», som er feil.
  4. `ikke_tilgjengelig_i_demo` har ingen UX-tekst (bør aldri nås fra UI, men `tekster.js` trenger en reserve).
- **Anbefaling:** Legg til en mappingtabell i AD-10 (leverandørstatus/unntak → type) og én reservetype, f.eks. `ukjent_feil` eller `intern_feil`, med en generell tekst som følger Voice and Tone. Fastsett at frontend-avbrudd gir `tidsavbrudd`, og at `fetch`-feil mot den lokale serveren får egen type eller en egen tekst. Nye tekster er en UX-tilføyelse og må godkjennes.

### A2 – «Prøv igjen» i seksjon 4 er i strid med AD-6 slik AD-11 er formulert · **Middels**

- **UX:** E1 «Prøv igjen sender teksten som står i feltene nå, etter ny lengdekontroll», og E1 gjelder seksjon 1 *eller* 4. Samtidig sier informasjonslinjen om endret tekst at det nye utkastet bygger på teksten fra siste analyse.
- **Spine:** AD-11 sier generelt at «Prøv igjen» alltid sender det som står i feltene nå. AD-6 sier at nytt søknadsutkast aldri sender nåværende feltinnhold, bare `analysert_input`.
- **Konsekvens:** En utvikler som følger AD-11 bokstavelig, kan la «Prøv igjen» etter mislykket nytt utkast sende feltinnholdet til `/api/soknadsutkast` og dermed bryte AD-6 (utkast basert på tekst som aldri er analysert).
- **Anbefaling:** Presiser i AD-11 at regelen gjelder analyse; «Prøv igjen» i seksjon 4 gjentar `nytt søknadsutkast` med `analysert_input` og validert kravanalyse. UX-teksten i E1 bør tilsvarende avgrenses til seksjon 1 (liten presisering, krever godkjenning).

### A3 – Uklart hvilken analysetype «Prøv igjen» og «Analyser på nytt» bruker etter feil · **Middels**

- **UX:** S2 (første analyse gir utkast), S3 (ny analyse beholder utkast), E1 (resultater beholdt ved feil), informasjonslinjen forsvinner «etter neste analyse».
- **Spine:** AD-6 skiller «Første analyse i økten» (`AnalysesvarMedUtkast`) og «Ny analyse» (`UtenUtkast`), og sier at `analysert_input` lagres «ved første vellykkede analyse og hver ny analyse».
- **Hull:**
  1. Feiler den første analysen, er neste forsøk fortsatt «første» i UX-forstand (det finnes ikke noe utkast). Regelen bør være `med_utkast = (søknadsutkast finnes ikke i tilstanden)`, ikke «første kall i økten».
  2. «Hver ny analyse» kan leses som at `analysert_input` oppdateres også når en ny analyse feiler. Da forsvinner informasjonslinjen og nytt utkast bygger på tekst som aldri ble analysert – i strid med UX og AD-6s formål.
- **Anbefaling:** Skriv «hver *vellykkede* ny analyse» og definer `med_utkast` ut fra tilstanden.

### A4 – Personverninformasjonen (FR-22) kan måtte endres, men UX-teksten er låst · **Middels** (se også C1)

Behandles under (c), fordi det er spine-en som kan tvinge fram endringen.

### A5 – «Mock-svar under utvikling» (brief, faglærer) dekkes bare av testene · **Middels**

- **Brief/faglærer:** Brief → Kostnader: «Under utvikling og i automatiske tester brukes mock-svar, slik at reelle API-kall bare skjer ved manuell utprøving og den systematiske evalueringen.» Faglærer: «bruk mock-svar under utvikling».
- **Spine:** AD-19 gir mock-port bare i `tests/`. Memlog forkaster automatisk fallback til mock (riktig), men drøfter ikke en eksplisitt utviklingsvei. Demomodus dekker ikke vanlig-modus-UI (personvernboks, S1, S3, S4, dialog ved «Generer nytt», E1, E2, informasjonslinje).
- **Konsekvens:** Manuell utvikling og visuell kontroll av vanlig-modus-tilstandene krever ekte KI-kall (kostnad, og vanskelig å fremprovosere E1-typer). Det er også uspesifisert *hvordan* `tests/browser` får mock-porten inn i en kjørende server (pytest-playwright trenger en ekte HTTP-server, så `app.dependency_overrides` på `TestClient` holder ikke alene).
- **Anbefaling:** Fastsett i AD-19 at appen lages med en fabrikkfunksjon (`lag_app(port)`) som nettlesertestene starter i egen tråd/prosess med mock-port. Vurder om den samme mekanismen kan brukes manuelt under utvikling (f.eks. et skript i `tests/` som starter appen med mock-port), uten at `app/` får noen mock-kode eller miljøvariabel. Dette er ingen ny funksjon og bryter ikke FR-12/FR-18.

---

## (b) Data grensesnittet trenger som API-flaten eller skjemaet ikke gir

### B1 – Testkombinasjonene mangler tittel i API-et og i datamodellen · **Middels**

- **UX:** Testkombinasjonsliste: «Radioknapper T1–T6 med tittel og beskrivelse (FR-14)»; DESIGN.md: «hvert med fet tittel («T1 – God match») og beskrivelse under». Mockupen har titlene *God match, Delvis match, Svak match, Annen formulering, Kort CV, Språkscenario*. PRD FR-14: T6 merkes som språkscenario.
- **Spine:** `GET /api/demo` returnerer «T1–T6 med beskrivelse, CV-tekst og annonsetekst» – ingen tittel. Innholdet i `testkombinasjoner.json` er ikke definert (AD-17 nevner bare filen).
- **Anbefaling:** Definer feltene i `testkombinasjoner.json` (id, tittel, beskrivelse, cv-fil, annonsefil) og ta med tittel i responsen fra `GET /api/demo`.

### B2 – Metadatafeltene i `GET /api/demo/{T}` er ikke spesifisert · **Middels**

- **UX:** Metadatalinje: «Lagret svar, ikke fasit. T{n} · Kjøring {k} · Modell: {modell} · Promptversjon: {versjon} · Dato: {ÅÅÅÅ-MM-DD}».
- **Spine:** AD-16 lagrer alle feltene i `Tn.json`, men API-flaten sier bare «validert resultat og metadata (FR-15)», og `ValidertResultat.metadata` i kjernemodellen er udefinert. Det er heller ikke sagt hva `metadata` er i vanlig modus.
- **Anbefaling:** List de eksakte feltene som eksponeres til nettleseren (`testkombinasjon`, `kjoring`, `modell`, `promptversjon`, `dato`) og navn på dem. Fastsett at filstier, hasher, request-id og tokenbruk ikke sendes til nettleseren (ikke nødvendig for UX). Avklar om `metadata` er tom/utelatt i vanlig modus.

### B3 – Feilformatet kan bare bære én feltfeil, men S0a krever to samtidig · **Middels**

- **UX:** S0a: «Begge feltene kan ha feil samtidig.» Fokus går til *første* felt med feil.
- **Spine:** AD-10 har ett `feil`-objekt med ett `felt`. AD-14 sier at serveren er autoritativ.
- **Konsekvens:** Hvis frontend bare viser det serveren returnerer, kan S0a ikke vise to feil. Hvis frontend sjekker selv først (speilet regel), er serveren autoritativ bare i teorien, og AD-10/AD-14 sier ikke at frontend skal stoppe før kall.
- **Anbefaling:** Enten la `feil` for lengdekontroll være en liste (`feil: [{…}, {…}]`), eller fastsett i AD-14 at frontend kjører den speilede kontrollen på begge feltene før kall og viser S0a uten å kontakte serveren, mens serverens kontroll er sikringen.

### B4 – Feil i demomodus har ingen type og ingen UX-tilstand · **Middels**

- **UX:** «Vis analyse» bytter resultatene «med en gang … ingen kall og ingen lasting» (FR-16). Det finnes ingen feiltilstand for demomodus.
- **Spine:** `vis_lagret` går gjennom integritetskontroll (AD-16) og `behandle_rasvar` (AD-4). Hash-avvik, manglende fil eller `ufullstendig_svar` fra et lagret svar har ingen type i AD-10, og UX-tekstene for `ufullstendig_svar` sier «Svaret fra AI-tjenesten …» og har «Prøv igjen», som er meningsløst for en lagret fil.
- **Vurdering:** AD-16s test skal gjøre dette umulig i en levert versjon, men under utvikling (E4 før E6, med mockdata) og ved en ødelagt klone kan det skje.
- **Anbefaling:** Definer en egen type (f.eks. `lagret_svar_ugyldig`) og en enkel tekst i seksjon 1 uten «Prøv igjen». Krever en liten UX-tilføyelse.

---

## (c) Spine-regler som kan tvinge fram UX-endringer som ikke er godkjent

### C1 – Personvernboksens tekst skal «bygge på» leverandørtabellen · **Middels**

- **UX:** Personvernboksen har en fast, godkjent tekst (EXPERIENCE.md → Faste tekster) som sier at teksten sendes til en ekstern AI-tjeneste, og at *appen* ikke lagrer den. Den sier ingenting om lagring hos leverandøren.
- **Spine:** «Personvern hos KI-leverandøren (NFR-2)»: «Teksten i README og i informasjonen før analyse (FR-22) bygger på denne tabellen». Åpne spørsmål: oppbevaringstiden avklares «før README og FR-22-teksten ferdigstilles; ellers oppgis den strengeste».
- **Konsekvens:** Formuleringen forutsetter at FR-22-teksten i grensesnittet skal endres (f.eks. «kan lagres inntil 30 dager hos leverandøren»). Det er en ikke-godkjent endring av en fast UX-tekst, og boksen blir lengre.
- **Anbefaling:** Avklar eksplisitt: enten (1) leverandørdetaljene står bare i README, og UX-teksten beholdes uendret, eller (2) en endret UX-tekst legges fram til godkjenning. Skriv valget inn i spine-en.

### C2 – «Redigert» som `tekst !== generert_tekst` kan gi dialog uten at brukeren har endret noe · **Lav**

- **UX:** Søknadsutkast: «Appen registrerer om brukeren har endret teksten etter at utkastet ble laget». Dialogen skal bare vises når utkastet er redigert.
- **Spine:** AD-18 avleder «redigert» som strengsammenligning.
- **Risiko:** `<textarea>.value` normaliserer linjeskift til LF. Inneholder `soknadsutkast` `\r\n` eller `\r`, blir `tekst` ulik `generert_tekst` med en gang, og dialogen D vises uten grunn (både i vanlig modus og i M2). Omvendt: en bruker som endrer og så retter tilbake, regnes som ikke-redigert. Det siste er akseptabelt og trolig ønsket, men bør nevnes.
- **Anbefaling:** Fastsett at `generert_tekst` lagres slik den leses tilbake fra feltet (eller linjeskift normaliseres til LF) før sammenligning. Ikke en UX-endring.

### C3 – CSP `default-src 'self'` utelukker inline-stil og inline-skript fra mockupene · **Lav**

- **Spine:** AD-13 setter `Content-Security-Policy: default-src 'self'`.
- **Konsekvens:** `style="…"`-attributter i HTML, `<style>`-blokker og inline `<script>` blokkeres. Mockupene bruker inline CSS; kopieres de direkte, ser siden annerledes ut enn godkjent design. Ikke en UX-endring, men en fallgruve.
- **Anbefaling:** Nevn i AD-13 eller AD-18 at all CSS ligger i `web/css/` og all JS i `web/js/`, uten inline-stil i HTML.

---

## Øvrige merknader (lav)

### L1 – Lengdegrensene må dupliseres i JavaScript · **Lav**

UX trenger grensene i tegntelleren («/ 15 000») og i S0a-tekstene. AD-14 legger konstantene i `app/core` og speiler bare mellomromssettet eksplisitt. Grensene er foreløpige og kan endres etter kontrollen mot CV5. Vurder å returnere grensene fra `GET /api/status`, eller skriv eksplisitt at de speiles i `web/js` og dekkes av de felles testvektorene.

### L2 – Tilstand for valgt og vist testkombinasjon er ikke nevnt · **Lav**

M2 krever at tilstanden skiller *valgt* T (feltene) fra *vist* T (resultatene), slik at «Behold mitt utkast» kan sette valget tilbake og «Vis analyse» bare er aktiv når de er ulike. AD-2 lister tilstanden, men uten dette skillet. Legg til `valgt_testkombinasjon` og `vist_testkombinasjon` i oppramsingen.

### L3 – Sammenligning for informasjonslinjen er ikke definert · **Lav**

AD-6 sier «avviker feltene fra `analysert_input`». Det er ikke sagt om det sammenlignes rått eller etter trimming (AD-14). Et ekstra linjeskift på slutten av CV-teksten vil ellers vise informasjonslinjen. Anbefaling: sammenlign etter samme trimming som lengdekontrollen.

### L4 – Ingen innholdslogging i nettleseren · **Lav**

AD-12 gjelder server-logger. Briefen sier at CV-innhold ikke skrives til logger, og AD-2 sier at innhold bare finnes i JS-variabler. Legg til at `web/js` ikke skriver tilstand eller svar til `console`.

---

## Sporingsoversikt for funnene

| Id | Alvorlighet | UX/brief-kilde | Spine |
|---|---|---|---|
| A1 | Høy | EXPERIENCE «Feilmeldinger fra AI-tjenesten», E1 | AD-10, AD-11, AD-12, AD-13 |
| A2 | Middels | E1, Informasjonslinje om endret tekst | AD-6, AD-11 |
| A3 | Middels | S2, S3, E1, Informasjonslinje | AD-6 |
| A5 | Middels | Brief → Kostnader; faglærer «Avhengigheter og kostnader» | AD-19, AD-5 |
| B1 | Middels | Testkombinasjonsliste, DESIGN Testkombinasjonsliste, FR-14 | API-flate, AD-17 |
| B2 | Middels | Metadatalinje, M1 | API-flate, AD-16, Kjernemodell |
| B3 | Middels | S0a | AD-10, AD-14 |
| B4 | Middels | Vis analyse, M1 | AD-4, AD-10, AD-16 |
| C1 | Middels | Faste tekster → Personvernboks | Personvern hos KI-leverandøren, Åpne spørsmål |
| C2 | Lav | Søknadsutkast, Bekreftelsesdialog, M2 | AD-18 |
| C3 | Lav | Mockups | AD-13 |
| L1 | Lav | Tegnteller, S0a | AD-14, API-flate |
| L2 | Lav | M2, Vis analyse | AD-2, AD-18 |
| L3 | Lav | Informasjonslinje om endret tekst | AD-6, AD-14 |
| L4 | Lav | Brief → Personvern | AD-12 |
