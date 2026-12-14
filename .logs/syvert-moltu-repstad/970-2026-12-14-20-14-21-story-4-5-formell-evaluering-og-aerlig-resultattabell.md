# Story 4.5: formell evaluering og ærlig resultattabell

## 2026-12-14 kl. 20:14 — Syvert Moltu Repstad

### Oppgave
Kjøre den formelle evalueringen av T1–T6 én gang (reserveplanen, «tid»), la Syvert vurdere svarene manuelt etter §8.1, og rapportere resultatet ærlig i en resultattabell. Alt verktøy skal være laget, testet offline og låst **før** de formelle svarene er kjent. Denne økten dekker verktøyet og den nye baselinen. Selve kjøringen, vurderingene og tabellen gjenstår.

### Plan
- Spesifikasjon: [spec-4-5](../../_bmad-output/implementation-artifacts/spec-4-5-formell-evaluering-og-aerlig-resultattabell.md), godkjent av Syvert.
- De fire skriptene og testene ble laget offline. Deretter fulgte én gjennomgang, rettingene L1 og L2, utvidelse av `REGLER`, utvidelse av låsen fra 26 til 28 filer, og commit og push som ny baseline (etter godkjenning).
- Deretter: konsollavstemming, forhåndskontroll, godkjenning, formell kjøring (Syvert), utkast, Syverts vurderinger, kontroll av vurderingene og resultattabellen.

### Resultat
**Nye skript:**
- `eval/forhandskontroll.py`: forhåndskontroll mot baselinen.
- `eval/lag_vurderingsutkast.py`: skjemaer der bare de mekaniske feltene er fylt ut, og grunnlagsark. Ingen vurderinger, og ingen overskriving.
- `eval/kontroller_vurderinger.py`: bindingen til loggen og fasiten, og fullstendighet mot råsvaret (D3).
- `eval/lag_resultattabell.py`: følger malen og NFR-11, med T6 separat, tekniske feil, budsjettstopp og kostnaden for hele prosjektet (D4 og D5).

**Tester og kontroller:**
- `tests/unit/test_eval_vurdering.py` har 33 tester med konstruerte data og falsk port.
- Hele suiten ga 1735 bestått og 1 hoppet over. Ruff og `git diff --check` er rene.

**Låsen** er utvidet fra 26 til 28 filer:
- `kontroller_vurderinger.py` og `lag_resultattabell.py` er lagt til.
- Hashen for `laaskontroll.py` er endret med vilje, fra `06bb2071…` til `21af51b5…`, fordi bare `REGLER` er utvidet.
- De øvrige 25 hashene og datoen er uendret.
- Hashene står i `eval/evalueringsbeslutninger.md`.

**Kontrollert uendret mot `3b3bb45`:** app, prompt, avhengigheter, fasit, testdata, beregningsreglene og kjørescriptene. Utviklingsloggen er uendret. Ingen formelle API-kall er gjort, og `forsok.jsonl` finnes ikke.

Forhåndskontrollen i `evalueringsbeslutninger.md` er revidert: omfanget, baseline mot HEAD, og hvordan resultatet dokumenteres.

Lukket i `issues.md`: D3 og D4–D5, implementert som verktøy.

Implementasjonsbaseline: `73958a4b074e4264b9da96f36cd0d7d2bc8c6c9c`, pushet etter Syverts godkjenning. Status `in-progress` til den formelle evalueringen, vurderingene og tabellen er ferdige.

### Åpne punkter
- Formell kjøring av T1–T6. Før den: konsollavstemming og forhåndskontroll mot den nye baselinen. Etter den: Syverts manuelle vurderinger, kontroll av vurderingene og `eval/resultattabell-E1.md`.
