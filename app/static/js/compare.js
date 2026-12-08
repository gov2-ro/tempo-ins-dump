/**
 * Compare view — two datasets side by side (/compare.html?a=X&b=Y).
 *
 * Overlays each dataset's default temporal slice on a shared time axis
 * (dual y-axis when unit types differ) and, when both are county-level,
 * scatters county values of the latest period both datasets share.
 * Entry point: the "Compară" link on dashboard-v2 related-dataset cards.
 */

const CMP_UI = {
    ro: {
        loading: 'Se încarcă…',
        missing: 'Lipsesc parametrii ?a= și ?b=',
        notFound: c => `Setul de date „${c}" nu a fost găsit.`,
        title: 'Comparație',
        evolution: 'Evoluție în timp',
        noTemporal: 'Cel puțin unul dintre seturi nu are serie temporală — suprapunerea în timp nu este posibilă.',
        counties: 'Corespondență pe județe',
        scatterSub: (n, r, p) => `${n} județe · ${r == null ? 'corelație nedefinită' : `corelație r = ${r}`}${p ? ` · ${p}` : ''}`,
        excluded: (a, b) => `Excluse: ${[a, b].filter(Boolean).join(' · ')}`,
        onlyIn: (code, names) => `doar în ${code}: ${names.join(', ')}`,
        noCommon: (pa, pb) => `Nicio perioadă comună pe județe (${pa} / ${pb}); corelația nu se calculează între ani diferiți.`,
        duplicateArea: name => `Județul ${name} apare de mai multe ori în aceeași perioadă; corelația nu se calculează.`,
        assoc: 'asociere, nu relație cauzală',
        slice: 'felie',
        openTitle: 'Deschide dashboardul setului de date',
    },
    en: {
        loading: 'Loading…',
        missing: 'Missing ?a= and ?b= parameters',
        notFound: c => `Dataset "${c}" was not found.`,
        title: 'Comparison',
        evolution: 'Evolution over time',
        noTemporal: 'At least one dataset has no time series — the overlay is not possible.',
        counties: 'County correspondence',
        scatterSub: (n, r, p) => `${n} counties · ${r == null ? 'correlation undefined' : `correlation r = ${r}`}${p ? ` · ${p}` : ''}`,
        excluded: (a, b) => `Excluded: ${[a, b].filter(Boolean).join(' · ')}`,
        onlyIn: (code, names) => `only in ${code}: ${names.join(', ')}`,
        noCommon: (pa, pb) => `No common county period (${pa} / ${pb}); correlation is not computed across different years.`,
        duplicateArea: name => `County ${name} appears more than once in the same period; correlation is not computed.`,
        assoc: 'association, not causation',
        slice: 'slice',
        openTitle: 'Open the dataset dashboard',
    },
};
typeof INSLangs !== 'undefined' && INSLangs.withFallback(CMP_UI, window.INSHu?.compare);   // hu: Romanian wherever not translated

function normPeriod(p) {
    return String(p).replace(/anul\s*/i, '').trim();
}

/** Pearson r, or null when undefined: fewer than two pairs, a non-finite
 *  value or a constant axis (PA-01c, audit A06 — never a misleading 0). */
function pearson(pts) {
    const n = pts.length;
    if (n < 2 || pts.some(p => !Number.isFinite(p[0]) || !Number.isFinite(p[1]))) return null;
    const mx = pts.reduce((s, p) => s + p[0], 0) / n;
    const my = pts.reduce((s, p) => s + p[1], 0) / n;
    let num = 0, dx = 0, dy = 0;
    for (const [x, y] of pts) {
        num += (x - mx) * (y - my);
        dx += (x - mx) ** 2;
        dy += (y - my) ** 2;
    }
    return dx && dy ? num / Math.sqrt(dx * dy) : null;
}

