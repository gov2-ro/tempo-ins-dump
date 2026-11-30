/**
 * Dashboard v2 — shape-driven dataset dashboard.
 *
 * Reads chart_config.composition (built by app/services/dashboard_composer.py)
 * and renders 1-4 complementary charts at once: each tile declares its own
 * aggregated data slice; identical slices are fetched once.
 */

const UI_STRINGS = {
    ro: {
        loading: 'Se încarcă…',
        missingCode: 'Lipsește parametrul ?code=',
        notFound: code => `Setul de date „${code}" nu a fost găsit.`,
        noComposition: 'Acest set de date nu are încă o configurație de dashboard.',
        splitParent: 'Acest set de date este publicat pe sub-seturi:',
        axis: { temporal: 'Evoluție în timp', spatial: 'Distribuție teritorială',
                ranking: 'Clasament', structural: 'Structură' },
        all: 'Toate',
        brief: 'Pe scurt:',
        noDataTile: 'Fără date pentru această selecție',
        latest: 'Ultima valoare', yoy: 'Față de perioada anterioară', overall: 'Schimbare totală',
        byOptionMore: n => `+${n} altele`, byOptionNote: 'INS nu publică un total pentru această dimensiune.',
        selection: 'Selecția ta', wholeDataset: 'întregul set (fără selecție)',
        vsPrev: p => `față de ${p}`, selUnavailable: 'Valoare indisponibilă pentru selecție',
        noSelData: 'Fără date pentru selecție', commonPeriod: 'ultima perioadă comună',
        placeMissing: p => `Locul „${p}" nu apare în acest set de date; se afișează toate zonele.`,
        evidence: 'Dovezi', evidenceTitle: 'Arhivă ZIP cu rezultatul selecției, datele din care e calculat, metoda și sursa',
        evidenceFailed: 'Dovezile nu au putut fi generate',
        feedback: 'Semnalează', feedbackTitle: 'Deschide o problemă publică pe GitHub cu acest set și selecția ta (tu decizi dacă o trimiți)',
        unavailAria: 'Valoare indisponibilă',
        unavailNote: 'Tabelul brut rămâne disponibil.',
        noDataGrid: 'Nicio vizualizare nu are date pentru filtrele curente',
        renderError: 'Eroare la randare',
        insightsError: 'Indicatorii nu au putut fi încărcați.',
        outliers: 'Valori atipice față de restul județelor',
        fillRate: 'date complete',
        since: 'din',
        tableCount: (n, cap) => `${n} rânduri${n >= cap ? ` (primele ${cap})` : ''}`,
        shareHint: 'Apăsați o valoare pentru a o partaja.',
        seriesBreak: 'Ruptură de serie',
        shareTip: 'Deschide fișa acestui număr: sursa, definiția și un link de partajat',
        tableError: 'Tabelul nu a putut fi încărcat.',
        tableDeferred: 'Tabelul cu date se încarcă când ajungeți la el.',
        rankAll: n => `Arată toate (${n})`,
        rankTop: 'Arată primele 10',
        rankCapped: ' — afișate primele 150',
        value: 'Valoare',
        indexTooltip: 'Index: prima perioadă = 100',
        indexNote: b => `Indice: ${b} = 100. Peste 100 = mai mult decât în ${b}.`,
        indexUnit: b => `indice, ${b} = 100`,
        yoyNote: g => `Schimbare procentuală față de ${{ annual: 'anul anterior', quarterly: 'trimestrul anterior', monthly: 'luna anterioară' }[g] || 'perioada anterioară'}.`,
        tableFilterAll: 'Toate', tableFilterFrom: 'De la', tableFilterTo: 'Până la',
        tableFilterOf: (n, m) => `${n} din ${m} rânduri`,
        tableFilterReset: 'Șterge filtrele',
        tableFilterNone: 'Niciuna', tableFilterSel: n => `${n} selectate`,
        tableFilterSearch: 'Caută…', tableFilterMin: 'min', tableFilterMax: 'max',
        tableFilterTip: 'Filtrele acționează doar asupra rândurilor din tabel. Descărcările CSV/XLSX exportă selecția, nu filtrul tabelului.',
        yoyTooltip: 'Schimbare % față de perioada anterioară',
        seasonal: 'Sezonier',
        seasonalTooltip: 'Suprapune anii: o linie pe an, luni/trimestre pe axa X',
        perCapita: '‰',
        perCapitaTooltip: 'La 1.000 de locuitori (populația rezidentă la 1 ianuarie a aceluiași an)',
        granularity: { annual: { only: 'doar date anuale', name: 'anuale', bar: 'Ani' },
                       quarterly: { only: 'doar date trimestriale', name: 'trimestriale', bar: 'Trimestre' },
                       monthly: { only: 'doar date lunare', name: 'lunare', bar: 'Luni' } },
        granularityTip: l => `Datele conțin mai multe periodicități; acest grafic o arată pe una singură. Omise: ${l}.`,
        granularityKpi: (g, l) => `date ${g}; există și date ${l}`,
        bandSet: 'Grupe fără suprapunere',
        bandSetTip: l => `Graficul arată doar grupe care nu se suprapun. Omise: ${l}.`,
        mixedGrain: 'niveluri amestecate',
        mixedGrainTip: 'Axa amestecă niveluri sau intervale suprapuse (ex. regiuni și județe, 15-24 și 15-74 ani). Barele nu sunt direct comparabile.',
        perCapitaDropped: n => `${n} valori fără populație în același an`,
        perCapitaDroppedTip: 'Se împarte doar la populația din același an (județele au date din 2012); restul nu se afișează.',
        logScale: 'log',
        logTooltip: 'Scară logaritmică (valori foarte inegale)',
        transpose: '⇄',
        transposeTooltip: 'Inversează axele',
        views: { bars: 'Bare', grouped: 'Grupate', stacked: 'Stivuite', heatmap: 'Hartă termică', lines: 'Linii' },
        viewTooltip: 'Alt mod de a arăta aceleași date',
        pickTooltip: 'Ce serie arată barele',
        sortValue: '↓ valoare',
        sortTooltip: 'Bare ordonate după valoare în fiecare grupă; apasă pentru ordinea INS',
        play: 'Redă anii', pause: 'Pauză',
        yearBarLabel: 'Perioada afișată', ownPeriod: 'perioadă proprie',
        showsYear: y => `arată anul ${y}`, showsPeriod: l => `arată ${l}`,
        showsPeriodTip: 'Graficul nu are date pentru perioada aleasă; arată perioada din același an.',
        geoPickNote: 'toate zonele; filtrul evidențiat',
        geoPickTip: 'Graficul compară zonele, așa că arată toate zonele și evidențiază zona aleasă în filtru.',
        noPeriodData: 'fără date',
        noPeriodDataTip: 'Graficul nu are date pentru această perioadă cu selecția implicită. Alt filtru poate avea date.',
        noPeriodDataSome: n => `fără date în ${n} ${n === 1 ? 'grafic' : 'grafice'}`,
        ownPeriodTip: 'Alte perioade decât controlul paginii: acest grafic are propriul control.',
        yearDrives: n => `${n} ${n === 1 ? 'grafic urmează' : 'grafice urmează'} perioada`,
        notableTop: 'cea mai mare valoare',
        notableBottom: 'cea mai mică valoare',
        crossFilterHint: 'Click pe hartă sau pe bare filtrează celelalte grafice',
        insTitle: 'Vezi pe INS TEMPO Online',
        v1Title: 'Pagina clasică a setului de date',
        updated: 'Actualizat',
        related: 'Seturi de date înrudite',
        compare: 'Compară →',
        compareTitle: 'Compară cele două seturi de date',
        sibling: 'sub-set al aceluiași tabel',
        similarity: 'similaritate',
        placeProfile: 'profil',
        placeTitle: n => `Profilul locului: ${n}`,
        selected: n => `${n} selectate`,
        expand: 'Mărește',
        collapse: 'Micșorează',
        grain: 'Nivel de detaliu',
        grainTooltip: n => `${n} categorii — fără suprapuneri`,
        partial: 'date parțiale',
        windowedTip: n => `Setul are prea multe date pentru un singur grafic; sunt afișate cele mai recente ${n} perioade. Filtrează pentru a vedea alte perioade.`,
        windowedTipAny: 'Setul are prea multe date pentru un singur grafic; sunt afișate doar perioadele cele mai recente.',
        truncatedTip: 'Rezultatul a atins limita de rânduri — unele combinații lipsesc.',
        droppedTip: p => `Perioada ${p} a fost exclusă: ar fi apărut incompletă.`,
    },
    en: {
        loading: 'Loading…',
        missingCode: 'Missing ?code= parameter',
        notFound: code => `Dataset "${code}" was not found.`,
        noComposition: 'This dataset has no dashboard configuration yet.',
        splitParent: 'This dataset is published as sub-datasets:',
        axis: { temporal: 'Evolution over time', spatial: 'Territorial distribution',
                ranking: 'Ranking', structural: 'Structure' },
        all: 'All',
        brief: 'In brief:',
        noDataTile: 'No data for this selection',
        latest: 'Latest value', yoy: 'vs. previous period', overall: 'Overall change',
        byOptionMore: n => `+${n} more`, byOptionNote: 'INS publishes no total for this dimension.',
        selection: 'Your selection', wholeDataset: 'whole dataset (no selection)',
        vsPrev: p => `vs ${p}`, selUnavailable: 'Value unavailable for the selection',
        noSelData: 'No data for the selection', commonPeriod: 'latest common period',
        placeMissing: p => `"${p}" is not in this dataset; showing all areas.`,
        evidence: 'Evidence', evidenceTitle: 'ZIP with the selection result, the data it is computed from, the method and the source',
        evidenceFailed: 'Evidence could not be built',
        feedback: 'Report', feedbackTitle: 'Opens a public GitHub issue with this dataset and your selection (you decide whether to submit it)',
        unavailAria: 'Value unavailable',
        unavailNote: 'The raw table is still available.',
        noDataGrid: 'No visualization has data for the current filters',
        renderError: 'Render error',
        insightsError: 'Indicators could not be loaded.',
        outliers: 'Outliers vs. the other counties',
        fillRate: 'fill rate',
        since: 'since',
        tableCount: (n, cap) => `${n} rows${n >= cap ? ` (first ${cap})` : ''}`,
        shareHint: 'Click a value to share it.',
        seriesBreak: 'Series break',
        shareTip: "Open this number's card: source, definition and a link to share",
        tableError: 'The table could not be loaded.',
        tableDeferred: 'The data table loads when you scroll to it.',
        rankAll: n => `Show all (${n})`,
        rankTop: 'Show top 10',
        rankCapped: ' — first 150 shown',
        value: 'Value',
        indexTooltip: 'Index: first period = 100',
        indexNote: b => `Index: ${b} = 100. Above 100 = more than in ${b}.`,
        indexUnit: b => `index, ${b} = 100`,
        yoyNote: g => `Percentage change from the previous ${{ annual: 'year', quarterly: 'quarter', monthly: 'month' }[g] || 'period'}.`,
        tableFilterAll: 'All', tableFilterFrom: 'From', tableFilterTo: 'To',
        tableFilterOf: (n, m) => `${n} of ${m} rows`,
        tableFilterReset: 'Clear filters',
        tableFilterNone: 'None', tableFilterSel: n => `${n} selected`,
        tableFilterSearch: 'Search…', tableFilterMin: 'min', tableFilterMax: 'max',
        tableFilterTip: 'Filters only act on the rows in this table. CSV/XLSX downloads export the selection, not the table filter.',
        yoyTooltip: '% change vs. previous period',
        seasonal: 'Seasonal',
        seasonalTooltip: 'Overlay years: one line per year, months/quarters on X',
        perCapita: '‰',
        perCapitaTooltip: 'Per 1,000 residents (resident population on 1 January of the same year)',
        granularity: { annual: { only: 'annual data only', name: 'annual', bar: 'Years' },
                       quarterly: { only: 'quarterly data only', name: 'quarterly', bar: 'Quarters' },
                       monthly: { only: 'monthly data only', name: 'monthly', bar: 'Months' } },
        granularityTip: l => `The data mix several periodicities; this chart shows one. Left out: ${l}.`,
        granularityKpi: (g, l) => `${g} data; ${l} data also exist`,
        bandSet: 'Non-overlapping groups',
        bandSetTip: l => `The chart shows only groups that do not overlap. Omitted: ${l}.`,
        mixedGrain: 'mixed levels',
        mixedGrainTip: 'The axis mixes levels or overlapping ranges (e.g. regions and counties, 15-24 and 15-74 years). Bars are not directly comparable.',
        perCapitaDropped: n => `${n} values without same-year population`,
        perCapitaDroppedTip: 'Divided only by the same year\'s population (county data from 2012); other values are not shown.',
        logScale: 'log',
        logTooltip: 'Logarithmic scale (highly unequal values)',
        transpose: '⇄',
        transposeTooltip: 'Swap axes',
        views: { bars: 'Bars', grouped: 'Grouped', stacked: 'Stacked', heatmap: 'Heatmap', lines: 'Lines' },
        viewTooltip: 'Another way to show the same data',
        pickTooltip: 'Which series the bars show',
        sortValue: '↓ value',
        sortTooltip: 'Bars sorted by value within each group; click for INS order',
        play: 'Play the years', pause: 'Pause',
        yearBarLabel: 'Period shown', ownPeriod: 'own period',
        showsYear: y => `shows the year ${y}`, showsPeriod: l => `shows ${l}`,
        showsPeriodTip: 'The chart has no data for the chosen period; it shows the period of the same year.',
        geoPickNote: 'all areas; filter highlighted',
        geoPickTip: 'The chart compares areas, so it shows every area and highlights the area chosen in the filter.',
        noPeriodData: 'no data',
        noPeriodDataTip: 'The chart has no data for this period under its default selection. Another filter may have data.',
        noPeriodDataSome: n => `no data in ${n} ${n === 1 ? 'chart' : 'charts'}`,
        ownPeriodTip: 'Other periods than the page control: this chart has its own control.',
        yearDrives: n => `${n} ${n === 1 ? 'chart follows' : 'charts follow'} this period`,
        notableTop: 'highest value',
        notableBottom: 'lowest value',
        crossFilterHint: 'Clicking the map or bars filters the other charts',
        insTitle: 'View on INS TEMPO Online',
        v1Title: 'Classic dataset page',
        updated: 'Updated',
        related: 'Related datasets',
        compare: 'Compare →',
        compareTitle: 'Compare the two datasets',
        sibling: 'sub-dataset of the same table',
        similarity: 'similarity',
        placeProfile: 'profile',
        placeTitle: n => `Place profile: ${n}`,
        selected: n => `${n} selected`,
        expand: 'Expand',
        collapse: 'Collapse',
        grain: 'Level of detail',
        grainTooltip: n => `${n} categories — no overlap`,
        partial: 'partial data',
        windowedTip: n => `This dataset holds too much data for one chart; the most recent ${n} periods are shown. Filter to see other periods.`,
        windowedTipAny: 'This dataset holds too much data for one chart; only the most recent periods are shown.',
        truncatedTip: 'The result hit the row cap — some combinations are missing.',
        droppedTip: p => `Period ${p} was left out: it would have been incomplete.`,
    },
};

const PILL_MAX = 6;
const TABLE_ROW_CAP = 1000;

// Mirror of dashboard_composer layout/slot rules — tiles whose slice comes
// back empty are dropped client-side and the survivors re-slotted. Wide
// charts (heatmap) always take a full-width row.
const GRID_LAYOUTS = { 1: 'single_full', 2: 'hero_side', 3: 'hero_2side', 4: 'hero_2side_full' };
const GRID_SLOTS = {
    1: ['full'],
    2: ['hero', 'side'],
    3: ['hero', 'side', 'side'],
    4: ['hero', 'side', 'side', 'full'],
};
const WIDE_CHARTS = new Set(['heatmap']);
const GRID_LAYOUTS_WIDE = { 2: 'hero_full', 3: 'hero_side_full', 4: 'hero_2side_full' };
const GRID_SLOTS_WIDE = {
    2: ['hero', 'full'],
    3: ['hero', 'side', 'full'],
    4: ['hero', 'side', 'side', 'full'],
};

/** Composer-mirroring slot assignment: wide charts last, in the full slot. */
function slotCharts(charts) {
    const n = Math.min(charts.length, 4);
    const wide = charts.filter(c => WIDE_CHARTS.has(c.chart_type));
    if (wide.length && n >= 2) {
        return {
            layout: GRID_LAYOUTS_WIDE[n],
            slots: GRID_SLOTS_WIDE[n],
            ordered: [...charts.filter(c => !WIDE_CHARTS.has(c.chart_type)), ...wide],
        };
    }
    return { layout: GRID_LAYOUTS[n], slots: GRID_SLOTS[n], ordered: charts };
}

const RANK_TOP_N = 10;            // a long ranking opens on this many bars
const RANK_MIN_CATEGORIES = 12;   // at or below this many categories it shows everything

class DashboardV2 {
    constructor() {
        const params = new URLSearchParams(window.location.search);
        // Canonical /dataset/{code} or the /dataset-v2.html?code= alias
        this.code = params.get('code')
            || decodeURIComponent((/^\/dataset\/([^/]+)\/?$/.exec(window.location.pathname) || [])[1] || '') || null;
        this.lang = params.get('lang') || localStorage.getItem('lens_lang') || 'ro';
        if (!UI_STRINGS[this.lang]) this.lang = 'ro';
        this.ui = UI_STRINGS[this.lang];
        this.metadata = null;
        this.composition = null;
        this.charts = [];       // live ECharts instances
        this.userFilters = {};  // column → label, from the compact filter row
        this.tileFilters = {};  // chart.id → {column → value}, per-tile controls
        this.userLevels = {};   // column → level_id, from the global filter row
        this._refreshTimer = null;
        this.tableData = null;  // cached raw rows for the table view
        this.tableSort = null;  // {col: idx, dir: 1|-1}
        this.tileTransforms = {};  // chart.id → 'index' | 'yoy' | 'seasonal' | null
        this.tileSwaps = {};       // chart.id → bool (x/series transposed)
        this.tileNorms = {};       // chart.id → bool (per-1000-capita)
        this.tileLogs = {};        // chart.id → bool (log scale)
        this.tileViews = {};       // chart.id → 'bars' | 'grouped' | 'stacked' | 'heatmap'
        this.tilePicks = {};       // chart.id → series value the bars view shows
        this.tileSorts = {};       // chart.id → 'ins' (INS option order) | unset (by value)
        this.tileAll = {};         // chart.id → true: a ranking shows every category, not the top 10
        this.tileYears = {};       // map chart.id → page year (period id) when not the latest
        this._players = {};        // chart.id → token of the running year player
        this._yearFollow = null;   // page year control: {labels, current, ctrls: Map id→ctrl, maps: Set id, own: Set id}
        this._natH = {};           // chart.id → estimated natural chart height (px)
        this._popRef = null;       // /reference/population cache
        try {
            this.userFilters = JSON.parse(params.get('f') || '{}');
        } catch { /* malformed ?f= — ignore */ }
        // ?place=county:cluj (from place pages): resolved to this dataset's own
        // geo value once metadata is loaded (names differ by diacritics).
        this.placeParam = params.get('place');
        try {
            this.userLevels = JSON.parse(params.get('g') || '{}');
        } catch { /* malformed ?g= — ignore */ }
        try {
            const t = JSON.parse(params.get('t') || '{}');
            for (const [id, st] of Object.entries(t)) {
                if (st.f) this.tileFilters[id] = st.f;
                if (st.x) this.tileTransforms[id] = st.x;
                if (st.s) this.tileSwaps[id] = true;
                if (st.n) this.tileNorms[id] = true;
                if (st.l) this.tileLogs[id] = true;
                if (st.v) this.tileViews[id] = st.v;
                if (st.p) this.tilePicks[id] = st.p;
                if (st.o) this.tileSorts[id] = 'ins';
                if (st.a) this.tileAll[id] = true;
                if (st.y) this.tileYears[id] = String(st.y);
            }
        } catch { /* malformed ?t= — ignore */ }
    }

