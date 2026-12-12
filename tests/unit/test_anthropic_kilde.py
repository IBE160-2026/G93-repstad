"""Anthropic-adapteren med falsk klient (Story 1.6, AD-3, AD-7, AD-10, AD-11).

Ingen ekte klient opprettes og ingen nettverkskall gjøres: klienten er en falsk
`messages.create`, og `AsyncAnthropic` byttes ut med monkeypatch der klienten lages.
Nøkkelen er falsk, og `.env` leses ikke (`_env_file=None`).
"""

import asyncio
import json
import logging
import traceback
from types import SimpleNamespace

import anthropic
import anthropic._base_client as anthropic_base_client
import anthropic._utils._logs as anthropic_logs
import httpx2
import pytest
from anthropic.types import Message
from mockkilde import FALSK_NOKKEL, les_mockdata

from app.core.feil import KIFeil
from app.core.kontrakt import Rasvar, ValidertKrav
from app.core.modeller import (
    SKJEMAVERSJON,
    AnalysesvarMedUtkast,
    AnalysesvarUtenUtkast,
    Soknadsutkastsvar,
)
from app.ki import anthropic_kilde, prompts
from app.ki.anthropic_kilde import AnthropicKilde, lag_klient, leverandorskjema
from app.ki.port import KIKilde
from app.konfig import Konfig

pytestmark = pytest.mark.anyio

CV = les_mockdata("fiktiv_cv.txt")
ANNONSE = les_mockdata("fiktiv_annonse.txt")
SVARTEKST = les_mockdata("analysesvar_uten_utkast.json")
FORBUDTE_NOKLER = {"minLength", "maxLength", "minimum", "maximum", "pattern", "oneOf", "not"}
URL = "https://api.anthropic.com/v1/messages"


def melding(innhold=None, stop_reason="end_turn", request_id="req_falsk_1") -> Message:
    """Et ekte `Message`-objekt fra SDK-typene, bygd lokalt uten nettverk."""
    if innhold is None:
        innhold = [{"type": "text", "text": SVARTEKST}]
    svar = Message.model_validate(
        {
            "id": "msg_falsk",
            "type": "message",
            "role": "assistant",
            "model": "claude-haiku-5-5",
            "content": innhold,
            "stop_reason": stop_reason,
            "stop_sequence": None,
            "usage": {"input_tokens": 123, "output_tokens": 456},
        }
    )
    svar._request_id = request_id
    return svar


class FalskKlient:
    """Registrerer hvert kall til `messages.create` og svarer, kaster eller venter."""

    def __init__(self, svar=None, feil: Exception | None = None, vent_s: float = 0.0):
        self.svar = svar if svar is not None else melding()
        self.feil = feil
        self.vent_s = vent_s
        self.kall: list[dict] = []
        self.kansellert = False
        self.messages = self

    async def create(self, **kwargs):
        self.kall.append(kwargs)
        if self.vent_s:
            try:
                await asyncio.sleep(self.vent_s)
            except asyncio.CancelledError:
                self.kansellert = True  # fristen avbrøt det lokale kallet
                raise
        if self.feil is not None:
            raise self.feil
        return self.svar


def statusfeil(status: int, melding_: str = "feil", body: object | None = None):
    respons = httpx2.Response(status, request=httpx2.Request("POST", URL))
    return anthropic.APIStatusError(melding_, response=respons, body=body)


# --- Klienten -----------------------------------------------------------------


def test_klient_lages_bare_med_nokkel_og_med_eksplisitte_innstillinger(monkeypatch):
    laget = []
    monkeypatch.setattr(anthropic_kilde, "AsyncAnthropic", lambda **kw: laget.append(kw) or "k")
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)

    assert lag_klient(Konfig(_env_file=None)) is None
    assert laget == []

    assert lag_klient(Konfig(_env_file=None, anthropic_api_key=FALSK_NOKKEL)) == "k"
    http_klient = laget[0].pop("http_client")
    assert http_klient.trust_env is False
    assert laget == [
        {
            "api_key": FALSK_NOKKEL,
            "base_url": "https://api.anthropic.com",
            "max_retries": 0,
            "timeout": anthropic_kilde.SDK_TIMEOUT_S,
            "open_telemetry": False,
        }
    ]
    assert anthropic_kilde.SDK_TIMEOUT_S > anthropic_kilde.FRIST_S == 60


