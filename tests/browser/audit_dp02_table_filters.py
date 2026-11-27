"""DP-08: the table sort survives a filter change, and Escape closes the filter popover (DP-02).

Needs a running app on the real corpus (default http://127.0.0.1:8097) and python playwright.
Usage: python tests/browser/audit_dp02_table_filters.py [--base URL] [--code CNF102C]
"""
import argparse
import sys

from playwright.sync_api import sync_playwright


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://127.0.0.1:8097")
    ap.add_argument("--code", default="CNF102C")
    a = ap.parse_args()
    ok = True

    def check(cond, text):
        nonlocal ok
        ok = ok and bool(cond)
        print(f"{'OK  ' if cond else 'FAIL'} {a.code}: {text}")

    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1400, "height": 1000})
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(f"{a.base}/dataset-v2.html?code={a.code}", wait_until="networkidle")
        pg.locator("#dbv2-table").scroll_into_view_if_needed()
        pg.locator("#dbv2-table-wrap tbody tr").first.wait_for(timeout=20000)

        def rows():
            return pg.eval_on_selector_all("#dbv2-table-wrap tbody tr", "t => t.map(r => r.innerText)")

        def arrow():
            return pg.locator("#dbv2-table-wrap th.dbv2-th-name .dbv2-th-arrow").last.inner_text().strip()

        before = rows()
        header = pg.locator("#dbv2-table-wrap th.dbv2-th-name").last
        header.click()
        header.click()  # the second click sorts descending
        ordered, mark = rows(), arrow()
        check(mark == "▼" and ordered != before, f"a click on the value column sorts (arrow {mark!r})")

        btn = pg.locator("#dbv2-table-wrap .dbv2-tf-btn").first
        btn.click()
        pop = pg.locator(".dbv2-tf-pop")
        pop.wait_for()
        pop.locator(".dbv2-tf-list input[type=checkbox]").first.click()
        after = rows()
        check(0 < len(after) < len(ordered), f"the filter removes rows ({len(ordered)} -> {len(after)})")
        check(arrow() == mark, "the sort arrow stays after the filter change")
        rest = iter(ordered)
        check(all(r in rest for r in after), "the remaining rows keep their order")

        pg.keyboard.press("Escape")
        check(pop.count() == 0, "Escape closes the popover")
        check(btn.evaluate("el => el === document.activeElement"), "the focus returns to the filter button")
        check(not errs, f"no page errors {errs[:3]}")
        b.close()
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
