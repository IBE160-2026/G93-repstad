"""Kontrast i den ferdige appen (Story 5.2, NFR-20, UX-DR32).

Appen føres gjennom de relevante tilstandene i vanlig modus (mock-port, falsk nøkkel) og
demomodus (de ekte lagrede svarene fra E1, og en konstruert datamappe for tilstandene
«Ikke tilgjengelig» og «Lagret svar kan ikke vises»). I hver tilstand måles:

- all synlig tekst, også felttekst, mot den faktiske bakgrunnen (4,5:1, eller 3:1 for stor tekst),
- kanten eller flaten til tekstfelt og knapper mot bakgrunnen utenfor (3:1),
- fokusringen til hvert element i Tab-rekkefølgen mot bakgrunnen den tegnes på (3:1).

Deaktiverte knapper måles, men er unntatt fra målene. Kort, banner og varselboks er
beholdere og måles bare til informasjon: informasjonen deres ligger i teksten, som måles.
Native avkrysningsboks og radioknapper kan ikke måles med `getComputedStyle`.

Testen feiler ved avvik eller ved et element som ikke kan måles. Med `-s` skrives
måletabellen ut (ingen filer skrives). Ingen KI-kall: mock-porten svarer lokalt.
Viewporten er 1024 px bred (UX-DR35).
"""

import json
import threading

import pytest
from demodata import lag_datamappe
from kontrast import (
    Maaling,
    fokusmaaling,
    komponentmaalinger,
    sammendrag,
    som_tabell,
    tekstmaalinger,
    unike,
)
from mockkilde import lag_rasvar, les_mockdata
from playwright.sync_api import expect

from app.core.feil import KIFeil

pytestmark = pytest.mark.browser

BREDDE = {"width": 1024, "height": 900}
CV = les_mockdata("fiktiv_cv.txt")
ANNONSE = les_mockdata("fiktiv_annonse.txt")
KREVDE_KOMPONENTER = [
    (".input-field", "tekstfelt"),
    (".knapp-primar", "primærknapp"),
    (".knapp-sekundar", "sekundærknapp"),
]
INFORMATIVE_KOMPONENTER = [
    (".test-option", "testkombinasjonskort (beholder for radioknappen)"),
    ("#demobanner", "demobanner (kant)"),
    (".alert-error", "varselboks (beholder)"),
    (".status-badge", "statusmerke (flate)"),
]
STUB_UTKLIPP = """() => {
  Object.defineProperty(navigator, "clipboard", { configurable: true, value: {
    writeText() { return Promise.resolve(); } } });
}"""


def svar_med_alle_statuser() -> str:
    """Dekket, ikke oppgitt, mangler og ett nedgradert krav med advarsel (som Story 1.4)."""
    data = json.loads(les_mockdata("analysesvar_med_utkast.json"))
    data["krav"][1]["kildehenvisning"] = "OPPDIKTET-SITAT Sertifisert revisor"
    return json.dumps(data, ensure_ascii=False)


class Maaler:
    def __init__(self, side):
        self.side = side
        self.alle: list[Maaling] = []

    def maal(self, tilstand: str, tab: bool = False) -> None:
        self.alle += tekstmaalinger(self.side, tilstand)
        self.alle += komponentmaalinger(self.side, tilstand, KREVDE_KOMPONENTER)
        for m in komponentmaalinger(self.side, tilstand, INFORMATIVE_KOMPONENTER):
            m.vurdering = "info" if m.vurdering in ("ok", "avvik") else m.vurdering
            self.alle.append(m)
        if tab:
            self.fokusrunde(tilstand)

    def fokusrunde(self, tilstand: str, maks: int = 40) -> None:
        """Tab gjennom siden fra toppen og måler fokusringen på hvert element."""
        self.side.evaluate("() => document.activeElement && document.activeElement.blur()")
        sett = set()
        for _ in range(maks):
            self.side.keyboard.press("Tab")
            m = fokusmaaling(self.side, tilstand + " (fokus)")
            if m is None:
                break
            noekkel = (m.element, m.eksempel)
            if noekkel in sett:
                break
            sett.add(noekkel)
            self.alle.append(m)

    def kontroller(self, tittel: str) -> None:
        rader = unike(self.alle)
        print(
            f"\n### {tittel}\n\n{sammendrag(rader)}\n\n#### Alle målinger\n\n{som_tabell(rader)}\n"
        )
        avvik = [m for m in rader if m.vurdering in ("avvik", "ikke målbar")]
        assert avvik == [], "\n" + som_tabell(avvik)


def fyll_og_bekreft(side, cv=CV, annonse=ANNONSE):
    side.get_by_label("CV-tekst").fill(cv)
    side.get_by_label("Annonsetekst").fill(annonse)
    side.get_by_label("Jeg har lest informasjonen").check()