async def test_http_klienten_bruker_ikke_proxy_fra_miljoet(monkeypatch):
    """Story 1.8: `trust_env=False`, så `HTTPS_PROXY` og lignende ikke gir proxy-ruter.
    Bare HTTP-klienten lages; `AsyncAnthropic` er byttet ut, og ingenting kobler til."""
    laget = []
    monkeypatch.setattr(anthropic_kilde, "AsyncAnthropic", lambda **kw: laget.append(kw) or "k")
    monkeypatch.delenv("ANTHROPIC_CUSTOM_HEADERS", raising=False)
    for navn in ("HTTPS_PROXY", "HTTP_PROXY", "ALL_PROXY", "https_proxy", "all_proxy"):
        monkeypatch.setenv(navn, "http://127.0.0.1:9")
    lag_klient(Konfig(_env_file=None, anthropic_api_key=FALSK_NOKKEL))
    http_klient = laget[0]["http_client"]
    # Kontroll: samme klienttype med standardinnstillinger ville brukt proxyen.
    kontroll = anthropic.DefaultAsyncHttpxClient()
    try:
        assert kontroll._mounts, "kontrollen fant ingen proxy-ruter fra miljøet"
        assert http_klient.trust_env is False
        assert http_klient._mounts == {}
    finally:
        await kontroll.aclose()
        await http_klient.aclose()


def test_open_telemetry_false_slaar_av_spans_uansett_miljoet(monkeypatch):
    """Story 1.8 (AD-12): `open_telemetry=False` overstyrer miljøvariablene i SDK 2.14.

    Bruker SDK-ens egen oppløsning (`resolve_open_telemetry`, som klienten kaller ved
    oppstart) og `get_tracer`, uten å lage en `AsyncAnthropic`. Kontroll: uten valget
    gjelder miljøet, og innholdsmodus «content» ville vært slått på.
    """
    from anthropic import _tracing

    laget = []
    monkeypatch.setattr(anthropic_kilde, "AsyncAnthropic", lambda **kw: laget.append(kw) or "k")
    monkeypatch.setenv("ANTHROPIC_OPEN_TELEMETRY_TRACES_CONTENT_MODE", "content")
    lag_klient(Konfig(_env_file=None, anthropic_api_key=FALSK_NOKKEL))
    valgt = laget[0]["open_telemetry"]
    assert valgt is False

    kontroll = _tracing.resolve_open_telemetry(None)
    assert kontroll["traces"]["content_mode"] == "content"
    opplost = _tracing.resolve_open_telemetry(valgt)
    assert opplost["traces"]["enabled"] is False
    assert _tracing.get_tracer(opplost, "test") is None
    asyncio.run(laget[0]["http_client"].aclose())


@pytest.mark.parametrize("verdi", ["x-api-key: annen-nokkel", "Authorization: Bearer x", ""])
def test_custom_headers_i_miljoet_gir_ingen_klient(monkeypatch, verdi):
    """Story 1.8: `ANTHROPIC_CUSTOM_HEADERS` kan overstyre autorisasjonen i SDK-en, så
    ingen klient lages når den er satt, heller ikke tom. Meldingen gjengir ikke verdien."""
    laget = []
    monkeypatch.setattr(anthropic_kilde, "AsyncAnthropic", lambda **kw: laget.append(kw) or "k")
    monkeypatch.setenv("ANTHROPIC_CUSTOM_HEADERS", verdi)
    with pytest.raises(anthropic_kilde.Oppsettfeil) as fanget:
        lag_klient(Konfig(_env_file=None, anthropic_api_key=FALSK_NOKKEL))
    assert laget == []
    assert "ANTHROPIC_CUSTOM_HEADERS" in str(fanget.value)
    if verdi:
        assert verdi not in str(fanget.value)
    # Uten nøkkel (demomodus) lages ingen klient uansett, og oppstarten stoppes ikke.
    assert lag_klient(Konfig(_env_file=None)) is None


def test_adapteren_oppfyller_porten():
    assert isinstance(AnthropicKilde(FalskKlient()), KIKilde)


# --- Vellykket kall -----------------------------------------------------------


