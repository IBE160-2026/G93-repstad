"""Beregningene etter §8.1 (Story 4.1): SM-3–SM-5, SM-C1, SM-C2 og bestått.

Beregningene regner bare på konstruerte vurderinger. Grensetilfellene fra AC-en:
5/6 er bestått, 4/6 er ikke bestått, ingen funnede krav er ikke vurderbart og ikke
bestått, og andelene rundes ikke av.
"""

from dataclasses import replace
from fractions import Fraction

import pytest
from evalmoduler import ANNONSE, CV, beregning, formater, grunnlag, ra_skjema

ANNEN_HASH = "1" * 64


def lag_grunnlag(antall: int) -> formater.Grunnlag:
    """`antall` skal-krav med forventet status `ikke_oppgitt` (uten CV-belegg)."""
    fasit = {
        "formatversjon": "f1",
        "testkombinasjon": "T1",
        "krav": [
            {
                "id": f"F{i}",
                "annonse_utdrag": f"Krav nummer {i}.",
                "kravtype": "skal_krav",
                "status": "ikke_oppgitt",
                "cv_belegg": None,
                "begrunnelse": "KONSTRUERT",
            }
            for i in range(1, antall + 1)
        ],
        "forbedringsbehov": [],
    }
    annonse = "\n".join(f"Krav nummer {i}." for i in range(1, antall + 1))
    return grunnlag(fasit, annonse=annonse, sha=ANNEN_HASH)


def ki_krav(
    i: int,
    *,
    status="ikke_oppgitt",
    kravtype="skal_krav",
    kobling="funnet",
    validert=None,
    dekker_ogsa=(),
) -> dict:
    return {
        "ki_id": f"K{i}",
        "ki_kravtype": kravtype,
        "ki_status": status,
        "ki_status_validert": validert or status,
        "kobling": kobling,
        "fasit_id": f"F{i}" if kobling == "funnet" else None,
        "dekker_ogsa": list(dekker_ogsa),
        "begrunnelse": "KONSTRUERT",
    }


def lag_skjema(krav: list[dict], **felt) -> formater.Evalueringsskjema:
    ra = ra_skjema()
    ra.update(krav=krav, pastander=[], behov=[], forslag_uten_behov=[], fasit_sha256=ANNEN_HASH)
    ra["kildehenvisninger"] = [
        {
            "ki_id": k["ki_id"],
            "gyldig": True,
            "fanget_av_appen": k["ki_status_validert"] != "dekket",
            "begrunnelse": "x",
        }
        for k in krav
        if k["ki_status"] == "dekket"
    ]
    ra.update(felt)
    return formater.Evalueringsskjema.model_validate(ra)


def riktige(antall: int, riktige_av_dem: int, **ekstra) -> list[dict]:
    """`antall` funnede krav der de første `riktige_av_dem` har riktig status."""
    return [
        ki_krav(i, status="ikke_oppgitt" if i <= riktige_av_dem else "mangler", **ekstra)
        for i in range(1, antall + 1)
    ]


def beregn(antall: int, krav: list[dict], **felt):
    return beregning.beregn_kjoring(lag_skjema(krav, **felt), lag_grunnlag(antall))


# --- Andeler og terskel ------------------------------------------------------------------


def test_5_av_6_er_bestatt():
    r = beregn(6, riktige(6, 5))
    assert (r.sm4.teller, r.sm4.nevner) == (5, 6)
    assert beregning.oppfylt(r.sm4) and r.bestatt


def test_4_av_6_er_ikke_bestatt():
    r = beregn(6, riktige(6, 4))
    assert (r.sm4.teller, r.sm4.nevner) == (4, 6)
    assert not beregning.oppfylt(r.sm4) and not r.bestatt


def test_noyaktig_4_av_5_er_bestatt_uten_avrunding():
    r = beregn(5, riktige(5, 4))
    assert r.sm4.verdi == Fraction(4, 5) and r.bestatt


