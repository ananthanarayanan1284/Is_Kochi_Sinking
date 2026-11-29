// Builds the Kochi subsidence project report in the layout of the Groundwater Depletion report (253318).
const fs = require('fs');
const path = require('path');
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, AlignmentType, ImageRun, Table, TableRow, TableCell,
  WidthType, ShadingType, BorderStyle, Footer, PageNumber, NumberFormat, TableOfContents, LevelFormat,
  VerticalAlign, SectionType,
} = require('docx');

const OUT = process.argv[2];
const R = 'D:/DUK/S3/Web and mobile GIS/Land Subcidence/kochi-subsidence';
const RF = `${R}/report/package_v2/report_figures`;
const SS = `${R}/report/geonode_screenshots`;
const IMG = path.join(__dirname, 'img');
const TITLE = 'Is Kochi Sinking? Mapping Coastal Land Subsidence with Sentinel-1 InSAR and an Open Web GIS Portal';

// ---------- helpers
function runs(text, size = 24, bold = false, italics = false, color) {
  return String(text).split('**').map((part, i) => new TextRun({
    text: part, bold: bold || i % 2 === 1, italics, size, font: 'Times New Roman', ...(color ? { color } : {}),
  }));
}
const P = (t) => new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { after: 120, line: 312 }, children: runs(t) });
const B = (t) => new Paragraph({
  alignment: AlignmentType.JUSTIFIED, numbering: { reference: 'bul', level: 0 }, spacing: { after: 40, line: 288 }, children: runs(t, 22),
});
const H1 = (t, brk = true) => new Paragraph({ heading: HeadingLevel.HEADING_1, pageBreakBefore: brk, children: [new TextRun(t)] });
const H2 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun(t)] });
const H3 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_3, children: [new TextRun(t)] });

const figures = [], tables = [];
function fig(file, widthIn, title, detail) {
  const buf = fs.readFileSync(file);
  const w = buf.readUInt32BE(16), h = buf.readUInt32BE(20);
  const wpx = Math.round(widthIn * 96), hpx = Math.round(wpx * h / w);
  figures.push(title);
  const n = figures.length;
  return [
    new Paragraph({ alignment: AlignmentType.CENTER, keepNext: true, spacing: { before: 120, after: 60 },
      children: [new ImageRun({ type: 'png', data: buf, transformation: { width: wpx, height: hpx } })] }),
    new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 200, line: 240 },
      children: runs(`Figure ${n}: ${title}${detail ? '. ' + detail : ''}`, 20, false, true, '404040') }),
  ];
}
function tbl(caption, header, rows, widths, align) {
  tables.push(caption);
  const n = tables.length;
  const total = widths.reduce((a, b) => a + b, 0);
  const border = { style: BorderStyle.SINGLE, size: 4, color: '9DC3E6' };
  const cell = (txt, i, head, fill) => new TableCell({
    width: { size: widths[i], type: WidthType.DXA },
    ...(fill ? { shading: { fill, type: ShadingType.CLEAR, color: 'auto' } } : {}),
    margins: { top: 40, bottom: 40, left: 90, right: 90 },
    verticalAlign: VerticalAlign.CENTER,
    children: [new Paragraph({ alignment: head ? AlignmentType.CENTER : (align ? align[i] : AlignmentType.CENTER), keepNext: true,
      spacing: { before: 0, after: 0, line: 240 }, children: runs(txt, 20, head) })],
  });
  return [
    new Table({
      width: { size: total, type: WidthType.DXA }, columnWidths: widths, alignment: AlignmentType.CENTER,
      borders: { top: border, bottom: border, left: border, right: border, insideHorizontal: border, insideVertical: border },
      rows: [new TableRow({ tableHeader: true, cantSplit: true, children: header.map((h, i) => cell(h, i, true, 'BDD7EE')) }),
        ...rows.map((r, k) => new TableRow({ cantSplit: true, children: r.map((c, i) => cell(c, i, false, k % 2 ? 'DEEAF6' : null)) }))],
    }),
    new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 60, after: 200, line: 240 },
      children: runs(`Table ${n}: ${caption}`, 20, false, true, '404040') }),
  ];
}
const L = AlignmentType.LEFT, C = AlignmentType.CENTER;

// ---------- body
const body = [];
const add = (...xs) => xs.flat().forEach((x) => body.push(x));

