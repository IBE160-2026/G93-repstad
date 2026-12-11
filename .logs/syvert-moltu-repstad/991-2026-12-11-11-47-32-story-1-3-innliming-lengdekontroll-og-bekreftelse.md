# Story 1.3 – innliming, lengdekontroll og bekreftelse

## 2026-12-11 kl. 11:47 — Syvert Moltu Repstad

### Oppgave
Pushe loggcommiten fra Story 1.2 og implementere Story 1.3 med bmad-build steg 1–4. Det gjelder seksjon 1 med tegnteller, lengdekontroll etter AD-14 (i nettleseren og på serveren) og personvernbekreftelse (FR-1–3, FR-22). Spesifikasjonen skulle være kort, eksisterende kode gjenbrukes, og bare reelle beslutninger legges fram. Ingen nye avhengigheter, ingen ekte KI-kall, og ingen commit eller push uten egen godkjenning.

### Plan
- Push av `e9b7569` (godkjent). Exit 0. HEAD, `origin/main` og GitHub (`git ls-remote`) pekte alle på `e9b7569…`, og arbeidstreet var rent. Ingen egen loggcommit ble laget for denne pushen, etter instruks. Den er dokumentert her.
- Spec: [spec-1-3-innliming-lengdekontroll-og-bekreftelse.md](../../_bmad-output/implementation-artifacts/spec-1-3-innliming-lengdekontroll-og-bekreftelse.md), med baseline `e9b7569`.
- Tre tolkninger ble lagt fram og godkjent:
  - Frontend sender trimmet tekst (AD-6 og AD-14).
  - `Inputfeil` er en egen klasse for én eller to lengdefeil.
  - Appnavnet blir «AI CV-assistent» (UX-DR3).
- Presiseringer fra Syvert:
  - `Inputfeil` arver direkte fra `Exception`.
  - Backend trimmer og validerer selv, uavhengig av frontend.
  - Det eksakte settet fra AD-14 brukes, og lengden telles i kodepunkter.
  - Testene skal dekke grensene ±1, begge felt ugyldige, emoji og spesielle mellomrom.
  - Bekreftelsen er ikke et juridisk samtykke og lagres ikke.
  - Eksisterende regresjonstester beholdes.
- Steg 3: tester først (enhet og API), deretter backend, `tegn.js`, `state.js`, rendering, CSS og nettlesertester.
- Steg 4: tre agenter som bare leste. Diffen var komplett med 22 filer (12 endrede, 1 slettet, 9 nye), og bare `sprint-status.yaml` var utelatt med vilje. Fokusområdene var Syverts.

### Resultat
- **Backend:**
  - `app/core/inputkontroll.py` har `TRIMMINGSSETT` (25 kodepunkter), `trim`, `lengde` og `kontroller`, uten `strip()`.
  - `app/core/feil.py` har `Inputfeil(Exception)`.
  - `pipeline.kjor_analyse` trimmer, kontrollerer og kaster `Inputfeil` før porten, og sender bare trimmet tekst videre.
  - `feilbehandler.py` gir 422 med ett eller to elementer.
- **Frontend:**
  - `web/js/tegn.js` speiler kontrollen.
  - `state.js` har `settBekreftet`, `kanAnalysere`, `startAnalyse` med vakter og trimmet forespørsel, og `settFelt` fjerner feltets egen feil.
  - `render/seksjon1.js` tegner seksjon 1.
  - `main.js` og `index.html` er bygd om etter S0/S0a og `key-start.html`.
  - `web/css/tokens.css` har alle tokens fra DESIGN.md, og `app.css` har oppsettet.
  - `tekster.js` har tekstene ordrett fra EXPERIENCE.md.
  - `api.js` validerer feilformen (R7).
- **Tester:**
  - `tests/mockdata/tegnvektorer.json` har 55 vektorer.
  - Nye testfiler: `tests/unit/test_inputkontroll.py`, `tests/browser/test_seksjon1.py` og `tests/browser/test_tegn.py`.
  - Utvidet: `test_analyse.py`, `test_pipeline.py`, `test_frontend_struktur.py` og `test_api_svarform.py`.
  - Justert: `test_vertikal_skive.py` (avkrysning og trimmet tekst).
  - Ingen regresjonstester er fjernet.
