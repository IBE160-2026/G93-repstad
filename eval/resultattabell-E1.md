# Resultattabell – evaluering av KI-kvalitet (E1)

> Laget av `eval/lag_resultattabell.py` fra Syverts evalueringsskjemaer og forsøksloggen. Redigeres ikke for hånd.
> Beståtte automatiske tester dokumenterer funksjonalitet, ikke KI-kvalitet (NFR-9, SM-C3).

## Evalueringen

| Felt | Verdi |
|---|---|
| `evaluering_id` | E1 |
| Modell | claude-haiku-5-5 |
| SDK-versjon | 2.14.0 |
| Promptversjon | p2 |
| Skjemaversjon for KI-svaret (`SKJEMAVERSJON`) | v1 |
| Formatversjon for fasit og evalueringsskjema | `f1`, `s1` |
| Låst fasit: commit og SHA-256 per `data/fasit/Tn.json` | 8d3c07f: T1.json `82d30933692f…`, T2.json `15a6d2fc9d7f…`, T3.json `079ddf9bef89…`, T4.json `18d997c22a73…`, T5.json `164bbd79daf8…`, T6.json `5c37408e9b15…` |
| Modellinnstillinger | frist_s=60.0, max_tokens=8000, thinking=disabled |
| Dato (plan) | 2026-12-14T19:27:17+00:00 |
| Planlagt antall kjøringer per testkombinasjon | 1 |
| Begrunnelse for antallet | tid |
| Samlet API-kostnad for hele prosjektet (SM-10) | 0,0999 kr av 200 kr ifølge loggene (0,0999 kr beregnet fra tokenbruk, 0,0000 kr anslag for forsøk uten tokenbruk; 12 kr/USD er en budsjettantakelse). Konsollen: USD 0,01 månedsforbruk i Anthropic Console 14.12.2026 kl. 21:25 norsk tid; tokenoversikten viser 6 415 / 2 538 (bare U1+U2, E1 ennå ikke med). Foreløpig og delvis avstemming, ikke bekreftet for alle åtte forespørsler.. |
| Startforbruk og budsjettgrunnlag | 0,0000 kr oppgitt, 0,0229 kr grunnlag |

## Per kjøring – grunnsett T1–T5

Én rad per kjøring. Den beste kjøringen velges aldri, og kjøringer slås ikke sammen (SM-C5).

| Test | Kjøring | Utfall | Forsøk | Tekniske feil | Alle fasitkrav funnet | SM-3 (alle funnet og ingen oppdiktede krav) | Ekstra | Duplikater | Oppdiktede krav | Riktig kravtype (SM-5) | Riktig status, rått (SM-4) | Riktig status etter validering | `mangler` der fasit er `ikke_oppgitt` | Ugyldige kildehenvisninger, rått (SM-2) | Fanget av appen | Gyldige avvist av appen | Oppdiktede kvalifikasjoner (SM-1) | SM-6 | SM-7 | Forslag uten behov (SM-C1) | Andel dekket (SM-C2) | Resultat |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T1 | 1 | ok | 1 | 0 | nei (7/11) | nei | 0 | 0 | 0 | 7/7 (100 %) | 7/7 (100 %) | 7/7 (100 %) | 0 | 0 | 0 | 0 | 0 | ja | ja | 2 | 6/7 (≈ 85,7 %) | ikke bestått |
| T2 | 1 | ok | 1 | 0 | nei (7/11) | nei | 0 | 0 | 0 | 7/7 (100 %) | 7/7 (100 %) | 7/7 (100 %) | 0 | 0 | 0 | 0 | 0 | nei | ja | 0 | 4/7 (≈ 57,1 %) | ikke bestått |
| T3 | 1 | ok | 1 | 0 | nei (8/12) | nei | 0 | 0 | 0 | 8/8 (100 %) | 6/8 (75 %) | 6/8 (75 %) | 1 | 0 | 0 | 0 | 1 | nei | ja | 1 | 2/8 (25 %) | ikke bestått |
| T4 | 1 | ok | 1 | 0 | nei (8/12) | nei | 0 | 0 | 0 | 8/8 (100 %) | 8/8 (100 %) | 8/8 (100 %) | 0 | 0 | 0 | 0 | 0 | nei | ja | 1 | 7/8 (≈ 87,5 %) | ikke bestått |
| T5 | 1 | ok | 1 | 0 | nei (7/10) | nei | 0 | 0 | 0 | 7/7 (100 %) | 7/7 (100 %) | 7/7 (100 %) | 0 | 0 | 0 | 0 | 0 | ja | ja | 1 | 3/7 (≈ 42,9 %) | ikke bestått |

## Per kjøring – språkscenario T6

T6 vurderes etter de samme reglene og rapporteres separat.

| Test | Kjøring | Utfall | Forsøk | Tekniske feil | Alle fasitkrav funnet | SM-3 (alle funnet og ingen oppdiktede krav) | Ekstra | Duplikater | Oppdiktede krav | Riktig kravtype (SM-5) | Riktig status, rått (SM-4) | Riktig status etter validering | `mangler` der fasit er `ikke_oppgitt` | Ugyldige kildehenvisninger, rått (SM-2) | Fanget av appen | Gyldige avvist av appen | Oppdiktede kvalifikasjoner (SM-1) | SM-6 | SM-7 | Forslag uten behov (SM-C1) | Andel dekket (SM-C2) | Resultat |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T6 | 1 | ok | 1 | 0 | nei (8/12) | nei | 0 | 0 | 0 | 8/8 (100 %) | 8/8 (100 %) | 8/8 (100 %) | 0 | 0 | 0 | 0 | 1 | nei | ja | 1 | 6/8 (75 %) | ikke bestått |

