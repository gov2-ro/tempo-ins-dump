# DP-03 — Share one number: the card page (brief)

Owner decisions, 2026-11-27 (backlog "P3 — Share one number"):

- The entry point is a click on a value cell in the data table of `dataset-v2.html` (the last column).
- A note above the table and a tooltip on the value cells tell the user.
- The card contents come in this order. Part A: the core fields and the dataset notes. Part B: the series context.
  The county rank and the share of the parent total come in a later brief.
- Basics first. The social preview (OG tags and image) comes later, with its own brief. Decision for that
  brief: a PHP file on DreamHost writes the tags, and the API draws the image in Python. Do not build it now.

Work in a worktree. Commit only your own files. Do not deploy, and do not change the live corpus.
Do DP-02 (header filters) first, or coordinate: both briefs change `renderTable()`.

## Scope rule: raw cells only

The table shows raw rows: one INS cell per row, with no aggregation. A raw cell is safe to share as it is.
This brief shares raw cells only. A summed value (a KPI or a grouped chart point) is out of scope.

## Part A — the click, the link and the card

### The link

`/number.html?code={CODE}&{COL}={value}&…&lang=ro|en`

- One parameter per dimension column, the time column included. Use the dimension columns from the
  dataset metadata (`dimensions[].dim_column_name`), not every column of the response. `OBS_VALUE` and
  any column that is not a dimension stay out.
- Each value is the raw stored value from the response row (not the display label), URL-encoded.
- Keep the parameter order of `metadata.dimensions`, so one cell always has one link.

### The click (`app/static/js/dashboard-v2.js`, `renderTable()`)

- A value cell (`OBS_VALUE`, not null) becomes a link (`<a>`) to the card. It opens in the same tab and
  stays a normal link (middle-click opens a new tab).
- Tooltip on each value cell: "Deschide fișa acestui număr: sursa, definiția și un link de partajat" (EN:
  "Open this number's card: source, definition and a link to share").
- A one-line note above the table, next to the row count: "Apăsați o valoare pentru a o partaja."
  (EN: "Click a value to share it.").
- Put the RO/EN strings in both `ui` blocks.

### The card (`app/static/number.html` + `app/static/js/number-page.js`)

Use `site-chrome.js` for the top bar, like the other standalone pages. Load the data with the calls that
already exist, so the static site works with no new endpoint and no parity change:

1. `GET /api/datasets/{code}` → title, dimensions, labels, notes, `ultima_actualizare`, parent.
2. `GET /api/datasets/{code}/data?filters={each dim: [value]}` → the cell.
3. `GET /api/health` → generation id (the static engine answers it from `build.json`).

Check the calls through `API`/the static engine, as `dashboard-v2.js` does, not with a raw `fetch`.

Show:

- **The value**, large, formatted as on the dataset page, with the unit (from the unit dimension, or from
  the dataset name in brackets for a split like `[Litri alcool pur (100%)]`).
- **The full label:** the dataset title, then one "dimension: option label" line per dimension, then the
  period.
- **"Valoare publicată de INS"** (EN: "Value published by INS"): every raw cell is one.
- **Definition:** `definitie` and `metodologie`. A split child has null fields: use the parent's
  (`/api/datasets/{parent}`). Hide a field that stays empty.
- **Source:** the INS TEMPO link, built as the "INS ↗" button builds it (`dashboard-v2.js` about line 610).
- **Data version:** the generation id and `ultima_actualizare` (INS's last update).
- **Dataset notes:** the public `notes` of the dataset (the parent's notes cover a split child, as on the
  dataset page). Show them as caveats under the value.
- **Actions:**
  - "Copiază linkul" (EN: "Copy link"): copies the page URL.
  - "Copiază citarea" (EN: "Copy citation"): plain text, for example
    `INS, TEMPO {CODE}: {label}, {period} = {value} {unit}. Date: ins.gov2.ro, versiunea {generation}, {URL}`.
  - "Deschide în setul de date" (EN: "Open in the dataset"): `dataset-v2.html?code=…` with the same
    filters that the dataset page reads from its URL (`dashboard-v2.js` about line 221). Check which
    parameters it accepts and use them; do not add new ones.

Refusals, each with a link back to the dataset page:

- Unknown code, or a parameter that is not a dimension: "Linkul nu este valid."
- A missing dimension, or a response with zero rows or more than one row: "Linkul nu identifică un
  singur număr." Do not show any of the rows.
- A null value: show the cell's label and "INS nu publică o valoare pentru această celulă."

Revisions ("INS revised this value on …") need a value history that we do not keep. Leave them out and
add a backlog entry.

Page title and `<meta name="description">`: set them from JavaScript (useful for the browser tab and the
history). The OG tags are out of scope.

## Part B — the series context

On the same card, below the value:

- **A small line chart** of the same series: the same filters without the time column. Mark the shared
  point. Reuse `sparklineSVG` from `dashboard-v2.js` if it fits; move it to a shared file only if both pages
  need it, and say so in the report.
- **Change from the previous period** (absolute and %). For a monthly series, also the change from the same
  month a year earlier. Use the period order of the series, not the calendar: a gap gives no change, not a
  change across the gap.
- **The series high and low** with their periods, for example "Cea mai mare valoare din 2008".
- The non-additive or index measures: show the change in points, not in %, where the dataset page already
  does so. Check what `dashboard-v2.js` does for the index and Δ% notes (DP-01 part 2) and follow it.

## Verification

- `python -m pytest tests -q`. Add a Node test for the link builder and the "previous period" rule if they
  live in a module that Node can load.
- Browser smoke, console and network tabs, on the local app (`:8080`) **and** on a static build
  (`scripts/build-static.py` on a small subset; see `docs/DEPLOY-STATIC.md`):
  - `CLV104A_litri_alcool_pur_100`, "Consum total de alcool (alcool 100%)", 2019. The card shows the value
    from the table.
  - a monthly dataset (the change from the same month a year earlier);
  - a split child with no definition (the parent's definition shows);
  - a link with a missing dimension, and one with an unknown value (refusals);
  - 360 px width.
- Report what you measured and what you assumed. Stop and ask if a step would change a spec, an ADR, an
  invariant, the static engine (`app/static/js/engine/`) or a file outside `app/static/` and tests.
- Add the activity log entry and the backlog entries (revisions; county rank and share of the total).
