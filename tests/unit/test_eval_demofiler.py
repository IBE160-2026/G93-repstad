"""Ekte lagrede svar fra den formelle evalueringen (Story 4.6, AD-16, FR-15).

Utvalgsregelen og skrivingen testes med konstruerte logger i en midlertidig prosjektrot.
Postene i de konstruerte loggene er kopier av E1-postene (lest fra den ekte loggen, som
aldri endres) med endrede kjøringer, forsøk, utfall eller tekster. Sporingstestene til slutt
gjelder de ekte filene i `data/lagrede-svar/` og leser bare. Ingen nøkkel, ingen klient og
ingen KI-kall.
"""

import ast
import fcntl
import json
import os
import shutil
import warnings
from pathlib import Path

import pytest
from evalmoduler import _last
from test_avhengigheter import importerte_moduler
from test_innlaster import _har_lagrede_svar, kontroller_t1_t6

from app.core.integritet import sha256_tekst
from app.demo.innlaster import LagretSvarMangler, vis_lagret
from app.demo.liste import DATA_MAPPE, FORVENTEDE_IDER

fl = _last("forsokslogg")
kj = _last("kjor_evaluering")
ld = _last("lag_demofiler")

PROSJEKTROT = Path(__file__).resolve().parents[2]
SKRIPT = PROSJEKTROT / "eval" / "lag_demofiler.py"
EKTE = fl.Forsokslogg(PROSJEKTROT / ld.LOGGFIL).les()
PLAN = fl.aktiv_plan(EKTE)
START = next(p for p in EKTE if isinstance(p, fl.Startforbrukpost))
STARTET = {p.testkombinasjon: p for p in EKTE if getattr(p, "fase", None) == "startet"}
FULLFORT = {p.testkombinasjon: p for p in EKTE if getattr(p, "fase", None) == "fullfort"}
REQUEST_ID = {
    "T1": "req_011Ci2AkgJRKCKxi8qVAw5iQ",
    "T2": "req_011Ci2AmFRUqaHnoMwST7nSr",
    "T3": "req_011Ci2AmcENjozkWaSkFARTj",
    "T4": "req_011Ci2An53v8U5TLENvEuvmi",
    "T5": "req_011Ci2AnaEbGJBG9FSY3t3To",
    "T6": "req_011Ci2Anv8vRdt3qafcZqeiF",
}


# --- Konstruerte logger ------------------------------------------------------------------


def plan(eid: str = "E1", kjoringer: int = 1, **endring):
    return PLAN.model_copy(
        update={"evaluering_id": eid, "planlagte_kjoringer": kjoringer, **endring}
    )


def start(eid: str = "E1"):
    return START.model_copy(update={"evaluering_id": eid})


def forsok(tk: str, kjoring: int = 1, nr: int = 1, utfall: str = "ok", eid: str = "E1", **endring):
    """`startet` og `fullfort` for ett forsøk, kopiert fra E1-posten for `tk`."""
    felles = {"evaluering_id": eid, "kjoring": kjoring, "forsok": nr}
    fullfort = {"utfall": utfall, "request_id": f"req_{eid}_{tk}_{kjoring}_{nr}", **felles}
    if utfall in fl.NYE_FORSOK:
        fullfort |= {"rasvar_tekst": "", "sha256_rasvar": "ukjent", "stop_reason": "ukjent"}
    fullfort |= endring
    return [
        STARTET[tk].model_copy(update=felles),
        FULLFORT[tk].model_copy(update=fullfort),
    ]


def alle_ok(eid: str = "E1", unntatt: tuple[str, ...] = ()) -> list:
    return [p for tk in FORVENTEDE_IDER if tk not in unntatt for p in forsok(tk, eid=eid)]


def skriv_logg(rot: Path, poster: list) -> None:
    tekst = "".join(p.model_dump_json() + "\n" for p in poster)
    (rot / ld.LOGGFIL).write_text(tekst, encoding="utf-8")


