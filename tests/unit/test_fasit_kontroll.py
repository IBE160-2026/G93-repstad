"""Tester av kontrollene i `test_fasit.py` og `test_fasitlaas.py` (Story 4.2).

Den ekte fasiten finnes ikke før Syvert har skrevet den. Disse testene kjører kontrollene
mot **konstruerte** filer i `tmp_path` (fra `tests/mockdata/eval/`), slik at logikken er
testet uansett. Ingen fil i `data/` leses eller endres, og innholdet er ikke fasit for T1–T6.
"""

import copy
import hashlib
import json
import re
import shutil

import pytest
import test_fasit as tf
import test_fasitlaas as tl
from evalmoduler import EKSEMPLER, ra_fasit

CV = EKSEMPLER / "konstruert-cv.txt"
ANNONSE = EKSEMPLER / "konstruert-annonse.txt"


@pytest.fixture
def fasitmappe(tmp_path, monkeypatch):
    """En tom `data/fasit/` med `.gitkeep`, og de konstruerte tekstene for alle T."""
    mappe = tmp_path / "fasit"
    mappe.mkdir()
    (mappe / ".gitkeep").write_bytes(b"")
    monkeypatch.setattr(tf, "FASIT", mappe)
    monkeypatch.setattr(tf, "tekstfiler", lambda: {t: (CV, ANNONSE) for t in tf.TESTKOMBINASJONER})
    return mappe


def skriv(mappe, testkombinasjon: str, endre=None) -> None:
    ra = ra_fasit()
    ra["testkombinasjon"] = testkombinasjon
    if endre:
        endre(ra)
    tekst = json.dumps(ra, ensure_ascii=False, indent=2) + "\n"
    (mappe / f"{testkombinasjon}.json").write_bytes(tekst.encode("utf-8"))


def uten_hopp(test, *argumenter) -> None:
    """Kjører en kontroll og feiler hvis den hopper over. Et `pytest.skip` inne i en kontroll
    som kalles direkte, ville ellers gjort denne testen til «skipped» i stedet for feil."""
    try:
        test(*argumenter)
    except pytest.skip.Exception as hopp:
        pytest.fail(f"{test.__name__} hoppet over selv om fasiten finnes: {hopp}")


def full_fasit(mappe) -> None:
    """Seks gyldige filer. T2 har et krav med `mangler`, slik akseptansekriteriet krever."""
    for t in tf.TESTKOMBINASJONER:
        endre = (lambda r: r["krav"][3].update(status="mangler")) if t == "T2" else None
        skriv(mappe, t, endre)


# --- test_fasit.py ---------------------------------------------------------------------


def test_uten_fasit_hoppes_alt_over(fasitmappe):
    with pytest.raises(pytest.skip.Exception, match="ikke laget ennå"):
        tf.test_alle_seks_fasitfilene_finnes_naar_fasiten_er_paabegynt()
    with pytest.raises(pytest.skip.Exception):
        tf.test_fasiten_er_gyldig_og_ordrett("T1")
    with pytest.raises(pytest.skip.Exception):
        tf.test_fasiten_samlet_har_mangler_ikke_oppgitt_og_forbedringsbehov()
    tf.test_fasitmappen_har_bare_tillatte_filer()


def test_lokale_editorfiler_regnes_ikke_som_fasit(fasitmappe):
    (fasitmappe / ".DS_Store").write_bytes(b"x")
    (fasitmappe / "T1.json.swp").write_bytes(b"x")
    assert tf.fasitfiler() == []


def test_full_gyldig_fasit_bestaar(fasitmappe):
    full_fasit(fasitmappe)
    uten_hopp(tf.test_fasitmappen_har_bare_tillatte_filer)
    uten_hopp(tf.test_alle_seks_fasitfilene_finnes_naar_fasiten_er_paabegynt)
    for t in tf.TESTKOMBINASJONER:
        uten_hopp(tf.test_fasiten_er_gyldig_og_ordrett, t)
    uten_hopp(tf.test_fasiten_samlet_har_mangler_ikke_oppgitt_og_forbedringsbehov)


def test_delvis_fasit_krever_alle_seks(fasitmappe):
    skriv(fasitmappe, "T1")
    skriv(fasitmappe, "T3")
    with pytest.raises(AssertionError, match=r"T2\.json.*T4\.json.*T5\.json.*T6\.json"):
        tf.test_alle_seks_fasitfilene_finnes_naar_fasiten_er_paabegynt()
    with pytest.raises(pytest.fail.Exception, match="T2: T2.json mangler"):
        tf.test_fasiten_er_gyldig_og_ordrett("T2")
    tf.test_fasiten_er_gyldig_og_ordrett("T1")


