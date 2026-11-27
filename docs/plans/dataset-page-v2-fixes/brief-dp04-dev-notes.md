# DP-04 — Dev notes: a small feedback tool for development (brief)

Owner request, 2026-11-27: a minimal JavaScript tool that records the page URL and a comment while the owner
reviews the site. It keeps the notes in the browser, exports them as CSV, and has one page that lists them.

Work in a worktree. Commit only your own files. Do not deploy, and do not change the live corpus.

## Decisions (Opus, 2026-11-27; the owner can change them later)

- **Off for visitors.** The tool is on by default on `localhost` and `127.0.0.1`. On any other host it is
  on only after a visit with `?devnotes=1`, which sets a `localStorage` flag. `?devnotes=0` clears the flag.
  A visitor never sees it and never loads its code.
- **One store per site.** `localStorage` belongs to one origin: notes made on `localhost:8080` do not show on
  `ins.gov2.ro`. CSV export and CSV import move notes between them.
- **No server, no network calls.**

## What to build

1. `app/static/js/dev-notes.js` (one file, no dependencies, about 200 lines at most).
   - `site-chrome.js` loads it with a dynamic `<script>` tag only when the tool is on (the rule above). Every
     page loads `site-chrome.js`, so no other page changes.
   - A small floating button, bottom right ("✎ Notă"). It must not cover page controls: let the user drag it
     to the other corner, or collapse it to a 28 px dot. Keep it simple.
   - The button opens a small panel: a textarea (autofocus), "Salvează" (Ctrl/Cmd+Enter), "Anulează" (Esc).
     If the user has selected text on the page, prefill a quote of it (at most 300 characters).
   - Each note stores: `id`, `created` (ISO time), `url` (full, with the query string), `title`
     (`document.title`), `comment`, `selection` (or empty), `viewport` (`innerWidth×innerHeight`),
     `status` (`open` by default), `selector` (empty now; see "Later").
   - Store: one `localStorage` key, `tempo.devnotes.v1`, a JSON array. Wrap every read and write in
     try/catch. If storage fails, say so in the panel and keep the text in the textarea.
   - A short confirmation after save ("Salvat · 12 note"), with a link to the list page.
2. `app/static/notes.html` + the list code (in `dev-notes.js` or a small `js/notes-page.js`).
   - Uses `site-chrome.js` like the other standalone pages.
   - A table, newest first: time, page (title, and the link to the URL), comment, selection, status.
   - A text filter, and a status filter (open / done / all).
   - Per note: toggle open/done, edit the comment, delete (with an in-page confirm, not `window.confirm`).
   - "Export CSV": RFC 4180 quoting, UTF-8 with BOM (so Excel shows the diacritics), all fields.
     File name `devnotes-{host}-{YYYY-MM-DD}.csv`.
   - "Import CSV": merge by `id`; a note that exists stays as it is. Report how many were added.
   - "Copy as Markdown": a `- [ ]` list (`[x]` for done) with the URL and the comment, ready to paste into the
     backlog or a prompt.
   - When the tool is off, the page says how to turn it on (`?devnotes=1`) and shows nothing else.
   - `<meta name="robots" content="noindex">`. Do not link it from the site menu.
3. RO and EN text, following the page language as the other pages do.
4. Check `scripts/build-static.py` and `scripts/deploy-static.sh`: if they list the pages to copy, add
   `notes.html` and the new JS file. Stop and ask if this needs more than adding them to a list.

## Verification

- A Node test for the CSV export and import (quotes, commas, newlines, diacritics, a round trip), if the CSV
  code lives in a function that Node can load. Run it from `python -m pytest tests -q` the way the other
  Node tests run (see `tests/` and `js/county-tiles.js`).
- `python -m pytest tests -q`.
- Browser smoke (`npx playwright`), console and network tabs:
  - `localhost`: add notes on `dataset-v2.html`, `place.html` and `index.html`; list, filter, mark done,
    delete, export, clear storage, import the file back.
  - `127.0.0.1` with storage blocked, if Playwright can simulate it; otherwise state that you did not test it.
  - Off state: `?devnotes=0` → no button, and no request for `dev-notes.js` in the network tab.
  - 360 px width.
- Report what you measured and what you assumed. Stop and ask if a step would change a spec, an ADR, an
  invariant, or a file outside `app/static/`, `scripts/build-static.py`, `scripts/deploy-static.sh` and tests.

## Later (not in this brief)

Element picking (owner, 2026-11-27): the user clicks "Marchează o zonă", hovers to highlight an element, and
clicks it. The note stores a short CSS selector (`selector`) and the element's text (truncated). On the list
page, "Arată" opens the URL and highlights the element. Keep the `selector` field in the CSV now, so the
later version needs no migration.
