"""Automatisk tastaturgjennomgang av UJ-1 og UJ-2 (Story 5.2, NFR-20, UX-DR31).

All betjening skjer med tastaturet: Tab, Shift+Tab, mellomrom, Enter, piltaster og Esc.
Tekst settes inn med `insert_text`, slik en innliming gjør. Ingen klikk med mus.
Ved hvert fokusstopp kontrolleres det at fokus er synlig (`:focus-visible` og en
fokusring som ikke er `none`). Tab-rekkefølgen kontrolleres mot DOM-rekkefølgen og den
visuelle leserekkefølgen, og Shift+Tab mot omvendt rekkefølge.

Dette er en automatisk kontroll i Chromium. Den erstatter ikke den manuelle
gjennomgangen i kontrolldokumentet, og den sier ingenting om skjermlesere.
Ingen KI-kall: mock-porten svarer lokalt, og demomodus bruker lagrede svar.
"""

import pytest
from mockkilde import les_mockdata
from playwright.sync_api import expect

from app.core.feil import KIFeil

pytestmark = pytest.mark.browser

BREDDE = {"width": 1024, "height": 900}
CV = les_mockdata("fiktiv_cv.txt")
ANNONSE = les_mockdata("fiktiv_annonse.txt")

JS_AKTIV = """() => {
  const el = document.activeElement;
  if (!el || el === document.body) return null;
  const cs = getComputedStyle(el);
  const r = el.getBoundingClientRect();
  return {id: el.id || (el.name ? el.name + ':' + el.value : el.tagName.toLowerCase()),
          synlig: el.matches(':focus-visible') && cs.outlineStyle !== 'none'
                  && parseFloat(cs.outlineWidth) >= 2,
          topp: r.top + window.scrollY, venstre: r.left};
}"""
JS_FOR = """([a, b]) => {
  const finn = (s) => document.getElementById(s) ||
    document.querySelector(`input[name="${s.split(':')[0]}"][value="${s.split(':')[1]}"]`);
  return !!(finn(a).compareDocumentPosition(finn(b)) & Node.DOCUMENT_POSITION_FOLLOWING);
}"""


JS_FOKUSER = """(s) => (document.getElementById(s) ||
  document.querySelector(`input[name="${s.split(':')[0]}"][value="${s.split(':')[1]}"]`)).focus()"""


def aktiv(side) -> dict | None:
    return side.evaluate(JS_AKTIV)


def aktiv_id(side) -> str | None:
    a = aktiv(side)
    return None if a is None else a["id"]


def tast(side, tast_: str) -> dict:
    """Trykker en tast og krever synlig fokus etterpå."""
    side.keyboard.press(tast_)
    a = aktiv(side)
    assert a is not None, f"fokus forsvant etter {tast_}"
    assert a["synlig"], f"fokus på {a['id']} er ikke synlig etter {tast_}"
    return a


def tab_til(side, maal: str, baklengs: bool = False, maks: int = 30) -> None:
    """Tab (eller Shift+Tab) til `maal`. Forbi første eller siste element går fokus ut av
    siden, til nettleserens eget grensesnitt, og derfra inn igjen; det er normalt."""
    for _ in range(maks):
        a = aktiv(side)
        if a is not None:
            assert a["synlig"], f"fokus på {a['id']} er ikke synlig"
            if a["id"] == maal:
                return
        side.keyboard.press("Shift+Tab" if baklengs else "Tab")
    pytest.fail(f"nådde ikke {maal} med {'Shift+Tab' if baklengs else 'Tab'}")


def fokus_er(side, maal: str) -> None:
    try:
        expect(side.locator(f"#{maal}")).to_be_focused(timeout=3000)
    except AssertionError:
        pytest.fail(f"fokus skulle vært på {maal}, men står på {aktiv_id(side)}")
    a = aktiv(side)
    assert a is not None and a["synlig"], f"fokus på {maal} er ikke synlig"


