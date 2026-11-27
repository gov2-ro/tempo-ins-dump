# DP-08 — Dataset page v2: break-line tooltip, table filter tests, DP-05 follow-ups (brief)

Opus, 2026-11-27, from the backlog: "Dataset charts across a series break" (the part left after DP-07),
"P3 — Tests for the table header filters (DP-02)" and "P3 — DP-05 follow-ups". Three independent parts.
Each part is one commit. Frontend and tests only.

Work in a worktree. Commit only your own files, with explicit paths. Do not deploy, and do not change the live corpus.

## Part A — the note text on the break line

### Current state

- `app/static/js/chart-annotations.js` `breakPositions(cats, parsedOf, breaks, core)` returns
  `[{ x, note }]`. `x` is a fractional category index (`k - 0.5`): the line sits between category `k - 1`
  (last old period) and category `k` (first new period).
- `app/static/js/dashboard-v2.js` `applyBreakMarkers(inst)` (about line 1637) merges a `__break` item into each
  series' `markLine`. The item carries `note` (the note text), but the markLine is `silent: true`.
- The time-axis charts use `tooltip: { trigger: 'axis' }` with their own `formatter`
  (`chart-factory.js` about line 234; also `chart-new-types.js`, `chart-demographic.js`). The axis tooltip takes the
  pointer, so a markLine item tooltip never shows (DP-07 finding).

### Decision: add the note to the axis tooltip

Do not make the markLine hoverable. A 1.5 px line is a poor target, and on a phone nobody can hover it.
The axis tooltip already opens on hover and on tap. Add the note to it on the two categories next to the break.

1. Add a pure function to `chart-annotations.js`, exported like `breakPositions`:
   `breakNoteAt(dataIndex, positions)`. It returns the notes of every position with
   `Math.floor(x) === dataIndex` or `Math.ceil(x) === dataIndex`, else an empty list.
2. In `applyBreakMarkers`, keep the positions per x axis index. Then wrap the chart's tooltip formatter once:
   - Read `opt.tooltip[0].formatter`. If it is not a function, do not wrap. Record the chart type in the report.
   - Keep the original formatter on the instance (for example `inst.__tipBase`). A second call to
     `applyBreakMarkers` (a refresh) must wrap the original again, not the wrapped one.
   - The new formatter calls the original. It then reads `params[0].axisIndex` (default 0) and
     `params[0].dataIndex`, and appends each note from `breakNoteAt`: a thin rule, the label "Ruptură de serie"
     (EN "Series break") in the break colour (`#ef4444`), then the note text.
   - Escape the note text as HTML (the formatter returns HTML). Shorten it to about 220 characters with "…".
   - Set `extraCssText` so that a long note wraps (`max-width: 320px; white-space: normal`). Keep `confine: true`
     if the chart already has it.
3. Small multiples have one x axis per panel. Use the axis index of the hovered panel, not axis 0.
4. Add the RO/EN label to both `ui` blocks.

### Tests

- Node test for `breakNoteAt` (pattern: `tests/test_dp03_number_core.py`, which loads a file with `vm` and runs
  `node -e`): `x = 4.5` gives the note at 4 and at 5, and nothing at 3 or 6; two breaks; an empty list.

### Verification

Browser smoke, console tab: `POP105A` (census break), `PPA103A` and `FOM107A` (leu break), at 1440 px and 360 px
(tap). The tooltip on the last old and the first new period shows the note; other periods do not. An ordinary dataset
is unchanged. A refresh (change a filter) does not repeat the note in the tooltip.

## Part B — regression tests for the DP-02 table header filters

### Current state

`dashboard-v2.js` `renderTable()` (about line 2153) holds the rules inline:

- the filter: column sets (`tf.cols`), the period range (`tf.from`, `tf.to`, compared as strings), the value bounds
  (`tf.min`, `tf.max`; "a null value fails any bound");
- the sort: nulls last, numbers by value, other values by `localeCompare`;
- `tableSort` resets only when the data request changes (`tableData.key`), not when a table filter changes;
- `openTablePopover` holds the Excel checkbox model (about lines 2315–2340): no entry means all ticked; unticking
  creates the set from all values; ticking the last box deletes the entry; "Niciuna" stores an empty set.
- Escape closes the popover (a `keydown` listener, about line 2453).

No test covers any of this. `tests/browser/*.py` are manual scripts against a running app; pytest does not collect them.

### Decision: a pure module tested in Node, plus one small browser script

Move the pure rules into `app/static/js/table-filter-core.js` (global `TableFilterCore`, plus `module.exports`,
like `app/static/js/number-core.js`). Test them from pytest through Node. Reasons:

- The Node tests run in the normal suite and in CI (synthetic, no corpus, no running app). They skip without Node,
  as the DP-03 tests do. A Playwright test needs a running app on the corpus, so it would not guard CI.
- Three of the four rules are pure (null bound, Excel model, sort). The fourth (the sort survives a filter change)
  is pure too if the module owns the state change: a filter change returns a new filter and keeps the sort.
- Escape is DOM behaviour. A pure module cannot test it. Cover it in one short browser script.

Steps:

1. `TableFilterCore` functions (names are a suggestion):
   - `newFilter()`;
   - `isActive(tf)`, `colActive(tf, i, timeCol, valCol)`;
   - `applyFilter(rows, tf, { timeCol, valCol })` (same rules and order as now);
   - `sortRows(rows, sort)`;
   - `toggle(tf, ci, value, allValues, checked)`, `selectAll(tf, ci)`, `selectNone(tf, ci)` (the Excel model).
   Values in `tf.cols` stay `Set`s of strings.
2. `renderTable()`, `_tfColActive()` and `openTablePopover()` call the module. Do not change the behaviour, the DOM
   or the CSS. Load the script in `dataset-v2.html` before `dashboard-v2.js`.
3. Node tests in `tests/test_dp08_table_filter_core.py`:
   - a null value fails a min bound, a max bound and both; with no bound, a null row stays;
   - an empty bound string means no bound; `0` is a bound;
   - Excel model: untick one of three values → two included; tick it again → the entry is gone (no filter);
     "Niciuna" → zero rows, and `isActive` is true; "Toate" → no entry;
   - the period range: `from` and `to` are inclusive;
   - the sort: nulls last in both directions; numbers by value; a filter change through the module keeps
     `{ col, dir }`.
4. Browser script `tests/browser/audit_dp02_table_filters.py` (same style as `audit_pa01_races.py`: argparse,
   `--base`, `--code`, prints PASS or FAIL, exit code). On the monthly dataset from the DP-02 brief: sort a column,
   change a filter, check that the arrow and the row order stay; open a popover, press Escape, check that it is gone;
   no page errors. Do not add it to pytest.

### Verification

The new Node tests; the frontend test files listed in the orchestrator's prompt; the browser script against a local
app; a manual smoke of the table (filters, sort, popover, 360 px). Report any difference between the old inline rules
and the module.

## Part C — DP-05 follow-ups

### C1. `tests/browser/audit_pa01_races.py` and the page year bar

Today the script drives `.dbv2-time-slider input[type=range]` on the first tile. A tile that follows the page year
bar (DP-05, `renderYearBar`, `#dbv2-yearbar`) has no own slider any more.

1. If `#dbv2-yearbar` is visible, drive its `input[type=range]` (`change` event) and read the year from
   `.dbv2-yearbar-year`. Check every tile that follows the bar: each shows Y2's values, none shows the held Y1 values.
   Find the followed tiles from the `TIME_PERIOD` requests that the bar sends.
2. Else drive the tile slider, as now.
3. Add `--mode bar|tile|auto` (default `auto`). Keep `--code FOM106F` as the default. Report which mode FOM106F uses.

### C2. Keep the page year in the URL on a map-only page

Today the year bar keeps its year in the URL only through the followed tiles' filters (`t[id].f`, `syncURL`).
A page where only maps follow the bar (`_yearFollow.ctrls` is empty) sets `chart.__years` and loses the year
on reload.

1. In `setYear`, for each followed map, store the year as `t[mapId].y` (the period id), and call `syncURL()`.
   Use the existing `t` parameter. Do not add a new query parameter.
2. On load, `planYear` reads `t[mapId].y`. If the value is in the shared list, it is the starting year (after the
   rule "the first period-pinned tile sets the starting year").
3. The map's own timeline (`__years`) starts on that year.
4. Delete `y` when the year is the latest period (the default), so a default page keeps a clean URL.

*Open for the owner:* a page-level `y=` parameter is shorter and readable, but it is a new URL format (DP-05 said
"do not add a new URL format"). Default: `t[id].y`.

### C3. Re-plan the layout on window resize

Today the `resize` listener (about line 340) only calls `chart.resize()`. `planLayout` reads the grid width
(about line 1431), so a wider or narrower window keeps the old plan until the next refresh.

1. Keep the last `alive` and `slices` from `refresh()`.
2. On `resize`, debounce 250 ms. Compute `planLayout(...)` again. If the result (`areas` and the column template)
   is the same, only resize the charts, as now.
3. If it differs, stop the players, then call `renderGrid`, `renderTiles` and `renderYearBar` with the kept slices.
   Do not fetch data. Keep the tile state (`tileFilters`, views, sorts) and the page year.
4. Do not re-plan while a refresh runs. Re-plan after it ends if a resize came during it.
5. Do not re-plan on a height-only change (a phone's address bar hides and shows on scroll).

### Not in this part

The empty margin inside the map tile and a narrower lone hero map (TAA0111 at 1440 px) stay in the backlog: they need
the owner's look at screenshots.

### Verification

The updated `audit_pa01_races.py` against a local app (`--mode auto` on FOM106F and on one map-only dataset).
Browser smoke: a map-only dataset (move the year, reload, the year stays; the URL loses `y` on the latest year);
`TUR105E_localitate` resized from 1440 px to 1024 px and 360 px and back (the plan changes, no data request in the
network tab, no console error, the page year stays).

## For all parts

- Do NOT run the full suite. Run the new tests and the frontend test files listed in the orchestrator's prompt.
- Do not change `dashboard_composer.py`, `chart_selector`, the static engine or v1 (`explore-app.js`).
  The static site needs no build change: the files are in `app/static/`.
- Report what you measured and what you assumed. Stop and ask if a step would change a spec, an ADR, an invariant,
  or a file outside `app/static/` and `tests/`.
- Add the activity log entry and update the three backlog items.
