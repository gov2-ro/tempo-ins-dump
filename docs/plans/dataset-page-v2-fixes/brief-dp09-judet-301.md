# DP-09 — Old `_judet` links: HTTP 301 on the server (brief)

Opus, 2026-11-27. DP-07 Part 3 redirects an old `X_judet` link in the browser. The server first answers
HTTP 404, so a crawler or a link checker sees a dead page. This brief adds a real 301 in the app, and states what
the static site can do.

Work in a worktree. Commit only your own files, with explicit paths. Do not deploy, do not upload the static site,
and do not change the live corpus.

## Current state

- The served generation has no `*_judet` datasets (95 were removed; their counties come from the `_localitate`
  sibling). Old sitemaps listed `/dataset/X_judet`, so search engines can hold these URLs.
- `app/routers/pages.py`:
  - `/dataset/{code}` (`dataset_page`) and `/dataset-v2.html?code=` (`dataset_page_alias`) both call
    `render_dataset_page`.
  - `render_dataset_page` returns the page template with status 404 when `dataset_page_html` returns `None`
    (no `_facts` for the code).
- The browser rule: `app/static/js/api.js` `judetSuccessor(code)` matches `^(.+)_judet$`, then tries
  `{base}_localitate`, then `{base}` (a split parent answers `/api/datasets/{code}`). `codeSwapUrl` keeps `lang` and
  the other parameters and drops `f`. v2 (`dashboard-v2.js`) and v1 (`explore-app.js`) both use it.
- `POP201A_judete` is a served code. The suffix rule is `_judet` at the end only.

## Part 1 — the app (FastAPI)

1. Add `judet_successor(code) -> str | None` in `pages.py`. Same rule as `API.judetSuccessor`: match
   `^([A-Za-z0-9_]+)_judet$`; try `{base}_localitate`, then `{base}`; a candidate is valid when `_facts(candidate, "ro")`
   returns a value (the same test that decides 200 or 404 for the page). Return the first valid one.
2. In `render_dataset_page`, only when `dataset_page_html` returns `None`: call `judet_successor`. If it returns a code,
   answer `RedirectResponse(url, status_code=301)`:
   - from `/dataset/X_judet` to `/dataset/{new}`;
   - from `/dataset-v2.html?code=X_judet` to `/dataset-v2.html?code={new}`;
   - keep every query parameter except `code` and `f` (the same rule as `codeSwapUrl`); keep their order;
   - the location is root-relative (never built from the request's Host header).
   Else keep the current 404.
3. A known code never redirects: the successor check runs only after a miss, so a future `X_judet` dataset wins.
4. Keep the JS fallback. The static site needs it, and it costs nothing when the server redirects.
5. The sitemap is unchanged (it lists only served codes; DP-07 checked this).

### Tests (`tests/test_pa02_pages.py` or a new `tests/test_dp09_judet_redirect.py`)

Use a synthetic `matrices` table or monkeypatch `_facts`, not the live corpus:

- `X_judet` with `X_localitate` → 301 to `X_localitate`, on both routes;
- `X_judet` with only `X` → 301 to `X`;
- `X_judet` with neither → 404 (body: the page template, as now);
- `lang=en&g=…&f=…` → `lang` and `g` kept, `f` dropped;
- `POP201A_judete` and a served code are not touched;
- a code that fails `_CODE_RE` → 404, no lookup.
Use `TestClient(..., follow_redirects=False)`.

## Part 2 — the static site (DreamHost, Apache 2.4)

What the static site does today:

- `/dataset-v2.html?code=X_judet`: Apache serves the page with 200; the JS redirects (DP-07). It works for a user.
  A crawler sees 200 and then a JS redirect.
- `/dataset/X_judet`: `.htaccess` maps it to `dataset/X_judet/index.html`, which does not exist, so Apache answers
  a plain 404 with no JS. **This is the real gap**, and it is the URL that old sitemaps listed.

Apache can test for a pre-rendered page with `-f`, so the rules need no list of removed codes. Add to
`deploy/static/.htaccess`, before the "Canonical dataset pages" rules:

```apache
# Old county datasets (DP-09): X_judet -> X_localitate, else X, when that page was built.
RewriteCond %{DOCUMENT_ROOT}/dataset/$1_localitate/index.html -f
RewriteRule ^dataset/([A-Za-z0-9_]+)_judet/?$ /dataset/$1_localitate [R=301,L]
RewriteCond %{DOCUMENT_ROOT}/dataset/$1/index.html -f
RewriteRule ^dataset/([A-Za-z0-9_]+)_judet/?$ /dataset/$1 [R=301,L]

RewriteCond %{QUERY_STRING} (^|&)code=([A-Za-z0-9_]+)_judet(&|$)
RewriteCond %{DOCUMENT_ROOT}/dataset/%2_localitate/index.html -f
RewriteRule ^dataset-v2\.html$ /dataset/%2_localitate [R=301,L,QSD]
```

Notes for the implementer:

- With the default `[R]`, Apache keeps the query string, so `?lang=en` stays on the `/dataset/` rules.
  Check that `f` is harmless there (the pre-rendered page reads it). If it is not harmless, drop the query string and
  add `lang=en` back with a separate rule.
- The `dataset-v2.html` rule drops the query string (`QSD`). `lang=en` needs its own rule, placed first. Do not try
  to remove only `f` with mod_rewrite.
- A split parent (`X`) may have no pre-rendered page (check which codes `build-static.py` renders). Without one, the
  rules do not fire and the JS fallback still handles `dataset-v2.html`. Report the count of `X_judet` codes that
  reach neither page.
- `tools/static-engine/serve.py` mirrors the `.htaccess` rules. Add the same redirects there, and test them with a
  small synthetic build directory (`tests/test_static_*`, skip pattern as the other static tests).
- Update the "Host" list in `docs/DEPLOY-STATIC.md`.

*Open for the owner:*

1. `%{DOCUMENT_ROOT}` must be the site root on DreamHost. If it is not, the `-f` tests never match and nothing breaks
   (the rules just do not fire). Default: use it, and check one URL with `curl -I` after the next authorized upload.
2. Whether to do Part 2 at all. Default: yes. It closes the 404 on `/dataset/X_judet`, it needs no code list, and
   it fails safe.
3. 301 is cached by browsers for a long time. If a later generation brings back an `X_judet` dataset, cached
   browsers still go to `X_localitate`. Default: 301, as requested; the app (Part 1) checks a known code first.

## Verification

- The new tests only. Do NOT run the full suite.
- Local app: `curl -sI 'http://localhost:8080/dataset/AGR101B_judet'` → 301 to `/dataset/AGR101B_localitate`;
  the same for `/dataset-v2.html?code=AGR101B_judet&lang=en&f=%7B%7D` (keeps `lang`, drops `f`);
  `XYZ999A_judet` → 404; the browser lands on the new page with no console error.
- `serve.py` on a small static build: the same three checks.
- Report what you measured and what you assumed. Stop and ask if a step would change a spec, an ADR, an invariant,
  or a file outside `app/routers/pages.py`, `deploy/static/.htaccess`, `tools/static-engine/serve.py`,
  `docs/DEPLOY-STATIC.md` and `tests/`.
- Add the activity log entry and a backlog line for the post-upload `curl -I` check.