add(H1('1. Introduction', false),
  P('Coastal cities face two problems at once: the sea is rising and, in many places, the land beneath the city is sinking. Land subsidence, the gradual lowering of the ground surface, is commonly caused by groundwater extraction, the compaction of soft sediments and the loading of reclaimed land by buildings. Where it occurs, the sea rises faster relative to the land than the regional sea-level trend alone would suggest, increasing tidal flooding, monsoon waterlogging and damage to buildings and drainage (Nicholls et al., 2021).'),
  P('Kochi, the commercial capital of Kerala, is particularly exposed. It lies on a narrow, low-lying coastal strip between the Arabian Sea and the Vembanad backwater system, largely on soft alluvial and marine sediments, and several of its key districts, including Willingdon Island, Marine Drive, Vallarpadam and the port areas, are built on land reclaimed from the backwater. Satellite radar interferometry (InSAR) can measure ground movement of a few millimetres per year over an entire city without ground instruments, and the Sentinel-1 mission has imaged Kochi every 12 days or less since 2016 with free data. This project uses that record to measure vertical land movement across Kochi from 2017 to 2024, tests the result against independent evidence, and publishes it as an open, interactive web GIS portal built on GeoNode and GeoServer.'),
  H2('1.1 Background and Significance'),
  H3('1.1.1 Background'),
  P('A synthetic aperture radar (SAR) records both the strength and the phase of the echo from the ground. The phase difference between two images taken from the same orbit at different times, an interferogram, measures the change in distance between the satellite and the ground along the line of sight. For Sentinel-1, which operates in C-band with a wavelength of 5.55 cm, one full colour cycle (fringe) corresponds to 2.8 cm of movement towards or away from the satellite (Torres et al., 2012). A single interferogram also contains atmospheric delay, orbital and topographic errors and decorrelation noise, so millimetre-level rates require a time series. The Small Baseline Subset (SBAS) method combines many interferograms with short time and orbit separations into a time series for every pixel (Berardino et al., 2002), and is implemented in the open-source MintPy software (Yunjun et al., 2019).'),
  H3('1.1.2 Significance'),
  P('The work is significant for the following reasons:'),
  B('**Open and reproducible:** free Sentinel-1 data, free cloud processing (ASF HyP3 and OpenSARLab) and open-source software, documented in Jupyter notebooks that can be re-run for any coastal city.'),
  B('**City-wide detail:** 90,255 measurement points at 80 m resolution, covering every neighbourhood of Kochi rather than a few survey benchmarks.'),
  B('**Validated:** the result is checked against an independent set of satellite images, a published airport study, the Cochin tide gauge and other published studies.'),
  B('**Usable by non-specialists:** the results are published as interactive maps, a GeoStory and a dashboard in which anyone can click a location and read its sinking rate.'),
  H2('1.2 Objectives'),
  P('The objectives of this project are:'),
  B('**Measurement:** estimate the vertical land velocity and cumulative movement across Kochi for 2017–2024 from a Sentinel-1 InSAR SBAS time series.'),
  B('**Significance:** separate real ground movement from measurement noise using a detection limit derived from stable ground.'),
  B('**Risk:** identify low-lying land (below 10 m) that is sinking faster than local sea-level rise, and rank the neighbourhoods of Kochi.'),
  B('**Validation:** test the result against independent observations and published studies.'),
  B('**Web and mobile GIS:** publish all results on GeoNode/GeoServer as interactive maps with a time slider, click-for-details, a GeoStory and a dashboard, and link a mobile reporting form to the map.'),
  H2('1.3 Scope of the Study'),
  B('**Temporal coverage:** January 2017 to December 2024. The final result uses dry-season (December–March) acquisitions only.'),
  B('**Spatial coverage:** 76.20–76.43° E, 9.78–10.18° N (about 25 km × 44 km), with a focus area of 76.20–76.33° E, 9.86–10.05° N where most of the sinking occurs.'),
  B('**Resolution and reference:** 80 m pixels; vertical movement relative to stable ground at Kakkanad, so all rates are relative, not absolute.'),
  B('**Outputs:** velocity, uncertainty, cumulative movement, significance classes, risk zones, neighbourhood statistics, year-by-year maps and 2050 projections, all served through OGC web services.'),
  H2('1.4 Study Area'),
  P('The study area covers the coastal part of Ernakulam district in central Kerala (Figure 1). It includes the Kochi Municipal Corporation, Fort Kochi and Mattancherry, Willingdon Island, the Vypin and Vallarpadam islands, the Ernakulam mainland, the laterite uplands around Kakkanad in the east, and the southern backwater villages of Kumbalam and Kumbalangi.'),
  ...fig(`${RF}/fig13_ernakulam_district.png`, 4.0, 'Ernakulam district, Kerala, and the InSAR study area (red box)'),
  P('The western part of the area is a low, flat coastal plain cut by backwater channels; most of it lies only a few metres above mean sea level, and depending on the elevation model about 450–680 km² of the study area lies below 10 m. The east rises onto firmer laterite. Much of the city has grown since the 1920s on reclaimed and filled land, and the numbered places in Figure 2 summarise the settings that matter for subsidence.'),
  ...fig(`${RF}/fig14_study_area.png`, 4.4, 'Study area and named places over satellite imagery, with the final 2017–2024 vertical velocity', 'Red = sinking; yellow outlines = land below 10 m sinking faster than 1.75 mm/yr'),
);

add(H1('2. Literature Review', false),
  H2('2.1 InSAR for Land Subsidence Monitoring'),
  P('Multi-temporal InSAR developed along two lines. Persistent Scatterer InSAR follows individual, stable radar reflectors such as buildings at full resolution (Ferretti et al., 2001), while SBAS averages neighbouring pixels and uses many short interferograms, which works better over mixed urban and vegetated ground (Berardino et al., 2002). MintPy added robust unwrapping-error handling, tropospheric and topographic corrections and a transparent processing chain (Yunjun et al., 2019; Fattahi and Amelung, 2013; Doin et al., 2009), and on-demand services such as ASF HyP3 now generate the interferograms in the cloud (Hogenson et al., 2020).'),
  P('Wu et al. (2022) applied InSAR to coastal cities worldwide and showed that in many of them parts of the land sink faster than the sea rises. Where no GNSS station exists, they fixed the zero level on a stable reference area, the approach followed here. Two recent studies also matter for network design: interferograms with very short time spans carry a systematic "fading signal" phase bias that can reach several mm/yr in velocity, and it is larger over vegetation than over cities (Ansari et al., 2021; Maghsoudi et al., 2022). Networks that mix short and roughly one-year pairs, as used in this project, limit this bias.'),
  H2('2.2 Subsidence Studies in Kochi and India'),
  P('Pooja et al. (2021) used Sentinel-1 PSInSAR with 5,563 persistent scatterers at Cochin International Airport after the August 2018 floods and found mostly sinking ground, with rates from −21.8 to +23.6 mm/yr that agreed with Settle3 consolidation modelling of landfilled and natural soils. Shastri et al. (2025) combined InSAR, tide-gauge and altimetry data along the south-west Indian coast and reported that vertical land motion in Kochi is mainly subsidence of −5 to −25 mm/yr, correlated with groundwater depletion, increasing the inundation-risk area by about 21 % by 2100. At national scale, Zhu et al. (2026) mapped vertical land motion along India\'s coast from 2016–2024 Sentinel-1 data and identified Kochi as one of the coastal subsidence hotspots. These studies agree that Kochi is sinking but leave a gap: none provides an open, neighbourhood-level, interactively explorable map, which this project supplies.'),
  H2('2.3 Web GIS for Publishing Geospatial Results'),
  P('Open web GIS platforms make scientific results accessible beyond specialist software. GeoServer publishes raster and vector data through Open Geospatial Consortium standards such as the Web Map Service (WMS) and Web Feature Service (WFS), including a time dimension for time-series data (de la Beaujardière, 2006). GeoNode builds a spatial data infrastructure on top of GeoServer and PostGIS, adding a searchable catalogue, metadata, styled maps, story maps (GeoStory) and dashboards through its MapStore client (GeoNode Development Team, 2025). For a hazard such as subsidence, which develops slowly and is invisible to residents until damage appears, such tools allow planners and the public to explore where and how fast the ground is moving.'),
);

