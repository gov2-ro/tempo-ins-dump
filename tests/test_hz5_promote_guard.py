"""promote.sh never uploads a subset static build over the whole site (VPS rehearsal 3, 2026-11-29).

refresh-run.py records the static scope; promote.sh refuses --apply with static unless the scope is
"full"; the notification of a subset run prints the --no-static command. Synthetic runs only."""
import fcntl
import importlib.util
import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
PROMOTE = ROOT / "scripts" / "deploy" / "hetzner" / "promote.sh"

pytestmark = pytest.mark.skipif(shutil.which("bash") is None, reason="needs bash")


@pytest.fixture(scope="module")
def rr():
    spec = importlib.util.spec_from_file_location("refresh_run_guard_t", ROOT / "scripts" / "refresh-run.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ------------------------------------------------------------------ promote.sh
def _gen_manifest(path, served=3, split=2):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"generation_id": "gen2", "parquet": {"by_category": {
        "served_canonical": served, "registered_split": split, "noncanonical_parent": 7, "leftover": 1}}}))


def _run_folder(tmp_path, scope="full", n_static=5, **extra):
    """A finished candidate run under BASE/pipeline, built on the generation pipeline/data has now.
    The run's generation serves 5 datasets (3 canonical + 2 split children); its static build has
    n_static of them."""
    base = tmp_path / "opt"
    pipe = base / "pipeline"
    (pipe / "data" / "corpus").mkdir(parents=True)
    (pipe / "data" / "corpus" / "generation-manifest.json").write_text(json.dumps({"generation_id": "gen1"}))
    run = pipe / "runs" / "r1"
    (run / "release" / "data").mkdir(parents=True)
    (run / "release" / "code" / "app").mkdir(parents=True)
    (run / "release" / "data" / "MANIFEST.json").write_text(json.dumps({"generation": {"id": "gen1abcdef"}}))
    (run / "static").mkdir()
    files = {f"policy/C{i}.json.gz": ["x", 1] for i in range(n_static)}
    files.update({"data/C0.bin.gz": ["x", 1], "policy/sub/x.json.gz": ["x", 1], "index.html": ["x", 1]})
    (run / "static" / "static-manifest.json").write_text(json.dumps({"schema": 1, "files": files}))
    _gen_manifest(run / "data" / "corpus" / "generation-manifest.json")
    status = {"outcome": "candidate", "base_generation": "gen1", **extra}
    if scope is not None:
        status["static_scope"] = scope
    (run / "status.json").write_text(json.dumps(status))
    return base


def _promote(base, *args):
    return subprocess.run(["bash", str(PROMOTE), "--base", str(base), *args, "r1"],
                          capture_output=True, text=True, timeout=60)


class _HeldLock:
    """Hold pipeline/run.lock: promote.sh then stops at its lock check, right after the scope guard."""
    def __init__(self, base):
        self.fh = open(base / "pipeline" / "run.lock", "w")
        fcntl.flock(self.fh, fcntl.LOCK_EX | fcntl.LOCK_NB)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.fh.close()


@pytest.mark.parametrize("scope", ["subset", None])
@pytest.mark.parametrize("mode", [[], ["--static-only"]])
def test_apply_refuses_a_static_build_that_is_not_full(tmp_path, scope, mode):
    base = _run_folder(tmp_path, scope=scope, static_codes=["A", "B"] if scope else None)
    r = _promote(base, "--apply", *mode)
    assert r.returncode == 1
    assert f"static scope '{scope or 'unknown'}', not 'full'" in r.stderr and "--no-static" in r.stderr
    assert not (base / "pipeline" / "run.lock").exists()          # stopped before the lock, the swap, the upload
    assert not (base / "releases").exists()


@pytest.mark.parametrize("scope,args", [("full", ["--apply"]), ("subset", ["--apply", "--no-static"]),
                                        (None, ["--apply", "--no-static"])])
def test_a_full_build_or_no_static_passes_the_guard(tmp_path, scope, args):
    base = _run_folder(tmp_path, scope=scope)
    with _HeldLock(base):
        r = _promote(base, *args)
    assert r.returncode == 1 and "holds" in r.stderr and "run.lock" in r.stderr    # the next check
    assert "static scope" not in r.stderr + r.stdout


