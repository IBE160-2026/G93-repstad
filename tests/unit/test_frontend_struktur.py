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
