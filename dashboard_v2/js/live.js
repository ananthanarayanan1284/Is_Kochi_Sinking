/* Kochi Ground Watch · resident reports: load, live stream, toasts, desktop alerts, QR code for phones */
(function () {
  'use strict';
  const KG = window.KG;
  const $ = (id) => document.getElementById(id);
  const esc = (s) => KG.esc(s);

  KG.initLive = async function () {
    if (location.protocol === 'file:') {
      $('repList').innerHTML = '<li class="muted small">Start the dashboard with START_DASHBOARD.bat to receive reports.</li>';
      return;
    }
    try {
      const r = await fetch('/api/reports');
      KG.S.reports = await r.json();
    } catch (e) { KG.S.reports = []; }
    KG.renderReportList(); KG.refreshLayers();
    connect();
  };

  function connect() {
    const es = new EventSource('/api/stream');
    es.onopen = () => $('liveDot').classList.add('on');
    es.onerror = () => $('liveDot').classList.remove('on');      // EventSource reconnects by itself
    es.addEventListener('report', (e) => {
      let rep;
      try { rep = JSON.parse(e.data); } catch (err) { return; }
      if (KG.S.reports.some((r) => r.id === rep.id)) return;
      KG.S.reports.push(rep);
      KG.renderReportList();
      KG.S.pulse = { lon: rep.lon, lat: rep.lat, start: performance.now() };
      KG.animatePulse();
      toast(rep);
      chime();
      notify(rep);
    });
  }

  KG.renderReportList = function () {
    const list = $('repList'), R = KG.S.reports.slice().sort((a, b) => (a.time < b.time ? 1 : -1));
    $('repCount').textContent = R.length;
    if (!R.length) { list.innerHTML = '<li class="muted small">No reports yet. Press “Report from phone” to send one.</li>'; return; }
    list.innerHTML = R.slice(0, 8).map((r) => `<li class="rep" data-id="${esc(r.id)}"><span class="rep-dot" style="background:${KG.SEV[r.severity].c}"></span>
      <div><div class="r-t">${esc(r.problem === 'other' && r.problem_other ? r.problem_other : r.problem_label)}</div>
      <div class="r-s">${esc(KG.SEV[r.severity].label)} · ${esc(timeAgo(r.time))}${r.satellite ? ' · ' + esc(KG.fmt(r.satellite.vel)) + ' mm/yr' : ''}</div></div></li>`).join('');
    list.querySelectorAll('li.rep').forEach((li) => li.addEventListener('click', () => {
      const r = KG.S.reports.find((x) => x.id === li.dataset.id);
      if (!r) return;
      KG.map.flyTo({ center: [r.lon, r.lat], zoom: Math.max(KG.map.getZoom(), 15), duration: 900 });
      KG.openReport(r);
    }));
  };

  function timeAgo(iso) {
    const s = (Date.now() - new Date(iso).getTime()) / 1000;
    if (s < 60) return 'just now';
    if (s < 3600) return Math.round(s / 60) + ' min ago';
    if (s < 86400) return Math.round(s / 3600) + ' h ago';
    return new Date(iso).toLocaleDateString();
  }
  setInterval(() => { if (KG.S && KG.S.reports && KG.S.reports.length) KG.renderReportList(); }, 60000);

  function satLine(rep) {
    if (rep.south_of_limit) return 'south of 9.86° N: no satellite claim';
    if (!rep.satellite) return 'no satellite measurement at this spot';
    return `satellite: ${KG.fmt(rep.satellite.vel)} mm/yr here (${rep.satellite.cls_txt})`;
  }

  function toast(rep) {
    const sv = KG.SEV[rep.severity];
    const what = rep.problem === 'other' && rep.problem_other ? rep.problem_other : rep.problem_label;
    const t = document.createElement('div');
    t.className = 'toast';
    t.innerHTML = `<span class="rep-dot" style="background:${sv.c}"></span><div><b>New report · ${esc(sv.label)}: ${esc(what)}</b>
      <span>${esc(rep.satellite ? rep.satellite.area : '')}${rep.satellite ? ' · ' : ''}${esc(satLine(rep))}</span></div><button class="btn">Show</button>`;
    t.querySelector('button').onclick = () => {
      KG.map.flyTo({ center: [rep.lon, rep.lat], zoom: 16, duration: 1000 });
      KG.openReport(rep); t.remove();
    };
    $('toasts').prepend(t);
    setTimeout(() => t.remove(), 12000);
  }

  // browsers only allow sound after the first click on the page, so the audio context is made then
  let ac = null;
  document.addEventListener('pointerdown', () => {
    try { if (!ac) ac = new (window.AudioContext || window.webkitAudioContext)(); else if (ac.state === 'suspended') ac.resume(); } catch (e) { /* optional */ }
  });
  function chime() {
    try {
      if (!ac || ac.state !== 'running') return;
      [660, 880].forEach((f, k) => {
        const o = ac.createOscillator(), g = ac.createGain();
        o.frequency.value = f; o.type = 'sine';
        g.gain.setValueAtTime(0.0001, ac.currentTime + k * 0.14);
        g.gain.exponentialRampToValueAtTime(0.12, ac.currentTime + k * 0.14 + 0.02);
        g.gain.exponentialRampToValueAtTime(0.0001, ac.currentTime + k * 0.14 + 0.35);
        o.connect(g); g.connect(ac.destination); o.start(ac.currentTime + k * 0.14); o.stop(ac.currentTime + k * 0.14 + 0.4);
      });
    } catch (e) { /* sound is optional */ }
  }

  function notify(rep) {
    if (!('Notification' in window) || Notification.permission !== 'granted') return;
    const sv = KG.SEV[rep.severity];
    const n = new Notification(`Kochi report · ${sv.label}`, { body: `${rep.problem_label}\n${satLine(rep)}`, icon: 'icons/icon.svg', tag: rep.id });
    n.onclick = () => { window.focus(); KG.map.flyTo({ center: [rep.lon, rep.lat], zoom: 16 }); KG.openReport(rep); };
  }

  KG.initAlertsButton = function () {
    const b = $('btnAlerts');
    const paint = () => b.classList.toggle('on', 'Notification' in window && Notification.permission === 'granted');
    paint();
    b.addEventListener('click', async () => {
      if (!('Notification' in window)) return alert('This browser does not support desktop notifications.');
      if (Notification.permission === 'denied') return alert('Notifications are blocked for this page. Allow them in the browser’s site settings.');
      await Notification.requestPermission(); paint();
    });
  };

  KG.initQr = function () {
    const modal = $('qrModal');
    $('btnReport').addEventListener('click', async () => {
      modal.hidden = false;
      let info = null;
      try { info = await (await fetch('/api/info')).json(); } catch (e) { /* not started through the server */ }
      if (!info || !info.phone_url) {
        $('qrBox').innerHTML = ''; $('qrUrl').textContent = 'Start the dashboard with START_DASHBOARD.bat first.'; return;
      }
      const qr = qrcode(0, 'M'); qr.addData(info.phone_url); qr.make();
      $('qrBox').innerHTML = qr.createSvgTag({ cellSize: 6, margin: 2, scalable: true });
      $('qrUrl').textContent = info.phone_url;
      $('qrNote').textContent = info.https ? 'On this laptop you can also open the report page at ' + location.origin + '/report' : 'HTTPS is off, so phones may block GPS: tap the map on the phone to place the report.';
    });
    modal.addEventListener('click', (e) => { if (e.target === modal || e.target.closest('[data-close]')) modal.hidden = true; });
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape') modal.hidden = true; });
  };
})();