- **Opprinnelig feil i emoji-testen (steg 3):** testen av telleren forventet «3 / 15 000 tegn» for `"  😀" * 3 + "\n"`. Trimmet tekst er «😀␣␣😀␣␣😀», som er 3 emoji og 4 innebygde mellomrom, altså 7. Implementasjonen var riktig, og bare forventningen ble rettet. Første fullkjøring ga 1 feilet og 312 bestått (exit 1). Etter rettingen besto alle 313.
- **Tilsvarende feil i steg 4:** den nye testen for rettede felt forventet `"a" * 300`, men `End` står etter det avsluttende linjeskiftet, så teksten ble a×299 + LF + a (301 tegn, gyldig). Testen ble rettet (1 feilet, deretter 353 bestått).
- **Funn i steg 4:** ingen `intent_gap` eller `bad_spec`, og ingen feil i avgjørelsene. Den viktigste svakheten (high) var at nettlesertestene bare sjekket portkall. Siden serveren selv gir 422 med samme visning, ville de passert uten kontrollen i frontend. Godkjente rettelser R1–R14:
  - R1: `Inputfeil` tillater høyst to feil, ett gyldig felt per feil, rekkefølgen CV–annonse og heltall ≥ 0.
  - R2: 422 hentes fra `HTTP_STATUS`.
  - R3: testene sjekker null HTTP-forespørsler til `/api/analyse` og null portkall, og nøyaktig ett kall etter retting.
  - R4: test av ny innlasting (bekreftelse og felt nullstilt).
  - R5: 301, 201 og 14 999, NUL og CRLF i vektorene, separate felt i sammenligningen med JS, og 200, 300 og 15 000 godkjent via grensesnittet. Telleren er ikke rød på 15 000.
  - R6: `aria-describedby` for hjelpeteksten settes bare når den vises, og personvernteksten beskriver avkrysningen.
  - R7: ugyldig feilform gir `server_utilgjengelig`, og bare gyldige lengdefeil vises.
  - R8: feltverdier leses inn ved oppstart, men bekreftelsen gjenopprettes aldri.
  - R9: `⚠` leses ikke opp.
  - R10: statiske tester for farger, radier og avstander mot DESIGN.md, for «samtykke» i `web/` og for innebygd `trim` i `tegn.js`.
  - R11: topptekst, plassholder, beskrivelser, eksakt knappenavn, klikk på deaktivert knapp og oppsettet under 1024 px.
  - R12: avstanden mellom feltene er 16 px, og kicker-linjehøyden er fjernet.
  - R13: CRLF-forskjellen og avkrysning under kall er dokumentert, uten endring av AD-14.
  - R14: `intern_feil` uten port før lengdekontrollen er dokumentert som midlertidig.
  - I tillegg kom en vakt mot at usynlige tegn i vektorfila normaliseres bort (F5). Redigeringsverktøyet skrev dem rått i stedet for som `\u`-koder.
- **Utsatt til `deferred-work.md` (4 nye poster):**
  - bfcache og størrelsesgrense (1.8). `Cache-Control: no-store` alene er ikke bevis, så tilbakeknappen må testes i nettleseren.
  - Enslig surrogathalvdel (1.6/1.8).
  - Ytelse ved store tekster (1.8).
  - Visuelle og tilgjengelighetsdetaljer (5.2).
  - Ellers 1.5, 1.7 og Epic 3, som står i spec-en.
- **Kontroller etter rettelsene:**
  - `pytest`: 353 bestått, exit 0. `pytest --nf`: 353 bestått, exit 0.
  - `ruff check` og `ruff format --check` ga exit 0, og `git diff --check` ga exit 0.
  - `pyproject.toml` og `uv.lock` er uendret mot `e9b7569`.
- **Steg 5 (godkjent):** Story 1.3 og spec-en står som `done`, og `epic-1` er fortsatt `in-progress`. Den stagede diffen er kontrollert: 27 filer (16 endret, 10 nye, `web/css/.gitkeep` slettet sammen med de nye CSS-filene). Søket fant ingen hemmeligheter, personopplysninger eller miljøfiler; de eneste nøkkellignende strengene er `sk-ant-falsk-…`. Sluttkontrollene før commit: `pytest` 353 bestått, `ruff check`, `ruff format --check`, `git diff --cached --check` og avhengighetene var alle grønne (exit 0).
- **Commit:** `1e436c2`, «Story 1.3: innliming, lengdekontroll og bekreftelse». Push av denne og loggcommiten er godkjent når arbeidstreet er rent. Pushen føres i neste ordinære sesjonslogg.

### Åpne punkter
- Kildekontrollen som trinn 3 (Story 1.4). Den får nå trimmet CV-tekst.
- Teste at tilbakeknappen (bfcache) ikke gjenoppretter tekst og bekreftelse, og innføre øvre størrelse på forespørsler (Story 1.8).
- Enslig surrogathalvdel i JSON bør gi 400 (Story 1.6/1.8).
- Midlertidig `intern_feil` uten port før lengdekontrollen (fjernes i Story 1.6).
- Visuelle og tilgjengelighetsdetaljer i seksjon 1 (Story 5.2).
- Fokus på kravanalysen (1.5), synlige tjenestefeil og feil i seksjon 4 (1.7), og demomodus (Epic 3).
