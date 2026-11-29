// Kochi Ground Movement Portal (custom page; to be finished after the GeoNode/GeoServer part).
// Reads the real results Notebook 03 writes to web/data/.

const CONFIG = {
  // Optional live layers from GeoServer, e.g. 'http://192.168.1.20/geoserver/ows'
  GEOSERVER_WMS: '',
  WMS_LAYERS: [
    { name: 'geonode:kochi_velocity_vertical_mm_yr', title: 'Velocity raster (GeoServer WMS)' },
    { name: 'geonode:kochi_risk_zones', title: 'Risk zones (GeoServer WMS)' },
  ],
  // Link to the KoboToolbox web form ("Collect data" → "Open" link), opened by "Report a problem"
  KOBO_FORM_URL: '',
  SEA_LEVEL_RISE: 1.75,
  LOW_ELEVATION: 10,
};

// Same classes and colours as the notebooks and the GeoServer styles (mm/yr; negative = sinking)
const VEL_BREAKS = [-10, -6, -3, -1.75, 1.75, 3, 6];
const CUM_BREAKS = [-50, -30, -15, -5, 5, 15, 30];
const COLORS = ['#B2182B', '#D6604D', '#EF8A62', '#FDDBC7', '#F0F0EE', '#D1E5F0', '#67A9CF', '#2166AC'];
const REPORT_COLORS = { wall_crack: '#A8471F', floor_crack: '#C2662F', tilting: '#7A3B8F', waterlogging: '#2166AC',
                        road_sinking: '#5C6B77', well_change: '#1B7F6B', other: '#34495A' };
const REPORT_LABELS = { wall_crack: 'Wall crack', floor_crack: 'Floor or ground crack', tilting: 'Tilting',
                        waterlogging: 'Waterlogging', road_sinking: 'Road sinking', well_change: 'Well water change',
                        other: 'Other' };

let DATA_DIR = 'data/';
const state = { mode: 'vel', dateIdx: 0, onlyRisk: false, onlyLow: false };
let map, pointsLayer, zonesLayer, areasLayer, reportsLayer, rasterLayer, chart, locMarker;
let points = [], series = {}, dates = [], zones = null, summary = {};

const $ = (id) => document.getElementById(id);
const fmt = (v, d = 1) => (v === null || v === undefined || Number.isNaN(v)) ? '–' : Number(v).toFixed(d);

function colorFor(v, breaks) {
  if (v === null || v === undefined || Number.isNaN(v)) return '#999';
  for (let i = 0; i < breaks.length; i++) if (v < breaks[i]) return COLORS[i];
  return COLORS[COLORS.length - 1];
}

async function getJSON(name, optional = false) {
  try {
    const r = await fetch(DATA_DIR + name);
    if (!r.ok) throw new Error(name);
    return await r.json();
  } catch (e) {
    if (optional) return null;
    throw e;
  }
}

