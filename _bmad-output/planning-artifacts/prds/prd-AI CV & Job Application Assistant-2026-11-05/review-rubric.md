# PRD Quality Review — AI CV & Job Application Assistant

Gjennomført inline av parent (ingen subagenter) 2026-11-05 mot `prd-validation-checklist.md`.

## Overall verdict
PRD-en er beslutningsklar for UX, arkitektur og stories: tesen (sporbarhet og ingen oppdiktede kvalifikasjoner) bærer funksjoner, suksessmål og motmål, og FR-ene har testbare konsekvenser. Restrisikoen ligger i tre bevisst åpne evalueringsspørsmål (§9 1–3) og noen få kvalitative formuleringer uten målbar grense.

## Decision-readiness — strong
Beslutninger står som beslutninger, avveininger er navngitt (f.eks. ugyldig kildehenvisning → «ikke oppgitt» med advarsel; rått KI-svar vs. validert resultat). Åpne spørsmål i §9 er reelle og har eier og frist.

## Substance over theater — strong
To brukerreiser, begge driver krav (UJ-1 → FR-1–FR-11, UJ-2 → FR-12–FR-19 og NFR-14–NFR-17). NFR-ene er produktspesifikke (200 kr, 60 s, 300/200/15 000 tegn).

## Strategic coherence — strong
SM-1/SM-2 er kritiske og validerer tesen direkte; motmål SM-C1–SM-C5 hindrer optimalisering av feil ting.

## Done-ness clarity — adequate
Alle FR-er har testbare konsekvenser.

### Findings
- **medium** «God kontrast» uten målbar grense (NFR-20) — adjektiv uten bound. *Fix:* angi hvordan kontrast kontrolleres, eller la UX-fasen fastsette det. **Løst 2026-11-05:** designmål minst 4,5:1 (vanlig tekst) og 3:1 (stor tekst), uten påstand om WCAG-samsvar.
- **low** «Tydelig adskilt eller merket» (FR-4) — presentasjon overlates til UX. *Fix:* avklares i bmad-ux. **Beholdt etter beslutning 2026-11-05.**

## Scope honesty — strong
Non-Goals, MVP-nivåer (obligatorisk/kvalitetsmål/tilleggsmål/utvidelser) og åpne spørsmål er eksplisitte. Ingen gjenværende [ASSUMPTION]; tre bekreftede antakelser indeksert i §10.

## Downstream usability — strong
Ordliste til stede; FR-1–22, NFR-1–23, SM-1–10, SM-C1–5, UJ-1–2 sammenhengende og alle referanser løses.

## Shape fit — adequate
Lengre enn en typisk hobby-PRD, men begrunnet: dokumentet er toppen av en BMAD-kjede og vurderes av sensor.

## Mechanical notes
- Ordlistedrift rettet (krav/annonsen/utkast/forslag → ordlistebegreper).
- AI og KI brukes begge (AI-tjeneste, KI-svar); begge er definert i ordlisten.
- Seksjonsoverskrifter blander engelsk (malens) og norsk (§5).
- «Mangler» brukes også i ikke-statusbetydning («når API-nøkkel mangler»); entydig av konteksten.

---

# Ny gjennomgang etter revisjon — 2026-11-27

*Etter revisjonen som følger opp faglærerens tilbakemelding (`tilbakemelding-prd.md`, 2026-11-12). Gjennomført inline mot `prd-validation-checklist.md`, uten underagent.*

## Overall verdict
Revisjonen lukker det faglæreren pekte på som viktigst: bestått-regelen er låst og mekanisk (§8.1), kjøremodellen er avgrenset (§5.4), og «forståelig» og «relevant» er gjort om til testbare konsekvenser. Den største gjenværende risikoen er lengden. Dokumentet har vokst fra ca. 6 200 til ca. 8 500 ord, fordi evalueringsreglene, opphavstabellen og epic-tabellen er lagt til. Epic-tabellen (§7.7) og NFR-taggene gjør det likevel lettere å hente ut stories.

## Decision-readiness — strong
§9 spm. 1–4 er flyttet til §9.1 Beslutninger med dato og angivelse av hva de erstatter. Fire åpne spørsmål står igjen, alle med eier og fase. B-6 (oppdiktede annonsekrav) dokumenterer at gruppen gikk imot KI-forslaget og hvorfor.