@pytest.fixture
def rot(tmp_path: Path) -> Path:
    """Midlertidig prosjektrot: testdata, tom `lagrede-svar/` med `.gitkeep`, ingen fasit."""
    shutil.copytree(PROSJEKTROT / "data" / "testdata", tmp_path / "data" / "testdata")
    (tmp_path / "data" / "lagrede-svar").mkdir()
    (tmp_path / "data" / "lagrede-svar" / ".gitkeep").write_bytes(b"")
    (tmp_path / "eval" / "logg").mkdir(parents=True)
    return tmp_path


def lagrede(rot: Path) -> dict[str, bytes]:
    mappe = rot / "data" / "lagrede-svar"
    return {f.name: f.read_bytes() for f in sorted(mappe.iterdir()) if f.name != ".gitkeep"}


def valgt_id(rot: Path, tk: str) -> str:
    return json.loads((rot / "data" / "lagrede-svar" / f"{tk}.json").read_bytes())["request_id"]


# --- Utvalgsregelen -----------------------------------------------------------------------


def test_e1_gir_forste_forsok_for_alle_seks():
    valgt_plan, valgt = ld.velg(EKTE)
    assert valgt_plan.evaluering_id == "E1"
    assert {tk: (p.kjoring, p.forsok, p.request_id) for tk, p in valgt.items()} == {
        tk: (1, 1, REQUEST_ID[tk]) for tk in FORVENTEDE_IDER
    }


def test_alle_ok_gir_seks_filer_og_ingen_mangler(rot: Path):
    skriv_logg(rot, [plan(), start(), *alle_ok()])
    skrevet, uendret = ld.lag(rot)
    assert skrevet == [f"{tk}.json" for tk in FORVENTEDE_IDER] and uendret == []
    assert sorted(lagrede(rot)) == sorted(f"{tk}.json" for tk in FORVENTEDE_IDER)
    assert (rot / "data" / "lagrede-svar" / ".gitkeep").exists()


def test_senere_bedre_svar_velges_ikke(rot: Path):
    """Et senere `ok`-svar, her et «perfekt» svar laget fra fasiten, velges aldri."""
    from test_eval_vurdering import konstruert_svar

    perfekt = konstruert_svar(PROSJEKTROT, "T1").rasvar_tekst
    senere = forsok("T1", kjoring=2, rasvar_tekst=perfekt, sha256_rasvar=sha256_tekst(perfekt))
    skriv_logg(rot, [plan(kjoringer=3), start(), *alle_ok(), *senere])
    ld.lag(rot)
    assert valgt_id(rot, "T1") == "req_E1_T1_1_1"


@pytest.mark.parametrize("for_ok", ["tidsavbrudd", "tjenestefeil"])
def test_teknisk_feil_for_ok_gir_forste_ok(rot: Path, for_ok: str):
    poster = [*forsok("T2", nr=1, utfall=for_ok), *forsok("T2", nr=2)]
    skriv_logg(rot, [plan(), start(), *alle_ok(unntatt=("T2",)), *poster])
    ld.lag(rot)
    assert valgt_id(rot, "T2") == "req_E1_T2_1_2"


def test_ufullstendig_svar_velges_ikke(rot: Path):
    ufullstendig = forsok("T3", utfall="ufullstendig_svar", stop_reason="max_tokens")
    skriv_logg(
        rot, [plan(kjoringer=3), start(), *alle_ok(unntatt=("T3",)), *ufullstendig,
              *forsok("T3", kjoring=2)]
    )  # fmt: skip
    ld.lag(rot)
    assert valgt_id(rot, "T3") == "req_E1_T3_2_1"


def test_bare_fullforte_poster_velges(rot: Path):
    """En `startet`-post velges aldri, selv om den (feilaktig) har `utfall: "ok"`."""
    startet = FULLFORT["T1"].model_copy(update={"fase": "startet", "request_id": "req_startet"})
    fullfort = forsok("T1")[1]
    skriv_logg(rot, [plan(), start(), startet, fullfort, *alle_ok(unntatt=("T1",))])
    ld.lag(rot)
    assert valgt_id(rot, "T1") == "req_E1_T1_1_1"


