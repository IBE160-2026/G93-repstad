---
type: review-sammendrag
target: '../ARCHITECTURE-SPINE.md'
date: '2026-11-27'
reviewers: [reconcile-prd, reconcile-ux-brief, rubric, tech-currency, adversarial, sikkerhet-personvern-test]
---

# Samlet rapport fra Reviewer Gate – arkitekturen

## Hva dette er

Arkitekturen (`ARCHITECTURE-SPINE.md`) ble kontrollert av seks uavhengige reviewer-agenter 2026-11-27, hver med sin linse. De fullstendige rapportene ligger ved siden av denne fila:

| Rapport | Linse | Kritisk / høy / middels / lav |
| --- | --- | --- |
| `review-reconcile-prd.md` | Avstemming mot PRD og faglærerens tilbakemelding | 0 / 2 / 7 / 8 |
| `review-reconcile-ux-brief.md` | Avstemming mot UX-designet og Product Brief | 0 / 1 / 7 / 7 |
| `review-rubric.md` | BMADs sjekkliste for en god spine | 0 / 4 / 8 / 9 |
| `review-tech-currency.md` | Er teknologi og versjoner kontrollert mot offisielle kilder? | 0 / 2 / 4 / 7 |
| `review-adversarial.md` | Kan to deler følge alle regler og likevel ikke passe sammen? | 1 / 3 / 3 / 1 |
| `review-sikkerhet-personvern-test.md` | Sikkerhet, personvern, testbarhet, omfang | 0 / 3 / 8 / 7 |

Overlappende funn er slått sammen til **41 unike funn: 1 kritisk, 11 høye, 13 middels og 16 lave**. Alvorlighetsgraden er den høyeste en reviewer ga. Syvert vurderte den samlede rapporten og godkjente rettelsene 2026-11-27 (se `.memlog.md`). Etter rettelsene ble det kjørt lint (0 funn) og en målrettet kontroll (`review-malrettet-kontroll.md`).

**Statusverdier:** *Rettet* = endret i spine-en. *Rettet, venter dok.* = endret i spine-en; tilhørende PRD- eller UX-tekst er lagt fram og venter på godkjenning. *Utsatt* = bevisst flyttet til epic-/story-planlegging eller implementering, med ansvar, tidspunkt og lukkekriterium. *Forkastet* = vurdert og valgt bort, med begrunnelse.

## Kritisk

| # | Funn | Kilder | Status | Hvordan |
| --- | --- | --- | --- | --- |
| K1 | API-kontrakten (endepunkter, feltnavn, metadata, nullverdier) var ikke fastsatt | adversarial F1, rubrikk M2/L5, UX B1/B2 | Rettet | Ny AD-20 med modeller i `app/core/kontrakt.py`; tre nivåer holdes atskilt (KI-svarskjema, API/validert resultat, logg/demo); `/api/soknadsutkast` validerer på nytt |

## Høy

