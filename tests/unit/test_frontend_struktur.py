"""Statisk kontroll av frontendstrukturen (AD-18).

Tekstsøk, ikke full JavaScript-analyse: den fanger direkte bruk av `fetch` og
eksport av annet enn funksjoner fra `state.js`, men ikke for eksempel `fetch`
hentet indirekte via `window["fe" + "tch"]`. Det fullstendige søket etter
forbudte API-er kommer i Story 1.8.
"""

import re
from pathlib import Path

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


def test_ingen_innerhtml_i_vertikal_skive():
    for fil in js_filer():
        assert "innerHTML" not in fil.read_text(encoding="utf-8"), fil.name


def test_siden_har_ingen_inline_skript_eller_stil():
    html = (PROSJEKTROT / "web" / "index.html").read_text(encoding="utf-8")
    assert re.findall(r"<script\b[^>]*>", html) == ['<script type="module" src="/js/main.js">']
    assert "<style" not in html
    assert "style=" not in html
    assert not re.search(r"\son\w+=", html)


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


def test_fargetokens_stemmer_med_design_md():
    farger = re.findall(r"^\s+([\w-]+): '(#[0-9A-Fa-f]{6})'", _frontmatter_blokk("colors"), re.M)
    assert len(farger) >= 30
    css = _css_variabler()
    for navn, verdi in farger:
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
