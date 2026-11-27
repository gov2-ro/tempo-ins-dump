"""PA-01c: a late response must not overwrite a newer selection (audit A05).

Moves a year slider to Y1 then Y2 while the Y1 response is held back, then checks
that the tiles show Y2's values under the Y2 label. Mode `bar` drives the page year
bar (DP-05) and checks every tile that follows it; mode `tile` drives the first
tile's own slider. Needs a running app on the real corpus (default
http://127.0.0.1:8097) and python playwright.
Usage: python tests/browser/audit_pa01_races.py [--base URL] [--code FOM106F] [--mode bar|tile|auto]

A page where only maps follow the bar sends no request, so nothing can be held back:
there the script only checks that each map shows Y2's rows.
"""
import argparse
import json
import sys
from urllib.parse import parse_qs, urlparse

from playwright.sync_api import sync_playwright

SHOWN_JS = """id => { const c = echarts.getInstanceByDom(document.getElementById(id));
  const o = c.getOption();
  return o.series.flatMap(s => (s.data || []).map(d =>
      Array.isArray(d) ? d[d.length - 1] : (d && typeof d === 'object' ? d.value : d)))
      .filter(v => typeof v === 'number'); }"""

SET_JS = ("(el, i) => { el.value = i; el.dispatchEvent(new Event('input')); "
          "el.dispatchEvent(new Event('change')); }")


