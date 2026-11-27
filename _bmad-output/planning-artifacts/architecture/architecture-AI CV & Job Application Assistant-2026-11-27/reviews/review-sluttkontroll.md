# Sluttkontroll – ARCHITECTURE-SPINE.md

Dato: 2026-11-27. Avgrenset kontroll av åtte punkter, ikke full gjennomgang. Grunnlag: spine, arkitektur-memlog, PRD og EXPERIENCE.md/DESIGN.md slik de står nå, med endringene i `git diff`.

**Konklusjon:** Godkjent. Ingen kritiske eller høye funn. Tre middels funn gjelder sporbarhet i memlog og en utdatert setning, og to lave funn gjelder presisering. Alle kan rettes med små tekstendringer.

## Resultat per punkt

| # | Punkt | Resultat | Merknad / rettelse |
| --- | --- | --- | --- |
| 1 | AD-18 manuell redigering | OK (lav merknad) | `redigerUtkast(tekst)` er en eksplisitt handling i `state.js` og endrer bare `utkast.tekst`, i tråd med FR-9. Lav: «bare tre handlinger» stemmer ikke helt, fordi visning av lagret svar og modusbytte også endrer `utkast`. **Rettelse:** list opp «vis lagret svar» og «modusbytte (tømmer)» som tillatte handlinger. |
| 2 | AD-14/AD-7/AD-20 grenser 100 krav / 1 000 tegn | OK | Det er de samme konstantene i `app/core`. Et KI-svar som overskrider dem, blir `ufullstendig_svar` og aldri en validert kravanalyse. `/api/soknadsutkast` får `analysert_input`, som allerede har bestått samme lengdekontroll. Verifiseringen (måling i spiken og implementeringen, justering før låsing) står i AD-14 og i tabellen over hva som er dokumentert og hva som bekreftes i implementeringen. |
| 3 | AD-7/AD-8 dekket krav uten kildehenvisning | OK | `kildehenvisning` er unntatt fra kravet om innhold i tekstfelt. Et dekket krav uten eller med tom kildehenvisning nedgraderes i kildekontrollen til `ikke_oppgitt` med `kildehenvisning_ubekreftet`, og hele svaret avvises ikke. Dette stemmer med FR-6 og med SM-2 i PRD §8.1 (telles som ugyldig kildehenvisning i råsvaret). |
| 4 | Kostnad og budsjett | OK | Tallene kalles «konservative estimater, ikke garanterte øvre grenser». Budsjettet på 200 kr gjelder hele prosjektet og nullstilles aldri. Tidligere evalueringer ligger i `startforbruk` og «legges ikke til på nytt». |
| 5 | N1/N2/N3 mot memlog og §8.1 | Delvis (middels) | Innholdet stemmer: høyst tre forsøk i alt, ny formell evaluering krever Syverts godkjenning, `mangler.json` brukes, og FR-15 rapporteres som ikke oppfylt. Det stemmer også med B2/B3 i memlog og med PRD §8.1/FR-15. Men memlog har bare coach-posten «til Syverts bekreftelse» (linje 84) og ingen `(by user)`-post som bekrefter N1–N3. I tillegg sier «Foreløpige antakelser» at §8.1-presiseringen om `tjenestefeil` er «lagt fram for godkjenning», mens PRD §8.1 allerede er endret. **Rettelse:** før en `(decision) (by user)`-post for N1–N3 og §8.1-presiseringen, og skriv om antakelsen til «godkjent og innarbeidet i PRD §8.1». |
| 6 | Konsistens mellom AD-20, AD-10, AD-18, diagrammer, kildetre og UX-feiltekster | OK (lav merknad) | Alle feiltyper har en UX-tekst eller en uttrykkelig kobling til en: `tjenestefeil`, `intern_feil` (og `ugyldig_foresporsel` og ukjent type via `intern_feil`), `server_utilgjengelig`, `lagret_svar_mangler` og `lagret_svar_ugyldig`. Teksten for `lagret_svar_ugyldig` («fila ikke bestod kontrollen») er generell og dekker både integritetsfeil og strukturfeil. Feltet `Testkombinasjon.tilgjengelig` passer til merkingen «Ikke tilgjengelig», og `feil.omrade` passer til seksjon 1 og 4. Mermaid-diagrammene stemmer. Lav: kildetreet nevner ikke `mangler.json` under `data/lagrede-svar/`, og AD-10 har ikke FR-15 i Binds. **Rettelse:** legg til `mangler.json` i kildetreet og FR-15 i Binds for AD-10. |
| 7 | PRD- og UX-endringene | OK innholdsmessig (middels sporbarhet) | Endringene i FR-6, FR-8 Notes, FR-11, FR-15, ordlisten, §8.1 og §9/§9.1 (B-8, B-9) og i UX-feiltabellene, E1, testkombinasjonslisten og sporingsradene stemmer med spine. De endrer ingen krav-ID-er eller terskler og utvider ikke scope (B-8 og B-9 er nye beslutnings-ID-er, ikke krav-ID-er). Men PRD-memlog dokumenterer ikke endringene i FR-8 Notes, FR-11, FR-15, ordlisten og §8.1 om serverfeil. UX-memlog sier «Ingen andre UX-endringer», selv om de nye feilradene, feilmeldingene i demomodus, endringene i testkombinasjonslisten og E1 og sporingsradene for FR-15/FR-19 er lagt til senere. **Rettelse:** før en `(change) (by user)`-post i hver memlog. |
| 8 | Seksjonen «Dokumentert nå eller bekreftet først i implementeringen» | OK | Seksjonen finnes og deler sakene fornuftig i tre kolonner: spike, implementering og tester, og evaluering. Den stemmer med Overlevering-tabellen og AD-14. |

## Funn etter alvorlighetsgrad

- **Kritisk:** ingen.
- **Høy:** ingen.
- **Middels:**
  - M-a: Arkitektur-memlog mangler en `(by user)`-post som bekrefter N1–N3 (punkt 5).
  - M-b: Antakelsen om §8.1-presiseringen er utdatert, siden PRD allerede er endret (punkt 5).
  - M-c: PRD- og UX-memlog dokumenterer ikke de siste dokumentendringene. UX-memlog sier i tillegg «Ingen andre UX-endringer» (punkt 7).
- **Lav:**
  - L-a: AD-18 sier «bare tre handlinger», men visning av lagret svar og modusbytte endrer også `utkast` (punkt 1).
  - L-b: `mangler.json` mangler i kildetreet, og FR-15 mangler i Binds for AD-10 (punkt 6).
