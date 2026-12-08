/**
 * Lens — INS Data Observatory
 * A modern data exploration UI with dark/light theme and EN/RO language.
 * Reuses existing API layer + chart modules.
 */

// ---------------------------------------------------------------------------
// i18n — UI string translations
// ---------------------------------------------------------------------------
const UI = {
    ro: {
        heroTitle: 'Statistica oficială a României, mai ușor de explorat',
        heroLead: 'Seturile de date INS Tempo, cu grafice, profiluri de județ și descărcări.',
        heroSearch: 'Caută: populație, șomaj, salarii…',
        heroDatasets: 'seturi de date',
        heroObservations: 'valori',
        heroSpan: 'ani acoperiți',
        countyPick: 'Alege un județ',
        countyPlaceholder: 'Județ…',
        countyProfile: 'profil de județ',
        countyProfiles: 'Profiluri de județ',
        residents: 'locuitori',
        mapLegend: year => `Populația rezidentă, ${year} · sursa: INS, POP105A`,
        keyFigures: 'Cifre-cheie',
        toolsLabel: 'Instrumente',
        questionsTitle: 'Întrebări de pornire',
        themesTitle: 'Teme',
        featPlaces: ['Profiluri de județ', 'Populație, salarii, șomaj și natalitate pentru fiecare județ.', 'Toate județele'],
        featRecipes: ['Indicatori gata calculați', 'Indicatori pe județe, cu metoda și sursele la vedere.', 'Compară două seturi'],
        featAsk: ['Întreabă (Ask)', 'Pune o întrebare în limbaj natural; răspunsul vine cu surse. Aceleași date se pot folosi în Claude și în alți asistenți AI, prin conectorul MCP.', 'Deschide Ask', 'beta · poate cere propria cheie API', 'Conectorul MCP'],
        featDev: ['Pentru dezvoltatori', 'Acces din cod și din asistenți AI.', 'Documentația API SDMX', 'Server MCP'],
        featDims: ['Explorator de dimensiuni', 'Vezi ce dimensiuni au seturile și unde se regăsesc.', 'Deschide exploratorul'],
        noticeText: 'Versiune alfa / preview. Acesta nu este un proiect oficial al Guvernului României. Proiect independent; nu este un site oficial INS. Date preluate de pe <a href="http://statistici.insse.ro:8077/tempo-online/" target="_blank">insse.ro</a>.',
        recentlyUpdated: 'Actualizate recent',
        otherSubcategories: 'Alte subcategorii:',
        searchPlaceholder: 'Caută seturi de date, indicatori, coduri...',
        searchTrigger: 'Caută seturi de date...',
        searchEmpty: 'Tastează pentru a căuta în toate seturile de date',
        searchNoResults: 'Niciun rezultat',
        searchError: 'Eroare la căutare',
        searchLoading: 'Se încarcă rezultatele, poate dura câteva secunde…',
        noDatasets: 'Niciun set de date în această categorie',
        backExplore: '← Explorare',
        backCategories: '← Categorii',
        latestValue: 'Ultima valoare',
        overallChange: 'Variație totală',
        coverage: 'Acoperire',
        periods: 'perioade',
        categories: 'categorii',
        since: 'din',
        dataPoints: 'Puncte date',
        ofTotal: 'din',
        total: 'total',
        noData: 'Fără date',
        noDataFilters: 'Nicio dată pentru filtrele curente',
        chartError: 'Datele agregate nu s-au putut încărca. Încercați din nou.',
        datasets: 'seturi de date',
        subcategories: 'subcategorii',
        rows: 'rânduri',
        navigate: 'navighează',
        open: 'deschide',
        categoriesRoot: 'Categorii',
        largeDatasetNotice: 'Se afișează doar o selecție — setul de date are prea multe rânduri pentru afișare completă',
        aboutDataset: 'Despre acest set de date',
        definition: 'Definiție',
        methodology: 'Metodologie',
        notes: 'Observații',
        trends: 'Tendințe',
        snapshot: 'Instantaneu',
        play: 'Redare',
        pause: 'Pauză',
        noTimePanel: 'Fără dimensiune temporală',
        noSnapshotPanel: 'Fără dimensiuni categoriale',
        sidebarTitle: 'Navigare',
        sidebarFilter: 'Filtrează seturi de date...',
        showTable: 'Arată tabelul de date',
        hideTable: 'Ascunde tabelul de date',
        tableLabel: 'Date',
        seriesLabel: 'Culoare',
        xAxisLabel: 'Axă',
        colorLabel: 'Grupare',
        noneDim: 'Niciuna',
        indexMode: 'Index',
        yoyMode: 'Δ%',
        indexTooltip: 'Perioadă de bază = 100',
        yoyTooltip: 'Variație anuală %',
        yearlyMode: 'Anual',
        yearlyTooltip: 'Grupează datele pe ani',
        incompleteYear: 'an incomplet',
        zoomPresets: ['1A', '3A', '5A', 'Tot'],
        distribution: 'Distribuție',
        aboutLink: 'Despre',
        aboutTitle: 'Despre INS+',
        aboutContent: `
   
            <p><b>INS+</b> (n-am găsit încă altă rimă) este un explorator de date statistice oficiale ale României, construit pe baza datelor publice disponibile prin <a href="http://statistici.insse.ro:8077/tempo-online/" target="_blank" rel="noopener">INS TEMPO Online</a> — platforma Institutului Național de Statistică. Este un proiect <a href="https://gov2.ro/" target="_blank" rel="noopener">gov2.ro</a>.</p>
            <p><b>Disclaimer</b>: proiectul este la nivelul alfa / prototip, încă n-a trecut printr-un control riguros al calității datelor. Cu alte cuvinte, mai avem câte una alta de făcut până la lansare.</p>
            <p>Aplauze, sugestii sau dojene: <a href="mailto:cancelarie@gov2.ro">cancelarie@gov2.ro</a> sau, și mai bine: github &rarr; <a href="https://github.com/gov2-ro/tempo-ins-dump/issues/new" target="_blank" rel="noopener">gov2-ro/tempo-ins-dump</a>.</p>
            <h3>API și MCP</h3>
            <p>Datele sunt disponibile și din cod și din asistenți AI, gratuit și fără cheie:</p>
            <ul>
                <li><b>API</b> (REST JSON și SDMX 2.1): <code>https://api-ins.gov2.ro</code></li>
                <li><b>Server MCP</b> (pentru Claude, ChatGPT și alți asistenți): <code>https://api-ins.gov2.ro/mcp</code></li>
            </ul>
            <p>Documentație, exemple și configurarea conectorului: <a href="/api.html">API și MCP</a>.</p>
            <h3>Întreabă direct pe site</h3>
            <p>Pe pagina <a href="ask.html">Întreabă</a> poți pune întrebări cu propria cheie (Anthropic, OpenAI, Gemini, Mistral, DeepSeek sau xAI). Cheia trece prin serverul nostru spre furnizor și nu este salvată. Întrebările și răspunsurile sunt înregistrate, fără cheie și fără adresa IP.</p>
            <h3>Notițe și evidențieri</h3>
            <p>Pentru notițe și evidențieri, acest site folosește Pinz, încărcat de la jsDelivr (cdn.jsdelivr.net). Ca orice server care trimite fișiere, jsDelivr vede adresa IP a vizitatorului. Notițele rămân în browserul vizitatorului. Ele pleacă doar când vizitatorul le trimite prin e-mail.</p>
            <img src="img/tempo-ins.png" alt="Tempo online" style="max-width:100%; border-radius:8px; margin:16px 0;"><div style="font-size: 4rem; text-align: center;">🤷🏻‍♀️ 🏋🏻‍♀️ 🧚‍♂️ ✨ </div>
        `,
    },
    en: {
        heroTitle: "Romania's official statistics, easier to explore",
        heroLead: 'The INS Tempo datasets, with charts, county profiles and downloads.',
        heroSearch: 'Search: population, unemployment, wages…',
        heroDatasets: 'datasets',
        heroObservations: 'values',
        heroSpan: 'years covered',
        countyPick: 'Choose a county',
        countyPlaceholder: 'County…',
        countyProfile: 'county profile',
        countyProfiles: 'County profiles',
        residents: 'residents',
        mapLegend: year => `Resident population, ${year} · source: INS, POP105A`,
        keyFigures: 'Key figures',
        toolsLabel: 'Tools',
        questionsTitle: 'Starter questions',
        themesTitle: 'Themes',
        featPlaces: ['County profiles', 'Population, earnings, unemployment and births for every county.', 'All counties'],
        featRecipes: ['Ready-made indicators', 'County indicators with their method and sources in view.', 'Compare two datasets'],
        featAsk: ['Ask', 'Ask a question in plain language; the answer comes with sources. The same data works in Claude and other AI assistants through the MCP connector.', 'Open Ask', 'beta · may ask for your own API key', 'The MCP connector'],
        featDev: ['For developers', 'Access from code and from AI assistants.', 'SDMX API documentation', 'MCP server'],
        featDims: ['Dimensions explorer', 'See which dimensions the datasets have and where they recur.', 'Open the explorer'],
        noticeText: 'Alpha/preview. This is not an official Romanian Government project. Independent project; not an official INS site. Data sourced from <a href="https://insse.ro" target="_blank">insse.ro</a>.',
        recentlyUpdated: 'Recently updated',
        otherSubcategories: 'Other subcategories:',
        searchPlaceholder: 'Search datasets, indicators, codes...',
        searchTrigger: 'Search datasets...',
        searchEmpty: 'Type to search across all datasets',
        searchNoResults: 'No results',
        searchError: 'Search error',
        searchLoading: 'Loading results, this can take a few seconds…',
        noDatasets: 'No datasets in this category',
        backExplore: '← Explore',
        backCategories: '← Categories',
        latestValue: 'Latest Value',
        overallChange: 'Overall Change',
        coverage: 'Coverage',
        periods: 'periods',
        categories: 'categories',
        since: 'since',
        dataPoints: 'Data Points',
        ofTotal: 'of',
        total: 'total',
        noData: 'No data',
        noDataFilters: 'No data for current filters',
        chartError: 'Could not load the aggregated data. Try again.',
        datasets: 'datasets',
        subcategories: 'subcategories',
        rows: 'rows',
        navigate: 'navigate',
        open: 'open',
        categoriesRoot: 'Categories',
        largeDatasetNotice: 'Showing filtered view only — dataset too large for full display',
        aboutDataset: 'About this dataset',
        definition: 'Definition',
        methodology: 'Methodology',
        notes: 'Notes',
        trends: 'Trends',
        snapshot: 'Snapshot',
        play: 'Play',
        pause: 'Pause',
        noTimePanel: 'No time dimension',
        noSnapshotPanel: 'No categorical dimensions',
        sidebarTitle: 'Navigate',
        sidebarFilter: 'Filter datasets...',
        showTable: 'Show data table',
        hideTable: 'Hide data table',
        tableLabel: 'Data',
        seriesLabel: 'Color',
        xAxisLabel: 'Axis',
        colorLabel: 'Group',
        noneDim: 'None',
        indexMode: 'Index',
        yoyMode: 'Δ%',
        indexTooltip: 'Base period = 100',
        yoyTooltip: 'Year-over-year %',
        yearlyMode: 'Yearly',
        yearlyTooltip: 'Group data by year',
        incompleteYear: 'incomplete year',
        zoomPresets: ['1Y', '3Y', '5Y', 'All'],
        distribution: 'Distribution',
        aboutLink: 'About',
        aboutTitle: 'About INS+',
        aboutContent: `
            <h2>About INS+</h2>
            <p>INS+ is an explorer for Romania's official statistical data, built on public data from <a href="http://statistici.insse.ro:8077/tempo-online/" target="_blank" rel="noopener">INS TEMPO Online</a> — the platform of Romania's National Institute of Statistics. It is a <a href="https://gov2.ro/" target="_blank" rel="noopener">gov2.ro</a> project.</p>
            <p><b>Disclaimer</b>: this is work in progress, the features and data have not undergone a proper quality check yet.</p>

         <p>Contact: <a href="mailto:cancelarie@gov2.ro">cancelarie@gov2.ro</a> or <a href="https://github.com/gov2-ro/tempo-ins-dump/" target="_blank" rel="noopener">github.com/gov2-ro/tempo-ins-dump</a>.</p>
            <h3>API and MCP</h3>
            <p>The data is also available to code and to AI assistants, free and with no key:</p>
            <ul>
                <li><b>API</b> (REST JSON and SDMX 2.1): <code>https://api-ins.gov2.ro</code></li>
                <li><b>MCP server</b> (for Claude, ChatGPT and other assistants): <code>https://api-ins.gov2.ro/mcp</code></li>
            </ul>
            <p>Documentation, examples and connector setup: <a href="/api.html">API and MCP</a>.</p>
            <h3>Ask on the site</h3>
            <p>On the <a href="ask.html">Ask</a> page you can ask questions with your own key (Anthropic, OpenAI, Gemini, Mistral, DeepSeek or xAI). The key goes through our server to the provider and is not stored. Questions and answers are logged, without the key and without your IP address.</p>
            <h3>Notes and highlights</h3>
            <p>For notes and highlights, this site uses Pinz, loaded from jsDelivr (cdn.jsdelivr.net). Like any server that sends files, jsDelivr sees the visitor's IP address. The notes stay in the visitor's browser. They leave it only when the visitor sends them by email.</p>
            <img src="img/tempo-ins.png" alt="Tempo online" style="max-width:100%; border-radius:8px; margin:16px 0;">
            <div style="font-size: 4rem; text-align: center;">🤷🏻‍♀️ 🏋🏻‍♀️ 🧚‍♂️ ✨ </div>
        `,
    },
};
typeof INSLangs !== 'undefined' && INSLangs.withFallback(UI, window.INSHu?.explore);   // hu: Romanian wherever not translated

// ---------------------------------------------------------------------------
// Flag data URIs (Romania + UK) — same as duckdb-browser
// ---------------------------------------------------------------------------
const FLAG_DATA = {
    ro: 'data:image/svg+xml,%3Csvg xmlns%3D%22http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg%22 height%3D%22512%22 width%3D%22512%22%3E%3Cg fill-rule%3D%22evenodd%22 stroke-width%3D%221pt%22%3E%3Cpath fill%3D%22%2300319c%22 d%3D%22M0 0h170.666v512H0z%22%2F%3E%3Cpath fill%3D%22%23ffde00%22 d%3D%22M170.666 0h170.666v512H170.666z%22%2F%3E%3Cpath fill%3D%22%23de2110%22 d%3D%22M341.332 0h170.665v512H341.332z%22%2F%3E%3C%2Fg%3E%3C%2Fsvg%3E',
    en: 'data:image/svg+xml,%3Csvg xmlns%3D%22http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg%22 viewBox%3D%220 0 60 60%22%3E%3Crect width%3D%2260%22 height%3D%2260%22 fill%3D%22%23012169%22%2F%3E%3Cpath d%3D%22M0%200l60%2060M60%200L0%2060%22 stroke%3D%22%23fff%22 stroke-width%3D%2212%22%2F%3E%3Cpath d%3D%22M0%200l60%2060M60%200L0%2060%22 stroke%3D%22%23C8102E%22 stroke-width%3D%228%22%2F%3E%3Cpath d%3D%22M30%200v60M0%2030h60%22 stroke%3D%22%23fff%22 stroke-width%3D%2220%22%2F%3E%3Cpath d%3D%22M30%200v60M0%2030h60%22 stroke%3D%22%23C8102E%22 stroke-width%3D%2212%22%2F%3E%3C%2Fsvg%3E',
};

// ---------------------------------------------------------------------------
// Theme icons (emojis)
// ---------------------------------------------------------------------------
const THEME_ICONS = {
    'briefcase': '💼',
    'trending-up': '📈',
    'users': '👥',
    'compass': '🧭',
    'heart': '❤️',
    'book': '📚',
    'leaf': '🌿',
    'factory': '🏭',
};

// Category images (mapped by top-level code) — PNGs in /img/themes/
// Note: '3' (Finances) and '4' (Justice) have no matching icon yet
const CATEGORY_IMGS = {
    '1': '1 society.png',                      // A. STATISTICA SOCIALA
    '2': '2 economy.png',                      // B. STATISTICA ECONOMICA
    '5': '4 environment.png',                  // E. MEDIU INCONJURATOR
    '6': '6 transport.png',                    // F. UTILITATI PUBLICE
    '7': '7 sustainable development.png',      // G. DEZVOLTARE DURABILA 2020
    '8': '7 sustainable development.png',      // H. DEZVOLTARE DURABILA 2030
};

// ECharts lens themes + init patch moved to the shared js/echarts-theme.js
// (loaded by index.html and dataset-v2.html before the chart modules).


// ---------------------------------------------------------------------------
// Category color palette
// ---------------------------------------------------------------------------
const CAT_COLORS = [
    '#818cf8', '#f472b6', '#34d399', '#fbbf24', '#60a5fa',
    '#a78bfa', '#fb923c', '#22d3ee', '#e879f9', '#f87171',
    '#84cc16', '#94a3b8', '#14b8a6', '#ec4899', '#8b5cf6', '#f59e0b',
];

function catColor(index) { return CAT_COLORS[index % CAT_COLORS.length]; }

function _exportPng(chart, filename) {
    const url = chart.getDataURL({ type: 'png', pixelRatio: 2, backgroundColor: 'transparent' });
    const a = document.createElement('a');
    a.href = url; a.download = `${filename}.png`; a.click();
}


// ---------------------------------------------------------------------------
// Main application
// ---------------------------------------------------------------------------
class LensApp {
    constructor() {
        this.metadata = null;   // full dataset metadata from API
        this.profile = null;    // view profile JSON
        this.data = null;       // current chart data
        this.chartConfig = null;
        this.charts = [];       // active ECharts instances
        this.categories = null; // category tree cache
        this.drillStack = [];   // breadcrumb navigation stack
        this.searchIdx = -1;    // keyboard nav index in search results

        // Two-panel chart state
        this.timeChartType = 'line';      // current type in time panel
        this.snapshotChartType = null;     // current type in snapshot panel (auto-determined)
        this.selectedPeriodIdx = -1;       // -1 = latest period
        this.playInterval = null;          // auto-advance timer
        this.panelSetup = null;            // result of determinePanelSetup()
        this.timeTransform = null;         // null | 'index' | 'yoy'

        // Drill filter/sort state
        this.drillSort = 'updated';
        this.drillFilters = {};  // { granularity, has_geo, has_gender, has_age }

        // Sidebar state
        this._sidebarLoaded = false;

        // Theme, language & view mode from localStorage
        const savedTheme = localStorage.getItem('lens_theme');
        const osPrefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
        this.theme = savedTheme || (osPrefersDark ? 'dark' : 'light');
        const urlLang = new URLSearchParams(window.location.search).get('lang');
        this.lang = INSLangs.valid(urlLang) ? urlLang : INSLangs.norm(localStorage.getItem('lens_lang'));
        this.dsViewMode = localStorage.getItem('lens_ds_view') || 'grid';

        this.init();
    }

    /** Shortcut to get current UI strings */
    get ui() { return UI[this.lang] || UI.ro; }

    // --- Init ---------------------------------------------------------------
    async init() {
        this.applyTheme();
        this.applyLang();
        this.bindEvents();
        this.bindThemeAndLang();
        // Footer notice is always shown, independent of notice bar state
        const footerNotice = document.getElementById('footer-notice');
        if (footerNotice) footerNotice.innerHTML = this.ui.noticeText;
        const params = new URLSearchParams(location.search);
        const code = params.get('code');
        const page = params.get('page');
        // URL-restored dashboard state (consumed on first showDashboard call)
        this._urlTChart  = params.get('tchart') || null;
        this._urlSChart  = params.get('schart') || null;
        this._urlPeriod  = params.get('period') || null;
        this._urlTAgg    = params.get('tagg');   // '1' = yearly aggregation turned on
        this._urlTZoom   = params.get('tzoom') || null;  // '1y'|'3y'|'5y'|'all'
        const tmode = params.get('tmode');
        if (tmode === 'index' || tmode === 'yoy') this.timeTransform = tmode;
        this._urlFilters = {};
        try { const f = params.get('filters'); if (f) this._urlFilters = JSON.parse(f); } catch {}
        this._urlCat = params.get('cat') || null;
        // Restore drill sort/filters from URL
        const urlSort = params.get('sort');
        if (urlSort && ['updated','name','rows','dims','options'].includes(urlSort)) this.drillSort = urlSort;
        const urlGran = params.get('gran');
        if (urlGran) this.drillFilters.granularity = urlGran;
        if (params.get('has_geo') === 'true') this.drillFilters.has_geo = true;
        if (params.get('has_gender') === 'true') this.drillFilters.has_gender = true;
        if (params.get('has_age') === 'true') this.drillFilters.has_age = true;
        const lnk = document.getElementById('about-link');
        if (lnk) lnk.textContent = this.ui.aboutLink;
        if (page === 'about') {
            this.showAbout();
        } else if (code) {
            this.showDashboardV1(code);
        } else {
            this.showBrowse();
            // Deep-linked search (?q=tag from dashboard-v2 tag chips)
            const q = params.get('q');
            if (q) this.openSearch(q);
        }
    }