add(H1('3. Materials and Methods', false),
  H2('3.1 Data Sources and Study Period'),
  P('The investigation used the satellite and reference datasets summarised in Table 1. All Sentinel-1 data come from descending track 165, the only track with a continuous 2017–2024 record over Kochi (242 complete dates on five bursts, against 3 on the ascending track), in VV polarisation.'),
  ...tbl('Data Sources Used in the Study',
    ['Dataset', 'Source', 'Resolution', 'Use', 'Period'],
    [['Sentinel-1 IW SLC bursts, track 165, VV', 'ESA Copernicus / ASF', '80 m (20 × 4 looks)', 'Interferograms, time series', '2017–2024'],
      ['Copernicus GLO-30 DEM', 'ESA / Airbus', '30 m', 'Topographic phase, DEM error', 'Static'],
      ['DeltaDTM v1.1', 'Pronk et al. (2024)', '~30 m', 'Ground height, land below 10 m', 'Static'],
      ['Tide gauge 438 (Cochin)', 'PSMSL', 'Point, monthly', 'Validation', '2017–2023'],
      ['DUACS L4 sea-level anomaly', 'Copernicus Marine', '0.125°', 'Validation (altimetry)', '2017–2023'],
      ['District boundary, basemap', 'OpenStreetMap', 'Vector', 'Context maps', 'Current']],
    [2400, 1700, 1500, 2000, 1100], [L, C, C, C, C]),
  H2('3.2 Tools and Platforms'),
  P('Processing ran entirely in the cloud on ASF OpenSARLab, so only the finished layers were downloaded. The web portal runs on a local Docker deployment of GeoNode. Table 2 lists the software.'),
  ...tbl('Software and Platforms Employed',
    ['Tool / Library', 'Purpose', 'Version'],
    [['ASF OpenSARLab (JupyterHub)', 'Cloud processing environment', '—'],
      ['ASF HyP3 (INSAR_ISCE_MULTI_BURST)', 'On-demand interferogram generation', 'Cloud service'],
      ['asf_search, hyp3_sdk', 'Data search and job submission', 'Python API'],
      ['MintPy', 'SBAS time-series analysis and corrections', '1.6.4'],
      ['GDAL, rasterio, GeoPandas, NumPy, Matplotlib', 'Raster and vector analysis, figures', 'Python 3.11'],
      ['GeoServer', 'WMS/WFS services, SLD styles, time dimension', '2.28.5'],
      ['GeoNode (MapStore client)', 'Catalogue, maps, GeoStory, dashboard', '5.1.0'],
      ['PostgreSQL / PostGIS', 'Spatial database for vector layers', '15 / 3.5'],
      ['KoboToolbox (XLSForm)', 'Mobile ground-report form and its data API', 'Cloud service'],
      ['Docker Desktop', 'Deployment of the GeoNode stack', '—']],
    [3600, 3800, 1300], [L, L, C]),
  H2('3.3 Methodology Overview'),
  P('The workflow has five stages:'),
  B('**Stage 1 – Interferograms:** search the Sentinel-1 archive, choose the track, bursts and dates, design the pair network and submit HyP3 jobs (20 × 4 looks, Goldstein filter 0.5, GLO-30 DEM, SNAPHU minimum-cost-flow unwrapping, water mask).'),
  B('**Stage 2 – Time series:** clip all products to one grid and invert the network in MintPy, using each pixel only in pairs where it was reliably unwrapped.'),
  B('**Stage 3 – Corrections:** remove height-correlated atmospheric delay, a long-wavelength tilt fitted on stable ground and DEM error; convert line-of-sight motion to vertical and set Kakkanad to zero.'),
  B('**Stage 4 – Analysis:** significance classes, low-lying land, risk zones, neighbourhood statistics, year-by-year maps and projections.'),
  B('**Stage 5 – Validation and publication:** four independent checks, then publication on GeoNode/GeoServer.'),
  H2('3.4 Interferogram Network'),
  P('A first run used 79 dates from all seasons (one every 36 days or more) and 224 pairs: each date with its next two dates, plus pairs about one year apart to bridge the monsoon. Its noise on stable ground was larger than the 1.75 mm/yr sea-level threshold, mainly because of monsoon water vapour. The final run therefore keeps only pairs with both dates in the dry season (December–March): 26 dates and 48 pairs, 26 within a season and 22 linking consecutive seasons. Figure 3 shows one of these interferograms (17 December 2023 to 22 January 2024, 36 days, mean coherence 0.60, perpendicular baseline 73 m). Table 3 compares the two runs.'),
  ...fig(`${RF}/fig02_interferogram_stages.png`, 6.2, 'One interferogram step by step', 'Radar amplitude, wrapped phase, coherence, unwrapped phase and reliably unwrapped regions'),
  ...tbl('Interferogram Network and Processing Settings: First Run and Final Run',
    ['Setting', 'First run (all seasons)', 'Final run (dry season)'],
    [['Dates / interferograms', '79 / 224', '26 / 48'],
      ['Study box', '76.20–76.43° E, 9.90–10.18° N', '76.20–76.43° E, 9.78–10.18° N'],
      ['Tilt plane fitted on', 'All reliable pixels', 'Stable ground only'],
      ['"Below 10 m" from', 'GLO-30 surface model', 'DeltaDTM ground model'],
      ['Stable-upland median / IQR (mm/yr)', '−2.90 / 2.31', '−1.46 / 2.11'],
      ['Time-series residual RMS', '5.92 mm', '4.37 mm'],
      ['Measured pixels (first-run window)', '60.6 %', '67.2 %']],
    [3300, 2700, 2700], [L, C, C]),
  H2('3.5 Time-Series Inversion and Corrections'),
  P('The reference point was placed on stable laterite at Kakkanad, on the most coherent pixel valid in every interferogram (coherence 0.93). After network inversion, MintPy removed height-correlated tropospheric delay (Doin et al., 2009) and a linear tilt. Fitting this tilt on all pixels let the strong south-western sinking leak into the plane and created an artificial north-east to south-east tilt; fitting it only on ground outside the sinking zone halved the tilt (2.68 to 1.38 mm/yr) and brought stable upland closer to zero. A DEM-error correction followed (Fattahi and Amelung, 2013). Only pixels with temporal coherence of at least 0.7 were kept. Figure 4 shows the effect of each step: the stable-ground tilt plane gives the largest improvement (spread falling from 3.05 to 2.33 mm/yr), while height correlation helps little in flat Kochi.'),
  P('Line-of-sight velocity was converted to vertical by dividing by the cosine of the incidence angle (41.6–43.5°), assuming that horizontal motion is negligible, and the median of a circle around Kakkanad was set to zero.'),
  ...fig(`${RF}/fig06_corrections_step_by_step.png`, 5.6, 'Effect of each correction on the velocity map', 'Network inversion, atmosphere, tilt plane fitted on stable ground and DEM error'),
  H2('3.6 Significance Classes and Risk Zones'),
  P('Noise was measured on 4,795 stable upland pixels above 30 m: their spread gives σ ≈ 1.56 mm/yr, so rates within ±3 mm/yr (about 2σ) are treated as not significant. Ground heights come from the DeltaDTM coastal terrain model (Pronk et al., 2024), averaged over each 80 m pixel; the surface model GLO-30 lies a median 5.1 m higher because it includes rooftops and trees. Three risk definitions are used: land below 10 m sinking faster than 1.75 mm/yr (local sea-level rise, an upper bound because this threshold lies inside the noise); land below 10 m sinking faster than 5 mm/yr (high confidence); and the same land confirmed by an independent re-measurement (the headline).'),
  H2('3.7 Validation Design, Web GIS Portal and Mobile Reporting'),
  P('Validation used four independent checks: (A) a re-measurement with 56 dry-season dates never used in the main run, processed the same way; (B) a re-processing of Cochin airport for 2016–2017, the years of Pooja et al. (2021), at 40 m; (C) land motion at the Cochin tide gauge obtained from the difference between satellite altimetry and the gauge record (Holgate et al., 2013), which uses no InSAR at all; and (D) comparison with published studies.'),
  P('All layers were published as GeoTIFF and GeoPackage files on GeoNode 5.1 with GeoServer 2.28.5 and PostGIS, styled with SLD files in the colours of the report maps. Time-enabled layers use an observation-date attribute and the WMS time dimension. A "click for details" layer holds one invisible 80 m cell for each measured pixel, with a custom HTML popup. A one-pixel GetFeatureInfo search radius limited to one feature returns exactly one pixel per click at any zoom.'),
  P('For mobile reporting, an XLSForm on KoboToolbox records the location by GPS, what the resident sees (cracks, tilting, waterlogging, tidal flooding or well-water change), since when, how serious it is, whether it is getting worse, an optional photo and notes. It asks for no name or phone number, and a report can only be sent with consent to show it on a public map. KoboToolbox stores reports but does not notify the owner and cannot reach a portal on a local server. A watcher script therefore polls the KoboToolbox API every two minutes, shows a desktop notification for each new report, and adds it to a PostGIS-backed GeoNode layer together with the InSAR rate, class and risk flags of the 80 m pixel at that location. Text typed by residents is HTML-escaped before it is shown.'),
);

