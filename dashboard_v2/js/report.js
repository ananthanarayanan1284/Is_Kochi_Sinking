/* Kochi Ground Report · phone form (same questions as the KoboToolbox form kochi_ground_report) */
(function () {
  'use strict';
  const $ = (id) => document.getElementById(id);
  const V = window.KOCHI_VECTORS;
  const BBOX = [76.15, 9.70, 76.50, 10.25];

  const Q = {
    problem: [['crack_wall', 'Crack in a building wall'], ['crack_floor', 'Crack or sinking in a floor'], ['tilt', 'Building, wall or post tilting'],
      ['door', 'Door or window starts to jam'], ['crack_road', 'Crack or dip in a road or compound wall'], ['water_rain', 'Waterlogging after rain'],
      ['water_tide', 'Flooding at high tide'], ['well', 'Change in well water (level or salt)'], ['other', 'Other']],
    since: [['lt1', 'Less than 1 year'], ['y1_3', '1 to 3 years'], ['y3_5', '3 to 5 years'], ['gt5', 'More than 5 years'], ['dk', 'Don’t know']],
    severity: [['minor', 'Minor', 'Hairline crack, small puddles', '#E1BEE7'], ['moderate', 'Moderate', '', '#AB47BC'],
      ['severe', 'Severe', 'Unsafe, frequent flooding', '#6A1B9A']],
    worse: [['yes', 'Yes'], ['no', 'No'], ['dk', 'Don’t know']],
    consent: [['yes', 'Yes'], ['no', 'No']],
  };
  const st = { loc: null, photo: null, sending: false };

  // ---------------------------------------------------------------- build the choice buttons
  document.querySelectorAll('.opts').forEach((box) => {
    const name = box.dataset.name;
    box.innerHTML = Q[name].map(([v, label, small, colour]) => `<label class="opt"><input type="radio" name="${name}" value="${v}">
      <span>${colour ? `<span class="sev-dot" style="background:${colour}"></span>` : ''}${label}</span>${small ? `<small>${small}</small>` : ''}</label>`).join('');
  });
  const val = (name) => { const r = document.querySelector(`input[name="${name}"]:checked`); return r ? r.value : null; };

  // ---------------------------------------------------------------- mini map
  const map = new maplibregl.Map({
    container: 'miniMap', center: [76.268, 9.955], zoom: 10.6, attributionControl: { compact: true },
    style: {
      version: 8,
      sources: {
        osm: { type: 'raster', tiles: ['https://services.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}'], tileSize: 256, maxzoom: 19,
          attribution: 'Basemap © Esri, HERE, Garmin, © OpenStreetMap contributors' },
        district: { type: 'geojson', data: V.district }, areas: { type: 'geojson', data: V.areas }, focus: { type: 'geojson', data: V.focus },
      },
      layers: [
        { id: 'bg', type: 'background', paint: { 'background-color': '#CFE0EC' } },
        { id: 'land', type: 'fill', source: 'district', paint: { 'fill-color': '#F4F2EC' } },
        { id: 'areas', type: 'line', source: 'areas', paint: { 'line-color': '#9AA8B5', 'line-width': 1 } },
        { id: 'osm', type: 'raster', source: 'osm' },
        { id: 'focus', type: 'line', source: 'focus', paint: { 'line-color': '#7B3FA0', 'line-width': 1.5, 'line-dasharray': [3, 2] } },
      ],
    },
  });
  map.addControl(new maplibregl.NavigationControl({ showCompass: false }), 'top-right');
  map.once('idle', () => document.querySelectorAll('.maplibregl-ctrl-attrib').forEach((a) => a.classList.remove('maplibregl-compact-show')));
  let marker = null;
  map.on('click', (e) => setLoc(e.lngLat.lat, e.lngLat.lng, null, 'map'));

  function status(text, cls) { const s = $('locStatus'); s.textContent = text; s.className = 'loc-status' + (cls ? ' ' + cls : ''); }
  function setLoc(lat, lon, acc, src) {
    if (!marker) {
      marker = new maplibregl.Marker({ color: '#7B3FA0', draggable: true }).setLngLat([lon, lat]).addTo(map);
      marker.on('dragend', () => { const p = marker.getLngLat(); setLoc(p.lat, p.lng, null, 'map'); });
    } else marker.setLngLat([lon, lat]);
    const inside = lon >= BBOX[0] && lon <= BBOX[2] && lat >= BBOX[1] && lat <= BBOX[3];
    st.loc = inside ? { lat, lon, acc, src } : null;
    if (!inside) status('This spot is outside the Kochi study area. Move the pin.', 'warn');
    else if (lat < 9.86) status('Location set. South of 9.86° N the map shows your report, but no satellite value is given there.', 'ok');
    else status(src === 'gps' ? `Location set from GPS (± ${Math.round(acc)} m). Drag the pin if needed.` : 'Location set on the map.', 'ok');
    refresh();
  }

  function gps() {
    if (!('geolocation' in navigator)) return status('This phone cannot share its location: tap the map instead.', 'warn');
    if (!window.isSecureContext) return status('Location needs the secure (https) link: tap the map instead.', 'warn');
    status('Finding your location…');
    let best = null;
    const id = navigator.geolocation.watchPosition((p) => {
      if (!best || p.coords.accuracy < best.coords.accuracy) {
        best = p;
        setLoc(p.coords.latitude, p.coords.longitude, p.coords.accuracy, 'gps');
        map.flyTo({ center: [p.coords.longitude, p.coords.latitude], zoom: 16.5, duration: 800 });
      }
      if (p.coords.accuracy <= 15) navigator.geolocation.clearWatch(id);
    }, (err) => {
      status(err.code === 1 ? 'Location permission was refused: tap the map instead.' : 'Could not get a GPS fix: tap the map instead.', 'warn');
    }, { enableHighAccuracy: true, maximumAge: 0, timeout: 20000 });
    setTimeout(() => navigator.geolocation.clearWatch(id), 25000);
  }
  $('gpsBtn').addEventListener('click', gps);
  if (navigator.permissions && window.isSecureContext) {
    navigator.permissions.query({ name: 'geolocation' }).then((p) => { if (p.state === 'granted') gps(); }).catch(() => {});
  }

  // ---------------------------------------------------------------- photo (resized on the phone)
  $('photo').addEventListener('change', (e) => {
    const f = e.target.files && e.target.files[0];
    if (!f) return;
    const img = new Image();
    img.onload = () => {
      const k = Math.min(1, 1280 / Math.max(img.width, img.height));
      const c = document.createElement('canvas');
      c.width = Math.round(img.width * k); c.height = Math.round(img.height * k);
      c.getContext('2d').drawImage(img, 0, 0, c.width, c.height);
      st.photo = c.toDataURL('image/jpeg', 0.8);
      $('photoPrev').src = st.photo; $('photoPrev').hidden = false; $('photoText').textContent = 'Change photo';
      URL.revokeObjectURL(img.src);
    };
    img.onerror = () => { $('photoText').textContent = 'Could not read this photo. Try another.'; };
    img.src = URL.createObjectURL(f);
  });

  // ---------------------------------------------------------------- progress and validation
  function refresh() {
    const p = val('problem');
    $('problemOther').hidden = p !== 'other';
    const checks = [
      ['q-location', !!st.loc],
      ['q-problem', !!p && (p !== 'other' || $('problemOther').value.trim().length > 0)],
      ['q-since', !!val('since')], ['q-severity', !!val('severity')], ['q-worse', !!val('worse')],
      ['q-consent', val('consent') === 'yes'],
    ];
    checks.forEach(([id, ok]) => $(id).classList.toggle('answered', ok));
    const done = checks.filter((c) => c[1]).length;
    $('progText').textContent = `${done} of ${checks.length} answered`;
    $('progBar').style.width = (100 * done) / checks.length + '%';
    $('consentMsg').hidden = val('consent') !== 'no';
    $('send').disabled = done < checks.length || st.sending;
  }
  document.querySelectorAll('.opts input').forEach((i) => i.addEventListener('change', refresh));
  $('problemOther').addEventListener('input', refresh);
  ['q-notes'].forEach((id) => $(id).classList.add('answered'));

  // ---------------------------------------------------------------- send
  $('form').addEventListener('submit', async (e) => {
    e.preventDefault();
    refresh();
    if ($('send').disabled) return;
    st.sending = true; $('send').disabled = true; $('send').textContent = 'Sending…'; $('sendErr').hidden = true;
    const body = {
      lat: st.loc.lat, lon: st.loc.lon, accuracy_m: st.loc.acc, location_source: st.loc.src,
      problem: val('problem'), problem_other: $('problemOther').value.trim(), since: val('since'), severity: val('severity'), worse: val('worse'),
      notes: $('notes').value.trim(), photo: st.photo, consent: val('consent'),
    };
    try {
      const r = await fetch('/api/reports', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
      const out = await r.json();
      if (!r.ok) throw new Error(out.error || 'The report could not be sent.');
      showDone(out);
    } catch (err) {
      $('sendErr').textContent = err.message.includes('Failed to fetch') ? 'No connection to the laptop. Check that you are on the same Wi-Fi and try again.' : err.message;
      $('sendErr').hidden = false;
    } finally {
      st.sending = false; $('send').textContent = 'Send report'; refresh();
    }
  });

  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
  function showDone(rep) {
    const s = rep.satellite;
    let html;
    if (rep.south_of_limit) html = '<div class="k">Satellite</div>South of 9.86° N the two independent image sets disagree, so no satellite value is given here.';
    else if (!s) html = '<div class="k">Satellite</div>No satellite measurement within about 150 m of this spot (water, trees or too little signal).';
    else html = `<div class="k">What the satellite measured here</div><b>${esc(s.verdict)}</b>${esc(s.cls_txt)} · ${esc(s.area)}<br>
      Relative sea-level rise: ${esc(s.rslr)}<br>Confirmed risk zone: ${s.zone ? 'yes' : 'no'} · land below 10 m: ${s.low10 ? 'yes' : 'no'}`;
    $('doneSat').innerHTML = html;
    $('form').hidden = true; $('done').hidden = false;
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }
  $('again').addEventListener('click', () => location.reload());
  refresh();
})();
