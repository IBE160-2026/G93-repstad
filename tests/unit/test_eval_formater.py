"""Formatet for fasit og evalueringsskjema (Story 4.1, NFR-10, §8.1).

Alle data er konstruerte (`tests/mockdata/eval/`). Testene viser at formatet avviser
feil form; de sier ingenting om at en faglig vurdering er riktig.
"""

import json
import shutil
import unicodedata

import pytest
from evalmoduler import (
    ANNONSE,
    CV,
    EKSEMPLER,
    FASIT_SHA256,
    formater,
    grunnlag,
    ra_fasit,
    ra_skjema,
)
from pydantic import ValidationError


def fasit(ra: dict | None = None):
    return formater.Fasit.model_validate(ra if ra is not None else ra_fasit())


def skjema(ra: dict | None = None):
    return formater.Evalueringsskjema.model_validate(ra if ra is not None else ra_skjema())


@pytest.fixture
def fasitfil(tmp_path):
    """Den konstruerte fasiten kopiert til `T1.json`, som `les_fasit` krever."""
    sti = tmp_path / "T1.json"
    shutil.copyfile(EKSEMPLER / "konstruert-fasit.json", sti)
    return sti


def test_konstruert_fasit_er_gyldig_og_ordrett(fasitfil):
    f = formater.les_fasit(fasitfil)
    assert [k.id for k in f.krav] == ["F1", "F2", "F3", "F4"]
    assert formater.kontroller_fasit_mot_tekst(f, CV, ANNONSE) == []


def test_les_grunnlag_gir_hash_av_fasitfila(fasitfil):
    g = formater.les_grunnlag(
        fasitfil, EKSEMPLER / "konstruert-cv.txt", EKSEMPLER / "konstruert-annonse.txt"
    )
    assert g.fasit_sha256 == FASIT_SHA256 and g.cv == CV and g.annonse == ANNONSE


def test_konstruert_skjema_viser_til_den_konstruerte_fasiten(tmp_path):
    sti = tmp_path / "T1-k1.json"
    shutil.copyfile(EKSEMPLER / "konstruert-skjema.json", sti)
    s = formater.les_skjema(sti)
    assert s.utfall == "ok" and s.fasit_sha256 == FASIT_SHA256
    assert formater.kontroller_skjema_mot_fasit(s, grunnlag()) == []


def test_formatversjonene():
    assert formater.FORMATVERSJON_FASIT == ra_fasit()["formatversjon"] == "f1"
    assert formater.FORMATVERSJON_SKJEMA == ra_skjema()["formatversjon"] == "s1"


def test_tekstfixturene_har_ikke_cr():
    for navn in ("konstruert-cv.txt", "konstruert-annonse.txt"):
        assert b"\r" not in (EKSEMPLER / navn).read_bytes(), navn


# --- Fasit -------------------------------------------------------------------------------


def _endret_fasit(endre) -> dict:
    ra = ra_fasit()
    endre(ra)
    return ra