@pytest.mark.parametrize(
    ("med_utkast", "skjema"),
    [(True, AnalysesvarMedUtkast), (False, AnalysesvarUtenUtkast)],
)
async def test_analyse_sender_ett_kall_med_riktig_oppsett(med_utkast, skjema):
    klient = FalskKlient()
    rasvar = await AnthropicKilde(klient).analyser(CV, ANNONSE, med_utkast)

    assert len(klient.kall) == 1
    kall = klient.kall[0]
    assert kall["model"] == "claude-haiku-5-5"
    assert kall["max_tokens"] == 8000
    assert kall["thinking"] == {"type": "disabled"}
    assert kall["system"] == prompts.SYSTEMPROMPT
    assert kall["messages"] == [
        {"role": "user", "content": prompts.analyseprompt(CV, ANNONSE, med_utkast)}
    ]
    assert kall["output_config"] == {
        "format": {"type": "json_schema", "schema": leverandorskjema(skjema)}
    }
    assert "stream" not in kall

    assert isinstance(rasvar, Rasvar)
    assert rasvar.rasvar_tekst == SVARTEKST  # uendret (AD-9)
    assert rasvar.stop_reason == "end_turn"
    assert rasvar.request_id == "req_falsk_1"
    assert (rasvar.input_tokens, rasvar.output_tokens) == (123, 456)
    assert rasvar.modell == "claude-haiku-5-5"
    assert rasvar.promptversjon == prompts.PROMPTVERSJON
    assert rasvar.skjemaversjon == SKJEMAVERSJON
    assert rasvar.innstillinger == {"max_tokens": 8000, "thinking": "disabled", "frist_s": 60.0}
    assert FALSK_NOKKEL not in json.dumps(rasvar.model_dump())


async def test_lag_soknadsutkast_bruker_utkastskjema_og_kravanalysen():
    krav = [
        ValidertKrav(
            id="K1",
            tekst="Erfaring med Excel",
            kravtype="skal_krav",
            status="dekket",
            kildehenvisning="Erfaring med Excel",
            kildehenvisning_ubekreftet=False,
        )
    ]
    klient = FalskKlient(svar=melding([{"type": "text", "text": '{"soknadsutkast": "Hei"}'}]))
    rasvar = await AnthropicKilde(klient).lag_soknadsutkast(CV, ANNONSE, krav)
    assert len(klient.kall) == 1  # ett kall (AD-6)
    kall = klient.kall[0]
    assert kall["output_config"]["format"]["schema"] == leverandorskjema(Soknadsutkastsvar)
    innhold = kall["messages"][0]["content"]
    assert "<kravanalyse>" in innhold and "Erfaring med Excel" in innhold
    assert rasvar.rasvar_tekst == '{"soknadsutkast": "Hei"}'


async def test_raatekst_fra_eneste_tekstblokk_ikke_content_0():
    """En annen blokk først (f.eks. tenking) skal ikke brukes som råtekst."""
    svar = SimpleNamespace(
        content=[
            SimpleNamespace(type="thinking", text="ikke dette"),
            SimpleNamespace(type="text", text=SVARTEKST),
        ],
        stop_reason="end_turn",
        usage=None,
    )
    rasvar = await AnthropicKilde(FalskKlient(svar=svar)).analyser(CV, ANNONSE, False)
    assert rasvar.rasvar_tekst == SVARTEKST
    # Manglende metadata blir "ukjent" (AD-20), også modellen: ikke den forespurte.
    assert rasvar.modell == "ukjent"
    assert rasvar.request_id == "ukjent"
    assert (rasvar.input_tokens, rasvar.output_tokens) == ("ukjent", "ukjent")


async def test_stop_reason_videreformidles_uendret_til_pipelinen():
    svar = melding(stop_reason="max_tokens")
    rasvar = await AnthropicKilde(FalskKlient(svar=svar)).analyser(CV, ANNONSE, False)
    assert rasvar.stop_reason == "max_tokens"  # AD-4 trinn 1 avviser den i pipelinen


@pytest.mark.parametrize(
    "innhold",
    [
        [],
        [{"type": "text", "text": "a"}, {"type": "text", "text": "b"}],
    ],
    ids=["ingen-tekstblokk", "to-tekstblokker"],
)
async def test_ikke_noyaktig_en_tekstblokk_gir_ufullstendig_svar(innhold):
    klient = FalskKlient(svar=melding(innhold))
    with pytest.raises(KIFeil) as feil:
        await AnthropicKilde(klient).analyser(CV, ANNONSE, False)
    assert feil.value.type == "ufullstendig_svar"


# --- Feilmapping (AD-10) og ingen nye forsøk (AD-11) -----------------------------

KREDITTSVAR = {
    "type": "error",
    "error": {
        "type": "invalid_request_error",
        "message": "Your credit balance is too low to access the Anthropic API.",
    },
}