def tab_rekkefolge(side, maks: int = 40) -> list[dict]:
    """Alle Tab-stopp fra toppen av siden til fokus går ut av siden eller gjentas."""
    side.evaluate("() => document.activeElement && document.activeElement.blur()")
    stopp, sett = [], set()
    for _ in range(maks):
        side.keyboard.press("Tab")
        a = aktiv(side)
        if a is None or a["id"] in sett:
            break
        assert a["synlig"], f"fokus på {a['id']} er ikke synlig"
        sett.add(a["id"])
        stopp.append(a)
    return stopp


def esc_lukker_dialogen(side) -> None:
    """Esc = «Behold». Ingen ventetid: en dialog som åpnes straks etterpå, skal bli stående
    (regresjonstest for funnet i Story 5.2: `test_dialog_som_apnes_straks_etter_lukking...`)."""
    side.keyboard.press("Escape")
    expect(side.locator("#erstatt-dialog")).to_be_hidden()


def kontroller_rekkefolge(side, stopp: list[dict]) -> None:
    """DOM-rekkefølge, leserekkefølge (ned, og mot høyre på samme linje) og Shift+Tab."""
    assert len(stopp) >= 2
    for a, b in zip(stopp, stopp[1:], strict=False):
        assert side.evaluate(JS_FOR, [a["id"], b["id"]]), f"{b['id']} står før {a['id']} i DOM"
        samme_linje = abs(a["topp"] - b["topp"]) < 8
        assert b["topp"] > a["topp"] or (samme_linje and b["venstre"] > a["venstre"]), (
            f"{b['id']} ligger visuelt før {a['id']}"
        )
    # Shift+Tab fra siste stopp går samme vei tilbake. Etter siste Tab har fokus forlatt
    # siden, så fokus settes på siste stopp først.
    side.evaluate(JS_FOKUSER, stopp[-1]["id"])
    bakover = [stopp[-1]["id"]]
    for _ in range(len(stopp) - 1):
        bakover.append(tast(side, "Shift+Tab")["id"])
    assert bakover == [a["id"] for a in reversed(stopp)]


def test_uj1_vanlig_modus_bare_med_tastatur(side, testserver):
    side.set_viewport_size(BREDDE)
    side.goto(testserver.opphav + "/")
    side.evaluate(
        """() => Object.defineProperty(navigator, "clipboard", { configurable: true,
             value: { writeText() { return Promise.resolve(); } } })"""
    )
    expect(side.locator("#cv")).to_be_visible()

    # S0: Tab-rekkefølgen på tom side.
    kontroller_rekkefolge(side, tab_rekkefolge(side))
    side.evaluate("() => document.activeElement.blur()")

    # Lim inn, bekreft med mellomrom, analyser med Enter.
    tab_til(side, "cv")
    side.keyboard.insert_text(CV)
    tast(side, "Tab")
    fokus_er(side, "annonse")
    side.keyboard.insert_text(ANNONSE)
    tast(side, "Tab")
    fokus_er(side, "bekreftet")
    tast(side, "Space")
    expect(side.locator("#bekreftet")).to_be_checked()
    tast(side, "Tab")
    fokus_er(side, "analyser")
    side.keyboard.press("Enter")
    expect(side.locator("#statuslinje")).to_have_text("Analysen er ferdig.")
    # Første analyse: fokus til «2 Kravanalyse».
    fokus_er(side, "kravanalyse-overskrift")

    # Resultattilstanden: Tab-rekkefølge og Shift+Tab.
    kontroller_rekkefolge(side, tab_rekkefolge(side))

    # Kopier med Enter, rediger utkastet, og åpne dialogen med Enter på «Generer».
    side.locator("#kravanalyse-overskrift").focus()
    tab_til(side, "kopier")
    side.keyboard.press("Enter")
    expect(side.locator("#kopier")).to_have_text("Kopiert ✓")
    tab_til(side, "utkast")
    side.keyboard.press("End")
    side.keyboard.type(" Endret.")
    endret = side.locator("#utkast").input_value()
    assert endret.endswith(" Endret.")
    tab_til(side, "generer", baklengs=True)
    side.keyboard.press("Enter")
    expect(side.locator("#erstatt-dialog")).to_be_visible()
    fokus_er(side, "behold")
    # Fokus holdes i dialogen begge veier.
    tast(side, "Tab")
    fokus_er(side, "erstatt")
    tast(side, "Tab")
    fokus_er(side, "behold")
    tast(side, "Shift+Tab")
    fokus_er(side, "erstatt")
    # Esc = «Behold»: dialogen lukkes, utkastet er uendret, fokus tilbake på «Generer».
    esc_lukker_dialogen(side)
    fokus_er(side, "generer")
    expect(side.locator("#utkast")).to_have_value(endret)

    # «Erstatt» med mellomrom gir nytt utkast.
    side.keyboard.press("Enter")
    expect(side.locator("#erstatt-dialog")).to_be_visible()
    tast(side, "Tab")
    fokus_er(side, "erstatt")
    side.keyboard.press("Space")
    expect(side.locator("#erstatt-dialog")).to_be_hidden()
    expect(side.locator("#utkast")).not_to_have_value(endret)
    assert aktiv(side) is not None, "fokus falt til <body> etter nytt utkast"
    # Én analyse og ett nytt utkast; Esc («Behold») ga ikke noe kall.
    assert ["krav" in k for k in testserver.kilde.kall] == [False, True]


