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
def _run_folder(tmp_path, scope="full", **extra):
    """A finished candidate run under BASE/pipeline, built on the generation pipeline/data has now."""
    base = tmp_path / "opt"
    pipe = base / "pipeline"
    (pipe / "data" / "corpus").mkdir(parents=True)
    (pipe / "data" / "corpus" / "generation-manifest.json").write_text(json.dumps({"generation_id": "gen1"}))
    run = pipe / "runs" / "r1"
    (run / "release" / "data").mkdir(parents=True)
    (run / "release" / "code" / "app").mkdir(parents=True)
    (run / "release" / "data" / "MANIFEST.json").write_text(json.dumps({"generation": {"id": "gen1abcdef"}}))
    (run / "static").mkdir()
    (run / "static" / "static-manifest.json").write_text("{}")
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
