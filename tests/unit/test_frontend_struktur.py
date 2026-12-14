"""Statisk kontroll av frontendstrukturen (AD-18).

Tekstsøk, ikke full JavaScript-analyse: den fanger direkte bruk av `fetch` og
eksport av annet enn funksjoner fra `state.js`, men ikke for eksempel `fetch`
hentet indirekte via `window["fe" + "tch"]`. Søket etter forbudte API-er (Story 1.8)
har samme begrensning.
"""

import re
from pathlib import Path

import pytest

PROSJEKTROT = Path(__file__).resolve().parents[2]
JS = PROSJEKTROT / "web" / "js"


def js_filer() -> list[Path]:
    return sorted(JS.rglob("*.js"))


def test_fetch_finnes_bare_i_api_js():
    med_fetch = [
        f.relative_to(JS).as_posix()
        for f in js_filer()
        if re.search(r"\bfetch\b", f.read_text(encoding="utf-8"))
    ]
    assert med_fetch == ["api.js"]


def test_state_js_eksporterer_bare_funksjoner():
    kilde = (JS / "state.js").read_text(encoding="utf-8")
    eksporter = re.findall(r"^export\s+(?:async\s+)?(\w+)", kilde, flags=re.MULTILINE)
    assert eksporter, "fant ingen eksporter i state.js"
    assert set(eksporter) == {"function"}
    assert not re.search(r"^export\s*[{*]", kilde, flags=re.MULTILINE)
    assert not re.search(r"^export\s+default", kilde, flags=re.MULTILINE)


FORBUDTE_JS = {
    "innerHTML": r"\binnerHTML\b",
    "outerHTML": r"\bouterHTML\b",
    "insertAdjacentHTML": r"\binsertAdjacentHTML\b",
    "document.write": r"\bdocument\s*\.\s*write",
    "console": r"\bconsole\s*[.\[]",
    "localStorage": r"\blocalStorage\b",
    "sessionStorage": r"\bsessionStorage\b",
    "indexedDB": r"\bindexedDB\b",
    "cookie": r"\.cookie\b",
    "eval": r"\beval\s*\(",
    "new Function": r"\bnew\s+Function\b",
    "setAttribute on*": r"setAttribute\(\s*[\"']on",
}


def test_ingen_forbudte_api_er_i_web_js():
    """Story 1.8 (AD-2, AD-18): ingen HTML-innsetting, `console`-logging eller lagring.

    Tekstsøk, også i kommentarer: et ord som står i en kommentar, må omformuleres.
    """
    funn = [
        f"{fil.relative_to(JS).as_posix()}: {navn}"
        for fil in js_filer()
        for navn, monster in FORBUDTE_JS.items()
        if re.search(monster, fil.read_text(encoding="utf-8"))
    ]
    assert funn == []


@pytest.mark.parametrize("tekst", ["el.innerHTML = x", "console.log(t)", "localStorage.x"])
def test_sokket_finner_forbudte_api_er(tekst):
    """Kontroll: mønstrene treffer det de skal."""
    assert any(re.search(m, tekst) for m in FORBUDTE_JS.values())


# Inne i en tagg: et attributt `on…=` eller `style=`. Tekst mellom tagger teller ikke.
HENDELSESATTRIBUTT = r"<[^>]*\son\w+\s*="
STILATTRIBUTT = r"<[^>]*\sstyle\s*="


def test_html_har_ingen_inline_skript_stil_eller_hendelser():
    """AD-13/AD-18 for alle HTML-filer i `web/`. Bare skriptet med `src` på forsiden."""
    filer = sorted((PROSJEKTROT / "web").rglob("*.html"))
    assert filer, "fant ingen HTML-filer"
    for fil in filer:
        html = fil.read_text(encoding="utf-8")
        skript = re.findall(r"<script\b[^>]*>", html)
        assert all(re.search(r"\ssrc=", s) for s in skript), fil.name
        assert "<style" not in html, fil.name
        assert not re.search(STILATTRIBUTT, html), fil.name
        assert not re.search(HENDELSESATTRIBUTT, html), fil.name
        assert "javascript:" not in html.lower(), fil.name
    forside = (PROSJEKTROT / "web" / "index.html").read_text(encoding="utf-8")
    assert re.findall(r"<script\b[^>]*>", forside) == ['<script type="module" src="/js/main.js">']


