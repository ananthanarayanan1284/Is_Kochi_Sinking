/* Kochi Ground Watch · data decoding, projection maths and colour scales.
   Data: data/kochi_data.js (built by build/make_data.py from the published GeoNode package). */
(function () {
  'use strict';
  const KG = (window.KG = window.KG || {});
  const M = (KG.M = window.KOCHI_META);
  KG.T0 = 2025;              // projections start in 2025, as in the published 2050 layer
  KG.YEAR_MAX = 10000;

  // ------------------------------------------------------------------ decoding
  KG.load = async function () {
    const s = atob(window.KOCHI_BIN);
    const bytes = new Uint8Array(s.length);
    for (let i = 0; i < s.length; i++) bytes[i] = s.charCodeAt(i);
    const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
    const buf = await new Response(stream).arrayBuffer();
    const T = { float32: Float32Array, int16: Int16Array, uint8: Uint8Array, uint16: Uint16Array };
    const D = { n: M.n };
    for (const [k, L] of Object.entries(M.layout)) D[k] = new T[L.type](buf, L.offset, L.length);
    const n = D.n;
    D.vel = new Float32Array(n); D.unc = new Float32Array(n); D.h = new Float32Array(n); D.chk = new Float32Array(n);
    D.pos = new Float32Array(n * 3);          // lon, lat, 0 (deck.gl expects 3 values per position)
    for (let i = 0; i < n; i++) {
      D.vel[i] = D.vel10[i] / 10;
      D.unc[i] = D.unc10[i] / 10;
      D.h[i] = D.hcm[i] === M.nodata ? NaN : D.hcm[i] / 100;
      D.chk[i] = D.chk10[i] === M.nodata ? NaN : D.chk10[i] / 10;
      D.pos[3 * i] = D.lon[i];
      D.pos[3 * i + 1] = D.lat[i];
    }
    D.seasonT = M.seasons.map((x) => KG.decYear(x.mid));
    KG.D = D;
    return D;
  };

  KG.decYear = function (iso) {
    const d = new Date(iso + 'T00:00:00Z'), y = d.getUTCFullYear();
    const a = Date.UTC(y, 0, 1), b = Date.UTC(y + 1, 0, 1);
    return y + (d - a) / (b - a);
  };
  KG.seasonVal = (i, s) => (s === 0 ? 0 : KG.D.seasons[(s - 1) * KG.D.n + i]);
  KG.seriesOf = (i) => M.seasons.map((_, s) => KG.seasonVal(i, s));
  KG.isFocus = (i) => (KG.D.flags[i] & 4) !== 0;
  KG.inZone = (i) => (KG.D.flags[i] & 2) !== 0;
  KG.low10 = (i) => (KG.D.flags[i] & 1) !== 0;
  KG.text = (k, i) => M.tables[k][KG.D['i_' + k][i]];
  KG.clsText = (i) => M.cls_txt[String(KG.D.cls[i])];

  // ------------------------------------------------------------------ projection (straight-line arithmetic)
  // only significant sinking counts; apparent rising is noise and is treated as 0
  KG.sinkRate = (i) => { const v = KG.D.vel[i]; return v < -M.detection_limit ? -v : 0; };
  KG.rate = (i, sea, withSink) => sea + (withSink ? KG.sinkRate(i) : 0);                 // mm/yr
  KG.heightAt = (i, T, sea, withSink) => KG.D.h[i] - (KG.rate(i, sea, withSink) * (T - KG.T0)) / 1000; // m above that year's sea
  KG.yearAtSea = function (i, sea, withSink) {
    const h = KG.D.h[i];
    if (!(h === h)) return NaN;              // no ground height here
    if (h <= 0) return KG.T0;                // already at or below mean sea level today
    const r = KG.rate(i, sea, withSink);
    return r > 0 ? KG.T0 + (h * 1000) / r : Infinity;
  };

  // all measured focus-area pixels with a ground height: sorted "year at sea level" for the curves and milestones
  KG.focusProjection = function (sea) {
    const D = KG.D;
    let m = 0;
    for (let i = 0; i < D.n; i++) if ((D.flags[i] & 4) && D.h[i] === D.h[i]) m++;
    const a = new Float64Array(m), b = new Float64Array(m);
    let k = 0, nowBelow = 0;
    for (let i = 0; i < D.n; i++) {
      if (!((D.flags[i] & 4) && D.h[i] === D.h[i])) continue;
      a[k] = KG.yearAtSea(i, sea, true);
      b[k] = KG.yearAtSea(i, sea, false);
      if (D.h[i] <= 0) nowBelow++;
      k++;
    }
    a.sort(); b.sort();
    return { withSink: a, seaOnly: b, n: m, km2: m * M.pixel_km2, nowBelow };
  };
  KG.countBelow = function (sorted, T) {      // number of pixels whose ground is at or below that year's sea by year T
    let lo = 0, hi = sorted.length;
    while (lo < hi) { const mid = (lo + hi) >> 1; if (sorted[mid] <= T) lo = mid + 1; else hi = mid; }
    return lo;
  };
  KG.quantileYear = (sorted, q) => sorted[Math.min(sorted.length - 1, Math.max(0, Math.ceil(q * sorted.length) - 1))];

  // ------------------------------------------------------------------ slider <-> year (log-like projection scale)
  KG.SEASON_STEP = 35;                        // slider units per dry season (0 .. 280)
  KG.PROJ_START = 300;                        // projection part of the slider: 300 .. 1000
  KG.yearFromV = (v) => Math.round(KG.T0 - 1 + Math.pow(KG.YEAR_MAX - KG.T0 + 1, (v - KG.PROJ_START) / (1000 - KG.PROJ_START)));
  KG.vFromYear = (y) => KG.PROJ_START + ((1000 - KG.PROJ_START) * Math.log(Math.max(1, y - KG.T0 + 1))) / Math.log(KG.YEAR_MAX - KG.T0 + 1);

  // ------------------------------------------------------------------ colours
  const hex = (h) => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];
  KG.hex = hex;
  // movement since the 2017 dry season: same classes and colours as the published year-by-year layer
  KG.CUM = [
    { max: -60, c: '#67001F', label: 'below −60 mm' },
    { max: -40, c: '#B2182B', label: '−60 to −40' },
    { max: -20, c: '#D6604D', label: '−40 to −20' },
    { max: -10, c: '#F4A582', label: '−20 to −10' },
    { max: 0, c: null, label: '−10 to 0 mm (within noise)' },
    { max: Infinity, c: null, hide: true, label: 'above 0 mm: not sinking (not shown)' },
  ];
  // average rate 2017-2024: significance classes as on the main map
  KG.CLS = {
    1: { c: '#8E0D1F', label: 'sinking > 10 mm/yr' },
    2: { c: '#D6604D', label: 'sinking 5–10 mm/yr' },
    3: { c: '#F4A582', label: 'sinking 3–5 mm/yr (likely)' },
    4: { c: null, label: 'no significant sinking (0 to −3 mm/yr)' },
    5: { c: null, hide: true, label: '0 mm/yr and above: not sinking (not shown)' },
  };
  // projection: ground height above the sea level of the chosen year
  KG.PROJ = [
    { max: -1, c: '#0B3C78', label: 'more than 1 m below that year’s sea' },
    { max: 0, c: '#2F7CC0', label: 'below that year’s sea level' },
    { max: 0.5, c: '#E6550D', label: '0 – 0.5 m above' },
    { max: 1, c: '#FD8D3C', label: '0.5 – 1 m above' },
    { max: 2, c: '#FDD0A2', label: '1 – 2 m above' },
    { max: Infinity, c: null, label: 'more than 2 m above' },
  ];
  const CUM_RGB = KG.CUM.map((x) => (x.c ? hex(x.c) : null));
  const CLS_RGB = {}; for (const k in KG.CLS) CLS_RGB[k] = KG.CLS[k].c ? hex(KG.CLS[k].c) : null;
  const PROJ_RGB = KG.PROJ.map((x) => (x.c ? hex(x.c) : null));

  KG.cumClass = (v) => { for (let k = 0; k < KG.CUM.length; k++) if (v < KG.CUM[k].max) return k; return KG.CUM.length - 1; };
  KG.projClass = (h) => { for (let k = 0; k < KG.PROJ.length; k++) if (h < KG.PROJ[k].max) return k; return KG.PROJ.length - 1; };

  function neutral(base) {
    if (base === 'satellite') return [236, 238, 240, 70];
    if (base === 'light') return [92, 102, 112, 46];
    return [205, 212, 220, 48];
  }
  KG.neutralCss = (base) => { const n = neutral(base); return `rgba(${n[0]},${n[1]},${n[2]},${Math.min(1, (n[3] / 255) * 2.2).toFixed(2)})`; };

  // measured views show only sinking ground: a pixel at 0 or above is hidden
  KG.isHidden = function (i, S) {
    if (S.mode === 'projection') return false;
    if (S.colorBy === 'rate') return !(KG.D.vel[i] < 0) || !!KG.CLS[KG.D.cls[i]].hide;
    return KG.seasonVal(i, S.season) > 0;          // the 2017 start frame (exactly 0) stays visible as grey
  };

  // fills colours (RGBA bytes) and 3D heights (metres) for every pixel
  KG.paint = function (S, colors, elev) {
    const D = KG.D, n = D.n, N = neutral(S.base);
    const dimMix = S.base === 'light' ? [150, 156, 162] : [110, 116, 124];
    for (let i = 0; i < n; i++) {
      let rgb = null, a = 232, e = 0, hidden = false;
      if (S.mode === 'projection') {
        const h = D.h[i];
        if (h === h) {
          const hT = KG.heightAt(i, S.year, S.sea, S.withSink);
          rgb = PROJ_RGB[KG.projClass(hT)];
          e = Math.min(15, Math.max(0, hT)) * 45;
          if (!rgb) a = N[3];
        } else { a = 18; }
      } else if (S.colorBy === 'rate') {
        hidden = KG.isHidden(i, S);
        rgb = CLS_RGB[D.cls[i]];
        e = D.cls[i] <= 3 ? -D.vel[i] * 22 : 0;
      } else {
        const v = KG.seasonVal(i, S.season);
        hidden = KG.isHidden(i, S);
        rgb = CUM_RGB[KG.cumClass(v)];
        e = v < -10 ? -v * 6 : 0;
      }
      if (hidden) {                                // not sinking (0 and above): not drawn at all
        const o = 4 * i;
        colors[o] = colors[o + 1] = colors[o + 2] = colors[o + 3] = 0;
        elev[i] = 0;
        continue;
      }
      let r, g, b;
      if (rgb) { r = rgb[0]; g = rgb[1]; b = rgb[2]; } else { r = N[0]; g = N[1]; b = N[2]; if (a > N[3]) a = N[3]; }
      if (!(D.flags[i] & 4)) {                     // outside the focus area: dimmed and desaturated
        r = r * 0.45 + dimMix[0] * 0.55; g = g * 0.45 + dimMix[1] * 0.55; b = b * 0.45 + dimMix[2] * 0.55;
        a = a * 0.3; e = e * 0.35;
      }
      const o = 4 * i;
      colors[o] = r; colors[o + 1] = g; colors[o + 2] = b; colors[o + 3] = a;
      elev[i] = e;
    }
  };

  // ------------------------------------------------------------------ formatting
  const MINUS = '−';
  KG.fmt = function (v, d = 1, plus = true) {
    if (!(v === v)) return '–';
    const s = Math.abs(v).toFixed(d);
    if (Number(s) === 0) return (0).toFixed(d);
    return (v < 0 ? MINUS : plus ? '+' : '') + s;
  };
  KG.fmtYear = function (y) {
    if (!(y === y)) return '–';
    if (y === Infinity) return 'never at these rates';
    if (y > 99999) return 'after 100,000';
    const r = Math.round(y);
    return r < 10000 ? String(r) : r.toLocaleString('en-US');
  };
  // "year at sea level" as text: ground already at or below today's mean sea level is said so, not shown as 2025
  KG.seaYearText = function (i, sea, withSink) {
    const h = KG.D.h[i];
    if (!(h === h)) return 'no ground height';
    if (h <= 0) return 'already at or below (DeltaDTM ≤ 0 m)';
    return KG.fmtYear(KG.yearAtSea(i, sea, withSink));
  };
  KG.fmtKm2 = (v) => (v >= 100 ? v.toFixed(0) : v >= 10 ? v.toFixed(1) : v.toFixed(2));
  KG.esc = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
  KG.uniMinus = (s) => String(s).replace(/(^|[\s(])-(?=\d)/g, '$1' + MINUS);
})();