@pytest.mark.parametrize("navn", ["notat.txt", "T7.json", "T1.json.bak", "utkast/T1.json"])
def test_fremmed_fil_i_fasitmappen_feiler(fasitmappe, navn):
    sti = fasitmappe / navn
    sti.parent.mkdir(exist_ok=True)
    sti.write_bytes(b"{}")
    with pytest.raises(AssertionError, match="hører hjemme"):
        tf.test_fasitmappen_har_bare_tillatte_filer()


@pytest.mark.parametrize(
    ("endre", "forventet"),
    [
        (lambda r: r["krav"][1].update(cv_belegg="Planla middager"), "T1: F2: cv_belegg"),
        (lambda r: r["krav"][0].update(annonse_utdrag="Fagbrev i bakerfaget"), "T1: F1: annonse"),
        (lambda r: r["krav"][0].update(vekt=1), "T1: krav.0.vekt"),
        (lambda r: r["krav"][0].update(status="delvis"), "T1: krav.0.status"),
        (lambda r: r.update(testkombinasjon="T2"), "T1.json inneholder fasiten for T2"),
    ],
)
def test_feil_i_en_fasitfil_gir_tydelig_melding(fasitmappe, endre, forventet):
    full_fasit(fasitmappe)
    skriv(fasitmappe, "T1", endre)
    with pytest.raises(pytest.fail.Exception, match=forventet.replace(".", r"\.")):
        tf.test_fasiten_er_gyldig_og_ordrett("T1")


def test_alle_ordrett_feil_i_en_fil_meldes_samtidig(fasitmappe):
    def to_feil(r):
        r["krav"][0]["annonse_utdrag"] = "Fagbrev i bakerfaget"
        r["krav"][1]["cv_belegg"] = "Planla middager"

    skriv(fasitmappe, "T1", to_feil)
    with pytest.raises(pytest.fail.Exception) as feil:
        tf.test_fasiten_er_gyldig_og_ordrett("T1")
    assert "T1: F1: annonse_utdrag" in str(feil.value)
    assert "T1: F2: cv_belegg" in str(feil.value)


def test_cr_i_fasitfil_feiler(fasitmappe):
    skriv(fasitmappe, "T1")
    sti = fasitmappe / "T1.json"
    sti.write_bytes(sti.read_bytes().replace(b"\n", b"\r\n"))
    with pytest.raises(pytest.fail.Exception, match=r"T1: T1\.json inneholder \\r"):
        tf.test_fasiten_er_gyldig_og_ordrett("T1")


@pytest.mark.parametrize(
    ("endre_alle", "forventet"),
    [
        (lambda r: None, "ingen annonsekrav har status mangler"),
        (
            lambda r: r["krav"][3].update(status="mangler"),
            "ingen annonsekrav har status ikke_oppgitt",
        ),
        (
            lambda r: (r["krav"][3].update(status="mangler"), r.update(forbedringsbehov=[])),
            "ingen reelle forbedringsbehov",
        ),
    ],
)
def test_kravene_til_fasiten_samlet(fasitmappe, endre_alle, forventet):
    for t in tf.TESTKOMBINASJONER:
        skriv(fasitmappe, t, endre_alle)
    with pytest.raises(AssertionError, match=forventet):
        tf.test_fasiten_samlet_har_mangler_ikke_oppgitt_og_forbedringsbehov()


def test_ett_forbedringsbehov_i_en_fil_er_nok(fasitmappe):
    for t in tf.TESTKOMBINASJONER:

        def endre(r, t=t):
            if t == "T2":
                r["krav"][3]["status"] = "mangler"
            if t != "T5":
                r["forbedringsbehov"] = []

        skriv(fasitmappe, t, endre)
    uten_hopp(tf.test_fasiten_samlet_har_mangler_ikke_oppgitt_og_forbedringsbehov)


# --- test_fasitlaas.py -----------------------------------------------------------------


