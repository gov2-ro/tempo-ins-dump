# DP-11: fixes from the owner's review (2026-11-28)

The owner tested the merged DP-02…DP-10 work on `localhost:8080`. Fix each item below in one worktree
(branch `fix/dp11`). Report the cause of each item before you change shared behaviour. Do not push or deploy.

## Items

1. **Map is empty with a monthly page period.** SOM101E, `t={"choropleth":{"y":"2021-09"}}`. The page year bar shows
   "Luna septembrie 2021", and the map tile ("doar date anuale") draws no fill. A tile that has only annual data must
   show the year of the selected month (2021), and say that it shows the year. Also check the reverse case.
2. **The year bar does not reach its end for annual tiles.** SOM101E with no `t=`: the bar runs 2010–2026, the
   thumb stops at 2025, and the bar continues past it. 2026 exists only in the monthly series. The bar range must be
   the periods that the following tiles can draw. The owner says the bar chart tile behaves correctly; compare.
3. **"Deschide setul de date" on `/number.html` must open the whole dataset**, without the `f=` filters of the cell.
4. **A distribution tile with one mark.** `/dataset/SOM101A_macroregiuni` with `f` = one category, one sex, one
   region: "Distribuție teritorială" (bubbles) draws one circle. A distribution tile that draws fewer than 2 marks
   after the page filters is useless: hide it, or let it ignore the filter on its own dimension (preferred: it
   shows all regions and highlights the filtered one). Pick one, and say why.
5. **Constant columns in the data table.** The UM column repeats "Numar persoane" on every row. When a column has
   one value in all rows, remove the column and put the value in the header of "Valoare", for example
   "Valoare (Numar persoane)". This applies to UM only; other constant dimensions stay (the filters need them).
6. **Published totals on the static site.** There is one site: the static build on DreamHost. Its engine
   (`app/static/js/engine/`) has no INS published-total cells (`published_totals` in the generation DB), so the
   published-totals hero tile and the Q2/Q3 recipe answers work only on the Python API. Make `scripts/build-static.py`
   record the published cells per dataset, and make the engine read them. Keep the parity tests
   (`tools/static-engine/parity.mjs`, `api-parity.mjs`) passing, and add a parity case for one published cell.
   If this needs a format decision, stop and report the design first.

## Checks

- `python -m pytest tests -q -m "not slow"` passes. Do not run a full suite while another one runs.
- Smoke SOM101E, SOM101A_macroregiuni, and one `/number.html` link in Playwright (console clean).
- Add an activity entry and close the matching backlog lines. Commit only your own files.
