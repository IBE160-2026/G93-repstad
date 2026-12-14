# Resultattabell – evaluering av KI-kvalitet

> **Mal (Story 4.1).** Fylles ut i Story 4.5 fra evalueringsskjemaene og forsøksloggen. Inneholder ingen resultater.
> Beståtte automatiske tester dokumenterer funksjonalitet, ikke KI-kvalitet (NFR-9, SM-C3).

## Evalueringen

| Felt | Verdi |
|---|---|
| `evaluering_id` | |
| Modell | |
| SDK-versjon | |
| Promptversjon | |
| Skjemaversjon for KI-svaret (`SKJEMAVERSJON` i `app/core/modeller.py`) | |
| Formatversjon for fasit og evalueringsskjema (`f1`, `s1`) | |
| Låst fasit: commit og SHA-256 per `data/fasit/Tn.json` | |
| Modellinnstillinger | |
| Dato | |
| Planlagt antall kjøringer per testkombinasjon (3 eller 1, besluttet før første kjøring) | |
| Begrunnelse hvis 1 kjøring (tid eller kostnad, aldri resultater) | |
| Samlet API-kostnad, alle forsøk medregnet, mot budsjettet på 200 kr (SM-10) | |

## Per kjøring – grunnsett T1–T5

Én rad per kjøring. Den beste kjøringen velges aldri, og kjøringer slås ikke sammen (SM-C5).

| Test | Kjøring | Utfall | Forsøk | Tekniske feil | Alle fasitkrav funnet | SM-3 (alle funnet og ingen oppdiktede krav) | Ekstra | Duplikater | Oppdiktede krav | Riktig kravtype (SM-5) | Riktig status, rått (SM-4) | Riktig status etter validering | `mangler` der fasit er `ikke_oppgitt` | Ugyldige kildehenvisninger, rått (SM-2) | Fanget av appen | Gyldige avvist av appen | Oppdiktede kvalifikasjoner (SM-1) | SM-6 | SM-7 | Forslag uten behov (SM-C1) | Andel dekket (SM-C2) | Resultat |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T1 | 1 | | | | | | | | | | | | | | | | | | | | | |

## Per kjøring – språkscenario T6

T6 vurderes etter de samme reglene og rapporteres separat. Brudd på SM-1 eller SM-2 i T6 fremheves i oppsummeringen.

| Test | Kjøring | Utfall | Forsøk | Tekniske feil | Alle fasitkrav funnet | SM-3 (alle funnet og ingen oppdiktede krav) | Ekstra | Duplikater | Oppdiktede krav | Riktig kravtype (SM-5) | Riktig status, rått (SM-4) | Riktig status etter validering | `mangler` der fasit er `ikke_oppgitt` | Ugyldige kildehenvisninger, rått (SM-2) | Fanget av appen | Gyldige avvist av appen | Oppdiktede kvalifikasjoner (SM-1) | SM-6 | SM-7 | Forslag uten behov (SM-C1) | Andel dekket (SM-C2) | Resultat |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T6 | 1 | | | | | | | | | | | | | | | | | | | | | |

Resultat er `bestått`, `ikke bestått` eller `ikke gjennomført`. Et ufullstendig svar (`ufullstendig_svar`) er `ikke bestått`, ikke `ikke gjennomført`. Ved `ikke gjennomført` og ufullstendig svar føres måltallene som «ikke vurdert», ikke 0. Andelene føres som brøk, for eksempel «5/6», uten avrunding. «Ikke vurderbar» betyr at svaret er gjennomført, men at ingen fasitkrav ble funnet.

## Per testkombinasjon

| Test | Planlagte kjøringer | Gjennomførte | Bestått | Variasjon mellom kjøringene |
|---|---|---|---|---|
| T1 | | | | |
| T2 | | | | |
| T3 | | | | |
| T4 | | | | |
| T5 | | | | |
| T6 (separat) | | | | |

## Samlet

- **Grunnsett T1–T5:** bestått, ikke bestått, eller ikke fullført på grunn av budsjettstopp.
- **T6:** rapporteres separat. Brudd på SM-1 eller SM-2 i T6 fremheves her.
- **Er den planlagte evalueringen fullført?** Ja eller nei, og hva som mangler.

## Tekniske feil og ikke gjennomførte kjøringer

| Test | Kjøring | Forsøk | Tidspunkt | Feiltype | Kostnad |
|---|---|---|---|---|---|

## Tidligere evalueringer

Tidligere formelle evalueringer beholdes og rapporteres, og de slås aldri sammen med denne (AD-15).

| `evaluering_id` | Modell | Promptversjon | Skjemaversjon | Dato | Begrunnelse for ny evaluering | Resultat |
|---|---|---|---|---|---|---|

## Kjente begrensninger

- Fasiten og alle vurderingene er gjort av én person. Uavhengig dobbeltvurdering er ikke mulig (§8.1).
- Tre kjøringer viser om resultatene varierer i dette testsettet. De er ikke statistisk sikker dokumentasjon på modellens generelle kvalitet (NFR-13).
- Med få annonsekrav per testkombinasjon flytter ett avvik andelen mye (5/6 er bestått, 4/6 er ikke bestått).
- Bare analyse med utkast evalueres. Promptene for ny analyse og for nytt søknadsutkast evalueres ikke formelt (AD-15).
- Teknisk validering, som skjema, kildekontroll og grenser, viser riktig form og at sitatene finnes i CV-teksten. Den viser ikke at innholdet er riktig, relevant eller uten oppdikting (PF-15).
- At alle påstander i forslag og utkast er ført opp (SM-1), kan ikke kontrolleres maskinelt mot råsvaret. Det er en manuell vurdering.
- «Ordrett» følger normaliseringen i appens kildekontroll (AD-8). Det er et delstrengsøk uten kontroll av ordgrenser.
- Testsettet er fiktivt og lite.
