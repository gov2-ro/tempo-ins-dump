"""`refresh-run.py --pages-only`, `promote.sh` for a pages run and `deploy-static.sh --link-dest`.

Synthetic BASE and a throw-away git repository. No VPS, no DreamHost, no live corpus."""
import importlib.util
import json
import os
import shutil
import stat
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
PROMOTE_DIR = ROOT / "scripts" / "deploy" / "hetzner"

needs_bash = pytest.mark.skipif(shutil.which("bash") is None, reason="needs bash")


@pytest.fixture(scope="module")
def rr():
    spec = importlib.util.spec_from_file_location("refresh_run_pages_t", ROOT / "scripts" / "refresh-run.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", *args],
                          capture_output=True, text=True, check=True).stdout.strip()


def _commit(repo, files: dict, msg="c"):
    for rel, text in files.items():
        p = repo / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
        _git(repo, "add", rel)
    _git(repo, "commit", "-q", "-m", msg)
    return _git(repo, "rev-parse", "HEAD")


@pytest.fixture
def world(tmp_path):
    """A repo with a base commit, and BASE with a promoted full run built at that commit."""
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init", "-q")
    c1 = _commit(repo, {"app/static/a.html": "a", "app/main.py": "m", "app/routers/pages.py": "p"})
    base = tmp_path / "pipeline"
    (base / "data" / "corpus").mkdir(parents=True)
    (base / "data" / "corpus" / "generation-manifest.json").write_text(json.dumps({"generation_id": "gen1"}))
    r0 = base / "runs" / "r0"
    (r0 / "static").mkdir(parents=True)
    (r0 / "static" / "static-manifest.json").write_text("{}")
    (r0 / "static" / "build.json").write_text(json.dumps({"commit": c1, "generation": {"id": "gen1"}}))
    (r0 / "status.json").write_text(json.dumps({"static_scope": "full", "outcome": "candidate"}))
    (r0 / "PROMOTED").write_text("2026-12-01T10:00:00Z")
    return {"repo": repo, "base": base, "c1": c1, "tmp": tmp_path}


# ------------------------------------------------------------------ refusals
def test_refuses_with_no_promoted_base(rr, world):
    (world["base"] / "runs" / "r0" / "PROMOTED").unlink()
    run, why = rr.pages_only_refusal(world["base"], world["base"] / "data", world["repo"])
    assert run is None and "no base build" in why and "--code-only" in why


def test_refuses_a_base_that_is_not_a_full_gated_build(rr, world):
    (world["base"] / "runs" / "r0" / "status.json").write_text(json.dumps({"static_scope": "subset"}))
    assert "no base build" in rr.pages_only_refusal(world["base"], world["base"] / "data", world["repo"])[1]


def test_refuses_a_disallowed_path_and_names_it(rr, world):
    _commit(world["repo"], {"app/static/a.html": "a2", "app/main.py": "m2", "scripts/x.py": "x"})
    run, why = rr.pages_only_refusal(world["base"], world["base"] / "data", world["repo"])
    assert run is None and "app/main.py" in why and "scripts/x.py" in why and "--code-only" in why
    assert "app/static/a.html" not in why


def test_refuses_a_dirty_checkout(rr, world):
    (world["repo"] / "app" / "static" / "a.html").write_text("dirty")
    run, why = rr.pages_only_refusal(world["base"], world["base"] / "data", world["repo"])
    assert run is None and "uncommitted" in why


def test_refuses_another_generation(rr, world):
    (world["base"] / "data" / "corpus" / "generation-manifest.json").write_text(json.dumps({"generation_id": "gen2"}))
    run, why = rr.pages_only_refusal(world["base"], world["base"] / "data", world["repo"])
    assert run is None and "gen1" in why and "gen2" in why


def test_allows_pages_and_docs_changes(rr, world):
    _commit(world["repo"], {"app/static/a.html": "a2", "app/routers/pages.py": "p2", "docs/x.md": "d",
                            "README.md": "r", "tests/test_x.py": "t", "deploy/static/.htaccess": "h"})
    run, why = rr.pages_only_refusal(world["base"], world["base"] / "data", world["repo"])
    assert why == "" and run.name == "r0"