async function init() {
  summary = await getJSON('summary.json');
  const [pts, ts, zz, areas, reports, bounds] = await Promise.all([
    getJSON('points.geojson'), getJSON('timeseries.json'), getJSON('risk_zones.geojson'),
    getJSON('areas.geojson', true), getJSON('reports.geojson', true), getJSON('velocity_bounds.json', true),
  ]);
  points = pts.features;
  series = ts.series;
  dates = ts.dates;
  zones = zz;

  $('period-pill').textContent = `Sentinel‑1 InSAR · ${summary.period || ''}`;
  $('kpi-risk').textContent = fmt(summary.risk_km2_estimated ?? summary.risk_km2_measured, 1);
  $('kpi-fast').textContent = fmt(summary.fastest_mm, 1);
  $('data-note').innerHTML = `<b>Data:</b> Sentinel‑1 (ESA, via ASF), ${summary.n_dates || '–'} dates, ` +
    `${summary.n_pairs || '–'} interferograms (ASF HyP3 + MintPy SBAS), ${summary.pixel_m || 80} m pixels. ` +
    `Rates within ±${summary.uncertain_below_mm || 2} mm/yr are within the uncertainty.`;

  map = L.map('map', { preferCanvas: true }).setView([9.99, 76.29], 12);
  const base = 'https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/';
  L.tileLayer(base + 'World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}',
    { maxZoom: 16, attribution: 'Basemap © Esri, HERE, Garmin, © OpenStreetMap contributors' }).addTo(map);
  L.tileLayer(base + 'World_Light_Gray_Reference/MapServer/tile/{z}/{y}/{x}', { maxZoom: 16, pane: 'shadowPane' }).addTo(map);

  if (bounds) {
    rasterLayer = L.imageOverlay(DATA_DIR + 'velocity.png', bounds, { opacity: 0.8 });
  } else {
    $('lyr-raster').disabled = true;
    $('lyr-raster').parentElement.style.opacity = 0.45;
  }
  zonesLayer = L.geoJSON(zones, { style: { color: '#B2182B', weight: 2, dashArray: '6 5', fillColor: '#B2182B', fillOpacity: 0.12 },
    onEachFeature: (f, l) => l.bindTooltip(`Risk zone · ${fmt(f.properties.area_km2, 2)} km²`) });
  if (areas) {
    areasLayer = L.geoJSON(areas, { style: { color: '#0E2A3B', weight: 1.5, fill: false, dashArray: '2 4' },
      onEachFeature: (f, l) => l.bindTooltip(`${f.properties.area}: median ${fmt(f.properties.median_mm, 1)} mm/yr`) });
    renderRanking(areas.features);
  }
  if (reports && reports.features.length) {
    reportsLayer = L.geoJSON(reports, {
      pointToLayer: (f, ll) => L.circleMarker(ll, { radius: 8, color: '#fff', weight: 3, fillOpacity: 1,
        fillColor: REPORT_COLORS[f.properties.problem] || '#0E2A3B' }),
      onEachFeature: (f, l) => l.bindPopup(`<div class="pop"><h5>${REPORT_LABELS[f.properties.problem] || f.properties.problem}</h5>` +
        `<table><tr><td>Severity</td><td>${f.properties.severity || '–'}</td></tr>` +
        `<tr><td>Reported</td><td>${f.properties.submitted || '–'}</td></tr>` +
        `<tr><td>Sinking here</td><td>${fmt(f.properties.vel_mm, 1)} mm/yr</td></tr></table>` +
        (f.properties.notes ? `<div class="sub">${f.properties.notes}</div>` : '') + '</div>'),
    });
    renderReports(reports.features);
  } else {
    $('lyr-reports').disabled = true;
  }
  addWmsLayers();

  $('date-slider').max = Math.max(dates.length - 1, 0);
  $('date-slider').value = dates.length - 1;
  state.dateIdx = dates.length - 1;
  updateDateLabel();

  drawPoints();
  syncLayers();
  drawLegend();
  if (zones.features.length) map.fitBounds(zonesLayer.getBounds().pad(1.2));

  for (const id of ['lyr-points', 'lyr-raster', 'lyr-zones', 'lyr-areas', 'lyr-reports']) $(id).addEventListener('change', syncLayers);
  $('color-mode').addEventListener('change', (e) => { state.mode = e.target.value; drawPoints(); drawLegend(); });
  $('f-risk').addEventListener('change', (e) => { state.onlyRisk = e.target.checked; drawPoints(); });
  $('f-low').addEventListener('change', (e) => { state.onlyLow = e.target.checked; drawPoints(); });
  $('date-slider').addEventListener('input', (e) => {
    state.dateIdx = +e.target.value; updateDateLabel();
    if (state.mode === 'cum') drawPoints();
  });
  $('btn-locate').addEventListener('click', locate);
  $('btn-report').addEventListener('click', () => {
    if (CONFIG.KOBO_FORM_URL) window.open(CONFIG.KOBO_FORM_URL, '_blank');
    else alert('Set KOBO_FORM_URL in web/app.js to the KoboToolbox form link.');
  });
}

function addWmsLayers() {
  if (!CONFIG.GEOSERVER_WMS) return;
  const box = $('wms-layers');
  CONFIG.WMS_LAYERS.forEach((w, i) => {
    const lyr = L.tileLayer.wms(CONFIG.GEOSERVER_WMS, { layers: w.name, format: 'image/png', transparent: true, opacity: 0.8 });
    const label = document.createElement('label');
    label.className = 'layer';
    label.innerHTML = `<input type="checkbox" id="wms-${i}"> ${w.title}`;
    box.appendChild(label);
    label.querySelector('input').addEventListener('change', (e) => e.target.checked ? lyr.addTo(map) : map.removeLayer(lyr));
  });
}

