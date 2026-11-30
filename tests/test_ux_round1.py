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
