# DP-02 — Dataset page v2: filters in the table header (brief)

Owner request, 2026-11-27: put the table filters on top of each column, not in a bar above the table.
DP-01 Part 4 (commit 8ebe761) built the filter bar. This brief moves the filters into the table header.
The filter logic stays the same.

Work in a worktree. Commit only your own files. Do not deploy, and do not change the live corpus.

## Current state

- `app/static/js/dashboard-v2.js` `renderTable()` (about line 1733) and `buildTableFilters()` (about line 1822).
- The bar `#dbv2-table-filters` (`app/static/dataset-v2.html:76`) holds one `<details>` per dimension column,
  a "De la / Până la" period range, and "Șterge filtrele".
- Styles: `app/static/css/dashboard-v2.css` lines 827–835.
- `renderTable()` replaces `wrap.innerHTML` on each redraw. A filter control inside `<thead>` would be destroyed
  on each change. Keep the header controls alive across redraws: render `<thead>` once per loaded dataset and
  replace only `<tbody>` (and the sort arrows) on a redraw.

## What to build

1. A second header row under the column names. One cell per column:
   - **Dimension column (2 or more distinct values):** a compact button that shows "Toate" or "N selectate".
     The button opens a popover with a search box (when the column has more than 8 values), "Toate / Niciuna"
     links, and the checkbox list. The popover closes on Escape and on a click outside it.
   - **Time column:** two compact selects, "de la" and "până la" (the current range logic).
   - **Value column (`OBS_VALUE`):** min and max number inputs. Empty means no bound. A row with a null value
     fails any bound.
   - **Column with one distinct value:** an empty cell.
2. A column with an active filter shows it: an accent border on its control and a dot or bold in the header.
3. Keep "N din M rânduri" and the reset button ("Șterge filtrele"). Put the reset button next to the row count.
4. A click on a filter control must not sort the column. Only a click on the column name sorts.
5. Remove the bar `#dbv2-table-filters` and its CSS when the header row works.
6. The header stays visible when the table scrolls (`position: sticky` on both header rows), if the wrapper
   scrolls. Check this on the example page.
7. Mobile, 360 px: the table scrolls sideways; the popover stays inside the viewport.
8. Keep the tooltip text `tableFilterTip` (downloads export the selection, not the table filter). Add RO/EN
   strings for any new text in both `ui` blocks.

Do not change the data request, `TABLE_ROW_CAP`, the downloads, or v1.

## Verification

- `python -m pytest tests -q`.
- Browser smoke, console and network tabs:
  - `dataset-v2.html?code=CLV104A_litri_alcool_pur_100` (one dimension, two options).
  - a monthly dataset like the screenshot (columns "Categorii de persoane", "Luni", "Ani"): combine filters,
    sort, then change a filter; the sort stays.
  - a dataset whose dimension has more than 50 values (search box).
  - 360 px width.
- Report what you measured and what you assumed. Stop and ask if a step would change a spec, an ADR, an
  invariant or a file outside `app/static/`.

## Not in this brief

The click on a value cell that opens a share card (backlog "P3 — Share one number"). It needs the card contents
first. The header layout must leave the value cells free for that click: no click handler on `<td>` now.
