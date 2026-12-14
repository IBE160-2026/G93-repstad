"""Kontrastmåling for Story 5.2 (NFR-20, UX-DR32).

Måler kontrasten i den rendrede appen med WCAG-formelen for relativ luminans, på de
fargene nettleseren faktisk har beregnet (`getComputedStyle`). Gjennomsiktige farger
legges sammen med bakgrunnslagene under (alfa-blanding i sRGB, slik nettleseren gjør),
helt ned til første ugjennomsiktige lag, eller til hvitt lerret hvis ingen lag er
ugjennomsiktige.

Elementer der metoden ikke er pålitelig, merkes i stedet for å gi et tall som kan være feil:
- bakgrunnsbilde eller gradient,
- `opacity` under 1, `filter` eller `mix-blend-mode` på elementet eller et lag over
  den ugjennomsiktige bakgrunnen,
- absolutt eller fast posisjonering før en ugjennomsiktig bakgrunn er nådd, fordi
  elementet da kan ligge over noe annet enn foreldrene sine i DOM-en,
- fargeformater som ikke er `rgb()`/`rgba()`.

Native kontroller (avkrysningsboks og radioknapper) tegnes av nettleseren selv. Fargene
deres finnes ikke i `getComputedStyle`, så de kan ikke måles her (se kontrolldokumentet).

Grenseverdiene er designmålene i NFR-20: 4,5:1 for vanlig tekst, 3:1 for stor tekst
(≥ 24 px, eller ≥ 18,66 px og fet) og for UI-komponenter. Modulen sier ingenting om
samsvar med WCAG 2.1 AA.
"""

import re
from dataclasses import dataclass, field, replace

TEKSTGRENSE = 4.5
STOR_TEKST_GRENSE = 3.0
KOMPONENTGRENSE = 3.0
HVIT = (255.0, 255.0, 255.0, 1.0)

_RGB = re.compile(r"^rgba?\(\s*([^)]*)\)$")


def tolk_farge(verdi: str) -> tuple[float, float, float, float] | None:
    """`rgb(r, g, b)` eller `rgba(r, g, b, a)` (også med mellomrom og `/`). Ellers `None`."""
    treff = _RGB.match(verdi.strip())
    if not treff:
        return None
    deler = [d for d in re.split(r"[\s,/]+", treff.group(1)) if d]
    if len(deler) not in (3, 4):
        return None
    try:
        tall = [float(d.rstrip("%")) for d in deler]
    except ValueError:
        return None
    if len(deler) == 4 and deler[3].endswith("%"):
        tall[3] /= 100
    return (tall[0], tall[1], tall[2], tall[3] if len(tall) == 4 else 1.0)


def bland(over: tuple, under: tuple) -> tuple[float, float, float, float]:
    """Legger `over` (med alfa) oppå en ugjennomsiktig `under`."""
    a = over[3]
    return (*(a * o + (1 - a) * u for o, u in zip(over[:3], under[:3], strict=True)), 1.0)


def flat_bakgrunn(lag: list[tuple]) -> tuple[float, float, float, float]:
    """`lag` står fra elementet og utover. Blander fra lerretet (hvitt) og innover."""
    resultat = HVIT
    for farge in reversed(lag):
        resultat = bland(farge, resultat)
    return resultat