def test_uj1_fokus_ved_feltfeil_og_feil_fra_ai_tjenesten(side, testserver):
    side.set_viewport_size(BREDDE)
    side.goto(testserver.opphav + "/")
    expect(side.locator("#cv")).to_be_visible()

    # Feltfeil: fokus til første felt med feil.
    tab_til(side, "cv")
    side.keyboard.insert_text("a" * 299)
    tast(side, "Tab")
    side.keyboard.insert_text("b" * 199)
    tast(side, "Tab")
    tast(side, "Space")
    tast(side, "Tab")
    fokus_er(side, "analyser")
    side.keyboard.press("Enter")
    expect(side.locator("#cv-feil")).to_be_visible()
    fokus_er(side, "cv")
    assert testserver.kilde.kall == []

    # Rett tekstene, og få en feil fra AI-tjenesten: fokus til varselboksen.
    side.keyboard.press("ControlOrMeta+a")
    side.keyboard.insert_text(CV)
    tast(side, "Tab")
    side.keyboard.press("ControlOrMeta+a")
    side.keyboard.insert_text(ANNONSE)
    testserver.kilde.feil = KIFeil("tjenestefeil")
    tab_til(side, "analyser")
    side.keyboard.press("Enter")
    expect(side.locator("#varsel")).to_be_visible()
    fokus_er(side, "varsel")
    # Knappene i varselboksen nås med Tab; «Lukk» med Enter gir fokus til «Analyser».
    tast(side, "Tab")
    fokus_er(side, "prov-igjen")
    tab_til(side, "lukk-varsel")
    side.keyboard.press("Enter")
    expect(side.locator("#varsel")).to_be_hidden()
    fokus_er(side, "analyser")

    # Ugyldig nøkkel (E2): «Gå til demomodus» nås og velges med tastaturet.
    testserver.kilde.feil = KIFeil("ugyldig_nokkel")
    side.keyboard.press("Enter")
    expect(side.locator("#gaa-til-demo")).to_be_visible()
    fokus_er(side, "varsel")
    tab_til(side, "gaa-til-demo")
    side.keyboard.press("Enter")
    expect(side.locator("#demobanner")).to_be_visible()
    assert aktiv(side) is not None, "fokus falt til <body> etter bytte til demomodus"


