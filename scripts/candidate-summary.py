#!/usr/bin/env python3
"""A plain-language summary of a refresh candidate (HZ-5c).

  python scripts/candidate-summary.py RUN_DIR --served DATA_DIR [--served-code DIR] [--repo DIR]

RUN_DIR is a finished run of scripts/refresh-run.py. DATA_DIR is the data the API serves now
(`pipeline/data` on the VPS). The script compares the candidate (RUN_DIR/data) with it and writes
RUN_DIR/summary.md (for people) and RUN_DIR/summary.json (for tests and the notification).
It only reads: both DuckDB files are opened read-only. The verdict comes from status.json only.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

MAX_LIST = 25          # lines per group
MAX_LOG = 15           # commit subjects
STAGE_WORDS = {"meta": "fetching the metadata", "6-fetch-csv": "downloading the data",
               "9-csv-to-parquet": "converting the data", "10-import-metadata": "importing the metadata",
               "10-classify-dimensions": "classifying the dimensions", "11-build-sdmx-codes": "building the codes",
               "12-split": "splitting the dataset", "validate": "checking the result"}
# Steps whose non-zero exit code is expected: the feed exits 1 when some matrices failed.
TOLERATED_STEPS = {"feed", "sweep-refresh"}


def read_json(path: Path, default):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


# --------------------------------------------------------------------------- the verdict (status.json only)
def kind_of(status: dict) -> str:
    if status.get("kind") in ("test", "weekly", "code"):
        return status["kind"]
    args = status.get("args") or {}
    return "test" if args.get("matrix") or args.get("static_codes") else "weekly"


def verdict_of(status: dict) -> tuple[bool, str]:
    """(ready, text). The first reason that applies decides."""
    outcome = status.get("outcome")
    reason = None
    if outcome not in ("candidate", "candidate_with_failures"):
        reason = f"the run has no candidate (outcome: {outcome or 'unknown'})"
    elif status.get("static_scope") != "full":
        n = len(status.get("static_codes") or [])
        reason = (f"the static site holds only {n} datasets" if status.get("static_scope") == "subset"
                  else "the static site scope is not recorded")
    elif not (status.get("touched") or {}).get("count") and kind_of(status) != "code":
        reason = "no dataset changed"
    else:
        bad = [s["name"] for s in status.get("steps", [])
               if s.get("rc") not in (0, None) and s.get("name") not in TOLERATED_STEPS]
        if bad:
            reason = f"a check failed: {bad[0]}"
        elif str(status.get("api_parity", "run")).startswith("SKIPPED"):
            reason = "a check did not run: the static API parity check"
    if reason:
        text = f"Do not publish: {reason}."
        ready = False
    else:
        feed = status.get("feed") or {}
        n = len(feed.get("failed") or [])
        o = len(feed.get("optional_failed") or [])
        if n:
            text = (f"Ready to publish; {n} dataset failed and keeps its old data." if n == 1 else
                    f"Ready to publish; {n} datasets failed and keep their old data.")
        elif o:
            text = f"Ready to publish; {o} datasets have a failed optional step."
        else:
            text = "Ready to publish."
        ready = True
    if kind_of(status) == "test":
        text += " This is a test run."
    return ready, text


# --------------------------------------------------------------------------- the data
def load_side(data_dir: Path) -> dict:
    """What one side (served or candidate) holds: titles, years, canonical set, children, hashes."""
    import duckdb
    corpus = Path(data_dir) / "corpus"
    db_path = corpus / "metadata.duckdb"
    con = duckdb.connect(str(db_path), read_only=True)
    try:
        mat = {r[0]: {"title": r[1], "updated": r[2], "canonical": bool(r[3])} for r in con.execute(
            "SELECT matrix_code, matrix_name, ultima_actualizare, is_canonical FROM matrices").fetchall()}
        years = {r[0]: r[1] for r in con.execute("SELECT matrix_code, time_max_year FROM dataset_coverage").fetchall()}
        kids: dict[str, list] = {}
        for sub, parent in con.execute("SELECT sub_matrix_code, parent_matrix_code FROM dataset_splits").fetchall():
            kids.setdefault(parent, []).append(sub)
    finally:
        con.close()
    manifest = read_json(corpus / "generation-manifest.json", {})
    files = (manifest.get("parquet") or {}).get("files") or {}
    return {"mat": mat, "years": years, "kids": kids,
            "hashes": {k: v.get("sha256") for k, v in files.items()},
            "gen": manifest.get("generation_id") or "", "db_bytes": db_path.stat().st_size,
            "parquet_dir": corpus / "parquet"}


def latest_year(side: dict, code: str):
    y = side["years"].get(code)
    if y is None:
        ys = [side["years"][k] for k in side["kids"].get(code, []) if side["years"].get(k) is not None]
        y = max(ys) if ys else None
    return y


def family_hashes(side: dict, code: str) -> dict:
    return {k: side["hashes"].get(k) for k in [code, *sorted(side["kids"].get(code, []))]}


def row_fingerprint(path: Path):
    """(row count, order-free sum of row hashes) of one parquet, or None when it cannot be read.
    A refetch rewrites the file, so its sha256 changes even when every row is the same (VPS rehearsal 4)."""
    import duckdb
    if not path.exists():
        return None
    try:
        with duckdb.connect() as con:
            con.execute("SET memory_limit='512MB'")
            con.execute("SET threads=2")
            return tuple(con.execute("SELECT count(*), sum(hash(t)::HUGEINT) FROM read_parquet(?) t",
                                     [str(path)]).fetchone())
    except Exception:  # noqa: BLE001 - unreadable: do not call it unchanged
        return None


def same_rows(served: dict, cand: dict, code: str) -> bool:
    """True when every family member whose file hash differs still has the same rows on both sides."""
    old, new = family_hashes(served, code), family_hashes(cand, code)
    if old.keys() != new.keys():
        return False
    for k in old:
        if old[k] == new[k]:
            continue
        a = row_fingerprint(served["parquet_dir"] / f"{k}.parquet")
        if a is None or a != row_fingerprint(cand["parquet_dir"] / f"{k}.parquet"):
            return False
    return True


def changes(cand: dict, served: dict, touched: list) -> dict:
    parent_of = {k: p for p, ks in cand["kids"].items() for k in ks}
    parents = sorted({parent_of.get(c, c) for c in touched})
    groups = {"new_period": [], "revised": [], "no_change": []}
    for code in parents:
        if code not in served["mat"]:
            continue                                   # added: listed under "added"
        m = cand["mat"].get(code, {})
        before, after = latest_year(served, code), latest_year(cand, code)
        row = {"code": code, "title": m.get("title") or "", "year_before": before, "year_after": after,
               "updated": str(m["updated"]) if m.get("updated") else None}
        if before != after:
            groups["new_period"].append(row)
        elif family_hashes(served, code) != family_hashes(cand, code) and not same_rows(served, cand, code):
            groups["revised"].append(row)
        else:
            groups["no_change"].append(row)
    cset = {k for k, v in cand["mat"].items() if v["canonical"]}
    sset = {k for k, v in served["mat"].items() if v["canonical"]}
    title = lambda side, c: side["mat"][c]["title"] or ""  # noqa: E731
    return {"groups": groups,
            "added": [{"code": c, "title": title(cand, c)} for c in sorted(cset - sset)],
            "removed": [{"code": c, "title": title(served, c)} for c in sorted(sset - cset)]}


def kpi_words(status: dict, report: dict) -> dict:
    st = status.get("kpi_checks")
    st = st if isinstance(st, dict) else {}
    match, mismatch = st.get("match", 0), st.get("mismatch", 0)
    other = sum(v for k, v in st.items() if k not in ("match", "mismatch"))
    bad = sorted(c for c, r in (report.get("results") or {}).items() if r.get("status") == "mismatch")
    return {"match": match, "mismatch": mismatch, "not_checked": other, "mismatch_codes": bad}


def failed_rows(status: dict, state: dict, cand: dict, served: dict) -> list:
    feed = status.get("feed") or {}
    out = []
    for code in feed.get("failed") or []:
        m = cand["mat"].get(code) or served["mat"].get(code) or {}
        stage, why = None, None
        rec = (state.get("retry") or {}).get(code)
        if rec:
            stage, why = rec.get("stage"), rec.get("reason")
        else:
            for sname, s in ((state.get("matrices") or {}).get(code, {}).get("stages") or {}).items():
                if s.get("outcome") == "failed":
                    stage, why = sname, s.get("reason")
                    break
        out.append({"code": code, "title": m.get("title") or "", "stage": stage, "reason": why})
    return out


def git_subjects(repo: Path, old: str, new: str) -> tuple[list | None, str | None]:
    """(subjects, None) or (None, why not)."""
    try:
        r = subprocess.run(["git", "-C", str(repo), "log", "--oneline", f"{old}..{new}"],
                           capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError) as e:
        return None, f"git failed: {type(e).__name__}"
    if r.returncode != 0:
        return None, "this checkout does not know one of the two commits"
    return [ln for ln in r.stdout.splitlines() if ln.strip()], None


def code_section(status: dict, served_code: Path | None, repo: Path) -> dict:
    new = status.get("code_commit")
    old = None
    if served_code is not None:
        try:
            old = (Path(served_code) / "CODE_COMMIT").read_text().strip() or None
        except OSError:
            old = None
    sec = {"served": old, "candidate": new, "dirty": bool(status.get("code_dirty")), "subjects": None, "note": None}
    if not new:
        sec["note"] = "The candidate's code commit is not recorded in status.json."
    elif not old:
        sec["note"] = ("The commit of the code on the API is not known: the served release has no CODE_COMMIT file. "
                       "A release promoted from this version writes it.")
    elif old == new:
        sec["subjects"] = []
    else:
        sec["subjects"], why = git_subjects(repo, old, new)
        if why:
            sec["note"] = f"The commit list is not available: {why}."
    return sec


# --------------------------------------------------------------------------- the text
def line_of(row: dict) -> str:
    y = ""
    if row["year_before"] != row["year_after"]:
        y = f": {row['year_before'] if row['year_before'] is not None else '?'} -> {row['year_after'] if row['year_after'] is not None else '?'}"
    u = f" (INS update {row['updated']})" if row.get("updated") else ""
    return f"{row['code']} {row['title']}{y}{u}"


def human_size(n: int) -> str:
    return f"{n / 1e6:.0f} MB"


def build_summary(run_dir: Path, served_dir: Path, served_code: Path | None, repo: Path) -> dict:
    status = read_json(run_dir / "status.json", None)
    if not status:
        raise RuntimeError(f"no readable status.json in {run_dir}")
    ready, verdict = verdict_of(status)
    cand = load_side(run_dir / "data")
    served = load_side(served_dir)
    touched = list((status.get("touched") or {}).get("codes") or [])
    ch = changes(cand, served, touched)
    state = read_json(run_dir / "data" / "logs" / "update-pipeline-state.json", {})
    kpi = kpi_words(status, read_json(run_dir / "kpi-report.json", {}))
    failed = failed_rows(status, state, cand, served)
    code = code_section(status, served_code, repo)
    steps = [s for s in status.get("steps", []) if s.get("seconds") is not None]
    slow = max(steps, key=lambda s: s["seconds"]) if steps else None
    footer = {"run_id": status.get("run_id") or run_dir.name, "served_generation": served["gen"][:8],
              "candidate_generation": cand["gen"][:8], "db_bytes_before": served["db_bytes"],
              "db_bytes_after": cand["db_bytes"], "seconds": status.get("seconds"),
              "slowest_step": {"name": slow["name"], "seconds": slow["seconds"]} if slow else None}
    kind = kind_of(status)
    return {"run_id": footer["run_id"], "kind": kind, "kind_line": {"test": "TEST RUN", "code": "CODE RELEASE (same data, new code)"}.get(kind, "WEEKLY RUN"),
            "ready": ready, "verdict": verdict, "changes": ch["groups"], "added": ch["added"],
            "removed": ch["removed"], "kpi": kpi, "failed": failed, "code": code, "footer": footer,
            "dataset_lines": notification_lines(ch["groups"])}


def notification_lines(groups: dict) -> list:
    out = []
    for key, label in (("new_period", "New period"), ("revised", "Revised values"), ("no_change", "No visible change")):
        out += [f"{label}: {line_of(r)}" for r in groups[key]]
    return out


def _group(md: list, heading: str, rows: list, empty: str | None = None) -> None:
    md.append(f"### {heading} ({len(rows)})")
    if not rows and empty:
        md.append(empty)
    for r in rows[:MAX_LIST]:
        md.append(f"- {line_of(r)}")
    if len(rows) > MAX_LIST:
        md.append(f"- ... and {len(rows) - MAX_LIST} more")


def render_md(s: dict) -> str:
    md = [f"# Refresh candidate {s['run_id']}", "", f"**{s['kind_line']}**", "", f"**{s['verdict']}**", "",
          "## What changes for visitors"]
    g = s["changes"]
    _group(md, "New period", g["new_period"])
    _group(md, "Revised values, same period", g["revised"])
    _group(md, "No visible change", g["no_change"])
    md += ["", "## Datasets added or removed"]
    for key, label in (("added", "Added"), ("removed", "Removed")):
        rows = s[key]
        md.append(f"- {label}: {len(rows)}" + ("" if not rows else ""))
        for r in rows[:MAX_LIST]:
            md.append(f"  - {r['code']} {r['title']}")
        if len(rows) > MAX_LIST:
            md.append(f"  - ... and {len(rows) - MAX_LIST} more")
    k = s["kpi"]
    md += ["", "## Checks of our totals against INS",
           f"- INS's own total matches ours: {k['match']}",
           f"- Differs, so the site hides the KPI: {k['mismatch']}"
           + (f" ({', '.join(k['mismatch_codes'][:5])}{', ...' if len(k['mismatch_codes']) > 5 else ''})" if k["mismatch_codes"] else ""),
           f"- Not checked: {k['not_checked']}"]
    md += ["", "## Failed datasets"]
    if not s["failed"]:
        md.append("None.")
    for r in s["failed"][:MAX_LIST]:
        why = STAGE_WORDS.get(r["stage"], r["stage"] or "an unknown step")
        md.append(f"- {r['code']} {r['title']}: failed while {why}" + (f" ({r['reason']})" if r["reason"] else ""))
    if len(s["failed"]) > MAX_LIST:
        md.append(f"- ... and {len(s['failed']) - MAX_LIST} more")
    if s["failed"]:
        md.append("The site keeps the old data for these; the next run retries them.")
    c = s["code"]
    md += ["", "## Site and code changes"]
    if c["subjects"] is not None:
        if not c["subjects"]:
            md.append("No code change: the API runs this commit already.")
        for ln in c["subjects"][:MAX_LOG]:
            md.append(f"- {ln}")
        if len(c["subjects"]) > MAX_LOG:
            md.append(f"- ... and {len(c['subjects']) - MAX_LOG} more")
    if c["note"]:
        md.append(c["note"])
    if c["dirty"]:
        md.append("The checkout had uncommitted changes when the run started.")
    f = s["footer"]
    slow = f["slowest_step"]
    md += ["", "## Technical",
           f"- Run {f['run_id']}; generation {f['served_generation'] or '?'} (served) -> {f['candidate_generation'] or '?'} (candidate)",
           f"- Database {human_size(f['db_bytes_before'])} -> {human_size(f['db_bytes_after'])}",
           f"- Duration {f['seconds'] if f['seconds'] is not None else '?'} s"
           + (f"; slowest step {slow['name']} ({slow['seconds']} s)" if slow else "")]
    return "\n".join(md) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("run_dir")
    ap.add_argument("--served", required=True, help="the data folder the API serves now (pipeline/data)")
    ap.add_argument("--served-code", help="the served release folder (holds CODE_COMMIT)")
    ap.add_argument("--repo", default=str(Path(__file__).resolve().parent.parent), help="checkout for git log")
    a = ap.parse_args(argv)
    run_dir = Path(a.run_dir)
    s = build_summary(run_dir, Path(a.served), Path(a.served_code) if a.served_code else None, Path(a.repo))
    (run_dir / "summary.md").write_text(render_md(s), encoding="utf-8")
    (run_dir / "summary.json").write_text(json.dumps(s, indent=1, sort_keys=True, default=str) + "\n", encoding="utf-8")
    print(s["kind_line"], "|", s["verdict"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