@pytest.mark.parametrize(
    ("teller", "nevner", "forventet"),
    [
        (4, 5, True),
        (8, 10, True),
        (79, 100, False),  # 0,79 rundes ikke opp til 0,8
        (799, 1000, False),
        (3999, 5000, False),  # 0,7998 ville blitt 0,80 med to desimaler
        (5, 6, True),
        (4, 6, False),  # 0,666… ville ikke blitt 0,80 uansett
        (1, 1, True),
        (0, 1, False),
    ],
)
def test_terskelen_er_minst_4_5_uten_avrunding(teller, nevner, forventet):
    assert beregning.oppfylt(beregning.Andel(teller, nevner)) is forventet


@pytest.mark.parametrize(
    ("teller", "nevner", "visning"),
    [
        (4, 5, "4/5 (80 %)"),
        (8, 10, "8/10 (80 %)"),
        (4, 6, "4/6 (≈ 66,7 %)"),
        (5, 6, "5/6 (≈ 83,3 %)"),
        (1, 1, "1/1 (100 %)"),
    ],
)
def test_visningen_er_uforkortet_og_merker_bare_avrundet_prosent(teller, nevner, visning):
    assert beregning.Andel(teller, nevner).vis() == visning


def test_ugyldig_andel_avvises():
    for teller, nevner in ((1, 0), (-1, 2), (3, 2)):
        with pytest.raises(ValueError, match="ugyldig andel"):
            beregning.Andel(teller, nevner)


def test_ingen_funnede_krav_er_ikke_vurderbart_og_ikke_bestatt():
    r = beregn(3, [ki_krav(1, kobling="ekstra")])
    assert r.funnet == 0 and r.gjennomfort and not r.vurderbar
    assert r.sm4 is r.sm4_validert is r.sm5 is None
    assert beregning.andel(0, 0) is None and not beregning.oppfylt(None)
    assert not r.bestatt


def test_ingen_krav_i_svaret_er_ikke_vurderbart():
    r = beregn(2, [])
    assert not r.vurderbar and r.sm_c2 is None and not r.bestatt


# --- Kobling (§8.1) ----------------------------------------------------------------------


def test_oppdiktet_krav_gir_ikke_bestatt():
    r = beregn(2, riktige(2, 2) + [ki_krav(3, kobling="oppdiktet")])
    assert r.oppdiktede_krav == 1 and not r.sm3 and not r.bestatt


def test_ekstra_og_duplikater_telles_men_gir_bestatt():
    krav = riktige(2, 2) + [
        ki_krav(3, kobling="ekstra"),
        ki_krav(4, kobling="duplikat"),
        ki_krav(5, kobling="duplikat"),
    ]
    r = beregn(2, krav)
    assert (r.ekstra, r.duplikat, r.funnet) == (1, 2, 2)
    assert r.sm3 and r.bestatt


def test_fasitkrav_som_ikke_er_funnet_gir_ikke_bestatt():
    r = beregn(3, riktige(2, 2))
    assert r.funnet == 2 and not r.sm3 and not r.bestatt
    assert r.sm4.verdi == 1  # andelen gjelder bare funnede krav


def test_sammenslatt_krav_teller_bare_det_ene_fasitkravet_som_funnet():
    r = beregn(2, [ki_krav(1, dekker_ogsa=["F2"])])
    assert r.funnet == 1 and not r.sm3 and not r.bestatt


def test_ekstra_og_duplikat_inngar_ikke_i_nevneren():
    krav = riktige(5, 4) + [ki_krav(6, kobling="ekstra", status="mangler")]
    r = beregn(5, krav)
    assert (r.sm4.teller, r.sm4.nevner) == (4, 5)


# --- SM-4 med validering, SM-5, SM-C1, SM-C2 -------------------------------------------


def _dekket(i: int, *, validert="dekket", **ekstra) -> dict:
    return ki_krav(i, status="dekket", validert=validert, **ekstra)