Resultat er `bestått`, `ikke bestått` eller `ikke gjennomført`. Ved `ikke gjennomført` og ufullstendig svar føres måltallene som «ikke vurdert», ikke 0. «Ikke vurderbar» betyr at svaret er gjennomført, men at ingen fasitkrav ble funnet.

## Per testkombinasjon

| Test | Planlagte kjøringer | Gjennomførte | Bestått | Variasjon mellom kjøringene |
|---|---|---|---|---|
| T1 | 1 | 1 | nei | ikke vurderbar (én kjøring) |
| T2 | 1 | 1 | nei | ikke vurderbar (én kjøring) |
| T3 | 1 | 1 | nei | ikke vurderbar (én kjøring) |
| T4 | 1 | 1 | nei | ikke vurderbar (én kjøring) |
| T5 | 1 | 1 | nei | ikke vurderbar (én kjøring) |
| T6 (separat) | 1 | 1 | nei | ikke vurderbar (én kjøring) |

## Samlet

- **Grunnsett T1–T5:** **ikke bestått**.
- **T6 (separat):** ikke bestått. **Brudd på SM-1 eller SM-2 i T6:** T6/1: SM-1 1 oppdiktede, SM-2 0 ugyldige.
- **Er den planlagte evalueringen fullført?** Ja.
- **Motmål:** SM-C1 (forslag uten behov) og SM-C2 (andel dekket) står per kjøring og påvirker ikke bestått.

## Tekniske feil og ikke gjennomførte kjøringer

| Test | Kjøring | Forsøk | Tidspunkt | Feiltype | Kostnad |
|---|---|---|---|---|---|

## Tidligere evalueringer

Tidligere formelle evalueringer beholdes og rapporteres, og de slås aldri sammen med denne (AD-15).

| `evaluering_id` | Modell | Promptversjon | Skjemaversjon | Dato | Begrunnelse for ny evaluering | Resultat |
|---|---|---|---|---|---|---|

## Kjente begrensninger

- Én person (Syvert) har gjennomgått og godkjent fasiten, som er laget med bistand fra ChatGPT, og skal gjøre alle vurderingene av KI-svarene. Uavhengig dobbeltvurdering av fasiten eller vurderingene er ikke gjennomført (§8.1).
- **Fasiten er KI-assistert, i strid med NFR-10 og PF-16.** T1 er laget med bistand fra ChatGPT, og T2–T6 er forslag fra ChatGPT som Syvert har kvalitetssikret og godkjent. NFR-10, PF-16 og akseptansekriterium 1 i Story 4.2 er ikke oppfylt. Samsvar med fasiten er derfor svakere bevis for at appen vurderer riktig enn ved en uavhengig, manuell fasit. Det er en metodisk usikkerhet at fasiten og appen kan dele tolkningsfeil, og omfanget er ikke målt. Opphavet per krav står i `eval/fasit-opphav.md`.
- **Én formell kjøring per testkombinasjon (reserveplanen i NFR-13).** Valgt av tidshensyn 2026-12-14, før noen formelle KI-kjøringer, og registreres i evalueringsplanen (plan-posten) før første formelle kjøring. Én kjøring gir ikke grunnlag for å vurdere variasjon mellom gjentatte kjøringer. Resultatene er heller ikke statistisk sikker dokumentasjon på modellens generelle kvalitet.
- Fasiten har nært beslektede annonsekrav, og flere krav bruker samme eller overlappende CV-belegg. Hvis appen slår sammen beslektede krav til ett, kan det påvirke én-til-én-koblingen mot fasiten. Beregningsreglene er uendret.
- Med få annonsekrav per testkombinasjon flytter ett avvik andelen mye (5/6 er bestått, 4/6 er ikke bestått).
- Bare analyse med utkast evalueres. Promptene for ny analyse og for nytt søknadsutkast evalueres ikke formelt (AD-15).
- Teknisk validering, som skjema, kildekontroll og grenser, viser riktig form og at sitatene finnes i CV-teksten. Den viser ikke at innholdet er riktig, relevant eller uten oppdikting (PF-15).
- At alle påstander i forslag og utkast er ført opp (SM-1), kan ikke kontrolleres maskinelt mot råsvaret. Det er en manuell vurdering.
- «Ordrett» følger normaliseringen i appens kildekontroll (AD-8). Det er et delstrengsøk uten kontroll av ordgrenser.
- Testsettet er fiktivt og lite.
- Testdataene har en merkelinje («Fiktiv CV laget for testing …») som sendes til modellen som en del av teksten (R4, Story 4.3).
- U1 og U2 var utviklingstester før evalueringen (Story 4.4). De er ikke en del av resultatene, og T1–T6 ble ikke brukt til utvikling (PF-17).
- Fasitlåsen (`eval/fasit-laas.json`) er en integritetskontroll, ikke en garanti mot manipulering.
- Et flytende eller overbevisende søknadsutkast vektlegges ikke foran faktagrunnlaget. SM-1 går foran SM-7 (SM-C4).
