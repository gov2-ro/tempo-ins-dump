/**
 * DP-03: the card of one raw INS cell (/number.html?code=…&COL=value&…&lang=ro|en).
 * Uses the calls the dataset page uses, through API (server or static engine):
 *   /datasets/{code}, /datasets/{code}/data, /health.
 * Pure rules live in number-core.js.
 */
const NUM_UI = {
    ro: {
        loading: 'Se încarcă…',
        invalid: 'Linkul nu este valid.',
        notOne: 'Linkul nu identifică un singur număr.',
        backToDataset: 'Înapoi la setul de date',
        backHome: 'Înapoi la catalog',
        noValue: 'INS nu publică o valoare pentru această celulă.',
        published: 'Valoare publicată de INS',
        period: 'Perioada',
        definition: 'Definiție', methodology: 'Metodologie',
        source: 'Sursa', sourceLink: 'INS TEMPO ↗',
        dataVersion: 'Versiunea datelor', insUpdated: 'Ultima actualizare INS',
        notes: 'Observații despre date',
        context: 'Seria',
        prevPeriod: 'Față de perioada anterioară', yearAgo: 'Față de aceeași perioadă din anul anterior',
        noChange: 'fără schimbare calculabilă',
        high: 'Cea mai mare valoare', low: 'Cea mai mică valoare',
        pts: 'puncte', versus: p => `față de ${p}`,
        cut: (a, b) => `Seria are o ruptură între ${a} și ${b} (vezi observațiile); sunt arătate doar perioadele de aceeași parte cu această valoare.`,
        copyLink: 'Copiază linkul', copyCitation: 'Copiază citarea', openDataset: 'Deschide în setul de date',
        copied: 'Copiat', copyFailed: 'Nu s-a putut copia',
        citation: (code, label, period, value, unit, gen, url, source) =>
            `INS, TEMPO ${code}: ${label}, ${period} = ${value}${unit ? ' ' + unit : ''}. ${source} (${LICENCE_URL}). Date: ins.gov2.ro, versiunea ${gen}, ${url}`,
        error: 'Fișa nu a putut fi încărcată.',
    },
    en: {
        loading: 'Loading…',
        invalid: 'The link is not valid.',
        notOne: 'The link does not identify a single number.',
        backToDataset: 'Back to the dataset',
        backHome: 'Back to the catalogue',
        noValue: 'INS does not publish a value for this cell.',
        published: 'Value published by INS',
        period: 'Period',
        definition: 'Definition', methodology: 'Methodology',
        source: 'Source', sourceLink: 'INS TEMPO ↗',
        dataVersion: 'Data version', insUpdated: 'INS last update',
        notes: 'Notes on the data',
        context: 'The series',
        prevPeriod: 'Versus the previous period', yearAgo: 'Versus the same period a year earlier',
        noChange: 'no change can be computed',
        high: 'Highest value', low: 'Lowest value',
        pts: 'points', versus: p => `versus ${p}`,
        cut: (a, b) => `The series breaks between ${a} and ${b} (see the notes); only the periods on this value's side are shown.`,
        copyLink: 'Copy link', copyCitation: 'Copy citation', openDataset: 'Open in the dataset',
        copied: 'Copied', copyFailed: 'Could not copy',
        citation: (code, label, period, value, unit, gen, url, source) =>
            `INS, TEMPO ${code}: ${label}, ${period} = ${value}${unit ? ' ' + unit : ''}. ${source} (${LICENCE_URL}). Data: ins.gov2.ro, version ${gen}, ${url}`,
        error: 'The card could not be loaded.',
    },
};
typeof INSLangs !== 'undefined' && INSLangs.withFallback(NUM_UI, window.INSHu?.number);   // hu: Romanian wherever not translated

