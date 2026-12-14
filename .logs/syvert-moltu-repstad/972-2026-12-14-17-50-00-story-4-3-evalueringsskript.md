# Story 4.3: evalueringsskript med forsøkslogg og budsjettkontroll

## 2026-12-14 kl. 17:50 — Syvert Moltu Repstad

### Oppgave
Lage evalueringsskriptet for den formelle evalueringen (AD-15). Hvert forsøk mot KI-tjenesten skal logges straks i en logg som bare får nye linjer. Det kumulative budsjettet på 200 kr skal holdes. Kjøringen skal ha hard stopp ved ugyldig fasitlås eller ugyldig logg, og fasiten skal holdes isolert fra modellen. Alt testes offline med falsk port, uten ekte KI-kall.

### Plan
- Spesifikasjon: `_bmad-output/implementation-artifacts/spec-4-3-evalueringsskript-med-forsokslogg-og-budsjettkontroll.md`. Beslutningspunktene 1–14 er godkjent med presiseringer for punkt 6, 8, 11 og 14.
- Steg 3: fire moduler i `eval/`, tester og dokumentasjon. Deretter målrettet mutasjonstest med skript som ble godkjent før kjøring.
- Steg 4: én samlet gjennomgangsrunde med én agent som bare leste. Rettingene M1–M3 ble godkjent før de ble gjort.

### Resultat
- **Nye moduler:**
  - `eval/budsjett.py`: 200 kr, 12 kr/USD og priser merket «ikke verifisert». Verste tilfelle er et anslag ut fra antall tegn i systemprompt, brukerprompt og svarskjema, pluss `max_tokens`.
  - `eval/forsokslogg.py`: modeller for `Loggpost`. Loggen får bare nye linjer og skrives til disk (fsync) etter hver post. Loggen kontrolleres også som helhet (M3).
  - `eval/laaskontroll.py`: kontroll av alle 21 hasher, formen og at nøyaktig de riktige filene er låst.
  - `eval/kjor_evaluering.py`: `kjor(port, …)` og kommandolinjen. Ekte kall gjøres bare med `--ekte-kall`.
- **Avbrutte forsøk:** hvert forsøk skrives som to poster, `startet` og `fullfort`. Står bare `startet` igjen, regnes forsøket som brukt, med kostnaden i verste tilfelle.
- **Budsjettgulv:** ved en ny evaluering kan budsjettet aldri nullstilles. Ukjent tokenforbruk koster det samme som verste tilfelle, aldri 0.
- **Andre vern:**
  - Låsen mot samtidige kjøringer bruker `fcntl.flock` og er avhengig av plattformen. Windows er ikke verifisert.
  - Planen kan ikke endres.
  - Gjenopptakelse gir ingen duplikater.
  - En stopp-post som mangler etter en krasj, skrives ved gjenopptakelse (M1).
  - Ugyldig UTF-8 i loggen gir `Loggfeil` (M2).
- **Tester:** `tests/unit/test_eval_kjoring.py` har 61 tester. De kjører offline med falsk port i `tmp_path`.
- **Mutasjonstest** (`mutasjoner-4-3.sh` i scratchpad, 20 mutasjoner):
  - Første kjøring: 19 av 20 fanget. B7 overlevde fordi testen for verste tilfelle var for svak, og testen ble strammet inn.
  - Andre kjøring med det uendrede skriptet: 20 av 20 fanget. L1 fanges nå av den tiltenkte låsestoppen («DID NOT RAISE»), ikke av en `FileNotFoundError`.
  - Modulene ble gjenopprettet, og de 56 vernede filene er uendret.
- **Kontroller:**
  - Hele suiten: 1665 bestått og 2 hoppet over.
  - Ruff og `git diff --check` er rene.
  - Alle 21 låste filer er uendret.
  - `eval/logg/` finnes ikke.
  - Ingen ekte KI-kall.
  - `pyproject.toml`, `uv.lock`, `app/` og testdataene er uendret.
- **Dokumentasjon:** README (raden for `eval/`) og seksjonen for Story 4.3 i `deferred-work.md`.
- **Status:** `sprint-status` er satt til `done`. Story 4.3 er committet som `e9d18de` etter Syverts godkjenning.

### Åpne punkter
- Story 4.4: kontroller prisene i `eval/budsjett.py` mot Anthropics gjeldende prisliste før første ekte kall.
- Story 4.4: foreslå at de fire nye modulene i `eval/` legges inn i `eval/fasit-laas.json` (`regler`) før første formelle kjøring. Det krever Syverts godkjenning.
- Windows-støtte for evalueringsskriptet (`fcntl`) er ikke verifisert.
- Story 4.5: utled `ikke_gjennomfort` for kjøringer der alle tre forsøkene er brukt opp, fra loggen.
