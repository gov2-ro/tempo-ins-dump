"""PA-02c: canonical dataset pages with meaningful initial HTML, sitemap, robots."""
import json
import re

import pytest

from fix02b_corpus import make_client


@pytest.fixture
def client(tmp_path, monkeypatch):
    return make_client(tmp_path, monkeypatch)


def _robots(h):
    return re.search(r'<meta name="robots" content="([^"]+)">', h).group(1)


def test_canonical_page_has_content_without_javascript(client):
    r = client.get("/dataset/INCX")
    assert r.status_code == 200
    h = r.text
    assert _robots(h) == "index, follow"
    assert re.search(r'<link rel="canonical" href="http://testserver/dataset/INCX">', h)
    assert "<title>Venitul disponibil pe sexe (INCX) — INS+</title>" in h
    ssr = re.search(r'<section class="dbv2-ssr".*?</section>', h, re.S).group(0)
    assert "adulti-echivalent" in ssr and "Definiție" in ssr   # the definition
    assert "2023 – 2024" in ssr                              # actual periods
    ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', h, re.S).group(1))
    assert ld["@type"] == "Dataset" and ld["identifier"] == "INCX"
    assert ld["temporalCoverage"] == "2023/2024" and "license" not in ld
    assert h.count('name="robots"') == 1


@pytest.mark.parametrize("url", ["/dataset-v2.html?code=INCX", "/dataset/INCX?f=%7B%7D",
                                 "/dataset/INCX?place=county:cluj"])
def test_aliases_and_filtered_states_are_not_indexed(client, url):
    h = client.get(url).text
    assert _robots(h) == "noindex, follow"
    assert '<link rel="canonical" href="http://testserver/dataset/INCX">' in h


def test_unknown_dataset_is_404(client):
    assert client.get("/dataset/NOPE").status_code == 404
    assert client.get("/dataset/bad%20code").status_code == 404


def test_english_page(client):
    h = client.get("/dataset/INCX?lang=en").text
    assert '<html lang="en">' in h and "Periods with data" in h


def test_hungarian_page_without_hu_columns_reads_romanian(client):
    h = client.get("/dataset/INCX?lang=hu").text
    assert '<html lang="hu">' in h and "Adatokkal rendelkező időszakok" in h
    assert "<title>Venitul disponibil pe sexe (INCX) — INS+</title>" in h   # never English
    assert '<link rel="alternate" hreflang="hu" href="http://testserver/dataset/INCX?lang=hu">' in h


def test_hungarian_page_reads_the_hu_texts(tmp_path, monkeypatch):
    import duckdb
    import app.config as config
    c = make_client(tmp_path, monkeypatch)
    db = duckdb.connect(str(config.DB_PATH))
    db.execute("ALTER TABLE matrices ADD COLUMN matrix_name_hu VARCHAR")
    db.execute("ALTER TABLE matrices ADD COLUMN definitie_hu VARCHAR")
    db.execute("UPDATE matrices SET matrix_name_hu = 'Rendelkezésre álló jövedelem nemek szerint', "
               "definitie_hu = 'Felnőtt-egyenértékesre jutó jövedelem.' WHERE matrix_code = 'INCX'")
    db.close()
    h = c.get("/dataset/INCX?lang=hu").text
    assert "<title>Rendelkezésre álló jövedelem nemek szerint (INCX) — INS+</title>" in h
    ssr = re.search(r'<section class="dbv2-ssr".*?</section>', h, re.S).group(0)
    assert "Meghatározás" in ssr and "Felnőtt-egyenértékesre" in ssr
    ro = c.get("/dataset/INCX").text                    # the ro page keeps the Romanian texts
    assert "<title>Venitul disponibil pe sexe (INCX) — INS+</title>" in ro


def test_sitemap_lists_canonical_urls_only(client):
    r = client.get("/sitemap.xml")
    assert r.status_code == 200 and r.headers["content-type"].startswith("application/xml")
    locs = re.findall(r"<loc>([^<]+)</loc>", r.text)
    assert "http://testserver/dataset/INCX" in locs and "http://testserver/" in locs
    assert "http://testserver/mcp-connect.html" in locs and "http://testserver/api.html" in locs
    # The only query string is the language: no filtered or comparison states.
    assert all(re.fullmatch(r"[^?]+(\?lang=(en|hu))?", u) for u in locs)


def test_sitemap_lists_each_language_version_with_alternates(client):
    import xml.etree.ElementTree as ET
    root = ET.fromstring(client.get("/sitemap.xml").content)
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9", "x": "http://www.w3.org/1999/xhtml"}
    by_loc = {u.findtext("s:loc", namespaces=ns): u for u in root.findall("s:url", ns)}
    base = "http://testserver/dataset/INCX"
    for loc in (base, base + "?lang=en", base + "?lang=hu"):
        alts = {a.get("hreflang"): a.get("href") for a in by_loc[loc].findall("x:link", ns)}
        assert alts == {"ro": base, "en": base + "?lang=en", "hu": base + "?lang=hu", "x-default": base}
    assert "http://testserver/?lang=hu" in by_loc
    assert "http://testserver/places?lang=en" not in by_loc     # one Romanian head: no language versions yet