@pytest.fixture
def laast(tmp_path, monkeypatch):
    """Et konstruert prosjekt med fasit, testdata og regler, og en låsefil over det."""
    rot = tmp_path / "rot"
    (rot / "data" / "fasit").mkdir(parents=True)
    (rot / "data" / "testdata").mkdir(parents=True)
    (rot / "eval").mkdir()
    for n in range(1, 7):
        shutil.copyfile(EKSEMPLER / "konstruert-fasit.json", rot / "data" / "fasit" / f"T{n}.json")
    shutil.copyfile(CV, rot / "data" / "testdata" / "CV1.txt")
    shutil.copyfile(ANNONSE, rot / "data" / "testdata" / "A1.txt")
    for regel in tl.REGLER:
        (rot / regel).write_bytes(f"konstruert {regel}\n".encode())
    monkeypatch.setattr(tl, "PROSJEKTROT", rot)
    monkeypatch.setattr(tl, "LAAS", rot / "eval" / "fasit-laas.json")
    monkeypatch.setattr(tl, "FASIT", rot / "data" / "fasit")
    monkeypatch.setattr(tl, "TESTDATA", rot / "data" / "testdata")
    laas = {"laast": "2026-12-14"}
    for seksjon, filer in tl.forventede_filer().items():
        laas[seksjon] = {
            sti: hashlib.sha256((rot / sti).read_bytes()).hexdigest() for sti in sorted(filer)
        }
    tl.LAAS.write_bytes((json.dumps(laas, indent=2) + "\n").encode())
    return rot


def kjor_laastester() -> None:
    uten_hopp(tl.test_laasefila_har_riktig_form)
    uten_hopp(tl.test_laasefila_dekker_noyaktig_de_laaste_filene)
    for seksjon in ("fasit", "testdata", "regler"):
        uten_hopp(tl.test_laaste_filer_er_uendret, seksjon)


def test_uendret_laas_bestaar(laast):
    kjor_laastester()


@pytest.mark.parametrize(
    ("sti", "seksjon"),
    [
        ("data/fasit/T3.json", "fasit"),
        ("data/testdata/CV1.txt", "testdata"),
        ("eval/FORMAT.md", "regler"),
        ("eval/formater.py", "regler"),
        ("eval/beregning.py", "regler"),
    ],
)
def test_endret_fil_etter_laasing_feiler(laast, sti, seksjon):
    fil = laast / sti
    fil.write_bytes(fil.read_bytes() + b" ")
    with pytest.raises(AssertionError, match=f"{sti} er endret etter låsing.*legges fram"):
        tl.test_laaste_filer_er_uendret(seksjon)


def test_ny_eller_fjernet_fil_feiler(laast):
    (laast / "data" / "testdata" / "A2.txt").write_bytes(b"ny\n")
    with pytest.raises(AssertionError, match=r"testdata: ikke låst \['data/testdata/A2.txt'\]"):
        tl.test_laasefila_dekker_noyaktig_de_laaste_filene()
    (laast / "data" / "testdata" / "A2.txt").unlink()
    (laast / "data" / "fasit" / "T6.json").unlink()
    with pytest.raises(AssertionError, match="T6.json mangler"):
        tl.test_laaste_filer_er_uendret("fasit")


@pytest.mark.parametrize(
    ("endre", "melding"),
    [
        pytest.param(lambda laas: laas.pop("regler"), "nøyaktig nøklene", id="mangler-seksjon"),
        pytest.param(lambda laas: laas.update(ekstra={}), "nøyaktig nøklene", id="ekstra-seksjon"),
        pytest.param(lambda laas: laas.update(laast="14.12.2026"), "gyldig dato", id="dato"),
        pytest.param(
            lambda laas: laas["fasit"].update({"data/fasit/T1.json": "ABC"}),
            "data/fasit/T1.json: 'ABC'",
            id="hash-form",
        ),
        pytest.param(lambda laas: laas.update(regler={}), "regler er tom", id="tom-seksjon"),
    ],
)
def test_ugyldig_laasefil_feiler(laast, endre, melding):
    """Hvert tilfelle skal fanges av riktig kontroll, ikke av en tilfeldig senere."""
    laas = json.loads(tl.LAAS.read_text(encoding="utf-8"))
    endre(laas)
    tl.LAAS.write_bytes(json.dumps(laas).encode())
    with pytest.raises(AssertionError, match=melding):
        kjor_laastester()


def test_laasefil_med_cr_feiler(laast):
    tl.LAAS.write_bytes(tl.LAAS.read_bytes().replace(b"\n", b"\r\n"))
    with pytest.raises(AssertionError, match="inneholder"):
        tl.test_laasefila_har_riktig_form()


def test_laasefil_med_like_nokler_feiler(laast):
    tekst = tl.LAAS.read_text(encoding="utf-8")
    tl.LAAS.write_bytes(tekst.replace("{", '{"laast": "2026-12-14", ', 1).encode())
    with pytest.raises(ValueError, match="samme nøkkel"):
        tl.test_laasefila_har_riktig_form()