def trykk(side, selektor: str) -> None:
    """Aktiverer en knapp med tastaturet, så fokus etterpå er tastaturfokus."""
    side.locator(selektor).focus()
    side.keyboard.press("Enter")


def test_kontrast_vanlig_modus(side, testserver):
    side.set_viewport_size(BREDDE)
    maaler = Maaler(side)
    side.goto(testserver.opphav + "/")
    side.evaluate(STUB_UTKLIPP)
    expect(side.locator("#cv")).to_be_visible()
    maaler.maal("S0 tom side", tab=True)

    # Feltfeil på begge felt, og tegntelleren over maks (rød).
    fyll_og_bekreft(side, cv="a" * 299, annonse="b" * 15_001)
    trykk(side, "#analyser")
    expect(side.locator("#annonse-feil")).to_be_visible()
    maaler.maal("S0a feltfeil")

    # Feil fra AI-tjenesten (E1) og ugyldig nøkkel (E2) i seksjon 1.
    fyll_og_bekreft(side)
    testserver.kilde.feil = KIFeil("tjenestefeil")
    trykk(side, "#analyser")
    expect(side.locator("#varsel")).to_be_visible()
    maaler.maal("E1 varselboks", tab=True)
    testserver.kilde.feil = KIFeil("ugyldig_nokkel")
    trykk(side, "#analyser")
    expect(side.locator("#gaa-til-demo")).to_be_visible()
    maaler.maal("E2 ugyldig nøkkel")
    trykk(side, "#lukk-varsel")

    # Første analyse: alle statuser, nedgradert krav, forslag og utkast. Fokus på seksjon 2.
    testserver.kilde.feil = None
    testserver.kilde.rasvar = lag_rasvar(svar_med_alle_statuser())
    trykk(side, "#analyser")
    expect(side.locator("#statuslinje")).to_have_text("Analysen er ferdig.")
    expect(side.locator(".kilde-advarsel")).to_have_count(1)
    fokus = fokusmaaling(side, "S1 første analyse (fokus etter analyse)")
    assert fokus is not None
    maaler.alle.append(fokus)
    maaler.maal("S1 resultater", tab=True)
    testserver.kilde.rasvar = None  # senere analyser: mockens standardsvar (uten utkast)

    # Under et kall: låste felt (stiplet kant), spinner og statuslinje.
    testserver.kilde.vent = threading.Event()
    trykk(side, "#analyser")
    expect(side.locator("#cv")).to_have_attribute("readonly", "")
    maaler.maal("S2 under kall")
    testserver.kilde.vent.set()
    expect(side.locator("#statuslinje")).not_to_have_text("")
    testserver.kilde.vent = None
    expect(side.locator("#cv")).not_to_have_attribute("readonly", "")

    # «Kopiert ✓» (2 s) og «Basert på forrige analyse».
    trykk(side, "#kopier")
    expect(side.locator("#kopier")).to_have_text("Kopiert ✓")
    maaler.maal("S3 kopiert")
    side.locator("#utkast").fill("Redigert utkast. " * 5)
    trykk(side, "#analyser")
    expect(side.locator("#utkast-merke")).to_be_visible()
    maaler.maal("S4 basert på forrige analyse")

    # Dialog før nytt utkast, så feil fra AI-tjenesten i seksjon 4.
    trykk(side, "#generer")
    expect(side.locator("#erstatt-dialog")).to_be_visible()
    maaler.maal("S5 dialog", tab=True)
    testserver.kilde.feil = KIFeil("tjenestefeil")
    trykk(side, "#erstatt")
    expect(side.locator("#varsel-utkast")).to_be_visible()
    maaler.maal("E1 varselboks i seksjon 4")

    maaler.kontroller("Vanlig modus (mock-port)")


def test_kontrast_demomodus_med_ekte_svar(demoside, demoserver):
    side = demoside
    side.set_viewport_size(BREDDE)
    maaler = Maaler(side)
    side.goto(demoserver.opphav + "/")
    expect(side.locator("#demobanner")).to_be_visible()
    maaler.maal("M0 demo uten valg", tab=True)

    side.locator('.test-option[data-id="T3"]').click()
    expect(side.locator("#cv")).not_to_have_value("")
    maaler.maal("M0 valgt T3 (låste felt)")

    trykk(side, "#vis-analyse")
    expect(side.locator("#metadata")).to_be_visible()
    maaler.maal("M1 lagret svar vist", tab=True)

    side.locator("#utkast").fill("Redigert utkast. " * 5)
    side.locator('.test-option[data-id="T5"]').click()
    trykk(side, "#vis-analyse")
    expect(side.locator("#erstatt-dialog")).to_be_visible()
    maaler.maal("M2 dialog ved bytte", tab=True)

    maaler.kontroller("Demomodus (ekte lagrede svar fra E1)")


