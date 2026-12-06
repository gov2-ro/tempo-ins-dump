# Static site: build, gate, host

The whole site can run as static files on shared hosting (Apache), with no
Python process:
- the pages compute in the browser;
- the aggregation rules are a JavaScript port of the server's, proven equal to
  it on every served dataset;
- everything else is either recorded once from the real app or computed from
  exported inputs, and proven equal too.

The FastAPI app stays the specification, the build tool and the development
server. The design and the parity results are in
[plans/public-alpha/static/](plans/public-alpha/static/): `plan.md`, `s1-spike.md`,
`s2-corpus.md` and `s3-wiring.md`.

## Build

```bash
source ~/devbox/envs/240826/bin/activate
TEMPO_DATA_DIR=<generation>/data python scripts/build-static.py --out _static --base-url https://ins.gov2.ro
```

The build is read-only on the generation. `--codes A,B` builds a subset for
development. `--no-record` writes only data and policies, which is what the
parity tests use. `_static/` is gitignored.

| Path | What |
|---|---|
| `data/`, `policy/` | observations (TCOL1 binary, gzipped; partitioned above 200k rows) and the aggregation context per dataset |
| `rec/` | bounded API answers recorded from the real app (ro/en): metadata, insights, related, categories, places + KPI baselines, recipes per year and their evidence ZIPs, the catalog |
| `search/` | concepts, card facts and the FTS sidecar's BM25 index (exact, sharded) |
| `dataset/{code}/index.html`, `en.html` | pre-rendered canonical pages (facts in the HTML, no server links) |
| site files | `app/static`, view profiles, `js/config.js` set to static mode, `.htaccess`, `robots.txt`, `sitemap.xml`, `llms.txt` |
| `build.json`, `static-manifest.json` | generation, commit, limits; sha256 and size of every file |

A full build of the 2026-10-05 copy takes about 30 minutes; see the activity
log for its size and file count.

### Pages-only build

When only the pages change, do not record the API answers again:

```bash
TEMPO_DATA_DIR=<generation>/data python scripts/build-static.py --pages-only --reuse <gated build> --out _static2
```

- `--reuse` names a complete, gated build (it has `static-manifest.json` and `build.json`).
- The build hard-links that folder into `--out`. Then it writes again: the `app/static` copy, the view
  profiles, `js/config.js`, the pages (home x3, dataset pages x3), `sitemap.xml`, `robots.txt`,
  `llms.txt` and `.htaccess`. It removes the files that `app/static` no longer has since the commit in the
  reused `build.json`. It writes `static-manifest.json` again and adds `pages_only` to `build.json`.
- The pages cover the codes that the reused build has (`policy/*.json.gz`).
- The build refuses a reused build of another generation than `TEMPO_DATA_DIR` serves.
- **Hard-link trap:** the reused build is the one behind the live site. Every write unlinks its target
  first, so the reused build keeps its bytes. Never write into a path of `--out` without that unlink.
- `refresh-run.py --pages-only` wraps this build and the gates (see its docstring). It accepts only
  changes under `app/static/`, `app/routers/pages.py`, `deploy/static/`, `docs/`, `tests/` and `*.md`.
  Promote with `promote.sh --apply --static-only <run-id>`; that call writes `PROMOTED`, so the next
  pages-only run reuses this build.

## Gate

```bash
python scripts/gen-api-cases.py --out api.jsonl --n 300            # server answers to compare
python scripts/release-check.py --static _static --source <generation>/data/corpus \
    --api-cases api.jsonl [--skip-tests]
```

The gate checks:
- every file's hash against the manifest, with nothing outside it and no file
  over 15 MB;
- the generation equals the corpus;
- `config.js` is in static mode;
- every dataset has data, policy, metadata (ro/en), insights and both pages;
- the site files are present and the full-text index was exported;
- every recipe was recorded without error;
- the API parity cases pass.

Test locally with Apache's rewrites and no Python app:

```bash
python tools/static-engine/serve.py _static --port 8090      # logs any /api request as an error
```

## Host

`deploy/static/.htaccess` is copied into the build. It needs Apache 2.4 with
mod_rewrite and mod_headers. It:
- answers `/api/*` and `/sdmx/*` with 404;
- redirects `/dataset.html` to `/dataset-v2.html`;
- maps `/dataset/{code}` to the pre-rendered page (`en.html` when `lang=en`);
- redirects an old `X_judet` link (`/dataset/X_judet` or `/dataset-v2.html?code=X_judet`) with 301 to the
  built page of `X_localitate`, else of `X`, and keeps only `lang=en`. Without a built page, `/dataset/X_judet`
  serves `dataset-v2.html`, and its JS fallback redirects (DP-09). The `-f` tests need `%{DOCUMENT_ROOT}` to be
  the site root; check one old link with `curl -I` after an upload;
- maps `/place/{type}/{slug}` and `/places` to their pages;
- serves `.gz` files as opaque bytes (the page gunzips them itself, so any
  server setting works);
- sends `Cache-Control: no-cache` on everything, so a page never mixes two
  releases.

Upload is a separate, explicit step:

```bash
scripts/deploy-static.sh _static            # dry run; host and root from .env (STATIC_SSH, STATIC_ROOT)
scripts/deploy-static.sh _static --go       # only with the owner's authorization
scripts/deploy-static.sh _static user@host <root> [--go]   # explicit host and root
```

Keep the login in `.env` (gitignored; template `.env.example`), not in commands.

Each release goes to `releases/<gen12>-<commit12>/`. When a previous release exists, rsync gets
`--link-dest=../<previous>`: it hard-links the unchanged files on the server and sends only the changed
ones. rsync links a file only when its content and its mtime match. A pages-only build keeps
the mtimes of the reused files, so they link. A full build writes every file again: expect few links (not
measured on DreamHost). Deleting the previous release later does not harm the new one. `current` is then
switched atomically. Point the document root (or the subdomain) at
`<root>/current`. The script keeps two releases, the new one and the one it
replaced, and deletes the others. To roll back, re-point `current` at the
previous release.

Production (since 2026-11-17): DreamHost, `STATIC_ROOT=ins.gov2.ro`, web
directory `ins.gov2.ro/current`. `.dh-diag` and `favicon.gif` at the top of
`ins.gov2.ro/` belong to DreamHost; leave them there.

## What the static site does not have

- **No REST/SDMX query API.** Machines read the data files listed in
  `/llms.txt`.
- **No Ask of its own.** Built with `--api-origin https://api-ins.gov2.ro`, the
  Ask page sends its questions to that API, which must list the site in
  `TEMPO_CORS_ORIGINS`. Without it, the page says Ask is not available here.
- **No server logs or rate limits.**
- **A browser byte budget.** A query whose files exceed 12 MB is refused with
  reason `browser_budget` (`build.json` `max_query_bytes`), never cut. This
  only happens for whole-country reads of the largest families. The same
  applies to CSV/XLSX downloads and evidence ZIPs: filter by county or period.
- **Recipe evidence ZIPs cover the whole year.** An area subset is not applied
  to the recorded bundle.
- **XLSX files come from SheetJS** (loaded from cdnjs on demand), not the
  server's writer.