@pytest.mark.parametrize(
    ("html", "treff"),
    [
        ('<button onclick="x()">', True),
        ("<div\n  onload = 'x'>", True),
        ("<p>Klikk on = av</p>", False),
        ('<p data-on="x">', False),
    ],
)
def test_hendelsesmonsteret_treffer_bare_attributter(html, treff):
    assert bool(re.search(HENDELSESATTRIBUTT, html)) is treff


DESIGN = next(
    (PROSJEKTROT / "_bmad-output" / "planning-artifacts" / "ux-designs").glob("ux-*/DESIGN.md")
)
TOKENS = PROSJEKTROT / "web" / "css" / "tokens.css"


def _frontmatter_blokk(navn: str) -> str:
    frontmatter = DESIGN.read_text(encoding="utf-8").split("\n---", 1)[0]
    treff = re.search(rf"^{navn}:\n((?:[ #].*\n|\n)+?)(?=^\S)", frontmatter, flags=re.MULTILINE)
    assert treff, f"fant ikke {navn} i DESIGN.md"
    return treff.group(1)


def _css_variabler() -> dict[str, str]:
    css = TOKENS.read_text(encoding="utf-8")
    return dict(re.findall(r"(--[\w-]+):\s*([^;]+);", css))


# Godkjente avvik fra DESIGN.md: token → (verdi i DESIGN.md, verdi i tokens.css).
# success-border: kontrastkontrollen i Story 5.2 målte 1,4:1 mot hvit for kanten på
# «Kopiert ✓» (mål 3:1 for UI-komponenter); #16A34A gir 3,3:1.
AVVIK_FRA_DESIGN = {"success-border": ("#86EFAC", "#16A34A")}


def test_fargetokens_stemmer_med_design_md():
    farger = re.findall(r"^\s+([\w-]+): '(#[0-9A-Fa-f]{6})'", _frontmatter_blokk("colors"), re.M)
    assert len(farger) >= 30
    css = _css_variabler()
    for navn, verdi in farger:
        if navn in AVVIK_FRA_DESIGN:
            design, ny = AVVIK_FRA_DESIGN[navn]
            assert (verdi.upper(), css.get(f"--farge-{navn}", "").split()[0].upper()) == (
                design,
                ny,
            ), navn
            continue
        assert css.get(f"--farge-{navn}", "").upper() == verdi.upper(), navn


def test_radier_og_avstander_stemmer_med_design_md():
    css = _css_variabler()
    for navn, verdi in re.findall(r"^\s+([\w-]+): (\d+px)", _frontmatter_blokk("rounded"), re.M):
        assert css.get(f"--radius-{navn}") == verdi, navn
    avstander = re.findall(r"^\s+'?([\w-]+)'?: (\d+px)", _frontmatter_blokk("spacing"), re.M)
    assert len(avstander) == 11
    for navn, verdi in avstander:
        variabel = f"--avstand-{navn}" if navn.isdigit() else f"--{navn}"
        assert css.get(variabel) == verdi, navn


def test_samtykke_star_ingen_steder_i_web():
    treff = [
        f.relative_to(PROSJEKTROT).as_posix()
        for f in (PROSJEKTROT / "web").rglob("*")
        if f.is_file() and "samtykke" in f.read_text(encoding="utf-8").lower()
    ]
    assert treff == []


def test_tegn_js_bruker_ikke_innebygd_trim():
    kilde = (JS / "tegn.js").read_text(encoding="utf-8")
    kode = "\n".join(linje for linje in kilde.splitlines() if not linje.lstrip().startswith("//"))
    assert not re.search(r"\.trim(Start|End|Left|Right)?\(", kode)