const NumberPage = {
    params: new URLSearchParams(window.location.search),

    init() {
        this.lang = INSLangs.current();
        this.ui = NUM_UI[this.lang];
        document.documentElement.lang = this.lang;
        document.getElementById('num-loader').textContent = this.ui.loading;
        this.code = this.params.get('code');
        this.load().catch(e => {
            console.error('Number card failed:', e);
            this.show(`<p class="num-refusal">${_escHtml(this.ui.error)}</p>`);
        });
    },

    show(html) {
        document.getElementById('num-loader').classList.add('hidden');
        const card = document.getElementById('num-card');
        card.classList.remove('hidden');
        card.innerHTML = html;
    },

    // The whole dataset, never the cell's filters (DP-11: the owner wants the full page).
    datasetHref() {
        const q = new URLSearchParams({ code: this.code });
        if (this.lang !== 'ro') q.set('lang', this.lang);
        return `/dataset-v2.html?${q}`;
    },

    refuse(text, withDataset) {
        const back = withDataset
            ? `<a class="dl-btn" href="${_escHtml(this.datasetHref())}">${this.ui.backToDataset}</a>`
            : `<a class="dl-btn" href="/${this.lang !== 'ro' ? `?lang=${this.lang}` : ''}">${this.ui.backHome}</a>`;
        this.setTitle(text, text);
        this.show(`<p class="num-refusal">${_escHtml(text)}</p>${back}`);
    },

    setTitle(title, description) {
        document.title = `${title} — INS+`;
        let m = document.querySelector('meta[name="description"]');
        if (!m) { m = document.createElement('meta'); m.name = 'description'; document.head.appendChild(m); }
        m.content = description;
    },

    async load() {
        if (!this.code) return this.refuse(this.ui.invalid, false);
        let meta;
        try {
            meta = await API.getDataset(this.code, { lang: this.lang });
        } catch (e) {
            if (e.status === 404 || e.status === 400 || e.status === 422) return this.refuse(this.ui.invalid, false);
            throw e;
        }
        this.meta = meta;
        const dims = meta.dimensions || [];
        const dimCols = dims.map(d => d.dim_column_name);
        const parsed = NumberCore.parseParams(window.location.search, dimCols);
        if (parsed.error === 'invalid') return this.refuse(this.ui.invalid, true);
        if (parsed.error === 'incomplete') return this.refuse(this.ui.notOne, true);

        const filters = Object.fromEntries(dimCols.map(c => [c, [parsed.filters[c]]]));
        let data;
        try {
            data = await API.getDatasetData(this.code, filters, 5);
        } catch (e) {
            if (e.status === 400 || e.status === 404 || e.status === 422) return this.refuse(this.ui.notOne, true);
            throw e;
        }
        if (data.unavailable || !data.rows || data.rows.length !== 1) return this.refuse(this.ui.notOne, true);

        const [health, parent] = await Promise.all([
            API.fetch('/health').catch(() => null),
            this.needsParent(meta) ? API.getDataset(meta.parent_matrix_code, { lang: this.lang }).catch(() => null) : null,
        ]);
        this.render({ meta, dims, dimCols, data, row: data.rows[0], health, parent, fixed: parsed.filters });
    },

    needsParent(m) {
        return !!m.parent_matrix_code && !(m.definitie && m.metodologie);
    },

    render({ meta, dims, dimCols, data, row, health, parent, fixed }) {
        const ui = this.ui;
        const cols = data.columns;
        const labels = data.column_labels || {};
        const labelOf = (col, v) => String(labels[col]?.[String(v)] ?? v).trim();
        const valueIdx = cols.indexOf('OBS_VALUE');
        const value = valueIdx === -1 ? null : row[valueIdx];
        const timeDim = dims.find(d => d.dim_type === 'time');
        const unitDim = dims.find(d => d.dim_type === 'unit');
        const timeOpt = timeDim && (timeDim.options || []).find(o => String(o.sdmx_value ?? o.nom_item_id) === fixed[timeDim.dim_column_name]);
        const period = timeDim ? String(timeOpt?.label ?? labelOf(timeDim.dim_column_name, fixed[timeDim.dim_column_name])).trim() : '';
        const unit = NumberCore.unitOf(unitDim ? labelOf(unitDim.dim_column_name, fixed[unitDim.dim_column_name]) : '', meta.matrix_name);
        const dimLines = dims.filter(d => d !== timeDim && d !== unitDim)
            .map(d => ({ name: String(d.dim_label || d.dim_column_name).trim(), val: labelOf(d.dim_column_name, fixed[d.dim_column_name]) }));
        const dimText = dimLines.map(l => `${l.name}: ${l.val}`).join('; ');
        const fullLabel = [dimText, period].filter(Boolean).join(', ');
        const gen = health?.generation?.id || data.generation?.id || '';
        const gen8 = gen ? gen.slice(0, 8) : '';
        const url = window.location.href;
        const shown = value == null ? null : formatNumber(value);
        this.setTitle(`${meta.matrix_name} — ${period}`, `${fullLabel}${shown ? ` = ${shown}${unit ? ' ' + unit : ''}` : ''} (INS, TEMPO ${meta.matrix_code})`);

        const def = (f) => meta[f] || parent?.[f] || '';
        const textBlock = (h, t) => t ? `<div class="num-h">${h}</div><p class="num-text">${_escHtml(String(t).replace(/\s*\n\s*/g, '\n').trim())}</p>` : '';
        const insCode = meta.parent_matrix_code || meta.matrix_code;
        const insUrl = insTempoUrl(insCode, this.lang);
        const notes = (meta.notes || []).filter(n => n && n.text);

        const valueHtml = value == null
            ? `<div class="num-null">${ui.noValue}</div>`
            : `<div class="num-value">${_escHtml(shown)}${unit ? `<span class="num-unit">${_escHtml(unit)}</span>` : ''}</div>
               <div class="num-badge">${ui.published}</div>`;

        this.show(`
            <h1 class="num-title">${_escHtml(meta.matrix_name)}<span class="num-code">${_escHtml(meta.matrix_code)}</span></h1>
            <ul class="num-dims">
                ${dimLines.map(l => `<li><b>${_escHtml(l.name)}:</b> ${_escHtml(l.val)}</li>`).join('')}
                ${period ? `<li><b>${ui.period}:</b> ${_escHtml(period)}</li>` : ''}
            </ul>
            ${valueHtml}
            <div class="num-actions">
                <button class="dl-btn" id="num-copy-link" type="button">${ui.copyLink}</button>
                ${value == null ? '' : `<button class="dl-btn" id="num-copy-cite" type="button">${ui.copyCitation}</button>`}
                <a class="dl-btn" id="num-open" href="${_escHtml(this.datasetHref())}">${ui.openDataset}</a>
                <span class="num-ok" id="num-ok" role="status"></span>
            </div>
            <div id="num-series"></div>
            ${notes.length ? `<div class="num-h">${ui.notes}</div><ul class="num-notes">${notes.map(n => `<li>${_escHtml(n.text)}</li>`).join('')}</ul>` : ''}
            ${textBlock(ui.definition, def('definitie'))}
            ${textBlock(ui.methodology, def('metodologie'))}
            <div class="num-h">${ui.source}</div>
            <p class="num-meta"><a href="${_escHtml(insUrl)}" target="_blank" rel="noopener">${ui.sourceLink}</a> · ${_escHtml(meta.matrix_code)}</p>
            <p class="num-meta" id="num-attribution">${insAttributionHtml(insCode, def('ultima_actualizare'), this.lang)}.</p>
            <div class="num-h">${ui.dataVersion}</div>
            <p class="num-meta">${gen8 ? `<span title="${_escHtml(gen)}">${_escHtml(gen8)}</span>` : ''}${meta.ultima_actualizare ? `${gen8 ? ' · ' : ''}${ui.insUpdated}: ${_escHtml(meta.ultima_actualizare)}` : ''}</p>`);

        const copy = async (text) => {
            const ok = document.getElementById('num-ok');
            try {
                if (navigator.clipboard?.writeText) await navigator.clipboard.writeText(text);
                else {
                    const t = document.createElement('textarea');
                    t.value = text; document.body.appendChild(t); t.select();
                    const done = document.execCommand('copy'); t.remove();
                    if (!done) throw new Error('copy');
                }
                ok.textContent = ui.copied;
            } catch { ok.textContent = ui.copyFailed; }
            setTimeout(() => { ok.textContent = ''; }, 2500);
        };
        document.getElementById('num-copy-link').addEventListener('click', () => copy(url));
        document.getElementById('num-copy-cite')?.addEventListener('click',
            () => copy(ui.citation(meta.matrix_code, dimText || meta.matrix_name, period, shown, unit, gen8, url,
                insAttribution(insCode, def('ultima_actualizare'), this.lang))));

        if (value != null && timeDim) this.renderSeries({ meta, timeDim, dimCols, fixed, period, unit, value });
    },

    /** Part B: the series without the time column, the shared point marked. */
    async renderSeries({ meta, timeDim, dimCols, fixed, period, unit, value }) {
        const ui = this.ui;
        const host = document.getElementById('num-series');
        const tcol = timeDim.dim_column_name;
        const filters = Object.fromEntries(dimCols.filter(c => c !== tcol).map(c => [c, [fixed[c]]]));
        let data;
        try {
            data = await API.getDatasetData(this.code, filters, 5000);
        } catch (e) { console.warn('Series failed:', e); return; }
        if (!data?.rows?.length || data.unavailable) return;
        const ti = data.columns.indexOf(tcol), vi = data.columns.indexOf('OBS_VALUE');
        if (ti === -1 || vi === -1) return;
        const values = new Map();
        for (const r of data.rows) if (typeof r[vi] === 'number') values.set(String(r[ti]), r[vi]);
        const current = fixed[tcol];
        const periods = NumberCore.sameGrain([...(timeDim.options || [])]
            .sort((a, b) => (a.offset ?? 0) - (b.offset ?? 0))
            .map(o => ({ value: String(o.sdmx_value ?? o.nom_item_id), label: String(o.label).trim(), parsed: o.parsed || {} })),
            current);
        // A series break (curated note) splits the series: the chart, the change and the
        // high/low stay on the shared point's side (leu redenomination, census rebase).
        const breaks = (meta.notes || []).filter(n => n?.kind === 'series_break' && n.data?.between)
            .map(n => n.data);
        const seg = NumberCore.sameSegment(periods, current, breaks);
        const cfg = meta.chart_config || {};
        const points = ['percentage', 'index'].includes(cfg.primary_unit_type) || /indice|index/i.test(unit);
        const ctx = NumberCore.seriesContext(seg.periods, values, current, points);

        const fmtChange = (c, label, key) => {
            if (!c) return `<div><b>${label}</b>${ui.noChange}</div>`;
            const up = c.abs >= 0;
            const abs = `${up ? '+' : '−'}${formatNumber(Math.abs(c.abs))}`;
            const body = c.points
                ? `${abs} ${ui.pts}`
                : `${abs}${c.pct != null ? ` (${up ? '+' : '−'}${Math.abs(c.pct).toFixed(1).replace('.', ',')}%)` : ''}`;
            return `<div><b>${label}</b><span class="${up ? 'num-up' : 'num-down'}">${up ? '▲' : '▼'} ${_escHtml(body)}</span> ${_escHtml(ui.versus(c.period.label))}</div>`;
        };
        const extreme = (e, label) => e
            ? `<div><b>${label}</b>${_escHtml(formatNumber(e.value))}${unit ? ' ' + _escHtml(unit) : ''} · ${_escHtml(e.period.label)}</div>` : '';
        const monthly = periods.find(p => p.value === current)?.parsed;
        const hasYoy = monthly && monthly.year != null && (monthly.month != null || monthly.quarter != null);
        host.innerHTML = `
            <div class="num-h">${ui.context}</div>
            ${this.sparkline(seg.periods, values, current)}
            ${seg.cut ? `<p class="num-cut">${_escHtml(ui.cut(seg.cut[0], seg.cut[1]))}</p>` : ''}
            <div class="num-ctx">
                ${fmtChange(ctx.previous, ui.prevPeriod)}
                ${hasYoy ? fmtChange(ctx.yearAgo, ui.yearAgo) : ''}
                ${extreme(ctx.high, ui.high)}
                ${extreme(ctx.low, ui.low)}
            </div>`;
    },

    /** Line of the series in period order; a gap breaks the line. The shared point is a dot. */
    sparkline(periods, values, current) {
        const pts = periods.map((p, i) => ({ i, p, v: values.get(p.value) })).filter(x => typeof x.v === 'number');
        if (pts.length < 2) return '';
        const W = 600, H = 130, pad = 8;
        const min = Math.min(...pts.map(x => x.v)), max = Math.max(...pts.map(x => x.v));
        const span = max - min || 1;
        const n = periods.length - 1 || 1;
        const X = i => (pad + i / n * (W - 2 * pad)).toFixed(1);
        const Y = v => (H - pad - (v - min) / span * (H - 2 * pad)).toFixed(1);
        let d = '';
        let last = -2;
        for (const x of pts) { d += `${x.i === last + 1 ? 'L' : 'M'}${X(x.i)},${Y(x.v)} `; last = x.i; }
        const cur = pts.find(x => x.p.value === current);
        return `<svg class="num-spark" viewBox="0 0 ${W} ${H}" role="img" aria-label="${_escHtml(this.ui.context)}">
            <path d="${d}" fill="none" stroke="currentColor" stroke-width="1.5"/>
            ${cur ? `<circle class="pt" cx="${X(cur.i)}" cy="${Y(cur.v)}" r="5"><title>${_escHtml(cur.p.label)}: ${_escHtml(formatNumber(cur.v))}</title></circle>` : ''}
            <text x="${pad}" y="${H - 3}" font-size="17" fill="currentColor">${_escHtml(pts[0].p.label)}</text>
            <text x="${W - pad}" y="${H - 3}" font-size="17" fill="currentColor" text-anchor="end">${_escHtml(pts[pts.length - 1].p.label)}</text>
        </svg>`;
    },
};

NumberPage.init();
