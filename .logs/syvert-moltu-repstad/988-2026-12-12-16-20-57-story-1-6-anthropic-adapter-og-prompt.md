# Story 1.6 – Anthropic-adapter og prompt bak én port

## 2026-12-12 kl. 16:20 — Syvert Moltu Repstad

### Oppgave
Implementere den eneste produksjonsadapteren bak porten `KIKilde`, med prompt, strukturert KI-svar, frist, feilmapping og tester med falsk klient. Ingen ekte KI-kall.

### Plan
- Spesifikasjon: [spec-1-6-anthropic-adapter-og-prompt-bak-en-port.md](../../_bmad-output/implementation-artifacts/spec-1-6-anthropic-adapter-og-prompt-bak-en-port.md). Den er godkjent med anbefalingene: `lag_soknadsutkast` implementeres nå, kredittfeil gjenkjennes på teksten i feilmeldingen, og avsluttende tagger nøytraliseres med `<\/`.
- Tester og implementering (steg 3), deretter gjennomgang med tre agenter som bare kan lese (steg 4).

### Resultat
- **Push av Story 1.5:** `868a91b` (story) og `40373e0` (logg) er pushet til `origin/main` (`f59a1b4..40373e0`). HEAD, `origin/main` og GitHub pekte alle på `40373e09a0aed4492b0f8f1d76fe842900be0b46`, og arbeidstreet var rent.
- **Nye filer:**
  - `app/ki/prompts.py`: modell, `max_tokens`, tenking, `PROMPTVERSJON = "p1"`, prompttekstene og `noytraliser`.
  - `app/ki/anthropic_kilde.py`: `AnthropicKilde`, `lag_klient`, `mapp_feil` og `leverandorskjema`.
- **Endret:** `app/api/main.py` (`start()` setter inn adapteren bare når det finnes en nøkkel), docstringen i `app/api/ruter.py` og README.
- **Tester:**
  - nye: `tests/unit/test_anthropic_kilde.py` og `tests/unit/test_prompts.py`, med hashene i `tests/unit/versjonshasher.json`
  - utvidet: `tests/unit/test_oppstart.py`, med tester av `start()` med og uten nøkkel, og den gamle oppstartstesten fjerner nå en eventuell nøkkel i miljøet
  - resultat: 463 bestått
- **Underveis:**
  - hashene ble hentet fra testens egen feilmelding, så det trengtes ikke noe eget skript
  - kontrollen av modelloppsettet ga først falsk alarm på `PORT = 8000` og er avgrenset til argumentene `model=`, `max_tokens=` og `thinking=`
- **Kjente begrensninger:**
  - SDK-en leser fortsatt enkelte valgfrie miljøvariabler på egen hånd, for eksempel `ANTHROPIC_CUSTOM_HEADERS`.
  - Kredittfeil gjenkjennes på teksten i feilmeldingen. Endrer Anthropic ordlyden, blir feilen `intern_feil`.
  - Hvis CV-teksten selv inneholder `</cv`, blir et sitat av akkurat den teksten ikke bekreftet, og kravet nedgraderes.
  - Adapteren er ikke prøvd mot den ekte tjenesten. Den første prøven krever egen godkjenning (PF-7).
  - Prompten og det strukturerte svaret er ingen garanti mot oppdiktet innhold.
- **Steg 4 (tre agenter som bare kunne lese):** ingen høye funn og ingen AC-brudd. Rettet etter Syverts godkjenning:
  - **R1:** uventede unntak blir `intern_feil` uten den opprinnelige feilen. Kansellering slipper gjennom og er testet.
  - **R2:** `lag_klient` setter loggerne `anthropic`, `httpx2`, `httpcore2`, `httpx` og `httpcore` til WARNING. En test kjører SDK-ens egen `setup_logging()` med `ANTHROPIC_LOG=debug` og kontrollerer at kjenningsstrengene finnes i loggen før dempingen, men ikke etter.
  - **R3:** de ferdige promptene hashes med faste, fiktive data for alle tre operasjonene. En kontrolltest viser at en endret mal gir en ny hash.
  - **R4:** både Pydantic-skjemaene og skjemaene som sendes, hashes.
  - **R5:** nøkkelen og kjenningsstrengene fra CV-en og annonsen lekker ikke i `str`, `repr`, traceback, loggutdata eller API-svaret.
  - **R6:** README, docstringene og spesifikasjonen beskriver presist miljøvariablene, autorisasjonsheaderne, proxy, kredittklassifiseringen, fristen og prompt injection.
  - **R7:** tidsavbruddet kansellerer det lokale kallet. Oppstartstesten kontrollerer `api_key`, `max_retries` og klienten, og en AST-test sjekker at ingen klient lages ved import.
  - **«ukjent»:** `modell` blir «ukjent» når svaret mangler den (AD-20).
- **Feil underveis i steg 4:** jeg brukte først `importlib.reload` for å teste at ingen klient lages ved import. Jeg byttet den ut med en AST-kontroll før testene ble kjørt, fordi andre moduler holder på de gamle klassene. Det kunne gitt testfeil som avhenger av rekkefølgen.
- **Rettelse:** evalueringen ligger i Epic 4, ikke Epic 6, slik jeg skrev i steg 4. Dokumentasjonen bruker nå Epic 4.
- **Utsatt (`deferred-work.md`):** global `Exception`-behandler (Story 1.7), og vern mot proxy og `ANTHROPIC_CUSTOM_HEADERS` (Story 1.8). Begge må være avklart før første ekte KI-kall.
- **Tester:** 476 bestått.
- **Steg 5 (godkjent):** spesifikasjonen og Story 1.6 står som `done`, og `epic-1` er fortsatt `in-progress`. `last_updated` er 12-12-2026 16:29. Det stagede ble kontrollert for hemmeligheter, nøkler, personopplysninger og miljøfiler. Story-commiten har meldingen «Story 1.6: Anthropic-adapter og prompt bak én port». Pushen føres i neste sesjonslogg.

### Åpne punkter
- Første manuelle prøve med ekte nøkkel etter at kreditten er avklart (PF-7).
- Før første ekte KI-kall: en global `Exception`-behandler (Story 1.7) og vern mot proxy og `ANTHROPIC_CUSTOM_HEADERS` (Story 1.8).
- Nøytralisering av åpnende tagger og Unicode-varianter, og en bredere AST-kontroll av modelloppsettet, i Epic 4.