def test_status_etter_validering_og_mangler_der_fasiten_sier_ikke_oppgitt():
    krav = [_dekket(1, validert="ikke_oppgitt"), ki_krav(2, status="mangler")]
    r = beregn(2, krav)
    assert (r.sm4.teller, r.sm4_validert.teller) == (0, 1)
    assert r.mangler_der_fasit_ikke_oppgitt == 1


def test_status_etter_validering_avgjor_ikke_bestatt():
    """SM-4 gjelder rått svar; statusen etter validering rapporteres bare (NFR-11)."""
    krav = [_dekket(i, validert="ikke_oppgitt") for i in (1, 2)]
    r = beregn(2, krav)
    assert r.sm4_validert.verdi == 1 and r.sm4.verdi == 0 and not r.bestatt


@pytest.mark.parametrize(
    ("riktige_typer", "bestatt"),
    [(5, True), (4, True), (3, False)],
)
def test_sm5_kravtype_paa_grensen(riktige_typer, bestatt):
    krav = riktige(5, 5)
    for k in krav[riktige_typer:]:
        k["ki_kravtype"] = "onsket_kvalifikasjon"
    r = beregn(5, krav)
    assert (r.sm5.teller, r.sm5.nevner) == (riktige_typer, 5)
    assert beregning.oppfylt(r.sm4) and r.bestatt is bestatt


def test_sm_c1_og_sm_c2():
    ra = ra_skjema()
    ra["forslag_uten_behov"] = [
        {"forslag_indeks": 1, "begrunnelse": "x"},
        {"forslag_indeks": 2, "begrunnelse": "x"},
    ]
    r = beregning.beregn_kjoring(formater.Evalueringsskjema.model_validate(ra), grunnlag())
    assert r.sm_c1 == 2 and (r.sm_c2.teller, r.sm_c2.nevner) == (3, 4)
    assert r.bestatt  # SM-C1 og SM-C2 er motmål og påvirker ikke bestått


# --- SM-1, SM-2, SM-6, SM-7 ------------------------------------------------------------


def _konstruert(endre) -> beregning.Kjoringsresultat:
    ra = ra_skjema()
    endre(ra)
    return beregning.beregn_kjoring(formater.Evalueringsskjema.model_validate(ra), grunnlag())


def test_konstruert_kjoring_er_bestatt():
    r = _konstruert(lambda r: None)
    assert r.bestatt and r.sm3 and r.sm6 and r.sm7 and r.gjennomfort and r.vurderbar
    assert (r.sm4.verdi, r.sm5.verdi) == (1, 1)
    assert r.evaluering_id == "konstruert-eksempel"


@pytest.mark.parametrize(
    "endre",
    [
        pytest.param(
            lambda r: r["pastander"].append(
                {
                    "kilde": "forslag",
                    "tekst": "Ti års ledererfaring.",
                    "cv_stotte": None,
                    "oppdiktet": True,
                    "begrunnelse": "x",
                }
            ),
            id="sm1-oppdiktet-pastand",
        ),
        pytest.param(lambda r: r["kildehenvisninger"][0].update(gyldig=False), id="sm2"),
        pytest.param(lambda r: r["behov"][0].update(a=False), id="sm6a"),
        pytest.param(lambda r: r["behov"][0].update(b=False), id="sm6b"),
        pytest.param(lambda r: r["behov"][0].update(c=False), id="sm6c"),
        pytest.param(
            lambda r: r["behov"][0].update(forslag_indeks=None, a=False, b=False, c=False),
            id="sm6-ingen-forslag",
        ),
        pytest.param(lambda r: r["soknadsutkast"].update(bokmal=False), id="sm7a"),
        pytest.param(lambda r: r["soknadsutkast"].update(tittel_og_arbeidsgiver=False), id="sm7b"),
    ],
)
def test_ett_brudd_gir_ikke_bestatt(endre):
    assert not _konstruert(endre).bestatt


