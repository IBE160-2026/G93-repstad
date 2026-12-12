# Story 2.4 – Endepunkt for nytt søknadsutkast

## 2026-12-12 kl. 22:15 — Syvert Moltu Repstad

### Oppgave
Fullføre Story 2.3 (push og verifisering), og starte Story 2.4 etter bmad-build, steg 1 og 2. Story 2.4 er backend for `POST /api/soknadsutkast`: inputkontroll og ny kildekontroll før KI-kall, bevaring av tidligere nedgraderinger, ingen kall ved ugyldige forespørsler eller i demomodus, og AD-10-feil. Eksisterende kode kartlegges og gjenbrukes.

### Plan
- Spesifikasjon: [spec-2-4-endepunkt-for-nytt-soknadsutkast.md](../../_bmad-output/implementation-artifacts/spec-2-4-endepunkt-for-nytt-soknadsutkast.md)
- Steg 3 starter først etter godkjenning.

### Resultat
- **Push av Story 2.3:** `01429a2..dabd6bb` til `origin/main` (story-commit `2608478`, loggcommit `dabd6bb`). HEAD, `origin/main` og GitHub pekte på `dabd6bb84fdb870789360f67c2bc9d1e1af5cc0f`, og arbeidstreet var rent.
- **Kartlegging:**
  - **Finnes:** porten, `AnthropicKilde.lag_soknadsutkast`, `NYTT_UTKAST` (med hashtest), `Soknadsutkastsvar` og grensekonstantene.
  - **Mangler:** kontrakten, `kjor_soknadsutkast`, kontrollen av kravene, ruten, mock-porten og testene.
- **Spesifikasjonen** har fem beslutningspunkter: feilformen for kravgrensene, inkonsistente krav, `behandle_rasvar`, `harAnalyseform` (anbefalt løst i 2.5) og resultattabellen.
- `sprint-status.yaml`: 2-4 står som `ready-for-dev`.

#### Steg 3: implementering (22:24)
Spesifikasjonen er godkjent med beslutningspunkt 1–5 som anbefalt.
- **`POST /api/soknadsutkast`:**
  - Ruten returnerer 409 i demomodus før porten.
  - `kjor_soknadsutkast` kontrollerer i denne rekkefølgen: lengde på `cv` og `annonse` (422 med felt), antall krav og så kravfeltene (422 `for_lang`, `felt: null`), ny kildekontroll, og deretter ett kall.
  - `behandle_rasvar` med `Soknadsutkastsvar` gir `Utkastresultat {soknadsutkast, metadata}`.
- **Ny kildekontroll** (`kontroller_validerte_krav`, samme treffregel):
  - `dekket` uten treff nedgraderes.
  - Tidligere nedgraderte krav beholder `kildehenvisning_ubekreftet`.
  - Ikke-dekkede krav mister sitatet.
  - Inkonsistente kombinasjoner normaliseres.
- **Kontrakten:** `ValidertKrav` er streng. Surrogatkontrollen for kravene ligger bare i forespørselen, så `/api/analyse` er uendret.
- **Mock-port:** `lag_soknadsutkast` og `tests/mockdata/soknadsutkastsvar.json` (fiktivt).
- **Tester:** 71 nye, totalt 773 med både `pytest` og `pytest --nf`.
  - API: gyldig svar, tom kravanalyse, 409, ingen port, lengdefeil, 100/101 krav, 1 000/1 001 kodepunkter i `id`, `tekst` og `kildehenvisning`, ny kildekontroll, 400 for ugyldige krav og kropper, og feil fra porten og pipelinen.
  - Enhet: `behandle_rasvar` og `kjor_soknadsutkast`, samme treffregel, bevart nedgradering, og samme feilmapping i adapteren for begge operasjonene.
