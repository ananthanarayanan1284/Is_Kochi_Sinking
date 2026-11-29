# Is Kochi Sinking? The whole project from A to Z

*Mapping Coastal Land Subsidence with Sentinel-1 InSAR and an Open Web GIS Portal*

**Who:** Ananthanarayanan B (Reg. 253318), Web and Mobile GIS (M5221254), Digital University Kerala. **Guide:** Dr. Radhakrishnan T.

This document explains every step, every equation and every figure. All numbers come from the project's own outputs:
* the progress log (`progress.md`);
* `report_numbers.json`;
* the notebook summaries.

Equations use LaTeX (`$…$`). They render on GitHub and in VS Code's Markdown preview.

---

## Contents
1. [The project in one page](#1-the-project-in-one-page)
2. [Study area](#2-study-area)
3. [Data](#3-data)
4. [Tools and environment](#4-tools-and-environment)
5. [InSAR theory, with equations](#5-insar-theory-with-equations)
6. [The pipeline, notebook by notebook](#6-the-pipeline-notebook-by-notebook)
7. [Interferogram network: Part 1 vs Part 2](#7-interferogram-network-part-1-vs-part-2)
8. [MintPy time series and corrections, with equations](#8-mintpy-time-series-and-corrections-with-equations)
9. [From line of sight to vertical, and the zero level](#9-from-line-of-sight-to-vertical-and-the-zero-level)
10. [Noise, detection limit and significance classes](#10-noise-detection-limit-and-significance-classes)
11. [Ground height, low-lying land and risk zones](#11-ground-height-low-lying-land-and-risk-zones)
12. [Results](#12-results)
13. [Validation](#13-validation)
14. [If trends continue: projections](#14-if-trends-continue-projections)
15. [Web GIS portal (GeoNode / GeoServer)](#15-web-gis-portal-geonode--geoserver)
16. [Mobile reporting](#16-mobile-reporting)
17. [Dashboard version 2 (summary)](#17-dashboard-version-2-summary)
18. [Every figure explained](#18-every-figure-explained)
19. [Problems met and how they were fixed](#19-problems-met-and-how-they-were-fixed)
20. [Limitations, and what never to claim](#20-limitations-and-what-never-to-claim)
21. [Glossary A–Z](#21-glossary-az)
22. [Where everything is (file map)](#22-where-everything-is-file-map)
23. [References](#23-references)

---

## 1. The project in one page

| Question | Answer |
|---|---|
| What was measured? | Vertical ground movement of Kochi, January 2017 – December 2024 |
| How? | Sentinel-1 radar interferometry (InSAR), Small Baseline Subset (SBAS) time series in MintPy, processed in the cloud on ASF OpenSARLab |
| Final dataset | 26 dry-season dates, 48 interferograms, 80 m pixels, **90,255 measured pixels** (52.3 % of the window) |
| Noise | σ ≈ 1.56 mm/yr on stable upland → **detection limit ±3 mm/yr** |
| Key result | **13.1 %** of measured pixels sink faster than 3 mm/yr |
| Fastest areas | Edakochi / Kumbalam **−11.1 mm/yr** (about −9 cm since 2017), Kumbalangi **−7.1 mm/yr** |
| Headline | **About 25 km² (24.5 km² north of 9.86° N)** of land below 10 m sinks faster than 5 mm/yr, confirmed by an independent image set. That is about 3× faster than the local sea rises (1.75 mm/yr). |
| Validation | (A) independent re-measurement: named areas r = 0.99; (B) airport 2016–17 matches Pooja et al. 2021; (C) tide gauge −1.8 ± 3.6 vs InSAR −2.0 mm/yr; (D) literature agrees |
| If trends continue | Relative sea-level rise by 2050: about **32 cm** at Edakochi, **22 cm** at Kumbalangi, against **4.4 cm** from the sea alone |
| Published as | GeoNode 5.1 + GeoServer 2.28.5: 29 layers, main map, year-by-year map with Timeline, GeoStory, dashboard, click-for-details popup |
| Mobile | KoboToolbox form plus a desktop watcher; later an instant phone report page in dashboard v2 |

---

## 2. Study area

* **Location:** the coastal part of Ernakulam district, central Kerala. Kochi lies on a narrow, low coastal strip between the
  Arabian Sea and the Vembanad backwater, mostly on soft alluvial and marine sediment.
* **Reclaimed land:** much of the city has grown since the 1920s on reclaimed and filled land, including Willingdon Island
  (built from material dredged for Kochi Port), Marine Drive, Vallarpadam and the port areas.
* **Study box (Part 2, final):** 76.20–76.43° E, 9.78–10.18° N, about 25 km × 44 km.
* **Focus area:** 76.20–76.33° E, 9.86–10.05° N, about 14 × 21 km, with 19,541 measured pixels. It was chosen from the data:
  * it holds 84.2 % of the pixels sinking faster than 5 mm/yr north of 9.86° N;
  * only 0.2 % of its pixels show apparent rising;
  * 23.9 of the 24.5 km² confirmed zones (97.3 %) are inside it.
* **South of 9.86° N:** the two independent image sets disagree there (r = 0.01), so **nothing is claimed south of 9.86° N**.
* **Named areas, 17 circles:** Fort Kochi, Mattancherry, Willingdon Island, Marine Drive, Ernakulam South, Thevara,
  Kadavanthra, Vyttila, Palarivattom, Edappally, Bolgatty / Mulavukad, Vypin (south), Kakkanad (reference),
  Thoppumpady / Palluruthy, Edakochi / Kumbalam, Kumbalangi and Chellanam. Chellanam has no reliable pixels (coconut
  canopy, coastal change).
* **Low-lying land:** depending on the elevation model, about 450–680 km² of the study area lies below 10 m.

---

## 3. Data

| Dataset | Source | Resolution | Use | Period |
|---|---|---|---|---|
| Sentinel-1 IW SLC bursts, track 165 (descending), VV | ESA Copernicus / ASF | 80 m after 20 × 4 looks | Interferograms, time series | 2017–2024 |
| Copernicus GLO-30 DEM | ESA / Airbus | 30 m | Topographic phase, DEM error | Static |
| DeltaDTM v1.1 | Pronk et al. 2024 (4TU, CC BY 4.0) | ~30 m | Ground height, land below 10 m | Static |
| Tide gauge 438 (Cochin, Willingdon Island) | PSMSL | Monthly | Validation C | 2017–2023 |
| DUACS L4 sea-level anomaly | Copernicus Marine | 0.125° | Validation C (altimetry) | 2017–2023 |
| Esri World Imagery | Esri / Vantor | 0.34 m (Kochi, 28 Jan 2026) | Context maps, ground check | Current |
| District boundary, basemap | OpenStreetMap | Vector | Context maps | Current |

**Why track 165 descending:**
* it has **242 complete dates** on 5 bursts (2017-01-10 → 2024-12-23);
* ascending track 173 has only 3 complete dates, so no ascending time series is possible.

Every Kochi InSAR study, Pooja et al. included, uses this track.

**Bursts:** 353277 IW3 · 353278 IW2 · 353278 IW3 · 353279 IW2 · 353279 IW3.

**Why VV:** the strongest and most stable echo from buildings and ground, and the standard for deformation work.

**DeltaDTM access trick:** the dataset ships as continental zips (Asia.zip is 17.3 GB).
* The notebook reads only the zip index (0.27 MB).
* It then reads the two Kochi tiles with HTTP byte ranges: N09E076 (17.7 MB) and N10E076 (14.0 MB).
* The tiles are float32, nodata −9999, WGS84 with EGM2008 heights (≈ mean sea level).
* Accuracy (paper): MAE 0.45 m overall, about 0.6 m in built-up areas.

---

## 4. Tools and environment

| Tool | Purpose | Version |
|---|---|---|
| ASF OpenSARLab (JupyterHub) | Cloud processing; nothing heavy ran locally | — |
| ASF HyP3, `INSAR_ISCE_MULTI_BURST` | On-demand interferograms | cloud |
| `asf_search`, `hyp3_sdk` | Search the archive, submit jobs | Python |
| MintPy | SBAS time series and corrections | 1.6.4 |
| GDAL, rasterio, GeoPandas, NumPy, SciPy, Matplotlib | Analysis and figures | Python 3.11 |
| GeoServer | WMS/WFS, SLD styles, time dimension | 2.28.5 |
| GeoNode (MapStore client) | Catalogue, maps, GeoStory, dashboard | 5.1.0 |
| PostgreSQL / PostGIS | Vector layers | 15 / 3.5 |
| KoboToolbox (XLSForm) | Mobile ground-report form | cloud |
| Docker Desktop | Runs the 9 GeoNode containers | — |
| MapLibre GL 4.7.1, deck.gl 9.1.14 | Dashboard v2 | — |

**OpenSARLab setup:**
* conda environment `~/.local/envs/kochi` (mintpy, gdal, hyp3_sdk, asf_search, pyproj, rasterio, geopandas, scipy, ipykernel);
* kernel "Python (kochi InSAR)";
* the server has 2 cores, so MintPy used 1 worker.

**Shared settings:**
* `kochi_config.py` (Part 1);
* `kochi_config_part2.py` (Part 2: dry months, extended box, DeltaDTM, 17 places, high-confidence threshold).

Every notebook imports these files, so values are changed in one place only.

---

## 5. InSAR theory, with equations

### 5.1 Radar phase and distance
A synthetic aperture radar (SAR) records the amplitude and the **phase** of the echo. The phase of one image is
proportional to the two-way distance $R$ from the satellite to the ground:

$$\varphi = -\frac{4\pi}{\lambda} R \pmod{2\pi}$$

* $\lambda$ = radar wavelength. Sentinel-1 is C-band: $\lambda = 0.055465763$ m ≈ **5.55 cm**.
* $4\pi$ appears because the signal travels **two ways**: $2 \times 2\pi R/\lambda$.

### 5.2 Interferogram
An interferogram multiplies image 1 by the complex conjugate of image 2 (same orbit, different dates), so only the
**phase difference** remains:

$$\Delta\varphi = \varphi_2 - \varphi_1 = -\frac{4\pi}{\lambda}\,\Delta R$$

Rearranged, this is the formula used in the project (notebook 08, Fig 02):

$$\boxed{d_{LOS} = -\frac{\lambda}{4\pi}\,\Delta\varphi_{unw}}$$

* $d_{LOS}$ is movement along the **line of sight** (LOS), satellite to ground.
* Sign convention used throughout: **negative = moving away from the satellite ≈ sinking**; positive = towards it.

**One fringe:** one full colour cycle of the wrapped phase ($\Delta\varphi = 2\pi$) is

$$d = \frac{\lambda}{4\pi}\cdot 2\pi = \frac{\lambda}{2} = \frac{5.547}{2} = 2.77 \text{ cm} \approx 2.8 \text{ cm}$$

### 5.3 What the phase contains
$$\Delta\varphi = \varphi_{def} + \varphi_{topo} + \varphi_{atm} + \varphi_{orb} + \varphi_{noise} + 2\pi k$$

| Term | Meaning | How it is handled |
|---|---|---|
| $\varphi_{def}$ | real ground movement (what we want) | kept |
| $\varphi_{topo}$ | topography not removed by the DEM | GLO-30 DEM in HyP3, plus the DEM-error correction (§8.5) |
| $\varphi_{atm}$ | water vapour delay (troposphere) | dry-season network, height correlation (§8.3), time-series averaging |
| $\varphi_{orb}$ | orbit error, long-wavelength ramps | tilt plane fitted on stable ground (§8.4) |
| $\varphi_{noise}$ | decorrelation (vegetation, water, time) | coherence masks, temporal coherence ≥ 0.7 |
| $2\pi k$ | unknown whole cycles (wrapping) | unwrapping (§5.5) |

### 5.4 Coherence
Coherence $\gamma$ measures how similar the two echoes are, from 0 (noise) to 1 (perfect), over a small window of
pixels $s_1, s_2$:

$$\gamma = \frac{\left|\sum s_1 s_2^{*}\right|}{\sqrt{\sum |s_1|^2 \sum |s_2|^2}}$$

* **High:** buildings, roads, bare ground.
* **Low:** water, dense vegetation, paddy, and long time gaps.
* **Project values:** short dry pairs 0.45–0.60; yearly pairs 0.38–0.48; median of dry short pairs 0.52.
* **Example pair 20231217_20240122** (36 days): mean coherence 0.596, perpendicular baseline 72.9 m.
* **Long pair 20200113_20210125** (378 days): coherence 0.433.

### 5.5 Unwrapping
The interferogram only knows phase modulo $2\pi$ (the "wrapped" phase in $(-\pi, \pi]$). Unwrapping recovers the
whole cycles:

$$\varphi_{unw} = \varphi_{wrapped} + 2\pi k, \quad k \in \mathbb{Z}$$

* **Method:** HyP3 uses **SNAPHU minimum-cost-flow** (`snaphu_mcf`).
* **Connected components:** SNAPHU also outputs regions unwrapped consistently. MintPy uses them per pixel
  (`maskDataset = connectComponent`), so a pixel only enters the inversion in pairs where it was reliably unwrapped.
* **Island check (notebook 05):** water separates the islands, so unwrapping could jump between them. MintPy's
  `numTriNonzeroIntAmbiguity.h5` counts closed triangles (pairs A–B, B–C, A–C) whose phases don't add up:

  $$\Delta\varphi_{AB} + \Delta\varphi_{BC} - \Delta\varphi_{AC} \neq 0 \;(\text{beyond } \pm\pi)$$

  * Result: 0 % of triangles with jumps in every area.
  * This is weak evidence, because the dry network has only 9 closed triangles.

### 5.6 HyP3 processing settings
* job type `INSAR_ISCE_MULTI_BURST`, **20 × 4 looks** (range × azimuth), geocoded to **80 m** pixels in UTM 43N (EPSG:32643);
* Goldstein phase filter 0.5;
* speckle filter on;
* GLO-30 DEM;
* water mask on, so the sea and backwater are masked before unwrapping;
* unwrapping with `snaphu_mcf`.

---

## 6. The pipeline, notebook by notebook

```
Sentinel-1 bursts (ASF) ─► HyP3 (cloud) ─► MintPy SBAS (OpenSARLab) ─► analysis ─► validation ─► GeoNode / dashboards
        01                     01                  02 / 05 / 06              03 / 05      09 / 10        07 / 11 / 12
```

| Notebook | What it does | Key numbers |
|---|---|---|
| **01_search_submit** | Searches the archive, picks the track, bursts and dates, designs the pair network, submits HyP3 jobs in chunks of 100 (HyP3 accepts at most 200 per request) | 79 dates, 224 jobs, 224/224 succeeded; 8,000 credits available |
| **02_download_clip_mintpy** | Fixes the environment, downloads, clips all products to one grid, sets MintPy, runs MintPy in parts, runs QC | 387 × 313 grid at 80 m; reference moved to (231, 179), coherence 0.93; 60.5 % reliable |
| **03_analysis_export** | Part 1 analysis: LOS → vertical, datum fix, Kakkanad zero, classes, risk zones, ranking, validation, exports, figures | 73,263 valid points; risk 41.2 km² measured (Part 1, superseded) |
| **05_part2_south** | Part 2 (final): dry-season network, box extended south, DeltaDTM, MintPy, island check, analysis, Part 1 vs Part 2 | 26 dates, 48 pairs; 90,255 pixels |
| **06_deramp_test** | Tests whether the broad NE–SE tilt is an artefact of the tilt plane; applies fix B | tilt 2.68 → 1.38 mm/yr |
| **07_geonode_package** | Builds every GeoNode layer, SLD style, README, LAYERS.csv and the Kobo XLSForm | 18 layers, then more added later |
| **08_report_figures** | Methodology figures for every stage, plus `report_numbers.json` | Fig 01–12 (+13–23 copies) |
| **09_validation** | Blue-region tests, tide gauge, airport, literature | blue 2.6 % vs 2.8 % noise; VLM −1.8 ± 3.6 |
| **10_validation_study** | New HyP3 jobs: Study A (56 independent dates) and Study B (airport 2016–17) | areas r = 0.99; airport median −6.0 LOS |
| **11_yearly_80m** | One 80 m GeoTIFF per dry season, relative to 2017 | 9 seasons, 2.9 MB zip |
| **12_impact_2050** | Ground height vs sea level in 2050 (DeltaDTM + sea + sinking) | focus area below 1 m: 11.47 → 19.42 km² |

Notebook 04 (`later/04_citizen_reports.ipynb`) was deferred and never used.

---

## 7. Interferogram network: Part 1 vs Part 2

### 7.1 Part 1 (all seasons), the first run
* **Dates:** 79, one every ≥ 36 days, about 10 per year (`MIN_GAP_DAYS = 36`).
  * The fixed gap keeps 2017–2021 (Sentinel-1A + 1B) and 2022–2024 (1A only) evenly weighted.
* **Pairs:** 224. Each date is paired with its **next 2 dates** (`N_NEIGHBOURS = 2`), plus **yearly pairs**
  (365 ± 24 days) to bridge the monsoon so the network does not split.
* **Problem:** noise on stable ground (upland median −2.90, IQR 2.31 mm/yr) was **larger than the 1.75 mm/yr sea-level
  threshold**, mainly because of monsoon water vapour.

### 7.2 Part 2 (dry season), the final run
* **Rule:** keep only pairs with **both dates in December–March** (`DRY_MONTHS = (12, 1, 2, 3)`), between the north-east
  monsoon and the pre-monsoon storms.
* **Result:** 26 dates and 48 pairs. Of these, 26 pairs are within a season and 22 link consecutive seasons. There are 2–4
  dates per season.
* **Connected check:** a union-find test makes sure every date is linked; if the network split, the notebook would stop.
* **No new HyP3 jobs:** the dry pairs are a subset of the 224.

| Test | Part 1 | Part 2 (final) | Better |
|---|---|---|---|
| Dates / pairs | 79 / 224 | 26 / 48 | — |
| Measured pixels (Part 1 window) | 60.6 % | 67.2 % | Part 2 |
| Stable-upland median (mm/yr) | −2.90 | −1.46 | Part 2 |
| Upland IQR (mm/yr) | 2.31 | 2.11 | Part 2 |
| Halves correlation r | 0.542 | 0.321 | Part 1 (3× more dates) |
| Time-series residual RMS | 5.92 mm | 4.37 mm | Part 2 |
| Median velocity uncertainty | 0.68 | 0.80 mm/yr | Part 1 |
| Overlap between versions | r = 0.85, median difference −0.18 mm/yr | | |

**Honest caveat:** dry-season pairs are **not** more coherent than other pairs, because coherence depends on pair length
(Fig 04). The benefit is **lower atmospheric noise**. The rise in measured pixels may partly come from having fewer pairs,
which makes the temporal-coherence test easier to pass.

### 7.3 Why not 12-day interferograms only? (student's question)
They would be **less** accurate, not more:
1. **Fading-signal bias:** short-only networks carry a systematic phase bias, up to −6.5 mm/yr in a Sentinel-1 example,
   larger over vegetation (Ansari et al. 2021; Maghsoudi et al. 2022).
2. **Monsoon:** a 12-day chain cannot cross the monsoon using dry images only.
3. **No closed triangles:** a single chain has none, so unwrapping errors cannot be detected.

A test would cost about 244 jobs, about 1,200 credits and about 13 GB. It was not submitted.

---

## 8. MintPy time series and corrections, with equations

The MintPy settings (`smallbaselineApp`):
```
mintpy.load.processor               = hyp3
mintpy.reference.yx                 = 231,179           (Part 1; Kakkanad area, coherence 0.93)
mintpy.network.coherenceBased       = no
mintpy.unwrapError.method           = no
mintpy.networkInversion.maskDataset = connectComponent
mintpy.troposphericDelay.method     = height_correlation
mintpy.deramp                       = linear            (Part 2: maskFile = maskRampStable.h5, stable ground only)
mintpy.topographicResidual          = yes
```

### 8.1 Reference point
* **Why it's needed:** every interferogram is relative, so one pixel must be fixed to zero.
* **Choice:** the most coherent pixel valid in **every** interferogram within 3 km of Kakkanad (stable laterite upland).
* **Part 1:** row 231, col 179, coherence 0.93, 1.2 km from Kakkanad.
* **Later:** the whole Kakkanad circle's median is set to zero (§9.3).

### 8.2 SBAS network inversion
* **Unknowns:** for each pixel, the phase at each date, $\varphi(t_1)=0, \varphi(t_2), \dots, \varphi(t_N)$.
* **Equations:** each interferogram $j$ between dates $A_j$ and $B_j$ gives one equation:

  $$\Delta\varphi_j = \varphi(t_{B_j}) - \varphi(t_{A_j})$$

  For all $M$ pairs this is a linear system (design matrix $\mathbf{A}$ of −1 / +1, $M \times (N-1)$):

  $$\mathbf{A}\,\boldsymbol{\varphi} = \boldsymbol{\Delta\varphi}
  \quad\Rightarrow\quad
  \hat{\boldsymbol{\varphi}} = \arg\min \left\|\mathbf{A}\boldsymbol{\varphi} - \boldsymbol{\Delta\varphi}\right\|^2$$

* **Solution:** least squares; Berardino et al. 2002 use SVD so that disconnected subsets still give a minimum-norm answer.
* **Requirement:** the network must be **connected**, which is why the yearly pairs and the union-find check matter.
* **Per pixel:** with `maskDataset = connectComponent`, each pixel uses only the pairs where it was reliably unwrapped.
* **Phase to millimetres:** each date's phase is converted with $d = -\lambda\varphi/4\pi$.

### 8.3 Temporal coherence (reliability of each pixel)
After inversion, MintPy re-predicts each interferogram ($\Delta\hat\varphi_j$) and measures how well the solution fits:

$$\gamma_{temp} = \left|\frac{1}{M}\sum_{j=1}^{M} e^{\,i(\Delta\varphi_j - \Delta\hat\varphi_j)}\right|$$

* A value of 1 means a perfect fit.
* **Pixels with $\gamma_{temp} \ge 0.7$ are kept** (`MIN_TEMP_COH = 0.7`).
* Part 1 kept 73,264 pixels (60.5 %); Part 2 kept 90,255 (52.3 % of a larger window).

### 8.4 Tropospheric correction: height correlation
Water vapour delay often scales with elevation. For each date $t$, MintPy fits phase against height $h$:

$$\varphi_{trop}(x,t) = k(t)\,h(x) + c(t)$$

It then removes $k(t)h(x)$.
* Average phase–elevation correlation: 0.26.
* In flat Kochi this barely helps: in Fig 06 the spread even grew, from IQR 2.72 to 3.05 mm/yr.
* **ERA5 was considered and dropped.** Its ~30 km grid cannot resolve the turbulent water vapour, and Kochi is flat.

### 8.5 Tilt plane (deramp) and the deramp-leak discovery
Long-wavelength ramps (orbit, large-scale atmosphere) are removed by fitting a plane per date:

$$\varphi_{ramp}(x,y,t) = a(t) + b(t)\,x + c(t)\,y$$

**The leak:**
* **Fitted on all pixels (version A):** the strong south-western sinking pulled the plane down in the south. Removing that
  plane created an artificial north-east (red) / south-east (blue) tilt and weakened the real sinking.
* **Notebook 06 test:** it compared three versions.

| Version (median, mm/yr) | North-east | South-east | SW sinking zone | Upland > 30 m | Tilt SE−NE | Upland IQR |
|---|---|---|---|---|---|---|
| A · plane on all pixels | −1.10 | +1.58 | −2.34 | −1.82 | +2.68 | 2.45 |
| **B · plane on stable ground only** | **−0.13** | +1.25 | **−3.58** | **−1.41** | **+1.38** | **2.15** |
| C · no plane | +1.12 | −0.50 | −4.71 | −2.15 | −1.62 | 2.51 |

* **Sanity check:** version A reproduced MintPy's own velocity (r = 0.999).
* **B won on every test:** it halved the tilt and brought the upland closer to 0.
* **Fix applied:** `mintpy.deramp.maskFile = maskRampStable.h5`, which excludes the box 76.20–76.32° E, 9.78–9.98° N.
* **Leftover:** about +1.25 mm/yr in the south-east remains. It is below the threshold and inside the noise, so it was
  not tuned further (no quadratic plane), to avoid fitting the picture to expectations.

### 8.6 DEM-error correction
An error $\Delta z$ in the DEM produces a phase proportional to the perpendicular baseline $B_\perp$ of each date:

$$\varphi_{topo,res}(t) = \frac{4\pi}{\lambda}\,\frac{B_\perp(t)}{R\,\sin\theta}\,\Delta z$$

* $R$ = slant range; $\theta$ = incidence angle.
* MintPy estimates $\Delta z$ together with the velocity for each pixel and removes it (Fattahi & Amelung 2013).

### 8.7 Final time series and velocity
* **Final file:** `timeseries_tropHgt_ramp_demErr.h5`.
* **Velocity:** the slope of a straight line fitted to each pixel's displacement $d(t)$:

  $$d(t) = v\,t + c, \qquad v = \frac{\sum (t_i-\bar t)(d_i-\bar d)}{\sum (t_i-\bar t)^2}$$

* **Velocity uncertainty:** from the residuals $e_i$:

  $$\sigma_v = \sqrt{\frac{\sum e_i^2/(N-2)}{\sum (t_i-\bar t)^2}}$$

  The median is 0.80 mm/yr (Part 2).

### 8.8 Effect of each correction (Fig 06, medians and IQR in mm/yr)

| Stage | Median | IQR |
|---|---|---|
| Network inversion | −0.14 | 2.72 |
| + height correlation | +0.17 | 3.05 |
| + tilt plane on stable ground | −0.19 | 2.33 ← biggest improvement |
| + DEM error (final) | −0.33 | 2.30 |

---

## 9. From line of sight to vertical, and the zero level

### 9.1 DEM datum fix (heights)
* **The issue:** HyP3 DEM heights are above the WGS84 **ellipsoid**, which near Kochi lies about 95 m below sea level.
  Water pixels showed −95 m.
* **The fix:** measure the water median and add it back:

  $$h_{MSL} = h_{ellipsoid} - \operatorname{median}(h_{water}) = h_{ellipsoid} + 95.0 \text{ m}$$

  Without it, 616 km² (almost all land) looked "below 10 m".

### 9.2 Line of sight to vertical
Sentinel-1 looks sideways at an incidence angle $\theta$ = 41.6–43.5° over Kochi. Assuming the motion is vertical
(no horizontal component, as in Wu et al. 2022):

$$\boxed{d_{vertical} = \frac{d_{LOS}}{\cos\theta}}$$

The factor $1/\cos\theta$ is 1.34–1.38. A −10 mm/yr LOS rate is therefore about −13.5 mm/yr vertical.

### 9.3 The zero level (reference area)
A single reference pixel is noisy. The **median of the whole Kakkanad circle** (1.5 km radius) is set to zero, as Wu et al.
did with a 5 km circle:

$$v_{rel}(x) = v(x) - \operatorname{median}_{x' \in \text{Kakkanad}} v(x')$$

* **Part 1:** 1,088 pixels, +1.34 mm/yr removed.
* **Part 2:** 1,096 pixels, −0.03 mm/yr removed.
* **The same is done for every date of the time series.**
* **Uncertainty of the zero:** about ±1.5 mm/yr. Stable upland reads −1.46 mm/yr relative to Kakkanad. The tide gauge
  favours the Kakkanad zero (within 0.2 mm/yr) but cannot rule out the alternative.

**All rates are relative to Kakkanad, not absolute.** There is no open GNSS station in Kochi.

---

## 10. Noise, detection limit and significance classes

### 10.1 Noise from stable upland
* **Sample:** 4,795 pixels above 30 m (laterite upland), which should not move.
* **Robust spread:** for a normal distribution, the interquartile range relates to σ by $IQR = 1.349\,\sigma$:

  $$\sigma = \frac{IQR}{1.349} = \frac{2.11}{1.349} = 1.56 \text{ mm/yr}$$

### 10.2 Detection limit
About 2σ, rounded to the nearest 0.5:

$$DL = \frac{\operatorname{round}(2\sigma \times 2)}{2} = \frac{\operatorname{round}(6.26)}{2} = 3.0 \text{ mm/yr}$$

Rates within **±3 mm/yr** are **not significant**.

### 10.3 How much "movement" noise alone creates
If pixels were pure noise, the share beyond +3 mm/yr would be:

$$P(v > DL) = 1 - \Phi\!\left(\frac{DL}{\sigma}\right) = 1 - \Phi(1.92) \approx 2.76\,\%$$

* **Observed apparent rising:** 2.6 %, which **matches noise**. It is not claimed as uplift.
* **Observed sinking beyond −3 mm/yr:** 13.1 %, about **4.7×** the 2.76 % noise expectation. About 10 % of pixels
  carry a real sinking signal.

### 10.4 Significance classes (Part 2, % of 90,255 measured pixels)

| Class | Rule | Share | Meaning |
|---|---|---|---|
| Sinking > 10 mm/yr | $v < -10$ | 1.4 % | strong |
| Sinking 5–10 | $-10 \le v < -5$ | 4.8 % | clear |
| Sinking 3–5 (likely) | $-5 \le v < -3$ | 6.9 % | likely |
| No significant movement | $-3 \le v \le +3$ | 84.3 % | within noise |
| Apparent rising > 3 | $v > +3$ | 2.6 % | noise, not claimed |

The older 5-class ±2 mm/yr scheme (`VEL_CLASSES` in `kochi_config.py`) was replaced by this DL-based scheme.

---

## 11. Ground height, low-lying land and risk zones

### 11.1 Surface model vs ground model
* **GLO-30** is a **surface** model: it includes rooftops and coconut canopy.
* **DeltaDTM** is a **terrain** model with buildings and trees removed. It was averaged over each 80 m pixel.
* The surface model lies a median **5.2 m** above DeltaDTM.

| Spot check | Ground (DeltaDTM) | Surface (GLO-30) | % below 10 m |
|---|---|---|---|
| Kakkanad | 6.9 m | 17.0 m | 73.6 % (looks high; DeltaDTM can over-remove under dense trees) |
| Edappally | 3.8 m | 9.0 m | 100 % |
| Palarivattom | 3.8 m | 8.0 m | 100 % |
| Fort Kochi | 1.6 m | 6.0 m | 100 % |
| Edakochi | 1.4 m | 6.0 m | 100 % |

Land below 10 m: **681.1 km²** (DeltaDTM) against **453.2 km²** (surface model). Quote it as "about 450–680 km²".

### 11.2 Pixel area
$$A_{pixel} = 80 \text{ m} \times 80 \text{ m} = 6{,}400 \text{ m}^2 = 0.0064 \text{ km}^2, \qquad A = N_{pixels} \times 0.0064 \text{ km}^2$$

Check: 3,831 confirmed pixels × 0.0064 = **24.5 km²**.

### 11.3 Risk definitions
Let *low* mean DeltaDTM height < 10 m (`LOW_ELEVATION`, as in Wu et al. 2022), and *valid* mean temporal coherence ≥ 0.7.

| Definition | Rule | Area (km²) | Status |
|---|---|---|---|
| Upper bound | low ∧ valid ∧ $v < -1.75$ | **116.7** measured (160.1 estimated), 388 zones | the threshold lies **inside the noise**, so **upper bound only** |
| Above the detection limit | low ∧ $v < -3$ | 69.5 | — |
| High confidence | low ∧ $v < -5$ | **34.2** measured (46.9 estimated), 136 zones | single run |
| **Confirmed (headline)** | low ∧ $v_{Part2} < -5$ ∧ $v_{StudyA} < -3$ | **24.9** (24.5 north of 9.86° N) | **headline** |
| Both runs below −5 | low ∧ $v_{Part2} < -5$ ∧ $v_{A} < -5$ | 21.2 | strict |
| Contradicted | low ∧ $v_{Part2} < -5$ ∧ $v_{A} > +3$ | 1.5 | — |
| Confirmed inside the focus area | — | 23.9 (97.3 %) | — |

**Estimated area** fills the gaps where vegetation or water gave no measurement:

$$A_{est} = A_{low,all} \times \frac{N_{risk}}{N_{low,valid}}$$

**Zones** are neighbouring risk pixels joined by a 3 × 3 morphological closing, keeping zones of at least 3 pixels. The
polygons are therefore larger than the pixel sums: high-confidence polygons total 42.5 km² against 34.19 km² of pixels.

### 11.4 How the risk area grew from Part 1 to Part 2 (km², measured)

| Step | Area | Change |
|---|---|---|
| Part 1 | 41.2 | |
| + dry season, tilt fix, more pixels (same box, surface model) | 65.4 | +24.2 |
| + DeltaDTM | 88.9 | +23.5 |
| + box extended south | 116.7 | +27.8 |

---

## 12. Results

### 12.1 Where Kochi sinks
* **Concentrated in the south-west:** the islands and reclaimed land of Thoppumpady, Palluruthy, Edakochi, Kumbalam and
  Kumbalangi, the Fort Kochi strip, and the dense city centre (Kadavanthra, Ernakulam South).
* **The edges follow shorelines and reclaimed land.** Atmospheric noise does not produce such a pattern.
* **The eastern laterite upland is stable:** Edappally, Palarivattom, Kakkanad.

### 12.2 Neighbourhood ranking (main run vs independent re-measurement)

| Area | Median (mm/yr) | Fastest tenth (mm/yr) | Total 2017–2024 (mm) | Study A (mm/yr) |
|---|---|---|---|---|
| Edakochi / Kumbalam | −11.1 | −17.8 | −91 | −11.8 |
| Kumbalangi | −7.1 | −10.3 | −54 | −6.7 |
| Kadavanthra | −4.0 | −7.1 | −35 | −4.3 |
| Thoppumpady / Palluruthy | −3.7 | −9.2 | −36 | −4.4 |
| Ernakulam South | −3.6 | −5.8 | −33 | −3.8 |
| Fort Kochi | −3.1 | −4.3 | −22 | −2.3 |
| Thevara | −2.7 | −5.7 | −25 | −3.5 |
| Vypin (south) | −2.7 | −8.3 | −23 | −1.7 |
| Willingdon Island | −2.2 | −5.2 | −17 | −2.2 |
| Mattancherry | −2.2 | −3.5 | −14 | −1.6 |
| Marine Drive | −1.2 | −2.6 | −13 | −1.0 |
| Vyttila | −0.6 | −2.5 | −14 | −0.8 |
| Edappally | −0.1 | −0.9 | −5 | +0.4 |
| Palarivattom | 0.0 | −0.7 | −7 | +0.2 |
| Kakkanad (reference) | 0.0 | −0.8 | 0 | 0.0 |

* **Fastest tenth** = the 10th percentile, i.e. the 10 % of pixels sinking fastest.
* Every area agrees with Study A within 0.8 mm/yr.
* **Robust:** Edakochi, Kumbalangi, the Thoppumpady core and the city centre.
* **Slow, ±1–1.6 mm/yr uncertain:** Fort Kochi, Willingdon, Mattancherry, Vypin and Thevara. Say "about 2–3 mm/yr".

### 12.3 Time series
* Steady sinking over time.
* Jumps of 1–2 cm between dates are **shared by all areas**, so they are atmosphere, not ground. Read the trend.

### 12.4 Year by year (notebook 11, 80 m, focus area)
For each dry season $s$, the dates in that season are averaged, and the 2017 season is subtracted:

$$Y_s(x) = \frac{1}{|s|}\sum_{t\in s} d(x,t) \;-\; \frac{1}{|2017|}\sum_{t\in 2017} d(x,t)$$

| Season | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | Dec 2024 |
|---|---|---|---|---|---|---|---|---|
| Fastest tenth (mm) | −15.3 | −21.2 | −16.4 | −25.2 | −38.4 | −43.2 | −61.4 | −64.9 |
| Area down > 2 cm | 4.8 % | 10.8 % | 7.1 % | 13.9 % | 24.1 % | 23.8 % | 42.1 % | 45.7 % |

* **Do not call it acceleration.** Notebook 09 found the zero level of the whole area shifts between the two halves (stable
  ground +1.9 → −2.7 mm/yr), while the fastest class stayed steady relative to its surroundings (−10.5 → −11.9).
* **Why the year map and the velocity map look different:** they use different scales.
  * The 2024 panel against velocity × 6.96 years gives r = 0.99, median difference −1.1 mm.
  * The year map's grey band is ±10 mm; the velocity map's is ±3 mm/yr ≈ ±21 mm.
* **Single seasons wobble by about ±1 cm**, so read the trend.

---

## 13. Validation

The professor asked for strong validation on 2026-10-27 and accepted the answer on 2026-11-02. No InSAR study is ever
"100 % validated"; the standard is agreement with independent measurements within a stated uncertainty.

### 13.1 Notebook 09: are the blue (rising) pixels real?

| Class | Share | 1st half | 2nd half | Same direction | Median R² | Share if upland = 0 |
|---|---|---|---|---|---|---|
| sinking > 10 | 1.4 % | −8.58 | −14.53 | 99.2 % | 0.88 | 0.9 % |
| sinking 5–10 | 4.8 % | −3.72 | −8.69 | 89.8 % | 0.66 | 3.0 % |
| sinking 3–5 | 6.9 % | −1.59 | −5.95 | 72.5 % | 0.45 | 3.7 % |
| not significant | 84.3 % | +1.93 | −2.65 | 24.8 % | 0.06 | 80.2 % |
| apparent rising | 2.6 % | +7.25 | −0.79 | 35.1 % | 0.35 | 12.2 % |

* **Same direction:** the share of pixels whose first-half and second-half rates have the same sign (50 % = coin flip).
* **R²** of the straight-line fit:

  $$R^2 = 1 - \frac{\sum e_i^2}{\sum (d_i - \bar d)^2}$$

  The fastest sinking is very linear (0.88). The "rising" is jumpy (0.35).
* **Shared shift:** relative to the background, the classes are > 10: −10.5 then −11.9 (steady); blue: +5.3 then +1.9
  (not steady).
* **Conclusion:** the blue is noise. It is mostly on the eastern higher ground and jumps on the same dates as the background
  (atmosphere).

### 13.2 Check A: independent re-measurement (notebook 10, Study A)
* **Data:** 56 dry-season dates never used in the main run; 137 HyP3 jobs (685 credits, 7.40 GB).
* **Processing:** the same settings as Part 2.
* **Pixels in both runs:** 85,924 (95 %).
* **Correlation:** Pearson's r between the two maps,

  $$r = \frac{\sum (a_i-\bar a)(b_i-\bar b)}{\sqrt{\sum (a_i-\bar a)^2\sum (b_i-\bar b)^2}}$$

  * pixels **r = 0.73**;
  * named areas **r = 0.99**, all 16 within 0.8 mm/yr.
* **Noise per run:** the spread of the difference is 1.17 mm/yr, about 0.83 mm/yr per run ($1.17/\sqrt2$).

Class persistence vs chance:

| Part 2 class | Pixels | Same class in A | Chance | Median Part 2 → A |
|---|---|---|---|---|
| sinking > 10 | 1,137 | **74.2 %** (57× chance) | 1.3 % | −12.16 → **−12.21** |
| sinking 5–10 | 3,870 | 52.6 % | 3.4 % | −6.54 → −5.67 |
| sinking 3–5 | 5,790 | 35.4 % | 4.7 % | −3.78 → −2.68 |
| not significant | 73,254 | 96.2 % | 88.3 % | −0.13 → +0.21 |
| apparent rising | 1,873 | **10.8 %** | 2.3 % | +3.56 → **+1.50** |

* **Chance** is the share of that class in run A overall, i.e. what you'd get by random agreement.
* **The fastest sinking returns at the same rate**, with no regression to the mean. **The blue fades:** 87.8 % of it
  becomes "not significant".
* **Height test:** the blue share does not grow with height (5.4 % at 0–5 m, ≤ 1.1 % above 20 m).
* **South of 9.86° N the runs disagree:** r = 0.01 and median difference +4.10 mm/yr, against r = 0.82 north of it. The tilt
  plane is extrapolated there, at the window edge, so **nothing is claimed south of 9.86° N**.
* **Limit:** both runs share the track, reference and method, so a systematic bias would repeat in both.

### 13.3 Check B: Cochin airport 2016–2017 (Study B)
* **Data:** 28 dates (2016-01-04 → 2017-12-24), 67 jobs, 40 m pixels (10 × 2 looks). The plane was fitted outside a 2.5 km
  airport circle. Upland σ is about 2.98 mm/yr, because monsoon dates are included.
* **Comparison:** the same years as Pooja et al. 2021 (PS-InSAR, published range −21.83 to +23.61 mm/yr).

| Airport (1.8 km circle) | Pixels | p5 | Median | p95 | Sinking | Inside the published range |
|---|---|---|---|---|---|---|
| LOS 2016–17 | 710 | −21.05 | **−6.01** | +9.06 | **79.6 %** | **94.2 %** |
| LOS, yearly cycle removed | 710 | −21.22 | −5.89 | +8.99 | 79.3 % | 94.6 % |
| Vertical 2016–17 | 710 | −28.42 | −8.11 | +12.24 | 79.4 % | 90.0 % |
| Vertical 2017–2024 (Part 2) | 1,233 | −3.41 | −0.70 | +1.81 | 73.6 % | 100 % |

* **Distribution:** the middle 50 % is −9.6 to −1.5 (all sinking) and the middle 90 % is −21.1 to +9.1. The extremes
  −47.1 / +69.8 are single noisy pixels.
* **Coverage:** only about 11 % of the circle is coherent (710 of about 6,360 pixels).
* **Time series:** about −15 to −17 mm during 2016, then roughly level. This is consistent with the near-stable 2017–2024
  result.
* **Why the airport figure keeps its blue:** validation figures show the **full range**, including apparent rising, so they
  can be compared with the published study, whose range also includes positive values.

### 13.4 Check C: tide gauge minus altimetry (no InSAR at all)
* **Principle:** a tide gauge measures sea level **relative to the land** it stands on. Satellite altimetry measures
  **absolute** sea level. Their difference is the land's own vertical motion:

  $$VLM = \frac{d}{dt}\left[SLA_{altimetry}(t) - RSL_{gauge}(t)\right]$$

* **Data:** PSMSL 438, Willingdon Island (9.9667° N, 76.2667° E), monthly RLR data, 76 months in 2017–2023. CMEMS DUACS L4
  within 50 km.
* **Model fitted to the difference** $x(t)$:

  $$x(t) = a + b\,t + c_1\cos 2\pi t + s_1\sin 2\pi t + c_2\cos 4\pi t + s_2\sin 4\pi t$$

  The trend $b$ is the VLM.
* **Error:** inflated for AR(1) autocorrelation $\rho$ of the residuals:

  $$\sigma_{b,eff} = \sigma_b\sqrt{\frac{1+\rho}{1-\rho}}$$

* **Trends:** gauge 11.12 ± 4.78 mm/yr; altimetry 9.31 ± 2.99 mm/yr.
  * These are high because of short-window variability, which cancels in the difference.
  * VLM = 9.31 − 11.12 = **−1.8 ± 3.6 mm/yr (1σ)**.
* **InSAR within 500 m of the gauge (82 pixels, 2017–2023):** **−1.96 mm/yr**. The difference is −0.16 mm/yr, so they agree.
* **Weak but fully independent:** the error bar is wide.

### 13.5 Check D: literature

| Source | Their result | This study |
|---|---|---|
| Shastri et al. 2025 (*Natural Hazards*) | Kochi mainly sinking −5 to −25 mm/yr, linked to groundwater depletion | hotspots −5 to −18 mm/yr |
| Zhu et al. 2026 (*GRL*) | Kochi named a coastal subsidence hotspot (Sentinel-1 2016–2024) | 34.2 km² of low land sinking > 5 mm/yr |
| Pooja et al. 2021 (*Applied Geomatics*) | airport mostly sinking, −21.8 to +23.6 | median −6.0 LOS, 80 % sinking (2016–17) |

### 13.6 Ground check on today's satellite image (added 2026-11-19)
* **What was checked:** 57 pixels whose DeltaDTM ground height is at or below 0 m. 36 are in the focus area and 17 at
  Kumbalangi (−0.02 to −0.56 m).
* **Imagery:** Esri World Imagery (Vantor, **28 Jan 2026**, 0.34 m). At Kumbalangi the squares sit on water-filled ponds and
  bunded fish and prawn farms at the backwater edge, which fits ground at about sea level.
* **What it supports:** the **ground heights** used in the projection. It is **not** a check of the sinking rate, because a
  photo cannot show mm/yr.

---

## 14. If trends continue: projections

### 14.1 Relative sea-level rise per area (map 42, report Fig 11)
Residents feel the sea rise **plus** the land sinking:

$$RSLR = S + \text{sink}, \qquad S = 1.75 \text{ mm/yr (Kochi coast)}$$

From 2025, in a straight line, over $T$ years (25 to 2050):

$$\Delta_{2050} = RSLR \times 25 \text{ yr}$$

| Area | RSLR (mm/yr) | By 2050 | × the sea alone |
|---|---|---|---|
| Edakochi / Kumbalam | 1.75 + 11.14 = 12.89 | **32.2 cm** | 12.89 / 1.75 = **7.4×** |
| Kumbalangi | 1.75 + 7.07 = 8.82 | **22.1 cm** | 5.0× |
| Kadavanthra | | 14.3 cm | |
| Thoppumpady / Palluruthy | | 13.6 cm | |
| Ernakulam South | | 13.3 cm | |
| Fort Kochi | | 12.1 cm | |
| Sea alone | 1.75 | 1.75 × 25 = 43.75 mm ≈ **4.4 cm** | 1× |

**Caveat:**
* This is a straight-line extension, **not a forecast**.
* The zero level is uncertain by ±1.5 mm/yr, about ±4 cm by 2050.
* Global sea-level rise is accelerating, so the sea part is a low estimate.

### 14.2 Notebook 12: ground height vs sea in 2050
For each pixel with a DeltaDTM height $h$ (m), only **significant** sinking counts:

$$\text{sink} = \begin{cases} -v & v < -3 \\ 0 & \text{otherwise}\end{cases}
\qquad
h_{2050} = h_{now} - \frac{(S + \text{sink}) \times 25}{1000}$$

| | Measured land | Below 1 m now | 2050, sea only | 2050, sea + sinking | Newly below 1 m because of sinking |
|---|---|---|---|---|---|
| Whole area | 577.1 km² | 28.05 | 32.44 | 39.24 | 6.80 |
| **Focus area** | 125.06 km² | **11.47** | 13.59 | **19.42** | **5.83** |

* Edakochi / Kumbalam: 0.04 → 0.85 km² below 1 m (median drop of sinking pixels 28.1 cm).
* Kumbalangi: 1.25 → 1.64 km².
* **Limits:**
  * the DeltaDTM error (a few decimetres) is larger than the 10–30 cm change, so read it as a shift of the low-lying area;
  * only measured pixels are counted, so the areas are lower bounds;
  * tides and surges are not modelled.
* This analysis was **not added to the report**, at the student's choice. It is used in dashboard v2.

### 14.3 Far future (dashboard v2)
For a chosen year $T$ and sea rate $S$:

$$h(T) = h_{now} - \frac{(S + \text{sink})(T - 2025)}{1000}, \qquad
T_{sea} = 2025 + \frac{1000\,h_{now}}{S + \text{sink}}$$

Example Edakochi pixel (−16.6 mm/yr, 1.38 m):
* with sinking: $T_{sea} = 2025 + 1380/18.35 \approx$ **2100**;
* sea alone: $2025 + 1380/1.75 \approx$ **2814**.

This is shown as arithmetic only, not a forecast.

---

## 15. Web GIS portal (GeoNode / GeoServer)

### 15.1 Stack
GeoNode 5.1.0 (MapStore client), GeoServer 2.28.5, PostgreSQL 15 / PostGIS 3.5, in 9 Docker containers at `http://localhost/`.
* **Start it:** `START_GEONODE.bat`.
* **Never run** `docker compose down -v`: it deletes everything published.

### 15.2 What is published

| Resource | ID |
|---|---|
| 18 datasets (7 rasters, 11 vectors) | 2–19 |
| Main map (focus area, click-for-details, reports) | **map 20** |
| Time slider map (`kochi_areas_time`) | map 21 |
| 6 figures as documents | 22–27 |
| GeoStory (9 chapters) | **28** |
| Dashboard | **29** |
| Focus-area layers | 30–35 |
| Full study area map | map 36 |
| Year-by-year map (Timeline) | **map 37** |
| `kochi_focus_yearly_80m` (19,541 pixels × 9 seasons = 175,869 cells) | 38 |
| `kochi_focus_check_mm_yr` | 39 |
| `kochi_pixel_info` (click layer, 90,255 cells) | 40 |
| `kochi_projection_2050` | 41 |
| If trends continue map | map 42 |
| `kochi_ground_reports` (Kobo reports) | 43 |

Report Table 8 counts **29 GeoServer layers** in total.

### 15.3 How things work
* **Files:**
  * GeoTIFF in EPSG:32643 with nodata;
  * GeoPackage in EPSG:4326;
  * use `.gpkg`, not `.zip`, for time layers, because `obs_date` must be a date type.
* **Styles:** SLD 1.0, uploaded with `sld_file` and checked against what GeoServer holds.
* **Time:** WMS time dimension on `obs_date`. 26 dates from 2017-01-10 to 2024-12-23; 9 seasons for the 80 m layer.
* **Click for details:** an invisible 80 m cell per pixel with a custom HTML popup, which shows:
  * the verdict and the area;
  * rate ± σ, class and total;
  * the independent check;
  * the below-10-m and risk-zone flags;
  * the relative sea-level rise;
  * a year-by-year chart;
  * a reliability note.

  `params: {buffer: 1, feature_count: 1}` makes every click return exactly one pixel at any zoom.
* **Dashboard 29:**
  * a map;
  * counters (24.5 km² whole area, 23.9 km² focus area);
  * a median-by-area chart (#D6604D), a year chart (#B2182B) and a 2050 chart (#8E0D1F);
  * the 2024 year map, a "Watch it change" text box and a ranking table.

  Bar colours come from `style.marker.color`.
* **GeoStory 28:** chapters from the question to validation, including "If trends continue". The mobile-form chapter was
  removed because the form was not deployed then.

### 15.4 No blue on any movement map (2026-11-19)
At the student's request, ground that is not sinking (≥ 0 mm/yr) is **not drawn**.
* **Styles:** 15 SLDs were re-uploaded (`publish_scripts/s36_no_blue_styles.py`). WMS renders were checked: 0 blue pixels.
  * The blue classes were removed.
  * "Stable" became 0 to −1.75 mm/yr, and "−10 to 10 mm" became −10 to 0.
* **Dashboard legend:** the "up" rows were removed (`s38`).
* **Notebooks:** 02, 03, 05, 07 and 08 were edited the same way. 06, 09 and 10 were kept, because they are validation
  evidence.
* **Statistics are unchanged:** class percentages still count every pixel.
* **Blue that does not mean rising was kept:** land below 10 m, uncertainty, and below-sea in the projection.

---

## 16. Mobile reporting

### 16.1 KoboToolbox form (`geonode_package/kobo/kochi_ground_report.xlsx`)
* **Questions:**
  * GPS location;
  * what you see: crack in a wall, tilting, waterlogging, tidal flooding, well-water change and others (9 choices);
  * since when;
  * how serious (minor / moderate / severe);
  * getting worse?;
  * optional photo;
  * notes.
* **No name or phone number.** A report can only be sent with **consent** to show it on a public map.

### 16.2 Watcher (`kobo_alerts/`)
KoboToolbox stores reports but can't notify the owner or reach a portal on localhost.
* `KOBO_SETUP.bat` stores the API key DPAPI-encrypted in `%APPDATA%\KochiKobo`. The key is never shown.
* `KOBO_WATCH.bat` polls every 2 minutes, shows a Windows notification, and inserts the report into
  `kochi_ground_reports`.
* Each report gets the InSAR value of its 80 m pixel (or the nearest pixel within about 160 m).
* Reports are purple by severity: severe `#6A1B9A`, moderate `#AB47BC`, minor `#E1BEE7`.
* Text typed by residents is HTML-escaped.
* It was tested with fake reports, which were then deleted.

### 16.3 Instant phone report page (dashboard v2)
It asks the same questions and needs no Kobo account. Reports appear on the dashboard at once (see `DASHBOARD_V2_EXPLAINED.md`).

---

## 17. Dashboard version 2 (summary)
`dashboard_v2/` is a standalone, modern dashboard: MapLibre GL + deck.gl + a Python standard-library server, with no
GeoNode or GeoServer.
* **Map:** the focus area bright and the rest dimmed; nothing south of 9.86° N.
* **Timeline:** Measured 2017 → 2024-25, and Projection 2025 → 10,000 with a sea-rate slider.
* **Interaction:** hover, click details, 3D, compare and CSV download.
* **Phone reports:** live, over HTTPS on the Wi-Fi.
* **Since 2026-11-19:** only sinking ground is drawn.

Full explanation: **`DASHBOARD_V2_EXPLAINED.md`**.

---

## 18. Every figure explained

### 18.1 Final report (14 figures)

| # | File | What it shows | How to read it |
|---|---|---|---|
| 1 | `fig13_ernakulam_district.png` | Ernakulam district (OSM boundary) with towns and the study box in red | where the study is |
| 2 | `fig14_study_area.png` | Satellite imagery, the velocity overlay, yellow risk-zone outlines and 14 numbered places with notes | red = sinking; yellow = land below 10 m sinking > 1.75 mm/yr (upper bound) |
| 3 | `fig02_interferogram_stages.png` | One interferogram (17 Dec 2023 → 22 Jan 2024, 36 days): amplitude, wrapped phase, coherence, unwrapped LOS (cm), connected components | each wrapped colour cycle = 2.8 cm; white = water / masked |
| 4 | `fig06_corrections_step_by_step.png` | Velocity after inversion, + atmosphere, + tilt plane on stable ground, + DEM error | the tilt plane removes the broad NE/SE tilt |
| 5 | `fig11_significant_movement.png` | The 5 significance classes; black outlines = below 10 m and sinking > 5 mm/yr | grey = within ±3 mm/yr |
| 6 | `fig19_timeseries_top3.png` | Cumulative movement of the 3 fastest areas at 26 dates | read the trend, not single jumps |
| 7 | `fig_year_by_year_80m.png` | Focus area 2019 / 2021 / 2022 / 2024, mm since the 2017 dry season | the fastest tenth −2.1 → −6.1 cm |
| 8 | `fig_A_independent_dates.png` | Part 2 vs Study A pixel by pixel, and class persistence (open bars = chance) | the sinking repeats; the blue does not |
| 9 | `fig_B_airport_final_2016_2017.png` | Airport 2016–17 map, histogram against Pooja's range, corrections list, numbers | median −6.0 LOS, 80 % sinking |
| 10 | `fig_tide_gauge_validation.png` | Gauge and altimetry series, their difference (VLM), InSAR comparison | −1.8 ± 3.6 vs −2.0 mm/yr |
| 11 | `fig_projection_2050.png` | Bars per area: sea alone (light) + land sinking (red) to 2050 | Edakochi 32 cm, 7.4× the sea |
| 12 | `26_click_details_new_design.png` | GeoNode main map with the click-for-details panel | one pixel per click |
| 13 | `fig_dashboard_top.png` | GeoNode dashboard (upper part) | counters, charts, 2024 map |
| 14 | `28_geostory_if_trends_continue.png` | GeoStory chapter with circles labelled with the 2050 rise in cm | narrative and map |

The report also has 8 tables: data, software, network, classes, ranking, risk areas, validation and portal components.

### 18.2 Notebook 08 methodology figures (`report/package_v2/report_figures/`)

| Fig | Content |
|---|---|
| 01 network | perpendicular baseline vs date; grey = all-season 224 pairs, blue = dry 48 pairs |
| 02 interferogram stages | amplitude → wrapped phase → coherence → unwrapped (cm) → connected components |
| 02b | slide versions (radar image → phase → unwrapped; one large phase panel) |
| 03 short vs long pair | coherence and phase, 36-day vs ~1-year pair |
| 04 coherence vs pair length | coherence falls with time between images |
| 05 time-series snapshots | vertical movement at 4 dates (2019, 2021, 2023, last) |
| 06 corrections | as in report Fig 4 |
| 07 coherence and mask | average coherence, temporal coherence, measured mask |
| 08 LOS → vertical | LOS velocity, incidence angle, vertical velocity |
| 09 surface vs ground model | GLO-30 vs DeltaDTM; which land is below 10 m in which model |
| 10 uncertainty | velocity σ map, stable-upland histogram with ±DL, airport histogram |
| 11 significance | as in report Fig 5 |
| 12 processing chain | the whole chain in one strip (not in the report) |
| 13–23 | copies of the notebook 05/06 figures: district, study area, velocity map, histogram, ranking, time series, Part 1 vs Part 2, tilt test, unwrapping jumps, significance |

### 18.3 Validation and other figures
* `validation/fig_blue_region_tests.png`: notebook 09 class tests, with the median time series (the sinking is steady, the
  "rising" is jumpy).
* `outputs_part2/fig_deramp_test.png`: notebook 06 versions A / B / C with the SW exclusion box.
* `qc_unwrapping_jumps.png`: notebook 05 island check.
* `design/study_area.png`: location, study and focus area on the 80 m grid, key to the 17 areas.
* `validation/below_sea_imagery/kumbalangi_below_sea_imagery.png`: ground check (§13.6).
* `geonode_package/impact/…`, `build/img/fig_impact_2050.png`: notebook 12 (not used in the report).

### 18.4 Final presentation (13 slides)
1. Title, with the focus-area silhouette map.
2. The question: low, reclaimed, rising sea.
3. Methodology: 5 steps, with links to each.
4. Step 1, data: 26 dry dates, 48 pairs (network figure).
5. Step 2: from radar phase to mm ($d = \lambda\Delta\varphi/4\pi$), interferogram strip.
6. Step 3: SBAS time series and corrections strip.
7. Step 4: LOS → vertical, signal vs noise.
8. Results map: 13.1 %, ≈ 25 km², −11.1 / −7.1 mm/yr cards.
9. Year by year: animated GIF.
10. **Is it real?** A re-measurement, B airport (original map), C tide gauge, D ground check, plus chart A (r = 0.99).
11. Web portal: buttons to the live GeoNode pages.
12. Conclusion.
13. Thank you.

Since 2026-11-19 the movement maps on slides 1, 5, 6, 8 and 9 show no blue (rising) colours. Backups are in
`backup_before_no_blue_2026-11-19/`.

---

## 19. Problems met and how they were fixed

| Problem | Cause | Fix |
|---|---|---|
| HyP3 `400 Bad Request` | 224 jobs in one request (maximum 200) | submit in chunks of 100; skip existing names |
| `No module named 'osgeo'` | basic kernel has no GDAL | conda env + kernel "Python (kochi InSAR)" |
| PROJ cannot find `proj.db` | env not activated in the kernel | first cell sets `PROJ_DATA` and `PATH` |
| Reference pixel masked | the Kakkanad pixel isn't unwrapped in every pair | pick the most coherent pixel valid in all pairs, within 3 km |
| Weak pairs' failed areas treated as data | — | `maskDataset = connectComponent` |
| 616 km² "below 10 m", no pixel above 30 m | ellipsoidal heights (water at −95 m) | add +95 m from the water median |
| Histogram centred at +1.1, 29 % "rising" | one-pixel reference | Kakkanad circle median = 0 |
| NE red / SE blue tilt | plane fitted on all pixels (leak) | plane on stable ground only (fix B) |
| Fig 06 stage 3 blank | picked `timeseriesResidual_ramp.h5` | exclude "Residual" |
| Study box drawn at lon 80, lat 5.7 | `array_bounds` order | `box(*b)` |
| Time layers had no slider | `obs_date` was text in the `.zip` | upload the `.gpkg` |
| Styles "succeeded" but weren't applied | GeoNode reads `sld_file` | re-send all and verify |
| Clicks returned up to 9 pixels | default search radius | `buffer: 1`, `feature_count: 1` |
| Dashboard bars stayed blue | colour read from `style.marker.color` | set that key |
| Year layer at 400 m | 1-in-25 sample to keep the file small | notebook 11 at full 80 m |

---

## 20. Limitations, and what never to claim

**Limitations:**
* **One viewing direction:** vertical movement assumes no horizontal motion.
* **Relative rates:** all rates are relative to Kakkanad. The zero is uncertain by about ±1.5 mm/yr, and there is no open
  GNSS station in Kochi.
* **80 m pixels:** they average individual structures, and the dry network can't resolve seasonal movement.
* **Southern strip:** south of 9.86° N the runs disagree.
* **DeltaDTM:** it may underestimate heights under dense trees.
* **Local portal:** it runs on localhost, and the Kobo photos stay in Kobo.

**Never claim:**
* "100 % validated";
* rising ground, or uplift;
* 116.7 km², except as an **upper bound**;
* anything **south of 9.86° N**;
* a **proven cause** (groundwater and loading are possibilities from the literature);
* "the first InSAR study of Kochi";
* **acceleration** after 2021;
* the projection as a forecast.

**Say instead:**
* "agrees with independent measurements within the stated uncertainty";
* "about 25 km² confirmed";
* "apparent rising matches noise";
* "the open, interactive neighbourhood map is new".

---

## 21. Glossary A–Z

| Term | Meaning |
|---|---|
| **Altimetry** | satellite measurement of absolute sea-surface height |
| **Amplitude** | strength of the radar echo (bright = buildings, dark = water) |
| **AR(1)** | autocorrelation of residuals with the previous month; inflates the trend error |
| **ASF** | Alaska Satellite Facility: archive, HyP3, OpenSARLab |
| **Baseline (perpendicular, B⊥)** | distance between the two orbits, perpendicular to the look direction; affects topographic sensitivity |
| **Burst** | a ~20 km slice of a Sentinel-1 IW sub-swath |
| **C-band** | radar band of Sentinel-1, λ ≈ 5.55 cm |
| **Coherence (γ)** | 0–1 similarity of two echoes; low over water and vegetation |
| **Connected component** | region unwrapped consistently by SNAPHU |
| **DeltaDTM** | global coastal terrain model, buildings and trees removed |
| **DEM error** | height error of the DEM, which leaks into the phase in proportion to B⊥ |
| **Deramp** | removing a fitted plane (ramp) per date |
| **Descending** | the satellite flies north → south, looking west |
| **Detection limit (DL)** | 3 mm/yr ≈ 2σ; smaller rates are not significant |
| **Dry season** | December–March; the least water vapour |
| **Fading signal** | systematic bias of very short interferograms |
| **Fringe** | one 2π colour cycle = 2.8 cm LOS |
| **GeoNode / GeoServer** | web catalogue and map server publishing OGC services |
| **GeoStory** | GeoNode story map (text + maps + images) |
| **GLO-30** | Copernicus 30 m surface model |
| **HyP3** | ASF's on-demand cloud processing |
| **Incidence angle (θ)** | angle between the radar ray and the vertical (41.6–43.5°) |
| **InSAR** | Interferometric Synthetic Aperture Radar |
| **IQR** | interquartile range (75th − 25th percentile) |
| **IW** | Interferometric Wide swath mode of Sentinel-1 |
| **Kakkanad** | stable laterite upland used as the zero reference |
| **Looks** | averaging of pixels (20 × 4) to reduce noise → 80 m |
| **LOS** | line of sight between satellite and ground |
| **MintPy** | Miami INsar Time-series software in PYthon |
| **Monsoon** | June–September (and October–November); wet, noisy for InSAR |
| **OpenSARLab** | ASF's cloud JupyterHub |
| **PS-InSAR** | Persistent Scatterer InSAR (full resolution, stable reflectors) |
| **PSMSL** | Permanent Service for Mean Sea Level (tide-gauge archive) |
| **Reference point / area** | pixel or circle fixed at zero |
| **RSLR** | relative sea-level rise = sea rise + land sinking |
| **SBAS** | Small Baseline Subset time-series method |
| **SLD** | Styled Layer Descriptor (GeoServer style file) |
| **SNAPHU** | phase-unwrapping software (minimum-cost flow) |
| **Temporal coherence** | how well the inverted time series fits all pairs; ≥ 0.7 kept |
| **Troposphere** | lower atmosphere; water vapour delays the radar |
| **Unwrapping** | adding the right 2πk to the wrapped phase |
| **VLM** | vertical land motion |
| **VV** | vertical transmit / vertical receive polarisation |
| **WMS / WFS** | OGC Web Map / Feature Service |
| **XLSForm** | spreadsheet format for KoboToolbox forms |

---

## 22. Where everything is (file map)

| Path (under `Land Subcidence/`) | What |
|---|---|
| `kochi-subsidence/README_HANDOFF.md` | start here: current state and rules |
| `kochi-subsidence/progress.md` | full log with every number (§4–4x) |
| `kochi-subsidence/kochi_config.py`, `kochi_config_part2.py` | all settings |
| `kochi-subsidence/notebooks/01…12` | the processing notebooks (run on OpenSARLab) |
| `kochi-subsidence/report/final_report/` | report (.docx / .pdf) and `build/` |
| `kochi-subsidence/report/package_v2/report_figures/` | notebook 08 figures and `report_numbers.json` |
| `kochi-subsidence/validation/`, `validation_study_package/` | notebook 09 / 10 results and figures |
| `kochi-subsidence/presentation/` | final deck and its build scripts |
| `kochi-subsidence/publish_scripts/` | GeoNode publishing scripts (s13–s38) |
| `kochi-subsidence/kobo_alerts/` | Kobo watcher |
| `kochi-subsidence/dashboard_v2/` | standalone dashboard + phone report app |
| `kochi-subsidence/figures_no_blue_2026-11-19/` | no-blue figures and their scripts |
| `kochi-subsidence/backup_before_no_blue_2026-11-19/` | backups of everything changed on 2026-11-19 |
| `geonode_package/` | every published layer, style, the Kobo form, README, LAYERS.csv |
| `kochi-subsidence/DASHBOARD_EXPLAINER_AND_VIVA.md` | viva Q&A for the dashboard |
| `kochi-subsidence/DASHBOARD_V2_EXPLAINED.md` | detailed dashboard v2 document |

---

## 23. References
1. Ansari, H., De Zan, F., Parizzi, A. (2021). Study of systematic bias in measuring surface deformation with SAR interferometry. *IEEE TGRS* 59(2), 1285–1301.
2. Berardino, P., Fornaro, G., Lanari, R., Sansosti, E. (2002). A new algorithm for surface deformation monitoring based on small baseline differential SAR interferograms. *IEEE TGRS* 40(11), 2375–2383.
3. de la Beaujardière, J. (2006). OpenGIS Web Map Server Implementation Specification 1.3.0. OGC.
4. Doin, M.-P. et al. (2009). Corrections of stratified tropospheric delays in SAR interferometry. *J. Applied Geophysics* 69(1), 35–50.
5. Fattahi, H., Amelung, F. (2013). DEM error correction in InSAR time series. *IEEE TGRS* 51(7), 4249–4259.
6. Ferretti, A., Prati, C., Rocca, F. (2001). Permanent scatterers in SAR interferometry. *IEEE TGRS* 39(1), 8–20.
7. GeoNode Development Team (2025). GeoNode documentation.
8. Hogenson, K. et al. (2020). HyP3: a cloud-native infrastructure for SAR processing. Zenodo.
9. Holgate, S. J. et al. (2013). New data systems and products at the PSMSL. *J. Coastal Research* 29(3), 493–504.
10. Maghsoudi, Y. et al. (2022). Characterizing and correcting phase biases in short-term, multilooked interferograms. *RSE* 275, 113022.
11. Nicholls, R. J. et al. (2021). A global analysis of subsidence, relative sea-level change and coastal flood exposure. *Nature Climate Change* 11, 338–342.
12. Pooja, B. et al. (2021). Correspondence of PSInSAR monitoring and Settle3 modelling at Cochin International Airport. *Applied Geomatics* 13(4), 735–746.
13. Pronk, M. et al. (2024). DeltaDTM: a global coastal digital terrain model. *Scientific Data* 11, 273.
14. Shastri, A. et al. (2025). Variability in vertical land motion along the SW Indian coast. *Natural Hazards* 121(7), 8159–8178.
15. Torres, R. et al. (2012). GMES Sentinel-1 mission. *RSE* 120, 9–24.
16. Wu, P.-C., Wei, M., D'Hondt, S. (2022). Subsidence in coastal cities throughout the world observed by InSAR. *GRL* 49, e2022GL098477.
17. Yunjun, Z., Fattahi, H., Amelung, F. (2019). Small baseline InSAR time series analysis. *Computers & Geosciences* 133, 104331.
18. Zhu, Q. et al. (2026). Vertical land motion and human exposure across India's coastal regions. *GRL*, doi 10.1029/2025GL120539.