def test_dry_run_of_a_subset_warns_and_does_not_refuse(tmp_path):
    base = _run_folder(tmp_path, scope="subset")
    with _HeldLock(base):
        r = _promote(base)
    assert "WARNING: static scope 'subset'" in r.stdout
    assert "holds" in r.stderr                                    # it went on to the lock check


# ------------------------------------------------------------------ refresh-run.py
def test_promote_command_of_a_subset_run_has_no_static_upload(rr):
    assert rr.promote_command("r1", "full") == "bash scripts/deploy/hetzner/promote.sh --apply r1"
    assert rr.promote_command("r1", "subset") == "bash scripts/deploy/hetzner/promote.sh --apply --no-static r1"


def _working_data(tmp_path):
    d = tmp_path / "base" / "data"
    (d / "corpus" / "parquet").mkdir(parents=True)
    (d / "corpus" / "metadata.duckdb").write_bytes(b"db")
    (d / "logs").mkdir()
    (d / "logs" / "update-pipeline-state.json").write_text("{}")
    return tmp_path / "base"


def _candidate_run(rr, tmp_path, monkeypatch, *extra):
    """A whole run with every subprocess step faked; returns (status, notifications, steps)."""
    base = _working_data(tmp_path)
    msgs, seen = [], []
    monkeypatch.setattr(rr, "notify", msgs.append)
    monkeypatch.setattr(rr, "touched_codes", lambda rdata, since: ["A"])
    monkeypatch.setattr(rr, "clear_stale_dim_checks", lambda db, codes: None)
    monkeypatch.setattr(rr, "build_candidate", lambda run_dir, code: None)
    monkeypatch.setattr(rr, "generation_id", lambda stage: "gen2abcdef")

    def step(self, name, cmd, *, cwd=None, env_extra=None, required=True, ok_codes=(0,)):
        self.n += 1
        cmd = [str(c) for c in cmd]
        seen.append((name, cmd))
        if name == "feed":
            rdata = Path(env_extra["TEMPO_PIPELINE_DATA_DIR"])
            (rdata / "logs" / "update-pipeline-state.json").write_text(json.dumps(
                {"retry": {}, "last_run": {"started": "2999-01-01T00:00:00", "processed": 1, "failed": [],
                                           "empty": [], "optional_failed": []}}))
        elif name == "compact":
            Path(cmd[3]).write_bytes(b"compact")
        elif name == "manifest":
            Path(cmd[cmd.index("--out") + 1]).write_text("{}")
        self.status["steps"].append({"name": name, "rc": 0})
        return 0

    monkeypatch.setattr(rr.Runner, "step", step)
    assert rr.main(["--base", str(base), "--force", "--sweep", "no", "--run-id", "r1", *extra]) == 0
    return json.loads((base / "status.json").read_text()), msgs, dict(seen)


def test_subset_run_records_its_scope_and_prints_the_no_static_command(rr, tmp_path, monkeypatch):
    st, msgs, seen = _candidate_run(rr, tmp_path, monkeypatch, "--static-codes", "A, B")
    assert st["outcome"] == "candidate"
    assert st["static_scope"] == "subset" and st["static_codes"] == ["A", "B"]
    assert st["promote"] == "bash scripts/deploy/hetzner/promote.sh --apply --no-static r1"
    assert len(msgs) == 1 and "--apply --no-static r1" in msgs[0] and "promote.sh --apply r1" not in msgs[0]
    assert "--codes" in seen["static-build"]


def test_full_run_records_full_scope(rr, tmp_path, monkeypatch):
    st, msgs, seen = _candidate_run(rr, tmp_path, monkeypatch, "--no-api-parity")
    assert st["static_scope"] == "full" and st["static_codes"] == []
    assert st["promote"] == "bash scripts/deploy/hetzner/promote.sh --apply r1"
    assert "promote.sh --apply r1" in msgs[0] and "subset" not in msgs[0]
    assert "--codes" not in seen["static-build"]
    # the static Ask page reaches the API only when the build names its origin (lost from 2026-12 VPS builds)
    sb = seen["static-build"]
    assert sb[sb.index("--api-origin") + 1] == "https://api-ins.gov2.ro"