add(H1('4. Results and Discussion', false),
  H2('4.1 Vertical Ground Movement 2017–2024'),
  P('The final map contains 90,255 measured pixels, 52.3 % of the window; the rest is sea, backwater or vegetation that does not keep a stable radar echo. Most of the city shows no significant movement, but 13.1 % of measured pixels sink faster than the 3 mm/yr detection limit (Table 4, Figure 5). The sinking is concentrated in the south-west, on the islands and reclaimed land around Thoppumpady, Palluruthy, Edakochi, Kumbalam and Kumbalangi, the Fort Kochi strip, and the dense city centre at Kadavanthra and Ernakulam South. Its edges follow the shorelines of islands and reclaimed land, a pattern that atmospheric noise does not produce. The eastern laterite upland is stable. The 2.6 % of pixels that appear to rise matches the 2.8 % expected from noise alone and is not claimed as uplift.'),
  ...tbl('Significance Classes and Share of Measured Pixels',
    ['Class', 'Share of pixels', 'Interpretation'],
    [['Sinking faster than 10 mm/yr', '1.4 %', 'Strong, well above noise'],
      ['Sinking 5–10 mm/yr', '4.8 %', 'Clear sinking'],
      ['Sinking 3–5 mm/yr', '6.9 %', 'Likely sinking'],
      ['No significant movement (±3 mm/yr)', '84.3 %', 'Stable within noise'],
      ['Apparent rising above 3 mm/yr', '2.6 %', 'Noise (2.8 % expected), not claimed']],
    [3400, 1800, 3500], [L, C, L]),
  ...fig(`${RF}/fig11_significant_movement.png`, 3.4, 'Significant vertical ground movement, Kochi 2017–2024', 'Outlined areas are land below 10 m sinking faster than 5 mm/yr in the main run'),
  H2('4.2 Neighbourhood Ranking and Time Series'),
  P('Table 5 ranks the named areas by median vertical velocity. Edakochi/Kumbalam (−11.1 mm/yr, about 9 cm since 2017) and Kumbalangi (−7.1 mm/yr) sink fastest, followed by the city centre (Kadavanthra −4.0, Ernakulam South −3.6 mm/yr) and Thoppumpady/Palluruthy, whose fastest tenth of pixels sinks faster than 9 mm/yr. Palarivattom, Edappally and Kakkanad are stable. The independent re-measurement agrees within 0.8 mm/yr in every area. The time series (Figure 6) show steady sinking; jumps of 1–2 cm between dates are shared by all areas and come from the atmosphere, so the trend rather than any single date is meaningful.'),
  ...tbl('Neighbourhood Ranking: Main Run and Independent Re-measurement',
    ['Area', 'Median (mm/yr)', 'Fastest tenth (mm/yr)', 'Total 2017–2024 (mm)', 'Independent run (mm/yr)'],
    [['Edakochi / Kumbalam', '−11.1', '−17.8', '−91', '−11.8'], ['Kumbalangi', '−7.1', '−10.3', '−54', '−6.7'],
      ['Kadavanthra', '−4.0', '−7.1', '−35', '−4.3'], ['Thoppumpady / Palluruthy', '−3.7', '−9.2', '−36', '−4.4'],
      ['Ernakulam South', '−3.6', '−5.8', '−33', '−3.8'], ['Fort Kochi', '−3.1', '−4.3', '−22', '−2.3'],
      ['Thevara', '−2.7', '−5.7', '−25', '−3.5'], ['Vypin (south)', '−2.7', '−8.3', '−23', '−1.7'],
      ['Willingdon Island', '−2.2', '−5.2', '−17', '−2.2'], ['Mattancherry', '−2.2', '−3.5', '−14', '−1.6'],
      ['Marine Drive', '−1.2', '−2.6', '−13', '−1.0'], ['Vyttila', '−0.6', '−2.5', '−14', '−0.8'],
      ['Edappally', '−0.1', '−0.9', '−5', '+0.4'], ['Palarivattom', '0.0', '−0.7', '−7', '+0.2'],
      ['Kakkanad (reference)', '0.0', '−0.8', '0', '0.0']],
    [2900, 1300, 1500, 1500, 1500], [L, C, C, C, C]),
  ...fig(`${RF}/fig19_timeseries_top3.png`, 4.6, 'Cumulative vertical movement of the three fastest-sinking areas, 2017–2024', '26 dry-season dates'),
  H2('4.3 Year-by-Year Change'),
  P('Averaging the images of each dry season reduces single-date atmospheric noise and shows how the sinking accumulated (Figure 7). Within the focus area, the fastest-sinking tenth of pixels had dropped about 1.5 cm by 2018, 2.1 cm by 2019, 2.5 cm by 2021, 3.8 cm by 2022 and 6.1 cm by 2024, and the share of the area down more than 2 cm grew from 5 % to 42 %. The drop looks steeper after 2021, but this is not claimed as acceleration: the validation found that the zero level of the whole area shifts between the first and second halves of the period, while the fastest class stayed steady relative to its surroundings.'),
  ...fig(`${IMG}/fig_year_by_year_80m.png`, 6.2, 'Year-by-year vertical movement at 80 m in the focus area, relative to the 2017 dry season'),
  H2('4.4 Low-Lying Land and Risk Zones'),
  P('Table 6 summarises the land below 10 m that is sinking. The 116.7 km² at the 1.75 mm/yr threshold is only an upper bound, because that threshold lies inside the noise. At 5 mm/yr the main run gives 34.2 km²; of this, about 25 km² also sinks faster than 3 mm/yr in the independent re-measurement, which is the headline result: about 25 km² of land below 10 m is sinking about three times faster than the local sea is rising. Only 1.5 km² is contradicted. Of the confirmed area, 23.9 km² (97 %) lies inside the focus area, which holds 84 % of all fast-sinking pixels and only 0.2 % apparent-rising pixels; the portal\'s main map therefore opens on this area.'),
  ...tbl('Land Below 10 m Sinking Faster Than Sea-Level Rise',
    ['Definition', 'Area (km²)'],
    [['Sinking faster than 1.75 mm/yr (upper bound; threshold inside noise)', '116.7'],
      ['Sinking faster than 5 mm/yr, main run', '34.2'],
      ['… and faster than 3 mm/yr in the independent run (headline)', '24.9 (24.5 north of 9.86° N)'],
      ['… and faster than 5 mm/yr in both runs', '21.2'],
      ['… contradicted by the independent run (above +3 mm/yr)', '1.5'],
      ['Confirmed area inside the focus area', '23.9']],
    [6200, 2500], [L, C]),
  H2('4.5 Validation'),
  P('**Independent re-measurement.** In 85,924 pixels measured by both runs, the two velocity maps correlate with r = 0.73 and the 16 named areas with r = 0.99 (Figure 8). Of the pixels sinking faster than 10 mm/yr, 74 % fall in the same class again (1.3 % expected by chance), with the same median of −12.2 mm/yr. The apparent rising does not repeat: only 11 % stays above +3 mm/yr. South of 9.86° N the two runs disagree (r = 0.01), so no result is claimed there.'),
  ...fig(`${R}/validation_study_package/fig_A_independent_dates.png`, 3.4, 'Independent re-measurement with 56 dry-season images not used in the main run', 'Pixel-by-pixel comparison and the share of each class that reappears (open bars = chance)'),
  P('**Cochin airport.** Re-processed for 2016–2017 at 40 m, the airport shows a median of −6.0 mm/yr along the line of sight with 80 % of its 710 reliable pixels sinking, and 94 % of pixels inside the range published by Pooja et al. (2021) (Figure 9). From 2017 to 2024 the airport is close to stable (−0.7 mm/yr), so the two periods do not conflict.'),
  ...fig(`${R}/validation_study_package/fig_B_airport_final_2016_2017.png`, 5.3, 'Cochin International Airport re-processed for 2016–2017, the years of Pooja et al. (2021)'),
  P('**Tide gauge.** The difference between satellite altimetry and the Cochin tide gauge gives land motion of −1.8 ± 3.6 mm/yr at Willingdon Island, against −2.0 mm/yr from InSAR within 500 m of the gauge (Figure 10). The agreement is consistent, but the wide error bar makes this a supporting rather than a decisive test. Table 7 summarises all four checks.'),
  ...fig(`${R}/validation/fig_tide_gauge_validation.png`, 6.2, 'Tide-gauge check at Willingdon Island (PSMSL station 438)', 'Gauge and altimetry, their difference and comparison with InSAR'),
  ...tbl('Validation Summary',
    ['Check', 'Independent data', 'Result'],
    [['A. Re-measurement', '56 other dry-season images, 2017–2024', 'Areas r = 0.99; fastest class 74 % repeat (chance 1.3 %); rising does not repeat'],
      ['B. Airport', '28 images, 2016–2017, 40 m', 'Median −6.0 mm/yr (LOS), 80 % sinking, as published'],
      ['C. Tide gauge', 'PSMSL 438 minus altimetry', '−1.8 ± 3.6 against InSAR −2.0 mm/yr'],
      ['D. Literature', 'Shastri et al. (2025); Zhu et al. (2026)', 'Kochi sinking −5 to −25 mm/yr; national hotspot; this study −5 to −18 mm/yr']],
    [1900, 3000, 3800], [L, L, L]),
  H2('4.6 If Trends Continue'),
  P('Adding each area\'s median land sinking to the local sea-level rise of 1.75 mm/yr gives the relative sea-level rise that residents experience. If the 2017–2024 rates continued unchanged from 2025, the sea would rise relative to the land by about 32 cm at Edakochi/Kumbalam and 22 cm at Kumbalangi by 2050, and by 12–14 cm in Kadavanthra, Thoppumpady, Ernakulam South and Fort Kochi, against 4.4 cm from the sea alone (Figure 11). This is a straight-line extension, not a forecast: the zero level is uncertain by about ±1.5 mm/yr (about ±4 cm by 2050), and global sea-level rise is accelerating, so the sea part is a low estimate.'),
  ...fig(`${IMG}/fig_projection_2050.png`, 4.8, 'Relative sea-level rise from 2025 to 2050 if the 2017–2024 rates continued'),
  H2('4.7 The Web GIS Portal'),
  P('All results are published on GeoNode, with GeoServer serving them as WMS and WFS (Table 8). The main map opens on the focus area; clicking any measured pixel opens a panel with its rate, uncertainty, class, total movement, independent check, risk flags, relative sea-level rise and a year-by-year chart (Figure 12). A time-slider map steps through the dry seasons. A dashboard links a map to counters, charts and a ranking table that follow the map view, and adds the 2024 year-by-year map with a link to the time-slider map (Figure 13). A GeoStory tells the story in nine chapters (Figure 14). Reports from the mobile form appear on the main map as purple points by severity, and clicking one shows the resident\'s report beside the satellite measurement at that spot. The pipeline was tested end to end with test reports, which were then removed.'),
  ...tbl('Components of the Web GIS Portal',
    ['Component', 'Content'],
    [['GeoServer layers', '29 layers: rasters, zones, areas, time series, click, reports'],
      ['Main map', 'Focus area: classes, risk zones, click-for-details, reports'],
      ['Year-by-year map', '80 m dry-season maps 2017–2024 with the Timeline'],
      ['Other maps', 'Whole study area; sea-level rise by 2030 and 2050'],
      ['Dashboard', 'Map, counters (24.5, 23.9 km²), 3 charts, 2024 map, ranking'],
      ['GeoStory', 'Nine chapters from measurement to validation'],
      ['Mobile reporting', 'KoboToolbox form, desktop alerts, reports on the main map'],
      ['Services', 'OGC WMS (with time) and WFS; SLD styles; PostGIS']],
    [2700, 6000], [L, L]),
  ...fig(`${SS}/26_click_details_new_design.png`, 4.1,'GeoNode main map of the focus area with the click-for-details panel for one 80 m pixel'),
  ...fig(`${IMG}/fig_dashboard_top.png`, 3.5,'GeoNode dashboard (upper part)', 'Map, confirmed-risk counters, neighbourhood ranking, year-by-year chart, and the 2024 year-by-year map with its link to the Timeline; the 2050 chart and ranking table follow below'),
  ...fig(`${SS}/28_geostory_if_trends_continue.png`, 3.9,'GeoStory chapter "If trends continue", combining narrative text with an interactive map'),
);