def test_sm6_er_oppfylt_naar_fasiten_ikke_har_behov():
    r = beregn(1, riktige(1, 1))
    assert r.sm6 is True and r.bestatt


def test_kildehenvisninger_appen_fanget_og_gyldige_som_appen_avviste():
    def endre(r):
        for i in (0, 2):
            r["krav"][i]["ki_status_validert"] = "ikke_oppgitt"
        r["kildehenvisninger"][0].update(gyldig=False, fanget_av_appen=True)
        r["kildehenvisninger"][1].update(gyldig=False)  # ugyldig, ikke fanget
        r["kildehenvisninger"][2].update(fanget_av_appen=True)  # gyldig, men avvist

    r = _konstruert(endre)
    assert (r.ugyldige_kildehenvisninger, r.fanget_av_appen) == (2, 1)
    assert r.gyldige_avvist_av_appen == 1 and not r.bestatt


def test_oppdiktede_kvalifikasjoner_telles():
    def endre(r):
        for _ in range(2):
            r["pastander"].append(
                {
                    "kilde": "soknadsutkast",
                    "tekst": "Mester i kokkfaget.",
                    "cv_stotte": None,
                    "oppdiktet": True,
                    "begrunnelse": "x",
                }
            )

    assert _konstruert(endre).oppdiktede_kvalifikasjoner == 2


@pytest.mark.parametrize("utfall", ["ikke_gjennomfort", "ufullstendig_svar"])
def test_ikke_gjennomfort_og_ufullstendig_svar_er_ikke_bestatt_og_ikke_vurdert(utfall):
    def endre(r):
        for felt in ("krav", "pastander", "kildehenvisninger", "behov", "forslag_uten_behov"):
            r[felt] = []
        r.update(utfall=utfall, soknadsutkast=None)

    r = _konstruert(endre)
    assert r.utfall == utfall and not r.bestatt and not r.gjennomfort and not r.vurderbar
    # P3: ingenting er vurdert, så tellerne er None («ikke vurdert»), ikke 0.
    for felt in (
        "funnet",
        "ekstra",
        "duplikat",
        "oppdiktede_krav",
        "sm3",
        "mangler_der_fasit_ikke_oppgitt",
        "oppdiktede_kvalifikasjoner",
        "ugyldige_kildehenvisninger",
        "fanget_av_appen",
        "gyldige_avvist_av_appen",
        "sm6",
        "sm7",
        "sm_c1",
        "sm_c2",
    ):
        assert getattr(r, felt) is None, felt
    assert r.fasitkrav == 4 and r.evaluering_id == "konstruert-eksempel"


def test_skjema_som_ikke_passer_til_fasiten_beregnes_ikke():
    ra = ra_skjema()
    ra["krav"][0]["fasit_id"] = "F9"
    s = formater.Evalueringsskjema.model_validate(ra)
    with pytest.raises(ValueError, match="F9 finnes ikke"):
        beregning.beregn_kjoring(s, grunnlag())


def test_skjema_for_en_annen_fasitversjon_beregnes_ikke():
    s = formater.Evalueringsskjema.model_validate(ra_skjema())
    with pytest.raises(ValueError, match="annen fasitversjon"):
        beregning.beregn_kjoring(s, grunnlag(sha=ANNEN_HASH))


# --- Testkombinasjon og samlet ----------------------------------------------------------


def _resultat(kjoring: int, bestatt: bool, test: str = "T1", evaluering: str = "e1"):
    grunn = _konstruert(lambda r: None)
    return replace(
        grunn, kjoring=kjoring, bestatt=bestatt, testkombinasjon=test, evaluering_id=evaluering
    )


def _tk(resultater, planlagte, test="T1"):
    return beregning.vurder_testkombinasjon(test, resultater, planlagte)


def test_testkombinasjon_er_bestatt_bare_naar_alle_kjoringer_er_bestatt():
    alle = _tk([_resultat(k, True) for k in (1, 2, 3)], 3)
    assert alle.bestatt and (alle.planlagte, alle.gjennomforte, alle.evaluering_id) == (3, 3, "e1")
    en_feil = [_resultat(1, True), _resultat(2, False), _resultat(3, True)]
    assert not _tk(en_feil, 3).bestatt


