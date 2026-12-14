---
title: 'Story 5.3: Opphavstabell og kildemateriale til refleksjonsrapporten'
type: 'docs'
created: '2026-12-15'
status: done
review_loop_iteration: 0
baseline_commit: 'b40921507ecd4cfd5b88405ec3dbb17f29b158d1'
context:
  - '{project-root}/_bmad-output/planning-artifacts/epics.md'
  - '{project-root}/_bmad-output/planning-artifacts/architecture/architecture-AI CV & Job Application Assistant-2026-11-27/.memlog.md'
  - '{project-root}/_bmad-output/planning-artifacts/prds/prd-AI CV & Job Application Assistant-2026-11-05/oppfolging-tilbakemelding-prd.md'
---

## Intent

**Problem:**
- U-9 krever en opphavstabell for tallene som ble innført i arkitekturen og implementeringen.
- PF-10 og LF-3 krever samlet kildemateriale til refleksjonsrapporten.

**Approach:** ett nytt dokument, `opphav-og-kildemateriale-5-3.md`, bygd bare på eksisterende, dokumenterte kilder, med én henvisningslinje i oppfølgingsfila (Syverts valg 2026-12-15).

## Boundaries & Constraints

- **Story 5.3 produserer eller endrer ikke refleksjonsrapporten.** ChatGPT har bistått Syvert med strukturering og formulering av rapporten (opplyst av Syvert 2026-12-15). Det er ikke vurdert om dette er et avvik fra PF-10 og LF-3, og full oppfyllelse påstås ikke.
- **Ingen rekonstruksjon:** manglende historikk og prompter rekonstrueres ikke. Står ikke opphavet i kildene, merkes det «ikke registrert».
- **Forslag og beslutning holdes adskilt:** hvem som foreslo, hvem som besluttet, og hvordan det ble verifisert. At Syvert godkjente et KI-forslag, framstilles ikke som Syverts eget forslag.
- **Uendret:** applikasjonskoden, evalueringsgrunnlaget, de låste filene, forsøksloggene og memloggene. Bare én linje legges til i oppfølgingsfila. Ingen API-kall.

## Akseptansekriterier

- [x] Hvert tall som ble innført eller endret i arkitekturen og implementeringen, har forslagsstiller, beslutter, dato, kilde og kontroll. PRD-tallene vises det til i den eksisterende tabellen i oppfølgingsfila, i stedet for å gjentas.
- [x] Oversikten over kildematerialet har stier til memlogger, sesjonslogger, samlet rapport fra Reviewer Gate, evalueringsskjemaer, resultattabell og tillegg, og beslutninger der KI-forslag ble avvist, endret eller korrigert.
- [x] Det er kartlagt hvor promptene finnes, med skille mellom ordrette prompter, oppsummerte instrukser og logger. Det står uttrykkelig at historikken ikke er komplett.
- [x] De metodiske avvikene er dokumentert: KI-assistert fasit og KI-assisterte vurderinger, én vurderer og én formell kjøring.
- [x] Alle relative lenker og kodestier er kontrollert. Linjehenvisningene er kontrollert mot filene.
- [x] Story 5.3 har ikke produsert eller endret refleksjonsrapporten. ChatGPTs bistand til rapporten er dokumentert, uten påstand om at PF-10 og LF-3 er fullt oppfylt.

## Arbeidsnotater

- **Godkjenning 2026-12-15:** Syvert godkjente planen og det anbefalte stedet for tabellen, med seks presiseringer:
  1. Full dekning av tallene, med henvisning til PRD-tabellen.
  2. Skille mellom forslag, beslutning og verifisering.
  3. Konkrete eksempler på korrigeringer.
  4. Kartlegging av promptene.
  5. Avvikene.
  6. Kontroll av henvisningene.
- **Kontroll:**
  - 31 relative lenker og alle kodestiene finnes.
  - Linjenumrene i memloggen er kontrollert. To feil i utkastet ble rettet: AM 15 og 38 for de forkastede alternativene, og AM 32 for prisene 27.11.
  - Påstandene om frist og avkorting er kontrollert mot forsøksloggene: alle fullførte forsøk fikk `ok` og `end_turn`.
- **Begrensning:** for åtte tall er forslagsstilleren ikke registrert. De lokale samtaleloggene fra Claude Code er ikke gjennomgått.
