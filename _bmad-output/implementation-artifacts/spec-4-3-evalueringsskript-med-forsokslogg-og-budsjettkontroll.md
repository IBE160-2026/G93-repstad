---
title: 'Story 4.3: Evalueringsskript med forsøkslogg og budsjettkontroll'
type: 'feature'
created: '2026-12-14'
status: done
review_loop_iteration: 0
baseline_commit: '10c1da063dfd2c36c1f8ba86fb0bb98481ef358c'
context:
  - '{project-root}/_bmad-output/planning-artifacts/epics.md'
  - '{project-root}/eval/FORMAT.md'
  - '{project-root}/_bmad-output/implementation-artifacts/deferred-work.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Den formelle evalueringen (Epic 4) trenger et skript som sender hvert forsøk gjennom porten og `behandle_rasvar`, logger alt med en gang, holder det kumulative budsjettet på 200 kr og stopper ved ugyldig lås. Uten dette kan forsøk skjules, resultatet pyntes med nye forsøk, budsjettet overskrides eller fasiten endres uten at det oppdages (AD-15, §8.1, NFR-8, NFR-13).

**Approach:** Små moduler i `eval/` (logg, budsjett, låsekontroll og selve skriptet), som bare importerer fra `app/` og aldri omvendt. Alt testes offline med en falsk port, og ingen ekte KI-kall gjøres. Den første ekte kjøringen hører til 4.4–4.5 og krever Syverts egen godkjenning (PF-7).

## Boundaries & Constraints

**Always:**
- Loggfila `eval/logg/forsok.jsonl` får bare nye linjer (`open("a")`, `flush` og `fsync` per linje). Tidligere poster slettes og overskrives aldri. Ukjente verdier skrives som `"ukjent"`, aldri som `null` eller `0`.
- Før en formell start:
  - Låsekontrollen må bestå: `eval/fasit-laas.json` har riktig form, dekker nøyaktig de forventede filene, og alle 21 hashene stemmer. Ellers er det en hard stopp, og ingenting skrives.
  - `startforbruk` (kr) må være oppgitt av Syvert.
- `plan`-posten har feltene i AD-15. I tillegg kommer `planlagte_kjoringer` (1 eller 3), `begrunnelse_kjoringer` og `fasit_laas_sha256`.
- Høyst 3 forsøk per kjøring. Nye forsøk gis bare for `kvote`, `tidsavbrudd`, `nettverksfeil` og `tjenestefeil`.
  - `ufullstendig_svar` gir ingen nye forsøk, og kjøringen er ikke bestått.
  - `ugyldig_nokkel` og `intern_feil` gir en `stopp`-post, og evalueringen avsluttes.
- Budsjettet regnes ut før hvert forsøk: gjenværende = 200 kr − `startforbruk` − de registrerte kostnadene i den aktive evalueringen. Det sammenlignes med kostnaden i verste tilfelle.
  - Verste tilfelle er et **anslag, ikke en garantert øvre grense**: antall tegn i hele forespørselen (systemprompt, brukerprompt og svarskjema), regnet som input-tokens, pluss `max_tokens`, med prisene og 12 kr/USD.
  - Er tokenforbruket ukjent etter et forsøk, registreres kostnaden i verste tilfelle (`kostnad_kilde: anslag_verste_tilfelle`), aldri 0.
  - Rekker budsjettet ikke, skrives en `stopp`-post, og resten av kjøringene registreres som `ikke_gjennomfort`.
- Budsjettet er kumulativt og nullstilles aldri, heller ikke ved en ny evaluering.
- Gjenopptakelse:
  - Kjøringer som allerede har et endelig utfall, kjøres ikke på nytt.
  - Forsøksnummeret fortsetter fra loggen.
  - En evaluering med en `stopp`-post fortsetter ikke.
- Porten får bare CV- og annonseteksten fra `testkombinasjoner.json`, inkludert merkelinjen, sammen med de vanlige promptinstruksjonene. Skriptet leser aldri `data/fasit/` annet enn som bytes for hashing i låsekontrollen.
- SM-2 regnes ut med den samme kildekontrollfunksjonen som appen bruker.

**Ask First:**
- Alle ekte KI-kall, også en «prøvekjøring».
- Endring av låste filer, prisene, budsjettkursen, `max_tokens` eller modellen.
- Nye avhengigheter, endringer i `pyproject.toml` og at kodefilene i 4.3 legges inn i låsefila (foreslås i 4.4).

**Never:**
- Ekte kall i testene. Lese eller vise fasitens vurderinger, begrunnelser eller forventede resultater for porten. Endre de 21 låste filene. Nullstille budsjettet eller endre en plan som er skrevet.