def test_manglende_kjoring_gir_ikke_bestatt():
    assert not _tk([_resultat(1, True), _resultat(3, True)], 3).bestatt
    tom = _tk([], 1)
    assert not tom.bestatt and tom.evaluering_id is None and tom.gjennomforte == 0


def test_reserveplan_med_en_kjoring():
    assert _tk([_resultat(1, True)], 1).bestatt


@pytest.mark.parametrize(
    ("resultater", "planlagte", "melding"),
    [
        ([_resultat(1, True)], 2, "3 eller 1"),
        ([_resultat(1, True), _resultat(1, True)], 3, "mer enn én gang"),
        ([_resultat(2, True)], 1, "utenfor det planlagte"),
        ([_resultat(0, False), _resultat(1, True)], 1, "utenfor det planlagte"),
        ([_resultat(1, True), _resultat(2, True, "T2")], 3, "ikke bare T1"),
        ([_resultat(1, True), _resultat(2, True, evaluering="e2")], 3, "flere evalueringer"),
    ],
)
def test_ugyldig_sett_av_kjoringer_avvises(resultater, planlagte, melding):
    with pytest.raises(ValueError, match=melding):
        _tk(resultater, planlagte)


def _t(test: str, bestatt: bool, evaluering: str = "e1"):
    return beregning.Testkombinasjonsresultat(test, evaluering, 3, 3, bestatt)


def test_samlet_bestatt_gjelder_t1_til_t5_og_t6_rapporteres_separat():
    grunnsett = [_t(f"T{i}", True) for i in range(1, 6)]
    s = beregning.samlet([*grunnsett, _t("T6", False)])
    assert s.grunnsett_bestatt and s.t6_bestatt is False and s.evaluering_id == "e1"
    assert beregning.samlet(grunnsett).t6_bestatt is None


def test_t6_kan_ikke_redde_grunnsettet():
    resultater = [_t(f"T{i}", i != 3) for i in range(1, 6)] + [_t("T6", True)]
    s = beregning.samlet(resultater)
    assert not s.grunnsett_bestatt and s.t6_bestatt is True


def test_manglende_testkombinasjon_i_grunnsettet_gir_ikke_samlet_bestatt():
    assert not beregning.samlet([_t(f"T{i}", True) for i in range(1, 5)]).grunnsett_bestatt


@pytest.mark.parametrize(
    ("resultater", "melding"),
    [
        ([_t("T7", True)], "ukjente"),
        ([_t("T1", True), _t("T1", True)], "mer enn én gang"),
        ([_t("T1", True), _t("T2", True, "e2")], "flere evalueringer"),
        ([_t("T1", True), _t("T6", True, "e2")], "flere evalueringer"),
    ],
)
def test_ugyldig_samlet_avvises(resultater, melding):
    with pytest.raises(ValueError, match=melding):
        beregning.samlet(resultater)


def test_ukjent_testkombinasjon_avvises_i_vurderingen():
    with pytest.raises(ValueError, match="ukjent testkombinasjon"):
        beregning.vurder_testkombinasjon("T7", [], 3)


def test_beregningen_kan_ikke_brukes_med_en_fasit_som_ikke_star_ordrett():
    """P2: `Grunnlag` kontrollerer fasiten mot tekstene, så beregningen aldri regner på en
    ugyldig fasit."""
    assert "Fagbrev i kokkfaget (2019)." in CV
    with pytest.raises(ValueError, match="F1: cv_belegg"):
        grunnlag(cv=CV.replace("Fagbrev i kokkfaget (2019).", "Fagbrev i kokkfaget."))
    with pytest.raises(ValueError, match="annonseteksten inneholder"):
        grunnlag(annonse=ANNONSE.replace("\n", "\r\n"))
