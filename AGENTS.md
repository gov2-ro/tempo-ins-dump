# AGENTS.md

Canonical guidance for coding agents (Codex, Claude Code, others) working in this
repository. `CLAUDE.md` imports this file — edit here, not there.

<!-- CODEGRAPH_START -->
## CodeGraph

In repositories indexed by CodeGraph (a `.codegraph/` directory exists at the repo
root), reach for it before grep/find or reading files to understand or locate code:

- MCP: `codegraph_explore` returns relevant source and call paths. Name a file or
  symbol to read its current line-numbered source; load deferred tools by name.
- Shell: `codegraph explore "<symbol names or question>"` provides the same entry point.

If there is no `.codegraph/` directory, skip CodeGraph entirely; indexing is the
maintainer's decision.
<!-- CODEGRAPH_END -->

## Project Overview
Romanian National Institute of Statistics (INS) data scraper and explorer for
TEMPO Online. Two parts: a data pipeline (root Python scripts) that produces a
DuckDB metadata DB + one SDMX parquet per dataset, and a FastAPI + DuckDB web app
(`app/`) that serves it. Live: https://ins.gov2.ro

**Start here for current state:** [docs/CURRENT_STATE.md](docs/CURRENT_STATE.md)
(how things actually work today, dated inventory) and
[docs/fixes/README.md](docs/fixes/README.md) (FIX-01…FIX-08 remediation packages
from the 2026-10-03 audit — specs, not completed work).

Don't hard-code corpus counts (files, tables, profiles) in docs — they rot within
weeks. Query them: `scripts/audit-corpus.py`, the dev MCP's `tempo_pipeline_status`,
or `information_schema` in `data/corpus/metadata.duckdb`.

## Data Pipeline

Script numbers are **historical filenames, not run order**. They stay as-is
because `update-pipeline.py`, the dev MCP, docs and history reference them.
Full rebuild order:

