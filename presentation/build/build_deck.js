// Final presentation: "Is Kochi Sinking?" (12 minutes, methodology first). Built with pptxgenjs.
// Run: node build_deck.js <out.pptx>   (NODE_PATH must point to node_modules with pptxgenjs, react, react-dom, react-icons, sharp)
const path = require('path');
const pptxgen = require('pptxgenjs');
const React = require('react');
const ReactDOMServer = require('react-dom/server');
const sharp = require('sharp');
const fa = require('react-icons/fa');
const { applyTheme } = require(process.env.PPTX_SKILL + '/scripts/apply_theme.js');

const OUT = process.argv[2];
const IMG = path.join(__dirname, 'img');
const img = (f) => path.join(IMG, f);

const THEME = {
  name: 'Kochi Subsidence', headFontFace: 'Cambria', bodyFontFace: 'Calibri',
  colors: { dk1: '1A1A1A', lt1: 'FFFFFF', dk2: '0E2A3B', lt2: 'F1F4F6', accent1: 'B2182B', accent2: 'D6604D', accent3: 'F4A582',
    accent4: '1F3A5F', accent5: '4393C3', accent6: '6B7B8C', hlink: '1F3A5F', folHlink: '6A1B9A' },
};
const HEX = { navy: '0E2A3B', red: 'B2182B', red2: 'D6604D', salmon: 'F4A582', grey: 'E3E3E0', blue: '4393C3', slate: '6B7B8C', light: 'F1F4F6', ice: 'CADCFC' };

const pres = new pptxgen();
pres.layout = 'LAYOUT_WIDE'; // 13.333 x 7.5 in
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.author = 'Ananthanarayanan B';
pres.title = 'Is Kochi Sinking? Final project presentation';
pres.subject = 'Web and Mobile GIS (M5221254)';
const C = pres.SchemeColor;
const S = pres.shapes;

// ---------- layouts
const FOOT = 'Ananthanarayanan B  ·  Is Kochi Sinking?  ·  Web and Mobile GIS, Digital University Kerala';
pres.defineSlideMaster({
  title: 'TITLE_DARK', background: { color: HEX.navy },
  objects: [{ placeholder: { options: { name: 'title', type: 'title', x: 0.7, y: 1.95, w: 7.4, h: 1.15, fontSize: 54, bold: true, color: C.background1, valign: 'bottom', align: 'left', margin: 0 }, text: '' } }],
});
pres.defineSlideMaster({
  title: 'CONTENT', background: { color: 'FFFFFF' },
  objects: [
    { placeholder: { options: { name: 'kicker', type: 'body', x: 0.6, y: 0.32, w: 9.0, h: 0.34, fontSize: 12, bold: true, color: C.accent1, charSpacing: 2, margin: 0, valign: 'middle' }, text: '' } },
    { placeholder: { options: { name: 'title', type: 'title', x: 0.6, y: 0.66, w: 11.4, h: 0.72, fontSize: 32, bold: true, color: C.text2, margin: 0, valign: 'middle', align: 'left' }, text: '' } },
    { text: { text: FOOT, options: { x: 0.6, y: 7.02, w: 9.5, h: 0.3, fontSize: 10, color: C.accent6, margin: 0 } } },
  ],
  slideNumber: { x: 12.2, y: 7.02, w: 0.55, h: 0.3, fontSize: 10, color: HEX.slate, align: 'right' },
});
pres.defineSlideMaster({
  title: 'CLOSING_DARK', background: { color: HEX.navy },
  objects: [{ placeholder: { options: { name: 'title', type: 'title', x: 0.7, y: 1.7, w: 7.4, h: 1.2, fontSize: 54, bold: true, color: C.background1, margin: 0, valign: 'bottom', align: 'left' }, text: '' } }],
});

// ---------- helpers
async function icon(Comp, color = '#FFFFFF') {
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(Comp, { size: 256, color }));
  const buf = await sharp(Buffer.from(svg)).png().toBuffer();
  return 'image/png;base64,' + buf.toString('base64');
}
function T(slide, text, o) { slide.addText(text, { isTextBox: true, margin: 0, valign: 'top', fontSize: 14, color: C.text1, ...o }); }
function card(slide, x, y, w, h, name, fill = C.background2) {
  slide.addShape(S.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: fill }, line: { color: fill, width: 0.5 }, rectRadius: 0.08, objectName: name });
}
function num(slide, n, x, y, d, name, fill = C.accent1) {
  slide.addText(String(n), { isTextBox: true, shape: S.OVAL, x, y, w: d, h: d, fill: { color: fill }, color: C.background1, bold: true,
    fontFace: 'Cambria', fontSize: Math.round(d * 30), align: 'center', valign: 'middle', margin: 0, objectName: name });
}
async function iconDot(slide, Comp, x, y, d, fill, name) {
  slide.addShape(S.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { color: fill }, objectName: name + '_dot' });
  slide.addImage({ data: await icon(Comp), x: x + d * 0.24, y: y + d * 0.24, w: d * 0.52, h: d * 0.52, objectName: name + '_ico' });
}
function backLink(slide) {
  slide.addText([{ text: '↩  Workflow', options: { hyperlink: { slide: 3, tooltip: 'Back to the methodology overview' } } }], {
    isTextBox: true, shape: S.ROUNDED_RECTANGLE, rectRadius: 0.08, x: 11.25, y: 0.3, w: 1.48, h: 0.36, fill: { color: C.background2 },
    line: { color: C.background2 }, fontSize: 11, color: C.accent4, align: 'center', valign: 'middle', margin: 0, objectName: 'nav_back' });
}
function content(kicker, title, section) {
  const s = pres.addSlide({ masterName: 'CONTENT', sectionTitle: section });
  s.addText(kicker, { placeholder: 'kicker', bullet: false });
  s.addText(title, { placeholder: 'title', align: 'left' });
  return s;
}
const chartText = { catAxisLabelFontFace: '+mn-lt', valAxisLabelFontFace: '+mn-lt', dataLabelFontFace: '+mn-lt', titleFontFace: '+mn-lt',
  catAxisLabelColor: HEX.slate, valAxisLabelColor: HEX.slate, catAxisLabelFontSize: 11, valAxisLabelFontSize: 11, dataLabelFontSize: 11,
  titleFontSize: 13, titleColor: HEX.navy };

