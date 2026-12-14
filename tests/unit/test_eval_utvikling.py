"""Utviklingseksemplene og utviklingsskriptet (Story 4.4, PF-7, PF-17, NFR-1, U-7).

Alt er offline: falsk port i en midlertidig prosjektrot, ingen nøkkel, ingen klient og
ingen ekte KI-kall (AD-19). Den ekte loggen i `eval/logg/` røres aldri.
"""

import asyncio
import fcntl
import json
import os
import shutil
from pathlib import Path

import pytest
from evalmoduler import _last
from mockkilde import les_mockdata
from test_eval_kjoring import (  # noqa: F401 (fikstur)
    FalskPort,
    linjer,
    rot,
    svar,
)

from app.core.feil import KIFeil
from app.core.inputkontroll import kontroller

ku = _last("kjor_utvikling")
kj = _last("kjor_evaluering")
fl = _last("forsokslogg")
budsjett = _last("budsjett")

PROSJEKTROT = Path(__file__).resolve().parents[2]
UTVIKLING = PROSJEKTROT / "data" / "utviklingseksempler"
MERKELINJER = {
    "Fiktivt utviklingseksempel. Navn, virksomheter og steder er konstruert for prosjektet.",
    "Fictional development example. Names, companies and places are constructed for this project.",
}


# Datatest av utviklingseksemplene -------------------------------------------------------


def test_utviklingseksemplene_er_noyaktig_u1_og_u2():
    navn = sorted(f.name for f in UTVIKLING.iterdir() if f.name != ".DS_Store")
    assert navn == ["U1-A.txt", "U1-CV.txt", "U2-A.txt", "U2-CV.txt"]


@pytest.mark.parametrize("eksempel", ["U1", "U2"])
def test_utviklingseksemplene_er_fiktive_utf8_lf_og_innenfor_grensene(eksempel):
    cv_data = (UTVIKLING / f"{eksempel}-CV.txt").read_bytes()
    annonse_data = (UTVIKLING / f"{eksempel}-A.txt").read_bytes()
    for data in (cv_data, annonse_data):
        assert b"\r" not in data and data.endswith(b"\n")
        assert data.decode("utf-8").split("\n", 1)[0] in MERKELINJER
    assert kontroller(cv_data.decode("utf-8"), annonse_data.decode("utf-8")) == []


# Oppsett av rot med utviklingseksempler ---------------------------------------------


@pytest.fixture
def urot(rot: Path) -> Path:  # noqa: F811
    shutil.copytree(UTVIKLING, rot / "data" / "utviklingseksempler")
    return rot


def kall(port, r: Path, eksempel="U1", startforbruk=5.0, **kw):
    return asyncio.run(ku.kjor(port, r, eksempel=eksempel, startforbruk=startforbruk, **kw))


def uposter(r: Path) -> list:
    return fl.Forsokslogg(r / kj.UTVIKLINGSLOGG, formell=False).les()


def ufullforte(r: Path) -> list:
    return [p for p in uposter(r) if p.posttype == "forsok" and p.fase == "fullfort"]


# Utviklingskall -------------------------------------------------------------------------


def test_utviklingskall_har_egen_logg_med_formell_false(urot):
    port = FalskPort()
    resultat = kall(port, urot)
    assert resultat.okt == "D1" and resultat.utfall == "ok"
    p = uposter(urot)
    assert [x.posttype for x in p] == ["startforbruk", "forsok", "forsok"]
    assert all(x.formell is False for x in p)
    assert not (urot / kj.LOGGFIL).exists()
    for linje in linjer_u(urot):
        assert json.loads(linje)["formell"] is False


def linjer_u(r: Path) -> list[str]:
    return (r / kj.UTVIKLINGSLOGG).read_text(encoding="utf-8").splitlines()


def test_porten_far_bare_utviklingseksemplet(urot):
    port = FalskPort()
    kall(port, urot, eksempel="U2")
    (cv, annonse, med_utkast) = port.kall[0]
    assert cv == (urot / "data/utviklingseksempler/U2-CV.txt").read_text(encoding="utf-8")
    assert annonse == (urot / "data/utviklingseksempler/U2-A.txt").read_text(encoding="utf-8")
    for n in range(1, 7):
        assert (urot / f"data/fasit/T{n}.json").read_text() not in cv + annonse


