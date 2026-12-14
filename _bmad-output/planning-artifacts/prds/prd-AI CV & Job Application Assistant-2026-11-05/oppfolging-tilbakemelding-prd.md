# Oppfølging av tilbakemeldingen på PRD-en

| | |
|---|---|
| **Tilbakemelding** | `tilbakemelding-prd.md` (faglærer, 2026-11-12). Fila er ikke endret. |
| **Revidert PRD** | `prd.md`, revidert 2026-11-27 |
| **Beslutninger** | `.memlog.md` (oppføringer 2026-11-27) og PRD §9.1 |

Status: **fulgt opp** · **overført** (til en senere fase, med eier) · **ikke fulgt** (med begrunnelse).

## Viktigste forbedringer (§4 i tilbakemeldingen)

| Punkt | Hva vi gjorde | Hvor i PRD-en | Status |
|---|---|---|---|
| 4.1 Bestått-regelen må avgjøres nå | Bestått-reglene er låst for kjøring, testkombinasjon og samlet evaluering. Kravtype-terskelen er satt til 80 %. Status måles på rått KI-svar. Vi har lagt til koblingsregler for funnede, sammenslåtte, oppsplittede, dupliserte, ekstra og oppdiktede annonsekrav, regler for nevner lik 0, høyst tre forsøk ved tekniske feil og stopp når budsjettet ikke tillater flere forsøk. §8.1 er hovedkilden for reglene. §9 spm. 1–3 er flyttet til beslutninger. *Avvik fra faglærerens eksempel:* SM-6 og SM-7 er også bestått-kriterier, slik briefens sjekkliste (punkt 5 og 6) krever. Oppdiktede annonsekrav gir ikke bestått (B-6). | §8, §8.1, FR-4, FR-5, SM-3–SM-5, NFR-11, §9.1 B-1–B-3, B-6 | Fulgt opp |
| 4.2 Hvor kjører vanlig modus, og hvem betaler? | Appen kjøres lokalt, og vanlig modus krever egen API-nøkkel. Offentlig drift er utenfor scope. Budsjettet gjelder bare gruppens utvikling og evaluering. Tillater ikke budsjettet flere forsøk under evalueringen, stoppes den. Mangler kjøringer av T1–T5, kan samlet bestått ikke erklæres. Mangler bare T6, gjelder samlet bestått for T1–T5, og T6 rapporteres som ikke gjennomført eller ufullstendig. | §5.4 Kjøremodell, UJ-1, NFR-8, §7.5, §8.1, §9.1 B-4, B-5 | Fulgt opp |
| 4.3 Gjør «forståelig» og «relevant» testbart | FR-2 og FR-3: meldingen oppgir feltet, grensen og lengden, og sier at ingenting er sendt. FR-19 og FR-11: meldingen oppgir feiltypen, sier at innholdet er beholdt og har «prøv igjen». FR-18 følger UX-tilstand E2: teksten blir ikke med til demomodus. «Relevant» i FR-8 og SM-6 er definert med tre kriterier. «Gjelder riktig stilling» (SM-7) betyr at stillingstittelen er nevnt. «Forståelig» er fjernet fra UJ-ene og ordlisten. | FR-2, FR-3, FR-8, FR-11, FR-18, FR-19, SM-6, SM-7, §2.3, §3 | Fulgt opp |
| 4.4 Lengde og prioritering for epics | Hver NFR er tagget `[app]`, `[leveranse]` eller `[prosess]`. Ny tabell FR/NFR → epic-kandidat. Reserveplanen er uttalt og låst til tid og kostnad før første evalueringskjøring (§8.1, NFR-13). *Lengde:* PRD-en var ca. 6 200 ord før revisjonen. Etter første revisjon var den ca. 8 500 ord, og etter forkortingen er den ca. 7 800. Opphavstabellen er flyttet til denne fila, §9.1 er kortet ned, og gjentatte evalueringsregler er erstattet med henvisninger til §8.1. Netto vekst på ca. 1 600 ord skyldes reglene i §8.1, kuttelisten og epic-tabellen, som tilbakemeldingen selv ba om. | §5 (tagger), §7.6, §7.7, §8.1, NFR-13 | Fulgt opp (lengde: delvis) |
| 4.5 Rydd bort utkasttekst før «final» | Arbeidsnotatene i §2.3 er fjernet, og hver linje har FR-henvisning. Statusen var `draft` under revisjonen og settes til `final` først etter kvalitetssikringen. | §2.3, frontmatter | Fulgt opp |

## Mekaniske funn (§5)