def test_eldre_evaluering_ignoreres(rot: Path):
    skriv_logg(rot, [plan(), start(), *alle_ok(), plan("E2"), start("E2"), *alle_ok("E2")])
    ld.lag(rot)
    assert {valgt_id(rot, tk) for tk in FORVENTEDE_IDER} == {
        f"req_E2_{tk}_1_1" for tk in FORVENTEDE_IDER
    }


def test_ok_i_eldre_evaluering_redder_ikke_en_mangel(rot: Path):
    tre_feil = [p for nr in (1, 2, 3) for p in forsok("T4", nr=nr, utfall="tidsavbrudd", eid="E2")]
    skriv_logg(
        rot, [plan(), start(), *alle_ok(), plan("E2"), start("E2"),
              *alle_ok("E2", unntatt=("T4",)), *tre_feil]
    )  # fmt: skip
    ld.lag(rot)
    assert not (rot / "data" / "lagrede-svar" / "T4.json").exists()
    assert json.loads((rot / "data" / "lagrede-svar" / "mangler.json").read_bytes()) == [
        {"testkombinasjon": "T4", "evaluering_id": "E2", "antall_forsok": 3}
    ]


def test_utviklingsloggen_leses_ikke(rot: Path):
    (rot / "eval" / "logg" / "utvikling.jsonl").write_text("ikke json\n", encoding="utf-8")
    skriv_logg(rot, [plan(), start(), *alle_ok()])
    assert len(ld.lag(rot)[0]) == 6


@pytest.mark.parametrize(
    "endring",
    [
        {"modell": "en-annen-modell"},
        {"promptversjon": "p1"},
        {"skjemaversjon": "v0"},
        {"innstillinger": {**PLAN.innstillinger, "max_tokens": 4000}},
    ],
    ids=["modell", "prompt", "skjema", "innstillinger"],
)
def test_kode_endret_etter_planen_stopper(rot: Path, endring: dict):
    skriv_logg(rot, [plan(**endring), start(), *alle_ok()])
    with pytest.raises(ld.Demofilfeil, match="endret etter E1"):
        ld.lag(rot)
    assert lagrede(rot) == {}


def test_innstillingene_er_de_samme_som_i_evalueringen():
    assert ld.kodeversjon()[3] == kj.INNSTILLINGER
    assert ld.kodeversjon() == (PLAN.modell, PLAN.promptversjon, PLAN.skjemaversjon,
                                PLAN.innstillinger)  # fmt: skip


def test_ingen_plan_stopper(rot: Path):
    skriv_logg(rot, [])
    with pytest.raises(ld.Demofilfeil, match="ingen plan"):
        ld.lag(rot)


# --- mangler.json --------------------------------------------------------------------------


def test_uten_ok_gir_mangelpost_og_ingen_demofil(rot: Path):
    tre_feil = [p for nr in (1, 2, 3) for p in forsok("T5", nr=nr, utfall="nettverksfeil")]
    skriv_logg(rot, [plan(), start(), *alle_ok(unntatt=("T5",)), *tre_feil])
    skrevet, _ = ld.lag(rot)
    assert "T5.json" not in skrevet and "mangler.json" in skrevet
    assert json.loads((rot / "data" / "lagrede-svar" / "mangler.json").read_bytes()) == [
        {"testkombinasjon": "T5", "evaluering_id": "E1", "antall_forsok": 3}
    ]
    datamappe = rot / "data"
    with pytest.raises(LagretSvarMangler):
        vis_lagret("T5", datamappe)
    with pytest.warns(UserWarning, match="T5"):
        kontroller_t1_t6(datamappe)


