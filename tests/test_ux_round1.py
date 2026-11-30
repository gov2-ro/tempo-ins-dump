"""UX round 1 (dataset page): placeholder text, slim header, line defaults, ranking top 10,
and the rule that the default selection is a Total whenever the data holds one."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
NODE = shutil.which("node")
needs_node = pytest.mark.skipif(NODE is None, reason="node not installed")


def run_node(script, timeout=60):
    r = subprocess.run([NODE, "-e", script], cwd=ROOT, capture_output=True, text=True, timeout=timeout)
    assert r.returncode == 0, r.stderr[-2000:]
    return json.loads(r.stdout)


# ---------------------------------------------------------------- UX-5

@needs_node
def test_table_placeholder_before_and_after_scroll():
    script = """
    const fs=require('fs');
    const wrap={innerHTML:''}, box={classList:{remove(){}}};
    global.document={addEventListener(){},
      getElementById:id=>id==='dbv2-table-wrap'?wrap:box};
    let cb=null;
    global.IntersectionObserver=function(f){cb=f;this.observe=()=>{};this.disconnect=()=>{};};
    const m=new Function(fs.readFileSync('app/static/js/dashboard-v2.js','utf8')
      +';return {DashboardV2,UI_STRINGS}')();
    const ctx={ui:m.UI_STRINGS.ro,renderTable(){this.rendered=true}};
    m.DashboardV2.prototype.showTable.call(ctx);
    const before={html:wrap.innerHTML,rendered:ctx.rendered===true};
    cb([{isIntersecting:false}]);
    const idle=ctx.rendered===true;
    cb([{isIntersecting:true}]);
    console.log(JSON.stringify({before,idle,after:ctx.rendered===true,
      deferred:m.UI_STRINGS.ro.tableDeferred,loading:m.UI_STRINGS.ro.loading,
      en:m.UI_STRINGS.en.tableDeferred}));
    """
    got = run_node(script)
    assert got["deferred"] in got["before"]["html"]
    assert got["loading"] not in got["before"]["html"]
    assert got["before"]["rendered"] is False and got["idle"] is False
    assert got["after"] is True
    assert got["en"] == "The data table loads when you scroll to it."


# ---------------------------------------------------------------- UX-3

def _details_case(client, monkeypatch, url, summary_bits, derived_key):
    import re
    from app.services import attribution as att, dataset_notes
    monkeypatch.setattr(dataset_notes, "for_code",
                        lambda code, lang="ro": [{"id": "X", "kind": "series_break", "text": "Ruptură test"}])
    h = client.get(url).text
    m = re.search(r'<details class="dbv2-ssr-details"><summary>(.*?)</summary>(.*?)</details>(.*?)</section>',
                  h, re.S)
    assert m, "disclosure missing"
    summary, inner, after = m.groups()
    for bit in summary_bits:
        assert bit in summary
    for cls in ("dbv2-ssr-notes", "Ruptură test", "dbv2-ssr-facts", "TEMPO Online"):
        assert cls in inner
    assert "dbv2-ssr-source" not in inner
    assert after.count('class="dbv2-ssr-source') == 2
    assert att.DERIVED_LINE[derived_key] in after


def test_ssr_details_hold_notes_and_facts_not_licence(tmp_path, monkeypatch):
    import sys
    sys.path.insert(0, str(ROOT / "tests"))
    from fix02b_corpus import make_client
    client = make_client(tmp_path, monkeypatch)
    _details_case(client, monkeypatch, "/dataset/INCX", ["Note (1)", "ruptură de serie"], "ro")
    _details_case(client, monkeypatch, "/dataset/INCX?lang=en",
                  ["Notes (1) and dataset details", "includes a series break"], "en")


def test_header_has_no_internal_pills():
    js = (ROOT / "app/static/js/dashboard-v2.js").read_text(encoding="utf-8")
    for gone in ("dashboard v2", "archetype", "renderTags"):
        assert gone not in js