    bindEvents() {
        // Search trigger
        document.getElementById('search-trigger').addEventListener('click', () => this.openSearch());
        document.getElementById('search-backdrop').addEventListener('click', () => this.closeSearch());
        document.getElementById('search-input').addEventListener('input', e => this.onSearchInput(e.target.value));

        // Keyboard shortcuts
        document.addEventListener('keydown', e => {
            if (e.key === '/' && !e.ctrlKey && !e.metaKey &&
                document.activeElement.tagName !== 'INPUT' && document.activeElement.tagName !== 'SELECT') {
                e.preventDefault();
                this.openSearch();
            }
            if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
                e.preventDefault();
                this.openSearch();
            }
            if (e.key === 'Escape') this.closeSearch();
            // Arrow nav in search
            if (!document.getElementById('search-overlay').classList.contains('hidden')) {
                if (e.key === 'ArrowDown') { e.preventDefault(); this.moveSearchIdx(1); }
                if (e.key === 'ArrowUp') { e.preventDefault(); this.moveSearchIdx(-1); }
                if (e.key === 'Enter') { e.preventDefault(); this.selectSearchItem(); }
            }
        });

        // Back button
        document.getElementById('back-btn').addEventListener('click', () => this.showBrowse());

        // About link + button (SPA — prevent full reload)
        document.getElementById('about-link').addEventListener('click', e => {
            e.preventDefault();
            this.showAbout();
        });
        document.getElementById('about-btn').addEventListener('click', () => this.showAbout());
        document.getElementById('panel-back').addEventListener('click', () => {
            if (this.drillStack.length > 1) {
                this.drillStack.pop();
                const parent = this.drillStack[this.drillStack.length - 1];
                this.drillCategory(parent.cat, parent.colorIdx, false);
            } else {
                this.drillStack = [];
                this.showCategoryGrid();
            }
        });

        // Resize charts
        window.addEventListener('resize', () => {
            for (const c of this.charts) {
                if (c && !c.isDisposed()) c.resize();
            }
        });

        // Dataset view toggle (grid/list)
        const viewToggle = document.getElementById('view-toggle');
        if (viewToggle) {
            this._syncViewToggleIcon();
            viewToggle.addEventListener('click', () => {
                this.dsViewMode = this.dsViewMode === 'grid' ? 'list' : 'grid';
                localStorage.setItem('lens_ds_view', this.dsViewMode);
                this._syncViewToggleIcon();
                // Re-render current dataset list if visible
                const list = document.getElementById('dataset-list');
                if (list && this._lastDrillDatasets) {
                    this._renderDatasetEntries(list, this._lastDrillDatasets);
                }
            });
        }

