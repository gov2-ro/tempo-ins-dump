# UX round 1 — dataset page: implementation brief

Written 2026-11-30 from code reading and the live static site (ins.gov2.ro). Backlog: `docs/BACKLOG.md`,
"UX round (2026-11-30)", UX-1…UX-5. Screenshots of the "before" state were taken without scrolling.

## 1. Goal and scope

Make the dataset page (`/dataset/CODE/`, `app/static/dataset-v2.html` + `app/static/js/dashboard-v2.js`) easier to
read: a slimmer header, readable time charts and rankings, and no panel that looks stuck. Four of the five items
are presentation changes in the browser code plus one server-rendered HTML change (`app/routers/pages.py`).
UX-1 turned out not to be a default-selection bug: this round adds regression tests only (section 4, UX-1).

Out of scope: UX-6…UX-13, the audit items (FIX-xx), any data, totals or aggregation rule, the pipeline, deploying,
pushing, the static upload, and rebuilding any eval baseline. Nothing in this brief may change a number the page
shows, only how it is laid out.

## 2. Rules that apply

- **Tests on small synthetic fixtures.** No corpus is available locally (`data/corpus` is absent); `corpus`-marked
  tests skip. Never create or touch `data/corpus`. Run `python -m pytest tests -q -m "not slow"` before each
  commit. Python deps are unpinned here; a failure in a file you did not touch is not yours, but say so in the report.
- **JS tests** follow the existing pattern: Node `-e` scripts that load the file with `vm.runInThisContext` or
  `new Function` (see `tests/test_static_parity.py::test_bar_views_preserve_queries_and_stacking_permissions` and
  `tests/test_empty_periods.py`), skipped when `node` is missing. Put all new tests in one new file,
  `tests/test_ux_round1.py`.
- **Static parity.** The live site is a static build. This round must not touch `data_query`, `aggregation_policy`,
  `dataset_meta`, `concept_search`, `dataset_search`, `recipes`, `evidence`, `export`, `dashboard_composer`,
  `chart_selector` or `app/static/js/engine/`. Still run `python -m pytest tests/test_static_parity.py -q` once at
  the end: it also tests `preferBarViews` (utils.js), which UX-2 changes.
- **Chart-selector eval.** No server chart choice changes in this round, so the baseline in `data/eval/` must not
  move. Do not run `scripts/build_chart_selector_baseline.py`. If you find you must change
  `chart_selector.py` or `dashboard_composer.py`, stop: that is outside this brief (see section 5).
- **Asset versions.** Assets are cached 4 h and versioned by `?v=N` by hand. Bump every HTML file that references a
  changed asset, to the same new number everywhere:
  - `js/dashboard-v2.js` — `dataset-v2.html` only (now `v=52`).
  - `css/dashboard-v2.css` — `dataset-v2.html`, `compare.html`, `number.html` (now `v=23`).
  - `js/utils.js` — `api.html`, `ask.html`, `compare.html`, `dataset-v2.html`, `dimensions-explorer.html`,
    `index.html`, `mcp-connect.html`, `notes.html`, `number.html`, `place.html`, `places.html` (now `v=35`).
  - `js/chart-factory.js` — `dataset-v2.html` (`v=37`) and `index.html` (`v=36`, already behind): set both to 38.
  - `js/chart-new-types.js` — `dataset-v2.html`, `index.html` (now `v=37`).
  Check with `grep -o "NAME?v=[0-9]*" app/static/*.html` after editing.
- **Licence text stays visible and unchanged.** The source sentence (`.dbv2-ssr-source`) and the "Totalurile,
  clasamentele și variațiile sunt calculate de INS+…" line (`.dbv2-ssr-derived`) are owner-approved OGL text.
  `tests/test_ogl_attribution.py` must keep passing; do not edit `DATASET_DERIVED_LINE`
  (`dashboard-v2.js:744-748`) or `_source_line` (`pages.py:139-148`).
- **Refusal messages stay.** "Total indisponibil: …" KPIs (`utils.js:244-259`) and tile refusal text are policy
  output; do not reword or hide them.
- **Deep links keep winning.** `?f=` (filters), `?g=` (levels) and `?t=` (per-tile state) are read in the
  constructor (`dashboard-v2.js:287-309`) and written by `syncURL()` (`dashboard-v2.js:3046`). Every new default
  must yield to a value in the URL, and existing URLs must keep working.