    async init() {
        document.getElementById('dbv2-loader').textContent = this.ui.loading;
        if (!this.code) {
            this.showError(this.ui.missingCode);
            return;
        }
        try {
            this.metadata = await API.getDataset(this.code, { lang: this.lang });
        } catch (e) {
            // Old `X_judet` link: the dataset was folded into X_localitate (DP-07)
            const next = e.status === 404 ? await API.judetSuccessor(this.code) : null;
            if (next) { window.location.replace(API.codeSwapUrl(window.location.href, this.code, next)); return; }
            this.showError(`${this.ui.notFound(this.code)} (${e.message})`);
            return;
        }
        this.composition = preferBarViews(this.metadata.chart_config?.composition, this.metadata.dimensions);
        this.applyPlaceParam();
        this.renderHeader();
        // Correspondences load in the background — never block the dashboard
        this.loadRelated();
        if (!this.composition || !this.composition.charts?.length) {
            // Split parents have no parquet of their own — route to the
            // sub-datasets instead of dead-ending on an error.
            const suppressed = this.composition?.suppressed?.length;
            if (this.metadata.splits?.length) this.renderSplits();
            if (suppressed) {
                // Every tile's aggregate was refused by the shared policy
                // (FIX-02): say why, keep KPIs/raw table, never an empty "no config".
                document.getElementById('dbv2-loader').classList.add('hidden');
                this.renderUnavailable([]);
                this.showTable();
                API.fetch(`/datasets/${this.code}/insights`, { lang: this.lang })
                    .then(ins => this.renderInsights(ins))
                    .catch(e => console.warn('Insights unavailable:', e));
            } else if (!this.metadata.splits?.length) {
                this.showError(this.ui.noComposition);
            }
            return;
        }
        this.renderFilterRow();

        // KPIs/sentences and chart slices load in parallel
        const insightsPromise = API.fetch(`/datasets/${this.code}/insights`, { lang: this.lang })
            .then(ins => this.renderInsights(ins))
            .catch(e => {
                console.warn('Insights unavailable:', e);
                this.showNotice(this.ui.insightsError);
            });
        let replanTimer = null;
        window.addEventListener('resize', () => {
            this.charts.forEach(c => c && c.resize && c.resize());
            clearTimeout(replanTimer);
            replanTimer = setTimeout(() => this.replan(), 250);
        });

        await this.refresh();
        document.getElementById('dbv2-loader').classList.add('hidden');
        await insightsPromise;
    }

    /** Run a render job; a resize that arrives meanwhile re-plans after it. */
    async whileBusy(job) {
        this._busy = (this._busy || 0) + 1;
        try {
            return await job();
        } finally {
            if (--this._busy === 0 && this._replanPending) {
                this._replanPending = false;
                this.replan();
            }
        }
    }

    /** DP-08: rebuild the grid from the slices on screen when a new window width
     *  gives another layout plan. No data request; tile state and page year stay. */
    replan() {
        if (this._busy) { this._replanPending = true; return; }
        const alive = this._alive, slices = this._slices;
        // A height-only change (a phone's address bar) keeps the grid width.
        if (!alive?.length || this.gridWidth() === this._planWidth) return;
        const { slots, ordered } = slotCharts(alive);
        const plan = this.planLayout(ordered, slots, slices);
        this._planWidth = this.gridWidth();
        if (`${plan.areas}|${plan.cols}` === this._planKey) return;
        this._players = {};
        const expanded = this.expanded;
        return this.whileBusy(async () => {
            this.renderGrid(alive, slices);
            if (expanded) {
                document.getElementById(`dbv2-chart-${expanded}`)
                    ?.closest('.dbv2-tile')?.querySelector('.dbv2-expand')?.click();
            }
            await this.renderTiles(alive, slices);
            this.renderYearBar();
        });
    }

    showError(msg) {
        document.getElementById('dbv2-loader').classList.add('hidden');
        const el = document.getElementById('dbv2-error');
        el.textContent = msg;
        el.classList.remove('hidden');
    }

    /** Non-fatal notice (e.g. insights failed) — dismissible, page stays usable. */
    /** Evidence bundle (PA-03a) for the current selection's headline series:
     *  the same shared query as the selection card, with its raw inputs, the
     *  decision, definition and source. Refusals (too large, unavailable) are
     *  shown, never a cut file. */
    async downloadEvidence(btn) {
        const cfg = this.metadata.chart_config || {};
        const filters = this.expandedUserFilters();
        const geoCol = cfg.geo_dim;
        const picks = geoCol && Array.isArray(this.userFilters[geoCol]) ? this.userFilters[geoCol] : null;
        const groupBy = cfg.time_dim ? [cfg.time_dim, ...(picks && picks.length > 1 ? [geoCol] : [])] : null;
        btn.disabled = true;
        try {
            let blob;
            try {
                blob = await API.datasetEvidence(this.code, { filters, groupBy, lang: this.lang });
            } catch (e) {
                this.showNotice(`${this.ui.evidenceFailed}: ${e.message || e.status}`);
                return;
            }
            const a = document.createElement('a');
            a.href = URL.createObjectURL(blob);
            a.download = `${this.code}_evidence.zip`;
            document.body.appendChild(a);
            a.click();
            setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
        } finally {
            btn.disabled = false;
        }
    }

