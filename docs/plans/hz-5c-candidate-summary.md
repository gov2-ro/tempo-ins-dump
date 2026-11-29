# HZ-5c — A plain-language summary for each refresh candidate (brief)

Written by Opus (coordinator ins-local-2911), 2026-11-29. **For a Sonnet session on the Mac.** Builds on
[hz-5-record.md](hz-5-record.md) §6 (`refresh-run.py`, `promote.sh`) and §8 (VPS rehearsals).

## Why

The owner approves every promotion, but the notification gives only a run id, a generation hash, a count
("6 datasets touched"), database sizes and a command. The owner said: "I have no clue what `Candidate 0f1fe1d7`
might mean." An approval the approver cannot judge protects nothing. Each candidate must say, in plain words,
what would change on ins.gov2.ro, and whether to publish it.

## Decisions (Opus; the owner may overrule at review)

1. **One new script, `scripts/candidate-summary.py RUN_DIR --served DATA_DIR`.** It writes
   `RUN_DIR/summary.md` (for people) and `RUN_DIR/summary.json` (for tests and the notification). It only reads.
   `DATA_DIR` is the data the API serves now (`pipeline/data` on the VPS). Open both DuckDB files read-only.
2. **The comparison is candidate against served**, not against the previous run.
3. **English**, the same language as the notification. A Romanian version is not in scope.
4. **The verdict is deterministic** and comes from `status.json` only. No heuristics, no model.
5. **The summary never blocks a run.** When the summary step fails, the run keeps its outcome. The
   notification then says "summary unavailable" and names the log file.
6. **Automatic promotion is out of scope.** The owner decides that later, after a few weeks of summaries.

## The summary, top to bottom

1. **Kind line.** `TEST RUN` when the run had `--matrix` or `--static-codes`; otherwise `WEEKLY RUN`. Record
   the kind in `status.json` as `kind: "test" | "weekly"`.
2. **Verdict line.** Exactly one of these:
   - `Ready to publish.` Outcome `candidate`, `static_scope` `full`, `touched.count` > 0, and every gate passed.
   - `Ready to publish; N datasets failed and keep their old data.` Outcome `candidate_with_failures`, and
     every other condition above holds.
   - `Do not publish: <reason>.` Anything else, with the first reason that applies, in words. Examples:
     "the static site holds only 3 datasets", "no dataset changed", "a check failed: <step>".
   - A test run adds: "This is a test run."
3. **What changes for visitors.** One line per touched parent dataset; split children are folded under their
   parent. Each line gives the code, the title (`matrices.matrix_name`), the latest year before → after
   (`dataset_coverage.time_max_year`), and the INS update date (`matrices.ultima_actualizare`). Group the
   lines under three headings:
   - "New period": the latest year moved.
   - "Revised values, same period": the rows differ. A differing parquet sha256 is not enough: a refetch rewrites
     the file with the same rows (VPS rehearsal 4). The script then compares the row count and an order-free sum
     of row hashes; an unreadable file counts as revised.
   - "No visible change": the hashes are equal.
4. **Datasets added or removed**: the set difference of canonical codes (`matrices.is_canonical`).
5. **Checks of our totals against INS**, for the touched codes (`status.json` `kpi_checks`, and
   `kpi-report.json`). Write them in words: "INS's own total matches ours: 1", "differs, so the site hides
   the KPI: 0", "not checked: 0".
6. **Failed datasets**: the code, the title, and the reason in words (from `feed.failed` and the pipeline state).
   Close the section with "The site keeps the old data for these; the next run retries them."
7. **Site and code changes**: the `git log --oneline` subjects between the code commit the API serves now and
   the candidate's commit. `refresh-run.py` does not record the code commit yet. Add `code_commit` to
   `status.json`, and find where the served release can tell its commit. If neither place can tell, say so
   instead of guessing.
8. **Technical footer**: the run id, both generation ids (8 characters), the DB size before → after, the
   total duration and the slowest step.

Keep the summary under about 60 lines. With more than 25 touched datasets, list the first 25 of each group
and give the count of the rest.

## Wiring

- `refresh-run.py` runs the summary after the status is final and before `notify()`. It is a non-required step.
- **The notification** starts with the kind line and the verdict line, then up to 5 dataset lines, then
  "Full summary: `promote.sh <id>` (dry run)", then the approval command. ntfy truncates long bodies, so
  keep the body under 3,500 bytes.
- **`promote.sh` without `--apply`** prints `summary.md` first, when the file exists. Do not change its guards.

## Tests (synthetic only; never the live corpus)

- `tests/test_hz5c_summary.py`: two small DuckDB files and generation manifests, built in `tmp_path`. Cover a
  new period, revised values, no visible change, an added dataset, a removed dataset, a failed dataset, and a
  split parent with children.
- The verdict: one case per line in "The summary" item 2, including a subset static build and `touched.count` 0.
- The notification: its length limit, and the "summary unavailable" path.
- Extend the faked `refresh-run` tests in `tests/test_hz5_refresh.py` and `tests/test_hz5_promote_guard.py`.
- Run `python -m pytest tests/test_hz5*.py -q`. The coordinator runs the full suite before the merge.

## Stop and ask the coordinator

- Before you change `promote.sh`'s guards, the generation manifest schema, or a `status.json` field that
  `promote.sh` reads.
- When a needed fact (for example, the served code commit) has no reliable source.
- Never run anything on the VPS and never call TEMPO. Work in a worktree on the branch `fix/candidate-summary`.

## Report

Report the files changed and the test counts. Include a sample `summary.md` and a sample notification body,
both from the synthetic fixtures, and list what you assumed. Write the activity entry and any backlog items
in the branch.
