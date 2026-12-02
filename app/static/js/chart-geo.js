/**
 * Choropleth map chart for geo_time datasets
 * Uses ECharts map series with registered Romania GeoJSON
 */

let _geoJsonData = null;
let _geoRegistered = false;
let _regionsData = null;
let _regionsRegistered = false;
let _macrosData = null;
let _macrosRegistered = false;

/**
 * Load and register Romania GeoJSON with ECharts.
 * geoLevel: 'county' (default) | 'region' | 'macroregion'
 * Returns true if successful.
 */
async function loadRomaniaGeoJSON(geoLevel = 'county') {
    if (geoLevel === 'region') {
        if (_regionsRegistered) return true;
        try {
            if (!_regionsData) {
                const resp = await fetch('/geo/romania-regions.geojson');
                if (!resp.ok) throw new Error(`GeoJSON fetch failed: ${resp.status}`);
                _regionsData = await resp.json();
            }
            echarts.registerMap('Romania-regions', _regionsData);
            _regionsRegistered = true;
            window._geoDataLoaded = true;
            return true;
        } catch (err) {
            console.error('Failed to load Romania regions GeoJSON:', err);
            return false;
        }
    }
    if (geoLevel === 'macroregion') {
        if (_macrosRegistered) return true;
        try {
            if (!_macrosData) {
                const resp = await fetch('/geo/romania-macroregions.geojson');
                if (!resp.ok) throw new Error(`GeoJSON fetch failed: ${resp.status}`);
                _macrosData = await resp.json();
            }
            echarts.registerMap('Romania-macroregions', _macrosData);
            _macrosRegistered = true;
            window._geoDataLoaded = true;
            return true;
        } catch (err) {
            console.error('Failed to load Romania macroregions GeoJSON:', err);
            return false;
        }
    }
    // county (default)
    if (_geoRegistered) return true;
    try {
        if (!_geoJsonData) {
            const resp = await fetch('/geo/romania-counties.geojson');
            if (!resp.ok) throw new Error(`GeoJSON fetch failed: ${resp.status}`);
            _geoJsonData = await resp.json();
        }
        echarts.registerMap('Romania', _geoJsonData);
        _geoRegistered = true;
        window._geoDataLoaded = true;
        return true;
    } catch (err) {
        console.error('Failed to load Romania GeoJSON:', err);
        return false;
    }
}


/**
 * Which geo level the returned rows actually hold.
 *
 * Counting the dimension's *metadata* options instead pins the answer for the
 * life of the dataset: ART101C's REF_AREA lists macroregions, regions and
 * counties, so "does it have counties?" is always yes and the grain switcher
 * appeared to do nothing. The rows know what the current slice contains.
 *
 * Single source of truth — chart-factory calls this to decide which GeoJSON
 * to register, and a mismatch crashes ECharts on an unregistered map.
 */
function detectGeoLevel(rows, geoIdx, geoDimMeta) {
    if (!geoDimMeta || geoIdx == null || geoIdx < 0) return 'county';
    const byValue = {};
    for (const opt of (geoDimMeta.options || [])) {
        const lvl = opt.parsed?.geo_level;
        if (!lvl) continue;
        for (const key of [opt.nom_item_id, opt.sdmx_value, (opt.label || '').trim()]) {
            if (key != null && key !== '') byValue[String(key)] = lvl;
        }
    }
    const counts = {};
    for (const row of (rows || [])) {
        const lvl = byValue[String(row[geoIdx]).trim()];
        if (lvl) counts[lvl] = (counts[lvl] || 0) + 1;
    }
    const ranked = Object.entries(counts).sort((a, b) => b[1] - a[1]);
    return ranked.length ? ranked[0][0] : 'county';
}


/**
 * No map can be drawn (non-Romanian geography, or no row matches a loaded
 * map): rank the entities in a horizontal bar chart for the latest period.
 */
function choroplethFallback(chart, container, config, data, metadata) {
    try { chart.dispose(); } catch (e) { /* already gone */ }
    const cols = data.columns;
    const timeIdx = config.time_dim ? cols.indexOf(config.time_dim) : -1;
    let rows = data.rows;
    if (timeIdx !== -1) {
        const periods = uniqueValues(rows, timeIdx);
        const last = periods[periods.length - 1];
        rows = rows.filter(r => r[timeIdx] === last);
    }
    return createHorizontalBarChart(container,
        { ...config, x_axis_dim: config.geo_dim, series_dim: null, time_dim: null },
        { ...data, rows }, metadata);
}


/**
 * Create a choropleth map chart.
 * Data shape: rows = [[geo_id, time_id, value], ...] or [[geo_id, ..., time_id, value]]
 * config.geo_dim, config.time_dim specify which columns hold geo and time IDs.
 */