## Substance over theater — strong
Nye tall er begrunnet og har dokumentert opphav (§10.1). B-1 sier rett ut at 80 % er et pragmatisk prosjektmål.

## Strategic coherence — strong
SM-3 er utvidet med 0 oppdiktede annonsekrav. Kutteprioriteringen (§7.6) beskytter tesen om sporbarhet eksplisitt.

## Done-ness clarity — strong
- **low** Vurderingene i SM-1 og SM-6 er fortsatt skjønn (§8.1). Det er dempet med evalueringsskjema og begrunnelse per vurdering. Uavhengig dobbeltvurdering er ikke mulig med ett gruppemedlem, og det står som begrensning. *Fix:* ingen i PRD-en. Fasiten bør gjøre forbedringsbehovene så konkrete som mulig (NFR-10).
- **low** «tydelig» i FR-6, FR-13, FR-15 og FR-22 er støttet av konkrete konsekvenser og UX-tekster. *Fix:* ikke nødvendig.

## Scope honesty — strong
Publisering er utenfor MVP uten påstand om at det er risikofritt (§7.5). Reserveplanen er låst til tid og kostnad før evalueringen (NFR-13).

## Downstream usability — strong
- **medium** Lengden (§ hele). *Fix:* hvis faglæreren fortsatt opplever dokumentet som tungt, kan §8.1 og §10.1 flyttes til egne filer med henvisning. Det er ikke gjort nå, fordi godkjent plan la dem i PRD-en.
- Skriptkontrollen viser at alle ID-er og krysshenvisninger løses. Ingen ID-er er fjernet eller lagt til, og alle ID-er i EXPERIENCE.md og DESIGN.md finnes i PRD-en.

## Shape fit — adequate
Uendret vurdering.

## Mechanical notes
- KI/AI: Faglig tekst bruker nå bare «KI». Produktnavnet og UI-tekstene er forklart i ordlisten (B-7).
- «funne» er rettet til «funnede».
- Alle FR-er har «Realiserer» eller «Støtter UJ-x». Det gjelder også FR-5, -6, -7, -20, -21 og -22, som faglæreren ikke listet opp.
- «Analyse» i ordlisten er omformulert («behandling»), så det ikke kolliderer med det nye begrepet «kjøring».

## Etter forkorting — 2026-11-27

*Avgrenset revisjon etter Syverts egen kvalitetskontroll.*

- **Downstream usability, medium (lengde): delvis løst.** PRD-en er kortet fra 8 520 til 7 764 ord. Opphavstabellen er flyttet til `oppfolging-tilbakemelding-prd.md`, og PRD §10.1 viser dit. §9.1 er kortet til ID, beslutning og henvisning. Gjentatte evalueringsregler i FR-4, FR-5, FR-8, FR-9, SM-7, NFR-8, NFR-11, NFR-13, §7.6 og ordlisten er erstattet med henvisninger til §8.1, som nå er hovedkilden. Dokumentet er fortsatt ca. 1 500 ord lengre enn før revisjonen. Det skyldes stoff faglæreren ba om (§8.1, §7.6, §7.7). Vurderingen er nå **low**.
- **Decision-readiness:** Budsjettunntaket er lukket. Evalueringen stoppes når budsjettet ikke tillater flere forsøk, og den kan da ikke erklæres bestått. Antall kjøringer kan ikke reduseres i etterkant (§8.1).
- **Done-ness:** Ingen testbare konsekvenser er fjernet. De to evalueringspunktene i FR-4 er slått sammen til ett, med samme innhold. Regelen om at forslag uten behov i fasiten ikke gir ikke bestått, er flyttet fra §8.1 til SM-6.
- **Mekanisk:** Skriptkontrollen gir ingen feil. ID-settet er identisk med HEAD. Alle henvisningene i sporingsfila løses. En feil i kolonneantallet i sporingsfilas tabell over refleksjonsspørsmål er rettet.
- **Presisering (samme dag):** Inkonsekvensen mellom budsjettstopp og separat T6 er løst i §8.1. Bare manglende T1–T5-kjøringer hindrer samlet bestått. Mangler bare T6, rapporteres T6 som ikke gjennomført eller ufullstendig, og det står at den planlagte evalueringen ikke er fullført.