        this.initSidebar();
        this.initTableToggle();
    }

    _syncViewToggleIcon() {
        const gridIcon = document.querySelector('.view-icon-grid');
        const listIcon = document.querySelector('.view-icon-list');
        if (!gridIcon || !listIcon) return;
        // Show the icon of the mode you'd switch TO
        if (this.dsViewMode === 'grid') {
            gridIcon.classList.add('hidden');
            listIcon.classList.remove('hidden');
        } else {
            gridIcon.classList.remove('hidden');
            listIcon.classList.add('hidden');
        }
    }

    // --- Theme & Language ----------------------------------------------------
    bindThemeAndLang() {
        document.getElementById('theme-toggle').addEventListener('click', () => {
            this.theme = this.theme === 'dark' ? 'light' : 'dark';
            localStorage.setItem('lens_theme', this.theme);
            this.applyTheme();
            this.reRenderCharts();
        });

        document.getElementById('lang-toggle').addEventListener('click', () => {
            this.lang = INSLangs.chosen(this.lang);
            localStorage.setItem('lens_lang', this.lang);
            const url = new URL(location.href);
            if (this.lang !== 'ro') url.searchParams.set('lang', this.lang);
            else url.searchParams.delete('lang');
            history.replaceState(null, '', url);
            this.applyLang();
            // Clear caches (names depend on lang)
            this.categories = null;
            this._sidebarLoaded = false;
            // Re-render sidebar tree if open
            const sidebar = document.getElementById('lens-sidebar');
            if (sidebar && !sidebar.classList.contains('hidden')) {
                document.getElementById('sidebar-tree').innerHTML = '';
                this.renderSidebar();
            }
            // Re-render current view
            const code = new URLSearchParams(location.search).get('code');
            if (code) {
                this.showDashboardV1(code);
            } else {
                this.showBrowse();
            }
        });
    }

    applyTheme() {
        document.body.dataset.theme = this.theme;
        document.documentElement.dataset.theme = this.theme;
        const sunIcon = document.getElementById('theme-icon-sun');
        const moonIcon = document.getElementById('theme-icon-moon');
        if (this.theme === 'light') {
            sunIcon.classList.add('hidden');
            moonIcon.classList.remove('hidden');
        } else {
            sunIcon.classList.remove('hidden');
            moonIcon.classList.add('hidden');
        }
    }

    applyLang() {
        document.documentElement.lang = this.lang;
        const nextLang = INSLangs.next(this.lang);
        document.getElementById('lang-label').textContent = nextLang.toUpperCase();
        localizeChrome(this.lang);
        const flagEl = document.getElementById('lang-flag');
        if (flagEl) flagEl.src = FLAG_DATA[nextLang] || '';
        document.getElementById('search-trigger').querySelector('span').textContent = this.ui.searchTrigger;
        document.getElementById('search-input').placeholder = this.ui.searchPlaceholder;
        const sidebarTitle = document.getElementById('sidebar-title');
        if (sidebarTitle) sidebarTitle.textContent = this.ui.sidebarTitle;
        const sidebarFilter = document.getElementById('sidebar-search-input');
        if (sidebarFilter) sidebarFilter.placeholder = this.ui.sidebarFilter;
        const tablePanelLabel = document.getElementById('table-panel-label');
        if (tablePanelLabel) tablePanelLabel.textContent = this.ui.tableLabel;
        const tableToggleLabel = document.getElementById('table-toggle-label');
        if (tableToggleLabel) {
            const panelHidden = document.getElementById('table-panel')?.classList.contains('hidden');
            tableToggleLabel.textContent = panelHidden ? this.ui.showTable : this.ui.hideTable;
        }
        const footerNotice = document.getElementById('footer-notice');
        if (footerNotice) footerNotice.innerHTML = this.ui.noticeText;
        const aboutLink = document.getElementById('about-link');
        if (aboutLink) aboutLink.textContent = this.ui.aboutLink;
        document.getElementById('search-nav-hint').textContent = this.ui.navigate;
        document.getElementById('search-open-hint').textContent = this.ui.open;
        document.getElementById('footer-dims').textContent = this.lang === 'en' ? 'Dimensions' : this.lang === 'hu' ? 'Dimenziók' : 'Dimensiuni';
        // Re-render about page if currently shown
        if (!document.getElementById('about-view').classList.contains('hidden')) {
            document.getElementById('about-content').innerHTML = `<div class="about-page">${this.ui.aboutContent}</div>`;
        }
    }

    /** Dispose and re-create all charts (needed after theme change) */
    reRenderCharts() {
        if (this.data && this.chartConfig && this.panelSetup) {
            this.disposeCharts();
            this.renderTimeChart();
            this.renderSnapshotChart();
        }
    }

    // --- Navigation ---------------------------------------------------------
    navigate(code, page) {
        const url = new URL(location.href);
        url.searchParams.delete('code');
        url.searchParams.delete('page');
        url.searchParams.delete('cat');
        if (code) url.searchParams.set('code', code);
        if (page) url.searchParams.set('page', page);
        history.pushState({}, '', url);
    }

    // --- About view ---------------------------------------------------------
    showAbout() {
        document.body.classList.remove('landing-page', 'catalog-page');
        document.getElementById('page-loader')?.classList.add('hidden');
        this.navigate(null, 'about');
        this.disposeCharts();
        document.getElementById('browse-view').classList.add('hidden');
        document.getElementById('dashboard-view').classList.add('hidden');
        document.getElementById('about-view').classList.remove('hidden');
        document.getElementById('back-btn').classList.remove('hidden');
        document.getElementById('back-btn').textContent = this.ui.backExplore;

        const el = document.getElementById('about-content');
        el.innerHTML = `<div class="about-page">${this.ui.aboutContent}</div>`;
        this._updatePageMeta(null);
        document.title = `${this.ui.aboutTitle} — INS+`;

        // Update footer link label
        const lnk = document.getElementById('about-link');
        if (lnk) lnk.textContent = this.ui.aboutLink;
        window.Pinz && window.Pinz.refresh();  // Pinz: repaint notes for the new view
    }

    // --- Browse view --------------------------------------------------------
    async showBrowse() {
        const version = this._overviewVersion = (this._overviewVersion || 0) + 1;
        this.navigate(null);
        document.body.classList.add('landing-page');
        this.closeSidebar();
        this.disposeCharts();
        this.hideTableToggleRow();
        this._updatePageMeta(null);

        document.getElementById('browse-view').classList.remove('hidden');
        document.getElementById('dashboard-view').classList.add('hidden');
        document.getElementById('about-view').classList.add('hidden');
        document.getElementById('back-btn').classList.add('hidden');

        const [catResp, summary] = await Promise.all([
            this.categories ? Promise.resolve(null) : API.getCategories({ lang: this.lang }),
            API.getCorpusSummary({ lang: this.lang }),
        ]);
        if (this._overviewVersion !== version) return;
        if (catResp) this.categories = catResp.tree;


        this.headlines = summary.headlines || [];
        this.recentlyUpdated = summary.recently_updated || [];
        this.latestUpdates = summary.latest_updates || [];
        this.renderNoticeBar();
        this.renderHero();
        this.renderQuestions();

        document.getElementById('page-loader')?.classList.add('hidden');
        this.showCategoryGrid();
        if (this._urlCat) {
            const target = this._urlCat;
            this._urlCat = null;
            await this._restoreDrillFromUrl(target);
        }
        window.Pinz && window.Pinz.refresh();
    }

    showCategoryGrid() {
        this._overviewVersion = (this._overviewVersion || 0) + 1;
        this.renderQuestions();
        document.body.classList.add('landing-page');
        document.body.classList.remove('catalog-page');
        document.getElementById('category-grid').classList.remove('hidden');
        document.getElementById('dataset-panel').classList.add('hidden');
        document.getElementById('facet-bar')?.classList.add('hidden');
        this.drillStack = [];

        // One overview: a category holds its themes (two chart previews, their
        // subsections and recent updates), then its remaining subsections.
        const paths = new Map();
        const walk = (nodes, trail) => nodes.forEach(node => {
            paths.set(node.code, [...trail, node]);
            walk(node.children || [], [...trail, node]);
        });
        walk(this.categories, []);
        const recent = (this.recentlyUpdated || []).map(ds => ({ ds, codes: (paths.get(ds.context_code) || []).map(n => n.code) }));
        // Each update is listed once, at the first theme or category that claims
        // it; a section shows its 3 latest (the API already keeps 30 days).
        const take = claims => recent.filter(r => !r.placed && claims(r.codes))
            .map(r => { r.placed = true; return r.ds; }).slice(0, 3);

        const themed = document.createElement('div');
        themed.className = 'landing-themed';
        const rest = document.createElement('div');
        rest.className = 'landing-rest';
        this.categories.forEach((cat, i) => {
            const themes = (this.headlines || []).filter(t => paths.get(t.context_code)?.[0] === cat);
            (themes.length ? themed : rest).appendChild(this.categorySection(cat, i, themes, paths, take));
        });
        const grid = document.getElementById('category-grid');
        grid.replaceChildren(themed, rest);
        const unplaced = take(() => true);
        if (unplaced.length) grid.appendChild(this.recentLines(unplaced));
    }

    categorySection(cat, i, themes, paths, take) {
        const section = document.createElement('div');
        section.className = 'cat-section';
        const imgFile = CATEGORY_IMGS[cat.code];
        const imgTag = imgFile ? `<img class="cat-section-img" src="/img/themes/${encodeURIComponent(imgFile)}" alt="" aria-hidden="true">` : '';
        const header = document.createElement('div');
        header.className = 'cat-section-header';
        header.innerHTML = `
            ${imgTag}
            <div class="cat-section-title">
                <span class="cat-section-name">${this.shortName(cat.name)}</span>
                <span class="cat-section-meta"><strong>${cat.total_datasets || 0}</strong> ${this.ui.datasets} · <strong>${cat.children.length}</strong> ${this.ui.subcategories}</span>
            </div>
        `;
        header.addEventListener('click', () => this.drillCategory(cat, i));
        section.appendChild(header);

        if (themes.length) {
            const grid = document.createElement('div');
            grid.className = 'headlines-grid';
            for (const theme of themes) {
                const trail = paths.get(theme.context_code);
                grid.appendChild(this.themeBlock(theme, trail, i, take(codes => codes.includes(theme.context_code))));
            }
            section.appendChild(grid);
        }
        const themeCodes = new Set(themes.map(t => t.context_code));
        const others = cat.children.filter(child => !themeCodes.has(child.code));
        if (others.length && (themes.length || cat.children.length > 1)) {
            const links = this.subcatLinks(others, [cat], i);
            if (themes.length) links.insertAdjacentHTML('afterbegin', `<span class="cat-other-label">${this.ui.otherSubcategories}</span>`);
            section.appendChild(links);
        }
        const updates = take(codes => codes[0] === cat.code);
        if (updates.length) section.appendChild(this.recentLines(updates));
        return section;
    }

    /** A theme's two chart previews, its subsections and its recent updates. */
    themeBlock(theme, trail, catIdx, updates) {
        const lang = this.lang;
        const section = document.createElement('section');
        section.className = 'headline-theme';
        section.dataset.context = theme.context_code;
        section.innerHTML = `<a class="headline-theme-header" href="/?cat=${theme.context_code}${lang === 'en' ? '&lang=en' : ''}">
            <span class="headline-theme-icon">${THEME_ICONS[theme.icon] || '📊'}</span>
            <span class="headline-theme-label">${_escHtml(theme.theme_label)}</span><span class="headline-theme-arrow">›</span></a>
            <div class="headline-cards"></div>`;
        const cards = section.lastElementChild;
        theme.indicators.slice(0, 2).forEach(ind => cards.appendChild(this.teaserCard(ind)));
        this.themeCards(theme).then(indicators => {
            if (!cards.isConnected || this.lang !== lang) return;
            cards.replaceChildren(...indicators.slice(0, 2).map(ind => this.teaserCard(ind)));
        });
        const node = trail.at(-1);
        if (node.children?.length > 1) section.appendChild(this.subcatLinks(node.children, trail, catIdx));
        if (updates.length) section.appendChild(this.recentLines(updates));
        return section;
    }

    /** Inline subsection links. A plain click drills down in place; the href
     *  keeps open-in-new-tab and copy-link working. */
    subcatLinks(children, trail, catIdx) {
        const wrap = document.createElement('div');
        wrap.className = 'cat-subcats';
        children = [...children].sort((a, b) => (b.total_datasets || 0) - (a.total_datasets || 0));
        children.forEach((child, ci) => {
            const path = [...trail, child];
            const link = document.createElement('a');
            link.className = 'cat-subcat';
            link.href = `/?cat=${path.map(c => c.code).join(':')}${this.lang !== 'ro' ? `&lang=${this.lang}` : ''}`;
            link.innerHTML = `<span class="cat-subcat-name">${this.shortName(child.name)}</span> <span class="cat-subcat-count">(${child.total_datasets})</span>`;
            link.addEventListener('click', e => {
                if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
                e.preventDefault();
                this.drillStack = path.slice(0, -1).map((cat, depth) => ({ cat, colorIdx: depth ? 0 : catIdx }));
                this.drillCategory(child, 0);
            });
            // Item and separator wrap as one unit, so no line starts with '·'.
            const item = document.createElement('span');
            item.className = 'cat-subcat-item';
            item.appendChild(link);
            if (ci < children.length - 1) item.insertAdjacentHTML('beforeend', '<span class="cat-subcat-sep">·</span>');
            wrap.appendChild(item);
        });
        return wrap;
    }

    /** Recently updated datasets, one per line: change, title, code · date. */
    recentLines(datasets) {
        const box = document.createElement('div');
        box.className = 'recent-lines';
        const en = this.lang === 'en';
        box.innerHTML = `<div class="recent-lines-label">${this.ui.recentlyUpdated}</div>` + datasets.map(ds => {
            const g = ds.yoy_growth_latest;
            const dir = g != null ? (g > 0 ? 'up' : g < 0 ? 'down' : 'flat')
                : ds.trend_direction === 'increasing' ? 'up' : ds.trend_direction === 'decreasing' ? 'down' : 'flat';
            const change = { up: '↑', down: '↓', flat: '→' }[dir] + (g ? ` ${Math.abs(g).toFixed(1)}%` : '');
            return `<a class="recent-line" href="/dataset/${encodeURIComponent(ds.matrix_code)}${this.lang !== 'ro' ? `?lang=${this.lang}` : ''}" title="${_escHtml(ds.matrix_name)}">
                <span class="recent-trend ${dir}">${change}</span>
                <span class="recent-name">${_escHtml(ds.matrix_name)}</span>
                <span class="recent-meta"><span class="recent-code">${_escHtml(ds.matrix_code)} · </span>${_escHtml(ds.ultima_actualizare || '')}</span></a>`;
        }).join('');
        return box;
    }

    // --- Landing page sections ------------------------------------------------
    renderNoticeBar() {
        const bar = document.getElementById('notice-bar');
        if (!bar) return;
        if (localStorage.getItem('notice-dismissed')) { bar.classList.add('hidden'); return; }
        document.getElementById('notice-text').innerHTML = this.ui.noticeText;
        bar.classList.remove('hidden');
        document.getElementById('notice-close').onclick = () => {
            bar.classList.add('hidden');
            localStorage.setItem('notice-dismissed', '1');
        };
    }

    static KEY_FIGURES = ['FOM106F', 'AMG130M', 'POP201A_judete', 'TUR104G'];

    /** Home hero: a short heading and a search field that opens the search overlay.
     *  The corpus figures, the county map and the county picker are off the home for now
     *  (renderCountyMap and renderCountyPicker stay, without a caller). */
    renderHero() {
        const ui = this.ui;
        const hero = document.getElementById('landing-hero');
        hero.innerHTML = `<h1 class="landing-title">${ui.heroTitle}</h1>
            <button type="button" class="landing-search">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
                <span>${ui.heroSearch}</span><kbd>/</kbd></button>`;
        hero.querySelector('.landing-search').addEventListener('click', () => this.openSearch());
        document.getElementById('landing-questions-title').textContent = ui.questionsTitle;
        document.getElementById('landing-themes-title').textContent = ui.themesTitle;
        this.renderKeyFigures();
        this.renderLatestUpdates();
        this.renderTools();
    }

    /** Home key figures: four of the summary's headline indicators, by dataset code. */
    renderKeyFigures() {
        const host = document.getElementById('landing-figures');
        const all = (this.headlines || []).flatMap(t => t.indicators || []);
        const picks = LensApp.KEY_FIGURES.map(code => all.find(ind => ind.code === code)).filter(Boolean);
        host.hidden = !picks.length;
        host.querySelector('h2').textContent = this.ui.keyFigures;
        host.querySelector('.headline-cards').replaceChildren(...picks.map(ind => this.teaserCard(ind)));
    }

    /** Home: the two datasets INS updated last, whatever their age. */
    renderLatestUpdates() {
        const host = document.getElementById('landing-updates');
        const q = this.lang !== 'ro' ? `?lang=${this.lang}` : '';
        host.hidden = !this.latestUpdates?.length;
        host.innerHTML = `<span class="landing-line-label">${this.ui.recentlyUpdated}</span>` + (this.latestUpdates || []).map(ds =>
            `<a href="/dataset/${encodeURIComponent(ds.matrix_code)}${q}" title="${_escHtml(ds.matrix_name)}"><span class="landing-update-name">${_escHtml(ds.matrix_name)}</span>
                <span class="landing-update-meta">${_escHtml(ds.matrix_code)} · ${_escHtml(ds.ultima_actualizare || '')}</span></a>`).join('');
    }

    /** Home: one line of links to the site's tools. */
    renderTools() {
        const ui = this.ui, en = this.lang === 'en', q = this.lang !== 'ro' ? `?lang=${this.lang}` : '';
        const host = document.getElementById('landing-tools');
        host.setAttribute('aria-label', ui.toolsLabel);
        host.innerHTML = [
            [`/places${q}`, ui.featPlaces[0], ui.featPlaces[1]],
            [`/compare.html${q}`, ui.featRecipes[0], ui.featRecipes[1]],
            [`/ask.html${q}`, ui.featAsk[0], ui.featAsk[1]],
            [`/?page=about${this.lang !== 'ro' ? `&lang=${this.lang}` : ''}`, ui.featAsk[4], ui.featAsk[1]],
            [`/dimensions-explorer.html${q}`, ui.featDims[0], ui.featDims[1]],
        ].map(([href, text, title]) => `<a href="${href}" title="${_escHtml(title)}">${text} →</a>`).join('');
    }

    /** County tile map: each tile links to its county profile; shaded by resident
     *  population when every tile has a value for one common year, otherwise unshaded. */
    async renderCountyMap() {
        const lang = this.lang;
        const map = document.querySelector('#landing-hero .landing-map');
        const legend = document.querySelector('#landing-hero .landing-map-legend');
        map.setAttribute('aria-label', this.ui.countyProfiles);
        legend.replaceChildren();
        let counties;
        try { counties = await this.places(); } catch { map.replaceChildren(); return; }
        if (this.lang !== lang) return;
        const names = new Map(counties.map(p => [p.slug, p.name]));
        const q = lang !== 'ro' ? `?lang=${lang}` : '';
        map.innerHTML = Object.entries(CountyTiles.TILES).filter(([, [slug]]) => names.has(slug))
            .map(([code, [slug, col, row]]) => {
                const label = _escHtml(`${names.get(slug)} — ${this.ui.countyProfile}`);
                return `<a class="landing-tile" href="/place/county/${slug}${q}" data-slug="${slug}" style="grid-column:${col};grid-row:${row}" aria-label="${label}" title="${label}">${code}</a>`;
            }).join('');

        let pop;
        try { pop = (await API.fetch('/reference/population', { level: 'county' })).population || {}; }
        catch (e) { console.warn('Population unavailable, map left unshaded:', e); return; }
        if (this.lang !== lang || !map.isConnected) return;
        const bySlug = new Map(Object.entries(pop).map(([name, years]) => [CountyTiles.slugify(name), years]));
        const tiles = [...map.querySelectorAll('.landing-tile')];
        const years = tiles.map(t => Object.keys(bySlug.get(t.dataset.slug) || {}));
        const year = tiles.length ? years.reduce((a, ys) => a.filter(y => ys.includes(y))).sort().at(-1) : null;
        const values = tiles.map(t => year ? bySlug.get(t.dataset.slug)[year] : null);
        if (!year || values.some(v => !Number.isFinite(v))) return;
        const { breaks, stepOf } = CountyTiles.steps(values);
        if (!breaks.length) return;
        tiles.forEach((t, i) => {
            t.dataset.step = stepOf(values[i]);
            t.title += ` · ${formatNumber(values[i], 0)} ${this.ui.residents} (${year})`;
        });
        const edges = [null, ...breaks, null];
        legend.innerHTML = `<div class="landing-legend-steps">${edges.slice(0, -1).map((lo, i) => {
            const hi = edges[i + 1];
            const text = lo == null ? `< ${formatNumber(hi, 0)}` : hi == null ? `≥ ${formatNumber(lo, 0)}` : `${formatNumber(lo, 0)}–${formatNumber(hi, 0)}`;
            return `<span><i class="landing-swatch" data-step="${i}"></i>${text}</span>`;
        }).join('')}</div><div class="landing-legend-note">${_escHtml(this.ui.mapLegend(year))}</div>`;
    }

    /** The places list, fetched once (names do not depend on the language). */
    places() {
        this._places ||= API.fetch('/places').then(r => (r.places || []).filter(p => p.type === 'county'))
            .catch(e => { this._places = null; throw e; });
        return this._places;
    }

    /** County picker under the map: the fallback for small screens. */
    async renderCountyPicker() {
        const en = this.lang === 'en';
        const host = document.querySelector('#landing-hero .landing-county');
        host.innerHTML = `<a href="/places${this.lang !== 'ro' ? `?lang=${this.lang}` : ''}">${this.ui.countyProfiles} →</a>
            <select aria-label="${this.ui.countyPick}"><option value="">${this.ui.countyPlaceholder}</option></select>`;
        const sel = host.querySelector('select');
        sel.addEventListener('change', () => {
            if (sel.value) location.href = `/place/county/${encodeURIComponent(sel.value)}${this.lang !== 'ro' ? `?lang=${this.lang}` : ''}`;
        });
        try {
            const counties = await this.places();
            sel.insertAdjacentHTML('beforeend', [...counties].sort((a, b) => a.name.localeCompare(b.name, 'ro'))
                .map(p => `<option value="${_escHtml(p.slug)}">${_escHtml(p.name)}</option>`).join(''));
        } catch (e) { console.warn('Places unavailable:', e); }
    }

    renderQuestions(cat = null) {
        this.activeCategory = cat;
        const host = document.getElementById('entry-points');
        const theme = (this.headlines || []).find(t => t.context_code === cat?.code);
        host.innerHTML = ThemeOverviews.questions(theme?.theme || 'general', this.lang,
            cat && !theme ? ThemeOverviews.clean(cat.name).toLocaleLowerCase() : '');
        this.renderThemeNav();
    }

    renderThemeNav() {
        const nav = document.getElementById('theme-nav');
        if (!nav) return;
        const en = this.lang === 'en';
        const active = this.activeCategory;
        nav.innerHTML = `<a href="/${this.lang !== 'ro' ? `?lang=${this.lang}` : ''}"${!active ? ' aria-current="page"' : ''}>General</a>`;
        for (const theme of this.headlines || []) {
            const a = document.createElement('a');
            a.href = `/?cat=${theme.context_code}${this.lang !== 'ro' ? `&lang=${this.lang}` : ''}`;
            a.innerHTML = `<span class="theme-nav-icon" aria-hidden="true">${THEME_ICONS[theme.icon] || '📊'}</span>${_escHtml(theme.theme_label)}`;
            if (active && (active.code === theme.context_code || this.drillStack.some(c => c.cat.code === theme.context_code))) a.setAttribute('aria-current','page');
            nav.appendChild(a);
        }
        const all = document.createElement('a');
        all.href = `/${this.lang !== 'ro' ? `?lang=${this.lang}` : ''}#category-grid`;
        all.textContent = en ? 'All themes ↓' : this.lang === 'hu' ? 'Minden téma ↓' : 'Toate temele ↓';
        nav.appendChild(all);
    }

    teaserCard(ind) {
        const card = document.createElement('a');
        card.className = 'headline-card';
        const params = new URLSearchParams();
        if (this.lang !== 'ro') params.set('lang', this.lang);
        const filters = ind.filters || ind.provenance?.filters;
        if (filters && Object.keys(filters).length) params.set('f',JSON.stringify(filters));
        card.href = `/dataset/${encodeURIComponent(ind.code)}${params.size ? '?' + params : ''}`;
        const context = (ind.context || []).join(' · ');
        const label = ind.code === 'CON104S' && ind.format === 'percent'
            ? (this.lang === 'en' ? 'GDP deflator · quarterly change' : this.lang === 'hu' ? 'GDP-deflátor · negyedéves változás' : 'Deflator PIB · variație trimestrială') : ind.label;
        const unit = ind.format === 'percent' ? (ind.unit || '').replace(/^%\s*/, '') : ind.unit || '';
        if (ind.change_pct != null || isComputedValue(ind.provenance)
                || (ind.code === 'CON104S' && ind.format === 'percent')) card.title = derivedTip(this.lang);
        card.innerHTML = `<div class="headline-card-info">
            <div class="headline-label" title="${_escHtml(label)}">${_escHtml(label)}</div>
            ${context ? `<div class="teaser-context">${_escHtml(context)}</div>` : ''}
            <div class="headline-value-row"><span class="headline-value">${this._formatHeadlineValue(ind.value, ind.format)}</span>
                <span class="headline-unit">${_escHtml(unit)}</span></div></div>
            ${this._renderSparkline(ind.sparkline, ind.change_pct, ind.sparkline_periods)}
            <div class="headline-footer"><span class="headline-period">${_escHtml(ind.period)} · ${_escHtml(ind.code)}</span>
                ${ind.change_pct != null ? `<span class="headline-change ${ind.change_pct >= 0 ? 'up' : 'down'}">${ind.change_pct >= 0 ? '↑' : '↓'} ${Math.abs(ind.change_pct).toFixed(1)}%</span>` : ''}</div>`;
        return card;
    }

    themeCards(theme) {
        this._themeCards ||= new Map();
        const key = `${this.lang}:${theme.context_code}`;
        if (!this._themeCards.has(key)) this._themeCards.set(key, ThemeOverviews.theme(theme,this.lang));
        return this._themeCards.get(key);
    }

    _drillToContext(contextCode) {
        // Find the category node matching this context_code and drill into it
        if (!this.categories) return;
        const findCat = (nodes) => {
            for (let i = 0; i < nodes.length; i++) {
                if (nodes[i].code === contextCode) return { cat: nodes[i], idx: i };
                if (nodes[i].children) {
                    const found = findCat(nodes[i].children);
                    if (found) return found;
                }
            }
            return null;
        };
        const result = findCat(this.categories);
        if (result) this.drillCategory(result.cat, result.idx);
    }

    _renderSparkline(data, changePct, periods) {
        // Older snapshots have no period metadata: omit the undated chart.
        if (!periods || periods.length !== data?.length || data.length < 3) return '';
        const fill = changePct != null ? (changePct >= 0 ? 'var(--green)' : 'var(--red)') : 'var(--text-3)';
        const min = Math.min(...data);
        const max = Math.max(...data);
        const range = max - min || 1;
        const w = 100, h = 30, pad = 1;
        const points = data.map((v, i) => {
            const x = pad + (i / (data.length - 1)) * (w - 2 * pad);
            const y = h - pad - ((v - min) / range) * (h - 2 * pad);
            return `${x.toFixed(1)},${y.toFixed(1)}`;
        });
        const polyline = points.join(' ');
        const fillPoly = `${points[0].split(',')[0]},${h} ${polyline} ${points[points.length-1].split(',')[0]},${h}`;
        return `<div class="headline-trend"><svg aria-hidden="true" class="headline-sparkline" viewBox="0 0 ${w} ${h}" preserveAspectRatio="none">
            <polygon points="${fillPoly}" fill="${fill}" />
            <polyline points="${polyline}" />
        </svg><div class="chart-range"><span>${_escHtml(periods[0])}</span><span>${_escHtml(periods[periods.length - 1])}</span></div></div>`;
    }

    _formatHeadlineValue(value, format) {
        if (value == null) return '—';
        switch (format) {
            case 'currency':
                return formatNumber(value, value >= 10 ? 0 : 1);
            case 'percent':
                return value.toFixed(1) + '%';
            case 'index':
                return value.toFixed(1);
            case 'number':
            default:
                if (Math.abs(value) >= 1_000_000) return (value / 1_000_000).toFixed(1) + ' mil.';
                if (Math.abs(value) >= 10_000) return formatNumber(Math.round(value), 0);
                return formatNumber(value, value % 1 === 0 ? 0 : 1);
        }
    }

    async renderThemeStats(code) {
        const container = document.getElementById('theme-stats');
        if (!container) return;
        container.classList.add('hidden');
        try {
            const data = await API.getCategorySummary(code, { lang: this.lang });
            if (!data || !data.datasets) { container.classList.add('hidden'); return; }

            const timeSpan = data.time_span ? `${data.time_span.min}–${data.time_span.max}` : '—';
            const trends = data.trends || {};
            const trendTotal = (trends.up || 0) + (trends.down || 0) + (trends.flat || 0) + (trends.volatile || 0);
            const trendLabel = trendTotal ? `↑${trends.up || 0} ↓${trends.down || 0}` : '—';

            container.innerHTML = `
                <div class="theme-stat-card">
                    <div class="theme-stat-value">${formatNumber(data.datasets, 0)}</div>
                    <div class="theme-stat-label">${this.ui.datasets}</div>
                </div>
                <div class="theme-stat-card">
                    <div class="theme-stat-value">${data.observations ? formatNumber(data.observations, 0) : '—'}</div>
                    <div class="theme-stat-label">${this.lang === 'hu' ? 'megfigyelés' : this.lang !== 'en' ? 'observații' : 'observations'}</div>
                </div>
                <div class="theme-stat-card">
                    <div class="theme-stat-value">${timeSpan}</div>
                    <div class="theme-stat-label">${this.lang === 'hu' ? 'időtartam' : this.lang !== 'en' ? 'interval' : 'time span'}</div>
                </div>
                <div class="theme-stat-card">
                    <div class="theme-stat-value">${trendLabel}</div>
                    <div class="theme-stat-label">${this.lang === 'hu' ? 'tendenciák' : this.lang !== 'en' ? 'tendințe' : 'trends'}</div>
                </div>
            `;
            container.classList.remove('hidden');
        } catch (e) {
            container.classList.add('hidden');
        }
    }

    async renderThemeHeadlines(cat, version) {
        const container = document.getElementById('theme-headlines');
        const theme = (this.headlines || []).find(t => t.context_code === cat.code);
        container.innerHTML = '<div class="headline-cards"><span class="teaser-loading">…</span></div>';
        container.classList.remove('hidden');
        try {
            let cards = theme ? await this.themeCards(theme) : await ThemeOverviews.category(cat,this.lang,4);
            if (this._overviewVersion !== version) return;
            if (cards.length < 4 && theme) {
                const extra = await ThemeOverviews.category(cat,this.lang,4);
                if (this._overviewVersion !== version) return;
                cards = [...cards, ...extra.filter(c => !cards.some(k => k.code === c.code))].slice(0,4);
            }
            container.firstElementChild.replaceChildren(...cards.map(card => this.teaserCard(card)));
            container.classList.toggle('hidden', !cards.length);
        } catch { if (this._overviewVersion === version) container.classList.add('hidden'); }
    }

    /** Recursive search for a category by code in the loaded categories tree. */
    _findCategoryByCode(code, tree = null) {
        const cats = tree || this.categories || [];
        for (const cat of cats) {
            if (cat.code === code) return cat;
            if (cat.children?.length) {
                const found = this._findCategoryByCode(code, cat.children);
                if (found) return found;
            }
        }
        return null;
    }

    /** Restore drill stack from a colon-separated cat URL param (e.g. "E:E1"). */
    async _restoreDrillFromUrl(catPath) {
        const codes = catPath.split(':').filter(Boolean);
        if (!codes.length) return;
        this.drillStack = [];
        for (let i = 0; i < codes.length - 1; i++) {
            const cat = this._findCategoryByCode(codes[i]);
            if (cat) this.drillStack.push({ cat, colorIdx: 0 });
        }
        const lastCat = this._findCategoryByCode(codes[codes.length - 1]);
        if (lastCat) {
            this.drillStack.push({cat:lastCat,colorIdx:0});
            await this.drillCategory(lastCat, 0, false);
        }
    }

    async drillCategory(cat, colorIdx, pushToStack = true) {
        document.body.classList.remove('landing-page');
        document.body.classList.add('catalog-page');
        const version = this._overviewVersion = (this._overviewVersion || 0) + 1;
        if (pushToStack) this.drillStack.push({ cat, colorIdx });
        this.renderQuestions(cat);

        // Sync drill path to URL (replaceState — no history spam)
        const catPath = this.drillStack.map(e => e.cat.code).join(':');
        const _url = new URL(location.href);
        _url.searchParams.delete('code');
        _url.searchParams.delete('page');
        _url.searchParams.set('cat', catPath);
        history.replaceState(null, '', _url);

        // Update page title + meta tags for category
        this._updatePageMeta({ type: 'category', cat, catPath });

        document.getElementById('category-grid').classList.add('hidden');
        const panel = document.getElementById('dataset-panel');
        panel.classList.remove('hidden');
        document.getElementById('panel-back').textContent =
            this.drillStack.length > 1 ? '← ' + this.drillStack[this.drillStack.length - 2].cat.name : this.ui.backCategories;
        document.getElementById('panel-title').textContent = cat.name;
        document.getElementById('panel-count').textContent = `${cat.total_datasets || 0} ${this.ui.datasets}`;

        this.renderBreadcrumbs();
        this.renderFacetBar();
        this.renderThemeStats(cat.code);
        this.renderThemeHeadlines(cat, version);

        const list = document.getElementById('dataset-list');
        list.innerHTML = '<div class="skeleton" style="height:200px;margin:8px 0"></div>';

        // Fetch datasets for this category (use ancestor filter, respecting current sort/filters)
        const resp = await API.getDatasets({
            ancestor: cat.code, limit: 100,
            sort: this.drillSort, lang: this.lang,
            ...this.drillFilters,
        });
        if (this._overviewVersion !== version) return;
        list.innerHTML = '';

        // Show subcategory cards first (if any)
        if (cat.children && cat.children.length > 0) {
            const subcatGrid = document.createElement('div');
            subcatGrid.className = 'subcat-grid';
            for (const child of cat.children) {
                const card = document.createElement('section');
                card.className = 'subcat-card';
                const link = document.createElement('a');
                link.className = 'subcat-name';
                link.href = `/?cat=${this.drillStack.map(e => e.cat.code).concat(child.code).join(':')}${this.lang !== 'ro' ? `&lang=${this.lang}` : ''}`;
                link.textContent = ThemeOverviews.clean(child.name);
                card.appendChild(link);
                const preview = document.createElement('div');
                preview.className = 'subcat-teasers';
                preview.innerHTML = '<span class="teaser-loading">…</span>';
                card.appendChild(preview);
                const count = document.createElement('span');
                count.className = 'subcat-count';
                count.textContent = `${child.total_datasets || 0} ${this.ui.datasets}`;
                card.appendChild(count);
                ThemeOverviews.category(child,this.lang).then(cards => {
                    if (!preview.isConnected || this._overviewVersion !== version) return;
                    preview.replaceChildren(...cards.map(ind => this.teaserCard(ind)));
                    if (!cards.length) preview.textContent = this.lang === 'en' ? 'Open indicators →' : this.lang === 'hu' ? 'Mutatók megnyitása →' : 'Vezi indicatorii →';
                }).catch(() => { if (preview.isConnected) preview.replaceChildren(); });
                subcatGrid.appendChild(card);
            }
            list.appendChild(subcatGrid);
        }

        if (resp.datasets.length === 0 && (!cat.children || cat.children.length === 0)) {
            list.innerHTML = `<div class="search-empty">${this.ui.noDatasets}</div>`;
            return;
        }

        this._lastDrillDatasets = resp.datasets;
        this._renderDatasetEntries(list, resp.datasets);
    }

    _renderDatasetEntries(list, datasets) {
        // Remove existing dataset entries (keep subcat-grid if present)
        list.querySelectorAll('.ds-row, .ds-grid-card, .ds-grid').forEach(el => el.remove());

        if (this.dsViewMode === 'grid') {
            const grid = document.createElement('div');
            grid.className = 'ds-grid';
            datasets.forEach((ds, i) => {
                const card = document.createElement('div');
                card.className = 'ds-grid-card';
                card.style.animationDelay = `${Math.min(i * 0.02, 0.5)}s`;
                card.addEventListener('click', () => this.showDashboard(ds.matrix_code));
                card.innerHTML = `
                    <span class="ds-grid-code">${ds.matrix_code}</span>
                    <span class="ds-grid-name">${ds.matrix_name}</span>
                    <div class="ds-grid-meta">
                        ${ds.time_range ? `<span class="ds-badge">${ds.time_range}</span>` : ''}
                        ${ds.archetype ? `<span class="ds-badge">${ds.archetype}</span>` : ''}
                        ${ds.row_count ? `<span class="ds-badge">${formatNumber(ds.row_count, 0)} ${this.ui.rows}</span>` : ''}
                    </div>
                `;
                grid.appendChild(card);
            });
            list.appendChild(grid);
        } else {
            datasets.forEach((ds, i) => {
                const row = document.createElement('div');
                row.className = 'ds-row';
                row.style.animationDelay = `${Math.min(i * 0.02, 0.5)}s`;
                row.addEventListener('click', () => this.showDashboard(ds.matrix_code));
                row.innerHTML = `
                    <span class="ds-code">${ds.matrix_code}</span>
                    <span class="ds-name">${ds.matrix_name}</span>
                    <span class="ds-badges">
                        ${ds.time_range ? `<span class="ds-badge">${ds.time_range}</span>` : ''}
                        ${ds.archetype ? `<span class="ds-badge">${ds.archetype}</span>` : ''}
                        ${ds.row_count ? `<span class="ds-badge">${formatNumber(ds.row_count, 0)} ${this.ui.rows}</span>` : ''}
                    </span>
                `;
                list.appendChild(row);
            });
        }
    }

    renderBreadcrumbs() {
        let bc = document.getElementById('breadcrumb-trail');
        if (!bc) {
            bc = document.createElement('div');
            bc.id = 'breadcrumb-trail';
            bc.className = 'breadcrumb-trail';
            const panelHeader = document.querySelector('#dataset-panel .panel-header');
            panelHeader.insertAdjacentElement('afterend', bc);
        }
        bc.innerHTML = '';

        // Root link
        const root = document.createElement('span');
        root.className = 'breadcrumb-item breadcrumb-link';
        root.textContent = this.ui.categoriesRoot;
        root.addEventListener('click', () => { this.drillStack = []; this.showCategoryGrid(); });
        bc.appendChild(root);

        this.drillStack.forEach((entry, i) => {
            const sep = document.createElement('span');
            sep.className = 'breadcrumb-sep';
            sep.textContent = '›';
            bc.appendChild(sep);

            const crumb = document.createElement('span');
            crumb.textContent = this.shortName(entry.cat.name);
            if (i < this.drillStack.length - 1) {
                crumb.className = 'breadcrumb-item breadcrumb-link';
                crumb.addEventListener('click', () => {
                    this.drillStack = this.drillStack.slice(0, i + 1);
                    this.drillCategory(entry.cat, entry.colorIdx, false);
                });
            } else {
                crumb.className = 'breadcrumb-item breadcrumb-current';
            }
            bc.appendChild(crumb);
        });
    }

    renderFacetBar() {
        const bar = document.getElementById('facet-bar');
        if (!bar) return;
        bar.classList.remove('hidden');
        bar.innerHTML = '';

        const sortOptions = [
            { key: 'updated', label: 'Updated' },
            { key: 'name',    label: 'Name' },
            { key: 'rows',    label: 'Records' },
            { key: 'dims',    label: 'Dims' },
            { key: 'options', label: 'Options' },
        ];

        // Sort pills group
        const sortGroup = document.createElement('div');
        sortGroup.className = 'facet-group';
        const sortLabel = document.createElement('span');
        sortLabel.className = 'facet-label';
        sortLabel.textContent = 'Sort:';
        sortGroup.appendChild(sortLabel);
        sortOptions.forEach(({ key, label }) => {
            const pill = document.createElement('button');
            pill.className = 'sort-pill' + (this.drillSort === key ? ' active' : '');
            pill.textContent = label;
            pill.addEventListener('click', () => {
                this.drillSort = key;
                this._syncDrillUrl();
                const top = this.drillStack[this.drillStack.length - 1];
                if (top) this.drillCategory(top.cat, top.colorIdx, false);
            });
            sortGroup.appendChild(pill);
        });
        bar.appendChild(sortGroup);

        // Separator
        const sep1 = document.createElement('div');
        sep1.className = 'facet-sep';
        bar.appendChild(sep1);

        // Granularity group
        const granGroup = document.createElement('div');
        granGroup.className = 'facet-group';
        const granLabel = document.createElement('span');
        granLabel.className = 'facet-label';
        granLabel.textContent = 'Period:';
        granGroup.appendChild(granLabel);
        [['', 'All'], ['annual', 'Annual'], ['monthly', 'Monthly'], ['quarterly', 'Quarterly']].forEach(([val, label]) => {
            const chip = document.createElement('button');
            const active = (val === '' && !this.drillFilters.granularity) || (val && this.drillFilters.granularity === val);
            chip.className = 'facet-chip' + (active ? ' active' : '');
            chip.textContent = label;
            chip.addEventListener('click', () => {
                if (val) this.drillFilters.granularity = val;
                else delete this.drillFilters.granularity;
                this._syncDrillUrl();
                const top = this.drillStack[this.drillStack.length - 1];
                if (top) this.drillCategory(top.cat, top.colorIdx, false);
            });
            granGroup.appendChild(chip);
        });
        bar.appendChild(granGroup);

        // Separator
        const sep2 = document.createElement('div');
        sep2.className = 'facet-sep';
        bar.appendChild(sep2);

        // Has: toggles group
        const hasGroup = document.createElement('div');
        hasGroup.className = 'facet-group';
        const hasLabel = document.createElement('span');
        hasLabel.className = 'facet-label';
        hasLabel.textContent = 'Has:';
        hasGroup.appendChild(hasLabel);
        [['has_geo', 'Geo'], ['has_gender', 'Gender'], ['has_age', 'Age']].forEach(([key, label]) => {
            const chip = document.createElement('button');
            chip.className = 'facet-chip' + (this.drillFilters[key] ? ' active' : '');
            chip.textContent = label;
            chip.addEventListener('click', () => {
                if (this.drillFilters[key]) delete this.drillFilters[key];
                else this.drillFilters[key] = true;
                this._syncDrillUrl();
                const top = this.drillStack[this.drillStack.length - 1];
                if (top) this.drillCategory(top.cat, top.colorIdx, false);
            });
            hasGroup.appendChild(chip);
        });
        bar.appendChild(hasGroup);

        // Clear all (if any filter active)
        const hasActiveFilters = Object.keys(this.drillFilters).length > 0 || this.drillSort !== 'updated';
        if (hasActiveFilters) {
            const sep3 = document.createElement('div');
            sep3.className = 'facet-sep';
            bar.appendChild(sep3);
            const clear = document.createElement('span');
            clear.className = 'facet-clear';
            clear.textContent = '× Clear';
            clear.addEventListener('click', () => {
                this.drillSort = 'updated';
                this.drillFilters = {};
                this._syncDrillUrl();
                const top = this.drillStack[this.drillStack.length - 1];
                if (top) this.drillCategory(top.cat, top.colorIdx, false);
            });
            bar.appendChild(clear);
        }
    }

    _syncDrillUrl() {
        const url = new URL(location.href);
        if (this.drillSort === 'updated') url.searchParams.delete('sort');
        else url.searchParams.set('sort', this.drillSort);
        if (this.drillFilters.granularity) url.searchParams.set('gran', this.drillFilters.granularity);
        else url.searchParams.delete('gran');
        ['has_geo', 'has_gender', 'has_age'].forEach(k => {
            if (this.drillFilters[k]) url.searchParams.set(k, 'true');
            else url.searchParams.delete(k);
        });
        history.replaceState(null, '', url);
    }

    // --- Dashboard view -----------------------------------------------------

    /** Dataset navigation lands on dashboard-v2, the canonical dataset page.
     *  The v1 renderer below stays reachable at /?code= — linked from the
     *  v2 toolbar ("← v1") for comparison. */
    showDashboard(code) {
        const langQ = this.lang !== 'ro' ? `&lang=${this.lang}` : '';
        window.location.href = `/dataset-v2.html?code=${code}${langQ}`;
    }

    async showDashboardV1(code) {
        document.body.classList.remove('landing-page', 'catalog-page');
        document.getElementById('page-loader')?.classList.add('hidden');
        this.navigate(code);
        this.disposeCharts();
        this.stopPlay();

        document.getElementById('browse-view').classList.add('hidden');
        document.getElementById('dashboard-view').classList.remove('hidden');
        document.getElementById('back-btn').classList.remove('hidden');
        document.getElementById('back-btn').textContent = this.ui.backExplore;
        this.hideTable();
        this.showTableToggleRow();

        // Show loading skeletons
        document.getElementById('dash-header').innerHTML =
            '<div class="skeleton" style="height:28px;width:60%;margin-bottom:12px"></div>' +
            '<div class="skeleton" style="height:18px;width:40%"></div>';
        document.getElementById('insights-row').innerHTML =
            '<div class="insight-card skeleton" style="height:90px"></div>'.repeat(4);
        document.getElementById('time-chart').innerHTML =
            '<div class="chart-loading">Loading data...</div>';
        document.getElementById('snapshot-chart').innerHTML = '';
        document.getElementById('time-pills').innerHTML = '';
        document.getElementById('snapshot-pills').innerHTML = '';
        document.getElementById('period-nav').innerHTML = '';
        document.getElementById('filter-strip').innerHTML = '';

        try {
            // Load metadata + profile in parallel
            const [meta, profile] = await Promise.all([
                API.getDataset(code, { lang: this.lang }),
                API.getViewProfile(code),
            ]);
            this.metadata = meta;
            this.profile = profile;
            this.chartConfig = meta.chart_config;
            this.buildValueMap();

            this.panelSetup = this.determinePanelSetup();
            // Pair-aware default selection. The pair API (chart_config.pair) encodes
            // the curated complementary recommendation: place pair.primary in its
            // natural panel and pair.complement in the other. Fall back to per-panel
            // best-score from ranked_charts when pair is null or doesn't fit.
            const _chartAlias = { 'bar_vertical': 'bar' };
            const _ranked = this.chartConfig?.ranked_charts || [];
            const _pair = this.chartConfig?.pair;

            const _findInTime = (ct) => {
                const n = _chartAlias[ct] || ct;
                return this.panelSetup.timeChartTypes.includes(n) ? n : null;
            };
            const _findInSnap = (ct) =>
                this.panelSetup.snapshotChartTypes.includes(ct) ? ct : null;

            let _timeDefault = null, _snapDefault = null;
            if (_pair) {
                // primary belongs in its natural panel; complement goes to the other
                const primaryInSnap = _findInSnap(_pair.primary);
                if (primaryInSnap) {
                    _snapDefault = primaryInSnap;
                    _timeDefault = _findInTime(_pair.complement);
                } else {
                    _timeDefault = _findInTime(_pair.primary);
                    _snapDefault = _findInSnap(_pair.complement);
                }
            }
            // Fill any unfilled panel via best-score fallback
            if (!_timeDefault) {
                const _bestTime = _ranked.find(r => _findInTime(r.chart_type));
                _timeDefault = _bestTime ? _findInTime(_bestTime.chart_type) : (this.panelSetup.timeChartTypes[0] || 'line');
            }
            if (!_snapDefault) {
                const _bestSnap = _ranked.find(r => _findInSnap(r.chart_type));
                _snapDefault = _bestSnap ? _bestSnap.chart_type : (this.panelSetup.snapshotChartTypes[0] || null);
            }
            this.timeChartType = _timeDefault;
            this.snapshotChartType = _snapDefault;
            this.selectedPeriodIdx = -1; // latest

            // Yearly aggregation is OFF by default: show the finest periodicity, as the
            // composer does (C12). The user may turn it on; a partial last year is labelled.
            // time_granularity lives in meta.profile (matrix_profiles), not the view profile
            const _gran = this.metadata?.profile?.time_granularity;
            this.timeGranularity = _gran || null;
            this.yearlyAgg = false;
            this.timeZoomPreset = 'all';  // default: the whole series

            // Restore URL state (first load only — consumed below)
            const setup = this.panelSetup;
            if (this._urlTChart && setup.timeChartTypes.includes(this._urlTChart))
                this.timeChartType = this._urlTChart;
            if (this._urlSChart && setup.snapshotChartTypes.includes(this._urlSChart))
                this.snapshotChartType = this._urlSChart;
            if (this._urlPeriod) {
                const pidx = setup.periods.findIndex(p => p.id === this._urlPeriod);
                if (pidx >= 0) this.selectedPeriodIdx = pidx;
            }
            if (this._urlTAgg !== null) this.yearlyAgg = this._urlTAgg === '1';
            if (this._urlTZoom) this.timeZoomPreset = this._urlTZoom;
            this._urlTChart = null;
            this._urlSChart = null;
            this._urlPeriod = null;
            this._urlTAgg = null;
            this._urlTZoom = null;

            this.renderDashHeader();
            this._updatePageMeta(this.metadata);
            this.renderInfoPanel();
            this.renderFilters();
            this.renderTimePanel();
            this.renderSnapshotPanel();
            this.highlightSidebarDataset(code);
            await this.fetchAndRender();
            this._urlFilters = {}; // consume after first render
            window.Pinz && window.Pinz.refresh();
        } catch (err) {
            // Old `X_judet` link: the dataset was folded into X_localitate (DP-07)
            const next = err.status === 404 ? await API.judetSuccessor(code) : null;
            if (next) { window.location.replace(API.codeSwapUrl(window.location.href, code, next)); return; }
            document.getElementById('dash-header').innerHTML =
                `<div class="dash-title" style="color:var(--red)">Error loading dataset: ${_escHtml(err.message)}</div>`;
        }
    }

    renderDashHeader() {
        const m = this.metadata;
        const cfg = m.chart_config || {};
        const profile = m.profile || {};

        const timeRange = profile.time_year_min && profile.time_year_max
            ? `${profile.time_year_min}–${profile.time_year_max}` : null;

        // Build category breadcrumb path
        let pathHtml = '';
        if (m.context_path && m.context_path.length > 0) {
            const crumbs = m.context_path.map((p) => {
                const label = this.shortName(p.name);
                return `<span class="dash-crumb-link" data-code="${p.code}">${label}</span>`;
            });
            pathHtml = `<div class="dash-breadcrumbs">${crumbs.join('<span class="dash-crumb-sep">›</span>')}</div>`;
        }

        const header = document.getElementById('dash-header');
        header.innerHTML = `
            ${pathHtml}
            <div class="dash-title-row">
                <div class="dash-title">
                    ${m.matrix_name}
                    <span class="dash-code">${m.matrix_code}</span>
                </div>
                <div class="dash-download">
                    <a class="dl-btn v2-badge" href="/dataset-v2.html?code=${m.matrix_code}" title="${this.lang === 'en' ? 'Open shape-driven dashboard (v2)' : this.lang === 'hu' ? 'Az adaptív irányítópult megnyitása (v2)' : 'Deschide dashboard-ul adaptiv (v2)'}">v2 ↗</a>
                    <a class="dl-btn" href="http://statistici.insse.ro/tempoins/index.jsp?page=tempo3&lang=${this.lang === 'en' ? 'en' : 'ro'}&ind=${m.parent_matrix_code || m.matrix_code}" target="_blank" rel="noopener" title="${this.lang === 'en' ? 'View on INS TEMPO Online' : 'Vezi pe INS TEMPO Online'}">INS ↗</a>
                    ${API.isStatic ? '' : `<a class="dl-btn" href="/sdmx/2.1/data/INS,${m.matrix_code}/" target="_blank" rel="noopener" title="SDMX-ML 2.1 data feed">SDMX ↗</a>`}
                    <button class="dl-btn" id="dl-csv-btn">↓ CSV</button>
                    <button class="dl-btn" id="dl-xlsx-btn">↓ XLSX</button>
                </div>
            </div>
            <div class="dash-meta">
                ${cfg.archetype ? `<span class="meta-pill archetype">${cfg.archetype}</span>` : ''}
                ${profile.time_granularity ? `<span class="meta-pill time">${profile.time_granularity}</span>` : ''}
                ${timeRange ? `<span class="meta-pill time">${timeRange}</span>` : ''}
                ${m.row_count ? `<span class="meta-pill rows">${formatNumber(m.row_count, 0)} rows</span>` : ''}
                ${m.ultima_actualizare ? `<span class="meta-pill updated">Updated ${m.ultima_actualizare}</span>` : ''}
            </div>
        `;

        // Download buttons: raw observations for the current filters/language
        // (not the chart sample); preflight reports row count or rejection.
        const dlBtn = (id, fmt) => header.querySelector(id).addEventListener('click', ev =>
            API.download(m.matrix_code, fmt, this.lang, this.getFilters(), ev.currentTarget));
        dlBtn('#dl-csv-btn', 'csv');
        dlBtn('#dl-xlsx-btn', 'xlsx');

        // Bind breadcrumb clicks → navigate to category drill
        header.querySelectorAll('.dash-crumb-link').forEach(el => {
            el.addEventListener('click', async () => {
                const targetCode = el.dataset.code;
                const pathCodes = [];
                for (const p of m.context_path) {
                    pathCodes.push(p.code);
                    if (p.code === targetCode) break;
                }
                this._urlCat = pathCodes.join(':');
                await this.showBrowse();
            });
        });
    }

    /**
     * Update document.title and meta/OG tags.
     * Pass null to reset to landing-page defaults.
     * Pass { type: 'category', cat, catPath } for category/theme pages.
     * Pass a dataset metadata object for dataset pages.
     */
    _updatePageMeta(m) {
        const setMeta = (sel, val) => {
            const el = document.querySelector(sel);
            if (el) el.setAttribute('content', val);
        };
        const en = this.lang === 'en';
        if (!m) {
            document.title = en ? 'INS+ — Romanian Statistical Data' : this.lang === 'hu' ? 'INS+ — Romániai statisztikai adatok' : 'INS+ — Date statistice România';
            const defDesc = en
                ? 'Explore over 1,900 official Romanian statistical datasets. Labor, economy, demographics, tourism and more — from INS TEMPO Online.'
                : 'Explorați peste 1900 de seturi de date statistice oficiale din România. Cifre pentru forța de muncă, economie, demografie, turism și multe altele — date de la INS Tempo Online, prezentate mai accesibil.';
            const defTitle = en ? 'INS+ Statistical Data' : this.lang === 'hu' ? 'INS+ Statisztikai adatok' : 'INS+ Date statistice';
            const defShort = en
                ? 'Explore over 1,900 official Romanian statistical datasets.'
                : 'Explorați peste 1900 de seturi de date statistice oficiale din România — cifre pentru forța de muncă, economie, demografie, turism și multe altele.';
            setMeta('meta[name="description"]', defDesc);
            setMeta('meta[property="og:title"]', defTitle);
            setMeta('meta[property="og:description"]', defShort);
            setMeta('meta[property="og:url"]', 'https://ins.gov2.ro/');
            setMeta('meta[name="twitter:title"]', defTitle);
            setMeta('meta[name="twitter:description"]', defShort);
            return;
        }
        if (m.type === 'category') {
            const { cat, catPath } = m;
            const count = cat.total_datasets || 0;
            const pageTitle = en ? `${cat.name} — INS+ Statistics` : this.lang === 'hu' ? `${cat.name} — INS+ Statisztikák` : `${cat.name} — INS+ Statistici`;
            const description = en
                ? `${count} statistical datasets in category ${cat.name}. Official Romanian data, INS TEMPO Online.`
                : `${count} seturi de date statistice în categoria ${cat.name}. Date oficiale INS România, TEMPO Online.`;
            const pageUrl = `https://ins.gov2.ro/?cat=${encodeURIComponent(catPath)}`;
            document.title = pageTitle;
            setMeta('meta[name="description"]', description);
            setMeta('meta[property="og:title"]', pageTitle);
            setMeta('meta[property="og:description"]', description);
            setMeta('meta[property="og:url"]', pageUrl);
            setMeta('meta[name="twitter:title"]', pageTitle);
            setMeta('meta[name="twitter:description"]', description);
            return;
        }
        const profile = m.profile || {};
        const timeRange = profile.time_year_min && profile.time_year_max
            ? ` (${profile.time_year_min}–${profile.time_year_max})` : '';
        const updatedPart = m.ultima_actualizare
            ? (en ? `. Updated ${m.ultima_actualizare}` : this.lang === 'hu' ? `. Frissítve: ${m.ultima_actualizare}` : `. Actualizat ${m.ultima_actualizare}`)
            : '';
        const description = en
            ? `INS+ ${m.matrix_code}: ${m.matrix_name}${timeRange}. Official Romanian statistics, INS TEMPO Online${updatedPart}.`
            : `INS+ ${m.matrix_code}: ${m.matrix_name}${timeRange}. Date statistice oficiale România, INS TEMPO Online${updatedPart}.`;
        const pageTitle = `${m.matrix_name} — INS+ ${m.matrix_code}`;
        const pageUrl = `https://ins.gov2.ro/?code=${m.matrix_code}`;

        document.title = pageTitle;
        setMeta('meta[name="description"]', description);
        setMeta('meta[property="og:title"]', pageTitle);
        setMeta('meta[property="og:description"]', description);
        setMeta('meta[property="og:url"]', pageUrl);
        setMeta('meta[name="twitter:title"]', pageTitle);
        setMeta('meta[name="twitter:description"]', description);
    }

    renderInfoPanel() {
        const m = this.metadata;
        const panel = document.getElementById('info-panel');
        const definitie = m.definitie?.trim();
        const metodologie = m.metodologie?.trim();
        const observatii = m.observatii?.trim();

        if (!definitie && !metodologie && !observatii) {
            panel.classList.add('hidden');
            return;
        }

        panel.classList.remove('hidden');
        panel.innerHTML = `
            <button class="info-toggle" id="info-toggle" aria-expanded="false">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>
                ${this.ui.aboutDataset || 'About this dataset'}${this.lang === 'en' ? ' <span class="info-lang-note">RO</span>' : ''}
                <svg class="info-chevron" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="6 9 12 15 18 9"/></svg>
            </button>
            <div class="info-body hidden" id="info-body">
                ${definitie ? `<div class="info-section"><strong>${this.ui.definition || 'Definition'}</strong><p>${definitie}</p></div>` : ''}
                ${metodologie ? `<div class="info-section"><strong>${this.ui.methodology || 'Methodology'}</strong><p>${metodologie}</p></div>` : ''}
                ${observatii ? `<div class="info-section"><strong>${this.ui.notes || 'Notes'}</strong><p>${observatii}</p></div>` : ''}
            </div>
        `;

        document.getElementById('info-toggle').addEventListener('click', () => {
            const body = document.getElementById('info-body');
            const btn = document.getElementById('info-toggle');
            const expanded = !body.classList.contains('hidden');
            body.classList.toggle('hidden', expanded);
            btn.setAttribute('aria-expanded', String(!expanded));
            btn.querySelector('.info-chevron').style.transform = expanded ? '' : 'rotate(180deg)';
        });
    }

    // --- Two-panel setup -----------------------------------------------------

    /**
     * Analyze dataset dimensions to determine what each panel shows.
     * Returns: { hasTimePanel, hasSnapshotPanel, timeDim, timeSeriesDim,
     *   snapXDim, snapSeriesDim, timeChartTypes, snapshotChartTypes, filterDims, periods }
     */
    determinePanelSetup() {
        const dims = this.metadata?.dimensions || [];
        const profile = this.profile;
        const singletons = profile?.dimensions?.singleton_dims || [];
        const cfg = this.chartConfig || {};
        const archetype = cfg.archetype;

        // Classify dimensions
        const timeDimObj = dims.find(d => d.dim_type === 'time');
        const geoDimObj = dims.find(d => d.dim_type === 'geo');
        const unitDims = dims.filter(d => d.dim_type === 'unit').map(d => d.dim_column_name);
        const singletonSet = new Set(singletons);

        // Non-time, non-unit, non-singleton dims with more than 1 option
        const categoryDims = dims.filter(d =>
            d.dim_type !== 'time' && d.dim_type !== 'unit' &&
            !singletonSet.has(d.dim_column_name) && d.option_count > 1
        );

        // Time panel
        const hasTimePanel = !!timeDimObj;
        const timeDim = timeDimObj?.dim_column_name || null;

        // Pick best series dim for time panel: prefer 2-6 values, then lowest cardinality
        let timeSeriesDim = null;
        if (hasTimePanel && categoryDims.length > 0) {
            const candidates = categoryDims.filter(d => d.option_count >= 2 && d.option_count <= 6);
            if (candidates.length > 0) {
                // Prefer residence/gender dims, then small cardinality
                const preferred = candidates.find(d => ['residence', 'gender'].includes(d.dim_type))
                    || candidates.find(d => d.option_count <= 4);
                timeSeriesDim = (preferred || candidates[0]).dim_column_name;
            } else {
                // Pick lowest cardinality
                const sorted = [...categoryDims].sort((a, b) => a.option_count - b.option_count);
                timeSeriesDim = sorted[0].dim_column_name;
            }
        }

        // Snapshot panel
        const hasSnapshotPanel = categoryDims.length > 0;
        let snapXDim = null, snapSeriesDim = null;

        if (hasSnapshotPanel) {
            // Sort by cardinality descending → highest cardinality = x-axis
            const sorted = [...categoryDims].sort((a, b) => b.option_count - a.option_count);
            snapXDim = sorted[0].dim_column_name;
            if (sorted.length > 1) {
                // Prefer gender/residence for series (color), then 2nd highest cardinality
                const remaining = sorted.slice(1);
                const preferred = remaining.find(d => ['residence', 'gender'].includes(d.dim_type));
                snapSeriesDim = (preferred || remaining[0]).dim_column_name;
            }
        }

        // Time chart types
        const seriesDimMeta = timeSeriesDim ? dims.find(d => d.dim_column_name === timeSeriesDim) : null;
        const seriesCount = seriesDimMeta ? (seriesDimMeta.option_count || 0) : 0;
        // Stacking adds parts up: a non-additive measure (rates, %, indices) has no stacked view (C08).
        const nonAdditive = this.metadata?.measure === 'non_additive';
        const timeChartTypes = hasTimePanel
            ? (nonAdditive ? ['line', 'bar'] : ['line', 'bar', 'area_stacked', 'stacked_bar']) : [];
        // small_multiples is the right primary for time + medium-cardinality categorical
        // (cluster 2). Add it as an option when the selector recommends it OR when a
        // facet-shaped categorical dim is present.
        if (hasTimePanel) {
            const hasFacetDim = categoryDims.some(d => d.option_count > 6 && d.option_count <= 25);
            const selectorRecommendsSM = (cfg.ranked_charts || []).some(r => r.chart_type === 'small_multiples');
            if (hasFacetDim || selectorRecommendsSM) timeChartTypes.push('small_multiples');
            // Heatmap (category × time matrix) — the only readable render for
            // age-cohort / long-categorical time data. Offered whenever the
            // selector ranks it; createHeatmapChart uses time as the second
            // axis when only one categorical dim exists.
            if ((cfg.ranked_charts || []).some(r => r.chart_type === 'heatmap')) {
                timeChartTypes.push('heatmap');
            }
        }

        // Snapshot chart types
        let snapshotChartTypes = [];
        if (hasSnapshotPanel) {
            if (categoryDims.length >= 2) {
                snapshotChartTypes = nonAdditive ? ['grouped_bar', 'heatmap', 'bubble']
                                                 : ['grouped_bar', 'stacked_bar', 'heatmap', 'bubble'];
            } else {
                snapshotChartTypes = ['bar_vertical', 'horizontal_bar'];
            }
            // For geo datasets, prepend choropleth. Selector-driven (split
            // children like AGR101B_localitate have archetype null but a valid
            // choropleth recommendation); archetype kept as fallback for
            // datasets scored before the selector existed.
            const _mapRanked = (cfg.ranked_charts || []).some(r => r.chart_type === 'choropleth');
            if ((_mapRanked || archetype === 'geo_time' || archetype === 'geo_only') && geoDimObj) {
                snapshotChartTypes.unshift('choropleth');
                // Detect geo level from dimension options to load correct GeoJSON
                let geoLevel = 'county';
                if (geoDimObj.options) {
                    const lvlCounts = {};
                    for (const opt of geoDimObj.options) {
                        const lvl = opt.parsed?.geo_level;
                        if (lvl) lvlCounts[lvl] = (lvlCounts[lvl] || 0) + 1;
                    }
                    if (lvlCounts['macroregion'] > 0 && !lvlCounts['county']) geoLevel = 'macroregion';
                    else if (lvlCounts['region'] > 0 && !lvlCounts['county']) geoLevel = 'region';
                }
                if (typeof loadRomaniaGeoJSON === 'function') loadRomaniaGeoJSON(geoLevel);
            }
            // Population pyramid: selector-driven — it validates that the
            // gender dim has real male/female sides (mixed "Sexe si medii"
            // dims would mirror Urban/Rural as a fake pyramid).
            if ((cfg.ranked_charts || []).some(r => r.chart_type === 'population_pyramid')
                    && !snapshotChartTypes.includes('population_pyramid')) {
                snapshotChartTypes.push('population_pyramid');
            }
        }

        // Periods from time dimension options
        let periods = [];
        if (timeDimObj) {
            periods = (timeDimObj.options || []).map(o => ({
                id: o.sdmx_value || o.nom_item_id,
                label: (o.label || '').replace(/^Anul\s+/, ''),
            }));
            // Options are in chronological order (oldest first) from API
        }

        // Filter dims: dims not assigned to any chart axis
        const axisDims = new Set([timeDim, timeSeriesDim, snapXDim, snapSeriesDim].filter(Boolean));
        const filterDims = dims.filter(d =>
            !axisDims.has(d.dim_column_name) &&
            d.dim_type !== 'unit' &&
            !singletonSet.has(d.dim_column_name) &&
            d.option_count > 1
        );

        return {
            hasTimePanel, hasSnapshotPanel,
            timeDim, timeSeriesDim,
            snapXDim, snapSeriesDim,
            timeChartTypes, snapshotChartTypes,
            filterDims, periods,
            geoDim: geoDimObj?.dim_column_name || cfg.geo_dim || null,
            categoryDims,
        };
    }

    renderTimePanel() {
        const panel = document.getElementById('time-panel');
        const setup = this.panelSetup;

        document.getElementById('time-panel-label').textContent = this.ui.trends;

        if (!setup.hasTimePanel) {
            panel.classList.add('hidden');
            return;
        }
        panel.classList.remove('hidden');

        const pills = document.getElementById('time-pills');
        pills.innerHTML = '';

        const LABELS = {
            line: 'Line', bar: 'Bar', area_stacked: 'Area', stacked_bar: 'Stacked',
            small_multiples: 'Multiples', heatmap: 'Heatmap',
        };

        for (const type of setup.timeChartTypes) {
            const btn = document.createElement('button');
            btn.className = 'ct-btn' + (type === this.timeChartType ? ' active' : '');
            btn.textContent = chartTypeLabel(type, this.lang);
            btn.setAttribute('aria-pressed', type === this.timeChartType ? 'true' : 'false');
            btn.addEventListener('click', () => {
                this.timeChartType = type;
                pills.querySelectorAll('.ct-btn:not(.transform-btn)').forEach(b => { b.classList.remove('active'); b.setAttribute('aria-pressed', 'false'); });
                btn.classList.add('active');
                btn.setAttribute('aria-pressed', 'true');
                const el = document.getElementById('time-chart');
                el.style.opacity = '0.4';
                el.style.transition = 'opacity 0.15s';
                this.renderTimeChart();
                el.style.opacity = '';
                el.style.transition = '';
                this._syncURL();
            });
            pills.appendChild(btn);
        }

        // Transform mode toggles (Index, YoY) — separator + two toggle buttons
        const sep = document.createElement('span');
        sep.className = 'ct-sep';
        sep.textContent = '·';
        pills.appendChild(sep);

        for (const [mode, label, tooltip] of [['index', this.ui.indexMode, this.ui.indexTooltip], ['yoy', this.ui.yoyMode, this.ui.yoyTooltip]]) {
            const btn = document.createElement('button');
            btn.className = 'ct-btn transform-btn' + (this.timeTransform === mode ? ' active' : '');
            btn.textContent = label;
            btn.title = tooltip;
            btn.setAttribute('aria-pressed', this.timeTransform === mode ? 'true' : 'false');
            btn.addEventListener('click', () => {
                this.timeTransform = this.timeTransform === mode ? null : mode;
                pills.querySelectorAll('.transform-btn').forEach(b => { b.classList.remove('active'); b.setAttribute('aria-pressed', 'false'); });
                if (this.timeTransform) { btn.classList.add('active'); btn.setAttribute('aria-pressed', 'true'); }
                this.renderTimeChart();
                this._syncURL();
            });
            pills.appendChild(btn);
        }

        // Yearly aggregation toggle + zoom presets — only for monthly/quarterly datasets
        if (this.timeGranularity === 'monthly' || this.timeGranularity === 'quarterly') {
            const sep2 = document.createElement('span');
            sep2.className = 'ct-sep';
            sep2.textContent = '·';
            pills.appendChild(sep2);

            const yearlyBtn = document.createElement('button');
            yearlyBtn.className = 'ct-btn transform-btn' + (this.yearlyAgg ? ' active' : '');
            yearlyBtn.textContent = this.ui.yearlyMode;
            yearlyBtn.title = this.ui.yearlyTooltip;

            // Zoom preset buttons (1Y/3Y/5Y/All) — visible only in raw monthly mode
            const presetWrap = document.createElement('span');
            presetWrap.className = 'zoom-preset-wrap' + (this.yearlyAgg ? ' hidden' : '');
            const presetKeys = ['1y', '3y', '5y', 'all'];
            const presetLabels = this.ui.zoomPresets;  // ['1A','3A','5A','Tot'] or ['1Y','3Y','5Y','All']
            presetKeys.forEach((key, i) => {
                const pbtn = document.createElement('button');
                pbtn.className = 'ct-btn zoom-preset-btn' + (this.timeZoomPreset === key ? ' active' : '');
                pbtn.textContent = presetLabels[i];
                pbtn.dataset.zoomKey = key;
                pbtn.addEventListener('click', () => {
                    this.timeZoomPreset = key;
                    presetWrap.querySelectorAll('.zoom-preset-btn').forEach(b => b.classList.remove('active'));
                    pbtn.classList.add('active');
                    this._applyZoomPreset(key);
                    this._syncURL();
                });
                presetWrap.appendChild(pbtn);
            });

            yearlyBtn.addEventListener('click', () => {
                this.yearlyAgg = !this.yearlyAgg;
                yearlyBtn.classList.toggle('active', this.yearlyAgg);
                presetWrap.classList.toggle('hidden', this.yearlyAgg);
                this.renderTimeChart();
                this._syncURL();
            });

            pills.appendChild(yearlyBtn);
            pills.appendChild(presetWrap);
        }

        // Dimension picker for time series (which dim colors the lines)
        if (setup.categoryDims.length >= 2) {
            const picker = document.createElement('div');
            picker.className = 'dim-picker';
            picker.innerHTML = `<span class="dim-picker-label">${this.ui.seriesLabel}:</span>`;
            const sel = document.createElement('select');
            sel.className = 'dim-picker-select';
            // "None" option — single aggregate line
            const noneOpt = document.createElement('option');
            noneOpt.value = '';
            noneOpt.textContent = this.ui.noneDim;
            sel.appendChild(noneOpt);
            for (const d of setup.categoryDims) {
                const opt = document.createElement('option');
                opt.value = d.dim_column_name;
                opt.textContent = d.dim_label;
                if (d.dim_column_name === setup.timeSeriesDim) opt.selected = true;
                sel.appendChild(opt);
            }
            sel.addEventListener('change', () => {
                this.panelSetup.timeSeriesDim = sel.value || null;
                this.renderFilters();
                this.renderTimeChart();
            });
            picker.appendChild(sel);
            pills.appendChild(picker);
        }
    }

    renderSnapshotPanel() {
        const panel = document.getElementById('snapshot-panel');
        const setup = this.panelSetup;

        document.getElementById('snapshot-panel-label').textContent = this.ui.snapshot;

        if (!setup.hasSnapshotPanel) {
            panel.classList.add('hidden');
            return;
        }
        panel.classList.remove('hidden');

        const pills = document.getElementById('snapshot-pills');
        pills.innerHTML = '';

        const LABELS = {
            grouped_bar: 'Grouped', stacked_bar: 'Stacked', heatmap: 'Heatmap', bubble: 'Bubble',
            bar_vertical: 'Bar', horizontal_bar: 'H-Bar', choropleth: 'Map',
        };

        for (const type of setup.snapshotChartTypes) {
            const btn = document.createElement('button');
            btn.className = 'ct-btn' + (type === this.snapshotChartType ? ' active' : '');
            btn.textContent = chartTypeLabel(type, this.lang);
            btn.setAttribute('aria-pressed', type === this.snapshotChartType ? 'true' : 'false');
            btn.addEventListener('click', () => {
                this.snapshotChartType = type;
                pills.querySelectorAll('.ct-btn').forEach(b => { b.classList.remove('active'); b.setAttribute('aria-pressed', 'false'); });
                btn.classList.add('active');
                btn.setAttribute('aria-pressed', 'true');
                const el = document.getElementById('snapshot-chart');
                el.style.opacity = '0.4';
                el.style.transition = 'opacity 0.15s';
                this.renderSnapshotChart();
                el.style.opacity = '';
                el.style.transition = '';
                this._syncURL();
            });
            pills.appendChild(btn);
        }

        // Dimension pickers for snapshot (X-axis and Color/Series)
        if (setup.categoryDims.length >= 2) {
            const pickerRow = document.createElement('div');
            pickerRow.className = 'dim-picker-row';

            // X-axis picker
            const xPicker = document.createElement('div');
            xPicker.className = 'dim-picker';
            xPicker.innerHTML = `<span class="dim-picker-label">${this.ui.xAxisLabel}:</span>`;
            const xSel = document.createElement('select');
            xSel.className = 'dim-picker-select';
            for (const d of setup.categoryDims) {
                const opt = document.createElement('option');
                opt.value = d.dim_column_name;
                opt.textContent = d.dim_label;
                if (d.dim_column_name === setup.snapXDim) opt.selected = true;
                xSel.appendChild(opt);
            }
            xPicker.appendChild(xSel);
            pickerRow.appendChild(xPicker);

            // Series/Color picker
            const sPicker = document.createElement('div');
            sPicker.className = 'dim-picker';
            sPicker.innerHTML = `<span class="dim-picker-label">${this.ui.colorLabel}:</span>`;
            const sSel = document.createElement('select');
            sSel.className = 'dim-picker-select';
            const noneOpt = document.createElement('option');
            noneOpt.value = '';
            noneOpt.textContent = this.ui.noneDim;
            sSel.appendChild(noneOpt);
            for (const d of setup.categoryDims) {
                const opt = document.createElement('option');
                opt.value = d.dim_column_name;
                opt.textContent = d.dim_label;
                if (d.dim_column_name === setup.snapSeriesDim) opt.selected = true;
                sSel.appendChild(opt);
            }
            sPicker.appendChild(sSel);
            pickerRow.appendChild(sPicker);

            const onDimChange = () => {
                const newX = xSel.value;
                let newS = sSel.value;
                // Avoid same dim on both axes
                if (newS && newS === newX) newS = '';
                this.panelSetup.snapXDim = newX;
                this.panelSetup.snapSeriesDim = newS || null;
                this.renderFilters();
                this.renderSnapshotChart();
            };
            xSel.addEventListener('change', onDimChange);
            sSel.addEventListener('change', onDimChange);

            // Remove any previous picker row before inserting
            const oldPicker = pills.parentNode.querySelector('.dim-picker-row');
            if (oldPicker) oldPicker.remove();
            pills.parentNode.insertBefore(pickerRow, pills.nextSibling);
        }

        this.renderPeriodNav();
    }

    renderPeriodNav() {
        const nav = document.getElementById('period-nav');
        nav.innerHTML = '';

        const setup = this.panelSetup;
        if (!setup.hasTimePanel || setup.periods.length === 0) return;

        const periods = setup.periods;
        const currentIdx = this.selectedPeriodIdx < 0 ? periods.length - 1 : this.selectedPeriodIdx;

        const prevBtn = document.createElement('button');
        prevBtn.className = 'period-btn';
        prevBtn.innerHTML = '&#9664;';
        prevBtn.disabled = currentIdx <= 0;
        prevBtn.title = prevBtn.ariaLabel = this.lang === 'en' ? 'Previous period' : this.lang === 'hu' ? 'Előző időszak' : 'Perioada anterioară';
        prevBtn.addEventListener('click', () => this.advancePeriod(-1));

        const label = document.createElement('span');
        label.className = 'period-label';
        label.setAttribute('role', 'status');
        label.textContent = periods[currentIdx]?.label || '';

        const nextBtn = document.createElement('button');
        nextBtn.className = 'period-btn';
        nextBtn.innerHTML = '&#9654;';
        nextBtn.disabled = currentIdx >= periods.length - 1;
        nextBtn.title = nextBtn.ariaLabel = this.lang === 'en' ? 'Next period' : this.lang === 'hu' ? 'Következő időszak' : 'Perioada următoare';
        nextBtn.addEventListener('click', () => this.advancePeriod(1));

        const playBtn = document.createElement('button');
        playBtn.className = 'period-play' + (this.playInterval ? ' playing' : '');
        playBtn.innerHTML = this.playInterval ? '&#9646;&#9646;' : '&#9654;';
        playBtn.title = playBtn.ariaLabel = this.playInterval ? this.ui.pause : this.ui.play;
        playBtn.setAttribute('aria-pressed', this.playInterval ? 'true' : 'false');
        playBtn.addEventListener('click', () => this.togglePlay());

        nav.appendChild(prevBtn);
        nav.appendChild(label);
        nav.appendChild(nextBtn);
        nav.appendChild(playBtn);
    }

    advancePeriod(delta) {
        const periods = this.panelSetup?.periods || [];
        if (periods.length === 0) return;

        let idx = this.selectedPeriodIdx < 0 ? periods.length - 1 : this.selectedPeriodIdx;
        idx += delta;

        if (idx < 0) idx = 0;
        if (idx >= periods.length) {
            idx = periods.length - 1;
            this.stopPlay();
        }

        this.selectedPeriodIdx = idx;
        this.renderPeriodNav();
        this.renderSnapshotChart();
        // Sync URL on manual nav (skip during animation to avoid rapid replaceState calls)
        if (!this.playInterval) this._syncURL();
    }

    togglePlay() {
        if (this.playInterval) {
            this.stopPlay();
        } else {
            // Start from beginning if at the end
            const periods = this.panelSetup?.periods || [];
            let idx = this.selectedPeriodIdx < 0 ? periods.length - 1 : this.selectedPeriodIdx;
            if (idx >= periods.length - 1) {
                this.selectedPeriodIdx = 0;
                this.renderPeriodNav();
                this.renderSnapshotChart();
            }
            this.playInterval = setInterval(() => this.advancePeriod(1), 1500);
            this.renderPeriodNav();
        }
    }

    stopPlay() {
        if (this.playInterval) {
            clearInterval(this.playInterval);
            this.playInterval = null;
            this.renderPeriodNav();
            this._syncURL();
        }
    }

    getActiveFilterDims() {
        if (!this.metadata || !this.panelSetup) return [];
        const setup = this.panelSetup;
        // Dims currently assigned to chart axes (not available for filtering)
        const chartedDims = new Set([
            setup.timeDim,
            setup.timeSeriesDim,
            setup.snapXDim,
            setup.snapSeriesDim,
        ].filter(Boolean));
        // Filter dims = category dims not on any chart axis
        const dims = this.metadata.dimensions || [];
        const profile = this.profile;
        const singletons = new Set(profile?.dimensions?.singleton_dims || []);
        return dims.filter(d =>
            !chartedDims.has(d.dim_column_name) &&
            d.dim_type !== 'time' && d.dim_type !== 'unit' &&
            !singletons.has(d.dim_column_name) &&
            d.option_count > 1
        );
    }

    renderFilters() {
        const strip = document.getElementById('filter-strip');
        // Preserve existing filter selections before rebuilding
        const prevSelections = {};
        strip.querySelectorAll('.filter-select').forEach(sel => {
            if (sel.value) prevSelections[sel.dataset.col] = sel.value;
        });
        strip.innerHTML = '';
        if (!this.metadata || !this.panelSetup) return;

        const filterDims = this.getActiveFilterDims();

        for (const dim of filterDims) {
            const group = document.createElement('div');
            group.className = 'filter-group';

            const label = document.createElement('span');
            label.className = 'filter-label';
            label.textContent = dim.dim_label;
            group.appendChild(label);

            const select = document.createElement('select');
            select.className = 'filter-select';
            select.dataset.col = dim.dim_column_name;

            // "All" option
            const allOpt = document.createElement('option');
            allOpt.value = '';
            allOpt.textContent = 'All';
            select.appendChild(allOpt);

            let options = [...dim.options];
            // Don't auto-filter time dims anymore — time is on the chart axis
            for (const opt of options.slice(0, 100)) {
                const o = document.createElement('option');
                o.value = opt.sdmx_value || opt.nom_item_id;
                o.textContent = opt.label;
                select.appendChild(o);
            }

            // Restore previous selection if this dim was a filter before
            if (prevSelections[dim.dim_column_name]) {
                select.value = prevSelections[dim.dim_column_name];
            } else if (this._urlFilters?.[dim.dim_column_name]) {
                select.value = this._urlFilters[dim.dim_column_name];
            }

            select.addEventListener('change', () => this.fetchAndRender());
            group.appendChild(select);
            strip.appendChild(group);
        }
    }

    getFilters() {
        const filters = {};
        document.querySelectorAll('#filter-strip .filter-select').forEach(sel => {
            if (sel.value) {
                filters[sel.dataset.col] = [sel.value];
            }
        });
        return filters;
    }

    computeGroupBy() {
        if (!this.metadata) return null;
        const dims = this.metadata.dimensions || [];
        const profile = this.profile;
        const singletons = new Set(profile?.dimensions?.singleton_dims || []);

        // Include ALL non-singleton, non-unit dimension columns
        // Both panels share data, so we need the most granular breakdown
        const cols = new Set();
        for (const dim of dims) {
            if (singletons.has(dim.dim_column_name)) continue;
            if (dim.dim_type === 'unit' && dim.option_count <= 1) continue;
            if (dim.option_count <= 1) continue;
            cols.add(dim.dim_column_name);
        }
        // Always include filter dims that are set
        document.querySelectorAll('#filter-strip .filter-select').forEach(sel => {
            if (sel.value) cols.add(sel.dataset.col);
        });
        return cols.size > 0 ? [...cols] : null;
    }

    async fetchAndRender() {
        const code = this.metadata.matrix_code;
        const filters = this.getFilters();
        const groupBy = this.computeGroupBy();

        // Large dataset handling: GROUP BY bypasses the server limit,
        // so only auto-filter when no GROUP BY (e.g. table view)
        const rowCount = this.metadata.row_count || 0;
        const hasActiveFilters = Object.keys(filters).length > 0;
        let autoFilterApplied = false;

        if (rowCount > 50000 && !hasActiveFilters && !groupBy) {
            autoFilterApplied = this._autoApplyTimeWindow(filters);
            if (!autoFilterApplied) autoFilterApplied = this._autoApplyFilter(filters);
        }

        try {
            this.data = await API.getDatasetData(code, filters, 50000, { groupBy });
            // Server may have auto-applied time window for very large datasets
            if (this.data.time_windowed || this.data.truncated) {
                this._showServerTimeWindowNotice();
            } else if (autoFilterApplied) {
                this._showLargeDatasetNotice();
            } else {
                this._hideLargeDatasetNotice();
            }
            this.renderInsights();
            await this.renderTimeChart();
            await this.renderSnapshotChart();
            if (!document.getElementById('table-panel').classList.contains('hidden')) this.renderTable();
            this._syncURL();
        } catch (err) {
            const msg = err.message || 'Failed to load data';
            const isLarge = msg.includes('filter');
            // Retry with time window or auto-filter on large dataset error
            if (isLarge && !autoFilterApplied) {
                autoFilterApplied = this._autoApplyTimeWindow(filters)
                    || this._autoApplyFilter(filters);
                if (autoFilterApplied) {
                    try {
                        this.data = await API.getDatasetData(code, filters, 50000, { groupBy: this.computeGroupBy() });
                        this._showLargeDatasetNotice();
                        this.renderInsights();
                        await this.renderTimeChart();
                        await this.renderSnapshotChart();
                        if (!document.getElementById('table-panel').classList.contains('hidden')) this.renderTable();
                        this._syncURL();
                        return;
                    } catch (_) { /* fall through */ }
                }
            }
            this._hideLargeDatasetNotice();
            document.getElementById('time-chart').innerHTML = `
                <div class="chart-loading" style="color:${isLarge ? 'var(--amber)' : 'var(--red)'}">
                    ${isLarge ? '⚠ ' : ''}${_escHtml(msg)}
                </div>`;
        }
    }

    /** Sync current dashboard state to URL (replaceState — no history pollution). */
    _syncURL() {
        const code = this.metadata?.matrix_code;
        if (!code) return;
        const url = new URL(location.href);
        url.searchParams.set('code', code);
        url.searchParams.delete('page');

        // Time chart type (omit default 'line' to keep URLs clean)
        if (this.timeChartType && this.timeChartType !== 'line')
            url.searchParams.set('tchart', this.timeChartType);
        else
            url.searchParams.delete('tchart');

        // Time transform mode
        if (this.timeTransform)
            url.searchParams.set('tmode', this.timeTransform);
        else
            url.searchParams.delete('tmode');

        // Yearly aggregation — stored only when the user turned it ON (default is OFF)
        if (this.yearlyAgg === true && (this.timeGranularity === 'monthly' || this.timeGranularity === 'quarterly'))
            url.searchParams.set('tagg', '1');
        else
            url.searchParams.delete('tagg');

        // Zoom preset — only store when not default (all)
        if (!this.yearlyAgg && this.timeZoomPreset && this.timeZoomPreset !== 'all')
            url.searchParams.set('tzoom', this.timeZoomPreset);
        else
            url.searchParams.delete('tzoom');

        // Snapshot chart type
        if (this.snapshotChartType)
            url.searchParams.set('schart', this.snapshotChartType);
        else
            url.searchParams.delete('schart');

        // Period — only persist if not latest
        const periods = this.panelSetup?.periods || [];
        const pidx = this.selectedPeriodIdx < 0 ? periods.length - 1 : this.selectedPeriodIdx;
        if (pidx >= 0 && pidx !== periods.length - 1 && periods[pidx])
            url.searchParams.set('period', periods[pidx].id);
        else
            url.searchParams.delete('period');

        // Filters (flatten single-value arrays to strings for compactness)
        const filters = this.getFilters();
        const flat = {};
        for (const [k, v] of Object.entries(filters))
            flat[k] = Array.isArray(v) ? v[0] : v;
        if (Object.keys(flat).length > 0)
            url.searchParams.set('filters', JSON.stringify(flat));
        else
            url.searchParams.delete('filters');

        history.replaceState(null, '', url);
    }

    /**
     * Auto-restrict to latest N time periods for large datasets.
     * Estimates how many periods fit within the 50k row budget.
     */
    _autoApplyTimeWindow(filters) {
        const setup = this.panelSetup;
        if (!setup || !setup.timeDim || !setup.periods.length) return false;

        const totalRows = this.metadata.row_count || 0;
        const totalPeriods = setup.periods.length;
        if (totalPeriods <= 1) return false;

        // Estimate rows per period, then how many periods fit in budget
        const rowsPerPeriod = Math.ceil(totalRows / totalPeriods);
        let windowSize = Math.max(5, Math.floor(50000 / rowsPerPeriod));
        windowSize = Math.min(windowSize, totalPeriods);

        if (windowSize >= totalPeriods) return false; // all periods fit

        // Take the latest N periods (periods are chronological, oldest first)
        const latestPeriods = setup.periods.slice(-windowSize);
        const periodValues = latestPeriods.map(p => p.id);
        filters[setup.timeDim] = periodValues;
        this._timeWindowInfo = { shown: windowSize, total: totalPeriods };
        return true;
    }

    /** Auto-pick first available filter value for large datasets (skip "TOTAL" aggregates) */
    _autoApplyFilter(filters) {
        const selects = document.querySelectorAll('#filter-strip .filter-select');
        for (const sel of selects) {
            if (sel.value) continue;
            // Find first non-empty, non-TOTAL option
            const opts = [...sel.querySelectorAll('option:not([value=""])')];
            const pick = opts.find(o => !/^TOTAL$/i.test(o.value)) || opts[0];
            if (pick) {
                sel.value = pick.value;
                filters[sel.dataset.col] = [pick.value];
                return true;
            }
        }
        return false;
    }

    _showLargeDatasetNotice() {
        let notice = document.getElementById('large-dataset-notice');
        if (!notice) {
            notice = document.createElement('div');
            notice.id = 'large-dataset-notice';
            notice.className = 'large-dataset-notice';
            const filterStrip = document.getElementById('filter-strip');
            filterStrip.insertAdjacentElement('beforebegin', notice);
        }
        const tw = this._timeWindowInfo;
        const msg = tw
            ? (this.lang !== 'en'
                ? `Se afișează ultimele ${tw.shown} perioade (din ${tw.total} disponibile)`
                : `Showing last ${tw.shown} periods (of ${tw.total} available)`)
            : this.ui.largeDatasetNotice;
        notice.innerHTML = `<span class="notice-icon">⚠</span> ${msg}`;
        notice.classList.remove('hidden');
        this._timeWindowInfo = null;
    }

    _showServerTimeWindowNotice() {
        // Server auto-applied time window — detect period count from returned data
        const periods = this.panelSetup?.periods || [];
        const data = this.data;
        const timeDim = this.panelSetup?.timeDim;
        let shownPeriods = 0;
        if (timeDim && data?.rows) {
            const timeIdx = data.columns.indexOf(timeDim);
            if (timeIdx >= 0) {
                const seen = new Set();
                for (const r of data.rows) seen.add(r[timeIdx]);
                shownPeriods = seen.size;
            }
        }
        const ro = this.lang !== 'en';
        const hu = this.lang === 'hu';
        const parts = [];
        if (data?.time_windowed) {
            parts.push(hu ? `A legutóbbi ${shownPeriods || '?'} időszak látható (a rendelkezésre álló ${periods.length}-ból) — nagy adatkészlet`
                : ro
                ? `Se afișează ultimele ${shownPeriods || '?'} perioade (din ${periods.length} disponibile) — set de date mare`
                : `Showing last ${shownPeriods || '?'} periods (of ${periods.length} available) — large dataset`);
        }
        if (data?.truncated) {
            parts.push(hu ? 'Az eredmény elérte a sorkorlátot — egyes kombinációk hiányoznak.'
                          : ro ? 'Rezultatul a atins limita de rânduri — unele combinații lipsesc.'
                          : 'The result hit the row cap — some combinations are missing.');
        }
        if (data?.partial_period_dropped) {
            parts.push(hu ? `A(z) ${data.partial_period_dropped} időszak kimaradt: hiányos lett volna.`
                          : ro ? `Perioada ${data.partial_period_dropped} a fost omisă (ar fi fost incompletă).`
                          : `Period ${data.partial_period_dropped} was left out: it would have been incomplete.`);
        }
        const msg = parts.join(' ');
        let notice = document.getElementById('large-dataset-notice');
        if (!notice) {
            notice = document.createElement('div');
            notice.id = 'large-dataset-notice';
            notice.className = 'large-dataset-notice';
            const filterStrip = document.getElementById('filter-strip');
            filterStrip.insertAdjacentElement('beforebegin', notice);
        }
        notice.innerHTML = `<span class="notice-icon">⚠</span> ${msg}`;
        notice.classList.remove('hidden');
    }

    _hideLargeDatasetNotice() {
        const notice = document.getElementById('large-dataset-notice');
        if (notice) notice.classList.add('hidden');
    }

    // --- Insights -----------------------------------------------------------
    renderInsights() {
        const row = document.getElementById('insights-row');
        row.innerHTML = '';
        if (this.data && this.data.unavailable) {
            // The shared aggregation policy refused this selection: show why.
            this._insightSeq = (this._insightSeq || 0) + 1;
            const t = aggReasonText(this.data.aggregation, this.lang,
                { kind: 'total', dimType: this._dimType(this.data.aggregation?.blocking_dimension) });
            row.innerHTML = `<div class="insight-card" role="note"><div class="insight-label">Status</div><div class="insight-value insight-unavail">${_escHtml(t)}</div></div>`;
            return;
        }
        if (!this.data || !this.data.rows.length) {
            row.innerHTML = `<div class="insight-card"><div class="insight-label">Status</div><div class="insight-value" style="font-size:16px;color:var(--text-2)">${this.ui.noDataFilters}</div></div>`;
            return;
        }

        // FIX-02: totals/trends are never summed from these rows in the
        // browser (they mix grains and totals with components). The headline
        // series comes from the server's aggregation policy; only counts are
        // computed here.
        const seq = this._insightSeq = (this._insightSeq || 0) + 1;
        this._renderInsightCards(row, null);
        this._headlineSeries().then(series => {
            if (seq !== this._insightSeq) return;       // a newer render superseded this one
            this._renderInsightCards(row, series);
        });
    }

    /** "No data" or, when the aggregation policy refused the selection, why. */
    _emptyDataText() {
        if (this.data?.unavailable) {
            return _escHtml(aggReasonText(this.data.aggregation, this.lang,
                { kind: 'tile', dimType: this._dimType(this.data.aggregation?.blocking_dimension) }));
        }
        return this.ui.noData;
    }

    _dimType(col) {
        return (this.metadata?.dimensions || []).find(d => d.dim_column_name === col)?.dim_type || null;
    }

    /** Server-validated total per period for the current filters:
     *  {kind:'ok', totals:[{period,total}], aggregation} | {kind:'unavailable', aggregation}
     *  | {kind:'none'} (no time dimension) | {kind:'error'}. */
    /** Server-aggregated rows for the given axis columns under the current
     *  filters. Charts used to sum `this.data` (every dimension at full
     *  granularity) in the browser, which double-counts totals and
     *  overlapping grains; the server applies the aggregation policy once.
     *  Returns the /data payload (check `.unavailable`) or null on error. */
    _serverAgg(cols, extra = {}) {
        const gb = [...new Set((cols || []).filter(Boolean))];
        if (!gb.length || !this.metadata) return Promise.resolve(null);
        if (!this._aggStore || this._aggStore.ref !== this.data) {
            this._aggStore = { ref: this.data, map: new Map() };
        }
        const key = JSON.stringify([gb, extra]);
        const { map } = this._aggStore;
        if (!map.has(key)) {
            map.set(key, API.getDatasetData(this.metadata.matrix_code,
                { ...this.getFilters(), ...extra }, 50000, { groupBy: gb })
                .catch(e => { console.warn('Aggregated slice failed:', e); return null; }));
        }
        return map.get(key);
    }

    async _headlineSeries() {
        const timeDim = this.panelSetup?.timeDim;
        if (!timeDim) return { kind: 'none' };
        try {
            const res = await this._serverAgg([timeDim]);
            if (!res) return { kind: 'error' };
            if (res.unavailable) return { kind: 'unavailable', aggregation: res.aggregation };
            const ti = res.columns.indexOf(timeDim), vi = res.columns.length - 1;
            const totals = res.rows
                .filter(r => r[ti] != null && r[vi] != null)
                .map(r => ({ period: r[ti], total: r[vi] }))
                .sort((x, y) => String(x.period).localeCompare(String(y.period)));
            return { kind: 'ok', totals, aggregation: res.aggregation, scope: res.scope };
        } catch (e) {
            console.warn('Headline series unavailable:', e);
            return { kind: 'error' };
        }
    }

    _renderInsightCards(row, series) {
        row.innerHTML = '';
        const rows = this.data.rows, cols = this.data.columns;
        const valueIdx = cols.length - 1;
        const timeDim = this.panelSetup?.timeDim;
        const totals = series?.kind === 'ok' ? series.totals : [];
        const unavailText = kind => aggReasonText(series?.aggregation, this.lang,
            { kind, dimType: this._dimType(series?.aggregation?.blocking_dimension) });

        // Card 1: latest aggregate with trend (server totals; arithmetic only)
        if (!series) {
            this.addInsight(row, this.ui.latestValue, '…');
        } else if (series.kind === 'unavailable') {
            this.addInsight(row, this.ui.latestValue,
                `<span class="insight-unavail" role="note">${_escHtml(unavailText('total'))}</span>`);
        } else if (totals.length) {
            const latest = totals[totals.length - 1];
            const prev = totals.length > 1 ? totals[totals.length - 2] : null;
            let trendHtml = '';
            if (prev && prev.total !== 0) {
                const pctChange = ((latest.total - prev.total) / Math.abs(prev.total)) * 100;
                const arrow = pctChange >= 0 ? '↑' : '↓';
                const cls = pctChange >= 0 ? 'insight-up' : 'insight-down';
                trendHtml = `<span class="${cls}">${arrow} ${Math.abs(pctChange).toFixed(1)}%</span>`;
            }
            const periodLabel = String(latest.period).replace(/^Anul\s+/, '');
            this.addInsight(row, this.ui.latestValue, this.formatBigNumber(latest.total),
                (trendHtml ? trendHtml + ' ' : '') + (periodLabel ? `<span class="insight-period">${periodLabel}</span>` : '')
                + aggBadgeHTML(series.aggregation, this.lang) + scopeNoteHTML(series.scope, this.lang)
                + sourceCaveatHTML(series.aggregation, this.lang));
        } else {
            this.addInsight(row, this.ui.dataPoints, formatNumber(rows.length, 0));
        }

        // Card 2: overall change (first -> last server total)
        if (series?.kind === 'unavailable') {
            this.addInsight(row, this.ui.overallChange,
                `<span class="insight-unavail" role="note">${_escHtml(unavailText('change'))}</span>`);
        } else if (totals.length >= 2) {
            const first = totals[0], latest = totals[totals.length - 1];
            if (first.total) {
                const change = ((latest.total - first.total) / Math.abs(first.total)) * 100;
                const sign = change >= 0 ? '+' : '';
                const cls = change >= 0 ? 'insight-up' : 'insight-down';
                const firstLabel = String(first.period).replace(/^Anul\s+/, '');
                this.addInsight(row, this.ui.overallChange,
                    `<span class="${cls}">${sign}${change.toFixed(1)}%</span>`,
                    `${this.ui.since} ${firstLabel}`);
            } else {
                this.addInsight(row, this.ui.coverage, String(totals.length), this.ui.periods);
            }
        } else {
            this.addInsight(row, this.ui.dataPoints, formatNumber(rows.length, 0));
        }

        // Card 3: coverage (counts only — no summing)
        const timeIdx = timeDim ? cols.indexOf(timeDim) : -1;
        if (timeIdx !== -1) {
            const nPeriods = new Set(rows.map(r => r[timeIdx]).filter(v => v != null)).size;
            // Categories = options of the dimension the chart splits by, not the
            // widest dimension (a 4-macroregion axis is not "4 categories") (E13).
            const serieDim = this.panelSetup?.timeSeriesDim;
            const sIdx = serieDim ? cols.indexOf(serieDim) : -1;
            const catCount = sIdx === -1 ? 0
                : new Set(rows.map(r => r[sIdx]).filter(v => v != null)).size;
            const sub = catCount > 1
                ? `${this.ui.periods} · ${catCount} ${this.ui.categories}`
                : this.ui.periods;
            this.addInsight(row, this.ui.coverage, String(nPeriods), sub);
        } else {
            this.addInsight(row, this.ui.coverage, formatNumber(rows.length, 0), this.ui.dataPoints);
        }

        // Card 4: sparkline of the server totals, or data points
        if (totals.length >= 3) {
            this.addSparklineInsight(row, totals);
        } else {
            this.addInsight(row, this.ui.dataPoints, formatNumber(rows.length, 0),
                `${this.ui.ofTotal} ${formatNumber(this.metadata.row_count, 0)} ${this.ui.total}`);
        }
    }

    addInsight(container, label, value, sub = '') {
        const card = document.createElement('div');
        card.className = 'insight-card';
        card.innerHTML = `
            <div class="insight-label">${label}</div>
            <div class="insight-value">${value}</div>
            ${sub ? `<div class="insight-sub">${sub}</div>` : ''}
        `;
        container.appendChild(card);
    }

    addSparklineInsight(container, periodTotals) {
        const card = document.createElement('div');
        card.className = 'insight-card';
        const totals = periodTotals.map(p => p.total);
        const minVal = Math.min(...totals);
        const maxVal = Math.max(...totals);
        const range = maxVal - minVal;
        const W = 100, H = 36, pad = 2;

        const points = totals.map((v, i) => {
            const x = totals.length > 1 ? (i / (totals.length - 1)) * W : W / 2;
            const y = range > 0 ? H - pad - ((v - minVal) / range) * (H - 2 * pad) : H / 2;
            return `${x.toFixed(1)},${y.toFixed(1)}`;
        }).join(' ');

        const areaPoints = `${points} ${W},${H} 0,${H}`;
        const firstLabel = String(periodTotals[0].period).replace(/^Anul\s+/, '');
        const lastLabel = String(periodTotals[periodTotals.length - 1].period).replace(/^Anul\s+/, '');

        card.innerHTML = `
            <div class="insight-label">${this.ui.trends}</div>
            <svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="none"
                 style="width:100%;height:${H}px;margin:6px 0 2px;display:block">
                <defs>
                    <linearGradient id="spark-fill" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="0%" stop-color="var(--accent)" stop-opacity="0.25"/>
                        <stop offset="100%" stop-color="var(--accent)" stop-opacity="0.02"/>
                    </linearGradient>
                </defs>
                <polygon points="${areaPoints}" fill="url(#spark-fill)"/>
                <polyline points="${points}" fill="none"
                          stroke="var(--accent)" stroke-width="1.5"
                          stroke-linejoin="round" stroke-linecap="round"
                          vector-effect="non-scaling-stroke"/>
            </svg>
            <div class="insight-sub">${firstLabel} – ${lastLabel}</div>
        `;
        container.appendChild(card);
    }

    /**
     * Apply index/rebase or YoY transform to data rows.
     * Returns a new data object with transformed OBS_VALUE column.
     */
    _applyTimeTransform(data, timeDim, seriesDim) {
        // Shared implementation lives in utils.js (also used by dashboard-v2)
        return applyTimeTransform(data, timeDim, seriesDim, this.timeTransform);
    }

    /**
     * Aggregate monthly/quarterly rows to yearly resolution (client-side).
     * Groups TIME_PERIOD by year prefix: "2024-01" → "2024", "1995-Q1" → "1995".
     * AVG for percentage/rate/time_unit; SUM for counts/currency.
     */
    _aggregateByYear(data, timeDim, seriesDim) {
        if (!data || !data.rows.length) return data;
        const cols = data.columns;
        const timeIdx = cols.indexOf(timeDim);
        if (timeIdx === -1) return data;
        const seriesIdx = seriesDim ? cols.indexOf(seriesDim) : -1;
        const valIdx = cols.length - 1;

        // One shared additivity verdict (server aggregation policy): a
        // non-additive measure is averaged over the sub-periods, never summed.
        const useAvg = this.metadata?.measure === 'non_additive';

        // key = every non-time, non-value cell of the row + year. Distinct cells
        // of any other dimension are never merged here (FIX-02).
        const cellIdx = cols.map((c, i) => i).filter(i => i !== timeIdx && i !== valIdx);
        const sums = new Map();
        const counts = new Map();
        const firstRow = new Map();

        for (const row of data.rows) {
            const period = String(row[timeIdx] || '');
            const year = period.slice(0, 4);  // "2024-01" → "2024"
            const seriesVal = cellIdx.map(i => row[i]).join('\u0001');
            const key = `${seriesVal}|${year}`;
            const v = row[valIdx];
            if (v == null) continue;
            sums.set(key, (sums.get(key) || 0) + v);
            counts.set(key, (counts.get(key) || 0) + 1);
            if (!firstRow.has(key)) firstRow.set(key, row);
        }

        const newRows = [];
        for (const [key, sum] of sums) {
            const cnt = counts.get(key);
            const template = [...firstRow.get(key)];
            const year = key.slice(key.lastIndexOf('|') + 1);
            template[timeIdx] = year;
            template[valIdx] = useAvg ? sum / cnt : sum;
            newRows.push(template);
        }

        newRows.sort((a, b) => {
            if (seriesIdx >= 0 && a[seriesIdx] !== b[seriesIdx])
                return String(a[seriesIdx]).localeCompare(String(b[seriesIdx]));
            return String(a[timeIdx]).localeCompare(String(b[timeIdx]));
        });

        const newLabels = { ...data.column_labels };
        newLabels[timeDim] = Object.fromEntries(newRows.map(r => [r[timeIdx], r[timeIdx]]));
        // The last year may hold fewer periods than a full one: say so in its label.
        const perYear = (this.timeGranularity === 'quarterly') ? 4 : (this.timeGranularity === 'monthly') ? 12 : 0;
        if (perYear && newRows.length) {
            const periodsByYear = {};
            for (const row of data.rows) {
                const per = String(row[timeIdx] || '');
                (periodsByYear[per.slice(0, 4)] ||= new Set()).add(per);
            }
            const lastYear = Object.keys(periodsByYear).sort().pop();
            if (lastYear && periodsByYear[lastYear].size < perYear && lastYear in newLabels[timeDim])
                newLabels[timeDim][lastYear] = `${lastYear} (${this.ui.incompleteYear})`;
        }

        return { ...data, rows: newRows, column_labels: newLabels };
    }

    /**
     * Apply a named zoom preset to the time chart.
     * preset: '1y' (12 periods), '3y' (36), '5y' (60), 'all' (reset)
     */
    _applyZoomPreset(preset) {
        const chart = this.charts.find(c => c && !c.isDisposed() && c._timePanel);
        if (!chart) return;
        const totalPeriods = this.panelSetup?.periods?.length || 1;
        const windowMap = { '1y': 12, '3y': 36, '5y': 60, 'all': Infinity };
        const w = windowMap[preset] ?? 60;
        const start = w >= totalPeriods ? 0 : Math.max(0, Math.round((1 - w / totalPeriods) * 100));
        // setOption merge is more reliable than dispatchAction for initial zoom
        chart.setOption({
            dataZoom: [
                { type: 'inside', start, end: 100 },
                { type: 'slider', start, end: 100 },
            ]
        });
    }

    /**
     * Render distribution strip chart (box + scatter) below choropleth.
     * Extracts geo values for the selected period.
     */
    _renderDistribution(data, setup) {
        const strip = document.getElementById('distribution-strip');
        if (!strip) return;

        const isChoropleth = this.snapshotChartType === 'choropleth';
        if (!isChoropleth || !setup?.geoDim || !data?.rows.length) {
            strip.classList.add('hidden');
            return;
        }

        const cols = data.columns;
        const timeIdx = setup.timeDim ? cols.indexOf(setup.timeDim) : -1;
        const valIdx = cols.length - 1;

        // Use selected period if it has data, otherwise fall back to latest period present in data
        let targetPeriod = null;
        if (timeIdx !== -1) {
            const periods = setup.periods;
            const pidx = this.selectedPeriodIdx < 0 ? periods.length - 1 : this.selectedPeriodIdx;
            const selectedPeriod = periods[pidx];
            // Check if selected period has data
            const inData = new Set(data.rows.map(r => String(r[timeIdx])));
            if (selectedPeriod && inData.has(String(selectedPeriod.id))) {
                targetPeriod = String(selectedPeriod.id);
            } else {
                // Find latest period actually in data
                const dataPeriods = [...inData].sort();
                targetPeriod = dataPeriods[dataPeriods.length - 1] || null;
            }
        }

        let rows = data.rows;
        if (targetPeriod && timeIdx !== -1) {
            rows = rows.filter(r => String(r[timeIdx]) === targetPeriod);
        }

        const values = rows.map(r => r[valIdx]).filter(v => v != null && !isNaN(v));
        if (values.length < 3) {
            strip.classList.add('hidden');
            return;
        }

        strip.classList.remove('hidden');
        const container = document.getElementById('distribution-chart');
        if (!container) return;

        // Dispose old chart
        if (this._distChart && !this._distChart.isDisposed()) this._distChart.dispose();

        this._distChart = createDistributionChart(container, values, targetPeriod || '');
    }

    formatBigNumber(n) {
        if (n == null) return '—';
        const abs = Math.abs(n);
        if (abs >= 1e9) return (n / 1e9).toFixed(1) + 'B';
        if (abs >= 1e6) return (n / 1e6).toFixed(1) + 'M';
        if (abs >= 1e4) return (n / 1e3).toFixed(1) + 'K';
        return formatNumber(n);
    }

    // --- Charts (two-panel) --------------------------------------------------

    async renderTimeChart() {
        const container = document.getElementById('time-chart');
        const setup = this.panelSetup;

        // Dispose only time-panel chart instances
        this.charts.filter(c => c && !c.isDisposed() && c._timePanel).forEach(c => c.dispose());
        this.charts = this.charts.filter(c => c && !c.isDisposed());

        if (!setup?.hasTimePanel) return;

        if (!this.data || !this.data.rows.length) {
            container.innerHTML = `<div class="chart-loading">${this._emptyDataText()}</div>`;
            return;
        }
        container.innerHTML = '';

        try {
            // small_multiples needs a higher-cardinality facet (6-25 options).
            // setup.timeSeriesDim is selected for line (2-6 options) — find a
            // separate facet candidate from categoryDims.
            let facetDim = null;
            if (this.timeChartType === 'small_multiples') {
                const facetCandidates = (setup.categoryDims || []).filter(
                    d => d.option_count > 6 && d.option_count <= 25
                );
                if (facetCandidates.length > 0) {
                    // Prefer the one with the most options that still fits (more granularity)
                    facetCandidates.sort((a, b) => b.option_count - a.option_count);
                    facetDim = facetCandidates[0].dim_column_name;
                } else {
                    // Fall back to the largest categoryDim
                    const sorted = [...(setup.categoryDims || [])].sort((a, b) => b.option_count - a.option_count);
                    facetDim = sorted[0]?.dim_column_name || null;
                }
            }
            // Build config for time panel — omit ranked_charts so resolveRoles()
            // doesn't override our explicit dim assignments
            const cfg = {
                ...this.chartConfig,
                ranked_charts: [],
                primary_chart: this.timeChartType,
                time_dim: setup.timeDim,
                series_dim: facetDim || setup.timeSeriesDim,
                facet_dim: facetDim,
                x_axis_dim: setup.timeDim,  // time is always on x-axis for this panel
                _valueFormat: this.timeTransform === 'index' ? 'index' :
                              this.timeTransform === 'yoy'   ? 'pct_change' : null,
                _yearlyAgg: this.yearlyAgg,
                _timeGranularity: this.timeGranularity,
            };
            // Aggregated by the server's policy, never summed from raw cells here.
            const agg = await this._serverAgg([setup.timeDim, facetDim || setup.timeSeriesDim]);
            if (agg?.unavailable) {
                container.innerHTML = `<div class="chart-loading" role="note">${_escHtml(aggReasonText(agg.aggregation, this.lang,
                    { kind: 'tile', dimType: this._dimType(agg.aggregation?.blocking_dimension) }))}</div>`;
                return;
            }
            if (!agg) {
                // Never chart raw cells as an aggregate (C11): show the error state.
                container.innerHTML = `<div class="chart-loading" style="color:var(--red)">${_escHtml(this.ui.chartError)}</div>`;
                return;
            }
            const translated = this._translateData(agg);
            // Yearly aggregation (default ON for monthly/quarterly; user can toggle)
            const aggregated = this.yearlyAgg
                ? this._aggregateByYear(translated, setup.timeDim, setup.timeSeriesDim)
                : translated;
            const transformed = this._applyTimeTransform(aggregated, setup.timeDim, setup.timeSeriesDim);
            const chart = await createChart(container, cfg, transformed, this.metadata);
            if (chart) {
                chart._timePanel = true;
                this.charts.push(chart);
                const btn = document.getElementById('time-png-btn');
                if (btn) { btn.classList.remove('hidden'); btn.onclick = () => _exportPng(chart, `${this.metadata.matrix_code}-trends`); }
                // Apply zoom preset for raw monthly/quarterly view
                if (!this.yearlyAgg && (this.timeGranularity === 'monthly' || this.timeGranularity === 'quarterly')) {
                    this._applyZoomPreset(this.timeZoomPreset || '5y');
                }
            }
        } catch (err) {
            container.innerHTML = `<div class="chart-loading" style="color:var(--red)">Chart error: ${_escHtml(err.message)}</div>`;
        }
    }

    async renderSnapshotChart() {
        const container = document.getElementById('snapshot-chart');
        const setup = this.panelSetup;

        if (!setup?.hasSnapshotPanel || !this.snapshotChartType) {
            container.innerHTML = '';
            document.getElementById('distribution-strip')?.classList.add('hidden');
            return;
        }

        if (!this.data || !this.data.rows.length) {
            container.innerHTML = `<div class="chart-loading">${this._emptyDataText()}</div>`;
            return;
        }

        // Filter data to selected period
        const periods = setup.periods;
        const periodIdx = this.selectedPeriodIdx < 0 ? periods.length - 1 : this.selectedPeriodIdx;
        const selectedPeriod = periods[periodIdx];

        const isChoroplethSnap = this.snapshotChartType === 'choropleth';
        const aggSnap = await this._serverAgg(
            isChoroplethSnap ? [setup.geoDim, setup.timeDim] : [setup.snapXDim, setup.snapSeriesDim],
            (!isChoroplethSnap && selectedPeriod && setup.timeDim)
                ? { [setup.timeDim]: [selectedPeriod.id] } : {});
        if (aggSnap?.unavailable) {
            container.innerHTML = `<div class="chart-loading" role="note">${_escHtml(aggReasonText(aggSnap.aggregation, this.lang,
                { kind: 'tile', dimType: this._dimType(aggSnap.aggregation?.blocking_dimension) }))}</div>`;
            document.getElementById('distribution-strip')?.classList.add('hidden');
            return;
        }
        if (!aggSnap) {
            // Never chart raw cells as an aggregate (C11).
            container.innerHTML = `<div class="chart-loading" style="color:var(--red)">${_escHtml(this.ui.chartError)}</div>`;
            document.getElementById('distribution-strip')?.classList.add('hidden');
            return;
        }
        // The server already pinned the period (non-choropleth) and collapsed other dims.
        const filteredData = aggSnap;

        const isChoropleth = this.snapshotChartType === 'choropleth';

        // For non-choropleth charts, bail early if the selected period has no data
        // Choropleth uses all time periods internally, so skip this check for it
        if (!isChoropleth && filteredData.rows.length === 0) {
            container.innerHTML = `<div class="chart-loading">${this.ui.noDataFilters}</div>`;
            document.getElementById('distribution-strip')?.classList.add('hidden');
            return;
        }

        // Dispose existing snapshot chart
        const existing = this.charts.filter(c => c && !c.isDisposed() && c._snapshotPanel);
        existing.forEach(c => { c.dispose(); });
        this.charts = this.charts.filter(c => c && !c.isDisposed());

        container.innerHTML = '';

        try {
            const cfg = {
                ...this.chartConfig,
                ranked_charts: [],
                primary_chart: this.snapshotChartType,
                // Choropleth builds its own timeline from all data; other charts use single period
                time_dim: isChoropleth ? setup.timeDim : null,
                x_axis_dim: setup.snapXDim,
                series_dim: isChoropleth ? null : setup.snapSeriesDim,
                geo_dim: isChoropleth ? setup.geoDim : null,
            };
            // Choropleth needs all time periods for its internal timeline
            // Also: choropleth must use untranslated data — geo names must match GeoJSON features
            const chartData = isChoropleth ? aggSnap : filteredData;

            const chart = await createChart(container, cfg, isChoropleth ? chartData : this._translateData(chartData), this.metadata);
            if (chart) {
                chart._snapshotPanel = true;
                this.charts.push(chart);
                const btn = document.getElementById('snapshot-png-btn');
                if (btn) { btn.classList.remove('hidden'); btn.onclick = () => _exportPng(chart, `${this.metadata.matrix_code}-snapshot`); }
            }
            // Distribution strip: auto-shown below choropleth
            this._renderDistribution(isChoropleth ? aggSnap : this.data, setup);
        } catch (err) {
            container.innerHTML = `<div class="chart-loading" style="color:var(--red)">Chart error: ${_escHtml(err.message)}</div>`;
        }
    }

    disposeCharts() {
        this.stopPlay();
        for (const c of this.charts) {
            if (c && !c.isDisposed()) c.dispose();
        }
        this.charts = [];
    }

    // --- Sidebar ------------------------------------------------------------
    initSidebar() {
        const toggle = document.getElementById('sidebar-toggle');
        const sidebar = document.getElementById('lens-sidebar');
        const close = document.getElementById('sidebar-close');
        const filterInput = document.getElementById('sidebar-search-input');

        toggle?.addEventListener('click', () => this.toggleSidebar());
        close?.addEventListener('click', () => this.closeSidebar());

        filterInput?.addEventListener('input', e => this.filterSidebar(e.target.value.toLowerCase()));

        // Restore from session
        if (sessionStorage.getItem('lensNavOpen') === '1') {
            this.openSidebar(true);
        }

        // Update i18n text
        document.getElementById('sidebar-title').textContent = this.ui.sidebarTitle;
        filterInput.placeholder = this.ui.sidebarFilter;
    }

    openSidebar(load = true) {
        const sidebar = document.getElementById('lens-sidebar');
        const toggle = document.getElementById('sidebar-toggle');
        sidebar.classList.remove('hidden');
        toggle.classList.add('active');
        toggle.setAttribute('aria-expanded', 'true');
        document.body.classList.add('sidebar-open');
        sessionStorage.setItem('lensNavOpen', '1');

        // Lazy-load tree
        if (load && !this._sidebarLoaded) {
            this.renderSidebar();
        }

        // Resize charts to account for narrower main
        requestAnimationFrame(() => {
            for (const c of this.charts) {
                if (c && !c.isDisposed()) c.resize();
            }
        });
    }

    closeSidebar() {
        const sidebar = document.getElementById('lens-sidebar');
        const toggle = document.getElementById('sidebar-toggle');
        sidebar.classList.add('hidden');
        toggle.classList.remove('active');
        toggle.setAttribute('aria-expanded', 'false');
        document.body.classList.remove('sidebar-open');
        sessionStorage.setItem('lensNavOpen', '');

        requestAnimationFrame(() => {
            for (const c of this.charts) {
                if (c && !c.isDisposed()) c.resize();
            }
        });
    }

    toggleSidebar() {
        const sidebar = document.getElementById('lens-sidebar');
        if (sidebar.classList.contains('hidden')) {
            this.openSidebar(true);
        } else {
            this.closeSidebar();
        }
    }

    async renderSidebar() {
        this._sidebarLoaded = true;
        const tree = document.getElementById('sidebar-tree');
        tree.innerHTML = '<div class="sb-loading">Loading...</div>';

        try {
            if (!this.categories) {
                const resp = await API.getCategories({ lang: this.lang });
                this.categories = resp.tree;
            }

            tree.innerHTML = '';

            // Dimensions Explorer shortcut at top of sidebar
            const dimsLink = document.createElement('a');
            dimsLink.href = '/dimensions-explorer.html';
            dimsLink.className = 'sb-dims-link';
            dimsLink.innerHTML = `<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/></svg> Dimension Browser`;
            tree.appendChild(dimsLink);

            for (const cat of this.categories) {
                this._buildSidebarSection(cat, tree);
            }

            // Highlight current dataset if dashboard is open
            const code = new URLSearchParams(location.search).get('code');
            if (code) this.highlightSidebarDataset(code);

        } catch (err) {
            tree.innerHTML = `<div class="sb-loading">Error: ${_escHtml(err.message)}</div>`;
        }
    }

    _buildSidebarSection(cat, container) {
        // L1 section header
        const section = document.createElement('div');
        section.className = 'sb-section';
        section.textContent = this.shortName(cat.name, 40);
        container.appendChild(section);

        // L2 children
        if (cat.children?.length) {
            for (const sub of cat.children) {
                this._buildSidebarItem(sub, container, 2);
            }
        }
    }

    _buildSidebarItem(cat, container, level) {
        const hasChildren = cat.children?.length > 0 || cat.dataset_count > 0 || cat.total_datasets > 0;

        const item = document.createElement('div');
        item.className = 'sb-item';
        item.dataset.level = level;
        item.dataset.code = cat.code;

        if (hasChildren) {
            const arrow = document.createElement('span');
            arrow.className = 'sb-arrow';
            arrow.textContent = '▶';
            item.appendChild(arrow);
        }

        const label = document.createElement('span');
        label.textContent = this.shortName(cat.name, 38 - level * 4);
        item.appendChild(label);

        const count = document.createElement('span');
        count.className = 'sb-count';
        count.textContent = cat.total_datasets || cat.dataset_count || '';
        item.appendChild(count);

        container.appendChild(item);

        // Children container (collapsed by default)
        const childWrap = document.createElement('div');
        childWrap.className = 'sb-children';
        container.appendChild(childWrap);

        if (!hasChildren) return;

        item.addEventListener('click', async () => {
            const isOpen = childWrap.classList.contains('open');
            if (isOpen) {
                childWrap.classList.remove('open');
                item.querySelector('.sb-arrow')?.classList.remove('open');
            } else {
                childWrap.classList.add('open');
                item.querySelector('.sb-arrow')?.classList.add('open');

                // Populate if not already done
                if (childWrap.children.length === 0) {
                    if (cat.children?.length) {
                        for (const sub of cat.children) {
                            this._buildSidebarItem(sub, childWrap, level + 1);
                        }
                    } else {
                        // Leaf category — load datasets
                        await this._loadSidebarDatasets(cat.code, childWrap);
                    }
                    // Re-highlight after loading
                    const code = new URLSearchParams(location.search).get('code');
                    if (code) this.highlightSidebarDataset(code);
                }
            }
        });
    }

    async _loadSidebarDatasets(contextCode, container) {
        container.innerHTML = '<div class="sb-loading">Loading...</div>';
        try {
            const result = await API.getDatasets({ context: contextCode, limit: 200, lang: this.lang });
            container.innerHTML = '';
            const datasets = result.datasets || result.items || [];
            for (const ds of datasets) {
                const dsItem = document.createElement('div');
                dsItem.className = 'sb-item';
                dsItem.dataset.level = '4';
                dsItem.dataset.dsCode = ds.matrix_code;

                const label = document.createElement('span');
                label.textContent = ds.matrix_name || ds.matrix_code;
                label.title = label.textContent;
                dsItem.appendChild(label);

                const code = document.createElement('span');
                code.className = 'sb-code';
                code.textContent = ds.matrix_code;
                dsItem.appendChild(code);

                dsItem.addEventListener('click', e => {
                    e.stopPropagation();
                    this.showDashboard(ds.matrix_code);
                });
                container.appendChild(dsItem);
            }
        } catch (err) {
            container.innerHTML = `<div class="sb-loading">Error</div>`;
        }
    }

    highlightSidebarDataset(code) {
        // Remove previous active state
        for (const el of document.querySelectorAll('#sidebar-tree .sb-item.active')) {
            el.classList.remove('active');
        }
        if (!code) return;

        // Find dataset item and mark active + auto-open parents
        const dsItem = document.querySelector(`#sidebar-tree .sb-item[data-ds-code="${code}"]`);
        if (dsItem) {
            dsItem.classList.add('active');
            // Expand parent sb-children containers
            let parent = dsItem.parentElement;
            while (parent && parent.id !== 'sidebar-tree') {
                if (parent.classList.contains('sb-children')) {
                    parent.classList.add('open');
                    const prevSibling = parent.previousElementSibling;
                    prevSibling?.querySelector('.sb-arrow')?.classList.add('open');
                }
                parent = parent.parentElement;
            }
            requestAnimationFrame(() => dsItem.scrollIntoView({ block: 'nearest', behavior: 'smooth' }));
        }
    }

    filterSidebar(query) {
        const items = document.querySelectorAll('#sidebar-tree .sb-item[data-level="4"]');
        for (const item of items) {
            const text = (item.textContent || '').toLowerCase();
            const match = !query || text.includes(query);
            item.style.display = match ? '' : 'none';
        }
        // If query, open all children so results are visible
        if (query) {
            for (const el of document.querySelectorAll('#sidebar-tree .sb-children')) {
                el.classList.add('open');
            }
            for (const el of document.querySelectorAll('#sidebar-tree .sb-arrow')) {
                el.classList.add('open');
            }
        }
    }

    // --- Value translation (EN mode) ----------------------------------------
    /**
     * Build a per-column lookup: { col_name → { sdmx_value → en_label } }
     * Used to translate parquet row values for display (table + charts).
     * Only populated when lang=en. Time dimensions are skipped (years are universal).
     */
    buildValueMap() {
        this.valueMap = {};
        if (this.lang === 'ro' || !this.metadata) return;
        for (const dim of this.metadata.dimensions) {
            if (dim.dim_type === 'time') continue;  // "1990" is clearer than "Year 1990" on axes
            const map = {};
            for (const opt of dim.options) {
                if (opt.sdmx_value != null && opt.label) {
                    map[String(opt.sdmx_value)] = opt.label;
                }
            }
            if (Object.keys(map).length) this.valueMap[dim.dim_column_name] = map;
        }
    }

    /**
     * Return a display copy of `data` with row values translated to the current language.
     * Column names (SDMX codes) are unchanged so internal logic that indexes by column
     * name continues to work. Only the values visible to the user are translated.
     */
    _translateData(data) {
        if (!data || this.lang === 'ro' || !this.valueMap || !Object.keys(this.valueMap).length) {
            return data;
        }
        const colMaps = data.columns.map(col => this.valueMap[col] || null);
        if (!colMaps.some(Boolean)) return data;
        return {
            ...data,
            rows: data.rows.map(row =>
                row.map((val, i) => {
                    const m = colMaps[i];
                    return m ? (m[String(val)] ?? val) : val;
                })
            ),
        };
    }

    // --- Data Table ---------------------------------------------------------
    initTableToggle() {
        const btn = document.getElementById('table-toggle-btn');
        const closeBtn = document.getElementById('table-close-btn');
        btn?.addEventListener('click', () => this.toggleTable());
        closeBtn?.addEventListener('click', () => this.hideTable());
        this._tableSortCol = null;
        this._tableSortAsc = true;
        this._tableColFilters = {};
    }

    showTableToggleRow() {
        document.getElementById('table-toggle-row')?.classList.add('visible');
    }

    hideTableToggleRow() {
        document.getElementById('table-toggle-row')?.classList.remove('visible');
        this.hideTable();
    }

    toggleTable() {
        const panel = document.getElementById('table-panel');
        if (panel.classList.contains('hidden')) {
            this.showTable();
        } else {
            this.hideTable();
        }
    }

    showTable() {
        const panel = document.getElementById('table-panel');
        const btn = document.getElementById('table-toggle-btn');
        const label = document.getElementById('table-toggle-label');
        panel.classList.remove('hidden');
        btn.classList.add('active');
        if (label) label.textContent = this.ui.hideTable || 'Hide data table';
        this.renderTable();
    }

    hideTable() {
        const panel = document.getElementById('table-panel');
        const btn = document.getElementById('table-toggle-btn');
        const label = document.getElementById('table-toggle-label');
        panel.classList.add('hidden');
        btn?.classList.remove('active');
        if (label) label.textContent = this.ui.showTable || 'Show data table';
        this._tableSortCol = null;
        this._tableSortAsc = true;
        this._tableColFilters = {};
    }

    renderTable() {
        if (!this.data) return;
        const display = this._translateData(this.data);
        const { columns, rows, truncated, returned_rows, total_rows } = display;
        const scroll = document.getElementById('table-scroll');
        const countEl = document.getElementById('table-row-count');

        if (!rows || !rows.length) {
            scroll.innerHTML = `<div class="table-truncated">${this.ui.noDataFilters}</div>`;
            if (countEl) countEl.textContent = '';
            return;
        }

        // Column headers
        const dimLabelMap = {};
        if (this.metadata?.dimensions) {
            for (const d of this.metadata.dimensions) {
                dimLabelMap[d.dim_column_name] = d.dim_label;
            }
        }
        const colHeaders = columns.map(col => {
            if (col === 'OBS_VALUE') return this.lang === 'en' ? 'Value' : this.lang === 'hu' ? 'Érték' : 'Valoare';
            return dimLabelMap[col] || col;
        });

        const obsIdx = columns.indexOf('OBS_VALUE');
        const valueCol = obsIdx !== -1 ? obsIdx : columns.length - 1;

        // Build unique values per dimension column (for filters)
        const uniques = columns.map((col, i) => {
            if (i === valueCol) return null; // skip value column
            const set = new Set();
            for (const r of rows) if (r[i] != null) set.add(r[i]);
            return [...set].sort((a, b) => String(a).localeCompare(String(b)));
        });

        // Apply column filters
        const filters = this._tableColFilters;
        let filteredRows = rows;
        const hasFilters = Object.values(filters).some(v => v);
        if (hasFilters) {
            filteredRows = rows.filter(row =>
                Object.entries(filters).every(([idx, val]) => {
                    if (!val) return true;
                    return String(row[+idx] ?? '') === val;
                })
            );
        }

        // Sort
        let sortedRows = [...filteredRows];
        if (this._tableSortCol !== null) {
            const idx = this._tableSortCol;
            const asc = this._tableSortAsc;
            sortedRows.sort((a, b) => {
                const va = a[idx], vb = b[idx];
                if (va == null) return 1;
                if (vb == null) return -1;
                return asc ? (va > vb ? 1 : va < vb ? -1 : 0) : (va < vb ? 1 : va > vb ? -1 : 0);
            });
        }

        // Header row
        const th = colHeaders.map((lbl, i) => {
            const arrow = this._tableSortCol === i
                ? `<span class="sort-arrow">${this._tableSortAsc ? '↑' : '↓'}</span>` : '';
            return `<th data-col="${i}">${lbl}${arrow}</th>`;
        }).join('');

        // Filter row
        const filterCells = columns.map((col, i) => {
            if (i === valueCol || !uniques[i]) return '<td></td>';
            if (uniques[i].length > 500) return '<td></td>'; // too many options
            const current = filters[i] || '';
            const active = current ? ' active' : '';
            const opts = uniques[i].map(v => {
                const escaped = String(v).replace(/"/g, '&quot;');
                const sel = String(v) === current ? ' selected' : '';
                return `<option value="${escaped}"${sel}>${v}</option>`;
            }).join('');
            const allLabel = this.lang === 'en' ? '— all —' : this.lang === 'hu' ? '— összes —' : '— toate —';
            return `<td><select class="col-filter${active}" data-col="${i}"><option value="">${allLabel}</option>${opts}</select></td>`;
        }).join('');

        // Body rows
        const trs = sortedRows.map(row => {
            const tds = row.map((val, i) => {
                if (i === valueCol) {
                    const fmt = val == null ? '–' : formatNumber(val, val % 1 === 0 ? 0 : 2);
                    return `<td class="num">${fmt}</td>`;
                }
                return `<td>${val ?? '–'}</td>`;
            }).join('');
            return `<tr>${tds}</tr>`;
        }).join('');

        scroll.innerHTML = `
            <table class="data-table">
                <thead>
                    <tr>${th}</tr>
                    <tr class="filter-row">${filterCells}</tr>
                </thead>
                <tbody>${trs}</tbody>
            </table>
            ${truncated ? `<div class="table-truncated">Showing ${formatNumber(returned_rows || rows.length, 0)} of ${formatNumber(total_rows || rows.length, 0)} rows</div>` : ''}
        `;

        // Row count
        if (countEl) {
            countEl.textContent = hasFilters
                ? `${formatNumber(sortedRows.length, 0)} / ${formatNumber(rows.length, 0)} rows`
                : `${formatNumber(rows.length, 0)} rows`;
        }

        // Sort handlers
        scroll.querySelectorAll('th[data-col]').forEach(th => {
            th.addEventListener('click', () => {
                const col = +th.dataset.col;
                if (this._tableSortCol === col) {
                    this._tableSortAsc = !this._tableSortAsc;
                } else {
                    this._tableSortCol = col;
                    this._tableSortAsc = true;
                }
                this.renderTable();
            });
        });

        // Filter handlers
        scroll.querySelectorAll('.col-filter').forEach(sel => {
            sel.addEventListener('click', e => e.stopPropagation());
            sel.addEventListener('change', e => {
                const idx = e.target.dataset.col;
                this._tableColFilters[idx] = e.target.value;
                this.renderTable();
            });
        });
    }

    // --- Search -------------------------------------------------------------
    openSearch(prefill = '') {
        const overlay = document.getElementById('search-overlay');
        overlay.classList.remove('hidden');
        const input = document.getElementById('search-input');
        input.value = prefill;
        input.focus();
        this.searchIdx = -1;
        document.getElementById('search-results').innerHTML =
            `<div class="search-empty">${this.ui.searchEmpty}</div>`;
        if (prefill) this.onSearchInput(prefill);
    }

    closeSearch() {
        document.getElementById('search-overlay').classList.add('hidden');
    }

    async onSearchInput(query) {
        const results = document.getElementById('search-results');
        if (!query || query.length < 2) {
            results.innerHTML = `<div class="search-empty">${this.ui.searchEmpty}</div>`;
            this.searchIdx = -1;
            return;
        }

        const seq = this._searchSeq = (this._searchSeq || 0) + 1;
        const slow = setTimeout(() => {          // the first search can take seconds (index load)
            if (seq === this._searchSeq) results.innerHTML =
                `<div class="search-empty search-loading"><span class="search-spinner"></span>${this.ui.searchLoading}</div>`;
        }, 300);
        try {
            const resp = await API.search(query, { limit: 10, lang: this.lang });
            if (seq !== this._searchSeq) return;         // a newer keystroke owns the list
            this.searchIdx = -1;
            if (!renderSearchResults(results, resp, {
                lang: this.lang, onOpenCode: code => { this.closeSearch(); this.showDashboard(code); } })) {
                results.innerHTML = `<div class="search-empty">${this.ui.searchNoResults}</div>`;
            }
        } catch (_) {
            if (seq === this._searchSeq) results.innerHTML = `<div class="search-empty">${this.ui.searchError}</div>`;
        } finally {
            clearTimeout(slow);
        }
    }

    moveSearchIdx(delta) {
        const items = document.querySelectorAll('#search-results .search-item');
        if (!items.length) return;
        items.forEach(i => i.classList.remove('active'));
        this.searchIdx = Math.max(-1, Math.min(items.length - 1, this.searchIdx + delta));
        if (this.searchIdx >= 0) {
            items[this.searchIdx].classList.add('active');
            items[this.searchIdx].scrollIntoView({ block: 'nearest' });
        }
    }

    selectSearchItem() {
        const items = document.querySelectorAll('#search-results .search-item');
        if (this.searchIdx >= 0 && this.searchIdx < items.length) {
            items[this.searchIdx].click();
        }
    }

    // --- Utilities ----------------------------------------------------------
    shortName(name) {
        // Remove numbering prefix like "1. " or "A.01 ", then title-case
        // INS ships some names with an empty "()" at the end; drop it.
        const stripped = name.replace(/^[A-Z]?\.\d*\s*/, '').replace(/^\d+\.\s*/, '')
            .replace(/\s*\(\s*\)\s*$/, '');
        // Title-case: first letter upper, rest lower (handles all-caps from API)
        return stripped.charAt(0).toUpperCase() + stripped.slice(1).toLowerCase();
    }
}


// ---------------------------------------------------------------------------
// Bootstrap
// ---------------------------------------------------------------------------
document.addEventListener('DOMContentLoaded', () => {
    window.app = new LensApp();
});

// Handle browser back/forward
window.addEventListener('popstate', () => {
    const params = new URLSearchParams(location.search);
    const code = params.get('code');
    const page = params.get('page');
    const cat  = params.get('cat');
    if (page === 'about') {
        window.app.showAbout();
    } else if (code) {
        window.app.showDashboardV1(code);
    } else if (cat) {
        window.app._urlCat = cat;
        window.app.showBrowse();
    } else {
        window.app.showBrowse();
    }
});