| # | Funn | Kilder | Status | Hvordan |
| --- | --- | --- | --- | --- |
| H1 | Feiltypene dekket ikke alle utfall; ingen kobling til HTTP-status; bare én feltfeil | adversarial F4, rubrikk H1, UX A1/B3/B4, PRD A6/A10/A12, sikkerhet M5, tech M3 | Rettet, venter dok. | AD-10: tabell type → HTTP → brukerhandling → nytt forsøk; nye typer; feilliste; frontend håndterer nettverksfeil, manglende respons og ugyldig JSON. Nye UX-tekster lagt fram |
| H2 | Haiku 5.5 tenker adaptivt som standard | tech H1 | Rettet | `thinking={"type":"disabled"}` eksplisitt, logges; råtekst fra tekstblokken (AD-9) |
| H3 | API-et avviser deler av Pydantic-skjemaet | tech H2, rubrikk L7 | Rettet | AD-7: `transform_schema`, Pydantic beholdes som autoritativ, test av sendt skjema |
| H4 | Testene kunne lese ekte nøkkel; mock-injeksjon uklar; TestClient avvist av TrustedHost; ingen levende-server-oppsett | sikkerhet H1/M2/M3/M4, rubrikk M5, UX A5, tech M3/L4 | Rettet | AD-19: `lag_app(konfig, kilde)`, nøkkel fjernes, `_env_file=None`, nettverksvakt, `base_url`, server i tråd, utviklingsskript i `tests/` |
| H5 | Anthropic-adapteren ble aldri testet | sikkerhet H2 | Rettet | AD-3/AD-11/AD-19: klient og frist som parametre; adaptertester med falsk klient |
| H6 | Ingen regel mot `innerHTML`; CSP ufullstendig; prompt-injeksjon ikke omtalt | sikkerhet H3/M8/L1, rubrikk L6/L8, UX C3 | Rettet | AD-18 `textContent`-regel og test; AD-13 utvidet CSP, `/docs` av; AD-3 avgrensning i prompt omtalt som risikoreduserende |
| H7 | Konfigurasjonen var utilgjengelig for `eval/`; SDK leser miljøet selv | rubrikk H3, sikkerhet 1.1 | Rettet | `app/konfig.py`; eksplisitt `api_key`/`base_url`; klient bare når nøkkel finnes |
| H8 | §8.1-regler manglet; demosvar kunne hentes fra gammel evaluering; «gyldig og fullstendig» udefinert | PRD A2/A3, rubrikk H4, adversarial F2 | Rettet | AD-15: plan-/startforbruk-/stopp-poster, nytt forsøk per feiltype, `evaluering_id`/`formell`; AD-16: utvalg fra aktiv formell evaluering; AD-4 definerer gyldig og fullstendig |
| H9 | Utviklingskostnader ble ikke registrert; kurs og overslag manglet | PRD A1/A11, rubrikk M7, tech L6 | Rettet | B1: konsollen som kilde, startpost; 12 kr/USD som antakelse; overslag og usikkerheter i Stack |
| H10 | CRLF/tegnkoding på Windows bryter SHA-256 og demo; plattformer udefinert | rubrikk H2/M8, adversarial F2 | Rettet | `.gitattributes`, UTF-8, hash over UTF-8-bytes, CRLF-test; støttede plattformer oppgitt |
| H11 | Frontend-tilstandens form og eierskap var ikke fastsatt | adversarial F3, UX A3/L2/L3/C2, rubrikk L4 | Rettet | AD-18: fast tilstandsform, eierskap per handling; AD-6: `med_utkast` fra tilstand, `analysert_input` bare ved suksess |

## Middels

| # | Funn | Kilder | Status | Hvordan |
| --- | --- | --- | --- | --- |
| M1 | «Prøv igjen» (AD-11) motsa AD-6 | PRD B1, UX A2, rubrikk M3, adversarial | Rettet, venter dok. | AD-11: gjentar samme handling med egen input-regel; presisering av UX-tilstand E1 lagt fram |
| M2 | POST fra andre nettsider kunne utløse betalte kall | sikkerhet M1/L4 | Rettet | AD-13: Content-Type før parsing, Origin, `Sec-Fetch-Site`; AD-2: `no-store`, `autocomplete="off"` |
| M3 | Plassering av `kjor_analyse`/`vis_lagret` og asynkron port uklar | rubrikk M1 | Rettet | AD-4 og sekvensdiagram oppdatert; porten er asynkron (AD-3) |
| M4 | Ingen håndhevelse av prompt-/skjemaversjon | adversarial F6, rubrikk M6 | Rettet | AD-7: versjonskonstanter og hash-test |
| M5 | Testkombinasjonene hadde to eiere | adversarial F7, UX B1 | Rettet | AD-17: `testkombinasjoner.json` eneste kilde, med `tittel` |
| M6 | Testkombinasjon uten gyldig svar var ikke håndtert | PRD A4, sikkerhet M6 | Rettet, venter dok. | AD-16 og `lagret_svar_mangler`; FR-15 ikke oppfylt og rapporteres. PRD- og UX-tekst lagt fram |
| M7 | `stop_reason` hadde flere verdier | tech M2 | Rettet | AD-4: hvitliste, bare `end_turn` |
| M8 | httpx-raden var feil | tech M1 | Rettet | `httpx2` 2.16.2 eksplisitt |
| M9 | Personvern: FR-22-tekst vs. leverandørtabell; manglende kilder | UX C1, tech M4, sikkerhet L5, PRD A9 | Rettet | Leverandørdetaljer bare i README; personvernboksen uendret; kilder, structured-outputs-kilden og kontoavhengighet i tabellen |
| M10 | Arbeidsmengde ikke koblet til kuttelisten | PRD D1, sikkerhet M7/4.1 | Utsatt | Overlevering: spike før E1 (Syvert), vertikal skive først, tabell over beskyttet/forenklet i epic-planleggingen |
| M11 | To promptvarianter evalueres aldri | PRD A5 | Rettet (dokumentert) / utsatt (README) | AD-15 og Deferred oppgir begrensningen; README i E6 |
| M12 | Format for fasit og evalueringsskjema ikke fastsatt | PRD A7 | Utsatt | Første story i E6, før fasiten lages |
| M13 | Mellomromssettet bredere enn FR-6; grenser og telling ikke låst i frontend | rubrikk M4/L3, PRD B2, adversarial F8, UX L1 | Rettet | B4: eget sett for kildekontroll (AD-8), bredt sett bare til trimming (AD-14); grenser via `/api/status`; `Array.from(s).length`; felles testvektorer |

