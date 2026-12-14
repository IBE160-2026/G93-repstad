# Opphav til tall og kildemateriale til refleksjonsrapporten (Story 5.3)

**Laget:** 2026-12-15 · **Krav:** U-9, PF-10, LF-3, PRD §7.1 · **Spesifikasjon:** [spec-5-3](spec-5-3-opphavstabell-og-kildemateriale.md)

> Dette er en oversikt over kildemateriale, ikke rapporttekst. Story 5.3 har ikke produsert eller endret refleksjonsrapporten.
>
> **KI-bruk i refleksjonsrapporten (opplyst av Syvert 2026-12-15):** ChatGPT har bistått med strukturering og formulering, basert på Syverts egne erfaringer og refleksjoner og på det dokumenterte prosjektarbeidet. Syvert har ansvaret for innholdet og den endelige kvalitetssikringen. Om denne bruken er et avvik fra PF-10 og LF-3, er ikke vurdert her. Dokumentet påstår derfor ikke at kravene er fullt oppfylt.

**Begreper:**
- **KI** betyr KI-assistenten Claude (BMAD-coach og Claude Code), med mindre ChatGPT er nevnt.
- **Foreslått av** er den som først la fram tallet.
- **Besluttet av** er den som godkjente det.
- At Syvert har godkjent et KI-forslag, betyr ikke at Syvert foreslo det.

**Hva memloggene viser:** memloggene merker en del poster med `(by user)` eller `(by coach)`. `(by user)` på en beslutning betyr at Syvert besluttet, ikke at Syvert foreslo. Står det ikke hvem som foreslo, er feltet merket **«ikke registrert»**. Det er ikke rekonstruert.

**Forkortelser for kilder:**
- **AM:** arkitekturmemloggen, [`.memlog.md`](<../planning-artifacts/architecture/architecture-AI CV & Job Application Assistant-2026-11-27/.memlog.md>), med linjenummer.
- **EB:** [`eval/evalueringsbeslutninger.md`](../../eval/evalueringsbeslutninger.md).

## 1. Opphavstabell

**Avgrensning:** tallene og tersklene fra PRD-en står allerede i opphavstabellen i oppfølgingsfila ([«Opphav til tall og terskler»](<../planning-artifacts/prds/prd-AI CV & Job Application Assistant-2026-11-05/oppfolging-tilbakemelding-prd.md>)), og de gjentas ikke her:
- tegngrensene 300, 200 og 15 000
- 60 s som utgangspunkt
- budsjettet på 200 kr
- 3 kjøringer med reserveplan
- høyst 3 forsøk per kjøring
- kontrastmålene 4,5:1 og 3:1
- 80 %-målene
- antall testkombinasjoner

Tabellen under dekker tall som ble innført eller endret i arkitekturen og implementeringen. Versjonsnumre, antall felt og designmål fra UX (for eksempel 1024 px og 2 s for «Kopiert ✓») regnes ikke som terskler her.

