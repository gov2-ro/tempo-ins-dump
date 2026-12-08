"""dataset-v2.html?code=X on the static site serves X's pre-rendered page, so the page has its
server-rendered block (definition, curated notes, facts, source), as on the app. The dev server
(tools/static-engine/serve.py) mirrors deploy/static/.htaccess; both are checked here."""
import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


def _serve_module():
    spec = importlib.util.spec_from_file_location("static_serve", ROOT / "tools" / "static-engine" / "serve.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture
def site(tmp_path):
    (tmp_path / "dataset" / "A").mkdir(parents=True)
    (tmp_path / "dataset" / "A" / "index.html").write_text("A ro")
    (tmp_path / "dataset" / "A" / "en.html").write_text("A en")
    (tmp_path / "dataset" / "A" / "hu.html").write_text("A hu")
    (tmp_path / "dataset-v2.html").write_text("dataset-v2")
    return tmp_path


@pytest.mark.parametrize("path, query, page", [
    ("/dataset-v2.html", "code=A", "/dataset/A/index.html"),
    ("/dataset-v2.html", "lang=en&code=A&f=%7B%7D", "/dataset/A/en.html"),
    ("/dataset-v2.html", "code=A&lang=hu", "/dataset/A/hu.html"),
    ("/dataset-v2.html", "code=A&tchart=line", "/dataset/A/index.html"),
    ("/dataset-v2.html", "code=PARENT", None),          # no built page: the plain page handles it
    ("/dataset-v2.html", "", None),
    ("/dataset-v2.html", "code=A%22x", None),           # not a code
    ("/index.html", "code=A", None),                    # only the dataset page
])
def test_v2_alias_rule(site, path, query, page):
    assert _serve_module().v2_page(path, query, site) == page


def test_htaccess_has_the_rule_after_the_judet_redirects():
    text = (ROOT / "deploy" / "static" / ".htaccess").read_text()
    alias = text.index("RewriteRule ^dataset-v2\\.html$ dataset/%{ENV:V2_CODE}/index.html [L]")
    assert "RewriteRule ^dataset-v2\\.html$ dataset/%{ENV:V2_CODE}/en.html [L]" in text
    assert "RewriteRule ^dataset-v2\\.html$ dataset/%{ENV:V2_CODE}/hu.html [L]" in text
    assert "RewriteRule ^dataset/([A-Za-z0-9_]+)/?$ dataset/$1/hu.html [L]" in text
    assert alias > text.rindex("DP09_BASE")             # an old X_judet code still redirects first


@pytest.mark.parametrize("path, query, page", [
    ("/", "lang=hu", "/index.hu.html"),
    ("/", "page=about&lang=en", "/index.en.html"),
    ("/index.html", "lang=hu", "/index.hu.html"),
    ("/", "", None),
    ("/", "lang=ro", None),
    ("/", "lang=de", None),
    ("/places.html", "lang=hu", None),
])
def test_home_page_rule(site, path, query, page):
    (site / "index.en.html").write_text("home en")
    (site / "index.hu.html").write_text("home hu")
    assert _serve_module().home_page(path, query, site) == page


def test_htaccess_serves_the_home_per_language():
    text = (ROOT / "deploy" / "static" / ".htaccess").read_text()
    assert "RewriteRule ^(index\\.html)?$ index.en.html [L]" in text
    assert "RewriteRule ^(index\\.html)?$ index.hu.html [L]" in text


@pytest.mark.parametrize("path, query, page", [
    ("/places", "lang=en", "/places.en.html"), ("/places/", "lang=hu", "/places.hu.html"),
    ("/place/county/cluj", "lang=hu", "/place.hu.html"), ("/compare.html", "a=x&lang=en", "/compare.en.html"),
    ("/ask.html", "lang=hu", "/ask.hu.html"), ("/api.html", "lang=en", "/api.en.html"),
    ("/mcp-connect.html", "lang=hu", "/mcp-connect.hu.html"),
    ("/places", "", None), ("/ask.html", "lang=fr", None), ("/dataset-v2.html", "lang=en", None),
    ("/api.html", "lang=en", "/api.en.html")])
def test_standalone_lang_page_rule(site, path, query, page):
    for stem in ("places", "place", "compare", "ask", "api", "mcp-connect"):
        for lang in ("en", "hu"):
            (site / f"{stem}.{lang}.html").write_text(f"{stem} {lang}")
    assert _serve_module().lang_page(path, query, site) == page


def test_lang_page_rule_needs_the_built_file(site):
    assert _serve_module().lang_page("/places", "lang=en", site) is None


def test_htaccess_serves_the_standalone_pages_per_language():
    text = (ROOT / "deploy" / "static" / ".htaccess").read_text()
    for lang in ("en", "hu"):
        assert f"RewriteRule ^(compare|ask|api|mcp-connect)\\.html$ $1.{lang}.html [L]" in text
        assert f"RewriteRule ^places/?$ places.{lang}.html [L]" in text
        assert f"RewriteRule ^place/[a-z]+/[a-z0-9-]+/?$ place.{lang}.html [L]" in text
    # the language rules come before the plain ones
    assert text.index("places.hu.html [L]") < text.index("RewriteRule ^places/?$ places.html [L]")
    assert text.index("place.hu.html [L]") < text.index("RewriteRule ^place/[a-z]+/[a-z0-9-]+/?$ place.html [L]")