def test_manglende_laasefil_feiler_naar_fasiten_finnes(laast):
    """S1: etter låsing kan en slettet låsefil ikke gi «skipped» og en grønn suite."""
    tl.LAAS.unlink()
    for test, argumenter in [
        (tl.test_laasefila_har_riktig_form, ()),
        (tl.test_laasefila_dekker_noyaktig_de_laaste_filene, ()),
        *[(tl.test_laaste_filer_er_uendret, (s,)) for s in ("fasit", "testdata", "regler")],
    ]:
        # En skip her ville gjort denne testen til «skipped» i stedet for feil (som F1).
        try:
            test(*argumenter)
        except pytest.fail.Exception as feil:
            assert "mangler, men fasiten finnes" in str(feil), feil
        except pytest.skip.Exception as hopp:
            pytest.fail(f"{test.__name__} hoppet over uten låsefil: {hopp}")
        else:
            pytest.fail(f"{test.__name__} godtok manglende låsefil")


def test_uten_fasit_og_laasefil_hoppes_over_med_grunn(laast):
    tl.LAAS.unlink()
    for fil in (laast / "data" / "fasit").glob("T*.json"):
        fil.unlink()
    with pytest.raises(pytest.skip.Exception, match="fasiten er ikke laget ennå"):
        tl.test_laasefila_har_riktig_form()


@pytest.mark.parametrize(
    ("endre", "melding"),
    [
        pytest.param(lambda s: s.upper(), "data/fasit/T1.json", id="store-bokstaver"),
        pytest.param(lambda s: s[:63], "data/fasit/T1.json", id="for-kort"),
        pytest.param(lambda s: 1, "data/fasit/T1.json", id="ikke-tekst"),
    ],
)
def test_formkontrollen_alene_avviser_ugyldig_hash(laast, endre, melding):
    """Formkontrollen må fange en ugyldig hash selv, ikke bare sammenligningen med fila."""
    laas = json.loads(tl.LAAS.read_text(encoding="utf-8"))
    laas["fasit"]["data/fasit/T1.json"] = endre(laas["fasit"]["data/fasit/T1.json"])
    tl.LAAS.write_bytes(json.dumps(laas).encode())
    with pytest.raises(AssertionError, match=melding):
        tl.test_laasefila_har_riktig_form()


@pytest.mark.parametrize(
    "dato",
    [
        "14.12.2026",
        "2026-13-45",
        "2026-02-30",
        "\uff12\uff10\uff12\uff16-12-14",
        "2026-1-14",
        "20261214",
        "2026-W50-1",
        20261214,
    ],
)
def test_formkontrollen_avviser_ugyldig_dato(laast, dato):
    laas = json.loads(tl.LAAS.read_text(encoding="utf-8"))
    laas["laast"] = dato
    tl.LAAS.write_bytes(json.dumps(laas).encode())
    with pytest.raises(AssertionError, match="gyldig dato"):
        tl.test_laasefila_har_riktig_form()
    uten_hopp(tl.test_laasefila_dekker_noyaktig_de_laaste_filene)


# --- Testkombinasjonene (S6 og S7) ------------------------------------------------------


def ekte_rader() -> list[dict]:
    return copy.deepcopy(tf.les_testkombinasjoner())


def test_ekte_testkombinasjoner_har_ingen_koblingsfeil():
    assert tf.koblingsfeil(ekte_rader()) == []


@pytest.mark.parametrize(
    ("endre", "melding"),
    [
        pytest.param(
            lambda rader: rader.append({**rader[0], "id": "T7"}),
            "T7: ukjent testkombinasjon",
            id="ekstra",
        ),
        pytest.param(lambda rader: rader.pop(), "T6: mangler", id="manglende"),
        pytest.param(
            lambda rader: rader.append(dict(rader[0])), "T1: står flere ganger", id="duplikat"
        ),
        pytest.param(
            lambda rader: rader[5].update(annonse_fil="A1.txt"),
            r"T6: \('CV1.txt', 'A1.txt'\) skal være \('CV1.txt', 'A6.txt'\)",
            id="feil-annonse",
        ),
        pytest.param(
            lambda rader: rader[5].update(cv_fil="CV2.txt"),
            r"T6: \('CV2.txt', 'A6.txt'\) skal være",
            id="feil-cv",
        ),
    ],
)
def test_koblingsfeil_avviser_avvik(endre, melding):
    rader = ekte_rader()
    endre(rader)
    feil = tf.koblingsfeil(rader)
    assert any(re.search(melding, f) for f in feil), feil


def test_testkombinasjonstesten_feiler_ved_feil_kobling(monkeypatch):
    rader = ekte_rader()
    rader[5]["annonse_fil"] = "A1.txt"
    monkeypatch.setattr(tf, "les_testkombinasjoner", lambda: rader)
    with pytest.raises(AssertionError, match="T6"):
        tf.test_testkombinasjonene_er_noyaktig_t1_t6_med_forventet_kobling()