def test_skriptet_bruker_ikke_t1_t6_eller_fasiten():
    kilde = (PROSJEKTROT / "eval" / "kjor_utvikling.py").read_text(encoding="utf-8")
    assert "testdata" not in kilde and "data/fasit" not in kilde
    assert "testkombinasjoner" not in kilde


def test_nytt_kall_for_samme_eksempel_krever_begrunnelse(urot):
    kall(FalskPort(), urot)
    antall = len(linjer_u(urot))
    for begrunnelse in (None, "  "):
        with pytest.raises(kj.Evalueringsfeil, match="--nytt-kall"):
            kall(FalskPort(), urot, nytt_kall=begrunnelse)
    assert len(linjer_u(urot)) == antall
    resultat = kall(FalskPort(), urot, nytt_kall="godkjent av Syvert: prompt justert")
    assert resultat.okt == "D2"
    assert [p.kjoring for p in ufullforte(urot)] == [1, 2]
    assert "godkjent av Syvert" in uposter(urot)[-3].kilde


def test_feilet_forste_kall_krever_ogsa_begrunnelse(urot):
    kall(FalskPort(svar(stop_reason="max_tokens")), urot)
    with pytest.raises(kj.Evalueringsfeil, match="--nytt-kall"):
        kall(FalskPort(), urot)


class Avbrudd(BaseException):
    """Som Ctrl-C eller at prosessen stopper midt i et kall."""


def test_avbrutt_forsok_teller_mot_grensen_og_i_budsjettet(urot):
    with pytest.raises(Avbrudd):
        kall(FalskPort(Avbrudd()), urot, eksempel="U1", startforbruk=20.0)
    p = uposter(urot)
    assert [(x.posttype, getattr(x, "fase", None)) for x in p] == [
        ("startforbruk", None),
        ("forsok", "startet"),
    ]
    anslag = p[1].kostnad_kr
    assert p[1].kostnad_kilde == "anslag_verste_tilfelle" and anslag > 0
    # Utviklingsskriptet gjenopptar ikke: neste økt tar med anslaget i grunnlaget.
    kall(FalskPort(*[KIFeil("tjenestefeil")] * 3), urot, eksempel="U2", startforbruk=20.0)
    d2 = [x for x in uposter(urot) if x.posttype == "startforbruk"][-1]
    assert d2.budsjettgrunnlag_kr == pytest.approx(20.0 + anslag)
    # Og det avbrutte forsøket teller mot grensen: 1 + 3 + 3 + 1 = 8.
    kall(FalskPort(*[KIFeil("tjenestefeil")] * 3), urot, eksempel="U1", nytt_kall="godkjent")
    resultat = kall(FalskPort(KIFeil("tjenestefeil")), urot, eksempel="U2", nytt_kall="godkjent")
    assert resultat.stopp == "maks_forsok" and len(ufullforte(urot)) == 7
    assert len(ku._forsoksnokler(uposter(urot))) == 8


def test_hoyst_atte_forsok_totalt(urot):
    feil = [KIFeil("tjenestefeil") for _ in range(20)]
    kall(FalskPort(*feil), urot, eksempel="U1")  # 3 forsøk
    kall(FalskPort(*feil), urot, eksempel="U2")  # 3 forsøk
    resultat = kall(FalskPort(*feil), urot, eksempel="U1", nytt_kall="godkjent")  # 2 forsøk
    assert resultat.stopp == "maks_forsok"
    assert len(ufullforte(urot)) == 8
    with pytest.raises(kj.Evalueringsfeil, match="8 utviklingsforsøk"):
        kall(FalskPort(), urot, eksempel="U2", nytt_kall="godkjent")