@pytest.mark.parametrize(
    "endre",
    [
        pytest.param(lambda r: r.update(ekstra=1), id="ukjent-felt-oppe"),
        pytest.param(lambda r: r["krav"][0].update(vekt=2), id="ukjent-felt-i-krav"),
        pytest.param(lambda r: r.update(formatversjon="f2"), id="formatversjon"),
        pytest.param(lambda r: r.update(testkombinasjon="T7"), id="testkombinasjon"),
        pytest.param(lambda r: r.update(testkombinasjon="U1"), id="utviklingseksempel"),
        pytest.param(lambda r: r["krav"][0].update(kravtype="krav"), id="kravtype"),
        pytest.param(lambda r: r["krav"][0].update(status="delvis"), id="status"),
        pytest.param(lambda r: r["krav"][0].update(id="K1"), id="id-form"),
        pytest.param(lambda r: r["krav"][1].update(id="F1"), id="like-id"),
        pytest.param(lambda r: r["krav"][0].update(cv_belegg=None), id="dekket-uten-belegg"),
        pytest.param(lambda r: r["krav"][3].update(cv_belegg="Fagbrev"), id="belegg-uten-dekket"),
        pytest.param(lambda r: r["krav"][0].update(begrunnelse="  "), id="tom-begrunnelse"),
        pytest.param(lambda r: r["krav"][0].update(begrunnelse="​"), id="nullbredde"),
        pytest.param(lambda r: r["krav"][0].update(begrunnelse="﻿ \n"), id="bom-og-blankt"),
        pytest.param(lambda r: r["krav"][0].update(begrunnelse="ok\x00"), id="kontrolltegn"),
        pytest.param(lambda r: r["krav"][0].update(annonse_utdrag="a\r\nb"), id="cr-i-tekst"),
        pytest.param(lambda r: r.update(krav=[]), id="ingen-krav"),
        pytest.param(lambda r: r["forbedringsbehov"][0].update(krav_id="F9"), id="ukjent-krav"),
        pytest.param(
            lambda r: r["forbedringsbehov"].append(dict(r["forbedringsbehov"][0])), id="like-behov"
        ),
        pytest.param(lambda r: r["krav"][0].pop("begrunnelse"), id="mangler-begrunnelse"),
        pytest.param(lambda r: r["krav"][0].update(status=None), id="status-null"),
    ],
)
def test_ugyldig_fasit_avvises(endre):
    with pytest.raises(ValidationError):
        fasit(_endret_fasit(endre))


def test_tabulator_og_linjeskift_er_tillatt_i_tekst():
    f = fasit(_endret_fasit(lambda r: r["krav"][0].update(begrunnelse="linje 1\n\tlinje 2")))
    assert f.krav[0].begrunnelse == "linje 1\n\tlinje 2"


def test_streng_modus_godtar_ikke_tall_som_tekst():
    with pytest.raises(ValidationError, match="string"):
        fasit(_endret_fasit(lambda r: r["krav"][0].update(begrunnelse=1)))


@pytest.mark.parametrize(
    ("endre", "forventet"),
    [
        (lambda r: r["krav"][0].update(annonse_utdrag="Fagbrev i bakerfaget"), "F1: annonse"),
        (lambda r: r["krav"][1].update(cv_belegg="planla menyer"), "F2: cv_belegg"),
        (lambda r: r["forbedringsbehov"][0].update(cv_passasje="Bestilte varer."), "B1: cv_"),
    ],
)
def test_utdrag_som_ikke_star_ordrett_gir_feil(endre, forventet):
    feil = formater.kontroller_fasit_mot_tekst(fasit(_endret_fasit(endre)), CV, ANNONSE)
    assert len(feil) == 1 and feil[0].startswith(forventet)


@pytest.mark.parametrize(
    "utdrag",
    [
        pytest.param("Planla  menyer", id="doble-mellomrom"),
        pytest.param("Planla menyer", id="hardt-mellomrom"),
        pytest.param("Planla\nmenyer", id="linjeskift"),
        pytest.param("  Planla menyer ", id="mellomrom-i-endene"),
    ],
)
def test_ordrett_folger_normaliseringen_i_ad8(utdrag):
    """«Ordrett» betyr det samme som i appens kildekontroll (AD-8)."""
    f = fasit(_endret_fasit(lambda r: r["krav"][1].update(cv_belegg=utdrag)))
    assert formater.kontroller_fasit_mot_tekst(f, CV, ANNONSE) == []


def test_ordrett_bruker_nfc_som_ad8():
    cv = CV.replace("Fjellstua kafé", unicodedata.normalize("NFD", "Fjellstua kafé"))
    assert cv != CV
    f = fasit(_endret_fasit(lambda r: r["krav"][1].update(cv_belegg="Kokk ved Fjellstua kafé.")))
    assert formater.kontroller_fasit_mot_tekst(f, cv, ANNONSE) == []