## Lav

| # | Funn | Kilder | Status | Hvordan |
| --- | --- | --- | --- | --- |
| L1 | Om kildehenvisning vises som KI-tekst eller CV-utdrag | PRD A8 | Rettet | AD-8: KI-ens bekreftede tekst |
| L2 | `cv_grunnlag` gjør svaret ugyldig når tomt | PRD C1 | Rettet | AD-7: dokumentert som bevisst avveining |
| L3 | Id-format og rekkefølge | adversarial F8 | Rettet | AD-7: mønster og rekkefølgeregel |
| L4 | Innhold kunne logges i nettleserens konsoll | UX L4 | Rettet | AD-2 |
| L5 | «E2» betydde både epic og UX-tilstand | rubrikk L1 | Rettet | Innledning og AD-5 bruker «UX-tilstand E2» |
| L6 | Hull i koblingen epics–AD-er; ingen eier av skjelettet | rubrikk L2 | Rettet | Epic-tabellen utvidet; første story i E1 eier skjelettet |
| L7 | Opphavstabell for arkitekturtall mangler | PRD D2 | Utsatt | Overlevering: før refleksjonsrapporten |
| L8 | Småting: `sources`, memlog-status, «byte for byte» | rubrikk L9, PRD-merknad | Rettet | `sources` utvidet, «tegn for tegn», memlog-poster lukket |
| L9 | OpenAI-reserven ikke kontrollert | tech L7 | Rettet (dokumentert) | Stack: må kontrolleres på nytt før bruk |
| L10 | Statiske filer: monteringsrekkefølge og negative tester | sikkerhet L2 | Rettet | AD-13 og AD-19 |
| L11 | Loggtester: httpcore2, `capfd`, `raise_server_exceptions` | tech L3, sikkerhet L6 | Rettet | AD-12 |
| L12 | Lokal uv er eldre enn oppgitt | tech L1 | Rettet / utsatt | Stack: `required-version`; `uv self update` i spiken |
| L13 | Pakkeoppsett for `uv run cv-assistent` | tech L2 | Utsatt | Spiken før E1 |
| L14 | FastAPI endres raskt | tech L5 | Rettet | Stack: ingen oppgradering uten at testene kjøres |
| L15 | Installasjon: Chromium-melding, `.env` fra prosjektroten, asynkrone tester | sikkerhet L7 | Rettet / utsatt | AD-3 og kildetre; anyio-valg i spiken |
| L16 | Utenfor spine-en: PRD FR-8 Notes, FR-1/FR-2 tomt felt, infolinjen i FR-11 | rubrikk L9, PRD-merknad, PRD C3 | Rettet, venter dok. | FR-8 Notes lagt fram; FR-1/FR-2 løst i AD-14 uten PRD-endring; FR-11-linje lagt fram som valgfri |

## Forkastede delforslag

