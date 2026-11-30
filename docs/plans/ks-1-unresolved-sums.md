# KS-1 — Do not serve a sum that INS's own total cannot confirm (brief)

Written by Opus (coordinator ins-local-2911), 2026-11-30. **For a Sonnet session on the Mac.** Source: the site
audit [reports/site-audit-2026-11-29.md](../reports/site-audit-2026-11-29.md) §1.2, and FIX-02
([fixes/02-statistical-semantics.md](../fixes/02-statistical-semantics.md)).

## Why

At least 9 live headline KPIs add a total to its own parts, or add different things together:

| Dataset | Shown | What it adds |
|---|---|---|
| LOC108C_numar | 12,574 | "Locuintele totale din cladirile rezidentiale" 6,287 + its two parts |
| LOC108C/D/E (both units) | same shape | same |
| AMG1010_trimestrial_mii_persoane | 27,071 | active + employed + unemployed + inactive (employed + unemployed = active) |
| SAN107A | 3,480,261 | ambulances + persons assisted + persons transported |
| SAN108A_litri | 412,573 | blood collected + blood transfused |
| PMI114C_mii_tone_gg (probable) | 52,876 | different greenhouse gases, no CO2 equivalents |

All of them have the same two facts (local corpus 82da1042, `kpi_total_checks`):

- the summed dimension's verification is `profile_flat` (the profiler found no hierarchy; that proves nothing);
- `kpi_total_checks.status = 'unresolved'`, reason `no_total_option:<DIM>`. INS publishes no "Total" option for
  that dimension, so `check-kpi-totals.py` had nothing to compare with.

The policy refuses a sum only on `mismatch` (`_source_total_mismatch`, `aggregation_policy.py`). An `unresolved`
check falls through, and the weak sum is served as the dataset's total. 385 KPIs are `unresolved`; 346 of them
for `no_total_option` on a category dimension.

## Decision (Opus; the owner may overrule at review)

**INS publishing no Total for a dimension is evidence that the dimension is not additive.** The policy refuses
to sum a dimension when all of these hold:

1. the dataset's check is `unresolved` with reason `no_total_option:<DIM>`, and the KPI sums `<DIM>`;
2. that dimension's verification is weak (`profile_flat`, `metadata`, `label`, `unverified`), so neither
   `dimension_structure` (verified) nor a curated entry vouches for it.

The result is `unavailable` with a new reason code, `no_source_total` (RO/EN text in the same place as the
other reason texts). The KPI then disappears and the page says why, as for `mismatch` today. Every consumer of the
policy follows: dataset page, headlines, place profiles, Ask/MCP tools, and the static engine.

An allow-list keeps the sums that are right: a dimension that a person checked as a disjoint partition goes into
a curated file (extend `app/data/curated_totals.json`'s schema with an `additive` list, or add a sibling file;
choose the smaller change). Do **not** fill it in bulk. Add only entries you checked from the option list
and the values, with a one-line reason each.

## Steps

1. **Measure first, change nothing.** For the 385 `unresolved` rows, list: code, reason, summed dimension, its
   options (labels, max 8), the KPI value. Classify a random sample of 40 by hand: "wrong sum" / "right sum" /
   "unclear". Write it to `docs/reports/ks-1-unresolved.md`. Put the counts in the report.
2. Implement the rule in `aggregation_policy.py`, next to `_source_total_mismatch`. Mirror it in
   `app/static/js/engine/policy.js`. Check that the static policy JSON carries the check's `reason`; add it if not.
3. Add allow-list entries only for the "right sum" cases of step 1 that you verified.
4. `SAN110A/B/C` (the data holds only the "din total: cazuri noi" rows; the check says `match`): investigate only.
   Report what you find, and do not change it.

## Tests (synthetic only)

- `tests/`: an `unresolved` + `profile_flat` dimension → `unavailable`, `no_source_total`. The same dimension in
  the allow-list → `valid_total`. A `verified` dimension with `unresolved` → unchanged. A `mismatch` → unchanged.
  `status` `match` → unchanged.
- Python ↔ JS parity: extend the policy parity fixtures (`tools/static-engine/parity.mjs`,
  `tests/test_static_parity.py`) with the new case.
- Run `python -m pytest tests -q -m "not slow"`. Run the chart-selector eval (`tempo_eval_chart_selector`)
  and the offline Ask replay (`scripts/eval-ask-tasks.py`; no model calls). Explain every changed result; do not
  rebuild a baseline without that explanation. The coordinator runs the full suite before the merge.

## Out of scope

- The home-page change badges (audit §1.3) and the CSV exports (§1.4): separate briefs.
- Running `check-kpi-totals.py check` or anything else that calls TEMPO. Use the stored `kpi_total_checks`.
- Writing to `data/corpus/metadata.duckdb`. Read it read-only.
- Deploying. The change goes live with a promotion or a static upload that the owner approves.

## Stop and ask the coordinator

- When step 1 shows more than a third of the sample as "right sum": the rule may be too broad. Report the counts
  before step 2.
- Before you change the `kpi_total_checks` schema, the generation manifest, or a reason code that already exists.

Work in a worktree on the branch `fix/ks-1-unresolved-sums`.

## Report

The files changed, the test counts, the step 1 counts (how many KPIs disappear, by dataset family), the eval
diffs, and the allow-list entries with their reasons. Write the activity entry and any backlog items in the branch.
