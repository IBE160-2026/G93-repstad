"""Lukket lokal server og ingen lekkasje (Story 1.8: AD-2, AD-12, AD-13, AD-19).

Alle tester bruker falsk nøkkel, `_env_file=None` og en port som settes inn
eksplisitt. Lekkasjetesten kjører den ekte Anthropic-adapteren med en falsk
`messages.create`; ingen ekte klient lages, og ingenting går til nettet.
"""

import asyncio
import json
import logging
import traceback
from typing import get_args

import anthropic
import httpx2
import pytest
from anthropic.types import Message
from fastapi.testclient import TestClient
from mockkilde import FALSK_NOKKEL, MockKilde, les_mockdata
from starlette.middleware.trustedhost import TrustedHostMiddleware

import app.api.ruter as ruter
from app.api.feilbehandler import FangUventet
from app.api.main import lag_app
from app.api.sikkerhet import MAKS_BYTE, SIKKERHETSHEADERE, Foresporselsvakt, Sikkerhetsheadere
from app.core.feil import Feiltype
from app.ki import anthropic_kilde
from app.ki.anthropic_kilde import AnthropicKilde
from app.konfig import Konfig

CV = les_mockdata("fiktiv_cv.txt")
ANNONSE = les_mockdata("fiktiv_annonse.txt")
KJENNING = "KJENNING-1-8-c3e9"
GYLDIG = {"cv": CV, "annonse": ANNONSE, "med_utkast": True}
# Begge POST-rutene har samme vern (Story 2.4): gyldig kropp per rute.
RUTER = {
    "/api/analyse": GYLDIG,
    "/api/soknadsutkast": {"cv": CV, "annonse": ANNONSE, "krav": []},
}
PAA_BEGGE_RUTER = pytest.mark.parametrize("rute", list(RUTER))
URL = "https://api.anthropic.com/v1/messages"
UGYLDIG = {"feil": [{"type": "ugyldig_foresporsel", "felt": None, "grense": None, "lengde": None}]}


def har_sikkerhetsheadere(svar) -> bool:
    return all(svar.headers.get(navn) == verdi for navn, verdi in SIKKERHETSHEADERE.items())


# --- Rekkefølge og headere ------------------------------------------------------


def test_mellomvarelagene_har_fast_rekkefolge_med_fang_uventet_ytterst():
    app = lag_app(Konfig(_env_file=None, anthropic_api_key=FALSK_NOKKEL), MockKilde())
    assert [m.cls for m in app.user_middleware] == [
        FangUventet,
        Sikkerhetsheadere,
        TrustedHostMiddleware,
        Foresporselsvakt,
    ]


class KasterUventet(MockKilde):
    async def analyser(self, cv, annonse, med_utkast):
        raise RuntimeError(KJENNING)


@pytest.mark.parametrize(
    ("metode", "sti", "kropp", "status"),
    [
        ("GET", "/", None, 200),
        ("GET", "/js/main.js", None, 200),
        ("GET", "/api/status", None, 200),
        ("GET", "/finnes-ikke", None, 404),
        ("GET", "/api/finnes-ikke", None, 404),
        ("POST", "/api/analyse", {"cv": 1}, 400),
        ("POST", "/api/soknadsutkast", {"krav": 1}, 400),
        ("POST", "/api/analyse", {"cv": "kort", "annonse": "kort", "med_utkast": True}, 422),
        ("POST", "/api/analyse", GYLDIG, 500),
    ],
)
def test_alle_svar_har_sikkerhetsheaderne(lag_klient, metode, sti, kropp, status):
    """Også det sanerte 500-svaret fra `FangUventet`, som ligger utenfor headerlaget."""
    klient = lag_klient(FALSK_NOKKEL, kilde=KasterUventet())
    svar = klient.request(metode, sti, json=kropp)
    assert svar.status_code == status
    assert har_sikkerhetsheadere(svar), dict(svar.headers)


# --- Host, Content-Type, Origin, Sec-Fetch-Site ------------------------------------