class ComparePage {
    constructor() {
        const params = new URLSearchParams(window.location.search);
        this.a = params.get('a');
        this.b = params.get('b');
        this.lang = INSLangs.current();
        this.ui = CMP_UI[this.lang];
        this.charts = [];
        this.recipe = params.get('recipe');
        this.recipeYear = params.get('year');           // absent = latest common year
        try { this.recipeAreas = JSON.parse(params.get('areas') || 'null'); } catch { this.recipeAreas = null; }
    }

    showError(msg) {
        document.getElementById('cmp-loader').classList.add('hidden');
        const el = document.getElementById('cmp-error');
        el.textContent = msg;
        el.classList.remove('hidden');
    }

    async init() {
        document.getElementById('cmp-loader').textContent = this.ui.loading;
        if (this.recipe) {
            await this.renderRecipe();
            return;
        }
        if (!this.a || !this.b) {
            this.showError(this.ui.missing);
            return;
        }
        try {
            [this.metaA, this.metaB] = await Promise.all([
                API.getDataset(this.a, { lang: this.lang }),
                API.getDataset(this.b, { lang: this.lang }),
            ]);
        } catch (e) {
            this.showError(`${this.ui.notFound(`${this.a} / ${this.b}`)} (${e.message})`);
            return;
        }
        this.renderHeader();
        const [sa, sb] = await Promise.all([
            this.temporalSeries(this.metaA),
            this.temporalSeries(this.metaB),
        ]);
        document.getElementById('cmp-loader').classList.add('hidden');
        if (sa && sb) {
            this.renderLines(sa, sb);
        } else {
            const el = document.getElementById('cmp-notice');
            el.textContent = this.ui.noTemporal;
            el.classList.remove('hidden');
        }
        await this.renderScatter();
        window.addEventListener('resize', () => {
            this.charts.forEach(c => c && c.resize && c.resize());
        });
    }

    // ------------------------------------------------------------ recipe (PA-03b)

