"""HZ-5c: the plain-language summary of a refresh candidate. Synthetic DuckDB files and manifests in tmp_path."""
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import duckdb
import pytest

ROOT = Path(__file__).resolve().parent.parent


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def cs():
    return _load("candidate_summary_t", "scripts/candidate-summary.py")


@pytest.fixture(scope="module")
def rr():
    return _load("refresh_run_c_t", "scripts/refresh-run.py")


def _side(root: Path, gen: str, matrices, coverage, splits, hashes, state=None):
    """matrices: {code: (title, 'YYYY-MM-DD', canonical)}; coverage: {code: year}; splits: [(sub, parent)]."""
    corpus = root / "corpus"
    corpus.mkdir(parents=True)
    con = duckdb.connect(str(corpus / "metadata.duckdb"))
    con.execute("CREATE TABLE matrices (matrix_code VARCHAR, matrix_name VARCHAR, ultima_actualizare DATE, is_canonical BOOLEAN)")
    con.execute("CREATE TABLE dataset_coverage (matrix_code VARCHAR, time_max_year INTEGER)")
    con.execute("CREATE TABLE dataset_splits (sub_matrix_code VARCHAR, parent_matrix_code VARCHAR)")
    for c, (t, d, k) in matrices.items():
        con.execute("INSERT INTO matrices VALUES (?, ?, ?, ?)", [c, t, d, k])
    for c, y in coverage.items():
        con.execute("INSERT INTO dataset_coverage VALUES (?, ?)", [c, y])
    for sub, parent in splits:
        con.execute("INSERT INTO dataset_splits VALUES (?, ?)", [sub, parent])
    con.close()
    (corpus / "generation-manifest.json").write_text(json.dumps({
        "generation_id": gen, "parquet": {"files": {k: {"sha256": v} for k, v in hashes.items()}}}))
    if state is not None:
        (root / "logs").mkdir()
        (root / "logs" / "update-pipeline-state.json").write_text(json.dumps(state))
    return root


def _status(**kw):
    st = {"run_id": "r1", "outcome": "candidate", "static_scope": "full", "static_codes": [],
          "touched": {"count": 6, "codes": ["P1", "P1_a", "P1_b", "Q1", "R1", "N1"]},
          "steps": [{"name": "feed", "rc": 0, "seconds": 5.0}, {"name": "static-build", "rc": 0, "seconds": 90.5}],
          "feed": {"failed": [], "optional_failed": []}, "api_parity": "run", "kpi_checks": {"match": 1},
          "seconds": 120, "kind": "weekly"}
    st.update(kw)
    return st


def _run(tmp_path, **status_kw):
    """A run folder (candidate data inside) and a served data folder."""
    served = _side(tmp_path / "served", "aaaaaaaa11", {
        "P1": ("Parent", "2025-01-01", False), "P1_a": ("Parent a", "2025-01-01", True),
        "P1_b": ("Parent b", "2025-01-01", True), "Q1": ("Revised one", "2025-01-01", True),
        "R1": ("Same one", "2025-01-01", True), "D1": ("Dropped one", "2020-01-01", True),
        "F1": ("Failing one", "2025-01-01", True)},
        {"P1_a": 2024, "P1_b": 2023, "Q1": 2024, "R1": 2024, "D1": 2019, "F1": 2024},
        [("P1_a", "P1"), ("P1_b", "P1")],
        {"P1": "h0", "P1_a": "a1", "P1_b": "b1", "Q1": "q1", "R1": "r1", "D1": "d1", "F1": "f1"})
    run = tmp_path / "run"
    run.mkdir()
    _side(run / "data", "bbbbbbbb22", {
        "P1": ("Parent", "2026-11-04", False), "P1_a": ("Parent a", "2026-11-04", True),
        "P1_b": ("Parent b", "2026-11-04", True), "Q1": ("Revised one", "2026-11-04", True),
        "R1": ("Same one", "2025-01-01", True), "N1": ("New one", "2026-11-04", True),
        "F1": ("Failing one", "2025-01-01", True)},
        {"P1_a": 2025, "P1_b": 2023, "Q1": 2024, "R1": 2024, "N1": 2025, "F1": 2024},
        [("P1_a", "P1"), ("P1_b", "P1")],
        {"P1": "h0", "P1_a": "a2", "P1_b": "b1", "Q1": "q2", "R1": "r1", "N1": "n1", "F1": "f1"},
        state={"retry": {"F1": {"stage": "9-csv-to-parquet", "reason": "bad csv"}}, "matrices": {}})
    (run / "status.json").write_text(json.dumps(_status(**status_kw)))
    return run, served


