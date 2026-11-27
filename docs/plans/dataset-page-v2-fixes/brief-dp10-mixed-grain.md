# DP-10 — One band set per tile; one periodicity in insights and trends (brief)

Opus, 2026-11-27, from two backlog items: "P2 — Pyramid and bar tiles over overlapping bands (CH-08)" and
"P2 — Insights and `detect_trends` on one periodicity (CH-05 remainder)". Both are the same fault: one axis or one
series mixes grains that the source publishes side by side. Two parts, one commit each.

Work in a worktree. Commit only your own files, with explicit paths. Do not deploy, do not rebuild a profile table in
the live DB, and do not change the live corpus.

## Background (measured on generation 24871b06)

- `dimension_structure` has no verified levels for these dimensions, so `_level_filter`
  (`app/services/dashboard_composer.py` about line 187) returns `None` and the tile keeps every option:
  - **AMG130M** (ILO unemployed, monthly): AGE `15 - 24 ani`, `15 - 74 ani`, `25 - 74 ani`. The `population_pyramid`
    tile (`group_by` AGE, SEX, TIME_PERIOD) draws the spanning band `15 - 74` next to its two parts.
  - **AMG155F** (activity rate): AGE `15 - 24`, `25 - 34`, `35 - 54`, `25 - 54`, `55 - 64`, `15 - 64`, `15 ani si peste`.
    REF_AREA mixes macroregions and regions; the `horizontal_bar` tile ranks them together.
- `aggregation_policy._axis_checks` (about line 808) flags such an axis with `mixed_grain_on_axis`, and
  `dashboard-v2.js` `sliceBadge` (about line 1331) shows a badge. The badge discloses; it does not fix the tile.
- `time_granularity` (composer, about line 276) picks one periodicity when TIME_PERIOD mixes `2023`, `2023-Q1` and
  `2023-01` (annual wins with at least `MIN_GRANULARITY_POINTS` = 3 points). `_build_slice(..., time_gran=...)`
  applies it, on an axis and in the latest-period pin. The composer passes it (about line 1101); **insights does not**:
  `insights.py` calls `_build_slice` at about lines 224 (headline), 411 (ranking) and 491 (`_latest_by_option`)
  without `time_gran`.
- Example, LMV102E (job vacancies; TIME_PERIOD holds `2018`, `2018-Q1` … `2026-Q2`): the tiles show annual data
  ("annual", omitted "quarterly"), but the headline is `2026-Q2` = 26,461, its sparkline alternates years and quarters,
  and "overall" −56.3% compares the 2018 annual value with the 2026-Q2 quarter.
- `detect_trends.py` `process_dataset` (about line 96) sums every row per TIME_PERIOD, then adds the totals per year
  (`_extract_year`), so a year with an annual row and four quarters counts five times. Example: AMG155F's trend
  sentence says "Schimbare de tendință în 2026"; 2026 holds only quarters, so its "year" is much smaller.
- The static site records insights and compositions from the API at build time (`scripts/build-static.py`). The static
  engine (`app/static/js/engine/`) does not compute insights, trends or compositions. It does compute the policy of a
  `/data` request (`engine/policy.js`, `mixed_grain_on_axis` at about line 244).

## Part 1 — one band set on pyramid and bar tiles (composer)

Python stays the source of truth. The change is in the composer, so **the composer's output changes** (the tile
filters). The reason: the tile request must carry the restriction, so that `/data`, the static site (it records the
composition) and the policy see the same selection. Do not add a frontend rule.