def test_nye_forsok_og_stopp_folger_reglene_fra_4_3(urot):
    kall(FalskPort(KIFeil("kvote")), urot)
    assert [(p.forsok, p.utfall) for p in ufullforte(urot)] == [(1, "kvote"), (2, "ok")]
    resultat = kall(FalskPort(KIFeil("ugyldig_nokkel")), urot, eksempel="U2")
    assert resultat.stopp == "ugyldig_nokkel"
    assert uposter(urot)[-1].posttype == "stopp"


@pytest.mark.parametrize(
    ("forste", "kw"),
    [
        (KIFeil("ugyldig_nokkel"), {}),
        (KIFeil("intern_feil"), {}),
        (None, {"startforbruk": 199.999}),
    ],
)
def test_stopp_kan_ikke_omgas_med_ny_okt(urot, forste, kw):
    kall(FalskPort(*([forste] if forste else [])), urot, eksempel="U1", **kw)
    assert uposter(urot)[-1].posttype == "stopp"
    antall = len(linjer_u(urot))
    port = FalskPort()
    with pytest.raises(kj.Evalueringsfeil, match="stoppet"):
        kall(port, urot, eksempel="U2")
    assert port.kall == [] and len(linjer_u(urot)) == antall
    # Med dokumentert, godkjent begrunnelse kan neste økt starte; budsjettgulvet gjelder.
    resultat = kall(FalskPort(), urot, eksempel="U2", nytt_kall="godkjent av Syvert")
    assert resultat.okt == "D2"


def test_request_id_er_ukjent_nar_porten_feiler(urot):
    kall(FalskPort(KIFeil("nettverksfeil")), urot)
    feilet = ufullforte(urot)[0]
    assert feilet.utfall == "nettverksfeil" and feilet.request_id == "ukjent"
    rader = ku.rapport(urot)
    assert (
        rader[0]["request_id"] == "ukjent" and rader[0]["kostnad_kilde"] == "anslag_verste_tilfelle"
    )


def test_budsjett_rekker_ikke_gir_stopp_uten_kall(urot):
    port = FalskPort()
    resultat = kall(port, urot, startforbruk=199.999)
    assert resultat.stopp == "budsjett" and port.kall == []
    assert uposter(urot)[-1].grunn == "budsjett"


def test_forsinket_konsoll_gir_ikke_tap_av_kostnader(urot):
    kall(FalskPort(svar(tokens="ukjent")), urot, startforbruk=20.0)
    kostnad_d1 = sum(fl.registrerte_kostnader(uposter(urot), "D1"))
    assert kostnad_d1 > 0
    # Konsollen viser fortsatt 20 kr (forsinket): grunnlaget for D2 tar med D1-kostnaden.
    kall(FalskPort(), urot, eksempel="U2", startforbruk=20.0)
    d2 = [p for p in uposter(urot) if p.posttype == "startforbruk"][-1]
    assert d2.budsjettgrunnlag_kr == pytest.approx(20.0 + kostnad_d1)


def test_oppdatert_konsoll_gir_ikke_dobbelttelling(urot):
    kall(FalskPort(), urot, startforbruk=20.0)
    kostnad_d1 = sum(fl.registrerte_kostnader(uposter(urot), "D1"))
    # Konsollen har tatt med D1 og mer: grunnlaget er konsolltallet, ikke summen.
    kall(FalskPort(), urot, eksempel="U2", startforbruk=21.0)
    d2 = [p for p in uposter(urot) if p.posttype == "startforbruk"][-1]
    assert d2.budsjettgrunnlag_kr == 21.0
    assert d2.budsjettgrunnlag_kr < 21.0 + kostnad_d1


def test_formell_evaluering_tar_med_utviklingskostnadene(urot):
    kall(FalskPort(svar(tokens="ukjent")), urot, startforbruk=30.0)
    gulv = 30.0 + sum(fl.registrerte_kostnader(uposter(urot), "D1"))
    asyncio.run(
        kj.kjor(FalskPort(), urot, startforbruk=10.0, planlagte=1, begrunnelse_kjoringer="tid")
    )
    start = [p for p in fl.Forsokslogg(urot / kj.LOGGFIL).les() if p.posttype == "startforbruk"]
    assert start[0].budsjettgrunnlag_kr == pytest.approx(gulv)