| Tall eller terskel | I koden | Foreslått av | Besluttet av, dato | Kilde | Hvordan det er kontrollert |
|---|---|---|---|---|---|
| **60 s** total frist rundt hele KI-kallet (presisering av PRD-tallet), med SDK-timeout som sikring | `FRIST_S` i `app/ki/anthropic_kilde.py`, kopiert i `eval/lag_demofiler.py` | Ikke registrert. AM 57 registrerer bare at «E1–E6» ble godkjent | Syvert, 2026-11-27 | AM 57 | `tests/unit/test_anthropic_kilde.py`. En test holder kopien i `lag_demofiler.py` lik verdien. Alle fullførte forsøk i U1, U2 og E1 fikk utfall `ok`, så ingen nådde fristen |
| **70 s** frist i nettleseren | `FRIST_MS` i `web/js/api.js` | Ikke registrert (som over) | Syvert, 2026-11-27 | AM 57 | Ingen egen automatisk test av verdien 70 s er funnet |
| **0 nye forsøk i SDK-en** (`max_retries=0`) | `app/ki/anthropic_kilde.py` | KI (`by coach`, «følger av presisering 7») | Registrert som coachbeslutning. Syverts godkjenning står ikke som egen post | AM 43; EB, tabellen øverst | `tests/unit/test_anthropic_kilde.py` |
| **`max_tokens=8000`**, ingen utvidet tenking | `MAX_TOKENS` i `app/ki/prompts.py` | Ikke registrert | Syvert, 2026-11-27, som foreløpig. Låst før E1 | AM 67 og AM 74; EB | `tests/unit/test_prompts.py`. Innstillingene logges ved hvert forsøk. Alle fullførte forsøk i U1, U2 og E1 fikk utfall `ok` med `stop_reason` `end_turn`, så ingen ble avkortet |
| **12 kr/USD** budsjettkurs | `KURS_KR_PER_USD` i `eval/budsjett.py` | Ikke registrert. U-9 regner den som «innført i arkitekturen» | Syvert, 2026-11-27, som «foreløpig budsjettantakelse, ikke bekreftet kurs» | AM 75; EB «Priser og budsjett» | Ikke kontrollert mot faktisk kurs (står som antakelse i EB og README) |
| **Tokenanslag A:** omtrent 4 000 input- og 2 500 output-tokens per kall, omtrent 150 kall | – | Ikke registrert (`assumption` uten forfatter) | Ingen egen beslutning registrert | AM 36 | Faktisk bruk i E1: 21 340 input og 8 569 output for 6 kall, altså omtrent 3 560 og 1 430 per kall (README, resultattabell-E1) |
| **Tokenanslag B:** omtrent USD 0,002 typisk og 0,006 verste tilfelle per kall, under omtrent 10 kr samlet | – | KI («Opphav: coach») | Ingen egen beslutning registrert. Merket som foreløpig, «kontrolleres i implementeringen» | AM 83 | Lokalt beregnet samlet kostnad hittil er omtrent 0,10 kr. Konsollavstemmingen er foreløpig og delvis |
| **3–4 tegn per token** (estimat) og budsjettkontroll med verste tilfelle | `eval/budsjett.py` (anslaget regner hvert tegn som én token, pluss 8000 output-tokens) | Estimatet: ikke registrert. Regelen om verste tilfelle: del av Syverts beslutning | Syvert, 2026-11-27 (AM 67). Implementert i Story 4.3/4.4 | AM 67; EB «Priser og budsjett» | `tests/unit/test_eval_kjoring.py` og `test_eval_utvikling.py` |
| **100 krav og 1 000 tegn** per kravfelt | `MAKS_KRAV` og `MAKS_KRAVFELT` i `app/core/inputkontroll.py`, brukt i `app/core/modeller.py` | KI («Opphav: coach») | Gjort til felles konstanter i coachens sluttkontroll (AM 86, `by coach`). Syverts godkjenning av selve tallene står ikke som egen post | AM 83, AM 86 | `tests/unit/test_inputkontroll.py`, `test_modeller.py`, `tests/api/test_soknadsutkast.py` |
| **Største forespørselskropp:** 1 MiB, **endret til 4 MiB** | `MAKS_BYTE` i `app/api/sikkerhet.py` | 1 MiB: KI-utkastet til spesifikasjonen for Story 1.8. 4 MiB: funn R3 i KI-gjennomgangen av Story 2.4 | Syvert, ved godkjenning av spesifikasjonen (1.8) og av funnene (2.4), 2026-12-12 | [spec-1-8](spec-1-8-ingen-lagring-ingen-logging-lukket-server.md) linje 48; [spec-2-4](spec-2-4-endepunkt-for-nytt-soknadsutkast.md) linje 163; [sesjonslogg 982](../../.logs/syvert-moltu-repstad/982-2026-12-12-22-15-44-story-2-4-endepunkt-for-nytt-soknadsutkast.md) linje 48 | `tests/api/test_sikkerhet.py` og `test_soknadsutkast.py`: den største gyldige kroppen godtas |
| **Priser:** USD 0,10 og 0,50 per million tokens (prompt ≤ 100 000) | `PRIS_*` i `eval/budsjett.py` | KI hentet dem fra Anthropics offisielle sider (27.11 og 14.12) | Syvert (valg av modell 27.11; verifisert 14.12 før E1) | AM 32 (undersøkt 27.11) og AM 37 (valg av modell); EB «Priser og budsjett» | Kontrollert mot prissiden 14.12.2026, uten ny kontroll senere |
| **Høyst 8 utviklingsforsøk** (U1 og U2) | `eval/kjor_utvikling.py` | Ikke registrert | Del av den godkjente spesifikasjonen for Epic 4; nye kall krever Syverts godkjenning | EB linje 54 | 2 av 8 brukt (EB linje 75); `tests/unit/test_eval_utvikling.py` |
| **Én formell kjøring** per testkombinasjon (reserveplanen) | `planlagte_kjoringer: 1` i forsøksloggen | Reserveplanen: se PRD-tabellen. Valget av én kjøring: Syvert | Syvert, 2026-12-14, før noen formell kjøring, med begrunnelsen «tid» | EB «Antall kjøringer (reserveplan)», linje 41 | Variasjonen mellom kjøringer er derfor ikke undersøkt (se avsnitt 4) |
| **Port 8000**, binding til 127.0.0.1 | `PORT` i `app/api/main.py` | Ikke registrert | Syvert, 2026-11-27 | AM 61 | `tests/api/test_sikkerhet.py`. README beskriver løsningen ved opptatt port |
| **Kantfarge #16A34A** for «Kopiert ✓» (endret fra #86EFAC i DESIGN.md) | `--farge-success-border` i `web/css/tokens.css` | KI (Claude Code), etter kontrastmåling | Syvert, regelen i spesifikasjonen for 5.2 (2026-12-14) og beslutningen om å beholde DESIGN.md | [tilgjengelighetskontroll-5-2](tilgjengelighetskontroll-5-2.md), avsnitt 3.1 | `tests/browser/test_kontrast.py` (3,30:1); `AVVIK_FRA_DESIGN` i `tests/unit/test_frontend_struktur.py` |