@pytest.mark.parametrize("vert", ["evil.example", "127.0.0.2", "localhost.evil.example"])
@PAA_BEGGE_RUTER
def test_ugyldig_host_gir_ren_tekst_og_ingen_kall(lag_klient, vert, rute):
    kilde = MockKilde()
    klient = lag_klient(FALSK_NOKKEL, kilde=kilde)
    svar = klient.post(rute, json=RUTER[rute], headers={"Host": vert})
    assert svar.status_code == 400
    assert svar.headers["content-type"].startswith("text/plain")
    assert har_sikkerhetsheadere(svar)
    assert kilde.kall == []
    assert klient.get("/", headers={"Host": vert}).status_code == 400


@pytest.mark.parametrize("vert", ["127.0.0.1", "127.0.0.1:8000", "localhost", "localhost:8000"])
@PAA_BEGGE_RUTER
def test_tillatte_verter(lag_klient, vert, rute):
    klient = lag_klient(FALSK_NOKKEL, kilde=MockKilde())
    assert klient.get("/api/status", headers={"Host": vert}).status_code == 200
    origin = f"http://{vert}"
    svar = klient.post(rute, json=RUTER[rute], headers={"Host": vert, "Origin": origin})
    assert svar.status_code == 200


@pytest.mark.parametrize(
    "headere",
    [
        {"Content-Type": "text/plain"},
        {"Content-Type": "application/x-www-form-urlencoded"},
        {"Content-Type": "multipart/form-data; boundary=x"},
        {"Content-Type": "application/jsonx"},
        {"Content-Type": "application/json", "Origin": "http://evil.example"},
        {"Content-Type": "application/json", "Origin": "null"},
        {"Content-Type": "application/json", "Origin": "http://127.0.0.1:8000"},
        {"Content-Type": "application/json", "Origin": "https://127.0.0.1"},
        {"Content-Type": "application/json", "Sec-Fetch-Site": "cross-site"},
    ],
    ids=[
        "text-plain",
        "skjema",
        "multipart",
        "jsonx",
        "fremmed-origin",
        "origin-null",
        "annen-port",
        "https",
        "cross-site",
    ],
)
@PAA_BEGGE_RUTER
def test_avvist_for_parsing(lag_klient, headere, rute):
    kilde = MockKilde()
    klient = lag_klient(FALSK_NOKKEL, kilde=kilde)

    svar = klient.post(rute, content=json.dumps(RUTER[rute]).encode(), headers=headere)
    assert svar.status_code == 400
    assert svar.json() == UGYLDIG
    assert kilde.kall == []


@PAA_BEGGE_RUTER
def test_manglende_content_type_avvises(lag_klient, rute):
    kilde = MockKilde()
    klient = lag_klient(FALSK_NOKKEL, kilde=kilde)
    svar = klient.post(rute, content=b'{"cv": "x"}')
    assert "content-type" not in {k.lower() for k in svar.request.headers}
    assert svar.status_code == 400 and svar.json() == UGYLDIG
    assert kilde.kall == []


@pytest.mark.parametrize(
    "headere",
    [
        {"Content-Type": "application/json; charset=utf-8"},
        {"Content-Type": "APPLICATION/JSON"},
        {"Content-Type": "application/json", "Origin": "http://127.0.0.1"},
        {"Content-Type": "application/json", "Sec-Fetch-Site": "same-origin"},
    ],
)
@PAA_BEGGE_RUTER
def test_legitim_bruk_virker(lag_klient, headere, rute):

    kilde = MockKilde()
    klient = lag_klient(FALSK_NOKKEL, kilde=kilde)
    svar = klient.post(rute, content=json.dumps(RUTER[rute]).encode(), headers=headere)
    assert svar.status_code == 200
    assert len(kilde.kall) == 1


# --- Størrelse ----------------------------------------------------------------------


@PAA_BEGGE_RUTER
def test_for_stor_kropp_med_content_length_avvises(lag_klient, rute):
    kilde = MockKilde()
    klient = lag_klient(FALSK_NOKKEL, kilde=kilde)
    kropp = b'{"cv": "' + b"a" * MAKS_BYTE + b'", "annonse": "x", "med_utkast": true}'
    svar = klient.post(rute, content=kropp, headers={"Content-Type": "application/json"})
    assert svar.request.headers["content-length"] == str(len(kropp))
    assert svar.status_code == 400 and svar.json() == UGYLDIG
    assert kilde.kall == []


def _i_biter(kropp: bytes, storrelse: int = 64 * 1024):
    for i in range(0, len(kropp), storrelse):
        yield kropp[i : i + storrelse]


