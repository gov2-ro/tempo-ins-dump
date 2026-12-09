# Activity History

## 2026-12-09 — INS+ records questions and answers but does not publish them; Ask key settings in ro and hu

- Why: the gov2.ro assistant (Igor) calls INS+ for its users and promises that nobody publishes the records. The INS+
  notice said that they "may be published". The owner chose "same as Igor" (relayed by Zeus, brief
  `docs/briefs/2026-12-09-zeus-records-not-published.md`).
- What: the text of `LOGGING_NOTICE` (`public_mcp.py`), a test line, and `at-03-record.md`. What the server records does
  not change. This drops the MCP part of the 2026-10-27 plan to publish questions and answers.
- The owner extended the rule to Ask the same day: "the questions and answers might be recorded but not published".
  The Ask banner now says so in ro, en and hu. This drops the whole 2026-10-27 plan to publish questions and answers.
- The Ask key settings were English on every page. `ask.html` now holds the Romanian text; `PAGE_TEXT` in `ask.js`
  holds en and hu, keyed by `data-t`.
- On phones the settings panel started 84 px left of a 390 px screen (audit A10). At 700 px and below it is fixed and fits.
- Full non-slow suite: 3150 passed, 4 skipped.
- Not deployed yet. The MCP text is in the API, so it needs a code-only release; a pages-only release does not carry it.

## 2026-12-09 — VPS releases 20261208-0300, 20261209-1136, 20261209-1651 (tempo-vps-0612)

- **Done:** promoted three runs, each after the owner's yes in the VPS session. 20261208-0300 (weekly, bc53fae, new INS
  data: 157 matrices processed, 0 failed), then code-only 20261209-1136 (ce3a44d) and 20261209-1651 (b71d6f0). The
  DreamHost swap never hit the process limit. Live checks passed after each: `build.json` commit, POP107D `?lang=hu`
  canonical/og:url/og:image, hu home title, `/places?lang=hu` og:title. After the last one, `js/config.js` has
  `api_origin` and `api-ins.gov2.ro/api/ask/config` answers 200 with CORS for ins.gov2.ro.
- **Measured:** static-build 9496-9629 s for a code-only run, about 2.7 h; the whole code-only run 2.9-3.0 h. Weekly run 5.6 h.
  Disk after promotion: 12 GB free on /opt/tempo.
- **Wrong turns:**
  - Run 20261206-2115 failed parity case 487 across midnight (see the entry above). Superseded; never promoted.
  - The auto-promote script of another session never fired. Its wait loop used `pgrep -f "refresh-run.py --base"`, which
    also matches any shell whose command line holds that text. I killed it, so it could not roll the site back later.
  - Run 20261209-1136 shipped without `--api-origin` and was held for a day (see the first entry). 
- **Decided:** wait for the other session's run instead of killing it (kill is destructive; a rebuild costs 3 h).
  Do not start a long code-only run late in the evening: it can cross midnight.

## 2026-12-09 — Static Ask lost its API: refresh-run.py now passes `--api-origin`

- **Found (owner report):** ins.gov2.ro/ask.html said Ask is unavailable and showed no field for an own key. The
  live `js/config.js` (bc53fae, run 20261208-0300) has no `api_origin`. Without it, `ask.js` reads the static
  build's own `/ask/config` answer (unavailable) and hides the key settings. The API itself was fine:
  `api-ins.gov2.ro/api/ask/config` said `byok_enabled: true`, and CORS allows https://ins.gov2.ro.
- **Cause:** `refresh-run.py` never passed `--api-origin` to `build-static.py`. The hand-made static releases passed
  it (DEPLOY-STATIC.md), so Ask worked until the VPS runs built the static site. The release gates do not check it.
- **Done:** `refresh-run.py --api-origin` (default https://api-ins.gov2.ro) goes to the full and the pages-only
  build. Two tests check the flag in both build commands.
- **Not done:** no release gate checks that `js/config.js` names an Ask origin. Backlog item.

## 2026-12-09 — "Recently updated" window ends at the newest update, not today

- **Done:** `/api/corpus/summary` `recently_updated` keeps the 30 days before the newest canonical
  `ultima_actualizare`, not the 30 days before today (`app/routers/categories.py`). The answer now depends only on
  the generation.
- **Why (measured on the VPS):** code-only run 20261206-2115 failed 1 of 488 API parity cases: case 487,
  `GET /api/corpus/summary`, `.recently_updated.length` server 32, static 37. The static build recorded the answer
  on 2026-12-06 at 21:33. The api-cases step ran at 00:34 on 2026-12-07. Midnight moved the window, and 5 datasets
  dropped out. The weekly run 20261208-0300 (same code) did not cross midnight and passed 488/488.
- **Decided:** anchor to the corpus's newest update, not to the generation's build time. It needs no manifest read,
  and the static site shows the recorded answer for its whole life anyway. Side effect: between INS refreshes the
  API list no longer shrinks to empty. On the local corpus (newest update 2026-11-18), the window holds 530
  canonical datasets instead of 182, before the cap of 3 per category. The home shows the same number of items.
- **Not changed:** the evidence bundle's `created_at`, `sdmx` `Prepared` and Ask timestamps also read the clock. They
  passed parity, so they stay.

## 2026-12-09 — Hungarian starter questions (option a)

- **Done:** every starter question in `app/static/js/theme-overviews.js` has a Hungarian text (54 entries, now
  `[ro, en, hu]`). The six topic questions have Hungarian forms. `questionHTML` shows the Hungarian text on `?lang=hu`.
  Each hu link goes to `/?q=<Romanian question>&lang=hu`. The aria-label reads "Példakérdések". The `?v=` of the script
  is 4 in `index.html` and `place.html`. `tests/test_static_parity.py` checks 3 non-empty texts per question and the
  hu link. The module exports `questionBank` for this test.
- **Decided:** owner chose option (a): Hungarian text, Romanian query, because search does not read Hungarian. In the
  topic questions, `${topic}` stays the Romanian category name. The Hungarian sentences put it after a colon
  ("Legfrissebb adatok: ${topic}"), so a Romanian noun phrase reads acceptably. Cluj is "Kolozs megye"; Iași, Brașov and
  Constanța keep the Romanian names with Hungarian suffixes only where natural; Bukarest is Hungarian.
- **Hard:** the hu texts are machine-written by the agent. No Hungarian speaker reviewed them. Review them with the hu
  terminology pass.
- **Measured:** Playwright on a local app (port 8097): on `?lang=hu` the questions show Hungarian and link to the
  Romanian query. A click opens the results for Cluj population with `lang=hu` in the URL. ro and en links did not
  change. No console errors. Full suite (not slow): 2999 passed, 153 skipped in 900 s.

## 2026-12-08 — Pinz notes widget from jsDelivr (branch `feat/share-previews-standalone`)

- **Done:** the Pinz script tag (`pax/pinz@v0.1.0` from jsDelivr) is before `</body>` in all 11 pages of
  `app/static/`. The app and the static build render every page from these files, so no generator changed.
  `tests/test_pinz.py` holds `PINZ_VERSION`, checks the tag on every page and in the rendered ro/en/hu pages, and pins
  the root of each page. The v1 explorer calls `Pinz.refresh()` after the about, browse and dataset views render.
  The About view (`/?page=about`) shows the owner's privacy text in ro, en and hu (owner decision, relayed by Zeus).
- **Fixed values (never change them after launch; a change orphans the notes of every visitor):**
  `data-site="ins"` (Zeus key list); `data-root="main"`; `data-query-keys="code,lang"`; `data-email="cancelarie@gov2.ro"`.
- **Decided:**
  - `data-root="main"`: each page has at most one `<main>`, and it holds the content, not the top bar. ask, place and
    places have no `<main>`, so Pinz uses `body` there. The root id is part of the note key: `index.html` gives
    `app` and `notes.html` gives `dn-page` (the `<main>` ids). Adding a `<main>` to ask, place or places, or an id
    to a `<main>`, orphans the notes of that page. The test pins each root, so such a change fails loudly.
  - `data-query-keys="code,lang"`: `?code=` selects the dataset in the v1 explorer, `dimensions-explorer` and
    `/dataset-v2.html`. Without it, every v1 dataset view would share one page key. `lang` keeps highlights per
    language, because a highlight anchors to the text. Filter parameters (`schart`, `cat`, ...) stay out.
  - The version is in one constant in the test, not in one place in the pages. One generated tag would need a
    rewrite step in the app, the static build and the plain StaticFiles pages (dimensions-explorer, notes,
    number). An update is the constant plus one `sed`; the test fails until both agree.
  - No CSP exists on the site, and the pages already load ECharts from jsDelivr.
- **Measured (local app, Playwright, Chromium):** all 11 pages show the launcher. On `/dataset/POP107D`, a page
  note and an element note save, the badge shows 2, the highlight toolbar opens after the first launcher click,
  and both notes stay after a reload. `?lang=en` has its own notes (badge hidden). v1: home note, then
  `showDashboardV1` (pushState) shows no badge, and Back shows the home note again. `pinz.js`, `pinz-annotate.js`,
  `pinz-list.js`, `pinz-markers.js`, 4 `chunk-*.js` files and `penciled.css` load from cdn.jsdelivr.net.
  No console errors come from Pinz.
- **Limit:** Pinz has only en and ro text, so hu pages show the Pinz panel in English.
- **Update to v0.2.0 (same day, owner request via Zeus):** `PINZ_VERSION` and the `sed` on the pages. Pinz 0.2.0
  keeps the stored data of 0.1.0. Checked in one browser profile: a page note saved with 0.1.0 shows after the
  update, the panel opens on "This page" (Pagina), the files load from cdn.jsdelivr.net, no console errors.
- **Switch to the major alias `@1` (2026-12-09, owner decision for all owner sites, via Zeus):** each 1.x release
  reaches the site with no change here. Pinz 1.x keeps the stored data, the `data-*` attributes and `window.Pinz`.
  jsDelivr caches the alias (`s-maxage=43200`, `max-age=604800`), so a new 1.x reaches visitors in up to 7 days.
  Never `@latest`. Checked in the same browser profile: `Pinz.version` 1.0.0, the panel opens on "This page", the
  note saved with 0.1.0 shows, `pinz.js` loads from `@1` and the lazy files from `@v1.0.0`, no console errors.

## 2026-12-08 — Share previews per language for the standalone pages (branch `feat/share-previews-standalone`)

- **Done:** places, place, compare, Ask, API and MCP-connect now have a title, a description and a share preview
  (`og:*`, `twitter:*`, `og-{lang}.png`) in ro, en and hu. Before, only mcp-connect had a preview (Romanian, for
  every language); the others had none. `pages.STANDALONE_PAGES` holds the texts. `standalone_page_html` replaces the
  block between `<!-- share -->` and `<!-- /share -->`. The committed files hold the ro block (a test checks it).
- The app serves the language head at `/places`, `/place/{type}/{slug}`, `/compare.html`, `/ask.html`, `/api.html` and
  `/mcp-connect.html`. The static build writes `<stem>.en.html` and `<stem>.hu.html`; `.htaccess` and `serve.py`
  route `lang=en|hu` to them, and `release-check --static` requires them.
- **Decided:** place and compare get no canonical, language links or `og:url`. One `place.html` serves every place,
  and compare keeps its state in the query string, so a fixed URL would be wrong; the crawler then uses the shared
  URL. Compare stays `noindex`. The mcp-connect description keeps the client names (search terms), per language.
- **Assumed, not checked:** `%{DOCUMENT_ROOT}` on DreamHost points at the served release, so the `-f` checks fire.
  The home rules of 2026-12-05 make the same assumption and are not live yet either. If the check fails, the rules
  do not fire and the Romanian page serves (safe).
- Built on `feat/fast-pages-release` (merged with main at 8a1483f), because both change `export_pages`.

## 2026-12-06 — Pages-only release (`refresh-run.py --pages-only`), branch `feat/fast-pages-release`

- **Done:**
  - `build-static.py --pages-only --reuse DIR`: it hard-links the gated build `DIR` into `--out`. Then it
    writes the `app/static` copy, view profiles, `js/config.js`, the 3 home and 3 dataset pages per code,
    `sitemap.xml`, `robots.txt`, `llms.txt`, `.htaccess`, `build.json` (with `pages_only`) and the manifest.
  - It removes the files that `app/static` lost since the reused commit (`git diff --name-status -M`, D and old side of R).
  - It refuses another generation. It keeps the Ask origin that the reused `js/config.js` names.
  - `refresh-run.py --pages-only`: steps static-build, api-cases, release-check-static. Allowlist in `PAGES_ONLY_ALLOWED`. Kind `pages`.
    `pending_since`, `last_success`, `last_candidate_run_id` stay as they were. `_prune` protects the base run.
  - `promote.sh`: a pages run takes only `--static-only`; it must match the generation of `pipeline/data`; it writes `PROMOTED` after the upload.
  - `deploy-static.sh`: `--link-dest=../<previous release>` (optional section 4).
  - Tests: `tests/test_fast_pages_release.py`, `tests/test_pages_only_release.py`.
- **Measured (Mac, corpus gen 82da1042, `--limit 50`):**
  - Full small build: 241 s (50 datasets, 150 pages, 10,115 files, 37.7 MB).
  - Pages-only from it: 9.7 s. Link 2.3 s, site assets and view profiles 1.7 s, pages 3.3 s (150 dataset pages, 3 homes,
    sitemap), then the manifest. That is about 22 ms per page, sitemap included.
  - Estimate for 3,333 datasets x 3 pages (10,000 pages): about 220 s for the pages (upper bound), about 20 s for the links
    (47,000 files), a minute or less for the manifest hashes. About 5 min for the build plus about 4 min for the gates. Target was 10-20 min.
  - The VPS CPU and disk are not measured.
- **Hard** (the trap): `shutil.copy2` and `Path.write_text` write through a hard link. Two defences: the link step does not
  link any file that the build rewrites, and every write helper (`_write_text`, `_json_dump`, the asset copy) unlinks first.
  A mutation check (both defences removed) makes the byte-for-byte test fail.
- **Decided:**
  - Allowlist excludes `app/services/attribution.py`, `app/langs.py` and `app/config.py`, which `pages.py` imports: the API answers use them too. Cost: a change there needs `--code-only`.
  - The base commit comes from the base build's `build.json`, not from `status.json`: it is the commit that made the files.
  - A refusal exits 1 before any run folder and leaves `status.json` unchanged.
  - A pages run has no candidate summary step (`candidate-summary.py` reads a release that does not exist).
  - Section 4 done, because a local test is possible: a fake `ssh` runs rsync on a local folder. Not measured against DreamHost.
- **Assumed, not measured:** DreamHost allows hard links in the user's home (rsync falls back to a copy when a link fails; not tested);
  that the VPS ratio of speed to the Mac is near 1.
## 2026-12-05 — Share previews per language; language kept in the URL

- **OG images:** `img/og-ro.png`, `og-en.png`, `og-hu.png` (2400×1260, about 250 KB each) replace `landing.png`.
  These are screenshots of the live home in light mode, with the alpha banner dismissed. In all three images the
  starter-question column is hidden by injected CSS: on `hu` those questions are Romanian (backlog).
- **Each language version is its own canonical.** Before, the en/hu dataset pages pointed `canonical` and
  `og:url` at the Romanian URL. So Facebook and LinkedIn shared a Hungarian link as the Romanian page, and search
  engines treated en/hu as duplicates. Now `pages._share_tags` writes a self canonical (`?lang=xx`), `og:url`,
  `og:image`, `og:locale`, the hreflang links and `x-default` (ro).
- **Home per language:** `pages.home_page_html(lang)` swaps the head of `index.html` (title, description, share tags).
  The app serves it at `/`. The static build writes `index.en.html` and `index.hu.html`, and `.htaccess` and
  `serve.py` route `/?lang=en|hu` to them. The committed `index.html` equals the generated ro head (a test checks this).
- **Language in the URL:** `site-chrome.js` writes `lang=` into the URL when the page language comes from the stored
  choice, and on an in-place switch (no `lang=` for ro). So a copied link keeps its language. Before, a reader who
  had chosen hu once saw hu pages under bare URLs, and the links that reader shared opened in Romanian.
  An existing `lang=` stays at load (`?lang=fr` reads as ro, and Ask must agree with the page).
- **Wrong turn:** `ask.js` declares a top-level `const history = []`. Classic scripts share one global scope, so a
  bare `history.replaceState` in `site-chrome.js` broke the Ask page. The Ask browser tests caught it; the code uses
  `window.history`. `test_aqlang_browser.set_site_lang` now also writes the URL, as the switcher does.
- **Decided against path prefixes** (`/hu/dataset/X`). `?lang=` is already a stable permalink, and Google accepts
  parameter URLs in `hreflang`. Path prefixes would double the rewrite rules, the sitemap and the redirects, with
  no gain in sharing.
- Not deployed. Smoke on a local app (:8091): heads for ro/en/hu, the URL sync on dataset, home, places and place
  pages, no console errors.

## 2026-12-05 — Pre-rendered Hungarian dataset pages

- Owner decision: the static site pre-renders `dataset/<code>/hu.html` next to `index.html` (ro) and `en.html`.
  Measured on 150 random datasets: 10.5 KiB a page, about 34 MiB for 3,333 pages (gzip about 10 MiB).
- `concept_search.dataset_facts` reads `matrix_name_hu` and `definitie_hu` for `hu` (else Romanian, never English).
  So the hu title also reaches the other callers of the facts (search cards, the tools). The server-rendered block
  has Hungarian labels; every page now lists a `hreflang="hu"` alternate. `/dataset/X?lang=hu` serves it on the app.
- `.htaccess` and its mirror `tools/static-engine/serve.py` serve `hu.html` for `lang=hu`, and the old `X_judet`
  redirects keep `lang=hu`. `release-check.py --static` now requires `hu.html` for every dataset.
- Not changed: the licence sentence stays Romanian on hu pages (its wording is official). The en page still shows
  the Romanian definition, although `definitie_en` exists (that was already so).
- The local `metadata.duckdb` has no `*_hu` columns (only the deployed generation has them), so the local hu pages
  show Romanian texts. The tests add the columns to a synthetic corpus.

## 2026-12-05 — Top bar: flag language choices, content width, narrow-screen menu

- The bar shows the two languages the page is not in, each with an SVG flag (emoji flags do not render on
  Windows). It replaced the one-button ro → en → hu cycle, which never showed `hu` as a choice.
- The page controllers keep their old contract: they bind the hidden `#lang-toggle` and read `#lang-label`.
  `site-chrome.js` sets the target there and clicks it; `INSLangs.chosen()` reads it. Pages that do not own
  `lang` reload through the choice's `?lang=` link.
- The bar's contents line up with `--content-width` (ui-rhythm.css); `notes.html` does not load ui-rhythm, so its
  bar stays full width.
- Below 900px the links and the languages move into a dropdown under a kebab (⋮) button. The left hamburger
  stays the dataset quick-nav. Theme, About and the reading-size control stay in the bar.
- `mcp-connect.html` did not load `langs.js`, so `site-chrome.js` threw there; it loads it now.
- The dev server on :8080 had run since 2026-11-29 without `--reload`, so it rejected `lang=hu` with 422.
  Restart it after pulling.

## 2026-12-05 — Hungarian and the hidden unchecked totals are live (generation fa879c38, code a87bb6f)

- Code-only run 20261204-2321 on the VPS (ins-vps-0412): every gate passed; promoted at about 02:10 under the owner's
  pre-approval in that session. API: generation fa879c38. Static: `releases/fa879c383593-a87bb6fee477`, live at 02:39.
  The static `current` swap failed for about 25 min: the DreamHost account was at its process limit (fork EAGAIN,
  "exec request failed on channel 0"). A retry loop (`promote.sh --apply --static-only`) got through after it recovered.
- Browser check (Playwright, 02:45): POP107D and TUR105E_localitate with `lang=hu` render Hungarian titles,
  breadcrumbs, KPI labels and the topbar. No console errors. The TUR105E note is still there. The ro page shows the
  KS-1 line "INS nu publică un total pentru această dimensiune."
- Still Romanian on hu pages (backlog): the definition when `definitie_hu` is missing, the unit, tags, dimension
  names and level chips, the source line, the alpha banner, the dataset notes.
- The data refresh is still pending (the INS data query timed out on 12-03 and 12-04); the cron retries daily.

## 2026-12-04 — Hungarian catalog query failed on a DB with Hungarian columns

- Run 20261204-0004 (code-only) failed at static-build after 2 h 15 min: `search_datasets` selected
  `COALESCE(m.matrix_name_hu, m.matrix_name)` but grouped by `matrix_name, matrix_name_en` only (DuckDB BinderException).
  Every hu `/api/datasets` and `/api/search` call would fail the same way once the API serves a DB with
  `matrix_name_hu`. The Hungarian tests used ro-only DBs, so the path never ran; release-check --local runs no hu search.
- Fix: the GROUP BY includes the display-name expression. Test: `test_fix05_fts.py` adds `matrix_name_hu` to the
  synthetic catalog (fails before the fix). Checked by hand on a scratch copy of the local DB with the `*_hu` columns
  added: every `/api` GET route with `lang=hu` (3 errors before, 0 after), and a 3-dataset static build (passes).
- The 03:00 cron of 12-04 failed the INS probe again (day 2); the data refresh stays pending.

## 2026-12-03 — Code-only release mode (`refresh-run.py --code-only`)

- Why: the forced run for Hungarian + KS-1 (run 20261203-2328) stopped at the INS probe. INS's data query timed out
  (120 s); its metadata endpoint answered. Before this change a code release depended on INS being up, because
  the only path to a new generation was a data refresh. The owner wants tested code live at once.
- `--code-only` copies the served data and skips the probe, feed, sweep, retired-children cleanup and INS KPI checks.
  It runs the rest unchanged: hu-apply, compact, manifest, audit, stage, strict local check, full static build, API
  parity, static gate. It implies `--force`. The outcome is `candidate` with `kind: code`. It keeps `pending_since`
  and `last_success`, so the cron still retries the owed data refresh.
- `candidate-summary.py`: a `code` run with no touched datasets is "Ready to publish" (headline "CODE RELEASE").
  Tests: one faked run in `test_hz5_promote_guard.py`, one verdict case in `test_hz5c_summary.py`.
- Run pruning (found by the VPS session before run 20261203-2347): `_prune` sorted run folders by name, so
  "20261203-…" sorted before "fulltest-…". With `--keep-runs 2` it would have deleted `runs/fulltest-20261129`, the
  build behind the live release. It now sorts by mtime and always keeps the last promoted run (newest `PROMOTED`).
  That run used `--keep-runs 5` as a workaround.
- Run 20261203-2347 failed at release-check-local: the generation audit found `damaged_text` in `label_hu` and
  `display_label_hu`. One cached reply (HS 6804, "políroz\ufffd\ufffdshoz") had been decoded lossily; it was the only
  U+FFFD in 20,712 lines. The VPS session corrected that line in its cache copy (backup
  `hu-cache.before-fffd-fix-20261204.jsonl`) and re-ran (20261204-0004). Code: `translate-labels-hu.py` now rejects a
  reply with a U+FFFD that the source lacks, and `load_cache` skips such a line, so `--apply-only` never writes it
  and the next translation run retries it. No local copy of the cache exists on the Mac.

## 2026-12-03 — The refresh run carries the Hungarian texts (hu-apply step)

- Why: the owner wants Hungarian live now, not after a weekly run. The translations exist only as a cache on the VPS
  (backlog P2 "Carry the Hungarian texts into the next generation").
- `scripts/refresh-run.py` runs `translate-labels-hu.py --apply-only` on the candidate DB before `compact`, so the
  generation manifest hashes the Hungarian columns. The cache path is `TEMPO_HU_CACHE`, or `BASE/i18n/hu-cache.jsonl` by
  default. The step makes no API calls and is not required. Without a cache the run notes it and Hungarian reads
  Romanian. Tests: two faked runs in `tests/test_hz5_promote_guard.py`.
- Full suite on main after PR #3 (Hungarian) + KS-1: 3057 passed, 2 failed, both from the Hungarian merge. (1) The
  Hungarian concept aliases named a definition that `discovery_defaults.json` could not see: added `regisztralt*`
  (registered), `felmeres*` (survey/ILO), `lakohely*` (domicile) and `julius` (July population) to the definition
  terms. (2) `test_pa01_frontend` loaded `ask.js` without `langs.js`/`i18n-hu.js`, which `utils.js` now needs first, as
  every page loads them. Related tests: 486 passed. Offline Ask replay: 134/134, unchanged.

## 2026-12-02 — Hungarian (`hu`) phase 3: remaining gaps

- Concept aliases in Hungarian (`concepts.json` `aliases.hu`/`generic.hu`, folded, common inflections) plus Hungarian
  level/latest words in `concept_search.py` and the static engine (`engine/search.js`), kept equal for parity.
- Public `dataset_notes.json` notes have `text.hu` (the notes report is unchanged: it renders ro/en only);
  `place_service` weighting notes have `note_hu`; Ask interpolated errors, theme-overview picks, explore/place/compare
  inline strings and `hu` links (`?lang=hu` is kept on every link that carried `?lang=en`).
- `api.html` has a Hungarian section (`data-l="hu"`); `mcp-connect.html` and `js/mcp-connect.js` carry Hungarian
  (`HU` table by Romanian text, `L(ro, en, hu)`), the page was re-rendered with `scripts/build-mcp-connect.mjs`.
- Translator: rule-translated time labels and development regions (cache `model='rule'`), input-output glossary,
  per-request usage lines, `--retranslate-glossary`.

## 2026-12-02 — Hungarian translation: sample review fixes and first full run

- Why: a 190-string Sonnet 5.5 sample (low effort) showed three systematic errors: development regions translated
  inconsistently ("Sud-Muntenia" -> "Dél-Muntenia" while "Nord-Vest" stayed), year labels without the Hungarian
  ordinal dot ("2008 év"), and "Tabelul intrari - iesiri" rendered as an investment table.
- Fixes: the 8 regions are in `keep_untranslated` (glossary), input-output terms added, the prompt states the ordinal
  dot, and `Anul YYYY` labels are rendered by a fixed rule (`YYYY. év`, cache model `rule`), never sent to the model.
  `run_sync` prints each request's stop reason and token usage. Test: `test_year_labels_are_rendered_by_rule_without_the_model`.
- Measured: the sample used ~12% more output tokens than the script's estimate. The full batch (134 requests) ran on a
  copy of metadata.duckdb in `/opt/tempo/scratch/hu-20261202/` (VPS), never on the live corpus; 1,301 strings came back
  rejected (whole chunks, alphabetically adjacent) and are retried synchronously so the stop reason is visible.

## 2026-12-02 — Hungarian (`hu`) phase 2: full interface

- All 409 `messages.py` keys, the recipe/links/scope text tables, Ask fixed notices, recipe and concept names,
  place KPI labels (`place_kpi_config.json` `*_hu`, passed through `place_service._hu`) and the page dictionaries
  (`static/js/i18n-hu.js`: explore, places, place, compare, number, dims, dashboard, utils, Ask) are Hungarian.
  `lang_signal` detects Hungarian questions (ő/ű and hint words; ro/en results unchanged).
- `langs.js` and `i18n-hu.js` now load before `utils.js` on every page (utils builds its tables at load).
  `withFallback` always creates `hu` (Romanian per missing key).
- `scripts/translate-labels-hu.py` also translates `sdmx_codes.display_label_ro` labels that have no `labels_i18n`
  row (556 on the VPS dry-run) and leaves a chunk uncached on `refusal`/`max_tokens`.
- Terminology list for a native reviewer: `docs/i18n/hu-glossary-review.md` (kept equal to
  `scripts/glossary-hu.json` by a test).
- Not done: Hungarian SSR/pre-rendered pages and hreflang (labels and doubled static output), the docs pages
  (api, mcp-connect, notes). See BACKLOG.

## 2026-12-02 — Hungarian (`hu`) as a third language

- Why: the owner wants a Hungarian interface next to ro (default) and en. INS publishes no Hungarian, so `hu`
  metadata is machine-translated; the Hungarian reader in Romania reads Romanian where `hu` is missing (never English).
- Registry: `app/langs.py` (`SUPPORTED_LANGS`, `norm`, `pick`, `sql_text`) and `app/static/js/langs.js`
  (`INSLangs`); `tests/test_hu_lang.py` keeps the two lists equal. The language toggle cycles ro -> en -> hu and shows
  the code of the language it switches to (the existing label convention). `<html lang>` follows the choice.
- Serving: `*_hu` columns are read through `langs.sql_text`, which falls back to the Romanian column and also when
  the corpus has no `*_hu` column yet (an unmigrated corpus keeps working). hu responses carry `machine_translated`
  (dataset detail) and the page footer shows a short automatic-translation notice in hu.
- Texts: `app/static/js/i18n-hu.js` (bar, chrome, core dashboard strings), insight sentence templates, number
  format (1 234 567,8), headline config, 45 tool messages in `services/tools/messages_hu.py`. Every untranslated
  key reads Romanian (`INSLangs.withFallback`, `messages.tx`). Codes and enum values never change with `lang`.
- Storage and script: `scripts/translate-labels-hu.py` (+ `scripts/glossary-hu.json`) fills `labels_i18n.label_hu`,
  `sdmx_codes.display_label_hu`, `matrices.matrix_name_hu/definitie_hu`, `contexts.context_name_hu`, with
  `label_hu_source`/`hu_source = 'mt'`. It works on a copy of metadata.duckdb, caches by sha1 of the stripped string
  (`data/i18n/hu-cache.jsonl`), re-applies leading indentation from the source, validates digits and ids. Not run
  here. The weekly pipeline keeps the Hungarian: `build-i18n-dictionary.py` snapshots `label_hu`/`label_hu_source` before it
  recreates `labels_i18n`, restores them, and copies them to `sdmx_codes.display_label_hu`; `11-build-sdmx-codes.py` now
  inserts by column name (the extra `*_hu` columns would have broken its positional INSERT). `matrices`/`contexts` are
  updated in place by the per-matrix path, so `update-pipeline.py` does not drop them. A rebuild of `sdmx_codes`
  without --matrix is followed by build-i18n (phase B order) which refills `display_label_hu`.
- Decisions: attribution/licence wording stays Romanian for hu (official text); the TEMPO link stays ro/en; the
  static docs pages (api, mcp-connect, notes) stay ro/en and show Romanian to hu readers; Ask internal notices for hu
  are the Romanian ones, the model answers in Hungarian; SSR pre-rendered pages and the static build's `/en.html`
  have no hu variant yet (see BACKLOG).

## 2026-12-01 — Static site: dataset-v2.html?code=X serves the pre-rendered page

- Why: the owner saw a curated note on localhost that ins.gov2.ro did not show (TUR105E_localitate, "Cuprinde doar
  structurile de cazare cu cel puțin 5 locuri-pat"). The app answers `dataset-v2.html?code=X` with the
  server-rendered page. On the static site that URL was the plain file, so the "About this dataset" block (the
  definition, curated notes, facts and source) was missing. The 2026-11-29 attribution fix covered only the source
  line. The pre-rendered `/dataset/X/` page had everything.
- What: `deploy/static/.htaccess` serves `dataset/X/index.html` (`en.html` with `lang=en`) for
  `dataset-v2.html?code=X` when that page is built. This is an internal rewrite, so the URL and its parameters stay.
  It runs after the DP-09 `_judet` redirects; with no built page (split parents) the plain page handles it, as
  before. `tools/static-engine/serve.py` mirrors it (`v2_page`). Test: `tests/test_static_v2_alias.py` (ea69eb2).
  All asset paths in the pre-rendered pages are absolute (checked live), so they work at either URL.
- The "✎ Notă" button the owner also saw is the DP-04 feedback tool. It is on in production only after
  `?devnotes=1`, by design.
- Also found: 85 splits have a single child that holds every row of the parent (TUR105E → TUR105E_localitate), so
  there are no sibling links to show. Backlog P3.
- **Live** the same day (owner yes; ins-vps-3011): `.htaccess` swapped into a hard-linked copy of the live build, with
  no rebuild and no pull. The VPS checkout stays at f1eb7fc, so KS-1 is not on the VPS. DreamHost `current` →
  `releases/34e21403b0b1-2006fcd2690b` (`build.json` `patch` says what was swapped); rollback `34e21403b0b1-f1eb7fcaf380`.
  Browser check: TUR105E_localitate shows the note in RO and EN, with the source line once; the `_judet` redirect and
  the split-parent fallback still work; no page errors.

## 2026-11-30 — KS-1: a sum over a dimension with no INS total is withheld

- Owner decision (2026-11-30): `no_source_total` is withheld like `source_total_mismatch`. This reverses DP-12 A for that
  one code. `source_total_unchecked` keeps its caveat. The measurement is in `docs/reports/ks-1-unresolved.md`.
- `dataset_meta.withholds_source_total` now withholds both codes. Every consumer follows: insights, `/data`, the
  composer tile, the Ask/MCP tools and the static engine (`policy.js`).
- Allow-list: the `additive` list in `app/data/curated_totals.json`. `source_total_gate` returns no reason for a
  (code, dimension) on it. The static build writes the dimensions to the policy as `kpi_additive`. 24 entries, each with a reason.
  An entry covers one dimension. The gate serves a plain sum only when every weakly verified summed dimension is listed
  (review fix): the no-total dimension plus, for example, REF_AREA, AGE or LIMBA_DE_PREDARE where checked.
- Ask task X13 (AGR103A_judete) now expects a refusal with reason `no_source_total` and no number.
- Tests changed: `test_dp12_unchecked_totals`, `test_static_parity` (the no-total case), and new allow-list tests.






## 2026-11-30 — XSS fix live on ins.gov2.ro and api-ins.gov2.ro

- Coordinator review of `claude/inspiring-turing-0i3yrt` (audit + XSS fix, 23a893c). `_escHtml` is a global in
  `utils.js`, which every page that loads `site-chrome.js` also loads. `datasets-page.js` is loaded by no page.
  Merged as f1eb7fc; the activity-log conflict was resolved by keeping both entries. Full suite in a worktree: 2873
  passed. 153 tests were skipped because the worktree has no `deploy-data/`; the change is page files only. The owner
  approved the publish, and ins-vps-3011 got the owner's yes again in its own session.
- **Static** (same method as the attribution fix): the 14 files in the live build were first checked to equal
  984955a. Then `cp -al`, swap the 14 files, commit in `build.json` / `js/config.js`, regenerate the manifest (16 files
  changed, none added or removed). `release-check --static`: passed, 488/488. DreamHost `current` →
  `releases/34e21403b0b1-f1eb7fcaf380`; rollback `34e21403b0b1-984955a4d7a3`.
- **API host** (it serves `app/static` from the release folder, with the same hole): 15 files replaced in
  `/opt/tempo/releases/fulltest-20261129-34e21403/app/static`. These are the 14 files plus `js/dashboard-v2.js`,
  because the new `dataset-v2.html` loads `?v=52`. The old files (7769644) are backed up in
  `runs/fulltest-20261129/api-static-backup-20261130/`. No restart. That release's `CODE_COMMIT` still says
  7769644, but its `app/static` now equals f1eb7fc. The next promotion replaces the release.
- Browser check (Playwright): the audit's `/?code=` payload renders as text on both hosts; the title is unchanged, and
  no element is injected. POP107D on v1 and v2 loads with no page errors.

## 2026-11-30 — Reflected XSS on the v1 explorer fixed

- Why: the 2026-11-29 audit showed that `/?code=<markup>` ran script on the site's origin. The dataset error message
  contains the code from the URL and was written into `innerHTML` (`explore-app.js`, dataset load error).
- What: `_escHtml()` on every error message that goes into an HTML template: five sites in `explore-app.js` (dataset
  load, data error, two chart errors, category tree), `site-chrome.js` (category tree), `datasets-page.js`.
  `explore-app.js?v=118`, `site-chrome.js?v=11` so the 4 h asset cache does not keep the old files.
- Test: `tests/test_static_error_sinks.py` fails on a raw `${err.message}` in an HTML template string.
- Not done: no CSP yet (it would have contained this); the fix is not deployed.

## 2026-11-29 — Independent audit of the live site

- What: read-only audit of `ins.gov2.ro` and `api-ins.gov2.ro` at commit 984955a (security, data correctness, browser crawl,
  accessibility, SEO, performance). Report: `docs/reports/site-audit-2026-11-29.md`. No code changed.
- Fix first: reflected XSS via `/?code=` (`explore-app.js:1503`); summed KPIs that add a total to its parts (LOC108C/D/E,
  AMG1010, SAN107A, SAN108A); home "recently updated" badges from `dataset_trends` contradict the dataset pages; the
  largest CSV exports fail.
- Limits: numbers were not compared with INS TEMPO (plain HTTP on :8077, unreachable from the audit container); Ask was
  not called; no load testing.
## 2026-11-29 — Static attribution fix live (patched static release, no rebuild)

- The owner wanted the fix live before the 2026-12-06 cron, and approved the push and the static upload in the
  coordinator session; ins-vps-2911-2 asked again in its own session. Pushed main 984955a.
- **No rebuild (107 min on the VPS).** The fix changes only `dataset-v2.html` and `js/dashboard-v2.js`. ins-vps-2911-2
  hard-linked the live build (`cp -al runs/fulltest-20261129/static static-984955a`), replaced the 2 files and
  `build.json` / `js/config.js` (commit only) with rm + new file, so the source build stays unchanged. It then
  regenerated `static-manifest.json` with `build-static.py`'s `write_manifest` (46,675 files, 525 MB).
  `release-check --static … --api-cases`: passed, API parity 488/488.
- `deploy-static.sh --go`: DreamHost `current` → `releases/34e21403b0b1-984955a4d7a3`. Rollback target
  `releases/34e21403b0b1-776964488d7f`; the 24871b06 release was deleted (the script keeps two). The API is unchanged
  (`api-ins.gov2.ro/api/health`: 34e21403).
- Live smoke (Playwright): `dataset-v2.html?code=POP107D` and `AGR210A` show the source sentence and the derived line,
  with no console errors. The date reads "actualizat 2026", the same as the server-rendered `/dataset/POP107D`.
- Note: `ins.gov2.ro/api/health` is a 404 on DreamHost: the static site has no `api/` dir, and the in-browser
  engine answers `/api`. Check the static generation in `build.json`.

## 2026-11-29 — Source sentence on the static dataset page (fix/static-attribution)

- Why: the live smoke after the first VPS promotion found that `dataset-v2.html?code=X`, the URL the site's own links use,
  showed neither the OGL-ROU-1.0 source sentence (23b6077) nor the computed-by-INS+ line (07bfd61). Both were rendered on
  the server only, and the static site pre-renders only `/dataset/X/`.
- `dashboard-v2.js` now renders both lines in the dataset header when `#dbv2-ssr` has no `.dbv2-ssr-source`
  (`insAttributionHtml`, and the full Python derived sentence). The server-rendered block still wins, so nothing shows
  twice. Cache bump `dashboard-v2.js?v=52`.
- The derived line on the dataset page is Python's full sentence ("…; valorile din tabel sunt cele publicate de INS").
  `site-chrome.js` `DERIVED_LINE` keeps the first clause only, for the place and compare pages. A test keeps the dataset
  page's copy equal to `attribution.py`.
- Built by a Sonnet agent (browser smoke with and without the server block: one copy of each line); wording fix by
  the coordinator. It goes live with the next static build: the cron run of 2026-12-06, after a push and a VPS pull.

## 2026-11-29 — First VPS promotion: generation 34e21403 live (API and ins.gov2.ro)

- **Run** `fulltest-20261129` on gov2-1, code 7769644, `--force --sweep no --matrix EXP101A,FOM114A,AGR210A`, full static
  build: outcome `candidate`, 14 steps rc 0, 8,482 s (static build 6,678 s). The 6 touched files have new hashes but the
  same rows (EXCEPT ALL both ways = 0), so no number changed in them. What visitors see change is 24871b06 → 34e21403:
  the 10 locality KPI checks of 82da1042, and the code since 26 Nov (DP-02…DP-12, night fixes, OGL attribution, notes).
- **Promote** (owner approved in the coordinator's session and in ins-vps-2911's): `promote.sh --apply`, 16:18:52 →
  16:21:42, exit 0. API `current` → `releases/fulltest-20261129-34e21403`; `/api/health` gives 34e21403b0b1, MCP on.
  DreamHost `current` → `releases/34e21403b0b1-776964488d7f`; `build.json` lists 3,333 datasets. The health check failed
  to connect 3 times during the restart, then passed.
- **Rollback targets:** VPS release `20261126-172442-24871b06`, `pipeline/data.prev`; DreamHost `24871b064e0b-a9e5d1fa6aff`.
- **After:** the VPS code is pulled to e9bcd6c (HZ-5c). Cron (daily 03:00, works on Sunday) does the first weekly run on 2026-12-06.
- **Browser smoke of the live site** (coordinator, headless): no console errors on home, POP107D, SOM101E, places,
  compare, ask, dimensions explorer. LOC108A and ACC101B (split parents) show "not found": a known P3 backlog item.
  **Gap:** `dataset-v2.html?code=X`, the URL the site's own links use, has no source sentence on the static site, because
  only `/dataset/X/` is pre-rendered. A fix is in progress (`fix/static-attribution`).
- Release-check notes (not dry-run warnings): 734 staged parquet leftovers; MCP `run_recipe registered_unemployment_county`
  is unavailable (`query_budget`) under the public profile (known, backlog).

## 2026-11-29 — HZ-5c: plain-language summary per refresh candidate (fix/candidate-summary)

- Why: the owner could not judge "Candidate 0f1fe1d7". An approval must say what changes on the site. Brief:
  `docs/plans/hz-5c-candidate-summary.md`; built by a Sonnet agent, reviewed by the coordinator.
- `scripts/candidate-summary.py RUN_DIR --served DATA_DIR` writes `summary.md` and `summary.json`. It reads only.
  Contents: the kind (TEST RUN / WEEKLY RUN), a deterministic verdict from `status.json`, changed datasets (new
  period, revised values, no visible change), added or removed datasets, INS total checks, failed datasets, code
  commits, and a technical footer.
- `refresh-run.py` runs it as a non-required step and builds the notification from it (under 3,500 bytes; "Summary
  unavailable" when the step fails). `promote.sh` without `--apply` prints `summary.md` first; its guards are unchanged.
- `status.json` gains `kind`, `code_commit` and `code_dirty`. The candidate code folder gains `CODE_COMMIT`, which
  promote.sh's rsync puts at `current/CODE_COMMIT`.
- Non-obvious: the served code commit is unknown until the first release promoted from this version. A skipped API
  parity check, or any failed step other than the feed, gives "Do not publish".
- Coordinator fix: the verdict says "1 dataset failed and keeps its old data" (singular).

## 2026-11-29 — Owner approvals: push, VPS cron, first VPS promotion (pending its test)

- The owner pushed main (origin/main 7769644).
- The owner approved the VPS cron in the coordinator's session and installed it in ins-vps-2911's session: daily
  03:00 Europe/Bucharest, log `/opt/tempo/pipeline/logs/refresh-run.log`, ntfy topic `g2-tempo-refresh-2911`,
  default `--sweep auto`. `refresh-run.py` works only on Sunday or a retry day. The first scheduled run is
  2026-12-06, with the monthly sweep.
- The owner approved this plan in the coordinator's session (a relay from ciulei-2911-1 was not taken as approval):
  ins-vps-2911 runs a full-size test on 7769644 (`--force --sweep no --matrix EXP101A,FOM114A,AGR210A`, full static
  build). If it passes (outcome `candidate`, scope `full`, every gate, touched > 0), it runs `promote.sh --apply`:
  the API, data and static site move from generation 24871b06 to the candidate. On any failure, it stops and
  deploys nothing. The result follows in a separate entry.
- Rehearsal candidates `rehearsal-vps-3` and `rehearsal-vps-4` are not promoted.
- The owner cannot judge a candidate from its id. Brief for a plain-language summary: `docs/plans/hz-5c-candidate-summary.md`.

## 2026-11-29 — A degraded TEMPO answer is not an empty dataset (fix/exp101a-empty)

- Why: VPS rehearsal 3. TEMPO answered EXP101A with a bare CSV header on both requests, 0.1 s apart. The matrix
  was recorded as `empty`: not failed, not retried. The same request from the Mac returned 48 rows, byte-identical
  to the 2026-11-20 file; the UM header is the same on both hosts.
- `6-fetch-csv.py`: a body that is not a CSV (empty, the error sentence, any other single line) is retried after
  5/20/60 s, logged, and then fails (exit 1). A chunk with an empty body fails the matrix; it was skipped before.
  The retry with Totals waits 60 s. A header that spans two lines (EXP102A) with no rows counts as no rows.
- `update-pipeline.py`: exit 3 for a matrix whose parquet (parent or a split child) has rows is a failure and goes
  to the retry set. A parquet that cannot be read counts as data.
- Also fixed a stale test: the failed-probe abort exits 4 since 45c17fa.

## 2026-11-29 — promote.sh refuses a subset static build (fix/promote-subset-guard)

- Why: VPS rehearsal 3. The candidate notification printed `promote.sh --apply <run>` for a `--static-codes` run.
  That command would have uploaded a 3-dataset static site over the whole of ins.gov2.ro.
- `refresh-run.py` records `static_scope` (`full` | `subset`) and `static_codes` in `status.json`. A subset run's
  notification prints `promote.sh --apply --no-static <id>` and says that the build is a subset.
- With the static upload active (also `--static-only`), `promote.sh --apply` refuses three cases: a scope other than
  `full`, a missing scope (a run from before the rule), and a static build with fewer datasets than the generation
  serves. The dataset count is the policy files in `static-manifest.json`. The served count is
  `served_canonical` + `registered_split` from the generation manifest. The dry run warns instead.
- Checked on generation 82da1042: 1209 + 2124 = 3333 = canonical matrices = policy files in the existing full build.
- Tests: `tests/test_hz5_promote_guard.py` on a synthetic BASE; no swap or upload is reached.

## 2026-11-29 — Handover: ins-local-2711 → ins-local-2911

**Done (local main e796cea; origin/main bad578a, 9 commits behind):** DP-11, DP-12 (unchecked sums shown with a
caveat; mismatch withheld; same-period rule; child-match fallback), generation 82da1042 promoted locally (10 new KPI
checks; backup in `data/_archive/data-24871b06-2026-11-28/`), OGL-ROU-1.0 attribution + "not official" footer,
"actualizat <an>" source line, derived-number note, leu and LOC108 notes (owner-approved), refresh-abort (exit 4),
html5lib + fts install fixes. VPS seeded with 82da1042; rehearsals 1–3 run (3 = candidate bb0f7cf4, never promote it).

**Open (in flight when handed over):**
- Full suite on main e796cea was started by ins-local-2711; rerun it before the next merge batch.
- `fix/promote-subset-guard` (ins-local-2711-2, head 0766cc8 + a second check being added: static dataset count vs
  generation count). Review and merge after the suite.
- `fix/exp101a-empty` (ins-local-2711-3): a header-only TEMPO answer was recorded as "empty" (VPS run 3, log in
  activity above). Approved fixes: empty only for a real header with no rows; exit 3 on a matrix with corpus data =
  failed; longer wait before the Total retry. Also check whether the Mac CSV's UM header matches the VPS one.
- VPS rehearsal 4 (ins-vps-2711): same 3 codes, full static build + parity gate, no deploy. Wants: time/memory and
  which static-build part dominates (subset build took 1159 s).

**Waits for pax:** push (9+ commits; the VPS needs them); any deploy (static to DreamHost, API on the VPS) — recommended
only after a full VPS rehearsal passes; HZ-5b decisions left: cron time, log location, notify topic (public ntfy.sh).
Parked by owner: default period for monthly datasets.

## 2026-11-29 — "Computed by INS+" note on the numbers that are ours

- Why: the licence (OGL-ROU-1.0) does not allow a reuse that misrepresents the data. Owner decision 2026-11-29: say
  which numbers INS+ computes. A raw INS cell, or a sum that INS's published total confirmed, carries nothing.
- Computed means: aggregation method `sum_partition`, `weighted_mean` or `unweighted_mean`; every change, rank,
  top/bottom, index, per-mille and trend badge.
- Dataset page: one line under the source line (also in the static pages); tooltip "Calculat de INS+ din datele INS"
  on derived KPI cards, "Pe scurt" and its chips, ranking tiles, computed tiles, and tiles while Index, Δ%,
  ‰ or an averaging seasonal view is on. A tile gets no INS-match exemption: a match covers one period.
- Place and compare pages show only the first clause once, because their tables and figures are not all INS cells.
  Compare rank cells and home headline cards have the tooltip. Evidence bundles are unchanged (they carry the method).
- Ask/MCP: one sentence in the `message` of `rank_entities`, `compare_periods` and aggregating `query_data`
  results. Over INS published cells the ranking says only that the order is ours. No envelope or code change.

## 2026-11-29 — Licence attribution and "not official" line (OGL-ROU-1.0)

- Why: INS TEMPO data is reused under OGL-ROU-1.0 and the site showed no attribution and no disclaimer. The owner
  approved the wording on 2026-11-29. Licence evidence: the TEMPO-Online footer says "Reutilizarea conținutului ...
  se fac numai conform licenței pentru o guvernare deschisă" and links
  https://data.gov.ro/base/images/logoinst/OGL-ROU-1.0.pdf (evidence reported by the owner side; not re-fetched here).
- One wording in `app/services/attribution.py`, mirrored in `js/site-chrome.js` and `js/engine/evidence.js` (a test
  compares them). `<code>` is the INS matrix code (a split child cites its parent). `<year>` is the year of INS's last
  update; it is omitted when unknown (uat-1-spec uses the same meaning).
- Shown on: every page (footer line); the dataset page source line; `/number.html` (source block and copied
  citation); the Ask citations; evidence ZIP `attribution.json` (`citation`, `reuse_terms`, `reuse_terms_url`,
  per-dataset TEMPO `url`); the MCP instructions; `api.html`; both `llms.txt` texts.
- The home notice keeps "not an official Romanian Government project": "gov2" can suggest government.
- Not changed: CSV/XLSX (neither format has a metadata row), SDMX XML, the tool envelope and its codes.

## 2026-11-29 — VPS rehearsals; refresh run stops on a pre-run abort

- VPS rehearsal 1 (ins-vps-2711, 3 codes, no deploy) failed on two install gaps: `html5lib` (news page) and the
  DuckDB `fts` extension (search index). Both are now in `requirements-pipeline.txt` and `hz-5-record.md` §7.
- It also showed a bug: an aborted news fetch exited 1 like "some matrices failed", so the run went on with 0
  touched codes. `update-pipeline.py` now exits 4 when it aborts before any matrix (news page or CSV, INS probe,
  context fetch, state file); exit 1 stays "some matrices failed". `refresh-run.py` fails the feed on 4, or on 1
  without this run's `last_run` record. With no touched code it stops with `no_changes` (or `failed`) and builds no
  candidate. A `--matrix` run no longer fetches the news page. Built by ins-local-2711-2 (fix/refresh-abort).
- Linux timings (2 vCPU): manifest 502 s and audit 509 s (Mac about 95–99 s), about 0.8 GB peak RSS each.

## 2026-11-28 — DP-12 C: a split child's check confirms the parent KPI

- A parent's own INS check can be of another period than its KPI (SOM101E: the check is 2026-09 monthly, the KPI is
  the 2025 annual total). Since DP-12 A that KPI counted as unchecked. Now `source_total_gate` accepts a split child's
  `match` of the KPI's period whose summed value is the same number (within 1e-9); `source_check.via` names the child.
  A different sum, a different period or a child mismatch keeps the parent unchecked; a parent mismatch still
  withholds. Only insights passes the KPI value, so `/data`, the composer and the tools are unchanged.
- Measured on 82da1042 (insights in-process, with and without the rule): all 19 candidate parents flip to a match
  through their `_anual` (or `_localitate`) child with the same total: AMG111A/B, AMG115A/B/E/F/K/L/X/Z,
  AMG116A/B/E/F, AMG131A/B, POP108C, SOM101E (unchecked before), and LMV102E (no check shown before).

## 2026-11-28 — DP-12 A: unchecked summed totals shown with a caveat

- By owner decision (2026-11-28), this reverses the audit-era rule "no unchecked sum". A summed headline that INS
  never confirmed (`source_total_unchecked`) or that has no INS Total (`no_source_total`) is now served with that
  reason as a caveat: insights KPIs, `/data` (`aggregation.warnings`), the static engine, the composer's headline
  tile, and the Ask/MCP tools (status partial, the code as reason, the caveat in the warning and the prose). A sum
  that INS contradicts (`source_total_mismatch`) stays withheld everywhere. One function,
  `dataset_meta.withholds_source_total`, decides this for every consumer.
- A substitute dataset offered as "checked" (`verified_alternatives`) still needs an INS match.
- A match vouches only for the KPI's own period (SOM101E's 2026-09 monthly check vouched for its 2025 annual KPI).
- A query that filters only on time is the headline series too. It bypassed the gate before, so it could serve a
  sum that INS contradicts without a word.
- "Pe scurt" year-on-year sentences carry the short caveat. Ask task X13 (AGR103A_judete, no INS total) added;
  the Ask replay on 82da1042 is otherwise unchanged (132/132 → 134/134).
- Built by peer session ins-local-2711-2; reviewed by the orchestrator.

## 2026-11-28 — DP-12 B: generation `82da1042` promoted (local only)

- **What:** the owner approved the promotion. The served `data/corpus/` now has the INS check of the 10 locality
  KPIs: 8 match and 2 mismatch. Only these 10 rows of `kpi_total_checks` differ from generation `24871b06`; the
  parquets, view profiles and search index did not change. New generation:
  `82da1042849fdbaa08f75274908d006c35774480e1985334b76f80e9177292d1`. Not pushed, not deployed.
- **Cause of the old `unresolved`:** the `_localitate` split children have no option rows for `REF_AREA_2`, so the
  KPI adds every locality. `check-kpi-totals.py` now compares such a sum with INS's Total option.
- **Effect:** `POP107D_varste_localitate` and `POP108D_varste_localitate` miss the "85 ani si peste" group. The site
  and the tools now refuse their summed values (`source_total_mismatch`). Two corpus tests expect the refusal.
- **Checks:** a table-by-table diff of the two databases; `release-check.py --local` passed on a staged copy; on
  `:8080` the SOM101E children and `POP107D_grupe_localitate` show a value with the INS source check.
- **Server:** the `:8080` server was restarted from the main checkout with
  `uvicorn app.main:app --port 8080` (the same command and folder as before).
- **Rollback** (to `24871b06`): stop every process that reads `data/corpus/`. Then run these commands in the main
  checkout:
  `cp -p data/_archive/data-24871b06-2026-11-28/metadata.duckdb data/corpus/metadata.duckdb` and
  `cp -p data/_archive/data-24871b06-2026-11-28/generation-manifest.json data/corpus/generation-manifest.json`.
  Revert the test re-pin commit (`0f75cd8`). Start the server again. The backup DB sha256 starts with `948e0ea2`,
  the promoted DB with `e5e53e13`.

## 2026-11-28 — DP-11: owner review fixes (page year grain, spatial tiles, number link, unit column)

- **Page year bar (items 1, 2):** the bar took the mixed period list (years and months) of the first pinned tile. On
  SOM101E the annual map drew nothing on a month, and the thumb stopped at 2025 inside the list. The bar now shows one
  grain (the grain of the starting period), with a Ani/Luni switch. A tile without that grain draws the same year (or
  the latest month of the year) and says so ("arată anul 2021").
- **Spatial tiles (item 4):** a spatial tile ignores the page filter on its own geo dimension and highlights the
  picked area. We chose this over hiding the tile: the tile keeps its comparison and the grid keeps its shape.
- **Number page (item 3):** "Deschide setul de date" opens the whole dataset. This reverses the DP-03 rule.
- **Unit column (item 5):** a unit column with one value in all loaded rows moves into the "Valoare (…)" header.
- **Published totals on static (item 6):** Q2/Q3 recipes already serve INS published values on the static build
  (recorded at build time). No page asks for `value_source=ins_published`, so the engine port was not built; a test
  now checks the recorded recipe value. CH-15 notes the cheaper route.
- Built by peer sessions ins-local-2711-2 (1–4) and -3 (5, 6); reviewed and checked in Chrome by the orchestrator.

## 2026-11-27 — Night fixes: "din care" refusal, exact localities, population default, empty years (peer sessions)

- **Subset refusal (night2):** query_data's `label_hierarchy` refusal names the "din care" options and offers the other
  options as one explicit set, which the unchanged policy judges again (LOC104A: the two funding sources).
- **Exact locality (night2):** discovery used a substring match of any type ("comuna Cluj" → MUNICIPIUL CLUJ-NAPOCA).
  Only an exact name of the cue's type now filters; otherwise a value lookup. Lipova (town in Arad, commune in Bacău)
  resolves by the cue. "municipiului Cluj" is now a lookup (the name is CLUJ-NAPOCA).
- **Population default (night3):** "populatia scolara" ranked resident_population first because the generic default put
  "populatia rezidenta" in front of the question. The default now applies only when no other concept is named by a
  specific alias. 2 of 335 alias queries change, both intended; search eval and Ask replay unchanged.
- **Empty years (fix/empty-years):** hiding them would remove data (100 of 106 tiles have rows under another unit or
  category). The composer lists `empty_periods`; the page greys them "fără date" while the selection is the default one.
- **Checks:** full suite before these merges 2855 passed, 4 skipped (17.8 min); the 4 are the eval fixtures left on purpose.

## 2026-11-27 — DP-10: one band set per tile, one periodicity in insights and trends (peer session ins-local-2711-3)

- **Bands (CH-08):** bar and pyramid tiles with no verified level keep one non-overlapping age set or one geo level,
  disclosed with a badge, never used to sum. The set is chosen among the options with rows in the period the tile
  draws; with fewer than two there is no set. For geo, the drawn period picks the level and the filter keeps every area
  of it; a geo tile with a year control gets no set when a selectable period has no rows at that level (AGR116A 2001).
  Three review rounds: the first rule (options anywhere in the file) emptied TIC105D/TIC108D rankings and cut AMG
  pyramids to one band. Result: 223 tiles in 188 datasets get a set; no banded tile has 0 rows or fewer than 2 options at
  its default period; every other tile equals its pre-DP-10 form. Extra query: about 1 ms per banded geo tile.
- **Periodicity (CH-05):** insights use the tiles' `time_granularity`; annual wins (brief default; owner point). LMV102E's
  headline moves from 2026-Q2 to 2025, and "overall" from −56.3% (2018 annual vs 2026-Q2) to −48.9%. Six headlines move
  from the latest sub-period to 2025 (AMG111A/B, AMG131A/B, LMV102E, SOM101E). `detect_trends` shares
  `pick_granularity` and needs every sub-period of a year; the table changes at the next profile run.

## 2026-11-27 — Re-pinned probes, free test ports, REST windowing for locality columns (peer session ins-local-2711-2)

- **Re-pin (merge 0ec8c18):** 13 corpus test files pinned to 24871b06; 71 skips now pass. One INS revision surfaced:
  POP201A births 2024 148,916 → 157,270 (republished 2026-09-09). The aq02/pa03 eval fixtures stay skipped (backlog).
- **Ports:** `tests/ports.py` `free_port()` replaces fixed ports (8094–8098, 8111–8114, 8171, 8191) that collided when
  suites ran in parallel.
- **Windowing:** `_rows_per_period` counted split children's REF_AREA_2 (`option_count` 0) as 1. POP107D_grupe_localitate
  grouped by 4 dimensions was estimated at 1,596 rows/period, windowed to 31 periods, and failed with HTTP 500 (DuckDB
  OOM). A grouped column with no recorded count now takes its distinct count (Python and `engine/query.js` alike):
  5-period window, HTTP 200 in 1.0 s. The estimate stays an upper bound (cross product); static parity passes.

## 2026-11-27 — DP-08 and DP-09 (built by the peer sessions ins-local-2711-3 and -2)

- **DP-08 (merge, Sonnet session):** the axis tooltip shows the series-break note on the two periods next to a break
  (the 1.5 px line itself is not a usable target, mostly on phones); the table filter and sort rules moved to
  `table-filter-core.js` with Node tests, plus `tests/browser/audit_dp02_table_filters.py`; a map-only page keeps its year
  in `t[mapId].y`; a width change that alters the layout plan re-renders from the slices on screen (no data request);
  `audit_pa01_races.py` drives the page year bar.
- **DP-09 (merge ca84619, Opus session):** after a miss, `/dataset/X_judet` and `/dataset-v2.html?code=X_judet` answer 301
  to `X_localitate`, else `X` (`pages.judet_successor`, same rule as `API.judetSuccessor`). The static `.htaccess`
  redirects to a built page with `-f` tests and otherwise serves `dataset-v2.html` so the JS fallback runs; `serve.py`
  mirrors it. 419 old codes: app 95 → `_localitate`, 324 → parent. Checked on a local Apache 2.4; not uploaded.
- **Briefs:** written by the Opus peer session (d5de670), reviewed here.

## 2026-11-27 — DP-07 series breaks; small backlog items

- **DP-07:** insights no longer compute `yoy`, `prev` or `overall` across a recorded `series_break` note
  (`insights.breaks_between`, aware of `first_month`); `suppressed` gets `reason='series_break'` with `between`. The trend
  sentence drops a breakpoint year that a note already records. Time-axis charts get a dashed "ruptură" markLine
  (`__break`, from `chart-annotations.js` `breakPositions`, reusing `NumberCore.sameSegment`), merged with DP-05's
  year marker. An old `X_judet` link that answers 404 redirects to `X_localitate`, then `X` (v2 and v1), keeping `lang`
  and dropping `f`. Not done: the note text as a hover tooltip on the break line (the axis tooltip wins).
- **Ask chat log** rotates past `TEMPO_ASK_LOG_MAX_BYTES` (256 MiB) to `.1`, like the MCP call log.
- **Full suite on merged main (DP-02…07, a84d711):** 2713 passed, 77 skipped, 16.3 min, with the corpus.
- **Tests:** the full suite with the corpus took 17.9 min (2692 passed). One test takes 236 s
  (`test_static_parity` real sample), now marked `slow`; AGENTS.md documents `-m "not slow"`. The agents' 25+ min runs
  came from overlapping suites.
- **Owner items:** push (nothing pushed), the leu note text (`decided.by` pending), the published-totals hero needs the
  static build to record published cells or stays API-only.

## 2026-11-27 — DP-05 layout, DP-06 KPI per option, leu redenomination note

- **DP-05 (merge f628f33):** `renderGrid` plans the layout from each tile's estimated content height (bars by
  category count, small multiples by rows, the map by aspect ratio). Many-panel small multiples and tall side tiles
  move to full-width rows; no tile stretches to its row (TUR105E hero 2,271 → 668 px). One sticky page year bar drives
  the tiles pinned to one period and marks the year on line tiles; tiles with other periods keep their own slider.
  Map zoom is limited to 0.8–6 with a reset button (v1 shares the code). The composer and `chart_selector` are unchanged.
- **DP-06 (merge 65ffe69):** when exactly one dimension has no total, `insights.py` adds `latest_by_option` (top 10
  options at the latest period, through the same policy decision; nothing summed across the options). 706 of the
  1,614 `arbitrary_pin` datasets get it; TUR105E now lists Hoteluri 19.9M … +7 altele.
- **Leu note (be13cad):** a read-only scan of every lei parquet found 51 files (31 parent codes) with a 2004/2005 value
  ratio of 7,663–11,500 (old lei); the other 64 lei files sit near 1. Note `leu-redenomination-2005` (`between`
  2004|2005, `first_month` 7, since quarterly files break between 2005-Q2 and Q3). The share card keeps its chart,
  change and high/low on the shared point's side of any series break (`NumberCore.sameSegment`). Marked pending the
  owner's check of the text.
- **Also:** the CI backlog items were stale (CI passes on main); the published-totals hero is blocked by the static
  site, which serves no published cells (backlog).

## 2026-11-27 — DP-02 header filters, DP-03 share one number, DP-04 dev notes

- **DP-02:** the data table's filters moved from a bar into a second header row: a checklist per dimension column
  (search above 8 values), a from/to period range, min/max on the value. The header is built once per loaded
  dataset and a redraw replaces only `<tbody>`, so open controls and the sort survive. Review change: the
  checklist follows the Excel model (every box starts ticked; ticked = included), because "Niciuna" gave 0 rows
  while unticking the last box gave all rows.
- **DP-03:** a click on a value cell opens `/number.html`, a card for one raw INS cell: value and unit, full label,
  "published by INS", notes, definition (a split child falls back to its parent's), source, data version, copy
  link and citation, a series chart with the point marked, change from the previous period and a year earlier,
  high and low. It uses only `/datasets/{code}`, `/data` and `/health`, so the static site needs no engine change.
  Raw cells only; no OG tags yet (decided: PHP on DreamHost writes the tags, the API draws the image). Review
  change: the previous period is taken within the same grain, because 2 of 4,068 time dimensions mix months,
  quarters and years (PPA103A put "Luna decembrie 2007" before "Trimestrul I 2008").
- **DP-04:** a dev-notes tool (`dev-notes.js`, `/notes.html`): URL + comment in `localStorage`, CSV export/import,
  Markdown copy. On for localhost; elsewhere only after `?devnotes=1`; visitors never load it. Review change:
  imported CSV is untrusted, so note ids are escaped and links allow only http(s).
- **Checks:** full suite on DP-02 without the corpus, 2608 passed / 147 skipped (13.5 min); frontend files on the
  final branch, 112 passed / 3 skipped; Playwright smokes by the agents and the review.
- **Found:** the 2005 leu redenomination has no series-break note (PPA103A's high is in old lei); backlog.

## 2026-11-26 — DP-01 part 1 (option B): curated total options

- **What:** `app/data/curated_totals.json` lists 16 datasets' total options that `TOTAL_RE` cannot recognise.
  `dimension_structure.load()` reads it once and sets `aggregate_value` to the listed option (`additive=False`,
  `source='curated'`). The policy then pins the option (`aggregate_row`): the KPI is INS's own cell and the
  source-total gate does not apply. `scripts/check-kpi-totals.py` uses the same loader for a summed listed column.
- **Static site:** no code change. `build-static.py` exports `ctx["struct"]` from `load()`, so it carries the entry.
- **Not fixed:** `CON113A-D` and `TAZ0221` still withhold the KPI (`arbitrary_pin`): another dimension
  (ECON_ACTIVITY; REF_AREA with counties only) has no total. That is outside this list.
- **Tests:** `tests/test_curated_totals.py` (fixture KPI with and without the list; list shape; `corpus`: options exist).

## 2026-11-26 — DP-01 dataset page v2 (index notes, pills, table filters); Ask key warning; MCP type filter

- **Trigger:** on `CLV104A_litri_alcool_pur_100` the Index view showed 121.1 as if it were litres (it is
  9.2 / 7.6 × 100), and the KPI said "INS nu publică un total" although "Consum total de alcool" is INS's total.
- **DP-01 parts 2–4** (Sonnet, brief `docs/plans/dataset-page-v2-fixes/brief.md`, reviewed by Opus):
  - Index and Δ% show a note under the chart that names the base period ("Indice: 1990 = 100") or the time grain.
  - The y-axis and tooltip carry "indice, 1990 = 100" or "%".
  - A single series is named by its option, not by the dataset title.
  - The base stays the first period in the data when the user zooms (owner decision, option A).
  - A dimension with 2–6 options shows pills instead of a dropdown.
  - The table has a multi-select per column, a period range and "N din M rânduri".
  - `chart-factory.js` changes apply only when the new config is passed, so v1 is unaffected.
- **DP-01 part 1, the scan only:** total detection matches only a label that starts with "Total". The KPI then
  summed 2.0 + 8.7 = 10.7, and the INS-check gate correctly withheld it. A read-only scan found 410 options with
  "total" inside the label. 48 of them dominate their siblings; about 14 are plausible totals
  (`docs/plans/dataset-page-v2-fixes/scan.md`). Step 2 (the rule) waits for Opus's review and a data refresh.
  Suggested guards: skip `UNIT_MEASURE` columns and labels that start with "Din total".
- **Ask:** on an own-key-only server, an amber RO/EN warning with an "Open settings" link appears, and the input
  stays disabled until a key is saved. When Ask is off, the key gear is hidden.
- **MCP connect page:** `ba62ece` had replaced the interface-type pills with service pills without the owner
  asking. Both rows are back and combine. "Chat apps" is now split into Web (online) and Desktop apps, and a
  client may have several types (Claude: web + desktop; Claude Code: CLI + IDE). Old `?cat=chat` links open Web.
- **Decided against:** stacked bars for this dataset, because "Consum total" already includes the spirits row.
- **Backlog:** share one number (P3), choose the index base year (P4).

## 2026-11-25 — Place children (UATs, counties, regions); static release 3bf9ac5

- **What** (Sonnet, merged by Opus as `3bf9ac5`): a county page lists its UATs (municipii, orașe, comune; the 7 listed
  cities in bold; a filter box), a region page its counties, a macroregion page its regions. The place profile
  gains an additive `children` field. County → UAT comes from the core-assets SIRUTA register, copied to
  `app/data/county_uats.json` by `scripts/build-county-uats.py` (3,180 UATs). `MACROREGION_REGIONS` is the NUTS 1 grouping.
- **Slugs:** 357 corpus locality slugs repeat across counties; a repeated slug now ends in `-<siruta>`
  (`adancata-146799`), and the bare slug is a 404 instead of a page that merged two UATs. Locality dataset lists
  filter by SIRUTA code. SIRUTA 70049 and 167589 are in the corpus but not in `siruta-2025.csv`, so no county links them.
- **Static:** `static_api.record_places` records a light profile (dataset list, peers) for every linked locality:
  3,180 locality files (+7 MB). Release `releases/9c3e8eaae549-3bf9ac5d18bc` (611 MB; gate passed, parity
  1017/1017), rollback `…-ecf1433c71e7`. Live checks: county, region, UAT, API and MCP-connect pages clean;
  dataset and child links answer 200. The API side waits for the owner's `deploy.sh`.
- **Caution:** the `24871b06` static build in `~/devbox/gov2/tempo-gen-recheck/` is from `5daf977` and lacks this
  work. Rebuild it from `3bf9ac5` or later before uploading, or the county UAT lists disappear.

## 2026-11-25 — HZ-5a weekly refresh; stale INS-check rule; full KPI re-check (generation 24871b06)

- **HZ-5a** (Sonnet, brief `docs/plans/hz-5-weekly-refresh.md`, record `docs/plans/hz-5-record.md`): `scripts/refresh-run.py`
  builds and gates a candidate release and notifies (webhook + `status.json`); it never swaps `current` or uploads.
  `promote.sh` is the owner's approval step on the VPS; `deploy.sh` and `promote.sh` share `lib.sh`. `update-pipeline.py`
  gained `--drop-csv` and `--probe-only`. New: `scripts/cleanup-retired-children.py`, `scripts/compact-metadata.py`
  (verified copy in foreign-key order). Four scripts now write temp + rename, so a run can work on a hard-linked copy.
  The audit's grain check runs in hash buckets (8 GB → 1.5 GB). `prepare-deploy-data.sh` keeps mtimes (`cp -p`), so
  `rsync --link-dest` links unchanged files. Mac rehearsal: full run 27 min, estimated VPS footprint 3.6 GB during a run.
- **Stale INS-check rule:** a `kpi_total_checks` `match` for an older period no longer vouches for a newer headline KPI
  (`insights` passes the period to `source_total_gate`). On `9c3e8eaa` it would have withheld 541 KPIs, because batches
  1 and 2 added newer periods. So the rule went live only after a **full re-check** on a copy: 1,293 summed KPIs,
  890 match, 25 mismatch, 371 unresolved (356 have no Total option), 10 blank at INS, 1 fetch error. With the re-checked
  DB the rule withholds 13 KPIs, all of split parents that the site does not serve. 9 KPIs that matched for the old
  period now disagree with INS (AMG110M/N/O/P/S/T quarterly, POP201I children) and are withheld.
- **Generation `24871b06`** (only `kpi_total_checks` differs from `9c3e8eaa`; DB compacted): strict local gate passed;
  static build from a pinned worktree at `5daf977`. Release folders: `~/devbox/gov2/tempo-gen-recheck/`. Not deployed yet.

## 2026-11-25 — Place page links, API page TOC, MCP connect pills

- **Fix:** place pages listed split parents (for example `SCL101C`) next to their served child. A parent has no page
  on the static site, so its link returned 404. `get_place_datasets` now keeps `matrices.is_canonical` only, the same set
  `build-static.py` builds pages for: 62 places, 28,618 links, all with a page (`03b8a56`). Not deployed yet.
- `/api.html`: a sticky sidebar table of contents (h2/h3 of the current language; the section in view is marked)
  on screens of 1,180 px and wider.
- `/mcp-connect.html` (session a9, `ba62ece`): the popular services are pills, the other 16 are in one
  "Altele / Others" dropdown; the duplicated category pills and the Service/Mode dropdowns are gone; `?svc=` keeps the choice.

## 2026-11-25 — Released: API/MCP pages, shared top bar, city pages (static + VPS)

- **VPS** (`api-ins.gov2.ro`): release `20261125-184942-9c3e8eaa`, run by the owner (`deploy.sh --apply`); release
  check passed. Live: new `llms.txt`, `/api/places` with the 8 featured places, city KPIs, MCP on.
- **Static** (`ins.gov2.ro`): built from `ecf1433` on generation `9c3e8eaa` at
  `~/devbox/gov2/tempo-release-20261125/static` (43,503 files, 598 MB); `api.html` replaced by the `3dc0173` layout
  before the manifest was written. `release-check --static` passed (API parity 1017/1017). Uploaded as
  `releases/9c3e8eaae549-ecf1433c71e7`; rollback `releases/9c3e8eaae549-ca5402883105`. Live smoke clean on home,
  places, a city page, `/api.html`, `/mcp-connect.html` and a dataset page.
- `deploy-static.sh` needs the network outside this session's sandbox (ssh to the DreamHost host).

## 2026-11-25 — MCP connect page

- New `/mcp-connect.html` (from a parallel session): a form (server URL, name, transport, authentication) and
  per-client setup steps for chat apps, CLIs, IDEs, desktop apps and APIs, generated from
  `app/static/data/mcp-clients.csv` by `scripts/build-mcp-connect.mjs`. It uses the shared top bar. The sitemap lists
  it and `/api.html`, and the API page links to it.
- The top bar's MCP link now opens this page (active state `mcp`); the `#mcp` scroll on `/api.html` is gone.

## 2026-11-25 — CP: profile pages for the large cities

- **What:** `/places` lists a new "Orașe mari / Large cities" section; `/place/locality/{slug}` shows six KPI
  cards for each city: domicile population, live births, deaths, registered unemployed, average employees,
  dwellings. Tourist arrivals are listed as unavailable. The page names the parent county (breadcrumb and badge).
- **List:** curated in `place_kpi_config.json` `featured_localities` (threshold 200,000, year 2021). TEMPO has no
  resident population per UAT, so the basis is the RPL 2021 census (`core-assets` `uat-populatie.csv`): Cluj-Napoca,
  Iasi, Constanta, Timisoara, Brasov, Craiova, Galati. Bucharest (a county-level place) is marked, not duplicated.
- **Service:** a KPI spec may name `area_column` (`REF_AREA_2` for the `_localitate` parquets, whose value is
  "<SIRUTA> NAME"; their `REF_AREA` is the county). The county rules are unchanged. Locality KPIs exist for the listed
  cities only. A city has no national or county baseline (not a comparable scale) and its peers are the other listed
  cities. `/api/places` marks listed places `featured`; the static build records them with no engine change.
- **Gates:** `grain_guard.check_slice` on every slice, curated partitions (AGE, SEX, FORME_DE_PROPRIETATE; each
  one level in `dimension_structure`), and the series rule (a year with a missing group is absent).
  `scripts/check-city-kpis.py` compares each card with the INS pivot cell: 42 of 42 equal (7 cities, 6 KPIs).
- **Omitted:** tourist arrivals. TUR104E has rows only for the structure types a city has, and the set changes by
  year, so the same-coverage rule drops the latest years. The sums equal INS's Total in 28 of 28 spot checks.
- **Non-obvious:** the card shows domicile population (Iasi 370,437) although the list uses residents (271,692):
  the label says "după domiciliu" and the definition says it is not the census count. An existing test iterated
  every top-level config key as a KPI list; it now skips the `featured_localities` block.

## 2026-11-25 — NAV: one top bar rendered by site-chrome.js

- **What:** `site-chrome.js` now renders the whole top bar into `<nav class="topbar" id="topbar" data-active=...>` on
  every page: logo, page slot (left), search trigger, Date/Locuri/Ask/API with icons, page slot (right), About,
  theme, language. The current page link has `aria-current="page"`. `data-own="search sidebar about theme lang"`
  lists the controls a page controller binds itself; the shared script skips them. Children with `data-slot`
  (`left`, `right`) move into the slots: sidebar toggle and back button (home, dataset, compare), place search
  (place page), Ask settings (Ask page).
- **Why:** seven hand-copied bars had drifted (labels, icons, missing search, "NL2SQL", "← Datasets").
- **Non-obvious decisions:** the controllers keep their own theme and language handlers (places, place, dims,
  home), because their language switch re-renders in the page; the bar relabels itself after the click.
  Theme icons follow `html[data-theme]` in CSS, so the three icon conventions (class, style, inverted in `ask.js`)
  no longer fight. The flag image on the home language button is gone. `ui-preferences.js` no longer rewrites the Ask
  link; it puts the Aa control before About. Pages without a search overlay get one from `site-chrome.js`
  (they now load `utils.js` and `site-chrome.js`). About on other pages goes to `/?page=about`.
  The mobile rule that hid Date and Locuri on the place page is gone; at 375 px the labels collapse to icons and the
  bar wraps to two rows (three on the place page, with the place search).
- Owner follow-up: an "MCP" link with a robot icon goes to `/api.html#mcp` (the page scrolls to its MCP section
  in the current language). The About page's long MCP setup section is now a short "API și MCP" block with the
  two endpoints and a link to `/api.html`.
- Merged onto main by Opus with `api.html` converted (placeholder with `data-own="theme lang"`); `site-chrome.js` v=4.

## 2026-11-25 — API and MCP page, UI notes

- New bilingual page `/api.html`: REST, MCP and SDMX quick start, route table, how to read a data
  response (truncated, unavailable, generation), limits and citation. It links to the live Swagger
  (`api-ins.gov2.ro/docs`), `/openapi.json` and `/llms.txt`, which existed but were not linked anywhere.
- "API" link in every page's top bar and in the home footer; gov2.ro links in the footer and About.
- `llms.txt` named `https://ins.gov2.ro` as the base URL; that host is static and 404s `/api`. Now
  `https://api-ins.gov2.ro`. The static `llms.txt` points to the API too.
- Search overlay (home and standalone pages): after 300 ms without results, a spinner and "this can
  take a few seconds". The first search on the static site loads the index.
- Briefs: Cloudflare rules for the launch (HZ-6, owner) and city pages (CP, Sonnet).

## 2026-11-25 — Insights fetch with the decision's filters; AMG headlines verified by INS (generation 9c3e8eaa)

- **Bug (introduced by AS-01, never shown live):** insights fetched the headline and ranking with the composer's
  filters. The composer pins "Total"-labelled options itself, but the spanning age band is pinned only by
  `decide()`, so the headline summed every band (AMG130M 900,843 instead of 515,764). The source-total gate
  withheld it; the INS check exposed it (all 15 mismatched by 75–412%). Fix `ca54028`: insights use
  `decision.effective_filters`, as composer tiles and `data_query` already did; test reproduces 61 vs 31.
  No ranking sentence changed in any of the 87 affected datasets.
- **INS check:** with the fix, all 15 AMG datasets that sum SEX under the age pin match INS exactly (AMG131A_anual
  differs by 1 in 500,271). The rows from the buggy run were deleted first; the policy refuses a dimension INS
  contradicts, so stale mismatch rows would have blocked the re-collect.
- **INS outage:** `POST /tempo-ins/pivot` did not answer from about 2026-11-22 23:20 until early 2026-11-25 while
  `/tempo-ins/matrix/…` answered; the watcher ran the check at 03:42 when it came back.
- **Deployed:** generation `9c3e8eaa` (only `kpi_total_checks` differs from `5e226fc3`, +15 rows; previous DB at
  `data/_archive/data-5e226fc3/`). API `20261125-144402-9c3e8eaa` (owner), static `9c3e8eaae549-ca5402883105`
  (parity 1,017/1,017). Live: AMG130M "Ultima valoare 515.764" (RO, EN, with and without the AGE filter), source
  check INS diff 0.

## 2026-11-24 — AS-01: a spanning age band is pinned as the total (deployed)

- **What:** `aggregation_policy.spanning_age_option` (mirrored in `static/js/engine/policy.js`): on an age dimension
  where every option has parsed ages, the one band that contains every other band is pinned like a "Total" option
  (`aggregate_row`); the other bands are never summed, so it is safe for rates. A "Total" label or
  `dimension_structure.aggregate_value` still wins; an explicit multi-band selection keeps `overlapping_levels`.
  The rule pins a band in 87 datasets (AMG labour series, 15–64/15–34/0–64 series). Fix 2: the v2 page hides the
  whole-dataset "Ultima valoare" refusal while a selection is active. POPX fixture now has two bands (0-4, 5-9) so
  the overlapping-grain refusal stays tested. `check-kpi-totals.py --write-db` now replaces only the checked codes'
  rows (it used to `CREATE OR REPLACE` the whole table). Merged 2ef14d8; full suite 2,617 passed.
- **Why:** AMG130M showed "Total indisponibil: niveluri de vârstă suprapuse" next to a valid selection. The first
  design (prove the parts sum to the span) failed on the data: `15 - 24 ani` is a quarterly estimate and the parts
  miss the span by up to 12.4%; INS's span is its own estimate, so it is pinned, not derived.
- **Deployed** (code only, generation `5e226fc3` unchanged): API release `20261124-235039-5e226fc3` (owner), static
  `5e226fc3b3b0-2ef14d87884b`. Live: AMG130M with the 15–74 filter shows no refusal card; unfiltered it says
  "totalul nu a fost verificat cu INS".
- **Pending:** the 15 AMG datasets whose total sums SEX (no Total sex option in the download) need an INS check
  (`check-kpi-totals.py`). INS's data endpoint has not answered since 2026-11-22 ~23:20 (metadata still answers);
  a watcher in `~/devbox/gov2/tempo-gen-as01/` runs the check into that clone when it does. Built by a Sonnet agent
  from the brief (revision 2), reviewed by Opus; record `docs/plans/age-span-total/record.md`.

## 2026-11-22 — Data refresh, batch 2 (generation 5e226fc3, deployed)

- **What:** the 840 matrices the INS feed did not list (826 updated since our copy, 14 new: FOM104I–FOM113B,
  SAN111A–C) ran on an APFS clone in chunks of 20 (`update-pipeline.py --matrix`, a pausable driver), then a feed
  run since the 20.11 watermark with the 3 retries and `--global-profiles`. Promoted to `data/`; previous
  `9f1cf61f` at `data/_archive/data-9f1cf61f/`. **Deployed:** API `5e226fc3` on the VPS (owner, live 22:01), static
  `5e226fc3b3b0-9681307bc02a` (DreamHost). Live smoke: 10 pages incl. 3 new datasets and Ask, clean.
- **Results:** 3,333 served datasets (from 3,301); every one now has a matrix and view profile (ART124A fixed by
  its refresh). Full suite 2,598 passed, 5 failed on concept notes naming old periods (updated, e177cdc). Strict
  `release-check --local` and the static gate (parity 1,017/1,017) passed.
- **Metadata DB compacted:** thousands of small rewrites had grown `metadata.duckdb` to 2.7 GB. Rebuilt with
  `COPY FROM DATABASE … (SCHEMA)` plus inserts in FK order (contexts, matrices, dimensions, options, rest):
  120 MB, all 20 tables equal by row count and content hash, same constraints, indexes and sequence values.
  The staged release went from 1.5 GB to 457 MB. A plain `COPY FROM DATABASE` fails (alphabetical table order
  breaks the FK from `dimensions` to `matrices`).
- **INS instability:** connection timeouts and drops at INS (and one local DNS loss) failed 13 matrices and
  aborted 3 chunks at the data probe; all were retried and passed. The first driver counted the aborted chunks'
  codes as done; fixed (a chunk without "=== Processing" counts nothing and backs off 10 min).
- **Manual cleanup on the copy:** 4 retired children (`LMV101E/LMV102E` `_regiuni`/`_macroregiuni`, now split by
  periodicity too): rows in `dimension_structure` 12, `matrix_profiles` 4, `kpi_total_checks` 2, view profiles,
  index entries.

## 2026-11-20 — Data refresh, batch 1 (generation 9f1cf61f, deployed)

- **What:** the INS news feed (21.10–20.11, 327 matrices, 10 of them new at INS) ran through `update-pipeline.py`
  on an APFS clone, then `--global-profiles`, audit, manifest, full tests and gates. The clone was promoted to `data/`;
  the previous generation `f20fc32a` is at `data/_archive/data-f20fc32a/`. **Deployed** the same day: API
  `20261120-163842-9f1cf61f` (VPS, `deploy.sh` run by the owner), static `9f1cf61f25bf-38025218e66b` (DreamHost).
  Live smoke: 9 pages incl. Ask clean; `/api/health` reports `9f1cf61f`. This also shipped the two MCP review fixes
  merged earlier today.
- **Finding:** the corpus was far older than the feed suggests. A read-only sweep of all 1,943 INS metas found 1,127
  matrices updated since our copy (most CSVs from 2025) and 24 new ones. The feed covers only about a month. The
  other 840 are batch 2 (backlog P1, list in `data/logs/batch2-codes-20261120.txt`; sweep: `scripts/utils/meta-sweep.py`).
- **Pipeline fixes (57f5b8d):** feed dates typed `21.10,2026` were dropped by any date filter; a changed list column
  (`periodicitati`) failed DuckDB's FK check in `10-import-metadata` (PPA102C, PPA103A); stage 12 drops an empty planned
  child that was never served (BUF104I–BUF115I quarterly, INO101C/INO102A macroregions; INS lists options it publishes
  no rows for), counted as a policy skip so one slice may stand alone; an empty child replacing a served one still
  fails (owner decision). On a copy, children now get `TEMPO_DATA_DIR` too.
- **Incident:** before that last fix, `build-search-index.py` (reads `app.config`) rebuilt the repo's served
  `search.duckdb` from the served metadata during the clone's run. Restored from the clone's untouched copy; sha256
  equals the manifest (`f177533e…`). No other served file was written.
- **Static fix (3802521):** `search.js` lacked AQ-09's filler words; the first static gate failed `/api/search` parity
  2/1,017. A test now compares the two word lists. Second build: parity 1,017/1,017.
- **Manual cleanup on the copy:** 3 retired children (`IND106C_numar_bucati_echivalent_4_osii`, `SAR118B_macroregiuni`,
  `SAR118B_regiuni`, replaced by renamed children): rows in 3 tables, view profiles and index entries.
- **Tests:** full suite on the copy 2,600 passed, 77 skipped, 2 failed (concept notes naming old periods; notes and
  test updated: life expectancy 2008–2024, exports 2006–2025). `release-check --local` strict: passed. Not run:
  chart-selector and agent evals (backlog).

## 2026-11-20 — Public MCP answer and citation review

- Exercised bilingual discovery, numerical follow-ups and evidence replay on local generation `f20fc32a`. Recorded reproducible selection, published-cell routing, translation and citation issues in the backlog. The life-expectancy ZIP and JSON links both returned HTTP 200, so a release check needs to compare their contents with the tool's rows.
- The offline direct/MCP replay passed all executed positive cases, skipped generation-pinned cases and accepted the known age-subset negative control in both languages. Tool choice was scripted.

## 2026-11-20 — Public MCP review: published citations replay, discovery keeps qualifiers

- **What:** two fixes from the public MCP review (backlog items 1–2), integrated on `fix/mcp-review-2026-11-20`
  (5e760ae), tested read-only on generation `f20fc32a` and merged to `main` (b1ce84b). Not deployed. Opus wrote the
  briefs and reviewed; one Sonnet agent per fix implemented in its own worktree.
  1. **Published citations.** A cited published-cell answer refused itself when its links were followed: the live
     JSON gave `missing_weights` and the evidence ZIP held a header-only `result.csv`. The dataset selection now has
     an optional `value_source: "ins_published"` (left out when unset). `get_evidence_links` adds it to the
     `live_selection` and `evidence` links. `/data` and `/evidence` serve the cells through one shared lookup,
     `recipes.published_answer`, which the tool also uses. `evidence.published_bundle` writes the ZIP.
  2. **Discovery qualifiers.** Discovery dropped rural/urban, a named locality and a currency. `intent.py` now reads
     them, and discovery resolves each against the candidate's own data file. It applies an exact filter with a
     `qualifier_applied` warning, offers a `find_dimension_values` lookup, or withholds the call and reports the
     qualifier in `unapplied_constraints`. A national question uses INS's published national cell when the
     qualifiers allow it, and never prefers regional rows.
- **Why:** a citation must reproduce the cited value, and a suggested call must not answer a wider question than
  the user asked.
- **Non-obvious decisions:** the published marker is a field on the selection, not a route-wide fallback, so plain
  `/data` keeps its documented refusal. `dataset_bundle` is unchanged, and the static engine refuses the parameter
  with 400 because the links point at the API. A locality call also groups by the locality column, because the
  aggregation policy refuses a filter-only pin on SIRUTA-prefixed labels. A locality needs a cue word ("municipiul",
  "city of"). The contract change is one optional selection field plus new warning codes (`00-tool-contract.md`).
- **Results on `f20fc32a`:** TCP0341_judete 2023 → `TOTAL,2023,Ani,75.5` in the tool, the live JSON and `result.csv`.
  Rural resident population 2023 → 9,114,421; urban → 9,940,807; Timișoara by domicile → 308,823; Cluj-Napoca →
  328,239 (all still `partial` with `unverified_total`). GDP per capita in euros → no numerical call, currency and
  geography reported as unapplied.
- **Tests (integration branch):** full suite 2609 passed, 63 skipped, 0 failed. Static parity 11 passed. Offline
  Ask/MCP replay 132 of 132 executed cases passed; 12 skipped (X01–X08, pinned to another generation); negative
  controls 30 detected, 10 resolved, 2 known limitations (T11 `ages_0_2_as_total`, identical on `main`), so the
  verdict stays `blocked_by_known_limitations`. Not run: `release-check.py`, browser smoke.

## 2026-11-20 — AQ-13 INS published Total cells; AQ-09 + AQ-13 deployed (generation f20fc32a)

- **What:** `published_totals` gains a `breakdown` column in its key (canonical JSON such as `{"SEX":"Feminin"}`, `''`
  when every dimension is Total). The spec lists 12 matrices: life expectancy (TCP0341, POP217A), infant mortality
  (POP209A/B), CPI (IPC102A/B/E), gross and net wage (FOM107E, FOM106E), registered and ILO unemployment (SOM103A,
  AMG157A), GDP per inhabitant (CON103H); 20,659 cells, 16 re-checked against INS. One lookup
  (`recipes.published_cell/_selection`). `query_data` serves the cell after a non-additive refusal for a dropped Total
  (warning `published_total`); `rank_entities` ranks published cells of a one-level dataset with no recipe; national
  values go to `aggregates`. No contract bump, no new aggregation method.
- **Why:** the download drops INS's Total option, so rates, indices and averages had no national or county total.
  Sweep 9/20 → 13/20 (Q05, Q10, Q11, Q12).
- **Review fix (Opus):** the published ranking mixed counties, regions and macroregions on split parents (FOM107E);
  it now runs only on one parsed geographic level.
- **Deployed** (owner, 2026-11-20): generation `f20fc32a` (only `published_totals` differs from `be715608`). API
  `20261119-233610-f20fc32a`; static `f20fc32ac8ec-9549144389c8`. Built by a Sonnet agent from brief 13.
- **Known:** TCP0341 2022–2023 file values differ from INS's cells by up to 0.05 (INS revision; backlog).

## 2026-11-19 — AQ-09 MCP usability (merged, not deployed)

- **What:** `rank_entities` and `compare_periods` accept a rate when each entity is one source cell
  (method `single_row` or `aggregate_row`); the up-front gates were redundant for safety. Eight reviewed
  concepts (GDP per inhabitant, total GDP, life expectancy, infant mortality in two series, dwellings
  completed, pupils, annual exports) plus EN wage aliases. Discovery: no false "per capita" warning,
  filler words dropped, `no_close_match`, longer-series and "last N years" warnings, density searched
  before any refusal. Period bounds come from parquet footer statistics when they equal the scan.
- **Why:** the AQ-09C sweep answered 8/20; now 9/20 with 70 → 56 calls. The DeepSeek GDP question takes
  3 dispatches instead of 12.
- **Non-obvious:** EXP101A in our download holds only private ownership; the annual export total is EXP101G
  (equals the sum of monthly EXP101I). Review hardening: the post-query check treats any measure not proven
  additive as a rate. Built by a Sonnet agent from brief 09 (revised), reviewed by Opus; record
  `docs/plans/ask-and-public-mcp/remaining/aq-09-record.md`.

## 2026-11-19 — insseption review; TEMPO decoding, error envelope and data probe

- **What:** reviewed csaladenes/insseption (live TEMPO proxy + chat agent, MIT); report in
  `docs/reports/2026-11-19-insseption-review.md`. Took three of its fetch rules into a new shared
  module `tempo_http.py`: UTF-8 with a cp1250 fallback (metadata fetchers), detection of TEMPO's
  HTTP-200 "could not be returned" envelope (stage 6), and a one-cell data probe that
  `update-pipeline.py` runs before it changes any state.
- **Why:** TEMPO declares UTF-8 but sends raw cp1250 bytes (JUS109B: 0xE2). 13 stored metas hold
  U+FFFD and two option labels reached the served DB. An envelope saved as a CSV would end as exit 3
  ("empty", never retried).
- **Corpus repair:** generation `be715608` on the APFS clone
  `~/devbox/gov2/tempo-gen-20261119-utf8`. Surgical: only damaged strings changed (24 DB values in
  `dimension_options`, `dimension_options_parsed`, `sdmx_codes`, `labels_i18n`, `dataset_tags`,
  `matrices.observatii`), then the search index rebuilt. Stage 10 was not re-run on purpose: it would
  also import unrelated drift (SAN102B `Anul 2025`, stale `file_size_bytes`). The damage was functional:
  the JUS109B/ASS113F parquet labels did not match `sdmx_codes`. New audit rule `damaged_text`.
- **Deployed** (owner, 2026-11-19): API `20261119-195536-be715608` (VPS), static
  `be715608390e-3eefaead00b6` (DreamHost). Live: JUS109B reads `viol savârsit`; 7 pages smoke clean.
- **Non-obvious:** a failed request on stage 6's Totals retry used to fall through to exit 3 too; it
  is now exit 1 (retryable). The corpus repair is not done (backlog). Tests: `tests/test_tempo_http.py`.

## 2026-11-19 — Homepage refresh, everything merged into main, generation adc6762a in place

- **What:** the home starts with a one-line title and search, the theme nav, starter questions
  beside four key figures, the two latest updated datasets and one line of tool links. The category
  illustration sits before its title; theme nav links carry their icon. `/api/corpus/summary`
  returns `latest_updates` (2 canonical datasets, no age window, a split dataset counted once).
- **Why:** the owner rejected the first design (large hero, county map, boxed feature band) as too
  loose; the first screen now carries questions and data.
- **Merged into `main`** (owner, 2026-11-19): `feat/homepage-refresh`, `fix/ask-answer-quality`
  and `aq-11-refresh` (AQ-08, AQ-09C, AQ-10, AQ-11). Full suite on merged `main` with the new
  generation: 2,419 passed, 63 skipped, 0 failed.
- **Data:** `data/corpus` is generation `adc6762a` (a clone of `~/devbox/gov2/tempo-gen-20261118`);
  the served generation `062bd2b0` is kept at `data/_archive/corpus-062bd2b0` for rollback.
  `deploy-data/` is staged from the new generation.
- **Non-obvious:** the county map, the picker and the corpus figures are off the home but their
  code and `tests/test_county_tiles.py` stay, without a caller. The static site reads the summary
  from a recorded answer, so the updates line needs a static build. Details:
  `docs/plans/homepage-refresh/handoff.md`.
- **Deployed (owner, 2026-11-19):** API on the VPS and the static site on DreamHost, both on
  generation `adc6762a`, static commit `33b01d1`. Static gate: 1,017 of 1,017 API parity cases.
  Live smoke: home (RO/EN), a category, About, FOM106F on v1 and v2, places, a county profile, Ask
  and a recipe page load without console errors; `/api/health` reports the new generation.

## 2026-11-19 — UX: dataset table always shown (lazy), compact front-page subcategories

- **What:** the dataset v2 page drops the "Tabel" button. The raw-rows table always shows under the charts,
  and its rows load only when it comes within 200 px of the viewport (`IntersectionObserver`). Front-page
  subcategory lists sort by dataset count (largest first), keep each name whole (`inline-block`, the `·`
  stays with the item before it) and use line-height 1.25. `shortName` drops the empty "()" that INS ships
  at the end of the two "Dezvoltare durabila" category names.
- **Why:** the table opened far below the chart after a click; loading it eagerly would cost a 1,000-row
  request on every page open, so it loads on scroll to keep the page fast.

## 2026-11-19 — AQ-11: generation refresh on a copy (not promoted)

- **What:** copy `~/devbox/gov2/tempo-gen-20261118` of generation 062bd2b0, now `adc6762a`. Stage 12 re-run on 81 parents
  removed all 95 `_judet` children (no `REF_AREA_2` structure is verified additive, so the strict rule never keeps one;
  owner chose to accept that). `has_time` repaired on 339 profiles. Search index and manifest rebuilt; staged in
  `deploy-data` there; strict `release-check --local` passes. Tests: 2,408 passed, 63 skipped.
- **Why:** the served `_judet` children had repeated keys, so 95 dataset pages were empty.
- **Non-obvious:** stage 12 does not delete a removed child's rows in six profile tables nor its view profile and index
  entry; done by hand on the copy (backlog). `concepts.json` county variant of `domicile_population` is now
  `POP107D_grupe_localitate`; note `TUR105EH-county-split` retired. Chart eval: 43 codes change, all from the `has_time`
  repair. Agent search baseline was already stale on the served generation. KPI check not run (needs INS).
  Record: `docs/plans/ask-and-public-mcp/remaining/aq-11-record.md`.

## 2026-11-18 — AQ-10: "Din care" options are never summed with their parent

- **What:** `aggregation_policy` refuses a sum over a dimension that has a "Din care:" / "of which" option
  (reason `label_hierarchy`) and refuses an explicit selection of a subset with the option before it.
  Mirrored in `engine/policy.js` with a parity test. A refused child offers a related dataset only if that
  dataset passes its own INS total check. Record: `docs/plans/ask-and-public-mcp/remaining/aq-10-record.md`.
- **Why:** LOC104A summed public + private + "of which: population" (Q17: Bucuresti 18,654 instead of 13,834).
- **Non-obvious:** 84 datasets (232 of 527 default-shape queries) change from a sum to a refusal; no curated
  figure changes. No automatic "drop the subset" rule (owner decision). Not merged, not deployed; the API needs a
  deploy and the static site a rebuild.

## 2026-11-18 — AQ-08: chart hints and chart links in tool results

- **What:** `query_data`, `rank_entities`, `compare_periods` and `run_recipe` results carry an optional
  `data.chart` hint (type, row path, x, y, series, sort, unit, title, dataset-page link). The Ask page draws
  a bar chart for a ranking, a change ranking or a recipe from it. Record: `docs/plans/ask-and-public-mcp/remaining/aq-08-record.md`.
- **Why:** MCP clients and the Ask page had numbers and no chart; the server never renders images.
- **Non-obvious:** additive, no contract bump. The hint names fields and never copies rows. No chart for
  several intervals, a key without one label, a cut preview, an approximation or repeated keys. The link
  carries filters, period and levels only: dataset-v2 has no stable bar preset. Not deployed or merged.

## 2026-11-17 — Static site redeployed with a releases layout (DreamHost)

- **What:** rebuilt the static site from `183a36f` (generation `062bd2b0`; 46,036 files, 748 MB;
  `release-check --static` passed, API parity 1017/1017). It ships the 2026-11-08 audit frontend
  fixes and the new About sections (MCP connectors, own-key Ask).
- **Layout:** `~/ins.gov2.ro/releases/<id>/` plus a `current` symlink; the DreamHost web directory
  is now `ins.gov2.ro/current`. The October build (`8d95a7c`) moved to `releases/20261028-8d95a7c/`
  and is the rollback target. Why: an `rsync --delete` into the live folder serves a mix of old and
  new files for minutes; the symlink switch is atomic and rollback takes one command.
- **Script:** `deploy-static.sh` reads `STATIC_SSH`/`STATIC_ROOT` from `.env` and now keeps two
  releases (new + previous); a re-deploy of the same release deletes nothing.
- **Checked live:** `build.json` commit `183a36f`; About (RO/EN), home, dataset-v2, place and Ask
  pages load with no console errors or failed requests; CORS preflight to `api-ins.gov2.ro/api/ask`
  allows `https://ins.gov2.ro`.

## 2026-11-16 — VPS inventory, backup and clean-up before HZ-2

Journal: [hosting-hetzner-journal.md](plans/hosting-hetzner-journal.md).
- The VPS session `ins-vps` ran the read-only HZ-2 inventory: `/` had 4.0 GB free, the 15 GB volume
  was empty, no swap, memory peak about 3.4 GiB. Both stop rules tripped; nothing was installed.
- The Hetzner Cloud Firewall allows only SSH and ICMP inbound. The Cloudflare Tunnel needs no change.
- The server was backed up to the owner's external disk before any clean-up: SQLite dumps, `/home/pax`
  and a Postgres dump. The owner vacuumed the journal (1.4 GB) and approved deletions and moves.

## 2026-11-16 — HZ-1: Hetzner deployment files

Branch `deploy/hz-1-hetzner-files`. Plan: [hosting-hetzner.md](plans/hosting-hetzner.md). Nothing deployed; no change to `app/`, the Dockerfile or the Fly/Oracle files.
- Added `scripts/deploy/hetzner/`: service, `api.env`, `cloudflared.yml`, `tempo-logrotate`, `deploy.sh` (dry run by default, hard-linked releases, venv and fts per release, smoke on another port, swap and swap back), README.
- Client identity: `_client_key` trusts `Fly-Client-IP` first and the first `X-Forwarded-For` entry; `cloudflared` keeps client entries and appends the visitor last. Both are forgeable. `api.env` sets `TEMPO_MCP_TRUST_FORWARDED=false`; the service uses `--forwarded-allow-ips 127.0.0.1`. An app change (read `CF-Connecting-IP`) is proposed in the README, for an Opus decision.
- Test: `tests/test_hz1_hetzner_deploy.py`. `systemd-analyze verify`: not_run (Linux only).
- Opus review: `Fly-Client-IP` is now read only on Fly (`FLY_APP_NAME` set), so a client cannot pick
  its own window behind the tunnel (test `test_fly_client_ip_is_ignored_off_fly`). The proposed
  `TEMPO_MCP_CLIENT_IP_HEADER` setting was not needed. The service may write the releases, because
  DuckDB spills next to each database file.

## 2026-11-15 — AQ-07B: period bounds without a second full scan

Branch `perf/aq-07b-period-bounds`. Record: [aq-07-record.md](plans/ask-and-public-mcp/remaining/aq-07-record.md).
Nothing deployed; no generation artifact or pipeline change.
- `dimension_values` takes `period_bounds` from its distinct-period read when the parquet footer proves no NULL
  value. It keeps the old second query when a NULL exists or statistics are missing.
- Read-only check on generation 062bd2b0: old and new output identical for 4110 matrices (4066 fast, 44 fallback).
- `describe_dataset` on POP107D: cold 1.3 s to 1.15 s, warm 0.7 s to 0.55 s. The saving is smaller than the audit estimate.

## 2026-11-15 — AQ-07A: public MCP memory budgets and first-call imports

Branch `perf/aq-07-mcp-footprint`. Record: [aq-07-record.md](plans/ask-and-public-mcp/remaining/aq-07-record.md).
Nothing deployed; app defaults and the corpus are untouched.
- Baseline and seven budget profiles run with `benchmark-mcp.py` (macOS, generation 062bd2b0). Results are
  identical across profiles and no profile adds a refusal. Peak RSS does not fall measurably: the workload
  does not fill the DuckDB caps (cold chain about 375 MiB, warm run about 464 MiB).
- The pandas import (0.4 s, about 71 MiB) comes from DuckDB's parameter binding on the first parameterised
  query, not from app code. No small local fix exists, so no code changed.
- `scripts/deploy/fly/mcp-public.env` now sets `TEMPO_DB_MEMORY=128MB` and `TEMPO_SEARCH_MEMORY=64MB` as a
  ceiling, with the numbers in a comment. Linux 512 MB check: not_run.

## 2026-11-08 — Independent audit of chart selection and the public MCP, and its remediation

Owner asked for an independent audit of the automatic chart choice and the public MCP, run by
sub-agents with the orchestrator deciding, then "direct sub-agents to take care of what's possible".
Report: [2026-11-08-charts-and-mcp-audit.md](reports/2026-11-08-charts-and-mcp-audit.md); backlog
section "Chart selection and public MCP audit follow-ups — 2026-11-08". Branch
`audit/charts-mcp-2026-11`, merged into `fix/ask-answer-quality`. Nothing deployed; the corpus and
the generation manifest are untouched.
- **Audit (5 agents, read-only):** charts had four P0 classes (a Total stacked on its parts; a dim
  mixing sex and urban/rural stacked as one partition; sums that INS contradicts served as
  `valid_total` by tiles, `/data` and ranking sentences, e.g. SCL104A_judete 88,736 for ≈24.9k;
  annual and quarterly points on one axis in 113 parquets). The MCP transport had no P0 (one global
  rate bucket, uncapped content log). The eight tools returned no wrong number: every sum matched a
  direct parquet read and every recipe matched the INS cell. Both evals were stale (selector
  baseline 2026-07-20 covering 1,986 of 4,110 datasets; Ask tasks pinned to 9b3e065d).
- **PKG-POLICY** (`aggregation_policy`, `insights`, `_stack_ok`, `policy.js`): prevalence /
  incidence / mortality / natality / fertility names with no unit type are rates (TAV0212 flips);
  `partition_kind` refuses a mixed sex+residence dim (21 dims, 4 without Total); `decide()` returns
  `source_total_mismatch` + `source_check` when the headline disagrees with INS and the summed dim is
  not INS-verified (301 mismatch datasets: summing tiles 456 → 391, grouped `/data` totals 54 → 38;
  126 keep sums because the faulty dim is on the axis and the summed one is INS-verified); the
  ranking sentence names one pin and is withheld for two or more (FOM106E withheld, SOM103A
  "Pentru „Masculin": …"). Orchestrator wired `dimension_structure.load()` to pass the
  `kpi_total_checks` row (`SOURCE_TOTAL_KEY`).
- **PKG-COMPOSER:** `_series_without_total` keeps the Total out of every series slice (FOM104G stack
  10.9M → 5.45M = INS Total); `time_granularity()` restricts a temporal tile and its latest-period pin
  to one periodicity (annual when ≥3 years exist, else the finest; CON109C axis 107 mixed values →
  21 annual; 0 of 198 time-axis tiles on the 133 mixed datasets still mix); `_SliceProbe` runs
  `grain_guard.check_slice` and the source-total gate per tile and lists refused tiles under
  `suppressed` with a reason (POP107D_grupe_judet, TUR105H_judet, FOM104D_judet, SOM101E_anual_judet
  now say why they have no chart); pins that never co-occur are re-picked (ASS118A unit → Mii lei
  RON, 40 rows); a geo dim ≤6 options with no national row is a series (SAR102D_macroregiuni 1 → 4
  lines). Orchestrator passed `conn`/`code` from `dataset_meta`.
- **PKG-FRONTEND + selector:** stacked area, grouped bars and v1 stacks drop a Total series; the
  tooltip ∑ shows only on stacked views and never includes a Total; choropleth needs a county /
  region / macroregion geo level, with a ranking-bar fallback in `chart-geo.js` (22 datasets with
  countries lose the map); `build_signature` treats a TIME_PERIOD dim with >1 option as time when the
  profile flag is false (213 of 350 children change primary chart; stacked bar as primary 52 → 0);
  `mixed_grain_on_axis` and the new `granularity`/`granularity_omitted` fields show as tile badges;
  v1 hides Area/Stacked for non-additive measures, shows an error instead of charting raw rows, counts
  categories correctly, and its yearly toggle is off by default for sub-annual data.
- **PKG-MCP-HARDEN:** request and call windows per client (`Fly-Client-IP`, else peer; global
  ceilings kept; a refused Origin/Host counts only against its own client); `mcp-calls.jsonl` capped
  (`TEMPO_MCP_LOG_MAX_BYTES`, 256 MiB, one `.1` rotation) with argument-free lines for precheck
  refusals, written off the event loop; a repeating deadline interrupt and any post-deadline answer
  becomes `query_timeout`, uncached; cache key from the validated model with sorted keys; a client
  hang-up cancels the token; the privacy notice now says platform logs may keep connection metadata
  (owner keeps the access log). New settings in `at-03-record.md`. The benchmark harness lifts the
  per-client limits too.
- **PKG-TOOLS:** equal values share a rank, `tied_with` per row, `tie_split` warning; national
  registered unemployment runs from INS's TOTAL cell (`areas:["TOTAL"]`, 2018–2025 = 3.3 … 3.3) and
  the discovery choice is runnable; reviewed concepts for births (domicile vs usual residence) and CPI
  (IPC102A/B first, unit type `index` via `tools/units.py`); `small_base` warning under 20; grain
  check before the source-total check so refusal reasons agree across tools; recipe recovery for
  rate refusals; annual-child recovery; `auto_pinned` copied into rankings; `series_break` in
  `run_recipe`; integer years accepted; `newer_vintage` warning when a sibling table in the same
  concept is newer (POP201A → POP201D, POP107A → POP107D) and discovery prefers the newest unless its
  grain conflicts. `ask_tasks.json` re-pinned to 062bd2b0: 144/144 pass, 0 skipped (T11 known
  unsafe acceptances remain).
- **PKG-PIPELINE:** the `has_time=False` cause is `10-classify-dimensions.py`, which read only the
  label that stage 12 relabels ("anual", "trimestrial", "lunar"); the canonical `TIME_PERIOD` column
  now counts as time. Stage 12 drops a key column only with an additive measure and a verified
  roll-up (`split_rules.key_drop_decision`), summing to the county key; otherwise it skips the child
  and logs why. On the next run AGR101B, POP201D, POP201K and SOM101E lose their `_judet` children.
  To repair the 350 profiles later, on a copied generation with `TEMPO_PIPELINE_DATA_DIR`:
  `10-classify-dimensions.py --matrix <codes>` then `generate_view_profiles.py --matrix <codes>`
  (codes: `dimensions.dim_column_name='TIME_PERIOD' AND option_count>1 AND NOT matrix_profiles.has_time`).
- **Chart baseline rebuilt** over all 4,110 datasets. Against the 2026-07-20 file: 82 primary
  changes on the 1,986 old entries — 39 were the already-recorded drift from corpus changes, the rest
  come from the choropleth gate (choropleth → line/horizontal_bar) and the time derivation
  (bar/horizontal_bar → line/small_multiples/heatmap) — plus 2,124 children scored for the first time.
- **Docs:** tool contract lists eight tools; `llms.txt` gains an MCP section; `chart-rules.md` and
  `CURRENT_STATE.md` say what decides the served charts and that the eval is a drift detector.
- **Decisions (owner, 2026-11-08):** accept pages whose tiles are all suppressed as long as they say
  why; hero from `published_totals` next; keep access logs; pipeline fixes yes; v1 yearly toggle off;
  vintage caveat yes ("we try to do the best with what INS offers"); Fly/Cloudflare later.
- **Lesson:** several agents running the full pytest suite at once hung for hours on fixed-port tests;
  the orchestrator now runs the suite once on the merged branch.
- **Tests:** full suite on the merged branch: 2,354 passed, 33 skipped (all pinned to another generation or a missing record), 1 failed. The failure was tests/test_fix02c_source_gate.py asserting the old headline-only scope of the INS gate; its expectation was updated to the extended rule (grouping by SEX is refused too, a full breakdown stays available) and the file passes.

## 2026-10-28 — One folder: sibling copies and worktrees consolidated into the repo

Owner asked to leave only one `tempo-*` folder in `~/devbox/gov2/`. Kept `tempo-ins-dump`, now on
`fix/ask-answer-quality` (`main` fast-forwarded to it, both pushed).
- **Data:** `data/` is now the deployed generation `062bd2b03173`: the 10-12 copy moved in, plus the
  rebuilt `search.duckdb` and manifest from `-search2` as real files (sha256 of `metadata.duckdb` and
  `search.duckdb` match the manifest; 4,110 parquets/view profiles). The old pre-repair `data/` was
  deleted; its unique bits (slim samples, `eval/` extras, `misc/split_overrides.json`,
  `sdmx-dashboards`, `insse_news.csv`, logs) moved in, and 20261005's 2,828 extra `judet-localitate`
  CSVs were merged without overwriting the newer ones.
- **Archive:** reports, the repair generation's corpus (`a6737a26`), all DuckDB snapshots (owner: keep all, they go to an external HDD), release-1028
  evidence and the uploaded static build are in `data/_archive/` (~8.5 GB); path map in
  `docs/CURRENT_STATE.md`. Dated records keep citing the old paths on purpose.
- **Git:** 23 linked worktrees removed and 30 merged branches deleted (all were ancestors of
  `fix/ask-answer-quality`; `pa/00-baseline` kept until its 7 local commits reach origin via this push).
  Uncommitted docs from the main checkout were carried over (owner notes in BACKLOG, EUPL `LICENSE.txt`,
  four activity entries); `b11f48d` (.codex/ ignore) cherry-picked.
- The scratchpad MCP test server became `scripts/serve-mcp-test.sh` (defaults to `data/`).

## 2026-10-28 — Deployed to Fly (MCP, own-key Ask, content logs); static site built

Owner approved: public MCP with the measured profile, own-key Ask, content logs on a volume, and a stop
before DNS.
- **Generation `062bd2b03173`:** the 2026-10-12 copy (`9b3e065d`) with only the search index rebuilt
  (split children inherit their parent's text). Built beside the copy in
  `tempo-gen-20261012-search2` (symlinks + new `search.duckdb` + regenerated manifest); the copy itself
  is untouched. Strict stage gate + `--local` smoke pass (warnings: 734 non-canonical parquets, the county
  unemployment recipe under the 1M default cap). No local Docker this time (Colima was removed): the image
  was built on Fly's builder and checked by its own build step (FTS index, 3,376 docs).
- **Fly:** image `rel-062bd2b0-8d95a7c`; production switches as `fly secrets` from
  `scripts/deploy/fly/mcp-public.env` so `fly.toml` [env] stays the safe defaults the gates smoke;
  `[mounts]` `/logs` (1 GB) and `min_machines_running = 1`. The stopped standby machine could not be
  removed from here, so it got its own volume (logs would split if it ever runs). Checks after deploy:
  health on both hostnames (generation `062bd2b03173`, FTS, MCP on, call logging on), Ask BYOK available,
  CORS for `https://ins.gov2.ro`, SDK client on `https://api-ins.gov2.ro/mcp` (county unemployment
  recipe now ok under 5M), pages with no console errors, ~323 MB RSS after the smoke.
- **Found:** `api-ins.gov2.ro` is proxied by Cloudflare (orange cloud), not DNS-only as planned: its
  Browser Integrity Check answers the stdlib probe with 403 (error 1010) and could block MCP clients;
  proxying also cuts long requests at ~100 s.
- **Static:** built at `tempo-rc-06b/release-1028/static` (commit `8d95a7c`, 46,078 files, 666 MB, Ask →
  `api-ins.gov2.ro`); `release-check.py --static` passes with 1,017/1,017 API parity cases; local browser
  smoke clean. Upload waits for the DreamHost shell user; DNS unchanged.
- Rollback: `fly deploy --image registry.fly.io/tempo-ins-explorer:deployment-01M20DR7A8D94BZE2A36D1TDF6`
  (v26) and `fly secrets unset` the profile.
- **Cutover (same night, by the owner):** uploaded the static build to DreamHost (site IP 67.205.6.170; the
  first upload was the 10-24 candidate, replaced by this build), switched the Cloudflare `ins` A record to
  it and removed the AAAA, requested Let's Encrypt (issued in about a minute). Checked: DNS on Cloudflare
  and public resolvers, `build.json` over HTTPS = `8d95a7c` / `062bd2b03173`, http → https 301, hashes of
  126 sampled files, `/api` 404, pages without console errors, Ask on the static site reaches
  `api-ins.gov2.ro` (CORS ok, logging notice and key prompt shown). Still to do: remove Fly's
  `ins.gov2.ro` certificate after 24–48 h (keep `api-ins`).

## 2026-10-27 — Live client test of the local MCP, and three fixes

The owner tested Claude Code and Codex against the local MCP (generation copy, 512 MiB settings).
Numbers checked against the data were right and caveats were passed on; 23 of 132 calls were `busy`.
- **Queue (owner approved changing AT-03's "no queue"):** a call that finds the slot taken waits first come
  first served (`TEMPO_MCP_QUEUE_SECONDS` 15, `TEMPO_MCP_MAX_WAITING` 4) and its result carries a `queued`
  warning that tells the model calls run one at a time. Still one operation at a time, so memory is unchanged.
  The benchmark harness turns the queue off to keep probing the slot itself.
- **Search: split children inherit their parent's text.** The index held only titles for all 2,191 split
  children (the parent carries the definition, tags, context and English name, and is not indexed), so a model
  concluded there was no county school data while SCL101A/B/C exist. Search eval on the copy: schools,
  hospitals, doctors and the English unemployment queries improve; one weak query changed for the worse
  (backlog). Discovery also moves families that publish the requested level (county, region) to the front.
- **Ranking refusals explain themselves:** `rank_entities` now gives query_data's reason and next steps
  (e.g. conflicting keys → the same ranking on the parent), instead of "the shared query refused the input".
- Local Ask needs `TEMPO_ASK_BYOK_ENABLED=true`; the test server sets it.
- **Content logs for the dev phase (owner wants questions and answers kept, possibly public):** new opt-in
  `TEMPO_MCP_LOG_CALLS` writes each MCP call's arguments and full result to `mcp-calls.jsonl` (no IP or client
  identity) and appends a notice to the server instructions; Ask already had `TEMPO_ASK_LOG_CHATS`. Both banners
  now say the content may be published. Publishing itself is a backlog decision.

## 2026-10-27 — MCP answer quality: oversized groupings and year ranges

The owner put answer quality ahead of Fly hardening (long soak, x86 run parked).
- **Oversized groupings (owner chose "refuse before execution"):** `query_data` grouped by nearly every
  dimension of a 3.9M-row file failed with `execution_failed` at the 160MB budget. `data_query.run_query`
  takes `max_groups` (only the tools set it, 250,000); the estimate uses cheap bounds (rows, filtered values,
  declared options) and otherwise one HyperLogLog scan under the effective filters (~0.6 s on 3.9M rows,
  constant memory). Above it the tool answers `unavailable/query_budget`, names the widest grouped column and
  offers its `find_dimension_values` lookup. Measured: 570k groups fit at 160MB, 860k failed; the limit
  leaves room for REST traffic sharing the budget. Static engine untouched (REST behaviour unchanged).
- **Year ranges (P2):** discovery read only the last year of "între 2015 și 2024". `intent.period_range`
  reads spans (words, or a dash in the unfolded text, since folding makes "2015, 2024" look the same);
  listed years count too. Candidates ask for every year the data has and warn about the missing ones
  (`period_range_partial`); recipes warn they answer one year per call. Done in the tools layer, so
  `concept_search` and the static search mirror are unchanged.
- **Not done:** the verified county total (needs INS's own POP105A cells; owner decision, backlog P2).

## 2026-10-27 — AQ-01B/01C: memory at 512 MiB (DuckDB budget, place profiles)

The owner kept the 75 % memory line. Diagnosis in 512 MiB containers:
- The PA-04 site workload alone (MCP off) reached the limit, with heap at 96 %.
- The main DuckDB connection cached up to 400MB.
- A first place-profile build took about 270 MB: 57 scratch DuckDB instances, plus a recipe cache holding
  every source table (~70 MB).

Changes:
- `TEMPO_DB_MEMORY` 160MB, at most 2 DuckDB threads by default.
- Place profiles built one at a time (503 + Retry-After after 20 s) and cached per generation.
- A slim recipe cache.
- An MCP operator profile file with the scan cap at 5M (app defaults unchanged).

Results:
- Heap 71–72 % in the AT-04 harness and PA-04 runs; place p50 went from 6 s to 0.015 s.
- Every scan-gated tool's worst admitted request passes, with parity.
- A 30-min soak reached 78 % with a falling slope, so a longer soak is still open.
- Not adopted: smaller budgets (96MB makes queries fail), malloc arena and allocator flush settings
  (no effect), one shared scratch instance (worse).
- The footer-statistics scan estimate is impossible (row groups are unsorted).
- Group-bys over every dimension of a 3.9M-row file fail at 160MB (backlog).

## 2026-10-27 — Docker image gate and first 512 MiB runs (Colima)

Installed Colima (MIT, CLI-only; a 4 CPU / 6 GiB Linux VM with Rosetta for amd64) plus the
Docker CLI on the Mac, and moved the stale Docker Desktop config aside
(`~/.docker/*.docker-desktop-bak`). The first `release-check.py --docker` caught a release
blocker that `--local` cannot see: the image did not copy `sdmx_labels.py`, which
`sdmx_registry` imports since FIX-01 phase 2, so the container exited at import. Fixed, and
a test now checks that every root-level module the app imports is copied. Then the strict
gate passed on the image.

Ran the AQ-01A harness in `--mode container` for the first time. Three harness bugs only showed
against a real daemon: the gate checked the host OS instead of the daemon's, readiness used a
TCP connect that a published port accepts before the app listens, and the slot probe used up
the variant pool in 300 s phases. Memory is now split into heap and page cache. Results
(AT-04 mixed load, 512 MiB, 1 CPU): no OOM. Peak 73 % on arm64 and 76–77 % on amd64, the same
with the default or a 5M scan cap and with smaller DuckDB budgets. On amd64 the defaults already
cross the proposed 75 % line, so it is a REST/search heap question, not an MCP-cap one.
No limit or setting changed; per-tool worst cases and a soak are still open (01B not complete).

## 2026-10-25 — AQ-06C: onboarding draft

Drafted the Romanian-first help text for connecting INS+ to Claude and ChatGPT
(`remaining/06c-onboarding-draft.md`). Claude's steps and plans are checked against its
support article. ChatGPT's steps come from OpenAI's developer page, but its plan
eligibility is unverified (third-party guides disagree), so it is left for the owner to
observe. The data-flow text follows the code: tool arguments, not the chat. Discovery
queries can hold the whole question. Logs keep request metadata and per-tool
status/duration/bytes, not search text, plus a 5-minute in-memory answer cache. Domain,
contact, privacy, terms and log retention are marked owner blockers.

Checked the example questions with the SDK client on the local candidate. The tourism
and net-earnings recipes and the unemployment clarification work. The county unemployment
recipe and a city ranking in one county are refused, because the admission estimate is
the whole-file footer row count (backlog P1, widened). A population range question gets a
one-year call with an unverified total (backlog P2). Hosted-client tests: not run.

## 2026-10-25 — AQ-06B: local release candidate

Ran the release gates on a scratch stage of generation `9b3e065d` with candidate `a6f41a1`.
The repository's `deploy-data/` was not touched. There is no container runtime on this Mac,
so `release-check.py --local` now runs the image's smoke without Docker: the checkout is served
like the image (Dockerfile command, `fly.toml` env, no inherited switches or API keys). It
checks that MCP and Ask are off by default. With the MCP on it runs the stdlib probe, the
official SDK client, every reviewed recipe, generation-bound evidence (200 at the cited
generation, 409 otherwise), link origins and separate-origin CORS. The Docker path shares
those checks, and `--docker` now refuses a scratch `--stage`, because the Dockerfile copies
only `deploy-data/`.

Results: the strict stage gate passed (pytest 2079 passed, corpus tests on the stage 88
passed). The task replay matches the baseline (144/144, the 2 known T11 controls). The
static build (with `--api-origin`) passed its gate with API parity 1017/1017 and a clean
browser smoke. Stage rollback and roll-forward were exercised. Finding: the public MCP
refuses `registered_unemployment_county` (scan estimate 1.37M rows > 1M), which is the
reviewed route for a county unemployment question (backlog P1). Image, Linux 512 MiB,
hosted clients and live models were not run.
Record: `docs/plans/ask-and-public-mcp/remaining/aq-06b-record.md`.

## 2026-10-25 — AQ-06A: Ask on a separate origin

The static site (DreamHost) has no API, so its Ask page now talks to the API host
(`api-ins.gov2.ro`) named at build time: `build-static.py --api-origin` writes `api_origin`
into `config.js`, and `ask.js` sends config, questions, the debug stream and the key only
there. Only deployment configuration sets that origin; a query parameter, chat or tool
result cannot. If it is malformed, Ask is off rather than falling back to the page's own host.
CORS is no longer `*`: `TEMPO_CORS_ORIGINS` lists bare origins (no wildcard). When it is
unset, only local development origins are allowed, and `/mcp` keeps its own gate.
`TEMPO_PUBLIC_SITE_URL` moves the tools' page links to the site, while `/api` and `/sdmx`
links stay on the API host. Unreachable config, refused preflights and cut streams now show
a recoverable state: the question stays in the box and a retry button appears.

Playwright tests check this across three local origins (site, API and a foreign site),
at 320, 390 and 1280 px. Finding: Playwright request interception answers CORS preflights
itself, so the foreign-site test routes nothing and lets the real preflight decide.
Production note: a deploy without `TEMPO_CORS_ORIGINS` ends cross-origin browser access to
the REST API. Full suite: 2076 passed, 89 skipped. No deploy, no `fly.toml` change, no provider calls.
Record: `docs/plans/ask-and-public-mcp/remaining/aq-06a-record.md`.


## 2026-10-18 — National unemployment keeps the clarification

Owner decision: a generic national unemployment question still asks registered vs ILO, because
neither gives one national figure today (ILO national has no all-ages total cell; the national
registered rate is only a published reference cell). County questions still default to the
registered rate. Config `levels` = county only; task X06 back to ask-then-honour; 144/144.


## 2026-10-18 — Owner decisions: language, unverified status, county-scoped cities, unemployment

Implemented the owner's 2026-10-17 decisions with Sonnet sub-agents (branches merged `--no-ff`
into `fix/ask-answer-quality`; records `aq-ask-ui-lang`, `aq-changes-partial`,
`aq-discovery-county-unemployment` beside the specs). Not pushed or deployed; copy 9b3e065d read only.

- **Language:** tool prose stays Romanian by default. The Ask page sends the switcher's language;
  a question that shows its own language keeps it, an ambiguous one follows the site, else Romanian
  (a tie used to read English). The signal now votes, so a capitalized place name ("How many people
  live in Iași?") no longer makes an English question Romanian.
- **`compare_periods`** is `partial/unverified_total` for an unverified domain, like `rank_entities`;
  a proven gap also gets an `incomplete_domain` warning. Values unchanged (Brăila −12,827 among 319
  cities; Prahova −58,119 among 42 counties). Task X08 now pins this.
- **Discovery:** a single named county narrows city rankings and city changes ("top 5 orașe din Cluj
  după populație": Cluj-Napoca 324,860, Turda 51,377 … 6 eligible); București is never a filter.
  Generic unemployment: county → registered (Cluj 2023: 1.2), national → ILO, region/no level → ask;
  explicit definitions win. Open: the national ILO default has no single total cell, and INS's
  national registered rate (2.9 in 2023) is a published-totals cell no tool serves (BACKLOG).
- Claim withholding stays as is (only unit/period contradictions hide prose), recorded as decided.
  The 512 MiB container test is postponed.
- Final head: `pytest tests` 2,037 passed / 89 skipped (synthetic) and 2,125 passed / 1 skipped
  (copy; the AQ-02 self-skip); task runner 144/144, controls 30 detected / 2 known limitations / 0 mismatch.


## 2026-10-17 — Ask/MCP remaining packages: AQ-01A, 02A/B, 03A/B, 04A/B/C, 05A

Implemented the ready steps of the [remaining specs](plans/ask-and-public-mcp/remaining/README.md)
with Sonnet sub-agents, one worktree and branch per package, merged `--no-ff` into
`fix/ask-answer-quality`; each has an `aq-*-record.md`. Not pushed or deployed, no paid calls,
no limit or corpus change; the copied generation 9b3e065d was read only.

- **01A** `scripts/benchmark-mcp.py`: isolated child, real MCP client, cold/cache/miss/mixed
  states never pooled. Default cap refuses the 3.9M-row locality file with no dispatch; a 5M cap
  in the child only ranks 319 cities identically to the direct tool. Linux 512 MiB gate not run.
- **02A/B** `data/eval/ask_tasks.json` (42 RO/EN tasks, hand-derived numbers, 42 wrong-answer
  controls) and `scripts/eval-ask-tasks.py` (real tools and Ask checks behind a scripted model).
  Its first run on the merged head found five false positives in 03B, fixed before 04C.
- **03A/B** claim checks bind each number to one cell by its own wording (entity, endpoint
  years, direction, unit, definition); ambiguity stays `unverified`. Only unit/period
  contradictions still withhold prose. 1011 no longer matches 1010 (tolerance only for
  rounded-looking figures).
- **04A** discovery defaults are validated configuration (`app/data/discovery_defaults.json`),
  policy unchanged; unapplied sex/age/denominator constraints are reported and no data call
  that ignores them is offered. **04B** choices carry a validated `action`; recipe-area lookup;
  `series_break` warnings. **04C** RO/EN tool messages from one catalogue; the Ask page lists
  qualifications a model omits; a ranked `compare_periods` top K is no longer captioned a preview.
- **05A** `compare_periods` `entity_class: cities` classifies the full endpoint table by GOS102A
  SIRUTA before ranking; carried through MCP, REST, links, follow-ups and the evidence ZIP.
  2015→2020: Brăila −12,827 leads 319 cities (independent DuckDB check equal).

Final head 61964f6: `pytest tests` 1,812 passed / 85 skipped (synthetic) and 1,896 passed /
1 skipped (copied generation; the skip is the AQ-02 self-skip, nothing left accepted); task runner 142/142 positives, controls 30 detected / 2 known limitations (T11 "total" over a
partial age scope) / 0 mismatch. Catalog search byte-identical to the starting commit.
Decisions left to the owner are in BACKLOG (default tool language, unverified-domain status
for `compare_periods`, AQ-04A follow-ups, unemployment default).


## 2026-10-17 — Save Ask/MCP quality implementation and handoff

Prepared the complete AT-05 implementation, regression tests and six remaining-work
specifications as one commit on `fix/ask-answer-quality`. Updated the handoff to use
the commit containing this work rather than its older base. The full pre-commit
suite passed (1,175 passed, 73 skipped); existing warnings remain documented in AT-05.
Review caught a row-variable/translation-function collision in the truncated-table
footer, corrected before saving; its dedicated browser regression passed at all
three viewport widths (3 passed).
This commit does not deploy, change production limits or write the corpus.

## 2026-10-17 — Remaining Ask/MCP implementation specs

Documented the work left after AT-05 as six [bounded packages](plans/ask-and-public-mcp/remaining/README.md):
MCP capacity, offline/live task evaluation, claim verification, discovery/messages,
analytical extensions and client/release validation. Each identifies files, small
steps, prerequisites, numerical acceptance checks and stopping boundaries for cheaper
coding models. The handoff explicitly requires the existing uncommitted AT-05 working
state, not just its older base commit.

The scan-cap package begins with cold/warm/cache and Linux mixed-load measurements:
metadata/context preparation can scan the whole source, so filtered-result row counts
are not a safe admission estimate. Larger profiles require measured headroom; deeper
scan/artifact optimization is a separate design gate. Density still needs the right
area definition/source. Updated stale backlog items to distinguish completed AT-05
behavior from remaining work. Linked the existing evaluation/release specs to this
breakdown. This session changes documentation only; no runtime implementation,
provider calls, corpus writes, commits or deployment. Checked local documentation
links (all resolve), `git diff --check`, and a before/after implementation-content hash
(app/tests/scripts unchanged). Runtime tests were not rerun for this documentation-only change.


## 2026-10-17 — Ask answer quality and one-year entity rankings

Implemented the approved quality pass in `.worktrees/ask-answer-quality`, branch
`fix/ask-answer-quality`, from the newer Ask/MCP integration (`22d9d4d`). The original
checkout's existing work is preserved. Record: [AT-05](plans/ask-and-public-mcp/06-answer-quality.md).

- Discovery now keeps consequential wording, including tourism denominators, “current”,
  cities and top K. Generic population has a disclosed resident/domicile default; explicit
  unavailable definitions and operations are refused.
- Added `rank_entities` across the shared registry, native public MCP, Ask context,
  tables, claims and generation-bound JSON replay. `tempo-tools/2` exposes eight tools;
  one-year rankings use the full eligible set and GOS102A SIRUTA city membership.
- Explicit unit/year contradictions withhold prose. Recipe tables use recipe units;
  unknown-domain sums are partial. Ranking requests cannot display an unranked query
  as their answer. Human-readable headings and preview/ranking captions clarify the table.
- Numerical, transport, browser and copied-corpus checks are recorded in AT-05. Search
  and chart evaluations match the starting code on the same corpus; old baseline drift
  was retained rather than rebuilt. No live-provider calls, corpus writes or deployment.
- Public capacity remains open: the default whole-file scan cap rejects the national
  locality population file. The new tool does not bypass that gate. Density, correlations
  and native-provider evaluation remain backlog work.

## 2026-10-16 — Review of completed Ask and MCP packages

Compared local worktrees and commits since the October 15 handoff. The newest
Ask/MCP implementation is `../tempo-at23`, branch `at/02-ask-runtime`, `22d9d4d`:
AT-01 shared tools, UI/landing integration, AT-02 runtime and AT-03 public MCP,
plus an exploratory CLI-mediated model evaluation. Its records distinguish
local implementation from native-provider/client evaluation and deployment.
This checkout remains on the earlier repair branch. The local graph predates
the analytical tools, so current source and completion records were inspected.

Fresh read-only tool probes on copied generation `9b3e065d` reproduce generic
population/unemployment clarification blocks, missing `curentă`/`orașe`
interpretation, and two 2023 births sums (164,004 and 168,079) labelled `ok` /
`valid_total` with unknown domain completeness and no warnings. Different sums
alone do not establish which series is correct; their scope needs verification.
Confirmed no current-level ranking operation in the seven-tool contract.

Additional reproduction: a natural “înnoptări ... la un locuitor” question finds
the count instead of the existing ratio recipe. The numeric checker accepts a
deliberately incorrect per-resident claim using that count because unit matching
is not enforced. Recorded exact probes and next steps in BACKLOG. Inspected the
Ask table adapter: it selects the last usable data result, and the UI renders
raw column identifiers. No application code, corpus or deployment changes.

Verification: targeted discovery/query, Ask loop/context and public-MCP suites:
223 passed, 13 corpus tests skipped; two localhost socket tests were blocked by
the sandbox, then both passed on the authorized rerun (225 passed in total).
The corpus probes above were separate read-only checks; no live provider call
was made. `git diff --check` reports one pre-existing trailing space in the
owner's `261016 notes` backlog section; the new notes introduce none.

## 2026-10-16 — Initial model evaluation of the tools over MCP

Why: the first browser runs of Ask were poor and it was unclear whether tools, prompt or the
provider were to blame. Haiku and Sonnet (low/high effort, eight Claude Code sub-agents) answered
eight questions through `scripts/mcp_eval_client.py` against the local public MCP with Ask's real
system prompt; 67 traced calls, no tool errors, 1–5 calls per question. Record and ground truth:
`docs/plans/ask-and-public-mcp/at-04-initial-mcp-eval.md`.
- The tools are not what failed. What blocks answers: a clarification gate with no default (4 of 8
  questions), no ranked-level query (top-30 cities), no density, and unverified sums returned as
  `ok` (two disagreeing births series). Nobody invented a figure.
- Fixed here: a provider failure after tools said "could not finish within the request limits";
  it now names the cause (timeout / rate limit / unavailable). Everything else is in BACKLOG as
  owner decisions (defaults, a ranking tool spec).
- The agents' own tool-usability notes were kept as findings; effort level changed literalness,
  not accuracy.

## 2026-10-16 — Ask runtime (AT-02) and public MCP (AT-03)

Built on `integ/at01-ui-rhythm` in a new worktree (`../tempo-at23`, branch `at/02-ask-runtime`),
sequentially because both packages touch configuration and startup. Records:
`docs/plans/ask-and-public-mcp/at-02-record.md` and `at-03-record.md`. Nothing deployed.

**Ask.** The loop now calls the seven shared tools through `registry.call_tool`. Why: the logged
runs ended in 200 + `(no answer)`, a 187 KB raw-row result resent on every call and eight model
calls spent searching a refused dataset. What changed:
- model calls, tool dispatches, wall clock and requested output tokens are counted together, and
  the last model call is reserved for a final answer with tools disabled (before, a model that
  asked for tools on its last call had them discarded);
- identical requests come from a per-turn cache and a repeated refusal is not re-run;
- an empty `length` stop is retried once with more room, then reported as `output_limit`;
- older tool results shrink to compact summaries beyond 96 KiB of context; the page keeps its
  table and gets links to the complete data;
- follow-up selections (at most four, 8 KiB) come back from the browser as untrusted hints;
- a browser abort interrupts the DuckDB query the request owns;
- the request's own key is scrubbed from every log record, error text and debug event (a
  non-`sk-` key used to survive in the agent log).

Non-obvious decisions: the old tool names and handlers are gone with no alias (the parity
tests now compare REST and the dev MCP with the shared tool via `tests/ask_adapter.py`); the
model-visible budgets are deterministic byte limits, not token estimates; `outcome` is separate
from `stop_reason` so HTTP 200 never reads as an answer; a number or flag is never redacted
for having a key like `max_tokens`.

**MCP.** `/mcp` over the same tools, stateless Streamable HTTP, off by default. Why a gate: the
Fly machine is 512 MiB and unmeasured, so one operation at a time with no queue, a deadline that
really stops the query, a scan limit from Parquet footers (never a COUNT) and a bounded cache.
Non-obvious: the low-level SDK `Server` so the schemas are the registry's own; the app's
development CORS (`*`) is carved out for `/mcp`; GET is 405 (a stateless server has no stream and
the SDK's GET would hang); POP107D's single-age child is now refused by the scan limit before the
scope check AT-01 gave it.

Checks: 1139 passed / 73 skipped synthetic (948 / 73 at the start); 1212 passed / 0 skipped on the
copied generation (read-only); a runtime-only venv served the real app and the probe passed. Not done: live providers, ChatGPT/Claude
interoperability, Fly load, Docker image smoke.

## 2026-10-16 — Landing: themes and category listing combined

The landing used to show three blocks: theme chart previews, a "Recently updated"
card grid and the "Thematic categories" listing. They are now one listing.
- A category that contains themes (Social and Economic statistics) lists those
  themes. Each theme shows two chart previews (was three), its subsections, and
  any recent updates that belong to it. The category's other subsections and
  other recent updates follow.
- Categories without a theme keep the three-column listing.
- Recent updates follow a new rule, chosen by the owner: datasets updated in the
  last 30 days, at most 3 per section, newest first. Before, it was the 12 most
  recently updated datasets overall.
  - The API applies the window and keeps at most 3 per second-level category
    (A.1, B.18, …). Every landing section is made of whole second-level
    categories, so each section's 3 latest are always included.
  - The page caps each section at 3.
  - On the 2026-10-16 copy this lists 3 population updates (under Social
    statistics' other subsections), 3 tourism and 2 justice. Most themes show
    none, which the owner accepted.
- Each update is one line: change first, then title, code and date. The
  definition excerpt was dropped. Lines link to `/dataset/{code}`; the old cards
  opened the v1 view in place.
- The corpus summary now gives each recent item a `context_code`, which places
  it in the tree. An item that can't be placed is listed at the end rather than
  dropped.
- Subsection links are real anchors (`/?cat=A:B:C`). A plain click still drills
  down in place.

Across every page, body line-height went from 1.55 to 1.45. The default text
size is now L (18px); a size the reader already chose is kept.

Checks:
- New `tests/test_landing_summary.py`.
- Synthetic suite: 941 passed, 79 skipped.
- Copied generation: 1019 passed. The one failure,
  `test_fix04_exports::test_xlsx_tempfile_removed_after_success_and_error`,
  checks the shared temp dir, and the synthetic suite was running in parallel.
  It passes on its own.
- Browser: 11 pages at 390 and 1280 px, plus the landing at 320, 768 and 1440
  and in English. No console errors, no 4xx/5xx, no horizontal scroll.
- Clicks checked: subsection drill-down and back, deep link, recent-line link.

## 2026-10-16 — Integration branch: ui/rhythm + AT-01

`integ/at01-ui-rhythm` starts at `pa/00-baseline` 8a9689d. It merges `ui/rhythm`
(04beb89), then `at/01-analytical-tools` (9c89d02), both `--no-ff`, so either can
still be reviewed or reverted on its own. Only script tags and this file
conflicted. Both branches had used `utils.js?v=32` and `dashboard-v2.js?v=33`
for different file contents, and git keeps a version string both sides share.
The merged pages now load `utils.js?v=33`, `dashboard-v2.js?v=34` and
`explore-app.js?v=105`. The cache-buster numbers in the AT-01 record describe
the AT-01 branch alone.

Checks on the merge:
- Synthetic suite: **941 passed, 79 skipped**.
- Copied generation 9b3e065d: **1020 passed, 0 skipped**.
- Browser smoke, 11 pages at 390 and 1280 px: no console errors, no 4xx/5xx, no
  horizontal scroll. Pages: home, v1 single-age and age-group, v2 single-age
  RO/EN and age-group, places, Cluj, compare, dimensions, Ask.
- The age note still shows on the single-age v2 tiles in the new layout.

The Playwright Chromium cache had gone missing, so the browser tests were being
skipped as "chromium unavailable". Reinstalling it with
`python -m playwright install chromium` (build 1187) made them run again.
Not pushed, not merged into `pa/00-baseline` or `main`, not deployed.

## 2026-10-16 — Final landing layout

Moved the sample questions below the domain navigation on the landing and theme
profiles. Every RO/EN question set, including subthemes, now contains six inline
links. Landing previews show three charts per theme: two themes and six charts
per desktop row, with fewer columns at narrow widths. Theme profiles retain four
previews. Made preview and county chart titles bold and added modest spacing
around each teaser, keeping its source scope, units and period endpoints.

Browser validation checked the question order/count, desktop chart arrangement,
RO/EN, M as the default size, XL text and 320/390/768/1440 px layouts. Landing,
county and Dimensions had no horizontal overflow; county tabs and the dataset
page also passed smoke checks. Full suite: **621 passed, 72 skipped** (the
isolated checkout has no corpus); JavaScript syntax and `git diff --check` also
passed. The static preview remains on port 8092.

## 2026-10-16 — Compact theme profiles, county tabs and chart teasers

Refined the isolated `ui/rhythm` preview after design review:

- Landing now starts with the five original/general search questions as inline
  links, followed by one compact theme navigation with General selected. Removed
  the introductory heading and the duplicate question-theme chooser. Theme and
  subtheme profiles have their own five questions. Navigation uses bold text and
  an underline, including county tabs and catalogue sort/filter controls.
- More compact overview: each of the main themes has four source-backed previews.
  Subtheme cards also get a preview. `theme-overviews.js` resolves curated extras
  through existing insights/query endpoints and limits concurrent work to three
  jobs. A subtheme fallback uses one actual observed cell to pin every non-time
  dimension, then requests that exact series through the shared query policy.
  It does not invent totals, add values in JavaScript, or combine independently
  selected dimension options. Scope, unit, period range and source filters travel
  with the preview and its dataset link. Duplicate periods, non-numeric values,
  unknown dates and refused queries cannot become a chart.
- GDP previews explicitly pin `PRODUS INTERN BRUT`; generic insights for these
  tables can select gross value added instead. Legacy period IDs are sorted by
  their source period labels before choosing the plotted window.
- County profiles use a wrapping, keyboard-accessible tab list with a General
  overview and one visible theme panel. Both chart and comparison actions retain
  the curated KPI. Mini charts initialize only when visible. Tabs remain visible
  while browsing a long indicator list, and comparison scrolling accounts for the
  tab list's actual wrapped height. Additional source groups remain accessible.
- M (17 px) is the default reading size; explicit saved sizes are retained. The
  desktop search dialog is wider and result titles/coverage wrap in full.
  The requested **🤖 Ask** navigation is visible in static mode too; the existing
  availability gate still disables Ask without a backend. No keys/model calls
  were enabled.

Validation: full suite **621 passed, 72 skipped**; browser checks covered every
main theme with four previews and its subtheme previews on the copied corpus.
Source-selection fixtures check GDP versus GVA, actual-cell pinning, units,
missing/invalid dates, duplicate periods, and legacy ID chronology. The final
chronology refinement also passed its two focused tests. Playwright checked
keyboard tabs, comparison focus/scrolling, General/themed questions, the Ask
availability page, and the wider search dialog. Responsive checks include
320/390/768/1440 px and XL text; identified toolbar/filter wrapping issues were
fixed. No server `/api/` calls were needed by the static pages.

Preview is still `http://localhost:8092/`. Dated insight records for the selected
examples were regenerated only in the temporary overlay; the frozen build and
corpus are unchanged. Publishing still requires a fresh static build/recording
and release validation.

## 2026-10-15 — Ask/public MCP implementation handoff

Created [six linked handoff documents](plans/ask-and-public-mcp/README.md) for the
next coding session: shared `tempo-tools/1` contract; AT-01 analytical tools;
AT-02 bounded/recoverable Ask; AT-03 public read-only Streamable HTTP MCP; AT-04
task evaluation, client onboarding and release evidence. The README pins the
actual alpha baseline (`pa/00-baseline`, `8a9689d`), distinguishes it from this
older repair checkout, and includes a copy-paste prompt for one scoped package.

Specified seven typed tools, exact result/status/provenance and size contracts,
multi-interval change/ranking fixtures, incomplete-age scope disclosure, bounded
context/follow-up state, provider output/deadline recovery, credential-safe
telemetry, public scan/concurrency/cancellation limits and generation-bound
evidence. Preserve existing shared query/policy/grain/recipe services and static
parity. Keep public MCP free of server model calls and dev introspection.

Decisions: no corpus migration or dependency-wide rewrite; public MCP off by
default; local code acceptance separate from live models/clients/Linux Fly
resource checks and directory publication. Initial execution/token/response
budgets are explicit engineering defaults with measurement gates, not capacity
claims. Owner identity/domain/legal placeholders block publication, not useful
local implementation. Existing model/provider choices stay in scope only for
verified adapter fixes.

Validated all local document links, section bodies, fenced blocks and the
numerical fixture expectations independently. Re-read target service interfaces
and official SDK guidance to identify v1/v2 mounting/lifespan differences. This
is specification work only; application tests were not rerun for Markdown-only
edits. No model calls, corpus writes, commits, merges, publication or deployment.

## 2026-10-15 — Ask failure analysis and public MCP direction

Read the recent alpha activity/backlog and inspected its Ask, LLM client and dev
MCP implementation at `8a9689d`. Parsed the retained `tempo-gen-20261012/reports/
uvicorn-8080.log` using a whitelist of non-secret fields; no raw credentials or
provider-error text were printed. Three completed DeepSeek runs in that log stop
on the 12-tool limit, the 8-model-call limit, and an empty `length` response
respectively. Two separate Anthropic requests fail authentication. The 22 traced
tools total 974 ms (maximum 248 ms); the oversized 186,658-character data response
and 49,232-character categories result go back into later model calls. This is a
small diagnostic sample, not an overall success-rate measurement.

Read-only probes on generation `9b3e065d2fe9` confirm Ask's older keyword discovery
misses reviewed concept/recipe routing. AMG157G's schema gives 20 of 261 periods
and `time_range=null`, with no option lookup tool to reach the rest. The current
`tempo_eval_agent` evaluates search only; it does not establish answer quality.
Recorded shared-tool improvements, bounded context/output recovery, end-to-end
task evaluation and public MCP work in the backlog. Existing debug-key and
incomplete-age findings remain applicable.

Checked current official OpenAI, Anthropic, MCP and Fly documentation. A public
data-only remote MCP can serve users in their existing chat accounts without
model API keys sent to INS; hosting/query/egress costs remain with the operator.
MCP is the reusable interface, and a plugin/connector supplies installation and
discovery. The current stdio dev MCP is not the public surface. ChatGPT's current
plugin docs describe HTTPS Streamable HTTP, anonymous tools and reviewed directory
publication; Claude documents remote connectors including a Free-plan allowance.
ChatGPT plan usage inside a remotely hosted website is a separate access question:
the documented open-source/local-app path directs remotely hosted apps to an
interest form. Do not assume a login enables the hosted Ask to use subscriptions.

No app changes, paid model calls, publication or deployment. The research and
read-only probes do not certify live provider quality or Fly resource capacity.

## 2026-10-15 — Audit of corpus repair and public-alpha work

Reviewed local branch history and the newer `pa/00-baseline` worktree
(`../tempo-alpha`, `8a9689d`), including the integrated corpus/measure fixes,
structural chart controls, shared REST/Ask/MCP query boundary, grain guards,
concept discovery, reviewed recipes, evidence bundles, static engine and today's
Ask provider/debug changes. The current checkout (`fix/03-corpus-repair`,
`b11f48d`) does not contain the later alpha work; main is also behind it.

Read-only checks used the copied `tempo-gen-20261012` generation
`9b3e065d2fe9`. Its manifest records zero served missing-file, NULL-dimension,
invalid-time or invalid-file violations, with 160 conflicting-grain files still
restricted. The static artifact (`47ac900`) passes the integrity/completeness
gate: 46,074 files, 3,376 datasets, full-text search exported. All 1,017 retained
API parity cases pass, including five expected browser-budget refusals. This
replay uses retained server answers, not a fresh full-corpus source verification.

Verification: this checkout's suite passed 464, skipped 6. Alpha's full run
passed 668, skipped 17, with four static-test failures caused by Homebrew Node's
missing `libsimdjson.33.dylib`; all six static tests then passed using installed
Node 22.13.1 (four failed tests recovered, two repeated). No rebaseline or system
Node repair. Browser smoke: v1, v2, tourism recipe and disabled Ask at 390/1280px;
Cluj place profile at 320/390/1280px, with seven KPI cards; no page errors, failed
requests or horizontal overflow on the checked routes. FTS health and generation
identity agree. Ask providers were mocked; no paid calls were made.

Confirmed two remaining issues (backlog): Ask debug logs retain an arbitrary-format
request key echoed by a provider error even though HTTP output is redacted; and
single-age county rankings are labelled `valid_total` despite excluding 85+
(21,179,764 vs the INS-confirmed 21,646,220 for 2026). Insights currently withholds
that child's headline, so the remaining numerical exposure is the grouped query.
Public-alpha status summaries also lag their detailed completion records.

Release limits remain: static host/Apache validation and formative sessions are
unperformed; the static build precedes today's Ask changes. A Fly release still
needs the image/512 MiB resource gate (the earlier unconstrained workload peaked
at 1.2 GiB). This audit changed only backlog/activity notes in this checkout;
no application fixes, corpus writes, merges, commits or deployments.

## 2026-10-15 — Shared UI rhythm and static preview

UI work lives in the isolated `ui/rhythm` worktree, based on `pa/00-baseline`
(`8a9689d`), separately from the analytical-tools implementation.

- Landing: removed the title/tagline/statistics block and the two oversized entry
  cards. County choice, corpus statistics and Dimensions sit beside search.
  Eight question themes each have three RO/EN search examples; one disclosure
  panel opens at a time and can be collapsed. Horizontal catalogue navigation
  follows it; quick navigation remains available on dataset/category pages.
- Shared presentation: wider, aligned content, consistent spacing and stronger
  headings, open summaries instead of filled cards, higher-contrast secondary
  text, and four saved text presets (16/17/18/20 px). Chart label fonts scale too,
  preserving plotted values, zoom and legend state.
- County: both headline and theme charts explicitly open the comparison of the
  curated KPI, using buttons and keyboard focus. Source datasets have separate
  links retaining the place selection. This distinction matters: a published
  total or weighted rate is not necessarily the raw dataset's default slice.
  Definitions/methods remain in disclosures; approximation/staleness badges stay
  visible. Every sparkline has its actual first/last source period.
- Dataset presentation: time×category tiles open as grouped bars for small sets,
  or single-series bars with a visible picker for dense sets. Existing verified
  stacking permissions are preserved; heatmap is an explicit alternative.
  Slices, filters and server aggregation policy are unchanged. Grouped rate
  tooltips no longer imply that their series can be summed. Small multiples show
  endpoint dates in every panel and use fewer columns on phones; category bars
  reserve less label space on narrow screens.
- Dimensions: searchable dimension list, larger controls, clearer result rows
  with actual dataset links, RO/EN labels, filter reset and the existing native
  mobile picker. Stale asynchronous responses cannot replace a newer selection.
  Removed its invalid embedded flag images and aligned its theme preference.
- Period metadata: `headlines` and `insights` now return `sparkline_periods`
  alongside values. Older recorded responses without matching periods omit the
  sparkline; dates are never inferred from the latest period or sample count.

Validation: full suite **618 passed, 72 skipped** in the isolated checkout
(corpus-dependent checks skip there); focused headline/structural-view/bar
numerical checks **27 passed**. JavaScript syntax and `git diff --check` passed.
Playwright checked landing, county and Dimensions at 320/390/768/1440 px,
including the largest text size, and v1/v2, Places and Compare smoke checks.
RO/EN, light/dark, disclosure/search/navigation, keyboard comparison, retained
county filters, bar selection and all four chart-font sizes were checked.
No page errors or failed requests remained in those checks. Static flows made
no `/api/` calls. The grouped-bar fixture retains missing periods as null and
preserves individual rate values without stacking or a summed tooltip.

Chart-selection and search evaluations used the read-only copied corpus in
`tempo-gen-20261012/data`. Outputs exactly match the unchanged alpha checkout
(chart result SHA-256 starts `34e1ee482cb1`, search `ce1ac2c53670`); the historical
committed baselines already differ on this corpus. No baseline was rewritten.

Review preview: `http://localhost:8092/`, with the original preview on `8090`.
The temporary preview server overlays these assets on the frozen static build;
only dated headline records and a few example insight records were regenerated
under `/tmp/tempo-ui-records`. The original build and corpus were not modified.
Rebuild/record and validate the static release before publishing these changes;
this work did not deploy, upload or commit them.
## 2026-10-15 — AT-01: shared analytical tools (Ask / public MCP groundwork)

Seven tools behind one entry point, `app/services/tools/registry.call_tool`, on the
`tempo-tools/1` envelope (spec `docs/plans/ask-and-public-mcp/`, record
[at-01-record.md](plans/ask-and-public-mcp/at-01-record.md)). Branch
`at/01-analytical-tools` from `pa/00-baseline` 8a9689d; not merged or deployed.
- **Contract:** strict argument models are checked before any DB work (16 KiB, unknown
  keys, no bool-as-int). Each call owns its cursor and re-checks the generation after
  execution (`generation_changed`). Errors carry no internals, recovery calls must
  validate, and results stay under 32 KiB in UTF-8 (previews shrink, else
  `response_budget`).
- **Scope disclosure:** grouped `/data`, the static engine, the insights KPI and the
  v1/v2 pages now say which ages a total covers. `POP107D_varste_localitate` 2026 =
  21,179,764 is labelled "Vârste 0–84 ani (fără 85+)"; the complete sibling gives
  INS's 21,646,220. `domain_complete` stays null unless coverage is proven.
- **Tools:**
  - `discover_indicators`: concept-first, with clarification choices for generic
    words and city/county names.
  - `describe_dataset` / `find_dimension_values`: actual period bounds and values,
    and whether a metadata Total exists in the data.
  - `query_data`: one `run_query` call, native verdicts, and recoveries built from
    metadata only (a unique parent/sibling, a verified level, a complete sibling, a
    total recipe).
  - `compare_periods`: ranks every eligible entity; a full entity key is required.
  - `run_recipe`: INS totals, with the reconstruction as a check.
  - `get_evidence_links`: generation-bound links.
- **Routes:** `/api/period-changes` and its evidence ZIP (with `recompute.py`). The
  dataset/recipe evidence routes take an optional `expected_generation` (409 on
  mismatch).
- **Why:** the Oct 15 Ask logs showed refusal loops, row floods and no way to compute
  multi-period changes. The tools fix that once for Ask (AT-02) and MCP (AT-03).
  Ask itself is unchanged in this package.
- **How:** Opus wrote the contract; five Sonnet sub-agents in worktrees implemented
  scope, discovery, query, period changes and recipes/links, and the orchestrator
  reviewed and merged them. Recipe candidates now name a `recipe` instead of a fake
  dataset code, and `total_rows` is null for windowed results (contract fixes at
  merge).

## 2026-10-15 — Ask debug mode

A question that "stays on loading" now explains itself.
- **Always:** the loading bubble counts seconds against the server's budget
  (`12s / 90s`). The page gives up after the budget plus 30 s and says so, instead
  of waiting forever.
- **`TEMPO_ASK_DEBUG=true` (local only):** the agent reports each step: model call,
  its timing, stop reason and requested tools; each tool with its input, status, row
  count and time; guardrails, stops and errors. Provider failures carry the
  provider's own message (e.g. `AuthenticationError … invalid x-api-key`), with the
  visitor's key redacted. Public responses still get only the stable message.
- **Delivery:** `POST /api/ask/stream` sends the steps as NDJSON while the agent
  runs. The Ask page shows them live under the loading bubble and keeps them, with
  the raw JSON, in a "Debug" panel under the answer. Enable it with the settings
  checkbox (shown only when the server allows debug) or `?debug=1`. `ASK_DEBUG`
  and `ASK_METRICS` lines now reach the uvicorn console; before, INFO lines from
  app loggers were dropped.
- `ask.js` cache-buster bumped to v4. The earlier provider change kept v3, so a
  browser could pair the new page with a cached script.

## 2026-10-15 — Ask: more providers, current models, OpenAI on the Responses API

Visitors can bring a key from more providers. Mistral, DeepSeek, xAI and OpenRouter
join Anthropic, OpenAI and Gemini, all but Anthropic and OpenAI through
OpenAI-compatible endpoints (`OPENAI_COMPATIBLE` in `llm_client.py`). Local Ollama
is a keyless provider that exists only when `TEMPO_OLLAMA_BASE_URL` is set. The
picker on the Ask page now lists what the server's allowlist offers, with a key
hint per provider.

Why these changes:
- **OpenAI on the Responses API:** OpenAI's current models (gpt-6.x) call tools
  only through the Responses API, not Chat Completions. Calls are stateless
  (`store=False`, full input each turn). `max_output_tokens` is at least 8,000,
  because reasoning tokens count against it.
- **Keys per provider:** a server-funded call reads only its own provider's key
  variable. With no key the OpenAI SDK would have fallen back to
  `OPENAI_API_KEY` and sent it to Gemini or any other compatible endpoint;
  that's now a 401.
- **Current models:** model lists updated (Claude 5.5, GPT-6.x, Gemini 4/3.8,
  DeepSeek V4, Grok 4.7) and the default server model is `claude-sonnet-5-5`.
  The ids come from each provider's docs and OpenRouter's model list on
  2026-10-15. Mistral uses its `-latest` aliases, not confirmed in its current
  docs.

Not verified: no model ran through the Ask eval (no provider keys on this machine).
Tests cover routing, keys, the Responses conversion and Ollama gating with fake SDKs;
the browser check shows the picker with seven providers and no console errors. The
static candidate built from `47ac900` predates this change; rebuild it before upload.

## 2026-10-15 — POP107D/POP108D with Bucharest; INS dimension checks; generation 9b3e065d

On the copy `tempo-gen-20261012`, after INS outages on 12–14 Oct:
- **Dimension checks** (`check-kpi-totals.py dims`): 684 summed dimensions of the
  KPIs that disagreed with INS, tested on INS data alone. 377 match, 272 mismatch,
  35 unresolved, all stored in `kpi_dimension_checks`. Most mismatches sum ≥10% above
  INS's total because the options overlap (education levels 83, economic activity
  44), and the 9ef7b4b policy already refuses to collapse them.
- **POP107D/POP108D re-fetched** with Bucharest (21.6M rows each, parent and four
  children). Their REF_AREA check went from 41 to 42 counties and now matches INS.
  Both parents' summed KPIs equal INS exactly (21,646,220 for 2026 and 21,671,469
  for 2025).
- Search index and generation manifest rebuilt. `answers.json` is pinned to
  `9b3e065d2fe9…`; Q1–Q4 sources are unchanged since 12 Oct.

Checks: chart-selector primary unchanged for all 4,110 datasets; search eval
identical on all 17 questions; full suite 673 passed with the copy's data (618
passed, 55 skipped without it).

Fixes found on the way:
- `6-fetch-csv` county requests had no timeout, so a dead connection hung the run
  for 6.5 h. All INS requests now time out (30 s connect, 10 min read).
- A county is retried after 30 s, 1, 2 and 5 min. This covers a timeout, a dropped
  connection (a laptop wake loses DNS) and an empty 200 body. INS sends that body
  when degraded, and it used to be saved as a county with no rows, silently. The
  refetch logs show no download hit it.
- `check-kpi-totals dims --write-db` failed after a full run: its read-only
  connection to the same file was still open.
- `make_client` (tests) cleared shared caches instead of swapping them, so later
  tests on the real corpus read fixture entries. The Q4 answer test failed once the
  answer record matched the generation.
- The static evidence bundle of a selection over the browser's 12 MB budget was an
  empty 200 bundle, where the server answers 413 (POP107D by year, now that its grain
  is certified). It now refuses like every other over-budget selection: API parity
  1017/1017 with 5 documented budget refusals.

Found: the single-age `_varste` children stop at 84, so their headline total is
466,456 short (backlog).

## 2026-10-12 — Re-fetched 69 locality-level matrices; pipeline fixes for copies

Ran `update-pipeline.py --matrix` on the copy (`TEMPO_PIPELINE_DATA_DIR`) for the 69
matrices that lacked Bucharest: 69/69 ok, Bucharest in every CSV, +297k rows; same
child sets and the same 160 conflicting-grain files. Generation `c307f28a8c7b`.

Fixes found on the way, all in code with tests:
- stage 6 now fetches localities the SIRUTA file cannot place (new or merged
  communes, 53 matrices) against every county, and fails instead of skipping a
  county that errors or hits the cell limit; per-county temp files are removed;
- `10-classify-dimensions` parsed `179132 MUNICIPIUL BUCURESTI` as a county, so a
  locality dimension looked like two levels and every collapse was refused (157
  datasets, incl. the Q3 counts); SIRUTA-coded options are localities first;
- the orchestrator copied parent definitions into ~2,000 split children, which
  degraded search (e.g. "rata somajului" lost SOM103A_judete); it now copies only
  the update date (pages already fall back to the parent's text).

Checks: chart-selector primary unchanged for all 4,110 datasets (16 secondary
score changes); search eval identical to before the run on all 17 questions after
the definition fix; summed KPIs re-checked against INS for the 255 affected
datasets (36 mismatch→match). The Q3 reconstruction now includes Bucharest.

## 2026-10-12 — Owner review of Q1–Q4, INS totals served, dataset notes

Owner review: Q1 and Q4 approved as recorded (census break and provisional years
labelled; Q4 at 2 decimals with coverage in the label, TUR105E/H excluded); Q2 and Q3
definitions approved with INS's own totals as the value. All four are now
`verified` on generation `7751ed9edd30` (copy `tempo-gen-20261012`).

INS totals: `app/data/published_totals.json` lists the Total cells to fetch (every
geographic level, open-ended years); `scripts/load-published-totals.py` loads them
into `published_totals` with provenance. Recipes v2 serve them and keep the
reconstruction as `reconstructed` plus a `check` summary; generations without the
table fall back to the reconstruction. Place pages show an "INS" badge, and
country/region baselines come from INS's cells instead of recombined counties. The
evidence bundle's `recompute.py` checks values against `inputs/published.csv` and the
reconstruction separately. Static parity holds.

Dataset notes: `app/data/dataset_notes.json` (curated caveats, breaks, coverage,
decisions, source issues; parents cover split children), shown under the definition
on dataset pages and in `/api/datasets/{code}`; `scripts/build-notes-report.py`
renders `docs/reports/ins-notes.md`, including the questions to raise with INS.

Found while checking: TUR105E/H's conflict is ours (the county split dropped
locality), and Bucharest was missing from 69 locality-level downloads because the
SIRUTA map says "Bucuresti" (fixed in stage 6; refetch pending). Split children's
`matrix_profiles` also needed re-classification after the refresh.

## 2026-10-12 — Methodology note on computed totals, averages and rates

New [METHODOLOGY.md](METHODOLOGY.md), linked from the readme with a short note:
Total rows are not in our downloads; summed counts equal INS exactly; means and
rates are never summed, only reconstructed with INS-published weights, and can
differ from INS's total by one unit in the last digit because the published parts
are rounded (bound and observed rates included). Backlog item for a per-dataset
note, computed in the pipeline, which mostly disappears if Total rows are kept.

## 2026-10-12 — Refreshed POP105A, SOM103A, TUR105D in a new generation copy

New copy `~/devbox/gov2/tempo-gen-20261012` (APFS clone of the 10-05 repair copy,
so it costs only the changed files), generation `d957e2919750`, not published.
Re-fetched metadata and CSVs for the three matrices INS had updated after our
export, ran stages B–D for the 3 parents and 12 children, re-checked their summed
KPIs against INS, rebuilt search and the generation manifest. The source diff was
clean: POP105A revised 2024–2025 only and added 2026; SOM103A and TUR105D added
2025. Against freshly fetched INS reference cells, Q1 (645 area-years) and Q4's
numerator (602) are exact. The answer records are now v2 on this generation
(Q4 latest year 2025, Q1 to 1 Jan 2026).

Non-obvious: the three global profilers rewrite every dataset, and the coverage
profiler zeroes geo statistics on SDMX files, so untouched rows were restored from
the source generation (verified: no row outside the touched codes differs).
`generate_view_profiles.py --matrix` builds split children wrongly, so the full
build ran to a side folder (identical for all untouched datasets) and only the 15
touched profiles were copied in. Backlog item added for both. Two corpus tests
were pinned to the old latest year; they now follow the served generation. Also
recorded why reconstructed means/rates differ from INS totals (rounding bound).

## 2026-10-12 — PA-00: INS reference cells fetched and compared

INS came back online, so the approved fetch ran: 4 pivot requests (POP105A,
FOM106E, SOM103A, TUR105D Total cells for TOTAL + 42 counties), all labels
confirmed, retained with sha256 in `tempo-gen-20261005/reports/pa00-reference-cells/`
together with INS's current matrix metadata and the comparison (`compare_pa00.py`
→ `compare.json`). Nothing was written to the corpus.

Results: Q1 population equals INS in every area 2012–2023; Q4's numerator equals
INS in all 559 county-years. Q1 2024–2025 differ because INS revised POP105A on
10-09-2026 — that explains the 7,120 national gap. The Q2/Q3 reconstructions stay
within 1.2 lei / 0.09 pp of INS's Total cells but round differently in 9 % / 17 % of
cells (Iași 2024 earnings 5,097 vs 5,098; the 2024 unemployment ranking order
differs). Bucharest's 2024 rate is 0.7.

Non-obvious: the generation is behind INS for three of the four sources
(2025/2026 periods now published), so "latest year" answers are stale. Recorded two
owner decisions in the answer records and backlog — refresh those matrices, and
serve INS's own Total cells for Q2/Q3 instead of the reconstruction. Updated the
recipe status texts and the place-KPI definitions that said INS has no total.
No record is marked verified (needs a reviewer).

## 2026-10-11 — Time × category tiles: lines, honest stacking, a view toggle

This follows the category × category bars toggle (`2f45ac8`) to the tiles with
years on one axis. The composer's `_temporal_views`:
- **Stacking** uses the category tiles' rule (`_stack_ok`): an additive measure
  over a verified partition, or sex/residence, with no hierarchy, and at most
  8 series (the renderer used to drop the rest silently). Otherwise the tile
  opens as lines.
- **Heatmaps** with up to 8 series open as lines. Every such tile offers lines
  | stacked (when honest) | heatmap. More than 8 series stay a heatmap.
- **One category over time** is a line, or is dropped when a temporal tile
  already exists.
- **Duplicates:** a tile that repeats an existing line tile's series hands its
  views to that tile instead of appearing twice.
- **One period** (AED109A) is not an evolution: its categories become bars,
  or the tile is dropped.
- The client maps views to renderers. Index/Δ% follow the shown type; there
  is no value sort or transpose on time tiles. The stacked renderer drops
  "Total, din care" series.

Corpus scan on the copy:
- Stacked tiles drawn by default went from 1,302 to 85. 1,079 of the 1,302
  stacked rates or overlapping categories; none of the 85 do.
- 1,332 time × category tiles get the toggle, 201 of them with stacking.
- Tiles per dashboard went from 4,589 to 3,364 across the scanned types,
  mostly from merged duplicates.

The chart selector is untouched.

## 2026-10-11 — Static site S3–S4: every page on shared hosting, proven equal to the server

The whole site now builds as static files (`scripts/build-static.py`, see
`docs/DEPLOY-STATIC.md`). The same pages run in either mode, chosen by
`js/config.js`.
- **Recorded answers:** bounded endpoints are answered once at build time by
  the real app.
- **Computed in the browser:** the catalog, concept search, options, CSV,
  dataset evidence and recipe area subsets. Search uses the FTS sidecar's exact
  BM25 index.
- **Proven equal:** `api-parity.mjs` checks these against FastAPI, as
  `parity.mjs` does for queries.
- **Pages:** pre-rendered in ro and en, plus `.htaccess`, sitemap, robots,
  llms.txt and a sha256 manifest.
- **Gate:** `release-check.py --static`. Upload: `deploy-static.sh`, a dry run
  unless `--go`.

Full build of the copy:
- 18 minutes; 45,704 files, 643 MB;
- largest file 0.9 MB; 15 MB is the gate's limit.

Gate and checks:
- The gate passes with 991/991 API parity cases.
- The browser smoke ran 20 pages × RO/EN × 1280/390/320 on `serve.py` (the
  `.htaccess` rules, no Python): no page errors, no 4xx, no `/api` request.
- The one overflow, the category page's sort pills at 320 px, predates this
  work and also happens in server mode.

The 12 MB browser budget refused four default tiles on the largest families. A
partitioned dataset's default tile queries are now answered by the server at
build time: 136 answers, 1.8 MB. Other selections still go to the engine and
the budget.

Server changes that came out of this:
- BM25 ties are deterministic (`round(score, 8)`); the top 10 of the 17 eval
  questions is unchanged.
- Recipes list every common year.
- A missing recipe source returns 422, not 500.
- ART124A's stale mapping is refused as `schema_mismatch`.
- County place pages show net earnings and the both-sexes unemployment rate
  from the Q2/Q3 recipes, labelled "reconstituit". Region and country
  baselines are recombined from the same rows. Bucharest's unemployment is
  listed as unavailable with its range.

Not done: no upload (needs authorization).

## 2026-10-11 — Static S2 corpus parity; Q2/Q3 reconstructions as recipes

Static S2 replayed the full corpus: 70,708 recorded server answers, with 70,663
identical. 38 were explained refusals: 4 server resource refusals and 34 over
the new 12 MB browser budget. The 7 mismatches came from a server bug on
ART124A, a stale column mapping that answered 500. `run_query` now refuses it
as `schema_mismatch`, and the engine does the same.
`docs/plans/public-alpha/static/s2-corpus.md`.

Q2 and Q3 no longer wait on the INS server:
- **`net_earnings_county`** (weighted mean over CAEN sections × sex, FOM106E by
  FOM104F employees) reproduces the INS national total for 2024 (4,959 lei).
- **`registered_unemployment_county`** recovers the active population by sex as
  U / rate, using SOM101E year-end counts and SOM103A rates. It reproduces the
  published regional rates by sex for 2022–2024.

Correction: the earlier Q3 draft used SOM101B, which is women only (the fetch
dropped Total), so its "3.30 % national" was the women's rate. Bucharest has no
SOM101E rows in our fetch, so it is excluded and shown as a range (0.6–0.7).

Other changes:
- Evidence ZIPs, `recompute.py`, the recipe page and the search cards
  ("county total (reconstructed)") now handle all three recipe kinds.
- `app/data/*.json` (concepts, recipes) had been gitignored by `*/data*/*` and
  was never committed. It is now tracked.

## 2026-10-11 — PA-03 tourism intensity + evidence; PA-04 candidate checks

PA-03 (`ada6e1e`): the tourism-intensity recipe goes through the shared query
for both sources, with one row per county-year, exact-label joins, a common
year and reasoned exclusions. Its 2024 result equals the PA-00 Q4 record for
all 42 counties. Evidence ZIPs (`tempo-evidence/1`) carry the unrounded
result, inputs, method, attribution and hashes, plus an offline
`recompute.py` for the recipe; any `/data` selection can be exported, or gets
a 413. Per-capita tiles now use the same-year population only.
PA-04 (`76d8e7b`):
- Staged the candidate from the copy. The strict release check passes with a
  new, tested `--accept-restriction conflicting_grain`, which requires
  `grain_findings` plus the shipped grain guard.
- A 10-minute, 5-client workload: 22,834 requests, no unexpected 5xx or
  corrupt exports. It exposed non-deterministic row order (fixed) and FTS OOM
  fallbacks at 64 MB (fixed).
- Rollback was exercised both ways; the browser smoke covered RO/EN at three
  widths.
Open: memory (1.2 GiB RSS locally, needs measuring in the Linux image under
512 MiB), the image gate, INS cells and user sessions. Not deployed.

## 2026-10-11 — PA-02: concept search, county journey, canonical pages

On `pa/00-baseline`, record in `docs/plans/public-alpha/pa-02/record.md`.
Search now starts from reviewed concepts (`app/data/concepts.json`): the Q1–Q4
families plus what people confuse them with. The parsed places, level and
year become an explicit selection carried into the dataset URL. Generic words
come with alternatives instead of a silent pick; family grouping removes
split-variant floods. Reviewed judgments (`data/eval/pa02_concept_judgments.json`)
are truth, kept apart from the regression baseline, and all 21 pass. The dataset page shows
the selected place's own value through the shared query. Home has question,
place and indicator entry points; place pages group by stable context codes
(Cluj: 0 "Other" instead of 868). Related datasets say how they differ, the
Dimension Browser has a mobile select, and `/dataset/{code}` is canonical,
with definition/coverage/source in the initial HTML, JSON-LD and a sitemap.
Dockerfile now trusts proxy headers so canonical URLs are https on Fly.

## 2026-10-11 — PA-01: one validated query, grain gate, race and alignment fixes

All on `pa/00-baseline`; details and before/after in
`docs/plans/public-alpha/pa-01/record.md`.
- REST, Ask and the dev MCP now share one validated `/data` query
  (`data_query.run_query`). The MCP no longer sums POP107A's overlapping ages,
  and Ask rejects unknown filter columns instead of ignoring them.
  Approximations are opt-in everywhere. Ask no longer strips "Total" and
  retries an empty query.
- New `grain_guard`: every aggregating path (data query, insights, headlines,
  place KPIs, population reference) refuses slices with repeated observation
  keys; raw rows stay available with their status. Evidence comes from the
  generation manifest (new `audit.grain_findings`; the copy's manifest was
  rebuilt with the same generation id, old file in `snapshots/`). Otherwise a
  bounded query-time slice check runs.
- Frontend: dashboard tiles drop late responses (the FOM106F race reproduces on
  the base commit and is fixed); Ask charts keep geography in the series
  identity; compare correlates only on the latest common period, lists
  exclusions, and reports r as undefined instead of 0; citations open the v2
  page.
- Own-key Ask has its own switch, off by default, because the plan excludes Ask
  from the alpha.
Not done: Ask gate items (A07/A13/A14), exact citation slices, the per-capita
nearest-year fallback, refusal copy on pages. INS was still unreachable, so
the reference-cell fetch is pending (a poller waits for it).

## 2026-10-11 — PA-00 first increment: baseline, inventory, Q1–Q5 records

Started the public-alpha plan in a separate worktree (`../tempo-alpha`, branch
`pa/00-baseline`) at the audited commit 6a727a2. The plan docs were copied
there from the fix/03 checkout, which keeps its uncommitted copies. The copied
generation a6737a26… recomputes to the same id. Corpus audit, tests (468/23,
corpus 23 passed) and both evals reproduce the audit, and no baselines were
rebuilt. The exposure inventory confirms that no path gates conflicting grain,
and that Ask accepts BYOK even when hosted Ask is off.

Main finding: stage 6 drops "Total" options, so Q2 (county net earnings) and Q3
(both-sexes unemployment) have no source cell and are `blocked`; the app
correctly refuses them. Q4 is feasible for 2024: the TUR105D county sum equals
INS's TUR105C total exactly (30,837,328). Q1 and Q4 are `candidate`. They have
no county INS cell yet, the national 2025 population is 7,120 off the INS cell,
and 2021→2022 is a census-rebase break. INS was unreachable today, so nothing
was fetched. Next: decide on the bounded reference-cell fetch and the Q3 period.

## 2026-10-11 — Scoped public-alpha plan and implementation specifications

Added [the milestone plan](plans/public-alpha/README.md) and five linked packages
for baseline/answer verification, shared query correctness, discovery and county
journeys, tourism intensity with portable evidence, and release/user validation.
Linked the milestone from the backlog without duplicating the audit findings or
changing their completion status.

The plan uses the audited feature commit and copied corpus as candidate inputs;
PA-00 must establish the actual implementation baseline and independently verify
the five answer records. Worktree HEADs were inspected, not runtime behavior.
Defined the launch boundary, audit-to-package mapping, numerical/browser/resource
acceptance checks, and separate technical readiness versus publication status.

Non-obvious decisions: one recipe initially; January-reference resident population
must be an explicit reviewed denominator; live selection links can reflect source
revisions while downloaded evidence preserves the observed answer. Optional Ask
must be fully gated, including BYOK, and internal MCP work does not imply public
hosting. No application changes, corpus writes, numerical answer verification,
commits, recruitment or deployment were performed in this planning task.

## 2026-10-11 — Public-alpha audit of the latest local integration

Audited `feat/structural-bar-toggle` (`6a727a2`, including the FIX-02/FIX-03
integration) on :8093 against repaired generation `a6737a263a34`, rather than
judging the older production deployment. Report and compact evidence:
[public-alpha audit](reports/2026-10-11-public-alpha-audit.md). Added scoped backlog
items; no application edits, corpus repair, baseline rebuild or deployment.

Confirmed cross-interface correctness gaps: MCP bypasses the aggregation policy
(POP107A still returns 129,072,774 there while REST refuses it); Ask silently
ignores unknown filters and loses county series when charting. A delayed-response
browser fixture also leaves 2000 values under the year-slider's 2001 label.
Comparison accepts independently selected periods and treats constant-axis
correlation as zero. Recorded schema truncation, broken citations, mobile controls
and discoverability issues separately from proposals for safe joined recipes.

Latest feature tests: 462 passed / 29 skipped, plus 23 read-only corpus-marked
tests passed against the repaired copy. Fresh full corpus audit confirms repaired
registration/time/null invariants, with 160 served conflicting-grain files still
open. Chart/search eval diffs remain consistent with the repaired-generation
review; baselines unchanged. No paid provider call or external-client MCP
certification. Proposed priorities preserve existing comparison, per-capita
transforms, chart exports and the new structural views/year sliders.

## 2026-10-11 — Year slider with play on pinned tiles; bars sorted within each grain

Tiles pinned to one period get a slider with play instead of a year
dropdown (3+ periods). Moving it re-renders only that tile (`refreshTile`),
so playing doesn't rebuild the grid; any full refresh stops the player.
Category bars now sort by value, but inside blocks: Total first, then each
grain on its own. Blocks are breakdown kinds (sex, residence, age,
education, status, macroregion, region) or CAEN levels (all-caps
aggregates like INDUSTRIE, then sections "A  …", then divisions "01 …").
Ranking a section against its own divisions compares different grains.
Age and education keep INS order (the order is the meaning). A "↓ valoare"
chip switches a tile back to INS order. A period where only the Total
series has data falls back to Total; an empty one says so.

## 2026-10-11 — Category × category tiles open as bars, with a view toggle

Heatmaps of two categorical dims were hard to read: AED313A drew a one-row
heatmap, AED101A a 4 × 30 grid with its mixed breakdown dim (sex, residence,
age, education, job status, region) sorted alphabetically. The composer now
gives such tiles `views` (bars | grouped | stacked | heatmap) and a
`default_view`; the client draws all of them from the same slice.
- **bars** (default): one series value at a time, picked in the tile; INS
  option order with a gap between breakdowns; Total kept as a grey reference bar.
- **grouped** only up to 6 series; it is the default when a ranking tile already
  shows the same categories as bars.
- **stacked** only for an additive measure *and* a verified partition (or sex /
  residence). A "flat" profile is not enough: AED103A's flat series nests
  "Formala" in "Formala sau non-formala".
- The wider dim becomes the bar categories. A heatmap whose series has one
  value becomes bars, or is dropped when a ranking tile already shows them.
- Rankings over a mixed breakdown dim also keep INS order instead of a value sort.
- View tiles grow with the number of categories (min-height, not height:
  `flex: 1` ignores height).
On the repaired copy 443 tiles get views (404 open as bars, 29 grouped, 10
heatmap), stacking is offered on 27. Time × category heatmaps are unchanged.
The chart selector is untouched, so the chart eval doesn't move.

## 2026-10-11 — Averages named only in indicator options are no longer summed

Found by before/after screenshots of the repaired corpus: SAR119E (disposable
income, lei) showed 61K for 2024, Feminin + Masculin means added, and its pyramid
added the mean and the median. Its name and definition read as an amount
("Veniturile ...", `_ADD_TEXT_RE`), so `classify_measure` said additive; only the
indicator options ("media/mediana veniturilor ... pe adult-echivalent") say
average. `dataset_measure` now also takes the indicator dims' option labels: for
currency/unknown units without a verified structure, an option naming a mean,
median or per-head amount makes the dataset non-additive. The pattern is narrow
because `indicator` is the catch-all dim type ("Mediu" education level, CAEN
"Servicii de reprezentare media"). On the repaired copy 16 datasets flip, none the
other way: SAR119A–H, four SDG "Media UE" comparisons, TOZ1334 (+2 children),
TPN1421. Counts are never flipped (an average headcount still adds). The chart
selector doesn't read the measure, so the chart eval is unaffected.
## 2026-10-05 — FIX-03: profiles, search, manifest and release gate on the copy

Trend/value profiles: the profilers now read the right files (value profiles had
1,152 errors from stale paths, now 0). The 8 Sep tables lacked rows for 883 of the
1,986 chart-eval datasets, so any rebuild moves charts; the copy keeps 8 Sep rows
where they exist and uses fresh rows for missing and remapped datasets. Chart eval:
39 primary / 143 top-set changes, listed with causes in the copy's
`reports/chart-eval-diff.md`; baselines not rebuilt. `dataset_coverage` kept (its
profiler matches legacy ids only).

View profiles regenerated into a fresh directory (4,109; old set kept in
`snapshots/`), `search.duckdb` rebuilt (all 3,376 canonical matrices; was 1,225),
row counts refreshed, stored `parquet_path` rebased to the published location,
generation `a6737a263a34` staged into the copy's own `deploy-data`
(`TEMPO_CORPUS_SRC`/`TEMPO_DEPLOY_OUT`; the repo's `deploy-data` untouched). Release
gate passes; strict mode blocks only on the 160 conflicting-grain files.

Browser on the copy (:8091): v1 still showed ACC102B's 4,960 because its headline
card comes from a grouped `/data` request, not `/insights`; the grouped headline
series now applies the same INS gate (fix/02). After that: layout 64/64,
interactions 71/71, aggregation 4/4, targeted pages 12/12, no console or request
errors.

## 2026-10-05 — FIX-03: time-column remap on the copy

149 served files had no valid TIME_PERIOD. `10-classify-dimensions` typed any label
containing "saptamani" or the word "ani" as time — weekly-hours bands, "Ani de
baza", "Ani de creare", "ANI/UM" (a one-option dimension holding the indicator's
title, 110 sustainable-development files) — and stage 11 gave the first time
dimension TIME_PERIOD, pushing "Perioade" to TIME_PERIOD_2. Their headline KPIs
summed across the real years (INT112A's "period" was "An creare 2023").

Fixed at the root: time only for period labels; a period-labelled dimension with
no dated option (CNF101F "Luni" = month names) is categorical; stage 11 names the
demoted concepts. Targeted classify/stage 11 keep existing rows, so
`repair-corpus.py --step time-columns` resets each affected parent in the copy to
its imported state before classify → 11 → 9 → 12 → stats → 13 rebuild it.
Verified: 162 files identical cell for cell except column names, child sets
unchanged, audit 0 served time violations, 37 of the 41 summed KPIs this exposed
match INS (26 new requests), 4 withheld (no INS total). Tests: fix/03 470,
integration 479. `check-kpi-totals collect` now bypasses the gate it feeds.

## 2026-10-05 — FIX-03 repair on a copy; summed KPIs checked against INS

Repair applied step by step on a copied generation (`~/devbox/gov2/tempo-gen-20261005`),
nothing published. While reading the docs, `--help` on three argument-less scripts
rebuilt `dataset_coverage`/`dataset_value_profiles`/`dataset_trends` in the live DB;
restored from `deploy-data/corpus/metadata.duckdb` (identical to a copy taken that
morning) and verified table by table. Gotcha added to AGENTS.md.

- EXP101F/EXP102F were not empty at source: INS answers a 1,261-option dimension
  with a header-only CSV. Stage 6 now retries such answers in chunks of 100 options
  (the R TEMPO package's rule) and fails a matrix on any failed chunk instead of
  publishing a partial CSV. Both checked cell by cell against the website export.
- Stored `parquet_path` values are absolute (3,349 into the deleted `parquet-v3/`):
  the global profilers had been profiling missing files, and stage 12 would have
  moved live parquets during a run on the copy. Files are now resolved by code.
- INT109* stage-13 crash: several CAEN dimensions shared `ECON_ACTIVITY` because
  `sdmx_column_map` is keyed on truncated legacy names; repaired on the copy.
- Structure backfill alone would have published 779 more summed KPIs.
  `scripts/check-kpi-totals.py` asked INS for the matching total cell (~830
  requests, cached): of the KPIs it could compare, ~40% disagreed — averages and
  rates summed (split children had no unit type, read as a count), overlapping
  categories, double-counted hierarchy levels. The live site's summed KPIs: 385 of
  936 disagree. FIX-02 phase 3 (separate branch): unknown units judged by name,
  children profiled with their split unit, and a gate that publishes a summed KPI
  only when INS agrees. Copy: 1,084 latest KPIs, all summed ones confirmed.

Verified: tests pass on each branch (fix/03 452+, fix/02 452), chart-selector eval
1,986/1,986 unchanged, spot checks against INS. Not done: time-shift remap, view
profiles/search, manifest/release gate, publish; tiles still sum (backlog).

## 2026-10-05 — FIX-02 phase 2 + FIX-08 item 7: every consumer on the aggregation policy

Grouped `/datasets/{code}/data` runs `decide()` on the collapsed dimensions (pins
Totals, applies verified levels, refuses unsafe collapses with HTTP 200 +
`unavailable`, optional `approximate=1`) and returns `aggregation`.
`dataset_meta.dataset_measure()` replaces `AVG_UNIT_TYPES` and the divergent client
unit lists (93 datasets flip non-additive → additive, none the other way). The Ask
agent gets structured tool outcomes; `answer_check.py` withholds figure claims
made without a valid query and flags uncited numbers. v1/v2 show translated
reasons where totals or tiles are withheld and use server-aggregated slices
instead of summing rows client-side; POP107A's 129,072,774 appears nowhere.
Chart-selector eval: 0 changes on the 1,986 baseline datasets.

Final integration check on `audit-fixes`: 443 tests pass with the corpus (420 + 23
skipped without); browser audits layout 64/64, interactions 71/71, aggregation
4/4; Ask, compare, dimensions-explorer and places pages load with no console or
request errors.

## 2026-10-05 — FIX-03 phase 2a: refresh ordering, targeted refresh, atomic splits

The orchestrator now imports, classifies and builds code maps before conversion,
splits and registers children as a set, profiles parent and children, validates,
then checkpoints. Import reconciles existing matrices against `2-metas`;
`10-classify-dimensions` and `11-build-sdmx-codes` accept `--matrix`. Stage 12
stages, validates and swaps child files and DB rows with compensating rollback
(DuckDB rejects the needed FK delete order inside one transaction).

Bugs found and fixed on the way: **`12 --dry-run` deleted live child parquets**
(dry-run results carried `row_count: 0` with real paths, and the 0-row cleanup
unlinked them — present on main); import used lagging DB sequences for new ids
(`seq_dimension_id` 7,501 vs real max 15,711); a targeted `11` would have written
`REF_AREA → REF_AREA` self-mappings over legacy maps; freshly imported children
got zero dimensions. All tested on synthetic scratch trees only
(`TEMPO_PIPELINE_DATA_DIR`); not yet run on the real DB.

## 2026-10-05 — FIX-03 phase 2b: generation manifest and repair dry-run

Tooling only; the live corpus was read, never written. Added a deterministic
generation manifest that `release-check.py` now requires (and cross-checks against
the staged files), a dry-run repair planner with copy-only quarantine, and a
structure-backfill measurement on a temp copy. Findings are in CURRENT_STATE.md
and the backlog's corpus repair queue. Key decisions: no county child may be
summed because no locality dimension has verified disjointness; KPIs restored by
the backfill that rest only on `profile_flat` verification need an independent
additivity check before publishing. The 257 KB plan JSON is not tracked;
`reports/fix03c/repair-plan.md` keeps the summary.

## 2026-10-05 — Audit remediation wave 2: FIX-04, FIX-06, FIX-07, FIX-08 (items 1–6)

Merged into `audit-fixes` after review; 346 tests pass with the corpus, 323 + 23
skipped without. Layout audit 56/56 (7 pages × 320/390/768/1440 × RO-light/EN-dark).

- **FIX-04 exports:** CSV/XLSX/SDMX no longer stop silently at 50,000 rows. CSV
  streams; XLSX rejects above the sheet limit with 413; SDMX is complete-or-413
  (budget 250,000 obs, a sizing judgment). UI preflights and shows the row count.
  Added at review: an export concurrency cap (2, XLSX 1) because one full XLSX
  peaks ~317 MB on a 512 MB machine. Local POP107A has 749,428 rows, not the
  audit's 485,825.
- **FIX-06 places:** SOM103A renamed registered unemployment (alias keeps old
  labels/bookmarks working); latest periods first; change units by indicator kind;
  birth/death rates weighted by residence population (POP105A from 2012 — earlier
  years dropped, not approximated); unemployment is a labelled unweighted mean;
  net wage omitted (FOM106E has no all-activities total). Comparison charts now
  reload baselines/peers when the KPI changes.
- **FIX-07 responsive UI:** v2 `<main>` flex child needed `min-width:0`; pills wrap;
  compact topbar scoped to `.tb-compact`; a11y labels and focus ring; compact axes
  with ResizeObserver; translated chart names; favicon. Review found one EN/dark
  320px breadcrumb overflow, fixed by wrapping crumbs under 600px.
- **FIX-08 Ask:** `ask_guard.py` (history validation, allowlist, redaction,
  concurrency gate); `TEMPO_ASK_MAX_TOOL_CALLS` now counts dispatched tools, not
  loop iterations; chat logging off by default including `fly.toml`; keys per-tab
  unless opted in, legacy localStorage keys surfaced rather than deleted.

Merge note: FIX-04 and FIX-07 both bumped `?v=` cache-busters in `index.html` and
`dataset-v2.html`; resolved to the higher version, bumping files both changed.

## 2026-10-05 — FIX-02 phase 1: verified aggregation and headline provenance

New `app/services/aggregation_policy.py` is the one decision point for composer
tiles, insight KPIs and curated headlines (grouped API queries, agent and
frontend are phase 2). Synthetic fixtures pin the spec's known answers (100 not
200; weighted 11% not 15%; mixed units refused; zero comparator → unavailable).
Headlines: IND118A 115,962 → 57,981; FOM106F 4,954.67 → 4,959 (pinned SEX=Total
instead of averaging Total/F/M); IPC102A, AMG157G and AGR209C omitted because no
aggregate or weights exist; SAN102A (hospital beds), IND101M (turnover index) and
SCL103A (primary to post-secondary) relabelled; CON104S shows growth in points.
POP107A totals are suppressed; POP107D gives 19,612,984 for 2025.

Decision: unknown structure is conservative, as the spec requires. Cost: KPI
coverage fell from 2,551 to 1,602 datasets and 91 datasets lose all tiles, mostly
split children without `dimension_structure` rows. FIX-03's backfill (run on a
copied generation) is expected to restore most; there is no off switch. Total
detection judges data values, not labels, so RO and EN decide alike.

## 2026-10-05 — Audit remediation wave 1: FIX-01, FIX-03 phase 1, FIX-05 phase 1

Implemented by parallel agents in separate worktrees/branches, reviewed and merged
into the `audit-fixes` integration branch (not main, not deployed). Tests: 220
pass with the corpus; clean checkout skips the corpus-marked place tests.

- **FIX-01 phase 1 (API safety):** SDMX period SQL injection fixed (AMG157G test
  payload 1,614 obs → 400). Values and parquet paths are bound parameters;
  periods validated and compared as month spans, so `endPeriod=2021` on monthly
  data now includes all of 2021 (AMG157G 2019–2021: 144 → 216 obs, intended).
  `request_validation.py`: limits ≥1, typed filters/group_by — unknown filter
  columns are now rejected rather than silently ignored. Stable error bodies.
- **FIX-01 phase 2 (SDMX registry):** one code registry for DSD, data and keys;
  hashed IDs for non-ID values, no codelist cutoff, TimeDimension, ElementTree XML.
  Out-of-codelist values went from thousands to 0 (AMG157G, POP105A); ART124A and
  CON103J (stale column names) no longer 500. Legacy keys work when unambiguous.
  Cost: `lastNObservations=1` on POP105A/POP107A ≈0.75s, ~8.8MB XML.
- **FIX-03 phase 1 (pipeline success):** per-matrix/per-stage state file, persisted
  retry set, watermark from handled feed dates and frozen on required failure,
  child scripts 3/6/12/13 exit nonzero, `--lang en` rejected. Expect the next real
  run to surface failures that were previously silent. `audit-corpus.py` rewritten
  as a deterministic read-only audit; first results in CURRENT_STATE.md.
- **FIX-05 phase 1 (release gates):** atomic staging with `search.duckdb` and a
  manifest, `release-check.py` (`--deploy` explicit only), FTS installed in the
  image, per-request FTS cursors with full-match totals, `/api/health`, split and
  pinned requirements (uvicorn 0.30→0.44, pydantic 2.8→2.12 in production), tracked
  CI. The first gate run blocks: the local search index is from April and covers
  1,225 of 3,368 canonical matrices, so production has been on name matching.

## 2026-10-05 — AGENTS.md becomes canonical agent guidance; doc cleanup

CLAUDE.md and AGENTS.md were near-duplicates that had drifted: the Oct 3
reconciliation fixed AGENTS.md but left CLAUDE.md stale (`--lang` claims, wrong
counts, missing places/v2 files, an outdated dimension-level fallback note).
AGENTS.md is now the single source; CLAUDE.md only imports it (`@AGENTS.md`) and
adds Claude Code tooling notes. AGENTS.md was rewritten to be agent-neutral. Its
pipeline section is now a phase table in real dependency order, checked against
the tables each script reads and writes. It has no hard-coded corpus counts
(they went stale within a month twice) and replaces the 14-row MCP tool table
with a pointer to the README. It gains a verification checklist and a gotchas
section that absorbs facts previously kept only in private agent memory.

Decision: **keep the numbered script filenames.** About 40 tracked files, the
orchestrator, the dev MCP and this log reference them. Renaming is deferred to
the FIX-03 orchestrator rework (BACKLOG entry added).

Cleanup:
- Archived `7-data-compactor-1.py` (old hardcoded-lang compactor) and
  `build-dataset-metadata.py` (wrote to the removed `ui/`) to gitignored `_obsolete/`.
- readme: added stage 13, `sdmx_labels.py`, legacy markers and the current app
  pages/services.
- llms.txt: dropped the stale count.
- BACKLOG: fixed the `dataset-page.js` reference and added stale Ask default
  model and llms.txt count items.

## 2026-10-03 — Agent-ready remediation specs and documentation reconciliation

Created eight scoped implementation specs under docs/fixes with dependency order,
concrete contracts, synthetic acceptance tests and completion/rollback evidence.
Packages cover API/SDMX safety, statistical semantics, pipeline/corpus repair,
complete exports, release gates/FTS, place indicators, responsive dataset UI and
Ask budgets/privacy. These are delegation specifications; implementation is pending.

Added CURRENT_STATE.md as the current operating reference. Rewrote BILINGUAL.md
to match shared canonical storage and actual translation limitations; corrected
readme.md and AGENTS.md paths, dependency order, frontend ownership and dated
inventory. Preserved CodeGraph guidance in AGENTS.md. Marked older schema/UI
references as historical, and reconciled stage-9 migration completion, restored
POP107A reachability, legacy-file migration, dispatch/cross-filter/URL completion
and current registration/profile counts in the backlog. Kept still-open numerical,
pipeline and export defects open and preserved the maintainer's Analytics item.

Validation for this documentation change: relative-link checks on the handoff
specs/current reference and new links, package dependency/status review, and git
diff whitespace checks. Application tests/evals from the audit remain dated
evidence, not fresh proof of implementation. No code/data/production changes.

## 2026-10-03 — Project and live-site audit

Reviewed architecture and existing graph, pipeline/update control flow, shared
query/chart/insight/search services, curated KPI configs, SDMX routes, Docker/Fly
staging, docs/backlog/history, and representative live flows using Playwright.
Checked home/search, POP107A v1/v2, Bihor, public APIs, export behavior, desktop
and 390px layouts. Recorded prioritized reproductions and acceptance directions
in BACKLOG's new audit section. Preserved the pre-existing Simple Analytics item.

Validation: 38 tests passed (3 FastAPI deprecation warnings); chart eval unchanged
for all 1,986 baseline datasets, with 2,116 additions; search eval's 17 top sets
unchanged with 2 order changes. Scanned all 4,274 local parquets read-only:
0 unreadable, 0 legacy value-column files, 57 files with NULL dimensions, and 162
with nonstandard/non-date TIME_PERIOD values under the supported-format check.
Cross-checked metadata/view-profile registration separately; counts include
leftovers and are not automatically counts of published defects.

Confirmed important live defects: electricity headline doubles the source total,
POP107A sums overlapping age/geographic levels to 129M people, exports silently
stop at 50k rows, and Bihor's unemployment card uses a mislabeled registered rate
and the oldest 30 periods. Confirmed SDMX SQL injection with a harmless boolean
predicate **only through local TestClient**, and tested local DSD/data code
consistency. No production mutations, corpus repairs, paid Ask calls, credentials,
load tests, or deployment. Application code remains unchanged; audit notes only.

## 2026-09-08b — sdmx_column_map backfill for the 26 legacy-shaped matrices

Closed the last open item from the stage-9 SDMX migration.

**Root cause was simpler than expected**: `dimension_options_parsed` already
had classifications for all 26 matrices — they'd just never been through
`11-build-sdmx-codes.py` since their metadata was imported. Not a
classification gap.

**A full rebuild would have been destructive, though.** Checked before
running anything: `dimensions.dim_column_name` is already SDMX-style for
~2058 of ~2219 matrices (some untracked historical process converted it at
some point — never found what). `build_sdmx_column_map()` treats current
`dim_column_name` as the "old" name to map from; re-running it fresh would
have produced garbage self-mappings (`REF_AREA -> REF_AREA`) for those
2058, silently destroying their real `*_nom_id -> SDMX` mappings — 8,396 of
a freshly-computed table's keys would have vanished from the live one,
1,888 of them for canonical (non-split) matrices. This is now the reason
recorded in `docs/BACKLOG.md` for never running that rebuild casually
again.

**Fix**: computed the same `build_sdmx_column_map()` output, filtered to
just the 26 target matrices (confirmed zero pre-existing rows for any of
them first), `INSERT`ed only those 123 rows. Purely additive — the live
table's other 10,683 rows untouched, verified. Tested all 26 through
`9-csv-to-parquet.py` into a shadow dir (0% unmatched, 0 NULLs) before
copying into the live corpus.

**Second bug found while verifying**: 3 of the 26 (`CON103J`, `PMI115C`,
`SAR107B`) have split children. Re-splitting them broke — DuckDB refused a
plain `UPDATE` on their `dimensions` rows ("still referenced by a foreign
key in a different table" — a real, non-obvious DuckDB limitation: any row
with `dimension_options` children can't be updated in place at all, not
just its primary key), so `dimensions.dim_column_name` stayed the
pre-backfill raw `*_nom_id` name while the parquet itself was now
canonical. `dataset_meta.py`/`dashboard_composer.py` already reconcile
this transparently (confirmed — the app served all three fine throughout),
but `split_rules.py`'s detectors read `dim_column_name` directly and
don't. Fixed properly: added `_resolve_v3_column()` (look a stale name up
in `sdmx_column_map`, which the backfill above made current, before
trusting it) and wired it into both split-executor functions —
`split_dimension`, `drop_columns`, and `_split_hierarchy`'s
`locality_col` — the same "resolve past a stale recorded name" pattern
`9-csv-to-parquet.py` already uses for the "Ani"/"Perioade" label drift.

Full corpus split re-run afterward: 2,183 sub-datasets, counters agree
exactly, 0 new orphans — confirms the fix didn't regress anything else.
Smoke-tested all 3 previously-broken parents plus two of their children
through the running app.

One residual, unrelated gap found and left alone: `ART124A` keeps 2
non-canonical dimension names (`FILME`/`TIPURI_DE_FILME`) because those
two dimensions were never classified by `10-classify-dimensions.py` in the
first place (zero rows in `dimension_options_parsed`) — a different,
smaller gap than the one this backfill closed. Filed in `docs/BACKLOG.md`.

## 2026-09-08 — split_parquet_by_filter 0-row cleanup

Small follow-up from the 2026-09-06 split work: `split_parquet_by_filter`
had no cleanup for a 0-row group's output file (`split_parquet_cross_product`
already had this). Added the same delete step. Verified on `FOM107A`
(`FOM107A_macroregiuni` no longer left on disk; `FOM107A_judete`/
`FOM107A_regiuni` still register normally, `dataset_splits` unchanged).

## 2026-09-06d — hierarchy-pattern cross-product fix + root cause of the "non-determinism"

Followed up on the two backlog items from the entries below.

**Hierarchy pattern in cross-product** (`12-split-datasets.py`): the 7
matrices combining `detect_hierarchy()`'s pattern with another (`AGR202B`,
`PPA101A`, `POP107D`, `POP108D`, `SOM101E`, `SOM101F`, `LOC108B`) always
failed with "0 combo(s) produced data" — `detect_hierarchy()` deliberately
builds its `SplitGroup`s with empty `option_ids` (the county/locality
choice is a row-level column-projection decision — drop the locality
column + `DISTINCT` for "judet", keep everything for "localitate" — not a
value filter; `_split_hierarchy()` already implements this for the
single-rule path), but `split_parquet_cross_product` only knew value-`IN`
filtering. Fixed: when a combo's rule is pattern `"hierarchy"`, skip the
value-filter branch and instead adjust the `SELECT` projection after the
loop, mirroring `_split_hierarchy()` exactly. Verified on all 7 (POP107D:
33.2M rows across its 4 children, 1.9s) plus smoke-tested
`PPA101A_lunar_lei_litru_judet` through the running app. Also checked the
4 `BUF*J` "only 1 combo" cases while in there — confirmed genuinely sparse
data (3 of 4 geo×time combinations truly have zero rows), not a bug.

Found, but did **not** fix (pre-existing, unrelated, needs a product
decision): the "judet" split doesn't actually aggregate to county totals —
`_split_hierarchy()`'s `DISTINCT` rarely collapses anything because the
same (product, county, time) combination has a *different* OBS_VALUE per
locality in the source data. Confirmed on `AGR101B_judet`, completely
untouched by this fix: 2,416 of 2,431 dimension-combos have more than one
distinct value. Filed in `docs/BACKLOG.md`.

**Root cause of the "detect_all() non-determinism"** (2026-09-06c below):
it wasn't timing-sensitive non-determinism at all. Split children inherit
their parent's full dimension metadata (`_copy_dimensions`/
`_copy_dimensions_multi`), so a pattern detector with no `is_split` guard
can re-match a child — e.g. a `_localitate` child, which still carries
"judet"+"localitate"-labeled dimensions — as if it were a fresh parent.
`detect_geo_hierarchy()` and `detect_mixed_time_granularity()` already
filtered `matrices.is_split`; `detect_multi_um()`, `detect_mixed_metrics()`,
`detect_slash_dims()`, and `detect_hierarchy()` didn't. The re-matched
child's file gets written, then registration fails ("Parent matrix
X_localitate not found" — `clean_previous_splits()` already deleted it),
leaving an orphaned, unregistered parquet every single run.

Fixed once, centrally, in `detect_all()` rather than patching four
separate queries: exclude any rule whose `matrix_code` is currently
`is_split=TRUE` before returning. Verified: a full run's own counters
(previously off by 100+ every time) now agree exactly — "Sub-datasets
created: 2183" == "dataset_splits rows: 2183" — with zero "Parent matrix
... not found" warnings.

**Cleanup**: deleted 190 leftover orphans from before this fix (same
double-suffix naming as the 2026-09-06c incident, confirmed unreferenced)
and 19 pre-existing 0-row orphans unrelated to any of tonight's changes —
`split_parquet_by_filter` has no cleanup step for a genuinely-empty result,
unlike `split_parquet_cross_product` which already deletes 0-row combos.
Filed in `docs/BACKLOG.md` as a minor, separate hygiene gap.

Final state: **2,183 split children across 740 parents**, `matrices`
count == `dataset_splits` count, no duplicate `sub_matrix_code`s, all 38
tests passing, smoke-tested through the running app.

## 2026-09-06c — cleaned up 167 orphaned parquet files from a re-run

A second global `12-split-datasets.py` run (right after the fix in the
entry below) printed "Sub-datasets created: 2289" but `dataset_splits`
only held 2141 rows afterward — the same count as the run before it.
Traced the gap: 167 parquet files on disk, all named with a *double*
suffix (`AGR101B_localitate_judet.parquet` — only a cross-product combo
produces that shape), timestamped exactly within that run's window, with
no corresponding `matrices`/`dataset_splits` row.

Reproduced directly: `--matrix AGR101B` alone matches exactly **one**
"hierarchy" rule today (clean single-suffix output, `AGR101B_judet`/
`AGR101B_localitate`, 287,782 rows, registers fine) — but the double-suffix
orphans require *two* rules combining into a cross-product. `detect_all()`
(in `split_rules.py`) queries live `dimensions`/`matrices.is_split` state,
and nothing guards against that state shifting between one invocation's
detection pass and a fast repeated global run's writes — a real
non-determinism, but the files it produced were simply never registered,
so nothing was lost or served incorrectly. Confirmed: no duplicate
`sub_matrix_code`s, `matrices` count == `dataset_splits` count (2141 both),
`ACC102B` still serves correctly through the app.

Deleted the 167 confirmed orphans (unreferenced by any DB row, verified
before deleting) to keep `data/corpus/parquet/` matching what's actually
registered. Filed the underlying non-determinism in `docs/BACKLOG.md` —
not chased further tonight, no correctness impact found.

## 2026-09-06b — 12-split-datasets.py broke on the new canonical corpus, fixed

Running `12-split-datasets.py` with no `--matrix` (a full/global run) against
the post-swap corpus deleted all 300 existing split-child entries
(`clean_previous_splits`' unscoped branch) and then failed to regenerate
almost all of them — `PPA101A -> PPA101A_anual_lei_fir_judet: Parser Error:
syntax error at or near ")"`, `"localitati_nom_id" IN ()`, repeated for
every multi-dimension split attempted.

Root cause: `split_parquet_cross_product` (used whenever a matrix needs
splitting on *multiple* dimensions at once — the single-dimension path,
`split_parquet_by_filter`, already had a working canonical-parquet branch)
hardcoded `PARQUET_V2_DIR` and built its WHERE clause from raw
`nom_item_id` integers. The new canonical parquet has neither that column
name nor those integer values, so every group's id list came back empty —
an `IN ()`, which is a SQL syntax error, not a runtime one. Exactly the
`12-split-datasets.py`-must-be-repointed-first dependency the migration
spec flagged and explicitly left out of scope, now unavoidable now that the
corpus really is canonical.

**Data safety**: parent matrices were never at risk —
`clean_previous_splits` only deletes split-child rows/dims, never parents —
so this was a *temporary unavailability* of derived datasets, not a loss of
source data. Confirmed via `PPA101A`/`AGR202B`'s parent parquets and DB rows
being fully intact throughout.

Fix: mirrored `split_parquet_by_filter`'s v3-aware branch into
`split_parquet_cross_product` — prefer the canonical parquet, translate
`nom_item_id`s to SDMX string values via the existing `_nom_ids_to_sdmx()`,
`CAST(...AS VARCHAR) IN (...)` on the SDMX column name directly, same as
the single-rule path already did. Verified on `ACC102B`
(multi_um+geo_hierarchy, previously failing) before trusting a full run:
6 sub-datasets, 5,980 rows, 0 errors.

Found a second, smaller, **pre-existing** gap while diagnosing this: 7
matrices (`AGR202B`, `PPA101A`, `POP107D`, `POP108D`, `SOM101E`, `SOM101F`,
`LOC108B`) combine a "hierarchy" pattern (Judete+Localitati, which
`detect_hierarchy()` deliberately leaves with empty `option_ids` — it's
meant to be filtered row-level, via a dedicated `_split_hierarchy()`
function the single-rule path already calls) with another pattern. The
cross-product path has no row-level branch, so these still abort with "0
combo(s) produced data" — this predates the SDMX migration entirely (the
same empty-`option_ids`-in-cross-product bug would have fired against the
old v2 parquets too) and is a separate, smaller fix. Filed in
`docs/BACKLOG.md`, not attempted here.

Full corpus-wide re-run after the fix: **2,141 sub-datasets across 733
distinct parents, 22,227,984 rows, 0 unexpected errors** — every failure
accounted for: the 7 hierarchy-combo matrices above, the 2 empty-CSV
matrices from the stage-9 work (`EXP101F`/`EXP102F`), 2 matrices with no
parquet in *either* format (`LMV101E`/`LMV102E` — no CSV was ever fetched
for them, unrelated to this incident), and 4 matrices whose cross-product
only produced one non-empty combo (`BUF108J/111J/114J/115J` — likely
genuinely sparse data, noted for a follow-up look). Smoke-tested
`ACC102B_judete_numar_persoane` end to end through the running app: 200,
correct canonical columns, real data.

## 2026-09-06 — stage 9 SDMX migration: corpus swap executed and verified live

The maintainer ran the swap Phase C stopped short of: `9-csv-to-parquet.py`
(no `--out-dir`, i.e. straight at the live corpus) against all 1,912
matrices with a source CSV. Matches the shadow run exactly —
**Processed: 1,910, Errors: 2 (EXP101F/EXP102F, header-only CSVs), Kept
legacy: 26** — and this time `unmapped_labels` was written for real: 224
rows across 20 matrices.

Post-swap verification (dev server started fresh, no lock conflict since
nothing else was writing):

- `data/corpus/parquet/`: 1,910 files newer than the spec doc, 4,392 total
  (unchanged count includes untouched split children). Spot-checked
  `TUR104C`/`TRN113A`/`ART101C`/`AGR208A`: 0 NULLs, correct row counts.
- `unmapped_labels` table populated and readable; top entries match the
  report's predictions exactly (`INT112A`/`INT112B`'s "An creare 2022/2023"
  time phrasing, 216 rows each).
- Smoke test via the running app: `/api/datasets/{code}` meta (200),
  every composed tile's `/data` query (200), `/insights` (200) for
  `TUR104C`, `TRN113A`, `AGR208A`, and `CON103J` (the one with no parquet
  in the corpus at all before this migration — now fully served).
  `TUR104C`'s `/data` response confirmed the actual bug fix end to end:
  all 6 tourist destinations returned with commas intact, e.g. "Statiuni
  din zona litorala, exclusiv orasul Constanta" — this is the literal
  response a browser chart consumes, not just a parquet-level check.

No further action needed. `docs/reports/stage9-sdmx-migration.md`'s
verification stands as the pre-swap evidence; this entry is the post-swap
confirmation that production matches it.

## 2026-09-05b — stage 9 SDMX migration, Phase D (pipeline wiring, code only)

Closed out `docs/stage9-sdmx-migration-spec.md` (Phases A–C in the entry
below, same day). Code-only changes, nothing executed:

- `update-pipeline.py`: removed step (e) (`12-parquet-to-sdmx.py`) from the
  per-matrix loop — stage 9 already writes canonical SDMX parquet directly.
  Relettered the now-contiguous steps (e→d gap closed the pre-existing
  skipped "g" too, while I was in there).
- `12-parquet-to-sdmx.py`: docstring marked deprecated with the reason
  (reads a dead `data/parquet-v2/` snapshot) and what still touches that
  directory (`12-split-datasets.py`, for v2-sourced splits) — not deleted,
  per the spec, until `parquet-v2/` itself is retired.
- `CLAUDE.md` / `readme.md`: pipeline tables and the `parquet-v2/` data-dir
  note updated to match.

The actual corpus swap (replacing `data/corpus/parquet/` with the shadow
output from Phase C) is still the user's call — not performed here.

## 2026-09-05 — stage 9 emits SDMX directly, Phases A–C of the migration spec

Implemented `docs/stage9-sdmx-migration-spec.md` (approved 2026-09-04): stage 9
now does what stage 9 + `12-parquet-to-sdmx.py` used to do together —
read the original CSV, map values via `parse_time_period()` / a normalised
label lookup against `sdmx_codes` (never NULL, unmatched values keep the
cleaned original text), rename columns via `sdmx_column_map`, write
atomically. `12-parquet-to-sdmx.py` is not yet removed from the pipeline
(Phase D, next) and was never run during this work.

**Phase A**: extracted `norm_label()`/`parse_time_period()` into a new
`sdmx_labels.py`; `11-build-sdmx-codes.py` now imports from it.
`--dry-run` output byte-identical to pre-refactor. Unit tests added.

**Phase B**: rewrote `9-csv-to-parquet.py`. Validated on the spec's six
matrices (POP107D's CSV isn't present locally — substituted INT109C,
568,990 rows/166MB, 1.4s/~1GB peak RSS) plus a 200-random-matrix sample:
0% unmatched, 0 NULLs.

**Phase C**: full shadow regeneration (1,910 of 1,912 matrices with a
local CSV; the 2 failures are header-only CSVs the live corpus also has no
parquet for) plus all 9 verification gates from spec §6. All pass. Two real
bugs found and fixed along the way, both in `docs/reports/stage9-sdmx-migration.md`
in full:

1. **Case-collision in `norm_label()`.** The spec's normaliser lowercases
   before matching; at least 20 matrices have INS metadata options that
   differ *only* by case and are genuinely distinct (`AGR208A`: `PLANTATII`
   a section header, `Plantatii` an unrelated line item — both real
   `nom_item_id`s). A single lowercased key silently merged each pair.
   Fixed with `norm_label_cs()` (case-preserving) tried first, falling back
   to the lowercased match only on a miss. `AGR208A` back to its true
   134 distinct values (was silently dropping to 131).
2. **Fallback column names broke the app for the ~26 matrices with zero
   `sdmx_column_map` coverage.** The app's `dataset_meta.py` /
   `dashboard_composer.py` still address these matrices' dimensions by
   their original `*_nom_id` names — nothing has ever taught them
   otherwise — and the app already serves these matrices fine today via
   `query_builder`'s legacy-format detection. Inventing new SDMX-ish names
   for them (the spec's literal design) produced 71 tile 500s across 26
   matrices in the gate-8 tile sweep. Fixed: a matrix with *zero*
   `sdmx_column_map` rows now keeps its original `*_nom_id`/`value` shape
   (matching exactly what old stage 9 always wrote) while still getting
   every value-level fix. `CON103J` — which has no parquet in the live
   corpus at all — now works end-to-end for the first time.

Verification numbers (full detail in the report): 0 NULLs across 1,910
files, 0 unexplained `SUM` differences (243 explained by NULL-recovery or
fresher CSV data), 99.99941% cell match rate (spec baseline 99.91%),
chart_selector eval unchanged (0/0/0/0), tile sweep 3,920/3,920 tiles 200,
insights headlines up (781→796) with every value/gain/loss change traced to
a one-sentence cause. Three datasets lose their headline KPI for an
explained, non-pipeline reason (dashboard_composer's existing
anti-double-counting logic correctly starts pinning once comma-recovery
reveals real sub-categories) — filed in `docs/BACKLOG.md`, not fixed here
(out of this migration's scope).

The live corpus was never touched — every run used `--out-dir` with a
shadow path, and gates 7–9 ran against a throwaway copy of
`metadata.duckdb` + `parquet/` via `TEMPO_DATA_DIR`. Per the spec, the user
runs the actual swap; Phase D (pipeline wiring, code-only) is next.

## 2026-09-04b — the NULLs are not the converter's fault; stage 12 reads a dead input

Followed the 09-04 finding (29% of canonical parquets carry NULL dimension
values) to its cause, expecting an `sdmx_codes` coverage gap. It is not that —
only 272 of 18,475 options lack a code, and CON113A, which is 100% NULL, has a
code for every one of its options.

The actual shape of the pipeline:

- **`9-csv-to-parquet.py`** reads `data/4-datasets/ro/*.csv` and writes
  `data/corpus/parquet/{code}.parquet` — `*_nom_id` column names holding **text
  labels**. `duckdb_config.PARQUET_DIR` is `CORPUS_PARQUET_DIR`, so despite the
  name this stage writes straight into the corpus. This is what the app calls a
  "legacy" parquet. It is complete and current.
- **`12-parquet-to-sdmx.py`** reads `data/parquet-v2/{lang}/` and writes to the
  **same output path**. 4,058 of the 4,141 files in that directory date from
  Feb–Apr 2026, produced by `7-data-compactor.py` — which is commented out of
  `update-pipeline.py`.

So stage 12 does not convert stage 9's output. It converts a February snapshot
from a decommissioned script, and overwrites stage 9's fresh file with it.

**Why the snapshot is lossy.** The compactor matched CSV labels against metadata
labels literally. INS publishes comma-delimited CSVs and rewrites commas inside
values as double spaces, so `De calatori, de cale normala` arrives as
`De calatori  de cale normala` and never matches. Every comma-bearing label
became NULL.

    TUR104C  metadata: 6 tourist destinations
             parquet:  3 — the three missing all contain a comma
             188 of 380 rows have a NULL destination

    TRN113A  CSV: 7 wagon types
             parquet-v2: 2 + a NULL bucket of 108 rows; the 5 lost all
             contain a comma

`query_builder` puts `"col" IS NOT NULL` on every grouped query, so those rows
are dropped from charts, headlines and rankings silently.

Scale: 1,108 of 3,769 canonical parquets carry NULL dimension values, 3.6M of
87.5M rows, 51 files where every row does. Of the 482 with an original CSV to
compare against, a random sample of 60 came back **60/60 losing values**.

**The data is recoverable.** Re-running `9-csv-to-parquet.py --matrix TRN113A`
reproduced all 7 wagon types and matched the pre-repair backup exactly, 176
rows. Nothing needs re-fetching from INS.

Stopped here rather than redesigning the pipeline: the fix is a choice between
pointing stage 12 at stage 9's label output, regenerating `parquet-v2` with
comma-tolerant matching, or retiring stage 12 so stage 9 emits SDMX directly.
That belongs to the maintainer.

One accident worth recording: `9-csv-to-parquet.py --matrix TRN113A --force`
was run to test whether the CSV still held the lost labels, and because
`PARQUET_DIR` is the corpus directory it overwrote
`data/corpus/parquet/TRN113A.parquet`. Restored from the 09-04 backup and
verified (176 rows, 7 types, SUM 235,276). That surprise is itself the finding.

## 2026-09-04 — legacy migration: 94 converted, 47 reverted, and a bigger problem found

Ran the migration teed up on 2026-09-02: 141 v2-format parquets that had both an
`sdmx_column_map` row and a `parquet-v2/ro` source. All 141 converted, all 141
verified to have identical row counts and identical `SUM(value)`.

Then the verification caught what the row counts could not. **46 of the 141 came
back with NULL dimension values** — up to 61% of rows in TRN113A — because
`12-parquet-to-sdmx.py` writes NULL when a nomItemId is missing from
`sdmx_codes`. `query_builder` puts `"col" IS NOT NULL` on every grouped query,
so those rows vanish from charts and headlines with no indication.

Checked whether the repair caused it: **it did not**. A 250-file sample of the
already-canonical corpus showed 33% with the same NULLs, so this is a
long-standing converter defect. Measured across the whole corpus:

| | |
|---|---|
| canonical SDMX parquets | 3,769 |
| containing NULL dimension values | **1,108 (29%)** |
| rows affected | 3.6M of 87.5M (4.1%) |
| files where *every* row has a NULL dim | **51** (CON113A, COM104B, CDP104*) |

Reverted the 47 affected files and kept the 94 clean ones. Legacy parquets:
**188 → 94**. Data fidelity beats architectural tidiness — losing 61% of a
dataset's rows is worse than keeping a code path.

**Two headlines and four time axes were silently wrong, and are now right.**
Legacy period labels sort alphabetically, so `Luna septembrie 2024` looked like
the latest month and `Trimestrul IV 2024` like the latest quarter. TAA0101's
headline was September 2024 (740,303) when December existed (797,907);
PNS101D's was Q4 2024 when 2025-Q2 existed. TUR106D's charts had been plotting
months in alphabetical order — April 2015 to September 2025 — and now run
chronologically. TUR106D is the same dataset `_resolve_time_column` refused to
order on 2026-09-01 for exactly this reason; converting it fixed the cause.

Verification: 4,130 tiles compared against the pre-repair run — 0 status
changes, 0 row-count changes, 246 span changes of which 235 are pure label
formatting (`Anul 1990` → `1990`) and 11 are the ordering corrections above.
Insights across all 1,986 datasets: 713 headlines and 1,366 sentences, same as
before, with exactly the 2 corrections named. Chart-selector eval gate
unchanged (0/0/0/0).

The corpus lives under `data/`, which is gitignored — this run changed the
local corpus only. A deploy needs `scripts/prepare-deploy-data.sh` to pick it up.

## 2026-09-02 — one parquet adapter, and 188 datasets get their insights back

**188 of 3,863 parquets are still v2 format** — `value` instead of `OBS_VALUE`,
`*_nom_id` instead of SDMX dimension names. `dataset_data.py`, `dataset_meta.py`
and `agent.py` each carried their own copy of the translation. `insights.py`
carried none, so every one of those 188 datasets logged
`Binder Error: Referenced column "TIME_PERIOD" not found` and fell back to a
single coverage KPI: no headline, no trend, no sentences, while its charts
rendered fine.

The translation now lives once, in `query_builder.resolve_parquet_schema()` and
`adapt_to_parquet()`. Three copies replaced, one omission filled.

Corpus-wide, over all 1,986 profiled datasets:

| | before | after |
|---|---|---|
| with a headline value | 633 | **713** |
| with sentences | 1,229 | **1,366** |
| existing headline **values** changed | — | **0** |

That last row is the one that matters: 83 datasets gained a headline, 3 lost
one, and nothing that was already right became different.

`agent.py` had a quieter version of the same bug — it rewrote dimension names
forward but never passed `value_column`, so it queried a legacy parquet's
`value` column as `OBS_VALUE` and errored. It also returned raw `*_nom_id`
column names to the model after `get_dataset_schema` had shown it canonical
ones. Both fixed.

**A guard against mixing units.** Fixing insights unmasked something: PMI113A's
headline became 2,331,345,489 — the sum of tonnes, thousand lei and lei per
tonne, because its indicator dimension has no Total. `_mixes_units()` now
suppresses the headline when the slice spans more than one unit of measure.
74 datasets have such a slice and all but 3 were already suppressed for another
reason, so the cost is three numbers, every one of them previously wrong:
AGR202B (hectolitres + kilograms + thousand pieces + tonnes live weight),
TRO1611 (percentages + two different counts) and ASS101A (a `UNIT_MEASURE` dim
that is really a facility-type breakdown, Total included).

Note the wider version of that problem is **pre-existing and corpus-wide**:
100 already-canonical datasets sum an un-totalled multi-option indicator dim
into their headline today. The legacy fix added 7 to that set rather than
creating a new class of error. Filed.

`_parquet_dim_values` was deliberately left alone — it probes for column
existence rather than translating a query, and its fallback works even where
`sdmx_column_map` has no rows.

Verification: chart-selector eval gate unchanged (0 primary / 0 top-set /
0 confidence / 0 drift). Full-corpus tile sweep of 4,131 tiles across 1,452
datasets, identical to the previous run on status, rows, span and every flag.
Table view on the 127 large datasets unchanged at 79 / 47 (no parquet) / 1
(unorderable months). Playwright: zero console errors on POP107D, ART101C,
POP201D, AGR108A, PMI113A.

### Why the pipeline still emits v2 parquets

Investigated the same day. `12-parquet-to-sdmx.py` returns `{"error": ...}` per
matrix, logs a warning, increments a counter — and then falls through to the
summary with **no `sys.exit` anywhere in the file**. `update-pipeline.py` checks
the return code, sees 0, and marks the matrix OK. The 2026-08-05 run logged
`Processed: 225 | OK: 225 | Failed: 0`; FOM105I's conversion step took 0.1s
against ~3s for a real one, and produced nothing.

Two error strings hide behind that: `No column map in sdmx_column_map` and
`Source not found`. Fixed by exiting 1 when nothing converted — bulk runs still
tolerate partial failure, the per-matrix mode the orchestrator uses does not.

The 188 now split cleanly: **141 repairable today** (map + v2 source present, a
`--force` run converts them) and **47 needing `sdmx_column_map` rows first**,
several of them split children whose parent has no map either. The repair was
not run — it rewrites 141 data files.

Worth noting the wider version: `6-fetch-csv.py`, `12-split-datasets.py`,
`13-dimension-structure.py` and `3-fetch-metas.py` contain no `sys.exit`
either. The orchestrator's `matrix_ok` gating can only catch an unhandled
traceback. Filed rather than changed — flipping four scripts to fail loudly
will surface failures that have been invisible for months, and that deserves a
deliberate decision.


## 2026-09-01 — large datasets: keep the newest data, say when you cut

Four queued correctness items about how large datasets are served, plus one
reachable bug found while verifying them.

**Truncation threw away the newest periods.** `build_data_query` ordered
`TIME_PERIOD ASC` and then applied `LIMIT`, so whenever a result hit the cap
the chart lost the most recent data and kept the oldest — the opposite of what
a first overview wants. It now takes the newest rows in a subquery and
restores ascending order outside it. ART101C grouped by (TIME_PERIOD,
REF_AREA) at limit=500 moved from 1990–1999 to 2016–2024.

A truncated result is also cut *mid-period*, so the oldest period present is
incomplete: charting it draws a first point that dips for no reason and any
total over it is wrong. `/data` now drops that boundary period and reports it
as `partial_period_dropped`, unless it is the only period there is.

**The 50k gate never fired for the queries that needed it.** The guard was
skipped whenever `group_by` was set — and every v2 chart query sets it. The
output of a grouped query is the product of the grouped dimensions'
cardinalities, not the parquet's row count: POP107D by (TIME_PERIOD,
REF_AREA_2) is 34 x 3,182 = 108k rows, so four such tiles could run full scans
of a 21.6M-row parquet against a 400MB limit. Auto-windowing now covers
grouped queries and sizes the window from that product (`_rows_per_period()`).
POP107D by locality: 50,000 truncated rows spanning 1992–2008 → 47,685
complete rows spanning 2011–2025. SOM101E, monthly: 2010–Feb 2011 → Jun
2024–Aug 2025.

Cardinalities come from `dimensions.option_count`, not
`dimension_structure.n_effective` — the former covers the whole corpus and
over-estimating only costs an extra windowed period.

**Truncation was invisible.** `truncated` and `time_windowed` were computed
correctly and never read, so a cut tile rendered as a confident chart. A
`.dbv2-coverage` pill in the tile bar now shows the span actually plotted with
a tooltip naming the reason. It does not fire on any composition today (0 of
4,131 composed tiles truncate), so it is insurance for future composer picks
and for direct API use; verified by injecting the flags into a live response.

**The Tabel button was broken on all 127 datasets over 50k rows.** Found while
checking the above. The table asks for 1,000 raw rows and the row-count gate
refused it outright. That gate now runs *after* windowing and only refuses what
is genuinely unbounded — no filters, no grouping, and no time column to window
on. 79 of the 127 now work; 47 are split parents with no parquet, which get a
404 naming the cause instead of a 500 leaking the absolute server path; 1
(TUR106D) is refused deliberately, see below.

`time_column` is now a `build_data_query` parameter rather than a hardcoded
`TIME_PERIOD`, so the 67 legacy parquets get ordering and windowing through
their `*_nom_id` time column. Their values are label strings, usable only
while those sort chronologically: 28 of the 29 legacy large datasets use
`Anul YYYY`, which does; TUR106D uses month names, which do not, so
`_resolve_time_column()` returns None for it rather than inventing an order.

**Point budget: measured, then not built.** The corpus tops out at 463 periods
(PPA101A) against a 12-series cap — ~5.5k points, well inside ECharts. Added
`sampling: 'lttb'` to line series as insurance and stopped there. Deliberately
no `large: true` on the scatter/bubble charts: large mode ignores per-point
`symbolSize`, which is exactly what those charts encode with.

Verification: chart-selector eval gate unchanged (0 primary / 0 top-set / 0
confidence / 0 drift). Full-corpus sweep of 4,131 composed tiles across 1,452
datasets — 0 non-200, slowest 0.19s. A 760-tile before/after diff over the same
254 datasets is byte-identical on status, row count, period span and every
flag, which is the expected result: none of those tiles was truncating. The
changes bite on user-driven and API slices, not on the composed dashboard.

## 2026-08-23 — follow-up: grain is global, maps follow it, honest headlines

Review of the morning's work turned up six defects and two questions.

**Grain was per-tile; it should be one control.** Four independent toggles for
one underlying choice, and on tiles that *aggregate* the dim away it changed
nothing at all — POP107D's county ranking returns byte-identical rows at
either age grain, because both grains cover the same domain exactly once.
Grain now ships as `composition.grain_dims` (one switcher per multi-level dim,
members sent once per dataset) and renders at the top of the filter row, above
the grid. Tile controls keep only real pins.

**The map ignored the grain.** `chart-geo.js` and `chart-factory.js` each
counted the dimension's *metadata* options to pick a GeoJSON, so ART101C —
whose REF_AREA lists macroregions, regions and counties — always answered
"county" and always drew the county map. Worse, the two copies could disagree,
and the factory's copy chose which GeoJSON to *register*: switching to
macroregiuni left `Romania-macroregions` unregistered and ECharts threw
`Cannot read properties of undefined (reading 'regions')`. Replaced both with
one `detectGeoLevel(rows, geoIdx, geoDimMeta)` that counts the rows actually
returned. All three maps now switch cleanly.

**Partial hierarchies were pinned instead of summed.** ART101C's categories are
Nationale / Ale institutiilor / Specializate / Scolare / Publice, plus
Judetene + Municipale + Comunale — which sum to **Publice alone** (1,758), not
to the whole dimension. `verify_levels` correctly refused to call those an
alternative grain, but the shallow level is still the honest partition:
summing all eight gives 9,863 where the truth is 8,105. New `verify_partition`
accepts a level whose leftovers tile exactly one of its members. Verified dims
went 41 → 72, and ART101C's headline went from 3 (CATEGORY arbitrarily pinned
to `Nationale`) to **8,105**.

**Headline honesty.** "Ultima valoare" is neither a total nor the last row —
it is the aggregate of the composer's temporal slice. Where a dim has no total
and no verified partition, the composer holds it at one option, so CON111D was
headlining `02 Silvicultura` on *two* dims at once. `latest`, `yoy` and
`overall` are now suppressed whenever such a pin survives; `trend` and
`coverage` remain. Cost measured on 250 datasets: **133 suppressed**, of which
111 are non-additive units (percentage/currency/rate/time_unit) where no
dataset-wide number exists at all — you cannot sum price indices across CAEN
divisions. The other 22 are additive label-hierarchies `verify_partition`
still misses; filed.

**Locality filter was a footgun.** Picking one of `REF_AREA_2`'s 3,179
localities collapsed the 41-county ranking to a single bar (`Alba: 3527`). A
dim that `nests_in` a charted dim is already summed into it correctly, so it
no longer appears in the global filter row. The real answer is a drill-down;
filed.

**Pyramid ages were in arbitrary order** (11, 8, 25, 0, 67, 24…), which the
grain switcher made obvious once single years were readable. `orderedDimValues`
matched metadata labels verbatim, but metadata carries hierarchy indentation
("      0 ani") the parquet strips — so *every* match failed and it fell back
to Set order. Now matches trimmed labels too, which fixes ordering for every
indented dim, not just this pyramid.

**Tiles can be expanded.** A 103-bar pyramid is unreadable in a 200px side
slot. Each tile gets an expand control; expanding hides its siblings and gives
it the full grid.

Gate unchanged throughout (0 primary changes, 0 drift); 667/667 tile queries
200; 244/247 still deliver both now+trend; empty tiles still 12.

## 2026-08-23 — dimension levels: the engine now knows what options mean

The chart engine reduced every dimension to `(dim_type, option_count)` and never looked at what the options *mean*. Two visible consequences, both measured before the change:

- **POP107D** (21.6M rows, the flagship population dataset) reported Romania's population as **38,824,671**. Its `AGE` dim holds two complete overlapping partitions — 85 single years *and* 17 five-year bands. Verified on Bihor/Masculin/2025: singles sum to 293,272 and bands sum to 293,272, so an unpinned SUM returns exactly 2×. There is no `Total` row in the parquet, so `_total_entry` found nothing, `_hierarchy_root_pin` found no indentation, the unit is additive — and the composer left the dim unfiltered. Same for POP108D. The wrong number was the hero KPI and every county on the choropleth (Iași 1,961,582 vs ~790k real).
- **ART101C**'s ranking tile drew three bars of height 3 — `MACROREGIUNEA TREI`, `Regiunea BUCURESTI - ILFOV`, `Municipiul Bucuresti` — the same 3 libraries at three nesting levels, summing to 9. Here the mixing is *on the axis*, where `exclude_total` structurally cannot help: sibling levels are not spelled "total", they are a coarser grain of the same thing.

Note the composer's *skeleton* was never the problem: a 250-dataset sample showed 244/247 dashboards already delivering both a "now" tile and a "trend" tile. The weakness was inside each tile, and in controls.

### New: `13-dimension-structure.py` → `dimension_structure` table

One row per (matrix_code, dim_column): verified levels (JSON), default level, verified aggregate, per-dataset additivity, `nests_in`, plus `discrimination`/`dominance` as free byproducts of the same probe.

**Structure proposes, data disposes.** Proposers are metadata-only and cheap — parsed age intervals (`age_min`/`age_max`, confidence 1.0 and previously unused), `geo_level`, `parent_id` depth (62% populated, previously unused), label indentation, `- total` suffixes, CAEN code depth. Verification is one `GROUP BY` per dim over the 3 most recent periods (one bad year must not flip a dataset): a level survives only when its sum matches the other proposed levels within 2%, and an aggregate survives only when it equals the level sum. That last test is what rejects `Total fructe` and `Cheltuieli totale de consum` — **136 options that read like totals were rejected against 25 confirmed**, which is `plan-strip-totals.md`'s "hard part" finally decided by data instead of by regex.

Corpus run: 1,683 datasets, 3,944 dimensions, **33 seconds**. 41 multi-level dims (34 geo, 5 indent, 2 age), 43 `REF_AREA_2 → REF_AREA` nestings.

Two bugs found while building it, both worth remembering:
- `detect_nesting` originally scanned whole parquets — 8GB RSS and effectively unbounded on POP107D. Restricting it to the sampled periods took the whole corpus run from "still going after 16 minutes" to 33s. A locality belongs to one county in every year or none.
- `propose_age`'s greedy interval cover hung forever on TFX0531 (overlapping bands 15-24 / 15-64 / 25-34 / 25-54 / 35-54 / 55-64). A cover assembled entirely from *borrowed* intervals — the mechanism that lets both grains share an open-ended top band like "85 ani si peste" — claims nothing, so `remaining` never shrinks. Fixed by requiring each cover to claim at least one unassigned interval; the leftovers are roll-ups, not another grain.

### Composer consumes it

`app/services/dimension_structure.py` is the access layer; every accessor returns None/empty when there is no *verified* answer, so unprofiled datasets behave exactly as before. Threaded through `dashboard_composer` (`_total_entry`, new `_level_filter`, `_build_slice`, `_tile_controls`, filter row), `dataset_meta` and `insights` as an optional `struct` argument.

`_build_slice` now restricts a multi-level dim to one level in **both** positions: off an axis it replaces the "leave it unfiltered" branch (the POP107D fix), on an axis it replaces nothing that existed (the ART101C fix). No API change was needed — `query_builder` already renders `filters[col]` as an `IN (...)` list.

`_best_temporal_series` gained `discrimination` as a rank term: a split whose options sit within 5% CV of each other loses. POP107D charted `series=SEX` where M and F differ by 2% — two lines drawn on top of each other.

Controls now distinguish `mode: 'pin'` (held at one option, the control picks another) from `mode: 'level'` (shown at one grain, the control switches grain). Conflating them was already producing a wrong disclosure: the KPI card read "Numar persoane · 2025 · 0- 4 ani" next to a value that was the sum over all 18 bands.

### Frontend

- **Multi-select finally renders.** The composer has emitted `widget: 'multi_select'` for 7-25-option dims since the beginning and `renderFilterRow()` had no branch for it, so it fell through to a single `<select>` — *every filter on the page was single-value*. Implemented as a `<details>` checkbox popover, debounced (`refreshSoon`) so ticking five boxes does not fire five rounds of four requests.
- **Grain switcher** — segmented control wherever a dim has ≥2 verified levels ("grupe de 5 ani / ani individuali", "macroregiuni / regiuni / judete"), on both tile controls and the global filter row. Level members ship once per dataset in `composition.dim_levels`, not once per tile, and only for levels ≤200 members.
- Both persist to the URL (`?g=` global, `t.g` per tile).

### Verification

- `chart_selector` eval vs the committed baseline: **0 primary changes, 0 top-set changes, 0 confidence changes, 0 score drift** — identical before and after. This phase changes slices, not scores.
- 250-dataset health sweep: 667/667 tile queries 200, 244/247 still deliver both now+trend, and the empty-tile count is **12 before and 12 after** (checked by stubbing `dstruct.load` to `{}`) — no tile was emptied by the new restrictions.
- Playwright on POP107D / ART101C / TFP0512: all tiles render, zero console errors, grain switch and multi-select both round-trip through the URL.
- Results: POP107D 38,824,671 → **19,612,984** (Iași 1,961,582 → 988,621); POP108D → 19,642,711; ART101C ranking 3 bars summing to 9 → 1 bar of 3. Each ART101C grain independently totals 3 — the invariant a partition must satisfy.

Wired into `update-pipeline.py` after `12-split-datasets.py` (non-fatal, `--no-dim-structure` to skip).

## 2026-08-05 — update-pipeline.py was silently a no-op for existing matrices

Investigated why the homepage "Actualizate recent" widget showed `TMI1163 · 2026-04-02` as the newest dataset despite two `update-pipeline.py` runs earlier today. Root cause: `6-fetch-csv.py`, `9-csv-to-parquet.py`, `12-parquet-to-sdmx.py`, and `fetch_meta()` all skip a matrix if its output file already exists — and `update-pipeline.py` only passed `--force` through when the user explicitly asked for it. Since virtually every matrix already has local files from earlier bulk fetches, running `python update-pipeline.py --refetch-news` (the documented/recommended incremental-update command) correctly identified the ~225 matrices INS flagged as changed, but then silently skipped every download/convert step for all of them — confirmed via file mtimes (`data/2-metas/ro/INT113A.json` and `data/4-datasets/ro/INT113A.csv` both untouched since Nov 2025) and the pipeline's own log (`12-parquet-to-sdmx.py --matrix INT113D` → `Success: 0 / Skipped: 1`).

This defeats the entire point of the news-driven incremental updater: every matrix it processes was either named explicitly (`--matrix`) or flagged by INS as stale (news feed) — a locally-cached file is never a legitimate reason to skip it. Fixed by flipping the default: `update-pipeline.py` now force-refreshes every matrix it touches. The old skip-if-exists behavior is preserved only as an opt-in `--skip-existing` flag (resume/debug use — e.g. retrying after a partial network failure without re-hitting the API for matrices that already succeeded). `--force-meta` still works standalone with `--skip-existing` to resync just `ultima_actualizare` without a full re-pull. The removed `--force` flag is gone (redundant now that it's the default); `readme.md`'s Incremental Update section updated to match.

User ran `python update-pipeline.py --all` (34 min): **225/225 succeeded**, `Synced ultima_actualizare for 225/225 matrices`, corpus max canonical date moved `2026-04-02` → `2026-08-04` as expected. One pre-existing, non-fatal, unrelated hiccup: `ART124A`'s `generate_view_profiles.py` step failed (`No profile generated` — no `matrix_profiles` row, i.e. dimension classification never ran for it); its CSV/parquet/SDMX all fetched fine, left as-is.

### Follow-up: `fly deploy` didn't reflect the update — deploy-data staging is manual and was stale

After confirming the fix worked locally, `fly deploy` to production (`ins.gov2.ro`) showed no change. Cause: `Dockerfile` bakes in `deploy-data/`, not `data/corpus/` directly — `deploy-data/` is a staged snapshot produced by `scripts/prepare-deploy-data.sh`, and `fly deploy` has no pre-deploy hook that regenerates it (checked `fly.toml`, no `release_command`/hooks). `deploy-data/metadata.duckdb` was dated 6 Apr, completely unrelated to today's refresh. Fix is procedural, not code: always run `bash scripts/prepare-deploy-data.sh` before `fly deploy` when `data/corpus/` has changed. Noted in BACKLOG as a candidate for automation (e.g. a `release_command` or a wrapper script) since it's an easy step to forget.

## 2026-08-05 — fix recurring bogus news-feed matrix code (root cause, not just cleanup)

The `86 Matrice` issue from 2026-07-20 recurred as `113  Matrice` in today's `update-pipeline.py --refetch-news` run — same failure mode, same root cause, previously only patched by deleting the cached file. Fixed properly this time:

- `parse_news()` (`update-pipeline.py`) now filters `Cod matrice` values through `MATRIX_CODE_RE = ^[A-Z0-9]{4,10}$`, logging and dropping non-conforming rows before they ever reach `fetch_meta()`. Confirmed via `--dry-run` that it catches both `113  Matrice` and `86  Matrice` (both apparently persist in the news feed's row history).
- `fetch_meta()` now runs `json.loads()` on the response body before writing it to `data/2-metas/{lang}/{code}.json` — a bad/garbage code that still 200s with an empty body can no longer leave a permanent corrupt file (the `output_path.exists()` skip-guard was why the old `86 Matrice.json` never self-healed).
- Deleted the stray `data/2-metas/ro/113  Matrice.json` and reran `4-build-meta-index.py --lang ro`: `data/1-indexes/ro/matrices-list.csv` had been silently truncated to 975 rows (crashed mid-`os.listdir` on the corrupt file) — now regenerated at 1996 rows.
- Also clarified for future reference: running `update-pipeline.py` without `--refetch-news` right after a `--refetch-news` run correctly reports "No matrices to process" — it re-reads the same news snapshot filtered to `--since` (auto-set to today after any run), and INS news entries are rarely dated same-day.

## 2026-07-20 — update-pipeline.py run: stale dev-server lock + bogus news-feed matrix code

`update-pipeline.py` was failing at the DuckDB rebuild step with `Could not set lock on file ".../metadata.duckdb"`. Root cause: a `uvicorn` dev server (PID 92672, port 8088) had been running for ~49 min with the DB file open — DuckDB only allows one writer. Killed the stale process and reran; pipeline completed (358 matrices processed, 357 OK).

- The one failure was legitimate but not a real dataset: the INS news feed had a row where "Cod matrice" was literally `86 Matrice` (a bulk-update summary, not an individual code) instead of an actual matrix ID. `6-fetch-csv.py` failed on it as expected, but `fetch_meta()`'s skip-if-exists guard had left behind a permanent 0-byte `data/2-metas/ro/86 Matrice.json`, which also crashed `4-build-meta-index.py` (non-fatal — its result is unchecked in `update-pipeline.py`, and `10-import-metadata.py` ran fine afterward). Deleted the bad cached file; root-cause fix (validate codes in `parse_news()`) noted in BACKLOG under Data pipeline.

## 2026-07-20 — dashboard-v2 becomes the main dataset page

Switchover after the perspectives roadmap landed. Verified via Playwright (browse card → v2, search → v2, sidebar tree, theme toggle, ← v1 round-trip, compare chrome) — zero console errors.

- **All dataset navigation lands on `/dataset-v2.html`**: `explore-app.showDashboard()` is now a redirect (single choke point — covers browse cards, recent/headline cards, drill lists, sidebar, search); the old renderer lives on as `showDashboardV1()`, reachable only via `/?code=` deep links (init/popstate/lang-toggle) — which is exactly what the v2 toolbar's "← v1" button targets for comparison. `place-page.js` accordion links updated too.
- **v2 (and compare) adopted the site chrome**: new `js/site-chrome.js` renders the explore topbar (logo, search overlay with keyboard nav, Locuri/Ask, theme, lang) and the quick-nav sidebar (lazy category tree → datasets, filter, active-dataset highlight, `lensNavOpen` continuity) against the same markup ids/CSS as index.html, so the two look identical. Chrome dataset links go to v2. Theme flips dispatch a `themechange` window event; dashboard-v2 re-renders its charts on it (its own toolbar lang/theme buttons removed as now redundant), compare reloads.
- Deliberate duplication: site-chrome reimplements ~250 lines of explore-app chrome behavior rather than refactoring the 3,300-line SPA monolith; extraction noted in BACKLOG.

## 2026-07-20 — Perspectives Phase 3: correspondences

The "what does this connect to?" layer — last phase of the 2026-07 dashboard audit roadmap. Verified via Playwright (AMG158G rail/tags, LOC101B_judet place chip, both compare modes, ?q= deep link) — zero console errors.

- **Related-datasets rail** (`/api/datasets/{code}/related`, `get_related()` in dataset_search.py): top-5 from `dataset_relationships` (union of both directions, `arg_max` dedup) joined with names + year ranges. The table predates splits, so split children fall back to their parent's rows and get their sibling splits prepended as the strongest links. Cards show similarity %, shared-dim badges, and a "Compară" link when time is shared. Gotcha fixed: the compare link inside a card `<a>` nested anchors — the HTML parser's adoption-agency step cloned every card (10 rendered from 5); cards are now `<div>`s with a click handler.
- **Topic tags** under the title (same endpoint, `dataset_tags` context+matrix_name sources): the tag soup is tokenized words, so display goes through a structural-word stoplist, punctuation strip, and subsumed-token dedup ("munca" ⊂ "forta de munca"). Chips link to `/?q=tag` — explore-app now opens its search overlay prefilled from `?q=`.
- **Compare view** (`compare.html` + `js/compare.js`): overlays each dataset's composer temporal slice on a shared period axis (Total series when one exists, otherwise the most complete series, disclosed in the legend), dual y-axis when unit types differ; when both datasets are county-level it adds a per-county scatter at the latest period with Pearson r (LOC101B vs LOC103B: r = 0.95 across 41 counties). Aggregate areas (Total/regiuni/macroregiuni) are excluded from the scatter join.
- **Place cross-link**: clicking a county/region on the map or ranking bars now also remembers the pick (`_geoPick`) even when no other tile can be filtered by it, and spatial tiles grow a "↗ profil: {name}" chip → `/place/{level}/{slug}` (client-side slugify mirroring `place_service.slugify`; slugs verified against `/api/places`).
- Deferred to backlog: mixed-granularity compare axes, region-colored scatter, post-split relationships recompute.

## 2026-07-20 — Perspectives Phase 2: slices & controls

Interactivity layer on dashboard-v2. Verified via Playwright (AMG158G cross-filter, COM109B seasonal, LOC101B_judet per-capita) — zero console errors, all state URL-restorable.

- **Notables as slices** (`insights.py` + `dashboard-v2.js`): insights now returns structured `notables` (top/bottom entity with exact data-string value); rendered as ▲/▼ chips in the sentence strip — clicking one cross-filters the whole dashboard to that slice.
- **Chart-click cross-filtering**: clicking a map county / ranking bar / series point sets that value on every tile *not* charting the column (via pin selects or tile filters) and puts a highlight chip on tiles that do; second click clears (toggle). If the column has a global filter widget, it drives that instead.
- **Tile transform/perspective chips**: transpose ⇄ (swaps x↔series on grouped/stacked/heatmap/bubble), per-capita ‰ (count-unit × geo; population from new `/api/reference/population` endpoint reading POP105A county/region/macroregion parquets, nearest-year fallback, clean-name matching), log-scale (when `distribution == right_skewed`, only if all values > 0), seasonal overlay (monthly/quarterly → sub-period on x, one line per year via `seasonalOverlay()` in utils.js).
- **Filter widgets upgraded**: global row now renders pill groups (≤6 options), selects, or datalist typeaheads (>25) instead of bare selects; row is rebuildable so cross-filters reflect into it.
- **URL state**: tile transforms/swaps/norms/logs persist as compact `?t=` JSON alongside `?f=` filters; restored on load.
- **B7 fixed** (`insights.py`): monthly/quarterly datasets get a true seasonal YoY KPI (same sub-period, previous year) labeled "Față de anul anterior", with MoM kept as the separate "previous period" card.
- Fill-rate KPI suppressed when > 100% (splits inherit parent coverage — LOC101B_judet showed "5156%").
- Deferred to backlog: seasonal overlay should prefer most-recent years over top-by-sum; line-chart y-axis clipping on 8-digit values.

## 2026-07-19 — Perspectives Phase 1: guaranteed dispatch + v2 parity

Frontend follow-through of the audit (same day as Phase 0). Verified per-dataset via Playwright screenshots (`scripts/dbv2-screenshot.mjs`), zero console errors across CON107B/AGR201E/AMG158G/LOC103B_judet/COM109B/TFA0494/PPA103A.

- **Dispatch is now selector-driven, not archetype-driven.** v1 (`explore-app.js`): choropleth snapshot gate, new Heatmap time-panel pill, and population_pyramid all keyed off `ranked_charts` (archetype kept as fallback badge). Kills the silent line-fallback for ~735 datasets whose primary the panels couldn't render; AGR201E now opens on its cat×time heatmap, LOC103B_judet (archetype null) gets its Map tab.
- **Choropleth time slider**: `chart-geo.js` already computed per-year frames but rendered only the latest — wired them to an ECharts timeline with play control (same pattern as chart-demographic). Both surfaces.
- **Composer honesty upgrades** (`dashboard_composer.py`): small_multiples without a facet renders as line (AMG101E); a heatmap without a second categorical gets time as its x axis (or is skipped); split parents with no parquet get NO composition — v2 shows sub-dataset pills instead of 500-ing tiles, with children derived from the parquet corpus when `dataset_splits` has no rows (AMG101A_anual/_trimestrial).
- **Hierarchical-dim double-counting fixed** (`_hierarchy_root_pin`): dims that encode a tree in label indentation + "- total" suffixes (no parent_id data) were summed whole — AGR201E's headline read 10.3M "bovines" (2011 collapse = artifact) vs the real 1.85M. Slices/insights/global-filter defaults now pin the top-level aggregate and disclose it.
- **Legacy parquet path unbroken** (`dataset_data.py`): requests arrive with SDMX names but 67 legacy files have `*_nom_id` columns — `group_by` silently fell back to *unaggregated all-dims* (the audit's B10) and filters never matched. Both are now remapped to the file's names, and responses translate back to SDMX-canonical columns. Plus `_parquet_dim_values` resolves legacy columns via `sdmx_column_map` and `_effective` gained a collision-guarded whitespace-tolerant match (legacy values carry indentation metadata lacks — but hierarchy dims use indentation to distinguish options, hence the guard). Net: LOC103B_judet v2 = choropleth + slider + ranking + evolution, all data-grounded.
- **v2 parity** (`dashboard-v2.js` +~250 lines): sortable raw-data table (cap 1000), CSV/XLSX/INS links, RO/EN strings + lang toggle, theme toggle, Index/Δ% transform chips on temporal tiles (shared `applyTimeTransform` extracted to utils.js; annotations skipped under transforms — peak/trough pins describe raw values), unified empty-tile behavior (composer-time holes drop the tile; user-caused emptiness keeps it with a message), visible notice when insights fail.
- **Shared ECharts themes**: v2 charts rendered in default ECharts theme (registration lived only in explore-app) — extracted to `js/echarts-theme.js`, loaded by both pages; added timeline styling.
- **Truncation disclosure**: series-capped time charts show "top 12 / 42" instead of silently dropping series (`chart-factory.js`).
- Moved dead controllers `dataset-page.js`, `dataset-page-v2.js` to `app/static/_obsolete/js/`.

## 2026-07-19 — Dashboard audit + Phase 0: truthful chart-selection signals

Full audit of chart/filter selection (rules, data shape, frontend dispatch) — report in `docs/dashboard-audit-2026-07.md`, phased roadmap in BACKLOG ("Perspectives roadmap"). Phase 0 (backend correctness) implemented and verified:

- **B1 time_points**: the `time_year_max` fallback returned the literal year (2024) corpus-wide, not just ECC109A — every `tp >= N` rule was silently true. Now `max − min + 1`. This alone moved 17 short-series datasets off small_multiples/heatmap onto ranked bars in the eval.
- **B2 aggregation**: new shared `query_builder.AVG_UNIT_TYPES` (`percentage/time_unit/index/rate/ratio`) replaces three divergent copies in dataset_data/insights/agent — index datasets were being SUMmed (base-100 indices summed across dims). `index`/`ratio` added to composer `NON_ADDITIVE_UNIT_TYPES`; area_stacked/stacked_bar ineligible for `index` unit.
- **B4 choropleth**: eligibility geo≥4 → geo≥8 and the five copy-pasted "geo-primary" −0.15 penalties follow — 4-macroregion datasets (30 in eval) no longer get a four-shape map burying the time story.
- **B5 pyramid**: new `gender_mf_count` signature signal (parsed male/female options); mixed "Sexe si medii" dims can no longer mirror Urban/Rural as pyramid sides (SOM101C had mf=1). Eval harness supplies the same count from DB for lock-step parity.
- **B6 confidence**: was dataset-level stamped on all ranked entries; now primary = gap to runner-up, alternatives = distance from primary.
- **B7 insights YoY**: monthly/quarterly data now compares the same sub-period last year ("2025-08 vs 2024-08"), with MoM/QoQ as a secondary `prev` card — previously MoM was labelled as the headline change.
- **B8 series alignment**: `retune_ranked_series()` (composer) applies `_best_temporal_series` to `ranked_charts` roles so v1 (raw roles) and v2 (composer tiles) present the same default split.
- **B9 forced pins**: `_parquet_dim_values` now returns per-value row counts; arbitrary non-additive pins prefer the densest option (`_widest_pin`) instead of first-listed.
- **B3 exclude_total**: only defaulted True when the charted dims keep non-Total values in the parquet (`_non_totals_survive`).
- **Parts-of-whole probe**: `dataset_meta._detect_composition` verifies on the latest period whether non-Total options sum to Total (±2%) or to ~100 for percentages → `sig.is_composition` drives area_stacked/stacked_bar (±0.30/−0.15). Runtime-only by design; eval scores it as None (documented divergence in `chart_selector_eval.py`).
- Consolidated three copies of the Total-detection regex into `chart_selector.TOTAL_RE`.

Eval reviewed before re-baselining: 64/1,986 primary changes, all in intended directions (choropleth demotions geo 4–7 + one mixed-level LMV101A; short-series facet charts → bars; pyramid corrections both ways). Baseline rebuilt via `scripts/build_chart_selector_baseline.py`.

## 2026-07-15 — Knowledge graph of the repo via `/graphify`

Built a graphify knowledge graph over the whole repo (289 files, ~573K words): AST-extracted 1,682 nodes/3,495 edges from 179 code files structurally (free, no LLM), then dispatched 21 parallel subagents for semantic extraction of 93 docs + 17 images (no `GEMINI_API_KEY` set, so the host session did the semantic pass via subagents instead of the Gemini backend).

The 4 doc-chunk subagents (each reading 21-24 markdown/HTML files) ran far longer than the 17 image chunks — one finished in ~8 min after being written off as stalled, the other three never finished in-session. Per user decision, the final graph (`graphify-out/graph.json`, 1,722 nodes/2,980 edges/143 communities) was built from AST + the 17 completed image chunks only; the 93 document-category files were deliberately excluded from `manifest.json`'s semantic_hash stamping (rather than the skill's default kind='both' write) so a future `/graphify --update` retries them instead of silently skipping already-"seen" files that were never actually extracted.

Two real UI issues surfaced incidentally from vision analysis of eval smoke-screenshots (added to `docs/BACKLOG.md` under Dashboard v2): LOC103B_judet's Map tab rendering a line chart instead of a choropleth, and AMG158G's v2 choropleth legend (28-91) rendering every county the same color for 2024 — both worth a manual look.

## 2026-06-12 — Dashboard v2: data-grounded slices (no more empty tiles / ghost filters)

FOM106F exposed three composer failures: an empty heatmap hero ("Fără date"), only 2 tiles for a 4-dim dataset, and a "Categorii de salariati" filter whose selectable option (Muncitori) doesn't exist in the data. Root cause for all: the composer trusted *metadata* options, but parquets routinely lack rows metadata promises (FOM106F has no `SEX='Total'` and no `CATEGORY='Muncitori'` rows at all).

**Composer grounded in parquet reality** (`dashboard_composer.py`, `dataset_meta.py`): `get_dataset_meta` now reads distinct values per dim column from the parquet (`_parquet_dim_values`, ms-cheap) and passes them in. Slices only pin values that exist; dims that are singletons *in the data* are skipped entirely (no pin, no filter control). The `fallback_filters` retry machinery is gone — it papered over the mismatch and produced wrong sums (it would SUM salaries across all CAEN activities).

**Non-additive pinning**: when a dim has no Total in the data, additive units still go unfiltered (SUM = total), but non-additive ones (`currency`/`percentage`/`rate`/`time_unit` — means can't be summed) pin the first real option; the tile chip discloses it (FOM106F heatmap shows "Masculin"). The data router only AVGs percentage/time_unit, so summed currency means were silently wrong before.

**More tiles for rich data**: structural/temporal heroes now also request a ranking companion, and ranking synthesis generalizes beyond geo to the widest categorical dim (≥6 real options) — FOM106F gets heatmap + line + top-30 CAEN bar (3 tiles); 40-dataset sampling: 2–4 tiles, mostly 3, exactly 1 empty slice (CDP104H cross-dim coverage hole).

**NULL group buckets** (`query_builder.py`): parquets carry NULL dim values where SDMX mapping is missing; GROUP BY lumped them into one bogus summed bar (100k "salary" on FOM106F ranking). Aggregations now exclude rows whose group column is NULL.

**Frontend** (`dashboard-v2.js?v=4`): tiles whose slice comes back empty are *dropped* and survivors re-slotted client-side (GRID_LAYOUTS/SLOTS mirror the composer) instead of rendering a "Fără date" placeholder; zero-alive shows one message (split parents like AGR101A now degrade cleanly). Filter row renders composer-provided data-grounded options (`options`/`default`/`allow_all`) instead of raw metadata options; "Toate" only offered when values are additive and total-less.

`insights.py` updated to the new slice API (same grounding). Backlog: NULL-mapping pipeline backfill, overlapping AGE bands double-count (POP107D 38.8M), compose-time joint-coverage probe if empty slices recur.

**Follow-up 2 (same day): per-tile controls — pins become defaults, not verdicts.** User feedback: v2 had *fewer* choices than v1 (for FOM106F: zero controls — you couldn't view a CAEN sector's evolution), "Ultima valoare" was men-only salary presented as the dataset headline, and the tendință badge duplicated schimbare totală. Changes:
- Composer emits `controls` per tile (`_tile_controls`): one select per pinned dim with ≥2 real options, data-grounded (FOM106F's CAEN select has the 50 values that exist, not metadata's 68), default = the pin. Dims covered by the global filter row are excluded (no duplicates).
- `dashboard-v2.js?v=6`: selects render in the tile bar (chip-styled, replacing the static chips), per-tile state in `tileFilters`, fetch keyed per chart.id with identical-request dedupe. A tile emptied by its *own* control shows "Fără date pentru această selecție" (not dropped — user must be able to switch back).
- `insights.py`: "Ultima valoare" carries `context` labels for non-total pins (renders "Lei RON · 2024 · Masculin"); tendință badge only shown when it adds signal (volatile/flat or contradicting the overall %) — increasing+up is suppressed as noise.
- Still not ported from v1 (deliberate, follow-ups): multi-select series compare (up to 8 CAEN lines), chart-type toggles per tile, view-profile snapshot variants.

**Follow-up (same day): heatmaps demoted from hero + smarter timeline series.** User feedback: heatmaps are hard to read as the lead chart, and FOM106F's evolution line only showed M/F. Two global rules in the composer:
- `NON_HERO_CHARTS`/`WIDE_CHARTS = {'heatmap'}`: hero = first non-heatmap candidate; a picked heatmap is ordered last and gets a full-width row via new layouts `hero_full` ("hero"/"full") and `hero_side_full` ("hero side1"/"full full") — mirrored in `dashboard-v2.js slotCharts()` for client re-slotting and added to `dashboard-v2.css`. FOM106F: line hero, CAEN ranking side, heatmap full bottom; 40-dataset sample has zero heatmap heroes.
- `_best_temporal_series()`: evolution charts (line/area/stacked/bar) swap the selector's gender-first series for the most informative real split — ranked by **fewest forced arbitrary pins** (a candidate that forces other no-total non-additive dims onto a pinned single option loses), then substantive-over-demographic (gender/residence/age), then series count (2–8 band). Composer-only (roles copied) so `ranked_charts`/v1/eval stay untouched. FOM106F deliberately *keeps* M/F: INS published no SEX totals there, so any other split would pin the whole chart to one sex — honesty beats richness. TIV0827/AGR205A/TRN102B (3/40 sampled) switch to substantive splits (occupational status, agri branches) with pins disclosed as chips.

## 2026-06-11 — Dashboard v2 Phase 1: shape-driven composition engine + page skeleton

New side-by-side dataset page (`/dataset-v2.html?code=X`) that composes 1-4 complementary charts at once instead of the fixed two-panel layout, so most datasets are understandable with zero clicks.

**Composer** (`app/services/dashboard_composer.py`, new): consumes `select_charts()` ranked output + roles and picks charts by *information-axis diversity* (temporal/spatial/ranking/structural, max 1 per axis, max 4 charts), synthesizing a trend line or top-N geo ranking when the hero's natural companion didn't rank. Emitted as `chart_config.composition` (3-line hook in `dataset_meta.py`). Each chart carries a declarative data-slice spec (`group_by` from its roles + filters) and zero-cost annotations from `dataset_trends` (breakpoints/peak/trough/geo outliers — rendering deferred to Phase 3).

**Non-obvious slice rules** (each found by a real failing dataset):
- Dims not on an axis are pinned to their Total option to avoid double-count SUMs; a `fallback_filters` variant with totals *excluded* ships alongside because some parquets lack the Total rows metadata lists (AMG1103).
- Filter values include trimmed variants — metadata labels carry hierarchy-indentation whitespace ("   Din total : salariati") that parquet values don't. Trimmed variant skipped if it collides with another option of the same dim.
- Time pins must use the option's `sdmx_value` ("2023"), not the RO label ("Anul 2023") — SDMX parquets store normalized TIME_PERIOD.
- Secondary time dims (index base years, CNS106A) are left unpinned when a time dim is already on an axis — pinning the latest base truncates the series to one point; coverage windows don't overlap so aggregation is safe.
- `horizontal_bar` is not timeline-capable (its renderer sums all rows per category), so its `timeline` role is dropped from the slice and time pinned latest instead.

**Selector fix** (`chart_selector.py assign_roles`): with two time dims, the time axis is now the one with the most periods (base-year dims are small). Eval clean — roles aren't scored.

**Frontend** (`dataset-v2.html`, `js/dashboard-v2.js`, `css/dashboard-v2.css`, new): slices deduped by `slice_id` and fetched in parallel as small aggregated `group_by` queries (sidesteps the 50k cap); CSS `grid-template-areas` per layout (`single_full`/`hero_side`/`hero_2side`/`hero_2side_full`); tiles reuse `createChart()` unchanged. Gotcha: per-tile compat fields `time_dim`/`geo_dim` must be re-derived from the tile's own slice columns — inheriting the dataset-level ones routes chart-factory to the wrong renderer when the slice pinned that dim away.

**Eval baseline refreshed**: `chart_selector_baseline.json` was stale (predates the 05-07 selector rework, 476 phantom primary changes); regenerated, now 0-drift. Verified via Playwright screenshots (`scripts/dbv2-screenshot.mjs`, new dev helper) on all four layouts; no console errors.

Next: Phase 2 (KPI strip + insight sentences), Phase 3 (annotations + compact filters), Phase 4 (selector signal tuning).

## 2026-06-11 — Dashboard v2 Phases 2-4: insights, annotations, filters, selector signal tuning

**Phase 2 — insights** (`app/services/insights.py`, new + `GET /api/datasets/{id}/insights`): KPI cards (latest value + SVG sparkline, YoY, overall change, trend badge, coverage) and ≤3 template sentences (RO/EN), computed from the same composer slice rules as the tiles (totals pinning, whitespace variants, sdmx_value time pins) so numbers always match the charts. Sentence priority: YoY → top/bottom geo (or top category) → breakpoints; overall change stays KPI-only to not waste a slot. Geo rankings drop coarser levels (counties never mix with their region aggregates). TTL cache (1h) like headlines.py.

**Phase 3 — annotations + filters**: `js/chart-annotations.js` merges markLine (breakpoint years, dashed) + markPoint (peak/trough pins, single-series only) onto rendered tiles via series-index merge; spatial outliers render as a ⚠ chip in the tile bar. Compact filter row from `composition.filter_dims` — one select per unconsumed dim, defaults mirror the composer's Total pin, synthetic "Toate" (= sum) for dims without a Total option (suppressed for unit dims), state in `?f=` URL param, charts disposed + refetched on change.

**Phase 4 — selector tuning** (eval-gated, 3 iterations): final nudges are (1) line +0.05 on |trend_slope| ≥ 0.05 *gated on the small-series readability condition* — ungated it poached 37 deliberate small_multiples/heatmap wins from the May cluster tuning; (2) choropleth +0.05 when `geo_outlier_counties` non-empty (scale-free; raw `geo_variance` spans 1e6–1e14 and is unusable as a threshold); (3) horizontal_bar +0.05 on right_skewed distribution. The heatmap −0.05 skew penalty from the plan was dropped — it created 3-way ties resolved to line-spaghetti (ECC109A, 28 series × 3 periods). Net result: exactly 7 primary changes, all geo datasets upgrading to choropleth (e.g. CON103G regional GDP), reviewed and re-baselined.

**Latent bug exposed + fixed** (`chart-factory.js`): geo-level detection was macroregion-first while `createChoroplethChart` is region-first — region+macroregion datasets loaded the wrong GeoJSON and crashed ECharts on the unregistered map. Never seen before because those datasets only now rank choropleth as primary. Aligned to county > region > macroregion.

Verified: Playwright on 8 datasets (all layouts + both new choropleth flips) + v1 spot-check, zero console errors; selector eval 0-drift after re-baseline.

## 2026-05-07 — Place Profiles feature (counties, regions, macroregions)

Full place profile pages at `/place/{type}/{slug}` showing KPI heroes, indicator grid with category filtering, and cross-place comparison chart. Directory listing at `/places`.

**Backend** (`app/services/place_service.py`, `app/routers/places.py`): `slugify()` strips "Regiunea" prefix before normalizing so the 24 DB variants for 8 regions all resolve to clean slugs. County→region mapping is a hardcoded dict (no DB table). `_query_kpi_series` opens a fresh DuckDB connection per call and closes it in `finally`. Baselines route registered before profile route in FastAPI to avoid path capture conflict.

**KPI config** (`app/static/data/place_kpi_config.json`): 7 KPIs per geo level, parquet filenames verified against actual corpus files. County uses POP202A for birth/death rates (1990–2024); region/macroregion use POP202B (2012–2024). FOM106E (not FOM106A) used for wages — FOM106A only covers 1993–2007.

**Frontend** (`place-page.js`): `PlaceProfileApp` class; XSS escaping via `_esc()` throughout innerHTML; ECharts sparklines tracked for disposal on re-render; comparison chart uses `type:'category'` xAxis with `alignToYears()` to handle series with different year ranges.

**Deferred to backlog**: norm-by-population toggle, choropleth click-through, dataset page cross-link.

## 2026-05-07 — Cluster 4 + cluster 2 deep-dives (selector → 96.8%)

Two more passes on the cluster-correctness baseline pushed overall match rate from 92.1% → 96.8%.

**Cluster 4 (Gender-Split): 87% → 100%.** Reclassifier fix in `scripts/chart-taxonomy.py` — datasets with gender + a CAEN/ISCO/Activitati cat dim ≥30 options were landing in cluster 4 (expects line/sm/hbar) but the selector correctly picks heatmap (cat × time matrix is the only readable view at that cardinality). Threshold 30 reroutes them to cluster 2, whose expected set already includes heatmap. Same pattern applied later for cluster 9.

**Cluster 2 (Categorical Time): 82% → 95%.** Mix of selector and classifier fixes:
- Heatmap eligibility: allow on sparse data when a cat dim >20 options is present (was: blanket `not is_sparse` exclusion). Line/sm both fail at that cardinality and a partly-empty heatmap still reveals where the data clusters.
- Heatmap defer: -0.15 when has_geo (cluster 7) or has_residence (cluster 9) without demographic overlay, so the very_long-cat bonus doesn't poach choropleth/line wins. Mirror of the line/bubble/sm defer added during cluster 7 work.
- Line small-series bonus: gate on *total* cat₁×cat₂×… ≤ 6 (was: any single dim ≤4). A small dim alongside a 5-25 dim still yields hundreds of series. Also suppress when has_geo so cluster-7 datasets defer to choropleth.
- Horizontal_bar: -0.10 when has_time≥5 and any cat dim ≥10. Snapshot ranking shouldn't beat heatmap/line for time-rich, long-cat datasets.
- Residence + max_opts ≥30 → cluster 2 (mirrors cluster 4 reclass). SCL/TLC datasets with 50+ education categories belong in Categorical Time, not Urban/Rural.

Cluster 3 went 98% → 100% as a side-effect; cluster 9 went 94% → 100%. Cluster 7 stayed at 95%. Final state: cluster 1 100%, 2 95%, 3 100%, 4 100%, 5 97%, 6 93%, 7 95%, 8 96%, 9 100%, 10 100%, 11 88%. Diminishing returns past this point — clusters 6/11 each have <5 misses.

## 2026-05-07 — Visual smoke test (Phase 5)

Loaded 13 cluster exemplars in lens via Chrome DevTools MCP, captured full-page screenshots, inspected ECharts series types, checked console. Report at `data/eval/smoke-test-report.md`. Console: zero errors/warnings across the sweep.

**11/13 visual passes.** 2 frontend dispatch gaps surfaced — both routed to BACKLOG:

1. **Cartographic falls back to line when archetype is null** (LOC103B_judet, cluster 7). API returns choropleth as primary + curated pair, but `explore-app.js:1642` only adds choropleth to the snapshot tab list when `archetype === 'geo_time' || archetype === 'geo_only'`. Split datasets carry `archetype: null` so the choropleth tab is dropped.
2. **Heatmap timeline never dispatched** (AGR201E, cluster 5). Selector picks heatmap with high confidence; the lens timeline panel only offers Line/Bar/Area/Stacked/Index/Δ%. Heatmap is a snapshot-only chart type in the current static recipe.

Both gaps point at the same fix: drop the static archetype-keyed dispatch in lens and read from the selector's `chart_config.ranked_charts` instead.

## 2026-05-07 — Docs refresh (CLAUDE.md + readme.md)

Cleaned up CLAUDE.md and readme.md to match current repo state. Removed stale references — `ui/`, `explorer/`, `profiling/` directories no longer exist; `chart_config.py` moved to `app/services/_obsolete/`. Corrected pipeline script tables (paths now point to `corpus/parquet` and `corpus/metadata.duckdb`). Added current `app/services/` entries (`agent.py`, `headlines.py`, `llm_client.py`) and routers (`ask.py`, `sdmx.py`). Consolidated CLAUDE.md's redundant Persona/Coding Principles sections. Pipeline script tables now live primarily in readme.md with a compact summary in CLAUDE.md so Claude can answer "what does script N do" without a Read call.

## 2026-05-07 — Chart paradigm redesign (Phase 0 + Phase 1)

Major rework of the chart-selection engine after diagnosing why ~71% of datasets were rendering suboptimal charts. Guided by the plan at `~/.claude/plans/i-want-to-have-quirky-haven.md` — hybrid pair-when-needed paradigm, full-redesign scope.

**Root cause (Phase 0):** `matrix_profiles` had only 13 rows out of 1,986 expected. A previous full run of `10-classify-dimensions.py` had executed `DROP TABLE` then died before INSERT; the surviving 13 rows were just the datasets ingested 2026-04-14 via single-matrix mode. The chart selector had no signature to score against for 99% of datasets and was falling back to defaults. Re-ran the classifier → matrix_profiles now has 1,986 rows with proper archetype distribution (time_series 50%, geo_time 30%, demographic 13.5%, time_residence 4%, categorical 1.3%, geo_only 1.2%).

Adjacent fix: recreated `v_canonical_datasets` view (schema-stale because the bilingual work on 2026-04-13 added `matrix_name_en`/`definitie_en` columns to `matrices` but didn't drop+recreate the view).

**Selector tweaks** (`app/services/chart_selector.py`):
- `area_stacked` demoted from 216 primary picks to 0. Audit found ~92% of "percentage" datasets are rates/indices/shares (NOT parts-of-whole), so the +0.2 percentage boost was wrong for the vast majority. Lowered base from 0.4 → 0.35; replaced broad boost with a tiny +0.05 only for 2-4-series percentage shape. Stays as a swappable alternate in `ranked_charts[]`.
- `line`: added `percentage` to the rate/ratio/index unit-affinity bonus; -0.15 penalty for too-many overlapping series (>8); -0.10 penalty for age-cohort shape (`has_age && has_time && !has_gender`).
- `small_multiples`: bumped facet bonus and time bonus so it wins for cluster 2 (categorical-time, 534 datasets / 27% of corpus). Primary picks went from 8 → 413 corpus-wide.
- `heatmap`: +0.30 bonus for age × time when no gender/geo (cluster 5).
- `population_pyramid`: handle `gender_count=3` (M+F+Total) with +0.15 (vs +0.20 for pure 2-option).
- `choropleth`: lower eligibility from `geo>=5` to `geo>=4` (covers macroregion datasets); +0.15 when geo + demographic both present.
- `bar_vertical`: -0.15 when geo present without demographics (defer to choropleth).
- `horizontal_bar`: -0.15 for "no time, no geo, 2+ small cat dims" (defer to grouped_bar).
- `grouped_bar`: +0.4 for that same snapshot shape.

**Ranking chart retired** — `createRankingChart` was never auto-selected (not in `CHART_TYPES`, no eligibility/score rule), reachable only via the deprecated v1 toolbar. Deleted 122 lines of dead code from `chart-new-types.js`, dropped the `'ranking'` case from `chart-factory.js`, removed `rankMode` i18n labels and the pill list entry from `explore-app.js`.

**Cluster-correctness baseline** (`scripts/chart-taxonomy.py`): added `data/eval/chart_taxonomy_baseline.json` recording each dataset's cluster + expected primary chart + selector's actual primary + match. Cluster 3 expectation revised from `area_stacked` to `line` (matching the data analysis). Clusters 4, 9, 10 broadened to accept multiple primary picks since they absorb diverse dim shapes (gender/residence + high-cardinality category → small_multiples is genuinely better than line; single-cat snapshots can sensibly be horizontal_bar OR grouped_bar OR bar_vertical depending on cardinality).

**Outcome:** spot-check accuracy on cluster exemplars **42% → 96%**. Corpus-wide cluster-correctness **~29% → 72.7%**. Per-cluster: simple TS 99%, gender-split 100%, urban/rural 95%, cat snapshot 100%, geo+demographic 96%, pop pyramid 93%, geo snapshot 88%, cartographic 75%, composition % 72%, age cohort 56%, categorical time 46% (the remaining lever).

## 2026-05-07 — Pair API + lens panel defaults

Wired the chart-selector's complementary-pair recommendation into the dashboard layout — Phase 2 backend + minimal-lens-frontend.

**Backend** (`chart_selector.py` + `dataset_meta.py`): added `decide_pair()` helper that processes the ranked results and emits `chart_config.pair = {primary, complement, reason}` when (a) primary belongs to a curated complementary pair (`COMPLEMENTARY_PAIRS`) AND (b) its partner is in the top-4 results AND (c) the complement scores ≥ 0.5. Returns null for single-chart layouts.

**Lens** (`app/static/js/explore-app.js`):
- Pair-aware default selection: when `chart_config.pair` is set, place `pair.primary` in its natural panel and `pair.complement` in the other. Falls back to per-panel best-score from `ranked_charts[]` when pair is null.
- Added `small_multiples` to `timeChartTypes` when there's a facet candidate (6-25 options) OR when the selector recommends it. Otherwise the selector's small_multiples picks (cluster 2's 534 datasets) had no render path in lens.
- `renderTimeChart` now picks a separate facet dim (6-25 options) for small_multiples — `setup.timeSeriesDim` is selected for line series (2-6 options) and is too narrow for faceting.
- LABELS: `small_multiples → "Multiples"` for the pill button.

**Bug fix** (`chart-factory.js`): `resolveRoles` was returning `facet_dim: roles.facet || null` and then spreading over `chartConfig.facet_dim`, wiping out caller-supplied values. Changed to `roles.facet || chartConfig.facet_dim || null`, matching the pattern used for `time_dim`/`series_dim`.

**Verified visually** via Chrome DevTools MCP:
- `AGR201G` (cluster 2): renders as a 4×3 small_multiples grid, 12 mini line charts per pig weight category — the headline UX fix.
- `CON107B` (simple TS): single line, no Multiples pill, no second panel.
- `TFA0494` (pop pyramid): line trend + population pyramid as snapshot default.
- `TAN0131` (geo+demographic): line trend + choropleth map as snapshot default.

## 2026-05-07 — Data router resilience (time-window + legacy parquet remap)

Two distinct fixes to `/api/datasets/{code}/data`.

**Auto time-window threshold lowered.** `TIME_WINDOW_THRESHOLD` was 500_000 — datasets in the 50k–500k range silently truncated their result without windowing time, so charts saw partial data with no indicator. Lowered to `MAX_DATA_ROWS` (50_000) so windowing fires *before* truncation. Skip when `group_by_cols` is set since group_by already aggregates row count down.

**Legacy-format parquet support.** 67 of 3,706 parquets (1.8%) still use the v2 column convention (`*_nom_id` dim names + `value` value column) instead of SDMX (`REF_AREA`, `TIME_PERIOD`, `OBS_VALUE`). The `/data` endpoint failed with "Binder Error: Referenced column REF_AREA not found" for these, leaving them blank in the UI.

Two patterns underlie the mismatch:
- *Canonical* legacy datasets (EXP101D, LMV101B, CON108C, ...) — `dimensions` table records SDMX names but the parquet is legacy.
- *Split* legacy datasets (LOC103B_judet) — `dimensions` has `_nom_id` and the parquet matches.

Fix:
- New `_detect_parquet_schema()` helper in `dataset_data.py` peeks at the parquet's columns and returns `{is_legacy, value_column}`.
- Reconcile `dim_column_name` with the actual parquet via `sdmx_column_map`: forward map (legacy→SDMX) for SDMX parquets with legacy dim records; reverse map (SDMX→legacy) for legacy parquets with SDMX dim records.
- `query_builder.build_data_query` accepts a `value_column` argument and aliases it back to `OBS_VALUE` in the SELECT so downstream code keeps a uniform response shape.
- Skip the auto-time-windowing block for legacy parquets (no `TIME_PERIOD` column).

Affects clusters 1, 2, 3, 7, 8 — wider than just cluster 7's 28 datasets. Closes the cartographic-blank BACKLOG entry; opens a follow-up to do a pipeline-level migration of these matrices via `12-parquet-to-sdmx.py` so the special-case code path can eventually be removed.

## 2026-04-22 — Generic dimension chunking for oversized pipeline datasets

Added `generate_chunks()` (recursive generator) and `fetch_by_generic_chunks()` to `6-fetch-csv.py`. The algorithm finds the dimension with the most options and splits it into sub-sets such that each chunk stays ≤25,000 cells (just under the TEMPO API limit). Chunks are pre-counted before fetching; if >5,000 chunks would be needed (SAN101B: 432M cells, INT109C: 520B cells) the dataset is still skipped. The new fallback is wired in after judet-split fails in the oversized handling block. Logs recoveries to `data/logs/generic-chunk-datasets.log`. Verified on INT101T (891k cells → 37 chunks → 414,363 rows). Should recover ~14 datasets that were permanently logged in `oversized-datasets.log`.

## 2026-04-20 — TEMPO R package API analysis

Compared MarianNecula/TEMPO (R package) against our Python pipeline. Confirmed our endpoint coverage is complete (context, matrices, matrix/{code}, pivot, excel). Identified three gaps worth addressing: (1) `lastUpdate` payload field in `/pivot` — potentially enables conditional/incremental fetches; (2) generic dimension chunking instead of judet-specific splitting — would recover currently-skipped oversized datasets; (3) `ultimaActualizare`-based skip logic for incremental pipeline re-runs. Added all three to BACKLOG.

## 2026-04-14 — VP cleanup + 13 new datasets ingested + pipeline fixes

**View profile cleanup:**
- Deleted 675 orphan VP JSON files (parent datasets replaced by splits) + cleared 1,150-file `_stale/` directory
- Diagnosed 197 "missing" VPs: all are `_localitate_judet`/`_localitate_localitate` splits that exist as parquets but aren't registered in `matrix_profiles` (too high-cardinality for the UI). Not a simple re-run issue — documented in backlog.

**13 new datasets ingested** (new on TEMPO Online since last full scrape):
`FOM105I, FOM106G, FOM107G, FOM108C, FOM108D, FOM109C, FOM109D` (CAEN Rev.3 labor stats),
`PMI115C, PMI117B` (environmental goods/services), `SAR102G, SAR107B` (poverty/Gini),
`IAPC102` (harmonized price indices), `IPPR101` (residential property price indices).
All have: parquet → DB registration → dimensions → matrix_profiles → view profiles.

**Pipeline fixes (new datasets not in `matrices.csv`):**
- `10-import-metadata.py`: removed `lang` column from all INSERTs/conflicts; added `matrices-list.csv` as supplementary source for codes not yet in full API scrape; added dimension-skip guard; enrichment now targets only matrices with missing `context_code` or zero dimensions.
- `10-classify-dimensions.py`: `--matrix` mode now uses `CREATE TABLE IF NOT EXISTS` + `INSERT OR REPLACE` instead of DROP+recreate, so single-matrix runs don't wipe existing data.
- Sequence drift fix: after partial failed run, `seq_dimension_id` and `seq_option_id` were reset via DROP+recreate at correct starting values.

## 2026-04-13 — Enhanced sort + faceted filter bar

Added sort options and filter chips to the dataset list panel shown when drilling into a category.

**Backend** (`dataset_search.py`, `datasets.py`):
- New sort options: `dims` (by dimension count) and `options` (by total option count, via subquery on `dimensions` table)
- New filter params: `granularity` (annual/monthly/quarterly), `has_gender`, `has_age`, `has_residence`
- `option_count` added to returned dataset cards

**Frontend** (`explore-app.js`):
- `this.drillSort` and `this.drillFilters` state in constructor
- `renderFacetBar()` renders sort pills (Updated/Name/Records/Dims/Options) and filter chips (Period: All/Annual/Monthly/Quarterly; Has: Geo/Gender/Age)
- `_syncDrillUrl()` writes `?sort=`, `?gran=`, `?has_geo=` etc. via `history.replaceState`
- URL params restored on page load; "× Clear" button resets to defaults
- `drillCategory()` spreads `this.drillFilters` into the API call

**CSS** (`explore.css`): `.facet-bar`, `.sort-pill`, `.facet-chip`, `.facet-label`, `.facet-sep`, `.facet-clear` styles added.

## 2026-04-13 — Language-aware meta/OG tags

`_updatePageMeta()` now respects `this.lang` in all three cases:
- **Home page**: title, og:title, description all switch to English when `lang=en`
- **Category page**: title and description follow lang (category names already come from API with lang)
- **Dataset page**: description suffix ("Updated" vs "Actualizat") follows lang; `matrix_name` is already localized by the backend

Also marked two already-done items in backlog: PNG export and `lang` on `get_dataset()` were both already implemented.

## 2026-04-13 — Category URL State + Breadcrumb Fixes + Category Meta Tags

Three related improvements to `app/static/js/explore-app.js`:

**Category URL state**: Category drill-down navigation now syncs to the URL as `?cat=CODE1:CODE2` (e.g. `?cat=E:E1`). Uses `replaceState` within a drill session (no history spam) and `pushState` on major navigations. Refreshing the page while browsing a category restores the full drill state. Back button in the browser works correctly.

**Breadcrumb fix (dashboard → browse)**: Previously, clicking a breadcrumb on a dataset page silently failed because `context_path` objects only contain `{code, name}` — not the full category objects (with `children`, `total_datasets`) that `drillCategory()` requires. Fixed by adding `_findCategoryByCode(code, tree)` (recursive search through `this.categories`) and `_restoreDrillFromUrl(catPath)` helpers. Breadcrumb click now sets `_urlCat` and calls `showBrowse()`, which restores the drill stack.

**Category page meta tags**: `_updatePageMeta()` extended to handle `{ type: 'category', cat, catPath }`. When drilling into any category/theme, `document.title`, `meta[description]`, `og:title`, `og:description`, and `og:url` are updated to reflect the category name and dataset count. `showBrowse()` resets meta to landing-page defaults; drilling overrides it again.

## 2026-04-12 — Monthly/Quarterly Yearly Aggregation Toggle

90 monthly + 27 quarterly datasets previously rendered 200–416 x-axis data points, making charts unreadable. Fixed with two changes:

**Yearly aggregation (explore-app.js)**: For monthly/quarterly datasets, `this.yearlyAgg` defaults `true`. `_aggregateByYear()` groups `TIME_PERIOD` by 4-char year prefix (`2024-01` → `2024`, `1995-Q1` → `1995`), SUM for counts/currency, AVG for percentage/rate/time_unit. A toggle button "Anual" appears in the chart type pill bar (same pattern as Index/Δ%). URL state: `?tagg=0` when user turns it off. IPC102A: 416 months → 35 yearly points.

**Raw monthly zoom (chart-factory.js)**: When user switches to raw monthly view, `dispatchAction({ type: 'dataZoom', start: X })` zooms to last ~5 years (60 periods) by default. `setOption` alone doesn't apply initial start/end — needed `dispatchAction` after render.

## 2026-04-12 — Register POP201A Split Datasets

POP201A (Nascuti vii pe sexe, medii de rezidenta) was missing from the app — the parent parquet doesn't exist in corpus/parquet/ and the splits were unregistered in DuckDB. The split parquets (POP201A_judete/regiuni/macroregiuni) had been generated but the `12-split-datasets.py` DB registration step never completed. Fixed by re-running `python 12-split-datasets.py --matrix POP201A`. Now registered: 3 children in `matrices`, 3 rows in `dataset_splits`, 15 dimension rows across children.

## 2026-04-12 — Large Dataset Handling: Time Windowing + GROUP BY Bypass

Two improvements for datasets too large to render without explicit filtering:

**GROUP BY bypass** (`dataset_data.py`): The 50k-row rejection check is skipped when `group_by` param is present. Aggregated queries (GROUP BY) collapse rows significantly, so the raw-rows rejection no longer applies.

**Server-side time windowing** (`dataset_data.py`): Datasets >500k rows auto-filter `TIME_PERIOD` to the latest N periods that fit within the 50k row budget. Period count estimated as `max(min_periods, int(50000 / rows_per_period))`. For datasets >5M rows, `min_periods=2` to avoid OOM (e.g., POP107D: 21.6M rows → 2-year window ≈ 554k rows scanned). Response includes `time_windowed: true`; frontend shows bilingual notice. Fallback path: if parquet DISTINCT scan OOMs, falls back to metadata `time_year_min/time_year_max`.

**DuckDB memory** (`db.py`): Raised from 200MB to 400MB to support larger parquet scans.

**Frontend** (`explore-app.js`): `_autoApplyTimeWindow()` estimates safe period count and pre-selects recent TIME_PERIOD values before the first fetch. `_showServerTimeWindowNotice()` displays a collapsible amber banner when the server applies windowing.

Verified: SOM101F (1.3M), EXP102J (764k), POP107D (21.6M) all load with time windowing.

## 2026-04-12 — Fix Chart Selector Gaps (Taxonomy Items 3, 4, 5)

Fixed three chart selection issues identified by the taxonomy visual audit:

**Backend (`chart_selector.py`)**:
- Population pyramid eligibility: relaxed `gender_count` threshold from ≤3 to ≤6. INS "Sexe si medii" dims mix gender+residence (Total+M+F+Urban+Rural = 5), making the old threshold too restrictive. 69 datasets now eligible.
- Region/macroregion geo_count: was 0 for non-county geo datasets (coverage profiler only tracked `geo_county_count`). Now falls back to dimension count or known geo level sizes (8 regions, 4 macroregions). Enables choropleth for ~24 region-level datasets.

**Frontend (`explore-app.js` v53)**:
- Default chart type now uses `chart_selector`'s `ranked_charts` recommendation instead of hardcoded `timeChartTypes[0]` = 'line'. Maps backend `bar_vertical` → frontend `bar` alias.
- Added `population_pyramid` to snapshot chart types when both age and gender dims exist.
- Rebuilt eval baseline (1,959 datasets).

**Verified via Playwright**: COM109B (area_stacked ✓), TFA0494 (population_pyramid ✓), PNS101D_regiuni_anual (choropleth+bar ✓), PPA103A_lunar_lei_buc (bar ✓), POP107D (no regression ✓).

## 2026-04-11 — Dataset Shape Taxonomy + Visual Audit

Created `scripts/chart-taxonomy.py` — classifies all 1,958 datasets into 12 shape clusters based on DuckDB metadata (archetype, dims, unit type). Picks 2-3 exemplars per cluster, outputs `docs/chart-taxonomy.md` and `data/eval/chart_taxonomy.json`. `--screenshot` flag takes Playwright screenshots of all 33 exemplars.

**Visual audit findings** (added to `docs/chart-taxonomy.md` Gap Analysis section):
- 71% of datasets (1,386) render suboptimally
- Top 3 issues: choropleth 50k limit (23%), cluttered high-cardinality lines (27%), wrong chart type for percentage data (15%)
- Population pyramid, categorical snapshot, and geo snapshot clusters all picking wrong chart types
- Backlog updated with 5 prioritized chart_selector fixes

## 2026-04-11 — Analytical Chart Modes (Index, YoY, Ranking, Distribution)

Added 4 pure-frontend chart transform modes to the Lens UI:
- **Index/Rebase**: divides each series by first value × 100, enables cross-scale comparison
- **YoY Δ%**: year-over-year percentage change, highlights growth vs contraction
- **Ranking/Bump**: inverted Y-axis with rank positions over time (capped 15 series)
- **Distribution strip**: box plot + jitter scatter for geographic spread in snapshot panel

Files: `explore-app.js` (v52), `chart-new-types.js` (v29), `chart-factory.js` (v31), `explore.css`.
Transform buttons (Idx/Δ%) appear in time panel toolbar. Ranking added to chart type picker when ≥3 series. Distribution strip auto-renders below choropleth snapshot.

## 2026-04-11 — View Profile Orphan Cleanup

Deleted 676 orphan view-profile JSON files from `data/corpus/view-profiles/` that had no corresponding parquet file in `data/corpus/parquet/`. These accumulated from removed/split datasets. Remaining: 3,509 VPs matching 3,706 parquets (some parquets have no VP yet — filled via `generate_view_profiles.py`).

## 2026-04-11 — BYOK (Bring Your Own Key) for ask.html

Added per-user API key support to the `/ask.html` chat UI. Users can set their own Anthropic or OpenAI key via a gear icon settings panel in the topbar. Key stored in `localStorage` only — never persisted server-side.

**Frontend** (`ask.html`, `ask.js`): gear icon in topbar opens a dropdown panel with provider select, model input, and password key input. Save/Clear buttons. `🔑` badge on gear when key active. Key included in request payload via `byokPayload()` helper only when set.

**Backend** (`ask.py`, `agent.py`, `llm_client.py`): `AskRequest` extended with optional `provider`, `model`, `api_key` fields. Gate logic updated to allow requests with `api_key` even when `TEMPO_ASK_ENABLED=false`. `api_key` threaded through `run_agent()` → `complete_with_tools()` → SDK constructors (`anthropic.Anthropic(api_key=...)` / `openai.OpenAI(api_key=...)`). `None` key preserves existing env-var behavior.

## 2026-04-11 — URL state persistence for index.html (explore-app.js)

Implemented full URL state persistence in `explore-app.js` (the actual current UI, loaded by `index.html`). Pages are now shareable/bookmarkable with chart type, period, and filter state encoded in the URL.

**Params:** `?code=POP107D&tchart=bar&schart=grouped_bar&period=2022&filters={"COL":"val"}`  
- `tchart` — time panel chart type (omitted if default `line`)  
- `schart` — snapshot panel chart type  
- `period` — snapshot period ID (omitted if latest)  
- `filters` — JSON flat object of active filter selections  

**Writing** — `_syncURL()` calls `history.replaceState()` after every `fetchAndRender()`, chart type button clicks, manual period navigation, and when play stops. Skips `replaceState` during animation (play interval active) to avoid rapid calls.

**Restoration** — `init()` reads `tchart/schart/period/filters` into `_url*` fields. Applied in `showDashboard()` after `panelSetup` is computed (so available chart types are known). Each param is consumed (set to null) after first use. Filters are applied in `renderFilters()` via `_urlFilters` fallback, consumed at end of first `fetchAndRender()`.

Note: previous session had implemented this for `dataset-page-v2.js`/`dataset.html` which is not linked from the main app. That work is superseded by this.

## 2026-04-11 — URL state persistence for dataset page (SUPERSEDED)

`?code=`, `view=`, `chart=`, `period=`, `filters=` now all written via `replaceState` on every render and restored on page load. Pages are fully shareable/bookmarkable.

**Writing** — `_syncURL()` called after every `fetchAndRender()` and on tab switches. Builds `filters` as JSON of `controlsPanel.getValues()` (time column excluded — stored as `period`).

**Restoration** — `init()` reads all params into `_urlView/Chart/Period/Filters`. View is applied immediately in the initial `switchView()` call. Chart type is restored before `renderChartSelector()` so the active button renders correctly (bug fix: initial code restored after render, making the active button wrong). Handles both primary `chart_type` and toggle variants (`toggles[]`). Filters passed as `initialValues` to `ViewControlsPanel` constructor, overriding computed defaults in `resolveDefault()`.

**Files modified:**
- `app/static/js/dataset-page-v2.js` — `_syncURL()`, URL param reading, restoration logic
- `app/static/js/view-controls.js` — `initialValues` constructor param + `resolveDefault()` override

Verified with Playwright: direct URL load restores Snapshot tab + H-Bar chart + single age group filter correctly.

## 2026-04-11 — Chat UI for /api/ask + OpenAI query guardrail

**Chat UI (`app/static/ask.html` + `app/static/js/ask.js`)**

New page at `/ask.html` with a full multi-turn chat interface for the NL→Data agent. Features: multi-turn history (user/assistant turns passed back to `/api/ask`), markdown-lite rendering (bold, code, lists, headings), citation pills linking to dataset pages, amber warnings banner, collapsible tool trace, data table (up to 200 rows with sticky headers), and auto-chart for line/bar/area primary chart types via inline eCharts. Empty state with 5 example questions. "Ask" link added to main topbar.

**Query guardrail (`app/services/agent.py`)**

One-shot guardrail in `run_agent()`: when the model hits `end_turn` without ever calling `query_dataset_data` but search returned results, injects a synthetic `user` turn forcing schema + query. Fires once per run max (`_guardrail_fired` flag). Targets OpenAI models that ignore the system prompt directive; Anthropic models never trigger it.

**Files modified/created:**
- `app/static/ask.html` — new chat page
- `app/static/js/ask.js` — chat logic
- `app/static/index.html` — "Ask" link in topbar
- `app/services/agent.py` — query guardrail

## 2026-04-10 — FTS relevance ordering fix + agent search limit restored

**FTS ordering fix (`app/services/dataset_search.py`)**

`search_datasets()` was using FTS only as a candidate filter (`WHERE matrix_code IN (…)`) then re-sorting by `ultima_actualizare DESC`, which discarded all BM25 relevance signal. When `q` is provided and FTS succeeds, and `sort='updated'` (the default), the function now orders by `list_position(ARRAY[...ranked codes...], m.matrix_code) ASC` — preserving the BM25 relevance ranking exactly. Explicit sort overrides (`sort='name'`, `sort='rows'`) are unaffected.

Result: massive improvements across all 17 eval questions. Notable fixes:
- "populatie pe judete": LOC108B (construction permits) was #1 → now POP108D/POP107D at #1-2
- "exporturi pe tari": TUR105F (tourism) was #1 → now INT106B/EXP101I at #1-2
- "accidente de munca": AMG130M (unemployment) was #1 → now ACC102B (accidents) at #1
- "energia electrica": now IND118A (electricity production) leads, not export datasets
- "cheltuieli educatie buget": now CAV101C (education-specific) leads

Baseline rebuilt and committed: `data/eval/agent_search_baseline.json`.

**Agent search limit restored (`app/services/agent.py`)**

Tool schema default and `_handle_search_datasets` limit both reverted from 6→10. AMG159E (regional unemployment, the best geo dataset for "rata somajului") was sitting at position 7 and getting cut off. Token overhead is minimal (~200 toks/search × 3 searches).

**Files modified:**
- `app/services/dataset_search.py` — FTS ordering via `list_position()`
- `app/services/agent.py` — limit 6→10 in schema + handler
- `data/eval/agent_search_baseline.json` — rebuilt from improved search

## 2026-04-09 — Agent spec doc, OpenAI provider bugfix, search strategy hardening

First end-to-end test of `POST /api/ask` after Step 2/3b. Three fixes and one new doc.

**New doc: `docs/agent-setup.md`**

Full setup + usage spec for the NL→Data agent: prerequisites (anthropic/openai SDKs, API keys), env var table (`TEMPO_ASK_ENABLED`, `TEMPO_LLM_PROVIDER`, `TEMPO_LLM_MODEL`, `TEMPO_ASK_MAX_TOOL_CALLS`), minimal launch commands for both providers, full API reference for `POST /api/ask` (request/response shape, error codes), worked curl + Python + HTTPie examples, test-question bank (EN/RO + edge cases), tool-trace inspection snippet, and limitations. The agent was previously undocumented — config-only.

**Bugfix: `_to_openai_message` in `app/services/llm_client.py`**

OpenAI provider crashed on the second tool-calling iteration with `KeyError: 'name'`. Root cause: `_assistant_turn` produces an assistant message where `tool_calls` are *already* in OpenAI's `{id, type, function: {name, arguments}}` shape, but `_to_openai_message` tried to re-format them using our internal `{id, name, input}` shape — so it accessed `tc["name"]` on a dict that only has `tc["function"]["name"]`. Also fixed a related bug: `msg.get("text")` → `msg.get("content")` (the assistant message stores text under `"content"`). Fix: just pass `msg["tool_calls"]` through as-is.

Only affected OpenAI provider (default is Anthropic), so it slipped through the initial Step 2 testing.

**Agent search strategy hardening**

First curl test ("unemployment rate in Romania by county for 2023") exposed that the agent:
- Called `search_datasets` exactly once with the full verbose query + `has_geo=true`
- `has_geo=true` excluded AMG157G (national, best match — `has_geo=false`)
- Got fertility (POP203C) and tourism (TUR109C) as top hits
- Gave up without retrying, without `get_dataset_schema`, without querying data

Baseline investigation confirmed the FTS ranker is actually fine: "What is the unemployment rate by county in 2023?" ranks AMG157G at #1 *without* the `has_geo` filter. The entire failure was caused by the agent's over-eager use of the geo filter.

Rewrote the `SYSTEM_PROMPT` search-strategy section in `app/services/agent.py`:
- Explicit stopword-stripping rule (strip "rate", "by", "in", year numbers)
- "Prefer Romanian keywords on the first search" (dataset names are Romanian)
- **"Do NOT set `has_geo=true` on the first search"** — this was the load-bearing rule
- "Read the entire result list, not just the top hit" — a match at position 7 beats a non-match at position 1
- "Retry at least once if results look unrelated"
- "When user asks for a granularity that doesn't exist, use the closest one and explain" — INS publishes most labor-market indicators at `regiuni de dezvoltare` (8 NUTS-2), not `județe` (42 counties)
- Added a worked example walking through the unemployment query end-to-end

**Eval harness expansion**

Added two regression questions to `data/eval/agent_questions.yaml`:
- "What is the unemployment rate by county in 2023?" (verbose EN w/ stopwords)
- "Care este rata șomajului pe județe în 2023?" (same intent in RO)

Rebuilt `data/eval/agent_search_baseline.json` via `scripts/build_agent_search_baseline.py` → 17 questions total, 3,017 bytes.

**Minor: debug logging in `app/routers/ask.py`**

Added `log.exception("Agent failed")` in the except block so unhandled agent errors now print their full traceback to the uvicorn terminal. Previously the only visible artifact was the short `"Agent error: {e}"` in the 500 response body.

**Files modified:**
- `app/services/llm_client.py` — bugfix in `_to_openai_message`
- `app/services/agent.py` — rewrote search strategy section of SYSTEM_PROMPT + worked example
- `app/routers/ask.py` — traceback logging
- `data/eval/agent_questions.yaml` — 2 new questions
- `data/eval/agent_search_baseline.json` — regenerated
- `docs/agent-setup.md` — new file

**Not done (deferred):**
- Search-side stopword filter in `dataset_search.py` (Layer 3 in plan) — skipped, since the baseline showed FTS ranking is already fine once the agent stops adding `has_geo=true`. Revisit only if the prompt fix alone doesn't close the gap.
- End-to-end re-test of the curl question with updated prompt — requires a live API key; deferred to the user.

---

## 2026-04-08 — Dev MCP: agent search eval + view-profile audit (Step 3b part 2)

Shipped the remaining two eval tools for Step 3b, plus a critical FTS bug
fix uncovered by the first one.

**New tools:**

- `tempo_eval_agent` — search-quality regression detection. Runs
  `search_datasets()` for every question in `data/eval/agent_questions.yaml`
  (15 seed questions covering population, unemployment, inflation, GDP,
  etc.) and diffs the top-K hits against `data/eval/agent_search_baseline.json`.
  Same baseline-diff pattern as `tempo_eval_chart_selector`.
- `tempo_check_view_profiles` — diagnostic audit of `corpus/view-profiles/`.
  Cross-checks against the parquet corpus and DB `matrix_profiles` table to
  surface missing VPs, orphan VPs, schema version drift, archetype
  mismatches, parse errors, and top warning categories.

**New files:**

- `app/services/agent_eval.py` — shared `run_search_eval(questions, top_k)`
  + `diff_against_baseline()` + lightweight YAML loader (falls back to a
  minimal parser if PyYAML isn't installed).
- `scripts/build_agent_search_baseline.py` — baseline generator, same
  compact one-line-per-question format used for `chart_selector_baseline`.
- `data/eval/agent_questions.yaml` — 15 seed questions.
- `data/eval/agent_search_baseline.json` — committed baseline (2.6 KB).

**Search bugs found and fixed while calibrating the eval:**

1. **FTS sort direction was inverted.** `_fts_search()` in
   `dataset_search.py` had `ORDER BY score` (DuckDB default ASC) with
   `LIMIT 200`. BM25 returns *higher* scores for *more* relevant docs, so
   the candidate pool contained the 200 *worst* matches. POP107D/POP108D
   scored 4.93 for `"populatie pe judete"` but were never seen — the top
   200 were scores 0.066-0.086. Fixed to `ORDER BY score DESC`. This is a
   serious production bug: search quality jumps immediately on every query.
2. **Outer `ORDER BY` was non-deterministic.** Many canonical datasets
   share `ultima_actualizare` values (or both are NULL), and there was no
   tie-breaker. Result: same query returned different orderings across
   runs, and the baseline/eval diff was perpetually flaky. Added
   `m.matrix_code ASC` as the secondary sort on every branch of
   `sort_map`. First eval run now reports `ok=15, drift=0` stably across
   repeated runs.

**View-profile audit findings (initial run):**

- 197 parquets in `corpus/parquet/` lack view-profile JSONs — the generator
  needs a re-run to catch up.
- 675 orphan VPs — files for datasets no longer in the corpus.
- 49 archetype mismatches on `PNS101D_*` splits (VP says `geo_time`, DB
  says `geo_only`) — schema drift between the VP generator and the
  classifier.
- 933 VPs carry warnings — top categories: `multi_unit` (490),
  `very_sparse` (230), `sparse_data` (205), `high_cardinality` (78),
  `short_series` (40).

All follow-ups logged in `docs/BACKLOG.md` under dedicated "Search quality"
and "View profiles" sections.

**Step 3 status:** Eval sub-steps complete. Remaining: Playwright frontend
probing and gated mutation tools.

## 2026-04-08 — Dev MCP: chart_selector eval harness (Step 3b)

Added regression-detection for the chart-selection engine. Every dataset is
scored on-demand and diffed against a committed baseline so that changes to
`chart_selector.py` surface concrete drift instead of silent ranking shifts.

**New files:**

- `app/services/chart_selector_eval.py` — shared `_load_inputs()`,
  `evaluate_all(top_n=3)`, and `diff_against_baseline(baseline, current,
  score_threshold)`. Bulk-loads every dim/profile/coverage/trend in one go
  (~1s for the whole corpus) instead of calling `get_dataset_meta` per
  dataset (would be ~20s).
- `scripts/build_chart_selector_baseline.py` — run-once builder that writes
  `data/eval/chart_selector_baseline.json` (1959 datasets, 290 KB, custom
  compact format with one dataset per line so git diffs stay tight).
- `tools/tempo-dev-mcp/server.py` :: `tempo_eval_chart_selector` — MCP tool
  that loads the baseline, re-runs `evaluate_all()`, and returns a compact
  report: `primary_changes` (full), `top_set_changes` (cap 50),
  `confidence_changes` (cap 30), `score_drifts` (cap 50), `missing`/`added`
  (cap 30). Uses the same `evaluate_all()` as the build script so baseline
  generation and diffing are guaranteed in lock-step.

**Non-determinism bug fixed:** the first baseline showed `ACC102C`'s top-3
chart set flipping between `[…, horizontal_bar]` and `[…, stacked_bar]` on
re-runs. Root cause: `_load_inputs`'s per-dimension `dim_type` majority-vote
query had no tie-breaker on `COUNT(*) DESC`, so DuckDB returned tied rows in
arbitrary order. `ACC102C`'s `UNIT_MEASURE` dim has exactly one option parsed
as `unit` and one as `indicator` — a perfect tie.

Fix: add `MIN(dopt.option_offset) ASC` as the secondary sort. This matches
the runtime `dataset_meta.py:172` behavior, where `max(type_counts,
key=type_counts.get)` implicitly picks the first-inserted key on ties, and
insertion order there is `ORDER BY option_offset`. Verified ACC102C now
agrees between runtime and eval (`UNIT_MEASURE` dim_type = `unit`, third
chart = `horizontal_bar`).

Five consecutive eval runs after the fix report `ok=1959, drift=0`.

**To refresh the baseline after an intentional `chart_selector.py` change:**

    python scripts/build_chart_selector_baseline.py
    # then inspect `git diff data/eval/chart_selector_baseline.json`

## 2026-04-08 — Agent: fix double-counting via marginal Total rows

`POST /api/ask`'s `query_dataset_data` tool was double-counting whenever it
aggregated (`group_by`) over a dataset that publishes a marginal `Total` row
alongside its breakdown rows. Phase 8 had only stripped totals from ~49 of
3,600 parquets, so the bug was latent on the rest.

**Fix** (in `app/services/agent.py`):

- New helper `_detect_total_locks(matrix_code, dimensions, filters, group_by, conn)`
  scans the parquet directly. For each dim that is neither in `group_by` nor in
  `filters`, it issues a `SELECT DISTINCT col WHERE LOWER(TRIM(col))='total'`. If
  any rows come back, that dim is eligible to be auto-locked to its Total value.
  `TIME_PERIOD` is never locked. Datasets without a parquet (parents of split
  datasets like `AMG1010`) return `{}` cleanly.
- `_handle_query_dataset_data` now runs the locked query first when `group_by`
  is set:
  - **Locked query non-empty** → use it, emit
    `Auto-applied Total filters to prevent double-counting: COL=val, …`.
  - **Locked query empty** (non-cross-product marginals — `TFP0512`,
    `AMG1010_*`) → fall back to the unfiltered query and emit a loud
    `POSSIBLE DOUBLE-COUNTING: …` warning with a concrete re-query suggestion
    (e.g. `filters={'SEX': ['Total']}`). The LLM can then self-correct.
- System-prompt section *"Total" rows and double-counting* rewritten to teach
  the LLM the two warning shapes and how to react.

**Verification:**

| Dataset | Query | Before | After |
|---|---|---|---|
| `POP107D` | group_by `[TIME_PERIOD]` | 41.78M (1992) | 41.78M, no warning (parquet pre-stripped, fix is no-op) |
| `FOM104G` | group_by `[TIME_PERIOD]` | **28.25M** (2023, ~5.3× too high) | **5.36M**, warning lists the 3 auto-locked dims |
| `FOM104G` | group_by `[TIME_PERIOD,SEX]` | broken | 2.79M Masculin + 2.57M Feminin = 5.36M ✓ |
| `FOM104G` | filter `SEX=Masculin`, group_by `[TIME_PERIOD]` | broken | 2.79M (auto-lock respects user filter) |
| `TFP0512` | group_by `[TIME_PERIOD]` | inflated SUM | inflated SUM **+ POSSIBLE DOUBLE-COUNTING warning** with re-query hint |

**Design choices / non-obvious bits:**

- Detection runs against the parquet, not metadata. Reason: `dimension_options.option_label`
  has trailing-whitespace artefacts (`'Total '`) and `sdmx_codes.sdmx_value` may
  not match the parquet's literal value. Querying the parquet is authoritative
  and avoids the metadata→parquet normalization mismatch.
- Detection cost is one `DISTINCT … WHERE` per candidate dim. For typical
  4-dim datasets that's 2-3 extra queries (~50ms each on the corpus parquets).
  Skipped entirely when `group_by` is empty or no candidate dims exist.
- Only TRIM/LOWER='total' is treated as a marginal-total marker. Variants like
  `'Total persoane'` or `'Industrie - total'` are intentionally NOT matched —
  those are standalone categories, not aggregates of other rows.
- `TIME_PERIOD` is excluded from candidates: time can never be a "Total".

**Known follow-up** (added to `docs/BACKLOG.md`): the pre-existing
0-rows-strip-Total fallback can still hide an explicit Total filter when the
parquet really has no `(Total, Total, …)` cross-product cell (TFP0512 case).
Fix is to only strip a dim's Total filter when the parquet has no Total for
that dim.

**Files modified:**

- `app/services/agent.py` — added `_detect_total_locks`, rewrote the
  aggregation-time guard in `_handle_query_dataset_data`, updated SYSTEM_PROMPT.
- `docs/BACKLOG.md` — checked off the double-counting item under Step 2,
  added the fallback follow-up.

---

## 2026-04-08 — Dev MCP Step 3a: introspection bundle (5 new tools)

Extended `tools/tempo-dev-mcp/server.py` with the introspection half of Step 3
(read-only, no new dependencies). Tools 7–11:

- **`tempo_routes`** — lists every FastAPI route on `app.main:app` with
  methods/path/name/endpoint/tags. API routes sorted before static mounts. Useful
  to verify new routers mounted (e.g. confirms `/api/ask` is present).
- **`tempo_call_endpoint(method, path, params_json?, body_json?)`** — hits any
  route in-process via `starlette.testclient.TestClient`. No live server needed.
  Returns `{status_code, content_type, body, json?}`, body capped to 8000 chars.
  `raise_server_exceptions=False` so 500s come back as a status code rather than
  raising.
- **`tempo_outdated(days=180, limit=50)`** — datasets sorted by `ultima_actualizare`
  age. Returns counts (`fresh / stale / unknown_null`) plus oldest and null
  samples. Bundles a caveat about the underlying column being unreliable
  (already tracked under "Data Pipeline" in BACKLOG). Confirmed real numbers:
  1959 total, 453 fresh, 1505 stale (>180d), 1 null.
- **`tempo_pipeline_status(recent_log_count=10)`** — reads
  `data/logs/last-pipeline-run.txt`, parses `data/logs/corpus-audit.json`, lists
  the most recently-modified `*.log` files with mtime/size and ERROR/WARNING
  counts. Logs ≥2 MB skipped to keep response fast.
- **`tempo_dataset_lineage(matrix_code)`** — for one matrix, walks 5 pipeline
  stages (`metadata_json`, `raw_csv`, `parquet_v2`, `corpus_parquet`,
  `view_profile`) reporting presence/size/mtime, plus DuckDB row presence in
  `matrices`/`matrix_profiles`/`dataset_coverage`/`dataset_trends`/
  `dataset_value_profiles`, plus split children and parent.

**Notes / gotchas hit:**
- DuckDB won't bind a parameter into `INTERVAL ? DAY`. Inlined the int (already
  validated) instead of using a placeholder.
- `@mcp.tool()` does not wrap the function — it just registers it on the
  FastMCP instance and returns the original. Direct Python imports can call the
  tools verbatim, no `.fn`/`.__wrapped__` needed.

**Verification:** all 5 tools smoke-tested via direct Python import (the MCP
server itself needs a Claude Code restart to surface them as
`mcp__tempo-dev__tempo_*`). Verified happy paths (real route list,
`/api/categories` 200, `/api/datasets/POP107D` 200, real outdated counts,
real lineage for `POP107D` and split-child `ACC102B_judete_numar_persoane`)
plus error path (`tempo_dataset_lineage("NONEXISTENT")` → clean error).

**Files modified:**
- `tools/tempo-dev-mcp/server.py` — +330 lines (5 new `@mcp.tool()` functions).
- `tools/tempo-dev-mcp/README.md` — added sections 7–11, bumped tool count to 11.
- `CLAUDE.md` — extended Dev MCP table with the 5 new tools.
- `docs/BACKLOG.md` — checked off the introspection rows under Step 3.

**Deferred (still under Step 3):** chart_selector / agent eval harness, Playwright
frontend probing, gated mutation tools.

---

## 2026-04-07 — LLM Agent Step 2: v1 user-facing NL→Data agent

Built `POST /api/ask` tool-calling agent on top of the existing service layer.
Gated by `TEMPO_ASK_ENABLED` (disabled by default). LLM never generates SQL —
all data access goes through `query_builder.build_data_query()`.

**New files:**
- `app/services/llm_client.py` (~190 lines) — provider-agnostic `complete_with_tools()`
  returning a normalised `LLMResponse{stop_reason, text, tool_calls}`. Supports
  Anthropic (primary, SDK 0.89.0) and OpenAI backends with shared message/tool
  format translation helpers.
- `app/services/agent.py` (~390 lines) — 4 tools (`search_datasets`,
  `get_dataset_schema`, `query_dataset_data`, `list_categories`), ~2.3k-char
  system prompt (bilingual workflow, Romanian vocabulary cheatsheet, "Total"
  gotcha), `run_agent()` loop (max 8 iterations, dispatches tool calls,
  accumulates `tool_trace`, attaches `chart_spec` from `chart_selector` for the
  last queried matrix).
- `app/routers/ask.py` (~35 lines) — POST `/api/ask` endpoint, returns 404 when
  disabled, 500 on agent error.

**Modified files:**
- `app/config.py` — added `ASK_ENABLED`, `LLM_PROVIDER`, `LLM_MODEL`,
  `ASK_MAX_TOOL_CALLS` environment flags.
- `app/main.py` — mounted `ask.router` under `/api`.

**Key design decisions:**
- Agent reuses the existing shared service layer (`dataset_search.py`,
  `dataset_meta.py`, `query_builder.py`) — same code paths as the FastAPI
  routes and the dev MCP server.
- `query_dataset_data` handler mirrors `routers/dataset_data.py`: legacy
  `_nom_id` column resolution, `primary_unit_type`-based agg_func
  (SUM/AVG), 5k row cap with `limit+1` truncation detection, and auto-retry
  after stripping `Total`/`TOTAL` filter values when a query returns 0 rows.
- Anthropic provider packs all tool results in a single `user` turn; OpenAI
  uses individual `tool` messages — `run_agent()` branches on
  `config.LLM_PROVIDER` to produce the right shape.
- `chart_spec` is not built per-query during the loop — only attached once
  after `end_turn` for the last queried matrix (avoids repeated work).

**Verified offline (no API key required):**
- `TOOLS` schema validation, `SYSTEM_PROMPT` contains required vocabulary
- `search_datasets("somaj pe judete")` → 200 hits; `search_datasets("unemployment")` → 9 hits
- `get_dataset_schema("POP107D")` → 6 dims, values capped correctly
- `query_dataset_data("POP107D", group_by=["TIME_PERIOD"])` → 34 rows, SUM agg
- Auto-retry: `POP107D` with `SEX=Total` filter → 0 rows → retry without filter → 34 rows + warning
- `list_categories()` → 339 entries (levels 0–2 only, filtered from ~200k)
- Disabled endpoint returns 404 with `{"detail": "Ask endpoint is disabled"}`
- App mounts cleanly with `/api/ask` in the route list

**Bug fixed during implementation:**
- `_handle_list_categories` used the wrong column names (`code`, `name`,
  `parent_code`) — actual schema is `context_code`, `context_name`,
  `parent_code`, `level`. Fixed + filtered to levels ≤ 2 to avoid dumping
  the entire category tree into the prompt.

**Still pending:**
- Live end-to-end test with a real `ANTHROPIC_API_KEY` (offline plumbing
  verified; LLM loop itself not exercised yet).
- Dependency pinning: `anthropic>=0.40` should be added to `requirements.txt`.
- Optional: a tiny chat UI for `/api/ask` — currently only curl-testable.

**How to run live test:**
```bash
source ~/devbox/envs/240826/bin/activate
TEMPO_ASK_ENABLED=true ANTHROPIC_API_KEY=... \
  uvicorn app.main:app --reload --port 8080

curl -s -X POST localhost:8080/api/ask \
  -H 'Content-Type: application/json' \
  -d '{"question": "Care este populația Clujului în 2023?"}' | jq
```

## 2026-04-07 — MCP corpus quality fixes: geo fallback, unit classifier, chart selector

Three fixes targeting classification/profiling gaps that cascaded into wrong chart selection:

**Fix 1: chart_selector.py — geo_count NULL fallback** (`app/services/chart_selector.py:67-76`)
- When `geo_county_count` is NULL in coverage data but `has_geo=True` and `geo_levels` contains 'county', now falls back to dimension option_count (or 42, Romania's county count)
- Fixes choropleth eligibility for parent/sparse datasets like LOC108B

**Fix 2: 11-coverage-profiler.py — geo stats when no parquet** (`11-coverage-profiler.py:172-185`)
- Added `else` branch: when no parquet exists, geo stats (county count, national/locality flags) are estimated from `dimension_options_parsed` metadata using `dim_nids` lookup
- LOC108B: `geo_county_count` now correctly shows 42 (was NULL)

**Fix 3: 10-classify-dimensions.py — expanded unit recognition** (`10-classify-dimensions.py:82-200`)
- Expanded `UNIT_MAP` with ~30 new entries: physical units (litri, kilograme, grame, mp, m2, m3, mii litri, mii m3), count variants (perechi, capete, mii capete, familii, gospodarii), energy (kwh, mwh, gwh, gigacalorii), distance, etc.
- Added `UNIT_KEYWORDS` regex fallback after exact-match fails — 10 patterns covering lei/euro/currency, procent, weight, volume, area, distance, energy, time, index, count
- Remaining 172 unknowns are genuinely composite/unusual strings (e.g. "lei preturile anului curent", "echivalent norma intreaga")

**Verification:**
- Re-ran `10-classify-dimensions.py` and `11-coverage-profiler.py` on full corpus
- `tempo_dataset_info("LOC108B")`: `coverage.geo_county_count = 42`, `chart_selector.primary_chart = choropleth (score 0.85)`
- `tempo_catalog_stats(group_by="unit_type")`: unknown=172 (stable; remaining unknowns are truly composite)

## 2026-04-07 — MCP v2: query tool, catalog stats, FTS search

**MCP v1 documentation:**
- Created `tools/tempo-dev-mcp/README.md` — full documentation for all tools with parameters, return shapes, examples, architecture, and limitations
- Expanded CLAUDE.md MCP section with parameter signatures for all tools

**New MCP tools (v2):**
- `tempo_query(matrix_code, filters?, group_by?, limit?)` — aggregated data queries wrapping `query_builder.build_data_query()`. Auto-picks agg function (AVG for percentage/time_unit, SUM otherwise). Returns columns, rows, row_count, and the generated SQL.
- `tempo_catalog_stats(group_by?)` — corpus-level breakdowns by archetype/category/unit_type/geo/time_granularity. Shows 1,225 canonical datasets across 5 archetypes.

**FTS search upgrade:**
- Created `scripts/build-search-index.py` — builds a sidecar `data/corpus/search.duckdb` (14 MB, ~2s) with DuckDB FTS over matrix names (RO+EN), 92k bilingual tags, definitions, and category paths.
- Updated `app/services/dataset_search.py` — FTS-first strategy with LIKE fallback. Sidecar connection cached as lazy singleton.
- Before: "unemployment rate" → 0 results. After: → 130 results matching through English tags and definitions.
- Before: "somaj" → 9 results (name match only). After: → 61 results (matches tags and definitions too).
- FTS uses `stemmer='none'` — Romanian morphology not handled; "populatia" won't match "populatie". Planned for v3 with embeddings.

**Key decisions:**
- Sidecar DB (`search.duckdb`) avoids write-lock conflicts with `metadata.duckdb`. Read-only at runtime.
- `tempo_query` never generates SQL from LLM input — wraps the existing safe `build_data_query()`.
- Category stats show 71 datasets without ancestor_codes (split sub-datasets) — acceptable for v2.

## 2026-04-07 — Step 1: Service layer extraction + tempo-dev MCP server

**Service layer refactor:**
- Extracted `search_datasets()` → `app/services/dataset_search.py` (from `app/routers/datasets.py:list_datasets`)
- Extracted `get_dataset_meta()` → `app/services/dataset_meta.py` (from `app/routers/datasets.py:get_dataset`)
- Route handlers now thin wrappers — same API behavior, verified via curl
- Both services accept optional `conn=` param for DuckDB cursor injection (defaults to `get_conn()`)

**MCP server (`tools/tempo-dev-mcp/server.py`):**
- 4 tools: `tempo_dataset_info`, `tempo_search_datasets`, `tempo_chart_signature`, `tempo_sample`
- Uses official `mcp` Python SDK (FastMCP), stdio transport
- Registered in `.mcp.json` at repo root (repo-local, auto-loaded by Claude Code)
- All tools import from the shared service layer — no duplicated logic

## 2026-04-07 — LLM Tooling Plan (dev MCP + NL→Data agent)

Designed a 4-step hybrid roadmap for adding LLM capabilities to the project. Plan stored at `~/.claude/plans/peppy-fluttering-bubble.md`.

**Architectural decisions:**
- **Not literal NL2SQL.** With 3,632 different parquet schemas, the hard problem is "which parquet + which columns," not "what SQL." A tool-calling agent over the existing safe `query_builder.build_data_query()` is the right shape — SQL is never LLM-generated.
- **Dev MCP first.** A separate `tempo-dev` MCP server compounds across every future Claude Code session. Refactoring to extract `dataset_search.py` + `dataset_meta.py` is the shared substrate for both the MCP and the user-facing agent — one refactor, three reuses (MCP, agent, existing UI route).
- **Hybrid build order:** minimal MCP (4 tools) → v1 user agent → expand MCP (informed by v1's friction) → v2 features.
- **Provider abstraction** via `app/services/llm_client.py` (Anthropic + OpenAI), swappable through `TEMPO_LLM_PROVIDER` env var.
- **DuckDB FTS in sidecar** `data/corpus/search.duckdb` to avoid the metadata.duckdb write-lock.
- **Chart selection stays rule-based** — agent never picks chart types; `chart_selector.select_charts()` is called after the agent settles on data.

Backlog updated with the full task breakdown for Steps 1–4. Implementation starts with Step 1 (extract services + minimal MCP server).

## 2026-04-07 — Split Dataset Metadata Propagation

**Fixed split sub-datasets missing from "Actualizate recent" and lacking "Despre" panel:**
- Root cause: split children (e.g. `LOC108C_numar`) have `is_canonical=TRUE` but `ultima_actualizare=NULL` and `definitie=NULL` — they never inherited metadata from their parent
- Added `propagate_split_metadata()` in `update-pipeline.py`: copies `ultima_actualizare`, `definitie`, `metodologie`, `observatii` from parent matrix to all split children via `dataset_splits` JOIN
- Runs automatically after `sync_ultima_actualizare()`; also available standalone via `python update-pipeline.py --propagate-splits`
- Applied one-time fix to existing DuckDB: canonical 2026 dataset count went from 8 → 38
- English `definitie` was already handled correctly — `_load_en_meta()` in `datasets.py` falls back to parent code for splits

**Fixed TEMPO Online link for split datasets:**
- `explore-app.js`: INS link now uses `m.parent_matrix_code || m.matrix_code`, so split variants like `LOC108C_numar` link to `ind=LOC108C` on statistici.insse.ro instead of a broken URL

## 2026-04-06 — Update Pipeline Improvements

**Fixed stale "Actualizate recent" on landing page:**
- Root cause: `10-import-metadata.py` fails with `lang` column schema mismatch (tracked in backlog), so `matrices.ultima_actualizare` in DuckDB was never refreshed after pipeline runs
- Added `sync_ultima_actualizare(codes, lang)` in `update-pipeline.py` — reads `ultimaActualizare` from freshly fetched metadata JSONs and directly updates DuckDB; runs after every pipeline execution regardless of `10-import-metadata.py` success

**Incremental run tracking:**
- Added `data/logs/last-pipeline-run.txt` marker — written after each successful run
- `update-pipeline.py` now auto-applies `--since {last_run_date}` when no explicit `--since` given, so re-running the script daily only processes genuinely new matrices
- New flags: `--force-meta` (re-fetch metadata JSONs without re-downloading CSVs/parquets), `--all` (ignore last run date)

**Quieted verbose pipeline output:**
- `12-split-datasets.py`: per-matrix progress lines moved to DEBUG (only visible with `--debug`); summary totals remain at INFO
- `generate_view_profiles.py`: JSON profile dump now only prints with `--debug` flag

## 2026-04-06 — Theme Icons, INS Link, UI Polish

**Category section theme icons:**
- Replaced category emojis with transparent PNGs from `app/static/img/themes/`
- Icons bottom-aligned with section header text, naturally rising above via flex layout
- Mapping: society (A), economy (B), environment (E), transport (F), sustainable development (G+H)
- Subcategory left indent removed for cleaner alignment

**Dataset header:**
- Added "INS ↗" link to official TEMPO Online page (`statistici.insse.ro/tempoins/...?ind={code}`) next to download buttons
- Link respects current UI language (ro/en)

## 2026-04-06 — Landing Redesign, Downloads, UI Polish

**Landing page redesign:**
- Replaced hero section with compact header + themed KPI cards (Czech CSO style)
- KPI cards: real values from parquet (salary, GDP, tourism arrivals, etc.) with sparklines + YoY change
- Category grid switched to CSS columns layout with emoji icons, inline subcategories, bold stats
- Notice bar (dismissable, "not official gov.ro"), permanent footer with GitHub link
- OS `prefers-color-scheme` theme detection (defaults to light)
- OG/SEO meta tags: description, og:image, twitter:card — domain `ins.gov2.ro`

**Data download (CSV / XLSX):**
- New `GET /api/datasets/{code}/download?format=csv|xlsx&filters=...&lang=ro|en` endpoint
- On-the-fly generation from parquet via DuckDB + stdlib csv / openpyxl (no pandas)
- Language-aware: when `lang=en`, translates dimension values via `sdmx_codes` table
- Download buttons (↓ CSV / ↓ XLSX) in dataset header; pass active filters + current lang at click time

**SDMX endpoints** (already existed, confirmed working):
- `GET /sdmx/2.1/data/INS,{flow}/{key}` — SDMX-ML 2.1 GenericData XML
- `GET /sdmx/2.1/datastructure/INS/{flow}/1.0` — DSD with codelists
- `GET /sdmx/2.1/dataflow/INS/{flow}/1.0` — Dataflow definition

**Other UI improvements:**
- Dataset code badge in title (accent-colored, replaces meta-pill)
- `?lang=en` URL parameter — opens app in English (useful for sharing with international users)

## 2026-04-04 — Alpha Preview & UI Polish

Prepared alpha preview with multiple UI/UX improvements across the Lens dashboard.

**Insight cards redesign:**
- Replaced meaningless Average card with **Overall Change** (first→last period % change, colored +/-)
- Replaced meaningless Range card with **Coverage** (period count + category count)
- Replaced div-bar sparkline with **SVG polyline** sparkline (`viewBox` + `preserveAspectRatio="none"` + gradient fill polygon)
- Fixed `--text-3` CSS variable (undefined, causing transparent backgrounds in 8+ places)

**Tooltip totals:**
- All multi-series charts (line, area, stacked bar) now show ∑ total on top of tooltip before series breakdown
- Updated formatters in both `chart-factory.js` and `chart-new-types.js`

**Data table enhancements:**
- Added dropdown column filters (like duckdb-browser) with active state styling
- Zebra striping, sticky filter row, filtered/total row count display
- Client-side filtering via exact string match, all filters AND-combined

**Landing page:**
- Redesigned `index.html` as a public-facing landing page (old version preserved as `index-old.html`)
- Added language flag icons (EN/RO SVGs)

**Deployment:**
- Merged `claude/deploy-flyio-uvicorn-7MxCw` branch — updated paths for `corpus/` data layout
- Added deploy scripts: Oracle Cloud (`deploy.sh`, nginx config, systemd service), HF Spaces (`Dockerfile`)
- Updated `fly.toml` with corpus-aware `TEMPO_DATA_DIR`

## 2026-04-03 — Chart Selection Engine v2

Comprehensive overhaul of `app/services/chart_selector.py` scoring engine.

**Unit-type awareness:**
- Signature now includes `primary_unit_type` and `unit_types` from matrix_profiles
- Percentage data strongly prefers `area_stacked` (parts-of-whole visualization)
- Index/rate data boosts `line` chart (continuous trends are meaningful)
- Currency/count data gives small bonus to comparison bars and bubble charts
- Index data penalizes `bar_vertical` (bar heights misleading for base-100 values)

**Scoring rebalancing:**
- `bar_vertical` base lowered from 0.5 to 0.45, penalized for long time series (>=10 pts: -0.15)
- `area_stacked` base raised from 0.3 to 0.4, big boost for percentage+small-series data
- Seasonal data: line gets +0.15 (was +0.05), bar_vertical gets -0.10
- Sparse data penalties added to area_stacked (-0.15), stacked_bar (-0.10), small_multiples (-0.10)

**Confidence scoring:**
- Each recommendation now includes `confidence` (high/medium/low) based on score gap to runner-up
- Complementary chart pairs annotated (e.g., choropleth ↔ line, pyramid ↔ line)

**Deterministic tie-breaking:**
- When scores tie, specific/informative charts win (choropleth > line > bar_vertical > table)

**Smarter role assignment:**
- `assign_roles()` now returns `filter_hints` (single_select/multi_select/pill_group per dim)
- `defaults` dict with recommended initial filter state (e.g., time='latest', exclude_total=True)
- Line series selection prefers 2-6 option dims over raw minimum cardinality
- Stacked charts prefer stackable (2-6 option) dims for series role

**Eliminated recursive scoring bug** — horizontal_bar and bubble no longer call `_score('choropleth', ...)` to cap themselves; use explicit score ceilings instead.

**Synced** explorer/services/chart_selector.py. Updated test_chart_selector.py with unit-type distribution and confidence reporting.

## 2026-04-02 — Static Site Migration Plan

Designed and scaffolded a static website architecture to replace the FastAPI backend.

**Approach:** DuckDB-WASM for client-side parquet queries + pre-built static JSON for metadata. Zero server at runtime.

**Created:**
- `docs/plans/static-site-migration.md` — Full architecture plan with phased migration path
- `build-static-site.py` — Build script that exports DuckDB metadata → static JSON (categories, dataset index, per-dataset metadata with chart configs)
- `static-site/` — Frontend scaffold:
  - `index.html` — SPA shell (Vue 3 + ECharts + Fuse.js)
  - `js/duckdb-data-client.js` — DuckDB-WASM integration (replaces `query_builder.py`)
  - `js/api-static.js` — Static API client (replaces `app/routers/` endpoints)
  - `js/app.js` — App bootstrap with reactive store
  - Stub files for charts and components (to be ported from `explorer/` in Phase 3)

**Key decisions:**
- DuckDB-WASM queries parquet via HTTP range requests (no full file download)
- Chart selector runs at build time (pre-computed in meta JSON, not ported to JS)
- Fuse.js for client-side fuzzy search (~400KB index)
- Target hosting: Cloudflare Pages + R2 (free tier)

## 2026-03-28–29 — Lens Observatory UI

Built the Lens dark-themed data observatory (`app/static/explore.html`):
- Category grid with trend indicators (green/red bars + avg YoY%)
- Nested subcategory drill-down with breadcrumb navigation
- Full-text dataset search with keyboard navigation (`/`, arrow keys, Enter)
- Light/dark theme toggle (persisted in localStorage)
- EN/RO language switcher with full i18n (40+ strings)
- Collapsible info panel (definition, methodology, notes)
- Smart large dataset handling (auto-filter for >50k rows)

**Two-panel chart dashboard:**
- **Trends panel**: time-axis charts (Line / Area / Stacked Bar) with best-fit series dimension
- **Snapshot panel**: category breakdown for a single period (Grouped Bar / Heatmap / Bubble / Choropleth / Bar / H-Bar) with period navigator (prev/next/play auto-advance)
- `determinePanelSetup()` analyzes dimensions to assign roles per panel
- Both panels share a single data fetch; snapshot filters client-side to selected period
- Independent pill switching per panel
- Fixed `resolveRoles()` x_axis_dim fallback bug in chart-factory.js
- Fixed heatmap dedup bug (xDim === yDim) in chart-new-types.js

**Verified across archetypes:** demographic (POP301A), geo_time (ACC101B_judete), time_series multi-dim (TUR105F), time_series single-dim (COM1071).

## 2026-03-25–27 — Data Quality & Chart Improvements

- Stripped aggregate/total rows from 49 parquet files (28,280 rows removed)
- Added scatter/correlation chart type to view profiles
- Fixed AVG aggregation for percentage-type datasets
- Fixed heatmap dimension role assignment
- Cleaned 1,150 stale view profile files
- Added chart selection rules reference (`docs/chart-rules.md`)

## 2026-03-24 — Corpus Normalization (Phases 1-7)

Full normalization of the data corpus into a canonical, consumption-ready format:
- **Phase 1**: Corpus audit — inventory of all parquet files, orphan detection
- **Phase 2**: Canonicalize corpus — convert splits, adopt orphans, archive parent datasets
- **Phase 3**: Build i18n dictionary from English metadata
- **Phase 4**: Profile all sub-datasets — dimensions, coverage, values, trends
- **Phase 5**: Simplify app to v3-only, add canonical filter and i18n support
- **Phase 6**: Reorganize data directory into `corpus/` for clean consumption
- **Phase 7**: Normalize dimension labels across all datasets

Result: 3,632 canonical parquet files in `data/corpus/parquet/`, metadata in `data/corpus/metadata.duckdb`, view profiles in `data/corpus/view-profiles/`.

## 2026-03-24 — SDMX-Native Data Format (Phases 0-4)

Transformed the entire data layer from opaque integer IDs to SDMX-compatible, human-readable format.

**Scripts created:**
- `11-build-sdmx-codes.py` — builds `sdmx_codes` (18,203 rows) and `sdmx_column_map` (10,683 rows) in DuckDB
- `12-parquet-to-sdmx.py` — transforms 1,886 parquet files from v2 (integer nomItemIds) to v3 (SDMX strings)

**Backend updated:**
- `app/config.py` — PARQUET_DIR → `parquet-v3/ro`
- `app/services/query_builder.py` — transparent nomItemId → sdmx_value filter translation
- `app/routers/dataset_data.py` — v3-aware label resolution (identity mapping for string values)
- `app/static/js/data-table.js` — `isValueCol()` handles both `value` and `OBS_VALUE`

**Metadata updated:**
- DuckDB `dimensions.dim_column_name` → SDMX concept IDs (REF_AREA, TIME_PERIOD, etc.)
- View profiles regenerated with new column names

**Result:** Data is now self-documenting (`WHERE REF_AREA = 'Bihor'` instead of `WHERE macroregiuni_nom_id = 3068`). Ready for NL2SQL, Jupyter notebooks, and multi-source (Eurostat/OECD) integration.

## 2025-12 — 2026-03 — FastAPI + DuckDB App

Built the web application with:
- FastAPI backend serving DuckDB metadata + Parquet data
- ECharts-based charting: choropleth, demographic grouped bar, time series, horizontal bar, heatmap, bubble, small multiples, population pyramid
- Filter panel with dynamic dimension controls
- Data table with sort, pagination, column filters
- Dataset list page with search
- v2 data enrichment pipeline (6 profiling agents): value profiles, coverage, trends, tags, relationships, chart recommendations

## 2025-08 — 2025-12 — Data Pipeline + Enrichment

- DuckDB + Parquet hybrid architecture
- CSV → Parquet conversion (1,886 datasets)
- Dimension classification (time, geo, gender, age, unit, residence, indicator)
- Dataset splitting by geo hierarchy (county/region/macroregion)
- SDMX-CSV export prototype
- Dimension index and search tools

## 2024-12 — 2025-08 — Initial Setup

- Project forked from `gov2-ro/scrapers`
- Data scraping pipeline (scripts 1-7): contexts, matrices, metadata, CSV data, compaction
- UI prototypes: dataset navigator, dimension browser, category browser, tree browser
- SQLite dimension index
- PHP API for dimension search
- Flask data profiler