**Opphav som ikke kan bekreftes:** for åtte tall er forslagsstilleren ikke registrert: 60 s- og 70 s-presiseringen, `max_tokens`, 12 kr/USD, tokenanslag A, 3–4 tegn per token, 8 utviklingsforsøk og port 8000. Kildene kan ikke avgjøre om det var KI eller Syvert som foreslo dem. Den lokale samtaleloggen fra arkitekturøkten (se avsnitt 3) er ikke gjennomgått for denne storyen.

## 2. Kildemateriale

| Materiale | Sti | Hva det er |
|---|---|---|
| **Memlogger** (beslutningslogger fra BMAD) | [brief](<../planning-artifacts/briefs/brief-AI CV & Job Application Assistant-2026-09-26/.memlog.md>), [PRD](<../planning-artifacts/prds/prd-AI CV & Job Application Assistant-2026-11-05/.memlog.md>), [UX](<../planning-artifacts/ux-designs/ux-AI CV & Job Application Assistant-2026-11-11/.memlog.md>), [arkitektur](<../planning-artifacts/architecture/architecture-AI CV & Job Application Assistant-2026-11-27/.memlog.md>) | Oppsummerte beslutninger, antakelser og hendelser, delvis merket `by user` eller `by coach` |
| **Oppfølging av faglærers tilbakemelding** | [oppfolging-tilbakemelding-prd.md](<../planning-artifacts/prds/prd-AI CV & Job Application Assistant-2026-11-05/oppfolging-tilbakemelding-prd.md>) | Svar på tilbakemeldingen og opphavstabellen for PRD-tallene |
| **Sesjonslogger** | [`.logs/syvert-moltu-repstad/`](../../.logs/syvert-moltu-repstad/), 33 filer (999–967), og [`issues.md`](../../.logs/syvert-moltu-repstad/issues.md) | Oppgave, plan, resultat og åpne punkter per økt (oppsummert) |
| **Samlet rapport fra Reviewer Gate** | [samlet-rapport.md](<../planning-artifacts/architecture/architecture-AI CV & Job Application Assistant-2026-11-27/reviews/samlet-rapport.md>), og de åtte delrapportene i samme mappe | KI-gjennomganger av arkitekturen: 1 kritisk, 11 høye, 13 middels og 16 lave funn (AM 71) |
| **Spesifikasjoner per story** | `_bmad-output/implementation-artifacts/spec-*.md` (denne mappen) | Avklaringer, Syverts presiseringer og arbeidsnotater |
| **Utsatte punkter** | [deferred-work.md](deferred-work.md) | Funn som er utsatt eller godtatt, med begrunnelse |
| **Evalueringsskjemaer** | [`eval/vurderinger/E1/`](../../eval/vurderinger/E1/) (`T{n}-k1.json` og `-grunnlag.md`) | Vurderingen per testkombinasjon |
| **Resultattabell og tillegg** | [resultattabell-E1.md](../../eval/resultattabell-E1.md), [resultattabell-E1-tillegg.md](../../eval/resultattabell-E1-tillegg.md) | Resultater og metodiske tolkninger |
| **Evalueringsbeslutninger** | [evalueringsbeslutninger.md](../../eval/evalueringsbeslutninger.md) | Modell, innstillinger, priser, plan og kontroller |
| **Fasitens opphav** | [fasit-opphav.md](../../eval/fasit-opphav.md) | Opphav per krav (KI-assistert fasit) |
| **Forsøkslogger og råsvar** | [`eval/logg/forsok.jsonl`](../../eval/logg/forsok.jsonl), [`eval/logg/utvikling.jsonl`](../../eval/logg/utvikling.jsonl) | Ordrette råsvar fra modellen, med metadata |
| **Tilgjengelighetskontroll** | [tilgjengelighetskontroll-5-2.md](tilgjengelighetskontroll-5-2.md) | Målinger, funn og manuell kontroll |

