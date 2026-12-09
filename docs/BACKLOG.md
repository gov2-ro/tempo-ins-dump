# Backlog

Future tasks and intentions for the TEMPO INS data explorer.

see also [charting-ideas.md](charting-ideas.md)

## Pinz notes widget (2026-12-08)

- [x] Pinz `@1` (major alias, owner decision 2026-12-09; first v0.1.0, then v0.2.0) from jsDelivr on all 11 pages, with the privacy text on the About page (brief `docs/briefs/2026-12-08-zeus-pinz-cdn.md`). Merged into main 2026-12-09; it ships with its release. `data-site="ins"` and `data-root="main"` are fixed: a change orphans the notes of every visitor.
- [ ] Pinz shows its panel in English on hu pages (Pinz has only en and ro). Ask the Pinz project for Hungarian when hu visitors use it.
- [ ] Pinz cannot hide its Feedback and All notes tabs yet (`data-features` is a Pinz backlog item). Hide them if the owner wants notes only.

## Release speed (2026-12-05)

- [~] (no holder since 2026-12-10: any session takes it) **Any session: check this release first, after 02:30 on 2026-12-10.** Run `curl -s https://ins.gov2.ro/build.json`. If the commit is c484bec, the release is live: do the open steps below. If it is b71d6f0, the release is not live: tell the owner, and read the VPS log named below. Release c484bec (MCP notice and Ask banner say records are not published; Ask key settings in ro/en/hu, fit on phones). Code-only run 20261209-2331 builds on the VPS (ends about 02:30). Watcher `/opt/tempo/pipeline/logs/finish-c484bec.sh` checks the gates, then waits for the file `/opt/tempo/pipeline/APPROVE-20261209-2331`. Without that file nothing goes live (24 h limit). Left to do after it:
  - [x] *Owner yes 2026-12-10: the file is created.* Create `/opt/tempo/pipeline/APPROVE-20261209-2331` after the "READY" notice (ntfy `g2-tempo-refresh-2911`). That is the promotion yes: the site stops saying that questions may be published; the Ask key settings are in Romanian and Hungarian and work on phones.
  - [ ] After the promotion read `/opt/tempo/pipeline/logs/c484bec-checks.txt`: `build.json` commit c484bec, `api_origin` in `js/config.js`, "Nu le publicăm" on `ask.html`, MCP initialize text "INS+ does not publish them". The MCP line may be empty: the script calls `ins.gov2.ro/mcp` (static host), not the API; check the MCP on its real address.
  - [ ] Browser check of the live `ask.html` in ro, en and hu: the recording banner says that nothing is published; the key panel is in the page language; at 390 px wide the panel fits the screen; no console errors.
  - [ ] Add the `docs/RELEASES.md` entry for the run (id, date, `Vizitatori:` line in Romanian). Push it only with the owner's yes. The same push carries the local backlog commits on the Mac.
  - [ ] If the READY notice does not come by 03:30: read `/opt/tempo/pipeline/logs/finish-c484bec.log`. A failed gate promotes nothing.
- [ ] A watcher that waits for a run must not use `pgrep -f "refresh-run.py --base"`: the pattern matches any shell that holds the text, so the wait never ends (run 20261206-0015 never auto-promoted). Wait on the process id (`kill -0 PID`) or on `run.lock`. Fix `scripts/deploy/` helpers if they copy the pattern.
- [x] *Done 2026-12-09, goes live with the next code-only release.* Ask key settings are in English on the ro and hu pages: the gear panel in `ask.html` (title, labels, privacy notes, buttons) is static English text. Found in the live check of 2026-12-09.
- [ ] `release-check.py --static`: fail when `js/config.js` has no `api_origin` for a production build (ins.gov2.ro). Runs 20261208-0300 and 20261209-1136 shipped or built a static Ask with no API, and every gate passed (2026-12-09).
- [x] *Live 2026-12-09:* run 20261208-0300 (new INS data, bc53fae), then run 20261209-1136 (ce3a44d: share previews, Pinz, hu starter questions, clock fix), both promoted with the owner's yes. Run 20261209-1651 (b71d6f0, `--api-origin`) is live too: static Ask offers the own-key settings again (browser check in ro, en and hu). Earlier text: *Owner yes 2026-12-09: release main with one `--code-only` run, then promote.* the share-preview and Hungarian-pages release is not live. On 2026-12-08 ins.gov2.ro still served commit 1c89ed1 (built 2026-12-05 10:08 UTC). The code-only release of bc53fae was handed to the VPS session tempo-vps-0612 on 2026-12-06; check that session. Best order: merge `feat/fast-pages-release` first, then one `--code-only` run carries everything on main and becomes the base for the fast path.
- [x] *Merged into main and pushed 2026-12-09 (owner yes).* merge and push `feat/share-previews-standalone` (f4426f0). It holds `feat/fast-pages-release` (8a4c224, `refresh-run.py --pages-only`, reviewed) plus main, per-language share previews for places, place, compare, Ask, API and MCP-connect, and the Pinz notes widget (`@1`) from jsDelivr on every page (2026-12-08). Non-slow suite: 2998 passed; browser smoke clean. Merging this one branch merges both. See the item below.
- [x] Waits for owner: Hungarian starter questions on the home. *Owner chose (a) 2026-12-09.* Search does not read Hungarian, so Hungarian question links would find nothing. Choose: (a) Hungarian text that runs the Romanian query (recommended), or (b) hide the questions on hu pages.
- [x] *Pushed 2026-12-06 (origin/main 1639050).* Push the local commits after bc53fae: the brief `docs/plans/fast-pages-release.md` (c9fc8c8) and the sitemap en/hu URLs (04df703; goes live with the next static build). Not urgent. The share-preview release (bc53fae, pushed) is with the VPS session tempo-vps-0612. (2026-12-06)
- [~] **Fast front-end-only release mode in `refresh-run.py`.** Built on branch `feat/fast-pages-release` (merged into main 2026-12-09, not deployed yet. The merge changes `scripts/`, so the first `--pages-only` run is refused until one `--code-only` (or weekly) release with this code is promoted; that build becomes the base. Then measure a `--pages-only` run on the VPS. Reviewed by Opus 2026-12-06; full non-slow suite: 2958 passed, 1 flaky test fixed in 5c8dd0f). Brief: [fast-pages-release.md](plans/fast-pages-release.md) (Sonnet, 2026-12-06). A navbar-only commit (1c89ed1, run 20261205-1112)
  costs about 2 h 55 min with `--code-only`. Timings of run 20261204-2321: static build 2 h 34 min (it rewrites all
  dataset pages and records their API answers again), manifest 7.6 min, audit 7.3 min, api-cases +
  release-check-static 4 min, everything else about 2 min. Target: 10–20 min.
  - Condition: the base generation is the same as the served release's, and the diff from the served release's
    commit touches only `app/static/` (and docs).
  - Reuse from the last promoted run: the recorded API answers (`rec/`, `search/`), `data/`, `policy/`, the
    generation manifest and the audit. Rebuild only the page assets (`assemble_site`) and the pre-rendered pages
    (`export_pages`), then write `static-manifest.json` again. Still run release-check-static and the api parity.
  - Checked 2026-12-05: the pre-rendered pages (`dataset/<code>/index.html`, `en.html`) come from
    `app/routers/pages.dataset_page_html`, which fills the `dataset-v2.html` template. So they embed the
    template's `?v=` asset versions and must be rendered again, but this needs only metadata, not recording.
    `build-static.py --no-record` today skips the pages and the manifest too, so it is not this mode yet: add a
    flag such as `--pages-only --reuse FROM_RELEASE` that copies the unchanged parts and rebuilds the pages.
  - Do not hand-patch the live static release: that skips the parity check, and the release no longer matches
    its recorded file hashes.
  - Since 2026-12-05 the build also writes `hu.html` (about 34 MiB more, 3,333 pages), so this mode rebuilds three
    pages per dataset.

## Hungarian (`hu`) follow-ups (2026-12-02)

- [ ] **Keep the in-browser translation path for later languages.** The dataset pages are now pre-rendered in ro, en
  and hu (`dataset/<code>/hu.html`, owner decision 2026-12-05). The browser still fills every text from the API in the
  page's language. Keep that path working: a new language can go live with in-browser text first and get its
  pre-rendered pages later. Do not make the pages depend on the pre-rendered block.