def test_stoppet_evaluering_gir_mangelpost(rot: Path):
    stopp = fl.Stopppost(
        evaluering_id="E1", formell=True, tidspunkt=START.tidspunkt, posttype="stopp",
        grunn="budsjett", gjenstaende_kr=0.0, ikke_gjennomfort=["T6/1"],
    )  # fmt: skip
    skriv_logg(rot, [plan(), start(), *alle_ok(unntatt=("T6",)), stopp])
    ld.lag(rot)
    assert json.loads((rot / "data" / "lagrede-svar" / "mangler.json").read_bytes()) == [
        {"testkombinasjon": "T6", "evaluering_id": "E1", "antall_forsok": 0}
    ]


def test_uferdig_evaluering_stopper(rot: Path):
    skriv_logg(rot, [plan(), start(), *alle_ok(unntatt=("T6",)), forsok("T6")[0]])
    with pytest.raises(ld.Demofilfeil, match="ikke ferdig"):
        ld.lag(rot)
    assert lagrede(rot) == {}


# --- Integritet: stopp, aldri neste svar ---------------------------------------------------


def test_feil_hash_for_rasvaret_stopper_uten_a_ta_neste_svar(rot: Path):
    feil = forsok("T1", sha256_rasvar="0" * 64)
    skriv_logg(
        rot, [plan(kjoringer=3), start(), *feil, *alle_ok(unntatt=("T1",)),
              *forsok("T1", kjoring=2)]
    )  # fmt: skip
    with pytest.raises(ld.Demofilfeil, match="råsvaret i T1/1/1"):
        ld.lag(rot)
    assert lagrede(rot) == {}


@pytest.mark.parametrize("fil", ["CV1.txt", "A1.txt"])
def test_endret_testdata_stopper(rot: Path, fil: str):
    skriv_logg(rot, [plan(), start(), *alle_ok()])
    sti = rot / "data" / "testdata" / fil
    sti.write_bytes(sti.read_bytes() + b"x\n")
    with pytest.raises(ld.Demofilfeil, match="endret etter evalueringen"):
        ld.lag(rot)
    assert lagrede(rot) == {}


def test_svar_som_pipelinen_avviser_stopper_for_skriving(rot: Path):
    """Riktig hash, men et råsvar appen ikke godtar: ingen fil skrives, heller ikke T1–T5."""
    tekst = "ikke json"
    skriv_logg(
        rot, [plan(), start(), *alle_ok(unntatt=("T6",)),
              *forsok("T6", rasvar_tekst=tekst, sha256_rasvar=sha256_tekst(tekst))]
    )  # fmt: skip
    with pytest.raises(ld.Demofilfeil, match="T6 består ikke appens kontroll"):
        ld.lag(rot)
    assert lagrede(rot) == {}


# --- Eksisterende filer, idempotens og atomisk skriving -----------------------------------


@pytest.mark.parametrize(
    ("navn", "innhold"),
    [("T4.json", b"{}\n"), ("mangler.json", b"[]\n"), ("T9.json", b"")],
    ids=["annet-innhold", "mangler-som-ikke-skal-finnes", "ukjent-fil"],
)
def test_konflikt_med_eksisterende_fil_skriver_ingenting(rot: Path, navn: str, innhold: bytes):
    skriv_logg(rot, [plan(), start(), *alle_ok()])
    (rot / "data" / "lagrede-svar" / navn).write_bytes(innhold)
    with pytest.raises(ld.Demofilfeil, match=navn):
        ld.lag(rot)
    assert lagrede(rot) == {navn: innhold}


def test_lenke_i_mappen_er_konflikt(rot: Path):
    skriv_logg(rot, [plan(), start(), *alle_ok()])
    ld.lag(rot)
    t1 = rot / "data" / "lagrede-svar" / "T1.json"
    kopi = rot / "T1-kopi.json"
    shutil.copyfile(t1, kopi)
    t1.unlink()
    t1.symlink_to(kopi)
    with pytest.raises(ld.Demofilfeil, match="ikke en vanlig fil"):
        ld.lag(rot)