@pytest.fixture
def demodatamappe(request, tmp_path):
    """Repoets egne data (`None`), eller med `indirect` en konstruert datamappe: T1–T5 er
    tomme plassholdere (ugyldige), og T6 mangler («Ikke tilgjengelig»)."""
    if getattr(request, "param", None) != "konstruert":
        return None
    return lag_datamappe(tmp_path, ("T1", "T2", "T3", "T4", "T5"))


@pytest.mark.parametrize("demodatamappe", ["konstruert"], indirect=True)
def test_kontrast_demomodus_feiltilstander(demoside, demoserver):
    side = demoside
    side.set_viewport_size(BREDDE)
    maaler = Maaler(side)
    side.goto(demoserver.opphav + "/")
    expect(side.locator(".test-option-status")).to_have_count(1)
    side.locator('.test-option[data-id="T6"]').click()
    expect(side.locator("#ingen-lagret strong")).to_be_visible()
    maaler.maal("M0 ikke tilgjengelig (T6)")

    side.locator('.test-option[data-id="T1"]').click()
    trykk(side, "#vis-analyse")
    expect(side.locator("#varsel strong")).to_contain_text("kan ikke vises")
    maaler.maal("M0 lagret svar kan ikke vises (T1)")

    maaler.kontroller("Demomodus, feiltilstander (konstruert datamappe)")


JS_OPPSETT = """() => {
  const b = document.documentElement.clientWidth;
  const utenfor = [...document.querySelectorAll('body *')].filter((el) => {
    if (!el.checkVisibility()) return false;
    const r = el.getBoundingClientRect();
    return r.width > 1 && (r.right > b + 0.5 || r.left < -0.5);
  }).map((el) => el.id || el.className || el.tagName);
  const avkuttet = [...document.querySelectorAll('button, .status-badge, label')]
    .filter((el) => el.checkVisibility() && el.scrollWidth > el.clientWidth + 1)
    .map((el) => el.id || el.textContent.trim().slice(0, 30));
  return {rulling: document.documentElement.scrollWidth > b, utenfor, avkuttet};
}"""


def kontroller_oppsett(side) -> None:
    resultat = side.evaluate(JS_OPPSETT)
    assert resultat == {"rulling": False, "utenfor": [], "avkuttet": []}, resultat


def test_oppsett_og_status_uten_bare_farge_ved_1024_px(side, testserver):
    """UX-DR35: ved 1024 px står feltene side om side, uten vannrett rulling og uten
    avkuttede knapper eller merker. NFR-20: status har tekst og symbol, ikke bare farge."""
    side.set_viewport_size(BREDDE)
    side.goto(testserver.opphav + "/")
    cv, annonse = side.locator("#cv").bounding_box(), side.locator("#annonse").bounding_box()
    assert abs(cv["y"] - annonse["y"]) < 1 and cv["x"] < annonse["x"]
    kontroller_oppsett(side)

    testserver.kilde.rasvar = lag_rasvar(svar_med_alle_statuser())
    fyll_og_bekreft(side)
    trykk(side, "#analyser")
    expect(side.locator("#statuslinje")).to_have_text("Analysen er ferdig.")
    kontroller_oppsett(side)
    merker = side.locator("#kravgrupper .status-badge").all_inner_texts()
    assert set(merker) == {"✓ Dekket", "? Ikke oppgitt", "✕ Mangler"}
    # Statusforklaringen over tabellen bruker de samme merkene med tekst.
    expect(side.locator("#statusforklaring")).to_contain_text("Dekket")
    expect(side.locator(".kilde-advarsel")).to_contain_text("⚠ Kildehenvisningen")
    # Feltfeil har tekst og varseltegn i tillegg til rød kant.
    fyll_og_bekreft(side, cv="a" * 299)
    trykk(side, "#analyser")
    expect(side.locator("#cv-feil")).to_contain_text("CV-teksten er for kort")
    tegn = side.locator("#cv-feil").evaluate("e => getComputedStyle(e, '::before').content")
    assert "⚠" in tegn
    kontroller_oppsett(side)


def test_oppsett_i_demomodus_ved_1024_px(demoside, demoserver):
    side = demoside
    side.set_viewport_size(BREDDE)
    side.goto(demoserver.opphav + "/")
    expect(side.locator(".test-option")).to_have_count(6)
    # Radiogruppen er 3 × 2.
    topper = [round(b["y"]) for b in (o.bounding_box() for o in side.locator(".test-option").all())]
    assert topper[0] == topper[1] == topper[2] < topper[3] == topper[4] == topper[5], topper
    kontroller_oppsett(side)
    side.locator('.test-option[data-id="T6"]').click()
    trykk(side, "#vis-analyse")
    expect(side.locator("#metadata")).to_contain_text("Lagret svar, ikke fasit.")
    kontroller_oppsett(side)
