"""Error text reaches the page as text, never as markup.

An error message can carry the dataset code from the URL (`/?code=...`), so a
raw `${err.message}` in an HTML template string is a reflected XSS.
"""
import re
from pathlib import Path

JS_DIR = Path(__file__).resolve().parents[1] / "app" / "static" / "js"
RAW = re.compile(r"\$\{\s*(?:err|e|error)\.message\s*\}")
# Template strings that end up as text (alert, textContent via showError/showNotice).
TEXT_ONLY = ("alert(", "showError(", "showNotice(", "console.", "new Error(")


def test_no_raw_error_message_in_html_templates():
    bad = []
    for path in sorted(JS_DIR.rglob("*.js")):
        if "_obsolete" in path.parts:
            continue
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if RAW.search(line) and not any(t in line for t in TEXT_ONLY):
                bad.append(f"{path.relative_to(JS_DIR)}:{n}: {line.strip()[:120]}")
    assert not bad, "escape with _escHtml():\n" + "\n".join(bad)
