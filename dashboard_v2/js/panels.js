/* Kochi Ground Watch · tooltip, statistics, legend, details drawer, compare and CSV */
(function () {
  'use strict';
  const KG = window.KG;
  const $ = (id) => document.getElementById(id);
  const esc = (s) => KG.esc(s);
  const PIN = [{ key: 'A', color: '#38BDF8', rgb: [56, 189, 248] }, { key: 'B', color: '#FBBF24', rgb: [251, 191, 36] }];
  KG.PIN = PIN;
  const SEV = { severe: { c: '#6A1B9A', label: 'Severe', r: 9 }, moderate: { c: '#AB47BC', label: 'Moderate', r: 7.5 }, minor: { c: '#E1BEE7', label: 'Minor', r: 6 } };
  KG.SEV = SEV;

  function swatchFor(i) {
    const S = KG.S;
    if (S.mode === 'projection') {
      const h = KG.D.h[i];
      if (!(h === h)) return KG.neutralCss(S.baseKey);
      return KG.PROJ[KG.projClass(KG.heightAt(i, S.year, S.sea, S.withSink))].c || KG.neutralCss(S.baseKey);
    }
    if (KG.isHidden(i, S)) return 'transparent';
    if (S.colorBy === 'rate') return KG.CLS[KG.D.cls[i]].c || KG.neutralCss(S.baseKey);
    return KG.CUM[KG.cumClass(KG.seasonVal(i, S.season))].c || KG.neutralCss(S.baseKey);
  }
  const clsChip = (i) => (KG.D.vel[i] < 0 ? KG.CLS[KG.D.cls[i]].c || KG.neutralCss(KG.S.baseKey) : 'transparent');
  const legendSw = (x, nc) => (x.hide ? 'transparent' : x.c || nc);
  const seaTxt = () => `${KG.S.sea.toFixed(2).replace(/0$/, '')} mm/yr`;

  // ---------------------------------------------------------------- tooltip
  KG.showTooltip = function (info) {
    const tt = $('tooltip'), S = KG.S, D = KG.D;
    let html = '';
    if (info.layer && info.layer.id === 'pixels' && info.index >= 0) {
      const i = info.index;
      const head = `<div class="tt-h"><span class="chip" style="background:${swatchFor(i)}"></span>${esc(KG.text('area', i))}</div>`;
      let main = '';
      if (S.mode === 'projection') {
        const h = D.h[i];
        if (!(h === h)) main = `<div class="tt-s">No ground height for this pixel</div>`;
        else {
          const hT = KG.heightAt(i, S.year, S.sea, S.withSink), y = KG.yearAtSea(i, S.sea, S.withSink);
          main = `<div class="tt-v">${Math.abs(hT).toFixed(2)} m ${hT < 0 ? 'below' : 'above'}</div>
            <div class="tt-s">the sea level of ${KG.fmtYear(S.year)} (sea ${seaTxt()}${S.withSink ? ' + measured sinking' : ' only'})</div>
            <div class="tt-s">Ground today ${h.toFixed(1)} m · at sea level: <b>${h <= 0 ? 'already' : KG.fmtYear(y)}</b></div>`;
        }
      } else if (S.colorBy === 'rate') {
        main = `<div class="tt-v">${KG.fmt(D.vel[i])} mm/yr</div><div class="tt-s">± ${D.unc[i].toFixed(1)} · ${esc(KG.clsText(i))}</div>`;
      } else {
        const v = KG.seasonVal(i, S.season), sn = KG.M.seasons[S.season];
        main = `<div class="tt-v">${KG.fmt(v, 0)} mm</div><div class="tt-s">since 2017 · ${sn.label} dry season</div>
          <div class="tt-s">Rate ${KG.fmt(D.vel[i])} ± ${D.unc[i].toFixed(1)} mm/yr · ${esc(KG.clsText(i))}</div>`;
      }
      const dim = KG.isFocus(i) ? '' : '<div class="tt-s">Outside the focus area (shown dimmed)</div>';
      html = head + main + dim + '<div class="tt-s" style="margin-top:4px;opacity:.75">Click for details</div>';
    } else if (info.layer && info.layer.id === 'reports' && info.object) {
      const r = info.object, sv = SEV[r.severity];
      html = `<div class="tt-h"><span class="rep-dot" style="background:${sv.c}"></span>${esc(sv.label)} · ${esc(r.problem_label)}</div>
        <div class="tt-s">Reported ${esc(new Date(r.time).toLocaleString())}</div><div class="tt-s" style="opacity:.75">Click for the report</div>`;
    }
    if (!html) return KG.hideTooltip();
    tt.innerHTML = html; tt.hidden = false;
    const w = tt.offsetWidth, h = tt.offsetHeight;
    let x = info.x + 16, y = info.y + 14;
    if (x + w > innerWidth - 8) x = info.x - w - 16;
    if (y + h > innerHeight - 8) y = info.y - h - 14;
    tt.style.left = x + 'px'; tt.style.top = y + 'px';
  };
  KG.hideTooltip = () => { $('tooltip').hidden = true; };

  // ---------------------------------------------------------------- legend
  KG.updateLegend = function () {
    const S = KG.S, nc = KG.neutralCss(S.baseKey);
    let title, rows, note = 'Bright: focus area. Dimmed: rest of the study area. Nothing is shown south of 9.86° N, where the two independent image sets disagree.';
    if (S.mode === 'projection') {
      title = `Ground height above the sea level of ${KG.fmtYear(S.year)}`;
      rows = KG.PROJ.map((p) => [p.c || nc, p.label]);
      rows.push(['transparent', 'no ground height (not shown)']);
    } else if (S.colorBy === 'rate') {
      title = 'Average vertical rate, 2017–2024';
      rows = [1, 2, 3, 4, 5].map((k) => [legendSw(KG.CLS[k], nc), KG.CLS[k].label]);
      note = 'Only sinking ground is drawn. Rates within ±3 mm/yr are inside the noise (σ ≈ 1.6 mm/yr). ' + note;
    } else {
      title = `Movement since the 2017 dry season · ${KG.M.seasons[S.season].label}`;
      rows = KG.CUM.map((c) => [legendSw(c, nc), c.label]);
      note = 'Single seasons wobble by about 1 cm: read the trend, not one frame. ' + note;
    }
    $('legend').innerHTML = `<div class="lg-title">${esc(title)}</div>` +
      rows.map(([c, l]) => `<div class="lg-row"><span class="sw" style="background:${c}"></span>${esc(l)}</div>`).join('') +
      `<div class="lg-row"><span class="sw" style="background:transparent;border:1.5px solid var(--text)"></span>confirmed risk zone</div>` +
      `<div class="lg-row"><span class="sw" style="background:#AB47BC;border-radius:50%;border:1.5px solid #fff"></span>ground report from a resident</div>` +
      `<div class="lg-note">${esc(note)}</div>`;
  };

  // ---------------------------------------------------------------- statistics: measured, current view (focus area only)
  KG.updateViewStats = function () {
    if (!KG.map || KG.S.mode !== 'measured') return;
    const b = KG.map.getBounds(), D = KG.D, s = KG.S.season;
    const w = b.getWest(), e = b.getEast(), so = b.getSouth(), no = b.getNorth();
    const idx = [];
    for (let i = 0; i < D.n; i++) {
      if (!(D.flags[i] & 4)) continue;
      const x = D.lon[i], y = D.lat[i];
      if (x >= w && x <= e && y >= so && y <= no) idx.push(i);
    }
    const n = idx.length;
    $('stSeasonLbl').textContent = KG.M.seasons[s].label;
    if (!n) { ['stSink', 'stMed', 'stShare', 'stN'].forEach((k) => ($(k).textContent = '–')); $('stBars').innerHTML = '<p class="muted small">Move the map over the focus area.</p>'; return; }
    let sink5 = 0, down2 = 0;
    const vel = new Float32Array(n);
    idx.forEach((i, k) => { vel[k] = D.vel[i]; if (D.vel[i] < -5) sink5++; if (KG.seasonVal(i, s) < -20) down2++; });
    vel.sort();
    $('stSink').textContent = KG.fmtKm2(sink5 * KG.M.pixel_km2);
    $('stMed').textContent = KG.fmt(vel[Math.floor(n / 2)]);
    $('stShare').textContent = ((100 * down2) / n).toFixed(0);
    $('stN').textContent = n.toLocaleString('en-US');
    // fastest-sinking tenth (10th percentile) per season
    const p10 = KG.M.seasons.map((_, k) => {
      if (k === 0) return 0;
      const a = new Int16Array(n);
      idx.forEach((i, j) => (a[j] = KG.seasonVal(i, k)));
      a.sort();
      return a[Math.floor(0.1 * n)];
    });
    KG.seasonBars($('stBars'), p10, s);
  };

  // ---------------------------------------------------------------- statistics: projection (whole focus area)
  KG.updateProjStats = function () {
    const S = KG.S, P = KG.P;
    if (!P) return;
    const pk = KG.M.pixel_km2, T = S.year;
    const a = KG.countBelow(P.withSink, T) * pk, b = KG.countBelow(P.seaOnly, T) * pk;
    $('pjYearK').textContent = KG.fmtYear(T);
    $('pjWith').textContent = KG.fmtKm2(a) + ' km²';
    $('pjWithPct').textContent = `${((100 * a) / P.km2).toFixed(1)} % of ${P.km2.toFixed(0)} km² measured`;
    $('pjSea').textContent = KG.fmtKm2(b) + ' km²';
    $('pjSeaPct').textContent = `${((100 * b) / P.km2).toFixed(1)} %`;
    KG.areaChart($('pjChart'), P, S);
    const row = (q, lab) => `<tr><td>${lab}</td><td class="w">${KG.fmtYear(KG.quantileYear(P.withSink, q))}</td><td>${KG.fmtYear(KG.quantileYear(P.seaOnly, q))}</td></tr>`;
    $('pjMiles').innerHTML = `<tr><th>Share of measured focus land below that year’s sea</th><th>With sinking</th><th>Sea alone</th></tr>` +
      `<tr><td>Already today (DeltaDTM ≤ 0 m)</td><td colspan="2">${((100 * P.nowBelow) / P.n).toFixed(1)} %</td></tr>` +
      row(0.1, '10 %') + row(0.25, '25 %') + row(0.5, 'Half') + row(0.9, '90 %');
    $('seaRateVal').textContent = S.sea.toFixed(2);
  };

  // ---------------------------------------------------------------- details drawer
  KG.openDrawer = function (tab) {
    const d = $('drawer');
    d.hidden = false; document.body.classList.add('drawer-open');
    if (tab) KG.S.drawerTab = tab;
    document.querySelectorAll('#drawerTabs button').forEach((b) => b.classList.toggle('on', b.dataset.tab === KG.S.drawerTab));
    KG.renderDrawer();
  };
  KG.closeDrawer = function () {
    $('drawer').hidden = true; document.body.classList.remove('drawer-open');
    KG.S.selected = null; KG.S.report = null; KG.refreshLayers();
  };
  KG.openPixel = function (i) { KG.S.selected = i; KG.S.report = null; KG.openDrawer('detail'); KG.refreshLayers(); };
  KG.openReport = function (r) { KG.S.report = r; KG.S.selected = null; KG.openDrawer('detail'); KG.refreshLayers(); };

  KG.renderDrawer = function () {
    if ($('drawer').hidden) return;
    const S = KG.S, body = $('drawerBody');
    $('pinCount').textContent = S.pins.length;
    if (S.drawerTab === 'compare') return renderCompare(body);
    if (S.report) return renderReport(body, S.report);
    if (S.selected == null) { body.innerHTML = '<p class="muted">Click any pixel on the map to see its record.</p>'; return; }
    renderPixel(body, S.selected);
  };

  function projBlock(i) {
    const S = KG.S, D = KG.D, h = D.h[i];
    if (!(h === h)) return `<div class="proj-box"><h3 style="margin-top:0">If today’s rates simply continued</h3><p class="muted small">No ground height (DeltaDTM) is available for this pixel, so no sea-level year can be calculated.</p></div>`;
    const yA = KG.yearAtSea(i, S.sea, true), yB = KG.yearAtSea(i, S.sea, false), sink = KG.sinkRate(i);
    const at = (T) => { const v = KG.heightAt(i, T, S.sea, true); return `${Math.abs(v).toFixed(2)} m ${v < 0 ? 'below' : 'above'}`; };
    const years = [2050, 2100];
    if (S.mode === 'projection' && !years.includes(S.year)) years.push(S.year);
    const nowLine = years.map((T) => `<b>${KG.fmtYear(T)}</b>: ${at(T)}`).join(' · ');
    const top = h <= 0
      ? `<p class="now">DeltaDTM puts this ground at <b>${h.toFixed(2)} m</b>, already at or below today’s mean sea level (bunds or drainage keep it dry, or the height is within its error).</p>`
      : `<div class="two"><div class="w"><b>${KG.fmtYear(yA)}</b><span>year this ground reaches the sea level, with its sinking (${sink ? KG.fmt(-sink) + ' mm/yr' : 'none significant'}) + sea ${seaTxt()}</span></div>
         <div class="s"><b>${KG.fmtYear(yB)}</b><span>with sea-level rise alone</span></div></div>`;
    return `<div class="proj-box"><h3 style="margin-top:0">If today’s rates simply continued</h3>${top}
      <p class="now">Ground above that year’s sea, with sinking: ${nowLine}</p>
      <div class="chart" id="chHeight"></div>
      <div class="key-row"><span class="ki"><span class="k with"></span>sea + sinking</span><span class="ki"><span class="k sea"></span>sea alone</span></div>
      <p class="fine">Today’s ground height ${h.toFixed(2)} m (DeltaDTM, about mean sea level, uncertain by a few decimetres). Straight-line arithmetic at 2017–2024 rates from 2025: not a forecast. Compaction usually slows over time and sea-level rise is accelerating; sea walls, bunds and tides are not included.</p></div>`;
  }

  function renderPixel(body, i) {
    const D = KG.D, S = KG.S;
    const sn = KG.M.seasons[S.season];
    const chkTxt = KG.text('chk', i);
    body.innerHTML = `
      <div class="px-head"><span class="chip" style="background:${clsChip(i)}"></span><div>
        <div class="kicker">80 m pixel · ${esc(KG.text('area', i))}${KG.isFocus(i) ? '' : ' · outside the focus area'}</div>
        <h2>${esc(KG.text('verdict', i))}</h2>
        <div class="sub">${esc(KG.clsText(i))}</div></div></div>
      <div class="tiles">
        <div class="tile"><span class="t-label">Average rate 2017–2024</span><b>${KG.fmt(D.vel[i])}</b><span class="t-unit">mm/yr · ± ${D.unc[i].toFixed(1)} (1σ)</span></div>
        <div class="tile"><span class="t-label">Total 2017–2024</span><b>${KG.fmt(D.cum[i], 0)}</b><span class="t-unit">mm</span></div>
        <div class="tile"><span class="t-label">Independent check</span><b>${esc(KG.uniMinus(chkTxt.replace(' mm/yr', '')))}</b><span class="t-unit">${chkTxt === 'not measured' ? '56 other images' : 'mm/yr · 56 other images'}</span></div>
        <div class="tile"><span class="t-label">Ground height</span><b>${D.h[i] === D.h[i] ? D.h[i].toFixed(1) : '–'}</b><span class="t-unit">m · DeltaDTM</span></div>
      </div>
      <h3>Movement, dry season by dry season</h3>
      <div class="chart" id="chSeason"></div>
      <div class="key-row"><span class="ki"><span class="k" style="border-top-color:#FF6B57"></span>measured, mm since the 2017 dry season</span>
        <span class="ki"><span class="k" style="border-top:2px dashed #FF6B57"></span>average-rate trend ± 1σ</span></div>
      <dl class="facts">
        <dt>${esc(sn.label)} season</dt><dd>${KG.fmt(KG.seasonVal(i, S.season), 0)} mm since 2017 (${sn.images} image${sn.images > 1 ? 's' : ''})</dd>
        <dt>Relative sea-level rise</dt><dd>${esc(KG.text('rslr', i))}</dd>
        <dt>Confirmed risk zone</dt><dd>${KG.inZone(i) ? 'yes' : 'no'}</dd>
        <dt>Land below 10 m</dt><dd>${KG.low10(i) ? 'yes' : 'no'}</dd>
        <dt>Position</dt><dd>${D.lat[i].toFixed(5)}° N, ${D.lon[i].toFixed(5)}° E</dd>
      </dl>
      <div class="note">${esc(KG.text('note', i))}</div>
      ${projBlock(i)}
      <div class="actions">
        <button class="btn primary" id="actPin">${KG.S.pins.includes(i) ? 'Pinned' : 'Pin to compare'}</button>
        <button class="btn" id="actCsv">Download CSV</button>
        <button class="btn" id="actZoom">Zoom here</button>
      </div>`;
    KG.seasonChart($('chSeason'), [{ i, color: '#FF6B57' }], { season: S.mode === 'measured' ? S.season : null, trend: true });
    if ($('chHeight')) KG.heightChart($('chHeight'), i, S);
    $('actPin').onclick = () => KG.pin(i);
    $('actCsv').onclick = () => KG.downloadCsv([i]);
    $('actZoom').onclick = () => KG.map.flyTo({ center: [D.lon[i], D.lat[i]], zoom: Math.max(KG.map.getZoom(), 15), duration: 900 });
  }

  // ---------------------------------------------------------------- compare
  KG.pin = function (i) {
    const P = KG.S.pins;
    if (P.includes(i)) return KG.openDrawer('compare');
    if (P.length >= 2) P.shift();
    P.push(i);
    KG.refreshLayers();
    KG.openDrawer('compare');
  };
  function renderCompare(body) {
    const P = KG.S.pins, D = KG.D, S = KG.S;
    if (!P.length) { body.innerHTML = '<p class="muted">Open a pixel and press <b>Pin to compare</b>. Pin a second one to see both side by side.</p>'; return; }
    const cell = (f) => P.map((i) => `<div>${f(i)}</div>`).join('') + (P.length === 1 ? '<div class="muted">–</div>' : '');
    const head = P.map((i, k) => `<div class="h"><span class="pin-${PIN[k].key.toLowerCase()}">● ${PIN[k].key}</span> <span class="small muted">${esc(KG.text('area', i))}</span></div>`).join('') + (P.length === 1 ? '<div class="h muted small">pin another pixel</div>' : '');
    body.innerHTML = `
      <div class="cmp-grid">
        <div class="h"></div>${head}
        <div class="l">Rate</div>${cell((i) => `${KG.fmt(D.vel[i])} ± ${D.unc[i].toFixed(1)} mm/yr`)}
        <div class="l">Class</div>${cell((i) => esc(KG.clsText(i)))}
        <div class="l">Independent check</div>${cell((i) => esc(KG.uniMinus(KG.text('chk', i))))}
        <div class="l">Total 2017–2024</div>${cell((i) => `${KG.fmt(D.cum[i], 0)} mm`)}
        <div class="l">Ground height</div>${cell((i) => (D.h[i] === D.h[i] ? D.h[i].toFixed(2) + ' m' : '–'))}
        <div class="l">At sea level, with sinking</div>${cell((i) => KG.seaYearText(i, S.sea, true))}
        <div class="l">At sea level, sea alone</div>${cell((i) => KG.seaYearText(i, S.sea, false))}
        <div class="l">Risk zone</div>${cell((i) => (KG.inZone(i) ? 'yes' : 'no'))}
      </div>
      <h3>Movement since the 2017 dry season</h3>
      <div class="chart" id="chCmp"></div>
      <div class="key-row">${P.map((_, k) => `<span class="k" style="border-top-color:${PIN[k].color}"></span>${PIN[k].key}`).join(' ')} · dashed: average-rate trend</div>
      <div class="actions"><button class="btn primary" id="cmpCsv">Download CSV</button><button class="btn" id="cmpClear">Clear pins</button></div>`;
    KG.seasonChart($('chCmp'), P.map((i, k) => ({ i, color: PIN[k].color, label: PIN[k].key })), { season: S.mode === 'measured' ? S.season : null, trend: false });
    $('cmpCsv').onclick = () => KG.downloadCsv(P);
    $('cmpClear').onclick = () => { KG.S.pins = []; KG.refreshLayers(); KG.renderDrawer(); };
  }

  // ---------------------------------------------------------------- CSV
  KG.downloadCsv = function (list) {
    const D = KG.D, S = KG.S, q = (s) => `"${String(s).replace(/"/g, '""')}"`;
    const names = list.map((_, k) => (list.length > 1 ? PIN[k].key : 'pixel'));
    const row = (label, f) => [q(label), ...list.map((i) => q(f(i)))].join(',');
    const lines = [
      q('Kochi Ground Watch - pixel export'),
      row('generated', () => new Date().toISOString()),
      row('source', () => 'Sentinel-1 InSAR SBAS (MintPy), track 165, dry seasons 2017-2024/25, 80 m; ground height DeltaDTM v1.1'),
      ['""', ...names.map(q)].join(','),
      row('latitude', (i) => D.lat[i].toFixed(5)), row('longitude', (i) => D.lon[i].toFixed(5)),
      row('neighbourhood', (i) => KG.text('area', i)), row('in_focus_area', (i) => (KG.isFocus(i) ? 'yes' : 'no')),
      row('verdict', (i) => KG.text('verdict', i)), row('class', (i) => KG.clsText(i)),
      row('rate_mm_yr', (i) => D.vel[i].toFixed(1)), row('rate_uncertainty_1sigma_mm_yr', (i) => D.unc[i].toFixed(1)),
      row('independent_check', (i) => KG.text('chk', i)), row('total_2017_2024_mm', (i) => D.cum[i]),
      row('relative_sea_level_rise', (i) => KG.text('rslr', i)), row('confirmed_risk_zone', (i) => (KG.inZone(i) ? 'yes' : 'no')),
      row('land_below_10m', (i) => (KG.low10(i) ? 'yes' : 'no')), row('ground_height_m_deltadtm', (i) => (D.h[i] === D.h[i] ? D.h[i].toFixed(2) : '')),
      row(`year_at_sea_level_with_sinking_sea_${S.sea}_mm_yr`, (i) => KG.seaYearText(i, S.sea, true).replace(/,/g, '')),
      row(`year_at_sea_level_sea_only_${S.sea}_mm_yr`, (i) => KG.seaYearText(i, S.sea, false).replace(/,/g, '')),
      row('note', (i) => KG.text('note', i)),
      '',
      [q('dry_season'), q('mid_date'), q('images'), ...names.map((nm) => q(`${nm}_mm_since_2017_dry_season`))].join(','),
      ...KG.M.seasons.map((sn, k) => [q(sn.label), q(sn.mid), sn.images, ...list.map((i) => KG.seasonVal(i, k))].join(',')),
      '',
      q('Projection years are straight-line arithmetic at 2017-2024 rates from 2025, not a forecast.'),
    ];
    const blob = new Blob(['﻿' + lines.join('\r\n')], { type: 'text/csv;charset=utf-8' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = `kochi_pixel_${list.map((i) => `${D.lat[i].toFixed(4)}N_${D.lon[i].toFixed(4)}E`).join('_vs_')}.csv`;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 2000);
  };

  // ---------------------------------------------------------------- report detail
  function renderReport(body, r) {
    const sv = SEV[r.severity], sat = r.satellite;
    const what = r.problem === 'other' && r.problem_other ? r.problem_other : r.problem_label;
    let satHtml;
    if (r.south_of_limit) satHtml = '<p class="muted small">South of 9.86° N the two independent image sets disagree, so no satellite value is given here.</p>';
    else if (!sat) satHtml = '<p class="muted small">No satellite measurement within about 150 m of this spot (water, trees or too little signal).</p>';
    else satHtml = `<dl class="facts">
        <dt>Measured</dt><dd><b>${esc(sat.verdict)}</b></dd>
        <dt>Class</dt><dd>${esc(sat.cls_txt)}</dd>
        <dt>Rate</dt><dd>${KG.fmt(sat.vel)} ± ${Number(sat.unc).toFixed(1)} mm/yr</dd>
        <dt>Where</dt><dd>${esc(sat.area)} · pixel centre ${esc(sat.dist_m)} m away</dd>
        <dt>Relative sea-level rise</dt><dd>${esc(sat.rslr)}</dd>
        <dt>Confirmed risk zone</dt><dd>${sat.zone ? 'yes' : 'no'}</dd>
        <dt>Land below 10 m</dt><dd>${sat.low10 ? 'yes' : 'no'}</dd>
        ${sat.ground_m != null ? `<dt>Ground height</dt><dd>${Number(sat.ground_m).toFixed(1)} m (DeltaDTM)</dd>` : ''}
      </dl>`;
    body.innerHTML = `
      <div class="px-head"><span class="rep-dot" style="background:${sv.c};width:16px;height:16px;margin-top:5px"></span><div>
        <div class="kicker">Ground report from a resident</div>
        <h2>${esc(what)}</h2>
        <span class="badge-sev" style="background:${sv.c};${r.severity === 'minor' ? 'color:#3b1647' : ''}">${esc(sv.label)}</span></div></div>
      <div class="mini-tiles">
        <div><span>Since</span>${esc(r.since)}</div>
        <div><span>Getting worse</span>${esc(r.worse)}</div>
        <div><span>Reported</span>${esc(new Date(r.time).toLocaleString([], { dateStyle: 'medium', timeStyle: 'short' }))}</div>
      </div>
      ${r.notes ? `<div class="rep-note">${esc(r.notes)}</div>` : ''}
      ${r.photo && /^\/reports\/photos\/[0-9a-f]{12}\.jpg$/.test(r.photo) ? `<img class="rep-photo" src="${r.photo}" alt="Photo sent with the report">` : ''}
      <h3>What the satellite measured here</h3>${satHtml}
      <p class="fine">Location from ${r.location_source === 'gps' ? `phone GPS${r.accuracy_m ? ` (± ${Math.round(r.accuracy_m)} m)` : ''}` : 'a tap on the map'} · ${Number(r.lat).toFixed(5)}° N, ${Number(r.lon).toFixed(5)}° E. No names or phone numbers are collected.</p>
      <div class="actions"><button class="btn" id="repZoom">Zoom here</button></div>`;
    $('repZoom').onclick = () => KG.map.flyTo({ center: [r.lon, r.lat], zoom: 16, duration: 900 });
  }
})();