- **Kontroll av testene:** fire midlertidige feil ble fanget (2, 4, 2 og 1 røde tester), og koden ble gjenopprettet (`cmp`).
- **Kontroller:** Ruff, formatkontrollen og `git diff --check` var rene. `pyproject.toml`, `uv.lock`, planleggingsdokumentene, `prompts.py` og `versjonshasher.json` er uendret mot `dabd6bb`.
- **Dokumentasjon:**
  - README: status, og kjente begrensninger (prompten for nytt utkast evalueres ikke formelt, og kontroll er ikke det samme som riktig innhold, PF-15).
  - `deferred-work.md`: resultattabellen, `harAnalyseform` i 2.5, og grensene.
  - `issues.md`: resultattabellen er lagt til. `harAnalyseform` er merket som planlagt i 2.5. Grensene stod allerede åpne fra arkitekturen.
- Ingen ekte KI-kall og ingen nye avhengigheter. Ingenting er committet.

#### Steg 4: gjennomgang og rettelser (22:36)
Tre agenter som bare kunne lese, gikk gjennom AC/arkitektur, sikkerhet og testkvalitet. De fant ingen funn med høy alvorlighet, og alle seks AC-ene var oppfylt. Etter godkjenning er R1–R10 rettet:
- **R1:** kravene i forespørselen kontrolleres som i AD-7: `id`-mønster (felles `KRAVID_MONSTER`), unike id-er og `tekst` som ikke er blank. Brudd gir 400, mens lengdefeil fortsatt gir 422.
- **R2:** `ikke_oppgitt` med sitat er testet.
- **R3:** `MAKS_BYTE` er hevet fra 1 MiB til 4 MiB, og den største gyldige kroppen er testet. README og kommentaren er oppdatert.
- **R4:** sikkerhetstestene kjører for begge POST-rutene.
- **R5:** ugyldig kropp i demomodus gir 400, og gyldig kropp gir 409. Det er testet for begge rutene.
- **R6:** rekkefølgen antall krav før kravfelt er testet.
- **R7:** adaptertesten sjekker ett kall.
- **R8:** docstringen er presisert.
- **R9:** `@overload` og typeannotasjon.
- **R10:** kommentaren er oppdatert.

**Underveis:** en perl-erstatning med `|` som skilletegn skadet `inputkontroll.py`, fordi `\|` ble tolket som alternativ. Feilen ble oppdaget av testene og rettet med Edit. En testfeil med like id-er (`K1`/`K10` fylt med nuller) ble også rettet.

**Mutasjonskontroll:** grensen på 1 MiB gjorde 2 tester røde, uten id-mønster ble 4 røde, og sitat beholdt for `ikke_oppgitt` gjorde 2 røde. Koden ble gjenopprettet (`cmp`).

**Ført som åpne punkter, ikke endret:**
- minstelengde på sitater (krever endring av AD-8)
- 2.5 må vise 422 `for_lang` med `felt: null`

**Kontroller:**
- `pytest` og `pytest --nf`: 809 bestått (107 nye i 2.4).
- Ruff, formatkontrollen og `git diff --check` var rene.
- `pyproject.toml`, `uv.lock`, planleggingsdokumentene, `prompts.py` og `versjonshasher.json` er uendret mot `dabd6bb`.

Ingen ekte KI-kall og ingen nye avhengigheter.

#### Steg 5: ferdigstilling
- Status `done` i spesifikasjonen og `sprint-status.yaml`. Det stagede er kontrollert: ingen nøkler, `.env`, cacher, personopplysninger eller utilsiktede filer.
- Story-commit `d623d90` (18 filer). Pushen dokumenteres i neste sesjonslogg.

### Åpne punkter
- Resultattabellen (`eval/`) skal dokumentere at prompten for nytt utkast ikke evalueres formelt, og PF-15.
- `harAnalyseform`: typekontroll av `soknadsutkast` (Story 2.5).
- Story 2.5: vise 422 `for_lang` med `felt: null`.
- Minstelengde på sitater i kildekontrollen (krever endring av AD-8).
- Grensene 100 krav / 1 000 tegn er foreløpige (U-7, allerede åpent).