def test_robots_points_to_sitemap(client):
    t = client.get("/robots.txt").text
    assert "Sitemap: http://testserver/sitemap.xml" in t and "Disallow: /api/" in t


@pytest.mark.parametrize("lang, url", [("ro", "http://testserver/dataset/INCX"),
                                       ("en", "http://testserver/dataset/INCX?lang=en"),
                                       ("hu", "http://testserver/dataset/INCX?lang=hu")])
def test_each_language_page_is_its_own_canonical_and_share_url(client, lang, url):
    """A shared or indexed en/hu link keeps its language: canonical and og:url name that version."""
    h = client.get("/dataset/INCX" + ("" if lang == "ro" else f"?lang={lang}")).text
    assert f'<link rel="canonical" href="{url}">' in h
    assert f'<meta property="og:url" content="{url}">' in h
    assert f'<meta property="og:image" content="http://testserver/img/og-{lang}.png">' in h
    assert '<link rel="alternate" hreflang="x-default" href="http://testserver/dataset/INCX">' in h
    assert h.count('rel="canonical"') == 1 and h.count('property="og:url"') == 1


@pytest.mark.parametrize("lang, title", [("ro", "INS+ — Date statistice România"),
                                         ("en", "INS+ — Romania&#x27;s official statistics"),
                                         ("hu", "INS+ — Románia hivatalos statisztikái")])
def test_home_page_per_language(client, lang, title):
    h = client.get("/" + ("" if lang == "ro" else f"?lang={lang}")).text
    url = "http://testserver/" + ("" if lang == "ro" else f"?lang={lang}")
    assert f'<html lang="{lang}">' in h and f"<title>{title}</title>" in h
    assert f'<link rel="canonical" href="{url}">' in h and f'<meta property="og:url" content="{url}">' in h
    assert f'<meta name="twitter:image" content="http://testserver/img/og-{lang}.png">' in h
    assert h.count("<title>") == 1 and h.count('name="twitter:title"') == 1


def test_committed_index_html_has_the_romanian_head():
    """index.html is served as-is by the app's /index.html; keep its head equal to the generated one."""
    from pathlib import Path
    from app.routers.pages import home_page_html
    index = Path(__file__).resolve().parent.parent / "app" / "static" / "index.html"
    assert index.read_text(encoding="utf-8") == home_page_html("ro", "https://ins.gov2.ro")
    for lang in ("ro", "en", "hu"):
        assert (index.parent / "img" / f"og-{lang}.png").is_file()


@pytest.mark.parametrize("path, name", [("/places", "places.html"), ("/place/county/cluj", "place.html"),
                                        ("/compare.html", "compare.html"), ("/ask.html", "ask.html"),
                                        ("/api.html", "api.html"), ("/mcp-connect.html", "mcp-connect.html")])
@pytest.mark.parametrize("lang", ["ro", "en", "hu"])
def test_standalone_pages_have_a_share_preview_per_language(client, path, name, lang):
    from app.routers.pages import STANDALONE_PAGES
    h = client.get(path + ("" if lang == "ro" else f"?lang={lang}")).text
    public, _type, texts = STANDALONE_PAGES[name]
    assert f'<html lang="{lang}">' in h and f"<title>{texts[lang][0]}</title>" in h
    assert f'<meta name="twitter:image" content="http://testserver/img/og-{lang}.png">' in h
    assert h.count("<title>") == 1 and h.count('property="og:image"') == 1 and h.count('name="description"') == 1
    if public is None:          # one file for many URLs (place) or a query-string state (compare)
        assert "canonical" not in h and "og:url" not in h
    else:
        url = f"http://testserver{public}" + ("" if lang == "ro" else f"?lang={lang}")
        assert f'<link rel="canonical" href="{url}">' in h and f'<meta property="og:url" content="{url}">' in h


def test_committed_standalone_pages_have_the_romanian_head():
    """The static site copies app/static as-is; keep each committed head equal to the generated ro one."""
    from pathlib import Path
    from app.routers.pages import STANDALONE_PAGES, standalone_page_html
    static = Path(__file__).resolve().parent.parent / "app" / "static"
    for name in STANDALONE_PAGES:
        assert (static / name).read_text(encoding="utf-8") == standalone_page_html(name, "ro", "https://ins.gov2.ro"), name


def test_compare_stays_noindex_in_every_language(client):
    for q in ("", "?lang=en", "?lang=hu"):
        assert '<meta name="robots" content="noindex">' in client.get("/compare.html" + q).text