- **Minimal changes.** No new files except `tests/test_ux_round1.py` and this round's activity-log entry. No
  refactors on the way.
- **Activity log.** After the last commit, add `## 2026-MM-DD — UX round 1 (dataset page)` at the top of
  `docs/activity-history.md`: what changed, why, the owner decisions you assumed (section 5). Tick UX-2…UX-5 in
  `docs/BACKLOG.md` only for what you finished; leave UX-1 open with a pointer to section 5.
- **No deploy, no static upload.** One commit per item, on the branch you were given (`ux/round-1` if none was
  named). Push only if the owner said you may.

## 3. Order of work

One commit each, in this order (cheapest and lowest risk first; each is independent):

1. **UX-5** placeholder text — two strings and one line; proves the test and browser-check setup.
2. **UX-3** slim header — JS deletions plus one Python template change with a clear test.
3. **UX-2** time chart defaults — two small presentation rules in shared JS (`utils.js`, `chart-factory.js`).
4. **UX-4** ranking top 10 — the largest JS change (state, URL, height estimate, renderer).
5. **UX-1** regression tests only — no behaviour change; documents why the page cannot start on a published total.

## How to check in a browser without a corpus

The local app has no data, but the live static site serves the same pages. Load the live page in Playwright and
serve your local JS/CSS in place of the live files (Chromium and Playwright are installed; `require('playwright')`,
`chromium.launch()` with no options; run with `NODE_PATH=$(npm root -g)`):

```js
const { chromium } = require('playwright');
const path = require('path');
const ROOT = '/home/user/tempo-ins-dump/app/static';
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1366, height: 900 } });   // and 390 x 844
  await p.route(/\/(js|css)\/[^?]+\.(js|css)(\?.*)?$/, r => {
    const u = new URL(r.request().url());
    if (u.host !== 'ins.gov2.ro' || u.pathname.startsWith('/js/engine/')) return r.continue();
    r.fulfill({ path: path.join(ROOT, u.pathname) });
  });
  await p.goto('https://ins.gov2.ro/dataset/FOM106E_judete/', { waitUntil: 'networkidle' });
  // ... assertions, p.screenshot({ path: '...', fullPage: true })
  await b.close();
})();
```

Rules: put scripts and screenshots in the session scratchpad, not the repo; open pages one at a time; no Ask
calls, no CSV/XLSX downloads. A blocked `static.cloudflareinsights.com` request is the sandbox, not a bug. The live
site currently runs an older build than the repo (`dashboard-v2.js?v=51`, `site-chrome.js?v=10` live versus 52 and
11 in the repo), so compare "before" and "after" with your route override on and off, not against screenshots.
The `pages.py` change (UX-3) cannot be seen this way (the live HTML comes from the live build); prove it with the
test, and leave the full browser check of that part to the owner (section 6).

## 4. The items

### UX-5 — "Se încarcă…" panel above "Seturi de date înrudite"

**Now.** `https://ins.gov2.ro/dataset/TUR104G/` and `/dataset/POP107D/`: an empty bordered box at the bottom of
the page says "Se încarcă…" for as long as you do not scroll down to it.