add(H1('5. Conclusion and Recommendations', false),
  H2('5.1 Key Findings'),
  P('The main findings of this project are:'),
  B('**Kochi is sinking unevenly:** 13.1 % of measured pixels sink faster than 3 mm/yr, concentrated on the south-western islands, reclaimed land and the city centre, while the eastern upland is stable.'),
  B('**About 25 km² of low-lying land is at risk:** land below 10 m sinking faster than 5 mm/yr, confirmed by an independent image set, sinking about three times faster than the local sea rises.'),
  B('**Edakochi/Kumbalam and Kumbalangi sink fastest:** about 11 and 7 mm/yr, with Edakochi down about 9 cm since 2017.'),
  B('**The result is validated:** independent images reproduce the fastest sinking (areas r = 0.99), the airport re-processing matches the published study, and the tide gauge agrees within its uncertainty.'),
  B('**Relative sea-level rise is several times the sea alone:** up to about 32 cm by 2050 at Edakochi/Kumbalam if current rates continue.'),
  H2('5.2 Recommendations'),
  B('Prioritise the south-western islands and reclaimed areas (Edakochi, Kumbalam, Kumbalangi, Thoppumpady, Palluruthy) in drainage, flood and coastal planning.'),
  B('Install at least one continuous GNSS station on stable ground and levelling benchmarks in the sinking areas to give an absolute reference.'),
  B('Investigate the causes, including groundwater use and building loads on soft and reclaimed ground, as published studies suggest.'),
  H2('5.3 Limitations'),
  B('Only one viewing direction is available, so vertical movement assumes negligible horizontal motion.'),
  B('All rates are relative to Kakkanad; the zero level is uncertain by about ±1.5 mm/yr, and there is no open GNSS station in Kochi.'),
  B('80 m pixels average individual structures, and the dry-season network does not resolve seasonal movement.'),
  B('South of 9.86° N the two independent runs disagree, so no claim is made there; DeltaDTM may underestimate heights under dense trees.'),
  B('The portal currently runs on a local server, so ground reports reach it through a watcher on the same computer, and report photos stay in KoboToolbox.'),
  H2('5.4 Future Directions'),
  B('Run the mobile form as a field campaign with residents of the sinking areas and compare their reports of cracks and flooding with the InSAR map.'),
  B('Host the portal on a public server and update the InSAR analysis every year with new Sentinel-1 data.'),
  B('Add full-resolution persistent-scatterer analysis for individual buildings, and L-band data (NISAR) for vegetated areas.'),
  B('Compare the subsidence with groundwater-level records and add statistical hot-spot analysis.'),
);

