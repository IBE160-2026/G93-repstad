# Epic 1 Context: Sporbar kravanalyse av egen tekst

<!-- Compiled from planning artifacts. Edit freely. Regenerate with compile-epic-context if planning docs change. -->

> Sammendrag til bruk under implementering. Ved motstrid gjelder de godkjente planleggingsdokumentene (PRD, ARCHITECTURE-SPINE.md, DESIGN.md, EXPERIENCE.md og AC-ene i `epics.md`) foran denne fila.

## Goal

Brukeren limer inn CV-tekst og annonsetekst, bekrefter personverninformasjonen og får en kravanalyse der hvert dekket annonsekrav har en kildehenvisning som appen selv har kontrollert mot CV-teksten. Tekst og resultater beholdes ved feil, og ingenting lagres eller logges. Epicen starter med teknisk spike, prosjektskjelett og en vertikal skive med mock-port, slik at alle lag er bevist å passe sammen før bredden bygges.

## Stories

- Story 1.1: Teknisk spike og prosjektskjelett som starter lokalt
- Story 1.2: Vertikal skive – én analyse ende til ende med mock-port
- Story 1.3: Innliming, lengdekontroll og bekreftelse
- Story 1.4: Kildekontroll – bare bekreftede sitater vises som dekket
- Story 1.5: Kravanalysen vises tydelig
- Story 1.6: Anthropic-adapter og prompt bak én port
- Story 1.7: Feil ved analyse – teksten beholdes, og brukeren kan prøve igjen
- Story 1.8: Ingen lagring, ingen logging og en lukket lokal server

## Requirements & Constraints

- Appen skal kunne klones, installeres og startes uten API-nøkkel; uten nøkkel starter den i demomodus. Nøkkelen committes aldri, og repoet har en eksempelfil uten verdi.
- Analyse krever begge felt utfylt og avkrysset personvernbekreftelse. Bekreftelsen kontrolleres før alle KI-kall i vanlig modus. Høyst én KI-forespørsel om gangen.
- Lengdegrenser (foreløpige): minst 300 tegn CV-tekst, minst 200 tegn annonsetekst, høyst 15 000 per felt. For kort eller for lang tekst sender ingenting til KI-tjenesten.
- Annonsekrav har kravtype (skal-krav / ønsket kvalifikasjon) og status (dekket / ikke oppgitt / mangler), i annonsens rekkefølge. Engelsk annonse gir resultat på norsk.
- Et dekket krav vises bare som dekket når kildehenvisningen finnes i CV-teksten; ellers nedgraderes det til «ikke oppgitt».
- Ved feil fra KI-tjenesten beholdes innlimt tekst og tidligere resultater; ufullstendige svar vises aldri som resultat. Ingen automatiske nye forsøk. Frist 60 s i backend, 70 s i frontend.
- Ingen permanent lagring av brukerinnhold, ingen logging av innhold eller nøkkel. Nøkkelen er aldri tilgjengelig i nettleseren.
- Automatiske tester bruker aldri ekte nøkkel eller nett. Hver FR testes i samme epic. Teknisk validering beviser ikke KI-kvalitet.
- Grensesnitt og tekster på norsk bokmål. Grunnleggende tilgjengelighet (tastatur, etiketter, status med tekst, ikke bare farge).
- Ingen absolutte garantier om sikkerhet eller personvern i tekst eller dokumentasjon; tiltak beskrives som risikoreduserende.

## Technical Decisions

- Lett heksagonal arkitektur: `app/core` er ren Python (ingen FastAPI, SDK, filer eller nett) og importerer aldri `app.api`, `app.ki`, `app.demo`, `app.konfig` eller `eval`. `app/api` er tynn.
- Bare `app/konfig.py` leser miljø og `.env` (fra prosjektroten, avledet fra pakkestien); nøkkelen er `SecretStr`. Eneste miljøvariabel: `ANTHROPIC_API_KEY` (valgfri). Tom eller bare mellomrom gir demomodus. Modus bestemmes ved oppstart, aldri automatisk.
- App-fabrikk `lag_app(konfig, kilde)` i `app/api/main.py`. Porten `KIKilde` (én `typing.Protocol`, asynkron `analyser` og `lag_soknadsutkast`) med én adapter `app/ki/anthropic_kilde.py` (`max_retries=0`, eksplisitt `api_key`, `base_url`, `timeout`). Prompter, modell og innstillinger bare i `app/ki/prompts.py`.
- Én felles pipeline `behandle_rasvar`: svarstatus (`end_turn`) → streng Pydantic-validering → kildekontroll → nytt validert resultat. Råsvaret endres aldri.
- KI-skjemaer i `app/core/modeller.py`; API-kontrakt og delte former i `app/core/kontrakt.py` (brukes som `response_model`). Feilformat `{feil:[{type,felt,grense,lengde}]}` med faste typer og HTTP-status; feil inneholder aldri brukerens tekst.
- Lengde = Unicode-kodepunkter etter trimming med et eksplisitt tegnsett, speilet i `web/js/tegn.js`; grensene leveres til frontend via `GET /api/status`.
- Server bindes til `127.0.0.1:8000`; `/docs`, `/redoc` og `/openapi.json` av. TrustedHost, Content-Type/Origin/Sec-Fetch-Site-kontroll, CSP og sikkerhetsheadere (Story 1.8). Bare `web/` serveres statisk, montert etter API-rutene.
- Frontend uten rammeverk og byggesteg (ES-moduler). `state.js` eier én tilstand med fast form, `api.js` er eneste `fetch`, tekster bare i `tekster.js`, aldri `innerHTML`, ingen inline skript eller stil.
- Tester: `tests/unit`, `tests/api` (TestClient via httpx2) og `tests/browser` (pytest-playwright, markør `browser`). Autouse-fixture fjerner nøkkelen, `Konfig(_env_file=None)`, nettverksvakt mot ikke-loopback. Asynkrone tester med AnyIO-pluginen (asyncio-backend).
- Stack låst i `uv.lock`: Python 3.14, uv ≥ 0.13.10, FastAPI 0.165.0, Starlette 1.10.0, Pydantic 2.14.4, pydantic-settings 2.16.3, Uvicorn 0.54.0, anthropic 2.14.0, httpx2 2.16.2, pytest 9.2.0, Playwright 1.65.2 / pytest-playwright 0.10.0, Ruff 0.17.6. Modell `claude-haiku-5-5`.
- Navn i ASCII med norske domeneord (æ→ae, ø→o, å→a), UTF-8 og LF overalt.

## UX & Interaction Patterns

- Én side, fire seksjoner; seksjon 2–4 vises først etter analyse. Tilstander: S0 klar, S0a feltfeil (fokus til første felt med feil), S1 analyserer (alt låst, tidligere resultater står), S2/S2a resultater, E1 feil fra KI-tjenesten (varselboks med «Prøv igjen»), E2 ugyldig nøkkel.
- Faste tekster følger EXPERIENCE.md ordrett; visuelt følger DESIGN.md (systemfont, lyst tema, designtokens som CSS-variabler).
- Status formidles med tekst; statuslinje med `aria-live="polite"`, varsler med `role="alert"`; etter første analyse går fokus til «2 Kravanalyse».

## Cross-Story Dependencies

- 1.1 → 1.2 → (1.3, 1.4, 1.6 i vilkårlig rekkefølge) → 1.5 → 1.7 → 1.8.
- Det midlertidige E2-trinnet for ugyldig nøkkel (1.7) fullføres i Story 3.6.
- Ekte KI-kall (utviklingskall) krever avklart API-kreditt og Syverts godkjenning; automatiske tester bruker mock-port.