# ------------------------------------------------------------------ the content
def test_groups_added_removed_failed_and_split_parent(cs, tmp_path):
    run, served = _run(tmp_path, feed={"failed": ["F1"], "optional_failed": []}, outcome="candidate_with_failures",
                       kpi_checks={"match": 3, "mismatch": 1, "unresolved": 2})
    (run / "kpi-report.json").write_text(json.dumps({"results": {"Q1": {"status": "mismatch"}, "R1": {"status": "match"}}}))
    s = cs.build_summary(run, served, None, ROOT)
    g = s["changes"]
    # the split parent shows once, with the children's latest year; the children are folded under it
    assert [(r["code"], r["year_before"], r["year_after"]) for r in g["new_period"]] == [("P1", 2024, 2025)]
    assert [r["code"] for r in g["revised"]] == ["Q1"] and [r["code"] for r in g["no_change"]] == ["R1"]
    assert g["new_period"][0]["updated"] == "2026-11-04"
    assert [r["code"] for r in s["added"]] == ["N1"] and [r["code"] for r in s["removed"]] == ["D1"]
    assert s["failed"] == [{"code": "F1", "title": "Failing one", "stage": "9-csv-to-parquet", "reason": "bad csv"}]
    assert s["kpi"] == {"match": 3, "mismatch": 1, "not_checked": 2, "mismatch_codes": ["Q1"]}
    assert s["verdict"] == "Ready to publish; 1 dataset failed and keeps its old data."
    assert s["footer"]["served_generation"] == "aaaaaaaa" and s["footer"]["candidate_generation"] == "bbbbbbbb"
    assert s["footer"]["slowest_step"] == {"name": "static-build", "seconds": 90.5}


def test_a_child_only_hash_change_counts_as_revised_values_of_the_parent(cs, tmp_path):
    run, served = _run(tmp_path)
    side = json.loads((run / "data" / "corpus" / "generation-manifest.json").read_text())
    side["parquet"]["files"]["P1_a"]["sha256"] = "a1"             # same hash as served: P1's family is unchanged
    side["parquet"]["files"]["P1_b"]["sha256"] = "b9"
    (run / "data" / "corpus" / "generation-manifest.json").write_text(json.dumps(side))
    con = duckdb.connect(str(run / "data" / "corpus" / "metadata.duckdb"))
    con.execute("UPDATE dataset_coverage SET time_max_year = 2024 WHERE matrix_code = 'P1_a'")
    con.close()
    g = cs.build_summary(run, served, None, ROOT)["changes"]
    assert [r["code"] for r in g["revised"]] == ["P1", "Q1"] and g["new_period"] == []


def test_main_writes_md_and_json_and_stays_short(cs, tmp_path):
    run, served = _run(tmp_path)
    assert cs.main([str(run), "--served", str(served)]) == 0
    md = (run / "summary.md").read_text()
    assert md.index("WEEKLY RUN") < md.index("Ready to publish.") < md.index("## What changes for visitors")
    for h in ("New period", "Revised values, same period", "No visible change", "## Datasets added or removed",
              "## Checks of our totals against INS", "## Failed datasets", "## Site and code changes", "## Technical"):
        assert h in md
    assert "P1 Parent: 2024 -> 2025 (INS update 2026-11-04)" in md
    assert md.count("\n") < 60
    assert json.loads((run / "summary.json").read_text())["run_id"] == "r1"