@pytest.mark.parametrize(
    ("feil", "forventet"),
    [
        (statusfeil(401), "ugyldig_nokkel"),
        (statusfeil(403), "ugyldig_nokkel"),
        (statusfeil(429), "kvote"),
        (statusfeil(400, "Error", KREDITTSVAR), "kvote"),
        (statusfeil(400, "Please check your Billing settings"), "kvote"),
        (anthropic.APIConnectionError(request=httpx2.Request("POST", URL)), "nettverksfeil"),
        (statusfeil(500), "tjenestefeil"),
        (statusfeil(503), "tjenestefeil"),
        (statusfeil(529), "tjenestefeil"),
        (statusfeil(400, "messages: field required"), "intern_feil"),
        (statusfeil(404), "intern_feil"),
        (statusfeil(422), "intern_feil"),
        (anthropic.APITimeoutError(request=httpx2.Request("POST", URL)), "tidsavbrudd"),
    ],
    ids=[
        "401",
        "403",
        "429",
        "400-kreditt",
        "400-billing",
        "tilkobling",
        "500",
        "503",
        "529",
        "400-annen",
        "404",
        "422",
        "sdk-tidsavbrudd",
    ],
)
@pytest.mark.parametrize("operasjon", ["analyser", "lag_soknadsutkast"])
async def test_feil_mappes_og_bare_ett_kall(feil, forventet, operasjon):
    """Samme feilmapping for begge operasjonene (AD-10, Story 2.4)."""
    klient = FalskKlient(feil=feil)
    kilde = AnthropicKilde(klient)
    with pytest.raises(KIFeil) as fanget:
        if operasjon == "analyser":
            await kilde.analyser(CV, ANNONSE, True)
        else:
            await kilde.lag_soknadsutkast(CV, ANNONSE, [])
    assert fanget.value.type == forventet
    assert len(klient.kall) == 1
    # SDK-feilen (som kan inneholde svartekst) følger ikke med (AD-12).
    assert fanget.value.__cause__ is None
    assert fanget.value.__suppress_context__ is True


async def test_fristen_gir_tidsavbrudd_og_kansellerer_det_lokale_kallet():
    """Fristen avbryter det lokale kallet. Det sier ingenting om at leverandøren stopper
    behandlingen eller faktureringen (AD-11)."""
    klient = FalskKlient(vent_s=5)
    with pytest.raises(KIFeil) as fanget:
        await AnthropicKilde(klient, frist_s=0.05).analyser(CV, ANNONSE, False)
    assert fanget.value.type == "tidsavbrudd"
    assert len(klient.kall) == 1
    assert klient.kansellert is True
    assert fanget.value.__cause__ is None and fanget.value.__suppress_context__ is True


async def test_kansellering_utenfra_slipper_gjennom_og_blir_ikke_intern_feil():
    klient = FalskKlient(vent_s=5)
    oppgave = asyncio.create_task(AnthropicKilde(klient).analyser(CV, ANNONSE, False))
    while not klient.kall:
        await asyncio.sleep(0.001)
    oppgave.cancel()
    with pytest.raises(asyncio.CancelledError):
        await oppgave
    assert klient.kansellert is True


@pytest.mark.parametrize(
    "feil",
    [
        anthropic.AnthropicError("noe uventet"),
        ValueError("uventet verdi"),
        TypeError("uventet type"),
        RuntimeError("uventet"),
    ],
    ids=["sdk-generell", "ValueError", "TypeError", "RuntimeError"],
)
async def test_uventet_feil_gir_intern_feil_uten_opprinnelig_feil(feil):
    klient = FalskKlient(feil=feil)
    with pytest.raises(KIFeil) as fanget:
        await AnthropicKilde(klient).analyser(CV, ANNONSE, False)
    assert fanget.value.type == "intern_feil"
    assert len(klient.kall) == 1
    assert fanget.value.__cause__ is None and fanget.value.__suppress_context__ is True


# --- Ingen lekkasje av nøkkel eller brukertekst (AD-12, R5) ------------------------

KJENNING_CV = "KJENNING-CV-7f3a"
KJENNING_ANNONSE = "KJENNING-ANNONSE-9b2c"
LEKKENDE_FEIL = [
    statusfeil(401, f"bad key {FALSK_NOKKEL} {KJENNING_CV}", {"error": {"message": KJENNING_CV}}),
    statusfeil(500, f"server {KJENNING_ANNONSE}", {"echo": KJENNING_ANNONSE}),
    ValueError(f"uventet {FALSK_NOKKEL} {KJENNING_CV}"),
]