def test_the_newest_promoted_run_is_the_base(rr, world):
    r1 = world["base"] / "runs" / "r1"
    shutil.copytree(world["base"] / "runs" / "r0", r1)
    (r1 / "PROMOTED").write_text("2026-12-05T10:00:00Z")
    assert rr.find_base_build(world["base"])[0].name == "r1"


# ------------------------------------------------------------------ the run
def _run(rr, world, monkeypatch, *extra):
    msgs, seen = [], []
    monkeypatch.setattr(rr, "CODE", world["repo"])
    monkeypatch.setattr(rr, "notify", msgs.append)

    def step(self, name, cmd, *, cwd=None, env_extra=None, required=True, ok_codes=(0,)):
        self.n += 1
        seen.append((name, [str(c) for c in cmd]))
        self.status["steps"].append({"name": name, "rc": 0})
        return 0

    monkeypatch.setattr(rr.Runner, "step", step)
    rc = rr.main(["--base", str(world["base"]), "--pages-only", "--run-id", "r1", *extra])
    return rc, msgs, dict(seen)


def test_a_pages_run_runs_three_steps_and_prints_the_static_only_command(rr, world, monkeypatch):
    _commit(world["repo"], {"app/static/a.html": "a2"})
    (world["base"] / "status.json").write_text(json.dumps(
        {"pending_since": "2026-12-03", "last_success": "2026-11-30", "last_candidate_run_id": "r0"}))
    rc, msgs, seen = _run(rr, world, monkeypatch, "--no-api-parity")
    assert rc == 0
    assert list(seen) == ["static-build", "release-check-static"]
    sb = seen["static-build"]
    assert "--pages-only" in sb and sb[sb.index("--reuse") + 1] == str(world["base"] / "runs" / "r0" / "static")
    assert sb[sb.index("--api-origin") + 1] == "https://api-ins.gov2.ro"
    gate = seen["release-check-static"]
    assert gate[gate.index("--source") + 1] == str(world["base"] / "data" / "corpus")
    st = json.loads((world["base"] / "status.json").read_text())
    assert st["kind"] == "pages" and st["static_scope"] == "full" and st["outcome"] == "candidate"
    assert st["generation"] == "gen1" and st["base_generation"] == "gen1"
    assert st["pages_only"] == {"run_id": "r0", "commit": world["c1"]}
    assert st["promote"] == "bash scripts/deploy/hetzner/promote.sh --apply --static-only r1"
    assert len(msgs) == 1 and "--apply --static-only r1" in msgs[0]
    # a pending data refresh stays pending, and the last success is not touched
    assert st["pending_since"] == "2026-12-03" and st["last_success"] == "2026-11-30"
    assert st["last_candidate_run_id"] == "r0"
    assert json.loads((world["base"] / "runs" / "r1" / "status.json").read_text())["kind"] == "pages"


def test_a_pages_run_runs_the_api_cases_when_node_is_there(rr, world, monkeypatch):
    monkeypatch.setattr(rr.shutil, "which", lambda n: "/usr/bin/node")
    rc, _, seen = _run(rr, world, monkeypatch)
    assert rc == 0 and list(seen) == ["static-build", "api-cases", "release-check-static"]
    assert "--api-cases" in seen["release-check-static"]


def test_a_refused_pages_run_makes_no_run_folder_and_keeps_the_status(rr, world, monkeypatch, capsys):
    _commit(world["repo"], {"app/main.py": "m2"})
    (world["base"] / "status.json").write_text(json.dumps({"outcome": "candidate", "run_id": "r0"}))
    rc, msgs, seen = _run(rr, world, monkeypatch)
    assert rc == 1 and not seen and not (world["base"] / "runs" / "r1").exists()
    assert "app/main.py" in capsys.readouterr().err
    assert json.loads((world["base"] / "status.json").read_text())["run_id"] == "r0"


def test_the_base_run_survives_the_prune_of_a_pages_run(rr, world):
    runs = world["base"] / "runs"
    for n in ("a", "b", "c"):
        (runs / n).mkdir()
    (runs / "r0" / "PROMOTED").unlink()                                   # not promoted: only protect keeps it
    rr._prune(world["base"], keep=1, protect=("c", "r0"))
    assert {p.name for p in runs.iterdir()} == {"c", "r0"}


