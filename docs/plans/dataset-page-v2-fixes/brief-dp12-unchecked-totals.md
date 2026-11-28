# DP-12: unchecked summed totals (2026-11-28)

The owner decided: a summed KPI that was never compared with the INS Total cell shows its value with a caveat note.
It is no longer hidden. A sum that INS contradicts (`source_total_mismatch`) stays hidden. Do not push or deploy.

## Part A: show the sum with a caveat (ins-local-2711-2)

- Today `dataset_meta.source_total_gate` returns `source_total_unchecked`, and insights suppress the `latest` KPI
  ("Total indisponibil: totalul nu a fost verificat cu INS").
- New rule: for `source_total_unchecked`, insights publish the summed value and attach a caveat. Suggested text:
  RO "Sumă calculată de noi; nu am comparat-o încă cu totalul publicat de INS." EN "Our sum; not yet compared
  with the total that INS publishes." `no_source_total` (INS publishes no Total option): same treatment, with a
  text that says INS publishes no total. `source_total_mismatch`: unchanged (hidden).
- Find every consumer of these reasons and decide per consumer: insights KPIs, composer tiles, `/data` (REST),
  the tools (`services/tools/query.py`, `query.total_unchecked`, which Ask and the public MCP use), and the static
  engine `app/static/js/engine/policy.js`. The page and the static engine must agree (parity tests). For the
  tools, keep the value and the warning code. Report any consumer where you think "hide" must stay.
- The share card (`/number.html`) shows raw cells only, so it should not change. Check it.
- Tests: numerical tests on a small fixture for each state (match, unchecked, no total, mismatch).

## Part B: the checker on pinned locality dimensions (ins-local-2711-3)

- `scripts/check-kpi-totals.py` returns `unresolved: pin_not_single:<col>` for 10 datasets
  (for example `SOM101E_anual_localitate`, `SOM101E_lunar_localitate`, with `REF_AREA_2`). The KPI sums over the
  counties and keeps the locality dimension at its total, but the checker finds no single value to pin.
- Find why the KPI has no single filter for that column. Pin it to the option that INS uses for the total
  (the locality "Total" option, or the curated total) when that is what the KPI summed. Do not guess: if the
  KPI's own rows do not match one INS option, keep it unresolved and report it.
- Synthetic test for the new case. Then re-run the checker for those 10 codes only, against TEMPO, and load the
  result into `data/corpus/metadata.duckdb` (`kpi_total_checks`). The owner approved this re-run (2026-11-28).
  Before the write: copy the DB to `data/_archive/` (or the scratchpad), and report if the dev server holds a lock.
  Do not stop a server you did not start; ask me.
- Report the before/after status per code, with our sum and the INS value.

## Checks

- `python -m pytest tests -q -m "not slow"` passes; do not run a full suite (the orchestrator runs it).
- Commit only your files, on `fix/dp12-a` / `fix/dp12-b`. Send the branch head to ins-local-2711.