function createChoroplethChart(container, config, data, metadata) {
    const chart = echarts.init(container);

    const cols = data.columns;
    const labels = data.column_labels;
    const rows = data.rows;
    const valueIdx = cols.length - 1;

    const geoDim = config.geo_dim;
    const timeDim = config.time_dim;
    const geoIdx = geoDim ? cols.indexOf(geoDim) : -1;
    const timeIdx = timeDim ? cols.indexOf(timeDim) : -1;

    if (geoIdx === -1) {
        // No geo dim — fall back to line chart
        return createTimeSeriesChart(container, config, data, metadata);
    }

    const geoLabels = labels[geoDim] || {};
    const timeLabels = labels[timeDim] || {};

    // Build geo_name_clean → nom_item_id mapping from metadata dimensions
    const geoNameMap = {}; // geo_name_clean → { nom_item_id, label, geo_level }
    const geoDimMeta = metadata.dimensions.find(d => d.dim_column_name === geoDim);
    if (geoDimMeta) {
        for (const opt of geoDimMeta.options) {
            if (opt.parsed && opt.parsed.geo_name_clean) {
                geoNameMap[opt.nom_item_id] = {
                    label: opt.label,
                    geo_level: opt.parsed.geo_level || 'unknown',
                    geo_name_clean: opt.parsed.geo_name_clean,
                };
            }
        }
    }

    const geoLevel = detectGeoLevel(rows, geoIdx, geoDimMeta);
    if (!['county', 'region', 'macroregion'].includes(geoLevel)) {
        return choroplethFallback(chart, container, config, data, metadata);
    }
    const mapName = geoLevel === 'county' ? 'Romania'
        : geoLevel === 'region' ? 'Romania-regions'
        : 'Romania-macroregions';

    // v2: integer nom_item_id set for detected level
    const geoIds = new Set();
    for (const [id, info] of Object.entries(geoNameMap)) {
        if (info.geo_level === geoLevel) geoIds.add(Number(id));
    }

    // String geo values (v3 SDMX names, or legacy label strings with
    // indentation/diacritics): map every known spelling — trimmed label,
    // sdmx value, clean name — onto the GeoJSON-matching clean name.
    const geoNameByString = {};
    if (geoDimMeta) {
        for (const opt of geoDimMeta.options) {
            if (opt.parsed?.geo_level !== geoLevel) continue;
            const clean = opt.parsed.geo_name_clean || (opt.label || '').trim();
            if (!clean) continue;
            geoNameByString[clean] = clean;
            if (opt.label) geoNameByString[opt.label.trim()] = clean;
            if (opt.sdmx_value) geoNameByString[String(opt.sdmx_value).trim()] = clean;
        }
    }

    // Get unique time points
    const timeIds = timeIdx !== -1 ? uniqueValues(rows, timeIdx) : [null];
    const timeLabelsClean = timeIds.map(id => {
        if (id === null) return '';
        let lbl = (timeLabels[String(id)] || String(id));
        return lbl.replace(/^Anul\s+/, '');
    });

    // Build data frames: { timeId: {countyName: value} }
    // Uses last-write-wins per county to deduplicate multiple dimension combos
    // Handles both v2 (integer nom_item_id) and v3 (SDMX string) geo values
    const framesMaps = {};
    for (const row of rows) {
        const geoId = row[geoIdx];

        let countyName;
        const isStringGeo = typeof geoId === 'string' && isNaN(Number(geoId));
        if (isStringGeo) {
            // Geo name string — normalize through the known-spellings map
            countyName = geoNameByString[geoId.trim()] || null;
            if (!countyName) continue;
        } else {
            // v2: geoId is a nom_item_id integer
            const numId = Number(geoId);
            if (!geoIds.has(numId)) continue;
            const info = geoNameMap[numId];
            countyName = info ? info.geo_name_clean : null;
        }
        if (!countyName) continue;

        const timeId = timeIdx !== -1 ? row[timeIdx] : null;
        const value = row[valueIdx];
        if (value === null || value === undefined) continue;

        if (!framesMaps[timeId]) framesMaps[timeId] = {};
        framesMaps[timeId][countyName] = value;
    }
    // Convert to array format
    const frames = {};
    for (const [timeId, map] of Object.entries(framesMaps)) {
        frames[timeId] = Object.entries(map).map(([name, value]) => ({ name, value }));
    }

    // No row matches the loaded map: rank the entities instead of a blank map
    if (Object.keys(frames).length === 0) {
        return choroplethFallback(chart, container, config, data, metadata);
    }

    // Compute global min/max for consistent color scale
    let globalMin = Infinity, globalMax = -Infinity;
    for (const frame of Object.values(frames)) {
        for (const d of frame) {
            if (d.value < globalMin) globalMin = d.value;
            if (d.value > globalMax) globalMax = d.value;
        }
    }

    // Use the latest time point as default
    let defaultTimeIdx = timeIds.length - 1;
    // Page-level year control (dashboard-v2): it owns the period, so the
    // map draws one frame, without its own timeline, and exposes a setter.
    const pageYear = config._pageYear === true;
    if (pageYear) {
        const at = timeIds.findIndex(t => String(t) === config._pageYearId);
        if (at !== -1) defaultTimeIdx = at;
        chart.__years = {
            labels: timeLabelsClean,
            set: id => {
                const i = timeIds.findIndex(t => String(t) === String(id));
                chart.setOption({ series: [{ data: i === -1 ? [] : (frames[timeIds[i]] || []) }] });
            },
        };
    }
    const defaultData = frames[timeIds[defaultTimeIdx]] || [];

    const option = {
        tooltip: {
            trigger: 'item',
            formatter: function (params) {
                if (params.value !== undefined && !isNaN(params.value)) {
                    return `<b>${params.name}</b><br/>Value: <b>${formatNumber(params.value)}</b>`;
                }
                return `<b>${params.name}</b><br/>No data`;
            },
        },
        visualMap: {
            min: globalMin,
            max: globalMax,
            left: 'left',
            top: 'center',
            orient: 'vertical',
            text: ['High', 'Low'],
            realtime: false,
            calculable: true,
            inRange: {
                color: ['#e0f2fe', '#38bdf8', '#0369a1', '#1e3a5f'],
            },
            textStyle: { fontSize: 11 },
            itemWidth: 12,
            itemHeight: 100,
        },
        series: [{
            name: metadata.matrix_name || 'Value',
            type: 'map',
            map: mapName,
            roam: true,
            scaleLimit: { min: 0.8, max: 6 },
            emphasis: {
                label: { show: true, fontSize: 12 },
                itemStyle: { areaColor: '#f59e0b' },
            },
            label: {
                show: false,
            },
            data: defaultData,
        }],
        animationDurationUpdate: 300,
    };

    // Show year label for the displayed time point
    if (timeIds.length > 0 && !pageYear) {
        option.title = {
            text: timeLabelsClean[defaultTimeIdx] || '',
            right: 20,
            top: 10,
            textStyle: { fontSize: 22, fontWeight: 300, color: '#9ca3af' },
        };
    }

    // Time slider with play control when the data spans multiple periods —
    // same timeline pattern as chart-demographic.js. The visualMap keeps the
    // global min/max so colors stay comparable across years.
    if (timeIds.length > 1 && !pageYear) {
        option.baseOption = {
            timeline: {
                axisType: 'category',
                data: timeLabelsClean,
                autoPlay: false,
                playInterval: 1200,
                currentIndex: defaultTimeIdx,
                bottom: 6,
                left: 80,
                right: 80,
                height: 36,
                label: { fontSize: 11 },
                controlStyle: { itemSize: 18 },
            },
            title: option.title,
            tooltip: option.tooltip,
            visualMap: option.visualMap,
            series: option.series,
            animationDurationUpdate: option.animationDurationUpdate,
        };
        option.options = timeIds.map((tid, i) => ({
            title: { text: timeLabelsClean[i] || '' },
            series: [{ data: frames[tid] || [] }],
        }));
        delete option.title;
        delete option.tooltip;
        delete option.visualMap;
        delete option.series;
        delete option.animationDurationUpdate;
    }

    chart.setOption(option);
    addMapResetButton(chart, container, config._lang);
    return chart;
}

/** "Reset" button, shown only while the map is zoomed or moved. */
function addMapResetButton(chart, container, lang) {
    if (getComputedStyle(container).position === 'static') container.style.position = 'relative';
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'geo-reset-btn';
    btn.textContent = (lang || document.documentElement.lang) === 'en' ? 'Reset map' : (lang || document.documentElement.lang) === 'hu' ? 'Térkép visszaállítása' : 'Resetează harta';
    btn.style.cssText = 'position:absolute;right:10px;bottom:10px;z-index:3;font-size:12px;padding:2px 10px;'
        + 'border-radius:10px;border:1px solid var(--border, #ccc);background:var(--bg-2, #fff);'
        + 'color:var(--text-1, #333);cursor:pointer;';
    btn.hidden = true;
    btn.addEventListener('click', () => {
        chart.setOption({ series: [{ zoom: 1, center: null }] });
        btn.hidden = true;
    });
    container.appendChild(btn);
    chart.on('georoam', () => {
        const s = chart.getOption().series?.[0] || {};
        btn.hidden = !(Math.abs((s.zoom ?? 1) - 1) > 0.01 || s.center);
    });
}
