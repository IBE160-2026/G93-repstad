# Manuell røyktest med ekte API-nøkkel (Story 5.4)

**Dato:** 2026-12-15, omtrent kl. 00:48–01:03 · **Utført av:** Syvert (manuelt i Chrome på macOS) · **Kodeversjon:** `28ac28b` · **Modell:** `claude-haiku-5-5` · **Promptversjon:** `p2` · **Spesifikasjon:** [spec-5-4](spec-5-4-manuell-royktest-med-ekte-api-nokkel.md)

> **Røyktesten er ikke en del av evalueringen og dokumenterer ikke KI-kvalitet.** Den viser bare at vanlig modus fungerer fra nettleseren med en ekte nøkkel. Svarene er ikke vurdert faglig, og de er ikke lagret i forsøksloggene. Resultatene fra den formelle evalueringen (E1) står uendret i `eval/resultattabell-E1.md`.

## Oppsett

- **Data:** utviklingseksempelet U1 (`data/utviklingseksempler/U1-CV.txt` og `U1-A.txt`). Det er fiktivt, og det er ikke T1–T6.
- **Gyldig nøkkel:** appen ble startet med `uv run cv-assistent` og den vanlige `.env`. Claude har verken lest nøkkelen eller `.env`.
- **Ugyldig nøkkel:** appen ble startet med `ANTHROPIC_API_KEY=ugyldig-plassholder uv run cv-assistent`. Miljøvariabelen var midlertidig, og `.env` ble ikke endret.
- **Godkjenning:** Syvert godkjente på forhånd høyst fire API-forsøk, tre med gyldig og ett med ugyldig nøkkel. Ingen forsøk ble gjentatt automatisk, og det ble ikke gjort flere kall.
- **Kallene** gikk fra nettleseren gjennom appen, ikke gjennom evalueringsskriptene. De står derfor ikke i `eval/logg/`.

## Resultat

Resultatene nedenfor bygger på Syverts manuelle bekreftelser. De er ikke gjentatt av Codex.

| # | Steg | Hva som ble kontrollert | Resultat |
|---|---|---|---|
| 1 | Analyse (API-forsøk 1) | Kravanalysen viste 8 krav: 4 skal-krav og 4 ønskede kvalifikasjoner. 6 var dekket med synlig kildehenvisning, 2 hadde status «Ikke oppgitt». 2 CV-forslag og et norsk søknadsutkast ble vist. Ingen feilmeldinger | Bestått |
| 2 | Ny analyse (API-forsøk 2) | Syvert la til «Dette er en manuell røyktest.» i utkastet, endret annonseteksten og analyserte på nytt. Nye forslag ble vist. Utkastet og endringen sto igjen, med merket «Basert på forrige analyse» (FR-9, FR-10) | Bestått |
| 3 | Nytt søknadsutkast (API-forsøk 3) | Syvert bekreftet eksplisitt erstatning av det redigerte utkastet før det nye utkastet ble generert (FR-11) | Bestått |
| 4 | Redigering og kopiering (ingen kall) | Syvert la til `RØYKTEST-REDIGERT` i det nye utkastet og kopierte det. Markøren ble funnet på utklippstavlen med `pbpaste` og `grep`. Hele teksten ble ikke sammenlignet | Bestått |
| 5 | Ugyldig nøkkel (API-forsøk 4) | Syvert bekreftet en feilmelding ved ugyldig nøkkel. Eksakt E2-kode og leverandørrespons ble ikke uavhengig kontrollert. «Gå til demomodus» byttet til demomodus, alle seks testkombinasjoner ble vist, og den innlimte CV- og annonseteksten var fjernet (FR-18) | Bestått |

**Dokumentasjon:** Syvert tok skjermbilder av steg 1, 2 og 5 (overgangen til demomodus). Skjermbildene er ikke lagt i repoet og er ikke kontrollert av Codex. De omtalte skjermbildene dokumenterer ikke alene alle handlingene. Feilmeldingen og valget «Gå til demomodus» bygger på Syverts manuelle bekreftelse, ikke en uavhengig kontroll av eksakt E2-kode eller leverandørrespons.

**Ikke prøvd manuelt:** «Lukk» ved E2. Syvert valgte «Gå til demomodus» i det ene godkjente forsøket med ugyldig nøkkel. Det ble ikke gjort et nytt API-forsøk for å prøve «Lukk». «Lukk» er dekket av de automatiske nettlesertestene med mock-port.

