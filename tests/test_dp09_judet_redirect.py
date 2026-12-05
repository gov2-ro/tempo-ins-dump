"""DP-09: an old `X_judet` link answers 301 to X_localitate, else to X, on the app and on the
static dev server (tools/static-engine/serve.py, which mirrors deploy/static/.htaccess)."""
import http.client
import importlib.util
import threading
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.routers import pages

ROOT = Path(__file__).resolve().parent.parent


# ------------------------------------------------------------------ app

@pytest.fixture
def client(monkeypatch):
    known = {"A_localitate", "B", "C_localitate", "C", "POP201A_judete", "D_judet"}
    monkeypatch.setattr(pages, "_facts", lambda code, lang: {"code": code} if code in known else None)
    monkeypatch.setattr(pages, "dataset_page_html",
                        lambda code, lang, base, indexable, static=False: "<html>ok</html>" if code in known else None)
    from app.main import app
    return TestClient(app, follow_redirects=False)


@pytest.mark.parametrize("url, to", [
    ("/dataset/A_judet", "/dataset/A_localitate"),
    ("/dataset-v2.html?code=A_judet", "/dataset-v2.html?code=A_localitate"),
    ("/dataset/B_judet", "/dataset/B"),
    ("/dataset-v2.html?code=B_judet", "/dataset-v2.html?code=B"),
    ("/dataset/C_judet", "/dataset/C_localitate"),                 # X_localitate before X
])
def test_old_judet_code_redirects(client, url, to):
    r = client.get(url)
    assert r.status_code == 301
    assert r.headers["location"] == to


def test_keeps_params_but_drops_filters(client):
    r = client.get("/dataset-v2.html?code=A_judet&lang=en&f=%7B%22X%22%3A1%7D&g=%7B%7D")
    assert r.status_code == 301
    assert r.headers["location"] == "/dataset-v2.html?code=A_localitate&lang=en&g=%7B%7D"
    r = client.get("/dataset/A_judet?f=%7B%7D&lang=en")
    assert r.headers["location"] == "/dataset/A_localitate?lang=en"


def test_location_is_root_relative(client):
    r = client.get("/dataset/A_judet", headers={"host": "evil.example"})
    assert r.headers["location"].startswith("/dataset/")


@pytest.mark.parametrize("url", ["/dataset/Z_judet", "/dataset-v2.html?code=Z_judet", "/dataset/NOPE",
                                 "/dataset/bad%20code_judet"])
def test_no_successor_is_404(client, url):
    assert client.get(url).status_code == 404


@pytest.mark.parametrize("url", ["/dataset/POP201A_judete", "/dataset/D_judet", "/dataset/B"])
def test_served_codes_are_not_redirected(client, url):
    assert client.get(url).status_code == 200


def test_successor_rule():
    assert pages.judet_successor("POP201A_judete") is None
    assert pages.judet_successor("_judet") is None
    assert pages.judet_successor("x" * 70 + "_judet") is None      # fails _CODE_RE: no lookup


# ------------------------------------------------------------------ static dev server

def _serve_module():
    spec = importlib.util.spec_from_file_location("static_serve", ROOT / "tools" / "static-engine" / "serve.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture
def site(tmp_path):
    for code in ("A_localitate", "B", "D_judet"):
        (tmp_path / "dataset" / code).mkdir(parents=True)
        (tmp_path / "dataset" / code / "index.html").write_text(code)
    (tmp_path / "dataset-v2.html").write_text("dataset-v2")
    return tmp_path


@pytest.mark.parametrize("path, query, to", [
    ("/dataset/A_judet", "", "/dataset/A_localitate"),
    ("/dataset/A_judet/", "lang=en&f=x", "/dataset/A_localitate?lang=en"),
    ("/dataset/B_judet", "", "/dataset/B"),
    ("/dataset-v2.html", "code=A_judet&lang=en", "/dataset/A_localitate?lang=en"),
    ("/dataset/A_judet", "lang=hu", "/dataset/A_localitate?lang=hu"),
    ("/dataset-v2.html", "code=A_judet&lang=hu&f=x", "/dataset/A_localitate?lang=hu"),
    ("/dataset-v2.html", "lang=ro&code=A_judet", "/dataset/A_localitate"),
    ("/dataset-v2.html", "code=B_judet", None),          # the parent: left to the page's JS fallback
    ("/dataset/Z_judet", "", None),
    ("/dataset/D_judet", "", None),                      # a built X_judet page wins
    ("/dataset-v2.html", "code=D_judet", None),
    ("/dataset/POP201A_judete", "", None),
    ("/dataset/A_localitate", "", None),
])
def test_static_judet_redirect_rule(site, path, query, to):
    assert _serve_module().judet_redirect(path, query, site) == to


def test_static_server_answers_301_and_falls_back_to_the_page(site):
    mod = _serve_module()
    srv = ThreadingHTTPServer(("127.0.0.1", 0), partial(mod.Handler, directory=str(site)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        def get(path):
            c = http.client.HTTPConnection("127.0.0.1", srv.server_address[1], timeout=10)
            c.request("GET", path)
            r = c.getresponse()
            return r.status, r.getheader("Location"), r.read().decode()
        assert get("/dataset/A_judet?lang=en")[:2] == (301, "/dataset/A_localitate?lang=en")
        assert get("/dataset-v2.html?code=A_judet")[:2] == (301, "/dataset/A_localitate")
        status, _, body = get("/dataset/Z_judet")         # no built page: the page and its JS fallback
        assert status == 200 and body == "dataset-v2"
    finally:
        srv.shutdown()
        srv.server_close()
