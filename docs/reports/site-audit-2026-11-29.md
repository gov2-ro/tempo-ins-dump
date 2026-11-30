# Independent audit of ins.gov2.ro — 2026-11-29

Audited: the live static site `https://ins.gov2.ro` and its API `https://api-ins.gov2.ro`,
build commit `984955a`, generation `34e21403…d588`. Read-only, sequential, ≤2 requests/s.

**Not done, and why**

- No comparison with INS TEMPO itself: it serves plain HTTP on port 8077, unreachable from
  the audit container. Numbers were checked for internal consistency (static page vs API vs
  MCP, and arithmetic against the dataset's own rows), not against the source.
- Ask was not called (own-key Ask is live; hosted Ask is off). Analysed from code only.
- No load testing. Large exports were probed with one request each.
- Performance numbers come from a throttled headless Chromium behind a proxy: pessimistic.

Status words: **confirmed** = reproduced on the live site; **code** = reasoned from source;
**suspected** = observed once or inferred.

## 1. Fix first

| # | Finding | Status |
|---|---|---|
| 1 | Reflected DOM XSS via `/?code=` | confirmed (twice, independently) |
| 2 | Dataset-page totals that add a published total to its own parts | confirmed |
| 3 | Home page change badges contradict the dataset pages | confirmed |
| 4 | Largest CSV exports fail or stall; exports can be monopolised | confirmed / code |

### 1.1 Reflected XSS on the v1 explorer

- Repro: `https://ins.gov2.ro/?code=%22%3E%3Cimg%20src%3Dx%20onerror%3D%22document.title%3D'AUDIT-MARKER'%22%3E`
  sets the page title to `AUDIT-MARKER`. The same URL works on `api-ins.gov2.ro`.
- Cause: `app/static/js/explore-app.js:1503-1504` writes `Error loading dataset: ${err.message}`
  into `innerHTML`; the message contains the unescaped code. The same pattern is at
  `explore-app.js:2957, 3043, 3153` (not exploited).
- Impact: there is no CSP, so a crafted link runs script on the site's origin, which holds a
  visitor's own Ask provider key (`ask_api_key` in sessionStorage, or localStorage with "remember").
- Fix: `textContent` for error text; add a CSP (see 2.3).

### 1.2 Summed KPIs that double count

Sample: 129 datasets (40 most recently updated + 90 random). 72 had a headline KPI, 52 of
them computed as a sum (`sum_partition`). Every one of the 52 equals the plain sum of all rows
at the latest period. At least 9 are wrong, all with `verification: profile_flat`:

| Dataset | KPI shown | What it adds up |
|---|---|---|
| LOC108C_numar (2026-09) | 12,574 | "Locuintele totale din cladirile rezidentiale" 6,287 + its two parts 4,257 + 2,030 |
| LOC108C_metri_patrati… (2026-09) | 2,535,923 | two "Locuintele totale…" rows (680,611 each), their parts, "Cladiri nerezidentiale" 247,045 and its parts. Non-overlapping total is 927,656 |
| LOC108D, LOC108E (both units) | same shape | same |
| AMG1010_trimestrial_mii_persoane (2026-Q2) | 27,071 thousand | active 8,230 + employed 7,672 + unemployed 558 + inactive 10,611 (employed + unemployed = active) |
| SAN107A (2025) | 3,480,261 | ambulances 4,102 + persons assisted 866,937 + persons transported 2,609,222 |
| SAN108A_litri (2025) | 412,573 | blood collected 234,166 + blood transfused 178,407 |

- Probable tenth: PMI114C_mii_tone_gg sums different greenhouse gases without CO2-equivalents.
- The LOC108C page also states "(INS nu publică un total)" while a total row exists.
- Cause: the total-label rule (`TOTAL_RE`, `app/services/chart_selector.py:17`) does not match
  "Locuintele totale…", and `profile_flat` is treated as additive. This is the class FIX-02 and
  the AGENTS.md gotcha already describe; it is still live.
- Fix direction: do not serve a sum whose only evidence is `profile_flat`; add the LOC108 and
  AMG1010 totals to `curated_totals.json`; treat heterogeneous "elements" dimensions as non-additive.
- Suspected, separate: SAN110A/B/C contain only the "din total: cazuri noi inregistrate" rows
  (734 in 2025); the "Total" option exists in metadata but not in the data, yet the KPI is
  presented as the dataset's value.

### 1.3 Home page "recently updated" badges

- Source: `dataset_trends.yoy_growth_latest`, computed by `detect_trends.py`
  (`SUM(OBS_VALUE) GROUP BY TIME_PERIOD` over the whole file), rendered by
  `explore-app.js:741-746` from `/api/corpus/summary`.
- Of the 42 badges live on 2026-11-29:
  - 23 show a percentage for a dataset whose own page computes no total (indices, average
    prices, mixed units).
  - 19 can be compared with the page's year-on-year KPI: 6 differ by more than 2 points,
    2 have the opposite sign.
- Examples: FOM106G (net earnings) badge ↓21.8%, page +5.0%. FOM107G ↓21.9% vs +5.0%.
  FOM105I (employees) ↓25.9% vs −1.1% — the series starts 2025-01, so 9 months of 2026 are
  compared with 12 of 2025.
- The same table feeds the per-category "↑n ↓n" trend counts and `avg_yoy`.
- Fix direction: take the badge from the insights KPI (or show none when the policy refuses).

### 1.4 Exports

- `GET /api/datasets/POP108D/download` → `500 {"detail":"Query failed"}` after 1.85 s.
  `POP107D/download` sent no byte in 8 s. POP107A (771k rows) streams normally.
- Cause (code): unbounded export with a full `ORDER BY` over 22M rows under the 160 MB DuckDB
  budget (`app/services/query_builder.py`, `app/routers/dataset_data.py:282-345`).
- The export pool is 2 slots shared by all visitors, no per-client limit; two slow readers
  block everyone else (code).
- The SDMX 413 message recommends "download CSV (no row limit)", the path that fails.

## 2. Security and robustness (other)

1. **Ask own-key mode has no per-client limit** (code): `ask_guard.concurrency_slot`
   (`app/services/ask_guard.py:242`) is a global semaphore of 2.
2. **No HSTS, CSP or frame-ancestors on either host** (confirmed). The API host also serves
   the HTML app, `/docs`, `/redoc`, `/openapi.json`.
3. **Unpinned third-party script without SRI** (confirmed): `echarts@5` from jsDelivr on every page.
4. **Third-party requests, no privacy page** (confirmed): Google Fonts, jsDelivr and a
   Cloudflare Web Analytics beacon (injected by Cloudflare, not in the repo). No cookies.
5. **Links derived from the request host** (code), contrary to AGENTS.md:
   `app/routers/pages.py:208,259,296`, `dataset_data.py:219`, `recipes.py:82` use
   `request.base_url`; uvicorn runs with `--forwarded-allow-ips "*"`. Spoofed forwarded
   headers had no effect through Cloudflare.
6. **MCP per-client windows likely key on Cloudflare edge IPs** (code): `public_mcp.py:715-727`
   trusts `Fly-Client-IP`.
7. **Small** (confirmed): SDMX key `all` returns an empty DataSet instead of everything; HEAD
   returns 404 on every API GET route; MCP validation errors echo the pydantic version;
   `/static-manifest.json` (5 MB) lists every file; `/api/datasets/FOM109C/insights` returns 500.

**Held up:** SQL injection (codes, filters, group/sort/offset, SDMX keys, search text, recipe
and MCP arguments), path traversal, CORS (only `https://ins.gov2.ro` reflected), the MCP gate
(origin, content type, body size, scan cap), CSV formula injection, stray files on the static
host, Ask key redaction, other DOM XSS probes on v1/v2/compare/place/ask.

## 3. Data and content (other)

- 2,178 of 3,333 catalogue entries have no English name (includes all 2,124 split children);
  English mode shows Romanian titles.
- A decrease of 0.01% renders as "▲ 0.0%" (FOM105I, `prev` KPI: value `-0.0`, direction `up`).
- Number formats are mixed on one page: "5.091,80" and "1,1%" next to "▼ 1.1%".
- A home page figure is 12 years old: "Copii înscriși în creșe 18.551 · 2013 · SAN103A_judete".
- The home page says "peste 1900 de seturi"; the build has 3,333 (suspected stale copy).
- `/dataset/POP107A` (a split parent) is a 404, while MCP links use
  `dataset-v2.html?code=POP107A`.
- Checked and consistent: curated home figures (FOM106F 4,959; AMG130M; CON104S 104.7 → 4.7%;
  POP201A), static dataset page vs API insights (FOM105I, FOM106G), county totals across
  judete/regiuni/macroregiuni splits (AGR206A), Cluj county page.

## 4. Accessibility (axe-core, WCAG 2.1 AA, RO/EN, 1366 px and 390 px)

1. Icon-only nav links have no accessible name at ≤600 px (`link-name`; `explore.css:2112`,
   `site-chrome.js:55-56`). All mobile pages.
2. Colour contrast fails on every page: accent `#6366f1` on `#f8f9fb` is 4.24:1
   (`explore.css:55`); muted text down to 2.8:1. 7–111 nodes per page.
3. Search overlay is not a dialog: no role, no label, no focus trap, focus not restored.
4. Charts have no text alternative (no `aria` option, no data table found on the v2 page).
5. No skip link; no `<main>` on places/place/ask; no `<h1>` on place, compare, ask, about, legacy.
6. Legacy view: 5 unlabelled selects (`select-name`, critical).
7. `ask.html?lang=en` keeps `<html lang="ro">` (`ask.html:2`).
8. Language toggle label does not contain its visible text (WCAG 2.5.3).
9. Home page scrolls horizontally at 320 px and at 390 px in English.
10. Scrollable `<pre>` blocks not focusable on `mcp-connect.html` and `api.html`.

Fine: visible focus, reduced motion, reflow on dataset/place/compare, dark theme contrast on
the one page tested.

## 5. SEO and metadata

1. Place pages (54 sitemap URLs): no description, canonical, hreflang, `<h1>` or content before JS.
2. Soft 404s: `/place/county/xx`, `/?code=NOPE999`, `/dataset-v2.html?code=NOPE999` return 200.
3. English dataset pages canonicalise to the Romanian URL.
4. All 3,333 dataset sitemap URLs 301 (no trailing slash); no `lastmod`, no hreflang alternates.
5. Home page has no canonical or hreflang; `/?code=` and `/dataset-v2.html?code=` duplicate `/dataset/CODE/`.
6. Dataset JSON-LD lacks `license`, `distribution`, `keywords`.
7. Pre-rendered dataset pages contain no values; no web manifest.

## 6. Performance

- Layout shift: CLS 0.48 home, 0.35–0.38 dataset pages, 0.23 legacy view (Lighthouse mobile).
- `echarts.min.js` (272 KB) is render-blocking in `<head>` on every page, including pages
  without a chart; 15 more synchronous scripts; 145–250 KiB unused JS.
- Lighthouse mobile performance: home 47, dataset 47–48, legacy 41, place 63, ask 69.
- Legacy view of POP107D transfers 2.66 MB (two 907 KB partitions); the v2 page 0.7 MB.
- Assets and data files are served `max-age=14400` (suspected Cloudflare override; docs and
  `.htaccess` say `no-cache`) and versioned by a hand-bumped `?v=N`. `/dataset-v2.html`
  referenced `?v=52` while pre-rendered `/dataset/*` pages referenced `?v=51` (suspected
  deploy mismatch). A new data generation could be stale for up to 4 h.

## 7. Browser crawl

Playwright, desktop 1366 px and mobile 390 px, RO and EN, 12 datasets, 5 place pages.
No uncaught exceptions and no horizontal overflow at 390 px on the pages crawled.

1. **Split-parent codes are missing from the static build, so related links are dead**
   (confirmed; re-checked: `/rec/datasets/POP105A.ro.json.gz` 404, `/dataset/POP107A/` 404,
   `api-ins.gov2.ro/api/datasets/POP107A` 200).
   - `/dataset/POP107D/`: 3 of 5 "Compară →" links target POP105A/POP106A/POP107A.
     `/dataset/AMG130M/`: all 5 target missing codes. 9 of 15 sampled links are dead.
   - The compare page then shows only "POP105A not found". `api.html` examples use POP107A.
2. **CSV/XLSX/evidence on large datasets fail with an English message in Romanian mode**
   (confirmed): `/dataset/POP107D/` → `alert("Descărcarea a eșuat: This selection needs
   25.6 MB of data, more than the static site loads at once (12 MB)…")`.
   Source: `app/static/js/engine/static-api.js:222`, `engine/evidence.js:122`.
3. **"ani individuali" on POP107D** (confirmed, 2/2): the selection block reads "Total
   indisponibil: verificare statistică eșuată"; same 12 MB budget is the likely cause.
4. **Compare chart puts annual and monthly series on one category axis** (confirmed):
   `/compare.html?a=AMG130M&b=FOM106B`; axis titles "count"/"currency" in Romanian mode.
5. **Ask page**: fully disabled on the static site yet still in the main nav; mixed RO/EN
   strings in both languages (`app/static/ask.html:594-626`) (confirmed).
6. **English mode keeps Romanian number formatting in places** (confirmed): "Avg. net salary
   4.959 RON/month"; "21.646.220" next to "2,108,049" on one page.
7. **Unknown URLs show a bare Apache 404** with "…error was encountered while trying to use an
   ErrorDocument" — the ErrorDocument is misconfigured (confirmed).
8. **Search does not find places**: "Brasov", "Brașov", "Timișoara" return unrelated datasets (confirmed).
9. **Small** (confirmed unless noted): place breadcrumb stays Romanian in English
   (`place-page.js:229`); stray ";" in breadcrumbs ("A.4 FORTA DE MUNCA ; ›"); empty unlabelled
   county filter input on `/dataset/POP105A_judete_varste/`; missing diacritics in labels
   ("Brasov", "Iasi" next to "Municipiul București"); page title stays English after
   language switch + Back (suspected); XLSX loads its library from `cdnjs.cloudflare.com` on
   click (`app/static/js/api.js:198`); the three `statistici.insse.ro` links are plain `http://`.

Not tested: XLSX export (cdnjs unreachable from the audit container), Ask submission, dark
theme, ~40 external documentation links, the full set of ~995 `number.html` links (4 sampled).