</frozen-after-approval>

## I/O & Edge-Case Matrix

| Scenario | Input / tilstand | Forventet | Feil |
|---|---|---|---|
| Formell start, alt i orden | Gyldig lås, `startforbruk`, tom logg | `plan` og `startforbruk`, deretter én `forsok`-post per forsøk | – |
| Låsefila mangler eller er endret | `fasit-laas.json` mangler, eller én hash avviker | Hard stopp før noen post, melding som navngir fila | Avslutter med kode ≠ 0 |
| Det finnes allerede en plan | Loggen har `plan` | Avvist uten `--ny-evaluering "<begrunnelse>"`. Med flagget skrives en ny plan, og budsjettet regnes fortsatt kumulativt fra en ny `startforbruk` | – |
| Gjenopptakelse | Loggen har ferdige kjøringer | Ferdige kjøringer hoppes over, og forsøksnummeret fortsetter | – |
| Teknisk feil som kan prøves på nytt | `kvote`, `tidsavbrudd`, `nettverksfeil` eller `tjenestefeil` | Nytt forsøk, høyst 3 i alt. Etter 3 blir kjøringen `ikke_gjennomfort` | – |
| `ufullstendig_svar` | `stop_reason` er ikke `end_turn` | Loggført, ikke bestått og ingen nye forsøk | – |
| `ugyldig_nokkel` eller `intern_feil` | Feil fra porten | `forsok` og `stopp`. Resten blir `ikke_gjennomfort` | Kode ≠ 0 |
| Budsjettet rekker ikke | Gjenværende < verste tilfelle | `stopp` (`budsjett`), og resten blir `ikke_gjennomfort` | – |
| Ukjent tokenforbruk | `input_tokens`/`output_tokens` = `"ukjent"` | Kostnaden blir verste tilfelle, med `kostnad_kilde: anslag_verste_tilfelle` | – |
| Isolasjon av fasiten | Fasit med unike syntetiske markører | Ingen markør i noe argument til porten | – |

## Code Map

- `eval/forsokslogg.py` -- `Loggpost`-modellene (`plan`, `startforbruk`, `forsok`, `stopp`), en logg som bare får nye linjer, innlesing (`les_logg`, aktiv plan, `planlagte_kjoringer` (D2) og ferdige kjøringer)
- `eval/budsjett.py` -- konstantene (200 kr, 12 kr/USD, priser med kildehenvisning), `anslag_verste_tilfelle`, `kostnad`, `gjenstaende`
- `eval/laaskontroll.py` -- `kontroller_laas(rot)`, som gir en liste med feil. Uavhengig av testene, og bruker `hashlib`
- `eval/kjor_evaluering.py` -- kommandolinje (`--startforbruk`, `--planlagte-kjoringer`, `--begrunnelse-kjoringer`, `--ny-evaluering`) og `kjor(port, …)`, som kan testes med falsk port. Den ekte adapteren lages bare i `main()`
- `app/core/pipeline.py`, `app/core/kildekontroll.py`, `app/ki/prompts.py`, `app/ki/port.py` -- brukes uendret
- `tests/unit/test_eval_*.py` -- nye enhetstester, offline, med falsk port

## Tasks & Acceptance

**Execution:**
- [ ] `eval/forsokslogg.py` og `eval/budsjett.py`, med tester for loggformatet, at loggen bare får nye linjer, `"ukjent"`, budsjettformelen og at budsjettet er kumulativt
- [ ] `eval/laaskontroll.py`, med tester for manglende, endret, ny og fjernet fil og ugyldig form
- [ ] `eval/kjor_evaluering.py`, med tester for plan og startforbruk, at planen ikke kan endres, gjenopptakelse, nye forsøk per feiltype, maks 3, budsjettstopp, stopp ved nøkkelfeil, SM-2-tellingen og isolasjon av fasiten
- [ ] README og `deferred-work.md`: kjørekommandoen, at prisene må kontrolleres før 4.4, låsing av de nye regelfilene i 4.4, og at D3 er flyttet til 4.5
- [ ] Målrettet mutasjonstest av budsjett, lås, forsøksgrenser og logging. Skriptet vises før det kjøres

**Acceptance Criteria:**
- Gitt testsuiten, når `uv run pytest` kjøres, så består alle testene offline, uten ekte kall og uten nøkkel.
- Gitt ugyldig eller manglende lås, når en formell evaluering startes, så avsluttes den før noen post er skrevet.
- Gitt en falsk port, når evalueringen kjøres, så logges hvert forsøk straks, og budsjettet, forsøksgrensene og stoppreglene følger AD-15.
- Gitt Story 4.3, når den er ferdig, så er de 21 låste filene uendret, og ingen ekte KI-kall er gjort.