    /** A reviewed cross-dataset recipe (tourism intensity, Q2 earnings, Q3
     *  unemployment): computed by the server from two validated sources, shown
     *  as chart + table (columns from the recipe) with the definition, sources,
     *  exclusions, a live link and an evidence bundle. */
    async renderRecipe() {
        const ro = this.lang !== 'en';
        const T_RO = {
            year: 'An', latest: 'ultimul an comun', all: 'toate județele', areas: 'Județe',
            rank: '#', area: 'Județ', between: 'între',
            evidence: 'Descarcă dovezile (ZIP)', copy: 'Copiază linkul', copied: 'Link copiat',
            sources: 'Surse', excluded: 'Excluse', reasons: { numerator_missing: 'fără înnoptări', denominator_missing: 'fără populație',
                denominator_not_positive: 'populație ≤ 0', nonfinite: 'valoare invalidă', not_in_denominator: 'nu are populație rezidentă pe județ',
                not_in_data: 'nu există în date', value_missing: 'lipsește o valoare ponderată', no_weights: 'fără ponderi',
                group_missing: 'lipsesc date pentru un sex', rate_zero: 'rată zero cu șomeri', no_base: 'fără bază', not_published: 'INS nu publică valoarea' },
            check: (k, n, d) => `Verificare: reconstituirea din date pe categorii dă aceeași valoare, după rotunjire, în ${k} din ${n} județe (diferență maximă ${d}); diferențele vin din rotunjirea valorilor publicate.`,
            linkNote: 'Linkul recalculează pe datele curente; fișierul ZIP păstrează rezultatul de acum.',
            unavailable: 'Rezultat indisponibil', generation: 'Generația datelor', updated: 'actualizat',
        };
        const T_EN = {
            year: 'Year', latest: 'latest common year', all: 'all counties', areas: 'Counties',
            rank: '#', area: 'County', between: 'between',
            evidence: 'Download evidence (ZIP)', copy: 'Copy link', copied: 'Link copied',
            sources: 'Sources', excluded: 'Excluded', reasons: { numerator_missing: 'no stays', denominator_missing: 'no population',
                denominator_not_positive: 'population ≤ 0', nonfinite: 'invalid value', not_in_denominator: 'no county resident population',
                not_in_data: 'not in the data', value_missing: 'a weighted value is missing', no_weights: 'no weights',
                group_missing: 'data missing for one sex', rate_zero: 'zero rate with unemployed', no_base: 'no base', not_published: 'not published by INS' },
            check: (k, n, d) => `Check: rebuilding the value from the published breakdown gives the same value, once rounded, in ${k} of ${n} counties (largest gap ${d}); the gaps come from rounding of the published values.`,
            linkNote: 'The link recomputes on current data; the ZIP keeps this result.',
            unavailable: 'Result unavailable', generation: 'Data generation', updated: 'updated',
        };
        // hu: Romanian wherever i18n-hu.js has no text (the hu fallback rule).
        const HU = this.lang === 'hu' ? window.INSHu?.compareRecipe || {} : {};
        const T = !ro ? T_EN : { ...T_RO, ...HU, reasons: { ...T_RO.reasons, ...HU.reasons } };
        const params = { lang: this.lang };
        if (this.recipeYear) params.year = this.recipeYear;
        if (this.recipeAreas?.length) params.areas = JSON.stringify(this.recipeAreas);
        const host = document.getElementById('cmp-recipe');
        let r;
        try {
            r = await API.fetch(`/recipes/${encodeURIComponent(this.recipe)}`, params);
        } catch (e) {
            document.getElementById('cmp-loader').classList.add('hidden');
            this.showError(`${T.unavailable}: ${e.message}`);
            return;
        }
        document.getElementById('cmp-loader').classList.add('hidden');
        document.title = `${r.recipe.name} — INS+`;
        const dec = r.recipe.display_decimals ?? 3;
        const fmt = v => v.toLocaleString(ro ? 'ro-RO' : 'en-GB', { minimumFractionDigits: dec, maximumFractionDigits: dec });
        const cols = r.recipe.columns || [];
        const valueLabel = (cols.find(c => c.key === 'value') || {}).label || r.recipe.unit;
        const cell = (c, x) => x[c.key] == null ? '–'
            : c.key !== 'value' && c.format === 'int' ? formatNumber(Math.round(x[c.key])) : fmt(x[c.key]);
        const qs = o => new URLSearchParams(Object.entries(o).filter(([, v]) => v != null && v !== '')).toString();
        const yearOpts = [`<option value="">${T.latest} (${r.years_available.at(-1)})</option>`]
            .concat([...r.years_available].reverse().map(y => `<option value="${y}" ${y === this.recipeYear ? 'selected' : ''}>${y}</option>`)).join('');
        const src = r.sources.map(s => {
            const f = JSON.stringify({ TIME_PERIOD: r.year });
            return `<li><a href="/dataset/${encodeURIComponent(s.dataset)}?${qs({ f, lang: this.lang === 'ro' ? null : this.lang })}">${_escHtml(s.dataset)}</a> — ${_escHtml(s.title || '')}
                (${_escHtml(s.reference || '')}; ${_escHtml(s.unit || '')}${s.source_updated ? `; ${T.updated} ${_escHtml(s.source_updated)}` : ''})</li>`;
        }).join('');
        const excl = r.excluded.length
            ? `<p class="rcp-excluded">${T.excluded}: ${r.excluded.map(e => `${_escHtml(e.label)} (${T.reasons[e.reason] || e.reason}${
                e.bounds ? `; ${T.between} ${fmt(e.bounds[0])} – ${fmt(e.bounds[1])}` : ''})`).join(', ')}</p>` : '';
        const chk = r.check && r.check.compared
            ? `<p class="rcp-meta">${_escHtml(T.check(r.check.equal_when_rounded, r.check.compared,
                r.check.max_abs_diff.toLocaleString(ro ? 'ro-RO' : 'en-GB', { maximumFractionDigits: dec + 2 })))}</p>` : '';
        const evidenceHref = API.recipeEvidenceHref(this.recipe, { year: r.year, areas: params.areas, lang: this.lang });
        host.innerHTML = `
            <h1>${_escHtml(r.recipe.name)} · ${_escHtml(r.year)}</h1>
            <p class="rcp-def">${_escHtml(r.recipe.definition)}</p>
            <p class="rcp-status">${_escHtml(r.recipe.status)}</p>
            <div class="rcp-controls">
                <label>${T.year} <select id="rcp-year">${yearOpts}</select></label>
                <span>${T.areas}: ${this.recipeAreas?.length ? _escHtml(this.recipeAreas.join(', ')) : T.all} (${r.rows.length}/${r.universe})</span>
                <a class="rcp-btn primary" id="rcp-evidence" href="${evidenceHref}" download>${T.evidence}</a>
                <button class="rcp-btn" id="rcp-copy" type="button">${T.copy}</button>
                <button class="rcp-btn" id="rcp-feedback" type="button">${ro ? 'Semnalează o problemă' : 'Report a problem'}</button>
            </div>
            <p class="rcp-meta">${_escHtml(T.linkNote)} ${T.generation}: <code>${_escHtml((r.generation?.id || '').slice(0, 12))}</code> · ${_escHtml(r.recipe.formula)}</p>
            ${excl}${chk}
            <section class="dbv2-tile"><div class="dbv2-tile-chart" id="rcp-chart" role="img"
                aria-label="${_escHtml(r.recipe.name)} ${_escHtml(r.year)}"></div></section>
            <p class="derived-line">${_escHtml(DERIVED_LINE[this.lang] || DERIVED_LINE.ro)}</p>
            <div class="rcp-table-wrap"><table class="rcp-table">
                <thead><tr><th title="${_escHtml(derivedTip(this.lang))}">${T.rank}</th><th>${T.area}</th>${cols.map(c => `<th>${_escHtml(c.label)}</th>`).join('')}</tr></thead>
                <tbody>${r.rows.map(x => `<tr><td title="${_escHtml(derivedTip(this.lang))}">${x.rank}</td><td>${_escHtml(x.label)}</td>
                    ${cols.map(c => `<td>${cell(c, x)}</td>`).join('')}</tr>`).join('')}</tbody>
            </table></div>
            <div class="rcp-meta">${T.sources}:<ul>${src}</ul>INS — TEMPO Online.</div>`;
        host.classList.remove('hidden');
        document.getElementById('rcp-year').addEventListener('change', e => {
            const url = new URL(window.location);
            if (e.target.value) url.searchParams.set('year', e.target.value); else url.searchParams.delete('year');
            window.location.href = url.toString();
        });
        document.getElementById('rcp-feedback').addEventListener('click', () => openFeedback({
            title: `${this.recipe} ${r.year}: `, dataset: r.sources.map(s => s.dataset).join(' / '),
            selection: { recipe: this.recipe, year: r.year, areas: this.recipeAreas || undefined },
            generation: r.generation?.id, lang: this.lang }));
        document.getElementById('rcp-copy').addEventListener('click', async e => {
            try { await navigator.clipboard.writeText(window.location.href); e.target.textContent = T.copied; }
            catch { e.target.textContent = window.location.href; }
        });
        const rows = [...r.rows].reverse();
        const chart = echarts.init(document.getElementById('rcp-chart'));
        chart.setOption({
            title: { text: `${r.recipe.name} · ${r.year}`, subtext: `${r.recipe.unit} · INS TEMPO ${r.sources.map(s => s.dataset).join(', ')}`,
                     left: 0, textStyle: { fontSize: 13 }, subtextStyle: { fontSize: 11 } },
            tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' },
                formatter: p => { const x = rows[p[0].dataIndex];
                    return `<b>${_escHtml(x.label)}</b>` + cols.map(c => `<br>${_escHtml(c.label)}: ${cell(c, x)}`).join(''); } },
            grid: { left: 8, right: 56, top: 52, bottom: 8, containLabel: true },
            xAxis: { type: 'value' },
            yAxis: { type: 'category', data: rows.map(x => x.label), axisLabel: { fontSize: 11 } },
            series: [{ type: 'bar', name: valueLabel, data: rows.map(x => x.value),
                       label: { show: true, position: 'right', fontSize: 10, formatter: p => fmt(p.value) } }],
            toolbox: { feature: { saveAsImage: { title: 'PNG', name: `${this.recipe}_${r.year}` } }, right: 0 },
        });
        this.charts.push(chart);
        window.addEventListener('resize', () => chart.resize());
    }

    renderHeader() {
        const langQ = this.lang !== 'ro' ? `&lang=${this.lang}` : '';
        const card = m => `
            <a class="cmp-ds" href="/dataset-v2.html?code=${m.matrix_code}${langQ}"
               title="${this.ui.openTitle}">
                <span class="dash-code">${m.matrix_code}</span>
                ${m.matrix_name}
            </a>`;
        document.getElementById('cmp-header').innerHTML = `
            <div class="dash-breadcrumbs">${this.ui.title}</div>
            <div class="cmp-title-row">
                ${card(this.metaA)}
                <span class="cmp-vs">vs</span>
                ${card(this.metaB)}
            </div>`;
        document.title = `${this.a} vs ${this.b} — INS+`;
    }

    /** Default temporal slice of one dataset, reduced to a single series:
     *  the composer tile's query, then the Total series when one exists,
     *  otherwise the most complete series (disclosed as a slice label). */
    async temporalSeries(meta) {
        const comp = meta.chart_config?.composition;
        const timeCol = meta.chart_config?.time_dim;
        if (!comp || !timeCol) return null;
        const tile = (comp.charts || []).find(c =>
            c.axis === 'temporal' && c.data.group_by.includes(timeCol));
        if (!tile) return null;
        let data;
        try {
            data = await API.getDatasetData(meta.matrix_code, tile.data.filters,
                                            50000, { groupBy: tile.data.group_by });
        } catch (e) {
            console.warn(`Temporal slice for ${meta.matrix_code} failed:`, e);
            return null;
        }
        if (!data?.rows?.length) return null;
        const cols = data.columns;
        const ti = cols.indexOf(timeCol);
        const vi = cols.length - 1;
        if (ti === -1) return null;

        const seriesCol = tile.data.group_by.find(c => c !== timeCol && cols.includes(c));
        let rows = data.rows;
        let sliceLabel = null;
        if (seriesCol) {
            const si = cols.indexOf(seriesCol);
            const bySeries = new Map();
            for (const r of rows) {
                const k = String(r[si]).trim();
                if (!bySeries.has(k)) bySeries.set(k, []);
                bySeries.get(k).push(r);
            }
            const totalRe = /^(total|toate|ambele)/i;
            let chosen = [...bySeries.keys()].find(k => totalRe.test(k));
            if (!chosen) {
                chosen = [...bySeries.entries()]
                    .sort((x, y) => y[1].length - x[1].length)[0][0];
                sliceLabel = chosen;
            }
            rows = bySeries.get(chosen);
        }
        const points = new Map();
        for (const r of rows) {
            if (r[vi] != null) points.set(normPeriod(r[ti]), r[vi]);
        }
        return points.size
            ? { points, sliceLabel,
                unitType: meta.chart_config?.primary_unit_type || '' }
            : null;
    }

    renderLines(sa, sb) {
        const periods = [...new Set([...sa.points.keys(), ...sb.points.keys()])].sort();
        const dual = sa.unitType !== sb.unitType;
        const name = (code, s) =>
            `${code}${s.sliceLabel ? ` · ${s.sliceLabel}` : ''}`;
        const nameA = name(this.a, sa);
        const nameB = name(this.b, sb);
        const section = document.getElementById('cmp-line');
        document.getElementById('cmp-line-title').textContent = this.ui.evolution;
        const derived = document.getElementById('cmp-derived');
        derived.textContent = DERIVED_LINE[this.lang] || DERIVED_LINE.ro;
        derived.classList.remove('hidden');
        section.classList.remove('hidden');
        const chart = echarts.init(document.getElementById('cmp-line-chart'));
        chart.setOption({
            tooltip: { trigger: 'axis' },
            legend: { data: [nameA, nameB], bottom: 0, type: 'scroll' },
            grid: { left: 16, right: dual ? 16 : 24, top: 36, bottom: 52, containLabel: true },
            xAxis: {
                type: 'category', data: periods,
                axisLabel: { rotate: periods.length > 18 ? 45 : 0 },
            },
            yAxis: dual
                ? [{ type: 'value', name: sa.unitType, scale: true },
                   { type: 'value', name: sb.unitType, scale: true,
                     splitLine: { show: false } }]
                : [{ type: 'value', name: sa.unitType, scale: true }],
            series: [
                { name: nameA, type: 'line', yAxisIndex: 0, connectNulls: false,
                  showSymbol: periods.length < 40,
                  data: periods.map(p => sa.points.get(p) ?? null) },
                { name: nameB, type: 'line', yAxisIndex: dual ? 1 : 0, connectNulls: false,
                  showSymbol: periods.length < 40,
                  data: periods.map(p => sb.points.get(p) ?? null) },
            ],
        });
        this.charts.push(chart);
    }

    /** County values of one dataset for every available period:
     *  {byPeriod: Map(period -> Map(county -> value)), duplicate: Map(period -> county)}. Uses the
     *  geo tile's slice with time released, so the two datasets can be
     *  aligned on a period they share instead of each one's own latest. */
    async geoSlice(meta) {
        const comp = meta.chart_config?.composition;
        const geoCol = meta.chart_config?.geo_dim;
        const timeCol = meta.chart_config?.time_dim;
        if (!comp || !geoCol) return null;
        const tiles = (comp.charts || []).filter(c => c.roles?.x_axis === geoCol);
        const tile = tiles.find(c => !timeCol || !c.data.group_by.includes(timeCol))
            || tiles[0];
        if (!tile) return null;
        const filters = { ...tile.data.filters };
        const groupBy = [...tile.data.group_by];
        if (timeCol) {
            delete filters[timeCol];
            if (!groupBy.includes(timeCol)) groupBy.push(timeCol);
        }
        let data;
        try {
            data = await API.getDatasetData(meta.matrix_code, filters, 50000, { groupBy });
        } catch (e) {
            console.warn(`Geo slice for ${meta.matrix_code} failed:`, e);
            return null;
        }
        if (!data?.rows?.length || data.truncated) return null;   // never correlate a capped result
        const cols = data.columns;
        const gi = cols.indexOf(geoCol);
        const ti = timeCol ? cols.indexOf(timeCol) : -1;
        const vi = cols.length - 1;
        if (gi === -1) return null;

        const dim = (meta.dimensions || []).find(d => d.dim_column_name === geoCol);
        const toClean = {};
        for (const o of dim?.options || []) {
            const c = o.parsed?.geo_name_clean;
            if (!c) continue;
            if (o.label) toClean[o.label.trim()] = c;
            if (o.sdmx_value) toClean[String(o.sdmx_value).trim()] = c;
        }
        // Aggregate areas would sit far off the county cloud — drop them
        const aggRe = /^(total|macroregiunea|regiunea)/i;
        const byPeriod = new Map();
        const duplicate = new Map();   // period -> a county seen twice
        for (const r of data.rows) {
            const raw = String(r[gi]).trim();
            const clean = toClean[raw] || raw;
            if (aggRe.test(clean)) continue;
            const period = ti === -1 ? '' : normPeriod(r[ti]);
            if (!byPeriod.has(period)) byPeriod.set(period, new Map());
            const m = byPeriod.get(period);
            if (m.has(clean) && !duplicate.has(period)) duplicate.set(period, clean);
            m.set(clean, r[vi]);
        }
        return byPeriod.size ? { byPeriod, duplicate } : null;
    }

    /** Pairs for the latest period both datasets cover (no implicit lag).
     *  Pure, so it can be checked on fixtures. */
    static alignCounties(ga, gb) {
        const common = [...ga.byPeriod.keys()].filter(p => gb.byPeriod.has(p)).sort();
        const latest = m => [...m.keys()].sort().pop();
        if (!common.length) {
            return { error: 'no_common_period', periods: [latest(ga.byPeriod), latest(gb.byPeriod)] };
        }
        const period = common[common.length - 1];
        const dup = ga.duplicate?.get(period) || gb.duplicate?.get(period);
        if (dup) return { error: 'duplicate_area', name: dup };
        const a = ga.byPeriod.get(period), b = gb.byPeriod.get(period);
        const ok = v => v != null && Number.isFinite(+v);
        const pts = [];
        for (const [name, v] of a) if (ok(v) && ok(b.get(name))) pts.push([+v, +b.get(name), name]);
        const onlyA = [...a].filter(([n, v]) => ok(v) && !ok(b.get(n))).map(([n]) => n).sort();
        const onlyB = [...b].filter(([n, w]) => ok(w) && !ok(a.get(n))).map(([n]) => n).sort();
        return { period, pts, onlyA, onlyB,
                 r: pearson(pts) };
    }

    async renderScatter() {
        const county = m => (m.chart_config?.dataset_signature?.geo_levels || [])
            .includes('county');
        if (!county(this.metaA) || !county(this.metaB)) return;
        const [ga, gb] = await Promise.all([
            this.geoSlice(this.metaA), this.geoSlice(this.metaB)]);
        if (!ga || !gb) return;
        const al = ComparePage.alignCounties(ga, gb);
        document.getElementById('cmp-scatter-title').textContent = this.ui.counties;
        const section = document.getElementById('cmp-scatter');
        const sub = document.getElementById('cmp-scatter-sub');
        if (al.error) {
            sub.textContent = al.error === 'no_common_period'
                ? this.ui.noCommon(...al.periods) : this.ui.duplicateArea(al.name);
            document.getElementById('cmp-scatter-chart').classList.add('hidden');
            section.classList.remove('hidden');
            return;
        }
        const pts = al.pts;
        if (pts.length < 2) return;
        sub.textContent = this.ui.scatterSub(pts.length, al.r == null ? null : al.r.toFixed(2),
                                             `${al.period} · ${this.ui.assoc}`);
        const excluded = [al.onlyA.length ? this.ui.onlyIn(this.a, al.onlyA) : '',
                          al.onlyB.length ? this.ui.onlyIn(this.b, al.onlyB) : ''];
        if (excluded.some(Boolean)) {
            const note = document.createElement('div');
            note.className = 'dbv2-notice cmp-excluded';
            note.textContent = this.ui.excluded(...excluded);
            section.appendChild(note);
        }
        section.classList.remove('hidden');
        const chart = echarts.init(document.getElementById('cmp-scatter-chart'));
        chart.setOption({
            tooltip: {
                formatter: p => `<b>${p.data[2]}</b><br>` +
                    `${this.a}: ${formatNumber(p.data[0])}<br>` +
                    `${this.b}: ${formatNumber(p.data[1])}`,
            },
            grid: { left: 16, right: 24, top: 36, bottom: 40, containLabel: true },
            xAxis: { type: 'value', name: this.a, scale: true,
                     nameLocation: 'middle', nameGap: 28 },
            yAxis: { type: 'value', name: this.b, scale: true },
            series: [{ type: 'scatter', symbolSize: 11, data: pts }],
        });
        this.charts.push(chart);
    }
}

document.addEventListener('DOMContentLoaded', () => {
    const t = document.documentElement.dataset.theme || localStorage.getItem('lens_theme') || 'dark';
    document.body.dataset.theme = t;
    new ComparePage().init();
    // Chrome theme toggle — charts are stateless, a reload re-themes them
    window.addEventListener('themechange', () => window.location.reload());
});