**Avgrensning:** steg 1 er en funksjonell kontroll, ikke en ny vurdering av kvaliteten. Antall krav og om kildehenvisningene var faglig riktige, er ikke vurdert. At kildehenvisningene var synlige, betyr bare at appens kildekontroll godtok dem (AD-8).

## Kostnad og konsoll

**Konsollen før røyktesten** (lest av Syvert 2026-12-15 kl. 00:45):
- 27 755 input-tokens og 11 107 output-tokens
- 0 nettsøk, modell Haiku 5.5
- månedsforbruk 0,01 USD og kredittsaldo 5,00 USD
- automatisk påfylling av, forbruksgrense 500 USD per måned
- oversikten sist oppdatert 2026-12-14 kl. 23:02 UTC

**Oppdatert avstemming av tokenforbruket:** Syverts konsollavlesning 15.12.2026 kl. 07:35 viste at oversikten sist var oppdatert kl. 07:06 CET. Før røyktesten stemte tokenantallet med de lokale loggene for U1, U2 og E1:
- `eval/logg/utvikling.jsonl` (U1 og U2): 6 415 input og 2 538 output
- `eval/logg/forsok.jsonl` (E1): 21 340 input og 8 569 output
- til sammen 27 755 input og 11 107 output

**Det fakturerte beløpet er ikke verifisert.** Konsollen viser beløpene avrundet til hele cent.

**Ny konsollavlesning etter røyktesten:** siste 30 dager viste 36 697 input-tokens og 13 860 output-tokens. Differansen fra avlesningen før røyktesten er 8 942 input og 2 753 output, til sammen 11 695 tokens. Differansen kan med forbehold knyttes til røyktesten dersom det ikke var annen aktivitet mellom avlesningene, men oversikten er aggregert og viser ikke kostnad per enkeltkall. Med de dokumenterte prisantakelsene er differansen lokalt beregnet til 0,0022707 USD, omtrent 0,0272484 kr ved 12 kr/USD. Samlet beregnet kostnad fra de oppdaterte tokenverdiene er 0,0105997 USD, omtrent 0,1271964 kr.

**Budsjettet før kallene:**
- Planleggingsgrunnlaget var 0,18 kr: det høyeste av den lokale beregningen for U1, U2 og E1 (omtrent 0,10 kr, uten røyktesten) og et anslag basert på konsollens avrundede verdi (0,015 USD × antatt budsjettkurs 12 kr/USD). Dette er et beregningsgrunnlag, ikke bekreftet fakturert kostnad.
- Omtrent 0,23 kr var et konservativt forhåndsestimat for de fire forsøkene, ikke en garantert øvre grense eller målt kostnad.
- Med disse forutsetningene ga budsjettberegningen 200 − 0,18 − 0,23 = 199,59 kr i anslått restbudsjett. Faktisk gjenværende budsjett etter røyktesten er ikke fastslått.

**Konsollen etter røyktesten** (lest av Syvert kl. 01:02–01:03):
- månedsforbruk 0,01 USD og total tokenkostnad 0,01 USD
- kredittsaldo 4,99 USD
- 0,00 USD for nettsøk, kodekjøring og kjøretid for økter
- oversikten **fortsatt sist oppdatert 2026-12-14 kl. 23:02 UTC**, altså før røyktesten

**Røyktestens forbruk er delvis avstemt.** Token-differansen kan med forbehold knyttes til røyktesten, men faktisk fakturert kostnad, kostnad per kall og eventuell kostnad for ugyldig nøkkel er ikke verifisert. Konsollens viste 0,01 USD er avrundet. Kostnadsavstemmingen er derfor fortsatt delvis oppfylt.

## Konklusjon

Story 5.4 beholdes som `done` etter Syverts beslutning, med kostnadsavstemmingen dokumentert som delvis oppfylt.

Vanlig modus er nå prøvd fra nettleseren med ekte nøkkel. Det gjelder analyse, ny analyse, nytt søknadsutkast, redigering, kopiering og overgangen til demomodus etter en ugyldig nøkkel. Røyktesten sier ingenting om KI-kvaliteten, og den endrer ikke resultatene fra E1.