1. Add `_axis_band_filter(dim, effective) -> list[str] | None` in `dashboard_composer.py`. It returns filter values
   for one set of non-overlapping options, or `None`:
   - **Age** (`dim_type == 'age'`): read `parsed.age_min` / `age_max` (the parser that `ap.age_ranges_overlap` uses).
     If any present option has neither, return `None`. If no two options overlap, return `None` (nothing to restrict).
     Else pick the largest set of pairwise disjoint ranges (sort by `age_max`, take each range that starts after the
     last kept end). On a tie in count, prefer the set that covers more years. Expected: AMG130M →
     `15 - 24`, `25 - 74`; AMG155F → `15 - 24`, `25 - 34`, `35 - 54`, `55 - 64`.
   - **Geo** (`dim_type == 'geo'`): read `parsed.geo_level`, ignore `national` (a Total). With two or more levels,
     keep the finest level present (order: macroregion, region, county, locality), if it has at least 2 members.
     Expected: AMG155F → the 8 regions.
   - Keep only values that the parquet holds (as `_level_filter` does). Return `None` if fewer than 2 remain.
2. In `_build_slice`, use it only when all of these are true:
   - the dimension is on an axis role (`x_axis`, `series`, `facet`) of the tile;
   - the chart type is `population_pyramid`, `bar`, `horizontal_bar`, `stacked_bar` or `grouped_bar` (check the
     names in `chart_selector`; a bar stacks or ranks the options, so overlap misleads);
   - `_level_filter` returned `None` (a verified level always wins);
   - the user did not choose a level (`levels`).
   Line, area and small-multiple tiles keep every option: each line is its own published series, and the badge stays.
3. Disclose the restriction the way levels are disclosed. Add `chart['band_set'] = {'column', 'kept', 'omitted'}`.
   In `dashboard-v2.js`, show a small badge "Grupe fără suprapunere" / "Non-overlapping groups" with the omitted
   labels in the tooltip. Add RO/EN strings to both `ui` blocks.
4. Never use the band set to sum. Insights, the KPI, `data_query` and the tools are unchanged. A disjoint set is not
   a verified partition of the domain.

*Open for the owner:* AMG155F's pyramid shows an activity rate and pins REF_AREA to one macroregion (arbitrary pin).
A pyramid of rates may be the wrong chart. That is `chart_selector` scope, not this brief: report it, do not change it.

### Tests (synthetic, `tests/test_dp10_band_set.py`)

- `_axis_band_filter` on synthetic dims: the AMG130M and AMG155F age option lists above; disjoint bands → `None`;
  one option without a parsed range → `None`; macroregions + regions + `TOTAL` → the regions; one level → `None`;
  a value missing from the parquet is dropped.
- `compose_dashboard` on a small synthetic dataset (pattern: `tests/test_audit_composer_pkg.py`): the pyramid and
  bar tiles get the band filter and `band_set`; a line tile on the same dimension does not; a verified structure
  level (`_level_filter`) wins over the band set.
- Policy: a `/data` request with the restricted filter has no `mixed_grain_on_axis` warning; the unrestricted one
  keeps it (Python `aggregation_policy`).

## Part 2 — one periodicity in insights and in `detect_trends`

### 2a. Insights

1. In `compute_insights`, compute `time_gran = time_granularity(time_dim, actual_values)` once and pass
   `time_gran=time_gran` to the three `_build_slice` calls (headline, ranking, `_latest_by_option`). The composer and
   insights then use the same function on the same values, so the KPI's latest period agrees with the tiles' pin.
2. Nothing else changes in the change rules (`ap.compute_change`, series breaks, the source-total gate). They now see
   one periodicity.
3. Add the periodicity to the `latest` KPI's provenance (`granularity`, `granularity_omitted`), so that the page and
   the tools can say "anual; există și date trimestriale". Show it in the KPI card's tooltip, if the card has one.
   Do not change the KPI layout.

*Open for the owner:* annual wins, so LMV102E's headline becomes 2025, not 2026-Q2. The finest latest period is newer.
Default: the same pick as the tiles (one rule, and the tiles and the KPI agree). The backlog item "P3 — Periodicity
switch on the dataset page" is where a user would choose.

### 2b. `detect_trends.py`