function syncLayers() {
  const pairs = [['lyr-points', pointsLayer], ['lyr-raster', rasterLayer], ['lyr-zones', zonesLayer],
                 ['lyr-areas', areasLayer], ['lyr-reports', reportsLayer]];
  for (const [id, lyr] of pairs) {
    if (!lyr) continue;
    if ($(id).checked) lyr.addTo(map); else map.removeLayer(lyr);
  }
  if (reportsLayer && $('lyr-reports').checked) reportsLayer.bringToFront();
}

function valueOf(f) {
  if (state.mode === 'vel') return f.properties.vel_mm;
  const s = series[String(f.properties.pid)];
  return s ? s[state.dateIdx] : null;
}

function drawPoints() {
  if (pointsLayer) map.removeLayer(pointsLayer);
  const breaks = state.mode === 'vel' ? VEL_BREAKS : CUM_BREAKS;
  const markers = [];
  for (const f of points) {
    const p = f.properties;
    if (state.onlyRisk && !(p.vel_mm < -CONFIG.SEA_LEVEL_RISE)) continue;
    if (state.onlyLow && !(p.elev_m < CONFIG.LOW_ELEVATION)) continue;
    const [lon, lat] = f.geometry.coordinates;
    const m = L.circleMarker([lat, lon], { radius: 3.6, stroke: false, fillOpacity: 0.95, fillColor: colorFor(valueOf(f), breaks) });
    m.on('click', () => selectPoint(f, m));
    markers.push(m);
  }
  pointsLayer = L.layerGroup(markers);
  if ($('lyr-points').checked) pointsLayer.addTo(map);
  if (zonesLayer && $('lyr-zones').checked) zonesLayer.bringToFront();
}

function drawLegend() {
  const breaks = state.mode === 'vel' ? VEL_BREAKS : CUM_BREAKS;
  const unit = state.mode === 'vel' ? 'mm/yr' : 'mm';
  const rows = COLORS.map((c, i) => {
    const lo = i === 0 ? null : breaks[i - 1], hi = i === breaks.length ? null : breaks[i];
    const txt = lo === null ? `below ${hi}` : hi === null ? `above ${lo}` : `${lo} to ${hi}`;
    return `<div class="row"><span class="sw" style="background:${c}"></span>${txt} ${unit}</div>`;
  }).reverse();
  $('legend').innerHTML = rows.join('') + '<div class="sub">red = sinking · blue = rising</div>';
}

function updateDateLabel() {
  $('date-label').textContent = dates.length ? dates[state.dateIdx] : '–';
}

function selectPoint(f, marker) {
  const p = f.properties;
  const risk = p.vel_mm < -CONFIG.SEA_LEVEL_RISE && p.elev_m < CONFIG.LOW_ELEVATION;
  marker.bindPopup(`<div class="pop"><h5>Point ${p.pid}</h5><table>
    <tr><td>Movement</td><td>${fmt(p.vel_mm, 1)} mm/yr</td></tr>
    <tr><td>Uncertainty</td><td>± ${fmt(p.std_mm, 1)} mm/yr</td></tr>
    <tr><td>Total since start</td><td>${fmt(p.cum_mm, 0)} mm</td></tr>
    <tr><td>Elevation</td><td>${fmt(p.elev_m, 1)} m</td></tr></table>
    <span class="badge" style="background:${risk ? '#B2182B' : '#5C6B77'}">${risk ? 'AT RISK' : 'not in risk class'}</span></div>`).openPopup();
  const s = series[String(p.pid)] || [];
  $('chart-title').textContent = `Point ${p.pid} · ${fmt(p.vel_mm, 1)} mm/yr`;
  $('chart-sub').textContent = 'Vertical movement since the first date (mm); dashed = linear trend';
  const t0 = new Date(dates[0]);
  const trend = dates.map((d) => p.vel_mm * (new Date(d) - t0) / (365.25 * 864e5));
  const data = {
    labels: dates,
    datasets: [
      { label: 'movement (mm)', data: s, borderColor: '#0E2A3B', borderWidth: 2, pointRadius: 0, tension: 0.2 },
      { label: 'trend', data: trend, borderColor: '#B2182B', borderWidth: 2, borderDash: [6, 4], pointRadius: 0 },
    ],
  };
  if (chart) chart.destroy();
  chart = new Chart($('chart'), {
    type: 'line', data,
    options: { responsive: true, maintainAspectRatio: false, animation: false, plugins: { legend: { display: false } },
      scales: { x: { ticks: { maxTicksLimit: 6, autoSkip: true }, grid: { display: false } },
                y: { title: { display: true, text: 'mm' }, grid: { color: '#EEE8DC' } } } },
  });
}