# ------------------------------------------------------------------ promote.sh on a pages run
def _promote_tree(tmp_path, gen="gen1", kind="pages", now="gen1"):
    """A copy of promote.sh and lib.sh with a stub deploy-static.sh (it records its call)."""
    root = tmp_path / "code"
    d = root / "scripts" / "deploy" / "hetzner"
    d.mkdir(parents=True)
    for f in ("promote.sh", "lib.sh"):
        shutil.copy2(PROMOTE_DIR / f, d / f)
    stub = root / "scripts" / "deploy-static.sh"
    stub.write_text('#!/usr/bin/env bash\necho "$@" > "$(dirname "$0")/../upload-called.txt"\n')
    stub.chmod(stub.stat().st_mode | stat.S_IEXEC)
    base = tmp_path / "opt"
    pipe = base / "pipeline"
    (pipe / "data" / "corpus").mkdir(parents=True)
    (pipe / "data" / "corpus" / "generation-manifest.json").write_text(json.dumps({
        "generation_id": now, "parquet": {"by_category": {"served_canonical": 3, "registered_split": 2}}}))
    run = pipe / "runs" / "r1"
    (run / "static").mkdir(parents=True)
    files = {f"policy/C{i}.json.gz": ["x", 1] for i in range(5)}
    (run / "static" / "static-manifest.json").write_text(json.dumps({"schema": 1, "files": files}))
    (run / "status.json").write_text(json.dumps({"outcome": "candidate", "kind": kind, "static_scope": "full",
                                                 "generation": gen, "base_generation": gen}))
    return root, base, run


def _promote(root, base, *args):
    return subprocess.run(["bash", str(root / "scripts/deploy/hetzner/promote.sh"), "--base", str(base), *args, "r1"],
                          capture_output=True, text=True, timeout=60)


@needs_bash
def test_static_only_apply_writes_promoted_for_a_pages_run(tmp_path):
    root, base, run = _promote_tree(tmp_path)
    r = _promote(root, base, "--apply", "--static-only")
    assert r.returncode == 0, r.stdout + r.stderr
    assert (root / "upload-called.txt").read_text().split()[-1] == "--go"
    assert (run / "PROMOTED").is_file()


@needs_bash
def test_a_dry_run_or_a_failed_upload_does_not_write_promoted(tmp_path):
    root, base, run = _promote_tree(tmp_path)
    assert _promote(root, base, "--static-only").returncode == 0
    assert not (run / "PROMOTED").exists()
    (root / "scripts" / "deploy-static.sh").write_text("#!/usr/bin/env bash\nexit 1\n")
    r = _promote(root, base, "--apply", "--static-only")
    assert r.returncode == 1 and not (run / "PROMOTED").exists()


@needs_bash
def test_a_full_apply_of_a_pages_run_is_refused(tmp_path):
    root, base, run = _promote_tree(tmp_path)
    for args in (["--apply"], []):
        r = _promote(root, base, *args)
        assert r.returncode == 1 and "pages-only run: use --static-only" in r.stderr
    assert not (run / "PROMOTED").exists() and not (base / "releases").exists()


@needs_bash
def test_a_pages_run_is_stale_after_new_data_was_promoted(tmp_path):
    root, base, run = _promote_tree(tmp_path, gen="gen1", now="gen2")
    r = _promote(root, base, "--apply", "--static-only")
    assert r.returncode == 1 and "new data was promoted since" in r.stderr
    assert not (run / "PROMOTED").exists() and not (root / "upload-called.txt").exists()


@needs_bash
def test_a_full_run_static_only_does_not_write_promoted_again(tmp_path):
    root, base, run = _promote_tree(tmp_path, kind="weekly")
    r = _promote(root, base, "--apply", "--static-only")
    assert r.returncode == 0 and not (run / "PROMOTED").exists()


# ------------------------------------------------------------------ deploy-static.sh --link-dest
RSYNC_OK = shutil.which("rsync") is not None