def _kanal(c: float) -> float:
    c /= 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def luminans(farge: tuple) -> float:
    r, g, b = (_kanal(c) for c in farge[:3])
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def forhold(a: tuple, b: tuple) -> float:
    la, lb = sorted((luminans(a), luminans(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def heks(farge: tuple) -> str:
    return "#" + "".join(f"{round(c):02X}" for c in farge[:3])


def er_stor_tekst(storrelse_px: float, vekt: int) -> bool:
    return storrelse_px >= 24 or (storrelse_px >= 18.66 and vekt >= 700)


@dataclass
class Maaling:
    tilstand: str
    element: str
    eksempel: str
    forgrunn: str
    bakgrunn: str
    forhold: float | None
    grense: float
    vurdering: str  # "ok", "avvik", "unntatt" eller "ikke målbar"
    merknad: str = ""
    noekkel: tuple = field(default=(), repr=False)


# Lagene fra elementet og utover, til og med første ugjennomsiktige bakgrunn.
JS_FELLES = r"""
const lagFor = (el) => {
  const lag = [], flagg = [];
  for (let n = el; n && n.nodeType === 1; n = n.parentElement) {
    const cs = getComputedStyle(n);
    if (cs.backgroundImage !== 'none') flagg.push('bakgrunnsbilde');
    if (parseFloat(cs.opacity) < 1) flagg.push('opacity');
    if (cs.filter !== 'none' || cs.mixBlendMode !== 'normal') flagg.push('filter');
    lag.push(cs.backgroundColor);
    const m = cs.backgroundColor.match(/rgba?\(([^)]*)\)/);
    const deler = m ? m[1].split(/[\s,\/]+/).filter(Boolean) : [];
    const alfa = deler.length === 4 ? parseFloat(deler[3]) : (m ? 1 : 0);
    if (alfa >= 1) break;
    const posisjon = cs.position;
    if (n !== el && (posisjon === 'absolute' || posisjon === 'fixed')) flagg.push('posisjonert');
  }
  // `opacity` og `filter` over den ugjennomsiktige bakgrunnen virker også på hele gruppen.
  for (let n = el.parentElement; n && n.nodeType === 1; n = n.parentElement) {
    const cs = getComputedStyle(n);
    if (parseFloat(cs.opacity) < 1) flagg.push('opacity');
    if (cs.filter !== 'none' || cs.mixBlendMode !== 'normal') flagg.push('filter');
  }
  return {lag, flagg};
};
const beskriv = (el) => {
  let s = el.tagName.toLowerCase();
  if (el.id) s += '#' + el.id;
  const klasser = [...el.classList].slice(0, 2);
  if (klasser.length) s += '.' + klasser.join('.');
  return s;
};
const synlig = (el) => {
  if (!el.checkVisibility({opacityProperty: true, visibilityProperty: true})) return false;
  const r = el.getBoundingClientRect();
  return r.width > 1 && r.height > 1;
};
"""

JS_TEKST = (
    "() => {"
    + JS_FELLES
    + r"""
  const ut = [];
  for (const el of document.querySelectorAll('body *')) {
    if (!synlig(el)) continue;
    const egen = [...el.childNodes].filter(n => n.nodeType === 3).map(n => n.data).join('').trim();
    const cs = getComputedStyle(el);
    const felles = {element: beskriv(el), storrelse: parseFloat(cs.fontSize),
                    vekt: parseInt(cs.fontWeight, 10), deaktivert: el.closest(':disabled') !== null,
                    ...lagFor(el)};
    if (egen) ut.push({...felles, eksempel: egen.slice(0, 40), farge: cs.color, type: 'tekst'});
    if ((el.tagName === 'TEXTAREA' || el.tagName === 'INPUT') && el.type !== 'checkbox'
        && el.type !== 'radio') {
      if (el.value) ut.push({...felles, eksempel: el.value.trim().slice(0, 40), farge: cs.color,
                             type: 'felttekst'});
      else if (el.placeholder) ut.push({...felles, eksempel: el.placeholder.slice(0, 40),
                             farge: getComputedStyle(el, '::placeholder').color,
                             type: 'plassholder'});
    }
  }
  return ut;
}"""
)

# Kanten (og flaten) til utvalgte komponenter, mot bakgrunnen utenfor elementet.
JS_KOMPONENTER = (
    "(selektorer) => {"
    + JS_FELLES
    + r"""
  const ut = [];
  for (const [selektor, rolle] of selektorer) {
    for (const el of document.querySelectorAll(selektor)) {
      if (!synlig(el)) continue;
      const cs = getComputedStyle(el);
      // Første side med tegnet kant (f.eks. bare underkanten på demobanneret).
      const side = ['Top', 'Right', 'Bottom', 'Left'].find(
        s => cs[`border${s}Style`] !== 'none' && parseFloat(cs[`border${s}Width`]) > 0) || 'Top';
      ut.push({element: beskriv(el), rolle, kant: cs[`border${side}Color`],
               kantstil: cs[`border${side}Style`], kantbredde: parseFloat(cs[`border${side}Width`]),
               flate: cs.backgroundColor,
               deaktivert: el.matches(':disabled'), utenfor: lagFor(el.parentElement)});
    }
  }
  return ut;
}"""
)

# Fokusringen til elementet som har fokus, mot bakgrunnen ringen tegnes på (utenfor elementet,
# `outline-offset: 2px`).
JS_FOKUS = (
    "() => {"
    + JS_FELLES
    + r"""
  const el = document.activeElement;
  if (!el || el === document.body) return null;
  const cs = getComputedStyle(el);
  return {element: beskriv(el), tekst: (el.innerText || el.value || '').trim().slice(0, 40),
          fokusSynlig: el.matches(':focus-visible'), stil: cs.outlineStyle,
          bredde: parseFloat(cs.outlineWidth), farge: cs.outlineColor,
          utenfor: lagFor(el.parentElement)};
}"""
)


def _bakgrunn(lag: list[str]) -> tuple | None:
    tolket = [tolk_farge(v) for v in lag]
    if any(t is None for t in tolket):
        return None
    return flat_bakgrunn(tolket)


def tekstmaalinger(side, tilstand: str) -> list[Maaling]:
    ut = []
    for r in side.evaluate(JS_TEKST):
        stor = er_stor_tekst(r["storrelse"], r["vekt"])
        grense = STOR_TEKST_GRENSE if stor else TEKSTGRENSE
        bakgrunn = _bakgrunn(r["lag"])
        forgrunn = tolk_farge(r["farge"])
        noekkel = (tilstand, r["element"], r["type"], r["farge"], tuple(r["lag"]), stor)
        if r["flagg"] or bakgrunn is None or forgrunn is None:
            merknad = ", ".join(sorted(set(r["flagg"]))) or "ukjent fargeformat"
            ut.append(
                Maaling(
                    tilstand,
                    r["element"],
                    r["eksempel"],
                    r["farge"],
                    "?",
                    None,
                    grense,
                    "ikke målbar",
                    merknad,
                    noekkel,
                )
            )
            continue
        forgrunn = bland(forgrunn, bakgrunn)
        verdi = forhold(forgrunn, bakgrunn)
        merknad = r["type"] if r["type"] != "tekst" else ""
        if stor:
            merknad = (merknad + " stor tekst").strip()
        if r["deaktivert"]:
            vurdering = "unntatt"
            merknad = (merknad + " deaktivert").strip()
        else:
            vurdering = "ok" if verdi >= grense else "avvik"
        ut.append(
            Maaling(
                tilstand,
                r["element"],
                r["eksempel"],
                heks(forgrunn),
                heks(bakgrunn),
                verdi,
                grense,
                vurdering,
                merknad,
                noekkel,
            )
        )
    return ut


def komponentmaalinger(side, tilstand: str, selektorer: list[tuple[str, str]]) -> list[Maaling]:
    """UI-komponent: kanten mot bakgrunnen utenfor, eller flaten mot den, må nå 3:1."""
    ut = []
    for r in side.evaluate(JS_KOMPONENTER, selektorer):
        utenfor = _bakgrunn(r["utenfor"]["lag"])
        kant, flate = tolk_farge(r["kant"]), tolk_farge(r["flate"])
        noekkel = (tilstand, r["element"], r["rolle"], r["kant"], r["flate"])
        if r["utenfor"]["flagg"] or utenfor is None or kant is None or flate is None:
            ut.append(
                Maaling(
                    tilstand,
                    r["element"],
                    r["rolle"],
                    r["kant"],
                    "?",
                    None,
                    KOMPONENTGRENSE,
                    "ikke målbar",
                    ", ".join(r["utenfor"]["flagg"]) or "ukjent fargeformat",
                    noekkel,
                )
            )
            continue
        flate_flat = bland(flate, utenfor)
        kant_verdi = (
            forhold(bland(kant, utenfor), utenfor)
            if r["kantstil"] != "none" and r["kantbredde"] > 0
            else 1.0
        )
        flate_verdi = forhold(flate_flat, utenfor)
        if kant_verdi >= flate_verdi:
            verdi, forgrunn, merknad = kant_verdi, heks(bland(kant, utenfor)), "kant"
        else:
            verdi, forgrunn, merknad = flate_verdi, heks(flate_flat), "flate"
        merknad += f" {r['kantstil']} {r['kantbredde']:g}px" if merknad == "kant" else ""
        if r["deaktivert"]:
            vurdering, merknad = "unntatt", merknad + " deaktivert"
        else:
            vurdering = "ok" if verdi >= KOMPONENTGRENSE else "avvik"
        ut.append(
            Maaling(
                tilstand,
                r["element"],
                r["rolle"],
                forgrunn,
                heks(utenfor),
                verdi,
                KOMPONENTGRENSE,
                vurdering,
                merknad,
                noekkel,
            )
        )
    return ut


def fokusmaaling(side, tilstand: str) -> Maaling | None:
    r = side.evaluate(JS_FOKUS)
    if r is None:
        return None
    utenfor = _bakgrunn(r["utenfor"]["lag"])
    ring = tolk_farge(r["farge"])
    noekkel = (tilstand, r["element"], "fokus", r["farge"], tuple(r["utenfor"]["lag"]))
    if r["stil"] == "none" or r["bredde"] < 1 or not r["fokusSynlig"]:
        return Maaling(
            tilstand,
            r["element"],
            r["tekst"],
            r["farge"],
            "?",
            0.0,
            KOMPONENTGRENSE,
            "avvik",
            f"ingen synlig ring ({r['stil']})",
            noekkel,
        )
    if r["utenfor"]["flagg"] or utenfor is None or ring is None:
        return Maaling(
            tilstand,
            r["element"],
            r["tekst"],
            r["farge"],
            "?",
            None,
            KOMPONENTGRENSE,
            "ikke målbar",
            ", ".join(r["utenfor"]["flagg"]),
            noekkel,
        )
    ring = bland(ring, utenfor)
    verdi = forhold(ring, utenfor)
    return Maaling(
        tilstand,
        r["element"],
        r["tekst"],
        heks(ring),
        heks(utenfor),
        verdi,
        KOMPONENTGRENSE,
        "ok" if verdi >= KOMPONENTGRENSE else "avvik",
        f"fokusring {r['stil']} {r['bredde']:g}px",
        noekkel,
    )


def unike(maalinger: list[Maaling]) -> list[Maaling]:
    """Én rad per element, farge og bakgrunn i hver tilstand (f.eks. mange like kravrader)."""
    sett, ut = set(), []
    for m in maalinger:
        if m.noekkel not in sett:
            sett.add(m.noekkel)
            ut.append(m)
    return ut


def som_tabell(maalinger: list[Maaling]) -> str:
    linjer = [
        "| Tilstand | Element | Eksempel | Forgrunn | Bakgrunn | Forhold | Grense | Resultat "
        "| Merknad |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for m in maalinger:
        verdi = "–" if m.forhold is None else f"{m.forhold:.2f}:1".replace(".", ",")
        grense = f"{m.grense:g}:1".replace(".", ",")
        eksempel = m.eksempel.replace("|", "\\|").replace("\n", " ")
        linjer.append(
            f"| {m.tilstand} | `{m.element}` | {eksempel} | {m.forgrunn} | {m.bakgrunn} | {verdi} "
            f"| {grense} | {m.vurdering} | {m.merknad} |"
        )
    return "\n".join(linjer)


def sammendrag(maalinger: list[Maaling]) -> str:
    """Slår sammen like målinger (element, farger, grense, resultat) på tvers av tilstandene,
    med laveste forhold og antall tilstander. Sortert med lavest margin over grensen først."""
    grupper: dict[tuple, list[Maaling]] = {}
    for m in maalinger:
        tilstand = m.tilstand.removesuffix(" (fokus)")
        art = "fokusring" if m.tilstand.endswith("(fokus)") else (m.merknad or "tekst")
        noekkel = (m.element, art, m.forgrunn, m.bakgrunn, m.grense, m.vurdering)
        grupper.setdefault(noekkel, []).append(replace(m, tilstand=tilstand))
    linjer = [
        "| Element | Art | Eksempel | Forgrunn | Bakgrunn | Laveste forhold | Grense | Resultat "
        "| Tilstander |",
        "|---|---|---|---|---|---|---|---|---|",
    ]

    def margin(par):
        verdier = [m.forhold for m in par[1] if m.forhold is not None]
        return (min(verdier) / par[0][4]) if verdier else 0.0

    for (element, art, forgrunn, bakgrunn, grense, vurdering), rader in sorted(
        grupper.items(), key=margin
    ):
        verdier = [m.forhold for m in rader if m.forhold is not None]
        laveste = f"{min(verdier):.2f}:1".replace(".", ",") if verdier else "–"
        tilstander = sorted({m.tilstand for m in rader})
        eksempel = rader[0].eksempel.replace("|", "\\|").replace("\n", " ")[:30]
        grensetekst = f"{grense:g}:1".replace(".", ",")
        linjer.append(
            f"| `{element}` | {art} | {eksempel} | {forgrunn} | {bakgrunn} | {laveste} "
            f"| {grensetekst} | {vurdering} | {len(tilstander)} |"
        )
    return "\n".join(linjer)
