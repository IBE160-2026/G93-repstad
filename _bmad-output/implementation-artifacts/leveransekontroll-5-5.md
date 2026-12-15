# Endelig leveransekontroll – Story 5.5

**Baseline:** `8151a6bf58112824d4f99b3960727b6c272ff42a`
**Kontrollklone:** `/private/tmp/g93-story55.fPVVoV/repo`
**Kontrolltidspunkt:** 15.12.2026
**Operativsystem:** macOS 15.8.3, x86_64, Python 3.14.7, uv 0.13.10

## Kontroll fra fersk klone

Klonekontrollen ble gjort fra GitHub med full historikk i en separat mappe utenfor arbeidsområdet. Klonen hadde ingen `.env`, og prosessmiljøet hadde ingen `ANTHROPIC_*`-variabler, `PYTHONPATH` eller kobling til originalens `.venv`. `uv sync --locked` opprettet klonens eget `.venv` med de låste versjonene. Eksisterende uv-cache og eksisterende Chromium-installasjon ble gjenbrukt; ingen avhengighet eller nettleser ble lastet ned eller oppdatert.

Demostarten brukte en tilfeldig ledig loopback-port `62939`, ikke applikasjonens faste produksjonsport. `/api/status` rapporterte `demo`, og `/api/demo/T1`–`T6` svarte alle 200. Servertråden ble stoppet kontrollert etterpå. Første portkontroll ble blokkert av sandkassens bind-tillatelse; samme kontroll besto etter utvidet tilgang. Dette var et miljøproblem, ikke en applikasjonsfeil.

Testene bruker eksisterende falske KI-klienter, `_env_file=None`, socket-vakt og nettleserruting til testserverens loopback-opphav. Vaktene reduserer risikoen for eksterne kall, men er uttrykkelig ikke en absolutt garanti mot underprosesser, nettleserbakgrunnstrafikk eller C-utvidelser. `UV_OFFLINE` styrte bare uv; det ble ikke brukt som eneste API-sperre.

## Tester og kodekontroll

Hele testsuiten ble kjørt én gang i kontrollklonen med `pytest -ra --junitxml`. XML-filen er gyldig og komplett: **1841 tester, 1841 bestått, 0 feil, 0 errors, 0 skipped, 0 xfailed og 0 xpassed**, 236,205 sekunder. De ekte demofilene inngikk i testene; `test_ekte_t1_t6_kontrollen_uten_advarsler`, sporings-, integritets- og nettlesertestene besto.

`uv run ruff check` besto med «All checks passed». `uv run ruff format --check` rapporterte 153 filer allerede formatert. Ingen ny full testkjøring ble gjort etter dokumentasjonsendringene; dokumentendringene kontrolleres med diff, lenker og integritet.

Resultatene skal leses på tre nivåer: implementert funksjonalitet er det som finnes i applikasjonen; teknisk verifisering er det som ble kontrollert med tester, klone og manuell røyktest; måloppnåelse i den formelle KI-evalueringen er separat. E1 hadde én kjøring per kombinasjon etter reserveplanen, og alle seks kombinasjoner fikk samlet «ikke bestått» mot de fastsatte KI-kvalitetskriteriene. Det endrer ikke de tekniske testresultatene eller demomodusens funksjon.

## Integritet og sikkerhet

Alle 28 SHA-256-låste filer samsvarer med manifestet. Begge forsøkslogger, seks demofiler, 12 formelle vurderingsfiler, E1-tabellene, app-/frontendfiler og `pyproject.toml`/`uv.lock` er byteidentiske med baseline. Ingen låst fil, råsvar, fasit, vurdering eller formelt resultat er endret.

Det finnes bare `.env.example` blant sporede miljøfiler, og den inneholder variabelnavnet uten verdi. Et mønstersøk mot alle 85 commits som er nåbare fra lokale refs fant bare kjente syntetiske testnøkler/plassholdere i test- og dokumentasjonsfiler; verdiene er ikke gjengitt her. Det samme historikksøket ga ingen uventede treff på e-postadresser, norske telefonnumre eller 11-sifrede fødselsnumre. Dette er en risikoreduserende kontroll av nåbar Git-historikk, ikke et bevis på fravær i utilgjengelige objekter eller binærfiler. Historikken er ikke omskrevet.

## Kostnadsavstemming

Syverts konsollavlesning 15.12 kl. 07:35 viste oversikter sist oppdatert kl. 07:06 CET: 36 697 input- og 13 860 output-tokens, total kostnad 0,01 USD og tokenkostnad 0,01 USD. Før røyktesten var tallene 27 755 og 11 107. Differansen er 8 942 input og 2 753 output, totalt 11 695 tokens. Den kan med forbehold knyttes til røyktesten dersom ingen annen aktivitet fant sted mellom avlesningene. Aggregatet viser ikke kostnad per kall eller eventuell kostnad for ugyldig nøkkel.

