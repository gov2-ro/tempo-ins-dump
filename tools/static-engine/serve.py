#!/usr/bin/env python3
"""Serve a static build locally with the same rewrites the Apache .htaccess
makes (dev and tests only; no Python app, no /api).

  python tools/static-engine/serve.py _static [--port 8090]

  /dataset/{code}        -> dataset/{code}/index.html (en.html / hu.html with lang=en / lang=hu)
  /?lang=en, /?lang=hu   -> index.en.html, index.hu.html (pre-rendered home), if built
  /place/{type}/{slug}   -> place.html          /places -> places.html
  places, place, compare, ask, api, mcp-connect with lang=en|hu -> <stem>.en.html / <stem>.hu.html, if built
  /dataset.html?…        -> 301 /dataset-v2.html?…
  /dataset/X_judet, /dataset-v2.html?code=X_judet
                         -> 301 to a built X_localitate (else X) page (DP-09)
  /dataset-v2.html?code=X -> dataset/X/index.html (en.html / hu.html with lang=en / lang=hu), if built
  /api/…, /sdmx/…        -> 404 (and logged: a static page must never ask)
"""
import argparse
import http.server
import re
import sys
from functools import partial
from pathlib import Path


_JUDET_PATH = re.compile(r"/dataset/([A-Za-z0-9_]+)_judet/?")
_JUDET_CODE = re.compile(r"(?:^|&)code=([A-Za-z0-9_]+)_judet(?:&|$)")
_LANG = re.compile(r"(?:^|&)lang=(en|hu)(?:&|$)")


def _lang(query: str) -> str | None:
    m = _LANG.search(query)
    return m.group(1) if m else None


def judet_redirect(path: str, query: str, root: Path) -> str | None:
    """DP-09, as the .htaccess rules: an old X_judet link goes to the built page of
    X_localitate, else X (the path form only). Keeps only lang=en|hu; drops the rest."""
    lang = f"?lang={_lang(query)}" if _lang(query) else ""
    built = lambda c: (root / "dataset" / c / "index.html").is_file()
    m = _JUDET_PATH.fullmatch(path)
    if m:
        if built(f"{m.group(1)}_judet"):
            return None                    # a built X_judet page wins
        for c in (f"{m.group(1)}_localitate", m.group(1)):
            if built(c):
                return f"/dataset/{c}{lang}"
        return None
    m = _JUDET_CODE.search(query) if path == "/dataset-v2.html" else None
    if m and not built(f"{m.group(1)}_judet") and built(f"{m.group(1)}_localitate"):
        return f"/dataset/{m.group(1)}_localitate{lang}"
    return None


_CODE = re.compile(r"(?:^|&)code=([A-Za-z0-9_]+)(?:&|$)")


def v2_page(path: str, query: str, root: Path) -> str | None:
    """As the .htaccess rules: /dataset-v2.html?code=X serves X's pre-rendered page (en.html
    with lang=en, hu.html with lang=hu), so the page has its server-rendered block. None: no built page."""
    m = _CODE.search(query) if path == "/dataset-v2.html" else None
    if not m:
        return None
    page = f"/dataset/{m.group(1)}/{_lang(query) or 'index'}.html"
    return page if (root / page.lstrip("/")).is_file() else None


def home_page(path: str, query: str, root: Path) -> str | None:
    """/?lang=en|hu -> the pre-rendered index.en.html / index.hu.html, if built. None: index.html serves it."""
    lang = _lang(query)
    if path in ("/", "/index.html") and lang and (root / f"index.{lang}.html").is_file():
        return f"/index.{lang}.html"
    return None


def lang_page(path: str, query: str, root: Path) -> str | None:
    """A standalone page with lang=en|hu -> its pre-rendered <stem>.en.html / <stem>.hu.html, if built.
    None: the plain page serves it (the routes below)."""
    lang = _lang(query)
    if not lang:
        return None
    m = re.fullmatch(r"/(compare|ask|api|mcp-connect)\.html", path)
    stem = (m.group(1) if m else "place" if re.fullmatch(r"/place/[a-z]+/[a-z0-9-]+/?", path)
            else "places" if path in ("/places", "/places/") else None)
    if stem and (root / f"{stem}.{lang}.html").is_file():
        return f"/{stem}.{lang}.html"
    return None


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map,
                      ".js": "text/javascript", ".mjs": "text/javascript", ".json": "application/json",
                      ".gz": "application/octet-stream", ".geojson": "application/json"}
    api_hits: list = []

    def do_GET(self):
        path, _, query = self.path.partition("?")
        if path.startswith(("/api/", "/sdmx/")):
            Handler.api_hits.append(self.path)
            sys.stderr.write(f"STATIC SITE ASKED THE SERVER: {self.path}\n")
            self.send_error(404)
            return
        if path == "/dataset.html":
            self.send_response(301)
            self.send_header("Location", "/dataset-v2.html" + (f"?{query}" if query else ""))
            self.end_headers()
            return
        to = judet_redirect(path, query, Path(self.directory))
        if to:
            self.send_response(301)
            self.send_header("Location", to)
            self.end_headers()
            return
        page = v2_page(path, query, Path(self.directory))
        if page:
            self.path = page + (f"?{query}" if query else "")
            return super().do_GET()
        m = re.fullmatch(r"/dataset/([A-Za-z0-9_]+)/?", path)
        if m:
            page = f"/dataset/{m.group(1)}/{_lang(query) or 'index'}.html"
            if not (Path(self.directory) / page.lstrip("/")).exists():
                page = "/dataset-v2.html"          # partial builds: no pre-rendered page
            self.path = page + (f"?{query}" if query else "")
        elif home_page(path, query, Path(self.directory)):
            self.path = home_page(path, query, Path(self.directory)) + f"?{query}"
        elif lang_page(path, query, Path(self.directory)):
            self.path = lang_page(path, query, Path(self.directory)) + f"?{query}"
        elif re.fullmatch(r"/place/[a-z]+/[a-z0-9-]+/?", path):
            self.path = "/place.html" + (f"?{query}" if query else "")
        elif path in ("/places", "/places/"):
            self.path = "/places.html"
        return super().do_GET()

    def log_message(self, fmt, *args):
        pass


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("root")
    ap.add_argument("--port", type=int, default=8090)
    a = ap.parse_args(argv)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", a.port), partial(Handler, directory=a.root))
    print(f"serving {a.root} on http://127.0.0.1:{a.port}", flush=True)
    srv.serve_forever()
    return 0


if __name__ == "__main__":
    sys.exit(main())