def test_utviklingskall_avvises_etter_formell_start(urot):
    asyncio.run(
        kj.kjor(FalskPort(), urot, startforbruk=10.0, planlagte=1, begrunnelse_kjoringer="tid")
    )
    port = FalskPort()
    with pytest.raises(kj.Evalueringsfeil, match="formelle evalueringen er startet"):
        kall(port, urot)
    assert port.kall == [] and not (urot / kj.UTVIKLINGSLOGG).exists()


def test_samme_las_som_formell_kjoring(urot):
    annen = os.open(urot / "eval", os.O_RDONLY)
    try:
        fcntl.flock(annen, fcntl.LOCK_EX | fcntl.LOCK_NB)
        port = FalskPort()
        with pytest.raises(kj.Evalueringsfeil, match="En annen evaluering kjører"):
            kall(port, urot)
        assert port.kall == [] and not (urot / kj.UTVIKLINGSLOGG).exists()
    finally:
        os.close(annen)


@pytest.mark.parametrize(
    ("endring", "forventet"),
    [
        (lambda r: [*r, r[1]], "dobbel startet-post"),
        (lambda r: [r[0].replace('"formell":false', '"formell":true'), *r[1:]], "formell: false"),
        (lambda r: [r[0].replace('"D1"', '"D2"'), *r[1:]], "utviklingsøkten"),
    ],
)
def test_usammenhengende_utviklingslogg_gir_hard_stopp(urot, endring, forventet):
    kall(FalskPort(), urot)
    rader = endring(linjer_u(urot))
    (urot / kj.UTVIKLINGSLOGG).write_text("\n".join(rader) + "\n", encoding="utf-8")
    with pytest.raises(fl.Loggfeil, match=forventet):
        kall(FalskPort(), urot, eksempel="U2")


def test_formell_post_i_utviklingslogg_eller_omvendt_avvises(urot):
    asyncio.run(
        kj.kjor(FalskPort(), urot, startforbruk=10.0, planlagte=1, begrunnelse_kjoringer="tid")
    )
    (urot / kj.UTVIKLINGSLOGG).write_bytes((urot / kj.LOGGFIL).read_bytes())
    with pytest.raises(fl.Loggfeil, match="formell: false"):
        uposter(urot)


# Rapport og kommandolinje ---------------------------------------------------------------


def test_rapport_maler_uten_kall_eller_skriving(urot):
    kall(FalskPort(), urot)
    for_ = (urot / kj.UTVIKLINGSLOGG).read_bytes()
    rader = ku.rapport(urot)
    assert (urot / kj.UTVIKLINGSLOGG).read_bytes() == for_
    ok = [r for r in rader if r["utfall"] == "ok"]
    assert len(ok) == 1
    data = json.loads(les_mockdata("analysesvar_med_utkast.json"))
    assert ok[0]["antall_krav"] == len(data["krav"])
    assert ok[0]["lengste_kravfelt"] == max(
        len(v) for k in data["krav"] for v in k.values() if isinstance(v, str)
    )
    assert ok[0]["anslag_kr"] >= ok[0]["kostnad_kr"]


def test_main_uten_ekte_kall_gjor_ingenting(capsys):
    assert ku.main(["--eksempel", "U1", "--startforbruk", "1"]) == 2
    assert "--ekte-kall" in capsys.readouterr().out


@pytest.mark.parametrize(
    ("svar_", "kw", "stopp"),
    [
        ([], {}, None),
        ([], {"startforbruk": 199.999}, "budsjett"),
        ([KIFeil("ugyldig_nokkel")], {}, "ugyldig_nokkel"),
        ([KIFeil("intern_feil")], {}, "intern_feil"),
    ],
)
def test_avslutningskode_er_1_ved_enhver_stopp(urot, svar_, kw, stopp):
    resultat = kall(FalskPort(*svar_), urot, **kw)
    assert resultat.stopp == stopp
    assert ku.avslutningskode(resultat) == (1 if stopp else 0)


def test_avslutningskode_ved_grensen_pa_atte_forsok():
    assert ku.avslutningskode(ku.Utviklingsresultat("D3", stopp="maks_forsok")) == 1