def test_a_long_group_lists_25_and_counts_the_rest(cs, tmp_path):
    run, served = _run(tmp_path)
    s = cs.build_summary(run, served, None, ROOT)
    s["changes"]["no_change"] = [{"code": f"X{i}", "title": "t", "year_before": 1, "year_after": 1, "updated": None}
                                 for i in range(30)]
    md = cs.render_md(s)
    assert "X24" in md and "X25" not in md and "... and 5 more" in md


def test_unreadable_candidate_raises_so_the_step_fails(cs, tmp_path):
    run, served = _run(tmp_path)
    (run / "data" / "corpus" / "metadata.duckdb").unlink()
    with pytest.raises(Exception):
        cs.build_summary(run, served, None, ROOT)


# ------------------------------------------------------------------ the code section
def _git_repo(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()

    def g(*a):
        return subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", *a],
                              check=True, capture_output=True, text=True).stdout.strip()
    g("init", "-q")
    shas = []
    for msg in ("first", "second change", "third change"):
        (repo / "f").write_text(msg)
        g("add", "f")
        g("commit", "-q", "-m", msg)
        shas.append(g("rev-parse", "HEAD"))
    return repo, shas


def test_code_changes_come_from_git_between_the_served_and_candidate_commits(cs, tmp_path):
    repo, shas = _git_repo(tmp_path)
    rel = tmp_path / "current"
    rel.mkdir()
    (rel / "CODE_COMMIT").write_text(shas[0] + "\n")
    sec = cs.code_section({"code_commit": shas[2]}, rel, repo)
    assert [ln.split(" ", 1)[1] for ln in sec["subjects"]] == ["third change", "second change"] and sec["note"] is None
    nofile = cs.code_section({"code_commit": shas[2]}, tmp_path / "none", repo)   # unknown: say so, do not guess
    assert nofile["subjects"] is None and "not known" in nofile["note"]
    assert "not recorded" in cs.code_section({}, rel, repo)["note"]
    unknown = cs.code_section({"code_commit": shas[2]}, rel, tmp_path)            # a folder with no such commit
    assert unknown["subjects"] is None and "does not know" in unknown["note"]
    (rel / "CODE_COMMIT").write_text(shas[2])
    assert cs.code_section({"code_commit": shas[2]}, rel, repo)["subjects"] == []


# ------------------------------------------------------------------ the verdict, one case per rule
@pytest.mark.parametrize("kw,ready,text", [
    ({}, True, "Ready to publish."),
    ({"outcome": "candidate_with_failures", "feed": {"failed": ["A", "B"], "optional_failed": []}}, True,
     "Ready to publish; 2 datasets failed and keep their old data."),
    ({"static_scope": "subset", "static_codes": ["A", "B", "C"]}, False,
     "Do not publish: the static site holds only 3 datasets."),
    ({"static_scope": None}, False, "Do not publish: the static site scope is not recorded."),
    ({"touched": {"count": 0, "codes": []}}, False, "Do not publish: no dataset changed."),
    # a code release keeps the served data on purpose
    ({"touched": {"count": 0, "codes": []}, "kind": "code"}, True, "Ready to publish."),
    ({"steps": [{"name": "feed", "rc": 1}, {"name": "audit", "rc": 2}]}, False, "Do not publish: a check failed: audit."),
    ({"steps": [{"name": "feed", "rc": 1}]}, True, "Ready to publish."),                   # feed exit 1 is tolerated
    ({"api_parity": "SKIPPED (node missing)"}, False,
     "Do not publish: a check did not run: the static API parity check."),
    ({"outcome": "failed"}, False, "Do not publish: the run has no candidate (outcome: failed)."),
    # the first reason that applies: a subset build wins over a failed step
    ({"static_scope": "subset", "static_codes": ["A"], "steps": [{"name": "audit", "rc": 2}]}, False,
     "Do not publish: the static site holds only 1 datasets."),
])
def test_verdict_rules(cs, kw, ready, text):
    assert cs.verdict_of(_status(**kw)) == (ready, text)


