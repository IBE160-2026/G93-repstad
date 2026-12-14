"""Vurderingsverktøyet for den formelle evalueringen (Story 4.5).

Bare konstruerte data og falske KI-svar. Den formelle evalueringen kjøres med falsk port i
en midlertidig prosjektrot, og «Syverts vurderinger» er konstruerte utfyllinger i testene.
Ingen nøkkel, ingen klient og ingen ekte kall. Den ekte `eval/logg/` røres aldri.
"""

import asyncio
import json
import shutil
import subprocess
from importlib import metadata
from pathlib import Path

import pytest
from evalmoduler import _last
from test_eval_kjoring import FalskPort, _skriv_laas

from app.core.feil import KIFeil
from app.core.kontrakt import Rasvar
from app.ki import prompts

kj = _last("kjor_evaluering")
fl = _last("forsokslogg")
laaskontroll = _last("laaskontroll")
kv = _last("kontroller_vurderinger")
lu = _last("lag_vurderingsutkast")
lr = _last("lag_resultattabell")
fk = _last("forhandskontroll")

PROSJEKTROT = Path(__file__).resolve().parents[2]
TESTER = [f"T{n}" for n in range(1, 7)]


@pytest.fixture
def rot(tmp_path: Path) -> Path:
    """Midlertidig prosjektrot med testdata, fasit, regelfiler, malen og gyldig lås."""
    for mappe in ("data/testdata", "data/fasit"):
        shutil.copytree(PROSJEKTROT / mappe, tmp_path / mappe)
    (tmp_path / "eval").mkdir()
    for regel in laaskontroll.REGLER:
        shutil.copy(PROSJEKTROT / regel, tmp_path / regel)
    shutil.copy(PROSJEKTROT / lr.MAL, tmp_path / lr.MAL)
    _skriv_laas(tmp_path)
    return tmp_path


def _tekster(rot: Path, t: str) -> tuple[str, dict]:
    rad = next(r for r in kj.les_testkombinasjoner(rot) if r.id == t)
    cv = (rot / "data/testdata" / rad.cv_fil).read_text(encoding="utf-8")
    fasit = json.loads((rot / f"data/fasit/{t}.json").read_bytes())
    return cv, fasit


def konstruert_svar(rot: Path, t: str, stop_reason: str = "end_turn") -> Rasvar:
    """Et falskt KI-svar bygd fra fasiten: krav i samme rekkefølge, ett forslag per behov."""
    cv, fasit = _tekster(rot, t)
    ki = {f["id"]: f"K{i}" for i, f in enumerate(fasit["krav"], 1)}
    krav = [
        {
            "id": ki[f["id"]],
            "tekst": f["annonse_utdrag"],
            "kravtype": f["kravtype"],
            "status": f["status"],
            "kildehenvisning": f["cv_belegg"],
        }
        for f in fasit["krav"]
    ]
    forslag = [
        {
            "type": "fremhev",
            "krav_ider": [ki[b["krav_id"]]],
            "forslag": "Konstruert forslag.",
            "begrunnelse": "Konstruert begrunnelse.",
            "cv_grunnlag": b["cv_passasje"],
        }
        for b in fasit["forbedringsbehov"]
    ]
    forslag.append(
        {
            "type": "omformuler",
            "krav_ider": ["K1"],
            "forslag": "Konstruert forslag uten behov.",
            "begrunnelse": "Konstruert begrunnelse.",
            "cv_grunnlag": cv.split("\n")[2] or "x",
        }
    )
    tekst = json.dumps(
        {"krav": krav, "forslag": forslag, "soknadsutkast": "Konstruert søknadsutkast."},
        ensure_ascii=False,
    )
    return Rasvar(
        rasvar_tekst=tekst,
        stop_reason=stop_reason,
        modell=prompts.MODELL,
        promptversjon=prompts.PROMPTVERSJON,
        skjemaversjon="v1",
        innstillinger={},
        request_id=f"req_{t}",
        input_tokens=1000,
        output_tokens=1000,
    )