def test_uj2_demomodus_bare_med_tastatur(demoside, demoserver):
    side = demoside
    side.set_viewport_size(BREDDE)
    side.goto(demoserver.opphav + "/")
    expect(side.locator("#demobanner")).to_be_visible()

    # M0: Tab-rekkefølgen; radiogruppen er ett Tab-stopp.
    stopp = tab_rekkefolge(side)
    assert sum(1 for s in stopp if s["id"].startswith("testkombinasjon")) <= 1, stopp
    side.evaluate("() => document.activeElement.blur()")

    # Første Tab-stopp i gruppen; piltaster velger, Tab går videre til «Vis analyse».
    tast(side, "Tab")
    while not aktiv_id(side).startswith(("T", "testkombinasjon")):
        tast(side, "Tab")
    tast(side, "Space")
    tast(side, "ArrowRight")
    tast(side, "ArrowRight")
    expect(side.locator('.test-option[data-id="T3"] input')).to_be_checked()
    tab_til(side, "vis-analyse")
    side.keyboard.press("Enter")
    expect(side.locator("#metadata")).to_contain_text("T3")
    fokus_er(side, "kravanalyse-overskrift")
    kontroller_rekkefolge(side, tab_rekkefolge(side))

    # Rediger utkastet, velg T4 med piltast, og «Vis analyse» åpner dialogen.
    side.locator("#kravanalyse-overskrift").focus()
    tab_til(side, "utkast")
    side.keyboard.press("End")
    side.keyboard.type(" Endret.")
    # «Vis analyse» er deaktivert mens T3 vises, så Shift+Tab går rett til valgt radioknapp.
    tab_til(side, "testkombinasjon-T3", baklengs=True)
    tast(side, "ArrowRight")
    expect(side.locator('.test-option[data-id="T4"] input')).to_be_checked()
    tab_til(side, "vis-analyse")
    side.keyboard.press("Enter")
    expect(side.locator("#erstatt-dialog")).to_be_visible()
    fokus_er(side, "behold")
    # Esc = «Behold»: valget går tilbake til T3, fokus til valgt radioknapp.
    esc_lukker_dialogen(side)
    expect(side.locator('.test-option[data-id="T3"] input')).to_be_checked()
    expect(side.locator('.test-option[data-id="T3"] input')).to_be_focused()

    # Velg T4 igjen og erstatt med Enter.
    tast(side, "ArrowRight")
    tab_til(side, "vis-analyse")
    side.keyboard.press("Enter")
    expect(side.locator("#erstatt-dialog")).to_be_visible()
    tast(side, "Tab")
    fokus_er(side, "erstatt")
    side.keyboard.press("Enter")
    expect(side.locator("#metadata")).to_contain_text("T4")
    fokus_er(side, "kravanalyse-overskrift")


def test_dialog_som_apnes_straks_etter_lukking_blir_staende(side, testserver):
    """Regresjonstest (funn i Story 5.2, rettet i `web/js/main.js`): en `close`-hendelse
    fra forrige lukking skal ikke lukke en dialog som er åpnet på nytt. «Behold» og ny
    «Generer» i samme oppgave gjør kappløpet deterministisk. Med Esc og
    Enter fra tastaturet skjer det samme når Enter kommer før den forsinkede
    `close`-hendelsen (målt: omtrent 6–9 ms etter Esc i Chromium)."""
    side.goto(testserver.opphav + "/")
    side.get_by_label("CV-tekst").fill(CV)
    side.get_by_label("Annonsetekst").fill(ANNONSE)
    side.get_by_label("Jeg har lest informasjonen").check()
    side.locator("#analyser").focus()
    side.keyboard.press("Enter")
    expect(side.locator("#statuslinje")).to_have_text("Analysen er ferdig.")
    side.locator("#utkast").focus()
    side.keyboard.type(" Endret.")
    side.locator("#generer").focus()
    side.keyboard.press("Enter")
    expect(side.locator("#erstatt-dialog")).to_be_visible()
    side.evaluate(
        """() => { document.getElementById("behold").click();
                   document.getElementById("generer").click(); }"""
    )
    side.evaluate("() => new Promise((ok) => setTimeout(ok, 100))")  # la close-hendelsen komme
    assert side.evaluate("() => document.getElementById('erstatt-dialog').open")
