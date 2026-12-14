"""Evalueringsskriptet, forsøksloggen, budsjettet og låsekontrollen (Story 4.3, AD-15).

Alle testene er offline og bruker en falsk port i en midlertidig prosjektrot med kopi av
testdataene og regelfilene og en konstruert fasit med unike syntetiske markører.
Ingen ekte KI-kall, ingen nøkkel og ingen Anthropic-klient (AD-19). Den ekte loggen
`eval/logg/forsok.jsonl` røres aldri.
"""

import asyncio
import hashlib
import json
import shutil
from pathlib import Path

import pytest
from evalmoduler import _last
from mockkilde import les_mockdata

from app.core.feil import KIFeil
from app.core.kontrakt import Rasvar
from app.ki import prompts

kj = _last("kjor_evaluering")
fl = _last("forsokslogg")
budsjett = _last("budsjett")
laaskontroll = _last("laaskontroll")

PROSJEKTROT = Path(__file__).resolve().parents[2]
MARKORER = ("FASITMARKØR-Q7Z-VURDERING", "FASITMARKØR-Q7Z-BEGRUNNELSE", "FASITMARKØR-Q7Z-STATUS")
TK_MARKOR = "TKMARKØR-Q7Z-TITTEL"


# Oppsett ----------------------------------------------------------------------------


def _skriv_laas(rot: Path) -> None:
    laas = {"laast": "2026-12-14"}
    for seksjon, filer in laaskontroll.forventede_filer(rot).items():
        laas[seksjon] = {s: hashlib.sha256((rot / s).read_bytes()).hexdigest() for s in filer}
    (rot / laaskontroll.LAASEFIL).write_text(json.dumps(laas, indent=2) + "\n", encoding="utf-8")