## 3. Hvor promptene finnes

| Type | Hvor | Ordrett? | Merknad |
|---|---|---|---|
| **Promptene appen bruker** (system- og brukerprompt, versjon `p2`) | `app/ki/prompts.py` (versjonert i git) | **Ja** | Historikken over endringer står i git-loggen |
| **KI-svar fra appens kall** | `eval/logg/*.jsonl` | **Ja** (råsvar) | Gjelder U1, U2 og E1 |
| **Syverts instrukser til Claude Code** i implementeringen | Ikke i repoet | **Nei** | Sesjonsloggene oppsummerer oppgaven. Spesifikasjonene gjengir enkelte presiseringer, noen som korte ordrette sitater |
| **Lokale samtalelogger fra Claude Code** (PRD-økten, arkitekturøkten og implementeringsøktene) | På Syverts maskin, utenfor repoet. Ikke committet | Trolig ordrett | Oppfølgingsfila oppgir at PRD-økten 2026-11-05 ble brukt til å kontrollere opphav. Om loggene er komplette for alle øktene, er **ikke kontrollert**. De er ikke gjennomgått for denne storyen |
| **ChatGPT-samtaler** (fasit T1–T6, vurderingsforslag, veiledning ved manuell tastaturkontroll) | Utenfor repoet. Ikke tilgjengelige for Claude | Ukjent | Bruken er dokumentert i `fasit-opphav.md`, i tillegget til resultattabellen og i `tilgjengelighetskontroll-5-2.md`, men selve samtalene er ikke dokumentert |
| **BMAD-memlogger** | Se avsnitt 2 | **Nei** | Oppsummerte beslutninger, ikke prompter |

**Historikken er ikke komplett.** Ingen prompter er rekonstruert. Det som står i sesjonslogger og memlogger, er oppsummeringer laget i øktene, delvis av KI.

## 4. Dokumenterte metodiske avvik

| Avvik | Konsekvens | Kilde |
|---|---|---|
| **Fasiten er KI-assistert:** T1 er laget med bistand fra ChatGPT, og T2–T6 er forslag fra ChatGPT som Syvert har kvalitetssikret og godkjent. NFR-10, PF-16 og akseptansekriteriet om manuell fasit i Story 4.2 er ikke oppfylt | Fasiten og appen kan dele tolkningsfeil. Omfanget av det er ikke målt | [fasit-opphav.md](../../eval/fasit-opphav.md); [sesjonslogg 973](../../.logs/syvert-moltu-repstad/973-2026-12-14-16-07-54-story-4-2-fasit-t1-t6.md) linje 22–26 |
| **Vurderingene er KI-assistert:** ChatGPT har laget vurderingsforslagene og begrunnelsene, og Syvert har gått gjennom og godkjent dem | Ikke en uavhengig menneskelig evaluering | [resultattabell-E1-tillegg.md](../../eval/resultattabell-E1-tillegg.md); [sesjonslogg 970](../../.logs/syvert-moltu-repstad/970-2026-12-14-20-14-21-story-4-5-formell-evaluering-og-aerlig-resultattabell.md) linje 66 |
| **Én vurderer** | Samsvar mellom vurderere er ikke kontrollert | resultattabell-E1-tillegg.md; README |
| **Én formell kjøring** per testkombinasjon | Variasjonen mellom kjøringer er ikke undersøkt | EB linje 41 |