add(H1('6. References', false),
  ...[
    'Ansari, H., De Zan, F., and Parizzi, A. (2021). Study of systematic bias in measuring surface deformation with SAR interferometry. IEEE Transactions on Geoscience and Remote Sensing, 59(2), 1285–1301.',
    'Berardino, P., Fornaro, G., Lanari, R., and Sansosti, E. (2002). A new algorithm for surface deformation monitoring based on small baseline differential SAR interferograms. IEEE Transactions on Geoscience and Remote Sensing, 40(11), 2375–2383.',
    'de la Beaujardière, J. (Ed.) (2006). OpenGIS Web Map Server Implementation Specification, Version 1.3.0 (OGC 06-042). Open Geospatial Consortium.',
    'Doin, M.-P., Lasserre, C., Peltzer, G., Cavalié, O., and Doubre, C. (2009). Corrections of stratified tropospheric delays in SAR interferometry: Validation with global atmospheric models. Journal of Applied Geophysics, 69(1), 35–50.',
    'Fattahi, H., and Amelung, F. (2013). DEM error correction in InSAR time series. IEEE Transactions on Geoscience and Remote Sensing, 51(7), 4249–4259.',
    'Ferretti, A., Prati, C., and Rocca, F. (2001). Permanent scatterers in SAR interferometry. IEEE Transactions on Geoscience and Remote Sensing, 39(1), 8–20.',
    'GeoNode Development Team (2025). GeoNode documentation. https://docs.geonode.org',
    'Hogenson, K., Kristenson, H., Kennedy, J., Johnston, A., Rine, J., Logan, T., Zhu, J., Williams, F., Herrmann, J., Smale, J., and Meyer, F. (2020). Hybrid Pluggable Processing Pipeline (HyP3): A cloud-native infrastructure for generic processing of SAR data. Zenodo.',
    'Holgate, S. J., Matthews, A., Woodworth, P. L., et al. (2013). New data systems and products at the Permanent Service for Mean Sea Level. Journal of Coastal Research, 29(3), 493–504.',
    'Maghsoudi, Y., Hooper, A. J., Wright, T. J., Lazecky, M., and Ansari, H. (2022). Characterizing and correcting phase biases in short-term, multilooked interferograms. Remote Sensing of Environment, 275, 113022.',
    'Nicholls, R. J., Lincke, D., Hinkel, J., et al. (2021). A global analysis of subsidence, relative sea-level change and coastal flood exposure. Nature Climate Change, 11, 338–342.',
    'Pooja, B., et al. (2021). Correspondence of PSInSAR monitoring and Settle3 modelling at Cochin International Airport, SW India. Applied Geomatics, 13(4), 735–746. https://doi.org/10.1007/s12518-021-00387-y',
    'Pronk, M., Hooijer, A., Eilander, D., et al. (2024). DeltaDTM: A global coastal digital terrain model. Scientific Data, 11, 273.',
    'Shastri, A., Sreejith, K. M., Agrawal, R., and Chaudhary, B. S. (2025). Variability in vertical land motion along SW Indian coast: Implications for inundation hazards due to sea-level rise. Natural Hazards, 121(7), 8159–8178. https://doi.org/10.1007/s11069-024-07102-1',
    'Torres, R., Snoeij, P., Geudtner, D., et al. (2012). GMES Sentinel-1 mission. Remote Sensing of Environment, 120, 9–24.',
    'Wu, P.-C., Wei, M., and D\'Hondt, S. (2022). Subsidence in coastal cities throughout the world observed by InSAR. Geophysical Research Letters, 49, e2022GL098477.',
    'Yunjun, Z., Fattahi, H., and Amelung, F. (2019). Small baseline InSAR time series analysis: Unwrapping error correction and noise reduction. Computers & Geosciences, 133, 104331.',
    'Zhu, Q., Wu, P.-C., Wei, M., and Chaussard, E. (2026). Vertical land motion and human exposure across India\'s coastal regions. Geophysical Research Letters. https://doi.org/10.1029/2025GL120539',
  ].map((t, i) => new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { after: 60, line: 240 }, children: runs(`[${i + 1}] ${t}`, 20) })),
);