@pytest.fixture
def rot(tmp_path: Path) -> Path:
    """Midlertidig prosjektrot: testdata, regelfiler, konstruert fasit og gyldig lås."""
    shutil.copytree(PROSJEKTROT / "data" / "testdata", tmp_path / "data" / "testdata")
    tk = tmp_path / "data" / "testdata" / "testkombinasjoner.json"
    rader = json.loads(tk.read_bytes())
    for rad in rader:
        rad["tittel"] = f"{TK_MARKOR} {rad['id']}"
        rad["beskrivelse"] = f"{TK_MARKOR} beskrivelse"
    tk.write_text(json.dumps(rader, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (tmp_path / "eval").mkdir()
    for regel in laaskontroll.REGLER:
        shutil.copy(PROSJEKTROT / regel, tmp_path / regel)
    fasit = tmp_path / "data" / "fasit"
    fasit.mkdir(parents=True)
    for n in range(1, 7):
        (fasit / f"T{n}.json").write_text(
            json.dumps({"testkombinasjon": f"T{n}", "markorer": MARKORER}) + "\n",
            encoding="utf-8",
        )
    _skriv_laas(tmp_path)
    return tmp_path


def svar(
    tekst: str | None = None,
    stop_reason: str | None = "end_turn",
    tokens: int | str = 1000,
) -> Rasvar:
    return Rasvar(
        rasvar_tekst=tekst if tekst is not None else les_mockdata("analysesvar_med_utkast.json"),
        stop_reason=stop_reason,
        modell=prompts.MODELL,
        promptversjon=prompts.PROMPTVERSJON,
        skjemaversjon="v1",
        innstillinger={},
        request_id="req_falsk",
        input_tokens=tokens,
        output_tokens=tokens,
    )


class FalskPort:
    """Gir svarene i rekkefølge (Rasvar eller KIFeil som kastes); deretter et gyldig svar."""

    def __init__(self, *svar_) -> None:
        self.svar = list(svar_)
        self.kall: list[tuple] = []

    async def analyser(self, cv: str, annonse: str, med_utkast: bool) -> Rasvar:
        self.kall.append((cv, annonse, med_utkast))
        neste = self.svar.pop(0) if self.svar else svar()
        if isinstance(neste, BaseException):
            raise neste
        return neste

    async def lag_soknadsutkast(self, *args):  # pragma: no cover - brukes ikke
        raise AssertionError("evalueringen skal ikke lage nytt utkast")


def kjor(port, rot: Path, **kw):
    kw.setdefault("startforbruk", 10.0)
    kw.setdefault("planlagte", 1)
    kw.setdefault("begrunnelse_kjoringer", "tid")
    return asyncio.run(kj.kjor(port, rot, **kw))


def fortsett(port, rot: Path):
    return asyncio.run(kj.kjor(port, rot))


def poster(rot: Path) -> list:
    return fl.Forsokslogg(rot / kj.LOGGFIL).les()


def linjer(rot: Path) -> list[str]:
    return (rot / kj.LOGGFIL).read_text(encoding="utf-8").splitlines()


def fullforte(rot: Path) -> list:
    return [p for p in poster(rot) if p.posttype == "forsok" and p.fase == "fullfort"]


# Budsjett ---------------------------------------------------------------------------


def test_kostnad_og_budsjettformel():
    assert budsjett.kostnad_kr(1_000_000, 0) == pytest.approx(0.10 * 12)
    assert budsjett.kostnad_kr(0, 1_000_000) == pytest.approx(0.50 * 12)
    assert budsjett.gjenstaende_kr(150.0, [1.0, 2.5]) == pytest.approx(46.5)
    assert budsjett.rekker(1.0, 1.0) and not budsjett.rekker(0.99, 1.0)
    with pytest.raises(ValueError):
        budsjett.kostnad_kr(-1, 0)


@pytest.mark.parametrize("verdi", [-0.01, float("nan"), float("inf"), True, "5"])
def test_ugyldig_startforbruk_avvises(verdi):
    with pytest.raises(ValueError):
        budsjett.gyldig_startforbruk(verdi)


def test_verste_tilfelle_dekker_hele_foresporselen_og_max_tokens():
    cv, annonse = "a" * 100, "b" * 100
    verste = kj.verste_tilfelle_kr(cv, annonse)
    skjema = json.dumps(kj.leverandorskjema(kj.AnalysesvarMedUtkast), ensure_ascii=False)
    tegn = len(prompts.SYSTEMPROMPT) + len(prompts.analyseprompt(cv, annonse, True)) + len(skjema)
    # Hele forespørselen: systemprompt, brukerprompt og svarskjema, pluss max_tokens.
    assert verste == pytest.approx(budsjett.kostnad_kr(tegn, prompts.MAX_TOKENS), rel=1e-12)
    assert verste >= budsjett.kostnad_kr(0, prompts.MAX_TOKENS)


# Låsekontroll -----------------------------------------------------------------------


def test_gyldig_laas_har_ingen_feil(rot):
    assert laaskontroll.kontroller_laas(rot) == []


def test_ekte_laas_er_gyldig():
    assert laaskontroll.kontroller_laas(PROSJEKTROT) == []


@pytest.mark.parametrize(
    ("endring", "forventet"),
    [
        (lambda r: (r / "data/fasit/T3.json").write_text("{}\n"), "T3.json er endret"),
        (lambda r: (r / "eval/fasit-laas.json").unlink(), "mangler"),
        (lambda r: (r / "data/fasit/T6.json").unlink(), "T6.json mangler"),
        (lambda r: (r / "data/testdata/CV1.txt").write_text("x"), "CV1.txt er endret"),
        (lambda r: (r / "eval/beregning.py").write_text("x"), "beregning.py er endret"),
        (lambda r: (r / "data/testdata/ny.txt").write_text("x"), "ny.txt er ikke låst"),
        (lambda r: (r / "eval/fasit-laas.json").write_text("{"), "ikke gyldig JSON"),
        (lambda r: (r / "eval/fasit-laas.json").write_bytes(b'{"laast": 1}\r\n'), "\\r"),
    ],
)
def test_ugyldig_laas_stopper_for_noen_post(rot, endring, forventet):
    endring(rot)
    feil = laaskontroll.kontroller_laas(rot)
    assert any(forventet in f for f in feil), feil
    port = FalskPort()
    with pytest.raises(kj.Evalueringsfeil, match="Låsekontrollen feilet"):
        kjor(port, rot)
    assert port.kall == []
    assert not (rot / kj.LOGGFIL).exists()


def test_laas_med_ekstra_eller_ugyldige_felt_avvises(rot):
    laas = json.loads((rot / "eval/fasit-laas.json").read_text())
    laas["regler"]["eval/annen.py"] = "0" * 64
    laas["fasit"]["data/fasit/T1.json"] = "ikke-en-hash"
    laas["laast"] = "20261214"
    (rot / "eval/fasit-laas.json").write_text(json.dumps(laas))
    feil = laaskontroll.kontroller_laas(rot)
    assert any("annen.py er låst, men hører ikke til" in f for f in feil)
    assert any("T1.json: ugyldig hash" in f for f in feil)
    assert any("gyldig dato" in f for f in feil)


# Logg og plan -----------------------------------------------------------------------


def test_formell_start_skriver_plan_startforbruk_og_forsok(rot):
    port = FalskPort()
    sammendrag = kjor(port, rot)
    p = poster(rot)
    assert [x.posttype for x in p[:2]] == ["plan", "startforbruk"]
    plan = p[0]
    assert plan.evaluering_id == "E1" and plan.planlagte_kjoringer == 1
    assert plan.begrunnelse_kjoringer == "tid"
    assert plan.fasit_laas_sha256 == laaskontroll.laas_sha256(rot)
    assert plan.modell == prompts.MODELL and plan.promptversjon == prompts.PROMPTVERSJON
    assert plan.testkombinasjoner == ["T1", "T2", "T3", "T4", "T5", "T6"]
    assert fl.planlagte_kjoringer(p) == 1
    assert p[1].startforbruk_kr == 10.0 and p[1].budsjettgrunnlag_kr == 10.0
    ferdige = fullforte(rot)
    assert [(f.testkombinasjon, f.kjoring, f.forsok) for f in ferdige] == [
        (f"T{n}", 1, 1) for n in range(1, 7)
    ]
    assert all(f.utfall == "ok" and f.kostnad_kilde == "faktisk" for f in ferdige)
    assert sammendrag.stopp is None and sammendrag.nye_forsok == 6
    assert len(port.kall) == 6


def test_hver_post_er_en_linje_uten_null_og_rasvaret_er_uendret(rot):
    kjor(FalskPort(), rot)
    for linje in linjer(rot):
        post = json.loads(linje)
        assert None not in post.values() and 0 not in (
            post.get("input_tokens"),
            post.get("output_tokens"),
        )
    f = fullforte(rot)[0]
    assert f.rasvar_tekst == les_mockdata("analysesvar_med_utkast.json")
    assert f.sha256_rasvar == hashlib.sha256(f.rasvar_tekst.encode()).hexdigest()
    assert f.sha256_cv == hashlib.sha256((rot / "data/testdata/CV1.txt").read_bytes()).hexdigest()


def test_loggen_far_bare_nye_linjer(rot):
    kjor(FalskPort(), rot, planlagte=1)
    for_ = linjer(rot)
    kjor(FalskPort(), rot, ny_evaluering="godkjent av Syvert, memlog 2026-12-14")
    etter = linjer(rot)
    assert etter[: len(for_)] == for_ and len(etter) > len(for_)


def test_planen_kan_ikke_endres(rot):
    kjor(FalskPort(KIFeil("kvote")), rot)
    antall = len(linjer(rot))
    for kw in ({"startforbruk": 0.0}, {"planlagte": 3}, {"begrunnelse_kjoringer": "annen"}):
        with pytest.raises(kj.Evalueringsfeil, match="kan ikke endres"):
            asyncio.run(kj.kjor(FalskPort(), rot, **kw))
    assert len(linjer(rot)) == antall


def test_start_uten_startforbruk_eller_gyldig_plan_avvises(rot):
    for kw in (
        {"startforbruk": None},
        {"planlagte": 2},
        {"begrunnelse_kjoringer": " "},
        {"startforbruk": -1.0},
    ):
        with pytest.raises(kj.Evalueringsfeil):
            kjor(FalskPort(), rot, **kw)
    assert not (rot / kj.LOGGFIL).exists()


def test_ufullstendig_siste_linje_stopper(rot):
    kjor(FalskPort(), rot)
    with open(rot / kj.LOGGFIL, "a", encoding="utf-8") as f:
        f.write('{"posttype": "forsok"')
    with pytest.raises(fl.Loggfeil, match="ufullstendig"):
        fortsett(FalskPort(), rot)


def test_endret_laas_etter_plan_stopper_gjenopptakelse(rot):
    kjor(FalskPort(KIFeil("kvote"), KIFeil("kvote"), KIFeil("kvote")), rot)
    laas = json.loads((rot / "eval/fasit-laas.json").read_text())
    (rot / "eval/fasit-laas.json").write_text(json.dumps(laas, indent=4) + "\n")
    with pytest.raises(kj.Evalueringsfeil, match="Låsefila er endret"):
        fortsett(FalskPort(), rot)


# Nye forsøk og stopp ------------------------------------------------------------------


@pytest.mark.parametrize("feiltype", ["kvote", "tidsavbrudd", "nettverksfeil", "tjenestefeil"])
def test_teknisk_feil_gir_nytt_forsok(rot, feiltype):
    kjor(FalskPort(KIFeil(feiltype)), rot)
    t1 = [f for f in fullforte(rot) if f.testkombinasjon == "T1"]
    assert [(f.forsok, f.utfall) for f in t1] == [(1, feiltype), (2, "ok")]
    assert t1[0].kostnad_kilde == "anslag_verste_tilfelle"
    assert t1[0].input_tokens == "ukjent" and t1[0].rasvar_tekst == "ukjent"


def test_hoyst_tre_forsok_og_deretter_ikke_gjennomfort(rot):
    port = FalskPort(*(KIFeil("tjenestefeil") for _ in range(5)))
    kjor(port, rot)
    t1 = [f for f in fullforte(rot) if f.testkombinasjon == "T1"]
    assert [f.forsok for f in t1] == [1, 2, 3]
    assert fl.kjoring_er_ferdig(t1)
    t2 = [f for f in fullforte(rot) if f.testkombinasjon == "T2"]
    assert [(f.forsok, f.utfall) for f in t2] == [(1, "tjenestefeil"), (2, "tjenestefeil")] + [
        (3, "ok")
    ]


def test_ufullstendig_svar_gir_ikke_nytt_forsok(rot):
    kjor(FalskPort(svar(stop_reason="max_tokens"), svar(tekst="{ikke json")), rot)
    ferdige = fullforte(rot)
    t1 = [f for f in ferdige if f.testkombinasjon == "T1"]
    t2 = [f for f in ferdige if f.testkombinasjon == "T2"]
    assert [(f.forsok, f.utfall) for f in t1] == [(1, "ufullstendig_svar")]
    assert [(f.forsok, f.utfall) for f in t2] == [(1, "ufullstendig_svar")]
    assert t1[0].stop_reason == "max_tokens" and t1[0].kostnad_kilde == "faktisk"


@pytest.mark.parametrize("feiltype", ["ugyldig_nokkel", "intern_feil"])
def test_nokkelfeil_og_intern_feil_stopper(rot, feiltype):
    port = FalskPort(svar(), KIFeil(feiltype))
    sammendrag = kjor(port, rot)
    siste = poster(rot)[-1]
    assert siste.posttype == "stopp" and siste.grunn == feiltype
    assert siste.ikke_gjennomfort == ["T2/1", "T3/1", "T4/1", "T5/1", "T6/1"]
    assert sammendrag.stopp == feiltype and len(port.kall) == 2
    with pytest.raises(kj.Evalueringsfeil, match="stoppet"):
        fortsett(FalskPort(), rot)


def test_uventet_unntak_fra_porten_blir_intern_feil(rot):
    kjor(FalskPort(RuntimeError("hemmelig tekst")), rot)
    assert fullforte(rot)[0].utfall == "intern_feil"
    assert "hemmelig" not in (rot / kj.LOGGFIL).read_text()


# Budsjett i skriptet ------------------------------------------------------------------


def test_budsjettstopp_for_forsok_nar_budsjettet_ikke_rekker(rot):
    port = FalskPort()
    kjor(port, rot, startforbruk=199.99)
    p = poster(rot)
    assert p[-1].posttype == "stopp" and p[-1].grunn == "budsjett"
    assert p[-1].ikke_gjennomfort == [f"T{n}/1" for n in range(1, 7)]
    assert port.kall == []


def test_budsjettstopp_midt_i_evalueringen(rot):
    cv = (rot / "data/testdata/CV1.txt").read_text(encoding="utf-8")
    annonse = (rot / "data/testdata/A1.txt").read_text(encoding="utf-8")
    verste = kj.verste_tilfelle_kr(cv, annonse)
    # Plass til omtrent to forsøk med kostnaden i verste tilfelle.
    start = budsjett.BUDSJETT_KR - 2.5 * verste
    port = FalskPort(*(KIFeil("nettverksfeil") for _ in range(10)))
    kjor(port, rot, startforbruk=start)
    stopp = poster(rot)[-1]
    assert stopp.posttype == "stopp" and stopp.grunn == "budsjett"
    assert len(port.kall) == 2
    assert stopp.ikke_gjennomfort[0] == "T1/1"
    assert stopp.gjenstaende_kr < verste


def test_ukjent_tokenforbruk_gir_kostnad_i_verste_tilfelle_aldri_null(rot):
    kjor(FalskPort(svar(tokens="ukjent")), rot)
    f = fullforte(rot)[0]
    assert f.kostnad_kilde == "anslag_verste_tilfelle" and f.kostnad_kr > 0
    assert f.input_tokens == "ukjent"


def test_ny_evaluering_nullstiller_ikke_budsjettet(rot):
    kjor(FalskPort(), rot, startforbruk=50.0)
    brukt = sum(fl.registrerte_kostnader(poster(rot), "E1"))
    kjor(FalskPort(), rot, startforbruk=0.0, ny_evaluering="godkjent av Syvert")
    start2 = [p for p in poster(rot) if p.posttype == "startforbruk"][-1]
    assert start2.evaluering_id == "E2" and start2.startforbruk_kr == 0.0
    assert start2.budsjettgrunnlag_kr == pytest.approx(50.0 + brukt)
    plan2 = fl.aktiv_plan(poster(rot))
    assert plan2.begrunnelse_ny_evaluering == "godkjent av Syvert"


def test_ny_evaluering_krever_begrunnelse_og_tidligere_evaluering(rot):
    with pytest.raises(kj.Evalueringsfeil):
        kjor(FalskPort(), rot, ny_evaluering="begrunnelse")
    kjor(FalskPort(), rot)
    with pytest.raises(kj.Evalueringsfeil):
        kjor(FalskPort(), rot, ny_evaluering="  ")


# Gjenopptakelse -----------------------------------------------------------------------


class Avbryt(BaseException):
    """Simulerer at skriptet stopper midt i et kall (f.eks. Ctrl+C)."""


def test_gjenopptakelse_dupliserer_ikke_og_avbrutt_forsok_teller_konservativt(rot):
    with pytest.raises(Avbryt):
        kjor(FalskPort(svar(), svar(), Avbryt()), rot, planlagte=1)
    startet = [p for p in poster(rot) if p.posttype == "forsok"][-1]
    assert (startet.testkombinasjon, startet.fase) == ("T3", "startet")
    port = FalskPort()
    fortsett(port, rot)
    ferdige = fullforte(rot)
    nokler = [(f.testkombinasjon, f.kjoring, f.forsok) for f in ferdige]
    assert len(nokler) == len(set(nokler))
    assert ("T1", 1, 1) in nokler and ("T3", 1, 2) in nokler and ("T3", 1, 1) not in nokler
    assert len(port.kall) == 4  # T3 (nytt forsøk), T4, T5, T6
    kostnader = fl.registrerte_kostnader(poster(rot), "E1")
    assert startet.kostnad_kr in kostnader and startet.kostnad_kilde == "anslag_verste_tilfelle"
    assert len([p for p in poster(rot) if p.posttype == "plan"]) == 1


def test_ferdig_evaluering_gjor_ingen_nye_kall(rot):
    kjor(FalskPort(), rot)
    antall = len(linjer(rot))
    port = FalskPort()
    fortsett(port, rot)
    assert port.kall == [] and len(linjer(rot)) == antall


def test_tre_planlagte_kjoringer(rot):
    kjor(FalskPort(), rot, planlagte=3, begrunnelse_kjoringer="NFR-13")
    assert len(fullforte(rot)) == 18


# SM-2 ---------------------------------------------------------------------------------


def test_sm2_teller_ugyldige_og_fangede_kildehenvisninger(rot):
    cv = (rot / "data/testdata/CV1.txt").read_text(encoding="utf-8")
    sitat = cv.splitlines()[2]
    data = json.loads(les_mockdata("analysesvar_med_utkast.json"))
    for i, krav in enumerate(data["krav"]):
        krav["status"] = "dekket"
        krav["kildehenvisning"] = sitat if i == 0 else f"finnes ikke i CV {i}"
    kjor(FalskPort(svar(tekst=json.dumps(data, ensure_ascii=False))), rot)
    f = fullforte(rot)[0]
    assert f.utfall == "ok"
    assert f.sm2_ugyldige == len(data["krav"]) - 1 == f.sm2_fanget


def test_sm2_er_ukjent_uten_gyldig_svar(rot):
    kjor(FalskPort(KIFeil("kvote")), rot)
    f = fullforte(rot)[0]
    assert f.sm2_ugyldige == "ukjent" and f.sm2_fanget == "ukjent"


# Isolasjon av fasiten (R4) ------------------------------------------------------------


def test_porten_far_bare_cv_og_annonsetekst(rot):
    port = FalskPort()
    kjor(port, rot)
    rader = json.loads((rot / "data/testdata/testkombinasjoner.json").read_bytes())
    for (cv, annonse, med_utkast), rad in zip(port.kall, rader, strict=True):
        assert cv == (rot / "data/testdata" / rad["cv_fil"]).read_bytes().decode()
        assert annonse == (rot / "data/testdata" / rad["annonse_fil"]).read_bytes().decode()
        assert med_utkast is True
        foresporsel = prompts.SYSTEMPROMPT + prompts.analyseprompt(cv, annonse, True)
        for markor in (*MARKORER, TK_MARKOR):
            assert markor not in foresporsel


def test_skriptet_leser_ikke_fasitinnhold():
    kilde = (PROSJEKTROT / "eval" / "kjor_evaluering.py").read_text(encoding="utf-8")
    assert "data/fasit" not in kilde and '"fasit"' not in kilde
    assert "tittel" not in kilde.replace("aldri tittel", "")


def test_main_uten_ekte_kall_flagg_gjor_ingenting(capsys):
    assert kj.main([]) == 2
    assert "--ekte-kall" in capsys.readouterr().out


# Samtidige kjøringer -------------------------------------------------------------------


def test_samtidig_kjoring_avvises_uten_nye_poster(rot):
    import fcntl
    import os

    with pytest.raises(Avbryt):
        kjor(FalskPort(svar(), Avbryt()), rot)
    antall = len(linjer(rot))
    annen = os.open(rot / "eval", os.O_RDONLY)
    try:
        fcntl.flock(annen, fcntl.LOCK_EX | fcntl.LOCK_NB)
        port = FalskPort()
        with pytest.raises(kj.Evalueringsfeil, match="En annen evaluering kjører"):
            fortsett(port, rot)
        assert port.kall == [] and len(linjer(rot)) == antall
    finally:
        os.close(annen)
    fortsett(FalskPort(), rot)  # låsen er sluppet
    assert len(linjer(rot)) > antall


# M1–M3: stopp etter krasj, ugyldig UTF-8 og sammenheng i loggen ------------------------


def _skriv_linjer(rot: Path, rader: list[str]) -> None:
    (rot / kj.LOGGFIL).write_text("\n".join(rader) + "\n", encoding="utf-8")


def test_manglende_stopp_etter_krasj_skrives_ved_gjenopptakelse(rot):
    kjor(FalskPort(svar(), KIFeil("intern_feil")), rot)
    rader = linjer(rot)
    assert json.loads(rader[-1])["posttype"] == "stopp"
    _skriv_linjer(rot, rader[:-1])  # som om prosessen døde før stopp-posten
    port = FalskPort()
    sammendrag = fortsett(port, rot)
    assert port.kall == [] and sammendrag.stopp == "intern_feil"
    siste = poster(rot)[-1]
    assert siste.posttype == "stopp" and siste.grunn == "intern_feil"
    assert siste.ikke_gjennomfort == ["T2/1", "T3/1", "T4/1", "T5/1", "T6/1"]


def test_ugyldig_utf8_i_loggen_gir_loggfeil(rot):
    (rot / "eval/logg").mkdir()
    (rot / kj.LOGGFIL).write_bytes(b"\xff\xfe\n")
    with pytest.raises(fl.Loggfeil, match="UTF-8"):
        fortsett(FalskPort(), rot)


def _endre(rader: list[str], indeks: int, **felt) -> list[str]:
    post = json.loads(rader[indeks])
    post.update(felt)
    return [*rader[:indeks], json.dumps(post, ensure_ascii=False), *rader[indeks + 1 :]]


def _forsok_indekser(rader: list[str]) -> list[int]:
    return [i for i, r in enumerate(rader) if json.loads(r)["posttype"] == "forsok"]


@pytest.mark.parametrize(
    ("endring", "forventet"),
    [
        (lambda r, f: [*r, r[f[0]]], "dobbel startet-post"),
        (lambda r, f: [*r, r[f[1]]], "dobbel fullfort-post"),
        (lambda r, f: _endre(_endre(r, f[2], forsok=3), f[3], forsok=3), "sammenhengende"),
        (lambda r, f: [x for i, x in enumerate(r) if i != f[0]], "fullfort uten"),
        (lambda r, f: _endre(r, f[0], kjoring=2), "utenfor planen"),
        (lambda r, f: _endre(r, f[0], testkombinasjon="T9"), "utenfor planen"),
        (lambda r, f: _endre(r, f[0], evaluering_id="E2"), "aktive planen"),
        (lambda r, f: [r[0], r[1], r[1], *r[2:]], "mer enn én startforbruk"),
        (lambda r, f: [r[0], *r[2:]], "før startforbruk"),
        (lambda r, f: _endre(r, 0, evaluering_id="E2"), "evaluering_id for planen"),
    ],
)
def test_usammenhengende_logg_gir_hard_stopp(rot, endring, forventet):
    kjor(FalskPort(KIFeil("kvote")), rot)  # T1: forsøk 1 (kvote) og forsøk 2 (ok)
    rader = linjer(rot)
    _skriv_linjer(rot, endring(rader, _forsok_indekser(rader)))
    port = FalskPort()
    with pytest.raises(fl.Loggfeil, match=forventet):
        fortsett(port, rot)
    assert port.kall == []


def test_post_etter_stopp_gir_hard_stopp(rot):
    kjor(FalskPort(KIFeil("ugyldig_nokkel")), rot)
    rader = linjer(rot)
    _skriv_linjer(rot, [*rader, rader[_forsok_indekser(rader)[0]]])
    with pytest.raises(fl.Loggfeil, match="etter stopp"):
        fortsett(FalskPort(), rot)
