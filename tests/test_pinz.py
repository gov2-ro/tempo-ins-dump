"""Pinz, the notes and highlights widget, on every page (docs/briefs/2026-12-08-zeus-pinz-cdn.md).

PINZ_VERSION is the one place that names the Pinz release. The pages load the major alias @1 (owner decision
2026-12-09, all owner sites): jsDelivr serves the newest 1.x, so a 1.x release needs no change here. Pinz 1.x
keeps the stored data, the data-* attributes and window.Pinz. jsDelivr caches the alias (12 h at the CDN, up to
7 days in the browser), so a new 1.x reaches visitors with a delay. For a new major version, change PINZ_VERSION, then run
  sed -i '' 's#pax/pinz@OLD/#pax/pinz@NEW/#' app/static/*.html
The test fails until every page carries the new tag.

data-site, data-root and the page's root id are part of each stored note's key
(pinz:{site}:{pageKey}:{rootId}). A change orphans the notes of every visitor, so the test pins them.
"""
import re
from pathlib import Path

from app.routers import pages

STATIC = Path(__file__).resolve().parent.parent / "app" / "static"

PINZ_VERSION = "1"   # the major alias (owner decision 2026-12-09); never @latest
PINZ_TAG = (f'<script src="https://cdn.jsdelivr.net/gh/pax/pinz@{PINZ_VERSION}/dist/pinz.js" defer\n'
            '  data-site="ins"\n  data-root="main"\n  data-query-keys="code,lang"\n'
            '  data-email="cancelarie@gov2.ro"></script>')

# Pinz root of each page: the id of the first <main>, else "main"; "body" when the page has no <main>.
# Adding a <main> to a "body" page, or an id to its <main>, orphans the notes of that page.
ROOT_IDS = {
    "api.html": "main", "ask.html": "body", "compare.html": "main", "dataset-v2.html": "main",
    "dimensions-explorer.html": "main", "index.html": "app", "mcp-connect.html": "main",
    "notes.html": "dn-page", "number.html": "main", "place.html": "body", "places.html": "body",
}


def _root_id(doc: str) -> str:
    m = re.search(r"<main\b[^>]*>", doc)
    if not m:
        return "body"
    rid = re.search(r'\sid="([^"]+)"', m.group(0))
    return rid.group(1) if rid else "main"


def test_every_page_has_the_pinz_tag_once_before_body_end():
    names = sorted(p.name for p in STATIC.glob("*.html"))
    assert names == sorted(ROOT_IDS), "a page was added or removed: add the Pinz tag and its root to ROOT_IDS"
    for name in names:
        doc = (STATIC / name).read_text(encoding="utf-8")
        assert doc.count("pax/pinz@") == 1, name
        assert doc.count(PINZ_TAG) == 1, name
        assert doc.index(PINZ_TAG) < doc.rindex("</body>"), name


def test_pinz_root_of_each_page_is_unchanged():
    for name, rid in ROOT_IDS.items():
        assert _root_id((STATIC / name).read_text(encoding="utf-8")) == rid, name


def test_pinz_version_is_a_major_alias_not_latest():
    assert re.fullmatch(r"\d+", PINZ_VERSION)


def test_rendered_pages_keep_the_pinz_tag():
    for lang in ("ro", "en", "hu"):
        assert PINZ_TAG in pages.home_page_html(lang, "https://ins.gov2.ro")
        for name in pages.STANDALONE_PAGES:
            assert PINZ_TAG in pages.standalone_page_html(name, lang, "https://ins.gov2.ro"), (name, lang)


def test_about_page_has_the_pinz_privacy_text_in_each_language():
    """Owner decision 2026-12-08: every gov2.ro site with Pinz says that jsDelivr sees the visitor's IP address."""
    ro_en = (STATIC / "js" / "explore-app.js").read_text(encoding="utf-8")
    hu = (STATIC / "js" / "i18n-hu.js").read_text(encoding="utf-8")
    assert ("acest site folosește Pinz, încărcat de la jsDelivr (cdn.jsdelivr.net). Ca orice server care trimite "
            "fișiere, jsDelivr vede adresa IP a vizitatorului.") in ro_en
    assert "this site uses Pinz, loaded from jsDelivr (cdn.jsdelivr.net)" in ro_en
    assert "a Pinzt használja, amely a jsDelivrről (cdn.jsdelivr.net) töltődik be" in hu
