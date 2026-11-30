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

Since DP-12 A (owner decision, 2026-11-28), `dataset_meta.source_total_gate` already gives these KPIs the reason
`no_source_total`, and `withholds_source_total` serves them with that reason as a caveat. Only
`source_total_mismatch` is withheld.

**Correction (2026-11-30).** The first version of this brief missed DP-12 A. Step 1 (report
`docs/reports/ks-1-unresolved.md`) found: 331 KPIs served with `no_source_total` on a weak dimension; a random
sample of 40 gave 26 wrong sums, 5 right, 9 unclear.

## Decision (owner, 2026-11-30; it reverses DP-12 A for `no_source_total` only)

1. **`no_source_total` is withheld**, like `source_total_mismatch`, in every consumer that
   `withholds_source_total` drives: insights, `/data`, the composer, the Ask/MCP tools, the static engine. The
   reason code and its RO/EN texts stay; only the treatment changes from caveat to withheld.
2. **`source_total_unchecked` keeps the caveat** (DP-12 A stands for it).
3. **A hand-checked allow-list** keeps the right sums: one entry per (dataset or parent code, dimension), each with
   a one-line reason. Sonnet proposes entries; the coordinator reviews each one before the merge. Start with the 5
   right sums of the sample and the `REF_AREA` cases where the counties or regions add up to the national figure,
   each checked from its option list and values. Do not fill the list in bulk.
4. SAN110A/B/C: no change in KS-1 (backlog item).

## Steps

1. **Done:** step 1 measurement, `docs/reports/ks-1-unresolved.md` (branch head 0f2cd20).
2. Change `dataset_meta.withholds_source_total` so that it also withholds `no_source_total`, unless the
   (code, dimension) is on the allow-list. Keep one function deciding for every consumer. Mirror it in
   `app/static/js/engine/policy.js`; check that the static policy JSON carries what the JS needs (the reason and
   the allow-list match), and add it if not.
3. The allow-list: a small file in `app/data/` (or an `additive` section in `curated_totals.json`; choose the
   smaller change), validated at load like `curated_totals.json`. Add a `corpus` test that each entry's code and
   dimension exist. Give each entry its reason and the evidence you checked.
4. Update what assumed the DP-12 A treatment: `test_dp12_unchecked_totals`, `test_fix02c_source_gate`,
   `test_hz5_refresh`, `test_at01_query`, `test_static_parity`, Ask task X13 (AGR103A_judete) and its baseline
   line, and `docs/CURRENT_STATE.md`. Change an assertion only where the owner decision above requires it.
5. Check the user-facing texts: a withheld `no_source_total` must read as "INS publishes no total for this
   breakdown", not as an error. Use the existing RO/EN texts where they fit.

## Tests (synthetic only)

- `no_source_total` on a weak dimension → withheld everywhere (insights, `/data`, Ask/MCP tool status).
- The same (code, dimension) on the allow-list → served, with no caveat.
- `source_total_unchecked` → still served with the caveat. `source_total_mismatch` → still withheld. `match` →
  unchanged.
- Python ↔ JS parity: extend the policy parity fixtures (`tools/static-engine/parity.mjs`,
  `tests/test_static_parity.py`) with the withheld case and the allow-listed case.
- Run `python -m pytest tests -q -m "not slow"`. Run the chart-selector eval (`tempo_eval_chart_selector`)
  and the offline Ask replay (`scripts/eval-ask-tasks.py`; no model calls). Explain every changed result; do not
  rebuild a baseline without that explanation. The coordinator runs the full suite before the merge.

## Out of scope

- The home-page change badges (audit §1.3) and the CSV exports (§1.4): separate briefs.
- Running `check-kpi-totals.py check` or anything else that calls TEMPO. Use the stored `kpi_total_checks`.
- Writing to `data/corpus/metadata.duckdb`. Read it read-only.
- Deploying. The change goes live with a promotion or a static upload that the owner approves.

## Stop and ask the coordinator

- Before you change the `kpi_total_checks` schema or the generation manifest.
- When an eval or a test shows a change outside the `no_source_total` KPIs.

Work in a worktree on the branch `fix/ks-1-unresolved-sums`.

## Report

The files changed, the test counts, the step 1 counts (how many KPIs disappear, by dataset family), the eval
diffs, the allow-list entries with their reasons and evidence, and the final count of withheld KPIs. Write the activity entry and any backlog items in the branch.