@pytest.mark.parametrize("feil", LEKKENDE_FEIL, ids=["401", "500", "ValueError"])
async def test_kjenningsstrenger_lekker_ikke_i_feilen(feil, caplog):
    caplog.set_level(logging.DEBUG)
    klient = FalskKlient(feil=feil)
    with pytest.raises(KIFeil) as fanget:
        await AnthropicKilde(klient).analyser(KJENNING_CV + CV, KJENNING_ANNONSE + ANNONSE, True)
    tekster = [
        str(fanget.value),
        repr(fanget.value),
        "".join(traceback.format_exception(fanget.value)),
        caplog.text,
    ]
    for tekst in tekster:
        for kjenning in (FALSK_NOKKEL, KJENNING_CV, KJENNING_ANNONSE):
            assert kjenning not in tekst


@pytest.mark.parametrize("feil", LEKKENDE_FEIL, ids=["401", "500", "ValueError"])
def test_kjenningsstrenger_lekker_ikke_i_api_svaret(feil, lag_klient, caplog):
    caplog.set_level(logging.DEBUG)
    kilde = AnthropicKilde(FalskKlient(feil=feil))
    svar = lag_klient(FALSK_NOKKEL, kilde=kilde).post(
        "/api/analyse",
        json={"cv": KJENNING_CV + CV, "annonse": KJENNING_ANNONSE + ANNONSE, "med_utkast": True},
    )
    assert svar.status_code in (500, 502)
    assert set(svar.json()) == {"feil"}
    for kjenning in (FALSK_NOKKEL, KJENNING_CV, KJENNING_ANNONSE):
        assert kjenning not in svar.text
        assert kjenning not in caplog.text


# --- Logging med ANTHROPIC_LOG=debug (AD-12, R2) ---------------------------------


@pytest.fixture
def gjenopprett_loggnivaer():
    nivaer = {navn: logging.getLogger(navn).level for navn in anthropic_kilde.SDK_LOGGERE}
    yield
    for navn, niva in nivaer.items():
        logging.getLogger(navn).setLevel(niva)


def _sdk_logger_forespørsel(kjenninger: tuple[str, ...]) -> None:
    """Logger slik SDK-en gjør før et kall («Request options» med hele JSON-kroppen)."""
    opsjoner = {"json_data": {"messages": [{"content": " ".join(kjenninger)}]}}
    anthropic_base_client.log.debug("Request options: %s", opsjoner)
    logging.getLogger("httpx2").debug("HTTP Request: POST %s %s", URL, kjenninger)


def test_anthropic_log_debug_logger_ikke_brukertekst_etter_lag_klient(
    monkeypatch, caplog, gjenopprett_loggnivaer
):
    kjenninger = (FALSK_NOKKEL, KJENNING_CV, KJENNING_ANNONSE)
    # Som ved import av SDK-en med ANTHROPIC_LOG=debug.
    monkeypatch.setenv("ANTHROPIC_LOG", "debug")
    anthropic_logs.setup_logging()
    caplog.set_level(logging.NOTSET)  # fang alt loggerne slipper gjennom

    # Kontroll: uten dempingen ville SDK-en logget brukerteksten.
    _sdk_logger_forespørsel(kjenninger)
    assert KJENNING_CV in caplog.text
    caplog.clear()

    monkeypatch.setattr(anthropic_kilde, "AsyncAnthropic", lambda **kw: "k")
    lag_klient(Konfig(_env_file=None, anthropic_api_key=FALSK_NOKKEL))
    _sdk_logger_forespørsel(kjenninger)
    for kjenning in kjenninger:
        assert kjenning not in caplog.text
    for navn in anthropic_kilde.SDK_LOGGERE:
        assert logging.getLogger(navn).getEffectiveLevel() >= logging.WARNING


# --- Skjemaet som sendes (AD-7) ----------------------------------------------


def _alle_objekter_og_nokler(node, nokler, objekter):
    if isinstance(node, dict):
        nokler.update(node.keys())
        if node.get("type") == "object":
            objekter.append(node)
        for verdi in node.values():
            _alle_objekter_og_nokler(verdi, nokler, objekter)
    elif isinstance(node, list):
        for verdi in node:
            _alle_objekter_og_nokler(verdi, nokler, objekter)


@pytest.mark.parametrize("modell", [AnalysesvarMedUtkast, AnalysesvarUtenUtkast, Soknadsutkastsvar])
def test_sendt_skjema_uten_forbudte_nokler_og_lukkede_objekter(modell):
    nokler, objekter = set(), []
    _alle_objekter_og_nokler(leverandorskjema(modell), nokler, objekter)
    assert not (nokler & FORBUDTE_NOKLER)
    assert objekter
    for objekt in objekter:
        assert objekt.get("additionalProperties") is False