def test_idempotent(rot: Path):
    skriv_logg(rot, [plan(), start(), *alle_ok()])
    ld.lag(rot)
    for_ = lagrede(rot)
    skrevet, uendret = ld.lag(rot)
    assert skrevet == [] and len(uendret) == 6
    assert lagrede(rot) == for_


def test_avbrudd_midt_i_skrivingen_er_ikke_transaksjon_men_kan_fullfores(
    rot: Path, monkeypatch: pytest.MonkeyPatch
):
    """Hver fil skrives atomisk, men ikke alle seks samlet: et avbrudd etter to filer etterlater
    to filer og ingen midlertidige filer. En ny kjøring fullfører med samme innhold."""
    skriv_logg(rot, [plan(), start(), *alle_ok()])
    ekte_replace = os.replace
    kall = []

    def replace(kilde, mal):
        kall.append(mal)
        if len(kall) == 3:
            raise OSError("simulert avbrudd")
        ekte_replace(kilde, mal)

    monkeypatch.setattr(ld.os, "replace", replace)
    with pytest.raises(OSError):
        ld.lag(rot)
    monkeypatch.setattr(ld.os, "replace", ekte_replace)
    alle = sorted(f.name for f in (rot / "data" / "lagrede-svar").iterdir())
    assert alle == [".gitkeep", "T1.json", "T2.json"]
    skrevet, uendret = ld.lag(rot)
    assert uendret == ["T1.json", "T2.json"] and len(skrevet) == 4


def test_samtidig_evaluering_stopper(rot: Path):
    skriv_logg(rot, [plan(), start(), *alle_ok()])
    mappe = os.open(rot / "eval", os.O_RDONLY)
    try:
        fcntl.flock(mappe, fcntl.LOCK_EX | fcntl.LOCK_NB)
        with pytest.raises(ld.Demofilfeil, match="evaluering kjører"):
            ld.lag(rot)
    finally:
        os.close(mappe)
    assert lagrede(rot) == {}


def test_main_gir_tydelig_feil(rot: Path, monkeypatch: pytest.MonkeyPatch, capsys):
    skriv_logg(rot, [])
    monkeypatch.setattr(ld, "ROT", rot)
    assert ld.main() == 2
    assert capsys.readouterr().out.startswith("Avbrutt:")


# --- Uavhengig av fasit, vurderinger og resultater ----------------------------------------


def test_utvalget_er_uavhengig_av_fasit_vurderinger_og_resultater(rot: Path, tmp_path_factory):
    """Samme logg gir byte for byte samme filer med og uten (ødelagt) fasit, vurderinger,
    resultattabeller og fasitlås i prosjektroten."""
    skriv_logg(rot, [plan(), start(), *alle_ok()])
    uten = ld.planlegg(rot)
    (rot / "data" / "fasit").mkdir()
    (rot / "data" / "fasit" / "T1.json").write_text("ødelagt", encoding="utf-8")
    (rot / "eval" / "vurderinger" / "E1").mkdir(parents=True)
    (rot / "eval" / "vurderinger" / "E1" / "T1-k1.json").write_text("{", encoding="utf-8")
    (rot / "eval" / "resultattabell-E1.md").write_text("alt bestått", encoding="utf-8")
    (rot / "eval" / "fasit-laas.json").write_text("{", encoding="utf-8")
    assert ld.planlegg(rot) == uten


def _strenger_utenom_docstrings(kilde: str) -> list[str]:
    tre = ast.parse(kilde)
    docstrings = {
        id(node.body[0].value)
        for node in ast.walk(tre)
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.ClassDef))
        and node.body
        and isinstance(node.body[0], ast.Expr)
        and isinstance(node.body[0].value, ast.Constant)
    }
    return [
        n.value
        for n in ast.walk(tre)
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in docstrings
    ]


