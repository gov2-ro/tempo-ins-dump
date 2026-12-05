# Brief: fast pages-only release (`refresh-run.py --pages-only`)

Status: brief for Sonnet, written 2026-12-06 by the Opus session tempo-ins-dump-9b.
Backlog item: "Fast front-end-only release mode in `refresh-run.py`" (`docs/BACKLOG.md`, section *Release speed*).

## Why

A change that touches only the site's pages costs a full `--code-only` run on the VPS: about 2 h 55 min
(run 20261204-2321: static build 2 h 34 min, manifest 7.6 min, audit 7.3 min, gates 4 min). The static build
spends most of that time recording API answers again, and those answers do not change when only pages change.
Example: commit bc53fae (share previews) changed the `<head>` of every pre-rendered page, so it needs a rebuild
of about 10,000 pages but no new data. Target: a pages-only release in 10–20 min on the VPS, with the same gates.

## What to build

### 1. `build-static.py --pages-only --reuse DIR`

- `DIR` is a complete, gated static build (it has `static-manifest.json` and `build.json`).
- Copy `DIR` to `--out` with hard links (`cp -al` or `os.link` per file). This is fast and costs almost no disk.
- **Hard-link trap:** a hard-linked file shares its inode with `DIR`. Writing into it in place changes `DIR` too,
  and `DIR` is the build behind the live site. Before you write any file in `--out`, unlink it, then create a new
  file. `shutil.copy2` and `Path.write_text` write in place: do not call them on a linked path. Add a test that
  checks that every file in `DIR` keeps its bytes and its sha256 after a pages-only build.
- Rebuild only these parts, with the current code:
  - `assemble_site` (the `app/static` copy, view profiles, `js/config.js`);
  - `export_pages` (home ×3, dataset pages ×3 per dataset, `sitemap.xml`, `robots.txt`, `llms.txt`, `.htaccess`).
- Remove the files that `app/static` no longer has. Example: bc53fae deleted `img/landing.png`. Find them with
  `git diff --name-status <reused commit> HEAD -- app/static` (status `D`, and the old side of `R`).
- `build.json`: keep everything from `DIR`, and set `commit`, `built_at`, `site` again. Add
  `"pages_only": {"reused_from": <DIR's commit>, "rewritten": n, "removed": n}`.
- Write `static-manifest.json` again (`write_manifest`).
- Refuse when the generation of `DIR` (`build.json` `generation.id`) differs from the generation that
  `TEMPO_DATA_DIR` serves. The pages read metadata, and they must match the reused data files.
- Keep the code count of `DIR`: render pages for the codes that `DIR` has (`policy/<code>.json.gz`), not for a
  new list.

### 2. `refresh-run.py --pages-only`

- No INS contact and no data copy. The data is `BASE/data` (the served generation), read-only.
- **Base build:** the newest run under `BASE/runs/` that has a `PROMOTED` file, a `static/static-manifest.json`
  and `static_scope` `full` in its `status.json`. Refuse when there is none.
- **Code check:** `git diff --name-only <base build commit> HEAD` must list only allowed paths. Refuse with
  a clear message otherwise, and name the first paths that are not allowed. Tell the operator to use
  `--code-only`. Put the allowlist in one constant. Start with these paths:
  `app/static/`, `app/routers/pages.py`, `deploy/static/`, `docs/`, `tests/`, `*.md`.
  Refuse a dirty checkout too (`git_commit` already reports it).
  Read the imports of `pages.py` (for example `app/attribution.py`). Do not add a module
  that the API answers also use: a change there can change the recorded answers.
- Steps: `static-build` (pages-only) → `api-cases` → `release-check-static` (`--source BASE/data/corpus`, the
  same flags as the full run). Skip probe, feed, sweep, KPI checks, hu-apply, compact, manifest, audit, stage
  and release-check-local: no data or API code changes.
- `status.json`: `kind` `pages`, `static_scope` `full`, `base_generation` and `generation` = the served one,
  `pages_only` = the reused run id and its commit. Do not change `pending_since` or `last_success`: a pending
  data refresh stays pending, as with `--code-only`.
- The notification and `status["promote"]` must print `promote.sh --apply --static-only <run-id>`. A pages
  run has no API release to promote.
- `_prune` must keep the base run while the pages run is not promoted.

### 3. `promote.sh`

- `--apply --static-only` on a run with `kind` `pages`: after a successful upload, write `PROMOTED` in the run.
  Then the next pages run reuses this build, not the older one.
- A full `--apply` (without `--static-only`) on a `pages` run must refuse with a clear message. Today it already
  stops because the run has no `release/`; make the message say "pages-only run: use --static-only".
- Before the upload, the run's generation must equal `BASE/pipeline/data`'s generation. A promotion of new data
  since the pages run makes the run stale: refuse.

### 4. Optional, measure first: `deploy-static.sh` uploads only the changed files

- Today `rsync -a --delete --checksum` writes a full new release folder on DreamHost (about 525 MB and
  47,000 files). Add `--link-dest=../<previous release name>` when a previous release exists. Then rsync
  hard-links the unchanged files on the server and uploads only the changed ones. This can also reduce the
  load that hit the DreamHost process limit on 2026-12-05.
- Check that a deleted previous release does not break the new one (hard links keep the data).
- Do not run it against DreamHost. Test it with a local target directory (the script accepts
  `<user@host> <remote-root>`; check if rsync accepts a local path, or add a test switch).

## Tests

- Synthetic BASE, as in `tests/test_hz5_promote_guard.py` and `tests/test_hz5_refresh.py`. No real VPS, no
  DreamHost, no live corpus.
- Pages-only build on a small synthetic corpus (see `tests/test_static_parity.py` for how to build one):
  - the reused build keeps its bytes (the hard-link trap);
  - a changed `pages.py` output reaches the new pages;
  - a file deleted from `app/static` is not in the new build;
  - `static-manifest.json` matches the files;
  - a different generation is refused.
- `refresh-run.py --pages-only`: refuses with no promoted base, with a disallowed path in the diff, and with a
  dirty checkout; passes with an allowed diff; prints the `--static-only` promote command.
- `promote.sh`: writes `PROMOTED` for a pages run after `--static-only`; refuses a full `--apply` on it.

## Measure (local, report the numbers)

- On the Mac corpus, build a small full static build (`--limit 50`), then a pages-only build from it. Time
  both. Also time `export_pages` per page, and estimate the time for about 3,333 datasets × 3 pages.
- If the estimate is above 20 min, report where the time goes. Do not optimize before you measure.

## Limits

- Work on a branch in your worktree. Commit there; do not push, do not merge to main, do not deploy, and do
  not touch the VPS or DreamHost.
- Commit only your own files (never `git commit -am`). Do not use `git stash` (other sessions share it).
- Run `python -m pytest tests -q -m "not slow"` before your last commit. Do not run two full suites at once.
- Stop and ask when a step would change the data, the recorded API answers, a spec or ADR, or a file outside
  `scripts/`, `tests/` and the docs. A small change in `scripts/deploy/hetzner/promote.sh` is in scope.
- Write the activity entry (`docs/activity-history.md`, top, with what you measured and what you assumed),
  mark the backlog item `[~]` with the branch name, and update `scripts/refresh-run.py`'s docstring and
  `docs/DEPLOY-STATIC.md`.
- Report: the branch and commit, the timings, the test result, and every choice you made with the reason.