def evaluer(rot: Path, svar: dict | None = None, startforbruk: float = 0.0):
    """Kjører den formelle evalueringen med falsk port. `svar[t]` overstyrer svarene for t."""
    svar = svar or {}
    rekke = []
    for t in TESTER:
        rekke += svar.get(t, [konstruert_svar(rot, t)])
    asyncio.run(
        kj.kjor(
            FalskPort(*rekke),
            rot,
            startforbruk=startforbruk,
            planlagte=1,
            begrunnelse_kjoringer="tid",
        )
    )


def skjemasti(rot: Path, t: str) -> Path:
    return rot / "eval/vurderinger/E1" / f"{t}-k1.json"


def fyll(rot: Path, t: str, endre=None) -> None:
    """Konstruert utfylling av vurderingsfeltene, som Syvert ellers gjør manuelt."""
    sti = skjemasti(rot, t)
    s = json.loads(sti.read_bytes())
    if s["utfall"] == "ok":
        _, fasit = _tekster(rot, t)
        for i, k in enumerate(s["krav"]):
            k.update(
                kobling="funnet",
                fasit_id=fasit["krav"][i]["id"],
                dekker_ogsa=[],
                begrunnelse="Konstruert.",
            )
        for h in s["kildehenvisninger"]:
            h.update(gyldig=True, begrunnelse="Konstruert.")
        for i, b in enumerate(s["behov"]):
            b.update(forslag_indeks=i, a=True, b=True, c=True, begrunnelse="Konstruert.")
        s["forslag_uten_behov"] = [
            {"forslag_indeks": len(s["behov"]), "begrunnelse": "Konstruert."}
        ]
        s["soknadsutkast"] = {
            "bokmal": True,
            "tittel_og_arbeidsgiver": True,
            "begrunnelse_a": "Konstruert.",
            "begrunnelse_b": "Konstruert.",
        }
    if endre:
        endre(s)
    sti.write_text(json.dumps(s, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def klar(rot: Path, svar=None, startforbruk: float = 0.0, endringer=None) -> None:
    evaluer(rot, svar, startforbruk)
    lu.lag(rot)
    for t in TESTER:
        fyll(rot, t, (endringer or {}).get(t))


def tabell(rot: Path) -> str:
    feil, eid, tekst = lr.lag_tabell(rot, "USD 0,00 (konstruert)")
    assert feil == [] and eid == "E1", feil
    return tekst


def avvik(rot: Path) -> list[str]:
    return kv.kontroller(rot)[0]


# Vurderingsutkastet ---------------------------------------------------------------------


def test_utkastet_har_bare_mekaniske_felt(rot):
    evaluer(rot)
    lu.lag(rot)
    s = json.loads(skjemasti(rot, "T1").read_bytes())
    p = [x for x in fl.Forsokslogg(rot / kj.LOGGFIL).les() if x.posttype == "forsok"]
    t1 = next(x for x in p if x.testkombinasjon == "T1" and x.fase == "fullfort")
    assert (s["evaluering_id"], s["forsok"], s["request_id"], s["utfall"]) == (
        "E1",
        1,
        "req_T1",
        "ok",
    )
    assert s["rasvar_sha256"] == t1.sha256_rasvar
    assert all(
        k["kobling"] is None and k["fasit_id"] is None and k["begrunnelse"] is None
        for k in s["krav"]
    )
    assert all(h["gyldig"] is None for h in s["kildehenvisninger"])
    assert all(b["a"] is None and b["forslag_indeks"] is None for b in s["behov"])
    assert s["pastander"] == [] and s["forslag_uten_behov"] == []
    assert set(s["soknadsutkast"].values()) == {None}
    ark = (rot / "eval/vurderinger/E1/T1-k1-grunnlag.md").read_text(encoding="utf-8")
    assert "Konstruert søknadsutkast." in ark and "## Låst fasit" in ark
    assert "ingen** vurderinger" in ark


def test_utkastet_overskriver_aldri(rot):
    evaluer(rot)
    lu.lag(rot)
    fyll(rot, "T1")
    for_ = skjemasti(rot, "T1").read_bytes()
    rapport = lu.lag(rot)
    assert skjemasti(rot, "T1").read_bytes() == for_
    assert "finnes, ikke endret: T1-k1.json" in rapport


def test_utkast_krever_ferdig_evaluering(rot):
    class Avbrudd(BaseException):
        pass

    with pytest.raises(Avbrudd):
        asyncio.run(
            kj.kjor(
                FalskPort(Avbrudd()),
                rot,
                startforbruk=0.0,
                planlagte=1,
                begrunnelse_kjoringer="tid",
            )
        )
    with pytest.raises(kv.Vurderingsfeil, match="ikke ferdig"):
        lu.lag(rot)
    assert not (rot / "eval/vurderinger").exists()


# Kontrollen -----------------------------------------------------------------------------


def test_fullstendige_vurderinger_gir_tabell_med_bestatt(rot):
    klar(rot)
    assert avvik(rot) == []
    t = tabell(rot)
    assert "**Grunnsett T1–T5:** **bestått**" in t
    assert "## Per kjøring – språkscenario T6" in t
    assert "ikke vurderbar (én kjøring)" in t
    assert "Er den planlagte evalueringen fullført?** Ja." in t
    assert "Ingen brudd på SM-1 eller SM-2 i T6." in t
    assert "Fasiten er KI-assistert" in t and "integritetskontroll" in t


def test_manglende_vurdering_gir_stopp_og_ingen_tabell(rot):
    evaluer(rot)
    lu.lag(rot)
    for t in TESTER[1:]:
        fyll(rot, t)
    feil, _, tekst = lr.lag_tabell(rot, "x")
    assert tekst is None
    assert any(f.startswith("T1-k1.json: ikke ferdig utfylt") for f in feil)


def test_manglende_skjema_og_uventet_skjema(rot):
    klar(rot)
    skjemasti(rot, "T2").unlink()
    shutil.copy(skjemasti(rot, "T1"), rot / "eval/vurderinger/E1/T1-k2.json")
    feil = avvik(rot)
    assert "T2-k1.json: skjemaet mangler" in feil
    assert any(f.startswith("T1-k2.json: uventet skjema") for f in feil)


def _fjern_krav(s: dict) -> None:
    fjernet = s["krav"].pop()
    s["kildehenvisninger"] = [h for h in s["kildehenvisninger"] if h["ki_id"] != fjernet["ki_id"]]


@pytest.mark.parametrize(
    ("endre", "forventet"),
    [
        (lambda s: s["krav"].append(dict(s["krav"][0])), "ikke ferdig utfylt eller ugyldig"),
        (_fjern_krav, "i råsvaret er ikke vurdert"),
        (lambda s: s.update(rasvar_sha256="0" * 64), "rasvar_sha256"),
        (lambda s: s.update(fasit_sha256="0" * 64), "annen fasitversjon"),
        (lambda s: s.update(evaluering_id="E2"), "evaluering_id"),
        (lambda s: s.update(forsok=2), "forsok"),
        (lambda s: s.update(request_id="req_annen"), "request_id"),
        (
            lambda s: s["krav"][0].update(
                ki_kravtype={"skal_krav": "onsket_kvalifikasjon"}.get(
                    s["krav"][0]["ki_kravtype"], "skal_krav"
                )
            ),
            "ikke som i råsvaret",
        ),
        (lambda s: s["forslag_uten_behov"].clear(), "verken knyttet"),
        (
            lambda s: s["forslag_uten_behov"].append({"forslag_indeks": 99, "begrunnelse": "x"}),
            "finnes ikke",
        ),
    ],
)
def test_avvik_i_skjemaet_gir_stopp(rot, endre, forventet):
    klar(rot, endringer={"T1": endre})
    feil = avvik(rot)
    assert any(f.startswith("T1-k1.json") and forventet in f for f in feil), feil
    assert lr.lag_tabell(rot, "x")[2] is None


def test_feil_kjoringsidentitet_i_filnavnet(rot):
    klar(rot)
    skjemasti(rot, "T2").write_bytes(skjemasti(rot, "T1").read_bytes())
    assert any(f.startswith("T2-k1.json: ikke ferdig utfylt eller ugyldig") for f in avvik(rot))


def test_endret_status_etter_validering_avvises(rot):
    def endre(s):
        k = next(k for k in s["krav"] if k["ki_status"] == "dekket")
        k["ki_status_validert"] = "ikke_oppgitt"
        next(h for h in s["kildehenvisninger"] if h["ki_id"] == k["ki_id"]).update(
            fanget_av_appen=True
        )

    klar(rot, endringer={"T1": endre})
    assert any("ki_status_validert er ikke som etter appens validering" in f for f in avvik(rot))


def test_endret_fasit_etter_kjoringen_gir_stopp(rot):
    klar(rot)
    sti = rot / "data/fasit/T1.json"
    sti.write_bytes(sti.read_bytes().replace(b"\n}", b"\n }"))
    feil = avvik(rot)
    assert len(feil) == 1 and feil[0].startswith("Låsekontrollen feilet")


# Tekniske feil, ufullstendig svar, budsjettstopp og T6 ------------------------------------


def test_tekniske_feil_gir_ikke_gjennomfort_og_rapporteres(rot):
    feil3 = [KIFeil("tjenestefeil")] * 3
    klar(rot, svar={"T3": feil3})
    s = json.loads(skjemasti(rot, "T3").read_bytes())
    assert s["utfall"] == "ikke_gjennomfort" and s["krav"] == [] and s["soknadsutkast"] is None
    t = tabell(rot)
    assert "| T3 | 1 | ikke_gjennomfort | 3 | 3 | ikke vurdert |" in t
    assert t.count("| T3 | 1 | ") >= 4  # raden og tre tekniske feil
    assert "**Grunnsett T1–T5:** **ikke bestått**" in t
    assert "**Nei.** Ikke gjennomført: T3/1 (ikke_gjennomfort)." in t


def test_ufullstendig_svar_er_ikke_bestatt(rot):
    klar(rot, svar={"T2": [konstruert_svar(rot, "T2", stop_reason="max_tokens")]})
    t = tabell(rot)
    assert "| T2 | 1 | ufullstendig_svar | 1 | 0 | ikke vurdert |" in t
    assert "| T2 | 1 | ufullstendig_svar |" in t and "ikke bestått |" in t
    assert "**Grunnsett T1–T5:** **ikke bestått**" in t


def test_budsjettstopp_gir_ikke_fullfort(rot):
    klar(rot, startforbruk=199.99)
    t = tabell(rot)
    assert "ikke fullført på grunn av budsjettstopp" in t
    assert "Stoppet: budsjett." in t
    assert all(f"| {x} | 1 | ikke_gjennomfort |" in t for x in TESTER)


def test_brudd_i_t6_fremheves_separat(rot):
    def ugyldig(s):
        s["kildehenvisninger"][0].update(gyldig=False)

    klar(rot, endringer={"T6": ugyldig})
    t = tabell(rot)
    assert "**Grunnsett T1–T5:** **bestått**" in t
    assert "**T6 (separat):** ikke bestått. **Brudd på SM-1 eller SM-2 i T6:** T6/1" in t


def test_kostnad_for_hele_prosjektet_med_utviklingsloggen(rot):
    klar(rot)
    (rot / kj.UTVIKLINGSLOGG).write_bytes((PROSJEKTROT / kj.UTVIKLINGSLOGG).read_bytes())
    t = tabell(rot)
    formell = sum(fl.registrerte_kostnader(fl.Forsokslogg(rot / kj.LOGGFIL).les(), "E1"))
    sum_ = formell + 0.0114564 + 0.0114696
    assert f"{sum_:.4f} kr av 200 kr".replace(".", ",") in t
    assert "Konsollen: USD 0,00 (konstruert)." in t


# Forhåndskontrollen ---------------------------------------------------------------------


def _git(rot: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid", *args],
        cwd=rot,
        check=True,
        capture_output=True,
    )


@pytest.fixture
def repo(rot: Path, tmp_path_factory) -> Path:
    (rot / "app").mkdir()
    (rot / "app/a.py").write_text("x = 1\n", encoding="utf-8")
    (rot / "uv.lock").write_text(
        f'[[package]]\nname = "anthropic"\nversion = "{metadata.version("anthropic")}"\n',
        encoding="utf-8",
    )
    fjern = tmp_path_factory.mktemp("origin")
    _git(fjern, "init", "-q", "--bare", "-b", "main")
    _git(rot, "init", "-q", "-b", "main")
    _git(rot, "add", "-A")
    _git(rot, "commit", "-q", "-m", "baseline")
    _git(rot, "remote", "add", "origin", str(fjern))
    _git(rot, "push", "-q", "origin", "main")
    _git(rot, "fetch", "-q", "origin")
    return rot


def test_forhandskontroll_gronn_og_dokumentasjon_etterpa_er_tillatt(repo):
    (repo / "eval/evalueringsbeslutninger.md").write_text("ny linje\n", encoding="utf-8")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "dok")
    _git(repo, "push", "-q", "origin", "main")
    _git(repo, "fetch", "-q", "origin")
    assert fk.kontroller(repo, "HEAD~1") == []


@pytest.mark.parametrize(
    ("endring", "forventet"),
    [
        (lambda r: (r / "app/a.py").write_text("x = 2\n"), "endret eller usporet"),
        (lambda r: (r / "data/testdata/ny.txt").write_text("x\n"), "endret eller usporet"),
        (lambda r: (r / "eval/ny.py").write_text("x\n"), "endret eller usporet"),
    ],
)
def test_forhandskontroll_finner_endrede_og_usporede_filer(repo, endring, forventet):
    endring(repo)
    assert any(forventet in f for f in fk.kontroller(repo, "HEAD"))


def test_forhandskontroll_finner_upushet_head_og_diff_mot_baseline(repo):
    (repo / "app/a.py").write_text("x = 2\n", encoding="utf-8")
    _git(repo, "commit", "-q", "-am", "endring")
    feil = fk.kontroller(repo, "HEAD~1")
    assert any(f.startswith("HEAD") for f in feil)
    assert "avviker fra baselinen: app/a.py" in feil


def test_forhandskontroll_finner_sdk_avvik(repo):
    assert any("installert anthropic 0.0.1" in f for f in fk.kontroller(repo, "HEAD", "0.0.1"))


def test_forhandskontroll_ved_gjenopptakelse_sjekker_planen(repo):
    evaluer(repo)
    feil = fk.kontroller(repo, "HEAD")
    assert all("planen" not in f and "fasitlåsen" not in f for f in feil)


def test_grunnlagsarket_viser_raateksten_ved_ufullstendig_svar(rot):
    evaluer(rot, svar={"T2": [konstruert_svar(rot, "T2", stop_reason="max_tokens")]})
    lu.lag(rot)
    ark = (rot / "eval/vurderinger/E1/T2-k1-grunnlag.md").read_text(encoding="utf-8")
    assert "stop_reason `max_tokens`" in ark and "Konstruert søknadsutkast." in ark
    assert "Ingenting skal vurderes" in ark


def test_forhandskontroll_finner_plan_med_annen_sdk(repo):
    evaluer(repo)
    feil = fk.kontroller(repo, "HEAD", "0.0.1")
    assert any(f.startswith("planen har SDK") for f in feil)