@PAA_BEGGE_RUTER
def test_for_stor_kropp_uten_content_length_avvises(lag_klient, rute):
    """Kropp i biter (chunked): vakten teller bytene selv."""
    kilde = MockKilde()
    klient = lag_klient(FALSK_NOKKEL, kilde=kilde)
    kropp = b'{"cv": "' + b"a" * MAKS_BYTE + b'", "annonse": "x", "med_utkast": true}'
    svar = klient.post(rute, content=_i_biter(kropp), headers={"Content-Type": "application/json"})
    assert "content-length" not in svar.request.headers
    assert svar.request.headers.get("transfer-encoding") == "chunked"
    assert svar.status_code == 400 and svar.json() == UGYLDIG
    assert kilde.kall == []


def test_gyldig_kropp_i_biter_virker(lag_klient):
    """Kontroll: kroppen spilles av uendret for appen når den er under grensen."""

    kilde = MockKilde()
    klient = lag_klient(FALSK_NOKKEL, kilde=kilde)
    kropp = json.dumps(GYLDIG).encode()
    svar = klient.post(
        "/api/analyse", content=_i_biter(kropp, 500), headers={"Content-Type": "application/json"}
    )
    assert "content-length" not in svar.request.headers
    assert svar.status_code == 200
    assert kilde.kall[0]["cv"] == CV.strip()


# --- Ugyldig innhold -------------------------------------------------------------------


@pytest.mark.parametrize(
    "kropp",
    [
        b'{"cv": "\\ud800' + CV.encode()[:400] + b'", "annonse": "x", "med_utkast": true}',
        b'{"cv": "\xff\xfe' + CV.encode()[:400] + b'", "annonse": "x", "med_utkast": true}',
    ],
    ids=["enslig-surrogat", "ugyldig-utf8"],
)
def test_ugyldig_tekst_gir_400(lag_klient, kropp):
    kilde = MockKilde()
    klient = lag_klient(FALSK_NOKKEL, kilde=kilde)
    svar = klient.post("/api/analyse", content=kropp, headers={"Content-Type": "application/json"})
    assert svar.status_code == 400 and svar.json() == UGYLDIG
    assert kilde.kall == []


# --- Statiske stier og dokumentasjon ---------------------------------------------------


# Via TestClient. Klienten normaliserer `/../.env` og `/js/../../.env` til `/.env` før
# sending, så de prøver det samme som `/.env`; rå stier prøves direkte i
# `test_raa_stier_utenfor_web_gir_404`.
@pytest.mark.parametrize(
    "sti",
    [
        "/.env",
        "/data/fasit/T1.json",
        "/../.env",
        "/%2e%2e/.env",
        "/..%2f.env",
        "/js/../../.env",
        "/pyproject.toml",
        "/app/konfig.py",
        "/docs",
        "/redoc",
        "/openapi.json",
    ],
)
def test_stier_utenfor_web_gir_404(klient, sti):
    svar = klient.get(sti)
    assert svar.status_code == 404
    assert "ANTHROPIC" not in svar.text
    assert har_sikkerhetsheadere(svar)


# --- Unntaksgrupper ----------------------------------------------------------------------


def _kjor_med(app_feil: BaseException):
    sendt = []

    async def app(scope, receive, send):
        raise app_feil

    async def send(melding):
        sendt.append(melding)

    async def kjor():
        await FangUventet(app)({"type": "http"}, None, send)

    return kjor, sendt


def test_gruppe_med_vanlige_unntak_gir_sanert_500():
    kjor, sendt = _kjor_med(ExceptionGroup("g", [ValueError(KJENNING), KeyError(KJENNING)]))
    asyncio.run(kjor())
    assert sendt[0]["status"] == 500
    assert KJENNING not in repr(sendt)


def test_gruppe_med_kansellering_kastes_videre_uten_vanlige_unntak():
    kjor, sendt = _kjor_med(
        BaseExceptionGroup("g", [ValueError(KJENNING), asyncio.CancelledError()])
    )
    with pytest.raises(BaseExceptionGroup) as fanget:
        asyncio.run(kjor())
    assert [type(e) for e in fanget.value.exceptions] == [asyncio.CancelledError]
    assert fanget.value.__suppress_context__ is True
    assert sendt == []