def values(rows):
    # Absolute values: a pyramid draws one side as negative numbers.
    return {abs(r[-1]) for r in rows if r[-1] is not None}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://127.0.0.1:8097")
    ap.add_argument("--code", default="FOM106F")
    ap.add_argument("--delay", type=float, default=1.5)
    ap.add_argument("--mode", choices=["bar", "tile", "auto"], default="auto")
    a = ap.parse_args()

    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1400, "height": 1000})
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        log = []   # (group_by, TIME_PERIOD filter, json) of each data response

        def record(resp):
            if f"/api/datasets/{a.code}/data?" not in resp.url:
                return
            q = parse_qs(urlparse(resp.url).query)
            years = json.loads(q.get("filters", ["{}"])[0]).get("TIME_PERIOD") or []
            try:
                log.append((tuple(json.loads(q.get("group_by", ["[]"])[0])), years, resp.json()))
            except Exception:
                pass

        pg.on("response", record)
        # Hold back, in the page, the response for window.__hold (a network
        # delay that does not serialize the other requests).
        pg.add_init_script("""(() => { const f = window.fetch;
          window.fetch = async (...args) => { const r = await f(...args);
            const u = String(args[0]); const h = window.__hold;
            if (h && u.includes('/data?') && decodeURIComponent(u).includes('"' + h + '"'))
              await new Promise(res => setTimeout(res, %d));
            return r; }; })();""" % int(a.delay * 1000))
        pg.goto(f"{a.base}/dataset-v2.html?code={a.code}", wait_until="networkidle")
        pg.locator("#dbv2-grid [id^='dbv2-chart-']").first.wait_for(timeout=20000)
        pg.wait_for_timeout(1000)
        mode = a.mode
        if mode == "auto":
            mode = "bar" if pg.locator("#dbv2-yearbar").is_visible() else "tile"
        print(f"mode: {mode}")
        if mode == "bar":
            if not pg.locator("#dbv2-yearbar").is_visible():
                print("FAIL no page year bar"); return 1
            slider = pg.locator("#dbv2-yearbar input[type=range]")
            label_el = pg.locator("#dbv2-yearbar .dbv2-yearbar-year")
        else:
            slider = pg.locator(".dbv2-time-slider input[type=range]").first
            if not slider.count():
                print("FAIL no tile has its own year slider (try --mode bar)"); return 1
            tile = slider.locator("xpath=ancestor::*[contains(concat(' ', @class, ' '), ' dbv2-tile ')][1]")
            tile_id = tile.locator("[id^='dbv2-chart-']").first.get_attribute("id")
            label_el = tile.locator(".dbv2-time-slider output").first
        n = int(slider.get_attribute("max")) + 1
        if n < 3:
            print("FAIL slider has fewer than 3 periods"); return 1
        i1, i2 = n - 3, n - 2

        def set_index(i):
            slider.evaluate(SET_JS, i)
            return label_el.inner_text().strip()

        def visit(i):
            """Select index i; return its label, period id and the responses it caused."""
            start = len(log)
            label = set_index(i)
            pg.wait_for_timeout(1500)
            sent = [e for e in log[start:] if len(e[1]) == 1]
            return label, (sent[0][1][0] if sent else None), sent

        # Learn both periods' responses, then ask for Y1 (held back) and at once Y2.
        _, key2, sent2 = visit(i2)
        _, key1, sent1 = visit(i1)
        if key1 is not None:
            pg.evaluate("y => { window.__hold = y; }", key1)
        set_index(i1)
        label2 = set_index(i2)
        pg.wait_for_timeout(int(a.delay * 1000) + 2500)

        comp = pg.evaluate("code => API.getDataset(code).then(m => m.chart_config.composition.charts)", a.code)
        checks = []   # (container id, Y2 values, Y1 values)
        maps = []
        if mode == "tile":
            cid = tile_id[len("dbv2-chart-"):]
            groups = {tuple(c["data"]["group_by"]) for c in comp if c["id"] == cid}
            want = [e for e in sent2 if e[0] in groups]
            old = [e for e in sent1 if e[0] in groups]
            if want and old:
                checks.append((tile_id, values(want[-1][2]["rows"]), values(old[-1][2]["rows"])))
        else:
            # Followed tiles: those whose slice the bar requested.
            sent_groups = {e[0] for e in sent2}
            for c in comp:
                group = tuple(c["data"]["group_by"])
                cid = f"dbv2-chart-{c['id']}"
                if group in sent_groups:
                    want = [e for e in sent2 if e[0] == group]
                    old = [e for e in sent1 if e[0] == group]
                    if old:
                        checks.append((cid, values(want[-1][2]["rows"]), values(old[-1][2]["rows"])))
                elif c["chart_type"] == "choropleth":
                    maps.append((cid, group))
            # Followed maps send no request: take Y2 and Y1 from their first, full slice.
            for cid, group in maps:
                full = next((e[2] for e in log if e[0] == group and len(e[1]) != 1
                             and "TIME_PERIOD" in e[2]["columns"]), None)
                if not full:
                    continue
                ti = full["columns"].index("TIME_PERIOD")
                names = full.get("column_labels", {}).get("TIME_PERIOD", {})
                ids = {str(names.get(str(r[ti]), r[ti])).replace("Anul ", "").strip(): r[ti]
                       for r in full["rows"]}
                y1_label = set_index(i1)
                set_index(i2)
                pg.wait_for_timeout(500)
                if label2 not in ids:
                    continue
                pick = lambda y: values([r for r in full["rows"] if r[ti] == ids.get(y)])
                checks.append((cid, pick(label2), pick(y1_label)))

        ok = bool(checks)
        if not checks:
            print("FAIL no tile to check")
        for cid, want, stale in checks:
            if not pg.locator(f"#{cid}").count():
                continue
            shown = {abs(v) for v in pg.evaluate(SHOWN_JS, cid)}
            # The chart may leave out total rows, so compare as subsets.
            in_want = bool(shown) and shown <= want
            in_stale = bool(shown) and shown <= stale
            good = in_want and not in_stale
            ok = ok and good
            print(f"{'OK  ' if good else 'FAIL'} {a.code} {cid}: label={label2} (held {key1}); "
                  f"chart values from {label2}: {in_want}; from the older year: {in_stale} "
                  f"({len(shown)} shown, {len(want)}/{len(stale)} values)")
        if errs:
            print("FAIL page errors:", errs[:3]); ok = False
        b.close()
        return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
