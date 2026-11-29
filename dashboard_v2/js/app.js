/* Kochi Ground Watch · map, layers and wiring (MapLibre GL + deck.gl; no GeoNode, no GeoServer) */
(function () {
  'use strict';
  const KG = window.KG;
  const V = window.KOCHI_VECTORS;
  const $ = (id) => document.getElementById(id);
  const BEFORE = 'labels-dark';             // deck layers sit under the basemap labels

  KG.S = {
    mode: 'measured', season: KG.M.seasons.length - 1, year: 2100, sea: KG.M.sea_mm_yr, withSink: true,
    colorBy: 'season', is3d: false, sat: false, theme: 'dark', baseKey: 'dark',
    selected: null, report: null, pins: [], drawerTab: 'detail', reports: [], pulse: null, hover: -1,
  };

  // ---------------------------------------------------------------- basemap style: online tiles over a local offline fallback
  // Esri basemaps (free with attribution, no key): dark/light gray canvas, imagery, and their label layers
  const esri = (svc) => [`https://services.arcgisonline.com/ArcGIS/rest/services/${svc}/MapServer/tile/{z}/{y}/{x}`];
  const CANVAS = 'Basemap © Esri, HERE, Garmin, © OpenStreetMap contributors, and the GIS user community';
  function style() {
    return {
      version: 8,
      sources: {
        dark: { type: 'raster', tiles: esri('Canvas/World_Dark_Gray_Base'), tileSize: 256, maxzoom: 16, attribution: CANVAS },
        light: { type: 'raster', tiles: esri('Canvas/World_Light_Gray_Base'), tileSize: 256, maxzoom: 16, attribution: CANVAS },
        sat: { type: 'raster', tiles: esri('World_Imagery'), tileSize: 256, maxzoom: 19, attribution: 'Imagery © Esri, Maxar, Earthstar Geographics' },
        lblDark: { type: 'raster', tiles: esri('Canvas/World_Dark_Gray_Reference'), tileSize: 256, maxzoom: 16 },
        lblLight: { type: 'raster', tiles: esri('Canvas/World_Light_Gray_Reference'), tileSize: 256, maxzoom: 16 },
        district: { type: 'geojson', data: V.district },
        areas: { type: 'geojson', data: V.areas },
      },
      layers: [
        { id: 'bg', type: 'background', paint: { 'background-color': '#0D1822' } },
        { id: 'fb-land', type: 'fill', source: 'district', paint: { 'fill-color': '#17232E' } },
        { id: 'fb-areas', type: 'line', source: 'areas', paint: { 'line-color': '#33465A', 'line-width': 1 } },
        { id: 'base-dark', type: 'raster', source: 'dark' },
        { id: 'base-light', type: 'raster', source: 'light', layout: { visibility: 'none' } },
        { id: 'base-sat', type: 'raster', source: 'sat', layout: { visibility: 'none' }, paint: { 'raster-saturation': -0.25, 'raster-brightness-max': 0.85 } },
        { id: 'labels-dark', type: 'raster', source: 'lblDark', paint: { 'raster-opacity': 0.6 } },
        { id: 'labels-light', type: 'raster', source: 'lblLight', layout: { visibility: 'none' }, paint: { 'raster-opacity': 0.6 } },
      ],
    };
  }
  function applyBase() {
    const S = KG.S, m = KG.map;
    S.baseKey = S.sat ? 'satellite' : S.theme;
    const vis = (id, on) => m.setLayoutProperty(id, 'visibility', on ? 'visible' : 'none');
    vis('base-dark', !S.sat && S.theme === 'dark');
    vis('base-light', !S.sat && S.theme === 'light');
    vis('base-sat', S.sat);
    vis('labels-dark', S.sat || S.theme === 'dark');
    vis('labels-light', !S.sat && S.theme === 'light');
    const light = S.theme === 'light' && !S.sat;
    m.setPaintProperty('bg', 'background-color', light ? '#D5E1EA' : '#0D1822');
    m.setPaintProperty('fb-land', 'fill-color', light ? '#F4F2EC' : '#17232E');
    m.setPaintProperty('fb-areas', 'line-color', light ? '#B9C3CC' : '#33465A');
    $('btnBase').textContent = S.sat ? 'Map' : 'Satellite';
  }

  // ---------------------------------------------------------------- deck.gl layers
  function textColor() { return KG.S.theme === 'light' && !KG.S.sat ? [14, 26, 37, 255] : [240, 245, 250, 255]; }
  function haloColor() { return KG.S.theme === 'light' && !KG.S.sat ? [255, 255, 255, 230] : [8, 14, 20, 230]; }

  function areaLabels() {
    return V.areas.features.map((f) => {
      const ring = f.geometry.type === 'Polygon' ? f.geometry.coordinates[0] : f.geometry.coordinates[0][0];
      let x = 0, y = 0;
      ring.forEach((p) => { x += p[0]; y += p[1]; });
      return { name: f.properties.name.replace(' (reference)', ' (zero ref.)'), pos: [x / ring.length, y / ring.length] };
    });
  }
  let LABELS = null, IDX = null;
  KG.paintVersion = 0;

  KG.buildLayers = function () {
    const S = KG.S, D = KG.D, L = [];
    const dash = deck.PathStyleExtension ? [new deck.PathStyleExtension({ dash: true })] : [];
    L.push(new deck.ColumnLayer({
      id: 'pixels', beforeId: BEFORE,
      data: IDX || (IDX = Array.from({ length: D.n }, (_, i) => i)),
      getPosition: (i, { target }) => { target[0] = D.lon[i]; target[1] = D.lat[i]; target[2] = 0; return target; },
      getFillColor: (i, { target }) => { const c = KG.colors, o = 4 * i; target[0] = c[o]; target[1] = c[o + 1]; target[2] = c[o + 2]; target[3] = c[o + 3]; return target; },
      getElevation: (i) => KG.elev[i],
      updateTriggers: { getFillColor: KG.paintVersion, getElevation: KG.paintVersion },
      diskResolution: 4, radius: 40 * Math.SQRT2, angle: 45, coverage: 1,
      extruded: S.is3d, elevationScale: 1, flatShading: true,
      pickable: true, highlightedObjectIndex: S.hover, highlightColor: [255, 255, 255, 140],
      material: { ambient: 0.6, diffuse: 0.55, shininess: 12, specularColor: [40, 40, 40] },
      transitions: S.is3d ? { getElevation: 350 } : undefined,
    }));
    L.push(new deck.GeoJsonLayer({
      id: 'zones', beforeId: BEFORE, data: V.zones, filled: false, stroked: true,
      getLineColor: S.theme === 'light' && !S.sat ? [20, 30, 40, 170] : [255, 255, 255, 150], lineWidthMinPixels: 1, lineWidthMaxPixels: 2,
      visible: S.mode === 'measured' && !S.is3d,
      updateTriggers: { getLineColor: [S.theme, S.sat] },
    }));
    L.push(new deck.GeoJsonLayer({
      id: 'focus', beforeId: BEFORE, data: V.focus, filled: false, stroked: true,
      getLineColor: [94, 196, 234, 230], lineWidthMinPixels: 2,
      getDashArray: [6, 4], dashJustified: true, extensions: dash,
    }));
    const lonMin = 76.195, lonMax = 76.435;
    L.push(new deck.PathLayer({
      id: 'south-limit', beforeId: BEFORE, data: [{ path: [[lonMin, KG.M.south_limit], [lonMax, KG.M.south_limit]] }],
      getPath: (d) => d.path, getColor: [255, 160, 120, 200], widthMinPixels: 1.5, getDashArray: [3, 3], extensions: dash,
    }));
    L.push(new deck.TextLayer({
      id: 'south-label', beforeId: BEFORE, data: [{ pos: [lonMin + 0.003, KG.M.south_limit - 0.004] }],
      getPosition: (d) => d.pos, getText: () => 'Not shown south of 9.86° N: the two independent image sets disagree',
      getSize: 11, getColor: [255, 170, 130, 255], getTextAnchor: 'start', getAlignmentBaseline: 'top', characterSet: 'auto',
      fontFamily: 'Inter, system-ui, sans-serif', fontWeight: 600, fontSettings: { sdf: true }, parameters: { depthTest: false }, outlineWidth: 3, outlineColor: haloColor(),
      updateTriggers: { outlineColor: [S.theme, S.sat] },
    }));
    L.push(new deck.TextLayer({
      id: 'area-labels', beforeId: BEFORE, data: LABELS || (LABELS = areaLabels()),
      getPosition: (d) => d.pos, getText: (d) => d.name, getSize: 12.5, getColor: textColor(),
      fontFamily: 'Inter, system-ui, sans-serif', fontWeight: 650, fontSettings: { sdf: true }, parameters: { depthTest: false }, outlineWidth: 4, outlineColor: haloColor(),
      characterSet: 'auto', billboard: true, visible: !S.is3d || KG.map.getZoom() < 15,
      updateTriggers: { getColor: [S.theme, S.sat], outlineColor: [S.theme, S.sat] },
    }));
    // selection and pins
    const marks = [];
    S.pins.forEach((i, k) => marks.push({ pos: [D.lon[i], D.lat[i]], color: KG.PIN[k].rgb, label: KG.PIN[k].key }));
    if (S.selected != null) marks.push({ pos: [D.lon[S.selected], D.lat[S.selected]], color: [255, 255, 255], label: '' });
    L.push(new deck.ScatterplotLayer({
      id: 'marks', data: marks, getPosition: (d) => d.pos, getRadius: 62, radiusUnits: 'meters', radiusMinPixels: 7,
      filled: false, stroked: true, getLineColor: (d) => d.color, lineWidthMinPixels: 2.5, lineWidthUnits: 'pixels', getLineWidth: 2.5,
      updateTriggers: { getLineColor: [S.pins.join(','), S.selected] },
    }));
    L.push(new deck.TextLayer({
      id: 'mark-labels', data: marks.filter((m) => m.label), getPosition: (d) => d.pos, getText: (d) => d.label,
      getSize: 13, getColor: (d) => [...d.color, 255], getPixelOffset: [12, -12], fontWeight: 800, fontFamily: 'Inter, system-ui, sans-serif',
      fontSettings: { sdf: true }, parameters: { depthTest: false }, outlineWidth: 4, outlineColor: [0, 0, 0, 220],
    }));
    // resident reports
    const sevRgb = (r) => KG.hex(KG.SEV[r.severity].c);
    L.push(new deck.ScatterplotLayer({
      id: 'reports', data: S.reports, getPosition: (r) => [r.lon, r.lat], getRadius: (r) => KG.SEV[r.severity].r, radiusUnits: 'pixels',
      getFillColor: (r) => [...sevRgb(r), 255], stroked: true, getLineColor: (r) => (r.severity === 'minor' ? [171, 71, 188, 255] : [255, 255, 255, 255]),
      lineWidthUnits: 'pixels', getLineWidth: 2, pickable: true,
      parameters: { depthTest: false },
      updateTriggers: { getFillColor: S.reports.length, getRadius: S.reports.length },
    }));
    if (S.report) {
      L.push(new deck.ScatterplotLayer({
        id: 'report-sel', data: [S.report], getPosition: (r) => [r.lon, r.lat], getRadius: 16, radiusUnits: 'pixels',
        filled: false, stroked: true, getLineColor: [255, 255, 255, 255], lineWidthUnits: 'pixels', getLineWidth: 2, parameters: { depthTest: false },
      }));
    }
    if (S.pulse) {
      const t = (performance.now() - S.pulse.start) / 1000;
      const ph = (t % 1.4) / 1.4;
      L.push(new deck.ScatterplotLayer({
        id: 'pulse', data: [S.pulse], getPosition: (p) => [p.lon, p.lat], getRadius: 10 + ph * 34, radiusUnits: 'pixels',
        filled: false, stroked: true, getLineColor: [199, 125, 219, Math.round(255 * (1 - ph))], lineWidthUnits: 'pixels', getLineWidth: 3,
        parameters: { depthTest: false }, updateTriggers: { getRadius: t, getLineColor: t },
      }));
    }
    return L;
  };

  KG.refreshLayers = function () { if (KG.overlay) KG.overlay.setProps({ layers: KG.buildLayers() }); };

  KG.animatePulse = function () {
    const step = () => {
      const S = KG.S;
      if (!S.pulse) return;
      if (performance.now() - S.pulse.start > 9000) { S.pulse = null; KG.refreshLayers(); return; }
      KG.refreshLayers();
      requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  };

  // ---------------------------------------------------------------- one update path for every change
  KG.update = function (o = {}) {
    const S = KG.S;
    if (o.sea) KG.P = KG.focusProjection(S.sea);
    if (o.paint) {
      const c = new Uint8Array(KG.D.n * 4), e = new Float32Array(KG.D.n);
      KG.paint(S, c, e);
      KG.colors = c; KG.elev = e; KG.paintVersion++;
    }
    KG.refreshLayers();
    KG.updateTimelineText();
    KG.updateLegend();
    $('statsMeasured').hidden = S.mode !== 'measured';
    $('statsProjection').hidden = S.mode !== 'projection';
    $('colorSeg').classList.toggle('disabled', S.mode !== 'measured');
    if (S.mode === 'measured') KG.updateViewStats(); else KG.updateProjStats();
    KG.renderDrawer();
  };

  // ---------------------------------------------------------------- start
  async function start() {
    await KG.load();
    KG.P = KG.focusProjection(KG.S.sea);
    const narrow = innerWidth < 900;
    const map = (KG.map = new maplibregl.Map({
      container: 'map', style: style(), center: [76.268, 9.955], zoom: 11.3, minZoom: 9, maxZoom: 18, maxPitch: 70,
      attributionControl: { compact: true }, dragRotate: true,
    }));
    map.addControl(new maplibregl.NavigationControl({ visualizePitch: true }), 'top-right');
    map.addControl(new maplibregl.ScaleControl({ maxWidth: 110, unit: 'metric' }), 'bottom-right');
    KG.overlay = new deck.MapboxOverlay({ interleaved: true, layers: [] });
    // hover and click: picked directly from the map's own mouse events (works the same in every browser)
    const pick = (pt) => {
      const info = KG.overlay.pickObject({ x: pt.x, y: pt.y, radius: 2, layerIds: ['reports', 'pixels'] });
      return info ? Object.assign(info, { x: pt.x, y: pt.y }) : { x: pt.x, y: pt.y };
    };
    let hoverFrame = 0, lastPt = null;
    map.on('mousemove', (e) => {
      lastPt = e.point;
      if (hoverFrame) return;
      hoverFrame = requestAnimationFrame(() => {
        hoverFrame = 0;
        if (!lastPt || !KG.colors) return;
        const info = pick(lastPt);
        const idx = info.layer && info.layer.id === 'pixels' ? info.index : -1;
        if (idx !== KG.S.hover) { KG.S.hover = idx; KG.refreshLayers(); }
        map.getCanvas().style.cursor = info.layer ? 'pointer' : '';
        KG.showTooltip(info);
      });
    });
    map.on('mouseout', () => { lastPt = null; KG.hideTooltip(); if (KG.S.hover !== -1) { KG.S.hover = -1; KG.refreshLayers(); } });
    map.on('click', (e) => {
      const info = pick(e.point);
      if (info.layer && info.layer.id === 'reports' && info.object) KG.openReport(info.object);
      else if (info.layer && info.layer.id === 'pixels' && info.index >= 0) KG.openPixel(info.index);
    });
    // when the basemap tiles cannot load (no internet), MapLibre may stop drawing before it fires 'load':
    // nudge it with a repaint until it does, so the dashboard always starts
    let started = false;
    const nudge = setInterval(() => { if (started) clearInterval(nudge); else map.triggerRepaint(); }, 800);
    map.on('load', () => {
      if (started) return;
      started = true;
      map.addControl(KG.overlay);
      applyBase();
      map.fitBounds([[KG.M.focus[0], KG.M.focus[1]], [KG.M.focus[2], KG.M.focus[3]]],
        { padding: narrow ? { top: 120, bottom: 230, left: 20, right: 20 } : { top: 90, bottom: 120, left: 350, right: 40 }, duration: 0 });
      KG.update({ paint: true });
      $('loading').classList.add('done');
      setTimeout(() => $('loading').remove(), 600);
      KG.initLive();
    });
    let tileErrors = 0;
    map.on('error', (e) => {
      if (e && e.sourceId && ['dark', 'light', 'sat', 'lblDark', 'lblLight'].includes(e.sourceId)) {
        tileErrors++;
        if (tileErrors === 3) { $('badge').hidden = false; $('badge').textContent = 'Background map offline: showing local outlines. All data still works.'; }
      }
    });
    let t = null;
    map.on('moveend', () => { clearTimeout(t); t = setTimeout(KG.updateViewStats, 120); });
    map.on('zoomend', () => { if (KG.S.is3d) KG.refreshLayers(); });

    map.once('idle', () => document.querySelectorAll('.maplibregl-ctrl-attrib').forEach((a) => a.classList.remove('maplibregl-compact-show')));
    if (narrow) $('stats').classList.add('collapsed');
    KG.initTimeline();
    KG.initQr();
    KG.initAlertsButton();
    wire();
  }

  function wire() {
    const S = KG.S;
    document.querySelectorAll('#colorSeg button').forEach((b) => b.addEventListener('click', () => {
      S.colorBy = b.dataset.color;
      document.querySelectorAll('#colorSeg button').forEach((x) => x.classList.toggle('on', x === b));
      KG.update({ paint: true });
    }));
    $('btn3d').addEventListener('click', () => {
      S.is3d = !S.is3d;
      $('btn3d').setAttribute('aria-pressed', String(S.is3d));
      KG.map.easeTo(S.is3d ? { pitch: 58, bearing: -22, duration: 1100 } : { pitch: 0, bearing: 0, duration: 900 });
      KG.update({ paint: false });
      toastInfo(S.is3d ? 'Column height = how much the ground sank (or, in Projection, height above that year’s sea), greatly exaggerated. Right-drag or Ctrl-drag to turn.' : '');
    });
    $('btnBase').addEventListener('click', () => { S.sat = !S.sat; applyBase(); KG.update({ paint: true }); });
    $('btnTheme').addEventListener('click', () => {
      S.theme = S.theme === 'dark' ? 'light' : 'dark';
      document.documentElement.dataset.theme = S.theme;
      applyBase(); KG.update({ paint: true });
    });
    $('drawerClose').addEventListener('click', KG.closeDrawer);
    document.querySelectorAll('#drawerTabs button').forEach((b) => b.addEventListener('click', () => KG.openDrawer(b.dataset.tab)));
    const sea = $('seaRate');
    sea.addEventListener('input', () => { S.sea = +sea.value; KG.update({ paint: true, sea: true }); });
    document.querySelectorAll('.presets button').forEach((b) => b.addEventListener('click', () => {
      S.sea = +b.dataset.sea; sea.value = S.sea; KG.update({ paint: true, sea: true });
    }));
    $('withSink').addEventListener('change', (e) => { S.withSink = e.target.checked; KG.update({ paint: true }); });
    $('statsHandle').addEventListener('click', () => $('stats').classList.toggle('collapsed'));
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !$('drawer').hidden) KG.closeDrawer(); });
  }

  let infoTimer = null;
  function toastInfo(text) {
    const b = $('badge');
    clearTimeout(infoTimer);
    if (!text) { b.hidden = true; return; }
    b.hidden = false; b.textContent = text;
    infoTimer = setTimeout(() => (b.hidden = true), 7000);
  }

  start().catch((err) => {
    console.error(err);
    const l = $('loading');
    if (l) l.innerHTML = `<p>Could not start the dashboard: ${KG.esc(err.message)}</p><p class="small">Use a recent Chrome or Edge.</p>`;
  });
})();