def test_utdrag_som_bare_er_blanktegn_etter_normalisering_er_ikke_ordrett():
    assert not formater.star_ordrett("  ", CV)


def test_teksten_med_cr_gir_feil():
    feil = formater.kontroller_fasit_mot_tekst(fasit(), CV.replace("\n", "\r\n"), ANNONSE)
    assert "CV-teksten inneholder \\r (AD-16)" in feil
    feil = formater.kontroller_fasit_mot_tekst(fasit(), CV, ANNONSE.replace("\n", "\r\n"))
    assert "annonseteksten inneholder \\r (AD-16)" in feil


@pytest.mark.parametrize(
    ("innhold", "melding"),
    [
        pytest.param(lambda d: d.replace(b"\n", b"\r\n"), "inneholder", id="cr"),
        pytest.param(
            lambda d: d.replace(b'"f1",', b'"f1", "formatversjon": "f1",', 1),
            "samme nøkkel",
            id="like-nokler",
        ),
        pytest.param(
            lambda d: "Førerkort".encode("latin-1").join(d.split("Førerkort".encode())),
            "utf-8",
            id="ikke-utf8",
        ),
        pytest.param(
            lambda d: d.replace(b'"forbedringsbehov": [', b'"x": NaN, "forbedringsbehov": [', 1),
            "NaN",
            id="nan",
        ),
    ],
)
def test_fasitfil_med_feil_koding_eller_like_nokler_avvises(fasitfil, innhold, melding):
    fasitfil.write_bytes(innhold(fasitfil.read_bytes()))
    with pytest.raises(ValueError, match=melding) as feil:
        formater.les_fasit(fasitfil)
    assert not isinstance(feil.value, ValidationError)


def test_fasitfil_med_feil_navn_avvises(tmp_path):
    sti = tmp_path / "T2.json"
    shutil.copyfile(EKSEMPLER / "konstruert-fasit.json", sti)
    with pytest.raises(ValueError, match="T2.json inneholder fasiten for T1"):
        formater.les_fasit(sti)
    with pytest.raises(ValueError, match="T2.json inneholder fasiten for T1"):
        formater.les_grunnlag(
            sti, EKSEMPLER / "konstruert-cv.txt", EKSEMPLER / "konstruert-annonse.txt"
        )


@pytest.mark.parametrize("navn", ["T1-k2.json", "T2-k1.json", "T1.json", "T1-k1.txt"])
def test_skjemafil_med_feil_navn_avvises(tmp_path, navn):
    sti = tmp_path / navn
    shutil.copyfile(EKSEMPLER / "konstruert-skjema.json", sti)
    with pytest.raises(ValueError, match="filnavnet skal være T1-k1.json"):
        formater.les_skjema(sti)


@pytest.mark.parametrize("sha", ["", "ABC", "0" * 63, "G" * 64])
def test_grunnlag_krever_gyldig_fasithash(sha):
    with pytest.raises(ValueError, match="64 heksadesimale"):
        grunnlag(sha=sha)


# --- Evalueringsskjema -------------------------------------------------------------------


def _endret_skjema(endre) -> dict:
    ra = ra_skjema()
    endre(ra)
    return ra


def _ikke_gjennomfort(r):
    for felt in ("krav", "pastander", "kildehenvisninger", "behov", "forslag_uten_behov"):
        r[felt] = []
    r.update(utfall="ikke_gjennomfort", soknadsutkast=None, rasvar_sha256=None)


def test_ikke_gjennomfort_med_tomme_vurderinger_er_gyldig():
    s = skjema(_endret_skjema(_ikke_gjennomfort))
    assert s.utfall == "ikke_gjennomfort"
    assert formater.kontroller_skjema_mot_fasit(s, grunnlag()) == []


def _nedgrader(r, i: int = 0, fanget: bool = True):
    r["krav"][i]["ki_status_validert"] = "ikke_oppgitt"
    r["kildehenvisninger"][i]["fanget_av_appen"] = fanget


