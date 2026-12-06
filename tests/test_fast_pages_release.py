"""Pages-only static build (`build-static.py --pages-only --reuse DIR`).

The reused build is the one behind the live site. The new build hard-links its files, so a write
through a link would change the live site. These tests prove that every file of the reused build
keeps its bytes. Synthetic corpus only."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
CODES = "POPX,ADDX"
BASE = "https://x.test"


def _sha_tree(d: Path) -> dict:
    return {str(p.relative_to(d)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(d.rglob("*")) if p.is_file()}


def _build(data_dir, *args, wrap=None):
    cmd = [sys.executable, "scripts/build-static.py", *args]
    if wrap:
        cmd = [sys.executable, "-c",
               "import runpy, sys\n" + wrap + f"\nsys.argv = {['scripts/build-static.py', *args]!r}\n"
               "runpy.run_path('scripts/build-static.py', run_name='__main__')"]
    return subprocess.run(cmd, cwd=ROOT, env={**os.environ, "TEMPO_DATA_DIR": str(data_dir)},
                          capture_output=True, text=True, timeout=900)


def _pages(full, reuse, out, wrap=None):
    return _build(full["data"], "--pages-only", "--reuse", str(reuse), "--out", str(out),
                  "--base-url", BASE, wrap=wrap)


@pytest.fixture(scope="module")
def full(tmp_path_factory):
    from test_static_parity import _catalog_corpus
    tmp = tmp_path_factory.mktemp("fp")
    _catalog_corpus(tmp)
    out = tmp / "full"
    r = _build(tmp / "data", "--out", str(out), "--codes", CODES, "--base-url", BASE)
    assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-2000:]
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    assert json.loads((out / "build.json").read_text())["commit"] == head
    return {"tmp": tmp, "data": tmp / "data", "full": out, "head": head}


def _copy(full, name):
    """A private copy of the reused build: a test may edit it, the module fixture stays whole."""
    dst = full["tmp"] / name
    shutil.copytree(full["full"], dst)
    return dst


def test_pages_only_keeps_the_reused_build_byte_for_byte(full):
    reuse = _copy(full, "reuse1")
    before = _sha_tree(reuse)
    inodes = {k: (reuse / k).stat().st_ino for k in before}
    out = full["tmp"] / "pages1"
    r = _pages(full, reuse, out)
    assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-2000:]
    assert _sha_tree(reuse) == before                                   # no byte of the reused build changed
    assert {k: (reuse / k).stat().st_ino for k in before} == inodes
    # data files are shared, not copied; the rewritten files are new inodes
    assert (out / "data" / "POPX.bin.gz").stat().st_ino == (reuse / "data" / "POPX.bin.gz").stat().st_ino
    for page in ("index.html", "dataset/POPX/index.html", "dataset/POPX/hu.html", "js/config.js",
                 "build.json", "sitemap.xml", ".htaccess"):
        assert (out / page).stat().st_ino != (reuse / page).stat().st_ino, page
    assert set(_sha_tree(out)) == set(before)
    b = json.loads((out / "build.json").read_text())
    assert b["pages_only"]["reused_from"] == full["head"] and b["pages_only"]["removed"] == 0
    assert 0 < b["pages_only"]["rewritten"] < len(before)
    assert b["generation"] == json.loads((reuse / "build.json").read_text())["generation"]
    # the pages are the same as a full build's
    for page in ("index.html", "dataset/POPX/en.html", "sitemap.xml", "js/config.js"):
        assert (out / page).read_bytes() == (reuse / page).read_bytes(), page


def test_manifest_matches_the_files(full):
    out = full["tmp"] / "pages2"
    r = _pages(full, _copy(full, "reuse2"), out)
    assert r.returncode == 0, r.stderr[-2000:]
    mf = json.loads((out / "static-manifest.json").read_text())
    tree = _sha_tree(out)
    tree.pop("static-manifest.json")
    assert {k: v[0] for k, v in mf["files"].items()} == tree
    assert all((out / k).stat().st_size == v[1] for k, v in mf["files"].items())


def test_a_changed_page_renderer_reaches_the_new_pages_only(full):
    reuse = _copy(full, "reuse3")
    before = _sha_tree(reuse)
    out = full["tmp"] / "pages3"
    wrap = ("import app.routers.pages as p\n"
            "_o = p.dataset_page_html\n"
            "p.dataset_page_html = lambda *a, **k: (_o(*a, **k) or '') + '<!--NEWMARK-->'\n")
    r = _pages(full, reuse, out, wrap=wrap)
    assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-2000:]
    for name in ("index", "en", "hu"):
        assert "<!--NEWMARK-->" in (out / "dataset" / "POPX" / f"{name}.html").read_text()
        assert "<!--NEWMARK-->" not in (reuse / "dataset" / "POPX" / f"{name}.html").read_text()
    assert _sha_tree(reuse) == before


def test_a_file_deleted_from_app_static_is_not_in_the_new_build(full):
    # commit bc53fae deleted app/static/img/landing.png; pretend the reused build predates it
    r0 = subprocess.run(["git", "rev-parse", "--verify", "-q", "bc53fae~1"], cwd=ROOT, capture_output=True, text=True)
    if r0.returncode != 0:
        pytest.skip("history before bc53fae is not available (shallow clone)")
    if (ROOT / "app/static/img/landing.png").exists():
        pytest.skip("landing.png is back in app/static")
    reuse = _copy(full, "reuse4")
    (reuse / "img").mkdir(exist_ok=True)
    (reuse / "img" / "landing.png").write_bytes(b"old")
    b = json.loads((reuse / "build.json").read_text())
    b["commit"] = r0.stdout.strip()
    (reuse / "build.json").write_text(json.dumps(b))
    out = full["tmp"] / "pages4"
    r = _pages(full, reuse, out)
    assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-2000:]
    assert not (out / "img" / "landing.png").exists()
    assert (reuse / "img" / "landing.png").read_bytes() == b"old"
    assert json.loads((out / "build.json").read_text())["pages_only"]["removed"] == 1
    assert "img/landing.png" not in json.loads((out / "static-manifest.json").read_text())["files"]


def test_another_generation_is_refused(full):
    reuse = _copy(full, "reuse5")
    b = json.loads((reuse / "build.json").read_text())
    b["generation"]["id"] = "some-other-generation"
    (reuse / "build.json").write_text(json.dumps(b))
    out = full["tmp"] / "pages5"
    r = _pages(full, reuse, out)
    assert r.returncode != 0 and "some-oth" in r.stderr and "Do a full build" in r.stderr
    assert not out.exists()


def test_flags_must_go_together(full):
    r = _build(full["data"], "--pages-only", "--out", str(full["tmp"] / "x"))
    assert r.returncode == 2 and "go together" in r.stderr


def test_the_ask_origin_of_the_reused_build_is_kept(full):
    reuse = _copy(full, "reuse6")
    cfg = reuse / "js" / "config.js"
    cfg.write_text('// x\nwindow.TEMPO_CONFIG = {"mode": "static", "generation": "g", "api_origin": "https://api.test"};\n')
    out = full["tmp"] / "pages6"
    r = _pages(full, reuse, out)
    assert r.returncode == 0, r.stderr[-2000:]
    assert '"api_origin": "https://api.test"' in (out / "js" / "config.js").read_text()
