/* Kochi Ground Watch · one timeline: measured dry seasons (2017 -> 2024/25), then projection years (2025 -> 10,000) */
(function () {
  'use strict';
  const KG = window.KG;
  const $ = (id) => document.getElementById(id);
  let timer = null;

  const lastSeason = () => KG.M.seasons.length - 1;
  const vSeason = (s) => s * KG.SEASON_STEP;

  KG.initTimeline = function () {
    const ticks = $('ticks');
    const add = (v, text, major) => {
      const sp = document.createElement('span');
      sp.style.left = (v / 10).toFixed(2) + '%';
      sp.textContent = text;
      if (major) sp.className = 'major';
      ticks.appendChild(sp);
    };
    KG.M.seasons.forEach((s, k) => { if (k % 2 === 0 && k !== lastSeason()) add(vSeason(k), s.label, k === 0); });
    add(vSeason(lastSeason()), '24/25', true);
    [[2050, false], [2100, true], [2500, false], [3000, true], [5000, false], [10000, true]].forEach(([y, m]) => add(KG.vFromYear(y), y >= 10000 ? '10,000' : String(y), m));

    const slider = $('slider');
    slider.addEventListener('input', () => { stop(); fromSlider(+slider.value); });
    $('play').addEventListener('click', () => (timer ? stop() : play()));
    $('yearInput').addEventListener('change', (e) => {
      let y = Math.round(+e.target.value);
      if (!isFinite(y)) return;
      y = Math.min(KG.YEAR_MAX, Math.max(KG.T0, y));
      stop(); KG.setYear(y);
    });
    document.querySelectorAll('#modeSeg button').forEach((b) => b.addEventListener('click', () => { stop(); KG.setMode(b.dataset.mode); }));
    document.addEventListener('keydown', (e) => {
      if (e.target.closest('input, textarea, select')) return;
      if (e.key === ' ') { e.preventDefault(); timer ? stop() : play(); }
      if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') {
        const d = e.key === 'ArrowRight' ? 1 : -1;
        stop();
        if (KG.S.mode === 'measured') KG.setSeason(Math.min(lastSeason(), Math.max(0, KG.S.season + d)));
        else KG.setYear(Math.min(KG.YEAR_MAX, Math.max(KG.T0, KG.yearFromV(KG.vFromYear(KG.S.year) + d * 10))));
      }
    });
  };

  function fromSlider(v) {
    if (v <= (vSeason(lastSeason()) + KG.PROJ_START) / 2) {
      const s = Math.min(lastSeason(), Math.max(0, Math.round(v / KG.SEASON_STEP)));
      KG.setSeason(s);
    } else {
      KG.setYear(KG.yearFromV(Math.max(KG.PROJ_START, v)), true);
    }
  }

  KG.setSeason = function (s) {
    const S = KG.S;
    const modeChanged = S.mode !== 'measured';
    S.mode = 'measured'; S.season = s;
    $('slider').value = vSeason(s);
    KG.update({ paint: true, mode: modeChanged });
  };
  KG.setYear = function (y, fromSliderDrag) {
    const S = KG.S;
    const modeChanged = S.mode !== 'projection';
    S.mode = 'projection'; S.year = y;
    if (!fromSliderDrag) $('slider').value = Math.round(KG.vFromYear(y));
    KG.update({ paint: true, mode: modeChanged });
  };
  KG.setMode = function (m) {
    if (m === KG.S.mode) return;
    if (m === 'measured') KG.setSeason(KG.S.season);
    else KG.setYear(KG.S.year);
  };

  KG.updateTimelineText = function () {
    const S = KG.S;
    if (S.mode === 'measured') {
      const sn = KG.M.seasons[S.season];
      $('tlNow').textContent = `${sn.label} dry season`;
      $('tlSub').textContent = S.colorBy === 'rate'
        ? 'Colours: average rate 2017–2024 (the slider moves the charts)'
        : `Measured · movement since the 2017 dry season · ${sn.images} image${sn.images > 1 ? 's' : ''}, mid-date ${sn.mid}`;
      $('tlYearBox').hidden = true;
    } else {
      $('tlNow').textContent = `Year ${KG.fmtYear(S.year)}`;
      $('tlSub').textContent = `Projection · sea ${S.sea.toFixed(2)} mm/yr${S.withSink ? ' + measured sinking' : ' only'} · straight line from 2025`;
      $('tlYearBox').hidden = false;
      if (document.activeElement !== $('yearInput')) $('yearInput').value = S.year;
    }
    document.querySelectorAll('#modeSeg button').forEach((b) => b.classList.toggle('on', b.dataset.mode === S.mode));
  };

  function play() {
    $('play').classList.add('playing');
    const S = KG.S;
    if (S.mode === 'measured') {
      if (S.season >= lastSeason()) KG.setSeason(0);
      timer = setInterval(() => {
        if (KG.S.season >= lastSeason()) return stop();
        KG.setSeason(KG.S.season + 1);
      }, 1000);
    } else {
      let v = KG.vFromYear(S.year);
      if (v >= 999) v = KG.PROJ_START;
      timer = setInterval(() => {
        v += 3;
        if (v >= 1000) { KG.setYear(KG.YEAR_MAX); return stop(); }
        KG.setYear(KG.yearFromV(v));
      }, 60);
    }
  }
  function stop() {
    if (timer) clearInterval(timer);
    timer = null;
    $('play').classList.remove('playing');
  }
  KG.stopPlay = stop;
})();
