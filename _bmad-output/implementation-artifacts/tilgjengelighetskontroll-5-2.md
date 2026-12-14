# Tilgjengelighetskontroll: kontrast og tastatur (Story 5.2)

**Dato:** 2026-12-14
**Krav:** NFR-20, UX-DR31, UX-DR32 og UX-DR35. Spesifikasjon: [spec-5-2](spec-5-2-kontroll-av-kontrast-og-tilgjengelighet.md).

> Kontrollen gjelder designmålene i NFR-20: kontrast på minst 4,5:1 for vanlig tekst og minst 3:1 for stor tekst og UI-komponenter, tastaturbruk og synlig fokus. Den er **ikke** en vurdering av samsvar med WCAG 2.1 AA, og den påstår ikke at appen er universelt utformet.

## 1. Sammendrag

| Kontroll | Resultat |
|---|---|
| Kontrast for tekst, felt, knapper, statusmerker, varsler, fokusring og demobanner, i begge modusene | Alle obligatoriske målinger når målene etter én retting i `tokens.css` (se 3.1) |
| Elementer som ikke kunne måles pålitelig | Ingen blant elementene som ble målt. Native avkrysningsboks og radioknapper kan ikke måles med metoden (se 2.3) |
| Automatisk tastaturgjennomgang av UJ-1 og UJ-2 | Består (`tests/browser/test_tastatur_gjennomgang.py`) |
| Status formidles ikke bare med farge | Består: statusmerkene har tekst og symbol, advarselen har ⚠ og tekst, og feltfeil har tekst og ⚠ |
| Oppsett ved 1024 px | Består: ingen vannrett rulling, ingen avkuttede knapper eller merker, feltene side om side, og radiogruppen er 3 × 2 |
| Manuell tastaturgjennomgang i ekte nettleser | Gjennomført av Syvert 2026-12-14 og 2026-12-15 i Chrome: 15 av 19 punkter bekreftet, 2 delvis og 2 bare automatisk, og i tillegg fokus ved en simulert nettverksfeil (se avsnitt 5) |
| Funn i dialogen | Kappløpsfeil når dialogen åpnes på nytt rett etter lukking. **Rettet** etter Syverts godkjenning, med regresjonstest (se 3.2) |

## 2. Metode

### 2.1 Kontrastmåling