# ------------------------------------------------------------------ the dataset count (second check)
def test_apply_refuses_a_full_scope_build_with_fewer_datasets_than_served(tmp_path):
    base = _run_folder(tmp_path, scope="full", n_static=4)
    r = _promote(base, "--apply")
    assert r.returncode == 1
    assert "the static build has 4 datasets, the generation serves 5" in r.stderr and "--no-static" in r.stderr
    assert not (base / "pipeline" / "run.lock").exists() and not (base / "releases").exists()
    with _HeldLock(base):
        assert "holds" in _promote(base, "--apply", "--no-static").stderr       # --no-static is unaffected


def test_apply_refuses_when_the_counts_cannot_be_read(tmp_path):
    base = _run_folder(tmp_path)
    (base / "pipeline" / "runs" / "r1" / "data" / "corpus" / "generation-manifest.json").unlink()
    r = _promote(base, "--apply")
    assert r.returncode == 1 and "cannot count the datasets" in r.stderr


def test_dry_run_warns_about_a_short_static_build(tmp_path):
    base = _run_folder(tmp_path, scope="full", n_static=1)
    with _HeldLock(base):
        r = _promote(base)
    assert "WARNING: the static build has 1 datasets, the generation serves 5" in r.stdout
    assert "holds" in r.stderr


def test_static_only_after_a_promote_counts_against_the_promoted_data(tmp_path):
    base = _run_folder(tmp_path, scope="full", n_static=5)
    run = base / "pipeline" / "runs" / "r1"
    shutil.rmtree(run / "data")                                    # promoted: the run's data is pipeline/data
    _gen_manifest(base / "pipeline" / "data" / "corpus" / "generation-manifest.json", served=4, split=2)
    r = _promote(base, "--apply", "--static-only")
    assert r.returncode == 1 and "has 5 datasets, the generation serves 6" in r.stderr
    _gen_manifest(base / "pipeline" / "data" / "corpus" / "generation-manifest.json", served=3, split=2)
    with _HeldLock(base):
        assert "holds" in _promote(base, "--apply", "--static-only").stderr


# ------------------------------------------------------------------ HZ-5c: the candidate summary
def test_candidate_without_a_summary_keeps_its_outcome_and_says_so(rr, tmp_path, monkeypatch):
    st, msgs, seen = _candidate_run(rr, tmp_path, monkeypatch, "--no-api-parity")    # the faked summary step writes nothing
    assert st["outcome"] == "candidate" and st["kind"] == "weekly"
    assert "summary" in seen and "--served" in seen["summary"]
    assert msgs[0].startswith("WEEKLY RUN\nSummary unavailable (see ") and "-summary.log" in msgs[0]
    assert "Gates passed." in msgs[0] and "promote.sh --apply r1" in msgs[0]
    assert st["steps"][-1]["name"] == "summary"                                       # recorded in the final status


def test_summary_that_raises_does_not_fail_the_run(rr, tmp_path, monkeypatch):
    def boom(*a, **k):
        raise OSError("disk full")
    monkeypatch.setattr(rr, "run_summary", boom)
    st, msgs, _ = _candidate_run(rr, tmp_path, monkeypatch, "--no-api-parity")
    assert st["outcome"] == "candidate" and msgs[0].startswith("WEEKLY RUN\nSummary unavailable.")


def test_candidate_with_a_summary_notifies_kind_verdict_and_both_commands(rr, tmp_path, monkeypatch):
    summary = {"kind_line": "TEST RUN", "verdict": "Do not publish: the static site holds only 2 datasets. This is a test run.",
               "dataset_lines": ["New period: A Title: 2024 -> 2025"]}
    monkeypatch.setattr(rr, "run_summary", lambda *a, **k: (summary, Path("x.log")))
    st, msgs, _ = _candidate_run(rr, tmp_path, monkeypatch, "--static-codes", "A,B")
    lines = msgs[0].split("\n")
    assert lines[:3] == ["TEST RUN", summary["verdict"], "New period: A Title: 2024 -> 2025"]
    assert lines[-2:] == ["Full summary: bash scripts/deploy/hetzner/promote.sh r1 (dry run)",
                          "Approve: bash scripts/deploy/hetzner/promote.sh --apply --no-static r1"]
    assert st["kind"] == "test" and len(msgs[0].encode()) < 3500