(async () => {
  // =========================================================== 1. Title
  pres.addSection({ title: 'Opening' });
  let s = pres.addSlide({ masterName: 'TITLE_DARK', sectionTitle: 'Opening' });
  s.addText('Is Kochi Sinking?', { placeholder: 'title', align: 'left' });
  s.addShape(S.ROUNDED_RECTANGLE, { x: 0.7, y: 0.55, w: 2.3, h: 1.0, fill: { color: C.background1 }, line: { color: C.background1 }, rectRadius: 0.08, objectName: 'logo_bg' });
  s.addImage({ path: img('logo.png'), x: 0.85, y: 0.62, w: 2.0, h: 0.86, objectName: 'logo' });
  T(s, 'Mapping coastal land subsidence with Sentinel-1 InSAR and an open Web GIS portal', { x: 0.7, y: 3.25, w: 7.2, h: 1.0, fontSize: 22, color: HEX.ice });
  T(s, [
    { text: 'Ananthanarayanan B  ·  Reg. No. 253318', options: { bold: true, fontSize: 17, color: 'FFFFFF', breakLine: true } },
    { text: 'Web and Mobile GIS (M5221254)  ·  Final project presentation', options: { fontSize: 15, color: HEX.ice, breakLine: true } },
    { text: 'Guide: Dr. Radhakrishnan T', options: { fontSize: 15, color: HEX.ice, breakLine: true } },
    { text: 'Digital University Kerala  ·  November 2026', options: { fontSize: 15, color: HEX.ice } },
  ], { x: 0.7, y: 4.75, w: 7.2, h: 1.7, paraSpaceAfter: 4 });
  s.addImage({ path: img('p_title_map.png'), x: 8.75, y: 0.45, w: 4.3, h: 6.3, objectName: 'title_map' });
  T(s, 'Ground movement 2017–2024 in the focus area (red = sinking)', { x: 8.75, y: 6.85, w: 4.3, h: 0.3, fontSize: 10, color: HEX.ice, align: 'right' });
  s.addNotes('0:20. Good morning. My project asks a simple question: is Kochi sinking? I measured ground movement across Kochi from 2017 to 2024 with Sentinel-1 radar interferometry, checked it against independent evidence, and published it in an open web and mobile GIS portal. Most of this talk is about how I calculated it.');

  // =========================================================== 2. Why Kochi
  pres.addSection({ title: 'Question' });
  s = content('THE QUESTION', 'Kochi is low, reclaimed and facing a rising sea', 'Question');
  const why = [
    [fa.FaWater, 'Low-lying coast', 'Much of the city lies a few metres above sea level, between the Arabian Sea and the Vembanad backwaters.'],
    [fa.FaBuilding, 'Built on soft, reclaimed ground', 'Willingdon Island, Marine Drive and Vallarpadam were reclaimed from the backwater.'],
    [fa.FaChartLine, 'The sea is rising ~1.75 mm/yr', 'If the land also sinks, flooding grows faster than the sea alone suggests.'],
  ];
  for (let i = 0; i < why.length; i++) {
    const y = 1.7 + i * 1.22;
    await iconDot(s, why[i][0], 0.6, y, 0.62, C.accent4, `why${i}`);
    T(s, why[i][1], { x: 1.42, y: y - 0.02, w: 4.9, h: 0.36, fontSize: 17, bold: true, color: C.text2 });
    T(s, why[i][2], { x: 1.42, y: y + 0.36, w: 4.9, h: 0.75, fontSize: 14, color: C.text1 });
  }
  s.addText([
    { text: 'Research question  ', options: { bold: true, color: HEX.salmon, breakLine: true } },
    { text: 'Where, and how fast, is Kochi\'s ground sinking (2017–2024)? And can anyone explore the answer?', options: { color: 'FFFFFF' } },
  ], { isTextBox: true, shape: S.ROUNDED_RECTANGLE, rectRadius: 0.08, x: 0.6, y: 5.45, w: 5.75, h: 1.3, fill: { color: C.text2 }, line: { color: C.text2 },
    fontSize: 16, margin: 0.18, valign: 'middle', objectName: 'question' });
  s.addImage({ path: img('p_location.png'), x: 6.75, y: 1.55, w: 5.98, h: 4.53, objectName: 'location' });
  T(s, 'Study area 76.20–76.43° E, 9.78–10.18° N (about 25 × 44 km). The red box is the focus area, which holds 84 % of the fast-sinking pixels.',
    { x: 6.75, y: 6.15, w: 5.98, h: 0.6, fontSize: 12, color: C.accent6 });
  s.addNotes('1:00. Kochi is a low coastal city on soft sediment, and several key districts are built on reclaimed land. The local sea is rising about 1.75 mm per year. If the land is sinking too, residents feel a much faster rise. So my question: where, and how fast, is the ground sinking, and can anyone explore the answer. The study area is about 25 by 44 km; the red box is the focus area where most of the sinking is.');

  // =========================================================== 3. Methodology at a glance
  pres.addSection({ title: 'Methodology' });
  s = content('METHODOLOGY', 'Five steps from radar images to a map anyone can use', 'Methodology');
  const steps = [
    ['Data & network', '26 dry-season dates, 48 image pairs', 'asf_search', 4],
    ['Interferograms', 'Phase difference of each pair, 80 m, unwrapped', 'ASF HyP3 · SNAPHU', 5],
    ['Time series', 'SBAS inversion and three corrections', 'MintPy 1.6.4', 6],
    ['Vertical & significance', 'LOS to vertical, Kakkanad = 0, ±3 mm/yr limit', 'NumPy · GDAL', 7],
    ['Validate & publish', 'Three independent checks, open portal', 'GeoServer · GeoNode', 10],
  ];
  for (let i = 0; i < 5; i++) {
    const x = 0.6 + i * 2.47, y = 1.75, n = `step${i + 1}`;
    card(s, x, y, 2.25, 3.25, `${n}_card`);
    num(s, i + 1, x + 0.2, y + 0.22, 0.6, `${n}_num`);
    T(s, steps[i][0], { x: x + 0.2, y: y + 0.98, w: 1.9, h: 0.72, fontSize: 17, bold: true, color: C.text2, objectName: `${n}_title` });
    T(s, steps[i][1], { x: x + 0.2, y: y + 1.74, w: 1.9, h: 0.8, fontSize: 14, objectName: `${n}_text` });
    T(s, steps[i][2], { x: x + 0.2, y: y + 2.55, w: 1.9, h: 0.3, fontSize: 11, color: C.accent6, objectName: `${n}_tool` });
    T(s, [{ text: 'Details  ›', options: { hyperlink: { slide: steps[i][3], tooltip: `Go to step ${i + 1}` } } }],
      { x: x + 0.2, y: y + 2.87, w: 1.9, h: 0.28, fontSize: 12, bold: true, objectName: `${n}_link` });
  }
  const plat = [[fa.FaCloud, 'Cloud processing', 'ASF OpenSARLab + HyP3: no raw data downloaded'],
    [fa.FaCode, 'Open source', 'MintPy, GDAL, GeoServer, GeoNode, PostGIS'],
    [fa.FaRedo, 'Reproducible', 'Every step is a Jupyter notebook that can be re-run']];
  for (let i = 0; i < 3; i++) {
    const x = 0.6 + i * 4.1;
    await iconDot(s, plat[i][0], x, 5.45, 0.55, C.accent6, `plat${i}`);
    T(s, plat[i][1], { x: x + 0.7, y: 5.43, w: 3.25, h: 0.32, fontSize: 15, bold: true, color: C.text2 });
    T(s, plat[i][2], { x: x + 0.7, y: 5.76, w: 3.25, h: 0.6, fontSize: 13, color: C.accent6 });
  }
  s.addNotes('1:00. Here is the whole method on one slide. [Click] Step 1, choose the data and design the pair network. [Click] Step 2, make interferograms in the cloud with ASF HyP3. [Click] Step 3, invert them into a time series with MintPy and correct it. [Click] Step 4, convert to vertical and decide what is real. [Click] Step 5, validate and publish. Each card links to its detail slide. Everything ran in the cloud on OpenSARLab with open-source tools.');

  // =========================================================== 4. Step 1 data and network
  s = content('METHOD  ·  STEP 1 OF 5', 'Choosing the data: 26 dry-season images, 48 pairs', 'Methodology');
  backLink(s);
  const st1 = [['242', 'complete dates on Sentinel-1 track 165 (descending, VV, 5 bursts), 2017–2024', C.text2],
    ['26', 'dry-season dates used (December to March)', C.accent1],
    ['48', 'interferograms: 26 within a season, 22 linking seasons', C.accent1]];
  for (let i = 0; i < 3; i++) {
    const y = 1.6 + i * 1.3;
    T(s, st1[i][0], { x: 0.6, y, w: 3.8, h: 0.7, fontSize: 44, bold: true, fontFace: 'Cambria', color: st1[i][2] });
    T(s, st1[i][1], { x: 0.6, y: y + 0.68, w: 3.8, h: 0.55, fontSize: 13, color: C.accent6 });
  }
  T(s, 'Pairs are short (36–84 days) or about one year apart. The yearly pairs bridge the monsoon gap and limit the "fading signal" bias of short-pair networks.',
    { x: 0.6, y: 5.55, w: 3.8, h: 1.2, fontSize: 13, color: C.text1 });
  s.addImage({ path: img('p_network.png'), x: 4.75, y: 1.55, w: 7.98, h: 3.05, objectName: 'network' });
  card(s, 4.75, 4.8, 7.98, 1.95, 'compare_card');
  T(s, 'Why only the dry season?', { x: 5.0, y: 4.92, w: 7.5, h: 0.35, fontSize: 16, bold: true, color: C.text2 });
  const grid = [['', 'First run: all seasons', 'Final run: dry season'], ['Dates / pairs', '79 / 224', '26 / 48'],
    ['Bias on stable upland', '−2.90 mm/yr', '−1.46 mm/yr'], ['Time-series residual', '5.92 mm', '4.37 mm']];
  for (let r = 0; r < grid.length; r++) {
    for (let c = 0; c < 3; c++) {
      if (!grid[r][c]) continue;
      T(s, grid[r][c], { x: 5.0 + c * 2.55, y: 5.33 + r * 0.33, w: 2.45, h: 0.32, fontSize: 13, valign: 'middle',
        bold: r === 0 || c === 2, color: r === 0 ? (c === 2 ? C.accent1 : C.accent6) : (c === 2 ? C.accent1 : C.text2) });
    }
  }
  s.addNotes('1:00. Track 165 descending is the only track with a continuous record over Kochi: 242 dates. Monsoon water vapour and wet ground blur the radar phase, so my first run with all seasons, 79 dates and 224 pairs, was too noisy. The final run keeps only dry-season pairs: 26 dates and 48 interferograms, short pairs plus pairs about one year apart. That halved the bias on stable ground and cut the residual from 5.9 to 4.4 mm.');

  // =========================================================== 5. Step 2 interferograms
  s = content('METHOD  ·  STEP 2 OF 5', 'From radar phase to millimetres of movement', 'Methodology');
  backLink(s);
  s.addImage({ path: img('p_interferogram.png'), x: 0.6, y: 1.55, w: 8.4, h: 3.57, objectName: 'ifg' });
  T(s, 'One of the 48 pairs: 17 Dec 2023 to 22 Jan 2024 · 36 days · mean coherence 0.60 · perpendicular baseline 73 m',
    { x: 0.6, y: 5.17, w: 8.4, h: 0.3, fontSize: 11, color: C.accent6 });
  s.addText([
    { text: 'One interferogram is not enough. ', options: { bold: true, color: HEX.red } },
    { text: 'Each also holds atmospheric delay, orbit and DEM errors, so millimetre rates need all 48 combined into a time series (Step 3).', options: { color: HEX.navy } },
  ], { isTextBox: true, shape: S.ROUNDED_RECTANGLE, rectRadius: 0.08, x: 0.6, y: 5.6, w: 8.4, h: 1.15, fill: { color: C.background2 }, line: { color: C.background2 },
    fontSize: 15, margin: 0.18, valign: 'middle', objectName: 'ifg_msg' });
  s.addShape(S.ROUNDED_RECTANGLE, { x: 9.3, y: 1.55, w: 3.43, h: 2.35, fill: { color: C.text2 }, line: { color: C.text2 }, rectRadius: 0.08, objectName: 'formula_bg' });
  T(s, 'PHASE  →  DISTANCE', { x: 9.5, y: 1.72, w: 3.0, h: 0.3, fontSize: 12, bold: true, color: HEX.salmon, charSpacing: 2 });
  T(s, 'd = λ · Δφ / 4π', { x: 9.5, y: 2.08, w: 3.1, h: 0.6, fontSize: 28, fontFace: 'Cambria', bold: true, color: 'FFFFFF' });
  T(s, [{ text: 'λ = 5.55 cm (C-band)', options: { breakLine: true } }, { text: 'one colour cycle (2π) = 2.8 cm along the line of sight' }],
    { x: 9.5, y: 2.78, w: 3.05, h: 1.0, fontSize: 14, color: HEX.ice });
  T(s, 'Settings I chose in HyP3', { x: 9.3, y: 4.1, w: 3.43, h: 0.35, fontSize: 16, bold: true, color: C.text2 });
  T(s, [
    { text: '20 × 4 looks → 80 m pixels', options: { bullet: true, breakLine: true } },
    { text: 'Goldstein filter 0.5', options: { bullet: true, breakLine: true } },
    { text: 'GLO-30 DEM removes topography', options: { bullet: true, breakLine: true } },
    { text: 'SNAPHU unwrapping, water mask', options: { bullet: true, breakLine: true } },
    { text: 'Keep only reliably unwrapped regions', options: { bullet: true } },
  ], { x: 9.3, y: 4.5, w: 3.43, h: 2.25, fontSize: 14, paraSpaceAfter: 5 });
  s.addNotes('1:15. An interferogram is the phase difference between two radar images of the same place. Panel 2 is the wrapped phase; each colour cycle is 2.8 cm of movement along the line of sight, from d equals lambda times delta phi over 4 pi with a 5.55 cm wavelength. Panel 3 is coherence, how reliable each pixel is; panel 4 is the unwrapped movement. I generated all 48 with ASF HyP3 using these settings: 20 by 4 looks for 80 m pixels, Goldstein filtering, the GLO-30 DEM to remove topography, SNAPHU unwrapping and a water mask. One interferogram also contains atmosphere and errors, so I need the time series.');

  // =========================================================== 6. Step 3 time series and corrections
  s = content('METHOD  ·  STEP 3 OF 5', 'Stacking 48 interferograms into a time series', 'Methodology');
  backLink(s);
  const sb = [['Network inversion (SBAS)', 'Least squares turns 48 pair differences into 26 dates of displacement for every pixel.'],
    ['Keep reliable pixels only', 'Temporal coherence ≥ 0.7; reference pixel on stable laterite at Kakkanad (coherence 0.93).'],
    ['Velocity', 'The slope of each pixel\'s corrected time series, in mm/yr, with its uncertainty.']];
  for (let i = 0; i < 3; i++) {
    const y = 1.65 + i * 1.62;
    num(s, i + 1, 0.6, y, 0.46, `sb${i}_num`, C.accent4);
    T(s, sb[i][0], { x: 1.22, y: y - 0.02, w: 3.3, h: 0.36, fontSize: 16, bold: true, color: C.text2 });
    T(s, sb[i][1], { x: 1.22, y: y + 0.36, w: 3.3, h: 1.1, fontSize: 14 });
  }
  s.addImage({ path: img('p_corrections.png'), x: 4.85, y: 1.55, w: 7.88, h: 2.85, objectName: 'corr' });
  const cr = [['Atmosphere', 'Height-correlated delay removed. Small effect in flat Kochi.', false],
    ['Tilt plane on stable ground', 'A plane fitted on all pixels leaked the sinking into it. Fitting on stable ground only halved the tilt (2.68 → 1.38 mm/yr) and cut the spread on stable ground from 3.05 to 2.33 mm/yr.', true],
    ['DEM error', 'Residual height errors of the GLO-30 DEM removed from the phase.', false]];
  const cw = [2.25, 3.18, 2.15];
  let cx = 4.85;
  for (let i = 0; i < 3; i++) {
    card(s, cx, 4.6, cw[i], 2.15, `corr${i}_card`, cr[i][2] ? 'FBEAE7' : C.background2);
    T(s, cr[i][0], { x: cx + 0.15, y: 4.72, w: cw[i] - 0.3, h: 0.35, fontSize: 15, bold: true, color: cr[i][2] ? C.accent1 : C.text2 });
    T(s, cr[i][1], { x: cx + 0.15, y: 5.1, w: cw[i] - 0.3, h: 1.6, fontSize: 13 });
    cx += cw[i] + 0.15;
  }
  s.addNotes('1:15. MintPy inverts the 48 interferograms by least squares into a displacement time series for every pixel, the SBAS method. I kept pixels with temporal coherence of at least 0.7 and put the reference on stable laterite at Kakkanad. Then three corrections, shown left to right in the maps: atmosphere, a long-wavelength tilt and DEM error. My key decision was the tilt plane: fitting it on all pixels let the strong south-western sinking leak into the plane. Fitting it only on stable ground halved the tilt and gave the biggest improvement. The velocity is the slope of each corrected series.');

  // =========================================================== 7. Step 4 vertical and significance
  s = content('METHOD  ·  STEP 4 OF 5', 'From line of sight to vertical, and signal versus noise', 'Methodology');
  backLink(s);
  card(s, 0.6, 1.55, 5.75, 3.55, 'geo_card');
  s.addShape(S.LINE, { x: 0.85, y: 4.55, w: 5.25, h: 0, line: { color: HEX.navy, width: 2.5 }, objectName: 'geo_ground' });
  T(s, 'ground', { x: 0.9, y: 4.62, w: 1.2, h: 0.3, fontSize: 11, color: C.accent6 });
  s.addImage({ data: await icon(fa.FaSatellite, '#1F3A5F'), x: 1.55, y: 1.75, w: 0.7, h: 0.7, objectName: 'geo_sat' });
  s.addShape(S.LINE, { x: 2.05, y: 2.3, w: 2.05, h: 2.25, line: { color: HEX.red, width: 2, dashType: 'dash' }, objectName: 'geo_los' });
  s.addShape(S.LINE, { x: 4.1, y: 2.3, w: 0, h: 2.25, line: { color: HEX.slate, width: 1, dashType: 'sysDot' }, objectName: 'geo_vert' });
  T(s, 'θ ≈ 42°', { x: 3.2, y: 2.72, w: 0.85, h: 0.35, fontSize: 15, bold: true, color: C.accent4, align: 'right' });
  T(s, [{ text: 'line of sight', options: { bold: true, breakLine: true } }, { text: '(what the radar measures)' }],
    { x: 0.85, y: 3.62, w: 2.1, h: 0.55, fontSize: 12, color: C.accent1 });
  s.addShape(S.LINE, { x: 4.55, y: 3.45, w: 0, h: 1.0, line: { color: HEX.red, width: 3, endArrowType: 'triangle' }, objectName: 'geo_dv' });
  T(s, 'vertical sinking', { x: 4.7, y: 3.7, w: 1.5, h: 0.5, fontSize: 12, bold: true, color: C.accent1 });
  T(s, 'd_vertical = d_LOS / cos θ', { x: 0.6, y: 5.25, w: 5.75, h: 0.5, fontSize: 24, fontFace: 'Cambria', bold: true, color: C.text2 });
  T(s, 'θ = 41.6–43.5° → vertical ≈ 1.36 × LOS. One viewing direction, so horizontal motion is assumed negligible. Zero = median of a circle at Kakkanad.',
    { x: 0.6, y: 5.8, w: 5.75, h: 0.95, fontSize: 13, color: C.accent6 });
  T(s, 'What counts as real?', { x: 6.75, y: 1.55, w: 6.0, h: 0.4, fontSize: 18, bold: true, color: C.text2 });
  T(s, [{ text: 'σ = 1.56', options: { fontSize: 32 } }, { text: ' mm/yr', options: { fontSize: 18 } }],
    { x: 6.75, y: 1.95, w: 2.75, h: 0.65, fontFace: 'Cambria', bold: true, color: C.accent1, valign: 'bottom' });
  T(s, 'measured on 4,795 stable upland pixels above 30 m. Detection limit: ±3 mm/yr ≈ 2σ',
    { x: 9.55, y: 1.98, w: 3.18, h: 0.8, fontSize: 13, color: C.accent6 });
  const cls = [['sinking > 10 mm/yr', 1.4, HEX.red], ['sinking 5–10 mm/yr', 4.8, HEX.red2], ['sinking 3–5 mm/yr (likely)', 6.9, HEX.salmon],
    ['no significant movement (±3)', 84.3, 'C9C9C4'], ['apparent rising: noise, not claimed', 2.6, HEX.blue]];
  for (let i = 0; i < cls.length; i++) {
    const y = 3.0 + i * 0.6;
    T(s, cls[i][0], { x: 6.75, y: y + 0.04, w: 2.75, h: 0.4, fontSize: 13, color: C.text1 });
    const bw = Math.max(0.06, 2.55 * cls[i][1] / 84.3);
    s.addShape(S.RECTANGLE, { x: 9.55, y: y + 0.06, w: bw, h: 0.32, fill: { color: cls[i][2] }, line: { color: cls[i][2] }, objectName: `cls${i}_bar` });
    T(s, `${cls[i][1].toFixed(1)} %`, { x: 9.55 + bw + 0.08, y: y + 0.04, w: 0.8, h: 0.4, fontSize: 13, bold: true, color: C.text2 });
  }
  T(s, 'Share of the 90,255 measured pixels. Low-lying land (< 10 m) comes from the DeltaDTM ground model; the GLO-30 surface model sits 5.1 m higher on roofs and trees.',
    { x: 6.75, y: 6.05, w: 5.98, h: 0.7, fontSize: 12, color: C.accent6 });
  s.addNotes('1:00. The radar measures along its line of sight, at about 42 degrees from vertical. I convert to vertical by dividing by the cosine of the incidence angle, assuming no horizontal motion because only one track exists, and set Kakkanad to zero. Then: what is real? On 4,795 stable upland pixels the noise is 1.56 mm/yr, so I only call movement beyond plus or minus 3 mm/yr significant. 84 percent of pixels show no significant movement; 13 percent sink. The 2.6 percent that appear to rise equal the noise expected, so I do not claim them.');

  // =========================================================== 8. Results map
  pres.addSection({ title: 'Results' });
  s = content('RESULTS', 'Where Kochi is sinking, 2017–2024', 'Results');
  s.addImage({ path: img('p_results.png'), x: 0.6, y: 1.5, w: 4.25, h: 5.35, objectName: 'results_map' });
  const stats = [[['13.1', ' %'], 'of 90,255 measured pixels sink faster than 3 mm/yr', C.text2],
    [['≈ 25', ' km²'], 'of land below 10 m sinks faster than 5 mm/yr, confirmed by independent images: about 3× local sea-level rise', C.accent1],
    [['−11.1', ' mm/yr'], 'Edakochi / Kumbalam median, about 9 cm since 2017', C.accent1],
    [['−7.1', ' mm/yr'], 'Kumbalangi. City centre: Kadavanthra −4.0, Ernakulam South −3.6', C.accent2]];
  for (let i = 0; i < 4; i++) {
    const x = 5.25 + (i % 2) * 3.79, y = 1.6 + Math.floor(i / 2) * 2.3;
    card(s, x, y, 3.55, 2.1, `stat${i}_card`);
    T(s, [{ text: stats[i][0][0], options: { fontSize: 40 } }, { text: stats[i][0][1], options: { fontSize: 20 } }],
      { x: x + 0.22, y: y + 0.18, w: 3.15, h: 0.78, fontFace: 'Cambria', bold: true, color: stats[i][2], valign: 'bottom' });
    T(s, stats[i][1], { x: x + 0.22, y: y + 1.0, w: 3.15, h: 1.0, fontSize: 14 });
  }
  T(s, 'Sinking follows the islands and reclaimed land; the eastern laterite upland (Edappally, Kakkanad) is stable.',
    { x: 5.25, y: 6.25, w: 7.33, h: 0.55, fontSize: 14, color: C.accent6 });
  s.addNotes('1:15. The result. Of 90,255 measured pixels, 13 percent sink faster than 3 mm/yr. The sinking follows the south-western islands, reclaimed land and the city centre; the eastern upland is stable. Combining with ground height: about 25 square kilometres of land below 10 m sinks faster than 5 mm/yr, confirmed by an independent image set, about three times local sea-level rise. Edakochi and Kumbalam sink fastest, about 11 mm per year, roughly 9 cm since 2017, then Kumbalangi at 7.');

  // =========================================================== 9. Year by year
  s = content('RESULTS', 'Year by year: how the sinking built up', 'Results');
  s.addImage({ path: img('p_yearly.gif'), x: 0.6, y: 1.5, w: 4.1, h: 5.35, objectName: 'yearly_gif' });
  s.addChart(pres.charts.BAR, [{ name: 'Fastest-sinking tenth (cm)', labels: ['2018', '2019', '2020', '2021', '2022', '2023', '2024', 'Dec 2024'],
    values: [-1.5, -2.1, -1.6, -2.5, -3.8, -4.3, -6.1, -6.5] }], {
    x: 5.05, y: 1.5, w: 7.68, h: 3.95, barDir: 'col', chartColors: [HEX.red], showValue: true, dataLabelPosition: 'outEnd', dataLabelFormatCode: '0.0',
    dataLabelColor: HEX.navy, valAxisMinVal: -7.5, valAxisMaxVal: 0, valAxisMajorUnit: 2, valAxisLabelFormatCode: '0',
    valGridLine: { color: 'E3E6EA', size: 0.75 }, catGridLine: { style: 'none' }, showLegend: false, showTitle: true,
    title: 'Fastest-sinking tenth of the focus area: movement since the 2017 dry season (cm)', barGapWidthPct: 45, ...chartText,
    objectName: 'yearly_chart' });
  s.addText([
    { text: 'Read the trend, not single years. ', options: { bold: true, color: HEX.red } },
    { text: 'Each frame averages one dry season\'s 2–4 images. Seasons still wobble by about 1 cm, and the zero level shifts between the two halves of the period, so I do not claim acceleration.', options: { color: HEX.navy } },
  ], { isTextBox: true, shape: S.ROUNDED_RECTANGLE, rectRadius: 0.08, x: 5.05, y: 5.65, w: 7.68, h: 1.1, fill: { color: C.background2 }, line: { color: C.background2 },
    fontSize: 14, margin: 0.18, valign: 'middle', objectName: 'yearly_msg' });
  s.addNotes('0:45. The animation steps through each dry season at 80 m, relative to 2017. By 2024 the fastest-sinking tenth of the focus area was down about 6 cm, and 42 percent of the area had dropped more than 2 cm. Single seasons wobble by about a centimetre, and my validation found that the zero level shifts between the two halves, so I read this as steady sinking, not acceleration.');

  // =========================================================== 10. Validation
  pres.addSection({ title: 'Validation' });
  s = content('METHOD  ·  STEP 5 OF 5', 'Is it real? Three independent checks', 'Validation');
  backLink(s);
  const val = [['A', 'Re-measured with 56 images never used', 'Named areas agree (r = 0.99). 74 % of the fastest pixels fall in the same class again (1.3 % by chance), with the same median of −12.2 mm/yr. Apparent rising does not repeat.'],
    ['B', 'Cochin airport, 2016–2017', 'Re-processed for the years of Pooja et al. (2021): median −6.0 mm/yr along the line of sight, 80 % of pixels sinking, as published.'],
    ['C', 'Tide gauge minus satellite altimetry', 'No InSAR involved: −1.8 ± 3.6 mm/yr, against −2.0 mm/yr from InSAR at the gauge. Consistent, but a weak test.']];
  for (let i = 0; i < 3; i++) {
    const y = 1.6 + i * 1.75, n = `val${i}`;
    card(s, 0.6, y, 6.75, 1.58, `${n}_card`);
    num(s, val[i][0], 0.82, y + 0.22, 0.55, `${n}_num`, C.accent4);
    T(s, val[i][1], { x: 1.6, y: y + 0.16, w: 5.55, h: 0.36, fontSize: 16, bold: true, color: C.text2, objectName: `${n}_title` });
    T(s, val[i][2], { x: 1.6, y: y + 0.54, w: 5.55, h: 0.98, fontSize: 13, objectName: `${n}_text` });
  }
  const mainR = [-11.1, -7.1, -4.0, -3.7, -3.6, -3.1, -2.7, -2.7, -2.2, -2.2, -1.2, -0.6, -0.1, 0.0, 0.0];
  const indR = [-11.8, -6.7, -4.3, -4.4, -3.8, -2.3, -3.5, -1.7, -2.2, -1.6, -1.0, -0.8, 0.4, 0.2, 0.0];
  const mx = mainR.reduce((a, b) => a + b) / mainR.length, my = indR.reduce((a, b) => a + b) / indR.length;
  const r = mainR.reduce((a, x, i) => a + (x - mx) * (indR[i] - my), 0) /
    Math.sqrt(mainR.reduce((a, x) => a + (x - mx) ** 2, 0) * indR.reduce((a, y) => a + (y - my) ** 2, 0));
  console.log('area r (15 areas) =', r.toFixed(3));
  // plotted as sinking rates (positive = sinking) so the axes meet at the bottom left
  s.addChart(pres.charts.SCATTER, [{ name: 'Main run', values: mainR.map((v) => +(-v).toFixed(1)) },
    { name: 'Independent run', values: indR.map((v) => +(-v).toFixed(1)) }], {
    x: 7.6, y: 1.55, w: 5.13, h: 4.75, lineSize: 0, lineDataSymbol: 'circle', lineDataSymbolSize: 10, chartColors: [HEX.red],
    showTitle: true, title: 'Sinking rate per neighbourhood (mm/yr)', showLegend: false, valAxisMinVal: -1, valAxisMaxVal: 13, valAxisMajorUnit: 2,
    showValAxisTitle: true, valAxisTitle: 'Independent run', showCatAxisTitle: true, catAxisTitle: 'Main run',
    valAxisTitleFontSize: 11, catAxisTitleFontSize: 11, valAxisTitleColor: HEX.slate, catAxisTitleColor: HEX.slate,
    valGridLine: { color: 'E3E6EA', size: 0.75 }, catGridLine: { color: 'E3E6EA', size: 0.75 }, ...chartText, objectName: 'val_chart' });
  T(s, `15 named areas, one point each (r = ${r.toFixed(2)}). Points close to a straight line mean the two independent image sets agree.`,
    { x: 7.6, y: 6.35, w: 5.13, h: 0.45, fontSize: 12, color: C.accent6 });
  s.addNotes('1:00. Is it real? Three independent checks. [Click] A: I re-processed the area with 56 dry-season images never used in the main run. The neighbourhood medians agree with r of 0.99, the fastest class repeats 74 percent of the time against 1.3 percent by chance, and the apparent rising does not repeat. [Click] B: I re-processed Cochin airport for 2016 to 2017, the years of the published Pooja et al. study, and got the same sinking. [Click] C: the tide gauge minus satellite altimetry, with no InSAR at all, gives minus 1.8 against my minus 2.0, consistent but with a wide error bar.');

  // =========================================================== 11. Portal
  pres.addSection({ title: 'Portal' });
  s = content('WEB AND MOBILE GIS', 'Sharing it: an open portal anyone can click', 'Portal');
  s.addImage({ path: img('p_popup.png'), x: 0.6, y: 1.5, w: 6.95, h: 3.44, objectName: 'popup' });
  T(s, 'Click any 80 m pixel: rate ± uncertainty, total since 2017, independent check, year-by-year chart and risk flags.',
    { x: 0.6, y: 5.0, w: 6.95, h: 0.5, fontSize: 12, color: C.accent6 });
  T(s, 'OPEN THE LIVE PORTAL', { x: 0.6, y: 5.6, w: 6.95, h: 0.3, fontSize: 12, bold: true, color: C.accent1, charSpacing: 2 });
  const links = [['Main map', 'http://localhost/catalogue/#/map/20'], ['Year by year', 'http://localhost/catalogue/#/map/37'],
    ['Dashboard', 'http://localhost/catalogue/#/dashboard/29'], ['GeoStory', 'http://localhost/catalogue/#/geostory/28'], ['2050 map', 'http://localhost/catalogue/#/map/42']];
  for (let i = 0; i < links.length; i++) {
    s.addText([{ text: links[i][0] + '  ↗', options: { hyperlink: { url: links[i][1], tooltip: 'Opens the live GeoNode page' } } }], {
      isTextBox: true, shape: S.ROUNDED_RECTANGLE, rectRadius: 0.1, x: 0.6 + i * 1.41, y: 5.95, w: 1.31, h: 0.46, fill: { color: C.text2 },
      line: { color: C.text2 }, fontSize: 13, bold: true, color: C.background1, align: 'center', valign: 'middle', margin: 0, objectName: `link${i}` });
  }
  T(s, 'GeoNode 5.1 · GeoServer 2.28 · PostGIS · Docker: 29 layers, 5 maps, GeoStory and dashboard, all OGC services.',
    { x: 0.6, y: 6.5, w: 6.95, h: 0.3, fontSize: 11, color: C.accent6 });
  card(s, 7.85, 1.5, 4.88, 5.3, 'mobile_card');
  T(s, 'Mobile reporting (KoboToolbox)', { x: 8.1, y: 1.65, w: 4.4, h: 0.4, fontSize: 17, bold: true, color: C.text2 });
  const flow = [[fa.FaMobileAlt, 'A resident reports a crack or flooding', 'GPS point, problem, severity, photo; no name, consent required'],
    [fa.FaCloud, 'KoboToolbox stores the report', 'Free cloud service with a data API'],
    [fa.FaBell, 'Watcher on the laptop alerts', 'Checks every 2 minutes, desktop notification'],
    [fa.FaMapMarkedAlt, 'Report appears on the map', 'Beside the InSAR value of the 80 m pixel at that spot']];
  for (let i = 0; i < flow.length; i++) {
    const y = 2.25 + i * 1.12;
    await iconDot(s, flow[i][0], 8.1, y, 0.58, i === 3 ? C.accent1 : C.accent4, `flow${i}`);
    T(s, flow[i][1], { x: 8.86, y: y - 0.03, w: 3.75, h: 0.36, fontSize: 14, bold: true, color: C.text2 });
    T(s, flow[i][2], { x: 8.86, y: y + 0.33, w: 3.75, h: 0.6, fontSize: 12, color: C.accent6 });
  }
  s.addNotes('1:15. Finally, sharing it. Everything is published on GeoNode and GeoServer as standard OGC services. On the main map you can click any 80 m pixel and see its rate, total movement, the independent check and a year-by-year chart. These buttons open the live portal: main map, year by year with the timeline, dashboard, GeoStory and the 2050 map. For the mobile part, residents report cracks or flooding with a KoboToolbox form; a watcher on the laptop alerts me within two minutes and puts the report on the map, right beside what the satellite measured there.');

  // =========================================================== 12. Conclusion
  pres.addSection({ title: 'Conclusion' });
  s = content('CONCLUSION', 'What this project shows', 'Conclusion');
  const cols = [[fa.FaCheckCircle, 'Findings', C.accent1, ['Kochi sinks unevenly: islands, reclaimed land and the city centre', 'About 25 km² of low land sinks > 5 mm/yr, 3× the sea\'s rise', 'If rates continue: about 32 cm relative sea-level rise by 2050 at Edakochi (sea alone 4.4 cm)']],
    [fa.FaExclamationTriangle, 'Limits', C.accent6, ['One viewing direction: vertical assumes no horizontal motion', 'Rates relative to Kakkanad; zero level ±1.5 mm/yr', 'No claim south of 9.86° N, where the two runs disagree']],
    [fa.FaArrowRight, 'Next steps', C.accent4, ['A GNSS station for an absolute reference', 'A field campaign with the mobile form', 'A public server and a yearly InSAR update']]];
  for (let i = 0; i < 3; i++) {
    const x = 0.6 + i * 4.14;
    card(s, x, 1.6, 3.85, 4.1, `concl${i}_card`);
    await iconDot(s, cols[i][0], x + 0.25, 1.82, 0.62, cols[i][2], `concl${i}`);
    T(s, cols[i][1], { x: x + 1.0, y: 1.92, w: 2.6, h: 0.45, fontSize: 20, bold: true, color: C.text2 });
    T(s, cols[i][3].map((t, k) => ({ text: t, options: { bullet: true, breakLine: k < cols[i][3].length - 1 } })),
      { x: x + 0.25, y: 2.7, w: 3.4, h: 2.9, fontSize: 16, paraSpaceAfter: 10 });
  }
  s.addText('Contribution: an open, independently checked 80 m map of Kochi\'s sinking, and a web and mobile portal to explore it', {
    isTextBox: true, shape: S.ROUNDED_RECTANGLE, rectRadius: 0.08, x: 0.6, y: 5.95, w: 12.13, h: 0.8, fill: { color: C.text2 }, line: { color: C.text2 },
    fontSize: 16, bold: true, color: C.background1, align: 'center', valign: 'middle', margin: 0.1, objectName: 'contribution' });
  s.addNotes('0:45. To conclude: Kochi sinks unevenly, and about 25 square kilometres of low land sinks three times faster than the sea rises. If current rates continued, Edakochi would see about 32 cm of relative sea-level rise by 2050, against 4.4 cm from the sea alone; that is a straight-line extension, not a forecast. The limits are one viewing direction, a relative zero level and no claim in the far south. Next steps: a GNSS reference, a field campaign with the mobile form, and a public server.');

  // =========================================================== 13. Thank you
  s = pres.addSlide({ masterName: 'CLOSING_DARK', sectionTitle: 'Conclusion' });
  s.addText('Thank you', { placeholder: 'title', align: 'left' });
  T(s, 'Questions are welcome', { x: 0.7, y: 3.0, w: 7.2, h: 0.6, fontSize: 26, color: HEX.salmon });
  T(s, [
    { text: 'With thanks to Dr. Radhakrishnan T and Aneesh Kumar R', options: { fontSize: 16, color: 'FFFFFF', breakLine: true } },
    { text: 'Data and tools: ESA Copernicus Sentinel-1 · ASF HyP3 and OpenSARLab · MintPy · DeltaDTM · PSMSL · Copernicus Marine · GeoNode and GeoServer', options: { fontSize: 13, color: HEX.ice } },
  ], { x: 0.7, y: 4.3, w: 7.2, h: 1.6, paraSpaceAfter: 8 });
  T(s, 'Ananthanarayanan B  ·  253318  ·  Web and Mobile GIS (M5221254)', { x: 0.7, y: 6.55, w: 7.2, h: 0.35, fontSize: 12, color: HEX.ice });
  s.addImage({ path: img('p_title_map.png'), x: 8.75, y: 0.45, w: 4.3, h: 6.3, objectName: 'end_map' });
  s.addNotes('0:10. Thank you. I am happy to take questions, and I can open the live portal to show anything in more detail.');

  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log('written', OUT, 'slides', pres.slides.length);
})().catch((e) => { console.error(e); process.exit(1); });