// ---------- front matter
const center = (t, size, bold = false, italics = false, before = 0, after = 120) => new Paragraph({
  alignment: AlignmentType.CENTER, spacing: { before, after }, children: runs(t, size, bold, italics),
});
const logo = fs.readFileSync(path.join(IMG, 'logo.png'));
const titlePage = [
  center('Is Kochi Sinking?', 52, true, false, 1200, 60),
  center('Mapping Coastal Land Subsidence', 44, true, false, 0, 240),
  center('Using Sentinel-1 InSAR (2017–2024) and an Open Web GIS Portal', 32, false, true, 0, 0),
  center('Kochi, Kerala, India', 32, false, true, 0, 900),
  center('Submitted by', 28, true, false, 0, 0),
  center('Ananthanarayanan B', 28, true, false, 0, 120),
  center('Reg. No: 253318', 28, true, false, 0, 600),
  center('M. Sc. in Data Analytics and Geoinformatics', 24, false, false, 0, 60),
  center('Web and Mobile GIS (M5221254)', 24, false, false, 0, 400),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 500 },
    children: [new ImageRun({ type: 'png', data: logo, transformation: { width: 240, height: 103 } })] }),
  center('School of Digital Sciences', 24, true, false, 0, 200),
  center('KERALA UNIVERSITY OF DIGITAL SCIENCES, INNOVATION, AND TECHNOLOGY', 24, true, false, 0, 200),
  center('(DIGITAL UNIVERSITY KERALA)', 24, true, false, 0, 200),
  center('TECHNOPARK PHASE-IV, THIRUVANANTHAPURAM NOVEMBER 2026', 24, true, false, 0, 0),
];
const plain = (t, after = 120, bold = false) => new Paragraph({ spacing: { after, line: 360 }, children: runs(t, 24, bold) });
const listLine = (kind, n, t) => new Paragraph({ spacing: { after: 80 }, children: [
  new TextRun({ text: `${kind} ${n}: `, bold: true, size: 22, font: 'Times New Roman' }),
  new TextRun({ text: t, size: 22, font: 'Times New Roman' })] });