| Funn | Hva vi gjorde | Status |
|---|---|---|
| ID-er og krysshenvisninger | Alle ID-er og krysshenvisninger er kontrollert med skript, ikke stikkprøver. Ingen brudd. | Fulgt opp |
| «funne» → «funnede»; blanding av «KI-svar» og «AI-tjeneste» | «funnede» er brukt overalt. Faglig tekst bruker bare «KI». Produktnavnet og UI-tekstene er forklart i ordlisten (B-7). | Fulgt opp |
| FR-3, FR-8, FR-9, FR-11 og FR-19 mangler «Realiserer UJ-x» | Lagt til. Ved full kontroll fant vi at også FR-5, -6, -7, -20, -21 og -22 manglet det, og de er rettet. | Fulgt opp |
| Ingen inline `[ASSUMPTION]`; åpne punkter samlet i §9 | Uendret. §9 har nå fire åpne spørsmål, alle med eier og fase. | Fulgt opp |

## Før dere går videre (§6)

| Punkt | Status |
|---|---|
| Må avklares: bestått-regel og kravtype-terskel (spm. 1–3) | Fulgt opp: §8.1, B-1–B-3 |
| Må avklares: kjøremodell og budsjett (spm. 4) | Fulgt opp: §5.4, B-4, B-5 |
| Må avklares: valg av KI-tjeneste (spm. 5) | Overført til arkitekturfasen (§9 spm. 5), som tilbakemeldingen sier |
| Kan vente: lengdegrenser (spm. 6) | Overført til arkitektur og implementering, når testdata og modell finnes |
| Kan vente: brukerutprøving (spm. 7) | Overført til tiden etter at MVP-en virker |
| Kan vente: tilleggsmål (§7.3) | Uendret. Står først på kuttelisten (§7.6). |

## Refleksjonsspørsmål (§7)

| Spørsmål | Hva vi gjorde | Hvor | Status |
|---|---|---|---|
| 1. Hvilke tall har dere selv begrunnet, og hvilke kom fra KI? | Vi har laget en tabell over opphavet til alle tall og terskler. Den viser hvem som foreslo hvert tall og hvem som besluttet, med kilde, dato og hvordan tallet kontrolleres. Opphavet er sjekket mot beslutningslogger, sesjonslogger og samtaleloggen fra PRD-økten. Fem tall kom fra KI som antakelser og ble godkjent som foreløpige. Budsjettet og kontrastmålene kom fra gruppen. | Seksjonen «Opphav til tall og terskler» nedenfor. PRD §10.1 viser hit. | Fulgt opp. Drøftes videre i refleksjonsrapporten. |
| 2. Hva kuttes først, og hvordan sikres sporbarhetstesen? | Vi har laget en kutteliste med rekkefølge og konsekvens, og en liste over det som er beskyttet. Kriteriet er at et kutt ikke svekker tesen. | §7.6, §8.1, NFR-13 | Fulgt opp |

## Opphav til tall og terskler

*Flyttet hit fra PRD §10.1 2026-11-27 for å korte ned PRD-en. Innholdet er uendret. §- og ID-henvisninger (FR, NFR, SM, B) gjelder `prd.md`.*

Tabellen viser hvem som først foreslo hvert tall, og hvem som besluttet det. Beslutningsloggene (`.memlog.md`) registrerer hva som ble godkjent, men ikke hvem som foreslo det. Opphavet er derfor kontrollert mot samtaleloggen fra PRD-økten 2026-11-05. Det er en lokal Claude Code-logg som ikke ligger i repoet. Bare opphav og dato er hentet derfra. «KI» betyr KI-assistenten (Claude) som ble brukt i arbeidet. Opphav som ikke kan bekreftes, er merket.

