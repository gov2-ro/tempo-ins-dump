# DP-05 — Dataset page v2: layout by content size, one year control, map zoom (brief)

Owner request, 2026-11-27, with a screenshot of `dataset-v2.html?code=TUR105E_localitate` (layout
`hero_2side`: map as hero, county ranking and small multiples on the right):

- The map tile is stretched to the height of the right column (a 42-bar ranking plus 18 small multiples). The map
  floats in the middle of empty space, and its year slider sits about 1,000 px below the map.
- The 18 small multiples are squeezed into a narrow side column.
- The map can be zoomed far in and far out.
- The owner asks: anticipate the width and height of elements; long bar charts horizontal; many small multiples
  full width; one year control for all the charts it affects, always visible with them.

Work in a worktree. Commit only your own files. Do not deploy, and do not change the live corpus.

## Current state

- `app/services/dashboard_composer.py` (about line 1222) picks the layout from the number of tiles only
  (`LAYOUTS`, `LAYOUTS_WIDE`, `WIDE_CHARTS`). It knows nothing about the size of a tile's content.
- `app/static/css/dashboard-v2.css` lines 115–160: grid areas per layout. `hero_2side` sets
  `grid-template-rows: 1fr 1fr`, and grid items stretch, so the hero takes the height of both side tiles.
- `app/static/js/chart-geo.js` about line 284: `roam: true`, with no `scaleLimit`.
- `app/static/js/dashboard-v2.js` about lines 926–1000: a year slider with play per tile ("tile-local change").

## Part 1 — size-aware layout (frontend)

Decide in the frontend, after the data of each tile is known. Do not change the composer's slot choice. A frontend
rule keeps the static site and the API in step without a parity change.

1. Estimate each tile's natural height before it renders:
   - horizontal bars: categories × row height (about 14 px) + axis and header;
   - small multiples: rows × panel height, where rows = ceil(panels / columns);
   - map: tile width ÷ the map's aspect ratio (Romania is about 1.45 : 1), + legend and controls;
   - line, column and other charts: their current fixed height.
2. Rules, in this order:
   - Small multiples with more than 6 panels get a full-width row, with 3–6 columns depending on the width.
   - A side tile whose natural height is more than 1.5 × the hero's natural height moves to a full-width row
     under the hero. The hero then takes the full width, or pairs with the remaining side tile.
   - No tile stretches to fill a row: `align-self: start` (or `grid-template-rows: auto`) on the grid items.
     A map keeps its own aspect ratio and is never taller than its natural height.
3. Bars: a ranking or bar chart with more than about 12 categories, or with long labels, is horizontal. Check
   what `chart_selector` already decides (the screenshot's ranking is already "Bare orizontale") and only fill the
   gaps; report any case that the selector decides otherwise.
4. Keep the layout at 360 px: one column, the same order as now.

## Part 2 — one year control per page

1. One page-level year control (slider + play) replaces the per-tile sliders. It drives every tile that is pinned to
   one period (map, ranking, bars of one year). A line or small-multiples tile shows the chosen year as a vertical
   marker line and does not change otherwise.
2. The control is sticky: it stays visible at the top of the chart grid while any of the tiles it drives is on
   screen (`position: sticky` inside the grid section). It shows the year large, as the map does now ("2025").
3. A tile whose periods differ from the page control (other years, or another grain) keeps its own control, and says so.
4. Keep the year in the URL if the page already keeps tile state there; do not add a new URL format otherwise.
   Report what you found.

## Part 3 — map zoom limits

`roam: true` with `scaleLimit: { min: 0.8, max: 6 }` (check that Bucharest and Ilfov stay clickable at the
maximum zoom). Add a small "reset" button when the map is zoomed or moved. Do the same in v1 only if v1 uses the
same `chart-geo.js` code path; do not change v1 otherwise.

## Verification

- `python -m pytest tests -q` (or the frontend files listed in the orchestrator's prompt) and the chart-selector eval
  (dev MCP `tempo_eval_chart_selector`) if Part 1 step 3 touches the selector. Explain every diff.
- Browser smoke, console and network tabs, at 1440 px, 1024 px and 360 px, with screenshots before and after:
  - `TUR105E_localitate` (the owner's screenshot);
  - a dataset with a map and few categories;
  - `CLV104A_litri_alcool_pur_100` (one series, no map);
  - a monthly dataset;
  - a dataset with a heatmap (`WIDE_CHARTS`).
- Report what you measured (tile heights before and after, the empty area of the hero) and what you assumed.
  Stop and ask if a step would change a spec, an ADR, an invariant, the composer's output, the static engine or a
  file outside `app/static/` and tests.