const front = [
  H1('BONAFIDE CERTIFICATE', false),
  P(`This is to certify that the Project Report entitled "${TITLE}" is a bonafide record of the work carried out by Ananthanarayanan B (253318, MSc Web and Mobile GIS, Semester 3) at Kerala University of Digital Sciences, Innovation and Technology under our supervision.`),
  new Paragraph({ spacing: { before: 2400 }, children: [] }),
  plain('Supervisor', 120, true), plain('Dr. Radhakrishnan T.'), plain('Assistant Professor'), plain('School of Digital Sciences'), plain('Digital University Kerala'),
  H1('Declaration'),
  P(`I, Ananthanarayanan B, hereby declare that the Project Report entitled "${TITLE}", submitted to Kerala University of Digital Sciences, Innovation and Technology, is a record of original work carried out by me under the supervision of Dr. Radhakrishnan T., Assistant Professor, School of Digital Sciences, and that it has not previously formed the basis for the award of any degree, diploma or similar title of any other university or institution.`),
  new Paragraph({ spacing: { before: 1200 }, children: [] }),
  plain('Ananthanarayanan B'), plain('M. Sc. in Data Analytics and Geoinformatics'), plain('Digital University Kerala'), plain('16-11-2026'),
  H1('Acknowledgement'),
  P('I would like to express my sincere gratitude to my guide, Dr. Radhakrishnan T, for the unwavering support, encouragement and guidance throughout the course of this project. The constructive feedback received at every stage, especially the emphasis on rigorous validation of the satellite results, greatly improved the quality of this work.'),
  P('I am also deeply thankful to Aneesh Kumar R for the technical guidance, continuous mentoring and invaluable support from the inception of this project to its completion. The suggestions offered throughout helped me to strengthen both the analysis and the web portal.'),
  P('I gratefully acknowledge the European Space Agency and the Copernicus programme for the Sentinel-1 data, the Alaska Satellite Facility for the HyP3 processing service and the OpenSARLab environment, and the developers of MintPy, GeoNode and GeoServer, whose open tools made this work possible.'),
  P('I would like to acknowledge my friends and colleagues for their cooperation. Finally, I thank my family and fellow students for their unwavering support and encouragement throughout this journey.'),
  H1('Abstract'),
  P('Coastal cities face two problems at once: the sea is rising and the land can sink. This project measures vertical land movement across Kochi, Kerala, from 2017 to 2024 using Sentinel-1 radar interferometry (InSAR) and publishes the results in an open web GIS portal. Interferograms from descending track 165 were generated with the ASF HyP3 service and combined into a small-baseline (SBAS) time series with MintPy on OpenSARLab. The final result uses 26 dry-season acquisitions and 48 interferograms at 80 m resolution, corrected for tropospheric delay, a long-wavelength tilt fitted on stable ground and DEM error, and converted to vertical movement relative to stable ground at Kakkanad. Low-lying land was identified with the DeltaDTM coastal terrain model.'),
  P('Of 90,255 measured pixels, 13.1 % sink faster than the ±3 mm/yr detection limit, while 84.3 % show no significant movement. About 25 km² of land below 10 m is sinking faster than 5 mm/yr and is confirmed by an independent set of 56 images, roughly three times the local sea-level rise of 1.75 mm/yr. Edakochi/Kumbalam (median −11.1 mm/yr) and Kumbalangi (−7.1 mm/yr) sink fastest. The result was validated by an independent re-measurement (named areas agree with r = 0.99), a re-processing of Cochin airport for the years of a published study (median −6.0 mm/yr along the line of sight, 80 % of pixels sinking), the Cochin tide gauge (−1.8 ± 3.6 mm/yr against −2.0 mm/yr from InSAR) and published studies. If current rates continued, relative sea-level rise by 2050 would reach about 32 cm at Edakochi/Kumbalam, against 4.4 cm from the sea alone. All results are published on GeoNode and GeoServer as interactive maps with a time slider, click-for-details at every 80 m pixel, a GeoStory and a dashboard. A KoboToolbox mobile form lets residents report cracks and flooding, and each report appears on the map next to the InSAR value measured at that spot.'),
  new Paragraph({ spacing: { before: 120 }, children: runs('**Keywords:** Kochi; land subsidence; InSAR; Sentinel-1; SBAS; MintPy; sea-level rise; GeoNode; GeoServer; WebGIS; KoboToolbox') }),
  H1('Table of Contents'),
  new TableOfContents('Table of Contents', { hyperlink: true, headingStyleRange: '1-2' }),
  H1('List of Figures'),
  ...figures.map((t, i) => listLine('Figure', i + 1, t)),
  H1('List of Tables', process.env.SEPARATE_LOT === '1'),
  ...tables.map((t, i) => listLine('Table', i + 1, t)),
];

// ---------- document
const page = { size: { width: 12240, height: 15840 }, margin: { top: 1440, right: 1440, bottom: 1440, left: 1803, header: 720, footer: 720 } };
const footer = new Footer({ children: [new Paragraph({ alignment: AlignmentType.RIGHT,
  children: [new TextRun({ children: [PageNumber.CURRENT], size: 22, font: 'Times New Roman' })] })] });
const hd = (size, before, after) => ({ run: { font: 'Calibri', size, bold: true, color: '1F4E79' },
  paragraph: { spacing: { before, after }, keepNext: true, keepLines: true } });

const doc = new Document({
  creator: 'Ananthanarayanan B', title: TITLE, description: 'Project report, Web and Mobile GIS (M5221254)',
  styles: {
    default: {
      document: { run: { font: 'Times New Roman', size: 24 } },
      heading1: hd(28, 360, 160), heading2: hd(26, 200, 80), heading3: hd(24, 120, 40),
    },
    paragraphStyles: [
      { id: 'TOC1', name: 'toc 1', basedOn: 'Normal', next: 'Normal', run: { font: 'Times New Roman', size: 22 }, paragraph: { spacing: { before: 60, after: 0 } } },
      { id: 'TOC2', name: 'toc 2', basedOn: 'Normal', next: 'Normal', run: { font: 'Times New Roman', size: 22 }, paragraph: { spacing: { before: 0, after: 0 }, indent: { left: 240 } } },
    ],
  },
  numbering: { config: [{ reference: 'bul', levels: [{ level: 0, format: LevelFormat.BULLET, text: '\u2022', alignment: AlignmentType.LEFT,
    style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] }] },
  sections: [
    { properties: { page }, children: titlePage },
    { properties: { type: SectionType.NEXT_PAGE, page: { ...page, pageNumbers: { start: 2, formatType: NumberFormat.LOWER_ROMAN } } },
      footers: { default: footer }, children: front },
    { properties: { type: SectionType.NEXT_PAGE, page: { ...page, pageNumbers: { start: 1, formatType: NumberFormat.DECIMAL } } },
      footers: { default: footer }, children: body },
  ],
});
Packer.toBuffer(doc).then((buf) => { fs.writeFileSync(OUT, buf); console.log('written', OUT, 'figures', figures.length, 'tables', tables.length); });
