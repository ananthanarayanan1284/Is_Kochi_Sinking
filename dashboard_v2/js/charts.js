/* Kochi Ground Watch · small SVG charts (no chart library) */
(function () {
  'use strict';
  const KG = window.KG;
  const NS = 'http://www.w3.org/2000/svg';

  function el(tag, attrs, parent, text) {
    const e = document.createElementNS(NS, tag);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    if (text != null) e.textContent = text;
    if (parent) parent.appendChild(e);
    return e;
  }
  function ticks(min, max, count) {
    const span = max - min || 1, raw = span / count, mag = Math.pow(10, Math.floor(Math.log10(raw))), f = raw / mag;
    const step = (f >= 7.5 ? 10 : f >= 3.5 ? 5 : f >= 1.5 ? 2 : 1) * mag, out = [];
    for (let v = Math.ceil(min / step) * step; v <= max + step * 1e-6; v += step) out.push(Math.round(v / step) * step);
    return out;
  }
  function svg(container, W, H, label) {
    container.innerHTML = '';
    return el('svg', { viewBox: `0 0 ${W} ${H}`, class: 'chart-svg', role: 'img', 'aria-label': label }, container);
  }
  const minus = (v, d = 0) => KG.fmt(v, d, false);

  // ---------------------------------------------------------------- dry-season movement of one or two pixels
  // series: [{i, color, label}] ; opt: {season (index to highlight) | null, trend: bool}
  KG.seasonChart = function (container, series, opt = {}) {
    const W = 360, H = 196, L = 40, R = 12, T = 14, B = 26;
    const tS = KG.D.seasonT, t0 = tS[0], tEnd = tS[tS.length - 1];
    const x0 = Math.floor(t0), x1 = tEnd + 0.25;
    let lo = 0, hi = 0;
    const data = series.map((s) => {
      const v = KG.seriesOf(s.i), vel = KG.D.vel[s.i], unc = KG.D.unc[s.i];
      const trA = 0, trB = vel * (tEnd - t0), band = unc * (tEnd - t0);
      lo = Math.min(lo, ...v, trB - (opt.trend ? band : 0)); hi = Math.max(hi, ...v, trB + (opt.trend ? band : 0));
      return { ...s, v, vel, unc, trA, trB, band };
    });
    const pad = Math.max(4, (hi - lo) * 0.1); lo -= pad; hi += pad;
    const X = (t) => L + ((t - x0) / (x1 - x0)) * (W - L - R);
    const Y = (v) => T + ((hi - v) / (hi - lo)) * (H - T - B);
    const s = svg(container, W, H, 'Movement since the 2017 dry season');
    for (const v of ticks(lo, hi, 4)) {
      el('line', { x1: L, x2: W - R, y1: Y(v), y2: Y(v), class: v === 0 ? 'axis-zero' : 'grid' }, s);
      el('text', { x: L - 6, y: Y(v) + 3.5, class: 'tick', 'text-anchor': 'end' }, s, minus(v));
    }
    for (let y = Math.ceil(x0); y <= Math.floor(x1); y += 2) el('text', { x: X(y), y: H - 8, class: 'tick', 'text-anchor': 'middle' }, s, String(y));
    el('text', { x: 4, y: 10, class: 'axis-label' }, s, 'mm');
    if (opt.season != null && opt.season >= 0) {
      const xs = X(tS[opt.season]);
      el('line', { x1: xs, x2: xs, y1: T - 4, y2: H - B, class: 'cursor' }, s);
    }
    data.forEach((d, k) => {
      if (opt.trend) {
        const pts = [[t0, d.trA + 0], [tEnd, d.trB + d.band], [tEnd, d.trB - d.band]];
        el('polygon', { points: pts.map(([t, v]) => `${X(t)},${Y(v)}`).join(' '), fill: d.color, 'fill-opacity': 0.12 }, s);
      }
      el('line', { x1: X(t0), y1: Y(d.trA), x2: X(tEnd), y2: Y(d.trB), stroke: d.color, 'stroke-width': 1.4, 'stroke-dasharray': '4 4', opacity: 0.85 }, s);
      el('polyline', { points: d.v.map((v, j) => `${X(tS[j])},${Y(v)}`).join(' '), fill: 'none', stroke: d.color, 'stroke-width': 2.2, 'stroke-linejoin': 'round' }, s);
      d.v.forEach((v, j) => {
        const c = el('circle', { cx: X(tS[j]), cy: Y(v), r: j === opt.season ? 4.6 : 3.2, fill: j === opt.season ? d.color : 'var(--panel-solid)', stroke: d.color, 'stroke-width': 1.8 }, s);
        const sn = KG.M.seasons[j];
        el('title', {}, c, `${d.label ? d.label + ' · ' : ''}${sn.label} dry season (${sn.images} image${sn.images > 1 ? 's' : ''}): ${minus(v)} mm`);
      });
    });
  };

  // ---------------------------------------------------------------- ground height above the sea of each year, one pixel
  KG.heightChart = function (container, i, S) {
    const W = 360, H = 170, L = 40, R = 14, T = 14, B = 26;
    const h = KG.D.h[i];
    if (!(h === h)) { container.innerHTML = '<p class="muted small">No ground height is available for this pixel.</p>'; return; }
    const yA = KG.yearAtSea(i, S.sea, true), yB = KG.yearAtSea(i, S.sea, false);
    let xEnd = Math.max(isFinite(yA) ? yA : 0, isFinite(yB) ? yB : 0) * 1.0;
    if (!isFinite(xEnd) || xEnd <= KG.T0 + 5) xEnd = Math.max(KG.T0 + 100, S.mode === 'projection' ? S.year : 0);
    xEnd = Math.min(KG.YEAR_MAX, KG.T0 + (xEnd - KG.T0) * 1.08);
    // y range: from a little below the sea line to a little above today's height; lines are clipped to the plot
    const span = Math.max(0.5, Math.abs(h));
    const lo = Math.min(0, h) - 0.45 * span, hi = Math.max(h, 0) + 0.12 * span;
    const X = (t) => L + ((t - KG.T0) / (xEnd - KG.T0)) * (W - L - R);
    const Y = (v) => T + ((hi - v) / (hi - lo)) * (H - T - B);
    const s = svg(container, W, H, 'Ground height above the sea level of each year');
    const cid = 'clip' + Math.random().toString(36).slice(2, 8);
    el('rect', { x: L, y: T, width: W - L - R, height: H - T - B }, el('clipPath', { id: cid }, el('defs', {}, s)));
    for (const v of ticks(lo, hi, 4)) {
      el('line', { x1: L, x2: W - R, y1: Y(v), y2: Y(v), class: v === 0 ? 'axis-zero' : 'grid' }, s);
      el('text', { x: L - 6, y: Y(v) + 3.5, class: 'tick', 'text-anchor': 'end' }, s, minus(v, Math.abs(hi - lo) < 4 ? 1 : 0));
    }
    for (const t of ticks(KG.T0, xEnd, 4)) if (t >= KG.T0) el('text', { x: X(t), y: H - 8, class: 'tick', 'text-anchor': 'middle' }, s, String(t));
    el('text', { x: 4, y: 10, class: 'axis-label' }, s, 'm');
    el('rect', { x: L, y: Y(0), width: W - L - R, height: Math.max(0, Y(lo) - Y(0)), class: 'sea-fill' }, s);
    el('text', { x: W - R - 4, y: Y(0) + 13, class: 'tick sea-label', 'text-anchor': 'end' }, s, 'below that year’s sea');
    const marks = [];
    const line = (yz, colour, dash, withSink) => {
      el('line', { x1: X(KG.T0), y1: Y(h), x2: X(xEnd), y2: Y(KG.heightAt(i, xEnd, S.sea, withSink)), stroke: colour, 'stroke-width': 2.2,
        'stroke-dasharray': dash, 'clip-path': `url(#${cid})` }, s);
      if (isFinite(yz) && yz > KG.T0 && yz <= xEnd) marks.push([yz, colour]);
    };
    line(yB, 'var(--sea-only)', '5 4', false);
    line(yA, 'var(--with-sink)', '', true);
    marks.sort((a, b) => a[0] - b[0]).forEach(([yz, colour], k) => {
      el('circle', { cx: X(yz), cy: Y(0), r: 4, fill: colour }, s);
      const near = marks.length === 2 && Math.abs(X(marks[1][0]) - X(marks[0][0])) < 44;
      el('text', { x: X(yz), y: Y(0) - 8 - (near && k === 1 ? 12 : 0), class: 'tick strong', 'text-anchor': 'middle', fill: colour }, s, KG.fmtYear(yz));
    });
    if (S.mode === 'projection' && S.year <= xEnd) {
      el('line', { x1: X(S.year), x2: X(S.year), y1: T - 4, y2: H - B, class: 'cursor' }, s);
    }
  };

  // ---------------------------------------------------------------- focus land below the sea vs year (log-like x axis)
  KG.areaChart = function (container, P, S) {
    const W = 300, H = 150, L = 34, R = 10, T = 12, B = 24;
    const xv = (y) => Math.log(Math.max(1, y - KG.T0 + 1)) / Math.log(KG.YEAR_MAX - KG.T0 + 1);
    const X = (y) => L + xv(y) * (W - L - R);
    const pk = KG.M.pixel_km2, top = P.km2;
    const Y = (km2) => T + (1 - km2 / top) * (H - T - B);
    const s = svg(container, W, H, 'Measured focus land below the sea level of each year');
    for (const v of ticks(0, top, 3)) {
      el('line', { x1: L, x2: W - R, y1: Y(v), y2: Y(v), class: 'grid' }, s);
      el('text', { x: L - 5, y: Y(v) + 3.5, class: 'tick', 'text-anchor': 'end' }, s, String(v));
    }
    for (const y of [2050, 2100, 2500, 5000, 10000]) el('text', { x: X(y), y: H - 8, class: 'tick', 'text-anchor': 'middle' }, s, y >= 10000 ? '10k' : String(y));
    el('text', { x: 4, y: 9, class: 'axis-label' }, s, 'km²');
    const path = (arr) => {
      const pts = [];
      for (let k = 0; k <= 160; k++) {
        const y = Math.round(KG.yearFromV(KG.PROJ_START + (k / 160) * (1000 - KG.PROJ_START)));
        pts.push(`${X(y).toFixed(1)},${Y(KG.countBelow(arr, y) * pk).toFixed(1)}`);
      }
      return pts.join(' ');
    };
    el('polyline', { points: path(P.seaOnly), fill: 'none', stroke: 'var(--sea-only)', 'stroke-width': 2, 'stroke-dasharray': '5 4' }, s);
    el('polyline', { points: path(P.withSink), fill: 'none', stroke: 'var(--with-sink)', 'stroke-width': 2.4 }, s);
    const xs = X(S.year);
    el('line', { x1: xs, x2: xs, y1: T - 4, y2: H - B, class: 'cursor' }, s);
    el('circle', { cx: xs, cy: Y(KG.countBelow(P.withSink, S.year) * pk), r: 4, fill: 'var(--with-sink)' }, s);
    el('circle', { cx: xs, cy: Y(KG.countBelow(P.seaOnly, S.year) * pk), r: 3.4, fill: 'var(--sea-only)' }, s);
  };

  // ---------------------------------------------------------------- per-season bars (stats panel)
  KG.seasonBars = function (container, values, highlight) {
    const W = 300, H = 92, L = 30, R = 6, T = 10, B = 18;
    const lo = Math.min(-10, ...values), n = values.length, bw = (W - L - R) / n;
    const Y = (v) => T + (v / lo) * (H - T - B);
    const s = svg(container, W, H, 'Fastest-sinking tenth in view, by dry season');
    for (const v of ticks(lo, 0, 2)) {
      el('line', { x1: L, x2: W - R, y1: Y(v), y2: Y(v), class: v === 0 ? 'axis-zero' : 'grid' }, s);
      el('text', { x: L - 4, y: Y(v) + 3.5, class: 'tick', 'text-anchor': 'end' }, s, minus(v));
    }
    values.forEach((v, k) => {
      const x = L + k * bw + bw * 0.18, y0 = Y(0), y1 = Y(Math.min(0, v));
      const r = el('rect', { x, y: y0, width: bw * 0.64, height: Math.max(0.5, y1 - y0), rx: 2, class: k === highlight ? 'bar on' : 'bar' }, s);
      el('title', {}, r, `${KG.M.seasons[k].label}: ${minus(v)} mm`);
      if (k % 2 === 0 || k === n - 1) el('text', { x: x + bw * 0.32, y: H - 5, class: 'tick', 'text-anchor': 'middle' }, s, KG.M.seasons[k].label.length > 4 ? '24/25' : KG.M.seasons[k].label);
    });
  };
})();