| Forslag | Kilde | Begrunnelse |
| --- | --- | --- |
| Øyeblikksbilde-test av OpenAPI-skjemaet | adversarial F1 | Ekstra kompleksitet; kontraktmodellene i `kontrakt.py` brukt som `response_model` og testet direkte gir samme vern |
| `pytest-socket` som ny avhengighet | sikkerhet M3 | En egen nettverksvakt i `conftest.py` dekker behovet uten ny avhengighet og uten å knekke asyncio |
| Eget injeksjonsscenario i evalueringen | sikkerhet 1.5 | Utvidelse av omfanget; dekkes av mocktest og dokumentert begrensning |
| Endre personvernboksen i UX | UX C1 (alternativ 2) | Leverandørdetaljer står i README; godkjent UX-tekst beholdes |
| Deaktivere «Generer nytt søknadsutkast» når feltene er endret | tidligere valg 4 | Endrer godkjent atferd; informasjonslinjen er valgt i stedet |

## Til refleksjonsrapporten og muntlig eksamen

- Den viktigste lærdommen fra gjennomgangen er at arkitekturen var sterk på *regler for oppførsel*, men svak på *delte dataformer*. Én kritisk og flere høye funn handlet om at deler som bygges hver for seg, kunne følge alle regler og likevel ikke passe sammen.
- Tre forutsetninger om teknologien var feil og ble bare oppdaget fordi en reviewer kontrollerte dem mot offisielle kilder: adaptiv tenking på som standard, skjemabegrensninger i API-et og `httpx2` i testklienten.
- Flere forslag fra KI-reviewerne ble vurdert og forkastet eller avgrenset (tabellen over), og evalueringsreglene i §8.1 ble ikke svekket.
- Usikre personvernvilkår er fortsatt merket som uavklarte i stedet for å bli framstilt som fakta.

## Målrettet kontroll etter rettelsene

`review-malrettet-kontroll.md`: 53 av 56 kontrollerte enkeltfunn fra de seks rapportene var løst og 3 delvis løst. Ingen kritiske eller høye funn gjenstår, og alle mermaid-diagrammene er gyldige. Tre nye funn med middels alvorlighet ble rettet i spine-en som presiseringer:

| # | Funn | Status | Hvordan |
| --- | --- | --- | --- |
| N1 | «Aktiv evaluering» var udefinert når flere formelle evalueringer har samme oppsett | Rettet | AD-15: siste `plan`-post; ny evaluering med samme oppsett krever begrunnet beslutning og kan ikke redusere kjøringer eller erstatte et dårligere resultat |
| N2 | «Høyst tre nye forsøk» kunne leses som fire; `tjenestefeil` er ikke nevnt i §8.1 | Rettet, venter dok. | AD-15: tre forsøk i alt; presisering av PRD §8.1 lagt fram |
| N3 | Uklart hva T1–T6-testen gjør når en demofil mangler med vilje | Rettet | AD-16: `mangler.json`; testen feiler bare ved udokumentert mangel og viser dokumentert mangel som advarsel |

## Sluttstatus 2026-11-27

Syvert godkjente PRD-rettelsene P1–P5, UX-rettelsene U1–U4 og N1–N3 med presiseringer. Rettelsene er gjennomført, og funnene som sto som «Rettet, venter dok.» (H1, M1, M6, L16, N2), er nå **rettet**. Personvernboksen i UX er uendret; DESIGN.md trengte ingen flere endringer.

| Status | Antall av 41 | Funn |
| --- | --- | --- |
| Rettet | 34 | K1, H1–H11, M1–M9, M13, L1–L6, L8–L11, L14, L16 |
| Delvis rettet, resten utsatt | 3 | M11, L12, L15 |
| Utsatt med ansvar, tidspunkt og lukkekriterium | 4 | M10, M12, L7, L13 |
| Forkastet | 0 | (fem delforslag forkastet, se over) |

N1–N3 er rettet og godkjent: ny formell evaluering krever Syverts godkjenning; budsjettet på 200 kr gjelder hele prosjektet og nullstilles aldri; høyst tre forsøk i alt per kjøring; `mangler.json` skiller integritetskontroll fra oppfyllelse av FR-15.

**Avgrenset sluttkontroll** (`review-sluttkontroll.md`): godkjent, ingen kritiske eller høye funn. Av fem mindre funn var to falske (memlog-postene ble skrevet samtidig med kontrollen og er verifisert), og tre er rettet: en utdatert antakelse om §8.1, listen over handlinger som endrer `utkast` i AD-18, og `mangler.json` i kildetreet / FR-15 i AD-10. Lint: 0 funn. Spine-en har status `final`.