def test_nestet_gruppe_kastes_videre_uten_tekst_i_traceback():
    """R9: nestede grupper, gruppemeldinger, kontekst, årsak og notater fjernes.
    Kanselleringen (samme objekt) og `KeyboardInterrupt` kastes videre."""
    kansellering = asyncio.CancelledError()
    try:
        raise ValueError(f"kontekst {KJENNING}")
    except ValueError as kontekst:
        kansellering.__context__ = kontekst
    kansellering.__cause__ = KeyError(f"årsak {KJENNING}")
    kansellering.add_note(f"notat {KJENNING}")
    avbrudd = KeyboardInterrupt()
    gruppe = BaseExceptionGroup(
        f"ytre {KJENNING}",
        [
            ValueError(f"vanlig {KJENNING}"),
            BaseExceptionGroup(f"indre {KJENNING}", [kansellering, KeyError(KJENNING)]),
            avbrudd,
        ],
    )
    kjor, sendt = _kjor_med(gruppe)
    with pytest.raises(BaseExceptionGroup) as fanget:
        asyncio.run(kjor())
    videre = fanget.value
    tekst = "".join(traceback.format_exception(videre))
    assert KJENNING not in tekst
    assert KJENNING not in repr(videre) and KJENNING not in str(videre)
    # Strukturen og objektene beholdes, uten de vanlige unntakene.
    indre, siste = videre.exceptions
    assert isinstance(indre, BaseExceptionGroup)
    assert indre.exceptions == (kansellering,)
    assert siste is avbrudd
    assert kansellering.__context__ is None and kansellering.__cause__ is None
    assert not hasattr(kansellering, "__notes__")
    assert videre.__context__ is None
    assert sendt == []


def test_kansellering_alene_slipper_uendret_gjennom():
    kansellering = asyncio.CancelledError()
    kjor, sendt = _kjor_med(kansellering)
    with pytest.raises(asyncio.CancelledError) as fanget:
        asyncio.run(kjor())
    assert fanget.value is kansellering
    assert sendt == []


# --- Lekkasje gjennom den ekte adapteren (AD-12) ---------------------------------------


def _melding(tekst: str, stop_reason: str) -> Message:
    return Message.model_validate(
        {
            "id": "msg_falsk",
            "type": "message",
            "role": "assistant",
            "model": "claude-haiku-5-5",
            "content": [{"type": "text", "text": tekst}],
            "stop_reason": stop_reason,
            "stop_sequence": None,
            "usage": {"input_tokens": 1, "output_tokens": 1},
        }
    )


class FalskSdk:
    """Falsk `messages.create`: kaster feilen eller gir svaret, med kjenningsstreng i."""

    def __init__(self, feil=None, svar=None):
        self.feil, self.svar, self.messages = feil, svar, self

    async def create(self, **kwargs):
        if self.feil is not None:
            raise self.feil
        return self.svar


def _statusfeil(status: int, tekst: str):
    respons = httpx2.Response(status, request=httpx2.Request("POST", URL))
    body = {"error": {"message": tekst}}
    return anthropic.APIStatusError(tekst, response=respons, body=body)


_FORESPORSEL = httpx2.Request("POST", URL)
_LEKKER = f"{KJENNING} {FALSK_NOKKEL}"
SDK_TILFELLER = {
    "tidsavbrudd": FalskSdk(feil=anthropic.APITimeoutError(request=_FORESPORSEL)),
    "nettverksfeil": FalskSdk(
        feil=anthropic.APIConnectionError(message=_LEKKER, request=_FORESPORSEL)
    ),
    "ugyldig_nokkel": FalskSdk(feil=_statusfeil(401, _LEKKER)),
    "kvote": FalskSdk(feil=_statusfeil(429, _LEKKER)),
    "kreditt": FalskSdk(feil=_statusfeil(400, f"credit balance {_LEKKER}")),
    "tjenestefeil": FalskSdk(feil=_statusfeil(529, _LEKKER)),
    "intern_feil": FalskSdk(feil=ValueError(_LEKKER)),
    "ufullstendig_max_tokens": FalskSdk(svar=_melding(_LEKKER, "max_tokens")),
    "ufullstendig_struktur": FalskSdk(svar=_melding(f'{{"tull": "{_LEKKER}"}}', "end_turn")),
}