## Design Notes

- **Kostnad:** USD = input × pris_inn + output × pris_ut (per million tokens), og kr = USD × 12. Prisene (USD 0,10 / 0,50 per million tokens, fra arkitekturen) er merket «ikke verifisert, skal kontrolleres før 4.4».
- **Tegnanslaget:** det er bare et anslag. Med `max_tokens` = 8000 dominerer output-delen. Kostnaden per forsøk er i størrelsesordenen øre.
- **Feltnavn i `forsok`-posten**, som i `Demofil` (AD-20): `testkombinasjon`, `kjoring`, `forsok`, `utfall`, `stop_reason`, `request_id`, `input_tokens`, `output_tokens`, `kostnad_kr`, `kostnad_kilde`, `rasvar_tekst`, `sha256_rasvar`, `sha256_cv`, `sha256_annonse`, `sm2_ugyldige`, `sm2_fanget`.

## Verification

**Commands:**
- `uv run --offline --locked --no-sync pytest -q` -- forventet: alt består, og ingen ekte kall
- `uv run --offline --locked --no-sync ruff check . && uv run --offline --locked --no-sync ruff format --check .`
- `uv run --offline --locked --no-sync pytest -q tests/unit/test_fasitlaas.py` -- forventet: de 21 låste filene er uendret

## Arbeidsnotater (steg 3, 2026-12-14)

- Spesifikasjonen ble godkjent med presiseringer for punkt 6, 8, 11 og 14. Implementeringen ble gjort samlet.
- **Avbrutte forsøk** (presisering i steg 3): hvert forsøk skrives som to `forsok`-poster, `fase: "startet"` før kallet (med kostnaden i verste tilfelle) og `fase: "fullfort"` etter. Står bare startposten igjen, regnes forsøket som brukt, med kostnaden i verste tilfelle. Det teller mot grensen på tre, og kjøringen får nytt forsøk ved gjenopptakelse. Posttypene er fortsatt de fire i AD-15.
- **Budsjettgulv:** ved en ny evaluering er budsjettgrunnlaget det høyeste av oppgitt `startforbruk` og det loggen viser (tidligere grunnlag pluss registrerte kostnader).
- **Gjenopptakelse** avvises hvis modell, prompt, skjema, innstillinger, testkombinasjoner eller låsefila er endret etter planen, eller hvis evalueringen er stoppet.
- **`main()`** krever `--ekte-kall` og en gyldig lås før Konfig og klient lages. Testene kaller bare `main([])`, som avslutter før dette.
- Tester: `tests/unit/test_eval_kjoring.py` (47 tester). Hele suiten: 1651 bestått, 2 hoppet over. Ruff er rent.

## Arbeidsnotater (mutasjonstest, steg 4 og 5, 2026-12-14)

- **Mutasjonstest** (`mutasjoner-4-3.sh`, godkjent, 20 mutasjoner):
  - Første kjøring: 19 av 20 fanget. B7 overlevde fordi testen for verste tilfelle bare krevde «større enn brukerprompten». Testen krever nå nøyaktig summen av systemprompt, brukerprompt, svarskjema og `max_tokens`.
  - L1 ble først fanget indirekte, av en `FileNotFoundError`. Parameterrekkefølgen er endret, slik at L1 fanges av den tiltenkte låsestoppen.
  - Andre kjøring med det uendrede skriptet: 20 av 20 fanget. Modulene ble gjenopprettet, og de 56 vernede filene er uendret.
- **Samtidige kjøringer:** `kjor()` tar en eksklusiv `fcntl.flock` på `eval/`. Den er avhengig av plattformen (macOS og Linux), og Windows-støtte er ikke verifisert.
- **Steg 4** (én agent som bare leste) fant ingen kritiske eller vesentlige feil. Tre mindre feil ble rettet med godkjenning:
  - M1: en stopp-post som mangler etter en krasj, skrives ved gjenopptakelse.
  - M2: ugyldig UTF-8 i loggen gir `Loggfeil`.
  - M3: loggen kontrolleres som helhet: planrekkefølge, tilhørighet til aktiv plan, én `startforbruk`, ingen poster etter `stopp`, forsøk innenfor planen, sammenhengende forsøksnumre, `startet` før `fullfort` og ingen doble start- eller fullføringsposter.
- **Avsluttende kontroller:** 61 tester i `test_eval_kjoring.py`. Hele suiten: 1665 bestått og 2 hoppet over. Ruff og `git diff --check` er rene, de 21 låste filene er uendret, og `eval/logg/` finnes ikke.