- **Verktøy:** WCAG-formelen for relativ luminans, kjørt med Playwright i Chromium på de fargene nettleseren faktisk har beregnet (`getComputedStyle`). Koden ligger i `tests/kontrast.py`. Formelen er kontrollert mot kjente verdier i `tests/unit/test_kontrastmaaling.py` (21:1 for svart mot hvitt og 4,54:1 for #767676 mot hvitt, pluss fire par fra DESIGN.md).
- **Bakgrunn og gjennomsiktighet:** for hvert element blandes bakgrunnsfargene fra elementet og utover (alfa-blanding i sRGB) fram til første ugjennomsiktige lag, eller til hvitt lerret. En gjennomsiktig forgrunnsfarge blandes oppå den resulterende bakgrunnen.
- **Elementer som ikke kan måles pålitelig,** merkes «ikke målbar» og får testen til å feile i stedet for å gi et tall som kan være feil. Det gjelder bakgrunnsbilde eller gradient, `opacity` under 1, `filter` eller `mix-blend-mode` på elementet eller et forelder-element, absolutt eller fast posisjonering før en ugjennomsiktig bakgrunn er nådd, og ukjent fargeformat. **Ingen elementer fikk denne merkingen.**
- **Hva som måles:**
  - **Tekst:** all synlig tekst i hver tilstand, også tekst i feltene og plassholdere. Stor tekst er ≥ 24 px, eller ≥ 18,66 px og fet.
  - **UI-komponenter:** tekstfelt (vanlig, feil og skrivebeskyttet) og primær- og sekundærknapper. Kanten eller flaten måles mot bakgrunnen utenfor, og den høyeste verdien teller.
  - **Fokusring:** hvert Tab-stopp i tilstandene S0, E1, S1, S5, M0, M1 og M2, mot bakgrunnen ringen tegnes på (`outline-offset: 2px`, altså bakgrunnen utenfor elementet).
  - **Til informasjon:** kort, banner, varselboks og flater på statusmerker måles, men vurderes ikke mot 3:1. De er beholdere, og informasjonen ligger i teksten, som måles (se 3.3).
- **Deaktiverte knapper** måles og rapporteres, men er unntatt fra målene.
- **Miljø:**
  - Chromium 159.0.8154.6 (Playwright 1.65.2), headless, macOS (x86_64), viewport 1024 × 900 px.
  - Vanlig modus med mock-port og falsk nøkkel. Demomodus med de ekte lagrede svarene fra E1.
  - For tilstandene «Ikke tilgjengelig» og «Lagret svar kan ikke vises» brukes en konstruert datamappe.
  - Ingen KI-kall.
- **Kjør målingen selv:** `uv run pytest tests/browser/test_kontrast.py -s`. Den skriver sammendraget og alle målingene til terminalen.

### 2.2 Tilstander som er målt

| Modus | Tilstander |
|---|---|
| Vanlig | S0 tom side · S0a feltfeil på begge felt og tegnteller over maks · E1 varselboks (seksjon 1) · E2 ugyldig nøkkel · S1 resultater med alle tre statusene og ett nedgradert krav med advarsel · S2 under kall (låste felt) · S3 «Kopiert ✓» · S4 «Basert på forrige analyse» · S5 dialog · E1 varselboks i seksjon 4 |
| Demo (ekte svar) | M0 uten valg · M0 med valgt T3 (låste felt) · M1 lagret svar vist · M2 dialog ved bytte |
| Demo (konstruert) | M0 «Ikke tilgjengelig» (T6) · «Det lagrede svaret for T1 kan ikke vises» |

### 2.3 Hva som ikke er målt, og hvorfor

- **Native avkrysningsboks og radioknapper:** nettleseren tegner dem selv, og fargene finnes ikke i `getComputedStyle`. Avkrysningsboksen har `accent-color: primary` når den er avkrysset. Den uavkryssede kanten og radioknappene kontrolleres visuelt i den manuelle gjennomgangen (avsnitt 5).
- **Hover og aktiv tilstand:** appen har ingen egne `:hover`- eller `:active`-stiler, så fargene er de samme som i grunntilstanden.
- **Spinneren:** er pynt ved siden av statusteksten («Analyserer …»), som er målt.
- **Emoji (🔒):** tegnes i farger av systemfonten. Tallet i tabellen gjelder tekstfargen, ikke emojien. Den står ved siden av en forklarende tekst.
- **Innholdet bak en åpen dialog:** i S5 og M2 måles også siden bak dialogen, men uten sløret (`::backdrop`, rgba(17, 24, 39, 0,45)). Mens dialogen er åpen, kan innholdet bak ikke brukes, og det er ikke en del av målene. Tallene for det gjelder tilstanden uten dialog. Selve dialogen (tekst, knapper og fokusring) er målt mot sin egen hvite flate.
- **Fokusringen** måles mot bakgrunnen til forelder-elementet, fordi ringen tegnes 2 px utenfor elementet. Hvis forelderen har en kant eller en annen flate akkurat der ringen ligger, er tallet en tilnærming. Ved alle målte stopp er bakgrunnen ensfarget.
- **Markert tekst, høykontrastmodus i Windows, zoom, andre nettlesere, mobil (UX-DR35 [V]) og skjermlesere:** ikke kontrollert.

## 3. Resultater og avvik

### 3.1 Avvik som er rettet i `tokens.css`

| Element | Før | Etter | Endring |
|---|---|---|---|
| Kanten på «Kopiert ✓» (`--farge-success-border`, brukes bare der) | #86EFAC mot hvit: **1,40:1** (flaten #DCFCE7 gir 1,10:1) | #16A34A mot hvit: **3,30:1** | Bare fargen på kanten, i 2 sekunder etter kopiering. Teksten (#166534 på #DCFCE7, 6,49:1) er uendret |

DESIGN.md har fortsatt #86EFAC. Avviket er registrert i `tests/unit/test_frontend_struktur.py` (`AVVIK_FRA_DESIGN`), som låser begge verdiene. DESIGN.md er ikke endret, fordi den er et planleggingsdokument.

### 3.2 Funn i dialogen (rettet)

**Dialogen kan lukke seg selv når den åpnes på nytt rett etter lukking.**
- **Hva som skjer:** `close()` fører til at nettleseren sender en `close`-hendelse som en egen oppgave. `close`-lytteren i `web/js/main.js` lukker dialogen hvis `dialogHandling` er satt. Åpnes dialogen på nytt før den forsinkede hendelsen kommer, lukker hendelsen den nye dialogen.
- **Hvordan den ble funnet:** den automatiske tastaturgjennomgangen feilet av og til (2 av 6 kjøringer). En hendelseslogg i siden viste forløpet: Esc ved 44 ms, ny Enter og `showModal` ved 50 ms, og den gamle `close`-hendelsen ved 53 ms med dialogen åpen.
- **Betydning:** et menneske må trykke Enter innen noen få millisekunder etter Esc, så i praksis er det lite sannsynlig. Det er likevel en feil i dialoglogikken (UX-DR19 og UX-DR25). Det samme gjelder dialogen i M2, fordi den bruker samme element.
- **Retting (godkjent av Syvert 2026-12-14):** `close`-lytteren i `web/js/main.js` gjør bare noe når dialogen faktisk er lukket: `if (dialogHandling !== null && !dialog.open)`. Det er den eneste endringen i JavaScript.
- **Verifisert:** regresjonstesten `test_dialog_som_apnes_straks_etter_lukking_blir_staende` består, og den feiler når rettingen fjernes. Tastaturgjennomgangen går uten ventetid etter Esc og besto 10 ganger på rad.

### 3.3 Målinger til informasjon (under 3:1, men ikke krav)

| Element | Forhold | Vurdering |
|---|---|---|
| Demobannerets underkant (#D97706 mot #F5F7FA) | 2,97:1 | Banneret er ikke en UI-komponent. Det identifiseres av teksten «Demomodus – …» (8,15:1) og den gule flaten. Kanten er pynt |
| Kortene i radiogruppen, uvalgt (#D9DEE5 mot hvit) | 1,35:1 | Selve kontrollen er den native radioknappen i kortet (se 2.3). Valgt kort har blå kant (6,70:1) |
| Varselboksens kant (#FCA5A5 mot hvit) | 1,90:1 | Beholder. Meldingen har fet tekst (7,60:1) og egen flate |
| Flatene på statusmerkene | 1,10–1,22:1 | Statusen formidles med symbol og tekst («✓ Dekket», «? Ikke oppgitt», «✕ Mangler», 6,37–6,80:1) |
| Deaktiverte knapper (kant #D1D5DB) | 1,47:1 (tekst 6,10:1) | Unntatt. Forklaringen står som synlig tekst ved siden av («Krever vanlig modus med API-nøkkel.») |

### 3.4 Laveste marginer blant obligatoriske målinger

- **Feltkanten (#8A94A6 mot hvit): 3,06:1.** DESIGN.md oppgir 3,1. Den består, men marginen er liten.
- **Kanten på «Kopiert ✓» etter retting: 3,30:1.**
- **All tekst ≥ 6,10:1** (lavest: tekst på deaktiverte knapper, som er unntatt). Blant obligatorisk tekst er laveste 6,37:1 («? Ikke oppgitt» og «Basert på forrige analyse»).
- **Fokusringen (#1D4ED8):** ≥ 6,08:1 mot alle bakgrunnene den tegnes på (hvit, #EFF4FF og #FEF2F2).

### 3.5 Måletabeller (sammendrag fra `test_kontrast.py`)

Like målinger er slått sammen på tvers av tilstandene. «Laveste forhold» er den laveste verdien som er målt, og «Tilstander» er antall tilstander der målingen forekom. Sortert etter margin over grensen. «info» betyr målt til informasjon (3.3), og «unntatt» betyr deaktivert.

#### Vanlig modus (mock-port)

| Element | Art | Eksempel | Forgrunn | Bakgrunn | Laveste forhold | Grense | Resultat | Tilstander |
|---|---|---|---|---|---|---|---|---|
| `span.status-badge.status-dekket` | flate | statusmerke (flate) | #DCFCE7 | #FFFFFF | 1,10:1 | 3:1 | info | 6 |
| `span.status-badge.status-ikke_oppgitt` | flate | statusmerke (flate) | #FEF3C7 | #FFFFFF | 1,11:1 | 3:1 | info | 6 |
| `span.status-badge.status-mangler` | flate | statusmerke (flate) | #FEE2E2 | #FFFFFF | 1,22:1 | 3:1 | info | 6 |
| `button#analyser.knapp-primar` | kant solid 1px deaktivert | primærknapp | #D1D5DB | #FFFFFF | 1,47:1 | 3:1 | unntatt | 2 |
| `button#generer.knapp-sekundar` | kant solid 1px deaktivert | sekundærknapp | #D1D5DB | #FFFFFF | 1,47:1 | 3:1 | unntatt | 1 |
| `div#varsel.alert-error` | kant solid 1px | varselboks (beholder) | #FCA5A5 | #FFFFFF | 1,90:1 | 3:1 | info | 3 |
| `div#varsel-utkast.alert-error` | kant solid 1px | varselboks (beholder) | #FCA5A5 | #FFFFFF | 1,90:1 | 3:1 | info | 1 |
| `textarea#cv.input-field` | kant solid 1px | tekstfelt | #8A94A6 | #FFFFFF | 3,06:1 | 3:1 | ok | 8 |
| `textarea#annonse.input-field` | kant solid 1px | tekstfelt | #8A94A6 | #FFFFFF | 3,06:1 | 3:1 | ok | 8 |
| `textarea#utkast.input-field.draft-field` | kant solid 1px | tekstfelt | #8A94A6 | #FFFFFF | 3,06:1 | 3:1 | ok | 5 |
| `button#kopier.knapp-primar.knapp-kopiert` | kant solid 1px | primærknapp | #16A34A | #FFFFFF | 3,30:1 | 3:1 | ok | 4 |
| `button#analyser.knapp-primar` | deaktivert | Analyser | #4B5563 | #E5E7EB | 6,10:1 | 4,5:1 | unntatt | 2 |
| `button#generer.knapp-sekundar` | deaktivert | Generer nytt søknadsutkast | #4B5563 | #E5E7EB | 6,10:1 | 4,5:1 | unntatt | 1 |
| `span.status-badge.status-ikke_oppgitt` | tekst | ? Ikke oppgitt | #92400E | #FEF3C7 | 6,37:1 | 4,5:1 | ok | 6 |
| `span#utkast-merke.draft-tag` | tekst | Basert på forrige analyse | #92400E | #FEF3C7 | 6,37:1 | 4,5:1 | ok | 3 |
| `span.status-badge.status-dekket` | tekst | ✓ Dekket | #166534 | #DCFCE7 | 6,49:1 | 4,5:1 | ok | 6 |
| `button#kopier.knapp-primar.knapp-kopiert` | tekst | Kopiert ✓ | #166534 | #DCFCE7 | 6,49:1 | 4,5:1 | ok | 4 |
| `span.step-number` | tekst | 1 | #FFFFFF | #1D4ED8 | 6,70:1 | 4,5:1 | ok | 10 |
| `button#analyser.knapp-primar` | tekst | Analyser | #FFFFFF | #1D4ED8 | 6,70:1 | 4,5:1 | ok | 8 |
| `button#prov-igjen.knapp-sekundar` | tekst | Prøv igjen | #1D4ED8 | #FFFFFF | 6,70:1 | 4,5:1 | ok | 2 |
| `button#gaa-til-demo.knapp-sekundar` | tekst | Gå til demomodus | #1D4ED8 | #FFFFFF | 6,70:1 | 4,5:1 | ok | 1 |
| `span.kicker` | tekst | Fremhev | #1D4ED8 | #FFFFFF | 6,70:1 | 4,5:1 | ok | 6 |
| `button#generer.knapp-sekundar` | tekst | Generer nytt søknadsutkast | #1D4ED8 | #FFFFFF | 6,70:1 | 4,5:1 | ok | 5 |
| `button#kopier.knapp-primar` | tekst | Kopier søknadsutkast | #FFFFFF | #1D4ED8 | 6,70:1 | 4,5:1 | ok | 2 |
| `button#erstatt.knapp-primar` | tekst | Erstatt | #FFFFFF | #1D4ED8 | 6,70:1 | 4,5:1 | ok | 1 |
| `button#prov-igjen-utkast.knapp-sekundar` | tekst | Prøv igjen | #1D4ED8 | #FFFFFF | 6,70:1 | 4,5:1 | ok | 1 |
| `span.status-badge.status-mangler` | tekst | ✕ Mangler | #991B1B | #FEE2E2 | 6,80:1 | 4,5:1 | ok | 6 |
| `span.kilde-advarsel` | tekst | ⚠ Kildehenvisningen kunne ikke | #92400E | #FFFFFF | 7,09:1 | 4,5:1 | ok | 3 |
| `textarea#cv.input-field` | kant dashed 1px | tekstfelt | #6B7280 | #FFFFFF | 4,83:1 | 3:1 | ok | 1 |
| `textarea#annonse.input-field` | kant dashed 1px | tekstfelt | #6B7280 | #FFFFFF | 4,83:1 | 3:1 | ok | 1 |
| `textarea#utkast.input-field.draft-field` | kant dashed 1px | tekstfelt | #6B7280 | #FFFFFF | 4,83:1 | 3:1 | ok | 1 |
| `p#topptekst.tagline` | tekst | Se hvordan CV-en din møter kra | #4B5563 | #FFFFFF | 7,56:1 | 4,5:1 | ok | 10 |
| `textarea#cv.input-field` | plassholder | Lim inn teksten fra CV-en din  | #4B5563 | #FFFFFF | 7,56:1 | 4,5:1 | ok | 1 |
| `p#cv-teller.tegnteller` | tekst | 0 / 15 000 tegn | #4B5563 | #FFFFFF | 7,56:1 | 4,5:1 | ok | 10 |
| `textarea#annonse.input-field` | plassholder | Lim inn teksten fra stillingsa | #4B5563 | #FFFFFF | 7,56:1 | 4,5:1 | ok | 1 |
| `p#annonse-teller.tegnteller` | tekst | 0 / 15 000 tegn | #4B5563 | #FFFFFF | 7,56:1 | 4,5:1 | ok | 9 |
| `p#analyser-hjelp.hjelpetekst` | tekst | Lim inn begge tekstene og bekr | #4B5563 | #FFFFFF | 7,56:1 | 4,5:1 | ok | 1 |
| `p.knyttet-til` | tekst | Knyttet til: Erfaring med Exce | #4B5563 | #FFFFFF | 7,56:1 | 4,5:1 | ok | 6 |
| `p#utkast-hjelp.tegnteller` | tekst | Du kan redigere teksten direkt | #4B5563 | #FFFFFF | 7,56:1 | 4,5:1 | ok | 6 |
| `strong` | tekst | Analysen ble ikke fullført. | #991B1B | #FEF2F2 | 7,60:1 | 4,5:1 | ok | 4 |
| `p#cv-feil.feltfeil` | tekst | CV-teksten er for kort til å a | #991B1B | #FFFFFF | 8,31:1 | 4,5:1 | ok | 1 |
| `p#annonse-feil.feltfeil` | tekst | Annonseteksten er for lang. Ko | #991B1B | #FFFFFF | 8,31:1 | 4,5:1 | ok | 1 |
| `p#annonse-teller.tegnteller.over` | tekst | 15 001 / 15 000 tegn | #991B1B | #FFFFFF | 8,31:1 | 4,5:1 | ok | 1 |
| `input#bekreftet` | fokusring | on | #1D4ED8 | #EFF4FF | 6,08:1 | 3:1 | ok | 1 |
| `p#varsel-melding.varsel-melding` | tekst | AI-tjenesten svarte med en fei | #7F1D1D | #FEF2F2 | 9,16:1 | 4,5:1 | ok | 3 |
| `p#varsel-utkast-melding.varsel-melding` | tekst | Utkastet ditt er beholdt uendr | #7F1D1D | #FEF2F2 | 9,16:1 | 4,5:1 | ok | 1 |
| `button#prov-igjen.knapp-sekundar` | kant solid 1px | sekundærknapp | #1D4ED8 | #FEF2F2 | 6,13:1 | 3:1 | ok | 2 |
| `button#prov-igjen.knapp-sekundar` | fokusring | Prøv igjen | #1D4ED8 | #FEF2F2 | 6,13:1 | 3:1 | ok | 1 |
| `button#lukk-varsel.knapp-ghost` | fokusring | Lukk | #1D4ED8 | #FEF2F2 | 6,13:1 | 3:1 | ok | 1 |
| `button#gaa-til-demo.knapp-sekundar` | kant solid 1px | sekundærknapp | #1D4ED8 | #FEF2F2 | 6,13:1 | 3:1 | ok | 1 |
| `button#prov-igjen-utkast.knapp-sekundar` | kant solid 1px | sekundærknapp | #1D4ED8 | #FEF2F2 | 6,13:1 | 3:1 | ok | 1 |
| `textarea#cv.input-field` | fokusring |  | #1D4ED8 | #FFFFFF | 6,70:1 | 3:1 | ok | 1 |
| `textarea#annonse.input-field` | fokusring |  | #1D4ED8 | #FFFFFF | 6,70:1 | 3:1 | ok | 1 |
| `button#analyser.knapp-primar` | kant solid 1px | primærknapp | #1D4ED8 | #FFFFFF | 6,70:1 | 3:1 | ok | 8 |
| `button#analyser.knapp-primar` | fokusring | Analyser | #1D4ED8 | #FFFFFF | 6,70:1 | 3:1 | ok | 1 |
| `h2#kravanalyse-overskrift.section-title` | fokusring solid 2px | 2 Kravanalyse | #1D4ED8 | #FFFFFF | 6,70:1 | 3:1 | ok | 1 |
| `button#kopier.knapp-primar` | kant solid 1px | primærknapp | #1D4ED8 | #FFFFFF | 6,70:1 | 3:1 | ok | 2 |
| `button#generer.knapp-sekundar` | kant solid 1px | sekundærknapp | #1D4ED8 | #FFFFFF | 6,70:1 | 3:1 | ok | 5 |
| `button#generer.knapp-sekundar` | fokusring | Generer nytt søknadsutkast | #1D4ED8 | #FFFFFF | 6,70:1 | 3:1 | ok | 1 |
| `button#kopier.knapp-primar` | fokusring | Kopier søknadsutkast | #1D4ED8 | #FFFFFF | 6,70:1 | 3:1 | ok | 1 |
| `textarea#utkast.input-field.draft-field` | fokusring | Fiktivt søknadsutkast laget fo | #1D4ED8 | #FFFFFF | 6,70:1 | 3:1 | ok | 1 |
| `button#erstatt.knapp-primar` | kant solid 1px | primærknapp | #1D4ED8 | #FFFFFF | 6,70:1 | 3:1 | ok | 1 |
| `button#erstatt.knapp-primar` | fokusring | Erstatt | #1D4ED8 | #FFFFFF | 6,70:1 | 3:1 | ok | 1 |
| `button#behold.knapp-ghost` | fokusring | Behold mitt utkast | #1D4ED8 | #FFFFFF | 6,70:1 | 3:1 | ok | 1 |
| `textarea#cv.input-field.feil` | kant solid 2px | tekstfelt | #991B1B | #FFFFFF | 8,31:1 | 3:1 | ok | 1 |
| `textarea#annonse.input-field.feil` | kant solid 2px | tekstfelt | #991B1B | #FFFFFF | 8,31:1 | 3:1 | ok | 1 |
| `strong#personvern-tittel` | tekst | Før du analyserer: | #1F2937 | #EFF4FF | 13,32:1 | 4,5:1 | ok | 10 |
| `span#personvern-tekst` | tekst | CV-teksten og annonseteksten s | #1F2937 | #EFF4FF | 13,32:1 | 4,5:1 | ok | 10 |
| `span#bekreftelse-etikett` | tekst | Jeg har lest informasjonen | #1F2937 | #EFF4FF | 13,32:1 | 4,5:1 | ok | 10 |
| `th` | tekst | Annonsekrav | #1F2937 | #F3F4F6 | 13,34:1 | 4,5:1 | ok | 6 |
| `textarea#cv.input-field` | felttekst | Kari Fiktiv Nordmann Fiktiv pe | #1F2937 | #F3F4F6 | 13,34:1 | 4,5:1 | ok | 1 |
| `textarea#annonse.input-field` | felttekst | Fiktiv stillingsannonse laget  | #1F2937 | #F3F4F6 | 13,34:1 | 4,5:1 | ok | 1 |
| `textarea#utkast.input-field.draft-field` | felttekst | Fiktivt søknadsutkast laget fo | #1F2937 | #F3F4F6 | 13,34:1 | 4,5:1 | ok | 1 |
| `button#lukk-varsel.knapp-ghost` | tekst | Lukk | #1F2937 | #FEF2F2 | 13,42:1 | 4,5:1 | ok | 3 |
| `span#seksjon1-tittel` | tekst | Lim inn tekst | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 10 |
| `label#cv-etikett` | tekst | CV-tekst | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 10 |
| `label#annonse-etikett` | tekst | Annonsetekst | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 10 |
| `textarea#cv.input-field.feil` | felttekst | aaaaaaaaaaaaaaaaaaaaaaaaaaaaaa | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 1 |
| `textarea#annonse.input-field.feil` | felttekst | bbbbbbbbbbbbbbbbbbbbbbbbbbbbbb | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 1 |
| `textarea#cv.input-field` | felttekst | Kari Fiktiv Nordmann Fiktiv pe | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 7 |
| `textarea#annonse.input-field` | felttekst | Fiktiv stillingsannonse laget  | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 7 |
| `span#statuslinje` | tekst | Analysen er ferdig. | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 4 |
| `span#kravanalyse-tittel` | tekst | Kravanalyse | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 6 |
| `span` | tekst | KI-en vurderer kravet som oppf | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 6 |
| `h3#kravgruppe-skal_krav.group-title` | tekst | Skal-krav | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 6 |
| `td.kravtekst` | tekst | Bachelorgrad innen økonomi ell | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 6 |
| `span.sitat` | tekst | «Bachelorgrad i økonomi og adm | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 6 |
| `td.kilde` | tekst | – | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 6 |
| `h3#kravgruppe-onsket_kvalifikasjon.group-title` | tekst | Ønskede kvalifikasjoner | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 6 |
| `span#forslag-tittel` | tekst | CV-forbedringsforslag | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 6 |
| `span.forslag-korttekst` | tekst | Løft Excel-erfaringen høyere o | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 6 |
| `p.forslag-begrunnelse` | tekst | Excel er et skal-krav i annons | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 6 |
| `span#utkast-tittel` | tekst | Søknadsutkast | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 6 |
| `textarea#utkast.input-field.draft-field` | felttekst | Fiktivt søknadsutkast laget fo | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 5 |
| `h2#erstatt-tittel.dialog-tittel` | tekst | Erstatte søknadsutkastet ditt? | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 1 |
| `p#erstatt-tekst` | tekst | Du har endret søknadsutkastet. | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 1 |
| `button#behold.knapp-ghost` | tekst | Behold mitt utkast | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 1 |
| `h1#appnavn.app-tittel` | stor tekst | AI CV-assistent | #1F2937 | #FFFFFF | 14,68:1 | 3:1 | ok | 10 |

#### Demomodus (ekte lagrede svar fra E1)

| Element | Art | Eksempel | Forgrunn | Bakgrunn | Laveste forhold | Grense | Resultat | Tilstander |
|---|---|---|---|---|---|---|---|---|
| `span.status-badge.status-dekket` | flate | statusmerke (flate) | #DCFCE7 | #FFFFFF | 1,10:1 | 3:1 | info | 2 |
| `span.status-badge.status-ikke_oppgitt` | flate | statusmerke (flate) | #FEF3C7 | #FFFFFF | 1,11:1 | 3:1 | info | 2 |
| `span.status-badge.status-mangler` | flate | statusmerke (flate) | #FEE2E2 | #FFFFFF | 1,22:1 | 3:1 | info | 2 |
| `label.test-option` | kant solid 1px | testkombinasjonskort (beholder | #D9DEE5 | #FFFFFF | 1,35:1 | 3:1 | info | 4 |
| `button#vis-analyse.knapp-primar` | kant solid 1px deaktivert | primærknapp | #D1D5DB | #FFFFFF | 1,47:1 | 3:1 | unntatt | 2 |
| `button#analyser.knapp-primar` | kant solid 1px deaktivert | primærknapp | #D1D5DB | #FFFFFF | 1,47:1 | 3:1 | unntatt | 4 |
| `button#generer.knapp-sekundar` | kant solid 1px deaktivert | sekundærknapp | #D1D5DB | #FFFFFF | 1,47:1 | 3:1 | unntatt | 2 |
| `div#demobanner.demo-banner` | kant solid 2px | demobanner (kant) | #D97706 | #F5F7FA | 2,97:1 | 3:1 | info | 4 |
| `textarea#utkast.input-field.draft-field` | kant solid 1px | tekstfelt | #8A94A6 | #FFFFFF | 3,06:1 | 3:1 | ok | 2 |
| `button#vis-analyse.knapp-primar` | deaktivert | Vis analyse | #4B5563 | #E5E7EB | 6,10:1 | 4,5:1 | unntatt | 2 |
| `button#analyser.knapp-primar` | deaktivert | Analyser på nytt | #4B5563 | #E5E7EB | 6,10:1 | 4,5:1 | unntatt | 4 |
| `button#generer.knapp-sekundar` | deaktivert | Generer nytt søknadsutkast | #4B5563 | #E5E7EB | 6,10:1 | 4,5:1 | unntatt | 2 |
| `span.status-badge.status-ikke_oppgitt` | tekst | ? Ikke oppgitt | #92400E | #FEF3C7 | 6,37:1 | 4,5:1 | ok | 2 |
| `span.status-badge.status-dekket` | tekst | ✓ Dekket | #166534 | #DCFCE7 | 6,49:1 | 4,5:1 | ok | 2 |
| `span.step-number` | tekst | 1 | #FFFFFF | #1D4ED8 | 6,70:1 | 4,5:1 | ok | 4 |
| `button#vis-analyse.knapp-primar` | tekst | Vis analyse | #FFFFFF | #1D4ED8 | 6,70:1 | 4,5:1 | ok | 2 |
| `span.kicker` | tekst | Fremhev | #1D4ED8 | #FFFFFF | 6,70:1 | 4,5:1 | ok | 2 |
| `button#kopier.knapp-primar` | tekst | Kopier søknadsutkast | #FFFFFF | #1D4ED8 | 6,70:1 | 4,5:1 | ok | 2 |
| `button#erstatt.knapp-primar` | tekst | Erstatt | #FFFFFF | #1D4ED8 | 6,70:1 | 4,5:1 | ok | 1 |
| `span.status-badge.status-mangler` | tekst | ✕ Mangler | #991B1B | #FEE2E2 | 6,80:1 | 4,5:1 | ok | 2 |
| `p#metadata.metadata-line` | tekst | T3 · Kjøring 1 · Modell: claud | #4B5563 | #F9FAFB | 7,23:1 | 4,5:1 | ok | 2 |
| `strong` | tekst | Lagret svar, ikke fasit. | #4B5563 | #F9FAFB | 7,23:1 | 4,5:1 | ok | 2 |
| `textarea#cv.input-field` | kant dashed 1px | tekstfelt | #6B7280 | #FFFFFF | 4,83:1 | 3:1 | ok | 4 |
| `textarea#annonse.input-field` | kant dashed 1px | tekstfelt | #6B7280 | #FFFFFF | 4,83:1 | 3:1 | ok | 4 |
| `p#topptekst.tagline` | tekst | Se hvordan CV-en din møter kra | #4B5563 | #FFFFFF | 7,56:1 | 4,5:1 | ok | 4 |
| `span#laast-ikon` | tekst | 🔒 | #4B5563 | #FFFFFF | 7,56:1 | 4,5:1 | ok | 4 |
| `span#laast-tekst` | tekst | Feltene er låst i demomodus. D | #4B5563 | #FFFFFF | 7,56:1 | 4,5:1 | ok | 4 |
| `p#demo-hjelp.hjelpetekst` | tekst | Krever vanlig modus med API-nø | #4B5563 | #FFFFFF | 7,56:1 | 4,5:1 | ok | 4 |
| `p.knyttet-til` | tekst | Knyttet til: Gode norskkunnska | #4B5563 | #FFFFFF | 7,56:1 | 4,5:1 | ok | 2 |
| `p#generer-demo-hjelp.hjelpetekst` | tekst | Krever vanlig modus med API-nø | #4B5563 | #FFFFFF | 7,56:1 | 4,5:1 | ok | 2 |
| `p#utkast-hjelp.tegnteller` | tekst | Du kan redigere teksten direkt | #4B5563 | #FFFFFF | 7,56:1 | 4,5:1 | ok | 2 |
| `strong#demobanner-uthevet` | tekst | Demomodus | #78350F | #FEF3C7 | 8,15:1 | 4,5:1 | ok | 4 |
| `span#demobanner-tekst` | tekst | – du ser lagrede svar for fikt | #78350F | #FEF3C7 | 8,15:1 | 4,5:1 | ok | 4 |
| `input#testkombinasjon-T1` | fokusring | T1 | #1D4ED8 | #FFFFFF | 6,70:1 | 3:1 | ok | 1 |
| `textarea#cv.input-field` | fokusring |  | #1D4ED8 | #FFFFFF | 6,70:1 | 3:1 | ok | 1 |
| `textarea#annonse.input-field` | fokusring |  | #1D4ED8 | #FFFFFF | 6,70:1 | 3:1 | ok | 1 |
| `button#vis-analyse.knapp-primar` | kant solid 1px | primærknapp | #1D4ED8 | #FFFFFF | 6,70:1 | 3:1 | ok | 2 |
| `label.test-option.test-option-selected` | kant solid 1px | testkombinasjonskort (beholder | #1D4ED8 | #FFFFFF | 6,70:1 | 3:1 | info | 3 |
| `button#kopier.knapp-primar` | kant solid 1px | primærknapp | #1D4ED8 | #FFFFFF | 6,70:1 | 3:1 | ok | 2 |
| `button#kopier.knapp-primar` | fokusring | Kopier søknadsutkast | #1D4ED8 | #FFFFFF | 6,70:1 | 3:1 | ok | 1 |
| `textarea#utkast.input-field.draft-field` | fokusring | Jeg søker stillingen som helse | #1D4ED8 | #FFFFFF | 6,70:1 | 3:1 | ok | 1 |
| `button#erstatt.knapp-primar` | kant solid 1px | primærknapp | #1D4ED8 | #FFFFFF | 6,70:1 | 3:1 | ok | 1 |
| `button#erstatt.knapp-primar` | fokusring | Erstatt | #1D4ED8 | #FFFFFF | 6,70:1 | 3:1 | ok | 1 |
| `button#behold.knapp-ghost` | fokusring | Behold mitt utkast | #1D4ED8 | #FFFFFF | 6,70:1 | 3:1 | ok | 1 |
| `strong#testkombinasjon-T3-tittel.test-option-tittel` | tekst | T3 – Svak match | #1F2937 | #EFF4FF | 13,32:1 | 4,5:1 | ok | 2 |
| `span#testkombinasjon-T3-beskrivelse` | tekst | Servitør søker stilling som he | #1F2937 | #EFF4FF | 13,32:1 | 4,5:1 | ok | 2 |
| `strong#testkombinasjon-T5-tittel.test-option-tittel` | tekst | T5 – Kort CV | #1F2937 | #EFF4FF | 13,32:1 | 4,5:1 | ok | 1 |
| `span#testkombinasjon-T5-beskrivelse` | tekst | Kort CV med lite informasjon m | #1F2937 | #EFF4FF | 13,32:1 | 4,5:1 | ok | 1 |
| `textarea#cv.input-field` | felttekst | Fiktiv CV laget for testing. P | #1F2937 | #F3F4F6 | 13,34:1 | 4,5:1 | ok | 3 |
| `textarea#annonse.input-field` | felttekst | Fiktiv stillingsannonse laget  | #1F2937 | #F3F4F6 | 13,34:1 | 4,5:1 | ok | 3 |
| `th` | tekst | Annonsekrav | #1F2937 | #F3F4F6 | 13,34:1 | 4,5:1 | ok | 2 |
| `span#seksjon1-tittel` | tekst | Velg testkombinasjon | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 4 |
| `strong#testkombinasjon-T1-tittel.test-option-tittel` | tekst | T1 – God match | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 4 |
| `span#testkombinasjon-T1-beskrivelse` | tekst | IT-tekniker søker stilling som | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 4 |
| `strong#testkombinasjon-T2-tittel.test-option-tittel` | tekst | T2 – Delvis match | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 4 |
| `span#testkombinasjon-T2-beskrivelse` | tekst | Butikkmedarbeider søker stilli | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 4 |
| `strong#testkombinasjon-T3-tittel.test-option-tittel` | tekst | T3 – Svak match | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 2 |
| `span#testkombinasjon-T3-beskrivelse` | tekst | Servitør søker stilling som he | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 2 |
| `strong#testkombinasjon-T4-tittel.test-option-tittel` | tekst | T4 – Erfaring formulert annerl | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 4 |
| `span#testkombinasjon-T4-beskrivelse` | tekst | Daglig leder i en frivilligsen | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 4 |
| `strong#testkombinasjon-T5-tittel.test-option-tittel` | tekst | T5 – Kort CV | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 3 |
| `span#testkombinasjon-T5-beskrivelse` | tekst | Kort CV med lite informasjon m | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 3 |
| `strong#testkombinasjon-T6-tittel.test-option-tittel` | tekst | T6 – Språkscenario: engelsk an | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 4 |
| `span#testkombinasjon-T6-beskrivelse` | tekst | Samme CV som T1 mot en engelsk | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 4 |
| `label#cv-etikett` | tekst | CV-tekst | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 4 |
| `label#annonse-etikett` | tekst | Annonsetekst | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 4 |
| `span#kravanalyse-tittel` | tekst | Kravanalyse | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 2 |
| `span` | tekst | KI-en vurderer kravet som oppf | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 2 |
| `h3#kravgruppe-skal_krav.group-title` | tekst | Skal-krav | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 2 |
| `td.kravtekst` | tekst | Fagbrev som helsefagarbeider | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 2 |
| `td.kilde` | tekst | – | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 2 |
| `span.sitat` | tekst | «Norsk: morsmål.» | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 2 |
| `h3#kravgruppe-onsket_kvalifikasjon.group-title` | tekst | Ønskede kvalifikasjoner | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 2 |
| `span#forslag-tittel` | tekst | CV-forbedringsforslag | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 2 |
| `span.forslag-korttekst` | tekst | Fremhev at norsk er ditt morsm | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 2 |
| `p.forslag-begrunnelse` | tekst | Språkkravet er et skal-krav, o | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 2 |
| `span#utkast-tittel` | tekst | Søknadsutkast | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 2 |
| `textarea#utkast.input-field.draft-field` | felttekst | Jeg søker stillingen som helse | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 2 |
| `h2#erstatt-tittel.dialog-tittel` | tekst | Erstatte søknadsutkastet ditt? | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 1 |
| `p#erstatt-tekst` | tekst | Du har endret søknadsutkastet. | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 1 |
| `button#behold.knapp-ghost` | tekst | Behold mitt utkast | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 1 |
| `h1#appnavn.app-tittel` | stor tekst | AI CV-assistent | #1F2937 | #FFFFFF | 14,68:1 | 3:1 | ok | 4 |

#### Demomodus, feiltilstander (konstruert datamappe)

| Element | Art | Eksempel | Forgrunn | Bakgrunn | Laveste forhold | Grense | Resultat | Tilstander |
|---|---|---|---|---|---|---|---|---|
| `label.test-option` | kant solid 1px | testkombinasjonskort (beholder | #D9DEE5 | #FFFFFF | 1,35:1 | 3:1 | info | 2 |
| `button#vis-analyse.knapp-primar` | kant solid 1px deaktivert | primærknapp | #D1D5DB | #FFFFFF | 1,47:1 | 3:1 | unntatt | 1 |
| `button#analyser.knapp-primar` | kant solid 1px deaktivert | primærknapp | #D1D5DB | #FFFFFF | 1,47:1 | 3:1 | unntatt | 2 |
| `div#varsel.alert-error` | kant solid 1px | varselboks (beholder) | #FCA5A5 | #FFFFFF | 1,90:1 | 3:1 | info | 1 |
| `div#demobanner.demo-banner` | kant solid 2px | demobanner (kant) | #D97706 | #F5F7FA | 2,97:1 | 3:1 | info | 2 |
| `button#vis-analyse.knapp-primar` | deaktivert | Vis analyse | #4B5563 | #E5E7EB | 6,10:1 | 4,5:1 | unntatt | 1 |
| `button#analyser.knapp-primar` | deaktivert | Analyser på nytt | #4B5563 | #E5E7EB | 6,10:1 | 4,5:1 | unntatt | 2 |
| `span.step-number` | tekst | 1 | #FFFFFF | #1D4ED8 | 6,70:1 | 4,5:1 | ok | 2 |
| `button#vis-analyse.knapp-primar` | tekst | Vis analyse | #FFFFFF | #1D4ED8 | 6,70:1 | 4,5:1 | ok | 1 |
| `span#testkombinasjon-T6-status.test-option-status` | tekst | Ikke tilgjengelig | #4B5563 | #EFF4FF | 6,86:1 | 4,5:1 | ok | 1 |
| `p#ingen-lagret.ingen-lagret.metadata-line` | tekst | Evalueringen ga ikke et gyldig | #4B5563 | #F9FAFB | 7,23:1 | 4,5:1 | ok | 1 |
| `strong` | tekst | Det finnes ikke noe gyldig lag | #4B5563 | #F9FAFB | 7,23:1 | 4,5:1 | ok | 1 |
| `textarea#cv.input-field` | kant dashed 1px | tekstfelt | #6B7280 | #FFFFFF | 4,83:1 | 3:1 | ok | 2 |
| `textarea#annonse.input-field` | kant dashed 1px | tekstfelt | #6B7280 | #FFFFFF | 4,83:1 | 3:1 | ok | 2 |
| `p#topptekst.tagline` | tekst | Se hvordan CV-en din møter kra | #4B5563 | #FFFFFF | 7,56:1 | 4,5:1 | ok | 2 |
| `span#laast-ikon` | tekst | 🔒 | #4B5563 | #FFFFFF | 7,56:1 | 4,5:1 | ok | 2 |
| `span#laast-tekst` | tekst | Feltene er låst i demomodus. D | #4B5563 | #FFFFFF | 7,56:1 | 4,5:1 | ok | 2 |
| `p#demo-hjelp.hjelpetekst` | tekst | Krever vanlig modus med API-nø | #4B5563 | #FFFFFF | 7,56:1 | 4,5:1 | ok | 2 |
| `span#testkombinasjon-T6-status.test-option-status` | tekst | Ikke tilgjengelig | #4B5563 | #FFFFFF | 7,56:1 | 4,5:1 | ok | 1 |
| `strong` | tekst | Det lagrede svaret for T1 kan  | #991B1B | #FEF2F2 | 7,60:1 | 4,5:1 | ok | 1 |
| `strong#demobanner-uthevet` | tekst | Demomodus | #78350F | #FEF3C7 | 8,15:1 | 4,5:1 | ok | 2 |
| `span#demobanner-tekst` | tekst | – du ser lagrede svar for fikt | #78350F | #FEF3C7 | 8,15:1 | 4,5:1 | ok | 2 |
| `p#varsel-melding.varsel-melding` | tekst | fordi fila ikke bestod kontrol | #7F1D1D | #FEF2F2 | 9,16:1 | 4,5:1 | ok | 1 |
| `label.test-option.test-option-selected` | kant solid 1px | testkombinasjonskort (beholder | #1D4ED8 | #FFFFFF | 6,70:1 | 3:1 | info | 2 |
| `button#vis-analyse.knapp-primar` | kant solid 1px | primærknapp | #1D4ED8 | #FFFFFF | 6,70:1 | 3:1 | ok | 1 |
| `strong#testkombinasjon-T6-tittel.test-option-tittel` | tekst | T6 – Språkscenario: engelsk an | #1F2937 | #EFF4FF | 13,32:1 | 4,5:1 | ok | 1 |
| `span#testkombinasjon-T6-beskrivelse` | tekst | Samme CV som T1 mot en engelsk | #1F2937 | #EFF4FF | 13,32:1 | 4,5:1 | ok | 1 |
| `strong#testkombinasjon-T1-tittel.test-option-tittel` | tekst | T1 – God match | #1F2937 | #EFF4FF | 13,32:1 | 4,5:1 | ok | 1 |
| `span#testkombinasjon-T1-beskrivelse` | tekst | IT-tekniker søker stilling som | #1F2937 | #EFF4FF | 13,32:1 | 4,5:1 | ok | 1 |
| `textarea#cv.input-field` | felttekst | Fiktiv CV laget for testing. P | #1F2937 | #F3F4F6 | 13,34:1 | 4,5:1 | ok | 2 |
| `textarea#annonse.input-field` | felttekst | Fictional job advertisement cr | #1F2937 | #F3F4F6 | 13,34:1 | 4,5:1 | ok | 2 |
| `button#lukk-varsel.knapp-ghost` | tekst | Lukk | #1F2937 | #FEF2F2 | 13,42:1 | 4,5:1 | ok | 1 |
| `span#seksjon1-tittel` | tekst | Velg testkombinasjon | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 2 |
| `strong#testkombinasjon-T1-tittel.test-option-tittel` | tekst | T1 – God match | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 1 |
| `span#testkombinasjon-T1-beskrivelse` | tekst | IT-tekniker søker stilling som | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 1 |
| `strong#testkombinasjon-T2-tittel.test-option-tittel` | tekst | T2 – Delvis match | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 2 |
| `span#testkombinasjon-T2-beskrivelse` | tekst | Butikkmedarbeider søker stilli | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 2 |
| `strong#testkombinasjon-T3-tittel.test-option-tittel` | tekst | T3 – Svak match | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 2 |
| `span#testkombinasjon-T3-beskrivelse` | tekst | Servitør søker stilling som he | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 2 |
| `strong#testkombinasjon-T4-tittel.test-option-tittel` | tekst | T4 – Erfaring formulert annerl | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 2 |
| `span#testkombinasjon-T4-beskrivelse` | tekst | Daglig leder i en frivilligsen | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 2 |
| `strong#testkombinasjon-T5-tittel.test-option-tittel` | tekst | T5 – Kort CV | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 2 |
| `span#testkombinasjon-T5-beskrivelse` | tekst | Kort CV med lite informasjon m | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 2 |
| `label#cv-etikett` | tekst | CV-tekst | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 2 |
| `label#annonse-etikett` | tekst | Annonsetekst | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 2 |
| `strong#testkombinasjon-T6-tittel.test-option-tittel` | tekst | T6 – Språkscenario: engelsk an | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 1 |
| `span#testkombinasjon-T6-beskrivelse` | tekst | Samme CV som T1 mot en engelsk | #1F2937 | #FFFFFF | 14,68:1 | 4,5:1 | ok | 1 |
| `h1#appnavn.app-tittel` | stor tekst | AI CV-assistent | #1F2937 | #FFFFFF | 14,68:1 | 3:1 | ok | 2 |

## 4. Tastatur og fokus (automatisk)

`tests/browser/test_tastatur_gjennomgang.py` bruker bare tastaturet: Tab, Shift+Tab, mellomrom, Enter, piltaster og Esc, ved 1024 px i Chromium. Tekst settes inn slik en innliming gjør det. Etter rettingen i 3.2 besto testene 10 ganger på rad, uten ventetid etter Esc.

| Kontroll | UJ-1 (vanlig, mock-port) | UJ-2 (demo, ekte svar) |
|---|---|---|
| Alt kan gjøres med tastaturet | Innliming, bekreftelse (mellomrom), Analyser (Enter), Kopier (Enter), redigering, Generer (Enter), dialog (Tab, Shift+Tab, Esc, mellomrom på «Erstatt»), varselboks (Tab til «Prøv igjen» og «Lukk»), E2 «Gå til demomodus» (Enter) | Radiogruppen (Tab inn, mellomrom og piltaster velger), «Vis analyse» (Enter), redigering, bytte med dialog (Esc = «Behold», Enter på «Erstatt») |
| Synlig fokus ved hvert stopp | `:focus-visible` med 2 px fokusring ved hvert Tab-stopp og hver fokusflytting | Samme |
| Tab-rekkefølgen følger leserekkefølgen | DOM-rekkefølge og visuell rekkefølge (ned, eller mot høyre på samme linje) i S0 og S1. Shift+Tab gir nøyaktig omvendt rekkefølge | Samme i M0 og M1. Radiogruppen er ett Tab-stopp |
| Fokus ved feltfeil | Til første felt med feil (`#cv`) | – |
| Fokus ved feil fra AI-tjenesten | Til varselboksen (`#varsel`). «Lukk» gir fokus til «Analyser» | «Behold» gir fokus til valgt radioknapp |
| Fokus etter første analyse | Til «2 Kravanalyse» | Til «2 Kravanalyse» etter «Vis analyse» |
| Dialog | Fokus til «Behold». Tab og Shift+Tab holdes i dialogen. Esc lukker uten kall, med fokus tilbake til «Generer» | Esc setter valget tilbake og gir fokus til valgt radioknapp |

**Begrensning:** dette er automatiske kontroller i Chromium. De viser at funksjonene kan nås og at fokus flyttes riktig, men de erstatter ikke en manuell gjennomgang og sier ingenting om skjermlesere.

## 5. Manuell tastaturgjennomgang (sjekkliste for Syvert)

**Status: gjennomført 2026-12-14 av Syvert** i Chrome på macOS, med veiledning fra ChatGPT. Vanlig modus ble kontrollert med mock-server, og demomodus med de ekte lagrede svarene uten API-nøkkel. Resultatet per punkt står under sjekklisten.

**Forberedelse:**
- Start utviklingsserveren med mock-port, slik at ingen ekte KI-kall gjøres: `uv run python tests/utviklingsserver.py`. Åpne `http://127.0.0.1:8000` i Chrome eller Safari på macOS. I Safari må «Trykk Tab for å fremheve hvert objekt på en nettside» være slått på i Innstillinger → Avansert.
- Gjør nettleservinduet omtrent 1024 px bredt. Ikke bruk musen under gjennomgangen.
- Testtekst: mock-porten svarer likt uansett tekst. Lim inn minst 300 tegn i CV-feltet og minst 200 tegn i annonsefeltet, for eksempel `tests/mockdata/fiktiv_cv.txt` og `tests/mockdata/fiktiv_annonse.txt`. Kopier dem på forhånd.

**UJ-1, vanlig modus (utviklingsserveren):**

| # | Handling | Forventet | OK? |
|---|---|---|---|
| 1 | Last siden og trykk Tab | Fokus på CV-feltet, med tydelig blå ring | |
| 2 | Lim inn 299 tegn, Tab, lim inn 200 tegn, Tab | Fokus på annonsefeltet, deretter på avkrysningsboksen | |
| 3 | Mellomrom, så Tab, så Enter | Boksen krysses av. Fokus på «Analyser». Enter gir feltfeil med rød kant og ⚠-tekst, og fokus går til CV-feltet | |
| 4 | Velg alt i CV-feltet og lim inn hele CV-en. Tab til «Analyser» og trykk Enter | Analysen kjører. Siden ruller, og fokus står på «2 Kravanalyse» med synlig ring | |
| 5 | Tab videre gjennom resultatene | Fokus går i leserekkefølge (ned på siden) til «Generer nytt søknadsutkast», «Kopier søknadsutkast» og utkastfeltet. Ingen fokus forsvinner eller blir usynlig | |
| 6 | Shift+Tab noen steg tilbake | Fokus går samme vei tilbake | |
| 7 | Enter på «Kopier søknadsutkast» | Knappen viser «Kopiert ✓» i omtrent 2 sekunder, med grønn kant som er godt synlig | |
| 8 | Tab til utkastfeltet, skriv noen ord, Shift+Tab til «Generer nytt søknadsutkast», Enter | Dialogen åpnes med fokus på «Behold mitt utkast» | |
| 9 | Tab, Tab og Shift+Tab i dialogen | Fokus veksler mellom «Behold mitt utkast» og «Erstatt», og går aldri ut av dialogen | |
| 10 | Esc | Dialogen lukkes, utkastet er uendret, og fokus er på «Generer nytt søknadsutkast» | |
| 11 | Enter, Tab til «Erstatt», mellomrom | Nytt utkast vises. Fokus forsvinner ikke | |
| 12 | Visuelt, gjennom hele siden | Avkrysningsboksen (uavkrysset og avkrysset) og fokusringen er tydelig synlige. Statusmerkene har symbol og tekst. Ingen tekst er vanskelig å lese | |

**UJ-2, demomodus** (stopp utviklingsserveren med Ctrl+C, og start `ANTHROPIC_API_KEY= uv run cv-assistent`):

| # | Handling | Forventet | OK? |
|---|---|---|---|
| 13 | Last siden og trykk Tab | Fokus på første radioknapp i testkombinasjonslisten, med synlig ring. Demobanneret står øverst | |
| 14 | Mellomrom, så piltast høyre to ganger | T1 velges, deretter T3. Feltene fylles og er låst med stiplet kant | |
| 15 | Tab til «Vis analyse», Enter | Lagret svar vises med «Lagret svar, ikke fasit.». Fokus på «2 Kravanalyse» | |
| 16 | Tab til utkastfeltet, skriv noen ord. Shift+Tab tilbake til valgt radioknapp, piltast høyre, Tab til «Vis analyse», Enter | Dialogen åpnes med fokus på «Behold mitt utkast» | |
| 17 | Esc | Valget går tilbake til T3, og fokus er på radioknappen T3 | |
| 18 | Piltast høyre, Tab til «Vis analyse», Enter, Tab, Enter på «Erstatt» | T4 vises, og fokus er på «2 Kravanalyse» | |
| 19 | Visuelt | Radioknappene (valgt og uvalgt) er tydelige. «Analyser på nytt» og «Generer nytt søknadsutkast» er deaktivert, og forklaringen står som synlig tekst | |

**Resultat (2026-12-14, Chrome, macOS):** Syvert observerte ingen funksjonelle feil i det som ble bekreftet. «Manuelt» betyr bekreftet av Syvert. «Automatisk» betyr dekket bare av `test_tastatur_gjennomgang.py` og `test_kontrast.py`.

| # | Manuelt | Merknad |
|---|---|---|
| 1–2 | Bekreftet | Synlig fokus og navigasjon med Tab |
| 3 | Bekreftet | Mellomrom på avkrysningsboksen, deaktivert «Analyser» ved tomme felt, feltfeil med tekst og rød kant, og fokus til CV-feltet. De eksakte tekstlengdene ved grensene er ikke kontrollert manuelt (de dekkes automatisk) |
| 4 | Bekreftet | Fokus på «2 Kravanalyse» etter analysen |
| 5–6 | Bekreftet | Tab og Shift+Tab mellom «Generer», «Kopier» og utkastet |
| 7 | Bekreftet | «Kopiert ✓» ble observert. Innholdet på utklippstavlen er ikke kontrollert separat |
| 8–11 | Bekreftet | Dialogen med Tab, Esc, «Behold» og «Erstatt», ny åpning straks etter Esc, at et redigert utkast beholdes ved Esc og «Behold», og erstatting bare etter eksplisitt valg |
| 12 | Delvis | Synlig fokus og status med tekst og symbol er bekreftet. Avkrysningsboksens utseende uavkrysset og avkrysset er ikke eksplisitt bekreftet. Fokusringen er også målt automatisk |
| 13–14 | Bekreftet | Piltastene mellom T1–T6, skrivebeskyttede felt |
| 15 | Delvis | Metadata vises (bekreftet). At fokus går til «2 Kravanalyse» i demomodus, er bare kontrollert automatisk |
| 16, 18 | Bekreftet | Bytte av testkombinasjon og erstatting av redigert utkast |
| 17 | Ikke bekreftet manuelt | At Esc beholder utkastet i demomodus og setter valget tilbake, er bare kontrollert automatisk (etter Syverts presisering) |
| 19 | Ikke bekreftet manuelt | Utseendet til radioknappene og den synlige forklaringen ved deaktiverte knapper er bare kontrollert automatisk. Forklaringsteksten er målt til 7,56:1 |

**Tilleggskontroll av fokus ved feil (2026-12-15 kl. 00:31, Chrome, macOS, Syvert):** feilen var en **simulert nettverksfeil**: utviklingsserveren ble stoppet med Ctrl+C før Enter på «Analyser». Det er ikke en faktisk feil fra KI-leverandøren. Feilen vises i samme varselboks og bruker samme fokuslogikk som feil fra AI-tjenesten.
- **Bekreftet manuelt:**
  - Varselboksen viste riktig melding.
  - Fokus gikk automatisk til boksen, med synlig blå fokusring.
  - CV-teksten og annonseteksten ble beholdt.
  - Tab gikk til «Prøv igjen» og deretter til «Lukk».
  - Enter på «Lukk» lukket boksen og ga fokus til «Analyser».
- **Bare automatisk:** fokus ved feilmeldinger fra AI-tjenesten (`tjenestefeil` og `ugyldig_nokkel`) med mock-port, i `test_uj1_fokus_ved_feltfeil_og_feil_fra_ai_tjenesten`.

**Ikke kontrollert manuelt:** den eksakte vindusbredden på 1024 px (oppsettet er kontrollert automatisk ved 1024 px) og skjermlesere.

## 6. Tidligere åpne punkter mot akseptansekriteriene

| Punkt (kilde) | Vurdering mot obligatoriske krav | Behandling |
|---|---|---|
| Hjelpeteksten ved en deaktivert knapp nås ikke med Tab (`issues.md`, 1.3) | UX-DR31 krever at forklaringen er synlig tekst, og det er den. Deaktiverte knapper skal ikke ha fokus. **Ikke et brudd** | Dokumentert |
| Feltfeil annonseres ikke aktivt (1.3) | Feilen kobles til feltet med `aria-describedby`, og fokus flyttes dit. Aktiv annonsering i skjermleser er ikke del av akseptansekriteriene. **Ikke et brudd** | Dokumentert. Skjermlesere er ikke testet |
| Varselboksen kan bli lest opp to ganger (`role="alert"` og fokus) (1.7) | Krav om skjermleser er ikke del av akseptansekriteriene. Fokusflyttingen kreves av UX-DR20. **Ikke et brudd** | Dokumentert |
| Linjebrudd i «15 000» og at en 2 px feilkant flytter innholdet 1 px (1.3) | Rent visuelt. Ved 1024 px er ingen tekst avkuttet. **Ikke et brudd** | Utsatt |
| Dempede farger og luft i statusmerkene i seksjon 2 (1.5) | Rent visuelt. Kontrasten består (6,37:1 eller mer). **Ikke et brudd** | Utsatt |
| `.env` som `<code>` i E2-meldingen (1.7) | Rent visuelt. **Ikke et brudd** | Utsatt |
| Ingen synlig `<label>` på utkastfeltet (deferred-work, godkjent avvik i Epic 2) | NFR-20 krever synlige etiketter. Feltet har ingen egen `<label>`, men et programmatisk tilgjengelig navn fra den synlige seksjonstittelen (`aria-labelledby="utkast-tittel"`, kontrollert i eksisterende nettlesertester, som finner feltet med `get_by_role("textbox", name="Søknadsutkast")`). **Avvik fra ordlyden i NFR-20** | Beholdt etter Syverts beslutning 2026-12-14. Dokumentert avvik |
| Visuell kontroll av fokusring, rød kant og rød teller (1.3) | Målt: fokusring ≥ 6,08:1, rød kant 8,31:1, rød teller 8,31:1 | Løst i denne kontrollen |

## 7. Det som ikke er påstått

- Det påstås ikke samsvar med WCAG 2.1 AA (NFR-20 [V]) eller universell utforming.
- Skjermlesere, andre nettlesere enn Chromium, zoom og forstørrelse, høykontrastmodus, mobil og skjermbredder under 1024 px er ikke kontrollert.
- Den manuelle kontrollen omfatter bare punktene som er markert som bekreftet i avsnitt 5. Resten er kontrollert automatisk.
