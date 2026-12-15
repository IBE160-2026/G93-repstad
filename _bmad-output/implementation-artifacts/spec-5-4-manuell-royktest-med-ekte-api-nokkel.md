---
title: 'Story 5.4: Manuell røyktest med ekte API-nøkkel'
type: 'chore'
created: '2026-12-15'
status: done
review_loop_iteration: 0
baseline_commit: '28ac28b09dfb1f5a2c824abc01353ac6edb4d311'
context:
  - '{project-root}/_bmad-output/planning-artifacts/epics.md'
  - '{project-root}/eval/evalueringsbeslutninger.md'
---

## Intent

**Problem:** vanlig modus var ikke prøvd fra nettleseren med ekte nøkkel. Nytt søknadsutkast og en avvist nøkkel var bare testet mot mock.

**Approach:** Syvert gjennomfører en manuell røyktest i Chrome med utviklingseksempelet U1, med høyst fire godkjente API-forsøk. Budsjettet kontrolleres før kallene, og konsollen leses før og etter. Resultatet dokumenteres i [royktest-5-4.md](royktest-5-4.md).

## Boundaries & Constraints

- Høyst fire API-forsøk, godkjent av Syvert 2026-12-15: tre med gyldig nøkkel og ett med ugyldig nøkkel. Ingen automatiske nye forsøk.
- Røyktesten er ikke en del av evalueringen og dokumenterer ikke KI-kvalitet.
- Kode, låste filer, forsøkslogger og demofiler endres ikke. Ingen nøkkelverdier står i dokumentasjonen.
- Kostnader regnes ikke som verifiserte før konsollen viser dem. Avrundede beløp framstilles ikke som fakturerte.

## Akseptansekriterier

- [x] Budsjettet ble kontrollert før kallene med et konservativt forhåndsestimat på omtrent 0,23 kr for røyktesten (ikke en garantert øvre grense eller målt kostnad), og Syvert godkjente kallene.
- [x] Én analyse, én ny analyse og ett nytt søknadsutkast er gjort med U1. Resultatene og kildehenvisningene ble vist, og utkastet ble redigert og kopiert. Syvert bekreftet eksplisitt erstatning av det redigerte utkastet. Utklippstavlekontrollen bekreftet bare `RØYKTEST-REDIGERT`, ikke samsvar for hele teksten.
- [x] Syvert bekreftet en feilmelding ved ugyldig nøkkel; eksakt E2-kode og leverandørrespons ble ikke uavhengig kontrollert. «Gå til demomodus» er prøvd manuelt; «Lukk» er bare dekket av de automatiske testene.
- [ ] **Delvis:** ny konsollavlesning 15.12 kl. 07:35 viste 36 697 input- og 13 860 output-tokens, mot 27 755 og 11 107 før røyktesten. Differansen kan med forbehold knyttes til røyktesten, men aggregert oversikt, avrundet kostnad på 0,01 USD og manglende kostnad per kall gjør at faktisk fakturert kostnad fortsatt ikke er avstemt (SM-10).
- [x] Resultat, dato, modell og promptversjon er ført uten nøkkelverdier. Det står at røyktesten ikke er en del av evalueringen.

## Arbeidsnotater

- Tokenforbruket for U1, U2 og E1 (27 755 input og 11 107 output) stemte med konsollen ifølge Syverts avlesning kl. 00:45. Ny avlesning 15.12 kl. 07:35 viste 36 697 input og 13 860 output, sist oppdatert kl. 07:06 CET. Differansen er 8 942 input og 2 753 output. Omtrent 0,10 kr gjelder lokal beregning for kjøringene før røyktesten; differansen er beregnet til omtrent 0,0272484 kr, ikke faktisk fakturert kostnad.
- Syvert rapporterte ingen funksjonelle feil i de prøvde stegene. Skjermbilder av steg 1, 2 og overgangen i steg 5 er oppgitt, men finnes ikke i repoet og er ikke kontrollert av Codex.
- Storyen beholdes som `done` etter Syverts beslutning, selv om kostnadsavstemmingen bare er delvis oppfylt. Ingen nye API-kall er tillatt.
- **Uendret:** låsen (28 filer, 0 avvik), forsøksloggene (2 av 2) og demofilene (6 av 6).