| Phase | Scripts, in order | Writes |
|---|---|---|
| A. Fetch | `1-fetch-context` → `2-fetch-matrices` → `3-fetch-metas` → `6-fetch-csv`; `4-build-meta-index` | `data/1-indexes/`, `data/2-metas/`, `data/4-datasets/` (per lang) |
| B. Metadata DB | `8-setup-duckdb-schema` (new scratch DB only) → `10-import-metadata` → `10-classify-dimensions` → `11-build-sdmx-codes`; then `scripts/build-i18n-dictionary.py` | `matrices`, `dimensions`, `dimension_options`, `dimension_options_parsed`, `matrix_profiles`, `sdmx_codes`, `sdmx_column_map`, `labels_i18n` |
| C. Convert | `9-csv-to-parquet` (**needs B's mappings**) → `12-split-datasets` | `data/corpus/parquet/`, `dataset_splits` |
| D. Profile | `13-dimension-structure`, `11-coverage-profiler`, `scripts/profile-values.py`, `detect_trends.py` → `generate_view_profiles.py` → `scripts/build-search-index.py` | `dimension_structure`, `dataset_coverage`, `dataset_value_profiles`, `dataset_trends`, `data/corpus/view-profiles/`, `data/corpus/search.duckdb` |
| E. Stage | `scripts/prepare-deploy-data.sh` | `deploy-data/` |

- **Legacy, not on the current path:** `5-varstats-db.py` (SQLite),
  `7-data-compactor.py` (label → ID compaction), `10-sdmx-export.py` (SDMX-CSV).
- **Deprecated — never run against the corpus:** `12-parquet-to-sdmx.py` (read a
  dead, lossy `parquet-v2/` snapshot; stage 9 has written SDMX directly since 2026-09-05).
- Stage 9 never writes NULL. A matrix with no `sdmx_column_map` rows keeps its
  original `*_nom_id`/`value` column shape; it canonicalizes once stage 11 covers it.
- `12-split-datasets.py` still falls back to `data/parquet-v2/` for v2-sourced splits.
- **Languages:** `ro` (default and fallback), `en`, `hu`, listed once in `app/langs.py` and `app/static/js/langs.js`
  (a test keeps them equal). INS publishes ro and en; `hu` is machine-translated by `scripts/translate-labels-hu.py`
  into `*_hu` columns (`label_hu`, `matrix_name_hu`, `definitie_hu`, `context_name_hu`, `display_label_hu`, flagged
  `hu_source='mt'`; run it on a copy of metadata.duckdb, not the live one). Read `*_hu` with `langs.sql_text`; a
  missing hu text falls back to Romanian, never English. Codes and enum values never change with `lang`.
- **Pipeline language:** only fetch scripts (1–7) take `--lang ro|en`; `update-pipeline.py`
  rejects `--lang en`/`TEMPO_LANG=en` (exit 2) until an enrichment-only mode exists.
  Processing scripts read `TEMPO_LANG` (via `duckdb_config.py`) for *inputs* but
  write the same canonical outputs. Neither `--lang en`, `TEMPO_LANG` nor
  `TEMPO_DATA_DIR` isolates pipeline writes — use a copied checkout for experiments.
- Most processing scripts accept `--matrix CODE`; flags differ, check `--help`.
- **Published totals:** INS Total cells the app serves directly (Q2/Q3 recipes) are
  listed in `app/data/published_totals.json`; fetch them with
  `scripts/fetch-ins-reference-cells.py` and load with `scripts/load-published-totals.py`
  into the generation's DB. Re-run both when those matrices are refreshed.

**Orchestrator** `update-pipeline.py`: incremental runs from the INS news feed
(`get-news.py` → `data/insse_news.csv`). Per matrix, in order: meta → CSV →
`10-import-metadata --matrix` → `10-classify-dimensions --matrix` →
`11-build-sdmx-codes --matrix` → stage 9 → `12 --matrix` → `10-import-metadata
--stats-only` → optional: re-classify split children, stage 13, view profiles,
scoped value profiles/trends/coverage, INS published totals (if listed) → validate;
then meta index + date sync. Every return code is checked. Outcomes and the retry
set live in `data/logs/update-pipeline-state.json`; a required failure exits 1 and
freezes the watermark. The search index is global-only: touched matrices are listed
under `stale` in the state file and `--global-profiles` rebuilds it. The
orchestrator honours `TEMPO_PIPELINE_DATA_DIR` (a copied generation's `.../data`). Child scripts 3/6/12/13 exit nonzero on handled
errors (`6-fetch-csv` exit 3 = a CSV header with no rows: `empty`, but a failure for a matrix the corpus
already serves); 1/2/4 still always exit 0.
Read-only corpus audit: `python scripts/audit-corpus.py --data-dir data`.

**Shared pipeline modules:** `duckdb_config.py` (paths, `TEMPO_LANG`),
`sdmx_labels.py` (`norm_label`/`parse_time_period`, shared by stages 9 and 11 so
their label matching agrees), `split_rules.py` (split-rule engine for stage 12),
`tempo_http.py` (TEMPO response rules for the fetchers: UTF-8 with a cp1250 fallback, and the
HTTP-200 "could not be returned" error envelope, which is a retryable failure, not an empty dataset).
`update-pipeline.py` runs a one-cell data probe (POP107A) first. It exits 4 before any state change when
it aborts before any matrix (probe, news page or CSV, context fetch, unreadable state file); exit 1 means
required matrix failures. `scripts/refresh-run.py` fails the run on 4 and builds no candidate when nothing was touched.

Other root scripts: `generate_sdmx_yaml.py`, `build-geo-regions.py`,
`duckdb-browser.py` (Flask DB/parquet explorer, :5000),
`test_chart_selector.py` (a report, not a test). Helpers live in `scripts/`
(audit, eval baselines, search index, canonicalize, normalize); one-offs in
`scripts/utils/`. Details in [readme.md](readme.md).

## FastAPI Application (`app/`)

`main.py` mounts routers, `/view-profiles`, and `static/` at `/`. `config.py`
reads env: `TEMPO_DATA_DIR`, `TEMPO_MAX_ROWS` (50,000), `TEMPO_DEBUG`,
`TEMPO_DB_MEMORY` (160MB) / `TEMPO_SEARCH_MEMORY` / `TEMPO_SCRATCH_MEMORY` (DuckDB budgets),
`TEMPO_PLACE_*` (place profiles: built one at a time, 503 + Retry-After after a 20 s wait, cached per generation),
`TEMPO_ASK_ENABLED` (hosted Ask) and `TEMPO_ASK_BYOK_ENABLED` (own-key Ask), both
off by default (set the second for local Ask work), and other `TEMPO_ASK_*`/`TEMPO_LLM_*`.
`TEMPO_PUBLIC_BASE_URL` is the trusted origin of the tools' citation/evidence links
(unset: root-relative links; never derived from a request's Host header);
`TEMPO_PUBLIC_SITE_URL` moves their page links to a separately served site.
`TEMPO_CORS_ORIGINS` lists the browser origins allowed to call the API (unset: local
development origins only; no wildcard; `/mcp` has its own gate). A static build reaches
Ask on the API with `build-static.py --api-origin`. The public MCP
(`TEMPO_MCP_ENABLED`, default off, and its `TEMPO_MCP_*` limits, listed in
`docs/plans/ask-and-public-mcp/at-03-record.md`) is read when the app is built, not at import.
The measured profile for enabling it on the 512 MB machine is `scripts/deploy/fly/mcp-public.env`
(scan cap 5M; applied only with owner approval).

- **Routers:** `datasets` (catalog/search/detail), `dataset_data` (data, insights,
  CSV/XLSX download), `categories`, `sdmx` (SDMX 2.1 data/datastructure/dataflow),
  `places`, `ask` (LLM Q&A), `recipes`, `changes` (`/api/period-changes` and its
  `/evidence` bundle).
- **Services:** `dataset_search` + `dataset_meta` (shared by routes, dev MCP and
  Ask agent), `data_query` (the one validated `/data` query that REST, Ask and the
  dev MCP all call; don't add a parallel path), `grain_guard` + `generation`
  (unique-grain gate for every aggregation, from the served generation manifest),
  `query_builder`, `chart_selector` (+ `chart_selector_eval`),
  `dashboard_composer` (tile composition), `insights` (KPIs, sentences),
  `headlines` (+ `headline_config.json`), `dimension_structure`,
  `place_service`, `agent` + `llm_client`, `agent_eval`, `scope` (which part of an
  age domain a grouped total covers; mirrored in `static/js/engine/scope.js`),
  `period_changes` + `change_evidence`.
- **Analytical tools** (`services/tools/`, contract `tempo-tools/2`, spec in
  `docs/plans/ask-and-public-mcp/`): eight tools for Ask and the public MCP behind one
  entry point, `registry.call_tool(name, arguments)`. It validates arguments before any
  DB work, owns the cursor, re-checks the generation and keeps results under 32 KiB.
  `rank_entities` ranks a complete one-year selection before top K; city membership uses
  GOS102A SIRUTA catalogue keys and is not a historical classification (`compare_periods`
  takes the same `entity_class`). See `06-answer-quality.md` and `remaining/aq-*-record.md`.
  Handlers call the shared services above; adapters must not re-implement their rules.
  Discovery defaults (resident/domicile population, tourism ratio route, a named county narrowing
  a city ranking, unemployment: county → registered, otherwise ask) live in
  `app/data/discovery_defaults.json`, validated by `tools/discovery_policy.py`; tool prose
  comes from the RO/EN catalogue `tools/messages.py` (codes never change with `lang`).
  Evals: `scripts/eval-ask-tasks.py` (offline Ask task replay over `data/eval/ask_tasks.json`;
  scripted tool choice is not model quality) and `scripts/benchmark-mcp.py` (MCP capacity,
  starts its own child; never point it at production).
- **Ask** (`services/agent.py`, record `at-02-record.md`): the model sees only those eight
  tools. One turn is bounded by counted model calls (8, the last one reserved for a final
  answer with tools disabled), tool dispatches (12), wall clock (90 s) and requested output
  tokens (64,000); identical requests are served from the turn cache, tool results are kept
  to 96 KiB of model context, and the response carries `outcome`/`reason` (answered,
  clarification, refused, partial, failed), `verification.claims` and `context` (up to four
  canonical selections the client echoes back as untrusted hints). `ask_context.py` (context,
  compaction), `ask_present.py` (the page's table/citations), `ask_guard.py` (redaction,
  `CancelToken`, metrics whitelist). Never log or return a credential: the request's own key
  is scrubbed by `ask_guard.secrets_scope`.
- **Public MCP** (`services/public_mcp.py`, `/mcp`, record `at-03-record.md`): a read-only
  Streamable HTTP endpoint over the same eight tools, disabled by default (404 for every method
  and subpath). Per-worker gate: one operation at a time (parallel calls wait in a short first-come queue,
  `TEMPO_MCP_QUEUE_SECONDS`/`_MAX_WAITING`, then `busy`), a deadline that interrupts
  the operation's own cursor, a scan admission limit from Parquet footers, a generation-keyed
  cache. It never calls a model, asks for sampling, or runs SQL/code. `scripts/mcp_probe.py`
  smokes a running endpoint; `scripts/serve-mcp-test.sh` runs a local one on :8090 with the operator profile. Content logs are opt-in and disclosed to the client/user:
  `TEMPO_MCP_LOG_CALLS` (`mcp-calls.jsonl`) and Ask's `TEMPO_ASK_LOG_CHATS` (`ask-chats.jsonl`),
  both in `TEMPO_ASK_LOG_DIR`; neither records an IP or client identity.
- **Pages** (`static/`):
  - `dataset-v2.html` + `js/dashboard-v2.js` — main dataset page
  - `index.html` + `js/explore-app.js` — v1 explorer: home, catalog, legacy
    dataset view (`/?code=`). Still served and maintained. The home's county tile
    map (grid, slugs, shading steps) is `js/county-tiles.js`, tested in Node
  - `places.html`/`place.html` + `places-page.js`/`place-page.js` (KPI config
    in `static/data/place_kpi_config.json`), `compare.html` + `compare.js`,
    `ask.html` + `ask.js`, `dimensions-explorer.html` + `dims-explorer.js`
  - `js/site-chrome.js` — shared topbar for standalone pages. `chart-factory.js`
    dispatches to `chart-geo.js`, `chart-demographic.js`, `chart-new-types.js`
  - `static/geo/` — county/region/macroregion GeoJSON (ASCII county names)
- **Dataset notes:** curated caveats, series breaks and decisions per dataset live in
  `app/data/dataset_notes.json` (a parent code covers its split children); public ones
  show on the dataset page and in `/api/datasets/{code}`. After editing, run
  `scripts/build-notes-report.py` (a test checks `docs/reports/ins-notes.md` is in sync).
- **Curated totals:** `app/data/curated_totals.json` lists hand-checked total options that the label
  rule (`TOTAL_RE`) cannot find (for example "Consum total de alcool (alcool 100%)"). `dimension_structure.load()`
  makes each one the dimension's aggregate (`source='curated'`, not additive), so the KPI is INS's own cell, not a sum.
  Add an entry only after checking the option list and values; a `corpus` test checks each option exists in its parquet.
- `_obsolete/` folders are archived. Don't edit or import from them.

## Dev MCP Server (`tools/tempo-dev-mcp/`)
Introspection tools: dataset info/sample/query, chart signatures, catalog stats,
routes, in-process endpoint calls, lineage, pipeline status, view-profile audit,
chart-selector and search evals. Tool reference: `tools/tempo-dev-mcp/README.md`.
It's registered in `.mcp.json`, which is **gitignored** (it holds absolute paths),
so a fresh clone has to add it.

## Commands

```bash
source ~/devbox/envs/240826/bin/activate          # always
uvicorn app.main:app --reload --port 8080          # app → http://localhost:8080
python -m pytest tests -q                          # tests; `corpus`-marked ones skip without data/
python -m pytest tests -q -m "not slow"           # same minus the ~4 min real-sample parity run (full suite ~18 min)
pip install -r requirements-dev.txt                # runtime + pytest/httpx (pipeline: requirements-pipeline.txt)
python 9-csv-to-parquet.py --matrix ACC101B        # single-matrix pipeline run
python 12-split-datasets.py --matrix ACC101B --dry-run
python update-pipeline.py --matrix ACC101B --dry-run
bash scripts/prepare-deploy-data.sh                # stage deploy data
```

## Verification before committing
- `python -m pytest tests -q` must pass. Add numerical tests on small temporary
  DuckDB/parquet fixtures. An HTTP 200 or a rendered chart doesn't prove a total is right.
- Chart/search changes: run the chart-selector and search evals (dev MCP
  `tempo_eval_chart_selector` / `tempo_eval_agent`). Explain expected diffs before
  rebuilding baselines (`scripts/build_*_baseline.py`, output in `data/eval/`).
- Frontend: smoke the affected pages (v1, v2, place, Ask) in a browser — console
  and network tab. `npx playwright` is available; see `scripts/dbv2-screenshot.mjs`.

## Gotchas
- **Profilers rebuild whole tables without `--matrix`:** `11-coverage-profiler.py`,
  `scripts/profile-values.py` and `detect_trends.py` now take `--matrix A,B` (replace
  only those rows) and `--help`; run bare, they rebuild every row. Read a script's
  argparse block before probing it. `3-fetch-metas.py` writes the repo's
  `data/2-metas` regardless of env; `6-fetch-csv.py` resolves `data/` from the cwd;
  `9-csv-to-parquet.py --matrix` takes one code.
- **Stored `parquet_path` values are absolute and stale** (some point at the deleted
  `parquet-v3/`). Resolve files by code (`duckdb_config.corpus_parquet`), never by
  the stored path — following it from a copied corpus touches the live one.
- **A summed total needs the source's agreement:** `profile_flat` only means no
  hierarchy was detected. `scripts/check-kpi-totals.py` compares summed KPIs with
  the cell INS publishes; ~40% of the live summed KPIs disagreed (2026-10-05).
- **DuckDB write lock:** one writer at a time. Stop the dev server before running
  pipeline scripts. Parallel jobs that need to write should each use a separate
  `.duckdb` file and merge afterwards.
- **DuckDB concurrency:** `get_conn()` returns `_conn.cursor()`, not `_conn` —
  parallel requests need separate cursors.
- **Dimension levels:** a dim's options may tile the same domain more than once
  (POP107D's AGE has 85 single years AND 17 five-year bands). Never SUM or chart
  such a dim whole — restrict it to one level via `dimension_structure`. Accessors
  return empty when nothing was *verified*. That fallback is **unsafe** for
  overlapping totals (POP107A): don't assume unprofiled means additive (FIX-02).
- **Label-encoded hierarchies:** INS encodes trees with leading-space indentation
  and "- total" suffixes, so summing all options double-counts.
- **Legacy-shaped parquets** (`*_nom_id` columns, label-string values):
  `dataset_data.py` remaps SDMX ↔ legacy names in both directions.
- **Row caps:** `MAX_DATA_ROWS` also caps CSV/XLSX/SDMX exports without proper
  disclosure. Don't call them complete exports (FIX-04).
- Choropleth queries need `limit=50000` (all years × counties).
- `dataset_relationships` predates splitting, so split children have no rows.
  `get_related` falls back to parent + siblings.
- `is_composition` is a runtime-only parquet probe, so it scores `None` in the chart eval.
- **Repeated observation keys:** any new code path that aggregates parquet rows
  must call `grain_guard.check_slice` first (A04). The evidence is
  `corpus/generation-manifest.json` `audit.grain_findings`. Without it, slices are
  checked at query time, and unfiltered checks above 1M rows are refused.
- `do` is a reserved word in DuckDB SQL — alias `dimension_options` as `dopt`.
- `11-build-sdmx-codes.py` **without `--matrix`** drops and rebuilds both mapping
  tables and destroys canonical mappings. Use `--matrix`.
- Stage 12 replaces a parent's children as a set (staging dir, validate, swap files
  and DB rows, compensating rollback). A leftover `.split-backup-*` dir means an
  interrupted swap; re-running the parent regenerates the set. Before FIX-03
  phase 2a, `12 --dry-run` **deleted live child parquets** — don't run it from an
  older checkout.
- Pipeline scratch runs: `TEMPO_PIPELINE_DATA_DIR` relocates every pipeline path.
- Initialize the schema only for a new scratch DB. Never force-recreate
  `data/corpus/metadata.duckdb`.

## Data layout
```
data/
  1-indexes/{lang}/   2-metas/{lang}/   4-datasets/{lang}/     source catalogs, metadata, CSVs
  4-datasets-slim-samples/{50,100}/                            small samples for LLM analysis
  parquet-v2/ro/      legacy snapshot (stage-12 fallback only)
  meta/               reference data (judet CSVs, SIRUTA)
  logs/               pipeline logs, last-pipeline-run.txt
  eval/               chart/search eval baselines (tracked)
  quarantine/         files removed from the corpus by the FIX-03 repair
  corpus/             ← what the app reads (since 2026-10-28: the deployed generation;
    generation-manifest.json  its id and file hashes — check it before trusting a number)
    metadata.duckdb   inspect the actual schema; it is authoritative
    search.duckdb     bilingual FTS sidecar
    parquet/          one SDMX parquet per dataset + split children (includes leftovers)
    view-profiles/    per-dataset JSON
  _archive/           old generation copies' reports, DuckDB snapshots, release evidence
                      (bound for an external disk; nothing reads it)
```
Most of `data/` is gitignored, except `data/eval/`.

## Deployment
Fly.io app `tempo-ins-explorer` (shared-cpu-1x, 512MB, Amsterdam, 1 worker):
`Dockerfile` + `fly.toml` bake a `deploy-data/` snapshot from
`scripts/prepare-deploy-data.sh` (atomic staging incl. `search.duckdb` +
`MANIFEST.json`, previous kept as `deploy-data.prev`). Gate with
`python scripts/release-check.py [--docker] [--rollback]` (`--local --stage DIR`: the same
smoke on this checkout without Docker, incl. MCP, SDK client, recipes, evidence and CORS; strict: `--require-clean-audit
--accept-restriction conflicting_grain`; load: `scripts/alpha-workload.py`, never against production); it deploys only with an
explicit `--deploy`. The image won't build without a staged manifest and search
index. Only `.github/workflows/ci.yml` is tracked (synthetic tests).
Docker on the Mac is Colima (`colima start --vm-type vz --vz-rosetta`; build Fly's architecture
with `docker buildx build --platform linux/amd64 --load`). The image copies only `app/`, `llms.txt`
and the root modules the app imports (a test checks the list), so `--local` passing does not prove
the image starts. 512 MiB runs: `benchmark-mcp.py run --mode container --image TAG --container-data image`.
Oracle/HF Spaces templates live in `scripts/deploy/`. Validated release gates: FIX-05.

### Reading Ask and MCP content logs on Fly

Production keeps content logs on the `/logs` volume (`TEMPO_ASK_LOG_DIR=/logs`), not in `fly logs`:
- `mcp-calls.jsonl` (`TEMPO_MCP_LOG_CALLS=true`): each MCP call's arguments and full result, one JSON line.
- `ask-chats.jsonl` (`TEMPO_ASK_LOG_CHATS=true`): Ask question, answer, tool trace and citations.

`fly logs` only shows `MCP_METRICS` / `ASK_METRICS` lines (no question text) and, for Ask, `CHAT_LOG`.
The volume belongs to one machine, so pick the running one first. Read-only commands (check flags
with `fly ssh console --help` and `fly sftp --help`; not yet run against production):

```bash
fly machine list -a tempo-ins-explorer
fly ssh console -a tempo-ins-explorer -s -C "tail -n 20 /logs/mcp-calls.jsonl"
fly sftp get /logs/mcp-calls.jsonl ./mcp-calls.jsonl -a tempo-ins-explorer
```

The logs contain full questions and results, and anyone with log access can read them. Keep copies
out of shared locations. To stop content logging, `fly secrets unset TEMPO_MCP_LOG_CALLS -a tempo-ins-explorer`
(and/or `TEMPO_ASK_LOG_CHATS`); to disable `/mcp` entirely, unset `TEMPO_MCP_ENABLED`. Profile:
`scripts/deploy/fly/mcp-public.env` (documentation only; nothing applies it automatically).

## Static site (shared hosting, no Python process)
`scripts/build-static.py` turns a generation into a static site:
- data and policies per dataset;
- bounded API answers recorded from the real app;
- the search index and pre-rendered pages, with `js/config.js` set to static mode.

The same pages then answer `/api` paths in the browser (`app/static/js/engine/`).
Python stays the specification. Any change to `data_query`, `aggregation_policy`,
`dataset_meta`, `concept_search`, `dataset_search`, `recipes`, `evidence` or
`export` must keep these passing:
- `tools/static-engine/parity.mjs` (query engine);
- `tools/static-engine/api-parity.mjs` (catalog, search, options, CSV, evidence,
  recipes).

`tests/test_static_parity.py` runs both on synthetic corpora; they skip without
Node. Gate with `python scripts/release-check.py --static DIR --api-cases FILE`.
Upload only with explicit authorization: `scripts/deploy-static.sh`, dry run by
default. Details: [docs/DEPLOY-STATIC.md](docs/DEPLOY-STATIC.md).

## Audit remediation handoff
- Start at [docs/fixes/README.md](docs/fixes/README.md). Implement one scoped package at a time.
- Specs describe intended behavior, not completed fixes. Update status only after acceptance checks.
- Use synthetic/copy-based fixtures for numerical and pipeline tests. Don't mutate the live corpus as a test.
- Preserve the current generation, and provide explicit migration/rollback evidence for data repairs.
- Commit code/docs only within the requested scope. Implementing a fix doesn't mean deploying it or repairing the corpus.

## Working Style
- Act as a senior full-stack developer; suggest improvements/optimizations proactively
- Keep answers concise; challenge assumptions rather than just agreeing
- Decide and go on; do not ask the owner (owner rule, 2026-11-29). Ask only before a step that spends paid API
  budget (LLM calls) or needs large disk space (several GB). State each choice you made, and why, in the report.
  Push, deploy, promotion and the static upload still need the owner's yes, as this file says elsewhere.
- For large files (>300 lines) or complex changes, plan BEFORE editing; break refactors into independently functional chunks
- Less code = less debt — make minimal, targeted changes; do not add files unless necessary
- For complex changes, add a debug-mode flag with verbose logging
- If unsure, say so instead of guessing

## Notes
- **Backlog**: When detecting things to address later, add a `- [ ]` entry with title + enough context to `docs/BACKLOG.md`
- **Activity log**: After meaningful work, add an entry at the top of `docs/activity-history.md` under `## YYYY-MM-DD — Short Title` (what + why + non-obvious decisions)
- **Releases**: After each promotion to the live site, add an entry to `docs/RELEASES.md`: the release id, the date, and what changed.
  If visitors can see or use the change, add one line `  - Vizitatori: <one Romanian sentence, max 25 words, no internal names>`.
  If they cannot, add no line. gov2.ro collects these lines for its common changelog.
- **Slim samples**: When sampling datasets, prefer `data/4-datasets-slim-samples/50` (or `/100`) for smaller records and lower context use
- **Repo**: https://github.com/gov2-ro/tempo-ins-dump/