| Tall eller terskel | Først foreslått av | Besluttet | Kilde | Hvordan det kontrolleres |
|---|---|---|---|---|
| 5 fiktive CV-er, 5 stillingsannonser, T1–T5 | Faglærer (eksempel, 2026-10-06). Gruppen fastsatte antallet 2026-11-05. | Gruppen, 2026-11-05 | `tilbakemelding-product-brief.md`; samtalelogg 2026-11-05 | Lite testsett. Gir ikke generell dokumentasjon av KI-kvalitet (§1). |
| T6 som sjette testkombinasjon | KI (spørsmål om språkscenarioet skulle bli egen kombinasjon) | Gruppen, 2026-11-05 | Samtalelogg 2026-11-05; `.memlog.md` | Rapporteres separat (B-3). |
| Sjekkliste med seks punkter og bestått-regel i briefen | KI (utkast til revidert brief, etter gruppens krav om sjekkliste og tydelige bestått-kriterier) | Gruppen, 2026-11-05, med justeringer | Samtalelogg 2026-11-05; sesjonslogg 999 | Videreført og presisert i §8.1. |
| 80 % riktig status | KI (samme utkast) | Gruppen, 2026-11-05, avgrenset til statusklassifisering | Samtalelogg 2026-11-05; sesjonslogg 999 | Pragmatisk prosjektmål, ikke validert. Små tall per kombinasjon (§8.1). |
| 80 % riktig kravtype | KI (merket som antakelse i PRD-utkastet 2026-11-05). Gruppen holdt den åpen. Faglærer foreslo 80 % 2026-11-12. | Gruppen, 2026-11-27 (B-1) | Samtalelogg 2026-11-05; `.memlog.md`; `tilbakemelding-prd.md` 4.1 | Som over. |
| 300 og 200 tegn minimum | KI (merket som antakelse i FR-utkastet) | Gruppen, 2026-11-05, som foreløpige | Samtalelogg 2026-11-05; `.memlog.md` | Mot testdataene, også CV5 (FR-2, §9 spm. 6). |
| 15 000 tegn maksimum | KI (merket som antakelse i FR-utkastet) | Gruppen, 2026-11-05, som foreløpig | Samtalelogg 2026-11-05; `.memlog.md` | Mot modell og kostnad (§9 spm. 6). |
| 60 sekunder tidsavbrudd | KI (merket som antakelse i NFR-utkastet) | Gruppen, 2026-11-05, som foreløpig | Samtalelogg 2026-11-05; `.memlog.md` | Mot målte svartider ved manuell prøving. |
| 200 kr budsjett | Gruppen. KI spurte åpent om et tak. | Gruppen, 2026-11-05; bekreftet og avgrenset 2026-11-27 (B-4) | Samtalelogg 2026-11-05; `.memlog.md` | Kostnadsoverslag (NFR-8) og SM-10. |
| 3 kjøringer per testkombinasjon | KI (la fram én og tre kjøringer som alternativer) | Gruppen, 2026-11-05, med reserveplan | Samtalelogg 2026-11-05; `.memlog.md` | Viser bare variasjon, ikke statistisk sikkerhet (NFR-13). |
| Kontrast 4,5:1 og 3:1 | Gruppen, etter et funn i KI-rubrikksjekken om at kontrastkravet manglet målbar grense. Verdiene tilsvarer kontrastgrensene i WCAG 2.1 AA. | Gruppen, 2026-11-05 | Samtalelogg 2026-11-05; `review-rubric.md`; `.memlog.md` | Kontrastverktøy (NFR-20). Kontrollert i DESIGN.md. |
| Høyst 3 forsøk per kjøring ved tekniske feil | KI, etter at gruppen ba om et maksimum | Gruppen, 2026-11-27 | `.memlog.md` | Forsøk og kostnad loggføres (§8.1). |
| 0 oppdiktede annonsekrav | Gruppen, mot KI-forslaget om å bare rapportere | Gruppen, 2026-11-27 (B-6) | `.memlog.md` | Del av SM-3. |

Tall som ble innført eller endret i arkitekturen og implementeringen, står i [`opphav-og-kildemateriale-5-3.md`](../../../implementation-artifacts/opphav-og-kildemateriale-5-3.md) (Story 5.3, U-9).

Opphav som ikke kan bekreftes: ingen av tallene over. Tall som ikke står i tabellen (for eksempel antall felt eller seksjoner), er ikke terskler og er ikke kontrollert.

## Ny informasjon fra faglærer (etter tilbakemeldingen)

| Informasjon | Hva vi gjorde | Hvor |
|---|---|---|
| Lokal kjøring er nok, og Vercel er valgfritt | Lokal kjøring er hovedmodellen. Publisering er en senere mulighet uten garantier. | §5.4, §7.5, B-5 |
| README må beskrive kjøring og API-nøkler | NFR-15 krever en tabell over miljøvariabler og API-nøkler i README. | NFR-15 |
| 70 % kode og funksjonalitet, 30 % refleksjonsrapport | Leveransene er listet, med refleksjonsrapporten og kildematerialet til den. | §7.1 |

## Kontroll mot andre dokumenter

Endringene er kontrollert mot Product Brief, DESIGN.md og EXPERIENCE.md. Ingen av dem trengte endringer.
- FR-18 er formulert slik at den samsvarer med UX-tilstand E2.
- At forslagstypen er obligatorisk (FR-8), skal samkjøres med UX-reservevisningen i arkitekturfasen før implementering (§9 spm. 8).
- Bestått-reglene følger briefens sjekkliste for T1–T5. T6 og overføringen av punkt 6 (redigere og kopiere) til automatiske tester er begrunnet i PRD-en.
