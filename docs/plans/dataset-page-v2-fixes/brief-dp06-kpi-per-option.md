# DP-06 — KPI per option when a dimension has no total (brief)

Owner request, 2026-11-27 (backlog "P2 — KPI per option when a dimension has no total"). Example:
`dataset-v2.html?code=TUR105E_localitate`. The KPI row shows "Total indisponibil: doar o selecție parțială, nu
totalul".

Work in a worktree. Commit only your own files. Do not deploy, and do not change the live corpus.

## The cause (verified 2026-11-27)

- `TYPE` has 18 accommodation types, `dim_type='indicator'`, and no total option. `dimension_structure` has
  `confidence='flat'` and `additive` NULL for it.
- `app/services/insights.py` (about lines 180–215) builds the "latest" series slice. The policy pins `TYPE` to one
  option (`treatment == 'pinned_value'`), so the code suppresses the headline with `reason='arbitrary_pin'`. This is
  correct: one type is not the dataset's total.

## What to build

When the only reason for the suppression is **exactly one** pinned dimension, show the latest value per option of
that dimension instead of one total.

1. **Backend (`insights.py`):** after the `arbitrary_pin` suppression, and only when `pinned_context` has exactly
   one dimension `D`, and `D` has from 2 to 40 options in the data:
   - Build a slice grouped by time and `D` (D becomes an axis, so nothing is summed across D's options). Run it
     through `spec_decision` and `_fetch_slice` like the other slices: the other dimensions are handled by the same
     policy (totals, levels, refusals). If the decision refuses, add nothing; the suppression stays as it is.
   - Take the dataset's latest period that has values. For each option with a value in that period: label, value.
   - Sort by value, descending. Keep the top 10; count the rest.
   - Add one KPI: `{"key": "latest_by_option", "label": …, "dimension": D column, "dimension_label": …,
     "period": …, "unit": …, "items": [{"value_code", "label", "value"}], "more": N, "provenance": …}`. Use the
     same provenance shape as the "latest" KPI.
   - Keep the `suppressed` entry for `latest` (the reason stays true). Do not add the per-option KPI when two or more
     dimensions are pinned (CON111D stays refused).
   - Non-additive measures are fine: nothing is summed across D. The other dimensions follow the policy's decision.
2. **Frontend (`app/static/js/dashboard-v2.js`, `renderInsights`):** when a `latest_by_option` KPI is present,
   render it in place of the "Total indisponibil" card:
   - Label: "Ultima valoare, pe {dimension_label}" (EN: "Latest value, by {dimension_label}"), then the period and unit.
   - One compact line per item: label and value, with a thin bar scaled to the largest value. The top 10, then
     "+N altele" (EN "+N more").
   - A click on an item sets that option as the page filter for D (the page's existing filter mechanism), if the
     page already has a filter control for D. Otherwise no click.
   - Under the list, one muted line: "INS nu publică un total pentru această dimensiune." (EN: "INS publishes no
     total for this dimension.")
   - The card may take two KPI columns of width. At 360 px it takes the full width.
3. **Static site:** insights are recorded from the Python app at build time (`static-api.js`,
   `rec/insights/{code}.{lang}.json.gz`), so the static site picks the change up with the next build. Check that
   `scripts/build-static.py` records the whole insights object (no field whitelist). If it filters fields, stop and ask.
4. RO/EN strings in both `ui` blocks and in Python where the label is built (follow how the other KPI labels are made).

## Tests

- Python, on a small synthetic DuckDB/parquet fixture (look at the existing insights tests for the pattern):
  - one flat indicator dimension with no total → `latest_by_option` with the right latest values, sorted, top 10 and
    `more` correct for 12 options;
  - two pinned dimensions → no `latest_by_option`, suppression unchanged;
  - a dimension with a total option → the normal "latest" KPI, no `latest_by_option`;
  - an option with no value in the latest period is left out.
- The full test suite is run by the orchestrator. Run your new tests and the insights/frontend test files.

## Verification

- Browser smoke (console and network): `TUR105E_localitate`, `CON111D` (two pins), `CLV104A_litri_alcool_pur_100`
  (curated total: the normal KPI), one ordinary dataset with a total, 360 px.
- Report what you measured and what you assumed. Stop and ask if a step would change a spec, an ADR, an invariant,
  the aggregation policy, the static engine or a file outside `app/services/insights.py`, `app/static/` and `tests/`.