function renderRanking(features) {
  const rows = features.map((f) => f.properties).filter((p) => p.n_points > 0 && !String(p.area).includes('reference'))
    .sort((a, b) => b.risk_pct - a.risk_pct).slice(0, 8);
  $('ranking').innerHTML = rows.map((p) => `<div class="rank"><span>${p.area}</span>` +
    `<div class="track"><div class="b" style="width:${Math.min(p.risk_pct, 100)}%"></div></div>` +
    `<span class="n">${fmt(p.risk_pct, 0)}%</span></div>`).join('');
}

function renderReports(features) {
  const rows = features.map((f) => f.properties).sort((a, b) => String(b.submitted).localeCompare(String(a.submitted))).slice(0, 5);
  $('reports-list').innerHTML = rows.map((p) => `<div class="rep"><span class="tag" style="background:${REPORT_COLORS[p.problem] || '#5C6B77'}">` +
    `${REPORT_LABELS[p.problem] || p.problem}</span><div>${p.submitted || ''} · ${fmt(p.vel_mm, 1)} mm/yr here</div></div>`).join('');
}

// Point-in-polygon (ray casting) for the "my location" check
function inRing(lon, lat, ring) {
  let inside = false;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const [xi, yi] = ring[i], [xj, yj] = ring[j];
    if ((yi > lat) !== (yj > lat) && lon < (xj - xi) * (lat - yi) / (yj - yi) + xi) inside = !inside;
  }
  return inside;
}
function inZones(lon, lat) {
  return zones.features.some((f) => {
    const g = f.geometry;
    const polys = g.type === 'Polygon' ? [g.coordinates] : g.coordinates;
    return polys.some((poly) => inRing(lon, lat, poly[0]) && !poly.slice(1).some((h) => inRing(lon, lat, h)));
  });
}

function nearest(lon, lat) {
  let best = null, bestD = Infinity;
  const k = Math.cos(lat * Math.PI / 180);
  for (const f of points) {
    const [x, y] = f.geometry.coordinates;
    const d = ((x - lon) * k) ** 2 + (y - lat) ** 2;
    if (d < bestD) { bestD = d; best = f; }
  }
  return { f: best, metres: Math.sqrt(bestD) * 111320 };
}

function showLocation(lat, lon) {
  if (locMarker) map.removeLayer(locMarker);
  locMarker = L.circleMarker([lat, lon], { radius: 10, color: '#fff', weight: 4, fillColor: '#2166AC', fillOpacity: 1 }).addTo(map);
  map.setView([lat, lon], 15);
  const { f, metres } = nearest(lon, lat);
  const inside = inZones(lon, lat);
  $('loc-card').hidden = false;
  if (!f || metres > 600) {
    $('loc-text').innerHTML = 'No measurement within 600 m of you (vegetation or water). ' + (inside ? 'You are inside a risk zone.' : '');
    return;
  }
  const v = f.properties.vel_mm;
  $('loc-text').innerHTML = `<b>${v < 0 ? 'sinking' : 'rising'} about ${fmt(Math.abs(v), 1)} mm/yr</b><br>` +
    `<span class="sub">nearest measurement ${Math.round(metres)} m away · ` +
    `${inside ? 'inside a risk zone' : 'outside the risk zones'}</span>`;
}

function locate() {
  if (!navigator.geolocation) { alert('Location is not available in this browser.'); return; }
  navigator.geolocation.getCurrentPosition((pos) => showLocation(pos.coords.latitude, pos.coords.longitude),
    () => alert('Could not get your location. Allow location access and try again.'), { enableHighAccuracy: true, timeout: 15000 });
}

init().catch((e) => {
  console.error(e);
  document.body.insertAdjacentHTML('afterbegin', '<div id="notice">Could not load data. Open this page through a web server ' +
    '(for example: python3 -m http.server, in the web folder), not by double-clicking the file.</div>');
});