def test_skriptet_refererer_ikke_til_fasit_vurderinger_eller_resultater():
    for tekst in _strenger_utenom_docstrings(SKRIPT.read_text(encoding="utf-8")):
        for forbudt in ("fasit", "vurdering", "resultattabell", "utvikling", "laas"):
            assert forbudt not in tekst.lower(), (forbudt, tekst)


def test_skriptet_importerer_ikke_porten_adapteren_eller_sdk():
    moduler = importerte_moduler(SKRIPT.read_text(encoding="utf-8"), "eval")
    fra_ki = {m for m in moduler if m == "app.ki" or m.startswith("app.ki.")}
    assert fra_ki <= {"app.ki", "app.ki.prompts"}, fra_ki
    for forbudt in ("anthropic", "httpx", "socket", "app.api", "kjor_evaluering", "laaskontroll"):
        assert not any(m == forbudt or m.startswith(forbudt + ".") for m in moduler), forbudt


# --- De ekte demofilene (bare lesing) -------------------------------------------------------


def test_ekte_demofiler_finnes_for_alle_seks_og_ingen_mangler():
    """Den obligatoriske T1–T6-testen i `test_innlaster.py` hoppes ikke lenger over."""
    assert _har_lagrede_svar(DATA_MAPPE)
    mappe = DATA_MAPPE / "lagrede-svar"
    assert sorted(f.name for f in mappe.iterdir()) == sorted(
        [".gitkeep", *(f"{tk}.json" for tk in FORVENTEDE_IDER)]
    )


def test_ekte_demofiler_er_identiske_med_det_loggen_gir():
    """Sporing: filene lages på nytt fra den ekte loggen og testdataene og sammenlignes byte
    for byte. Ingenting skrives i prosjektet."""
    assert ld.planlegg(PROSJEKTROT) == lagrede(PROSJEKTROT)


@pytest.mark.parametrize("tk", FORVENTEDE_IDER)
def test_ekte_demofil_sporer_til_loggposten(tk: str):
    fil = json.loads((DATA_MAPPE / "lagrede-svar" / f"{tk}.json").read_bytes())
    post = FULLFORT[tk]
    assert post.utfall == "ok" and post.fase == "fullfort"
    assert (fil["evaluering_id"], fil["kjoring"], fil["forsok"]) == ("E1", 1, 1)
    assert fil["request_id"] == post.request_id == REQUEST_ID[tk]
    assert fil["tidspunkt"] == post.tidspunkt
    # Dekodet råsvar er samme streng som i loggen; escaping i fila endrer ikke teksten.
    assert fil["rasvar_tekst"] == post.rasvar_tekst
    assert sha256_tekst(fil["rasvar_tekst"]) == fil["sha256_rasvar"] == post.sha256_rasvar
    assert (fil["sha256_cv"], fil["sha256_annonse"]) == (post.sha256_cv, post.sha256_annonse)
    assert (fil["modell"], fil["sdk_versjon"], fil["promptversjon"], fil["skjemaversjon"]) == (
        PLAN.modell, PLAN.sdk_versjon, PLAN.promptversjon, PLAN.skjemaversjon,
    )  # fmt: skip
    assert fil["innstillinger"] == PLAN.innstillinger == kj.INNSTILLINGER


@pytest.mark.parametrize("tk", FORVENTEDE_IDER)
def test_ekte_demofil_gar_gjennom_pipelinen(tk: str):
    resultat = vis_lagret(tk)
    assert resultat.metadata.kilde == "lagret"
    assert (resultat.metadata.testkombinasjon, resultat.metadata.kjoring) == (tk, 1)
    assert (resultat.metadata.modell, resultat.metadata.promptversjon) == (PLAN.modell, "p2")
    assert resultat.metadata.dato == "2026-12-14"
    assert resultat.krav and resultat.soknadsutkast


def test_ekte_t1_t6_kontrollen_uten_advarsler():
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        kontroller_t1_t6(DATA_MAPPE)
