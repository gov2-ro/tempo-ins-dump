# DP-07 — Series breaks on the dataset page; old `_judet` links (brief)

Opus, 2026-11-27, from the backlog ("Dataset charts across a series break"; "Redirect old
`/dataset-v2.html?code=X_judet` links"). The owner asked for backlog work to continue without questions.

Work in a worktree. Commit only your own files. Do not deploy, and do not change the live corpus.

## Background

- Curated `series_break` notes live in `app/data/dataset_notes.json`. `data.between` is
  `[last old year, first new year]`; an optional `data.first_month` says when the new basis starts inside the
  first new year for monthly and quarterly periods. Examples: `POP105A-census-break` (2021 | 2022) and
  `leu-redenomination-2005` (2004 | 2005, `first_month: 7`, 31 parent codes; a parent code covers its split children).
- `app/services/dataset_notes.py` `series_breaks()` returns the breaks inside a selection. The public notes reach the
  page in `/api/datasets/{code}` → `notes` (with `kind` and `data`).
- The share card already keeps to one side of a break: `NumberCore.sameSegment` in `app/static/js/number-core.js`.
  Reuse it in the browser; do not write a second rule.
- `app/services/insights.py` builds the change KPIs (`yoy`, `prev`, `overall`, about lines 270–300) from the headline
  series. Today they can compute a change across a break (for example −99.99% across the leu redenomination).

## Part 1 — insights: no change across a break

In `insights.py`, before a change KPI (`yoy`, `prev`, `overall`) is added: if a public `series_break` note of the
dataset lies between the two periods of the change (use `dataset_notes.series_breaks` with the two periods, and
respect `first_month` for sub-annual periods), do not add the KPI. Add a `suppressed` entry instead, with
`reason='series_break'` and the note id in `column` (or a new `note` field if `column` is wrong for it). The
frontend `reasonText` needs a RO/EN text for the new reason: "Seria are o ruptură între {a} și {b}; schimbarea
nu se calculează peste ea." Python is the source of truth for this rule.

Also, the trend sentence (`detect_trends` output shown as "Schimbări de tendință în …") must not report a trend change
that is only the break: if the break year is among the reported years, drop that year from the sentence.

## Part 2 — charts: mark the break

On time-axis charts of the dataset page (line, area, column over time, small multiples), draw a vertical dashed line
between the last old period and the first new one, labelled "ruptură" (EN "break"). Its tooltip is the note text.
Use the existing markLine mechanism in `app/static/js/chart-annotations.js` if it fits. Do not change the data.

## Part 3 — old `_judet` links

The served generation has no `*_judet` datasets any more (95 were removed; their counties come from the
`_localitate` sibling). An old link `dataset-v2.html?code=AGR101B_judet` shows an error today.

In `dashboard-v2.js`, when the dataset request answers 404 and the code ends with `_judet`:
1. try `{base}_localitate` (one `/api/datasets/{code}` request); if it exists, `location.replace` to it, keeping
   `lang` and the other query parameters except the filters (`f`), which may name columns that differ;
2. else try the parent (`{base}`, the code without the suffix); same rule;
3. else show the current error.
Show nothing during the probe that a user could click. Do the same in v1 (`explore-app.js`, `/?code=`) only if v1
has the same 404 path; report what you found. The static site answers the same API paths, so no build change.
Check that `scripts/build-static.py` and `app/routers/pages.py` list only served codes in the sitemap (they should);
report, and do not change them unless a removed code is listed.

## Tests

- Python, on synthetic fixtures: a change across a break is suppressed with `series_break`; a change on one side
  is kept; `first_month` puts 2005-Q2 on the old side and 2005-Q3 on the new side; a dataset without notes is unchanged.
  Notes come from a fixture list (`series_breaks(..., notes=[...])` or monkeypatch `dataset_notes.load`), not the
  real file.
- Node or Python-via-Node test for any new pure JS function.
- Do NOT run the full suite; run the new tests, the insights test files (search `tests/` for `insights`), the notes
  tests (`tests/test_dataset_notes.py`) and the frontend files listed in the orchestrator's prompt.

## Verification

- Browser smoke (console and network): `POP105A` (census break: change KPI between 2021 and 2022 suppressed if the
  latest change spans it; line with the break marker), `PPA103A` and `FOM107A` (leu break marker), an ordinary
  dataset (nothing changes), `dataset-v2.html?code=AGR101B_judet` (lands on `AGR101B_localitate`),
  a made-up `XYZ999A_judet` (the error), 360 px.
- Report what you measured and what you assumed. Stop and ask if a step would change a spec, an ADR, an invariant,
  the aggregation policy, the static engine, or a file outside `app/services/insights.py`,
  `app/services/dataset_notes.py` (read-only use preferred), `app/static/` and `tests/`.