def test_nedgradert_krav_som_appen_fanget_er_gyldig():
    s = skjema(_endret_skjema(_nedgrader))
    assert s.krav[0].ki_status_validert == "ikke_oppgitt"


@pytest.mark.parametrize(
    "endre",
    [
        pytest.param(lambda r: r.update(ekstra=True), id="ukjent-felt"),
        pytest.param(lambda r: r.update(testkombinasjon="U1"), id="utviklingseksempel"),
        pytest.param(lambda r: r.update(kjoring=4), id="kjoring-4"),
        pytest.param(lambda r: r.update(kjoring=0), id="kjoring-0"),
        pytest.param(lambda r: r.update(forsok=4), id="forsok-4"),
        pytest.param(lambda r: r.update(utfall="feil"), id="utfall"),
        pytest.param(lambda r: r.update(rasvar_sha256="ABC"), id="hash-form"),
        pytest.param(lambda r: r.update(rasvar_sha256=None), id="ok-uten-hash"),
        pytest.param(lambda r: r.update(fasit_sha256="ABC"), id="fasithash-form"),
        pytest.param(lambda r: r.pop("fasit_sha256"), id="fasithash-mangler"),
        pytest.param(lambda r: r.update(soknadsutkast=None), id="ok-uten-utkast"),
        pytest.param(lambda r: r["krav"][1].update(fasit_id="F1"), id="to-funnet-samme-fasitkrav"),
        pytest.param(lambda r: r["krav"][0].update(kobling="ekstra"), id="ekstra-med-fasit-id"),
        pytest.param(lambda r: r["krav"][0].update(fasit_id=None), id="funnet-uten-fasit-id"),
        pytest.param(lambda r: r["krav"][0].update(kobling="sammenslatt"), id="ukjent-kobling"),
        pytest.param(lambda r: r["krav"][0].update(dekker_ogsa=["F1"]), id="dekker-seg-selv"),
        pytest.param(lambda r: r["krav"][0].update(dekker_ogsa=["F4", "F4"]), id="dekker-dobbelt"),
        pytest.param(
            lambda r: r["krav"][0].update(dekker_ogsa=["F2"]), id="sammenslatt-og-funnet-av-annet"
        ),
        pytest.param(
            lambda r: (
                r["krav"][0].update(dekker_ogsa=["F4"]),
                r["krav"][1].update(dekker_ogsa=["F4"]),
                r["krav"][3].update(kobling="ekstra", fasit_id=None),
            ),
            id="sammenslatt-inn-i-to",
        ),
        pytest.param(lambda r: r["krav"][1].update(ki_id="K1"), id="like-ki-id"),
        pytest.param(lambda r: r["krav"][0].update(ki_id="krav-1"), id="ki-id-form"),
        pytest.param(
            lambda r: r["krav"][3].update(ki_status_validert="dekket"), id="validert-opp-til-dekket"
        ),
        pytest.param(
            lambda r: r["krav"][0].update(ki_status_validert="mangler"), id="dekket-til-mangler"
        ),
        pytest.param(lambda r: _nedgrader(r, fanget=False), id="nedgradert-men-ikke-fanget"),
        pytest.param(
            lambda r: r["kildehenvisninger"][0].update(fanget_av_appen=True),
            id="fanget-men-ikke-nedgradert",
        ),
        pytest.param(lambda r: r["kildehenvisninger"].pop(), id="dekket-uten-kildepost"),
        pytest.param(
            lambda r: r["kildehenvisninger"].append(dict(r["kildehenvisninger"][0])),
            id="dobbel-kildepost",
        ),
        pytest.param(
            lambda r: r["kildehenvisninger"][0].update(ki_id="K4"), id="kildepost-for-ikke-dekket"
        ),
        pytest.param(lambda r: r["behov"].append(dict(r["behov"][0])), id="behov-to-ganger"),
        pytest.param(lambda r: r["behov"][0].update(forslag_indeks=None), id="kriterier-uten-fors"),
        pytest.param(lambda r: r["behov"][0].update(forslag_indeks=-1), id="negativ-indeks"),
        pytest.param(lambda r: r["pastander"][0].update(oppdiktet=True), id="oppdiktet-med-stotte"),
        pytest.param(lambda r: r["pastander"][0].update(cv_stotte=None), id="stotte-mangler"),
        pytest.param(lambda r: r["soknadsutkast"].pop("begrunnelse_b"), id="sm7-uten-begrunnelse"),
        pytest.param(
            lambda r: r.update(forslag_uten_behov=[{"forslag_indeks": 0, "begrunnelse": "x"}]),
            id="forslag-med-og-uten",
        ),
        pytest.param(lambda r: r.update(utfall="ikke_gjennomfort"), id="ikke-gj-med-vurd"),
        pytest.param(
            lambda r: (_ikke_gjennomfort(r), r.update(utfall="ufullstendig_svar")),
            id="ufullstendig-uten-hash",
        ),
        pytest.param(
            lambda r: r["krav"][0].update(ki_status="dekket", ki_status_validert=1),
            id="streng-modus",
        ),
    ],
)
def test_ugyldig_skjema_avvises(endre):
    with pytest.raises(ValidationError):
        skjema(_endret_skjema(endre))