- [ ] **(In jest) Latin, `la`, as an April Fools' language.** "Numerus incolarum per comitatus", a 🏛️ flag,
  machine-translated by the same pipeline as `hu`. It would test the in-browser path above with a fourth language
  (`app/langs.py` + `js/langs.js` lists, a `*_la` column set, the bar's choices). Never indexed, never pre-rendered,
  1 April only. Not before the hu human review.

- [ ] **P2 Romanian text left on hu dataset pages** (2026-12-05, seen on POP107D): the definition when `definitie_hu`
  is missing, the unit ("Numar persoane"), tags, dimension names and level chips ("grupe de 5 ani"), the source/licence
  line, the alpha banner on the home page, and the dataset notes (ro/en only). Decide per item: translate, or keep the
  Romanian on purpose.
  Decided 2026-12-06: the source/licence line stays Romanian (official wording; decided 2026-12-05). The alpha
  banner is now Hungarian (`i18n-hu.js` `explore.noticeText`). A missing `definitie_hu` reads Romanian (the hu
  fallback rule). Still open, all data: the unit, tags, dimension names and level chips come from the corpus
  (`dimension_structure` level names such as "grupe de 5 ani"), so they need the hu translation run (P1 below).
  The dataset notes need a human translation, not MT: they are curated caveats.

- [ ] **P1 Run the translation.** `scripts/translate-labels-hu.py --db <copy> --dry-run` for the unique-string count and
  cost, then `--batch`; check the first 200 outputs by hand, then promote the copy through the normal generation
  process (never write the live corpus). The `--price-in/--price-out` defaults are assumptions.
- [ ] **P1 Human review of Hungarian terminology.** `scripts/glossary-hu.json`, `services/tools/messages_hu.py`,
  `static/js/i18n-hu.js`, `insights.T['hu']`, headline config. Reviewed rows get `hu_source = 'reviewed'` and are
  then never overwritten without `--force`.
- [ ] **P2 Hungarian UI left on Romanian.** (The `compare.js` recipe-panel strings and the `dashboard-v2.js` relation names are Hungarian since 2026-12-06:
  `INSHu.compareRecipe`, `INSHu.dashboard.relations`.) Still Romanian for `hu`: `discovery_defaults.json` prose, the 5 `dataset_notes.json` notes that are not
  public, `notes.html` (the developer-notes tool, ro/en only), Hungarian concept aliases beyond the common inflections
  (Hungarian is agglutinative: add forms as real queries show gaps) and the Hungarian place names of the glossary
  (reference only).
- [x] **P2 SSR / static pages.** Done 2026-12-05: `hu.html` per dataset, and the home per language
  (`index.{en,hu}.html`). Still open: the SDMX registry has no `xml:lang="hu"` names.
- [x] **P2 Sitemap lists only the Romanian URLs.** *Done 2026-12-06: the home and every dataset page have one `<url>` per language, each with `xhtml:link` alternates for ro/en/hu and x-default (ro). Places, Ask and the other standalone pages stay Romanian-only until they get per-language heads.* Since 2026-12-05 each language version is its own canonical
  (`?lang=en`, `?lang=hu`). Add the en/hu URLs, or `xhtml:link` alternates, to `/sitemap.xml`, so that search engines
  find them without following the `hreflang` links.
- [x] **P3 Hungarian starter questions on the home.** *Done 2026-12-09 on branch `feat/hu-starter-questions` (owner chose (a); not merged, not deployed).* `theme-overviews.js` has ro/en questions only, so `?lang=hu`
  shows Romanian questions. The OG image `og-hu.png` hides that column for this reason. Translate them after the hu
  terminology review, and check that Ask and search accept the Hungarian wording.
- [x] **P3 Share previews for places, Ask, compare and the other standalone pages.** *Done 2026-12-08 on branch `feat/share-previews-standalone` (on top of `feat/fast-pages-release`; not merged, not deployed).* They have one Romanian head (or
  none) for every language. Only the home and the dataset pages are pre-rendered per language.
- [ ] **P3 Hungarian KPI notes in place_service.** The generated weighting notes (`note_en` strings built in
  `place_service`) have no `note_hu`; the place page shows the Romanian note.
- [ ] **P3 Browser smoke of the hu pages** (v1, v2, place, Ask) with Playwright on a corpus-backed server; this
  environment had no corpus.

- [ ] **P3 Four definitions without a Hungarian text.** After the first full run (scratch copy, generation 34e21403)
  four `definitie` texts still fail the digit check and fall back to Romanian: the two "Ariile protejate, conform
  O.U.G nr. 57/2007 ..." texts and the AROPE / severe material deprivation definitions ("Persoanele aflate in ...").
  Likely numbers written as words or list numbering changed. Translate by hand (set `definitie_hu`, no `hu_source`
  column on that one) or loosen the check for numbered lists.
- [ ] **P2 Carry the Hungarian texts into the next generation.** The translations exist only in
  `/opt/tempo/scratch/hu-20261202/` on the VPS (`hu-cache.jsonl` + a copy of metadata.duckdb). A release needs the
  branch merged, then `translate-labels-hu.py --apply-only --cache <that cache>` on the candidate generation's DB
  (no API cost; strings already cached are reused). Keep the cache file: it is the paid-for result.

## Site audit follow-ups (2026-11-30)

- [ ] **P2 Intermittent Cloudflare 525 on ins.gov2.ro** (2026-12-05). One of about 10 page loads failed with
  "SSL handshake failed" between Cloudflare and DreamHost, and one load timed out after 30 s. The 6 `curl` probes
  that followed answered 200. Check the DreamHost certificate (renewal, chain) and the Cloudflare SSL mode.

Source: [reports/site-audit-2026-11-29.md](reports/site-audit-2026-11-29.md). Its item 1.1 (XSS) is fixed and live.
- [ ] **P1 Summed KPIs that double count (audit 1.2).** At least 9 live headline KPIs add a total to its own parts
  (LOC108C/D/E, AMG1010, SAN107A, SAN108A; PMI114C probably). All have `verification: profile_flat`. All 9 are `kpi_total_checks` `unresolved`
  (INS has no Total option). Brief: [plans/ks-1-unresolved-sums.md](plans/ks-1-unresolved-sums.md).
- [ ] **P2 SAN110A/B/C headline is only "new cases".** The data holds only the "din total: cazuri noi inregistrate"
  rows (the "Total" option is in the metadata but not in the CSV). The INS check matches (734 = 734, 2025), but both
  sides are the new-case subset, so the headline reads like all persons admitted. Find out whether INS omits the Total
  rows or stage 6 dropped them (needs one TEMPO fetch), then fix the label or the fetch. Source: KS-1 step 1 report.
- [ ] **P2 Home-page change badges contradict dataset pages (audit 1.3).** `detect_trends.py` sums the whole file per
  period. Show a badge only where the dataset page itself computes a total.
- [ ] **P2 Largest CSV exports fail or stall (audit 1.4).**
- [ ] **P2 Content-Security-Policy on both hosts.** No CSP exists. It would have contained the XSS, which could read a
  visitor's own Ask key from browser storage. Static: `.htaccess`; API: a middleware header.
- [x] **P3 `app/static/js/datasets-page.js` is loaded by no page.** Removed 2026-12-06; only `_obsolete/datasets.html` loaded it.

## Refresh candidate summary (2026-11-29)

- [ ] **HZ-5c follow-ups.** (1) `deploy.sh` (manual deploy) does not write `CODE_COMMIT`, so after a manual deploy the
  summary cannot tell the served commit. Add the file there, or stop using manual deploys. (2) The summary treats a
  skipped static API parity check as "Do not publish". A VPS without `node` would then never get a ready verdict:
  decide whether to install node there or accept it. (3) A Romanian summary is not in scope; add it when the owner asks.
  (4) Automatic promotion: decide after a few weeks of summaries.

## Dataset page v2 (2026-11-26)

- [ ] **P3 — REST does not disclose `newer_vintage`.** The tools (Ask/MCP) warn when a newer table of the same
  concept exists (`tools/vintage.py`, from `app/data/concepts.json`), for example POP201K_localitate vs POP201H.
  `/api/datasets/{code}/data` and `/api/datasets/{code}` carry no such field, so a REST client (UAT Atlas) cannot see
  it. Add the same disclosure to the dataset metadata response (and the static engine). Reported by uat-1-spec 2026-11-29.

- [x] **P1 — Licence attribution and "not official" line (OGL-ROU-1.0).** Done 2026-11-29 on `fix/ogl-attribution`
  (not deployed). Pages, citations, evidence bundles, MCP instructions and llms.txt carry the owner-approved text; see
  activity-history. CSV/XLSX and SDMX are unchanged by decision.
  Licence evidence: the TEMPO-Online footer links the OGL-ROU-1.0 PDF.

- [x] **P3 — OGL follow-up: say which numbers are ours.** Done 2026-11-29 on `fix/ogl-derived-note` (not deployed);
  see activity-history. SDMX XML and CSV/XLSX carry no attribution: the owner accepts this (2026-11-29), no change.

- [x] **P3 — Home page scrolls sideways at 360 px.** Fixed 2026-12-06: `.footer-links` did not wrap (+8 px), and in EN the `.landing-search` button kept its label's min-content width (+68 px); now `flex-wrap` and `min-width: 0`. Measured scroll width 360 at 360 px on the home (ro/en/hu) and 7 other pages. The page is 8 px (RO) and 68 px (EN) wider than the screen.
  Measured 2026-11-29 on main and on `fix/ogl-derived-note` with the same result; cause not traced.

- [ ] **P3 — Decide: default period for monthly datasets (owner, open).** Since DP-10 the page and the KPIs start
  from the last full year when a dataset has annual and monthly series (SOM101E headline: 2025, not 2026-09).
  Option: start monthly datasets from the latest month. Owner keeps it open (2026-11-28).

- [ ] **P3 — Bubble matrix x labels overlap.** SOM101A_macroregiuni "Distribuție teritorială" (bubbles): the
  macroregion names on the x axis overlap at 1440 px. Rotate, wrap or abbreviate them. Seen in the DP-11 review.
- [ ] **P3 — A URL map period does not set the page grain.** `t={"choropleth":{"y":"2021-09"}}` alone still starts
  the page bar on 2025: the first period-pinned tile (horizontal_bar, default 2025) wins. URLs the page writes carry
  both, so this only affects hand-written links. A fix needs a re-fetch at plan time (DP-11 open issue 1).
- [x] **P2 — KPI total check fails on pinned locality dimensions.** *Done 2026-11-28 (DP-12 B, generation
  `82da1042`): 8 of the 10 datasets match INS; the two single-year children mismatch (see the P1 line).*
- [ ] **P3 — Reword `source_total_unchecked`.** Check first whether DP-12 part A already did it. Owners read
  "verificat cu INS" as contacting INS. Suggested wording: "suma noastră, încă necomparată cu totalul INS".

- [ ] **P2 — A check of another period or grain vouches for a KPI (DP-12).** `source_total_gate` compares periods as
  strings, so `"2026-09" < "2025"` is false. On `SOM101E` the annual 2025 KPI (263,714) carries the monthly 2026-09
  `source_check` (256,480, relative difference 0). The value equals the INS annual cell of the `_anual_localitate`
  child, but the provenance is wrong. A `match` must vouch only for the same period at the same grain.

- [ ] **P1 — The single-year locality children drop the "85 ani si peste" age group (DP-12).**
  `POP107D_varste_localitate` and `POP108D_varste_localitate` stop at "84 ani". The `_grupe_localitate` siblings hold
  "85 ani si peste". Their 2026 totals are too low by exactly that group: 21,179,764 + 466,456 = 21,646,220 (INS) for
  POP107D, and 21,092,570 + 465,074 = 21,557,644 (INS) for POP108D. Generation `82da1042` (2026-11-28) records both
  as `source_total_mismatch`, so the site and the tools refuse these sums. Fix
  the stage-12 age split to keep the open-ended top group in the single-year child. Check every other single-year
  child for the same gap.

- [ ] **P2 — A locality column without option rows reads as a verified singleton (DP-12).** 21 served datasets have a
  `REF_AREA_2` with no `dimension_options` rows. The aggregation policy sees at most one effective option and records
  `treatment=singleton`, `verification=verified`. In fact the sum adds thousands of localities. Fix one of two: write
  the option rows when the split makes the child, or stop the policy from saying "verified" for such a column.
  `check-kpi-totals.py` now compares these sums with the INS Total option.

- [ ] **P3 — Share one number.** A user wants to share a single cell, for example CLV104A
  "Consum total de alcool (alcool 100%)", 2019 = 9.1 L pure alcohol per capita. Give each cell a permalink
  (dataset code + one value per dimension + period). The link opens a small card: the value, the unit, the
  definition, the period, the INS source link and the generation id. Reuse the evidence bundle (`Dovezi`) for the
  "how was this computed" part. A published total or a raw cell can be shared directly. A summed value can be
  shared only where `data_query` allows the sum. Open points: entry point (click a table cell, a tooltip, a KPI);
  a social preview image (OG) needs a server render or a prerender step, which the static site does not have;
  a refresh can revise the value, so the card should show the generation's value and say when it was revised.
  *Owner decision 2026-11-27: the entry point is a click on a cell in the table's last column (the value).
  A note above the table and a tooltip on the value cells tell the user. Card contents, in build order:
  (1) value, unit, full label, published-or-summed, definition, INS source link, generation and fetch date,
  copy citation; (4) dataset notes and revisions; (2) series sparkline with the point marked, change from the
  previous period (and year on year for months), series high and low; (3) county rank and national value,
  share of the parent total. Actions: open the dataset page with the slice, CSV of the series, copy link.
  Basics first: brief `docs/plans/dataset-page-v2-fixes/brief-dp03-share-number.md` (raw cells only).
  OG/SEO later (decision 2026-11-27): `ins.gov2.ro/s/{key}` is a PHP file on DreamHost (PHP is on) that asks
  the API for the card JSON and writes the og tags; the API draws `og/{generation}/{key}.png` in Python on
  request, cached by Cloudflare as immutable. No data logic in PHP. On API failure: the general site tags.*
- [ ] **P4 — Public view counts on a shared number (idea, 2026-11-27).** Optional tracking code on the
  share card, with the card's public traffic numbers shown on the page. Open points: which meaning — site-wide
  counts per card, or a code per sharer so a journalist sees the reach of their own link; the static site on
  DreamHost has no server, so counts need a cookieless third-party counter with a public API (for example
  GoatCounter or Plausible) or a Cloudflare Worker; disclose it on the privacy page; low counts on most cards
  may look bad, so show them only above a threshold.
- [ ] **P3 — Spin off the dev-notes widget as a product (owner, 2026-11-27).** A drop-in feedback widget for all
  gov2.ro sites and beyond (DP-04 is the prototype: `app/static/js/dev-notes.js`, `/notes.html`). First research what
  already exists. Starting list, not verified: Marker.io, BugHerd, Usersnap, Userback, Feedbucket, Ruttl, Pastel
  (hosted visual feedback); open-source or self-hostable widgets to search for. Compare: no server vs hosted, element
  picking, screenshots, export, privacy (no third-party calls on public sites), licence. Then decide build or adopt.
  If build: its own repo, one script tag, no dependencies, config by `data-` attributes.
- [ ] **P4 — Dev notes: pick an element (2026-11-27).** After DP-04: mark a page element, not only the URL.
  The note keeps a CSS selector and the element's text; the list page reopens the URL and highlights it.
  See "Later" in `docs/plans/dataset-page-v2-fixes/brief-dp04-dev-notes.md`.
- [x] **P2 — KPI per option when a dimension has no total (2026-11-27).** *Done 2026-11-27 (DP-06, merge 65ffe69): `latest_by_option` KPI; 706 of the 1,614 `arbitrary_pin` datasets get it. The static site shows it after the next build (insights are recorded whole).* Example: TUR105E_localitate shows
  "Total indisponibil: doar o selecție parțială, nu totalul". Cause: `TYPE` (18 accommodation types, dim_type
  `indicator`) has no total option and no verified partition (`dimension_structure`: `flat`, `additive` NULL), so
  the composer pins one option ("Hoteluri") and `insights.py` suppresses the pinned headline (`arbitrary_pin`).
  Owner idea: in this case show the latest value per option instead of one total, as one line (or a small bar),
  the top 10 by value and "+N altele". Each value still goes through the aggregation policy for the other
  dimensions; never sum across the options. Open: which dimensions qualify (indicator-like, at most ~30 options?),
  and whether the collapse of the geo dimensions (locality → county → country, sparse data) is allowed here.
  Brief: `docs/plans/dataset-page-v2-fixes/brief-dp06-kpi-per-option.md` (one pinned dimension, 2–40 options).
- [ ] **P2 — Per-option KPI follow-ups (DP-06).** The card describes the whole dataset and does not follow the
  page filter (PA-02b rule: decide). 908 `arbitrary_pin` datasets still show "Total indisponibil": two or more pinned
  dimensions, or a dimension with more than 40 options. Review a sample for a better presentation.
- [x] **P2 — Dataset charts across a series break.** *Done 2026-11-27 (DP-07): markers and suppressed changes. Left: the note text as a hover tooltip on the break line (the chart's axis tooltip hides markLine tooltips; needs a shared tooltip formatter); break markers on `time`-type axes, if any.* Line charts and the KPI change cross `series_break` notes
  (leu 2005, census 2021/2022). Mark the break on the time axis (a vertical line with the note as tooltip), and
  do not compute a change across it in insights.
- [ ] **P3 — DP-05 follow-ups (rest after DP-08).** Done in DP-08: the races script, the map-only page year in the URL,
  re-plan on a width change. Left: tune the empty margin inside the map tile; decide whether a lone hero map should be
  narrower than full width (TAA0111 at 1440 px); re-render when the estimated heights change even if the plan does not
  (TUR105E 1024 → 360 keeps 952 px heights); a map with fewer periods than the page bar shows its latest period on load
  when the page year is not in its list.
- [ ] **P3 — Static site: two redirect hops for `/dataset/X`.** On a local Apache 2.4, `mod_dir` DirectorySlash first
  sends `/dataset/X` to `/dataset/X/` before the canonical rewrite, so a DP-09 redirect takes 2 hops. Check DreamHost;
  `DirectorySlash Off` or a slash-less rule order may fix it.
- [x] **P2 — Discovery ranking: "populatia scolara" (ro) ranks resident_population first.** *Done 2026-11-27 (night3): the generic population default no longer applies when another concept is named.* Found while re-pinning
  (2026-11-27): the token "populatia" dominates; the EN alias is fine. `KNOWN_RANKING_REGRESSIONS` in
  `tests/test_at01_discovery.py` asserts the current order and fails when it is fixed: remove the entry then.
- [ ] **P3 — Re-record the aq02/pa03 eval fixtures for 24871b06** (`data/eval/ask_tasks.json`, the pa03 answer
  record). An eval-baseline change: explain every diff.
- [ ] **P2 — `detect_trends.py` sums every row, Totals together with their parts** (found writing DP-10, 2026-11-27).
  Trend and breakpoint detection should read one verified series (the total or one level), like the KPI headline.
- [ ] **P3 — INT109C/E small multiples differ between runs** (found in DP-10, 2026-11-27): a tie in the composer's
  probe repin gives a different tile on repeated runs of the same code. Make the tie-break deterministic.
- [ ] **P3 — REST windowing estimate is a cross product** (night1, 2026-11-27): about 44× the real group count for
  POP107D_grupe_localitate. A joint distinct count (HLL of the column tuple) would be tighter, but the static engine
  cannot match it cheaply; keep parity unless it matters.
- [ ] **P2 — Owner: "annual wins" for mixed-periodicity headlines (DP-10 default).** Six headlines moved from the
  latest sub-period to the last full year (AMG111A/B, AMG131A/B, LMV102E, SOM101E: monthly 2026-09 → 2025). For monthly
  unemployment the latest month may be what readers want. Decide: annual wins, or the finest latest period.
- [x] **P3 — Empty selectable years on some tiles** *Done 2026-11-27 (fix/empty-years): marked "fără date", not hidden; hiding would remove data under other units.* (pre-existing, found in DP-10): INT104C (7 years), INT105B (7),
  INT105C (2), SAR118B (17) offer years with no rows. Hide those years in the tile's control.
- [ ] **P2 — Global unit row shows a default the tile does not use** (found 2026-11-27): INT104C/INT105C show
  "Miliarde lei" as active while the bar tile is pinned to "Milioane lei RON" (probe repin). Picking "Miliarde lei"
  changes the tile although it looks selected; it is also why some years look empty at first.
- [ ] **P3 — Session: find grouping opportunities (2026-11-27).** After the per-option KPI: scan dimensions with
  many flat options and no total, and propose groups that make sense to a reader (for example accommodation types:
  hotels, guesthouses, camping and cabins, other). Groups would be a curated list, like `curated_totals.json`,
  labelled as our grouping, not INS's, and summed only where the parts are verified additive.
- [x] **P2 — Leu redenomination (2005) is not a dataset note.** *Done 2026-11-27 (be13cad): note `leu-redenomination-2005` on 31 parent codes (scan: 51 files with a 2004/2005 ratio of 7,663–11,500; sub-annual break in July 2005, `data.first_month`). The number card keeps to the shared point's side of any series break. The dataset charts still cross it (next item). Owner: check the note text; `decided.by` says it is pending your check.* The number card for PPA103A (wheat, Lei/kg)
  shows the series high as "6.716 Lei / kg · Trimestrul I 2004": old lei, before 10,000 ROL = 1 RON. No note in
  `app/data/dataset_notes.json` mentions it. Find the datasets with lei values before 2005 and add a
  `series_break` note; the card's high/low and change (and the dataset charts) should not cross that break.
- [ ] **P3 — Number card follow-ups (DP-03, 2026-11-27).** Revisions ("INS revised this value on …") need a
  value history that we do not keep. County rank and share of the parent total (card part 3). A share link for a
  summed KPI or a grouped chart point (only where `data_query` allows the sum). Hover values on the card's chart.
  Social preview: decided (PHP on DreamHost writes the tags, the API draws the image), not built.
- [x] **P3 — Tests for the table header filters (DP-02).** *Done 2026-11-27 (DP-08): `table-filter-core.js` + Node tests, browser audit script.* No regression test covers them: the sort survives a
  filter change, Escape closes the popover, a null value fails a min or max bound, the Excel model of the
  checkboxes. A Playwright test, or move the filter rules into a module that Node can load (like `number-core.js`).
- [x] **P2 — The full pytest suite is too slow for agent work.** *Measured 2026-11-27 with the corpus: 2692 passed in 17.9 min. One test takes 236 s (`test_static_parity::test_static_api_matches_server_on_real_sample`, now marked `slow`); no other test takes more than 13 s. The 25+ min runs came from two suites overlapping. Agents: `-m "not slow"`, and never two suites at once.* About 2755 tests; one run took more than 25
  minutes on the Mac (2026-11-27). Find the slow files (`--durations=30`), mark them, and document a fast subset
  for frontend work.
- [x] **P1 — DP-05: layout by content size, one year control, map zoom (2026-11-27).** *Done 2026-11-27 (merge f628f33): TUR105E hero 2,271 → 668 px, small multiples full width, sticky page year bar, map zoom 0.8–6 with reset (v1 too).* Brief:
  `docs/plans/dataset-page-v2-fixes/brief-dp05-layout.md`. Example: TUR105E_localitate (stretched map, year
  slider 1,000 px under the map, 18 small multiples in a side column).
- [ ] **P3 — Context ratios: per capita, per km², and similar (2026-11-27).** Enrich values with a ratio where it
  applies: per 1,000 inhabitants (population from `core-assets`, `/api/reference/population`), per km² (UAT and
  county areas from `core-assets` polygons), per bed-place or per household where INS publishes the denominator.
  The discovery defaults already route some tourism ratios. Open points: the denominator's year and geography
  must match the value's (locality vs county, census year vs estimate); a ratio is our computation, so label it and
  keep INS's own cell next to it; only extensive measures (counts, sums), never rates or indices.
- [ ] **P4 — Choose the index base year.** DP-01 keeps the index base at the first period in the data
  (owner decision 2026-11-26, option A). If users ask: click a year to make it 100, kept in the URL.
- [ ] **P1 — DP-01: total inside a label, index notes, option pills, table filters.** Brief:
  `docs/plans/dataset-page-v2-fixes/brief.md`.
  - [x] Part 1 (option B): curated list `app/data/curated_totals.json` (brief `brief-curated-totals.md`, 2026-11-26).
  - [ ] Part 1 (option A): profiler rule for totals inside a label, after HZ-5b; the curated list is its test cases.

## VPS weekly refresh (2026-11-25)

- [ ] **P2 promote.sh: retry the static step on a DreamHost process limit** (2026-12-05): the `current` swap failed
  with fork EAGAIN / "exec request failed on channel 0", and the site stayed in a mixed state (API new, static old) for
  about 25 min. Retry with a backoff for these errors, and report a mixed state in the notification.

- [ ] **P2 VPS root disk at 91%** (2026-12-04): `/dev/sda1` has 3.4 GB free. The pipeline lives on `/dev/sdb` (13 GB free), but logs, the venv or apt caches on root can fill it. Find what grows (`du -xh / --max-depth=2`) and add a free-space check to the refresh notification.

- [ ] **P1 — HZ-5b: install the weekly refresh on the VPS.** HZ-5a is on `main` (`scripts/refresh-run.py`,
  `scripts/deploy/hetzner/promote.sh`, `lib.sh`; record `docs/plans/hz-5-record.md`, install steps in section 7).
  Before the install: run one monthly sweep run on the Mac (untested: does a new matrix get its context row?), and
  check whether the 2.2 GB node parity gate fits on the VPS (install Node and measure, add swap, or run it on the Mac).
  Open owner questions: `promote.sh --accept-failures` for a candidate with failed matrices; keep or delete `data.prev`.
  *Readiness report 2026-11-27 (read-only, from the VPS): `docs/plans/hz-5b-readiness-2026-11-27.md` — 4 blockers
  (DreamHost key/paths, seed rsync, log path, push first) and 8 owner decisions (disk: grow the volume; cron time; …).*
  `deploy.sh` now sources `lib.sh` and has not run against the host yet: read its dry run carefully.
- [ ] **P2 — The static build takes 107 min on the VPS (18 min on the Mac).** VPS rehearsal 4 (2026-11-29): the export
  took about 32 min (one dataset about 13.6 min), and the recording took about 75 min (about 19 min fixed: globals,
  places and recipes). First, flush `static_api.log()` and time the places and recipes recordings separately. Then
  consider incremental recording of the touched datasets only, or recording the fixed part in parallel. Record:
  `docs/plans/hz-5-record.md` §8.
- [ ] **P2 — Free memory on the VPS before a scheduled refresh.** In rehearsal 4, idle Claude sessions and their MCP
  servers held about 1.46 GB of the 2 GB swap. Close them before the cron run, or grow swap to 4 GB.
- [ ] **P3 — A matrix that really becomes empty at source stays in the retry set.** Since fix/exp101a-empty
  (2026-11-29), `6-fetch-csv` exit 3 for a matrix with rows in the corpus is a failure, so it is retried every run
  and freezes the watermark. Decide how an operator marks such a matrix empty (a flag, or a count of runs).
- [ ] **P3 — `6-fetch-csv` saves a multi-line non-CSV body (an HTML page) as a CSV.** `post_pivot` accepts any
  body with more than one line. Check for the `, Valoare` header instead, and retry otherwise.
- [ ] **P3 — Extend the stale INS-check rule beyond the dataset page.** `insights` passes the KPI's period to
  `dataset_meta.source_total_gate`; the `/data` headline, composer tiles and `tools/query` do not. Covering them
  needs `policy.js` and `build-static.py` to carry the latest period.

## Age bands (2026-11-22)

- [x] **P2 — AS-01: an age band that spans the others is the total.** Deployed 2026-11-24 (2ef14d8). AMG130M shows "Total indisponibil:
  niveluri de vârstă suprapuse" although `15 - 74 ani` equals `15 - 24` + `25 - 74`. Fix 1: the structure
  profiler marks such a band as the verified aggregate after a data check. Fix 2: the v2 page hides the
  whole-dataset refusal card while a selection is active. Brief: `docs/plans/age-span-total/brief.md`.
  Run after batch 2 is deployed. Revision 2 (2026-11-22): pin the spanning band by metadata, never sum.
- [x] **P1 — INS check for the 15 AS-01 datasets that sum SEX.** Done 2026-11-25: all 15 match INS; generation `9c3e8eaa` deployed. AMG111A/B, AMG131A/B (+ `_anual`,
  `_trimestrial`), AMG130M/N/O: `latest` stays withheld (`source_total_unchecked`) until `check-kpi-totals.py check`
  records a match. Inputs and a watcher are in `~/devbox/gov2/tempo-gen-as01/` (`watch-ins-check.sh`, writes to that
  clone only); then manifest, gates, promote, deploy. INS's data endpoint has been silent since 2026-11-22 ~23:20:
  check in a browser whether TEMPO Online works (outage) or only our scripted requests fail (throttling/block).
- [ ] **P2 — An explicit set of age bands sums silently incomplete** when one band has no data in the latest periods
  (AMG130M `15 - 24 ani` + `25 - 74 ani` = 385,079 for 2026-09; `15 - 24 ani` ends 2026-06). Refuse or disclose a
  missing member. Found by AS-01.
- [ ] **P2 — Stage 13 samples only the 3 latest periods.** `13-dimension-structure.py` (`SAMPLE_PERIODS`)
  builds levels from the options seen in that window, so an option that ends earlier is invisible to every
  proposer (AMG130M `15 - 24 ani` ends 2026-06 and the dimension is stored as `flat`). Affects every
  dimension of every dataset. Found by the AS-01 run, 2026-11-22.

## Data refresh (2026-11-20, generation 9f1cf61f)

- [x] **P1 — Batch 2 of the refresh: 840 matrices.** Done 2026-11-22, generation `5e226fc3`, deployed. A metadata sweep of all 1,943 INS matrices (2026-11-20) found
  1,127 updated since our copy (most of our CSVs date from 2025) and 24 new matrices. The INS news feed only shows
  the last month (21.10–20.11), so batch 1 took only its 327. The rest (826 updated + 14 new) is listed in
  `data/logs/batch2-codes-20261120.txt`. Run it on an APFS clone with `update-pipeline.py --matrix <list>`,
  then `--since <date> --global-profiles`, the audit, the manifest, the gates and a separate deploy. Expect 8–10 h.
- [ ] **P2 — Make the metadata sweep a pipeline step.** *(Partly done: `refresh-run.py` runs it monthly; not yet rehearsed.)* The feed misses any update older than about a month.
  The sweep script `scripts/utils/meta-sweep.py` fetched every meta read-only (about 90 min)
  and compared `ultimaActualizare` with `matrices.ultima_actualizare`. Add it to `update-pipeline.py` (e.g.
  `--sweep`), or run it weekly, so the corpus cannot fall behind silently again.
- [x] **P3 — Stage 12 leaves rows of a retired child.** *(Done 2026-11-25: `scripts/cleanup-retired-children.py`, run by `refresh-run.py`.)* It happened again in batch 1 (3 codes:
  `IND106C_numar_bucati_echivalent_4_osii`, `SAR118B_macroregiuni`, `SAR118B_regiuni`). The rows in
  `dimension_structure`, `matrix_profiles` and `sdmx_column_map`, the view profiles and the `_index.json` entries
  were removed by hand on the copy. `data/eval/chart_selector_baseline.json` still names them.
- [ ] **P3 — Re-run the chart-selector and agent evals on 9f1cf61f.** Not run in the refresh; baselines are
  generation-pinned and will show data-driven diffs.

## Public MCP review (2026-11-20)

- [x] **Replay published-cell citations end to end.** Fixed 2026-11-20 on `fix/mcp-published-citations` (0388830).
  The selection carries `value_source: "ins_published"`. `/data` and `/evidence` serve the same cells through
  `recipes.published_answer`. On `f20fc32a`, `TCP0341_judete` 2023 gives `TOTAL,2023,Ani,75.5` in the live JSON and
  in `result.csv`. Merged to `main` (b1ce84b); **not deployed.**
- [x] **Preserve qualifiers in discovery's suggested calls.** Fixed 2026-11-20 on `fix/mcp-discovery-scope` (ad99390).
  Discovery applies residence, a named locality and a currency as exact filters, offers a lookup, or reports them in
  `unapplied_constraints`. A national question uses INS's published national cell, or reports "national" as
  unapplied; it never prefers regional rows. Merged to `main` (b1ce84b); **not deployed.**
- [ ] **Use published-cell coverage when choosing an analytical tool.** For county infant mortality in 2024 discovery marks `POP209B_judete` unqueryable while `rank_entities` returns the published ranking. For a change between two years, evaluate whether the exact same breakdown and comparable published cells exist at both endpoints.
- [ ] **Use translated parent metadata on split discovery cards.** On an English resident-population query, the concept definition and split titles are Romanian. The parent has an English title and definition. Preserve exact filter values and localize the display text and split labels.
- [ ] **Locality filter on POP107D without grouping.** The aggregation policy compares metadata options with the
  SIRUTA-prefixed values of `REF_AREA_2` and refuses a filter-only pin (`slice_value_missing`). Discovery works
  around this: its locality call also groups by `REF_AREA_2`.
- [ ] **Exact locality matching in discovery.** Discovery matches a locality name by substring and applies the filter
  when one value matches, even if that value has another locality type. Compare the name with the label after the
  type prefix (MUNICIPIUL, ORAS, COMUNA) and use the type of the cue word. A locality without a cue word
  (a bare "Timișoara") is not detected.
- [ ] **Euro request where only a lei cell exists.** Discovery reports currency and "national" as unapplied. Say
  "available in lei" instead.
- [ ] **Evidence replay for published aggregates in `compare_periods`.** The `aggregates` field (INS national cells
  beside the ranked rows) has no evidence replay of its own. Check it against the `value_source` path.
- [ ] **`csv` link of a published citation.** It downloads the raw observations, not the published cell. The link
  description says so; decide whether that is sufficient.

## From the insseption review (2026-11-19) — [report](reports/2026-11-19-insseption-review.md)

- [x] **Lossy decoding in the metadata fetchers** (code fixed 2026-11-19: `tempo_http.decode_body`
  in `3-fetch-metas.py` and `update-pipeline.fetch_meta`; confirmed live: JUS109B sends raw 0xE2).
- [x] **Generation `be715608` (UTF-8 repair) deployed 2026-11-19.** API release
  `20261119-195536-be715608` on the VPS (previous `20261119-162844-adc6762a` kept); static release
  `be715608390e-3eefaead00b6` on DreamHost (previous `adc6762a4aed-33b01d1c1155` kept); rollback corpus
  `data/_archive/corpus-adc6762a`. Gates: full suite 2,435 passed / 63 skipped, strict local release
  check, VPS smoke, static check (537/537 API parity), `mcp_probe.py` live, headless smoke of 7 live
  pages (0 console errors, 0 failed requests, no U+FFFD). Copy folders `tempo-gen-20261118` and
  `tempo-gen-20261119-utf8` deleted; AQ-11 evidence kept in `data/_archive/gen-20261118-aq11-evidence`.
- [ ] **Re-pin generation-bound tests.** 27 probes are pinned to `062bd2b0` and 31 to `9b3e065d`; they all
  skip on `be715608`, so the generation-specific numbers are untested. Re-pin them to the served generation.
- [x] **TEMPO error envelope (HTTP 200)** (fixed 2026-11-19 in `6-fetch-csv.py`: exit 1, retried; a
  failed Totals-retry request is also exit 1 now, not exit 3). Not yet seen from `/pivot` in practice.
- [x] **Data-path probe before `update-pipeline.py`** (done 2026-11-19: `probe_tempo_data`).

## DONE 2026-11-19 — AQ-11 promoted; AQ-08, AQ-10 and the homepage refresh deployed

State on 2026-11-19: AQ-08 (chart hints) and AQ-10 ("Din care") are merged on `fix/ask-answer-quality`,
not deployed. AQ-11 (generation refresh) runs on the copy `~/devbox/gov2/tempo-gen-20261118/data`,
branch `aq-11-refresh` (brief [11-generation-refresh.md](plans/ask-and-public-mcp/remaining/11-generation-refresh.md);
owner decisions: drop the 95 `_judet` children, POP107D county variant → `_localitate`, retire the
TUR105EH note). **AQ-11 finished 2026-11-19:** branch `aq-11-refresh` (03d59d7, pushed, not merged),
record `aq-11-record.md` on that branch. New generation `adc6762a…` in the copy; staged deploy data in
`~/devbox/gov2/tempo-gen-20261118/deploy-data` (991 MB). Full suite on the copy 2,408 passed, 0 failed;
strict release check passed. Repeated-key violations 160 → 65 (the 95 `_judet` files gone); `has_time`
fixed on 339 profiles; chart eval: 43 expected changes (all `has_time`). KPI check not run (needs INS).
Before deploy, compare the release-check warning `run_recipe registered_unemployment_county`
`unavailable/query_budget` (public profile) with the served generation. Owner: wait until the other
agents finish.

- [x] **P1 — Promote and deploy** (done 2026-11-19; all merged into `main`; API release
  `20261119-…-adc6762a` on the VPS, static release `adc6762a4aed-33b01d1c1155` on DreamHost; rollback:
  previous releases on both hosts and `data/_archive/corpus-062bd2b0`). Still open from step 6:
  `mcp_probe.py https://api-ins.gov2.ro POP112A_grupe`, the CON103H and LOC104A cases, a chart hint in
  Claude Desktop. The steps were:
  1. Check the AQ-11 record: 0 repeated keys in county files, spot checks, full pytest and strict
     `release-check.py --local --stage` passed.
  2. Merge `aq-11-refresh` into `fix/ask-answer-quality`; push.
  3. Move the current `data/corpus` (generation `062bd2b0`) to `data/_archive/` (rollback); put the new
     generation in place.
  4. API: `prepare-deploy-data.sh`, then `scripts/deploy/hetzner/deploy.sh pax@78.46.142.169` (dry run),
     then `--apply` (smoke on a spare port, automatic swap-back). Ships AQ-08, AQ-10 and the data.
  5. Static: `build-static.py --api-origin https://api-ins.gov2.ro`, `release-check.py --static` with
     API cases, `deploy-static.sh _static --go` (keeps two releases).
  6. Live checks: `mcp_probe.py https://api-ins.gov2.ro POP112A_grupe`; CON103H and LOC104A cases;
     a chart hint in Claude Desktop; browser smoke of v1, v2, place and Ask pages.
  - Rollback: VPS `current` → previous release; DreamHost `current` → previous release; restore the
    archived corpus.
- [ ] **P3 — Redirect removed `_judet` pages.** All 95 removed codes are in the served `sitemap.xml`. Old
  `dataset-v2.html?code=X_judet` links should go to the `_localitate` sibling (static: `.htaccess` or the
  page's missing-dataset path).

## NEXT — Public API launch and UI notes — 2026-11-25

- [x] **P1 — HZ-6: Cloudflare rules for `api-ins`** (done 2026-11-25: the posturi rate-limit rule now also covers `api-ins`; see HZ-6 "Applied") (owner, dashboard): per-IP rate limit (429), Browser
  Integrity Check off for the API host, Bot Fight Mode off. Steps and checks:
  [hosting-hetzner.md § HZ-6](plans/hosting-hetzner.md). `/api.html` already promises the 429 behaviour.
- [ ] **P1 — Deploy the API page and UI notes** to the static site and the VPS: `/api.html`, API link in every
  top bar and in the home footer, gov2.ro links, search loader, `llms.txt` base URL (it said
  `https://ins.gov2.ro`, where `/api` is a 404).
- [x] **P2 — CP: profile pages for the large cities (≥ 200,000 inhabitants)** — brief
  [city-pages.md](plans/city-pages.md). Done 2026-11-25, merged on main, not deployed: `/places` has an "Orașe mari"
  section (7 municipalities and a link to Bucharest); six KPI cards per city, each checked against INS.
  Follow-ups: [ ] **P3 — Tourist arrivals for cities.** TUR104E sums match INS, but the structure types
  differ by year, so the series rule withholds the card; enable it with a curated "absent type = no
  establishments" declaration. [ ] **P3 — Resident population for cities.** TEMPO has no resident population
  at UAT level; the list uses the RPL 2021 census (core-assets) and the card shows domicile population. On a
  domicile basis Oradea and Ploiești would also pass 200,000.
- [ ] **P2 — MCP answers link to an interactive dashboard on ins.gov2.ro** (owner, 2026-11-25). Each
  `query_data`, `rank_entities`, `compare_periods` and `run_recipe` result should carry one link that opens the
  same selection as an interactive page on `https://ins.gov2.ro` (filters, period, level and chart), so a user
  can move from the assistant's answer to an explorable view. Today results have `get_evidence_links` (dataset,
  CSV, evidence) and the AQ-08 `data.chart` hint, whose link carries filters, period and levels only: dataset-v2
  has no stable preset for a bar ranking or a change ranking, and nothing shows a cross-dataset recipe. Design
  first (Opus): a URL contract for the preset (it must work on the static site, with no server), which views
  exist (dataset slice, ranking, change, recipe), and the contract field (`tempo-tools/2` is additive-only).
  Use `TEMPO_PUBLIC_SITE_URL` for the origin.
- [x] **P1 — NAV: one top bar for every page** (done 2026-11-25, merged on main, not deployed; at 375 px the bar wraps to two rows) — brief [nav-bar.md](plans/nav-bar.md) (Sonnet). Seven pages
  copy the top bar by hand and have drifted. Needed before selected user testing.

## NEXT — HZ-3 on the Hetzner VPS — 2026-11-17

`api-ins.gov2.ro` (API, Ask, `/mcp`) runs on the VPS since 2026-11-16 23:50 UTC (HZ-2 and the HZ-4
DNS cutover done; [journal](plans/hosting-hetzner-journal.md)).

- [x] **P1 — HZ-3: measure on Linux** (done 2026-11-17: [journal](plans/hosting-hetzner-journal.md), `hz-3-record.md`) ([plan](plans/hosting-hetzner.md)). Benchmark with the
  `api.env` settings, cgroup `memory.peak` over the week, final `MemoryMax=` (peak plus at least 50%),
  and the 10 live questions of 2026-11-15 against `https://api-ins.gov2.ro/mcp`. Explain the latency
  gap: new `discover_indicators` queries take 0.6-3.8 s on the VPS, 47 ms median on the Mac.
- [x] **P1 — Observation week, then promote the MCP** (closed 2026-11-25 by the owner; next: selected user testing; promoted on `/api.html`) (until about 2026-11-24): memory, restarts
  (`systemctl status tempo-api`) and `MCP_METRICS` in `journalctl -u tempo-api`.
- [ ] **P2 — Retire the Fly app `tempo-ins-explorer`** after the observation week. It still runs
  (`min_machines_running = 1`, two 1 GB volumes) but gets no traffic since the cutover. Before that:
  copy what is wanted from its `/logs` volume (`mcp-calls.jsonl`, `ask-chats.jsonl`). Rollback until
  then: restore the Cloudflare records A `66.241.124.71` (DNS only) and AAAA `2a09:8280:1::f3:e56d:0`
  (proxied) for `api-ins`. After: scale to zero or destroy the app and volumes, delete the
  `_acme-challenge.api-ins` CNAME, mark `scripts/deploy/fly/` and the Fly parts of `release-check.py`
  and AGENTS.md as legacy or remove them. Owner decides scale-down or destroy.
- [ ] **P3 — A split parent's dataset page is empty** (found 2026-11-17, same on the live static site
  and in the new build). `dataset-v2.html?code=SOM101B` asks for `rec/datasets/SOM101B.ro.json.gz` (404)
  and shows no tiles; only the children (`SOM101B_judete`, ...) are served. Redirect a parent code to its
  children, or show a list of them.
- [ ] **P3 — 85 "splits" have one child that holds every row of the parent** (found 2026-12-01, owner question on
  TUR105E_localitate). 74 are `hierarchy` splits, 7 `mixed_time_granularity`, 2 `multi_um`, 2 `geo_hierarchy`. The
  child adds only a code suffix and a "[localitate]"-style title suffix. It has no siblings, so the page cannot link
  any, and the parent code (TUR105E) is not served (see the item above). Typical cause: the data holds only the
  locality level (stage 6 drops the county "Total" rows). Fix direction: keep the child code (URLs stay stable),
  drop the title suffix for a single-child split, and redirect the parent code to the child. Longer term:
  `12-split-datasets.py` does not split when only one child would result.
- [x] **P1 — Correctness: a parent dataset double-counts a "Din care" subset** (fixed by AQ-10, merged
  2026-11-18, not deployed; [record](plans/ask-and-public-mcp/remaining/aq-10-record.md)) (AQ-09C sweep Q17,
  confirmed 2026-11-18). `rank_entities` on LOC104A (dwellings completed), 2023: București = 18,654 =
  13,834 "Din fonduri private" + 4,820 "Din care: din fondurile populației" (a subset of the first). The
  split child LOC104A_judete refuses correctly (`source_total_mismatch`), but its recovery proposes the
  parent, which has no structure check and returns `partial / unverified_total` with the sum. Fix: give
  the parent the same check (or a general "Din care" subset rule), and never offer an unchecked parent as
  the recovery for a refused child. Look for other parents with "Din care" options. Cause: the policy's
  `label_hierarchy_cues` does not know "Din care" (364 datasets have such an option). Brief:
  [10-din-care-subsets.md](plans/ask-and-public-mcp/remaining/10-din-care-subsets.md).
- [ ] **P2 — MCP usability fixes from the AQ-09C sweep** (fixes #1, #2, #3, #5 + MCP-04 **done in AQ-09**, merged
  2026-11-19 `e6c7005`, not deployed; sweep 8/20 → 9/20, calls 70 → 56; record `aq-09-record.md`. Open: #6, #7 (AQ-13),
  #9, #10, #11, #12. Brief
  [09-mcp-usability.md](plans/ask-and-public-mcp/remaining/09-mcp-usability.md), revised 2026-11-19, Sonnet agent) (2026-11-18; 8/20 answered correctly). Record
  with the ranked causes and 12 proposed fixes:
  [aq-09c-sweep-baseline.md](plans/ask-and-public-mcp/remaining/aq-09c-sweep-baseline.md). Not yet in a
  brief: discovery text (a "per capita" measure flagged as unapplied, filler words in the family query,
  `status: ok` on no match, tourism recipe offered for density, no warning when the asked period exceeds
  coverage); a named city resolved to its county (Q07); more concepts (life expectancy, infant mortality,
  dwellings, pupils, exports, EN wage aliases); INS Total cells for non-additive datasets (owner decision);
  month-to-year sums; a municipii-only class.
- [x] **AQ-09 + AQ-13 deployed 2026-11-20**, generation `f20fc32a` (= `be715608` + `published_totals` with
  `breakdown`, 20,659 INS cells for 12 matrices). API `20261119-233610-f20fc32a` (previous `be715608` kept);
  static `f20fc32ac8ec-9549144389c8` (previous kept); rollback corpus `data/_archive/corpus-be715608`. Gates: strict
  release check (2,534 passed / 63 skipped), VPS smoke, static 537/537 parity, live MCP probe and published-cell
  calls, 7-page smoke. Sweep 8/20 → 9/20 (AQ-09) → 13/20 (AQ-13).
- [ ] **Owner (core-assets) — County area, km².** No usable source in the corpus (AGR101A holds private ownership
  only and ends 2014; TAZ0221 is registered land; core-assets polygons have no area attribute). Proposal: a small
  reviewed km² table owned by core-assets; then area and density concepts here. Do not derive area from
  simplified polygons.
- [ ] **P2 — Named city → the locality dataset** (sweep fix #6): resolve a named city to POP107D's locality
  level, fix the `city_not_county` message (Q07).
- [ ] **P2 — Tourism arrivals vs nights as a choice (Q09); hint for overlapping education levels** (fix #10).
- [ ] **P3 — Measure the cold period scan on the VPS** before and after AQ-09 E (the 1.8–2.4 s of the 2026-11-08
  audit did not reproduce on the Mac).
- [ ] **P3 — Rebuild `data/eval/agent_search_baseline.json`** for `be715608` (17 top-set changes predate AQ-09;
  review the diff first).
- Owner decisions recorded 2026-11-19 (AQ-09): `weighted_mean` stays refused in rankings; a percent change of a
  percentage stays refused (use percentage points).
- [x] **P2 — AQ-13: INS published Total cells** (merged `9549144`, deployed with `f20fc32a`; record `aq-13-record.md`).
  Review fix: a published ranking never mixes geographic levels (split parents refuse; children rank).
- [ ] **P2 — Refresh TCP0341** (life expectancy): 65 male cells of 2022–2023 in the file differ from INS's published
  cells by 0.01–0.05 (INS revision). A file ranking with the published national value mixes vintages.
- [ ] **P2 — `compare_periods` on published cells** per area when the file has no Total (lookup ready:
  `recipes.published_selection`).
- [ ] **P2 — `discover_indicators`: a dataset with published cells counts as a verified candidate**, so `next_call`
  is the ranking or the query (today `no_verified_candidate`).
- [ ] **P3 — Concept and reviewed recipe for gross wage (FOM107E)**, as for net wage, if a recipe route is wanted.
- [ ] **Owner — AQ-13 phase 2:** a systematic Total fetch for the ~580 non-additive datasets, decided from live MCP
  refusal counts after the observation week. The spec format (`breakdown`, `area`) already supports it.
- [ ] **P2 — Ask hides a query table that holds the answer** (same chat). `query_data` returned the 42
  county rows for 2022. The page hid them as "a preview that does not answer the ranking", and the final
  text had no ranking. When the rows contain every entity of the requested ranking, show them sorted,
  or let the model sort them.
- [x] **P1 — AQ-08: chart hints and chart links in tool results** (built on branch `aq-08-chart-hints` 2026-11-18, not merged; record `aq-08-record.md`). Brief:
  [08-chart-hints.md](plans/ask-and-public-mcp/remaining/08-chart-hints.md). A `data.chart` hint for MCP
  clients and the Ask page; the link opens dataset-v2 with the selection preselected.
- [ ] **P3 — MCP Apps: an interactive chart inside Claude/ChatGPT** (after AQ-08). The MCP Apps
  extension lets a server return a UI resource that the client renders. Check which clients support
  it, then decide. No server-side image rendering (CPU on the 2-vCPU VPS).
- [ ] **P2 — Dataset note: domicile counts inflated by registrations in border counties** (2026-11-18,
  from a live Claude Desktop MCP test). POP107D (localities by domicile): Vaslui municipiu rises
  84,553 (2014) → 148,926 (2023) → 131,722 (2026), a steady climb, not a one-year boundary step; Huși,
  Tecuci, Târgu Bujor and Hârlău also grow. Cause (press, not INS): Romanian citizens from the Republic
  of Moldova registered at Vaslui addresses without living there, thousands per apartment; the 2021
  census counted about 63,000 in the municipiu. Fall after 2023: OUG 97/2005 amendment (max. ten persons
  per address; Senate vote Feb 2023, check the final act and date) and ID cards cancelled for fictitious
  domicile. Sources: Adevărul 2020-12-06
  (https://adevarul.ro/stiri-locale/vaslui/moldovenii-aproape-ca-au-triplat-populatia-2063613.html),
  Vremea Nouă 2023-02-09 (https://www.vremeanoua.ro/lovitura-grea-pentru-combinatorii-din-vaslui-care-isi-pun-locuintele-la-dispozitia-moldovenilor/),
  Veridica (Huși, 6,000 at one address). Claude guessed "boundary change" because no note explained it.
  Add a public note in `app/data/dataset_notes.json` (POP107D parent, covers its split children), then
  run `scripts/build-notes-report.py`. Prefer an official source for the law (Monitorul Oficial).
- [ ] **P3 — About page: say "No sign-in" for the Claude connector** (2026-11-18). Claude Desktop's
  *Add custom connector* detects "No sign-in" and shows a yellow warning ("anyone with the server URL
  can use this connector"). That is expected for a public read-only server, but users may read it as a
  problem. In the Claude line of the MCP section (RO and EN, `app/static/js/explore-app.js`), add:
  choose *No sign-in*, leave request headers empty, the warning is normal. Ship it with the next
  static build.
- [ ] **P3 — Cloudflare Page Rule → Configuration Rule.** `api-ins.gov2.ro/*` Browser Integrity Check
  Off is a legacy Page Rule (1 of 3 on the free plan). Move it when Cloudflare retires Page Rules.

## Homepage refresh follow-ups — 2026-11-18

Branch `feat/homepage-refresh` (hero, county tile map, feature band).
- [x] **Regenerate the Open Graph image** (2026-12-05): `img/og-{ro,en,hu}.png` replace `landing.png`.
- [x] **Stale corpus count in the meta tags** (2026-12-05): the home descriptions state no count.
- [ ] **Other pages still load `ui-rhythm.css?v=4`**: only `index.html` moved to `v=5`. Harmless now
  (the changes are home-only), but bump them the next time a shared rule changes.

## AQ-10 follow-ups — 2026-11-18

- [ ] **P3 — Revisit the sums AQ-10 now refuses** (owner, 2026-11-18: "do as you suggest, keep it to
  maybe revisit"). 84 datasets lost 232 default sums (whole AGR and SAN families; LOC104A/C, LOC105A,
  LOC106A, LOC107A lose 2-3 tiles). Accepted as double counts. Options to revisit: an explicit "drop the
  subset and sum the rest" rule (owner decision), or a refusal message that names the non-subset options
  (`utils.js`, `ask.js`). List: [aq-10-record.md](plans/ask-and-public-mcp/remaining/aq-10-record.md).

- [ ] **P1 — Indentation cue never sees the indentation** (found in AQ-10 review, 2026-11-18).
  `aggregation_policy.label_hierarchy_cues` and `_unprofiled_partition` judge the data value first
  (`dv if dv is not None else label`), and the parquet values are trimmed: 60 of 60 checked datasets with
  indented INS labels (400 dimensions have them) keep no indentation in the parquet. A label-encoded tree
  without a verified level is then summed whole (the AGENTS.md "label-encoded hierarchies" gotcha). Fix:
  judge the cue on the metadata label as well; run an impact report as in AQ-10 before the change.

- [ ] **P1 — After merging `aq-10-din-care`: deploy the API and rebuild the static site.** The recorded `rec/`
  answers change for about 84 datasets (LOC104-107, AGR111A-116A, AGR201A-203A, POP206, SAN102B/104A/105A and others).
  See [aq-10-record.md](plans/ask-and-public-mcp/remaining/aq-10-record.md).
- [ ] **P2 — Profiler: mark "Din care" options as nested.** `13-dimension-structure.py` profiles these columns
  `flat`. A later package can store the nesting so the structure is known, not only refused by label.
- [x] **P2 — A refusal message for subset options.** *Done 2026-11-27 (night2).* `label_hierarchy` says "no verified structure". Name the
  non-subset options and offer them as one explicit query. Needs `messages.py`, `utils.js` and `ask.js`.
- [ ] **P3 — Re-run `scripts/check-kpi-totals.py` after the next refresh.** Then count how many mismatches remain
  once "Din care" sums are refused (24 of 301 recorded mismatches are in such datasets).

## VPS backups — 2026-11-16

- [ ] **P2 — Recurring off-box backup of gov2-1** (owner's server, not only tempo). The 2026-11-16 backup
  to the owner's external disk was one-time ([journal](plans/hosting-hetzner-journal.md)). Nothing copies
  `prices.db`, `news.db`, `avize.db`, the posturi SQLite/Postgres data or the scraper outputs off the
  server. Options: a weekly pull from the Mac (the backup script in the journal), Hetzner backups
  (snapshot of the server, paid), or restic to object storage. Owner to decide.

## CI — 2026-11-16

- [x] **P1 — Check the last CI run** (added 2026-11-20). *Done (checked 2026-11-27): `requirements-dev.txt` pins `requests` and `tqdm`; the last three CI runs on `main` passed (17–23 min).* Run 44625642756 for `3f5752d` (the AQ-09 + AQ-13 push)
  failed the same way as below: `ModuleNotFoundError: No module named 'requests'` while collecting
  `tests/test_fetch_county_retry.py`, so CI ran no tests. After the fix below, re-run CI
  (`gh run rerun 44625642756` or a new push), check that collection passes, and triage the failures that
  appear. Check with `gh run list --branch main --limit 3`.

- [x] **P1 — CI runs no tests since 2026-10-28.** *Done (checked 2026-11-27): `requirements-dev.txt` pins `requests` and `tqdm`; the last three CI runs on `main` passed (17–23 min).* Collection stops on `tests/test_fetch_county_retry.py`:
  it loads `6-fetch-csv.py`, which imports `requests` and `tqdm`; `requirements-dev.txt` has neither
  (`requirements-pipeline.txt` pins them). Fix: add both pins to `requirements-dev.txt`, or
  `pytest.importorskip` in that test. The run of 2026-10-05 also failed (other cause, not read). Expect
  more failures once collection passes. Locally the full suite passes (2365, 2026-11-16).

## Repository structure — 2026-11-16

- [ ] **P3 — Split the repo in two: data pipeline, and serving (API, Ask, MCP, UI)** (owner idea,
  2026-11-16; not three repos, see below). The contract between them is the generation: parquet
  files, `metadata.duckdb`, `search.duckdb`, view profiles and `generation-manifest.json`. The
  pipeline repo produces a generation; the serving repo reads it and never writes it.
  - **Why not a third repo for the MCP:** `public_mcp.py` is a thin adapter. The eight tools, `data_query`,
    the grain guard and the policies are shared with Ask and REST through `registry.call_tool`, and
    AGENTS.md forbids adapters that re-implement those rules. A separate MCP repo would need these
    services as a versioned library, with no gain. MCP and API can already deploy separately (one
    repo, different env). Reconsider only if the MCP needs its own release cadence or team.
  - **Coupling to remove first (2026-11-16):** the app imports the pipeline module `sdmx_labels.py`;
    17 pipeline-side scripts import from `app/`, including stage 12 (`12-split-datasets.py`,
    `split_rules.py`), `build-search-index.py`, `repair-corpus.py` and `check-kpi-totals.py`. Decide
    per module: move it, or extract a small shared package that both repos pin.
  - **Also decide:** where the static-site build (`build-static.py`, JS engine and parity tests) goes
    (serving: it mirrors the Python services); where eval baselines and `data/eval/` go; the dev MCP
    (`tools/tempo-dev-mcp`, reads both sides); a written schema and version for the generation
    contract; how `prepare-deploy-data.sh` crosses the boundary.
  - Order: write the generation contract, remove the cross-imports in this repo, then split with
    history (`git filter-repo`). Not before the Hetzner move and MCP promotion.

## Chart selection and public MCP audit follow-ups — 2026-11-08

Source: [audit report](reports/2026-11-08-charts-and-mcp-audit.md). The code fixes are on
`audit/charts-mcp-2026-11` (merged into `fix/ask-answer-quality`). Owner decisions of 2026-11-08
are recorded next to each item.

- [ ] **P1 — Replace suppressed tiles instead of leaving the page empty.** The INS-total gate
  (`source_total_mismatch`) and the composer's grain check now suppress tiles with a visible reason
  (SCL104A_judete: 4 → 0 tiles; POP107D_grupe_judet, TUR105H_judet, FOM104D_judet,
  SOM101E_anual_judet). Owner accepted the interim state ("mark them as such"). Next: offer one
  verified level or the latest period as a replacement tile, and a corpus test that every composed
  tile returns rows or is listed under `suppressed`.
- [ ] **P1 — Hero tile from `published_totals`** (audit CH-15, owner: ok). FOM106E opens on
  agriculture × men although INS publishes a Total series the app already stores. The composer's
  default pin should use the published cell when one exists; define how a Total with no parquet row
  is presented. *Static site (checked 2026-11-28, DP-11):* `build-static.py` records recipe answers from the
  app, so the published recipes (Q2/Q3) already work there. Only `?value_source=ins_published` on `/data` and
  `/evidence` is refused by the engine, and no page requests it. Not ported (orchestrator session decision, DP-11). When the
  hero is designed, the Python answer embeds the published series and `build-static.py` records it. Check then the
  partitioned datasets and a change of the page filters.
- [x] **P1 — Pipeline: `has_time` for split children** (CH-10). Done on the copy
  `~/devbox/gov2/tempo-gen-20261118` (AQ-11, 2026-11-19): 339 profiles repaired, 0 left; the 11 other of the
  350 were `_judet` children that no longer exist. Not promoted yet; record `aq-11-record.md`.
- [ ] **P2 — Stage 12 and the orchestrator leave profile rows and view profiles of a removed child**
  (found in AQ-11). Stage 12 deletes the child's `matrices`, `dimensions` and `dataset_splits` rows and file,
  but not its rows in `matrix_profiles`, `dataset_trends`, `dataset_value_profiles`, `dimension_structure`,
  `dataset_coverage`, `kpi_total_checks`, nor its `view-profiles/*.json` and its `_index.json` entry
  (`generate_view_profiles.py --matrix` merges into the old index). AQ-11 deleted them by hand on the copy.
  Fix: let `swap_children` delete them, and test it.
- [x] **P2 — Redirect old `/dataset-v2.html?code=X_judet` links** (AQ-11). *Done 2026-11-27 (DP-07): the page redirects in JS (v2 and v1); the sitemap lists only served codes. Server-side 301 done in DP-09 (app, `.htaccess`, `serve.py`). After the next authorized static upload, check `curl -I https://ins.gov2.ro/dataset/AGR101B_judet`.* The served `sitemap.xml` lists all 95
  removed `_judet` codes. Send each to its `_localitate` sibling (or the parent) in the static build and
  the app; drop the codes from the sitemap.
- [ ] **P3 — `data/eval/agent_search_baseline.json` is stale** (found in AQ-11). All 17 questions already
  differ from the served generation 062bd2b0; only the three removed `_judet` entries were dropped. Rebuild it
  after the next generation is promoted (`scripts/build_agent_search_baseline.py`), and review the diff.
- [x] **P1 — Pipeline: stage-12 children that drop a key column** (AQ-11, owner: ok). Done on the copy
  (2026-11-19, not promoted): stage 12 now writes no `_judet` child unless the roll-up is verified. None is,
  so all 95 are gone and the grain audit lists no `_judet` file. The owner accepted that county figures
  come from the `_localitate` children. Original note: AGR101B_judet,
  POP201D_judet, POP201K_judet and SOM101E_anual_judet keep one row per locality after dropping
  REF_AREA_2. New rule: aggregate only with a verified additive measure, otherwise skip the child.
  Regenerate those four parents' children on a copied generation and re-run the grain audit.
  **Scope is larger (scan of 2026-11-18): all 95 `*_judet` files in the served generation have
  repeated keys** (e.g. AGR101B_judet: 2,416 repeated key groups, about 114 rows per county = one per
  locality; also AGR108B/109B/112B/115B/201B/202B, ART1xx, FOM104D, GOS1xx, JUS105C, LOC101B/103B/104B/108B
  …). The code fix (`94be06f`, 2026-11-08) postdates the served generation (built 2026-10-14), so every
  hierarchy parent needs the re-split, not four. The grain guard refuses every tile, so no wrong figure is
  shown, but 95 dataset pages are empty ("sursa repetă observații cu valori diferite"; owner screenshot
  of AGR101B_judet). Until the re-split: consider hiding these children from search and related lists, or
  sending their pages to the `_localitate` sibling. Brief (with the `has_time` repair):
  [11-generation-refresh.md](plans/ask-and-public-mcp/remaining/11-generation-refresh.md).
- [ ] **P2 — Newer-vintage caveat** (AQ-01, owner: ok, "we do the best with what INS offers").
  Births 2024: POP201A 148,916 vs POP201D 157,270. Tool results warn when a sibling table in the same
  concept is newer; discovery prefers the newest. Implemented in `audit/pkg-tools` follow-up; extend to
  the dataset page notes.
- [ ] **P2 — v1 yearly toggle** (CH-18, owner: ok). Default off for sub-annual data, incomplete last
  year marked. Stock/flow detection is out of scope.
- [ ] **P2 — Fly / Cloudflare: per-client keys and edge limits** (MCP-01, MCP-08; owner: later).
  Behind Cloudflare `Fly-Client-IP` is the edge address, so per-client windows pool real clients;
  use the Cloudflare real-IP header or an edge rate limit, and drop the fly.dev host from
  `TEMPO_MCP_ALLOWED_HOSTS` once Cloudflare is the only entry.
- [x] **Access logs** (MCP-07): owner keeps uvicorn's access log. The MCP notice now says the content
  log holds no IP and that platform logs may keep connection metadata.
- [ ] **P2 — Chart eval on the composer layer.** The selector eval diffs the selector against its own
  output. Add a hand-labelled set (allowed hero types, forbidden views, expected total) run against
  `compose_dashboard` on synthetic fixtures in CI; wire it into `release-check.py`.
- [x] **P2 — Gate `describe_dataset`/`discover_indicators` by scan size** (MCP-04; done AQ-09 E: bounds from parquet footers): they read whole
  parquets for period bounds (POP107D 2.4 s cold); read bounds from the dimension options instead.
- [ ] **P2 — MCP-09 remainder:** body-read timeout for slow clients; replace SDK error bodies with fixed JSON-RPC
  errors. *(Rotation of `ask-chats.jsonl` done 2026-11-27: `TEMPO_ASK_LOG_MAX_BYTES`, default 256 MiB, then `.1`.)*
- [ ] **P2 — Unit type at the source for IPC102\*** (AQ-05): `tools/units.py` overrides the envelope
  to `index`; fix the profile/classifier and drop the override. Remove "inflatie" from `no_concept` in
  the search judgments and the `NOW_A_CONCEPT` exception in `tests/test_pa02_search.py`.
- [x] **P2 — Re-pin the remaining 9b3e065d probes** *Done 2026-11-27 (peer session, merge of test/repin-24871b06): 13 files re-pinned to 24871b06, 71 skips now pass; values that changed are explained in the commit (an INS revision: POP201A births 2024 148,916 → 157,270). Left skipped on purpose: test_aq02_tasks/_pinned/_runner and test_pa03_recipe_evidence (recorded eval fixtures; re-recording is an eval-baseline task).* (test_at01_discovery, test_at01_changes,
  test_at01_scope, test_at01_recipes_links, test_aq04b, test_aq_discovery_county_unemployment,
  test_aq05a) so they run on 062bd2b0 instead of skipping.
- [x] **P2 — Pyramid and bar tiles over overlapping bands** (CH-08) *Done 2026-11-27 (DP-10).*: `mixed_grain_on_axis` is now a
  visible badge; the tile should restrict to one band set (AMG130M, AMG155F).
- [x] **P2 — Insights and `detect_trends` on one periodicity** (CH-05 remainder) *Done 2026-11-27 (DP-10); `dataset_trends` changes at the next profile run.*: the KPI change and
  breakpoints still read mixed TIME_PERIOD values; the composer's time pin can disagree with them.
- [ ] **P3 — Periodicity switch on the dataset page** (annual default, finest as toggle); show
  `aggregation.source_check.message` in the UI and in the tools' text; ranking chips should carry the
  pin label; `.agg-badge-mixed` styling.
- [x] **P3 — Tests with fixed ports collide** *Done 2026-11-27 (fix/night1): `tests/ports.py` `free_port()`; `test_static_parity` opens no port.* (`test_at02_browser`, `test_static_parity`,
  benchmark child tests) when several suites run at once; `test_aqlang_browser` needs the external CDNs.
- [ ] **P3 — `policy.js` lacks the per-dimension `kpi_dimension_checks` mismatch rule** Python applies;
  a sum short of INS where INS's parts agree (POP201A) needs a coverage check, not a policy rule.
- [ ] **P3 — Confirm "by domicile" wording for POP201A**; national variants for births; evidence link
  for `run_recipe areas:["TOTAL"]`; REST `/data` empty-slice reason (AQ-12); EN messages with RO unit
  labels; discovery noise on "medici".

## Public MCP operations — 2026-10-28

- [x] **P1 — Production `/mcp` fails on every question (Fly).** (superseded: the API left Fly on 2026-11-16; latency follow-up in HZ-3) `tempo-ins-explorer.fly.dev/mcp` timed out
  and `api-ins.gov2.ro/mcp` returned 403 to the smoke probe. Fly logs show `discover_indicators` failing with
  `INTERRUPT Error: Interrupted!` (the 10 s deadline) and Ask logging `provider_timeout`. Suspected cause, not
  verified: `fly.toml` has `min_machines_running = 0`, so the 512 MB machine cold-starts and the first queries
  overrun the deadline. Check the 403 is Cloudflare's Browser Integrity Check (error 1010, python-urllib UA)
  before blaming the app. Options: `min_machines_running = 1`, a longer deadline, or a different host. Owner
  decision: "we'll fix Fly or look for alternatives later".
  2026-11-15: `min_machines_running = 1` has been deployed since 2026-10-28, so a cold machine may not be
  the cause. Locally `discover_indicators` has a median of 47 ms. RSS reaches 375 MB after five calls, and
  the three DuckDB caps sum to 480 MB on a 512 MB machine. Memory starvation is the new hypothesis, not
  verified on Linux. Local reduction: [AQ-07](plans/ask-and-public-mcp/remaining/07-mcp-footprint.md).
- [x] **P1 — Evaluate the owner's Hetzner VPS as the API/MCP host** (done: deployed 2026-11-16, see HZ-3 above) (2 vCPU, 4 GB RAM, 40 GB disk +
  15 GB volume; the UI stays on DreamHost). It has 8× the memory of the Fly machine and dedicated vCPUs.
  Needs: Docker or a venv service, TLS (Caddy), Cloudflare in front of `api-ins`, the `/logs` volume,
  backups and an update procedure. Decide after AQ-07, with its measured memory profile.
- [ ] **P2 — Deterministic dataset cards for discovery** (owner decision 2026-11-15). One card per
  dataset, generated from data the pipeline already holds: a split child's restriction (for example
  "SEX = Feminin"), geo levels, first/last period, periodicity, unit and additivity, grain status, newer
  sibling. An LLM writes only RO/EN search phrasings (synonyms, everyday questions), which feed the
  search index and never an answer. No free-text LLM descriptions. Start only if the answer-quality eval
  shows that finding the dataset is the main failure; measure with the search eval before and after.
  Example: the live run of 2026-11-15 read `SAN104A_judete` as "women only" with no card saying so.
- [x] **P3 — Local MCP test server lives in a session scratchpad.** Moved to `scripts/serve-mcp-test.sh`
  (2026-10-28): data defaults to the repo's `data/` (`TEMPO_TEST_DATA` overrides), content logs to
  `data/logs/mcp-test`; mentioned in AGENTS.md next to `mcp_probe.py`.
- [x] **P2 — Re-pin corpus tests to generation `062bd2b0`.** *Superseded 2026-11-27: the corpus probes are pinned to 24871b06 (see the item above).* Since the 2026-10-28 consolidation the repo's
  `data/` is `062bd2b0` (= `9b3e065d` with a rebuilt search index), so 34 corpus tests that pin `9b3e065d` (probe
  numbers, PA-00 answer records, AQ-02 prerequisites) self-skip. Accept both ids where only search changed, or
  re-pin; then run `pytest -m corpus` and `scripts/eval-ask-tasks.py` with `TEMPO_DATA_DIR=data`.
- [ ] **Owner — Move `data/_archive/` (~8.5 GB) to the external HDD.** Old generation copies' DuckDB snapshots
  (FIX-03 repair and PA-00 refresh rollback evidence), reports, release-1028 evidence and the uploaded static
  build, gathered there by the 2026-10-28 folder consolidation (path map in `docs/CURRENT_STATE.md`). Nothing
  reads it; dated records still cite the old sibling paths.

## Ask/MCP answer quality follow-up — 2026-10-17

- [ ] **Live client test 2026-10-27 — follow-ups** (Claude Code + Codex on the local MCP; transcripts in
  `~/.claude/projects/-Users-pax-tempo-mcp-test/` and `~/.codex/sessions/2026/10/27/`, server log
  `tempo-rc-06b/mcp-test/server.log`). Fixed the same day: the `busy` queue, split children missing from
  search, opaque ranking refusals. Still open:
  - **Rebuild the search index in a generation.** `build-search-index.py` now gives split children their
    parent's English name, definition, tags and context (they had only a title: SCL101A_judete ranked 89th for
    "unitati invatamant"). The local test serves an index rebuilt beside the copy
    (`tempo-gen-20261012-search2`, symlinks + new `search.duckdb`); its manifest still records the old index's
    hash, so a release needs the index rebuilt in the generation and `build-generation-manifest.py` rerun.
    Known loss in the search eval: "cheltuieli educatie buget" now lists ASS113C (old list was weak too).
  - **Two-interval city change is refused by discovery** ("între 1990 și 2005 și 2010 și 2015" → "needs exactly
    two years") although `compare_periods` takes up to 4 intervals; read year pairs.
  - **`find_dimension_values` counts as a full scan.** AGE of POP108D_varste_judet (8.6M rows) was refused by
    the 5M scan cap; listing one column's values should be estimated (or served) separately.
  - **Population density is refused although its parts exist** (area: AGR101A by county, AGR101B by locality).
    A reviewed recipe (population / area, county and municipality) would answer it; INS's own enrolment rate
    SCL102A (national, by sex) was also not found when a model built its own proxy.
  - **Ask page:** the "Set your API key" notice is English on the Romanian page.
  - [-] **Publish the dev questions and answers (owner decisions, 2026-10-27).** *Dropped 2026-12-09: the owner
    decided that INS+ may record the questions and answers (Ask and MCP) but does not publish them.* Capture stays
    (Ask `TEMPO_ASK_LOG_CHATS`, MCP `TEMPO_MCP_LOG_CALLS`). The dropped plan was:
    - **Manual approval:** the owner approves each question before it is published; no automated
      personal-data scrub. Nothing is published without approval.
    - **Where:** a page on the site ("questions asked, with the answers given"), optionally with a downloadable file.
    - **Signature per user:** every published question carries a handle. Default: a random, friendly one —
      three words or adjective-noun-number (e.g. `vulpe-zâmbitoare-42`), generated once and kept in the
      browser (Ask) — which the user can edit to a real name if they want to be known. MCP clients have no
      browser: give them a handle per connection or session, or let them set one through an optional argument.
    - **Storage on Fly:** the log file is on the machine's disk and is lost on redeploy (`fly logs` keeps only a
      short window): add a volume or a periodic copy.
    - **Opt-out:** a "don't publish my question" choice on the Ask page (not possible over MCP).
    The MCP never sees the final answer (the client's model writes it), only the calls and results.

- [ ] **P2 — A year-range population question gets a one-year call.** 06C example check: discovery
  for "populația rezidentă a județului Cluj între 2015 și 2024" suggests `query_data
  POP105A_judete_grupe` with `TIME_PERIOD: ["2024"]` only, and the result is
  `partial/unverified_total` for a single county-year. The suggested call should respect the
  requested range (or say it does not) and use a verified total for an all-ages county
  population. **Range done 2026-10-27:** a span ("între 2015 și 2024", "2015-2024", "from … to …") or
  listed years become every year the data has, and missing years are named in a `period_range_partial`
  warning; a recipe says it answers one year per call. **Still open — the verified total:** the sum is
  right (equal to INS by county, every year, in the PA-00 check) but SEX and RESIDENCE are partitions only
  the metadata vouches for, so the result stays `partial/unverified_total`. Verifying it means serving
  INS's own county Total cells (POP105A in `published_totals.json`, like Q2/Q3) — an owner decision.

- [ ] **P1 — The public MCP refuses county-filtered work it should admit.** **2026-10-27:** a footer-statistics estimate cannot work (every row group spans all counties and years). The measured operator profile `scripts/deploy/fly/mcp-public.env` raises the cap to 5M, which admits both cases; enabling it awaits owner approval. A filter-aware count would need per-value row counts in the generation. 06C found the same
  cause for `rank_entities` cities in one county (Iași: 3,898,870-row estimate on
  `POP107D_grupe_localitate`). The admission estimate is the whole file's footer `num_rows`
  (`public_mcp` estimator), so filters never lower it.
  Original finding — **the county unemployment recipe is refused on the public MCP.** AQ-06B local
  candidate (2026-10-25, generation `9b3e065d`): `run_recipe registered_unemployment_county`
  returns `unavailable/query_budget` (estimate 1,369,357 rows > the public 1,000,000), even
  with `year` and one area. Discovery's reviewed default for a county unemployment question
  routes to this recipe, so MCP clients get a refusal where Ask (no scan cap) answers 1.2 for
  Cluj 2023. Options: a scan estimate that counts the recipe's own filters, a reviewed
  admission exception for recipes, or a raised cap backed by the AQ-01B Linux run. Don't
  change the cap without that run. `release-check.py --local` reports it as a warning.

- [x] **MCP `query_data` over every dimension of a multi-million-row file fails at the 160MB budget**:
  grouping POP107D_grupe_localitate (3.9M rows) by 4–5 dimensions returned `execution_failed` (DuckDB OOM; it
  does not spill these aggregates, even with a `temp_directory`). Record: `aq-01b-linux-run-record.md`.
  **Done 2026-10-27 (owner chose "refuse before execution"):** `query_data` estimates the groups (cheap bounds,
  else one HyperLogLog scan under the effective filters) and above 250,000 answers `unavailable/query_budget`
  naming the column to filter, with a `find_dimension_values` lookup. Measured at 160MB: 570k groups fit,
  860k failed. REST `/data` keeps its time window and no group limit.
- [x] **REST `/data` windowing under-counts locality columns** *(done 2026-11-27, night1 7ca1357: distinct count for unrecorded columns, Python and static engine)*: `_rows_per_period` uses
  `dimensions.option_count`, which is 0 for split children's `REF_AREA_2` (counted as 1), so a 4-dimension
  REST group-by of POP107D_grupe_localitate is not windowed and fails at 160MB (500). The site never asks
  for it. Fix: the same data-derived cardinality `data_query._group_estimate` uses.

Implementation status: [AT-05](plans/ask-and-public-mcp/06-answer-quality.md).
Remaining work is split into [small implementation packages](plans/ask-and-public-mcp/remaining/README.md).
On `fix/ask-answer-quality` (2026-10-17, code-ready, not deployed, not model/client-validated):
01A, 02A/B, 03A/B, 04A/B/C and 05A, each with an `aq-*-record.md` beside the specs.

- [ ] **Size public MCP for national locality rankings** (AQ-01B): 01A's harness
  (`scripts/benchmark-mcp.py`) shows the default cap refuses `POP107D_grupe_localitate`
  (3,898,870 rows) with no dispatch; a 5M cap in the child ranks 319 cities identically to
  the direct tool on macOS. **Postponed 2026-10-17 (owner):** where to run the 512 MiB test
  (local container runtime, a Linux Docker host, or a separate Fly test machine) is undecided.
  **2026-10-27: first container runs done under Colima** ([record](plans/ask-and-public-mcp/remaining/aq-01b-linux-run-record.md)):
  AT-04 mixed phases at 512 MiB, no OOM. Peak 73 % on arm64 and 76–77 % on amd64, the same
  with the 1M or the 5M scan cap and with smaller DuckDB budgets, so the REST and search heap
  drives it, not the cap. Still needed: worst admitted requests of every scan-gated tool, a
  ≥ 30 min soak (the heap still grew between phases), and an owner decision on the 75 %
  line for amd64. Do not change limits before that.
- [ ] **Five-client mixed load puts the heap near 400 MB at 512 MiB on amd64** (**2026-10-27, `aq/01bc-capacity`:** 160MB DuckDB budget, place profiles serialized and cached, slimmer recipe cache. Short runs are at 71–72 % heap, PA-04 at 71 % (was 96 %). A 30-min soak still reaches 78 % with a falling slope, so a ≥ 2 h soak is open; see `aq-01b-linux-run-record.md`), even with the MCP
  at its defaults (`aq-01b-linux-run-record.md`). Find what holds it (metadata/search caches,
  export buffers, view-profile JSON) before trusting the 512 MB Fly machine under real
  load. Lowering `TEMPO_DB_MEMORY`/`TEMPO_SEARCH_MEMORY` did not reduce it.
- [ ] **Live task evaluation** (AQ-02C): runner `scripts/eval-ask-tasks.py` + `data/eval/ask_tasks.json`
  is offline/scripted only (142/142 positives on generation 9b3e065d; scripted tool choice is not
  model quality). The live mode needs explicit provider/model/budget authorization. Also check
  whether real models pass `lang` (tool prose now defaults to Romanian).
- [ ] **Clear resolved known-limitation declarations** in `data/eval/ask_tasks.json`
  (T06, X03, X10 ×2, X10B ×2, X03B, X04B now show as `resolved`); `test_aq02_runner.py` uses
  T06 and X10B as vehicles, so re-point those tests first.
- [ ] **"Total" over a partial scope is still accepted** (AQ-02 T11 `ages_0_2_as_total`):
  the cell is real; nothing ties the word "total" to an `incomplete_domain` result. New check.
- [ ] **Claim checks, follow-ups** (AQ-03): recipe component columns (`stays`, `population`) as
  cells (changes two controls from flagged to withheld), "respectively"/enumeration alignment,
  number words. **Decided 2026-10-17 (owner):** only unit/period contradictions withhold prose;
  `definition_mismatch`/`direction_mismatch` and the other new reasons keep the claim unverified
  (turn partial). Revisit only with false-positive evidence from task runs.
- [x] **Harmonize partial status for unverified domains**: `compare_periods` returned `ok` where
  `rank_entities` returns `partial/unverified_total` for the same unverified collapsed domain.
  **Decided 2026-10-17 (owner):** `compare_periods` becomes `partial/unverified_total` too,
  values unchanged. Done (merged 2026-10-18); `false` also adds an `incomplete_domain` warning.
- [x] **County-scoped city rankings and unemployment default** — **Decided 2026-10-17 (owner):**
  "a county named in a city ranking narrows it to cities in that county" (exact county label,
  disclosed); generic unemployment defaults by level: county → registered (ILO has no county
  series), national/region/unknown → keep asking (national revised 2026-10-18); explicit
  definitions always win.
  Done (merged 2026-10-18; config in `discovery_defaults.json`, `place_filter` / `level_defaults`).
  București is never a county filter (city and county-level unit at once). A region around a
  city ranking is reported, not applied.
- [ ] **National unemployment default needs a figure**: the national ILO default leads to
  `describe_dataset AMG157A_anual` (age bands by sex, no total cell), so it gives no single rate;
  meanwhile INS's national *registered* rate exists only as a `published_totals` cell (SOM103A
  `TOTAL`, 2.9 in 2023) that no tool serves. **Decided 2026-10-18 (owner):** keep asking at
  national level for now (`levels` has county only). Revisit once a reviewed national figure is
  served (the registered published cell through a recipe, or an ILO all-ages total).
- [ ] **Unknown place names in a city ranking vanish silently** (e.g. "orașe din Turda"):
  neither county nor region, so not reported. Report as not applied.
- [ ] **AQ-04A follow-ups**: a generic population default at national level (kept as before);
  several years in one question pin only the last (`concept_search.parse_query`, raw search).
- [ ] **Area identity for recipes** (AQ-04B): `run_recipe` matches areas by exact label only;
  "Cluj-Napoca" → "Cluj", English names and cross-dataset labels need a reviewed contract.
- [x] **Default tool language** (AQ-04C): prose follows `lang`, default `ro`; MCP clients that omit
  it get Romanian sentences (codes unchanged). **Decided 2026-10-17 (owner):** Romanian stays the
  default; Ask also uses the site's language switcher (`lens_lang`) when the question's own
  language is ambiguous (merged 2026-10-18). A capitalized place name with Romanian letters no
  longer makes an English question Romanian; a lower-case one ("live in iași") still does.
- [ ] **Ask/tool text gaps** (AQ-04C): Ask HTTP-error texts are English, Pydantic
  validation details are English, the caption says "1 rânduri", `constraint_not_applied` is not
  shown on the page.
- [ ] **Historical city membership / constant boundaries** (AQ-05A): needs a reviewed source;
  until then those requests stay unavailable. Next analytical step is the 05B joinability audit.

## Ask/MCP initial model evaluation — 2026-10-16

Evidence and ground truth: `docs/plans/ask-and-public-mcp/at-04-initial-mcp-eval.md`.

- [ ] **Direction: analytical tools for complex questions (cross-dataset, correlations,
  patterns)**: the original seven `tempo-tools/1` tools answered one dataset at a time, so questions that
  mix datasets ("population vs surface", "top 30 cities with density") or ask for
  relationships ("what moves with unemployment across counties?") cannot be answered by any
  model. Build the missing layer as tools, so the model orchestrates and explains but never
  joins, ranks or computes by itself. Scope to spec (next package after AT-04, owner review
  first; it changes the shared tool contract, so a `tempo-tools` version bump).
  The one-year, entity-class ranking subset is now implemented in AT-05 (`tempo-tools/2`);
  joins, density and correlations remain open:
  - **Mix datasets**: join by entity key (SIRUTA/county code) after checking level, period
    and unit compatibility and definition (resident vs domicile population); the join states
    what matched, what did not, and refuses mismatches instead of aligning silently. Entity
    classes (cities, communes) come from reference data (`data/meta/uat-siruta.csv`, or the
    dataset that defines the set, e.g. `GOS102A`).
  - **Derived measures as tool figures**: ratios, per-capita and density, differences between
    entities, ranking by value with an entity-class filter and the full eligible set, each with
    a denominator and a unit the tool checked.
  - **Correlations and patterns**: correlation between two measures over the same entities and
    period, trend and outlier/peer search, each reporting n, period, excluded entities and
    missing values; descriptive only, with fixed wording against causal claims and a visible
    ecological-fallacy / small-n / series-break warning.
  - **Understanding datasets**: a reviewed catalogue of which datasets are joinable and on
    which key, with concept cards (unit, definition, coverage, level) so discovery can propose
    a combination, not just a dataset.
  - **Guard rails**: everything goes through the existing aggregation policy and grain checks
    (FIX-02); results carry provenance for every source; bounded scans and wire size
    (AT-03 gate); a sum or ratio with no agreement with a published figure is not `ok`.
  - **Evidence**: grow the question set in `at-04-initial-mcp-eval.md` with these questions
    and re-run it (`scripts/mcp_eval_client.py`) before and after each tool.

- [ ] **Definition/choice follow-up**: AT-05 now discloses a resident population default,
  or domicile for city rankings. Explicit definitions remain binding. Generic unemployment
  still clarifies; choosing a default is a product decision, not a coding task.
  AQ-04A moved the policy into `app/data/discovery_defaults.json` (validated at load);
  AQ-04B gives each choice a validated `action`. The unemployment default stays open.
- [x] **One-year ranked level query**: AT-05 adds `rank_entities` over the full eligible
  set, with SIRUTA city classification. Public national-query admission remains AQ-01.
- [ ] **Joined measures, density and correlations** (city-only changes done in AQ-05A):
  [AQ-05](plans/ask-and-public-mcp/remaining/05-analytical-extensions.md) 05B audit comes next.
  GOS102A built-up area is not administrative UAT area; ordinary population density remains
  unavailable without a suitable reviewed source. Do not silently substitute the denominator.
- [x] **Unknown-domain sums returned as `ok`**: AT-05 marks `sum_partition` results with
  unknown completeness as `partial/unverified_total`, including the two disagreeing births
  series. This is a qualification, not a repair or verification of their source totals.
- [x] **Interpretation and choices**: AT-05 handles “curentă”, plural cities and tourism
  ratio wording; AQ-04B/C add concrete choice calls, recipe-area lookup, series-break warnings
  and bilingual explanations.
- [x] **Capped unordered preview shown as a ranking answer**: AT-05 captions previews and
  withholds an unranked query table/prose when a ranking was requested.
- [ ] **Re-run task quality with actual providers**: see AQ-02; the original CLI experiment
  and deterministic tests are not native-provider acceptance.
- [ ] **Separate-origin Ask and hosted-client/release validation**:
  [AQ-06](plans/ask-and-public-mcp/remaining/06-client-and-release.md) scopes code, local gates
  and externally authorized checks separately.

## Theme preview findings — 2026-10-16

- [ ] **Repair category ancestry on canonical splits**: split datasets can have
  the correct `context_code` but empty `ancestor_codes` (for example school
  datasets in context `2505`). Exact-context catalog queries find them while
  ancestor-filtered browsing/category summaries omit them, so tree/header totals
  and result totals disagree. Rebuild ancestry from the context tree on a copy,
  validate direct/ancestor membership, then regenerate affected search/static
  records. Theme teasers use exact context membership as a presentation fallback;
  this UI change does not repair the corpus or the existing catalogue summaries.
- [ ] **Show the selected aggregate's scope in generic insights**: `CON104P` and
  `CON104Q` can select `Total valoare adaugata bruta` with an empty context label,
  although the dataset title describes GDP. Preserve that aggregate label in the
  dashboard/Ask/evidence context rather than implying GDP. The new theme previews
  explicitly select `PRODUS INTERN BRUT`; cover GDP/GVA with different numerical
  values when fixing the generic insight presentation. Also label `CON104S`
  as the GDP price index/deflator, rather than an ambiguous GDP growth headline;
  its theme preview now makes that distinction explicit.

## UI follow-up — 2026-10-15

- [ ] **Disclose bounded chart subsets**: `createSmallMultiplesChart` keeps at
  most 16 facets and `_orderedHorizontalBars` keeps at most 150 categories.
  Show the displayed/available count or add paging; a visible date range does
  not disclose omitted categories. Keep the full query result available.
- [ ] **County KPI source detail**: add a shareable detail view for the exact
  curated recipe/published total, including its definition and method. The UI
  now opens the curated comparison from a KPI and labels raw source links
  separately; raw dataset defaults need not reproduce a published or weighted KPI.

## Ask findings from debug logs — 2026-10-15

Four DeepSeek Flash runs with `TEMPO_ASK_DEBUG` (server log
`tempo-gen-20261012/reports/uvicorn-8080.log`): none failed at the provider; each hit
one of these.

- [x] **Compatible providers stop with an empty answer at 2,048 tokens**: DeepSeek
  Flash ended its last call with `finish_reason: length` and 0 text chars, because
  its reasoning used up `max_tokens`. The page showed "(no answer)". Apply
  `RESPONSES_MIN_OUTPUT_TOKENS` (8,000) to `_openai` in `llm_client.py` too. Treat an
  empty `length` stop as a recoverable error, not an answer. **Done 2026-10-16 (AT-02):** allowances per provider/model (8,000 for configured reasoning models, 64,000 per turn), an empty `length` stop gets one bounded retry then an explicit `output_limit` failure, never `(no answer)`; see [at-02-record.md](plans/ask-and-public-mcp/at-02-record.md).
- [x] **"Total" filter values are refused with an unhelpful hint**: the model asked
  `POP108D_grupe_judet` for `AGE: ["Total"]` → `slice_value_missing`. INS total rows
  aren't stored. When a refused value looks like a total, `_REASON_HINTS` in
  `agent.py` should say "no total rows are stored; omit the filter to sum the
  categories". *AT-01 (2026-10-15): the `query_data` tool explains the missing Total
  and offers the reviewed recipe, a policy-checked query without the pin and a value
  lookup; Ask still uses its old handler until AT-02.* **Done 2026-10-16 (AT-02):** Ask calls `query_data`, whose refusal explains the missing Total and offers the recipe, the unpinned query and a value lookup.
- [x] **Raw rows flood the model context**: the data tool lets up to 5,000 rows
  through (`limit=5000` in `_handle_query_dataset_data`). One refused aggregation
  fell back to 2,732 raw rows (187k chars), and `list_categories` returns 49k
  chars. Every later model call resends them, which slows it (14 s) and costs
  tokens. Cap rows sent to the model at a few hundred, with `row_count` and a
  "narrow it" note. The page keeps the full data. *AT-01: tool results are capped at
  200 rows and 32 KiB with explicit preview flags; Ask adopts them in AT-02.* **Done 2026-10-16 (AT-02):** the model gets 32 KiB / 200-row envelopes and at most 96 KiB of tool output per turn (older results compacted); the page keeps its table and gets links to the complete data.
- [x] **Conflicting-grain refusals give no way forward**: `POP10xD_*_judet` and
  `TUR105H_judet` are among the 160 conflicting-grain files (see "County hierarchy
  grain repair" below), so totals and group-bys are refused. The model then
  searched again and ran out of calls (8-model-call and 12-tool limits). The hint
  should name a working alternative: the `_localitate` child, or `POP105A` for
  county population. Search should rank such datasets above refused ones. *AT-01:
  `query_data` names a certified-unique parent/sibling as a candidate and discovery
  does not prefer conflicting files; Ask adopts them in AT-02.* **Done 2026-10-16 (AT-02):** Ask follows the tool's recovery candidates; a repeated refusal is not re-run and three failures in a row go to the final answer.
- [x] **Multi-step comparisons exceed the Ask budget**: "municipalities with the
  biggest population drop, 1992–2002 and 2010–2020" needs every municipality at
  four points in time, differences and a ranking; it ended partial. Consider a
  change/ranking tool (period A vs period B per area), or a recipe, instead of
  raising the 8-call limit. *AT-01: `compare_periods` (+ `/api/period-changes`)
  ranks every eligible entity per interval; Ask adopts it in AT-02.* **Done 2026-10-16 (AT-02):** Ask uses `compare_periods`; the 8-call/12-tool limits are unchanged.
- [ ] **Ask eval on the new providers**: no listed model has run `tempo_eval_agent`
  yet (needs a key per provider). Mistral `-latest` ids are unconfirmed in its docs.

## AT-02 / AT-03 follow-ups — 2026-10-16

From the Ask runtime and public MCP packages ([AT-02](plans/ask-and-public-mcp/at-02-record.md),
[AT-03](plans/ask-and-public-mcp/at-03-record.md)). Nothing is deployed.

- [ ] **Ask and MCP have had no live evidence**: no real provider, ChatGPT/Claude connector or Fly load
  run. AT-04: task evaluations with a budget, allowance defaults (2,048 / 8,000 reasoning / 64,000 per
  turn; `deepseek:*` is the only configured reasoning model), cost and quality per provider.
- [ ] **Ask page on a separate origin**: `ask.js` uses relative `/api/ask`. For the static site on
  DreamHost and the API on Fly: an API base in the generated `config.js`, CORS limited to the site
  origin instead of `*`, links resolved against the API base ([runbook](plans/ask-and-public-mcp/05-hosting-and-cutover.md)).
  Also check NDJSON streaming and the 90 s limit through Cloudflare's proxy (about 100 s).
- [ ] **MCP resource gate on the 512 MiB machine**: untested on Linux with the real corpus. One worker,
  per-worker limits only; `min_machines_running = 0` cold-starts may time out a connector.
- [ ] **MCP scan limit is the whole file**: split families over 1,000,000 rows (e.g. POP107D single-age
  children) are refused even for a one-county filter. Use partition statistics to admit them, with
  AT-04 evidence, or point clients to smaller sub-datasets.
- [ ] **Docker image smoke for MCP was not run** (`release-check.py --docker`, no Docker here).
- [ ] **Live MCP client compatibility**: schema acceptance, anonymous access and timeouts in ChatGPT and
  Claude connectors; directory submission.
- [x] **Ask claim binding remains bounded**: AQ-03 binds each number to one cell through its
  wording (entity, years, direction, unit, definition); ambiguity stays unverified. Follow-ups above.
- [x] **Tool messages are English only** (AT-01): AQ-04C localizes them (RO/EN catalogue
  `services/tools/messages.py`).

## Data refresh findings — 2026-10-15

- [x] **Single-age population children lack 85+, so their headline total is short**:
  `POP107D_varste_*` / `POP108D_varste_*` hold ages 0–84 only; "85 ani si peste"
  lives in the `_grupe_*` children. The summed latest KPI shows 21,179,764 against
  INS's 21,646,220 (2026), exactly the 466,456 aged 85+. The KPI check calls these
  children `unresolved` (`pin_not_single:REF_AREA_2`), so no gate withholds the
  value. Label the total "0–84 ani" or withhold it; check other `_varste` splits.
  *Done in AT-01 (2026-10-15): grouped `/data`, the static engine and the insights KPI
  carry `scope` (covered [[0,84]] of [0,null]); v1/v2 show "Vârste 0–84 ani (fără 85+)";
  16 `_varste*` children and POP201G/POP203A/POP203B ([15,49]) are flagged. The value
  is labelled, not withheld; no split or corpus change.*

## AT-01 follow-ups — 2026-10-15

From the analytical-tools package ([record](plans/ask-and-public-mcp/at-01-record.md)).

- [ ] **Scope note is missing from compare and place pages**: v1/v2 dataset pages and (AT-02,
  2026-10-16) Ask tables show the restriction note. Add it where compare and place pages show a summed total.
- [ ] **Coverage is checked for age dimensions only**: a split child that keeps one
  value of a non-age dimension (e.g. one sex) is not flagged; `domain_complete` then
  stays null. Also, the note says "Vârste/Ages" for every age-typed dimension,
  including non-person ones (enterprise age).
- [ ] **Tool messages are mostly English**: scope text, recipe and link messages are
  bilingual; discovery, query and period-change messages are not. Decide before the
  public MCP (AT-03) whether to localise them.
- [ ] **Allowed-columns lookup is repeated**: `run_query`, `_download` and the links
  tool each read `dimensions` + schema maps; a `data_query` helper would remove that.
- [ ] **Recipe cross-check failures are silent**: for a published recipe,
  `recipes.run` swallows the reconstruction error, so `check_unavailable` cannot say
  why the check is missing.
- [ ] **Period changes do not refuse known boundary breaks**: series breaks are
  warnings; administrative-boundary continuity is never verified.

## Public-alpha milestone plan — 2026-10-11

- [ ] **Five dependable questions: prepare and deliver the bounded web alpha**.
  [Plan and specifications](plans/public-alpha/README.md) organize the audit work
  below into PA-00 baseline/source-backed answer records, PA-01 consistent query
  and rendering behavior, PA-02 discovery/county journey, PA-03 tourism intensity
  and reproducible evidence, and PA-04 release/user validation. Start with PA-00;
  candidate sources and answers are not yet verified. Audience hypothesis:
  journalists/civic analysts working with county data. Public MCP, a second recipe
  and broader Ask work are deferred; exposed Ask must pass its complete gate.
  This is an implementation plan, not completed fixes or a release approval.

- [ ] **Fetch gaps that Q3 exposed (2026-10-11).**
  - SOM101E has no Bucharest rows, and its locality TOTAL option was dropped.
    So Q3 excludes Bucharest (range 0.6–0.7).
  - SOM101B/SOM101B_judete carry Feminin only, because the both-sexes Total
    was dropped at fetch.
  - Re-fetch both with their Total options once INS is reachable.
- [ ] **SOM101E_anual_judet is `conflicting`:** the split dropped the locality
  dimension, so it has many rows per (sex, county, year). Stage 12 should keep
  REF_AREA_2 or aggregate it explicitly. The parent SOM101E is fine.
- [ ] **ART124A stale mapping:** the file is canonical, but `dimensions` and
  `sdmx_column_map` still name `*_nom_id` columns. It is now refused as
  `schema_mismatch`. Repair it with `11-build-sdmx-codes --matrix ART124A` on a
  copy.
- [x] **Place pages Q2/Q3:** county KPIs now come from the recipes (2026-10-11).
- [ ] **Static site, before a public upload:**
  - choose the host and document root (owner);
  - run `release-check.py --static` on the build that will be uploaded;
  - smoke it on the real Apache: `.htaccess` rewrites, gzip handling,
    `Cache-Control`;
  - `deploy-static.sh … --go` only with authorization.

  Non-default selections on the biggest families (whole country, all years)
  are still refused over 12 MB. If users hit that, precompute county × year
  rollups.
- [ ] **Category page overflows at 320 px:** the facet sort pills
  (`.facet-group`, 377 px wide) overflow in server and static mode alike.
- [ ] **Agent search eval baseline is stale:** 13 of 17 top-10 sets differ on
  the 2026-10-05 copy because the baseline predates its search index. Rebuild
  it with `scripts/build_agent_search_baseline.py` after reviewing the
  differences.
- [ ] **ART124A insights still fail:** they log binder errors from the stale
  mapping; `/data` already refuses it. Same repair as the mapping item above.

## Public-alpha audit — 2026-10-11 (latest local integration)

Scope: `feat/structural-bar-toggle` at `6a727a2`, including FIX-02/FIX-03
integration, with repaired generation `a6737a263a34` on local :8093. These findings
supersede older observations where the same behavior was repaired; the production
deployment is not the readiness reference. Full reproductions, priorities,
acceptance checks and capability proposals:
[public-alpha report](reports/2026-10-11-public-alpha-audit.md).

- [x] **P0 — Share query validation and aggregation across MCP, Ask and REST (A01/A02)**. Latest MCP `tempo_query(POP107A, TIME_PERIOD=2025, group_by=TIME_PERIOD)` returns 129,072,774 while REST refuses the overlapping AGE aggregation. Ask accepts unknown `BOGUS=[Cluj]` and returns the national population with no warning. Route every consumer through one validated query contract; reject unknown columns and verify identical outcomes/effective filters on numerical fixtures. **Done 2026-10-11 (PA-01a, `pa/00-baseline` bc7c509):** `data_query.run_query` serves REST, Ask and MCP; parity tests in `tests/test_pa01_query_parity.py`; on the real generation, MCP POP107A is refused (overlapping_levels/AGE) and Ask rejects `BOGUS`.
- [x] **P0 — Preserve geographic series in Ask charts (A03)**. `ask.js::renderChart` excludes REF_AREA from series identity; two counties across two years become one last-county series. Use explicit roles/full remaining grain, reject duplicate chart keys, and verify chart/table agreement. **Done 2026-10-11 (PA-01c, 94d8d27):** `chartSeries` keys on every varying column and refuses repeated keys; `tests/test_pa01_frontend.py`.
- [x] **P1 — Prevent stale year-slider rendering (A05)**. FOM106F with an older response delayed 900ms displays 2000 values under a 2001 label/URL after rapid changes. Add per-tile request version/cancellation and invalidate pending responses after filters, views or datasets change. **Done 2026-10-11 (PA-01c, 94d8d27):** selection versions on refresh/refreshTile. `tests/browser/audit_pa01_races.py` FAILs on 6a727a2 and passes after.
- [x] **P1 — Require intentional alignment for correlations (A06)**. Compare currently independently selects latest periods; a fixture reports r=1.00 for 2023 versus 2025 without explicit lag. Use latest common compatible period by default, assert unique geo keys and disclose exclusions. Return undefined for constant axes, not r=0. Extend the existing Compare polish item rather than creating another comparison page. **Done 2026-10-11 (PA-01c, 94d8d27):** latest common period, per-period duplicate-county refusal, exclusions listed, r undefined (null) for constant/insufficient input; lag controls deferred.
- [x] **P1 — Make Ask dimension options searchable and actual periods discoverable (A07)**. AMG157G schema exposes only the first 20 historical months and a null time range. Add bounded option search/pagination and actual available period bounds, with explicit truncation and valid levels. Reuse for public MCP. *Partly done 2026-10-11 (070b589): `/api/datasets/{code}/options` (search, pagination, truncation, actual period bounds). Ask uses it as the `find_dimension_values` tool since AT-02 (2026-10-16).*
- [x] **P1 — Parameterize MCP samples (A08)**. `_sample_parquet` interpolates filter values as SQL literals. Bind values/paths and validate identifiers, shapes and positive limits; exercise apostrophes and adversarial literal input on synthetic data before exposing this tool publicly. **Done 2026-10-11 (PA-01a, bc7c509):** filters validated against the file's columns, values and path bound; adversarial-literal tests.
- [ ] **P1 — Fix Ask citations and mobile selectors (A09/A10)**. Citation/data links use nonexistent `/dataset.html`; 320px settings begin at x=-72; mobile Dimension Browser removes its selector with no replacement. Link to the current dataset slice and provide fitted, keyboard-accessible mobile controls. *Partly done 2026-10-11 (PA-01c, 94d8d27): citations open `/dataset-v2.html` in the current language and `/dataset.html` 301-redirects; links do not yet carry the query slice. Mobile selectors (A10) remain.* *Dimension Browser mobile select done 2026-10-11 (9b8829b); Ask 320px settings done 2026-12-09.*
- [ ] **P1 — Improve concept discovery and family grouping (A11/A12)**. Full repaired index coverage is available, but common vocabulary ranks unrelated concepts/variants; place theme substring matching leaves most Cluj datasets in “Alte”. Curate aliases, extract place/time context, group split families, map stable categories and explain definition differences in related results. Audit canonical v2 indexing (`noindex` currently set), meaningful initial HTML and sitemap; existing clean-URL/OG ideas remain relevant. *Partly done 2026-10-11 (PA-02, 070b589…072ff92): reviewed concepts with ambiguity/alternatives for Q1–Q4, place/year parsing, family grouping, stable place themes, relation labels, canonical `/dataset/{code}` pages, sitemap and robots. Open: broader vocabulary, locality resolution.*
- [ ] **P2 — Unify Ask configuration and strengthen evidence (A13/A14)**. Consume server-advertised provider/model availability, retain structured query state across turns, add deterministic derived calculations and bind claims to metric/place/period/unit. Numeric presence in a tool result is not semantic verification. Measure real provider tool-calling behavior and token usage before recommending alpha models.
- [ ] **Capability — Pilot safe joined-series recipes**. Build the minimal compatibility contract on existing metadata/SDMX/structure services; aggregate each source to a verified unique grain before a one-to-one join. First candidates: tourism intensity and salary purchasing power. Preserve denominator definitions/periods, exclusions and generation provenance, and expose the same operations through comparison, Ask and public MCP.

- [x] **PA-00 — Fetch INS reference total cells (prerequisite for Q2/Q3, verification for Q1/Q4)**. Stage 6 drops every "Total" option, so the corpus has no county all-activities net earnings (FOM106E) and no both-sexes unemployment rate (SOM103A/B). Proposed: a bounded read-only pivot fetch, stored as retained evidence with fetch time + sha256. Cells: POP105A totals for TOTAL + 42 counties 2012–2025, FOM106E TOTAL × Total sex 2008–2024, SOM103A Total sex 1991–2024, TUR105D totals 2024. INS was unreachable on 2026-10-11. See [answer records](plans/public-alpha/pa-00/answer-records.md). **Done 2026-10-12:** 4 requests, retained in `tempo-gen-20261005/reports/pa00-reference-cells/`. Q1 equal 2012–2023, Q4 numerator equal 2012–2024; Q2/Q3 reconstructions within 1.2 lei / 0.09 pp but differ once rounded in 9 % / 17 % of cells.
- [ ] **PA-00 — POP105A national 2025 differs from the INS cell by 7,120 but is recorded as `match`**. Ours is 19,036,031 and INS (fetched 2026-10-05) is 19,043,151. `check-kpi-totals` uses a 0.5 % tolerance, which is too loose for counts. Find out whether this is a revision after the 2 Sep 2025 vintage; use an exact tolerance for count totals. **Explained 2026-10-12:** INS revised POP105A on 10-09-2026 (2024–2025 revised, 1 Jan 2026 added); 2012–2023 match exactly. The tolerance fix is still open.
- [x] **PA-00 — Refresh POP105A, SOM103A, TUR105D in a new generation**. INS updated them after our export (10-09-2026, 09-02-2026, 08-04-2026): 1 Jan 2026 population, 2025 unemployment and 2025 stays are published, and 2024–2025 population was revised. Q1's 2024–2025 values no longer equal INS. Re-fetch on a copy and run stages B–D; FOM106E is current. **Done 2026-10-12:** copy `tempo-gen-20261012` (generation `d957e2919750`, not published); only those 15 files changed; Q1/Q4 equal INS by county in every year.
- [x] **Pipeline — global profilers and single-matrix view profiles can't refresh a few matrices safely**. `11-coverage-profiler.py`, `scripts/profile-values.py` and `detect_trends.py` rewrite every dataset (the coverage profiler zeroes geo stats on SDMX files), and `generate_view_profiles.py --matrix CHILD` builds a split child as a standalone dataset (no parent, wrong chart). The 2026-10-12 refresh restored untouched rows and ran the full view-profile build to a side folder. Add `--matrix` to the profilers and route children through `generate_sub_profile`. **Done 2026-10-12:** the three profilers take `--matrix` (scoped replace); the coverage profiler maps SDMX values by SDMX value/label; `generate_view_profiles --matrix` takes a list and builds children as sub-profiles (identical to the full run). A full coverage rebuild (children included) would change chart selection corpus-wide: run the chart eval before doing it.
- [x] **P1 — Bucharest is missing from 69 locality-level downloads (found 2026-10-12)**. `6-fetch-csv.py` groups localities by county through `data/meta/uat-siruta.csv`, which names Bucharest "Bucuresti" while TEMPO's Judete option is "Municipiul Bucuresti"; every Bucharest locality was unmatched and silently dropped (a warning only). 82 matrices list `179132 MUNICIPIUL BUCURESTI`; 69 of our CSVs have no Bucharest row (e.g. SOM101E, POP108C, LOC104B, GOS*, ART*, AGR*B). INS does publish them (probe: SOM101E Dec 2024 Bucharest = 8,702, in `tempo-gen-20261012/reports/probe-som101e-bucuresti/`). **Code fixed 2026-10-12** (alias + test); still needed: re-fetch those 69 on a copy and rebuild B–D, then re-check the Q3 reconstruction for Bucharest. Also make an unmatched locality an error, not a warning. **Done 2026-10-12 on the copy:** all 69 re-fetched through `update-pipeline.py` (69/69 ok, Bucharest present in all, 53 also gained localities SIRUTA cannot place); summed-KPI checks for the 255 affected datasets: 36 mismatches became matches, 13 parents newly checked show mismatches from overlapping education levels (SCL*), LOC104B. Also fixed: `179132 MUNICIPIUL BUCURESTI` was parsed as a county, which blocked collapsing localities in 157 datasets.
- [x] **Per-dataset note on missing source totals (follows the Total-cells decision)**. For each served dataset whose measure is non-additive (mean, rate, %, index) and whose INS matrix has "Total" options our fetch dropped, show on the dataset page and in `/api/datasets/{code}` which totals INS publishes that we don't have, and that no total is computed (or, for a recipe, that it is reconstructed and may differ by one unit). Compute the flag in the pipeline (2-metas options labelled Total vs parquet values + measure class), not at request time. Largely unnecessary if Total rows are kept at fetch. See [METHODOLOGY](METHODOLOGY.md) §4. **Done 2026-10-12:** `dataset_notes.source_totals_note`, derived from the Total options kept in `dimension_options`, shown on non-additive datasets.
- [x] **PA-00 — Serve INS's own Total cells for Q2/Q3 (decision)**. The recipes reconstruct county net earnings and both-sexes unemployment closely (≤1.2 lei, ≤0.09 pp), but the rounded value differs from INS in 65/714 and 103/615 cells, and the 2024 unemployment ranking order differs. Keep 'Total' options at fetch for FOM106E/SOM103A (or register the reference cells as a reviewed source) and keep the recipes as cross-checks. **Done 2026-10-12:** `app/data/published_totals.json` → `scripts/load-published-totals.py` → `published_totals`; recipes v2 serve INS's cells (country and regions too) with the reconstruction as `reconstructed`/`check`.
- [x] **Pipeline — refresh steps the orchestrator misses (found 2026-10-12)**. After a matrix refresh: (1) `10-classify-dimensions.py --matrix` must also run for its split children, or their `matrix_profiles` keep the old time range (the dashboard's year chip); (2) `published_totals` must be re-fetched and reloaded for matrices listed in `app/data/published_totals.json`, or recipes serve the previous vintage. Add both to `update-pipeline.py`. **Done 2026-10-12:** both added to `update-pipeline.py`, plus scoped profilers; it now honours `TEMPO_PIPELINE_DATA_DIR`.
- [x] **PA-00 — Bucharest place profile shows no KPIs**. `/api/places/county/municipiul-bucuresti` returns 0 KPIs, all `no_data`; the data uses `Municipiul Bucuresti` and the place name is `Municipiul București`. Breaks the county journey for Bucharest (PA-02). **Done 2026-10-11:** areas are matched by slug; Bucharest now shows 6 KPIs (population 1,709,458 for 2025, = Q1) and its parent region.
- [x] **PA-00 — KPI definitions blame INS for our fetch**. `place_kpi_config.json` says SOM103A has no both-sexes row and FOM106E no all-activities total. INS publishes both; stage 6 dropped them. Correct the text when the cells arrive, or now. **Done 2026-10-12:** the SOM103A definitions and the FOM106E notes now say our download lacks the total INS publishes.
- [x] **PA-00 — Server cannot report the generation of an unstaged corpus**. `/api/health` reads only `data/MANIFEST.json`, so a dev server on a corpus copy shows `manifest: null`. Fall back to `corpus/generation-manifest.json` so consumers can prove which generation they serve (PA-01 provenance). **Done 2026-10-11 (PA-01b, 9d14ea5):** `/api/health` → `generation` from `corpus/generation-manifest.json`; every `/data` result carries `generation` and `contract`.

- [ ] **PA-01 — Unavailable dataset pages explain too little**. On TUR105E_judet (conflicting grain) every tile is refused and the page says only "Nicio vizualizare nu are date pentru filtrele curente". It should say why (repeated observations in the source) and point to Tabel/CSV for raw rows or to TUR105D_judete. Applies to any page whose tiles are all refused (PA-02 copy).
- [ ] **PA-01 — Per-capita transform still uses the nearest year**. `dashboard-v2.js::normalizePerCapita` falls back to the nearest population year without saying so. Default to the same year (approved Q4 rule), and make any fallback an explicit, labelled approximation. Belongs with PA-03's denominator contract.
- [ ] **PA-01 — Ask remains excluded**. A07 (option search/period bounds), A13 (UI uses `ask-models.json`, not `/api/ask/config` models) and A14 (claim binding) are open. Own-key Ask is now off unless `TEMPO_ASK_BYOK_ENABLED` is set (ab4edc2); re-enable only after the gate passes.
- [x] **Dead code: `app/static/js/datasets-page.js`** (removed 2026-12-06) is loaded by no page and still links `/dataset.html`. Remove it or wire it up.

- [ ] **PA-02 — Comparison entry from the dataset page**. The selection headline compares chosen counties at a common period, but there is no "Compare with…" control near the header (and no compatibility preview). Build it on `/api/search` + `ComparePage.alignCounties`.
- [ ] **PA-02 — Search vocabulary beyond Q1–Q4**. `app/data/concepts.json` covers four families and their look-alikes. Long natural questions about other topics still depend on BM25 over stopword-stripped text. Add reviewed concepts as new guided questions are chosen (inflation, doctors, births…), each with judgments.

- [ ] **PA-04 — Memory under load (release blocker until measured)**. Locally (macOS, no limit), five clients peak at 1.2 GiB RSS; `/api/datasets?q=` alone reaches about 1 GiB, and the audited base commit behaves the same. DuckDB reports about 20 MB tracked, so the growth is allocator retention. Measure in the Linux image under 512 MiB with `scripts/alpha-workload.py`, then tune `TEMPO_DB_MEMORY`/`TEMPO_SEARCH_MEMORY`/`TEMPO_SCRATCH_MEMORY` or the allocator. Record in `pa-04/release-record.md`.
- [ ] **PA-04 — Place profiles are the slowest page**. p95 2.3 s under five clients (target 2 s); each KPI opens its own scratch DuckDB connection and scans parquet. Cache per generation or share one bounded connection.
- [ ] **PA-04 — Run the image gate and five formative sessions**. Needs Docker/CI and the maintainer's recruitment; script in `pa-04/session-script.md`.
- [ ] **Search falls back silently on a transient FTS error**. One failed FTS query (e.g. OOM) serves name-matching results for that request and flips `/api/health` to degraded. Consider retrying or returning an explicit error rather than different results.

The remaining conflicting-grain files and legacy-only coverage profiler are
already tracked in the FIX-03 repair queue below. Public analytical queries need
an explicit quality gate for those slices; this audit did not repair the corpus.

## Audit priorities — 2026-10-03

Current measurements supersede the older counts below; historical entries are
preserved. Audit covered the pipeline, shared services, deployment, docs, local
corpus, evals, and representative live desktop/mobile flows. No production
mutation or paid Ask call was made. Implementation packages and dependency order:
[fixes/README.md](fixes/README.md). Current operations: [CURRENT_STATE.md](CURRENT_STATE.md).

- [x] **P0 — Parameterize SDMX period filters (confirmed SQL injection)**. `app/routers/sdmx.py:105–108` interpolates `startPeriod`/`endPeriod` directly into SQL on a separate, unrestricted DuckDB connection. Local TestClient reproduction on `/sdmx/2.1/data/INS,AMG157G`: `startPeriod=9999` gives 0 observations; `startPeriod=9999' OR '1'='1` gives 1,614. Only this harmless predicate was tested, locally. Parameterize values and parquet paths, validate periods and positive limits, use a constrained connection, and close it in `finally`. Add regression tests that reject/treat the predicate as literal input. **Fixed 2026-10-05 on audit-fixes (FIX-01 phase 1)**: bound parameters, period validation, request-owned cursor; the injection payload now gets 400.
- [x] **P0 — Fix published headline aggregation and its provenance**. Live `/api/corpus/summary` reports IND118A electricity production as **115,962** million kWh for 2023; source parquet's `Total, din care:` is **57,981**, and component rows also sum to 57,981. `headline_config.json` sums both. IPC102A similarly averages three category indices without weights and calls the result consumer prices. Select a verified total or calculate a justified weighted statistic; expose source, slice, and comparison basis for every curated KPI. These custom SQL queries bypass composer/structure protections. **Fixed 2026-10-05 on audit-fixes (FIX-02 phase 1)**: IND118A 115,962 → 57,981 (real total row); IPC102A, AMG157G and AGR209C cards omitted (no aggregate or weights); SAN102A, IND101M, SCL103A relabelled; every card has `provenance`.
- [x] **P0 — Suppress unsafe aggregates when dimension structure is absent**. Live POP107A v1, v2, and `/insights` report **129,072,774 people** for 2025. Local reproduction: `dimension_structure.load('POP107A') == {}`, `_build_slice` returns no filters, and the query sums both single ages/five-year bands and counties/regions/macroregions. No repeated full-dimensional keys: this is overlapping statistical domains, not duplicate rows. Backfill verified structure for the parent and children; keep unverified overlapping dimensions out of headline totals and charts. Existing AGE-overlap entries below cover POP107D, but POP107A is currently affected too. **Fixed 2026-10-05 on audit-fixes (FIX-02 phase 1)**: POP107A total suppressed (`overlapping_levels`, AGE); POP107D reports 19,612,984 from one verified age level. Side effect: KPI coverage 2,551 → 1,602 datasets until structure is backfilled (FIX-03).
- [x] **P1 — Downloads must disclose or eliminate truncation**. Live `POP107A/download?format=csv` returns HTTP 200 and exactly **50,000** data rows while dataset metadata reports **485,825**. `download_dataset()` applies the chart row cap with no truncation warning/header, pagination, or complete-file alternative; XLSX uses the same query. Stream full exports or explicitly identify samples and offer complete downloads. SDMX also silently limits output to 50,000 observations. **Fixed 2026-10-05 on audit-fixes (FIX-04)**: complete streaming CSV, XLSX 413 above the sheet limit, SDMX complete-or-413, `X-Export-*` headers, preflight in the UI, export concurrency cap.
- [ ] **P1 — Preserve failed pipeline work and make success meaningful**. Beyond the existing child-script exit-code item: `update-pipeline.py` continues after metadata-fetch failure, ignores context/index/import subprocess results, treats profiling failures as non-fatal, and calls `write_last_run()` even when `failed` is nonempty. A date checkpoint can move past unrepaired updates. Track per-matrix/stage success and retries; advance the watermark only after required stages succeed; exit nonzero on required failures. Import/classify/build mappings before conversion and regenerate derived metadata for changed parents/children. Stage 9 depends on mappings, but this orchestrator never refreshes them.
  - 2026-10-05 (FIX-03 phases 1 + 2a, audit-fixes): retry state, frozen watermark, nonzero exits, `--lang en` rejected, import/classify/map before conversion, targeted refresh, atomic child sets. Still open: global-only profiles/search have no `--matrix` mode (`--global-profiles`); a first real run on a backed-up DB.
- [x] **P1 — Correct place KPI identity, recency, and units**. Live Bihor's “Rata șomajului BIM” is sourced from SOM103A, whose definition explicitly says **registered unemployment**, not BIM. `_query_kpi_series()` uses `ORDER BY year ASC LIMIT 30`: SOM103A has 1991–2024, but live KPI ends at **2020** (2.3) rather than current source 2024 (sex values 2.1/2.7). Baselines have the same oldest-30 limit. Other place rates use unweighted means of sexes/Urban/Rural, documented as approximations only inside config. Place-page displays population's percentage change as `0.1 pers.`. Use the proper indicator, latest periods, justified weights or visible approximation labels, dates on cards, and separate units for percent changes versus percentage-point changes. **Fixed 2026-10-05 on audit-fixes (FIX-06)**: registered-unemployment label, newest-30 periods, explicit change units, weighted birth/death rates, approximation badges. Bihor now shows 2024 data.
- [ ] **P1 — Reconcile the actual corpus and make invariants a release gate**. Current local corpus: **4,274** readable parquets, **4,102** matrices rows, **179** files without matrices rows, **7** matrices without files, **3,679** view-profile files, **596** parquets without a view profile, and **1** view profile without a parquet. `matrix_profiles` covers 1,986 matrices; `dimension_structure` covers 1,510 distinct matrices. Whole-directory scan found **57** files with **57,491** rows containing a NULL dimension, and **162** files where >20% of distinct `TIME_PERIOD` values fail the supported annual/quarterly/monthly pattern. These include leftovers/noncanonical files, so classify before claiming all are served defects or deleting anything. AMG115A and its splits demonstrably put hours-worked labels in TIME_PERIOD and real years in TIME_PERIOD_2. No legacy `value`-column parquets remain. Enforce schema/time/grain/registration checks before publishing a snapshot. `scripts/audit-corpus.py` still checks obsolete `data/view-profiles`, missing the real `data/corpus/view-profiles`.
  - 2026-10-05 audit (read-only, `scripts/audit-corpus.py` now fixed): 164 leftover + 15 zero-row parquets and the 7 metadata-only matrices (ECC103B, EXP101F, EXP102F, LMV101E, LMV102E, TNZ1211, TPG1346) need classification; 149 served files with >20% invalid TIME_PERIOD, 160 served files with conflicting duplicate keys, 225 `matrices.row_count` mismatches → FIX-03 repair phase.
- [ ] **P1 — Ship the search index and validate release artifacts before build**. `scripts/prepare-deploy-data.sh` copies metadata/parquets/view profiles but omits `corpus/search.duckdb`; the source file exists and staged file does not. Docker copies only that staged directory. Live search falls back to name matching: `unemployment rate` EN gives 9 hits, while the local FTS eval has broader ranked results; `salariu` puts 2008–2012 salary series first. Include the sidecar and ensure its FTS extension loads inside the image. Validate snapshot generation/hash, timestamp, file registration, search availability, and test results **before** `fly deploy`; a release command is too late to replace files already baked into an image. `.github/workflows/fly-deploy.yml` exists locally but is not tracked, and both `.github/` and deploy-data are ignored, so it is not evidence of reproducible CI/CD.
  - Partial 2026-10-05 (FIX-05 phase 1, audit-fixes): staging includes `search.duckdb`, `release-check.py` gate, FTS in image, tracked CI. Blocked for release: the local index covers 1,225 of 3,368 canonical matrices; rebuild with `scripts/build-search-index.py`. Docker smoke not yet run.
- [x] **P1 — Align SDMX data with its own DSD**. DSD code IDs are made by replacing spaces with underscores and truncating labels to 50 characters, while data/key filters use original parquet strings and normalized time values. Local AMG157G last-period response has **12 dimension values absent from its declared codelists**; TIME_PERIOD declares `Luna_...` IDs but data emits `2026-06`. Use one canonical code mapping for DSD/data/keys, preserve labels separately, avoid capped/incomplete codelists and collisions, and add a round-trip contract test. Reuse the shared schema resolver for stale metadata column names. **Fixed 2026-10-05 on audit-fixes (FIX-01 phase 2)**: shared `sdmx_registry.py`; out-of-codelist values 0 on AMG157G/POP105A. The 50,000-observation cap remains FIX-04.
- [x] **P2 — Validate request shapes and positive limits**. Live `/api/datasets?limit=-1` returns 500. Local `/api/datasets/ACC102B/data` with `filters=null`, `[1]`, or `{"TIME_PERIOD":1}` returns 500: JSON is parsed but its shape isn't validated. Add positive limit bounds, typed filter/group-by models, and useful 4xx errors; stop returning raw query/provider exceptions to clients. **Fixed 2026-10-05 on audit-fixes (FIX-01 phase 1)**: `request_validation.py`; limits ≥1, typed filters/group_by, 404 for unknown datasets, stable error body.
- [x] **P2 — Repair narrow-screen dataset controls**. Live POP107A at 390px viewport has **617px** document width in v1; v2 has **445px**. Topbar actions, chart pills, and dimension selectors overflow. Bihor place page fits at the same viewport. Make controls wrap/scroll within their container and add browser assertions for each main page at 390px. Desktop v2 renders useful tiles but long numeric axis labels are clipped and raw chart-type identifiers are visible. **Fixed 2026-10-05 on audit-fixes (FIX-07)**: v1 POP107A 618→390px, v2 445→390px; layout audit 56/56 across 7 pages × 4 widths × RO-light/EN-dark.
- [ ] **P2 — Turn existing evals into correctness checks in CI**. `python -m pytest tests -q` passes **38** tests, focused on place service and SDMX label helpers; they do not cover the SDMX HTTP contract, download completeness, overlapping totals, or pipeline checkpoint failures. Chart eval: 1,986 baseline datasets unchanged, **2,116 added** datasets lack baseline comparisons. Search eval: all 17 top sets unchanged, 2 order changes. These are regression checks, not proof that values are correct or deployment includes FTS. Add small synthetic numerical fixtures, failure injection for orchestration, DSD/data consistency, export completeness, and production-artifact smoke checks; review additions before updating baselines.
- [x] **P2 — Consolidate current operating documentation and backlog** — reconciled 2026-10-03 in CURRENT_STATE.md, the fix index, corrected operating docs and historical banners. Original audit finding: Old open items claim POP107A is unreachable, hundreds of missing files, legacy output, and an unimplemented stage-9 migration; current audit/activity log show those states changed. Lens dispatch is simultaneously open near the top and marked fixed under Perspectives. README says run scripts in numeric order although stage 9 needs stage 11 mappings. BILINGUAL/schema docs still describe old language/table/layout assumptions; README has case-sensitive broken `docs/backlog.md` and screenshot links to ignored files. Keep one current runbook and architecture/status index, mark historical specs as historical, and give current bugs severity, a reproduction, and acceptance criteria. Avoid mixing incident history, duplicate feature ideas, and release blockers in one undifferentiated list.
- [x] **P2 — Make Ask operation bounded and explicit**. `AskRequest.history` is an unbounded list of arbitrary dicts; provider/model values are unrestricted, the loop limits iterations rather than total dispatched calls, and there is no app-level request/concurrency budget. Fly config enables chat logging, including questions, answers, and tool traces. Browser keys persist in localStorage on a page loading third-party scripts. Bound history/tool/request budgets, disclose logging, provide an explicit key-persistence choice, and validate supported providers/models before enabling a funded public endpoint. No paid model call or credential inspection was performed during this audit. **Fixed 2026-10-05 on audit-fixes (FIX-08 items 1–7)**: validation, allowlist, budgets, redaction, opt-in key persistence, logging off, aggregation outcomes and `answer_check.py` in Ask answers.

- [ ] **Corpus repair queue (FIX-03)** — applied step by step on the copy `~/devbox/gov2/tempo-gen-20261005/data` (2026-10-05; snapshots in `snapshots/`, reports in `reports/`); nothing published yet:
  - [x] Fetch the 5 never-fetched matrices; EXP101F/EXP102F were **not** empty at source — INS answers a dimension with >1,000 options with a header-only CSV; refetched in chunks (`6-fetch-csv.py`) and checked cell by cell against the website export. EXP102F's metadata was stale (ended 2024) and was refreshed. All 7 loaded on the copy.
  - [x] Quarantine the 179 unmatched parquets (on the copy, `quarantine/quarantine-manifest.json`).
  - [x] Remap the time-shifted files: root cause fixed in classify/stage 11 (only period labels are time); 135 parents reset (`repair-corpus.py --step time-columns`) and rebuilt on the copy — 162 files, cell-for-cell identical apart from column names (INDICATOR, USUAL/ACTUAL_WEEKLY_HOURS, BASE_YEAR, MONTH, CREATION_YEAR); audit: 0 served time violations. CNF101F/CNF102C keep MONTH as a category beside annual TIME_PERIOD (YYYY-MM composition not done).
  - [ ] 95 county-split children dropped locality: preserve locality grain until disjointness is verified; rebuild the 15 children that dropped a non-locality dimension; investigate 50 source-duplicate files (do not dedupe).
  - [x] Stage 13 primary-key crash: 18 INT109* matrices had several CAEN dimensions all named ECON_ACTIVITY (`repair-corpus.py --step dim-columns`, 34 renames on the copy).
  - [x] Backfill `dimension_structure` (3,369 of 3,376 served on the copy) **and** check summed KPIs against INS (`scripts/check-kpi-totals.py`): 760 match, 326 mismatch, 363 no INS total. The live site's own summed KPIs disagree with INS in 385 of 936 comparable cases.
  - [x] Rebuild view profiles and `search.duckdb`; generation manifest `a6737a263a34`; release gate passes on the copy (strict mode blocks only on conflicting grain).
  - [ ] Review before publishing: chart-selector diff (39 primary changes, incl. 7 choropleth→line and 2 population_pyramid→line) and search diff (13/17 top sets) — then rebuild both baselines.
  - [ ] Decide whether to rebuild every trend/value-profile row (the copy keeps 8 Sep rows where they exist; the full rebuild moves 30 more primary charts).
  - [ ] Publish: stop server, `data/corpus` → `data/corpus.prev-20261005`, copy's `corpus/` in, `quarantine/` beside it; rebase stored `parquet_path` prefixes.

- [ ] **Source totals: follow-ups from the INS check (2026-10-05)**:
  - Keep INS's own "Total" rows at fetch (stage 6 drops options labelled exactly "Total", like nothing else does — the R TEMPO package keeps them). With source totals in the data, "use the aggregate row" works almost everywhere and summing becomes the exception.
  - The gate covers the headline (insights and the grouped time series v1 uses); composer tiles and other grouped `/data` queries still sum the same dimensions (ACC102B's stacked charts include the overlapping "In accidente colective" category). Needs per-dimension INS totals to decide which dimension is at fault.
  - Averages labelled with a count unit ("Numarul mediu de membri ai gospodariei", BUF103H/I) and stage-13 `additive` flags from coincidental sums (TKI0941, a percentage) still reach a sum; only the INS gate catches them.
  - `check-kpi-totals.py` unresolved: 82 split values not recovered, 24 options not found, 10 multi-value pins — extend before relying on `source_total_unchecked`.
  - Re-run the check whenever a generation is rebuilt; the gate trusts `kpi_total_checks` for the dataset, not per period.

- [x] **Pipeline path and CLI traps (found 2026-10-05)**: `11-coverage-profiler.py`, `scripts/profile-values.py`, `detect_trends.py` take no arguments (`--help` runs them and rebuilds their tables); `3-fetch-metas.py` has no `--matrix` and always writes the repo's `data/2-metas`; `6-fetch-csv.py` resolves `data/` from the cwd; stage 13's lock fallback DB is cwd-relative; `9-csv-to-parquet.py --matrix` takes one code (a comma list becomes one bogus code and an `unmapped_labels` row). Make them honour `TEMPO_PIPELINE_DATA_DIR`, add `--matrix`/argparse. **Partly done 2026-10-12:** profilers have argparse/`--matrix`; the orchestrator honours `TEMPO_PIPELINE_DATA_DIR`. Still open: `3-fetch-metas.py` path, stage 13's cwd-relative fallback, `9 --matrix` single code.
- [ ] **ART124A has no matrix/view profile** (legacy-shaped `*_nom_id` parquet; same on live). Re-convert or profile it.
- [x] **FIX-02 classified income averages as additive and summed them** (found 2026-10-10 from before/after screenshots): SAR119E's name/definition read as an amount, so the line added Feminin+Masculin means (61K lei vs 32,001) and the pyramid added mean+median. **Fixed 2026-10-11 on fix/02** (`dataset_measure` reads indicator option labels); 16 datasets flip to non-additive on the repaired copy.
- [x] **Stacked tiles stack overlapping categories** (fixed 2026-10-11: time × category tiles stack only where `_stack_ok`; 1,079 dishonest stacked tiles became lines): 1,241 composed `stacked_bar` tiles (mostly time × category) stack whatever the series dim holds. AED109A/AED301A/AED307A stack unverified "flat" categories; AED103A's series nests "Formala" in "Formala sau non-formala" in "Formala, non-formala sau informala". Apply the category-view rule (stack only a verified partition or sex/residence, additive measure) to the selector/composer's own stacked picks.
- [ ] **AED103A/AED305A x-axis silently drops categories**: their slices filter the breakdown dim to a profiler "level" (e.g. Nord-Vest, Sud-Est, "Profesional, complementar…" missing). The flat profile's levels for a mixed-breakdown dim are not real grains; check `dimension_structure` levels for `indicator` dims that pack several breakdowns.
- [x] **Time × category heatmaps keep the old look** (2026-10-11: up to 8 series open as lines with a lines/stacked/heatmap toggle; more stay heatmaps) (~1,000 tiles, years on one axis): the bars/grouped/heatmap toggle covers only category × category tiles. Decide whether lines or small multiples should be the default there.
- [x] **One-period temporal tiles** (2026-10-11: shown as category bars, or dropped when a ranking tile shows them): AED101A's "Evoluție în timp" draws a bar chart of a single year (2022). A temporal tile needs ≥2 periods; fall back to a ranking/structure tile.
- [ ] **Pyramid sex colours**: v2 pyramids draw Feminin blue on the left and Masculin pink on the right (live too, e.g. SAR119E). Usual convention: males left; check which colour scheme the rest of the site uses for sex.
- [ ] **Map unit pill on a split child**: v2 ACC102B_judete_numar_persoane shows "‰" on the territorial map although the child is "numar persoane" (seen on the repaired copy; not checked on live).
- [ ] **Coverage profiler is legacy-only**: `11-coverage-profiler.py` matches values by `*_nom_id` ids, so on SDMX parquets it finds no years/geo; `dataset_coverage` (1,959 rows, 8 Sep) is stale. Rewrite against SDMX values before rebuilding it.
- [ ] **`sdmx_column_map` keyed on truncated legacy names**: distinct dimensions whose labels truncate alike share one map row (root cause of the INT109 duplicates). Key by dimension id/position.
- [ ] **Fetch lessons from the R TEMPO package** (RProjectRomania/TEMPO, 2026-09): it requests every option including Total; per-dimension chunking (>300 options, chunks of 100) adopted as a fallback; it no longer sends `matRegJ`/`lastUpdate` (so the `lastUpdate` incremental-fetch idea below is unlikely to work).
- [ ] **Stale metadata**: EXP102F's `2-metas` file was a year old and lacked 2025. Compare `ultimaActualizare` with the INS catalog and refresh metas before CSVs.

- [ ] **FIX-02 residual gaps**: (1) grouping by a non-time dimension without a time filter still sums periods (`time_collapsed` is only a warning) — wrong for stock variables such as population; refuse or pin the latest period for stocks. (2) Axes whose overlap is only metadata-detected (counties + regions, unprofiled age) warn but are drawn as-is; refuse once structure is backfilled. (3) 93 currency/time-unit datasets flipped to additive under `dataset_measure()`; totals still require a verified partition, but spot-check a few. (4) v1 now makes 2–3 extra grouped requests per render; check latency on Fly.
- [ ] **Search eval drift**: after FIX-05 totals count the full match set, the search eval reports 9 `total_hit_drifts` and 2 order changes on 17 questions. Confirm the drift is the totals change, then review before rebuilding the baseline.

- [ ] **Follow-ups from the 2026-10-05 remediation review**: place cards colour rising unemployment green (direction colour ignores indicator polarity); place peer comparisons load whole profiles (slow); national/region unemployment baselines are unweighted means across counties and sexes (flagged as approximation); `ask-models.json` lists older model IDs; `1-fetch-context`, `2-fetch-matrices`, `4-build-meta-index` still always exit 0; FIX-04/FIX-08 limits not yet measured under a real 512 MB cap; Docker image smoke (`release-check.py --docker`) never run.

### Delegation map

Progress 2026-10-05: implementation for all eight packages is on the `audit-fixes` branch; remaining work is the FIX-03 corpus repair queue and a FIX-05 release that passes the gate — see each spec's Status line. The reconciled completed entries below record
previous fixes; they do not mark these new acceptance contracts complete.

| Findings | Specification |
|---|---|
| SQL injection, request validation, DSD/data mismatch | [FIX-01](fixes/01-api-safety-and-sdmx.md) |
| Home headlines, unverified overlaps, shared aggregation | [FIX-02](fixes/02-statistical-semantics.md) |
| Checkpoints, refresh ordering, time/grain/registration repair | [FIX-03](fixes/03-pipeline-and-corpus.md) |
| Silent CSV/XLSX/SDMX truncation | [FIX-04](fixes/04-complete-exports.md) |
| FTS staging, manifests, reproducible dependencies/CI/evals | [FIX-05](fixes/05-release-and-regression-gates.md) |
| Place identity, latest periods, weighting and delta units | [FIX-06](fixes/06-place-indicators.md) |
| Narrow-screen controls, labels and chart readability | [FIX-07](fixes/07-responsive-dataset-ui.md) |
| Ask budgets, validation, key persistence and logging | [FIX-08](fixes/08-ask-budgets-and-privacy.md) |

## Next up — reconciled 2026-10-03

Implement the [eight scoped specifications](fixes/README.md) in dependency order.
Start with FIX-01 SQL safety and FIX-02 trustworthy totals, then FIX-03 pipeline/
corpus and FIX-04 complete exports; FIX-05 gates publication. Place corrections
(FIX-06), responsive controls (FIX-07) and bounded Ask (FIX-08) follow their shared
contracts. Deferred feature work such as query-level time-range controls remains
open below; it does not take precedence over these correctness blockers.

## Data pipeline
- [ ] **Non-time TIME_PERIOD — FIX-03**: 2026-10-03 whole-directory scan flagged 162 files (>20% invalid distinct periods under supported annual/monthly/quarterly formats), including AMG115A parent and splits with hours-worked labels in TIME_PERIOD and real years in TIME_PERIOD_2. Counts include leftovers. Investigate classification/mapping before assuming a splitter-only cause; original 149-file count is historical.
- [ ] **Metadata/parquet registration drift — FIX-03**: current local state is 7 matrices without files and 179 files without matrices rows, not the historical 536/2,180 counts. Classify intentional unavailable parents and leftovers before repair; do not count every missing parent as a served defect. See audit priorities and CURRENT_STATE.md.
- [x] **POP107A reachability restored** — verified 2026-10-03: parent and six children have matrices entries and the parent loads live. Historical missing-file/registration incident is resolved for this family. Its incorrect 129M headline is a separate, still-open FIX-02 issue.
- [x] ~~**`parse_news()` doesn't validate matrix codes**~~: Fixed 2026-08-05. Recurred a second time (2026-08-05 run hit `113  Matrice`, same as the `86 Matrice` from 2026-07-20 — both rows are apparently persistent in the news feed history). `parse_news()` now filters `Cod matrice` values against `MATRIX_CODE_RE = ^[A-Z0-9]{4,10}$` and logs skipped rows; `fetch_meta()` now validates the response body with `json.loads()` before writing, so a bad code can no longer leave a permanent 0-byte file in `data/2-metas/`. Cleaned up the existing `113  Matrice.json` and regenerated `matrices-list.csv` (was silently truncated to 975 rows by the `4-build-meta-index.py` crash; now 1996).
- [x] ~~**Cartographic blank issue — legacy parquet column format**~~: Fixed via query-time remap. `dataset_data.py` now detects parquet schema (SDMX vs legacy v2) and reconciles dim names against the actual file via `sdmx_column_map`; `query_builder.py` accepts a `value_column` argument and aliases it to `OBS_VALUE` in the result. 67 legacy parquets (LOC103B_judet, EXP101D, LMV101B et al) — across clusters 1, 2, 3, 7, 8 — are now queryable.
- [x] **Legacy parquet migration completed** — stage-9 conversion and September 8 mapping backfill resolved the old 188/94/47-file migration queue. 2026-10-03 scan: zero value-column legacy files across 4,274 parquets. Canonical schema does not imply verified time/grain; remaining NULL dimensions and invalid periods belong to FIX-03. Historical details: activity-history.md, September 4–8.
- [x] **Retired lossy stage-12 SDMX writer** — stage 9 now emits SDMX directly, the old converter is deprecated and removed from the orchestrator; migration executed September 6 and mappings backfilled September 8. Original 1,108-file incident and verification are preserved in activity-history.md and reports/stage9-sdmx-migration.md. Do not run the deprecated converter. Remaining corpus defects are separately tracked in FIX-03.
- [ ] **Pipeline scripts don't signal failure**: `6-fetch-csv.py`, `12-split-datasets.py`, `13-dimension-structure.py` and `3-fetch-metas.py` contain **no `sys.exit` at all** — they always exit 0, handled errors included. `update-pipeline.py`'s `matrix_ok` gating therefore only catches unhandled tracebacks, which can hide corpus drift while runs report clean. The original missing-file/POP107A examples are historical; current counts are in the audit priorities. `12-parquet-to-sdmx.py` was fixed 2026-09-02; the other four need the same treatment, and flipping them will make runs start reporting failures that were previously invisible — a deliberate decision, not a drive-by.
  - Partial 2026-10-05 (FIX-03 phase 1): 3/6/12/13 now exit nonzero; `1-fetch-context`, `2-fetch-matrices` and `4-build-meta-index` still always exit 0. (`12-split` now swaps children atomically — FIX-03 phase 2a.)
- [ ] **Foreign-country geo classification**: `10-classify-dimensions.py` flags 410 unknown geo labels — the bulk are foreign country names (Franta, Germania, Italia, etc.) used in international comparison datasets. Add a `country` geo level (vs current county/region/macroregion) so these classify correctly.

## Deployment
- [ ] **Validated deployment and FTS staging — FIX-05**: stage a verified generation before image build, include search.duckdb, test its FTS extension inside the image and preserve rollback artifacts. Use a validated wrapper/CI flow; release_command cannot replace files already baked into Docker. Historical stale staging incident remains in activity-history.md. Current workflow is local/untracked.

## Lens (canonical dataset page)
- [x] **API-driven chart dispatch** — implemented July 19 (Perspectives Phase 1 below); LOC103B_judet choropleth and ranked-chart gates were repaired. The May smoke report is historical. Remaining selector/profile drift is tracked separately; do not redo this completed dispatch task without a new reproduction.
- [ ] **Backfill archetype for split datasets** — split children (`*_judet`, `*_regiuni_anual`, etc.) inherit no archetype from the parent matrix in `matrix_profiles`. Even after API-driven dispatch lands, archetype is still surfaced as a UI badge and used by other code paths. Re-run `10-classify-dimensions.py` on split children, or have `12-split-datasets.py` propagate the parent's archetype.

## UI / Navigation
- [ ] **Dimension Browser — language support** — dimension labels in the `dimensions` table are Romanian-only (no `lang` column in the actual DB). For EN lang, either: (a) add an `en` row per dim by translating labels during pipeline, or (b) fall back to Romanian labels with a note. The `dims-explorer.js` already passes `lang` to `getDatasets` for dataset names but dimension labels stay in Romanian regardless.
- [x] add static pages - how do we treat translations?
- [x] add proper title: 'INS+' + {code} + {title - first 15 words}
- [ ] add 'last updated' page 
  - [ ] investigate current situation, aren't the metadatas read right?
- [x] Dataset page breadcrumbs: links click through but navigate to home instead of the correct category — fixed: breadcrumb clicks now use `_findCategoryByCode` + `_restoreDrillFromUrl`
- [ ] **Pretty permalink URLs for category/theme pages** — currently `?cat=E:E1` (code-based). Should use slugs like `/?cat=economie/preturi` for SEO and shareability. Requires slug mapping (code → slug) built from category names, a slug→code reverse map on load, and updating `_syncURL`/`_restoreDrillFromUrl` accordingly. The `?cat=CODE:CODE` format can stay as a fallback alias.
- [ ] create a release log. how? backwards? 
- [ ] cleanup, refactor folders, move most scripts in a folder (`scripts`?) - and current scripts into `utils`?
  - Includes renaming the numbered pipeline scripts to match the real run order (see AGENTS.md phase table). Deferred 2026-10-05: filenames are referenced by `update-pipeline.py`, the dev MCP, ~40 docs and the activity log — do it together with the FIX-03 orchestrator rework, not as a standalone rename.

## Geographic profiles
- [ ] **Place profiles: norm by population toggle** — On any absolute-count KPI/indicator chart in place profiles, add a "per 1,000 population" toggle. Requires population lookup for place + year from `POP105A_judete_grupe.parquet` (or equivalent). Affects `place-page.js` KPI cards and indicator grid sparklines. Spec: `docs/superpowers/specs/2026-05-07-place-profiles-design.md`.
- [ ] **Place profiles: choropleth click-through** — Clicking a county on any choropleth map should open `/place/county/{slug}` in addition to (or instead of) the current filter behaviour. Add click handler in `app/static/js/chart-geo.js`.
- [ ] **Place profiles: dataset page cross-link** — When a dataset is filtered to a single county via `?place={slug}`, show a "Profil {name}" link in the dataset page header. Modify `app/static/js/dashboard-v2.js` (v2 page; `dataset-page.js` is archived).

## Misc
- [x] research data dissemination, where could we expose the data. Kaggle, Hugging Face, torrent, Jupyter notebooks or similar? Could we set an automatic pipeline to update data when it updates?
- [ ] check if all the datasets are in Tempo Online or also other sources from INS
- [x] enhance table view
- [ ] more, nice themes - mai light a bit off-white, Financial Times, or Anthropic, lighter dark theme
- [x] add dataset code to explorer
- [x] add flags to language switcher
- [x] add disclaimer, not official gov.ro site
- [x] add data download option, csv/xlsx?
  - [ ] disseminate data. Kaggle, Hugging face? Check legal?
- [ ] should we split repos, data fetching, UI? - so we make a dataset independent SDMX UI framework?
- [ ] responsive
- [x] fetch newly updated datasets
  - [ ] continuous fetching, gh actions?
- [ ] Look for same EU stats?
- [ ] large datasets show no data: LOC108B — root cause: 0.4% fill rate (locality dimension has 3172 options × 43 counties × 7 categories × 23 years = theoretical 43M rows, actual 188k). Choropleth eligibility fixed (geo fallback). Remaining issue: needs REF_AREA_2 (locality) filtered before chart renders. Consider splitting into county-level vs locality-level sub-datasets.
- [x] detect ro/intl -> language. (`?lang=en` URL param)
- [ ] translate, Hu/De
- [ ] clean up obsolete subts, refactor scripts - utils, scripts?
- [ ] static site? - see `docs/misc-ideas/static-site/`
- [x] add llms.txt
- [x] Dynamic page title + meta/og:description per dataset — set from matrix_name, time range, updated date on dashboard load; reset to defaults on browse/about
- [x] description, title, og:info should follow language — all three cases (home, category, dataset) now language-aware in `_updatePageMeta()`
- [ ] **OG images per dataset** — pre-generate a chart screenshot or branded card per dataset code, cache in `app/static/og/` (e.g. `IPC102A.png`). Set `og:image` dynamically to `https://ins.gov2.ro/og/{code}.png` when available, fall back to the default `img/og-{lang}.png`. Could be generated headlessly via Playwright during pipeline runs.
- [ ] **Clean dataset URLs** — serve datasets at `/{dataset-id}/` (e.g. `/IPC102A/`) instead of `?code={dataset}` for better SEO and shareability. Requires either a catch-all route in FastAPI returning `index.html` + JS routing via `location.pathname`, or static pre-rendering. Current `?code=` param can stay as alias for backwards-compat.
- [ ] how to deal with parent columns, like judete and localitati - SOM101E
- [ ] older datasets like sustainable development 2020 should be archived?
- [ ] add simpleanalytics ?
- [ ] **Ask default model is stale** — `app/config.py` defaults `TEMPO_LLM_MODEL` to `claude-sonnet-4-6`, and `fly.toml` doesn't override it. Pick the current model deliberately (cost/latency) and check `app/static/ask-models.json` matches. Fold into FIX-08.
- [ ] **`llms.txt` dataset count** — it's hand-maintained, and the catalog size drifts. Consider generating the count at serve time in `app/main.py`'s `/llms.txt` handler.


## Data Pipeline — API improvements (from TEMPO R pkg analysis)

- [ ] **`lastUpdate` in `/pivot` payload** — The R package optionally includes `lastUpdate` (from `details.lastUpdate` in matrix metadata) in the POST payload to `/pivot`. We never send this field. If the server honours it as a conditional-fetch, it could return only rows newer than that timestamp — enabling incremental re-downloads without full re-fetch. Worth testing on a dataset with a known `ultimaActualizare` date.

- [x] **Generic dimension chunking for oversized datasets** — Implemented `generate_chunks()` + `fetch_by_generic_chunks()` in `6-fetch-csv.py`. Recursively splits the largest dimension until each chunk fits under 25k cells (just below API limit). Tried after judet-split fails; aborts if >5,000 chunks needed (SAN101B, INT109C). Recovers ~14 previously-skipped datasets. Logs to `data/logs/generic-chunk-datasets.log`. Verified on INT101T: 37 chunks → 414,363 rows.

- [ ] **`ultimaActualizare`-based skip in incremental re-runs** — R package compares local file mtime against `ultimaActualizare` before downloading and skips if local is newer. `6-fetch-csv.py` currently skips only if file exists (regardless of age). Adding mtime-vs-`ultimaActualizare` comparison would make pipeline re-runs fast and safe for picking up INS updates without `--force`.


## Data intelligence
- [ ] correlations? 
- [ ] county profiles, demographics?


## Landing
- [x] Show latest updates
- [x] Flag interesting datasets
- [x] Some widgets per theme/subtheme/dataset


## Chart rules
- [ ] for long horizontal bar charts, prever vertical view
- [ ] bar charts, order by value
- [ ] if just 2 dimensions, don't give options to choose (axis, group), just to swap, transpose. 
- [ ] Max 3 dimensions no bubble but overlayed bars? Or up to 4? Matrix of bars?


## LLM Tooling — see plan `~/.claude/plans/peppy-fluttering-bubble.md`

Hybrid roadmap: minimal dev MCP → v1 user-facing agent → expand MCP → v2.
Architectural decision: tool-calling agent over existing safe services, **not** literal NL2SQL.
Shared substrate: extract `app/services/dataset_search.py` + `dataset_meta.py` once, reuse from MCP, agent, and existing routes.

- [ ] [OpenRouter](https://openrouter.ai/) version

### Step 1 — Minimal `tempo-dev` MCP (~2h) ✅
- [x] Refactor: extract `search_datasets()` and `get_dataset_meta()` from `app/routers/datasets.py` into `app/services/dataset_search.py` and `app/services/dataset_meta.py`. Keep route behaviour identical.
- [x] Write `tools/tempo-dev-mcp/server.py` (~150 lines, official `mcp` Python SDK) with 4 introspection tools: `tempo_dataset_info`, `tempo_search_datasets`, `tempo_chart_signature`, `tempo_sample`.
- [x] Add `.mcp.json` at repo root for repo-local registration.
- [x] Document in CLAUDE.md.

### Step 1.5 — MCP v2: query, catalog stats, FTS ✅
- [x] `tempo_query(matrix_code, filters?, group_by?, limit?)` — aggregated data queries via `build_data_query()`.
- [x] `tempo_catalog_stats(group_by?)` — corpus-level breakdowns by archetype/category/unit_type/geo/time_granularity.
- [x] `scripts/build-search-index.py` — FTS sidecar `data/corpus/search.duckdb` (14 MB, ~2s build). Bilingual search over names, 92k tags, definitions, categories.
- [x] `dataset_search.py` FTS-first strategy with LIKE fallback. "unemployment rate" → 130 results (was 0).
- [x] Full documentation in `tools/tempo-dev-mcp/README.md`.

### Step 2 — v1 user-facing NL→Data agent (~2.5h) ✅
- [x] `app/services/llm_client.py` — provider abstraction (Anthropic + OpenAI), normalised `LLMResponse`.
- [x] `app/services/agent.py` — tool registry, system prompt, `run_agent()` loop.
- [x] `app/routers/ask.py` — `POST /api/ask` behind `TEMPO_ASK_ENABLED` flag.
- [x] 4 agent tools: `search_datasets`, `get_dataset_schema`, `query_dataset_data`, `list_categories`. SQL never LLM-generated — calls `query_builder.build_data_query()` directly.
- [x] Live end-to-end test — done (2026-04-09). See `docs/misc/nl2br-output/` for 5 iteration outputs.
- [x] Minimal chat UI for `/api/ask` — `app/static/ask.html` + `app/static/js/ask.js`. Multi-turn history, text answer with markdown-lite rendering, citations, data table (up to 200 rows), auto chart (line/bar), warnings banner, collapsible tool trace. "Ask" link in main topbar.
- [x] **Agent: code-level query guardrail** — implemented in `run_agent()`. When model hits `end_turn` without calling `query_dataset_data` but search returned results, injects one synthetic user turn forcing schema+query. One-shot per run (`_guardrail_fired` flag). Fires for OpenAI models; Anthropic models never trigger the condition.
- [ ] **Agent: search ranking "județe" buries topic matches** — queries containing "județe" (or "judete") consistently rank LOC108B (construction permits with "judete si localitati" in name) at #1, pushing labor-market datasets like AMG157G/AMG159E to positions 3-7 or off the top-6. Root cause: FTS treats "judete" as a strong content match for datasets whose names contain the phrase literally, while thematic terms like "somaj" are treated as equal weight. Fix options: (a) boost datasets where query terms match the *indicator* part of the name vs the *geo qualifier* part, (b) strip known geo filler terms ("pe judete", "pe regiuni", "pe localitati") from search queries before FTS, (c) penalize LOC* context_code when query contains labor/employment vocabulary. Tracked separately from the agent — this also affects the catalog `/datasets` page.
- [x] **Agent: restore `search_datasets` default limit to 10** — reverted from 6→10. AMG159E (regional unemployment) at position 7 now visible.
- [x] **Agent: double-counting via unfiltered Total rows** — fixed via per-query parquet inspection. When the agent's `query_dataset_data` is called with `group_by`, `_detect_total_locks` scans each non-grouped, non-filtered dim for a `Total` value (`LOWER(TRIM(col))='total'`). If found, the handler locks those dims to Total and warns `Auto-applied Total filters: …`. If locking returns 0 rows (non-cross-product marginals like `TFP0512`), it falls back to the unfiltered SUM and warns `POSSIBLE DOUBLE-COUNTING: …` with an explicit re-query suggestion. Verified on `FOM104G`: buggy 28.25M → correct 5.36M for 2023. POP107D unchanged (parquet was pre-stripped). System prompt updated to teach the LLM how to read both warnings.
  - [ ] Follow-up: tighten the `query_dataset_data` 0-rows-strip-Total fallback so it doesn't undermine an explicit Total filter when the parquet truly has no cross-product cell (TFP0512 case). Currently the fallback strips Total filters even when Total exists in the parquet, returning the buggy unfiltered SUM. Fix: only strip a dim's Total filter if the parquet has no Total value for that dim.
- [ ] Pin `anthropic>=0.40` in `requirements.txt` (SDK 0.89.0 installed in dev venv but not pinned).

### Step 3 — Expand the dev MCP (~3–4h, after Step 2 surfaces real friction)
- [x] Pipeline state introspection: `tempo_pipeline_status`, `tempo_dataset_lineage`, `tempo_outdated`.
- [x] Code introspection: `tempo_routes`, `tempo_call_endpoint` (FastAPI TestClient).
- [x] Eval: `tempo_eval_chart_selector` (diff vs baseline). Shared `app/services/chart_selector_eval.py` + committed baseline `data/eval/chart_selector_baseline.json` (1959 datasets). Rebuild via `python scripts/build_chart_selector_baseline.py`. Fixed a latent non-determinism in `_load_inputs` dim_type majority vote: added `MIN(option_offset)` tie-breaker to match runtime `dataset_meta.py` "first-inserted wins" behavior (ACC102C UNIT_MEASURE was flipping between `unit`/`indicator` on ties).
- [x] Eval: `tempo_eval_agent` (search-quality diff vs baseline). Shared `app/services/agent_eval.py` + committed baseline `data/eval/agent_search_baseline.json` + seed `data/eval/agent_questions.yaml` (15 questions). Rebuild via `python scripts/build_agent_search_baseline.py`. **Uncovered two search bugs in the process:** (1) `_fts_search` used `ORDER BY score` (ASC) with `LIMIT 200`, so the FTS candidate pool contained the 200 *least* relevant datasets — POP107D was invisible to `"populatie pe judete"`. Fixed to `ORDER BY score DESC`. (2) Outer `ORDER BY ultima_actualizare DESC NULLS LAST` had no tie-breaker; fixed with secondary `m.matrix_code ASC`.
- [x] Eval: `tempo_check_view_profiles` — audits `corpus/view-profiles/` against parquet corpus + DB. Surfaced 197 missing VPs, 675 orphans, 49 archetype mismatches (mostly `geo_time`/`geo_only` schema drift on PNS101D splits), and 933 profiles carrying non-empty `warnings[]`.

### Search quality — follow-ups surfaced by `tempo_eval_agent`
- [x] **Preserve FTS relevance ordering through the outer query.** Fixed via `list_position(ARRAY[...], m.matrix_code)` ORDER BY when FTS is active and `sort='updated'`. Major improvements: "populatie pe judete" → POP108D/POP107D #1-2 (was LOC108B); "exporturi pe tari" → INT106B/EXP101I (was TUR105F); "accidente de munca" → ACC102B (was AMG130M). Baseline updated.
- [x] **Agent: restore `search_datasets` default limit to 10** — reverted from 6→10 in schema default and `_handle_search_datasets`. AMG159E (regional unemployment) at position 7 is now visible.
- [ ] **ask.html: Save/bookmark queries** — Allow users to save question+answer pairs from the chat UI.  Options to consider: localStorage-based history list (sidebar or modal), shareable URLs encoding the question. Related: conversation history is already tracked in-memory per session (`history[]` in ask.js) — persisting it to localStorage across sessions would be the simplest first step.


### View profiles — follow-ups surfaced by `tempo_check_view_profiles`
- [ ] **View-profile coverage — FIX-03**: current 596 parquet files lack a profile and 1 profile lacks a file (2026-10-03). The historical 197 locality-split count is not the full current gap. Classify registered/canonical/intentional leftovers and make profile requirements explicit before generation or exclusion.

- [x] 675 orphan VPs — deleted (2026-04-14). Historical cleanup; the current 1 orphan is separately covered by FIX-03.
- [ ] 49 archetype mismatches on `PNS101D_*` splits (VP says `geo_time`, DB says `geo_only`). Investigate whether the VP generator or the classifier is authoritative.
- [ ] Frontend probing (Playwright): `tempo_render_dataset`, `tempo_console_errors`, `tempo_validate_echarts_spec`.
- [ ] Gated mutations (`TEMPO_DEV_MUTATIONS=true`): `tempo_run_pipeline_script`, `tempo_regen_view_profile`, `tempo_clear_search_index`.
- [ ] Eval baselines: `data/eval/chart_selector_baseline.json`, `data/eval/agent_questions.yaml`.

### Step 4 — v2+ user features (varies)
- [ ] Cross-dataset reasoning: `compute_ratio` / `query_two_datasets` tool (joins on shared SDMX dims).
- [ ] Derived metrics tool: expose `dataset_trends` table as `get_trend_summary(matrix_code)`.
- [ ] Multi-turn drill-down with session memory.
- [ ] Hybrid retrieval: lexical FTS + multilingual embeddings (BGE-M3 / multilingual-e5-large).
- [ ] Streaming + chat panel UI.
- [ ] Methodology Q&A (RAG over `matrices.definitie` + `matrices.metodologie`).
- [ ] Statistical narrative generation (auto-explanatory journalism over INS data).
- [ ] LLM-driven chart customisation (override `chart_selector` defaults).
- [ ] Auto-generated periodic reports (Markdown/PDF/HTML).
- [ ] (See plan file Tier 2-4 for ambitious / research-grade ideas.)

## SDMX / Multi-Source

- [ ] **Phase 5: NL2SQL preparation** — Generate per-dataset JSON schema files, create DuckDB views for all parquet-v3 files, build corpus description for LLM context. *(Superseded by the LLM Tooling plan above — tool-calling agent reuses existing services rather than per-dataset views.)*

- [ ] **Phase 6: Multi-source adapter** — Eurostat/OECD data ingestion alongside INS data.
  Design `dataset_registry` table, build Eurostat SDMX-CSV adapter.

- [ ] **English parquet-v3 generation** — Run `12-parquet-to-sdmx.py --lang en` to
  produce English-language SDMX parquets. Requires English `sdmx_codes` entries
  (display_label_en already partially populated). *comment*: English data is the same data, we might only need to use the original Romanian ones and use the English metas.

- [x] **Clean up stale split profile files** — Done.
  Moved 1,150 stale profiles to `_stale/`: 736 parent profiles (parquets replaced by children),
  414 with `_nom_id` column refs. Fixed `dim_column_name` in DuckDB for 414 v2 splits
  (old `_nom_id` → SDMX names like `TIME_PERIOD`, `REF_AREA`). Regenerated 414 view profiles.
  Script: `scripts/cleanup-view-profiles.py`.

## Data Pipeline

- [x] **"Actualizate recent" shows only ~8 of 220 2026-updated datasets** — investigated 2026-04-13,
  not a bug. `2-metas` dates are correct (stored as DD-MM-YYYY, parsed correctly by pipeline).
  DB dates match `2-metas`; original symptom was from a stale pipeline run. Now 201 canonical
  datasets have 2026 `ultima_actualizare`. News vs DB date difference (1–5 days) is expected:
  news = INS press release date, DB = actual data file update date.
- [x] **13 datasets in `insse_news.csv` not in corpus** — ingested 2026-04-14.
  `FOM105I, FOM106G, FOM107G, FOM108C, FOM108D, FOM109C, FOM109D, PMI115C, PMI117B,
  SAR102G, SAR107B, IAPC102, IPPR101`. All have parquet + DB registration + view profiles.
- [x] **Fix `10-import-metadata.py` — schema mismatch on `lang` column** — fixed 2026-04-14.
  Removed `lang` from INSERTs/conflicts, added `matrices-list.csv` as supplementary source
  for new codes not yet in `matrices.csv`, added dimension-skip guard for duplicate IDs,
  enrichment now targets only matrices with missing `context_code` or zero dimensions.
  Also fixed `10-classify-dimensions.py`: `--matrix` mode now preserves existing table data
  (CREATE TABLE IF NOT EXISTS, INSERT OR REPLACE instead of DROP+INSERT).


- [ ] **Replicate geo_hierarchy split for English (`eng`) parquet files**
  Pattern F splits are done on `ro` only. Since `nom_item_id` values are shared across
  languages, the same ID sets detected from `ro` can be reused. Low effort once the ro
  run is stable.

- [ ] **Handle `Municipii si orase` (4 datasets) — Pattern G**
  321 values mixing municipalities and towns in a single dimension. Potential split:
  `_municipii` and `_orase`. Affects: AGR*, TLC* and others.

- [ ] **`Macroregiuni si regiuni de dezvoltare` (60 datasets)**
  2-level variant of geo_hierarchy (no counties). Already handled by Pattern F
  (emits `_regiuni` + `_macroregiuni`), but worth verifying output quality separately.

## Static Site Migration

- [ ] **Phase 2: DuckDB-WASM data client** — Test `duckdb-data-client.js` against real
  parquet files, verify HTTP range requests work with CORS, compare output with
  FastAPI `/data` endpoint. Handle edge cases (missing parquet, WASM not supported).

- [ ] **Phase 3: Port frontend components** — Copy/adapt `explorer/static/js/` chart
  modules and Vue components to `static-site/js/`. Wire up to `api-static.js`.
  Main files: `DatasetPicker.js`, `ChartCanvas.js`, `FilterBar.js`, `LeftSidebar.js`.

- [ ] **Phase 4: Deploy pipeline** — GitHub Actions workflow: run `build-static-site.py`,
  upload JSON to Cloudflare Pages, upload parquet to R2. Service Worker for offline caching.

- [ ] **Phase 5: Retire FastAPI app** — Archive `app/`, `duckdb-browser.py`, update CLAUDE.md.

- [ ] **Aggregation in DuckDB-WASM** — Port the GROUP BY aggregation fix (from backlog
  "Raw LIMIT truncation" issue) into `duckdb-data-client.js`. Easier in WASM since
  the full query builder is in JS.

## UI / App

- [x] **v2 UI build (Lens)** — Two-panel dashboard shipped: Trends (line/area/stacked over time) +
  Snapshot (grouped bar/heatmap/bubble/choropleth/bar for single period) with period navigator
  and play animation. Category browse, search, theme toggle, i18n all working.
  Remaining: data table, export, responsive polish, URL state.

- [x] **Choropleth: support region-level map** (`_regiuni` sub-datasets)
  Done — region + macroregion GeoJSON files generated, multi-level choropleth in chart-geo.js.

- [x] **Dataset page: show split siblings**
  Done — sub-dataset bar with pills in dataset-page-v2.js, variant drawer in datasets-page.js.

### Lens UI Improvements

- [x] **URL state persistence** — `?code=`, `view=`, `chart=`, `period=`, `filters=` all persisted via `replaceState`. Shareable/bookmarkable. Filter defaults restored via `ViewControlsPanel` `initialValues` param. Language not yet included.

- [x] **Data table toggle** — Done. Collapsible data table with dropdown column filters,
  zebra striping, sticky headers, filtered/total row count. Client-side filtering via
  exact match on dimension columns.

- [x] **Monthly/quarterly yearly aggregation toggle** — Done. For monthly (90 datasets) and
  quarterly (27 datasets) data, Trends chart defaults to yearly-aggregated values. "Anual"
  toggle button in chart type pill bar (same pattern as Index/Δ% transforms). Client-side:
  group TIME_PERIOD by year prefix, SUM for counts/currency, AVG for percentage/rate/time_unit.
  Raw monthly view defaults zoom to last ~5 years (60 periods) via ECharts dispatchAction.
  URL state: `?tagg=0` persists when user explicitly turns off yearly mode.

- [ ] **Visual polish pass** — x-axis label truncation on rotated labels, responsive
  breakpoints for mobile (category grid, insight cards, chart panels), smooth transitions
  between chart type switches.

- [x] **Export** — CSV/XLSX download of filtered data with language support.
- [x] **Export** — PNG export of charts — already implemented via `_exportPng()` + `time-png-btn`/`snapshot-png-btn` in index.html.

- [x] **Add `lang` to `get_dataset()` endpoint** — already implemented: router accepts `lang` param, `dataset_meta.py` returns `COALESCE(matrix_name_en, matrix_name)`, frontend passes `lang` in `API.getDataset()`.

- [ ] **Responsive mobile layout** — 3-column category grid and 4-column insight cards don't
  adapt well to phones. Add `@media (max-width: 768px)` breakpoints for stacking.

- [ ] **Monthly → yearly aggregation toggle** — For datasets with monthly data,
  add an option to aggregate values by year (SUM for counts, AVG for rates/indices).
  Useful for long time series (20+ years of monthly data = 240+ points) where
  yearly trends are easier to read.

- [ ] **Keyboard shortcuts legend** — Lens supports `/`, `Cmd+K`, arrow keys but there's no
  discoverable way to learn about them beyond the search footer hints.

- [x] **Loading states for chart switching** — Done. Chart containers show loading state with
  opacity transitions during re-render.

- [x] **Dataset definition/methodology panel** — Done. Collapsible info panel below header
  shows definition, methodology, and notes from metadata.

- [x] **Category breadcrumbs** — Done. Clickable breadcrumb trail with nested subcategory
  drill-down (▸ rows), back button shows parent name. Stack-based navigation.

- [x] **Smarter large dataset handling** — Done. Auto-applies first non-TOTAL filter for
  datasets >50k rows. Shows amber warning banner. Retries on filter-required errors.

- [x] **Trend indicators on category cards** — Done. Green/red bar showing proportion of
  increasing vs decreasing datasets, plus avg YoY% growth. New `/api/categories/trends` endpoint
  aggregates `dataset_trends` via `UNNEST(ancestor_codes)`. Works for all context levels.

## Data Accuracy — Server-Side Aggregation
- [x] ~~**`ORDER BY "TIME_PERIOD" ASC` + `LIMIT` drops the NEWEST periods**~~: Fixed 2026-09-01. `build_data_query` now takes the newest rows in a subquery (`ORDER BY <time> DESC LIMIT n`) and restores ascending order outside it, and `time_column` is a parameter so the 67 legacy parquets get the same treatment via their `*_nom_id` time column. Measured on ART101C grouped by (TIME_PERIOD, REF_AREA) at limit=500: the window moved from 1990–1999 to 2016–2024.
- [x] ~~**`truncated` / `time_windowed` are computed and thrown away**~~: Fixed 2026-09-01. `coverageNote()` renders a `.dbv2-coverage` pill in the tile bar showing the span actually plotted (e.g. `2011–2025`), with a tooltip naming the reason. Note it does not fire on any composition today — the full-corpus sweep found 0 of 4,131 composed tiles truncating — so it is insurance for future composer picks and for direct API use; verified by injecting the flags into a live response.
- [x] ~~**Mixed units in one headline**~~: Added 2026-09-02. `insights._mixes_units()` suppresses the headline when the slice spans more than one unit of measure — AGR202B was adding hectolitres, kilograms, thousand pieces and tonnes live weight. 74 datasets have such a slice; all but 3 were already suppressed for another reason, so the cost is 3 headlines, every one of them previously wrong.
- [ ] **`_parquet_dim_values` keeps its own column resolution**: deliberately not folded into the shared adapter on 2026-09-02 — it probes for column existence rather than translating a query, and its per-column try/except fallback works even where `sdmx_column_map` has no rows. It does spend one failing query per column on every legacy dataset.
- [ ] **Silent truncated exports — FIX-04**: live POP107A CSV is 50,000 of 485,825 observations. Implement complete exports or explicit rejection/sample contracts; chart windows cannot establish export completeness.
- [x] ~~**`group_by` bypasses the 50k gate**~~: Fixed 2026-09-01. Auto-windowing now runs for grouped queries too, sizing the window from Π(cardinality of the grouped dims) via `_rows_per_period()` — `dimensions.option_count` rather than `dimension_structure.n_effective`, since the former covers the whole corpus and over-estimating is the safe direction. POP107D by locality went from 50,000 truncated rows spanning 1992–2008 to 47,685 complete rows spanning 2011–2025; SOM101E from 2010–Feb 2011 to Jun 2024–Aug 2025.
- [x] ~~**No point-level cost control**~~: Closed 2026-09-01 as mostly not a problem. Measured first: the corpus tops out at 463 periods (PPA101A) against a 12-series cap, so the worst case is ~5.5k points — well inside ECharts' comfort zone, and no per-tile point budget is warranted. Added `sampling: 'lttb'` to line series as insurance (ECharts only downsamples once points outnumber pixels, so it costs nothing until something does). Deliberately did *not* set `large: true` on the scatter/bubble charts: large mode ignores per-point `symbolSize`, which is the encoding those charts depend on.
- [x] ~~**`insights.py` does not remap legacy parquet columns**~~: Fixed 2026-09-02. The translation now lives once in `query_builder.resolve_parquet_schema()` / `adapt_to_parquet()`; `dataset_data.py`, `agent.py` and `insights.py` all use it, replacing three divergent copies and one omission. Corpus-wide: headlines 633 → 713, sentences 1,229 → 1,366, and **zero datasets had an existing headline value change**. `agent.py` also silently queried a legacy parquet's `value` column as `OBS_VALUE` and now reports SDMX column names back to the model.
- [ ] **107 datasets sum an un-totalled multi-option `indicator` dim into the headline** (measured 2026-09-02): 100 already-canonical parquets plus the 7 legacy ones the fix above unmasked. `_build_slice` pins a dim to one option only when the unit type is non-additive, so an additive dataset whose indicator dim has no Total gets every option summed. A narrow guard now covers the unambiguous sub-case (see below); the general case is open, and is the same family as the 22 label-hierarchies.
- [ ] **Dims typed `unit` that are really categorical breakdowns**: ASS101A's `UNIT_MEASURE` holds `Total / Centre de recuperare / …` — facility types, not units — while its actual unit dim is `UNIT_MEASURE_2` (`Numar persoane`). The composer skips `unit`-typed dims when pinning, so such a dim is summed whole, Total included. Suppressed for now by the mixed-unit guard; the classification itself is wrong and belongs in `10-classify-dimensions.py`.
- [ ] **High-cardinality filters render as a bare input**: POP201D's 3,182-option `Localitati` filter is an `<input>` + `<datalist>` typeahead with no placeholder, so it reads as an empty broken box. Add placeholder text naming the dimension.
- [ ] **TUR106D cannot be time-ordered**: the one legacy large dataset whose period labels are month names (`luni_nom_id`), which sort alphabetically rather than chronologically. `_resolve_time_column()` deliberately returns None for it, so it keeps the old unordered behaviour and still refuses an unfiltered table view. Fixed for free by the legacy-parquet pipeline migration already filed above.
- [ ] **Every interaction rebuilds all four charts**: `renderGrid()` disposes and re-creates every ECharts instance on each refresh, so one chip click costs 4 requests + 4 scans + 4 `echarts.init()`. The 2026-08-23 multi-select added a 250ms debounce (`refreshSoon`); incremental `setOption` is still the real fix.

- [x] **Server-side GROUP BY for chart queries** — Done.
  Frontend sends `group_by` param with chart-relevant dimension columns. Backend
  `query_builder.py` generates `SELECT dims, SUM(OBS_VALUE) ... GROUP BY dims`.
  Table view sends raw queries (no GROUP BY). Typical reduction: 99%+ for large datasets
  (e.g., EXP102J: 18,225 → 168 rows). Files: `query_builder.py`, `dataset_data.py`,
  `api.js`, `dataset-page-v2.js`.

- [x] **Non-summable values** — Done.
  `query_builder.py` accepts `agg_func` param (SUM or AVG). `dataset_data.py` looks up
  `matrix_profiles.primary_unit_type` — uses AVG for `percentage` (694 datasets) and
  `time_unit` (12 datasets), SUM for everything else.

## Chart Selection — Future Improvements
- [ ] **22 additive label-hierarchies still get an arbitrary pin** (2026-08-23): `verify_partition` catches the ART101C shape (leftovers tile exactly one member of the shallow level) but misses cases like TAV0212 `GRADE_DE_SEVERITATE_ALE_MALNUTRITIEI` and POP206L `CLASIFICAREA_INTERNATIONALA_A_MALADIILOR`. Each one costs that dataset its headline KPI, since the pin now suppresses `latest`/`yoy`/`overall`.
- [ ] **Locality drill-down**: `dimension_structure.nests_in` records `REF_AREA_2 -> REF_AREA` for 43 datasets, and the child is now simply dropped from the global filter row (it used to collapse a 41-county ranking to one bar). The real answer is a drill-down: clicking a county re-groups the ranking by that county's localities. No GeoJSON below county, so the map stays at county level.
- [ ] **Richer informativeness signals** (deferred 2026-08-23): `dimension_structure` now carries `discrimination` (CV across a level's options) and `dominance` (top option's share), because both fall out of the additivity probe for free, and `_best_temporal_series` uses `discrimination` to reject splits that do not separate. Not yet computed: *temporal divergence* (do the series actually diverge over time, or move in lockstep?) and *joint slice coverage* (CDP104H pins CATEGORY + latest year onto a combination that has no rows — per-dim distincts cannot see joint holes). Both are cheap on the same probe pass.
- [ ] **Heatmap is the structural default too often**: it appeared in 135 of 247 sampled dashboards (2026-08-23) — it wins the structural slot whenever two categorical dims exist. Worth deciding whether a dense cross-tab is the right filler for a lay visitor before adding new chart types.
- [ ] **Extend levels to the remaining proposers**: the corpus run verifies 41 multi-level dims (34 geo, 5 indentation, 2 age). `parent_id` and CAEN-depth proposers are implemented but currently never survive verification — worth checking whether that is correct (the levels genuinely do not tile) or whether the 2% tolerance / 3-period sample is too strict for sparse CAEN data.

See also: `docs/chart-taxonomy.md` for full gap analysis per cluster (33 exemplar screenshots).

- [x] **Fix 50k limit for choropleth / large datasets** (HIGH, 452 datasets / 23%) — Done (partial).
  Two fixes applied: (1) GROUP BY bypass: large-dataset rejection skipped when `group_by` param present,
  allowing aggregated views of datasets >50k rows. (2) Server-side time windowing: datasets >500k rows
  auto-filter `TIME_PERIOD` to the latest N periods that fit within 50k budget (min 2 for >5M row datasets).
  Response includes `time_windowed: true` flag; frontend shows bilingual notice.
  Remaining gap: datasets with legacy `_nom_id` columns (e.g. LOC103B_judet) still have column-resolution issues.
- [x] **Boost area_stacked for percentage data** (HIGH, 295 datasets / 15%) — Done.
  Frontend now uses chart_selector's recommendation for default chart type.
  Selector already scored area_stacked correctly; frontend was ignoring it.
- [x] **High-cardinality time presentation** (2026-10-15): the v2 UI opens dense
  time×category tiles as bars of an explicitly selected series; small sets offer
  grouped bars, and only existing verified partitions offer stacking. Heatmap
  remains an explicit alternative. This supersedes the earlier heatmap default;
  the metadata scorer is unchanged.
- [x] **Fix population_pyramid selection** (MED, 69 datasets / 4%) — Done.
  Relaxed gender_count threshold from ≤3 to ≤6 (INS mixes gender+residence in one dim).
  Added population_pyramid to frontend snapshot chart types when age+gender dims present.
- [x] **Fix snapshot chart type for non-time datasets** (MED, 49 datasets / 2.5%) — Done.
  Frontend now uses selector's ranked_charts to pick default time/snapshot chart type.
  Fixed geo_count for region/macroregion datasets (was 0, now uses actual count).

- [ ] **Treemap chart type** — For hierarchical categorical data (CAEN economic sectors),
  treemap would show proportions better than horizontal bar. Requires frontend implementation.

- [ ] **Sparkline/KPI view** — Datasets with 1 dimension (pure time series, no categories)
  are perfect for a large KPI number + sparkline, not a full chart.

- [x] **Ratio/change chart mode** — Year-over-year change, growth rates, indexed values.
  Done: Index/Rebase, YoY Δ%, Ranking/Bump, Distribution strip — all as frontend transforms.

- [ ] **Radar chart** — For comparing a small number of categories across multiple
  metrics (e.g., county profiles across health/education/economy indicators).

- [ ] **Unify `generate_view_profiles.py` with `chart_selector.py`** — Both contain
  independent chart selection logic. The view profile generator has its own snapshot chart
  rules that partially overlap. Long-term, view profiles should call `select_charts()`.

- [ ] **Delete `app/services/chart_config.py`** — Dead code, no imports found. Kept for
  reference during the transition period but should be removed.

## Data Quality

- [x] **Historical Phase 8: aggregate/total stripping** — performed on an earlier generation; not the current semantic contract. Stage 9 preserves source rows. Never rerun blanket stripping as a fix for overlaps; use FIX-02 verified partitions and FIX-03 source-reconciled repair.
  49 parquet files stripped of 28,280 aggregate rows (Total in SEX, AGE, RESIDENCE, REF_AREA).
  Scripts: `scripts/detect-totals.py` (detection + decisions), `scripts/strip-totals-from-parquet.py`
  (historical repair), `12-parquet-to-sdmx.py --strip-totals` (now deprecated; do not run).
  Handles mutually exclusive breakdowns via intersection mode (only strips grand-total row).
  Decisions stored in `data/logs/total-decisions.json`.

- [ ] Review `docs/TODO_COMPACTION.md` — label normalisation issues in 7-data-compactor.py


## Bugs
- [ ] large datasets: `LOC108B`
  - [ ] SOM101E map not showing: 'Se afișează doar o selecție — setul de date are prea multe rânduri pentru afișare completă'
- [ ] `POP108D` not loading? just `1992` - data is allright. For these large datasets, let's maybe load just the last few years? There are just 2 huge ones, larger than 1gb `POP108D` and `POP107D` – the next one is `INT109C` - 167Mb, the others being less than 100Mb – as csv. Should we use xlsx instead, generally, when fetching data?

## Dashboard v2
- [ ] **Time range control**: there is still no time control at all — time is either the whole x-axis or pinned to a single period. ECharts `dataZoom` is view-only and never narrows the query.
- [ ] **"Compare by ▾" pivot**: the `⇄` chip only swaps two already-assigned roles on four chart types. Generalise it to a picker over the ranked series candidates (audit item F6; BACKLOG "if just 2 dimensions, don't give options to choose (axis, group), just to swap, transpose").
- [ ] **Nested geo as drill-down**: `dimension_structure.nests_in` now records `REF_AREA_2 → REF_AREA` for 43 datasets, but the UI still renders `REF_AREA_2` as a 3,179-entry `single_select` in the filter row (SOM101E, POP107D, LOC104B). Use the nesting to offer a drill-down from the selected county instead.
- [ ] **Delete the obsolete widget files**: `filter-panel.js`, `view-controls.js`, `period-browser.js`, `data-table.js` (1,142 lines) are referenced only from `app/static/_obsolete/`. The multi-select implemented on 2026-08-23 was the last thing worth salvaging from them (audit item F2).
- [ ] Split-parent datasets (e.g. AMG101A, AGR209A) have no parquet — v2 dashboard tiles show 500s/empty. Port the sub-dataset bar from `dataset-page-v2.js` (plan Phase 5) or redirect to the first sub-dataset.
- [ ] Delete dormant `app/static/js/dataset-page-v2.js` (tabbed controller, never wired) once dashboard-v2 covers its useful bits (header, sub-dataset bar).
- [ ] `small_multiples` hero with no facet dim (AMG101E) degrades to a single line — composer could swap chart_type to plain `line` when roles.facet is null.
- [x] ~~`chart_selector.build_signature` time_points fallback bug~~ — fixed 2026-07-19 (Phase 0 of the perspectives roadmap, see `docs/dashboard-audit-2026-07.md`). Fallback is now `time_year_max - time_year_min + 1`; eval re-baselined (64 intentional primary changes).
- [ ] **NULL dim values in SDMX parquets** (mapping gap): e.g. FOM106F has 18 rows with `ECON_ACTIVITY = NULL` (the "–" rows in the data table) — options that never got an `sdmx_codes` mapping. `query_builder` now excludes NULL group columns from aggregations (they produced a bogus 100k "null" bar), but the pipeline should backfill the missing mappings in `11-build-sdmx-codes.py` and current stage 9 under FIX-03; do not run deprecated stage 12.
- [ ] **Overlapping age/geographic options — FIX-02/FIX-03**: POP107D has verified structure support, but POP107A remains unprofiled and sums both age grains and all geographic levels to 129M. Require one verified partition or suppress the total; extend profile coverage without treating missing structure as additive.
- [ ] **Cross-dim coverage holes can still empty a slice** (rare, 1/121 in sampling): CDP104H pins CATEGORY="Cheltuieli de personal" + latest year, but that combo has no rows. Per-dim distincts can't see joint coverage; frontend drops the tile gracefully. If it shows up more, validate slices with one COUNT(*) probe at compose time.
- [ ] **v2 parity follow-up, reconciled**: multi-select series comparison and per-tile chart-style toggles remain candidates. Chart-click cross-filtering and tile-transform URL state were implemented July 20 (Perspectives Phase 2); any further bug needs a current reproduction. General role selection beyond the transpose chip remains under Dashboard v2.
- [x] ~~**LOC103B_judet Map tab renders a line chart, not a choropleth**~~ — fixed 2026-07-19 (Perspectives Phase 1). Three stacked causes: (1) v1 snapshot gate was archetype-driven (null for split children) — now ranked_charts-driven; (2) legacy parquets ignored `group_by`/filters sent with SDMX names — `/data` now remaps both directions and answers with canonical column names; (3) `chart-geo.js` couldn't match legacy label geo values (leading spaces/diacritics) — now normalizes every known spelling to `geo_name_clean`. v2 renders county choropleth + time slider; v1 Map tab works.
- [ ] **AMG158G choropleth may have a color-scale binding bug**: `data/eval/smoke-screenshots/08_AMG158G_geo_demographic.png` shows a legend spanning 28 (Low) to 91 (High) but every region renders the same color for 2024 — either a genuinely uniform distribution that year or the map's color scale isn't binding per-county values correctly. Worth a quick manual check in the v2 dashboard.

## Perspectives roadmap (2026-07 audit — `docs/dashboard-audit-2026-07.md`)
- [x] **Phase 0 — truthful signals** (2026-07-19): B1 time_points fallback, B2 index/rate AVG + no index stacking (`query_builder.AVG_UNIT_TYPES` shared by dataset_data/insights/agent), B3 data-grounded exclude_total, B4 choropleth geo≥8, B5 pyramid gender_mf guard, B6 per-chart confidence, B7 seasonal YoY in insights, B8 ranked/composer series alignment (`retune_ranked_series`), B9 widest-coverage forced pins, parts-of-whole `is_composition` probe. Baseline rebuilt.
- [x] **Phase 1 — guaranteed dispatch + v2 parity** (2026-07-19): ranked_charts-driven v1 gates (choropleth for null-archetype splits, heatmap time-panel pill, selector-validated pyramid), choropleth time slider + play, composer degradations (small_multiples→line without facet, heatmap gains a time axis when series-less, no-parquet parents → split pills incl. corpus-derived children), v2 parity (sortable table, CSV/XLSX/INS, RO/EN, theme toggle, shared `echarts-theme.js`, Index/Δ% tile chips), unified empty states + insights-error notice, "top N / M" series-truncation disclosure, legacy-parquet group_by/filter remap with SDMX-canonical responses (fixes the silent unaggregated fallback), `_effective` whitespace-tolerant grounding (collision-guarded), hierarchical-dim root pinning (AGR201E KPI 10.3M→1.85M honest), `dataset-page.js`/`dataset-page-v2.js` → `_obsolete/js/`. Remaining for Phase 2: typeahead series multi-select, widget salvage from `view-controls.js`/`filter-panel.js`, ranking-tile total/part dedup (age-band canonicalization).
- [x] **Phase 2 — slices & controls** (2026-07-20): structured `notables` from insights (top/bottom slice chips in the sentence strip, click → cross-filter), chart-click cross-filtering (map county / ranking bar / series point → sets that value on tiles not charting the column, highlight chip on tiles that do; toggle to clear), transpose ⇄ chip (grouped/stacked/heatmap/bubble with x+series), per-capita ‰ toggle (count×geo via new `/api/reference/population?level=county|region|macroregion` from POP105A parquets, nearest-year fallback), log-scale chip when `right_skewed`, seasonal overlay chip (monthly/quarterly → one line per year via `seasonalOverlay()` in utils.js), upgraded global filter widgets (pill_group ≤6 / select / typeahead >25), tile-transform state in `?t=` URL param (restored on load), B7 seasonal YoY as its own KPI. Fill-rate KPI hidden when >100% (split datasets inherit parent coverage).
- [ ] **Seasonal overlay year pick** — series truncation is top-12-by-sum; for the seasonal view it should prefer the *most recent* 12 years instead (COM109B shows 12/16 with an arbitrary-looking mix).
- [ ] **Line-chart y-axis label clipping** — 8-digit values (LOC101B_judet evolution tile, ~8.000.000) get clipped at the left grid edge; chart-factory grid needs `containLabel` or wider left margin for large magnitudes.
- [x] **Phase 3 — correspondences** (2026-07-20): related-datasets rail on dashboard-v2 (new `/api/datasets/{code}/related` + `get_related()` in dataset_search.py — union of both `dataset_relationships` directions, split children fall back to parent rows with sibling splits prepended, similarity/shared-dim/time-range badges), topic tag chips in the header (from `dataset_tags` context+matrix_name sources, stoplist + subsumed-token dedup) → `/?q=tag` opens explore search prefilled, `compare.html` view (temporal overlay of each dataset's composer slice — Total series or widest disclosed slice, dual y-axis on differing unit types — plus county scatter with Pearson r at latest period when both are county-level), geo-click → "↗ profil" chip on spatial tiles linking `/place/{level}/{slug}` (client-side slugify mirroring place_service).
- [ ] **Compare view polish** — mixed time granularities interleave on the category axis (annual '2010' vs monthly '2010-01'); scatter could color counties by region (needs a county→region lookup exposed to the client); no URL state for slice choice.
- [ ] **Recompute dataset_relationships post-split** — the table predates 12-split-datasets, so split children borrow parent rows and non-canonical parents appear as related; a canonical-only rebuild would sharpen the rail.
- [ ] **Extract explore-app chrome into site-chrome.js** — `js/site-chrome.js` (used by dataset-v2/compare since the 2026-07-20 switchover) duplicates ~250 lines of topbar/search/sidebar behavior from the explore-app monolith; explore-app should delegate to the shared module so the two can't drift.
- [ ] **v1 retirement checklist** — v1 dataset view is now reachable only via `/?code=` (the v2 toolbar's "← v1"); once v2 has proven parity in real use, strip the v1 dashboard-view code from explore-app (~1,500 lines) and turn `/?code=` into a redirect.
- [ ] **query_builder follow-ups** (audit B10, unscheduled): ORDER BY only fires when TIME_PERIOD is an output column (legacy parquets return unordered); `group_by` fallback silently switches to all-dims unaggregated when no requested column exists — should error instead; currency treated globally non-additive (wrong for total-lei datasets like wage bill/exports — needs a per-dataset additive flag).
- [ ] **Precompute `is_composition` corpus-wide** in the pipeline (e.g. coverage profiler) so the eval harness regains full runtime parity and the probe cost leaves the request path.
- [x] ~~**Backfill `sdmx_column_map` for the ~26 matrices with zero coverage**~~ — fixed 2026-09-08, see activity-history. All 26 now canonical SDMX parquets. **Do not re-run `11-build-sdmx-codes.py`'s full rebuild** to do work like this in the future — `dimensions.dim_column_name` is already SDMX-style for ~2058 of ~2219 matrices (some untracked historical process converted it once), so `build_sdmx_column_map()` treating current `dim_column_name` as "old_column_name" produces garbage self-mappings (`REF_AREA -> REF_AREA`) for the majority of the corpus and silently destroys their real mappings — verified 8,396 of a fresh table's keys would vanish, 1,888 for canonical matrices. Compute fresh records and `INSERT` only the specific rows you need instead.
- [ ] **`dimensions.dim_column_name` can't be UPDATEd in place** — DuckDB blocks it with "Constraint Error: ... still referenced by a foreign key in a different table" for any `dimensions` row that has `dimension_options` children (i.e. every one). This is why the 26-matrix `sdmx_column_map` backfill couldn't also sync `dimensions.dim_column_name` to match the newly-canonical parquet — worked around it in `12-split-datasets.py` via `_resolve_v3_column()` (look a stale name up in `sdmx_column_map` before trusting it), but `dataset_meta.py`/`dashboard_composer.py` apparently already have their own reconciliation (confirmed working via the app without any fix) while `split_rules.py`'s detectors didn't. If another consumer reads `dimensions.dim_column_name` directly without going through `resolve_parquet_schema`/`adapt_to_parquet`-style translation, it'll hit the same staleness for these 26 (or any future matrix in the same situation) — worth grepping for direct `dim_column_name` reads if something else breaks for them.
- [ ] **`ART124A` still has 2 non-canonical dimension names** (`FILME`, `TIPURI_DE_FILME` — clean synthesized names, not `*_nom_id`, but not real SDMX concepts either) — its "Filme" and "Tipuri de filme" dimensions have zero rows in `dimension_options_parsed`, so `10-classify-dimensions.py` never assigned them a `dim_type` and `11-build-sdmx-codes.py`'s `build_sdmx_column_map()` (inner-joins through `dimension_options_parsed`) skips them entirely — a classification gap, not a column-mapping one. Separate, smaller fix if it matters (ART124A is a tiny 84-row dataset).
- [ ] **Composer drops the "latest value" headline for 3 datasets after the stage-9 SDMX migration** (`RSI101E`, `RSI101F`, `TMF1152` — see `docs/reports/stage9-sdmx-migration.md` §6). Comma-recovery revealed real sub-categories/hierarchy markers (`SECTOARE_ACTIVITATE_NOU` 50→58 values; a "...Total, din care:" row in `TMF1152`) that were previously hidden by comma-mangling. `dashboard_composer`'s existing anti-double-counting pin logic now correctly treats these as needing a pin instead of a blind sum — which is the right call, but it silently removes a KPI card that used to render. Worth a manual look at whether the composer should fall back to *some* headline (e.g. sum restricted to the widest verified level) instead of none when this triggers.
- [ ] **`9-csv-to-parquet.py` uses `read_csv(..., auto_detect=true)` per matrix** — fine for correctness (verified against 200-random-sample + full-corpus runs), but during Phase C verification a *separate* ad-hoc gate-checking script issued thousands of sequential `auto_detect` CSV reads on one process and got a handful of demonstrably wrong `COUNT(DISTINCT ...)` results that vanished when checked in isolation or with fresh connections per file — never reproduced with `auto_detect=false` + explicit VARCHAR typing, though that didn't fix it either; only closing everything to a fresh process per check made it disappear reliably. Not chased further since it never affected the actual pipeline's written output (independently re-verified correct every time) — but if a future verification/eval script does thousands of sequential DuckDB `read_csv`/`read_parquet` calls on one connection and gets a number that looks wrong, re-check with a fresh connection before trusting it.
- [x] ~~**`split_parquet_cross_product` has no row-level branch for the "hierarchy" pattern**~~ — fixed 2026-09-06, see activity-history. All 7 matrices (`AGR202B`, `PPA101A`, `POP107D`, `POP108D`, `SOM101E`, `SOM101F`, `LOC108B`) now split cleanly. Checked the 4 `BUF*J` "only 1 combo" cases too: confirmed genuinely sparse data (3 of 4 geo×time combos truly have zero rows), not a bug.
- [ ] **County hierarchy grain repair — FIX-03/FIX-02** — `_split_hierarchy()` drops the locality column and does `SELECT DISTINCT`, but the parent data has a *different* OBS_VALUE per locality for the same (product, county, time) combination, so DISTINCT rarely collapses anything — the "judet" file ends up as locality-grain rows with the locality label just stripped, not real county sums. Confirmed on `AGR101B_judet` (single-rule, untouched by any of tonight's fixes): 2,416 of 2,431 dimension-combos have more than one distinct value. Pre-existing, not something the 2026-09-06 fixes touched — needs a product decision on whether "judet" should actually `SUM(OBS_VALUE)` grouped by the remaining dims instead, and whether any current consumer relies on today's un-aggregated behavior.
- [x] ~~**`split_parquet_by_filter` leaves 0-row parquet files on disk, unlike `split_parquet_cross_product`**~~ — fixed 2026-09-08. Added the same "delete 0-row combo files" step the cross-product path already had. Verified on `FOM107A` (previously left `FOM107A_macroregiuni.parquet` behind).
- [x] ~~**`split_parquet_cross_product` reads a dead `parquet-v2` snapshot**~~ — fixed 2026-09-06, see activity-history. Was hardcoded to `PARQUET_V2_DIR`, unlike the single-rule `split_parquet_by_filter` which already preferred canonical parquet; broke every multi-dimension split after the stage-9 migration (running `12-split-datasets.py` globally deleted all 300 existing split children and regenerated almost none). Now mirrors the single-rule v3 branch. 2,141 split children across 733 parents restored (up from 300 before, 209 immediately after the incident).
- [x] ~~**`detect_all()` in `split_rules.py` produced a different rule set across back-to-back global runs**~~ — root-caused and fixed 2026-09-06, see activity-history. Not non-determinism: `detect_multi_um()`, `detect_mixed_metrics()`, `detect_slash_dims()`, and `detect_hierarchy()` had no `is_split` guard (unlike `detect_geo_hierarchy()`/`detect_mixed_time_granularity()`, which already had one), so a split child — which inherits its parent's dimension metadata — could get re-matched as a fresh parent by those four detectors. `detect_all()` now excludes any `is_split=TRUE` matrix_code centrally, once, rather than requiring every detector to guard itself. A full run's own "created" vs "dataset_splits rows" counters, previously off by 100+ every time, now agree exactly (2183 = 2183).


## 261016 notes
- [ ] we have 2 types of searches, we should maybe only have one?
- [ ] include some pre-packed query results there too, most popular 'asks' 
- [ ] ask results, have tehcnical id table header names, as `REF_AREA_2` and `OBS_VALUE`
- [ ] in search box, add option to comment on results.
- [ ] log & cache queries.

## 261027 notes
- [ ] split data fetcher from UI, different repos
- [ ] make queries public, at the beginning?
- [ ] what other data might we want to add? See all public apis? - that should be an external tool
