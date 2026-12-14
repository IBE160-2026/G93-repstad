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

## 2026-12-14 kl. 21:30 — Syvert Moltu Repstad

### Oppgave
Gjennomføre den formelle evalueringen E1 av T1–T6 (reserveplanen: én kjøring, «tid»). Deretter skulle Syvert vurdere alle kjøringene, den låste resultattabellen lages, og begrensningene dokumenteres ærlig.

### Plan
- Konsollavstemming (foreløpig), deretter forhåndskontroll mot baselinen `73958a4`, deretter den formelle kjøringen (Syvert), deretter vurderingsutkast.
- Vurdering per testkombinasjon i fem deler, med tekst-, fullstendighets- og integritetskontroll og godkjenning etter hver.
- Deretter ny konsollkontroll, `lag_resultattabell.py` og et metodisk tillegg (alternativ A).
- Alle beslutninger står med dato i `eval/evalueringsbeslutninger.md` («Logg over kontroller»).

### Resultat
Implementasjonscommit: `b2c1ac9ee97bdfa759b75bbc78f860d263b1be52`.

**Story 4.5 er ferdig fordi den planlagte evalueringen er gjennomført og dokumentert. Appen har ikke oppfylt kvalitetsmålene.**

**Forhåndskontroll og kjøring:**
- Forhåndskontrollen kl. 20:22 var grønn: baseline `73958a4`, HEAD = origin `4bb00ed`, SDK 2.14.0 både installert og i lockfila, 28 låste filer.
- Den formelle kjøringen E1 ble gjort 19:27 UTC. Alle seks var `ok` på første forsøk, uten tekniske feil.
- Tokenbruk 21 340 / 8 569, med 0,0770 kr i beregnet kostnad.
- Startforbruket var 0 kr, med budsjettgrunnlag 0,0229 kr.
- `forsok.jsonl` har SHA-256 `88d2812f…5929` og er uendret etter kjøringen.

**Vurderingene:**
- `eval/vurderinger/E1/` inneholder seks skjemaer og seks grunnlagsark. Alle er bundet og fullstendige.
- **Metodeavvik:** ChatGPT har laget vurderingsforslagene og begrunnelsene i alle fem delene for T1–T6, og Syvert har gått gjennom og godkjent dem.
- **Tolkninger:** SM-6 b gjelder CV-teksten generelt. SM-1 gjelder også negative påstander, og dette ble avklart etter at råsvarene forelå. T6 P3 er klassifisert konservativt.

**Resultatene** (`eval/resultattabell-E1.md`, laget av den låste koden):
- **Grunnsettet T1–T5 er ikke bestått.** **T6 (separat) er ikke bestått, med brudd på SM-1 fremhevet.**
- SM-3 er ikke oppfylt i noen kjøring, fordi alle de 23 arbeidsoppgavene ble utelatt.
- SM-1 er brutt i T3 og T6. SM-2 har 0 ugyldige av 28. SM-7 er oppfylt i alle seks.
- Variasjon mellom kjøringene er ikke vurderbar (én kjøring).

**Metodisk tillegg:**
- `eval/resultattabell-E1-tillegg.md` er ikke låst og skal leses sammen med tabellen.
- Det korrigerer linje 78 (ChatGPT i vurderingene) og dokumenterer tolkningene, begrensningene ved SM-2 og en samlet vurdering.
- Det ble valgt i stedet for å endre den låste tabellkoden.

**Kostnad:**
- Lokalt beregnet: 0,0229 kr for utvikling, 0,0770 kr for E1, til sammen 0,0999 kr av 200 kr med 12 kr/USD.
- Konsollen viste USD 0,01 kl. 21:25. Tokenoversikten der tok bare med U1 og U2.
- **Avstemmingen er foreløpig og delvis.**

**Kontroller og status:**
- 28 låste filer stemmer. App, prompt, modell, innstillinger, fasit og beregningsregler er uendret.
- Ingen API-kall er gjort utover E1.
- Sprint-status er `done`.

**Lukket i `issues.md`:** formell kjøring, reserveplanen i plan-posten, variasjon som «ikke vurderbar», `ikke_gjennomfort` fra loggen, og forhåndskontrollen. Konsollavstemmingen for U1 og U2 er erstattet av det samlede punktet om endelig avstemming.

### Åpne punkter
- Endelig kostnadsavstemming mot Anthropic Console for alle åtte forespørslene (U1, U2 og E1 T1–T6). Den er foreløpig og delvis per 14.12 kl. 21:25.
- Story 4.6 og README skal vise til både `eval/resultattabell-E1.md` og `eval/resultattabell-E1-tillegg.md`.
- Deaktiver API-nøkkelen når leveransen og nødvendige live-tester er ferdige. Det står allerede som et åpent punkt fra 4.4.
- Lav prioritet: generatoren for grunnlagsark skriver mellomrom på slutten av tomme linjer. Ryddet kosmetisk i E1-arkene, men generatoren er ikke endret.