def test_a_test_run_says_so(cs):
    assert cs.kind_of({"kind": "test"}) == "test"
    assert cs.kind_of({"args": {"matrix": "A"}}) == "test" and cs.kind_of({"args": {"static_codes": "A"}}) == "test"
    assert cs.kind_of({"args": {}}) == "weekly"
    assert cs.verdict_of(_status(kind="test"))[1] == "Ready to publish. This is a test run."


def test_the_verdict_reads_status_json_only(cs, tmp_path):
    run, served = _run(tmp_path, touched={"count": 0, "codes": []})
    assert cs.build_summary(run, served, None, ROOT)["verdict"] == "Do not publish: no dataset changed."


# ------------------------------------------------------------------ the notification
def _summary(n_lines=8, **kw):
    s = {"kind_line": "WEEKLY RUN", "verdict": "Ready to publish.",
         "dataset_lines": [f"New period: C{i} {'T' * 200}: 2024 -> 2025" for i in range(n_lines)]}
    s.update(kw)
    return s


def test_notification_has_kind_verdict_five_lines_and_both_commands(rr):
    st = {"promote": "bash scripts/deploy/hetzner/promote.sh --apply r1", "message": "old", "kind": "weekly"}
    body = rr.candidate_message(st, _summary(), Path("/x/09-summary.log"), "r1")
    lines = body.split("\n")
    assert lines[:2] == ["WEEKLY RUN", "Ready to publish."]
    assert sum(ln.startswith("New period") for ln in lines) == 5 and "... and 3 more" in lines
    assert lines[-2] == "Full summary: bash scripts/deploy/hetzner/promote.sh r1 (dry run)"
    assert lines[-1] == "Approve: bash scripts/deploy/hetzner/promote.sh --apply r1"
    assert all(len(ln) <= 110 for ln in lines[2:7])


def test_notification_stays_under_the_limit_even_for_a_huge_verdict(rr):
    st = {"promote": "bash scripts/deploy/hetzner/promote.sh --apply r1", "message": "old"}
    body = rr.candidate_message(st, _summary(verdict="V" * 6000), None, "r1")
    assert len(body.encode()) <= 3500


def test_notification_without_a_summary_names_the_log_and_keeps_the_old_message(rr):
    st = {"promote": "bash scripts/deploy/hetzner/promote.sh --apply r1",
          "message": "TEMPO refresh r1: candidate. Gates passed.", "kind": "test"}
    body = rr.candidate_message(st, None, Path("/runs/r1/logs/20-summary.log"), "r1")
    assert body.startswith("TEST RUN\nSummary unavailable (see /runs/r1/logs/20-summary.log).")
    assert "Gates passed." in body and "promote.sh r1" in body


def test_a_rewritten_file_with_the_same_rows_is_no_visible_change(cs, tmp_path):
    """VPS rehearsal 4: a refetch changes the parquet sha256 although every row is the same."""
    run, served = _run(tmp_path)

    def write(side_root, rows):
        pq = side_root / "corpus" / "parquet"
        pq.mkdir(exist_ok=True)
        con = duckdb.connect()
        con.execute("CREATE TABLE t (geo VARCHAR, year INTEGER, v DOUBLE)")
        con.executemany("INSERT INTO t VALUES (?, ?, ?)", rows)
        con.execute(f"COPY (SELECT * FROM t) TO '{pq / 'Q1.parquet'}' (FORMAT parquet)")
        con.close()

    rows = [("RO", 2024, 1.0), ("B", 2024, 2.0)]
    write(served, rows)
    write(run / "data", list(reversed(rows)))                    # other row order, other bytes, same rows
    g = cs.build_summary(run, served, None, ROOT)["changes"]
    assert "Q1" in [r["code"] for r in g["no_change"]] and "Q1" not in [r["code"] for r in g["revised"]]

    write(run / "data", [("RO", 2024, 1.0), ("B", 2024, 2.5)])   # one value differs
    g = cs.build_summary(run, served, None, ROOT)["changes"]
    assert "Q1" in [r["code"] for r in g["revised"]]