1. In `process_dataset`, before the year aggregation, classify each TIME_PERIOD as annual, quarterly or monthly
   (the same formats as the composer's `_ANNUAL_RE`, `_QUARTER_RE`, `_MONTH_RE`). Keep one periodicity with the same
   rule as `time_granularity`. To keep one rule, move the choice into a small pure function in
   `dashboard_composer.py` (for example `pick_granularity(counts: dict) -> str | None`), call it from
   `time_granularity` (no behaviour change; its tests must pass unchanged) and from `detect_trends.py`.
   Check that `detect_trends.py` can import `app.services.dashboard_composer` from the repo root without side effects
   (no DB connection at import). If it cannot, stop and ask.
2. A year from sub-annual rows needs all its periods. With a sub-annual pick, aggregate by year only the years that
   have all 4 quarters or all 12 months. Leave out an incomplete last year, and record that in a log line.
3. The legacy branch (`*_nom_id` parquets joined to `dimension_options_parsed`): restrict to the same periodicity with
   the parsed `month` / `quarter` columns (check the column names in the table). If the table cannot tell, keep
   today's behaviour and log the code.
4. Do not change what the script writes (the `dataset_trends` columns). Do not run it against `data/corpus`. The
   corrected rows reach the served generation at the next refresh (`--matrix` runs or a full profile run, by the owner).

*Found, not in this brief:* `process_dataset` sums every row of the parquet per period, Totals and their parts
together, so the level of the series is wrong even with one periodicity. The direction and breakpoints are relative,
so they are less affected. Report it; add a backlog line ("detect_trends sums across all dimensions").

### Tests (synthetic)

- `tests/test_dp10_insights_periodicity.py`, a small temporary parquet + DuckDB (pattern:
  `tests/test_dp06_latest_by_option.py`): TIME_PERIOD `2021`…`2025` plus `2021-Q1`…`2026-Q2`. The `latest` KPI is
  `2025`; `yoy` compares 2025 with 2024; `overall` starts at 2021; the sparkline holds only years; provenance names
  `annual` and omits `quarterly`. A dataset with one periodicity gives the same KPIs as before (compare with the
  current output). Only quarters (no annual rows) → quarterly KPIs, as now.
- `tests/test_dp10_detect_trends.py`, on a temporary parquet passed to `process_dataset`: annual + quarterly rows of
  the same values → the same `trend_direction`, `breakpoint_years` and max/min years as annual rows alone; a last year
  with 2 quarters only does not produce a breakpoint; monthly only → unchanged from today.
- `tests/test_audit_composer_pkg.py` (the existing `time_granularity` tests) must pass unchanged after the refactor.

## Verification

- Run only the new test files, `tests/test_audit_composer_pkg.py`, `tests/test_dp06_latest_by_option.py`, the insights
  test files (search `tests/` for `compute_insights`) and `tests/test_static_parity.py` (the composition change must not
  break the static API parity; it runs on synthetic corpora and skips without Node). Use `-m "not slow"`. Do NOT run the
  full suite.
- Chart-selector eval (dev MCP `tempo_eval_chart_selector`): Part 1 changes tile filters, not chart types, so expect no
  diff. Explain any diff. Do not rebuild a baseline.
- Browser smoke, console and network tabs, at 1440 px and 360 px:
  - `AMG130M`: the pyramid shows `15 - 24` and `25 - 74` only, with the new badge; the line tile is unchanged.
  - `AMG155F`: the pyramid shows the four disjoint bands; the bar ranks the 8 regions only, with no macroregion.
  - `LMV102E`: the headline period is 2025 and agrees with the tiles; no quarter in the sparkline.
  - `PPA103A`, and an ordinary annual dataset (nothing changes).
- Report the number of composed datasets whose tiles get a band set (run the composer read-only over the served codes,
  or a sample of 300, and say which). Report what you measured and what you assumed.
- Stop and ask if a step would change a spec, an ADR, an invariant, the aggregation policy's rules, the static engine
  (`app/static/js/engine/`), or a file outside `app/services/dashboard_composer.py`, `app/services/insights.py`,
  `detect_trends.py`, `app/static/js/dashboard-v2.js` and `tests/`.