    /** Carry a place from a place page into the effective selection (PA-02b).
     *  If the dataset has no such area, say so instead of silently showing
     *  national or all-area data. */
    applyPlaceParam() {
        const m = /^(county|region|macroregion):([a-z0-9-]+)$/.exec(this.placeParam || '');
        if (!m) return;
        const geoCol = this.metadata.chart_config?.geo_dim;
        if (!geoCol) { this.showNotice(this.ui.placeMissing(m[2])); return; }
        if (this.userFilters[geoCol]) return;
        const slug = s => String(s ?? '').normalize('NFKD').replace(/[\u0300-\u036f]/g, '')
            .toLowerCase().replace(/^regiunea\s+/, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
        const dim = (this.metadata.dimensions || []).find(d => d.dim_column_name === geoCol);
        const hit = (dim?.options || []).find(o => slug(o.sdmx_value ?? o.label) === m[2] || slug(o.label) === m[2]);
        if (hit) {
            this.userFilters[geoCol] = String(hit.sdmx_value ?? hit.label);
        } else {
            this.showNotice(this.ui.placeMissing(m[2]));
        }
    }

    showNotice(msg) {
        const el = document.getElementById('dbv2-notice');
        if (!el) return;
        el.textContent = msg;
        el.classList.remove('hidden');
        el.onclick = () => el.classList.add('hidden');
    }

    /** Sub-dataset pills for split parents (no parquet of their own). */
    renderSplits() {
        document.getElementById('dbv2-loader').classList.add('hidden');
        const grid = document.getElementById('dbv2-grid');
        const pills = this.metadata.splits.map(s =>
            `<a class="dbv2-split-pill" href="/dataset-v2.html?code=${s.matrix_code}${this.lang !== 'ro' ? `&lang=${this.lang}` : ''}">
                ${s.label || s.matrix_code}
                <span class="dbv2-split-code">${s.matrix_code}</span>
            </a>`).join('');
        grid.className = 'dbv2-grid layout-single_full';
        grid.innerHTML = `<div class="dbv2-splits">
            <div class="dbv2-splits-label">${this.ui.splitParent}</div>
            <div class="dbv2-splits-row">${pills}</div>
        </div>`;
        grid.classList.remove('hidden');
    }

    // ------------------------------------------------------------------ data

    /** Any filter the user actively set (global row or tile control)? */
    hasUserFilters() {
        return Object.keys(this.userFilters).length > 0
            || Object.values(this.tileFilters).some(tf => Object.keys(tf).length);
    }

    /** Resolve a displayed name (map county, bar category) to the exact
     *  data value used in filters — via composer options, then metadata. */
    matchOptionValue(column, name) {
        const norm = s => String(s ?? '').trim();
        const pools = [];
        const fd = (this.composition.filter_dims || []).find(f => f.column === column);
        if (fd) pools.push(fd.options || []);
        for (const ch of this.composition.charts) {
            const c = (ch.controls || []).find(x => x.column === column);
            if (c) pools.push(c.options || []);
        }
        for (const pool of pools) {
            const hit = pool.find(o => norm(o.label) === name || norm(o.value) === name);
            if (hit) return hit.value;
        }
        const dim = (this.metadata.dimensions || []).find(d => d.dim_column_name === column);
        const opt = (dim?.options || []).find(o =>
            norm(o.label) === name || norm(o.sdmx_value) === name
            || norm(o.parsed?.geo_name_clean) === name);
        return opt ? (opt.sdmx_value || opt.label) : null;
    }

    /** Cross-filter: pin `column` to `value` everywhere it's a control —
     *  the global row when it lives there, otherwise on every tile that
     *  doesn't chart the column. Same value again clears the pin. */
    setCrossFilter(column, value) {
        // Remember geo clicks even when nothing filterable listens — the
        // spatial tile turns the pick into a place-profile link
        const isGeo = (this.metadata.dimensions || []).some(d =>
            d.dim_type === 'geo' && d.dim_column_name === column);
        if (isGeo) {
            this._geoPick = (this._geoPick?.value === value)
                ? null : { column, value };
        }
        const fd = (this.composition.filter_dims || []).find(f => f.column === column);
        if (fd) {
            if (this.userFilters[column] === value) delete this.userFilters[column];
            else this.userFilters[column] = value;
            this.renderFilterRow();
            this.refresh();
            return;
        }
        const targets = this.composition.charts.filter(ch =>
            !ch.data.group_by.includes(column)
            && (ch.controls || []).some(c => c.column === column));
        if (!targets.length) {
            if (isGeo) this.refresh();  // re-render tile bars → place chip
            return;
        }
        const allSet = targets.every(ch => this.tileFilters[ch.id]?.[column] === value);
        for (const ch of targets) {
            const tf = this.tileFilters[ch.id] ||= {};
            if (allSet) delete tf[column];
            else tf[column] = value;
        }
        this.refresh();
    }

    onChartClick(chart, params) {
        if (!params || params.componentType !== 'series') return;
        const column = chart.roles?.x_axis;
        if (!column || column === 'TIME_PERIOD') return;
        const name = String(params.name || '').trim();
        if (!name) return;
        const value = this.matchOptionValue(column, name);
        if (value != null) this.setCrossFilter(column, value);
    }

    refresh() { return this.whileBusy(() => this._refresh()); }

    async _refresh() {
        this._players = {};     // a rebuilt tile bar can't drive a running player
        // Selection version (PA-01c, audit A05): a response that completes after
        // a newer selection was made is dropped, so labels, URL and values agree.
        const version = this._version = (this._version || 0) + 1;
        this.syncURL();
        const slices = await this.fetchSlices();
        if (version !== this._version) return;
        this.renderSelectionKPI(version);
        // Composer-time data holes answer no question — drop those tiles and
        // re-layout around the survivors. But once the USER has filtered
        // (globally or per-tile), every tile stays visible with an explicit
        // empty message: silent disappearance reads as a bug, and the user
        // needs the tile's controls to undo the selection.
        const keepAll = this.hasUserFilters();
        const alive = this.composition.charts.filter(c => {
            const d = slices.get(c.id);
            return keepAll || (d && d.rows?.length);
        });
        this._alive = alive;
        this._slices = slices;   // kept for a re-plan on resize
        this.planYear(alive, slices);
        this.renderGrid(alive, slices);
        this.renderUnavailable(alive);
        if (alive.length) await this.renderTiles(alive, slices);
        this.renderYearBar();
        this.showTable();
    }

    /** Effective filters for one tile: composed pins ⊕ tile controls ⊕ global row. */
    tileEffectiveFilters(chart) {
        const f = { ...chart.data.filters };
        for (const [col, v] of Object.entries(this.tileFilters[chart.id] || {})) {
            f[col] = [v];
        }
        const own = this.ownGeoPicks(chart) ? chart.roles.x_axis : null;
        for (const [col, vals] of Object.entries(this.expandedUserFilters())) {
            if (col === own) continue;
            f[col] = vals;
        }
        return f;
    }

    /** DP-11: a spatial tile charts its geo dimension, so a page filter on that dimension
     *  would leave it with one mark. It keeps every area and highlights the picked ones.
     *  Returns the page picks on the tile's own geo dimension, or null. */
    ownGeoPicks(chart) {
        const col = chart.roles?.x_axis;
        if (chart.axis !== 'spatial' || !col) return null;
        const dim = (this.metadata.dimensions || []).find(d => d.dim_type === 'geo' && d.dim_column_name === col);
        const val = this.userFilters[col];
        const picks = dim && val ? (Array.isArray(val) ? val : [val]) : [];
        return picks.length ? { dim, picks } : null;
    }

    /** Dim the marks of a spatial tile that the page filter on its geo dimension leaves out. */
    highlightGeoPicks(chart, inst) {
        const own = this.ownGeoPicks(chart);
        if (!own || !inst) return;
        const key = v => String(v ?? '').trim().toLowerCase();
        const want = new Set();
        for (const pick of own.picks) {
            want.add(key(pick));
            const o = (own.dim.options || []).find(x => key(x.label) === key(pick) || key(x.sdmx_value) === key(pick));
            if (o) [o.label, o.sdmx_value, o.parsed?.geo_name_clean].forEach(v => v && want.add(key(v)));
        }
        let opt;
        try { opt = inst.getOption(); } catch { return; }
        const axes = opt.xAxis || [], yAxes = opt.yAxis || [];
        const patch = (opt.series || []).map(sr => {
            const ax = axes[sr.xAxisIndex || 0], ay = yAxes[sr.yAxisIndex || 0];
            const xc = ax?.type === 'category' ? ax.data || [] : null;
            const yc = ay?.type === 'category' ? ay.data || [] : null;
            const catName = c => (c && typeof c === 'object' ? c.value : c);
            return {
                data: (sr.data || []).map((d, i) => {
                    const obj = d && typeof d === 'object' && !Array.isArray(d) ? d : { value: d };
                    // [x, y, size] items index the category axes; plain items follow the category order.
                    const v = obj.value;
                    const c = Array.isArray(v) ? (xc ? xc[v[0]] : yc?.[v[1]]) : (xc || yc)?.[i];
                    const name = obj.name ?? catName(c);
                    if (name == null) return d;
                    const hit = want.has(key(name));
                    return { ...obj, itemStyle: { ...(obj.itemStyle || {}), opacity: hit ? 1 : 0.25,
                        ...(hit ? { borderColor: '#111827', borderWidth: 1.5 } : {}) } };
                }),
            };
        });
        inst.setOption({ series: patch });
    }

    /** User-selected filter values, with trimmed/untrimmed variants like the
     *  composer emits (metadata labels may carry indentation whitespace). */
    expandedUserFilters() {
        const out = {};
        for (const [col, lvl] of Object.entries(this.userLevels)) {
            const members = this.levelMembers(col, lvl);
            if (members) out[col] = members;
        }
        for (const [col, val] of Object.entries(this.userFilters)) {
            if (!val) continue;
            const picks = Array.isArray(val) ? val : [val];
            if (!picks.length) continue;
            out[col] = picks.flatMap(v => this._labelVariants(v));
        }
        return out;
    }

    /** A label and its trimmed form — metadata carries indentation the
     *  parquet may not, and the composer sends both spellings too. */
    _labelVariants(label) {
        const t = String(label).trim();
        return t !== String(label) ? [String(label), t] : [String(label)];
    }

    /** Data values of one grain of a dimension, from composition.dim_levels
     *  (sent once per dataset, not per tile). */
    levelMembers(column, levelId) {
        const entries = this.composition?.dim_levels?.[column];
        if (!entries) return null;
        return entries.find(l => l.level_id === levelId)?.members || null;
    }

    /** Coalesce bursts of control changes into one round of fetches —
     *  ticking five checkboxes should not fire five times four requests. */
    refreshSoon() {
        clearTimeout(this._refreshTimer);
        this._refreshTimer = setTimeout(() => this.refresh(), 250);
    }

    /** Fetch the slice of every tile (identical requests deduped), keyed by
     *  chart.id. Slices are data-grounded server-side (built from values
     *  that exist in the parquet), so an empty result is genuine. */
    async fetchSlices() {
        const inflight = new Map();
        const jobs = this.composition.charts.map(async chart => {
            const filters = this.tileEffectiveFilters(chart);
            const key = JSON.stringify([chart.data.group_by, filters]);
            if (!inflight.has(key)) {
                inflight.set(key,
                    API.getDatasetData(this.code, filters, 50000,
                                       { groupBy: chart.data.group_by })
                        .catch(e => {
                            console.error(`Slice for ${chart.id} failed:`, e);
                            return null;
                        }));
            }
            return [chart.id, await inflight.get(key)];
        });
        return new Map(await Promise.all(jobs));
    }

    // -------------------------------------------------------------------- ui

    renderHeader() {
        const m = this.metadata;
        const cfg = m.chart_config || {};
        const profile = m.profile || {};
        const timeRange = profile.time_year_min && profile.time_year_max
            ? `${profile.time_year_min}–${profile.time_year_max}` : null;

        let pathHtml = '';
        if (m.context_path?.length) {
            const codes = [];
            const crumbs = m.context_path.map(p => {
                codes.push(p.code);
                return `<a class="dash-crumb-link" href="/?cat=${codes.join(':')}">${p.name}</a>`;
            });
            pathHtml = `<div class="dash-breadcrumbs">${crumbs.join('<span class="dash-crumb-sep">›</span>')}</div>`;
        }

        const insCode = m.parent_matrix_code || m.matrix_code;
        // The dataset page's computed-by-INS+ line: the full sentence of app/services/attribution.py
        // DERIVED_LINE (site-chrome.js keeps only its first clause, for place and compare pages).
        const DATASET_DERIVED_LINE = {
            ro: 'Totalurile, clasamentele și variațiile sunt calculate de INS+ din datele INS; '
                + 'valorile din tabel sunt cele publicate de INS.',
            en: 'INS+ computes the totals, rankings and changes; the table values are those that INS publishes.',
        };
        // The static site serves dataset-v2.html without the server-rendered block: say the
        // OGL-ROU-1.0 source and computed-by-INS+ lines here (never twice).
        const srcLang = this.lang === 'en' ? 'en' : 'ro';
        const sourceHtml = document.querySelector('#dbv2-ssr .dbv2-ssr-source') ? '' :
            `<p class="dbv2-ssr-source">${insAttributionHtml(insCode, m.ultima_actualizare, srcLang)}.</p>`
            + `<p class="dbv2-ssr-source dbv2-ssr-derived">${DATASET_DERIVED_LINE[srcLang]}</p>`;
        document.getElementById('dbv2-header').innerHTML = `
            ${pathHtml}
            <div class="dash-title-row">
                <div class="dash-title">
                    ${m.matrix_name}
                    <span class="dash-code">${m.matrix_code}</span>
                </div>
                <div class="dash-download">
                    <a class="dl-btn v1-badge" href="/?code=${m.matrix_code}" title="${this.ui.v1Title}">← v1</a>
                    <a class="dl-btn" href="http://statistici.insse.ro/tempoins/index.jsp?page=tempo3&lang=${this.lang === 'en' ? 'en' : 'ro'}&ind=${insCode}" target="_blank" rel="noopener" title="${this.ui.insTitle}">INS ↗</a>
                    ${API.isStatic ? '' : `<a class="dl-btn" href="/sdmx/2.1/data/INS,${m.matrix_code}/" target="_blank" rel="noopener" title="SDMX-ML 2.1 data feed">SDMX ↗</a>`}
                    <button class="dl-btn" id="dbv2-csv-btn" title="${this.ui.tableFilterTip}">↓ CSV</button>
                    <button class="dl-btn" id="dbv2-xlsx-btn" title="${this.ui.tableFilterTip}">↓ XLSX</button>
                    <button class="dl-btn" id="dbv2-evidence-btn" title="${this.ui.evidenceTitle}">↓ ${this.ui.evidence}</button>
                    <button class="dl-btn" id="dbv2-feedback-btn" title="${this.ui.feedbackTitle}">${this.ui.feedback}</button>
                </div>
            </div>
            <div class="dash-meta">
                ${timeRange ? `<span class="meta-pill time">${timeRange}</span>` : ''}
                ${m.ultima_actualizare ? `<span class="meta-pill updated">${this.ui.updated} ${m.ultima_actualizare}</span>` : ''}
            </div>
            ${sourceHtml}
        `;
        document.title = `${m.matrix_name} — INS+ v2`;
        document.querySelector('#dbv2-ssr .dbv2-ssr-title')?.classList.add('visually-hidden');

        // Raw observations for the current filters/language (not the chart
        // sample); preflight reports the row count or the rejection.
        const dlBtn = (id, fmt) => document.getElementById(id).addEventListener('click', ev =>
            API.download(m.matrix_code, fmt, this.lang, this.expandedUserFilters(), ev.currentTarget));
        dlBtn('dbv2-csv-btn', 'csv');
        dlBtn('dbv2-xlsx-btn', 'xlsx');
        document.getElementById('dbv2-evidence-btn').addEventListener('click',
            ev => this.downloadEvidence(ev.currentTarget));
        document.getElementById('dbv2-feedback-btn').addEventListener('click', () => openFeedback({
            title: `${m.matrix_code}: `, dataset: m.matrix_code,
            selection: this.expandedUserFilters(), lang: this.lang }));
        // Theme & language toggles live in the site chrome topbar —
        // recreate the charts when the chrome flips the ECharts theme
        window.addEventListener('themechange', () => this.refresh());
    }

    // -------------------------------------------------------------- insights

    sparklineSVG(values, periods, w = 84, h = 26) {
        if (!values || values.length < 2 || periods?.length !== values.length) return '';
        const min = Math.min(...values), max = Math.max(...values);
        const span = max - min || 1;
        const pts = values.map((v, i) =>
            `${(i / (values.length - 1) * w).toFixed(1)},${(h - 2 - (v - min) / span * (h - 4)).toFixed(1)}`
        ).join(' ');
        return `<span class="dbv2-spark-wrap"><svg aria-hidden="true" class="dbv2-spark" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">
            <polyline points="${pts}" fill="none" stroke="currentColor" stroke-width="1.5"/>
        </svg><span class="chart-range"><span>${_escHtml(periods[0])}</span><span>${_escHtml(periods[periods.length-1])}</span></span></span>`;
    }

    /** Headline for the user's selection (PA-02b): the same shared /data
     *  query as the charts, grouped by time (and by place when several are
     *  selected), so "Cluj" shows Cluj's value, not the dataset total. A
     *  refused aggregation shows its reason, never a client-side sum. */
    async renderSelectionKPI(version) {
        const filters = this.expandedUserFilters();
        let host = document.getElementById('dbv2-sel-kpis');
        if (!Object.keys(filters).length) { host?.remove(); return; }
        const cfg = this.metadata.chart_config || {};
        const timeCol = cfg.time_dim;
        if (!timeCol) return;
        const geoCol = cfg.geo_dim;
        const picks = geoCol && Array.isArray(this.userFilters[geoCol]) ? this.userFilters[geoCol] : null;
        const groupBy = [timeCol, ...(picks && picks.length > 1 ? [geoCol] : [])];
        let data = null;
        try {
            data = await API.getDatasetData(this.code, filters, 5000, { groupBy });
        } catch (e) { console.warn('Selection headline failed:', e); }
        if (version !== this._version) return;
        if (!host) {
            host = document.createElement('div');
            host.id = 'dbv2-sel-kpis';
            host.className = 'dbv2-kpis dbv2-sel-kpis';
            host.setAttribute('aria-live', 'polite');
            document.getElementById('dbv2-kpis').before(host);
        }
        const label = Object.entries(this.userFilters).filter(([, v]) => v)
            .map(([, v]) => (Array.isArray(v) ? v : [v]).map(x => String(x).trim()).join(', ')).join(' · ');
        const card = (title, value, sub, derived) => `<div class="dbv2-kpi dbv2-kpi-sel"${derived ? ` title="${_escHtml(derivedTip(this.lang))}"` : ''}>
                <div class="dbv2-kpi-label">${_escHtml(title)}</div>
                <div class="dbv2-kpi-value">${value}</div>
                ${sub ? `<div class="dbv2-kpi-sub">${sub}</div>` : ''}</div>`;
        if (!data || data.unavailable) {
            host.innerHTML = card(`${this.ui.selection}: ${label}`, '—',
                _escHtml(data ? this.reasonText(data.aggregation, 'total') : this.ui.selUnavailable));
            return;
        }
        const ti = data.columns.indexOf(timeCol), gi = groupBy.length > 1 ? data.columns.indexOf(geoCol) : -1;
        const vi = data.columns.length - 1;
        const series = new Map();          // place -> Map(period -> value)
        for (const r of data.rows) {
            if (r[vi] == null) continue;
            const k = gi === -1 ? label : String(r[gi]).trim();
            if (!series.has(k)) series.set(k, new Map());
            series.get(k).set(String(r[ti]), r[vi]);
        }
        if (!series.size) { host.innerHTML = card(`${this.ui.selection}: ${label}`, '—', this.ui.noSelData); return; }
        // One period for every card: the latest period all selected places have.
        let common = null;
        for (const m of series.values()) {
            const ps = new Set(m.keys());
            common = common ? new Set([...common].filter(p => ps.has(p))) : ps;
        }
        const periods = [...(common || [])].sort();
        const latest = periods[periods.length - 1], prev = periods[periods.length - 2];
        const pct = (cfg.primary_unit_type || '') === 'percentage';
        const unit = (this.metadata.dimensions || []).find(d => d.dim_column_name === 'UNIT_MEASURE')
            ?.options?.[0]?.label?.trim() || '';
        const order = (picks || []).map(x => String(x).trim());
        const rank = n => { const i = order.indexOf(n); return i === -1 ? order.length : i; };
        host.innerHTML = [...series].sort((a, b) => rank(a[0]) - rank(b[0])).slice(0, 6).map(([name, m]) => {
            if (latest == null) return card(name, '—', this.ui.noSelData);
            const v = m.get(latest), p = prev != null ? m.get(prev) : null;
            let change = '';
            if (p != null && v != null) {
                const d = pct ? v - p : (p ? (v - p) / Math.abs(p) * 100 : null);
                if (d != null && Number.isFinite(d)) {
                    const up = d >= 0;
                    change = ` · <span class="${up ? 'dbv2-up' : 'dbv2-down'}">${up ? '▲' : '▼'} ${Math.abs(d).toFixed(1)}${pct ? ' p.p.' : '%'}</span> ${this.ui.vsPrev(prev)}`;
                }
            }
            const sub = [unit, String(latest).replace(/^Anul\s+/i, '') + (series.size > 1 ? ` (${this.ui.commonPeriod})` : '')]
                .filter(Boolean).map(_escHtml).join(' · ') + change;
            return card(series.size > 1 ? name : `${this.ui.selection}: ${name}`, formatNumber(v), sub,
                change !== '' || isComputedValue(data.aggregation));
        }).join('');
    }

    /** "annual data; quarterly data also exist" for a KPI from a mixed dataset (DP-10). */
    granularityText(prov) {
        const g = prov?.granularity;
        if (!g || !prov.granularity_omitted?.length) return '';
        const name = x => this.ui.granularity?.[x]?.name || x;
        return this.ui.granularityKpi(name(g), prov.granularity_omitted.map(name).join(', '));
    }

    renderInsights(ins) {
        if (!ins) return;
        const kpiEl = document.getElementById('dbv2-kpis');
        const cards = (ins.kpis || []).map(k => {
            let value = '', sub = '';
            if (k.key === 'latest_by_option') return this.byOptionCardHTML(k);
            if (k.key === 'latest') {
                value = `${formatNumber(k.value)}${this.sparklineSVG(k.sparkline, k.sparkline_periods)}`;
                // context = non-total pins ("Masculin") — without them the
                // number reads as the dataset-wide value, which it isn't
                sub = [k.unit, k.period, ...(k.context || [])].filter(Boolean).join(' · ');
                sub += aggBadgeHTML(k.provenance, this.lang) + scopeNoteHTML(k.provenance?.scope, this.lang);
                const caveat = sourceCaveat(k.provenance, this.lang);
                if (caveat) sub += `<div class="dbv2-kpi-caveat">${_escHtml(caveat.text)}</div>`;
                // The insight KPIs describe the whole dataset; with a selection
                // they must not read as the selected place's value (PA-02b).
                if (Object.keys(this.expandedUserFilters()).length) sub += ` · <em>${this.ui.wholeDataset}</em>`;
            } else if (k.format === 'pct') {
                const up = k.direction === 'up';
                value = `<span class="${up ? 'dbv2-up' : 'dbv2-down'}">${up ? '▲' : '▼'} ${Math.abs(k.value).toFixed(1)}%</span>`;
                sub = (k.since ? `${this.ui.since} ${k.since}` : '') + sourceCaveatHTML(k.provenance, this.lang);
            } else if (k.badge) {
                value = `<span class="dbv2-badge dbv2-badge-${k.badge}">${k.badge_label}</span>`;
            } else {
                value = k.value ?? '—';
                // fill_rate > 1 means coverage was computed against a different
                // dataset shape (e.g. split parent) — hide it rather than show 5156%
                if (k.fill_rate != null && k.fill_rate <= 1) sub = `${this.ui.fillRate}: ${Math.round(k.fill_rate * 100)}%`;
            }
            // changes and the trend badge are ours; the headline is ours when it is a sum INS did not confirm
            const derived = k.format === 'pct' || !!k.badge || (k.key === 'latest' && isComputedValue(k.provenance));
            const tip = [k.provenance && aggMethodTitle(k.provenance, this.lang),
                         k.provenance && this.granularityText(k.provenance), derived && derivedTip(this.lang)]
                .filter(Boolean).join(' · ');
            return `<div class="dbv2-kpi" ${tip ? `title="${_escHtml(tip)}"` : ''}>
                <div class="dbv2-kpi-label">${k.label}</div>
                <div class="dbv2-kpi-value">${value}</div>
                ${sub ? `<div class="dbv2-kpi-sub">${sub}</div>` : ''}
            </div>`;
        });
        // A total the policy withheld shows its reason where the card would
        // have been (never re-summed client-side). comparator_missing on the
        // change cards is routine (single period) and stays quiet.
        const keyLabel = { latest: this.ui.latest, yoy: this.ui.yoy, prev: this.ui.yoy, overall: this.ui.overall };
        const have = new Set((ins.kpis || []).map(k => k.key));
        // DP-06: the per-option card stands in for the withheld headline total
        if (have.has('latest_by_option')) have.add('latest');
        // With a selection the cards describe the whole dataset (PA-02b), so a
        // whole-dataset refusal of the headline total would sit beside the
        // "Selecția ta" card and contradict it: hide it. Without a selection
        // it explains the missing headline number and stays (AS-01 Fix 2).
        const hasSelection = Object.keys(this.expandedUserFilters()).length > 0;
        const unavail = (ins.suppressed || []).filter(x => keyLabel[x.key] && !have.has(x.key)
            && !(x.key === 'latest' && hasSelection)
            && !(x.key !== 'latest' && x.reason === 'comparator_missing'));
        const unavailCards = unavail.map(x => `<div class="dbv2-kpi dbv2-kpi-unavail" role="note">
                <div class="dbv2-kpi-label">${keyLabel[x.key]}</div>
                <div class="dbv2-kpi-reason">${_escHtml(this.reasonText(x, x.key === 'latest' ? 'total' : 'change'))}</div>
            </div>`);
        const lead = unavailCards.filter((_, i) => unavail[i].key === 'latest');
        const rest = unavailCards.filter((_, i) => unavail[i].key !== 'latest');
        if (cards.length || unavailCards.length) {
            kpiEl.innerHTML = [...lead, ...cards, ...rest].join('');
            kpiEl.classList.remove('hidden');
            kpiEl.querySelectorAll('.dbv2-byopt-item[data-value]').forEach(btn =>
                btn.addEventListener('click', () =>
                    this.setCrossFilter(btn.dataset.column, btn.dataset.value)));
        }
        const ranking = (ins.suppressed || []).find(x => x.key === 'ranking');
        if (ranking && !ins.sentences?.length) {
            const sEl = document.getElementById('dbv2-sentences');
            sEl.innerHTML = `<span class="dbv2-sentence dbv2-sentence-unavail">${_escHtml(this.reasonText(ranking, 'tile'))}</span>`;
            sEl.classList.remove('hidden');
        }

        if (ins.sentences?.length) {
            const sEl = document.getElementById('dbv2-sentences');
            sEl.innerHTML = `<span class="dbv2-sentences-label">${this.ui.brief}</span> ` +
                ins.sentences.map(s => `<span class="dbv2-sentence">${s}</span>`).join(' ');
            sEl.title = derivedTip(this.lang);
            sEl.classList.remove('hidden');
            this.renderNotables(ins.notables || [], sEl);
        }
    }

    /** DP-06: latest value per option for a dimension INS gives no total for.
     *  Items are clickable only when the page has a filter control for it. */
    byOptionCardHTML(k) {
        const items = k.items || [];
        const max = Math.max(...items.map(i => Math.abs(i.value) || 0), 0) || 1;
        const col = k.dimension;
        const clickable = (this.composition?.filter_dims || []).some(f => f.column === col)
            || (this.composition?.charts || []).some(ch => !ch.data.group_by.includes(col)
                && (ch.controls || []).some(c => c.column === col));
        const rows = items.map(i => {
            const w = Math.max(2, Math.round(Math.abs(i.value) / max * 100));
            const inner = `<span class="dbv2-byopt-label">${_escHtml(i.label)}</span>`
                + `<span class="dbv2-byopt-val">${formatNumber(i.value)}</span>`
                + `<span class="dbv2-byopt-bar" style="width:${w}%"></span>`;
            return clickable
                ? `<button type="button" class="dbv2-byopt-item" data-column="${_escHtml(col)}" data-value="${_escHtml(i.value_code)}">${inner}</button>`
                : `<div class="dbv2-byopt-item">${inner}</div>`;
        }).join('');
        const more = k.more > 0 ? `<div class="dbv2-byopt-more">${this.ui.byOptionMore(k.more)}</div>` : '';
        const sub = [k.unit, k.period].filter(Boolean).map(_escHtml).join(' · ');
        const tip = [k.provenance && aggMethodTitle(k.provenance, this.lang), derivedTip(this.lang)]   // our order
            .filter(Boolean).join(' · ');
        return `<div class="dbv2-kpi dbv2-kpi-byopt" title="${_escHtml(tip)}">
            <div class="dbv2-kpi-label">${_escHtml(k.label)}</div>
            ${sub ? `<div class="dbv2-kpi-sub">${sub}</div>` : ''}
            <div class="dbv2-byopt-list">${rows}</div>${more}
            <div class="dbv2-kpi-sub dbv2-byopt-note">${this.ui.byOptionNote}</div>
        </div>`;
    }

    /** Actionable notable-slice chips (top/bottom entity) appended to the
     *  sentence strip — clicking pins that entity across the dashboard. */
    renderNotables(notables, host) {
        for (const n of notables) {
            if (!n.column || n.value == null) continue;
            const btn = document.createElement('button');
            btn.className = 'dbv2-notable';
            const arrow = n.type === 'bottom' ? '▼' : '▲';
            btn.innerHTML = `${arrow} ${n.label}${n.amount ? ` <span class="dbv2-notable-amt">${n.amount}</span>` : ''}`;
            btn.title = (n.type === 'bottom' ? this.ui.notableBottom : this.ui.notableTop)
                + ' · ' + this.ui.crossFilterHint + ' · ' + derivedTip(this.lang);
            btn.addEventListener('click', () => this.setCrossFilter(n.column, n.value));
            host.appendChild(btn);
        }
    }

    dimLabel(col) {
        const d = (this.metadata.dimensions || []).find(x => x.dim_column_name === col);
        return d ? d.dim_label : col;
    }

    tileTitle(chart) {
        const base = this.ui.axis[chart.axis] || chart.axis;
        if (chart.axis === 'structural' || chart.axis === 'ranking') {
            const x = chart.roles?.x_axis;
            if (x && x !== 'TIME_PERIOD') return `${base}: ${this.dimLabel(x)}`;
        }
        return base;
    }

    /** Label of the earliest period in a slice (the Index base). */
    firstPeriodLabel(data, timeDim) {
        const ti = data?.columns?.indexOf(timeDim);
        if (ti == null || ti === -1 || !data.rows.length) return null;
        const first = data.rows.map(r => String(r[ti])).sort()[0];
        const lbl = data.column_labels?.[timeDim]?.[first] || first;
        return String(lbl).replace(/^Anul\s+/, '').trim();
    }

    /** Name of the one series a single-series tile shows: the option picked
     *  in its controls, so the tooltip never names the whole dataset. */
    selectedOptionName(chart) {
        const names = [];
        for (const ctrl of chart.controls || []) {
            if (ctrl.dim_type === 'time') continue;
            const cur = String(this.tileFilters[chart.id]?.[ctrl.column] ?? ctrl.default);
            const o = ctrl.options.find(x => String(x.value) === cur);
            if (o) names.push(String(o.label).trim());
        }
        return names.length ? names.join(', ') : null;
    }

    /** One-of-N picker. Up to PILL_MAX options show as pills (all choices
     *  visible); more keep the native dropdown. Same callback either way. */
    _optionPicker(options, current, title, onPick, cls = '') {
        if (options.length >= 2 && options.length <= PILL_MAX) {
            const group = document.createElement('span');
            group.className = 'dbv2-opt-pills ' + cls;
            group.setAttribute('role', 'group');
            group.setAttribute('aria-label', title);
            group.title = title;
            const btns = [];
            for (const opt of options) {
                const b = document.createElement('button');
                b.type = 'button';
                const on = String(opt.value) === String(current);
                b.className = 'dbv2-chip-btn dbv2-opt-pill' + (on ? ' active' : '');
                b.setAttribute('aria-pressed', on ? 'true' : 'false');
                b.textContent = String(opt.label).trim();
                if (opt.empty) this._markEmpty(b, true);
                b.addEventListener('click', () => {
                    btns.forEach(x => {
                        const a = x === b;
                        x.classList.toggle('active', a);
                        x.setAttribute('aria-pressed', a ? 'true' : 'false');
                    });
                    onPick(String(opt.value));
                });
                btns.push(b);
                group.appendChild(b);
            }
            return group;
        }
        const sel = document.createElement('select');
        sel.className = 'dbv2-chip-select ' + cls;
        sel.title = title;
        sel.setAttribute('aria-label', title);
        for (const opt of options) {
            const o = document.createElement('option');
            o.value = opt.value;
            o.textContent = String(opt.label).trim();
            if (opt.empty) this._markEmpty(o, true);
            sel.appendChild(o);
        }
        sel.value = current;
        sel.addEventListener('change', () => onPick(sel.value));
        return sel;
    }

    /** Periods of a period control that hold no data for this tile (composer
     *  `empty_periods`). They are true only under the tile's default selection:
     *  once the reader changes another control or filter, none is marked. */
    emptyPeriods(chart, ctrl) {
        // A global value arrives as a list of label variants; a tile value as one.
        const changed = ([col, v]) => col !== ctrl.column && [].concat(v).some(
            x => String(x).trim() !== String(chart.data.filters[col]?.[0]).trim());
        if ([this.tileFilters[chart.id], this.expandedUserFilters()]
            .some(f => Object.entries(f || {}).some(changed))) return new Set();
        return new Set((ctrl.empty_periods || []).map(String));
    }

    /** Grey a period that has no data. It stays selectable. */
    _markEmpty(el, empty) {
        el.classList.toggle('dbv2-empty-period', !!empty);
        if (empty) el.title = this.ui.noPeriodDataTip;
        else if (el.title === this.ui.noPeriodDataTip) el.removeAttribute('title');
    }

    /** Inline pickers for the tile's pinned dims (composer `controls`) —
     *  every pin the composer made is a default the user can change. */
    tileControls(chart) {
        const frag = document.createDocumentFragment();
        if (this.ownGeoPicks(chart)) {
            const note = document.createElement('span');
            note.className = 'dbv2-own-period';
            note.textContent = this.ui.geoPickNote;
            note.title = this.ui.geoPickTip;
            frag.appendChild(note);
        }
        if (this._yearFollow?.maps.has(chart.id)) {
            const note = document.createElement('span');
            note.className = 'dbv2-own-period';
            note.id = `dbv2-pnote-${chart.id}`;
            note.title = this.ui.showsPeriodTip;
            note.textContent = this.periodNoteText(chart.id);
            frag.appendChild(note);
        }
        for (const ctrl of chart.controls || []) {
            if (ctrl.dim_type === 'time' && ctrl.options.length >= 3) {
                if (this._yearFollow?.ctrls.has(chart.id)) continue;   // the page control drives it
                frag.appendChild(this.timeSlider(chart, ctrl));
                if (this._yearFollow?.own.has(chart.id)) {
                    const note = document.createElement('span');
                    note.className = 'dbv2-own-period';
                    note.textContent = this.ui.ownPeriod;
                    note.title = this.ui.ownPeriodTip;
                    frag.appendChild(note);
                }
                continue;
            }
            const current = () => String(this.tileFilters[chart.id]?.[ctrl.column] ?? ctrl.default);
            const empty = ctrl.dim_type === 'time' ? this.emptyPeriods(chart, ctrl) : null;
            const options = !empty?.size ? ctrl.options : ctrl.options.map(o => empty.has(String(o.value))
                ? { ...o, empty: true, label: `${String(o.label).trim()} · ${this.ui.noPeriodData}` } : o);
            frag.appendChild(this._optionPicker(options, current(), ctrl.label || ctrl.column, v => {
                const tf = this.tileFilters[chart.id] ||= {};
                if (v === String(ctrl.default)) delete tf[ctrl.column];
                else tf[ctrl.column] = v;
                this.refresh();
            }));
        }
        this.tileTransformChips(chart, frag);
        this.tilePerspectiveChips(chart, frag);
        this.tileViewChips(chart, frag);
        return frag;
    }

    /** Year slider with play for a tile pinned to one period. Options come
     *  newest-first from the composer; the slider runs oldest → newest. */
    timeSlider(chart, ctrl) {
        const opts = [...ctrl.options].reverse();
        const values = opts.map(o => String(o.value));
        const current = () => String(this.tileFilters[chart.id]?.[ctrl.column] ?? ctrl.default);
        const wrap = document.createElement('span');
        wrap.className = 'dbv2-time-slider';
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'dbv2-chip-btn dbv2-play';
        const range = document.createElement('input');
        range.type = 'range';
        range.min = 0;
        range.max = values.length - 1;
        range.step = 1;
        range.value = Math.max(0, values.indexOf(current()));
        range.setAttribute('aria-label', ctrl.label || ctrl.column);
        const out = document.createElement('output');
        const show = i => {
            const empty = this.emptyPeriods(chart, ctrl).has(values[i]);
            out.textContent = opts[i].label.replace(/^Anul\s+/i, '')
                + (empty ? ` · ${this.ui.noPeriodData}` : '');
            this._markEmpty(out, empty);
        };
        show(+range.value);
        const syncBtn = () => {
            const on = !!this._players[chart.id];
            btn.textContent = on ? '❚❚' : '▶';
            btn.title = on ? this.ui.pause : this.ui.play;
            btn.setAttribute('aria-label', btn.title);
            btn.setAttribute('aria-pressed', on ? 'true' : 'false');
        };
        const setYear = async i => {
            const tf = this.tileFilters[chart.id] ||= {};
            if (values[i] === String(ctrl.default)) delete tf[ctrl.column];
            else tf[ctrl.column] = values[i];
            range.value = i;
            show(i);
            await this.refreshTile(chart);
        };
        range.addEventListener('input', () => show(+range.value));
        range.addEventListener('change', () => { this.stopPlayer(chart.id); syncBtn(); setYear(+range.value); });
        btn.addEventListener('click', async () => {
            if (this._players[chart.id]) { this.stopPlayer(chart.id); syncBtn(); return; }
            const token = this._players[chart.id] = {};
            syncBtn();
            let i = +range.value >= values.length - 1 ? 0 : +range.value + 1;
            while (this._players[chart.id] === token && i < values.length) {
                await setYear(i++);
                await new Promise(r => setTimeout(r, 900));
            }
            if (this._players[chart.id] === token) delete this._players[chart.id];
            syncBtn();
        });
        syncBtn();
        wrap.append(btn, range, out);
        return wrap;
    }

    stopPlayer(id) { delete this._players[id]; }

    /** Re-render one tile after a tile-local change (year slider): the other
     *  tiles and the layout stay as they are. */
    refreshTile(chart) { return this.whileBusy(() => this._refreshTile(chart)); }

    async _refreshTile(chart) {
        this.syncURL();
        const version = this._version || 0;
        const seq = this._tileSeq ||= {};
        const mine = seq[chart.id] = (seq[chart.id] || 0) + 1;
        const data = await API.getDatasetData(this.code, this.tileEffectiveFilters(chart), 50000,
            { groupBy: chart.data.group_by }).catch(e => {
            console.error(`Slice for ${chart.id} failed:`, e);
            return null;
        });
        // A newer slider position, or a full refresh, owns this tile now.
        if (seq[chart.id] !== mine || (this._version || 0) !== version) return;
        this._slices?.set(chart.id, data);
        const container = document.getElementById(`dbv2-chart-${chart.id}`);
        if (!container) return;
        const i = this.charts.findIndex(c => c.getDom?.() === container);
        if (i !== -1) {
            try { this.charts[i].dispose(); } catch { /* gone */ }
            this.charts.splice(i, 1);
        }
        container.parentNode.querySelector('.dbv2-tile-bar')
            ?.querySelectorAll('.dbv2-coverage, .agg-badge')
            .forEach(el => el.remove());
        await this.renderTiles([chart], new Map([[chart.id, data]]));
    }

    /** A time × category tile with views (lines / stacked / heatmap). */
    isTemporalViewTile(chart) {
        return !!(chart._temporalViews || chart.views?.includes('lines'));
    }

    /** The chart type a tile is drawn as, after its view. */
    tileShownType(chart) {
        const v = this.tileView(chart);
        if (v && this.isTemporalViewTile(chart)) {
            return { bars: 'bar_vertical', grouped: 'bar_vertical', lines: 'line', heatmap: 'heatmap',
                     stacked: chart.chart_type === 'area_stacked' ? 'area_stacked' : 'stacked_bar' }[v]
                || chart.chart_type;
        }
        return chart.chart_type;
    }

    /** The view a category × category tile shows (composer `views`), or null. */
    tileView(chart) {
        if (!chart.views?.length) return null;
        const v = this.tileViews[chart.id];
        return chart.views.includes(v) ? v : (chart.default_view || chart.views[0]);
    }

    /** Bars / grouped / stacked / heatmap: the same slice, drawn another way.
     *  The composer lists only the views that are honest for the data —
     *  no stacking of rates or overlapping categories. */
    tileViewChips(chart, frag) {
        const current = this.tileView(chart);
        if (!current || chart.views.length < 2) return;
        const group = document.createElement('span');
        group.className = 'dbv2-view-group';
        group.setAttribute('role', 'group');
        group.title = this.ui.viewTooltip;
        for (const v of chart.views) {
            this._chipBtn(group, this.ui.views[v] || v, this.ui.viewTooltip, v === current, () => {
                if (v === current) return;
                if (v === chart.default_view) delete this.tileViews[chart.id];
                else this.tileViews[chart.id] = v;
                this.refresh();
            });
        }
        frag.appendChild(group);
        // Sorting orders category bars; years keep their order.
        if (current !== 'heatmap' && !this.isTemporalViewTile(chart)) {
            const sorted = this.tileSorts[chart.id] !== 'ins';
            this._chipBtn(frag, this.ui.sortValue, this.ui.sortTooltip, sorted, () => {
                if (sorted) this.tileSorts[chart.id] = 'ins';
                else delete this.tileSorts[chart.id];
                this.refresh();
            });
        }
    }

    /** Select for the series value the bars view shows, built from the slice
     *  itself (INS option order, totals excluded) so every option has data. */
    tilePickSelect(chart, seriesCol, values, current, bar) {
        bar.querySelector('.dbv2-pick')?.remove();
        if (values.length < 2) return;
        const sel = this._optionPicker(values.map(v => ({ value: v, label: v })), current,
            this.ui.pickTooltip, v => {
                if (v === values[0]) delete this.tilePicks[chart.id];
                else this.tilePicks[chart.id] = v;
                this.refresh();
            }, 'dbv2-pick');
        const anchor = bar.querySelector('.dbv2-tile-type');
        bar.insertBefore(sel, bar.querySelector('.dbv2-view-group') || anchor);
    }

    /** Blow one tile up to full width and height. A 103-bar pyramid or a
     *  40-series heatmap is unreadable in a 200px side slot, and the grain
     *  switcher makes that easy to hit on purpose. */
    /** What the tile actually shows, when the server had to narrow the slice.
     *  Staying silent lets a windowed chart pass for the whole series — the
     *  viewer sees a line starting in 2011 and has no way to know the dataset
     *  goes back to 1992. */
    coverageNote(data) {
        if (data?.per_capita_dropped) {
            const el = document.createElement('span');
            el.className = 'dbv2-coverage';
            el.textContent = this.ui.perCapitaDropped(data.per_capita_dropped);
            el.title = this.ui.perCapitaDroppedTip;
            return el;
        }
        if (!data || (!data.time_windowed && !data.truncated)) return null;
        // Read the time column off the slice itself: a tile whose group_by
        // omits time still gets narrowed server-side, and asking the chart's
        // roles for a column that is not in the response yields "0 periods".
        const timeDim = (this.metadata.dimensions || []).find(
            d => d.dim_type === 'time' && data.columns.includes(d.dim_column_name)
        )?.dim_column_name || (data.columns.includes('TIME_PERIOD') ? 'TIME_PERIOD' : null);
        const idx = timeDim ? data.columns.indexOf(timeDim) : -1;
        let span = null, n = 0;
        if (idx !== -1) {
            const periods = [...new Set(data.rows.map(r => String(r[idx])))].sort();
            n = periods.length;
            if (n) span = n > 1 ? `${periods[0]}–${periods[n - 1]}` : periods[0];
        }
        const tips = [];
        if (data.time_windowed) tips.push(n ? this.ui.windowedTip(n) : this.ui.windowedTipAny);
        if (data.truncated) tips.push(this.ui.truncatedTip);
        if (data.partial_period_dropped) tips.push(this.ui.droppedTip(data.partial_period_dropped));
        const el = document.createElement('span');
        el.className = 'dbv2-coverage';
        el.textContent = span || this.ui.partial;
        el.title = tips.join(' ');
        return el;
    }

    expandBtn(chart, tile) {
        const btn = document.createElement('button');
        btn.className = 'dbv2-expand';
        btn.type = 'button';
        const sync = () => {
            const on = tile.classList.contains('expanded');
            btn.textContent = on ? '\u2715' : '\u2922';
            btn.title = on ? this.ui.collapse : this.ui.expand;
            btn.setAttribute('aria-label', btn.title);
            btn.setAttribute('aria-expanded', on ? 'true' : 'false');
        };
        btn.addEventListener('click', () => {
            const on = tile.classList.toggle('expanded');
            this.expanded = on ? chart.id : null;
            sync();
            // The container changed size under ECharts; it cannot know.
            const inst = this.charts.find(c => c.getDom() === tile.querySelector('.dbv2-tile-chart'));
            requestAnimationFrame(() => inst?.resize());
        });
        sync();
        return btn;
    }

    _chipBtn(frag, label, tip, active, onClick) {
        const btn = document.createElement('button');
        btn.className = 'dbv2-chip-btn' + (active ? ' active' : '');
        btn.textContent = label;
        btn.title = tip;
        btn.setAttribute('aria-pressed', active ? 'true' : 'false');
        btn.addEventListener('click', onClick);
        frag.appendChild(btn);
    }

    /** Index / Δ% / Sezonier toggle chips — temporal line/area tiles only. */
    tileTransformChips(chart, frag) {
        const timeOnX = chart.axis === 'temporal'
            && chart.data.group_by.includes(chart.roles?.x_axis)
            && (this.metadata.dimensions || []).some(d =>
                d.dim_type === 'time' && d.dim_column_name === chart.roles.x_axis);
        if (!timeOnX || !['line', 'area_stacked', 'bar_vertical'].includes(this.tileShownType(chart))) return;
        const modes = [['index', 'Index', this.ui.indexTooltip],
                       ['yoy', 'Δ%', this.ui.yoyTooltip]];
        // Seasonal overlay only makes sense for sub-annual series
        const gran = this.metadata.profile?.time_granularity;
        if ((gran === 'monthly' || gran === 'quarterly') && chart.data.group_by.length === 1) {
            modes.push(['seasonal', this.ui.seasonal, this.ui.seasonalTooltip]);
        }
        for (const [mode, label, tip] of modes) {
            this._chipBtn(frag, label, tip, this.tileTransforms[chart.id] === mode, () => {
                this.tileTransforms[chart.id] =
                    this.tileTransforms[chart.id] === mode ? null : mode;
                this.refresh();
            });
        }
    }

    /** Perspective chips: transpose (structural), ‰ per-capita (geo counts),
     *  log scale (right-skewed distributions). */
    tilePerspectiveChips(chart, frag) {
        const sig = this.metadata.chart_config?.dataset_signature || {};
        const roles = chart.roles || {};

        // Transpose: both axes categorical → swapping asks the mirror question
        // (a time × category tile has its own views instead)
        if (['grouped_bar', 'stacked_bar', 'heatmap', 'bubble'].includes(chart.chart_type)
                && roles.x_axis && roles.series && !this.isTemporalViewTile(chart)) {
            this._chipBtn(frag, this.ui.transpose, this.ui.transposeTooltip,
                !!this.tileSwaps[chart.id], () => {
                    this.tileSwaps[chart.id] = !this.tileSwaps[chart.id];
                    this.refresh();
                });
        }

        // Per-capita: absolute counts over geo areas
        const geoOnX = (this.metadata.dimensions || []).some(d =>
            d.dim_type === 'geo' && d.dim_column_name === roles.x_axis);
        if (geoOnX && this.metadata.chart_config?.primary_unit_type === 'count') {
            this._chipBtn(frag, this.ui.perCapita, this.ui.perCapitaTooltip,
                !!this.tileNorms[chart.id], () => {
                    this.tileNorms[chart.id] = !this.tileNorms[chart.id];
                    this.refresh();
                });
        }

        // Log scale: dominant categories flatten everything else
        if (sig.distribution === 'right_skewed'
                && ['line', 'horizontal_bar', 'bar_vertical'].includes(chart.chart_type)) {
            this._chipBtn(frag, this.ui.logScale, this.ui.logTooltip,
                !!this.tileLogs[chart.id], () => {
                    this.tileLogs[chart.id] = !this.tileLogs[chart.id];
                    this.refresh();
                });
        }
    }

    /** Dimension type of a column (refines the translated reason). */
    dimType(col) {
        return (this.metadata.dimensions || []).find(d => d.dim_column_name === col)?.dim_type || null;
    }

    reasonText(src, kind = 'total') {
        const col = src?.column || src?.blocking_dimension;
        return aggReasonText(src, this.lang, { kind, dimType: this.dimType(col) });
    }

    /** Tiles the composer withheld (composition.suppressed): a short reason
     *  where each chart would have been, never a silently smaller dashboard. */
    renderUnavailable(alive) {
        let host = document.getElementById('dbv2-unavail');
        if (!host) {
            host = document.createElement('section');
            host.id = 'dbv2-unavail';
            host.className = 'dbv2-unavail';
            const grid = document.getElementById('dbv2-grid');
            (document.getElementById('dbv2-grid-section') || grid).insertAdjacentElement('afterend', host);
        }
        const shown = new Set((alive || []).map(c => c.id));
        const items = (this.composition?.suppressed || []).filter(x => !shown.has(x.id));
        if (!items.length) {
            host.innerHTML = '';
            host.classList.add('hidden');
            return;
        }
        host.innerHTML = items.map(x => {
            const title = this.ui.axis[x.axis] || x.axis || x.id;
            return `<div class="dbv2-unavail-tile" role="note" aria-label="${this.ui.unavailAria}: ${_escHtml(title)}">
                <span class="dbv2-unavail-title">${_escHtml(title)}</span>
                <span class="dbv2-unavail-reason">${_escHtml(this.reasonText(x, 'tile'))}</span>
            </div>`;
        }).join('') + `<div class="dbv2-unavail-note">${this.ui.unavailNote}</div>`;
        host.classList.remove('hidden');
    }

    /** Badge for a live slice (reflects the user's filters, unlike the
     *  composition-time decision). */
    /** The tile keeps one periodicity of a mixed time dim; name it and list what was left out. */
    granularityBadgeHTML(chart) {
        const g = chart?.granularity;
        if (!g) return '';
        const names = this.ui.granularity || {};
        const omitted = (chart.granularity_omitted || []).map(o => (names[o] || {}).name || o);
        const label = (names[g] || {}).only || g;
        const tip = omitted.length ? this.ui.granularityTip(omitted.join(', ')) : '';
        return `<span class="agg-badge agg-badge-granularity" title="${_escHtml(tip)}">${_escHtml(label)}</span>`;
    }

    /** The tile draws non-overlapping groups only (DP-10); name what was left out.
     *  Silent once the reader's own selection replaces the composed one. */
    bandSetBadgeHTML(chart) {
        const b = chart?.band_set;
        if (!b || this.tileFilters[chart.id]?.[b.column] || this.expandedUserFilters()[b.column]) return '';
        const tip = this.ui.bandSetTip(b.omitted.join(', '));
        return `<span class="agg-badge agg-badge-bands" title="${_escHtml(tip)}">${_escHtml(this.ui.bandSet)}</span>`;
    }

    sliceBadge(data, chart) {
        // Mixed grains stay on the axis when the dim has no verified level (C06): say so.
        const mixed = (data?.aggregation?.warnings || []).some(w => w.code === 'mixed_grain_on_axis')
            ? `<span class="agg-badge agg-badge-mixed" title="${_escHtml(this.ui.mixedGrainTip)}">${_escHtml(this.ui.mixedGrain)}</span>` : '';
        const html = aggBadgeHTML(data?.aggregation, this.lang) + scopeNoteHTML(data?.scope, this.lang) + mixed
            + sourceCaveatHTML(data?.aggregation, this.lang)
            + this.granularityBadgeHTML(chart) + this.bandSetBadgeHTML(chart);
        if (!html) return null;
        const tmp = document.createElement('template');
        tmp.innerHTML = html;
        return tmp.content;
    }

    /** (Re)build the tile grid for the given charts. Called on every
     *  refresh — filter changes can empty or revive individual slices. */
    renderGrid(activeCharts, slices = new Map()) {
        this._gridGen = (this._gridGen || 0) + 1;
        this._planKey = null;
        this._planWidth = this.gridWidth();
        this.charts.forEach(c => { try { c.dispose(); } catch { /* gone */ } });
        this.charts = [];
        this._natH = {};
        const grid = document.getElementById('dbv2-grid');
        grid.innerHTML = '';
        grid.style.removeProperty('--dbv2-areas');
        grid.style.removeProperty('--dbv2-cols');
        if (!activeCharts.length) {
            grid.className = 'dbv2-grid layout-single_full';
            grid.innerHTML = `<div class="dbv2-empty">${this.ui.noDataGrid}</div>`;
            grid.classList.remove('hidden');
            return;
        }
        const { layout, slots, ordered } = slotCharts(activeCharts);
        const plan = this.planLayout(ordered, slots, slices);
        this._planKey = `${plan.areas}|${plan.cols}`;
        grid.className = `dbv2-grid layout-${layout} layout-dyn`;
        grid.style.setProperty('--dbv2-areas', plan.areas);
        grid.style.setProperty('--dbv2-cols', plan.cols);
        for (const { chart, slot, area, height } of plan.items) {
            this._natH[chart.id] = height;
            const tile = document.createElement('div');
            tile.className = `dbv2-tile dbv2-slot-${slot}`;
            tile.style.gridArea = area;
            tile.innerHTML = `
                <div class="dbv2-tile-bar">
                    <span class="dbv2-tile-title">${this.tileTitle(chart)}</span>
                    <span class="dbv2-tile-type" data-chart-type="${chart.chart_type}">${chartTypeLabel(chart.chart_type, this.lang)}</span>
                </div>
                <div class="dbv2-tile-chart" id="dbv2-chart-${chart.id}"></div>
            `;
            const bar = tile.querySelector('.dbv2-tile-bar');
            bar.insertBefore(this.tileControls(chart), bar.querySelector('.dbv2-tile-type'));
            this.placeChip(chart, bar);
            bar.appendChild(this.expandBtn(chart, tile));
            grid.appendChild(tile);
        }
        grid.classList.remove('hidden');
    }

    /** Number of non-total categories of a plain ranking tile (one category
     *  axis, no series, not a mixed breakdown); 0 for any other tile. */
    rankingCount(chart, data) {
        const x = chart.roles?.x_axis;
        if (chart.axis !== 'ranking' || chart.views?.length || chart.roles?.series || !x || !data?.rows?.length) return 0;
        const xi = data.columns.indexOf(x);
        if (xi === -1) return 0;
        const labelOf = id => String(data.column_labels?.[x]?.[String(id)] || id);
        const ids = orderedDimValues(data.rows, xi, x, this.metadata);
        if (isMixedBreakdown(ids, labelOf)) return 0;
        return ids.filter(id => !isTotalLabel(labelOf(id))).length;
    }

    /** Natural height (px) of a tile's chart area, from the size of its
     *  content, before it renders. `width` is the tile's width. */
    estimateChartHeight(chart, data, width, slot) {
        const fallback = { hero: 420, full: 380, side: 240 }[slot] || 320;
        if (!data?.rows?.length) return fallback;
        const cols = data.columns;
        const distinct = col => {
            const i = cols.indexOf(col);
            return i === -1 ? 0 : new Set(data.rows.map(r => r[i])).size;
        };
        const type = this.tileShownType(chart);
        if (type === 'horizontal_bar') {
            let n = distinct(chart.roles?.x_axis);
            if (!n) return fallback;
            if (!this.tileAll[chart.id] && this.rankingCount(chart, data) > RANK_MIN_CATEGORIES) n = Math.min(n, RANK_TOP_N);
            return Math.max(200, Math.min(2600, n * (chart.views?.length ? 22 : 16) + 90));
        }
        if (type === 'small_multiples') {
            const panels = this.smallMultiplePanels(chart, data);
            if (!panels) return fallback;
            const rows = Math.ceil(panels / smallMultiplesCols(width, panels));
            return Math.max(200, rows * SMALL_MULTIPLES_ROW_PX + 20);
        }
        if (type === 'choropleth') {
            // Romania is about 1.45 : 1; add the legend and a margin. Without
            // a page year control the map keeps its own timeline strip.
            const ownTimeline = this._yearFollow?.maps.has(chart.id) ? 0 : 50;
            return Math.round(Math.max(260, Math.min(640, width / 1.45)) + 20 + ownTimeline);
        }
        return fallback;
    }

    /** Panels a small-multiples tile draws: facet values, Total left out, at most 16. */
    smallMultiplePanels(chart, data) {
        if (chart.chart_type !== 'small_multiples' || !data?.rows?.length) return 0;
        const fi = data.columns.indexOf(chart.roles?.facet);
        if (fi === -1) return 0;
        const labels = data.column_labels?.[chart.roles.facet] || {};
        const n = new Set(data.rows
            .filter(r => !isTotalLabel(labels[String(r[fi])] || String(r[fi])))
            .map(r => r[fi])).size;
        return Math.min(SMALL_MULTIPLES_MAX_PANELS, n);
    }

    gridWidth() {
        const host = document.getElementById('dbv2-grid');
        return Math.max(320, host.parentNode?.clientWidth || host.clientWidth || 1200);
    }

    /** Which tile goes where, decided from the content size (DP-05). The
     *  composer's slot order stays; the frontend moves tiles to full-width
     *  rows and returns the CSS areas, the tile areas and the heights. */
    planLayout(ordered, slots, slices) {
        const W = this.gridWidth();
        const items = ordered.map((chart, i) => ({
            chart, slot: slots[i], data: slices.get(chart.id),
            panels: this.smallMultiplePanels(chart, slices.get(chart.id)),
        }));
        const single = items.length === 1;
        const hero = items.find(t => t.slot === 'hero') || null;
        // Rule 1: many small multiples take a full-width row.
        for (const t of items) if (t.slot === 'side' && t.panels > 6) t.slot = 'full';
        const heroWide = !!hero && hero.panels > 6;
        // Rule 2: a side tile much taller than the hero goes under it.
        if (hero && !heroWide) {
            const hh = this.estimateChartHeight(hero.chart, hero.data, W * 0.58, 'hero');
            for (const t of items) {
                if (t.slot === 'side'
                    && this.estimateChartHeight(t.chart, t.data, W * 0.38, 'side') > 1.5 * hh) t.slot = 'full';
            }
        }
        const sides = items.filter(t => t.slot === 'side');
        const fulls = items.filter(t => t.slot === 'full');
        const rows = [];
        let cols = 'minmax(0, 1fr)';
        let widthOf = () => W;
        let twoCols = false;
        if (single) {
            fulls[0].area = 'full';
            rows.push(['full']);
        } else {
            sides.forEach((t, i) => { t.area = `side${i + 1}`; });
            if (hero) hero.area = 'hero';
            if (hero && heroWide) {
                rows.push(['hero', 'hero']);
                if (sides.length === 1) rows.push(['side1', 'side1']);
                else if (sides.length === 2) rows.push(['side1', 'side2']);
                cols = 'minmax(0, 1fr) minmax(0, 1fr)';
                twoCols = true;
                widthOf = t => (t.slot === 'full' || t.area === 'hero' || sides.length === 1) ? W : W / 2;
            } else if (hero && sides.length) {
                sides.forEach(t => rows.push(['hero', t.area]));
                cols = 'minmax(0, 3fr) minmax(0, 2fr)';
                twoCols = true;
                widthOf = t => (t.slot === 'full' ? W : t.area === 'hero' ? W * 0.6 : W * 0.4);
            } else if (hero) {
                rows.push(['hero']);
            }
            fulls.forEach((t, i) => {
                t.area = t.slot === 'full' && !t.area ? `full${i + 1}` : t.area;
                rows.push(twoCols ? [t.area, t.area] : [t.area]);
            });
        }
        const planned = [...(hero ? [hero] : []), ...sides, ...fulls];
        for (const t of planned) t.height = this.estimateChartHeight(t.chart, t.data, widthOf(t) - 24, t.slot);
        return {
            items: planned,
            areas: rows.map(r => `"${r.join(' ')}"`).join(' '),
            cols,
        };
    }

    // ---------------------------------------------------- page year control

    /** Decide which tiles the page-level year control drives (DP-05): the
     *  tiles pinned to one period (their time control) and the maps (their
     *  periods). The largest group that shares one list of periods follows;
     *  a tile with other periods keeps its own control and says so. */
    planYear(alive, slices) {
        this._yearFollow = null;
        const norm = l => String(l).replace(/^Anul\s+/i, '').trim();
        const drivers = [];
        for (const chart of alive) {
            const ctrl = (chart.controls || []).find(c => c.dim_type === 'time' && c.options.length >= 3);
            if (ctrl) {
                drivers.push({ chart, ctrl, labels: [...ctrl.options].reverse().map(o => String(o.value)),
                               shown: [...ctrl.options].reverse().map(o => norm(o.label)) });
            } else if (chart.chart_type === 'choropleth') {
                const years = this.sliceYears(chart, slices.get(chart.id));
                if (years && years.length > 1) {
                    drivers.push({ chart, map: true, labels: years.map(y => y.id), shown: years.map(y => norm(y.label)) });
                }
            }
        }
        const ctrlDrivers = drivers.filter(d => d.ctrl);
        let base = null, shown = null;
        if (ctrlDrivers.length) {
            const groups = new Map();
            for (const d of ctrlDrivers) {
                const k = d.labels.join('|');
                groups.set(k, [...(groups.get(k) || []), d]);
            }
            const top = [...groups.values()].sort((a, b) => b.length - a.length)[0][0];
            base = top.labels; shown = top.shown;
        } else if (drivers.length) {
            const top = drivers.reduce((a, d) => (d.labels.length > a.labels.length ? d : a), drivers[0]);
            base = top.labels; shown = top.shown;
        }
        if (!base || base.length < 2) return;
        const key = base.join('|');
        const baseSet = new Set(base);
        const all = { labels: base, shown };
        const currentOf = d => {
            const cur = String(this.tileFilters[d.chart.id]?.[d.ctrl.column] ?? d.ctrl.default);
            const o = d.ctrl.options.find(x => String(x.value) === cur);
            return o ? String(o.value) : null;
        };
        // The first period-pinned tile on the shared list sets the starting year.
        const firstCtrl = ctrlDrivers.find(d => d.labels.join('|') === key);
        // Else a map's year from the URL (`t[id].y`, DP-08), else the latest period.
        const urlYear = drivers.filter(d => d.map).map(d => this.tileYears[d.chart.id])
            .find(y => baseSet.has(y));
        const current = (firstCtrl && currentOf(firstCtrl)) || urlYear || base[base.length - 1];
        const defaultId = firstCtrl ? String(firstCtrl.ctrl.default) : base[base.length - 1];
        const ctrls = new Map(), maps = new Map(), own = new Set();
        for (const d of drivers) {
            if (d.ctrl) {
                // A tile on another year than the page (its slice is already fetched) keeps its own control.
                if (d.labels.join('|') === key && currentOf(d) === current) ctrls.set(d.chart.id, d.ctrl);
                else own.add(d.chart.id);
            } else if (d.labels.every(l => baseSet.has(l))) maps.set(d.chart.id, d.labels);
        }
        if (!ctrls.size && !maps.size) return;
        // DP-11: a list that mixes grains (years and months, SOM101E) puts one grain on the bar,
        // the grain of the starting period. A tile without that grain shows the matching period.
        const grains = [...new Set(base.map(l => this.periodGrain(l)))];
        this._yearFollow = { all, grains, current, defaultId, ctrls, maps, own };
        this.setYearGrain(this.periodGrain(current));
    }

    /** Period id -> {label, year, grain} from the time dimension (DP-11). */
    periodInfo(id) {
        if (!this._periods) {
            this._periods = new Map();
            const t = (this.metadata.dimensions || []).find(d => d.dim_type === 'time');
            for (const o of t?.options || []) {
                const p = o.parsed || {};
                this._periods.set(String(o.sdmx_value ?? o.nom_item_id), {
                    label: String(o.label).trim(), year: p.year ?? null,
                    grain: p.month ? 'monthly' : p.quarter ? 'quarterly' : 'annual' });
            }
        }
        return this._periods.get(String(id)) || null;
    }

    periodGrain(id) {
        return this.periodInfo(id)?.grain || 'annual';
    }

    /** Put one grain of the shared periods on the page bar, and move the current
     *  period to the same year in that grain. */
    setYearGrain(grain) {
        const yf = this._yearFollow;
        const idx = yf.all.labels.map((l, i) => i).filter(i => this.periodGrain(yf.all.labels[i]) === grain);
        yf.grain = grain;
        yf.labels = idx.map(i => yf.all.labels[i]);
        yf.shown = idx.map(i => yf.all.shown[i]);
        if (!yf.labels.includes(yf.current)) {
            yf.current = this.periodFor(yf.current, yf.labels) || yf.labels[yf.labels.length - 1];
        }
    }

    /** The period a tile with periods `have` (oldest first) draws for page period `id`:
     *  the same period; else, for a month or a quarter, its year; else, for a year, the
     *  latest month or quarter of that year. Null when the tile has nothing in that year. */
    periodFor(id, have) {
        if (have.includes(id)) return id;
        const year = this.periodInfo(id)?.year;
        if (year == null) return null;
        const same = have.filter(h => this.periodInfo(h)?.year === year);
        if (!same.length) return null;
        if (this.periodGrain(id) !== 'annual') {
            const annual = same.find(h => this.periodGrain(h) === 'annual');
            if (annual) return annual;
        }
        return [...same].sort().pop();
    }

    /** "shows the year 2021" next to a followed map that draws another period than the bar. */
    periodNoteText(id) {
        const yf = this._yearFollow;
        const have = yf?.maps.get(id);
        if (!have) return '';
        const pid = this.periodFor(yf.current, have);
        if (!pid || pid === yf.current) return '';
        const info = this.periodInfo(pid);
        return info?.grain === 'annual' ? this.ui.showsYear(info.year) : this.ui.showsPeriod(info?.label || pid);
    }

    /** Periods {id, label} (oldest first) in a tile slice, or null without a time column. */
    sliceYears(chart, data) {
        const timeDim = (this.metadata.dimensions || []).find(
            d => d.dim_type === 'time' && chart.data.group_by.includes(d.dim_column_name))?.dim_column_name;
        const ti = timeDim && data?.columns ? data.columns.indexOf(timeDim) : -1;
        if (ti === -1 || !data.rows?.length) return null;
        const labels = data.column_labels?.[timeDim] || {};
        return uniqueValues(data.rows, ti).map(id => ({ id: String(id), label: String(labels[String(id)] || id) }));
    }

    chartInstance(id) {
        return this.charts.find(c => c.getDom?.()?.id === `dbv2-chart-${id}`);
    }

    /** The sticky year control at the top of the grid: slider, play and the
     *  year drawn large. Hidden when no tile follows it. */
    renderYearBar() {
        const bar = document.getElementById('dbv2-yearbar');
        if (!bar) return;
        bar.innerHTML = '';
        const yf = this._yearFollow;
        if (!yf) { bar.classList.add('hidden'); return; }
        const labels = yf.labels;
        const shownOf = i => yf.shown[i];
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'dbv2-chip-btn dbv2-play';
        const out = document.createElement('output');
        out.className = 'dbv2-yearbar-year';
        const range = document.createElement('input');
        range.type = 'range';
        range.min = 0;
        range.max = labels.length - 1;
        range.step = 1;
        range.value = Math.max(0, labels.indexOf(yf.current));
        range.setAttribute('aria-label', this.ui.yearBarLabel);
        const gap = document.createElement('span');
        gap.className = 'dbv2-yearbar-gap';
        // Mark a year the followed tiles cannot show under their default selection.
        const show = i => {
            out.textContent = shownOf(i);
            let n = 0;
            for (const [id, ctrl] of yf.ctrls) {
                const chart = this.composition.charts.find(c => c.id === id);
                if (chart && this.emptyPeriods(chart, ctrl).has(labels[i])) n++;
            }
            const all = n > 0 && n === yf.ctrls.size + yf.maps.size;
            this._markEmpty(out, all);
            gap.textContent = !n ? '' : all ? this.ui.noPeriodData : this.ui.noPeriodDataSome(n);
            if (n) gap.title = this.ui.noPeriodDataTip;
            else gap.removeAttribute('title');
        };
        show(+range.value);
        const note = document.createElement('span');
        note.className = 'dbv2-yearbar-note';
        note.textContent = this.ui.yearDrives(yf.ctrls.size + yf.maps.size);
        bar.append(btn, out, gap, range, note);
        // DP-11: one grain at a time on the bar; a switch when the periods mix grains.
        if (yf.grains.length > 1) {
            const sw = document.createElement('span');
            sw.className = 'dbv2-yearbar-grain';
            sw.setAttribute('role', 'group');
            for (const g of yf.grains) {
                const b = document.createElement('button');
                b.type = 'button';
                b.className = 'dbv2-chip-btn';
                b.textContent = this.ui.granularity?.[g]?.bar || g;
                b.setAttribute('aria-pressed', g === yf.grain ? 'true' : 'false');
                b.addEventListener('click', async () => {
                    if (g === yf.grain) return;
                    this.stopPlayer('page');
                    this.setYearGrain(g);
                    this.renderYearBar();
                    await this._pageSetYear?.(yf.labels.indexOf(yf.current));
                });
                sw.appendChild(b);
            }
            bar.insertBefore(sw, note);
        }
        const syncBtn = () => {
            const on = !!this._players.page;
            btn.textContent = on ? '❚❚' : '▶';
            btn.title = on ? this.ui.pause : this.ui.play;
            btn.setAttribute('aria-label', btn.title);
            btn.setAttribute('aria-pressed', on ? 'true' : 'false');
        };
        const setYear = async i => {
            yf.current = labels[i];
            range.value = i;
            show(i);
            const jobs = [];
            for (const [id, ctrl] of yf.ctrls) {
                const chart = this.composition.charts.find(c => c.id === id);
                const opt = ctrl.options.find(o => String(o.value) === labels[i]);
                if (!chart || !opt) continue;
                const tf = this.tileFilters[id] ||= {};
                if (String(opt.value) === String(ctrl.default)) delete tf[ctrl.column];
                else tf[ctrl.column] = String(opt.value);
                jobs.push(this.refreshTile(chart));
            }
            for (const [id, have] of yf.maps) {
                this.chartInstance(id)?.__years?.set(this.periodFor(labels[i], have));
                const mapChart = this.composition.charts.find(c => c.id === id);
                if (mapChart) this.highlightGeoPicks(mapChart, this.chartInstance(id));
                const pnote = document.getElementById(`dbv2-pnote-${id}`);
                if (pnote) pnote.textContent = this.periodNoteText(id);
                // Maps send no filter, so the URL keeps the page period; the default needs none.
                if (labels[i] === yf.defaultId) delete this.tileYears[id];
                else this.tileYears[id] = labels[i];
            }
            if (yf.maps.size) this.syncURL();
            this.applyYearMarkers();
            await Promise.all(jobs);
        };
        this._pageSetYear = setYear;
        range.addEventListener('input', () => show(+range.value));
        range.addEventListener('change', () => { this.stopPlayer('page'); syncBtn(); setYear(+range.value); });
        btn.addEventListener('click', async () => {
            if (this._players.page) { this.stopPlayer('page'); syncBtn(); return; }
            const token = this._players.page = {};
            syncBtn();
            let i = +range.value >= labels.length - 1 ? 0 : +range.value + 1;
            while (this._players.page === token && i < labels.length) {
                await setYear(i++);
                await new Promise(r => setTimeout(r, 900));
            }
            if (this._players.page === token) delete this._players.page;
            syncBtn();
        });
        syncBtn();
        bar.classList.remove('hidden');
        this.applyYearMarkers();
    }

    /** DP-07: a dashed "ruptura" line between the last old and the first new period of a
     *  recorded series break, on time-axis charts. Merged into the series' markLine
     *  (own name `__break`), so year markers and peak/trough annotations stay. */
    applyBreakMarkers(inst) {
        if (typeof breakPositions !== 'function') return;
        const breaks = (this.metadata?.notes || [])
            .filter(n => n?.kind === 'series_break' && n.data?.between)
            .map(n => ({ ...n.data, _text: n.text }));
        if (!breaks.length) return;
        const timeDim = (this.metadata.dimensions || []).find(d => d.dim_type === 'time');
        const byKey = new Map();
        for (const o of timeDim?.options || []) {
            const parsed = o.parsed || {};
            for (const k of [o.label, o.sdmx_value]) if (k != null) byKey.set(String(k).trim(), parsed);
        }
        const parsedOf = c => {
            const key = String(typeof c === 'object' ? c.value : c).trim();
            const hit = byKey.get(key) || byKey.get(key.replace(/^Anul\s+/i, ''));
            if (hit && hit.year != null) return hit;
            const y = /(\d{4})/.exec(key);
            return y ? { year: +y[1] } : {};
        };
        let opt;
        try { opt = inst.getOption(); } catch { return; }
        const axes = opt?.xAxis || [];
        const label = this.lang === 'en' ? 'break' : 'ruptur\u0103';
        const seen = new Set();
        const byAxis = inst.__breakPos = {};   // x axis index → break positions (tooltip)
        const patch = (opt?.series || []).map(s => {
            const xi = s.xAxisIndex || 0;
            const ax = axes[xi];
            if (!['line', 'bar'].includes(s.type) || ax?.type !== 'category' || seen.has(xi)) return {};
            seen.add(xi);
            const pos = breakPositions(ax.data || [], parsedOf, breaks);
            if (pos.length) byAxis[xi] = pos;
            const prev = (s.markLine?.data || []).filter(d => d.name !== '__break');
            if (!pos.length && prev.length === (s.markLine?.data || []).length) return {};
            return {
                markLine: {
                    ...(s.markLine || {}),
                    silent: true, symbol: 'none', animation: false,
                    data: [...prev, ...pos.map(q => ({
                        name: '__break', note: q.note._text || label, xAxis: q.x,
                        lineStyle: { type: 'dashed', width: 1.5, color: '#ef4444' },
                        label: { show: true, formatter: label, position: 'insideEndTop', fontSize: 10, color: '#ef4444' },
                    }))],
                },
            };
        });
        const update = {};
        if (patch.some(p => p.markLine)) update.series = patch;
        const tooltip = this.breakTooltip(inst, opt);
        if (tooltip) update.tooltip = tooltip;
        if (Object.keys(update).length) inst.setOption(update);
    }

    /** DP-08: add the break note to the axis tooltip on the two periods next to a break
     *  (the line itself is not hoverable). Returns the tooltip patch, or null. Always
     *  wraps the chart's own formatter, never an earlier wrapper. */
    breakTooltip(inst, opt) {
        if (!Object.keys(inst.__breakPos || {}).length) return null;
        const tip = opt.tooltip?.[0];
        const current = tip?.formatter;
        const base = current?.__breakWrapper ? inst.__tipBase : current;
        if (typeof base !== 'function') {
            console.debug('No tooltip formatter for the series break note:', opt.series?.[0]?.type);
            return null;
        }
        inst.__tipBase = base;
        const title = this.ui.seriesBreak;
        const formatter = function (params, ...rest) {
            const html = base.call(this, params, ...rest);
            const p = Array.isArray(params) ? params[0] : params;
            if (!p || typeof html !== 'string' || !html) return html;
            const notes = breakNoteAt(p.dataIndex, inst.__breakPos[p.axisIndex || 0]);
            return html + notes.map(n => {
                let text = String(n?._text || '').trim();
                if (text.length > 220) text = text.slice(0, 219).trimEnd() + '…';
                return '<div style="max-width:300px;white-space:normal">'
                    + '<hr style="margin:4px 0;border-color:currentColor;opacity:0.15"/>'
                    + `<b style="color:#ef4444">${title}</b><br/>${_escHtml(text)}</div>`;
            }).join('');
        };
        formatter.__breakWrapper = true;
        const css = String(tip.extraCssText || '');
        const wrap = 'max-width:320px;white-space:normal;';
        return {
            formatter, confine: true,
            extraCssText: css.includes(wrap) ? css : `${css}${css && !css.trim().endsWith(';') ? ';' : ''}${wrap}`,
        };
    }

    /** A vertical line at the chosen year on the line and column charts that
     *  are not pinned to one period. Merged into the series' own markLine,
     *  so peak/trough annotations stay. */
    applyYearMarkers() {
        const yf = this._yearFollow;
        if (!yf) return;
        const norm = l => String(l).replace(/^Anul\s+/i, '').trim();
        const want = yf.shown[yf.labels.indexOf(yf.current)];
        const wantYear = String(this.periodInfo(yf.current)?.year ?? '');
        for (const inst of this.charts) {
            const id = (inst.getDom?.()?.id || '').replace('dbv2-chart-', '');
            if (yf.ctrls.has(id) || yf.maps.has(id)) continue;
            let opt;
            try { opt = inst.getOption(); } catch { continue; }
            const axes = opt?.xAxis || [];
            const seen = new Set();
            const patch = (opt?.series || []).map(s => {
                const xi = s.xAxisIndex || 0;
                const cats = axes[xi]?.type === 'category' ? axes[xi].data || [] : [];
                const catOf = c => norm(typeof c === 'object' ? c.value : c);
                // DP-11: an annual axis marks the year of a month or a quarter.
                const hit = cats.find(c => catOf(c) === want) ?? (wantYear ? cats.find(c => catOf(c) === wantYear) : undefined);
                const prev = (s.markLine?.data || []).filter(d => d.name !== '__year');
                if (!['line', 'bar'].includes(s.type) || hit === undefined || seen.has(xi)) {
                    return prev.length === (s.markLine?.data || []).length ? {}
                        : { markLine: { ...s.markLine, data: prev } };
                }
                seen.add(xi);
                return {
                    markLine: {
                        ...(s.markLine || {}),
                        silent: true, symbol: 'none', animation: false,
                        data: [...prev, {
                            name: '__year', xAxis: typeof hit === 'object' ? hit.value : hit,
                            lineStyle: { type: 'dashed', width: 1, color: '#f59e0b' },
                            label: { show: false },
                        }],
                    },
                };
            });
            if (patch.some(p => p.markLine)) inst.setOption({ series: patch });
        }
    }

    async renderTiles(activeCharts, slices) {
        const gen = this._gridGen;
        for (const chart of activeCharts) {
            if (gen !== this._gridGen) return;   // a newer grid replaced this one
            const container = document.getElementById(`dbv2-chart-${chart.id}`);
            container.innerHTML = '';
            const data = slices.get(chart.id);
            const titleEl = container.parentNode.querySelector('.dbv2-tile-title');
            titleEl?.removeAttribute('title');
            if (data?.unavailable) {
                // The policy refused this selection (e.g. the user filtered a
                // dim into overlapping levels): say why instead of "no data".
                container.innerHTML = `<div class="dbv2-empty dbv2-empty-unavail" role="note">${_escHtml(this.reasonText(data.aggregation, 'tile'))}</div>`;
                continue;
            }
            if (!data || !data.rows?.length) {
                // Empty under the current (user-set) filters — same message
                // regardless of which control caused it
                container.innerHTML = `<div class="dbv2-empty">${this.ui.noDataTile}</div>`;
                continue;
            }
            // Per-tile config in the exact shape resolveRoles()/createChart() expect.
            // Compat fields (time_dim/geo_dim) must point at columns present in
            // THIS tile's slice — the dataset-level ones may reference dims the
            // slice pinned away (e.g. a base-year time dim), which would route
            // chart-factory to the wrong renderer.
            const dims = this.metadata.dimensions || [];
            const inSlice = col => chart.data.group_by.includes(col);
            const sliceDim = type => dims.find(d =>
                d.dim_type === type && inSlice(d.dim_column_name))?.dim_column_name || null;
            const transform = this.tileTransforms[chart.id] || null;
            // Transposed structural tiles ask the mirror question of the
            // same slice — swap the visual roles, data stays identical.
            const roles = this.tileSwaps[chart.id] && chart.roles?.series
                ? { ...chart.roles, x_axis: chart.roles.series, series: chart.roles.x_axis }
                : chart.roles;
            const timeDim = sliceDim('time');

            const note = this.coverageNote(data);
            const bar0 = container.parentNode.querySelector('.dbv2-tile-bar');
            if (note) bar0?.insertBefore(note, bar0.querySelector('.dbv2-tile-type'));
            const badge = this.sliceBadge(data, chart);
            if (badge) bar0?.insertBefore(badge, bar0.querySelector('.dbv2-tile-type'));

            // A ranking, a computed slice, or a transform that is on: the figures are ours.
            if (chart.axis === 'ranking' || isComputedValue(data.aggregation)
                    || transform === 'index' || transform === 'yoy'
                    || (transform === 'seasonal' && this.metadata.measure === 'non_additive')
                    || this.tileNorms[chart.id]) {
                titleEl?.setAttribute('title', derivedTip(this.lang));
            }

            let tileData = data;
            let valueFormat = null;
            let yAxisName = null;
            let seasonalMode = false;
            container.parentNode.querySelector('.dbv2-transform-note')?.remove();
            if (transform === 'seasonal') {
                // one shared verdict: the dataset's additivity (server policy)
                const useAvg = this.metadata.measure === 'non_additive';
                const s = seasonalOverlay(data, timeDim, useAvg);
                if (s) { tileData = s; seasonalMode = true; }
            } else if (transform) {
                tileData = applyTimeTransform(data, timeDim, roles?.series, transform);
                valueFormat = transform === 'index' ? 'index' : 'pct_change';
                // The base is the first period of the data, whatever the zoom.
                const base = this.firstPeriodLabel(data, timeDim);
                const grain = this.metadata.profile?.time_granularity;
                const noteText = transform === 'index'
                    ? (base ? this.ui.indexNote(base) : null) : this.ui.yoyNote(grain);
                yAxisName = transform === 'index' ? (base ? this.ui.indexUnit(base) : 'index') : '%';
                if (noteText) {
                    const n = document.createElement('div');
                    n.className = 'dbv2-transform-note';
                    n.textContent = noteText;
                    container.after(n);
                }
            }
            if (this.tileNorms[chart.id] && !seasonalMode) {
                // Never fall back to raw counts under a per-1,000 label: no
                // matching population means no rows, with the reason shown.
                tileData = await this.normalizePerCapita(tileData, roles, chart)
                    || { ...tileData, rows: [], per_capita_dropped: tileData.rows.length };
                if (tileData.per_capita_dropped) {
                    bar0?.insertBefore(this.coverageNote({ per_capita_dropped: tileData.per_capita_dropped }),
                                       bar0.querySelector('.dbv2-tile-type'));
                }
            }

            let tileRoles = seasonalMode
                ? { x_axis: '__SUB__', series: '__YEAR__' } : roles;
            // Category × category views: bars of one series value, grouped,
            // stacked or the heatmap — all drawn from the same slice.
            const view = this.tileView(chart);
            let renderType = chart.chart_type;
            let pickName = null;
            const viewFlags = { _sumSeries: chart.views?.includes('stacked') || false };
            container.style.minHeight = this._natH?.[chart.id] ? `${this._natH[chart.id]}px` : '';
            let rowHeight = 0;
            if (view && roles?.x_axis && roles.x_axis === timeDim) {
                // Time × category views: lines, stacked bars (only where the
                // parts add up, per the composer) or the heatmap — same slice.
                renderType = { bars: 'bar_vertical', grouped: 'bar_vertical', lines: 'line', heatmap: 'heatmap',
                               stacked: chart.chart_type === 'area_stacked' ? 'area_stacked' : 'stacked_bar' }[view]
                    || renderType;
                if (view === 'bars') {
                    const si = tileData.columns.indexOf(roles.series);
                    const values = orderedDimValues(tileData.rows, si, roles.series, this.metadata);
                    const parts = values.filter(v => !isTotalLabel(v));
                    const choices = parts.length ? parts : values;
                    const pick = choices.includes(this.tilePicks[chart.id]) ? this.tilePicks[chart.id] : choices[0];
                    pickName = String(pick).trim();
                    this.tilePickSelect(chart, roles.series, choices, pick, bar0);
                    tileData = { ...tileData, rows: tileData.rows.filter(r => r[si] === pick) };
                    tileRoles = { ...roles, series: null };
                }
                const typeEl = bar0?.querySelector('.dbv2-tile-type');
                if (typeEl) {
                    typeEl.textContent = chartTypeLabel(view === 'grouped' ? 'grouped_bar' : renderType, this.lang);
                    typeEl.dataset.chartType = view === 'grouped' ? 'grouped_bar' : renderType;
                }
            } else if (view && roles?.x_axis && roles?.series) {
                const sIdx = tileData.columns.indexOf(roles.series);
                const allS = orderedDimValues(tileData.rows, sIdx, roles.series, this.metadata);
                // A period where only the Total series has data still has bars to show.
                const sVals = allS.filter(v => !isTotalLabel(v)).length
                    ? allS.filter(v => !isTotalLabel(v)) : allS;
                viewFlags._insOrder = true;
                viewFlags._sort = this.tileSorts[chart.id] || 'value';
                if (view === 'bars') {
                    const pick = sVals.includes(this.tilePicks[chart.id])
                        ? this.tilePicks[chart.id] : sVals[0];
                    pickName = String(pick).trim();
                    this.tilePickSelect(chart, roles.series, sVals, pick, bar0);
                    tileData = { ...tileData, rows: tileData.rows.filter(r => r[sIdx] === pick) };
                    if (!tileData.rows.length) {
                        container.innerHTML = `<div class="dbv2-empty">${this.ui.noDataTile}</div>`;
                        continue;
                    }
                    tileRoles = { ...roles, series: null };
                    renderType = 'horizontal_bar';
                } else if (view === 'grouped' || view === 'stacked') {
                    renderType = 'horizontal_bar';
                    viewFlags._grouped = view === 'grouped';
                }
                if (view === 'grouped') rowHeight = 8 + 7 * sVals.length;
                const typeEl = bar0?.querySelector('.dbv2-tile-type');
                if (typeEl) {
                    const shown = { bars: 'horizontal_bar', grouped: 'grouped_bar',
                                    stacked: 'stacked_bar', heatmap: 'heatmap' }[view];
                    typeEl.textContent = chartTypeLabel(shown, this.lang);
                    typeEl.dataset.chartType = shown;
                }
            }
            if (view && renderType === 'horizontal_bar') {
                // One readable row per category (plus breakdown gaps); grouped
                // rows hold one bar per series. The slot height is a floor.
                const xi = tileData.columns.indexOf(tileRoles?.x_axis);
                const nCats = xi === -1 ? 0 : new Set(tileData.rows.map(r => r[xi])).size;
                container.style.minHeight = `${Math.min(2600, nCats * (rowHeight || 22) + 90)}px`;
            }
            container.parentNode.querySelector('.dbv2-chart-range')?.remove();
            const ti = tileData.columns.indexOf(timeDim);
            if (ti !== -1 && tileData.rows.length) {
                const periods = uniqueValues(tileData.rows, ti);
                const labels = tileData.column_labels?.[timeDim] || {};
                const range = document.createElement('div');
                range.className = 'chart-range dbv2-chart-range';
                range.title = this.lang === 'en' ? 'Full period of the displayed data selection' : 'Perioada completă a datelor din selecție';
                for (const period of [periods[0], periods[periods.length - 1]]) {
                    const end = document.createElement('span');
                    end.textContent = labels[String(period)] || String(period);
                    range.appendChild(end);
                }
                container.after(range);
            }
            const tileConfig = {
                ...this.metadata.chart_config,
                ...viewFlags,
                primary_chart: renderType,
                ranked_charts: [{ chart_type: renderType, roles: tileRoles }],
                time_dim: seasonalMode ? '__SUB__' : timeDim,
                geo_dim: sliceDim('geo'),
                _valueFormat: valueFormat,
                _yAxisName: yAxisName,
                _seriesName: tileRoles?.series ? null : (pickName || this.selectedOptionName(chart)),
                _logScale: !!this.tileLogs[chart.id],
                _scaleY: renderType === 'line',
                _lang: this.lang,
            };
            container.parentNode.querySelector('.dbv2-rank-more')?.remove();
            const rankN = !view && renderType === 'horizontal_bar' ? this.rankingCount(chart, tileData) : 0;
            if (rankN > RANK_MIN_CATEGORIES) {
                const all = !!this.tileAll[chart.id];
                if (all) tileConfig._rankAll = true; else tileConfig._topN = RANK_TOP_N;
                container.style.minHeight = `${Math.max(200, Math.min(2600, (all ? Math.min(rankN, 150) : RANK_TOP_N) * 16 + 90))}px`;
                const btn = document.createElement('button');
                btn.type = 'button';
                btn.className = 'dbv2-chip-btn dbv2-rank-more';
                btn.textContent = all ? this.ui.rankTop
                    : this.ui.rankAll(rankN);
                if (all && rankN > 150) btn.textContent += this.ui.rankCapped;
                btn.addEventListener('click', () => {
                    if (this.tileAll[chart.id]) delete this.tileAll[chart.id];
                    else this.tileAll[chart.id] = true;
                    this.refresh();
                });
                container.after(btn);
            }
            if (this._yearFollow?.maps.has(chart.id)) {
                tileConfig._pageYear = true;
                tileConfig._pageYearId = this.periodFor(this._yearFollow.current, this._yearFollow.maps.get(chart.id));
            }
            delete tileConfig.composition;
            try {
                const instance = await createChart(container, tileConfig, tileData, this.metadata);
                if (gen !== this._gridGen) { instance?.dispose(); return; }
                if (instance) {
                    this.charts.push(instance);
                    // Peak/trough pins describe the RAW series — skip them
                    // when the tile shows a transformed/normalized view
                    if (typeof applyAnnotations === 'function' && !transform
                            && !this.tileNorms[chart.id]) {
                        applyAnnotations(instance, chart.annotations);
                    }
                    this.applyBreakMarkers(instance);
                    this.highlightGeoPicks(chart, instance);
                    instance.on('click', p => this.onChartClick({ ...chart, roles }, p));
                }
                this.renderOutlierChip(chart);
            } catch (e) {
                console.error(`Tile ${chart.id} render failed:`, e);
                container.innerHTML = `<div class="dbv2-empty">${this.ui.renderError}</div>`;
            }
        }
    }

    geoLevelForDim() {
        const lv = this.metadata.chart_config?.dataset_signature?.geo_levels || [];
        return lv.includes('county') ? 'county'
             : lv.includes('region') ? 'region' : 'macroregion';
    }

    /** Divide count values by population/1000 of the row's area+year.
     *  Population comes from /api/reference/population (POP105A, resident on
     *  1 January), matched by clean geo name and the SAME year only. */
    async normalizePerCapita(data, roles, chart) {
        if (!data?.rows?.length) return null;
        if (!this._popRef) {
            try {
                this._popRef = await API.fetch('/reference/population',
                    { level: this.geoLevelForDim() });
            } catch (e) {
                console.warn('Population reference unavailable:', e);
                return null;
            }
        }
        const popByArea = this._popRef.population || {};
        const cols = data.columns;
        const gi = cols.indexOf(roles.x_axis);
        const vi = cols.length - 1;
        if (gi === -1) return null;

        const clean = s => String(s ?? '').trim();
        const timeDims = (this.metadata.dimensions || []).filter(d => d.dim_type === 'time');
        const ti = timeDims.map(d => cols.indexOf(d.dim_column_name)).find(i => i !== -1) ?? -1;
        let pinnedYear = null;
        for (const d of timeDims) {
            const f = chart.data.filters[d.dim_column_name];
            const m = f && /(\d{4})/.exec(String(f[0]));
            if (m) { pinnedYear = m[1]; break; }
        }
        const geoDim = (this.metadata.dimensions || []).find(d => d.dim_column_name === roles.x_axis);
        const toClean = {};
        for (const o of geoDim?.options || []) {
            const c = o.parsed?.geo_name_clean;
            if (!c) continue;
            toClean[clean(o.label)] = c;
            if (o.sdmx_value) toClean[clean(o.sdmx_value)] = c;
            toClean[c] = c;
        }
        // Same-year resident population only (PA-03): a nearest-year
        // denominator silently changes the measure. Rows without one are
        // dropped and counted, and the tile says so.
        const popFor = (area, year) => {
            const series = popByArea[toClean[clean(area)] || clean(area)];
            if (!series || !year) return null;
            return series[year] ?? null;
        };
        const rows = [];
        let dropped = 0;
        for (const r of data.rows) {
            const year = ti !== -1
                ? ((/(\d{4})/.exec(String(r[ti])) || [])[1] || pinnedYear)
                : pinnedYear;
            const p = popFor(r[gi], year);
            if (!p || p <= 0) { dropped++; continue; }
            const nr = [...r];
            nr[vi] = r[vi] != null ? r[vi] / (p / 1000) : null;
            rows.push(nr);
        }
        return rows.length ? { ...data, rows, per_capita_dropped: dropped } : null;
    }

    /** Caption chip on spatial tiles listing outlier counties from trends.
     *  Each county is clickable — pins it across the dashboard. */
    renderOutlierChip(chart) {
        const outliers = (chart.annotations || [])
            .find(a => a.type === 'outlier_regions')?.values;
        if (!outliers?.length) return;
        const bar = document.querySelector(`#dbv2-chart-${chart.id}`)
            ?.closest('.dbv2-tile')?.querySelector('.dbv2-tile-bar');
        if (!bar || bar.querySelector('.dbv2-chip-outliers')) return;
        const chip = document.createElement('span');
        chip.className = 'dbv2-chip dbv2-chip-outliers';
        chip.title = `${this.ui.outliers} · ${this.ui.crossFilterHint}`;
        chip.append('⚠ ');
        outliers.slice(0, 3).forEach((name, i) => {
            if (i) chip.append(', ');
            const a = document.createElement('span');
            a.className = 'dbv2-chip-link';
            a.textContent = name;
            a.addEventListener('click', () => {
                const col = chart.roles?.x_axis;
                const v = col ? this.matchOptionValue(col, String(name).trim()) : null;
                if (v != null) this.setCrossFilter(col, v);
            });
            chip.appendChild(a);
        });
        bar.insertBefore(chip, bar.querySelector('.dbv2-tile-type'));
    }

    // ------------------------------------------------------- correspondences

    /** Related-datasets rail at the bottom, from /related — one background fetch, failures silent. */
    async loadRelated() {
        let rel;
        try {
            rel = await API.fetch(`/datasets/${this.code}/related`, { lang: this.lang });
        } catch (e) {
            console.warn('Related datasets unavailable:', e);
            return;
        }
        this.renderRelated(rel.related || []);
    }

    renderRelated(related) {
        const host = document.getElementById('dbv2-related');
        if (!host || !related.length) return;
        const langQ = this.lang !== 'ro' ? `&lang=${this.lang}` : '';
        const cards = related.map(r => {
            const href = `/dataset-v2.html?code=${r.matrix_code}${langQ}`;
            // Name the difference, not a similarity score: "100%" across two
            // population definitions read as "the same thing" (audit A11).
            const rel = r.relation ? (this.lang === 'en' ? r.relation.en : r.relation.ro) : '';
            const badge = r.relationship_type === 'sibling'
                ? `<span class="dbv2-rel-sim sibling" title="${this.ui.sibling}">＝</span>`
                : '';
            const relTag = rel ? `<span class="dbv2-rel-kind dbv2-rel-${r.relation.id}">${_escHtml(rel)}</span>` : '';
            const dims = (r.shared_dims || [])
                .map(d => `<span class="dbv2-rel-dim">${d}</span>`).join('');
            const compare = r.can_compare
                ? `<a class="dbv2-rel-compare" title="${this.ui.compareTitle}"
                     href="/compare.html?a=${this.code}&b=${r.matrix_code}${langQ}">${this.ui.compare}</a>`
                : '';
            // div + click handler, not <a>: the compare link inside would nest
            // anchors, which the HTML parser splits into duplicate cards
            return `<div class="dbv2-rel-card" data-href="${href}">
                <div class="dbv2-rel-top">${badge}<span class="dbv2-rel-code">${r.matrix_code}</span>
                    ${r.time_range ? `<span class="dbv2-rel-time">${r.time_range}</span>` : ''}</div>
                <div class="dbv2-rel-name">${r.name}</div>
                ${relTag}
                <div class="dbv2-rel-foot">${dims}${compare}</div>
            </div>`;
        }).join('');
        host.innerHTML = `<div class="dbv2-related-label">${this.ui.related}</div>
            <div class="dbv2-related-row">${cards}</div>`;
        host.querySelectorAll('.dbv2-rel-card').forEach(card =>
            card.addEventListener('click', e => {
                if (e.target.closest('.dbv2-rel-compare')) return;
                window.location.href = card.dataset.href;
            }));
        host.classList.remove('hidden');
    }

    /** Mirror of place_service.slugify — county/region name → /place slug. */
    placeSlug(name) {
        return String(name).replace(/^regiunea\s+/i, '').trim()
            .normalize('NFKD').replace(/[\u0300-\u036f]/g, '')
            .toLowerCase().replace(/[\s_]+/g, '-').replace(/[^a-z0-9-]/g, '')
            .replace(/-+/g, '-').replace(/^-+|-+$/g, '');
    }

    /** When a cross-filter pins a geo value, the spatial tile (which charts
     *  the geo dim, so the pin doesn't apply to it) links to that place's
     *  profile page instead. */
    placeChip(chart, bar) {
        const col = chart.roles?.x_axis;
        const geoDim = (this.metadata.dimensions || []).find(d =>
            d.dim_type === 'geo' && d.dim_column_name === col);
        if (!geoDim) return;
        let value = this.userFilters[col];
        if (!value) {
            for (const tf of Object.values(this.tileFilters)) {
                if (tf[col]) { value = tf[col]; break; }
            }
        }
        if (!value && this._geoPick?.column === col) value = this._geoPick.value;
        if (!value) return;
        const opt = (geoDim.options || []).find(o =>
            o.label === value || o.label?.trim() === String(value).trim()
            || o.sdmx_value === value);
        const cleanName = opt?.parsed?.geo_name_clean || String(value).trim();
        const level = this.geoLevelForDim();
        if (level === 'macroregion') return;  // no macroregion profiles
        const a = document.createElement('a');
        a.className = 'dbv2-chip dbv2-chip-place';
        a.textContent = `↗ ${this.ui.placeProfile}: ${cleanName}`;
        a.title = this.ui.placeTitle(cleanName);
        a.href = `/place/${level}/${this.placeSlug(cleanName)}`;
        bar.insertBefore(a, bar.querySelector('.dbv2-tile-type'));
    }

    // ------------------------------------------------------------ data table

    /** The raw-rows table always shows under the charts. Its rows load only
     *  once it comes near the viewport, so the charts load first. */
    showTable() {
        const el = document.getElementById('dbv2-table');
        el.classList.remove('hidden');
        if (this._tableSeen) return this.renderTable();
        if (this._tableObs) return;  // still waiting; it reads the current filters when it loads
        document.getElementById('dbv2-table-wrap').innerHTML = `<div class="dbv2-empty">${this.ui.tableDeferred}</div>`;
        this._tableObs = new IntersectionObserver(entries => {
            if (!entries.some(e => e.isIntersecting)) return;
            this._tableObs.disconnect();
            this._tableSeen = true;
            this.renderTable();
        }, { rootMargin: '200px' });
        this._tableObs.observe(el);
    }

    /** Raw-rows table (respects the global filter row), sortable by column.
     *  The header (names + filter row) is built once per loaded dataset;
     *  a redraw replaces only the body and the sort arrows, so open
     *  filter controls survive. */
    async renderTable() {
        const wrap = document.getElementById('dbv2-table-wrap');
        const countEl = document.getElementById('dbv2-table-count');
        const filterKey = JSON.stringify(this.expandedUserFilters());
        if (!this.tableData || this.tableData.key !== filterKey) {
            this.closeTablePopover();
            this._tableFilterBuilt = false;
            wrap.innerHTML = `<div class="dbv2-empty">${this.ui.loading}</div>`;
            try {
                const data = await API.getDatasetData(
                    this.code, this.expandedUserFilters(), TABLE_ROW_CAP);
                this.tableData = { key: filterKey, data };
                this.tableSort = null;
                this.tableFilter = TableFilterCore.newFilter();
            } catch (e) {
                console.error('Table fetch failed:', e);
                this.tableData = null;
                wrap.innerHTML = `<div class="dbv2-empty">${this.ui.tableError}</div>`;
                return;
            }
        }
        const { columns, rows: allRows, column_labels } = this.tableData.data;
        this.tableFilter ||= TableFilterCore.newFilter();
        const tf = this.tableFilter;
        const timeCol = columns.findIndex(c => (this.metadata.dimensions || []).some(
            d => d.dim_type === 'time' && d.dim_column_name === c));
        const valCol = columns.indexOf('OBS_VALUE');
        // A unit with one value in all loaded rows moves to the value header.
        const unitCols = valCol === -1 ? [] : columns.map((c, i) => i).filter(i =>
            (this.metadata.dimensions || []).some(
                d => d.dim_type === 'unit' && d.dim_column_name === columns[i]));
        const hidden = new Set(TableFilterCore.constantCols(allRows, unitCols));
        const label = (ci, v) => {
            if (v == null) return '—';
            const map = column_labels?.[columns[ci]];
            const s = map?.[String(v)] ?? v;
            return typeof s === 'number' ? formatNumber(s) : String(s).trim();
        };
        if (!this._tableFilterBuilt) {
            this.buildTableHeader(columns, allRows, timeCol, valCol, label, hidden);
            this._tableFilterBuilt = true;
        }

        // Filters act on the loaded rows only; no new request.
        const active = TableFilterCore.isActive(tf);
        const rows = TableFilterCore.applyFilter(allRows, tf, { timeCol, valCol });
        const sorted = TableFilterCore.sortRows(rows, this.tableSort);

        const table = wrap.querySelector('table');
        table.querySelectorAll('th.dbv2-th-name').forEach(th => {
            const i = Number(th.dataset.col);
            th.querySelector('.dbv2-th-arrow').textContent = this.tableSort?.col === i
                ? (this.tableSort.dir > 0 ? ' ▲' : ' ▼') : '';
            const on = this._tfColActive(i, timeCol, valCol);
            th.classList.toggle('tf-on', on);
            const ctl = table.querySelector(`.dbv2-tf-ctl[data-col="${i}"]`);
            if (ctl) ctl.classList.toggle('on', on);
            const btn = table.querySelector(`.dbv2-tf-btn[data-col="${i}"]`);
            if (btn) btn.textContent = tf.cols[i] ? this.ui.tableFilterSel(tf.cols[i].size) : this.ui.tableFilterAll;
        });
        // A raw value cell links to its share card (DP-03). Only a row that names one
        // cell gets a link: every dimension column present and not null.
        const dimCols = (this.metadata.dimensions || []).map(d => d.dim_column_name);
        const cell = (r, v, ci) => {
            const text = label(ci, v);
            if (ci !== valCol || v == null) return `<td>${text}</td>`;
            const href = NumberCore.buildLink(this.code, dimCols, columns, r, this.lang);
            return href
                ? `<td class="dbv2-td-val"><a href="${href}" title="${this.ui.shareTip}">${text}</a></td>`
                : `<td>${text}</td>`;
        };
        table.querySelector('tbody').innerHTML = sorted.map(r =>
            `<tr>${r.map((v, ci) => hidden.has(ci) ? '' : cell(r, v, ci)).join('')}</tr>`
        ).join('');
        const hint = document.getElementById('dbv2-table-hint');
        if (hint) hint.textContent = valCol !== -1 ? this.ui.shareHint : '';
        countEl.textContent = active
            ? this.ui.tableFilterOf(rows.length, allRows.length)
            : this.ui.tableCount(allRows.length, TABLE_ROW_CAP);
        const reset = document.getElementById('dbv2-table-reset');
        if (reset) reset.classList.toggle('hidden', !active);
    }

    /** Does column `i` carry an active table filter? */
    _tfColActive(i, timeCol, valCol) {
        return TableFilterCore.colActive(this.tableFilter, i, timeCol, valCol);
    }

    closeTablePopover() {
        const p = this._tfPop;
        if (!p) return;
        p.el.remove();
        p.btn.setAttribute('aria-expanded', 'false');
        this._tfPop = null;
    }

    /** Checkbox popover for one dimension column. Fixed-positioned on the body
     *  so the scrolling table wrapper does not clip it. */
    openTablePopover(btn, ci, vals, label) {
        if (this._tfPop?.btn === btn) return this.closeTablePopover();
        this.closeTablePopover();
        const tf = this.tableFilter;
        const pop = document.createElement('div');
        pop.className = 'dbv2-tf-pop';
        pop.setAttribute('role', 'dialog');
        const apply = () => this.renderTable();
        const top = document.createElement('div');
        top.className = 'dbv2-tf-pop-top';
        let search = null;
        if (vals.length > 8) {
            search = document.createElement('input');
            search.type = 'search';
            search.className = 'dbv2-tf-search';
            search.placeholder = this.ui.tableFilterSearch;
            search.setAttribute('aria-label', this.ui.tableFilterSearch);
            top.appendChild(search);
        }
        const links = document.createElement('div');
        links.className = 'dbv2-tf-links';
        const mkLink = (text, fn) => {
            const a = document.createElement('button');
            a.type = 'button'; a.className = 'dbv2-tf-link'; a.textContent = text;
            a.addEventListener('click', fn);
            links.appendChild(a);
        };
        const list = document.createElement('div');
        list.className = 'dbv2-tf-list';
        const boxes = [];
        for (const v of vals) {
            const lab = document.createElement('label');
            const cb = document.createElement('input');
            cb.type = 'checkbox';
            // Excel model: a ticked box is included; no filter = all ticked.
            cb.checked = !tf.cols[ci] || tf.cols[ci].has(v);
            cb.addEventListener('change', () => {
                TableFilterCore.toggle(tf, ci, v, vals, cb.checked);
                apply();
            });
            const text = label(ci, v);
            lab.append(cb, ' ' + text);
            lab.dataset.text = text.toLowerCase();
            list.appendChild(lab);
            boxes.push([cb, lab]);
        }
        mkLink(this.ui.tableFilterAll, () => {
            TableFilterCore.selectAll(tf, ci);
            boxes.forEach(([cb]) => { cb.checked = true; });
            apply();
        });
        mkLink(this.ui.tableFilterNone, () => {
            TableFilterCore.selectNone(tf, ci);
            boxes.forEach(([cb]) => { cb.checked = false; });
            apply();
        });
        top.appendChild(links);
        pop.append(top, list);
        if (search) {
            search.addEventListener('input', () => {
                const q = search.value.trim().toLowerCase();
                boxes.forEach(([, lab]) => lab.classList.toggle('hidden', !!q && !lab.dataset.text.includes(q)));
            });
        }
        document.body.appendChild(pop);
        const r = btn.getBoundingClientRect();
        const w = Math.min(280, window.innerWidth - 16);
        pop.style.width = w + 'px';
        pop.style.left = Math.max(8, Math.min(r.left, window.innerWidth - w - 8)) + 'px';
        const topPx = Math.min(r.bottom + 4, Math.max(8, window.innerHeight - 160));
        pop.style.top = topPx + 'px';
        list.style.maxHeight = Math.max(100, Math.min(240, window.innerHeight - topPx - (search ? 100 : 70))) + 'px';
        btn.setAttribute('aria-expanded', 'true');
        this._tfPop = { el: pop, btn };
        (search || list.querySelector('input'))?.focus();
    }

    /** Table header: column names (click sorts) plus a filter row. Built once
     *  per loaded dataset; filter changes redraw the body only. */
    buildTableHeader(columns, rows, timeCol, valCol, label, hidden) {
        const wrap = document.getElementById('dbv2-table-wrap');
        const tf = this.tableFilter;
        const redraw = () => this.renderTable();
        const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;');
        wrap.innerHTML = `<table><thead><tr class="dbv2-tr-names"></tr><tr class="dbv2-tr-filters"></tr></thead><tbody></tbody></table>`;
        const names = wrap.querySelector('.dbv2-tr-names');
        const filt = wrap.querySelector('.dbv2-tr-filters');
        const units = [...hidden].map(i => label(i, rows[0][i])).join(', ');
        names.innerHTML = columns.map((c, i) => {
            if (hidden.has(i)) return '';
            let h = c === 'OBS_VALUE' ? this.ui.value : this.dimLabel(c);
            if (i === valCol && units) h += ` (${units})`;
            return `<th class="dbv2-th-name" data-col="${i}">${esc(h)}<span class="dbv2-th-arrow"></span></th>`;
        }).join('');
        names.querySelectorAll('th').forEach(th => th.addEventListener('click', () => {
            const col = Number(th.dataset.col);
            const dir = (this.tableSort?.col === col && this.tableSort.dir > 0) ? -1 : 1;
            this.tableSort = { col, dir };
            this.renderTable();
        }));

        columns.forEach((c, ci) => {
            if (hidden.has(ci)) return;
            const cell = document.createElement('th');
            cell.className = 'dbv2-th-filter';
            filt.appendChild(cell);
            if (ci === valCol) {
                const box = document.createElement('div');
                box.className = 'dbv2-tf-ctl dbv2-tf-minmax';
                box.dataset.col = ci;
                let timer = null;
                for (const [key, text] of [['min', this.ui.tableFilterMin], ['max', this.ui.tableFilterMax]]) {
                    const inp = document.createElement('input');
                    inp.type = 'number'; inp.step = 'any';
                    inp.placeholder = text; inp.title = text; inp.setAttribute('aria-label', text);
                    inp.value = tf[key];
                    inp.addEventListener('input', () => {
                        tf[key] = inp.value;
                        clearTimeout(timer);
                        timer = setTimeout(redraw, 250);
                    });
                    box.appendChild(inp);
                }
                cell.appendChild(box);
            } else if (ci === timeCol) {
                const periods = [...new Set(rows.map(r => String(r[timeCol])))].sort();
                if (periods.length < 2) return;
                const box = document.createElement('div');
                box.className = 'dbv2-tf-ctl dbv2-tf-range';
                box.dataset.col = ci;
                for (const [key, text] of [['from', this.ui.tableFilterFrom], ['to', this.ui.tableFilterTo]]) {
                    const sel = document.createElement('select');
                    sel.title = text; sel.setAttribute('aria-label', text);
                    const blank = document.createElement('option');
                    blank.value = ''; blank.textContent = text.toLowerCase();
                    sel.appendChild(blank);
                    for (const t of periods) {
                        const o = document.createElement('option');
                        o.value = t; o.textContent = label(timeCol, t);
                        sel.appendChild(o);
                    }
                    sel.value = tf[key];
                    sel.addEventListener('change', () => { tf[key] = sel.value; redraw(); });
                    box.appendChild(sel);
                }
                cell.appendChild(box);
            } else {
                const vals = [...new Set(rows.map(r => String(r[ci])))]
                    .sort((a, b) => label(ci, a).localeCompare(label(ci, b)));
                if (vals.length < 2) return;
                const btn = document.createElement('button');
                btn.type = 'button';
                btn.className = 'dbv2-tf-ctl dbv2-tf-btn';
                btn.dataset.col = ci;
                btn.setAttribute('aria-haspopup', 'dialog');
                btn.setAttribute('aria-expanded', 'false');
                btn.addEventListener('click', e => {
                    e.stopPropagation();
                    this.openTablePopover(btn, ci, vals, label);
                });
                cell.appendChild(btn);
            }
        });
        // The second sticky row sits under the first one.
        const h1 = names.offsetHeight;
        if (h1) wrap.style.setProperty('--dbv2-h1', h1 + 'px');

        if (!this._tfGlobalBound) {
            this._tfGlobalBound = true;
            document.addEventListener('click', e => {
                const p = this._tfPop;
                if (p && !p.el.contains(e.target) && !p.btn.contains(e.target)) this.closeTablePopover();
            });
            document.addEventListener('keydown', e => {
                if (e.key === 'Escape' && this._tfPop) {
                    const b = this._tfPop.btn;
                    this.closeTablePopover();
                    b.focus();
                }
            });
            window.addEventListener('resize', () => this.closeTablePopover());
            document.getElementById('dbv2-table-wrap')
                .addEventListener('scroll', () => this.closeTablePopover());
        }

        // Reset button, next to the row count.
        document.getElementById('dbv2-table-reset')?.remove();
        const bar = document.querySelector('.dbv2-table-bar');
        const reset = document.createElement('button');
        reset.id = 'dbv2-table-reset';
        reset.type = 'button';
        reset.className = 'dbv2-chip-btn hidden';
        reset.textContent = this.ui.tableFilterReset;
        reset.title = this.ui.tableFilterTip;
        reset.addEventListener('click', () => {
            this.closeTablePopover();
            this.tableFilter = TableFilterCore.newFilter();
            this._tableFilterBuilt = false;
            this.renderTable();
        });
        if (bar) { bar.appendChild(reset); bar.title = this.ui.tableFilterTip; }
    }

    // ----------------------------------------------------------- filter row

    /** Current effective value of a filter dim ('' = Toate). */
    _filterValue(fd, options) {
        const current = this.userFilters[fd.column];
        if (current) return current;
        if (fd.default != null) return fd.default;
        return fd.allow_all ? '' : options[0].value;
    }

    _setFilter(column, value, rerender = true) {
        const empty = value == null || value === ''
            || (Array.isArray(value) && value.length === 0);
        if (empty) delete this.userFilters[column];
        else this.userFilters[column] = value;
        if (rerender) { this.renderFilterRow(); this.refresh(); }
        else this.refreshSoon();
    }

    _setLevel(column, levelId, fallback) {
        if (!levelId || levelId === fallback) delete this.userLevels[column];
        else this.userLevels[column] = levelId;
        this.renderFilterRow();
        this.refresh();
    }

    /** Checkbox dropdown for 7-25 options. The composer has emitted
     *  widget:'multi_select' since the beginning; nothing rendered it, so
     *  every filter on this page used to be single-value. */
    _multiSelect(wrap, fd, options, value) {
        const picked = new Set(
            (Array.isArray(value) ? value : (value ? [value] : [])).map(String));
        const det = document.createElement('details');
        det.className = 'dbv2-multi';
        const sum = document.createElement('summary');
        const caption = () => picked.size === 0 ? this.ui.all
            : picked.size === 1
                ? (options.find(o => picked.has(String(o.value)))?.label || '1')
                : this.ui.selected(picked.size);
        sum.textContent = caption();
        det.appendChild(sum);
        const list = document.createElement('div');
        list.className = 'dbv2-multi-list';
        for (const opt of options) {
            const row = document.createElement('label');
            const cb = document.createElement('input');
            cb.type = 'checkbox';
            cb.checked = picked.has(String(opt.value));
            cb.addEventListener('change', () => {
                if (cb.checked) picked.add(String(opt.value));
                else picked.delete(String(opt.value));
                sum.textContent = caption();
                this._setFilter(fd.column, [...picked], false);
            });
            row.appendChild(cb);
            row.append(' ' + opt.label);
            list.appendChild(row);
        }
        det.appendChild(list);
        wrap.appendChild(det);
    }

    /** Grain switcher: pick which level of a multi-level dimension is shown.
     *  Not a value picker — every level covers the whole dimension once. */
    _levelSwitch(wrap, column, levels, current, onPick) {
        const pills = document.createElement('span');
        pills.className = 'dbv2-pills dbv2-levels';
        for (const lv of levels) {
            const b = document.createElement('button');
            b.className = 'dbv2-pill' + (lv.level_id === current ? ' active' : '');
            b.setAttribute('aria-pressed', lv.level_id === current ? 'true' : 'false');
            b.dataset.fk = `g|${column}|${lv.level_id}`;
            b.textContent = lv.name;
            b.title = this.ui.grainTooltip(lv.n);
            b.addEventListener('click', () => onPick(lv.level_id));
            pills.appendChild(b);
        }
        wrap.appendChild(pills);
    }

    /** (Re)build the global filter row. Widget per composer hint:
     *  pill_group (few options), select (medium), typeahead (many). */
    renderFilterRow() {
        // The row is rebuilt on every change; remember the focused control so
        // keyboard users keep their place.
        const focusKey = document.activeElement?.closest?.('.dbv2-filter-row')
            ? document.activeElement.dataset.fk : null;
        document.querySelector('.dbv2-filter-row')?.remove();
        const dims = this.composition.filter_dims || [];
        const grains = this.composition.grain_dims || [];
        if (!dims.length && !grains.length) return;
        const grid = document.getElementById('dbv2-grid');
        const row = document.createElement('div');
        row.className = 'dbv2-filter-row';

        // Grain first: it changes what every tile is counting, so it reads
        // ahead of the filters that only narrow the selection.
        for (const g of grains) {
            const wrap = document.createElement('div');
            wrap.setAttribute('role', 'group');
            wrap.setAttribute('aria-label', g.label || g.column);
            wrap.className = 'dbv2-filter dbv2-grain';
            wrap.textContent = g.label || g.column;
            this._levelSwitch(wrap, g.column, g.levels,
                this.userLevels[g.column] || g.default,
                id => this._setLevel(g.column, id, g.default));
            row.appendChild(wrap);
        }

        for (const fd of dims) {
            // Composer emits data-grounded options (only values present in
            // the parquet) with the default pin; older payloads fall back
            // to metadata options.
            const options = fd.options?.length ? fd.options
                : ((this.metadata.dimensions || [])
                    .find(d => d.dim_column_name === fd.column)?.options || [])
                    .map(o => ({ label: o.label.trim(), value: o.label }));
            if (options.length < 2) continue;

            const grouped = fd.widget === 'pill_group'
                || (fd.widget === 'level_switch' && fd.levels?.length > 1);
            const wrap = document.createElement(grouped ? 'div' : 'label');
            if (grouped) { wrap.setAttribute('role', 'group'); wrap.setAttribute('aria-label', fd.label || fd.column); }
            wrap.className = 'dbv2-filter';
            wrap.textContent = fd.label || fd.column;
            const value = this._filterValue(fd, options);

            if (fd.widget === 'level_switch' && fd.levels?.length > 1) {
                this._levelSwitch(wrap, fd.column, fd.levels,
                    this.userLevels[fd.column] || fd.level,
                    id => this._setLevel(fd.column, id, fd.level));
            } else if (fd.widget === 'multi_select') {
                this._multiSelect(wrap, fd, options, value);
            } else if (fd.widget === 'pill_group') {
                const pills = document.createElement('span');
                pills.className = 'dbv2-pills';
                const entries = fd.allow_all
                    ? [{ label: this.ui.all, value: '' }, ...options] : options;
                for (const opt of entries) {
                    const b = document.createElement('button');
                    b.className = 'dbv2-pill' + (String(opt.value) === String(value) ? ' active' : '');
                    b.setAttribute('aria-pressed', String(opt.value) === String(value) ? 'true' : 'false');
                    b.dataset.fk = `p|${fd.column}|${opt.value}`;
                    b.textContent = opt.label;
                    b.addEventListener('click', () => this._setFilter(fd.column, opt.value));
                    pills.appendChild(b);
                }
                wrap.appendChild(pills);
            } else if (fd.widget === 'single_select' && options.length > 25) {
                // Typeahead over many options (CAEN-style dims)
                const input = document.createElement('input');
                const listId = `dbv2-dl-${fd.column}`;
                input.setAttribute('list', listId);
                input.className = 'dbv2-typeahead';
                const byLabel = new Map(options.map(o => [o.label, o.value]));
                input.value = options.find(o => String(o.value) === String(value))?.label || '';
                const dl = document.createElement('datalist');
                dl.id = listId;
                for (const opt of options) {
                    const o = document.createElement('option');
                    o.value = opt.label;
                    dl.appendChild(o);
                }
                input.addEventListener('change', () => {
                    const v = byLabel.get(input.value);
                    if (v != null) this._setFilter(fd.column, v);
                });
                wrap.appendChild(input);
                wrap.appendChild(dl);
            } else {
                const sel = document.createElement('select');
                sel.dataset.col = fd.column;
                sel.dataset.fk = `s|${fd.column}`;
                if (fd.allow_all) {
                    const o = document.createElement('option');
                    o.value = '';
                    o.textContent = this.ui.all;
                    sel.appendChild(o);
                }
                for (const opt of options) {
                    const o = document.createElement('option');
                    o.value = opt.value;
                    o.textContent = opt.label;
                    sel.appendChild(o);
                }
                sel.value = value;
                sel.addEventListener('change', () => this._setFilter(fd.column, sel.value));
                wrap.appendChild(sel);
            }
            row.appendChild(wrap);
        }
        // Above the grid: these controls change what every tile is counting,
        // so they have to be visible before the charts, not after them.
        if (row.children.length) (document.getElementById('dbv2-grid-section') || grid).before(row);
        if (focusKey) {
            const again = [...row.querySelectorAll('[data-fk]')].find(n => n.dataset.fk === focusKey);
            again?.focus({ preventScroll: true });
        }
    }

    syncURL() {
        const url = new URL(window.location);
        url.searchParams.delete('place');   // resolved into ?f= by applyPlaceParam
        const active = Object.fromEntries(
            Object.entries(this.userFilters).filter(([, v]) => v));
        if (Object.keys(active).length) {
            url.searchParams.set('f', JSON.stringify(active));
        } else {
            url.searchParams.delete('f');
        }
        if (Object.keys(this.userLevels).length) {
            url.searchParams.set('g', JSON.stringify(this.userLevels));
        } else {
            url.searchParams.delete('g');
        }
        // Per-tile state (filters/transform/transpose/norm/log), compacted
        const t = {};
        for (const ch of this.composition?.charts || []) {
            const st = {};
            const tf = this.tileFilters[ch.id];
            if (tf && Object.keys(tf).length) st.f = tf;
            if (this.tileTransforms[ch.id]) st.x = this.tileTransforms[ch.id];
            if (this.tileSwaps[ch.id]) st.s = 1;
            if (this.tileNorms[ch.id]) st.n = 1;
            if (this.tileLogs[ch.id]) st.l = 1;
            if (this.tileViews[ch.id]) st.v = this.tileViews[ch.id];
            if (this.tilePicks[ch.id]) st.p = this.tilePicks[ch.id];
            if (this.tileSorts[ch.id]) st.o = 1;
            if (this.tileAll[ch.id]) st.a = 1;
            if (this.tileYears[ch.id]) st.y = this.tileYears[ch.id];
            if (Object.keys(st).length) t[ch.id] = st;
        }
        if (Object.keys(t).length) url.searchParams.set('t', JSON.stringify(t));
        else url.searchParams.delete('t');
        window.history.replaceState({}, '', url);
    }
}

document.addEventListener('DOMContentLoaded', () => {
    // Mirror theme to body so ECharts theme detection (body.dataset.theme) works
    const t = document.documentElement.dataset.theme || localStorage.getItem('lens_theme') || 'dark';
    document.body.dataset.theme = t;
    new DashboardV2().init();
});