# Forventet feiltype per tilfelle (R5): ellers ville testen bestått selv om alt ble
# `intern_feil`.
FORVENTET_TYPE = {
    "tidsavbrudd": "tidsavbrudd",
    "nettverksfeil": "nettverksfeil",
    "ugyldig_nokkel": "ugyldig_nokkel",
    "kvote": "kvote",
    "kreditt": "kvote",
    "tjenestefeil": "tjenestefeil",
    "intern_feil": "intern_feil",
    "ufullstendig_max_tokens": "ufullstendig_svar",
    "ufullstendig_struktur": "ufullstendig_svar",
}


def _lekkasjeklient(kilde) -> TestClient:
    konfig = Konfig(_env_file=None, anthropic_api_key=FALSK_NOKKEL)
    return TestClient(
        lag_app(konfig, kilde), base_url="http://127.0.0.1", raise_server_exceptions=False
    )


def _kontroller_ingen_lekkasje(svar, caplog, capfd):
    ut = capfd.readouterr()
    for tekst in (svar.text, str(dict(svar.headers)), caplog.text, ut.out, ut.err):
        assert KJENNING not in tekst
        assert FALSK_NOKKEL not in tekst
        assert CV[:40] not in tekst
    assert not [r for r in caplog.records if r.exc_info]


@pytest.mark.parametrize("tilfelle", list(SDK_TILFELLER))
def test_ingen_lekkasje_gjennom_den_ekte_adapteren(tilfelle, caplog, capfd):
    caplog.set_level(logging.DEBUG)
    with _lekkasjeklient(AnthropicKilde(SDK_TILFELLER[tilfelle])) as klient:
        svar = klient.post(
            "/api/analyse",
            json={"cv": KJENNING + CV, "annonse": KJENNING + ANNONSE, "med_utkast": True},
        )
    assert svar.status_code >= 400
    assert set(svar.json()) == {"feil"}
    assert svar.json()["feil"][0]["type"] == FORVENTET_TYPE[tilfelle]
    _kontroller_ingen_lekkasje(svar, caplog, capfd)


def test_ingen_lekkasje_ved_uventet_unntak_utenfor_adapteren(monkeypatch, caplog, capfd):
    caplog.set_level(logging.DEBUG)

    async def kaster(kilde, foresporsel):
        raise RuntimeError(f"{_LEKKER} {foresporsel.cv[:40]}")

    monkeypatch.setattr(ruter, "kjor_analyse", kaster)
    with _lekkasjeklient(AnthropicKilde(FalskSdk())) as klient:
        svar = klient.post(
            "/api/analyse",
            json={"cv": KJENNING + CV, "annonse": ANNONSE, "med_utkast": True},
        )
    assert svar.status_code == 500
    _kontroller_ingen_lekkasje(svar, caplog, capfd)


@pytest.mark.parametrize(
    ("kropp", "forventet"),
    [
        ({"cv": KJENNING, "annonse": KJENNING, "med_utkast": True}, "for_kort"),
        ({"cv": KJENNING * 2000, "annonse": KJENNING * 2000, "med_utkast": True}, "for_lang"),
        ({"cv": KJENNING + CV, "annonse": ANNONSE, "med_utkast": "ja"}, "ugyldig_foresporsel"),
        (
            {"cv": KJENNING + CV, "annonse": ANNONSE, "med_utkast": True, "ekstra": KJENNING},
            "ugyldig_foresporsel",
        ),
    ],
    ids=["for-kort", "for-lang", "feil-type", "ekstra-felt"],
)
def test_ingen_lekkasje_ved_inputfeil(kropp, forventet, caplog, capfd):
    caplog.set_level(logging.DEBUG)
    with _lekkasjeklient(AnthropicKilde(FalskSdk())) as klient:
        svar = klient.post("/api/analyse", json=kropp)
    assert {f["type"] for f in svar.json()["feil"]} == {forventet}
    _kontroller_ingen_lekkasje(svar, caplog, capfd)