def _fake_ssh(tmp_path):
    """An `ssh` that drops the host and runs the command here: rsync and the script then work on a local folder."""
    bindir = tmp_path / "bin"
    bindir.mkdir()
    ssh = bindir / "ssh"
    ssh.write_text('#!/usr/bin/env bash\n'
                   'while [[ "$1" == -* ]]; do case "$1" in -o|-l|-p|-i) shift 2;; *) shift;; esac; done\n'
                   'shift\n'
                   'exec bash -c "$*"\n')
    ssh.chmod(ssh.stat().st_mode | stat.S_IEXEC)
    if os.uname().sysname == "Darwin":      # BSD mv has no -T; -h does not follow a symlink to a directory
        mv = bindir / "mv"
        mv.write_text('#!/usr/bin/env bash\nargs=(); for a in "$@"; do [ "$a" = -T ] && a=-h; args+=("$a"); done\n'
                      'exec /bin/mv "${args[@]}"\n')
        mv.chmod(mv.stat().st_mode | stat.S_IEXEC)
    return bindir


def _deploy_tree(tmp_path):
    root = tmp_path / "code"
    (root / "scripts").mkdir(parents=True)
    shutil.copy2(ROOT / "scripts" / "deploy-static.sh", root / "scripts" / "deploy-static.sh")
    (root / "scripts" / "release-check.py").write_text("import sys\nsys.exit(0)\n")
    return root


def _make_build(d: Path, gen: str, commit: str, files: dict):
    d.mkdir(parents=True)
    for rel, text in {**files, "static-manifest.json": "{}",
                      "build.json": json.dumps({"generation": {"id": gen * 12}, "commit": commit})}.items():
        (d / rel).parent.mkdir(parents=True, exist_ok=True)
        (d / rel).write_text(text)


@needs_bash
@pytest.mark.skipif(not RSYNC_OK, reason="needs rsync")
def test_a_new_release_links_unchanged_files_to_the_previous_one(tmp_path):
    root = _deploy_tree(tmp_path)
    bindir = _fake_ssh(tmp_path)
    remote = tmp_path / "remote"
    env = {**os.environ, "PATH": f"{bindir}:{os.environ['PATH']}"}

    def deploy(build):
        return subprocess.run(["bash", "scripts/deploy-static.sh", str(build), "me@host", str(remote), "--go"],
                              cwd=root, env=env, capture_output=True, text=True, timeout=120)

    same = {"data/big.bin": "x" * 5000, "policy/A.json": "{}", "index.html": "one"}
    _make_build(tmp_path / "b1", "a", "c1", same)
    r = deploy(tmp_path / "b1")
    assert r.returncode == 0, r.stdout + r.stderr
    rel1 = remote / "releases" / ("a" * 12 + "-c1")
    assert (rel1 / "index.html").read_text() == "one"
    assert "--link-dest" not in r.stdout                               # no previous release yet

    _make_build(tmp_path / "b2", "a", "c2", {**same, "index.html": "two", "new.html": "n"})
    # rsync links a file only when its mtime matches too. In a pages-only build the unchanged files are
    # hard links to the previous build, so they keep its mtimes: model that (else the test is flaky).
    for rel in ("data/big.bin", "policy/A.json"):
        st = (tmp_path / "b1" / rel).stat()
        os.utime(tmp_path / "b2" / rel, ns=(st.st_atime_ns, st.st_mtime_ns))
    r = deploy(tmp_path / "b2")
    assert r.returncode == 0, r.stdout + r.stderr
    rel2 = remote / "releases" / ("a" * 12 + "-c2")
    assert "--link-dest" in r.stdout
    assert (rel2 / "data" / "big.bin").stat().st_ino == (rel1 / "data" / "big.bin").stat().st_ino   # linked
    assert (rel2 / "index.html").read_text() == "two" and (rel1 / "index.html").read_text() == "one"
    assert (rel2 / "new.html").read_text() == "n"
    assert (remote / "current").resolve() == rel2.resolve()

    # deleting the previous release must not break the new one (the data stays through the links)
    shutil.rmtree(rel1)
    assert (rel2 / "data" / "big.bin").read_text() == "x" * 5000
    assert (rel2 / "policy" / "A.json").read_text() == "{}"
