# Releases of ins.gov2.ro

This file has one entry for each promotion to the live site, newest first.
The title of an entry is the release id (the VPS run id) and the date of the promotion.

When a release changes something that a visitor sees or can use, add one sub-line under the entry:
`  - Vizitatori: <one sentence in Romanian>`.
The sentence has at most 25 words, in the active voice and in plain words.
It says what the visitor can now see or do.
It has no internal names: no brief, ADR, session, file, function, commit, test or version alias.
When a release changes nothing for a visitor, write no sub-line.
gov2.ro collects these lines for its common changelog (brief `docs/briefs/2026-12-09-zeus-release-lines.md`).

- **20261209-1651** (2026-12-09): code-only run on b71d6f0, generation da2492bc. The static site passes `--api-origin https://api-ins.gov2.ro`, so static Ask reaches its API.
  - Vizitatori: Pagina Întreabă funcționează din nou pe site și îți permite să îți introduci propria cheie.
- **20261209-1136** (2026-12-09): code-only run on ce3a44d, generation daa25c5f. Notes and highlights widget (Pinz, jsDelivr `@1`) on every page, with a privacy text on About in ro, en and hu. Per-language share previews for the standalone pages. Hungarian starter questions that run the Romanian query. The "recently updated" window ends at the corpus's newest update. Sitemap en/hu URLs with hreflang. No sideways scroll at 360 px. Hungarian home notice, compare recipe panel and relation names.
  - Vizitatori: Poți face notițe și evidențieri pe orice pagină; versiunea maghiară are acum exemple de întrebări și mai mult text tradus.
- **20261208-0300** (2026-12-09): weekly data run on bc53fae, generation 899b8b70. New INS data. Pre-rendered Hungarian dataset pages. Per-language share previews and self canonicals; the language stays in the URL.
  - Vizitatori: Site-ul are datele noi de la INS; paginile seturilor de date au versiune maghiară, iar linkurile distribuite păstrează limba.
- **20261205-1112** (2026-12-05): code-only run on 1c89ed1, generation c531a2c5. Top bar: flag language choices, content width, narrow-screen menu.
  - Vizitatori: Bara de sus arată limbile cu steaguri, iar pe ecranele mici meniul se deschide dintr-un singur buton.
- **20261204-2321** (2026-12-05): code-only run on a87bb6f, generation fa879c38. Hungarian as a third language (machine-translated labels). A sum over a dimension with no INS total is withheld (KS-1).
  - Vizitatori: Site-ul are acum și limba maghiară, iar unde INS nu publică un total, nu mai afișăm o sumă neverificată.
- **static patch 34e21403b0b1-2006fcd2690b** (2026-12-01): `.htaccess` serves the pre-rendered page for `dataset-v2.html?code=X`. No rebuild.
  - Vizitatori: Pagina unui set de date arată din nou definiția, notele și sursa, și când o deschizi din linkurile site-ului.