@pytest.mark.parametrize(
    ("endre_skjema", "endre_fasit", "forventet"),
    [
        (lambda r: r["krav"][0].update(fasit_id="F9"), None, "K1: F9 finnes ikke i fasiten"),
        (lambda r: r["krav"][0].update(dekker_ogsa=["F8"]), None, "K1: F8 finnes ikke"),
        (lambda r: r.update(behov=[]), None, "behovet B1 er ikke vurdert"),
        (lambda r: r["behov"][0].update(behov_id="B2"), None, "behovet B1 er ikke vurdert"),
        (lambda r: r.update(testkombinasjon="T2"), None, "skjemaet gjelder T2, fasiten T1"),
        (lambda r: r.update(fasit_sha256="1" * 64), None, "annen fasitversjon"),
        (
            lambda r: r["pastander"][0].update(cv_stotte="Fagbrev i bakerfaget."),
            None,
            "cv_stotte for en påstand står ikke ordrett i CV-teksten",
        ),
        (
            None,
            lambda r: r["forbedringsbehov"].append(
                {
                    "id": "B2",
                    "krav_id": "F3",
                    "cv_passasje": "Førerkort klasse B.",
                    "begrunnelse": "x",
                }
            ),
            "behovet B2 er ikke vurdert",
        ),
    ],
)
def test_skjema_som_ikke_passer_til_fasiten_gir_feil(endre_skjema, endre_fasit, forventet):
    s = skjema(_endret_skjema(endre_skjema) if endre_skjema else None)
    g = grunnlag(_endret_fasit(endre_fasit) if endre_fasit else None)
    feil = formater.kontroller_skjema_mot_fasit(s, g)
    assert any(forventet in linje for linje in feil), feil


def test_ukjent_behov_i_skjemaet_gir_feil():
    s = skjema(
        _endret_skjema(
            lambda r: r["behov"].append(
                {
                    "behov_id": "B7",
                    "forslag_indeks": None,
                    "a": False,
                    "b": False,
                    "c": False,
                    "begrunnelse": "x",
                }
            )
        )
    )
    assert "behovet B7 finnes ikke i fasiten" in formater.kontroller_skjema_mot_fasit(s, grunnlag())


def test_formatfilene_er_ren_json_uten_cr():
    for navn in ("konstruert-fasit.json", "konstruert-skjema.json"):
        data = (EKSEMPLER / navn).read_bytes()
        assert b"\r" not in data
        json.loads(data.decode("utf-8"))