def test_ingen_lekkasje_i_demomodus(caplog, capfd):
    """Uten nøkkel: `ikke_tilgjengelig_i_demo`, og porten kalles ikke."""
    caplog.set_level(logging.DEBUG)
    sdk = FalskSdk(feil=AssertionError("porten skal ikke kalles"))
    with TestClient(
        lag_app(Konfig(_env_file=None), AnthropicKilde(sdk)),
        base_url="http://127.0.0.1",
        raise_server_exceptions=False,
    ) as klient:
        svar = klient.post(
            "/api/analyse", json={"cv": KJENNING + CV, "annonse": ANNONSE, "med_utkast": True}
        )
    assert svar.status_code == 409
    assert svar.json()["feil"][0]["type"] == "ikke_tilgjengelig_i_demo"
    _kontroller_ingen_lekkasje(svar, caplog, capfd)


def test_lekkasjetestene_dekker_alle_feiltyper_for_analyse():
    """Alle feiltypene i AD-10 som `/api/analyse` kan gi, er med. `lagret_svar_*`
    hører til demosvarene i Epic 3 og har ingen rute ennå."""
    dekket = set(FORVENTET_TYPE.values()) | {
        "for_kort",
        "for_lang",
        "ugyldig_foresporsel",
        "ikke_tilgjengelig_i_demo",
    }
    assert set(get_args(Feiltype)) - dekket == {"lagret_svar_mangler", "lagret_svar_ugyldig"}


def test_sdk_loggerne_staar_paa_warning_etter_lag_klient(monkeypatch):
    nivaer = {navn: logging.getLogger(navn).level for navn in anthropic_kilde.SDK_LOGGERE}
    try:
        for navn in anthropic_kilde.SDK_LOGGERE:
            logging.getLogger(navn).setLevel(logging.DEBUG)
        monkeypatch.setattr(anthropic_kilde, "AsyncAnthropic", lambda **kw: "k")
        anthropic_kilde.lag_klient(Konfig(_env_file=None, anthropic_api_key=FALSK_NOKKEL))
        for navn in anthropic_kilde.SDK_LOGGERE:
            assert logging.getLogger(navn).level == logging.WARNING, navn
    finally:
        for navn, niva in nivaer.items():
            logging.getLogger(navn).setLevel(niva)


# --- Direkte ASGI-tester av vakten og rå stier (R2–R4) -----------------------------------
# TestClient sender kroppen som én melding og normaliserer stier (`/../.env` blir
# `/.env`). Her kalles appen direkte, med kroppen i flere meldinger og rå stier.


def _scope(metode="POST", sti="/api/analyse", headere=None):
    return {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": metode,
        "scheme": "http",
        "path": sti,
        "raw_path": sti.encode(),
        "query_string": b"",
        "root_path": "",
        "headers": [(n.lower().encode(), v.encode()) for n, v in (headere or {}).items()],
        "client": ("127.0.0.1", 50000),
        "server": ("127.0.0.1", 8000),
    }


def _kall(app, scope, meldinger):
    """Kjører `app` med `meldinger` fra `receive` (deretter `http.disconnect`)."""
    ko = list(meldinger)
    sendt = []

    async def receive():
        return ko.pop(0) if ko else {"type": "http.disconnect"}

    async def send(melding):
        sendt.append(melding)

    asyncio.run(app(scope, receive, send))
    status = next((m["status"] for m in sendt if m["type"] == "http.response.start"), None)
    kropp = b"".join(m.get("body", b"") for m in sendt if m["type"] == "http.response.body")
    return status, kropp


class Opptaker:
    """Innerste app: tar opp hele kroppen den får, og svarer 200."""

    def __init__(self):
        self.kropper: list[bytes] = []
        self.etter: list[dict] = []

    async def __call__(self, scope, receive, send):
        deler = []
        while True:
            melding = await receive()
            deler.append(melding.get("body", b""))
            if not melding.get("more_body", False):
                break
        self.kropper.append(b"".join(deler))
        self.etter.append(await receive())  # neste kall går til ekte `receive`
        await send({"type": "http.response.start", "status": 200, "headers": []})
        await send({"type": "http.response.body", "body": b"ok"})


def _biter(kropp: bytes, storrelse: int):
    deler = [kropp[i : i + storrelse] for i in range(0, len(kropp), storrelse)]
    return [
        {"type": "http.request", "body": d, "more_body": i < len(deler) - 1}
        for i, d in enumerate(deler)
    ]


JSON = {"Host": "127.0.0.1", "Content-Type": "application/json"}