**Cause (verified live and in code).** It is the raw-data table (`<section id="dbv2-table">`,
`dataset-v2.html:75-81`). `showTable()` (`dashboard-v2.js:2526-2539`) writes `this.ui.loading` ("Se încarcă…",
`dashboard-v2.js:11`) into `#dbv2-table-wrap` and waits for an `IntersectionObserver` (`rootMargin: '200px'`)
before calling `renderTable()` (`dashboard-v2.js:2545`). The review screenshots were full-page captures taken
without scrolling, so the observer never fired. With a scroll the table loads in both cases (TUR104G: "921
rânduri", no extra request; POP107D: "1000 rânduri (primele 1000)", after fetching two data partitions). It is not
static-only and nothing is stuck. The only defect is wording: "Se încarcă…" claims work that has not started.

**Intended.** Before the observer fires, the box says what will happen:
- RO `tableDeferred: 'Tabelul cu date se încarcă când ajungeți la el.'`
- EN `tableDeferred: 'The data table loads when you scroll to it.'`

After the observer fires, `renderTable()` keeps showing `this.ui.loading` while it fetches (unchanged), then the
table or `tableError`. Do not change `rootMargin` (a larger one would download POP107D partitions for readers who
never scroll).

**Where.** Add `tableDeferred` to both `UI_STRINGS` blocks (next to `tableError`, `dashboard-v2.js:42` and `:147`)
and use it on `dashboard-v2.js:2531` only. Not in `renderTable()`, which needs the real loading state.

**Test** (`tests/test_ux_round1.py::test_table_placeholder_before_and_after_scroll`, Node): load
`dashboard-v2.js` with `new Function(...)` as `tests/test_empty_periods.py` does, with a fake `document` whose
`getElementById` returns plain objects (`{classList:{remove(){}}, innerHTML:''}`) and a fake
`IntersectionObserver` that stores its callback. Call `DashboardV2.prototype.showTable.call(ctx)` with
`ctx = {ui: UI_STRINGS.ro, renderTable(){ this.rendered = true }}`. Assert the wrap's `innerHTML` contains
`tableDeferred`'s text and not "Se încarcă", and `rendered` is unset; then call the stored callback with
`[{isIntersecting:true}]` and assert `rendered === true`. (`UI_STRINGS` is a top-level `const`; return it from the
`new Function` body alongside `DashboardV2`.)

**Browser.** With the route override, `/dataset/TUR104G/` at 1366 and 390 px: before scrolling the box shows the
new sentence; after `scrollIntoView` of `#dbv2-table` and a few seconds, rows and a row count appear.

### UX-3 — slim header

**Now.** `https://ins.gov2.ro/dataset/FOM106E_judete/`: the first KPI starts at about 660 px from the top at
1366 px and about 1,180 px at 390 px (measured). Before it: breadcrumbs, title, six buttons, pills
(`geo_time`, `2008–2024`, `Actualizat 2025-09-04`, `dashboard v2`, six `#tags`), definition, a notes list, a facts
row (Cod, Unitate, Perioade, Actualizat), a "TEMPO Online" link, the source sentence and the "calculate de INS+"
line.

**Cause.** Two producers:
- `renderHeader()` (`dashboard-v2.js:724-797`) writes the title row and the `.dash-meta` pills: archetype pill
  (`:773`), time range (`:774`), updated (`:775`), "dashboard v2" (`:776`). `renderTags()`
  (`dashboard-v2.js:2432-2443`, called from `loadRelated()` at `:2427`) appends up to six `#tag` links.
- The server-rendered block `_summary()` (`app/routers/pages.py:109-136`) writes definition (`:128`), notes
  (`_notes_html`, `:151-169`), the facts `<dl>` (`:130`), the links paragraph with "TEMPO Online" (`:131-134`)
  and the two licence lines (`_source_line`, `:135`). `scripts/build-static.py` (`export_pages`) uses the same
  function with `static=True` for the pre-rendered `/dataset/CODE/` pages, so the change reaches the static site
  on the next build.

**Intended.**
1. Remove the archetype pill and the "dashboard v2" pill. Keep the time-range and "Actualizat …" pills: with the
   facts row collapsed they are the visible summary.
2. Remove the `#tag` links: delete the `this.renderTags(...)` call (`:2427`), the `renderTags` method, the two
   `tagTitle` strings (`:101`, `:206`), and the `.dbv2-tag` rules (`dashboard-v2.css:605-613`) and `.meta-pill.v2`
   rule (`dashboard-v2.css:390-…`). Keep `renderRelated()`; `/related` is still fetched for the rail.
3. In `_summary()`, keep the definition where it is (it is already one sentence plus "(mai mult)"). Wrap notes,
   facts `<dl>` and the links paragraph in one closed disclosure placed after the definition:
   `<details class="dbv2-ssr-details"><summary>LABEL</summary> …notes… …dl… …links… </details>`.
   LABEL: with n notes, RO `Note (n) și detalii despre set`, EN `Notes (n) and dataset details`; with no notes,
   RO `Detalii despre set`, EN `Dataset details`. If any note has kind `series_break`, append RO
   ` · include o ruptură de serie`, EN ` · includes a series break` (a series break changes how the chart reads, so
   its existence stays visible). Keep the existing classes (`dbv2-ssr-notes`, `dbv2-ssr-facts`, `dbv2-ssr-links`)
   inside: tests and CSS use them.
4. `_source_line()` output stays outside and after the `<details>`, unchanged and always visible.
5. CSS (`dashboard-v2.css`, next to `.dbv2-ssr-def`, `:863-866`): style `.dbv2-ssr-details summary` like
   `.dbv2-ssr-def summary` (pointer, `--text-1`, accent colour for the label).

Do the notes count by making `_notes_html` return the notes list as well (or split it in two); do not query twice.
Do not move anything into `renderHeader()`: on the static `dataset-v2.html?code=` path there is no server block, and
the page then shows only the title, pills and licence lines (`dashboard-v2.js:749-754`), which is fine.

**Tests.**
- `test_ssr_details_hold_notes_and_facts_not_licence` — use `make_client` from `tests/fix02b_corpus.py` as
  `tests/test_pa02_pages.py` does, and monkeypatch `app.services.dataset_notes.for_code` to return one note
  `{"id": "X", "kind": "series_break", "text": "Ruptură test"}`. GET `/dataset/INCX`. Assert: the `<details
  class="dbv2-ssr-details">` element contains `dbv2-ssr-notes`, `Ruptură test`, `dbv2-ssr-facts` and `TEMPO
  Online`; its summary contains `Note (1)` and `ruptură de serie`; both `dbv2-ssr-source` paragraphs come after
  `</details>` and contain `att.DERIVED_LINE["ro"]`. Same for `?lang=en` with the English strings.
- `test_header_has_no_internal_pills` — read `dashboard-v2.js` as text; assert `dashboard v2`, `archetype` and
  `renderTags` no longer occur.
- Existing tests that must still pass unchanged: `tests/test_pa02_pages.py`, `tests/test_dataset_notes.py`
  (its corpus test looks for `dbv2-ssr-notes`), `tests/test_ogl_attribution.py`.

**Browser.** Route override, `/dataset/FOM106E_judete/` and `/dataset/POP107D/`, 1366 and 390 px: no `geo_time`,
`dashboard v2` or `#` pills; title row, buttons, range and updated pills, definition, licence lines all present.
(The disclosure itself is checked by the owner after a build, section 6.)

### UX-2 — time chart defaults

#### (a) Long series open as grouped bars

**Now.** `https://ins.gov2.ro/dataset/TUR104G/`: "Evoluție în timp" opens on "Grupate" (201 months × Romani/Straini
as bars).

**Cause.** The server already asks for lines: TUR104G's composition (`/rec/datasets/TUR104G.ro.json.gz`, checked)
gives the tile `views: ["lines","heatmap"], default_view: "lines"`. The browser rewrites it:
`preferBarViews()` (`app/static/js/utils.js:548-564`, called at `dashboard-v2.js:327`) turns every time × category
tile with a heatmap view into `['bars', 'grouped', 'lines', ('stacked'), 'heatmap']` and sets `default_view` to
`'grouped'` whenever `'lines'` is offered (`utils.js:559-560`). That was a deliberate 2026-10-15 choice for small
sets (`docs/activity-history.md`, "Dataset presentation: time×category tiles open as grouped bars for small sets");
it has no period-count limit. The browser owns this decision; do not change `dashboard_composer.py`.

**Intended.** In `preferBarViews`, find the time dimension on the tile's time axis (after the existing role swap)
and its period count `n = dim.options?.length || dim.option_count || 0`. Then:
- `n > 40` and `'lines'` in the new views and the tile is not `chart_type === 'area_stacked'` with a stacked
  default → `default_view = 'lines'`.
- otherwise unchanged (`stacked` when the server chose stacked and it is offered, else `grouped`, else `bars`).

Name the threshold `LINE_DEFAULT_MIN_PERIODS = 40` next to the function. The list of views does not change, so
"Grupate" stays one click away. A dense tile without a `lines` view (more than 8 series, composer
`MAX_LINE_SERIES`, `dashboard_composer.py:597`) keeps `bars`: out of scope. A dataset with no time dimension never
reaches this code (`temporal` is false). Mixed periodicity counts all periods; accepted.

URL state: `tileViews` is written only when it differs from `default_view` (`dashboard-v2.js:1309`), so an old
link with `"v":"grouped"` still opens grouped, and a link without `v` now opens lines. That is intended.

**Tests.** Extend nothing in `test_static_parity.py`; add `test_long_series_default_to_lines` (Node, vm-load
`utils.js` as the existing test does). Dimensions `[{dim_column_name:'TIME_PERIOD', dim_type:'time',
option_count:201}]`, a chart `{chart_type:'heatmap', roles:{x_axis:'TIME_PERIOD', series:'S'},
views:['lines','heatmap'], default_view:'lines'}` → `default_view === 'lines'` and `views` equal
`['bars','grouped','lines','heatmap']`. Same with `option_count: 40` → `'grouped'`. With `views:
['lines','stacked','heatmap'], default_view:'stacked'` and 201 periods → `'lines'`; the same with
`chart_type:'area_stacked'` → `'stacked'`. The existing
`test_bar_views_preserve_queries_and_stacking_permissions` (no `option_count`) must pass unchanged.

**Browser.** `/dataset/TUR104G/` 1366 and 390 px: the tile type label reads "Linie"/"Linii", the "Linii" chip is
active, "Grupate" switches to bars and back. `/dataset/TUR104G/?t={"line":{"v":"grouped"}}` (URL-encode it) still
opens grouped: the deep link wins. The ≤ 40-period case is covered by the unit test.

#### (b) POP107D lines look flat

**Now.** `https://ins.gov2.ro/dataset/POP107D/`, "Evoluție în timp": Feminin and Masculin on a 0–12 mil. axis; the
6.5 % fall since 1992 reads as flat.

**Cause.** The y axis of every time-series line starts at zero: `createTimeSeriesChart`
(`chart-factory.js:102`) builds `yAxis` (`chart-factory.js:277-290`) with no `scale` option, and ECharts then
always includes 0. Showing the total instead of the split would not help on its own: one line at ~21.6 mil. on a
0–25 mil. axis is just as flat. (The composer already knows this split barely separates: `FLAT_SPLIT_CV = 0.05`,
`dashboard_composer.py:502`, comment "POP107D's SEX: 0.02", but it is the only candidate series.)

**Intended (this round).** Plain line tiles on the dataset page get a y axis fitted to the data:
- In the tile render loop, add `_scaleY: renderType === 'line'` to `tileConfig` (`dashboard-v2.js:2279-2291`).
- In `createTimeSeriesChart`, add `scale: config._scaleY === true && !isArea && !isStacked && !forceType` to
  `yAxis`. `isArea`/`isStacked` are defined at `chart-factory.js:145-146`; `forceType` is `'bar'` for bar tiles.
- Bars, areas, stacked charts, the v1 explorer (`index.html`, which never sets `_scaleY`) and the KPI sparklines
  keep their current axes. Index and Δ% transforms on a line tile also get the fitted axis (Δ% crosses zero
  anyway).

Showing the total line by default with the by-sex split one click away is a server change; it is a decision for
the owner (section 5), not part of this round.

**Test.** `test_line_axis_fits_data` (Node, vm-load `utils.js` and `chart-factory.js`, stub `echarts.init` as
`test_grouped_time_bars_keep_missing_periods_and_do_not_sum_rates` does). Data with two series of values
around 11 million: `createTimeSeriesChart({}, {primary_chart:'line', time_dim:'TIME_PERIOD',
series_dim:'SEX', _scaleY:true}, data, {})` → `option.yAxis.scale === true`; without `_scaleY` → falsy; with
`primary_chart:'bar_vertical'` and `forceType 'bar'` → falsy; with `primary_chart:'area_stacked'` → falsy.

**Browser.** `/dataset/POP107D/` 1366 and 390 px: the axis of "Evoluție în timp" no longer starts at 0 and the
decline is visible; the bar tiles and the map are unchanged; `/?code=POP107D` (v1) unchanged.

### UX-4 — ranking charts: top 10 and readable labels

**Now.** `https://ins.gov2.ro/dataset/FOM106E_judete/`, "Clasament: CAEN Rev.2…": about 40 bars, labels cut to
"06 Extractia petrolu…", no value labels; the tile is about 1,210 px tall and the page about 4,970 px (1366 px).
POP107D's "Clasament: Judete" (42 counties) is about 810 px.

**Cause.** A ranking tile (`chart.axis === 'ranking'`, no series) renders through `createHorizontalBarChart`
(`chart-new-types.js:296`), plain branch `:321-345`: it silently keeps the first 40 after sorting
(`.slice(0, 40)`, `:331`; FOM106E_judete's activity dimension has more options than that), uses a fixed
`grid.left: 160` and `axisLabel width: 145, overflow: 'truncate'` (`:337`, `:340`), and shows value labels only up
to 20 bars (`:342`). The tile height comes from `estimateChartHeight` (`dashboard-v2.js:1606-1610`): 16 px per
distinct category plus 90. The tooltip already shows the full label when hovering a bar row (`:336`). Tiles that pack
several breakdowns take `_orderedHorizontalBars` instead (`:314-318`, `isMixedBreakdown`), and so do category ×
category view tiles (`_insOrder`).

**Intended.**
- Ranking tiles on the dataset page open on the **top 10** by value. Eligible tile: `chart.axis === 'ranking'`, no
  `chart.views`, no `chart.roles.series`, shown type `horizontal_bar`, and not a mixed breakdown (call
  `isMixedBreakdown` on the tile's category values exactly as `chart-new-types.js:314-315` does). Let N = number of
  distinct categories in the tile data that are not totals (`isTotalLabel`, `chart-new-types.js:73-75`). If
  N ≤ 12, show everything and no control.
- Under the chart (insert after the container, the way `.dbv2-chart-range` is, `dashboard-v2.js:2264-2278`) a
  button `dbv2-chip-btn dbv2-rank-more`: collapsed RO `Arată toate (N)`, EN `Show all (N)`; expanded RO
  `Arată primele 10`, EN `Show top 10`. Clicking toggles `this.tileAll[chart.id]` and calls `this.refresh()`.
- Expanded shows every category up to 150 (the ordered path's cap, `chart-new-types.js:425`); if N > 150 the
  button text adds RO ` — afișate primele 150`, EN ` — first 150 shown`.
- State: `this.tileAll = {}` in the constructor next to `tileSorts` (`dashboard-v2.js:281`); read `st.a` from
  `?t=` (`:297-307`), write `st.a = 1` in `syncURL()` (`:3046`, next to `st.o`).
- Pass the choice to the renderer in `tileConfig`: `_topN: 10` when collapsed, `_rankAll: true` when expanded;
  nothing for other tiles. In the plain branch: `const cap = config._topN || (config._rankAll ? 150 : 40);` —
  the v1 explorer, which sets neither, keeps 40.
- `estimateChartHeight` (`dashboard-v2.js:1606-1610`): for an eligible collapsed tile use `min(n, 10)` instead of
  `n`, so the tile is short.
- Labels (plain branch, both ranking and v1): gutter
  `labelSpace = Math.max(120, Math.min(280, Math.round(chart.getDom().clientWidth * 0.4)))`, `grid.left =
  labelSpace`, `axisLabel.width = labelSpace - 10`, keep `overflow: 'truncate'` and `interval: 0`. Value labels
  already appear for ≤ 20 bars, so the top 10 gets them.
- Ranking order, values, totals filtering, per-capita (‰) and log toggles, and the page year are unchanged; the
  top 10 is recomputed from whatever data the tile has.

Do not slice the data in `dashboard-v2.js` (the per-capita path and the KPIs read the same rows); let the renderer
cap. Do not touch `_orderedHorizontalBars` or the composer.

**Not in this round (owner decision, section 5).** FOM106E_judete's ranking mixes CAEN sections ("K
INTERMEDIERI…"), divisions ("64 Intermedieri…") and the "INDUSTRIE" aggregate in one sorted list: ranking a
section against its own divisions compares different grains. `categoryGroup`/`layoutCategories`
(`chart-new-types.js:100-150`) already separate CAEN grains into blocks, but only on the ordered path, which the
plain ranking does not take (`isMixedBreakdown` knows sex/age/region kinds, not CAEN). The "Structură" tile below
draws the same values with sex as series.

**Tests.**
- `test_ranking_top_n_cap` (Node, vm-load `utils.js`, `chart-factory.js`, `chart-new-types.js`, stub
  `echarts.init` returning `{setOption: o => {option = o}, getDom: () => ({clientWidth: 1000})}`). Data: one
  category column with 30 values plus a "Total" row. `createHorizontalBarChart({}, {x_axis_dim:'C', _topN:10},
  data, {})` → 10 categories in `option.yAxis.data`, the largest one last (ECharts draws bottom-up), no "Total",
  value labels shown; `_rankAll:true` → 30; neither → 30 (≤ 40); 60 categories and neither → 40;
  `option.grid.left === 280` for width 1000 and `=== 120` for width 200.
- `test_ranking_state_round_trips` (Node, `new Function` load of `dashboard-v2.js` with a fake `window.location`
  whose search is `?t={"horizontal_bar":{"a":1}}`): the constructor sets `tileAll.horizontal_bar === true`.
  If constructing is too entangled, test `syncURL` writing `a:1` instead; one direction is enough.

**Browser.** Route override. `/dataset/FOM106E_judete/` 1366 px: the ranking shows 10 bars with values and labels
at least as long as "06 Extractia petrolului brut…" before truncation; the button reads "Arată toate (N)" with
the real N; clicking it shows all, updates the URL `t` param with `"a":1`, and reloading that URL keeps it
expanded; page height drops by roughly 800 px. `/dataset/POP107D/` "Clasament: Judete": top 10 counties plus
"Arată toate (42)". 390 px: labels readable (gutter 120–156 px), no horizontal page scroll. `/?code=FOM106E_judete`
(v1): bar chart unchanged apart from the wider gutter.

### UX-1 — default selection = published Total

**Finding: the request as written is already the behaviour for totals the page can show, and impossible today for
the case in the screenshot.**

**How the default is chosen (server owns it; the browser only applies it).**
- Off-axis dimensions of each tile are pinned by `_build_slice` (`dashboard_composer.py:939-1046`): a Total found by
  `_total_entry` wins (`:1021-1024`). `_total_entry` (`:161-184`) takes the profiler's verified aggregate first
  (`dimension_structure.aggregate_value`, which includes `curated_totals.json` entries, `dimension_structure.py:
  106-115`), then a national geo row, then a label matching `TOTAL_RE`. Only options present in the parquet count
  (`_effective`, `:115-158`).
- Without a Total: a verified level is used if one exists (`:1028-1030`); a non-additive measure is pinned to the
  densest option (`_widest_pin`, `:461-472`, falling back to the first option when no row counts are known); an
  additive one is left unfiltered or pinned to a label-hierarchy root (`:1034-1040`).
- Global filter defaults follow the same order (`dashboard_composer.py:1441-1461`); tile controls take the pin as
  `default` (`_tile_controls`, `:1086-1093`). The browser reads `ctrl.default` (`dashboard-v2.js:1164`, `:1186`).

**Why FOM106E_judete opens on "A AGRICULTURA… · Masculin".** Its parquet has no Total for activity or sex and no
national row (dimensions checked in `/rec/datasets/FOM106E_judete.ro.json.gz`: activity options start with "A
AGRICULTURA…", sex has Masculin/Feminin only, areas are counties). The measure is non-additive, so the composer
must pin a real option; the KPI then correctly refuses ("Total indisponibil: doar o selecție parțială"). The INS
Total cells for FOM106E exist only in the generation's `published_totals` table (`app/data/published_totals.json`,
query `FOM106E-total`: total activity × total sex × every area × years from 2008). They are served by the tools and
by `/api/datasets/{code}/data?value_source=ins_published` (`app/routers/dataset_data.py:24-42`), and the static
engine refuses that parameter: "INS published cells are served by the API only." (`app/static/js/engine/static-api.js:367-368`).
The static build does not export them. So the live page has no Total cell to start on, and the page never sums
where it refused (FIX-02) — correct.

**How common.** Few datasets are affected by the published-total case (only the matrices listed in
`published_totals.json`). The wider cause is the fetch dropping INS "Total" options: `dataset_notes.source_totals_note`
(`app/services/dataset_notes.py:132-160`) detects it for non-additive datasets. Inferred, not verified with data:
TUR104G is an additive example — its metadata lists "Total" for TYPE and CATEGORY, yet the page offers "Toate"
(composer `allow_all`, possible only when no Total is in the parquet) and says "INS nu publică un total pentru
această dimensiune". That is a pipeline matter, out of scope.

**This round: tests only, no behaviour change.** Add to `tests/test_ux_round1.py` (pure Python, no parquet, call
`dashboard_composer.compose_dashboard(sig, ranked, dims, actual_values=…, struct=…)` as
`tests/test_empty_periods.py::_time_control` does, without `conn`):
- `test_total_in_data_is_the_default` — dims: geo `REF_AREA` (6 counties), indicator `ACT` with options
  `Total, A, B`, time `TIME_PERIOD` (3 years); ranked: horizontal_bar on `REF_AREA`, line on `TIME_PERIOD`;
  `sig = {'_measure': 'non_additive'}`. Assert every tile's `data.filters['ACT'] == ['Total']` and, if `ACT` is in
  `filter_dims`, its `default == 'Total'`.
- `test_verified_aggregate_beats_label` — same, `ACT` options `Consum total de alcool, Bere, Vin` (no `Total`
  label), `struct = {'ACT': {'aggregate_value': 'Consum total de alcool', 'levels': [], 'n_levels': 0}}` → pinned to
  `Consum total de alcool`.
- `test_no_total_non_additive_pins_a_real_option` — `ACT` options `A, B` → pinned to one of them, never unfiltered.
These lock today's rule so a later "start on the Total" change cannot regress it. What would make UX-1 real is in
section 5.

## 5. Decisions for the owner

1. **UX-1: show INS's published Total on the dataset page.** Needs (a) the composer to mark tiles whose default
   slice equals a published cut (FOM106E: map and line at total activity × total sex), (b) the page to request
   `value_source=ins_published` for those tiles with an explicit "Total publicat de INS" option and badge, and
   (c) `scripts/build-static.py`/`scripts/static_api.py` to record those answers and the static engine to serve
   them, with parity tests. Medium-sized, touches parity. **Recommendation:** a separate package after this round,
   scoped to the matrices in `published_totals.json`. **Meanwhile:** tests only, as in section 4.
2. **UX-2b: total line by default.** Make the composer draw the Total when the best series does not separate
   (`discrimination < FLAT_SPLIT_CV`) and a Total is in the data, with a "split by …" control. Changes the
   composition, the recorded static queries (`static_api.record_tile_queries` records only the default slices, so the
   split view would need its own recording or face the browser byte budget on POP107D) and possibly the
   chart-selector eval via `retune_ranked_series` (inferred). **Recommendation:** first look at POP107D with the
   fitted axis; do this only if it still reads poorly. **Meanwhile:** the fitted y axis only.
3. **UX-2b: non-zero y axis on lines.** Standard practice for lines, but it magnifies small moves. **Recommendation:**
   accept (bars keep zero). **Meanwhile:** implement as in section 4.
4. **UX-4: CAEN grains in one ranking, and the repeated "Structură" tile.** Options: rank only one grain (sections
   by default, divisions behind a switch), or use the block layout of the ordered path; drop or change the
   structure tile when it repeats the ranking. **Recommendation:** block layout for rankings over CAEN (reuse
   `layoutCategories`), top 10 per block; decide the structure tile with UX-6 (one filter bar). **Meanwhile:**
   nothing; plain ranking with top 10.
5. **UX-3: hashtags.** They were search links, not only decoration. **Recommendation:** drop them from the header;
   if wanted, show them in the related-datasets rail later. **Meanwhile:** removed.
6. **UX-3: series-break notes collapsed.** **Recommendation:** collapsed, with the summary saying a break exists
   (section 4). **Meanwhile:** as specified.

## 6. Done means

- [ ] Five commits (UX-5, UX-3, UX-2, UX-4, UX-1 tests), plus the activity-log/backlog commit; nothing deployed.
- [ ] `python -m pytest tests -q -m "not slow"` passes; `tests/test_ux_round1.py` has the tests named above;
      `tests/test_static_parity.py`, `tests/test_pa02_pages.py`, `tests/test_ogl_attribution.py`,
      `tests/test_dataset_notes.py`, `tests/test_empty_periods.py` pass.
- [ ] No change under `app/services/`, `app/static/js/engine/`, `scripts/` or `data/eval/`; only `pages.py` on the
      Python side.
- [ ] `?v=` bumped for every changed asset in every HTML file listed in section 2.
- [ ] Browser checks of section 4 done at 1366 and 390 px with the route override; console has no new errors;
      screenshots kept in the scratchpad and listed in the report.
- [ ] Source sentence and "calculate de INS+" line visible and unchanged on FOM106E_judete and POP107D.
- [ ] Report lists the section 5 defaults you applied, and asks the owner to check the UX-3 disclosure after the
      next static build (`/dataset/FOM106E_judete/`: notes and facts closed by default, licence lines visible).
