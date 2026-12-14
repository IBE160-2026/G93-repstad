# Story 4.4: klargjøring for formell evaluering

## 2026-12-14 kl. 19:46 — Syvert Moltu Repstad

### Oppgave
Gjøre den formelle evalueringen klar uten å bruke T1–T6 på forhånd (PF-17). Det omfattet:
- to fiktive utviklingseksempler og et utviklingsskript med egen logg (`formell: false`)
- kumulativ budsjettkontroll på 200 kr uten dobbelttelling eller tap av kostnader
- verifisering av modell og priser mot Anthropics offisielle kilder
- to kontrollerte ekte utviklingskall etter Syverts godkjenning
- dokumentasjon av beslutninger, målinger og metodiske begrensninger
- utvidelse av fasitlåsen etter godkjenning

### Plan
BMAD steg 1–5 etter [spesifikasjonen](../../_bmad-output/implementation-artifacts/spec-4-4-klargjoring-for-formell-evaluering.md):
1. beslutningspunkter
2. spesifikasjon og godkjenning av U1 og U2
3. implementering og verifisering
4. én samlet gjennomgang
5. logg, staging og sikkerhetskontroll

Hvert ekte kall, hver retting og låseendringen ble godkjent av Syvert hver for seg.

### Resultat
**Utviklingseksemplene:**
- `data/utviklingseksempler/` inneholder U1 (norsk) og U2 (norsk CV og engelsk annonse).
- Eksemplene er KI-utkast fra Claude, gjennomgått, justert og godkjent av Syvert (NFR-1).

**Kode:**
- `eval/kjor_utvikling.py` er ny. Den har:
  - egen logg, `eval/logg/utvikling.jsonl`, og økter D1, D2, …
  - samme `fcntl`-lås som det formelle skriptet
  - avvisning av kjøring når den formelle loggen har en plan
  - høyst 8 forsøk
  - krav om `--nytt-kall "<begrunnelse>"` etter ethvert kall og etter en stopp
  - `--rapport`
  - avslutningskode 1 ved enhver stopp
- `eval/forsokslogg.py`:
  - `formell` er nå `bool`, og ID-ene er `E<n>` eller `D<n>`.
  - Sammenhengskontrollen har en egen modus for utviklingsloggen.
  - `budsjettgulv` går nå per startforbruk-post.
- `eval/kjor_evaluering.py`:
  - den felles låsen `eneste_kjoring`
  - `les_tekst(…, mappe)`
  - grunnlaget for en ny formell plan er det høyeste av konsolltallet, det formelle gulvet og utviklingsgulvet.

**Tester og verifisering:**
- `tests/unit/test_eval_utvikling.py` er ny, med 32 tester. De dekker blant annet avbrudd, omgåelse av stopp, avslutningskoder og `request_id` lik «ukjent».
- Prisene er verifisert mot Anthropics prisside og ført i `eval/budsjett.py`: USD 0,10/0,50 per million tokens for prompter opptil 100 000 tokens.
- Modell-ID-en `claude-haiku-5-5`, `thinking: disabled` og strukturert output er verifisert mot den offisielle dokumentasjonen.
- Kontoen ble kontrollert uten at nøkkelen ble vist: formatkontroll og et gratis modelloppslag. Nøkkelen var først lagret feil to ganger, og Syvert rettet det.

**Ekte utviklingskall** (kjørt av Syvert):
- U1 ga `ok` på første forsøk med `req_011Ci26QYKRmH2pqZsREoMwi`.
- U2 ga `ok` på første forsøk med `req_011Ci26gWKZpF2XYGZ2NR7gS`.
- Beregnet kostnad var 0,0229 kr til sammen, mot et forhåndsestimat på 0,1103 kr. Konsollen viste ennå 0 USD.
- Den faglige vurderingen var god, med observasjoner som er dokumentert.
- Syvert avsluttet utviklingskallene.

**Dokumentasjon:**
- `eval/evalueringsbeslutninger.md` er ny. Den beskriver:
  - modell, innstillinger og priser med kilder
  - budsjett og reserveplan (1 kjøring, «tid»)
  - godkjenningen av U1 og U2
  - målingene med tre ulike kostnadstall
  - faglige observasjoner og metodiske begrensninger
  - fasitlåsen som integritetskontroll
  - forhåndskontrollen mot godkjent Git-commit
- README og `deferred-work.md` sier at evalueringsskriptene krever Unix.

**Steg 4:**
- Ingen kritiske eller alvorlige funn. M1, M2 og L1–L3 er rettet etter godkjenning.
- Den strengere regelen for nye kall er ført inn i spesifikasjonen.

**Fasitlåsen** er utvidet fra 21 til 26 filer med de fem evalueringsskriptene under `regler`:
- Den ble erstattet atomisk.
- Datoen og de 21 hashene er uendret, og diffen mot `8d3c07f` viser bare tillegg.
- App, avhengigheter, fasit og testdata er uendret.
- Utviklingsloggen er uendret, og den formelle loggen er ikke opprettet.

**Avvik fra arbeidsreglene:** én redigering med Python i heredoc. Avviket er dokumentert i spesifikasjonen og registrert av Syvert.

**Tester:** hele suiten ga 1702 bestått og 1 hoppet over. Ruff og `git diff --check` er rene.

**Sprint-status:** `done`. Story-commit `3b3bb45` (godkjent implementasjonscommit for forhåndskontrollen), pushet etter Syverts godkjenning.

Lukket i `issues.md`:
- kreditt (PF-7)
- antall kjøringer (PF-4)
- utviklingseksempler (PF-17)
- `transform_schema` godtatt av Anthropic
- datatesten for utviklingseksemplene
- utvidelse av låsens regelfiler
- prisene
- de nye modulene i låsen

### Åpne punkter
- Konsollavstemming for U1 og U2: forventet 2 forespørsler og omtrent USD 0,002, mot beregnet 0,0229 kr.
- Forhåndskontroll mot godkjent Git-commit (app, prompt, avhengigheter, fasit, testdata og `eval/`) før formell start og ved hver gjenopptakelse. Resultatet og commit-hashen føres i `eval/evalueringsbeslutninger.md`.
- Ta de faglige observasjonene fra U1 og U2 med i resultattabellen og refleksjonsrapporten (Story 4.5–4.6): korte utkast, norsk utkast til engelsk annonse, forslag som forutsetter at brukeren faktisk har erfaringen, og at ordrette sitater ikke beviser semantisk korrekthet.
- API-nøkkelen utløper etter 30 dager. Deaktiver den i konsollen når prosjektet er levert og evaluert.