def test_vakten_teller_bytene_over_flere_meldinger():
    app = Opptaker()
    kropp = b"a" * (MAKS_BYTE + 1)
    status, svar = _kall(Foresporselsvakt(app), _scope(headere=JSON), _biter(kropp, 100_000))
    assert status == 400 and json.loads(svar) == UGYLDIG
    assert app.kropper == []


def test_vakten_spiller_av_kropp_fra_flere_meldinger():
    app = Opptaker()
    kropp = json.dumps(GYLDIG).encode()
    status, _ = _kall(Foresporselsvakt(app), _scope(headere=JSON), _biter(kropp, 97))
    assert status == 200
    assert app.kropper == [kropp]
    assert app.etter == [{"type": "http.disconnect"}]


def test_vakten_ved_frakobling_underveis():
    app = Opptaker()
    meldinger = [{"type": "http.request", "body": b'{"cv": "', "more_body": True}]
    status, _ = _kall(Foresporselsvakt(app), _scope(headere=JSON), meldinger)
    assert status == 400
    assert app.kropper == []


@pytest.mark.parametrize("lengde", ["abc", "-1", "1e3", str(MAKS_BYTE + 1)])
def test_vakten_avviser_ugyldig_eller_for_stor_content_length(lengde):
    """Avvises på headeren alene: kroppen er liten, og appen kalles ikke."""
    app = Opptaker()
    meldinger = [{"type": "http.request", "body": b"{}", "more_body": False}]
    status, _ = _kall(
        Foresporselsvakt(app), _scope(headere={**JSON, "Content-Length": lengde}), meldinger
    )
    assert status == 400
    assert app.kropper == []


@pytest.mark.parametrize("metode", ["PUT", "PATCH", "DELETE"])
def test_vakten_gjelder_andre_metoder_med_kropp(metode, lag_klient):
    kilde = MockKilde()
    klient = lag_klient(FALSK_NOKKEL, kilde=kilde)
    feil = klient.request(
        metode, "/api/analyse", content=b"{}", headers={"Content-Type": "text/plain"}
    )
    assert feil.status_code == 400 and feil.json() == UGYLDIG  # avvist før 405
    riktig = klient.request(metode, "/api/analyse", json=GYLDIG)
    assert riktig.status_code == 405  # vakten slipper gjennom; ruten finnes bare for POST
    assert kilde.kall == []


@pytest.mark.parametrize("metode", ["GET", "HEAD", "OPTIONS"])
def test_vakten_slipper_metoder_uten_kropp_gjennom_uten_aa_lese(metode):
    app = Opptaker()
    meldinger = [{"type": "http.request", "body": b"x" * 10, "more_body": False}]
    status, _ = _kall(Foresporselsvakt(app), _scope(metode=metode, headere={}), meldinger)
    assert status == 200
    assert app.kropper == [b"x" * 10]  # kroppen er urørt og lest av appen selv


@pytest.mark.parametrize("verdi", ["same-site", "none", "same-origin"])
def test_sec_fetch_site_uten_cross_site_godtas(verdi, lag_klient):
    """Bevisst: bare `cross-site` avvises på denne headeren. Et annet opphav på samme
    nettsted (`same-site`) stoppes av Origin-kontrollen når nettleseren sender Origin."""
    klient = lag_klient(FALSK_NOKKEL, kilde=MockKilde())
    assert (
        klient.post("/api/analyse", json=GYLDIG, headers={"Sec-Fetch-Site": verdi}).status_code
        == 200
    )
    annen = {"Sec-Fetch-Site": "same-site", "Origin": "http://localhost:3000"}
    assert klient.post("/api/analyse", json=GYLDIG, headers=annen).status_code == 400


@pytest.mark.parametrize(
    "sti", ["/../.env", "/js/../../.env", "/./.env", "/js/../../pyproject.toml", "//.env"]
)
def test_raa_stier_utenfor_web_gir_404(sti):
    """Stiene sendes uendret til appen (ingen normalisering i klienten)."""
    app = lag_app(Konfig(_env_file=None, anthropic_api_key=FALSK_NOKKEL), MockKilde())
    status, kropp = _kall(app, _scope(metode="GET", sti=sti, headere={"Host": "127.0.0.1"}), [])
    assert status == 404
    assert b"ANTHROPIC" not in kropp and b"[project]" not in kropp