Med prosjektets prisantakelser er differansen lokalt beregnet til 0,0022707 USD (omtrent 0,0272484 kr), og samlet beregnet kostnad fra de oppdaterte tokenverdiene er 0,0105997 USD (omtrent 0,1271964 kr). Dette er beregninger, ikke faktisk fakturering. Konsollens beløp er avrundet. Kostnadsavstemmingen er derfor delvis oppfylt.

## Kravmatrise

Status betyr: **oppfylt**, **delvis oppfylt**, **ikke oppfylt**, **ikke verifisert** eller **informativt målekriterium**. Automatiske tester dokumenterer teknisk funksjon, ikke KI-kvalitet.

| Krav | Status | Evidens og begrunnelse |
|---|---|---|
| FR-1 | oppfylt | `tests/api/test_analyse.py`, `tests/browser/test_analyse.py`; vanlig modus er også manuelt prøvd i `royktest-5-4.md`. |
| FR-2 | oppfylt | Grense- og ingen-kall-tester i `tests/api/test_analyse.py`. |
| FR-3 | oppfylt | Maksgrense- og ingen-kall-tester i samme testmodul. |
| FR-4 | delvis oppfylt | Teknisk skjema og E1-tabell; alle seks KI-kjøringer fant ikke alle fasitkrav. |
| FR-5 | delvis oppfylt | Validering testes automatisk; E1 viser statusavvik i T3. |
| FR-6 | oppfylt teknisk | `tests/unit/test_kildekontroll.py` og E1 SM-2; kvaliteten på koblingen er ikke dermed bevist. |
| FR-7 | delvis oppfylt | T6 finnes og rapporteres separat; E1 besto ikke samlet. |
| FR-8 | delvis oppfylt | Teknisk forslagstype, begrunnelse og kobling testes; E1 SM-1/SM-6 viser oppdiktet påstand og manglende behovsdekning. KI-kvalitetsmålet er ikke oppfylt. |
| FR-9 | delvis oppfylt | Norsk, stillingsrelatert og redigerbart/kopierbart utkast er teknisk verifisert; E1 SM-1 viser at KI-kvalitetsmålet ikke er oppfylt. |
| FR-10 | oppfylt teknisk | Automatiske nettlesertester og røyktest steg 2. |
| FR-11 | oppfylt teknisk | Automatiske tester og røyktest steg 3; E1 vurderer ikke denne prompten. |
| FR-12 | oppfylt | Ny klone uten nøkkel, `/api/status`, `tests/unit/test_konfig.py`. |
| FR-13 | oppfylt | Demobanner og nettlesertester. |
| FR-14 | oppfylt | T1–T6-listen og browser/API-tester. |
| FR-15 | oppfylt for T1–T6 | Seks ekte demofiler, alle `/api/demo/Tn` 200, og obligatoriske integritetstester uten advarsel. |
| FR-16 | oppfylt teknisk | Demotester med mock-kalliste og nettverksvakt. |
| FR-17 | oppfylt | Skrivebeskyttede felt testes i `test_vis_lagret.py`. |
| FR-18 | delvis oppfylt | Mock-tester og manuell røyktest; eksakt E2/leverandørrespons er ikke uavhengig kontrollert. |
| FR-19 | oppfylt teknisk | Feiltype- og bevarings-tester med mock. Ekte leverandørfeil er ikke prøvd. |
| FR-20 | oppfylt teknisk | Struktur-/API-tester; ingen permanent lagring i appens design. |
| FR-21 | oppfylt teknisk | Logg- og lekkasjetester; nettverksvaktens begrensninger gjelder. |
| FR-22 | oppfylt teknisk | Bekreftelsesflyt testes; røyktest brukte manuell bekreftelse. |
| NFR-1 | oppfylt | Repo, tester, evaluering og demomodus bruker fiktive data. |
| NFR-2 | delvis oppfylt | Leverandørbehandling er dokumentert med uavklarte punkter i README/arkitektur; ikke en juridisk garanti. |
| NFR-3 | informativt målekriterium | Modellvalg og prisgrunnlag er dokumentert; prosessmål kan ikke testes i appen. |
| NFR-4 | oppfylt | README og rapporten påstår ikke GDPR-samsvar. |
| NFR-5 | informativt målekriterium | Modell- og kostnadsvurdering dokumentert; ikke et runtime-krav. |
| NFR-6 | oppfylt | Mock brukes i tester; ekte kall er avgrenset til U1/U2/E1/røyktest. |
| NFR-7 | oppfylt teknisk | Inputgrenser og kallflyt testes. |
| NFR-8 | delvis oppfylt | Budsjett og beregninger er dokumentert; faktisk fakturert kostnad er avrundet/uavstemt per kall. |
| NFR-9 | oppfylt | 1841 automatiske tester og separat E1-rapportering. |
| NFR-10 | ikke oppfylt | `eval/fasit-opphav.md` dokumenterer KI-assistert fasit. |
| NFR-11 | oppfylt som leveranse | E1-tabell, tillegg og vurderingsskjemaer finnes med modell/dato/resultater. |
| NFR-12 | ikke verifisert | Ingen ny modell/promptendring er gjennomført i Story 5.5. |
| NFR-13 | delvis oppfylt | PRD-ens reserveplan ble valgt og dokumentert før første formelle kjøring fordi tre kjøringer var urealistisk innen tid/budsjett. Én kjøring ble gjort per T1–T6; planlagt variasjon mellom tre kjøringer kan derfor ikke verifiseres. |
| NFR-14 | oppfylt på macOS | Fersk klone installerte og startet i demo; annet OS er ikke testet. |
| NFR-15 | oppfylt | README dekker installasjon, demo, vanlig modus, tester, evalueringsfiler og begrensninger. |
| NFR-16 | oppfylt med kontrollbegrensning | Ingen ekte nøkkel i sporede filer; søket er risikoreduserende, ikke bevis. |
| NFR-17 | oppfylt på macOS | Ny GitHub-klone kontrollert; annet OS ikke verifisert. |
| NFR-18 | oppfylt teknisk | Struktur- og API-tester viser at nøkkel ikke sendes til nettleseren. |
| NFR-19 | oppfylt teknisk | Faste tekster og resultatvisning er bokmål, med T6 som språkscenario. |
| NFR-20 | delvis oppfylt | Kontrast/tastatur er kontrollert; skjermlesere og synlig etikett-avvik er dokumentert. |
| NFR-21 | delvis oppfylt | macOS/Chromium er kontrollert; andre nettlesere og mobil er ikke. |
| NFR-22 | oppfylt teknisk | Frist og lasteindikator testes med mock. |
| NFR-23 | oppfylt | Prompt- og KI-porten er samlet i dokumentert kodeområde. |
| SM-1 | ikke oppfylt | E1: T3 og T6 har oppdiktede kvalifikasjonspåstander. |
| SM-2 | oppfylt i E1 | E1 viser 0 ugyldige kildehenvisninger, men dette er én vurdering per kombinasjon. |
| SM-3 | ikke oppfylt | Ingen T1–T6 fant alle fasitkrav. |
| SM-4 | delvis oppfylt | PRD-grensen er minst 80 % riktige statuser per kjøring: T1, T2, T4, T5 og T6 når grensen, mens T3 har 6/8 (75 %). Kriteriet er derfor ikke oppfylt for alle kombinasjoner. |
| SM-5 | oppfylt i E1 | Alle rapporterte kjøringer har riktig kravtype, men fasit og vurdering er KI-assistert. |
| SM-6 | ikke oppfylt | T2, T3, T4 og T6 mangler full behovsdekning. |
| SM-7 | oppfylt i E1 | Bokmål, stillingstittel og arbeidsgiver var riktige i alle E1-utkast. |
| SM-8 | oppfylt | 1841/1841 tester besto uten nøkkel; ingen skipped/xfail. |
| SM-9 | oppfylt på macOS | Fersk klone og demokontroll besto; annet OS ikke testet. |
| SM-10 | delvis oppfylt | Token-differanse og lokale beregninger er dokumentert; faktisk fakturering per kall er ikke verifisert. |
| SM-C1 | informativt målekriterium | E1-resultattabellen rapporterer forslag uten behov per T1–T6; tallet er ikke et selvstendig bestått/ikke bestått-kriterium. |
| SM-C2 | informativt målekriterium | E1-resultattabellen rapporterer dekningsprosent per kjøring; målet skal ikke optimaliseres ved å endre fasit eller utvalg. |
| SM-C3 | informativt målekriterium | E1-tillegget skiller mock-verifisert programvare fra KI-kvalitet; mock-tester måler ikke modellens svar. |
| SM-C4 | informativt målekriterium | E1-vurderingsregelen underordner språklig flyt faktagrunnlaget; dette er rapportert, ikke en separat terskel. |
| SM-C5 | informativt målekriterium | E1-logg og resultattabell viser én kjøring per T1–T6 uten sammenblanding; variasjon mellom tre kjøringer kan ikke måles. |

## Leveranser og rapportgrenser

Kode, data, evaluering, README, logger og dokumentasjon ligger i repoet. Publisering er ikke et krav. Syvert har opplyst at refleksjonsrapporten finnes som separat Markdown-utkast; den er ikke lest, endret eller erklært innlevert. Den skal ferdigstilles og leveres separat i WISEflow.

Epic 1 kan settes til `done` fordi alle åtte historier er `done`; retrospektivet er valgfritt. Epic 5 og Story 5.5 kan først settes til `done` etter godkjent sluttdiff og push.