## 5. Beslutninger der KI-forslag ble avvist, endret eller korrigert

| # | Hva KI foreslo eller gjorde | Hva som skjedde | Kilde |
|---|---|---|---|
| 1 | Alternativer til arkitektur og stack: Next.js/React, Streamlit, Gemini, Mistral | Syvert forkastet dem med begrunnelse | AM 15 (Next.js, Streamlit) og AM 38 (Gemini, Mistral) |
| 2 | Arkitekturforslaget med porter og adaptere | Syvert presiserte åtte punkter, blant annet «lett variant», og at tilstanden bare skal ligge i nettleserens minne | AM 23–30 |
| 3 | Demomodus som adapter bak KI-porten (tidligere godkjent) | Beslutningen ble endret etter at KI påviste død kode og svakere FR-16. Syvert godkjente endringen | AM 51–52 |
| 4 | Ulikt sett av mellomromstegn i Python og JavaScript (funnet av KI) | Ett eksplisitt tegnsett ble innført | AM 66 |
| 5 | Påstand i Spike 2 om «uten advarsler» | KI korrigerte senere: påstanden gjaldt bare `TestClient`, ikke importen av FastAPI | AM 98 |
| 6 | Funn M-a og M-c i KI-sluttkontrollen | Funnene var falske, og postene fantes. Dokumentert som falske funn | AM 87 |
| 7 | Reviewer Gate (KI-gjennomgang) | Syvert godkjente rettelser for K1, H1–H11, M1–M9 og M13. M10–M12 ble utsatt med ansvar og tidspunkt | AM 72; samlet-rapport.md |
| 8 | KI-utkastet til fasit T1 | Korrigert etter forslag fra ChatGPT og godkjenning fra Syvert (F10 og F6) | sesjonslogg 973 linje 28 |
| 9 | Mutasjonstester av fasitkontrollen | 2 av 15 mutanter overlevde først. Kontrollen ble rettet (F1 og L4), og deretter ble 15 av 15 fanget | sesjonslogg 973 linje 19 |
| 10 | En tidligere formulering om vurderingene | Rettet med eksplisitt opplysning om ChatGPT-bistand | sesjonslogg 970 linje 77 |
| 11 | README-setninger om at KI-adapteren ikke var prøvd | Rettet etter Syverts presisering (analysekallet er prøvd i U1, U2 og E1, men ikke alle funksjonene) | [sesjonslogg 969](../../.logs/syvert-moltu-repstad/969-2026-12-14-22-11-10-story-4-6-ekte-lagrede-svar-til-demomodus.md) linje 36 og 44 |
| 12 | KI-utkastet til README i Story 5.1 | Syvert krevde seks presiseringer: ingen kategorisk påstand om FR-1–FR-22, kostnaden beskrevet som foreløpig, riktige kildehenvisninger, målgruppen fra briefen, tolkningene bak SM-1, og «uredigerte KI-svar» | [sesjonslogg 968](../../.logs/syvert-moltu-repstad/968-2026-12-14-22-31-01-story-5-1-ferdigstilt-readme.md), «Resultat» |
| 13 | Fargen #86EFAC fra DESIGN.md (KI-designet), 1,40:1 | Rettet til #16A34A. DESIGN.md ble beholdt etter Syverts beslutning | tilgjengelighetskontroll-5-2.md 3.1 |
| 14 | Dialoglogikk i `web/js/main.js` (skrevet med KI) | Kappløpsfeil funnet av KIs egen tastaturtest. Rettet etter Syverts godkjenning, med regresjonstest | tilgjengelighetskontroll-5-2.md 3.2 |
| 15 | Utkastfeltet uten egen `<label>` | Syvert beholdt løsningen og dokumenterte avviket fra ordlyden i NFR-20 | tilgjengelighetskontroll-5-2.md avsnitt 6 |

Listen er et utvalg av dokumenterte eksempler. Den er ikke fullstendig.