def test_status_records_the_code_commit(rr, tmp_path, monkeypatch):
    monkeypatch.setattr(rr, "git_commit", lambda d: ("abc123", True))
    st, _, _ = _candidate_run(rr, tmp_path, monkeypatch, "--no-api-parity")
    assert st["code_commit"] == "abc123" and st["code_dirty"] is True


def test_candidate_code_folder_names_its_commit(rr, tmp_path):
    out = rr.build_candidate(tmp_path, ROOT)
    sha = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    assert (out / "CODE_COMMIT").read_text().strip() == sha


def test_dry_run_prints_the_summary_first_and_apply_does_not(tmp_path):
    base = _run_folder(tmp_path, scope="full")
    (base / "pipeline" / "runs" / "r1" / "summary.md").write_text("# Refresh candidate r1\n**Ready to publish.**\n")
    with _HeldLock(base):
        r = _promote(base)
        assert r.stdout.startswith("# Refresh candidate r1\n**Ready to publish.**")
        assert "holds" in r.stderr                                    # the guards still run after the summary
        assert "Ready to publish." not in _promote(base, "--apply").stdout


def test_dry_run_without_a_summary_file_is_unchanged(tmp_path):
    base = _run_folder(tmp_path, scope="full")
    with _HeldLock(base):
        r = _promote(base)
    assert "Refresh candidate" not in r.stdout and "holds" in r.stderr


# ------------------------------------------------------------------ Hungarian texts from the translation cache
def test_run_applies_the_hungarian_cache_without_api_calls(rr, tmp_path, monkeypatch):
    cache = tmp_path / "hu-cache.jsonl"
    cache.write_text("")
    monkeypatch.setenv("TEMPO_HU_CACHE", str(cache))
    st, _, seen = _candidate_run(rr, tmp_path, monkeypatch, "--no-api-parity")
    cmd = seen["hu-apply"]
    assert cmd[1].endswith("translate-labels-hu.py") and "--apply-only" in cmd
    assert cmd[cmd.index("--cache") + 1] == str(cache) and cmd[cmd.index("--db") + 1].endswith("corpus/metadata.duckdb")
    names = [s["name"] for s in st["steps"]]
    assert names.index("hu-apply") < names.index("compact")       # in the DB before the manifest hashes it


def test_run_without_a_hungarian_cache_notes_it_and_goes_on(rr, tmp_path, monkeypatch):
    monkeypatch.delenv("TEMPO_HU_CACHE", raising=False)
    st, _, seen = _candidate_run(rr, tmp_path, monkeypatch, "--no-api-parity")
    assert "hu-apply" not in seen and st["outcome"] == "candidate"
    assert any("no Hungarian cache" in n for n in st["notes"])


# ------------------------------------------------------------------ code-only release (INS down, code ready)
def test_code_only_run_skips_ins_and_keeps_the_data_refresh_pending(rr, tmp_path, monkeypatch):
    cache = tmp_path / "hu-cache.jsonl"
    cache.write_text("")
    monkeypatch.setenv("TEMPO_HU_CACHE", str(cache))
    (tmp_path / "base").mkdir()
    (tmp_path / "base" / "status.json").write_text(json.dumps({"pending_since": "2026-12-03", "probe_failures": 1}))
    st, msgs, seen = _candidate_run(rr, tmp_path, monkeypatch, "--code-only", "--no-api-parity")
    assert not {"probe", "feed", "sweep", "cleanup-retired", "kpi-collect", "kpi-check"} & set(seen)
    assert {"hu-apply", "compact", "manifest", "static-build", "release-check-static"} <= set(seen)
    assert st["outcome"] == "candidate" and st["kind"] == "code" and st["touched"]["count"] == 0
    assert st["pending_since"] == "2026-12-03"            # the owed data refresh stays due for the cron
    assert st["last_candidate_run_id"] == "r1" and st["promote"] == "bash scripts/deploy/hetzner/promote.sh --apply r1"
