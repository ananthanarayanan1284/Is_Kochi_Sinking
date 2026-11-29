# Is Kochi Sinking? · Progress log

**Course:** Web and Mobile GIS (M5221254) · **Professor:** Radhakrishnan T · **Student:** Ananthanarayanan B (Reg. no. 253318)
**Goal:** measure ground subsidence in Kochi, 2017–2024, with Sentinel‑1 InSAR, find low-lying land sinking faster
than local sea-level rise (1.75 mm/yr), and publish the results on GeoNode/GeoServer.
**Deadline:** one week · **Processing:** entirely on ASF OpenSARLab · **Publishing:** GeoNode/GeoServer on the second PC (after processing)
**Last updated:** 2026-11-03 · **New device or new session?** Start with `README_HANDOFF.md`.

---

## 1. Status at a glance

| Step | Status | Notes |
|---|---|---|
| Topic approved / proposal slides | ✅ Done | 6-slide deck "Is Kochi Sinking?" + dashboard mockup PNG |
| Processing kit (config + notebooks) | ✅ Done | `kochi-subsidence_opensarlab.zip` |
| Notebook 01: search + submit HyP3 jobs | ✅ Done | 224 jobs submitted |
| HyP3 processing (cloud) | ✅ Done | **224 / 224 succeeded**, 0 failed |
| Notebook 02 §1: download | ✅ Done | 224 products |
| Notebook 02 §2: clip to one grid | ✅ Done | 387 × 313 pixels at 80 m |
| Notebook 02 §3: MintPy settings | ✅ Done | reference moved to (231, 179) |
| Notebook 02 §4: MintPy `load_data` → `modify_network` | ✅ Done | 224 interferograms loaded |
| Notebook 02 §4: MintPy from `reference_point` to `velocity` | ✅ Done | `Normal end of smallbaselineApp processing!` (1 min 50 s) |
| Notebook 02 §5: quality checks | ✅ Done | 60 % valid; reference area +1.2 mm/yr; no failed pairs |
| Notebook 03: analysis, validation, exports | ✅ Done (corrected run) | risk 41.2 km² measured / 56.4 km² estimated · airport 98 % sinking | vertical mm/yr, risk zones, ranking, airport check |
| **Part 1 complete** | ✅ Accepted 2026-10-19 | everything above; results in `outputs/` |
| Part 2 kit: `kochi_config_part2.py` + notebook 05 | ✅ Built | dry-season pairs only · box extended south · DeltaDTM ground heights · island unwrapping check · Part 1 vs Part 2 comparison · no ERA5, no new jobs |
| Part 2 run on OpenSARLab | ✅ First run done | 26 dates, 48 pairs, connected; south-west sinking −6 to −15 mm/yr; broad NE-red / SE-blue tilt suspected to be a deramp artefact (§4d) |
| Deramp test (notebook 06) | ✅ Done 2026-10-20 | tilt halved with the stable-area plane (B); B is best on every test → apply the fix (§4d) |
| Apply fix + re-run notebook 05 §G–H | ✅ Done 2026-10-20 | upland −1.46 / IQR 2.11 (matches test B) · high-confidence risk 34.2 km² measured / 46.9 estimated (§4e) |
| Progress deck updated (same 6-slide format) | ✅ Done 2026-10-20 | https://claude.ai/artifact/NvmCTgmW3xe4WFCndWKah9 · objective, data, method + checks, results (final map, time series), validation, next steps |
| Talk script + Q&A page | ✅ Done 2026-10-20 | https://claude.ai/artifact/2C1THVpVjNHXqgvAadbWeE |
| Notebook 07: GeoNode package | ✅ Run; package checked 2026-11-03 (§4l) | rasters, vectors, time layers, SLD styles, Kobo XLSForm, README, LAYERS.csv → `outputs_part2/kochi_geonode_package.zip` |
| Notebook 08: report figures | ✅ Fixed version re-run 2026-10-21 (`report/package_v2/`; first run kept in `report/package/`) | `report/report_package.zip` on the Mac, extracted to `report/package/`. Fig 06 panel 3 was blank (picked `timeseriesResidual_ramp.h5`) and Fig 04's title over-claimed; both fixed, plus a label offset in Fig 11 and the interferogram figures added as Fig 02b (§4f) |
| Professor's review (2026-10-27) | ⚠️ Not accepted yet | questioned the blue "rising" area and asked for strong validation (§4g) |
| Notebook 09: validation | ✅ Run 2026-10-27, outputs in `validation/` | blue matches noise (2.6 % vs 2.8 %); tide gauge −1.8 ± 3.6 vs InSAR −2.0 mm/yr at Willingdon; literature agrees (§4h). Deck v19 has a validation slide (7/9); talk script v5 |
| Notebook 10: validation study (new HyP3 jobs) | ✅ Run 2026-10-28 (OSM split optional) · headline now **25 km² confirmed** (34 single run) | A (56 new dates): sinking repeats (> 10: 74 % same class, median −12.2 both; areas r = 0.99), blue fades (11 %, +3.6 → +1.5); southern strip < 9.86 N disagrees. B (airport 2016–17): median −6.0 LOS, 80 % sinking, 94 % inside Pooja's range (§4j) |
| GeoNode/GeoServer publishing | ✅ Done 2026-11-03 | 18 layers, 2 maps, GeoStory, dashboard on GeoNode 5.1.0 (§4m) |
| KoboToolbox mobile form | ⬜ To do | needs the student's Kobo account; the link then goes into the GeoStory |
| Report | ⬜ After GeoNode | uses report_package.zip + GeoNode screenshots |

---

## 2. Workflow

```
Sentinel-1 bursts (ASF) ──► HyP3 INSAR_ISCE_MULTI_BURST (cloud, 224 pairs, 80 m)
      │                                   │
  Notebook 01                        Notebook 02
  search · track · dates ·           download · clip to one grid ·
  pair network · submit              MintPy SBAS (reference, inversion,
                                     troposphere, deramp, DEM error, velocity) · QC
                                          │
                                     Notebook 03
                                     LOS → vertical · classes · risk zones ·
                                     neighbourhood ranking · validation · exports
                                          │
                                     outputs/ (GeoTIFF, GeoPackage, CSV, JSON, figures)
                                          │
                                     GeoNode / GeoServer (second PC)

Part 2 (optional, Part 1 untouched):
  Notebook 05: coverage check (reuse the Part 1 HyP3 products, no new jobs) · keep dry-season pairs (Dec-Mar) ·
  clip to the extended box (data/clip_p2) · DeltaDTM tiles (data/deltadtm) · MintPy, same settings as Part 1
  (data/mintpy_p2/dry) · island unwrapping check · same analysis with DeltaDTM "below 10 m" ·
  Part 1 vs Part 2 comparison → outputs_part2/
```

---

## 3. Data and network (real Kochi data)

| Item | Value |
|---|---|
| Area of interest | lon 76.20–76.43, lat 9.90–10.18 (Kochi city, Fort Kochi, Willingdon Island, south Vypin, Ernakulam, Cochin airport) |
| Polarisation | VV |
| Tracks found | **165 descending**: 5 bursts, 242 complete dates (2017-01-10 → 2024-12-23) · 173 ascending: 6 bursts, only 3 complete dates |
| Track used | **165 descending** |
| Bursts | 353277 IW3 · 353278 IW2 · 353278 IW3 · 353279 IW2 · 353279 IW3 |
| Dates kept | **79** (one every ≥ 36 days; about 10 per year, 2017–2024) |
| Pairs | **224** = each date with its next 2 dates + yearly (~365 ± 24 days) pairs to bridge the monsoon |
| HyP3 job type | `INSAR_ISCE_MULTI_BURST`, looks 20×4 (~80 m), water mask applied |
| HyP3 credits | 8,000 available at the start of the month |
| Clipped grid | 387 rows × 313 columns, 80 m pixels (UTM zone 43N) |
| Software | MintPy 1.6.4, Python 3.11, conda env `~/.local/envs/kochi` (kernel "Python (kochi InSAR)") |

**Why these choices**
* **VV:** strongest, most stable radar echo from buildings and ground; the standard choice for InSAR deformation.
* **About 10 dates per year:** subsidence is slow (mm/yr), so roughly monthly sampling is enough. All 242 dates would need ~700 jobs (credits, time, storage).
  The fixed gap also keeps 2017–2021 (Sentinel‑1A + 1B) and 2022–2024 (1A only) evenly weighted.
* **Yearly pairs:** connect dry season to dry season across the monsoon so the network does not split.
* **80 m pixels:** fast and robust for a one-week project.

---

## 4. MintPy run so far

| Check | Result | Meaning |
|---|---|---|
| Interferograms loaded | 224 unwrapped phase, 224 coherence, 224 connected components | All products read correctly |
| Pixels unwrapped in **all** interferograms (`maskConnComp`) | **20.9 %** of the window | Low mainly because the window includes the Arabian Sea and backwaters (masked in every pair) plus vegetation |
| Weakest interferograms | 57.8–66.4 % unwrapped: all **yearly pairs** (e.g. 20171025_20181020, 20181020_20191102, 20170802_20180809, 20220508_20230515) | Expected: a year of vegetation change lowers coherence. **Kept** because they bridge the monsoon |
| Reference point | Kakkanad (10.0159 N, 76.3419 E) → moved to **row 231, col 179**, coherence **0.93**, 1.2 km from Kakkanad | Stable laterite upland, valid in all interferograms |

**MintPy results (2026-10-19)**

| Check | Result |
|---|---|
| Pixels inverted (not water, some valid data) | 96,075 of 121,131 (79.3 %) |
| Reliable pixels (temporal coherence ≥ 0.7, `maskTempCoh.h5`) | **73,264 (60.5 %)** |
| Tropospheric correction (height correlation) | average phase–elevation correlation 0.26 |
| Residual RMS | lowest on 2023-12-17 (2 mm); **no date** above 3 × median RMS |
| Time reference date | 2023-12-17 (MintPy choice; notebook 03 re-references to the first date) |
| Final time series | `timeseries_tropHgt_ramp_demErr.h5` (79 dates) |
| Velocity | `velocity.h5`, 86,636 pixels |
| Note | OpenSARLab server has 2 cores, so MintPy used 1 worker; still fast |

**Quality checks (notebook 02 §5)**

| Check | Result |
|---|---|
| Valid pixels (temporal coherence ≥ 0.7) | 60 % of the window (rest: sea, backwater, rivers) |
| Median LOS velocity around the reference | +1.20 mm/yr (within the ±2 mm/yr uncertainty) |
| Mean coherence per pair | short pairs (36–96 days) 0.42–0.70; yearly pairs 0.37–0.54; lowest 20171025_20181020, 20170802_20180809, 20181020_20191102 |

**First reading of the LOS velocity map** (red = away from the satellite ≈ sinking; pixel ↔ place approximate)
* Strongest sinking −8 to −10 mm/yr LOS: bottom-centre (rows ~340–387, cols ~95–130), ≈ Willingdon Island south / Thoppumpady.
* −3 to −6 mm/yr band: Fort Kochi, Mattancherry, Marine Drive (rows ~280–340, cols ~60–140).
* Red spots on the west strip (rows ~240–290, cols ~25–35): Vypin.
* Red at the bottom edge (rows ~365–387, cols ~150–180): ≈ Maradu / Kundannoor.
* Upland around Kakkanad ≈ 0 (stable reference).
* **Caution:** broad +3 to +5 mm/yr in the south-east (higher ground) is probably residual height-dependent
  atmosphere, not uplift. Read rates relative to nearby stable ground; treat broad ±3 mm/yr trends as uncertainty.
  Optional later fix: ERA5 (PyAPS) tropospheric correction.

**Current MintPy settings (`data/mintpy/kochi_sbas/kochi.cfg`)**
```
mintpy.load.processor = hyp3        (unw, corr, conncomp, dem, lv_theta, lv_phi, water_mask: *_clip.tif)
mintpy.reference.yx = 231,179
mintpy.network.coherenceBased = no
mintpy.unwrapError.method = no
mintpy.networkInversion.maskDataset = connectComponent
mintpy.troposphericDelay.method = height_correlation
mintpy.deramp = linear
mintpy.topographicResidual = yes
```

---

## 4b. Notebook 03 · first run (2026-10-19) and corrections

**First-run numbers (before corrections, do not report):** 73,263 valid points · classes: fast 0.6 %, moderate 1.4 %,
slow 5.3 %, stable 63.7 %, rising 29.0 % · "low-lying" 615.7 km² · risk 40.4 km² measured / 53.0 km² estimated ·
184 risk zones · ranking led by Kadavanthra (57.7 %), Ernakulam South (50.2 %), Thevara (40.0 %), Vypin south (19.1 %),
Willingdon Island (18.5 %), Fort Kochi (12.5 %) · airport −3.88 to +3.32 mm/yr (median −0.4, 70.5 % sinking) ·
upland > 30 m: 0 points · first/second-half r = 0.54 · median uncertainty 0.68 mm/yr.

| # | Problem found | Cause | Fix in notebook 03 |
|---|---|---|---|
| 6 | `KeyError: 2540604.27` in the figures cell; ranking chart labelled with numbers | `top.area` on a GeoDataFrame is the geometric area, not the `area` column | use `top["area"]` |
| 7 | Low-lying land = 616 km² (almost all land), Kakkanad 99.6 % "below 10 m", no pixel above 30 m | HyP3 DEM heights are above the WGS84 ellipsoid (**confirmed: water at −95 m**) | measure the offset from water pixels (should be ~0 m) and add it to all heights; printed in section 2 |
| 8 | Histogram centred at +1.1 mm/yr; 29 % "rising"; Kakkanad area +1.3 | MintPy referenced one pixel only | subtract the median of the whole Kakkanad circle (velocity and time series), as Wu et al. did with a 5 km circle |
| 9 | Map colour bar labelled "1e9" | ±1e9 class limits used for the plot | finite limits (−15 … +10) with extend arrows |

**Interpretation notes for the report**
* Airport: same direction as Pooja et al. (2021) (mostly sinking) but smaller extremes. 80 m pixels average out single
  structures (PS points), and the periods differ.
* Time series: ±15–20 mm date-to-date jumps are shared by all areas → atmosphere, not ground. Use the trend. The +90 mm spike
  at Thevara (~Aug 2021) is a single-date artefact.
* Broad positive south-east signal = likely residual height-dependent atmosphere → uncertainty, not uplift.

**Action:** upload the new `notebooks/03_analysis_export.ipynb` to OpenSARLab (replace the old one) and run all cells.

**Notebook 03 · corrected run (2026-10-19), current results**

| Item | Result |
|---|---|
| DEM datum | water median −95.0 m → heights were ellipsoidal; **+95.0 m added** · land 1/50/99 % now 1 / 9 / 45 m |
| Reference | Kakkanad circle: 1,088 pixels, median **+1.34 mm/yr removed** |
| Valid points | 73,263 (60 % of the window) |
| Classes | fast > 10 mm/yr **0.9 %** · moderate 5–10 **2.2 %** · slow 2–5 **15.1 %** · stable ±2 **73.7 %** · rising > 2 **8.1 %** |
| Low-lying land (< 10 m, DSM) | 343.5 km² |
| Risk area (< 10 m and sinking > 1.75 mm/yr) | **41.2 km² measured** (16 % of measured low-lying pixels) · **56.4 km² estimated** · 103 zones |
| Airport vs Pooja et al. (2021) | −5.22 to +1.98 mm/yr, median −1.74, **97.8 % sinking** → same direction ("mostly sinking"), smaller extremes (80 m averaging) |
| Upland (> 30 m) | 3,122 points, median **−2.9 mm/yr** (IQR 2.3) → not ≈ 0: DSM includes buildings/trees, plus residual atmosphere. **Treat area-wide differences up to ~±3 mm/yr as uncertain** |
| First vs second half | r = 0.54 |

**Reading the results:** clusters sinking > 5 mm/yr (fast + moderate, ~3 % of points) are well above the ~3 mm/yr noise and are
the most reliable findings. Copernicus GLO-30 is a surface model (buildings, trees), so "below 10 m" is approximate.

**Options offered (2026-10-19):** A) add a high-confidence risk class (< 10 m and sinking > 5 mm/yr), no downloads;
B) re-run MintPy with ERA5 tropospheric correction (needs a free Copernicus CDS account; ~1–2 h on OpenSARLab).

**Neighbourhood ranking (corrected run)**

| Area | Points | Median mm/yr | 10th pct mm/yr | % low-lying | % of low-lying land at risk |
|---|---|---|---|---|---|
| Kadavanthra | 385 | −3.47 | −6.79 | 96.4 | **85.0** |
| Ernakulam South | 482 | −3.10 | −5.79 | 88.8 | **78.2** |
| Fort Kochi | 359 | −2.25 | −3.21 | 49.2 | 64.9 |
| Thevara | 270 | −2.18 | −5.77 | 56.8 | 55.4 |
| Willingdon Island | 610 | −1.07 | −4.02 | 73.3 | 39.3 |
| Vypin (south) | 471 | −1.01 | −6.16 | 69.2 | 32.9 |
| Mattancherry | 233 | −0.99 | −2.24 | 59.7 | 21.8 |
| Marine Drive | 327 | −0.64 | −1.92 | 67.8 | 11.7 |
| Vyttila | 609 | −0.08 | −1.93 | 87.6 | 11.2 |
| Palarivattom | 492 | +0.87 | +0.10 | 75.6 | 0.5 |
| Edappally | 708 | +0.72 | −0.03 | 63.2 | 0.2 |
| Bolgatty / Mulavukad | 35 | +1.60 | +0.60 | 27.2 | 0.0 |
| Kakkanad (reference) | 1,088 | 0.00 | −1.53 | 24.5 | 0.0 |

**Key findings so far**
1. Sinking is concentrated on the soft, low-lying, partly reclaimed west coast and backwater islands; firm eastern ground is stable.
2. Strongest sinking (−10 to −15 mm/yr) lies **south of Willingdon Island / Fort Kochi: ≈ Thoppumpady, Palluruthy, Edakochi, Kumbalam
   (≈ 9.90–9.93 N)**. It is not covered by the ranking circles and it touches the box's southern edge (likely continues to Kumbalangi/Chellanam).
3. Relative sea-level rise = 1.75 + local sinking, e.g. Kadavanthra ≈ 5.2 mm/yr (≈ 3×).
4. Time-series spikes (Fort Kochi ≈ −70 mm ~May 2023; +37 mm ~Aug 2021 and ~Jul 2023) are single-date artefacts; use trends
   (Kadavanthra ≈ −34 mm over 8 years).
5. Broad blue south-east / orange north-east (~±3 mm/yr) is probably residual atmosphere (option B: ERA5).

**Context maps (notebook 03 §9):** `outputs/figures/map_ernakulam_district.png` (district + study box) and
`map_study_area_kochi.png` (satellite imagery + velocity + risk zones + 11 numbered places).

**Recommended next (option A):** add "Thoppumpady / Palluruthy" and "Edakochi / Kumbalam" to `PLACES`; add a
high-confidence risk class (< 10 m and sinking > 5 mm/yr); re-run notebook 03. Later options: B (ERA5), C (extend box south).

**Decision (2026-10-19):** Part 1 stops here as it is. Options A and C are combined into Part 2 (§4c).
Option B (ERA5) was dropped at the user's request.

---

## 4c. Part 2: dry season, box extended south, DeltaDTM (built 2026-10-20, not run yet)

**Goal: a more accurate result, not extra features.**

**Why:**
* **Noise:** Part 1's area-wide noise (~±3 mm/yr, upland check) is larger than the 1.75 mm/yr sea-level threshold. Most
  of that noise comes from monsoon water vapour, and the monsoon also costs signal (rain, wet soil, floods): only
  60 % of pixels were measured.
* **Elevation:** the "below 10 m" mask used the HyP3/Copernicus **surface** model. It includes rooftops and coconut
  canopy, so low-lying land is under-counted.
* **Box edge:** the strongest sinking (−10 to −15 mm/yr, Thoppumpady/Palluruthy/Edakochi) touched Part 1's southern edge.
* **Islands:** Vypin, Willingdon, Bolgatty and the Fort Kochi strip are separated from the mainland by water. Unwrapping
  can jump between them, which was never checked.

**User decisions (2026-10-19/20):**
* **No ERA5.** The expected gain is small: Kochi is flat, and the noise is turbulent water vapour that ERA5's ~30 km
  grid cannot resolve. The correction stays height_correlation.
* **No new HyP3 jobs.** Part 2 reuses the 224 Part 1 products.
* **No extras** (seasonal maps, probability classes). Only changes that improve accuracy.
* **Dry season only** and **DeltaDTM** were approved.

**Files:** `kochi_config_part2.py` (inherits Part 1 and changes only the items below) and `notebooks/05_part2_south.ipynb`.

| Setting | Part 1 | Part 2 |
|---|---|---|
| Pairs | all 224 (79 dates, all seasons) | only pairs with **both dates in Dec–Mar**, a subset of the 224 (estimated ~25 dates / ~40–80 pairs; the notebook prints the real count) |
| Box | 76.20–76.43 E, 9.90–10.18 N | 76.20–76.43 E, **9.78**–10.18 N (or as far south as the products reach) |
| "Below 10 m" | HyP3 DEM (surface model) + 95 m datum fix | **DeltaDTM v1.1** ground model (EGM2008 ≈ MSL), averaged per 80 m pixel; HyP3 DEM only as a fallback |
| Upland > 30 m check | HyP3 DEM | unchanged (HyP3 DEM), so the check stays comparable |
| MintPy settings | height_correlation, linear deramp, DEM error, connectComponent mask | identical (+ optional `bridging` if the island check fails) |
| Named areas | 13 | 17: + Thoppumpady / Palluruthy, Edakochi / Kumbalam, Kumbalangi, Chellanam |
| Risk classes | < 10 m and sinking > 1.75 mm/yr | same + high-confidence: < 10 m and sinking > 5 mm/yr |
| Folders | `data/hyp3/kochi_sbas` clips, `data/mintpy`, `outputs/` | `data/clip_p2`, `data/deltadtm`, `data/mintpy_p2/dry`, `outputs_part2/` |

**DeltaDTM access:**
* **Source:** 4TU.ResearchData, CC BY 4.0. It is published as continental zips; Asia.zip is 17.3 GB.
* **Download:** the notebook reads only the zip index (0.27 MB) and the two Kochi tiles with HTTP byte ranges:
  N09E076 (17.7 MB) and N10E076 (14.0 MB). Tiles are named by their south-west corner. It stops if the server
  refuses byte ranges.
* **Tested on the Mac, 2026-10-20 (code test only, no project processing):** the server returns 206 Partial Content.
  The index and the tile sizes above were read this way, and the tile format (float32, nodata −9999, WGS84 +
  EGM2008) was checked by extracting a 37 KB Antarctic tile.
* **Accuracy (paper):** MAE 0.45 m overall, about 0.6 m in built-up areas.

**Notebook 05 sections:**
* **A:** shows how far south the existing products reach, and whether each new named area is inside the data.
* **B:** selects the dry-season pairs.
  * Prints dates per season and the number of links between seasons.
  * Checks that the network is connected (union-find). If it is split, it stops and asks to widen `DRY_MONTHS`.
* **C:** clips the dry pairs into `data/clip_p2/`. Folders from an earlier selection are moved to `data/clip_p2_unused/`.
* **D:** downloads the DeltaDTM tiles (byte ranges).
* **E:** runs MintPy (4a/4b/4c).
* **F:** runs the QC and the island check.
  * The island check uses MintPy's `numTriNonzeroIntAmbiguity.h5` to give the % of triangles with an unwrapping jump,
    and the % of measured pixels, per named area, islands vs mainland. The map is saved as `qc_unwrapping_jumps.png`.
  * `FIX_UNWRAPPING = True` re-runs from `correct_unwrap_error` with `bridging` (connCompMinArea 150 px,
    bridgePtsRadius 10, linear ramp). This is untested on this data; use it only if the check flags the islands.
* **G:** the notebook 03 analysis with DeltaDTM "below 10 m".
  * `summary.json` also gives `low_km2_surface_model` and `risk_km2_measured_surface_model`, to show the
    elevation-model effect.
  * The points have `elev_m` (ground) and `surface_m`.
* **H:** compares Part 1 and Part 2 on:
  * dates/pairs and measured-pixel % in the Part 1 window;
  * upland median and IQR, halves r, residual RMS and velocity uncertainty;
  * the airport and the risk areas;
  * the elevation-model effect;
  * difference maps and the ranking.

**How to judge:** the dry-season result is more accurate if the upland moves closer to 0 with a smaller IQR, halves r
rises, the residual RMS drops and more pixels are measured. Present whichever version passes better.

---

## 4d. Part 2 first run (2026-10-20) and the deramp test

**Run results:**
* **Network:** 79 → **26 dry-season dates, 48 pairs**, connected. Dates per season are 2–4, and 22 pairs link one
  season to the next.
* **Coherence:** short pairs (36–80 days) 0.45–0.60; yearly pairs 0.38–0.48. No broken pairs.
* **Valid pixels:** 52 % of the (bigger) window.

**What the maps show:**
* **South-west:** Thoppumpady, Palluruthy, Edakochi/Kumbalam, the Fort Kochi strip and the south (Kumbalangi area) sink
  at **−6 to −15 mm/yr**.
  * The edges are sharp and follow the islands and the reclaimed land.
  * The same pattern appears in Part 1 (all seasons).
  * It is 2–5× the ~3 mm/yr noise.
  * **Verdict: real.**
* **North-east red and south-east blue:** a broad, smooth tilt, mostly −1.75 to −3 mm/yr in the north-east and +1.75 to
  +3 mm/yr in the south-east.
  * The two are mirror images, the pattern ignores land type, and it is inside the noise.
  * Part 1 showed the same pattern.
  * **Verdict: suspected artefact.** The many risk-zone outlines in the north-east exist mainly because the 1.75 mm/yr
    threshold is below the noise level.

**Suspected cause: deramp leak.**
* MintPy's `deramp = linear` fits a plane to each date over **all** reliable pixels, including the strongly sinking
  south-west.
* The sinking pulls the plane down in the south. Removing that plane therefore adds an artificial tilt: the north goes
  down and the south-east goes up, and the south-west sinking is weakened.
* The height-correlation correction is less likely to be the cause: it would turn all the high ground in the east red,
  but the south-east is blue.

**Notebook 06 (`06_deramp_test.ipynb`)** runs on the Part 2 results and changes nothing until section 4.
* **Versions:** in numpy it builds three velocity versions from `timeseries_tropHgt.h5`. All skip the DEM-error step,
  so they differ only in the plane:
  * **A:** plane fitted on all pixels;
  * **B:** plane fitted outside the south-west zone, box 76.20–76.32 E, 9.78–9.98 N;
  * **C:** no plane.
* **Sanity check:** version A is compared with MintPy's `velocity.h5`.
* **Region medians:** north-east (> 10.05 N, > 76.30 E), south-east (< 9.97 N, > 76.33 E), the south-west zone, and
  upland > 30 m.
* **Tilt:** SE − NE.
* **Verdict:**
  * **Artefact confirmed** if B's tilt is ≤ 50 % of A's and the south-west stays at least as negative.
  * **Partly an artefact** if B's tilt is ≤ 80 % of A's.
  * Otherwise **not the deramp**.
* **Outputs:** `outputs_part2/deramp_test.csv` and `fig_deramp_test.png`.
* **`APPLY_FIX = True`:**
  1. backs up `outputs_part2/` to `outputs_part2_before_ramp_fix/`, and the ramp, velocity and residual files to
     `mintpy_p2/dry/backup_ramp_all_pixels/`;
  2. sets `mintpy.deramp.maskFile = maskRampStable.h5`;
  3. re-runs `smallbaselineApp.py --start deramp`.

  Then re-run notebook 05: its first cell, then "G · Analysis" to the end.

**Test result (2026-10-20):**
* **Sanity check:** version A vs MintPy `velocity.h5` gives r = 0.999, median difference +0.15 mm/yr, so the numpy
  test reproduces MintPy.
* **Pixels per region:** north-east 27,220 · south-east 15,430 · south-west zone 11,296 · upland 4,795.

| Version (median, mm/yr) | North-east | South-east | South-west zone | Upland > 30 m | Tilt SE−NE | Upland IQR |
|---|---|---|---|---|---|---|
| A · plane on all pixels (Part 2 as run) | −1.10 | +1.58 | −2.34 | −1.82 | +2.68 | 2.45 |
| **B · plane outside the sinking zone** | **−0.13** | +1.25 | **−3.58** | **−1.41** | **+1.38** | **2.15** |
| C · no plane | +1.12 | −0.50 | −4.71 | −2.15 | −1.62 | 2.51 |

**Interpretation:**
* **A (all pixels) leaked the south-west sinking into a tilt.** It weakened the south-west by about 1.2 mm/yr and
  pushed the north-east down.
* **C (no plane) is not usable.** The raw data has a real long-wavelength ramp in the opposite direction, from
  atmosphere or orbit: the north-west shows an implausible +5 mm/yr. So a plane does need to be removed, but it must be
  fitted on stable ground.
* **B is the best on every test:**
  * north-east ≈ 0;
  * the smallest tilt;
  * the upland median closest to 0;
  * the smallest upland spread.
* **B's south-west sinking is stronger than A's**, as the leak hypothesis predicts.
* **The leftover south-east +1.25 mm/yr is below the 1.75 threshold and within the noise.** Report it as such and don't
  tune further (no quadratic plane), to avoid fitting the picture to expectations.
* The verdict printed "PARTLY" only because the tilt fell to 51 % of A's, just above the 50 % rule.

**Decision: apply B** (`APPLY_FIX = True`), then re-run notebook 05 from its first cell and from G to the end. Note that
Part 1 used the same all-pixel plane, so it has the same leak. Part 2 with fix B is the version to present.

**What to say (deramp):**
* The robust result is the south-west sinking: −6 to −15 mm/yr in the core, stronger after the correction.
* Fitting the ramp on all pixels creates an artificial tilt, because the sinking area pulls the plane down. Fitting it
  on stable ground removes about half of the tilt and improves the stable-upland test.
* What remains (±1–1.5 mm/yr) is within the uncertainty.

---

## 4e. Part 2 final results (dry season + stable-area deramp + DeltaDTM), 2026-10-20

**This is the version to present.** Part 1 serves as the cross-check.

**Heights and grid:**
* **HyP3 DEM:** water median −95 m, so +95 m was added. Land 1/50/99 % = 0 / 8 / 44 m.
* **DeltaDTM:** 2 tiles covering 100 % of land pixels. The surface model is a median 5.2 m above it, from rooftops and trees.
* **Reference area:** 1,096 pixels, median −0.03 mm/yr removed.
* **Valid pixels:** 90,255, 52 % of the window.

**Classes (share of valid pixels):**

| Class | Share |
|---|---|
| Fast sinking (> 10 mm/yr) | 1.4 % |
| Moderate (5–10) | 4.8 % |
| Slow (2–5) | 14.4 % |
| Stable | 71.6 % |
| Rising | 7.9 % |

**Risk areas:**

| Risk area | Measured | Estimated | Zones |
|---|---|---|---|
| Land below 10 m: DeltaDTM vs HyP3 surface model (Part 1 method) | 681.1 vs 453.2 km² | | |
| Risk (< 10 m, sinking > 1.75): 24 % of measured low-lying pixels | 116.7 km² | 160.1 km² | 388 |
| Risk with the surface model instead | 86.1 km² | | |
| **High-confidence (< 10 m, sinking > 5 mm/yr)** | **34.2 km²** | **46.9 km²** | 136 |

**Validation:**
* **Airport:** 1,233 points, −11.29 to +6.63 mm/yr, median −0.70, 73.6 % sinking. This falls within the published range
  of −21.83 to +23.61.
* **Upland > 30 m:** median −1.46 mm/yr, IQR 2.11, so noise σ ≈ 1.56 mm/yr.
* **Halves r = 0.32.** It is lower than Part 1 because each half has only ~13 dates.

**Part 1 vs Part 2:**

| Test | Part 1 | Part 2 |
|---|---|---|
| Dates / pairs | 79 / 224 | 26 / 48 |
| Measured pixels in the Part 1 window | 60.6 % | 67.2 % |
| Upland median | −2.90 | −1.46 |
| Upland IQR | 2.31 | 2.11 |
| Halves r | 0.542 | 0.321 |
| Residual RMS | 5.92 mm | 4.37 mm |
| Velocity uncertainty | 0.68 | 0.80 |
| Airport median | −1.74 | −0.70 |

* **Overlap:** r = 0.85, median difference −0.18, IQR 1.50 mm/yr.
* **Wins:** Part 2 is better on the upland median and IQR, the RMS and the measured pixels. Part 1 is better on halves
  r and velocity uncertainty, as expected with 3× more dates.

**Ranking (Part 2 median mm/yr · % of low land at risk · % high-confidence · Part 1 median):**

| Area | Part 2 median | % at risk | % high-confidence | Part 1 median |
|---|---|---|---|---|
| Edakochi / Kumbalam | −11.14 | 98.1 | 92.1 | – |
| Kumbalangi | −7.07 | 92.9 | 75.3 | – |
| Thoppumpady / Palluruthy (p10 −9.22) | −3.69 | 98.2 | 28.6 | – |
| Kadavanthra | −3.99 | 92.8 | 28.2 | −3.47 |
| Ernakulam South | −3.57 | 82.5 | 20.0 | −3.10 |
| Fort Kochi | −3.11 | 89.1 | 2.9 | −2.25 |
| Vypin (south) | −2.65 | 69.7 | 23.1 | −1.01 |
| Thevara | −2.73 | 60.9 | 17.2 | −2.18 |
| Willingdon Island | −2.23 | 59.4 | 11.8 | −1.07 |
| Mattancherry | −2.17 | 65.4 | 0.9 | −0.99 |
| Marine Drive | −1.16 | 27.6 | 0.0 | −0.64 |
| Vyttila | −0.60 | 20.8 | 1.6 | −0.08 |
| Bolgatty / Mulavukad | −0.03 | 9.9 | 0.0 | +1.60 |
| Palarivattom | 0.00 | 2.2 | 0.0 | +0.87 |
| Edappally | −0.09 | 1.6 | 0.0 | +0.72 |
| Kakkanad (reference) | 0.00 | 0.5 | 0.0 | 0.00 |
| Chellanam | no valid points | – | – | – |

**Interpretation for the presentation:**
* **Robust** (the same in both versions and well above the noise):
  * Edakochi/Kumbalam (−11);
  * Kumbalangi (−7);
  * Thoppumpady/Palluruthy (core faster than −9);
  * the city centre at Kadavanthra / Ernakulam South (−3.5 to −4 in both);
  * stable: Palarivattom, Edappally, Kakkanad.
* **Slow sinking, rate uncertain by ±1–1.6 mm/yr:** Fort Kochi, Willingdon, Mattancherry, Vypin and Thevara. Report
  these as "about 2–3 mm/yr".
* **Not robust: the 388 zones and 116.7 km².** The 1.75 mm/yr threshold is inside the noise (σ ≈ 1.56 mm/yr). Many
  small outlines in the north and north-east are chance crossings; the 7.9 % "rising" share shows how much noise can
  cross a ±2 mm/yr threshold. Use 116.7/160 km² only as an upper bound.
* **Headline:** **34 km² measured (~47 km² estimated)** of land below 10 m sinks faster than 5 mm/yr, which is
  **3–6× local sea-level rise**. Uncertainty is about ±1.5 mm/yr per pixel, plus a possible ~1.5 mm/yr regional bias.
* **Chellanam:** no reliable measurement (coconut canopy, coastal change).

**Open check:** DeltaDTM gives Kakkanad 73 % below 10 m, which seems high for laterite upland (it can over-remove under
dense trees). Spot-check a few places against Google Earth or topographic-sheet heights before quoting 681 km². Until
then, quote "about 450–680 km² depending on the elevation model".

---

## 4f. Report package, first run (2026-10-21)

From `report/package/report_figures/report_numbers.json`:

**Data and processing:**
* **Grid:** 553 × 312 pixels at 80 m, EPSG:32643; 90,255 measured pixels (52.3 %).
* **Track:** descending, path 165.
* **HyP3 settings:** 20 × 4 looks, Goldstein filter 0.5, GLO-30 DEM, snaphu_mcf, speckle filter on, water mask on.
* **Example pair:** 20231217_20240122 (36 days, mean coherence 0.596, perpendicular baseline 72.9 m).
* **Long pair:** 20200113_20210125 (378 days, coherence 0.433).
* **Networks:**
  * all-season: 79 dates / 224 pairs, 2017-01-10 to 2024-12-23;
  * dry: 26 dates / 48 pairs, of which 26 are within a season and 22 link seasons.
* **Incidence angle:** 41.6–43.5°.

**Coherence:**
* Pair medians: all-season 0.526, dry 0.47; dry short pairs 0.52, dry yearly pairs 0.433.
* Fig 04 shows dry-season pairs are **not** more coherent than other pairs. Coherence depends on pair length. The
  dry-season benefit is lower atmospheric noise (residual RMS 5.92 → 4.37 mm).
* Caveat: the rise in measured pixels (60.6 → 67.2 %) may partly come from having fewer pairs, which makes the
  temporal-coherence test easier to pass.
* The talk script was corrected to match.

**Noise and classes:**
* **Noise:** σ = 1.56 mm/yr, detection limit ±3.0 mm/yr; median velocity uncertainty 0.80 mm/yr.
* **Classes** (% of measured pixels):

| Class | Share |
|---|---|
| Sinking > 10 mm/yr | 1.4 % |
| Sinking 5–10 | 4.8 % |
| Sinking 3–5 | 6.9 % |
| No significant movement | 84.3 % |
| Apparent rising > 3 | 2.6 % |

**Risk breakdown (km² measured):**

| Step | Area | Change |
|---|---|---|
| Part 1 | 41.2 | |
| + dry season, tilt fix, more pixels (same box, surface model) | 65.4 | +24.2 |
| + DeltaDTM | 88.9 | +23.5 |
| + box extended south | 116.7 | +27.8 |

Land below 10 m that is sinking faster than the 3 mm/yr detection limit: **69.5 km²**.

**DeltaDTM spot check** (ground vs surface median, % of land below 10 m):

| Area | Ground | Surface | Below 10 m |
|---|---|---|---|
| Kakkanad | 6.9 m | 17.0 m | 73.6 % |
| Edappally | 3.8 m | 9.0 m | 100 % |
| Palarivattom | 3.8 m | 8.0 m | 100 % |
| Fort Kochi | 1.6 m | 6.0 m | 100 % |
| Edakochi | 1.4 m | 6.0 m | 100 % |

The Kakkanad value is still to be checked in Google Earth.

**Island check:**
* 0 % of triangles with jumps in every area; measured share Fort Kochi 96 %, Willingdon 96 %, Mattancherry 96 %,
  Bolgatty 78 %, Vypin 61 %, Kumbalangi 78 %. Chellanam has no data.
* This is weak evidence, because the dry network has only **9 closed triangles**.

**Corrections, stage medians and IQR (mm/yr):**

| Stage | Median | IQR |
|---|---|---|
| Inversion | −0.14 | 2.72 |
| + height correlation | 0.17 | 3.05 |
| + tilt plane on stable ground | −0.19 | 2.33 |
| + DEM error (final) | −0.33 | 2.30 |

* Height correlation made the spread *grow*: in flat Kochi this correction does not help. Report it honestly.
* The tilt plane on stable ground gives the largest improvement.
* The tilt-plane values come from the re-run (package_v2); the first run's value was invalid because of the bug.

**Bugs fixed in notebook 08:**
1. Fig 06 stage 3 picked `timeseriesResidual_ramp.h5` (it sorts before `timeseries_tropHgt_ramp.h5`), so it now
   excludes "Residual".
2. Fig 04 title.
3. Fig 11 labels for Ernakulam South and Kadavanthra are offset.
4. The interferogram slide figures were added as Fig 02b.

**Deck (version 11):**
* 7 slides; a new "One interferogram, step by step" slide follows Method.
* Results now use Fig 11 (the significance map) and Fig 19; Method uses Fig 21 (clean).

**Talk script (version 2):**
* the dry-season wording is corrected;
* an interferogram paragraph is added;
* the breakdown and island-check results are filled in.

---

## 4g. Professor's review and the validation plan (2026-10-27)

**Feedback:**
* "The output hasn't worked": he saw blue (upward) areas.
* "100 % validation is required."

**Honest position:**
* No InSAR study is ever "100 % validated".
* The standard is agreement with independent measurements within a stated uncertainty.
* There is no open GNSS station in Kochi, so we use every independent source that exists.

**Independent evidence found (2026-10-27):**
1. **Pooja et al. 2021** (*Applied Geomatics*), Cochin airport, PS-InSAR:
   * Their result: −21.83 to +23.61 mm/yr, mostly sinking.
   * Ours at the airport: −11.3 to +6.6 mm/yr, 74 % sinking.
   * The full text (dates, orbit) is paywalled. DUK library access would allow a date-matched comparison.
2. **Shastri, Sreejith, Agrawal & Chaudhary 2025** (*Natural Hazards*, doi 10.1007/s11069-024-07102-1):
   * Their result: Kochi mainly sinking, −5 to −25 mm/yr, correlated with groundwater depletion.
   * Ours: hotspots −5 to −18 mm/yr (Edakochi fastest tenth −17.8).
3. **Kochi PS-InSAR study 2026** (ScienceDirect S2590061726001894):
   * Their data: 251 Sentinel-1 scenes, 2016–2024.
   * Their result: up to −15 mm/yr along the line of sight and up to 120 mm cumulative; altimetry vs tide gauge r = 0.8.
   * Comparable to ours, computed in notebook 09.
4. **Zhu et al. 2026** (*GRL*, doi 10.1029/2025GL120539, URI, with P.-C. Wu):
   * Their data: Sentinel-1 2016–2024, India's coast.
   * Kochi is named a subsidence hotspot.
   * No public data found.
5. **Cochin tide gauge** (PSMSL 438, Willingdon Island, 9.9667 N 76.2667 E, 1939–2023, 86 % complete):
   * Land motion = trend(altimetry − tide gauge) gives a measurement without InSAR.
   * Altimetry comes from CMEMS DUACS L4 0.125° (free Copernicus Marine account).

**Correction:** the deck (problem slide, v18) and the talk script (v3) no longer say "no city-scale study found". The
novelty claimed is now the open, interactive neighbourhood map.

**The blue area: the answer now**
* Observed: 2.6 % of measured pixels are above +3 mm/yr.
* Expected from pure noise (σ 1.56 mm/yr): 2.72 % beyond +3 mm/yr. The blue matches noise.
* Sinking beyond −3 mm/yr: 13.1 % observed vs 2.7 % expected, so about 10 % of pixels are a real signal.
* The SE blue also sits where the deramp test left a +1.25 mm/yr residual tilt.

**Notebook 09 (`09_validation.ipynb`) tests this properly:**
* **A · blue-region tests, per class:**
  * noise expectation;
  * first-half vs second-half median and % same direction (50 % = coin flip);
  * straight-line R²;
  * the share if stable upland is set as zero;
  * a 4-panel figure.
* **B · tide gauge:**
  * PSMSL monthly RLR, 2017–2023, flags = 0;
  * CMEMS SLA within 50 km, monthly;
  * trend of the difference with annual and semi-annual terms and an AR(1)-corrected error;
  * compared with InSAR within 500 m of the gauge (2017–2023 fit).
* **C · airport:** vertical and LOS; 2017–2024 and 2017–2019.
* **D · literature table.**
* **E · summary JSON and zip.**

**Optional, strongest remaining check:** an independent ascending-track run, which needs new HyP3 jobs. The user had
said no new submissions, so this must be asked before doing it.

**Note:** the session scratchpad was cleared on 2026-10-27, so the notebook builders for 05–08 are gone. Edit those
.ipynb files directly. The nb09 builder and nbtools were recreated.

---

## 4h. Notebook 09 results (run 2026-10-27, files in `validation/`)

**A · Blue-region tests** (`blue_region_tests.csv`, `fig_blue_region_tests.png`). σ 1.56, DL ±3, expected noise tail 2.76 %.

| Class | Share % | 1st half | 2nd half | Same direction % | Median R² | Share if upland = 0 % |
|---|---|---|---|---|---|---|
| sinking > 10 | 1.4 | −8.58 | −14.53 | 99.2 | 0.88 | 0.9 |
| sinking 5–10 | 4.8 | −3.72 | −8.69 | 89.8 | 0.66 | 3.0 |
| sinking 3–5 | 6.9 | −1.59 | −5.95 | 72.5 | 0.45 | 3.7 |
| not significant | 84.3 | +1.93 | −2.65 | 24.8 | 0.06 | 80.2 |
| apparent rising > 3 | 2.6 | +7.25 | −0.79 | 35.1 | 0.35 | 12.2 |

* The blue share (2.6 %) matches the noise expectation (2.8 %). Sinking below −3 is 13.1 %, about 4.7 × noise.
* **Shared shift between halves:** even "not significant" goes from +1.9 to −2.7 mm/yr, so the zero itself moves
  between halves. Same-direction % below 50 for small classes comes from this. Relative to that background
  (difference of class medians, approximate):
  * > 10: −10.5 then −11.9 (steady);
  * 5–10: −5.7 then −6.0;
  * 3–5: −3.5 then −3.3;
  * blue: +5.3 then +1.9 (not steady).
* The blue time series jumps on the same dates as the background (atmosphere). It sits mostly on the eastern
  higher ground.
* **Caveat:** with upland as zero (+1.46 shift), the blue would be 12.2 % and sinking < −3 would be 7.6 %. The zero is
  uncertain by about ±1.5 mm/yr. The tide gauge favours the Kakkanad zero (within 0.2 mm/yr) but cannot rule out
  the other.

**B · Tide gauge** (`fig_tide_gauge_validation.png`):
* Data: PSMSL 438, 76 months in 2017–2023.
* Trends:
  * gauge 11.12 ± 4.78 mm/yr;
  * altimetry 9.31 ± 2.99 mm/yr (high because of short-window variability, cancels in the difference);
  * vertical land motion = **−1.8 ± 3.6 mm/yr (1σ)**.
* InSAR within 500 m (82 pixels):
  * 2017–2023: **−1.96** (IQR −2.99 to −0.82);
  * 2017–2024: −3.43.
* Difference −0.16 mm/yr, which agrees within 2σ. A weak test (wide error) but fully independent of InSAR.

**C · Airport** (`airport_comparison.csv`, 1,233 pixels):
* 2017–2024 vertical: −11.3 / −0.7 / +6.6 (min / median / max), 73.6 % sinking.
* 2017–2024 LOS: −8.4 / −0.52 / +4.9.
* All inside Pooja et al. (−21.83 to +23.61). The published range is so wide that this is a weak test.
* **2017–2019 only:** median +3.56, 10.2 % sinking. That window has about 10 dates, too short, and shows the
  early-years shared upward shift. Don't use it as a comparison; it is answered in the talk-script Q&A.

**D · Literature** (`literature_comparison.csv`):
* Edakochi fastest tenth −13 LOS vs up to −15 (2026 PS-InSAR).
* 1 % of pixels below −67 mm cumulative LOS vs 120 mm.
* Hotspots −5 to −18 vs −5 to −25 (Shastri 2025).
* 34.19 km² of low land sinking > 5 mm/yr (Zhu 2026 hotspot).

**Presentation:**
* Deck v19:
  * new slide 7 "The blue is noise; the sinking holds up three ways", using the median time-series panel
    (asset `/_blob/79098f8481f3b65e81206728fe1a39b8`);
  * the impact slide's validation card was shortened;
  * footers now read x / 9.
* Talk script v5: step 7 rewritten; new Q&A on halves, upland zero, gauge error, the 9–11 mm/yr sea trend and the
  airport 2017–2019 window.

---

## 4i. Validation study with new HyP3 jobs (built 2026-10-27)

**Availability search** (asf_search, SLC, 2014-10 to 2025-03, at the airport, Kakkanad and Edakochi):

| Track | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Descending 165 | 11 | 24 | 29 | 29 | 36 | 32 | 31 | 28 | 31 | 29 | 8 |
| Ascending 173 | 0 | 0 | 0 | 2 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |

* **No ascending time series is possible.** That is also why every Kochi study uses descending 165.
* **Pooja et al. (2016–2017) must have used track 165**, the only track with images in that period.
* **83 dry-season dates exist in 2017–2024; Part 2 used 26.** Part 1 kept one date per 36 days, so the rest were never used.

**Notebook 10 (`10_validation_study.ipynb`).** Results are written to new folders only; Parts 1 and 2 are untouched.

* **A · Independent dates.**
  * Data: about 57 never-used dry-season dates on the same Part 1 bursts at 80 m.
  * Network: next 2 dates within the season plus about-1-year pairs, about 130 jobs.
  * Processing: the same MintPy settings as the final Part 2 run (stable-ground plane outside the SW box).
  * Compared with Part 2 on the same pixels:
    * pixel and named-area correlation;
    * class persistence vs chance (`A_class_persistence.csv`) and the confusion matrix;
    * a height test (blue share by height, to catch height-related atmosphere);
    * the noise per run from the spread of the difference.
  * Limit: it tests the atmosphere and noise, not the method; a systematic error would repeat in both runs.
* **B · Airport 2016–2017.**
  * Data: bursts around the airport and Kakkanad (falls back to the Part 1 bursts if they don't form a valid multi-burst set); one date every 24 days, about 28 dates; 40 m (10x2); about 75 jobs.
  * Processing: the plane is fitted outside a 2.5 km airport circle.
  * Outputs:
    * LOS statistics vs −21.83 to +23.61, also with the yearly cycle removed;
    * a buildings / runway / apron / open-ground split from OpenStreetMap (Overpass), since a 2025 review says Pooja found buildings sinking more than the runway;
    * a time series per surface type.
* **Safety:** flags `SUBMIT_A/B` and `DOWNLOAD_A/B` default to False; credits and sizes are printed first; nothing is submitted twice.
* The builder is at scratchpad `nb_build/nb10.py`. The logic was tested on a simulated 12-day calendar (54 new dates → 129 pairs, connected; B 31 dates → 75 pairs; burst-set rules OK).

### 4j. Notebook 10 results (run 2026-10-28, files in `validation_study_package/`)

**Run.**

| | Study A | Study B |
|---|---|---|
| HyP3 jobs | 137 (all succeeded) | 67 (all succeeded) |
| Credits | 685 (6,813 → 6,128) | |
| Download | 7.40 GB zipped | 5.82 GB zipped |
| Dates | 56 | 28 (2016-01-04 to 2017-12-24) |
| Grid | 553 × 312 at 80 m | 554 × 353 at 40 m |
| Reference | 1.2 km from Kakkanad, coherence 0.97 | 0.1 km from Kakkanad, coherence 0.93 |
| Pixels unwrapped in every pair | 26.9 % | 10.0 % (monsoon pairs included) |
| Height-correlated atmosphere | 0.26 | 0.05 |
| Tilt plane fitted on | 83,866 pixels | 73,443 pixels |
| Upland σ | **1.30 mm/yr** (Part 2: 1.56) | **2.98 mm/yr** |

**Study A: independent dates vs Part 2.** 85,924 pixels are measured in both runs (95 % of Part 2's).

* Pixels: r = 0.73; median difference +0.21 mm/yr; spread 1.17 mm/yr, which is about 0.83 mm/yr noise per run.
* Named areas: r = 0.99, all 16 within 0.8 mm/yr (Edakochi −11.08 / −11.75, Kumbalangi −7.09 / −6.66, Willingdon −2.21 / −2.17).

Class persistence:

| Part 2 class | Pixels | Same class in A | Chance | Same direction | Median Part 2 → A |
|---|---|---|---|---|---|
| sinking > 10 | 1,137 | **74.2 %** (57×) | 1.3 % | 96.1 % | −12.16 → **−12.21** |
| sinking 5–10 | 3,870 | 52.6 % | 3.4 % | 85.5 % | −6.54 → −5.67 |
| sinking 3–5 | 5,790 | 35.4 % | 4.7 % | 78.1 % | −3.78 → −2.68 |
| not significant | 73,254 | 96.2 % | 88.3 % | 69.2 % | −0.13 → +0.21 |
| apparent rising > 3 | 1,873 | **10.8 %** (4.6×) | 2.3 % | 84.0 % | +3.56 → **+1.50** |

* Confusion matrix: 87.8 % of the Part 2 blue pixels become "not significant" in A. Of the fastest sinking, 74.2 % stay > 10, 17.6 % move to 5–10 and 1.3 % turn blue.
* Height test: the blue share does **not** grow with height. It is 5.4 / 4.6 % at 0–5 m and ≤ 1.1 % above 20 m.
* Medians become more negative with height in both runs (50 m+: −2.9 / −3.8). This is the same upland-zero issue as in §4h.
* The notebook's auto-VERDICT said "sinking only partly repeats" because its 90 % same-direction rule was strict: sinking > 5 repeats at 88 %. Read the table instead.

**Interpretation of A.**

* The sinking is confirmed by independent images. The fastest class comes back at the same rate, with no regression to the mean.
* The blue mostly regresses. Only 11 % stays above +3; the median falls from 3.6 to 1.5, which is below the detection limit.
* About +1.5 mm/yr does repeat (84 % stay positive). But "not significant" pixels also keep their sign 69 % of the time, so small repeatable patterns of about 1 mm/yr exist everywhere.
* Both runs share the track, reference and processing, so this repeat cannot separate slight real movement from a common bias. Do not claim either.

**The southern strip disagrees.** Below about 9.86 N (south of Kumbalangi, x 76.28–76.37), Part 2 shows mild sinking (3–10) while A shows a blue patch.

* Treat the strip as uncertain. The tilt plane is extrapolated there (the SW exclusion box), and it lies at the edge of the window.
* Read from the figure; cell 7b quantifies it.
* Kumbalangi itself agrees.

**Study B: airport 2016–2017 vs Pooja et al. 2021.**

| Values at the airport (1.8 km circle) | Pixels | p5 | Median | p95 | Sinking | Inside −21.83…+23.61 |
|---|---|---|---|---|---|---|
| LOS 2016–2017, straight line | 710 | −21.05 | **−6.01** | +9.06 | **79.6 %** | **94.2 %** |
| LOS, yearly cycle removed | 710 | −21.22 | −5.89 | +8.99 | 79.3 % | 94.6 % |
| Vertical 2016–2017 | 710 | −28.42 | −8.11 | +12.24 | 79.4 % | 90.0 % |
| Vertical 2017–2024 (Part 2) | 1,233 | −3.41 | −0.70 | +1.81 | 73.6 % (< 0) | 100 % |

* This reproduces the published result for the same period: mostly sinking, within their range.
* Time series: about −15 to −17 mm during 2016, then roughly level from Oct 2016 to Dec 2017. This is consistent with the near-stable 2017–2024 result, so the two periods do not conflict. The cause is not known; settling of filled ground is a possibility only.
* Caveats:
  * σ is about 3 mm/yr (two years, monsoon dates included), so quote medians.
  * Only about 11 % of the airport circle is coherent (710 of about 6,360 pixels at 40 m), probably mostly paved or built surfaces.
  * The extremes (−47 / +70) are single noisy pixels.
  * The reference is about 16 km away.
* OpenStreetMap split failed: Overpass returned 406 (no User-Agent) and kumi returned 429. All 710 pixels were labelled "open ground", so `B_airport_surfaces.csv` is not a real split.
  * Fixed in the notebook: User-Agent header, a third mirror, and a pause between tries.
  * Rerun only that cell and section 9 if the buildings vs runway test is wanted.

**Cell 7b (added and run 2026-10-28).** It writes `A_headline_area_confirmed.csv` and the summary key `study_A.headline_area`.

The southern strip is confirmed as unreliable:

| Region | Pixels in both runs | Median difference (A − Part 2) | r |
|---|---|---|---|
| North of 9.86 N | 82,078 | +0.17 mm/yr | **0.82** |
| South of 9.86 N | 3,846 | **+4.10 mm/yr** | **0.01** |

Headline area (below 10 m, sinking > 5 mm/yr in Part 2):

| | km² |
|---|---|
| Headline (matches summary.json 34.19) | 34.2 |
| … in the southern strip | 4.7 |
| … also measured in study A | 30.9 |
| … confirmed, A < −5 | 21.2 |
| … confirmed, A < −3 (detection limit) | 24.9 |
| … same, outside the southern strip | **24.5** |
| … contradicted, A > +3 | 1.5 |

**New headline:** about 25 km² of land below 10 m is sinking faster than 5 mm/yr and is confirmed by an independent image set. 34 km² is the single-run value; 21 km² if both runs must exceed 5.
* The deck (v23) and talk script (v8) are changed: the portal tile, the webportal card, the validation aside, the "numbers by heart", the land-at-risk step and a new Q&A.
* The GeoNode layer `risk_zones_high_conf.gpkg` still shows the 34 km² single-run zones. A "confirmed" layer is not built (offered).

**Deck and talk script updated.**

* Deck v21, slide 7: Part 2 vs study A maps with a dashed southern-edge box, and 3 cards (study A, tide gauge, airport 2016–17).
* Slide 8: validation card and limits.
* Talk script v7: step 7, new Q&A (the +1.5 offset, the southern patch, the airport 2016 vs later, the airport extremes), and "Say this, not that".

**Final airport figure (2026-10-28):** `validation_study_package/fig_B_airport_final_2016_2017.png`, made on the Mac from
`B_velocity_los_2016_2017_mm_yr.tif` with `make_fig_B_airport_final.py` (plotting only, no reprocessing).
* Shows the corrected 2016–2017 map on satellite imagery, the histogram of the 710 airport pixels against Pooja et al.'s
  range, the 8 MintPy correction steps, and the numbers.
* Airport distribution (LOS mm/yr): full −47.1 to +69.8; middle 98 % −34.7 to +24.9; middle 90 % −21.1 to +9.1;
  middle 50 % −9.6 to −1.5; median −6.0. 33 pixels below −21.83, 8 above +23.61.
* Pooja et al.'s abstract gives the positive values no meaning ("swayed positively … the majority values were
  negative") and makes no uplift claim. LOS vs vertical and the sign convention are not stated in the abstract.

---

## 4k. Professor accepted the validation; GeoNode package updated (2026-11-02)

**Professor:** accepted the validation reply ("you have a solid reply, that's enough, continue with the project").

**Project title:** *Is Kochi Sinking? Mapping Coastal Land Subsidence with Sentinel-1 InSAR and an Open Web GIS Portal*.
The short and full descriptions are in the notebook 07 README (`PROJECT_TITLE`, `PROJECT_ABSTRACT`).

**Headline:** 25 km² (24.5 outside the southern strip) of land below 10 m sinking > 5 mm/yr, confirmed by the
independent re-measurement; 34.2 km² is the main run alone.

**Notebook 07 changes** (only additions; the existing layers are unchanged; a copy of the old version is in the
session scratchpad):
* **New section B2, validated layers** (each skipped if its notebook output is missing):
  * `kochi_risk_zones_confirmed`: below 10 m, Part 2 < −5 and study A < −3 mm/yr, north of 9.86° N. It uses the same
    rule as notebook 10, cell 7b, and prints the area for comparison (should be 24.5 km²). Fields: zone_id, area_km2,
    med_mm, p10_mm, med_chk (study A median), ground_m.
  * `kochi_uncertain_south`: the study area south of 9.86° N, "not claimed".
  * `kochi_validation_sites`: airport, tide gauge and Kakkanad circles, with the check result in the attributes.
  * Rasters `kochi_check_independent_mm_yr` (study A) and `kochi_airport_2016_2017_los_mm_yr` (study B).
* **New styles cell:** 5 SLDs for these layers.
* **README and LAYERS.csv:** the title and description, the map layer list, GeoStory chapters 3, 6 and 7 (the
  validation results are read from the notebook 09 and 10 JSON files), and the dashboard counter now use the
  confirmed zones.
* **Bug fixed:** the study-area box used `array_bounds` in the wrong order (`box(b[1], b[0], b[3], b[2])`), so it would
  have been drawn at lon 80, lat 5.7. It is now `box(*b)`. Notebooks 03 and 05 use `array_bounds` correctly. Notebook 07
  had never been run, so nothing wrong was published.
* **Tested** on the Mac, running the raster, vector, B2, style and README cells against stand-in inputs, with the real
  study A and B rasters and the notebook 09/10 JSON files: all layers are written, the styles parse, and the bounds are
  in Kochi.

**Inputs on OpenSARLab:** `outputs_part2/` (notebook 05), `outputs_part2/validation/` (notebook 09) and
`outputs_validation/` (notebook 10).

---

## 4l. Package checked on the GeoNode PC (2026-11-03)

**Setup:** the package is unpacked in `../geonode_package/`. This PC runs GeoNode 5.1.0 and GeoServer 2.28.5 in Docker at
http://localhost/. Nothing from the package has been uploaded yet, and the only dataset is an unrelated
`kerala_district_boundary`.

**Package check (read-only, no data files changed):**
* All 18 layers in `LAYERS.csv` have their data and style files. All SLDs parse, and their attributes exist in the data.
* All GeoTIFFs are EPSG:32643 with nodata set. All GeoPackages are EPSG:4326 and their geometry types match.
* `kochi_risk_zones_confirmed` adds up to **24.518 km²** (363 zones), matching the 24.5 headline.
* The named-area medians match §5 of the handoff.

**Problem found:** `obs_date` is text (`String`, 29 characters) in the time-layer `.zip` files and `DateTime` in the `.gpkg`
files. GeoNode 5.1 only offers date fields for time, so the `.zip` versions could not use the time slider. Fix: upload the
`.gpkg` versions. Notebook 07 and `LAYERS.csv` were not changed, so they still list the `.zip` files.

**Worth knowing:**
* `kochi_risk_zones_high_conf` polygons add up to 42.5 km², against 34.19 km² measured, because notebook 05 joins nearby
  pixels with a 3×3 closing. `kochi_risk_zones_all` adds up to 159.3 km², against 116.7 km² measured.
* Chellanam in `kochi_areas` has `risk_pct` and `hc_pct` of 0 with no measured points, so 0 there means no data.
* The `letsencrypt` container restarts constantly because `LETSENCRYPT_MODE` is disabled. This is expected on localhost.

**Added:** `../geonode_package/GEONODE_5.1_STEPS.md`, the exact steps for this version.

---

## 4m. Published on GeoNode (2026-11-03)

**Who did it:** Claude, because the student asked it to do everything and to say what it was doing. It worked as the admin user
from inside the Django container and did not read or use any password. The package data files were not changed.

**Published at http://localhost/ (all public):**

| Resource | ID |
|---|---|
| 18 datasets (7 rasters, 11 vectors from `.gpkg`), each with style, title, abstract and keywords | 2–19 |
| Main map, 8 layers | map 20 |
| Time slider map, `kochi_areas_time` | map 21 |
| 6 figures as documents | 22–27 |
| GeoStory, 9 sections | 28 |
| Dashboard: map, counter, chart, table | 29 |

**Checks passed, as an anonymous visitor:**
* GeoServer serves 363 confirmed zones, 24.518 km². The dashboard counter shows 24.5.
* Clicking Edakochi on the main map shows median −11.14 mm/yr and −91 mm total.
* Both time layers offer 26 dates, 2017-01-10 to 2024-12-23. Moving the Timeline to January 2017 sets every circle to zero.
* The chart and table follow the map view. Chellanam has no measured points, so it shows no circle or bar.

**Problems found and fixed:**
* **Styles reported success but were not applied.** GeoNode reads the style from `sld_file`, so all 18 were re-sent. Each was then
  checked against the style GeoServer actually holds, and by rendering sample layers.
* **Commas in titles became `_`.** Those titles now use " - ", so they differ slightly from `LAYERS.csv`.
* **Map clicks showed the study box or the class raster.** Those layers no longer answer clicks.
* **GeoStory page error.** A client bug hits any story that mixes images and maps. Each image now has an empty `layers` list.
* **Old thumbnails** were rebuilt after the styles were fixed.

**Differences from the package `README.md`:**
* A GeoStory can't carry the Timeline, so "Watch it happen" shows January 2017 (0), January 2021 (about −4 cm) and December 2024
  (about −9 cm) for Edakochi / Kumbalam, with a link to map 21.
* The dashboard chart stays alphabetical and blue, and the table keeps its field names. GeoNode 5.1 ignored the settings tried
  for these, so the table title carries a short key.

**Not done or not tested:**
* The KoboToolbox form needs the student's account. The GeoStory chapter "Report what you see" says its link will be added when
  the form goes live.
* The admin-only Time series settings screen was not captured, because the screenshots were taken as an anonymous visitor.
* The web pages were checked in Chrome only, not on a phone.

**Added:** `report/geonode_screenshots/` (11 images) and `publish_scripts/` (17 scripts).

---

## 4n. Focus area, year by year, and the 12-day question (2026-11-10)

**Student's request:** crop out the blue south and keep the strongest subsidence; show the change over the years in GeoNode; and
asked whether using only 12-day interferograms would be more accurate.

**Focus area, chosen from the data:** 76.20–76.33° E, 9.86–10.05° N.

| Region (measured pixels) | > 10 | 5–10 | 3–5 | Not significant | Apparent rising |
|---|---|---|---|---|---|
| South of 9.86° N (4,616) | 1.2 % | 15.3 % | 23.6 % | 55.2 % | 4.7 % |
| North of 9.86° N, east of 76.33° E (46,814) | 0.1 % | 0.9 % | 3.3 % | 92.5 % | 3.2 % |
| North of 9.86° N, west of 76.33° E (38,825) | 3.1 % | 8.3 % | 9.3 % | 77.8 % | 1.5 % |

* The box keeps 84.2 % of the pixels sinking > 5 mm/yr north of 9.86° N, and only 0.2 % of its pixels are apparent rising. With the
  east edge at 76.36° E the blue rises to 350 pixels.
* Confirmed zones inside the box: 23.862 of 24.518 km² (97.3 %), in 318 pieces. **The headline is unchanged.**

**Published:**
* 6 new layers (`kochi_focus_*`, ids 30–35), with verified styles and abstracts.
* Main map 20 now shows the focus area. The full-area layers stay in it, hidden, and the old view is kept as map 36.
* New map 37: year by year, opening at the 2024 season.
* The dashboard has a second counter (23.9 km²) and a year-by-year chart that follows the map view.
* GeoStory: the cover, "Where Kochi sinks" and "Land at risk" moved to the focus area; "Watch it happen" became "Year by year"
  (2017, 2019, 2022, 2024).
* Screenshots 12–17 added to `report/geonode_screenshots/`.

**Year by year:**
* **Source:** the 26-date point series (400 m grid, 802 cells in the box), averaged per dry season and relative to the 2017
  season.
* **Fastest tenth of cells:** 0 / −15 / −20 / −16 / −25 / −35 / −40 / −60 mm (2017–2024). Cells down more than 2 cm: 0 → 40 %.
* **Caution added on the layer, map, dashboard and story:** the drop looks steeper after 2021, but notebook 09 found the zero level
  of the whole area shifts between the two halves (stable ground +1.9 → −2.7 mm/yr), while the fastest class stays steady relative
  to its surroundings (−10.5 → −11.9). Do not claim acceleration.

**Timeline note:** Play stays disabled while the map is on the first season, so the map opens at 2024. Clicking a year or using the
step button works.

**Why the year-by-year layer was 400 m (student asked, 2026-11-10):**
* There is no scientific reason. Notebook 07 built `kochi_points_time` from one pixel in every 5 × 5 block
  (`tstep = ceil(sqrt(90,255 / 4,000)) = 5`), only to keep the file small. It is a sample, not an average.
* The full 80 m time series exists only on OpenSARLab.
* **Notebook 11 (`11_yearly_80m.ipynb`) was added.** It reuses notebook 07's code: the same time-series file, the same
  LOS-to-vertical conversion and the same Kakkanad zero. It writes one 80 m GeoTIFF per dry season and
  `outputs_part2/kochi_yearly_80m.zip` (about 2–5 MB).
* **Run on OpenSARLab (2026-11-10).** Output: `kochi_yearly_80m.zip` (2.9 MB), unpacked in
  `../geonode_package/focus/yearly_80m/`.
  * Source: `timeseries_tropHgt_ramp_demErr.h5`. All 90,255 measured pixels are present.
  * At the pixels the 400 m layer sampled, the values agree to 0.02 mm (median), with a maximum difference of 0.12 mm (rounding).
* **Focus area at 80 m, fastest tenth (mm) and share of the area down more than 2 cm:**

  | Season | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | Dec 2024 |
  |---|---|---|---|---|---|---|---|---|
  | Fastest tenth | −15.3 | −21.2 | −16.4 | −25.2 | −38.4 | −43.2 | −61.4 | −64.9 |
  | Down > 2 cm | 4.8 % | 10.8 % | 7.1 % | 13.9 % | 24.1 % | 23.8 % | 42.1 % | 45.7 % |

* **Published** `kochi_focus_yearly_80m` (dataset 38): one 80 m cell per measured pixel in the focus area (19,541 pixels × 9
  seasons = 175,869 cells, 43 MB). Its style was verified, time is on, and GeoServer draws a full frame in about 0.6 s.
  * It replaced the 400 m layer in map 37, the GeoStory "Year by year" chapter (text now uses the 80 m numbers) and the dashboard
    year chart.
  * The 400 m layer stays in the catalogue.
  * Screenshots 18–22 were added.
* **Middle years show some light-blue pixels** (for example 2021, median −0.1 mm). This is the roughly ±1 cm season-to-season noise,
  not rising ground.
* A smoothing of the 400 m values was tried and abandoned. Nothing from it was published.

**12-day interferograms: answer given, nothing submitted.**
* Expected to be **less** accurate, not more:
  1. Short-baseline-only networks carry a systematic "fading signal" bias. It is up to −6.5 mm/yr in a Sentinel-1 example (Ansari,
     De Zan & Parizzi), and larger over cropland and forest than over cities (Maghsoudi et al. 2022, *RSE*).
  2. A 12-day chain cannot cross the monsoon gap using dry-season images only, so it must use monsoon images. Part 1 vs Part 2
     already showed all-season data is noisier (upland −2.9 vs −1.46 mm/yr; RMS 5.92 vs 4.37 mm).
  3. A single chain has no closed triangles, so unwrapping errors can't be found, and one bad pair breaks the series.
* **Cost if the student still wants a test:** about 244 new HyP3 jobs, about 1,200 credits (5 per job, as in study A), about 13 GB
  to download, plus a MintPy run on OpenSARLab.
* **Decision:** the student's.

---

## 4o. GeoStory cleaned up (2026-11-13)

**Student's request:** remove the mobile form from the GeoStory, and remove the blue in "How sure are we" unless there is a clear
answer for it.

**Changes:**
* **Mobile-form chapter removed.** "Report what you see" (ch8) was deleted from the GeoStory, because the KoboToolbox form was never
  deployed. The sentence about it was also removed from the descriptions of maps 20 and 36. The form file
  (`geonode_package/kobo/kochi_ground_report.xlsx`) is kept.
* **Blue removed from "How sure are we".** The chapter now uses `kochi_focus_check_mm_yr` (dataset 39), the independent
  re-measurement cut to the focus area, with the focus box and the validation sites. The full-area layer `kochi_check_independent_mm_yr`
  stays in the catalogue.

**Answer for the blue, if asked:**
* **The southern strip (south of 9.86° N):** the two independent image sets disagree there (r = 0.01, median difference
  +4.1 mm/yr, against r = 0.82 elsewhere). It lies at the edge of the window, where the tilt plane is extrapolated, so nothing is
  claimed there.
* **The scattered blue pixels:** they are noise. 2.6 % of pixels show apparent rising, against 2.8 % expected from noise alone,
  and only 11 % of them come back in the independent images.

**Note:** the course is Web and Mobile GIS, and the project description in `README_HANDOFF.md` section 7 still promises a mobile
form. Either deploy it or change that description before the report.

**Added:** `publish_scripts/s24_story_cleanup.py` and screenshot 23.

---

## 4p. Click for details (2026-11-13)

**Student's request:** click anywhere on the map and see the subsidence value and all the details.

**Added:** `kochi_pixel_info` (dataset 40), with one invisible 80 m cell for each of the 90,255 measured pixels in the whole study
area. It was made from the published 80 m layers, with no reprocessing. The file is `geonode_package/pixel_info/kochi_pixel_info.gpkg`
(57.5 MB).

**The popup shows:**
* a one-line verdict;
* the nearest or containing named area, with latitude and longitude;
* the vertical rate ± uncertainty, the class and the total movement 2017–2024;
* the independent re-measurement;
* whether the pixel is land below 10 m and whether it is in a confirmed risk zone;
* the relative sea-level rise (1.75 + sinking);
* the dry-season values for 2018 to Dec 2024, with a small line chart on a fixed scale (+20 to −80 mm);
* a reliability note. South of 9.86° N it reads "not claimed"; for apparent rising it reads "noise"; for sinking it says
  "confirmed" or "not confirmed" by the independent images.

**Check:** 3,831 pixels lie in the confirmed zones, and 3,831 × 0.0064 km² = 24.5 km², matching the headline.

**Maps:** in maps 20, 36 and 37 this is now the only clickable layer, so a click always shows the pixel details. The popup also
works on the dataset's own page.

**One pixel per click:** GeoServer's default search radius returned up to 9 neighbouring pixels per click (80 m is only about 4
screen pixels at city zoom), and on water it could show a nearby land pixel instead of "no information". The click layer in maps 20,
36 and 37 now carries `params: {buffer: 1}`, so a click returns only the pixel under the cursor. Tested: 1 result on land and "no
information" on water (`publish_scripts/s27_click_one_pixel.py`).

**Popup design v2:** the student asked to improve the look without changing any information. Only the template changed; no data
and no wording.
* A class badge in the map-legend colours.
* Three headline tiles: the rate ± uncertainty, the total 2017–2024 and the independent check.
* A larger year-by-year chart, with a dot per season, year labels and gridlines from 0 to −80 mm, and the values aligned
  underneath.
* The risk rows grouped together.
* Applied to the dataset and to maps 20, 36 and 37, keeping the one-pixel click. Screenshot 26; `publish_scripts/s28_popup_design.py`.

**Added:** screenshots 24–25, and `publish_scripts/s25`–`s26`.

---

## 4q. If trends continue, and the dashboard charts (2026-11-13)

**Projection layer:** `kochi_projection_2050` (dataset 41). One circle per named area; Chellanam is left out because it has no
measured points.
* **Method:** relative sea-level rise = 1.75 mm/yr + the area's median land sinking, continued in a straight line from 2025 (5 years
  to 2030, 25 years to 2050). It uses the published area medians; nothing was re-processed.
* **Results by 2050:**

  | Area | Rise by 2050 | Times the sea |
  |---|---|---|
  | Edakochi / Kumbalam | 32.2 cm | 7.4× |
  | Kumbalangi | 22.1 cm | 5.0× |
  | Kadavanthra | 14.3 cm | |
  | Thoppumpady / Palluruthy | 13.6 cm | |
  | Ernakulam South | 13.3 cm | |
  | Fort Kochi | 12.1 cm | |
  | Stable areas | about 4.4–4.6 cm | 1× (the sea alone gives 4.4 cm) |

* **Caveat, on the layer, map, popup, story and dashboard:** this is a straight-line extension, not a forecast. The zero level is
  uncertain by ±1.5 mm/yr (about ±4 cm by 2050), and sea-level rise is accelerating worldwide, so the sea part is a low estimate.
* **Where it appears:**
  * Map 42, "If trends continue - Kochi 2030 and 2050", with circles labelled with the 2050 rise in cm and a click panel.
  * A new GeoStory chapter "If trends continue" (ch6b), after "Land at risk".
  * A new dashboard chart.
* **Labels:** circle labels were dropped at tile edges, so the layer is drawn as a single image in map 42 and the story.

**Dashboard chart look:**
* GeoNode 5.1 reads a bar's colour from `style.marker.color`, not `style.color`. That is why the earlier attempt left the bars blue.
* The ranking chart now uses the projection layer's `label` ("01 Edakochi / Kumbalam" … "16 Kakkanad"), so the bars run from most
  sinking to stable. The trace also has `sortBy: groupBy`.
* Colours: median chart #D6604D, year chart #B2182B, 2050 chart #8E0D1F.
* Checked in the browser: the colours are applied and the order starts 01 Edakochi, 02 Kumbalangi, 03 Kadavanthra. The table is
  unchanged; its rank column still ranks by % at risk.

**Files:** `geonode_package/projection/`; screenshots 27–29; `publish_scripts/s29`–`s33`.

---

## 4r. Final report written (2026-11-16)

**What:** `report/final_report/Kochi_Subsidence_Report_253318.docx`, with a PDF beside it. It runs to 25 pages: 7 front-matter
pages (title, certificate, declaration, acknowledgement, abstract, contents, lists) and 18 numbered pages.

**Layout:** it follows the Groundwater Depletion report (S2), with the same page setup, fonts, heading colours, captions, table
style and roman/arabic page numbers. The acknowledgement names Dr. Radhakrishnan T, then Aneesh Kumar R, as the student asked.

**Content:**
* 6 chapters, 14 figures and 8 tables.
* Two new figures, made from published outputs by `build/make_figs.py`: the year-by-year map at 80 m (2019, 2021, 2022, 2024)
  and the 2050 projection bars.
* Every number is taken from sections 4e–4q of this log.

**Choices made to fit 25 pages:**
* Chapters flow on without page breaks.
* Body line spacing is 1.3 instead of the template's 1.5.
* The processing-chain figure (fig12) was left out.

**References:** checked online.
* The Shastri et al. 2025 title, the Pooja et al. 2021 title and pages, and the Zhu et al. 2026 title were confirmed.
* The 2026 Kochi PS-InSAR article (ScienceDirect S2590061726001894) is not cited, because its authors and title could not be
  verified.

**Rebuild:** `node build/build.js out.docx`, then `build/word_finish.ps1` to update the table of contents and export the PDF.

**Year-by-year figure vs velocity map (student asked, 2026-11-16).** They look different because they use different scales, not
because they disagree. At the 19,541 focus pixels the 2024 panel against velocity × 6.96 years gives r = 0.99, with a median
difference of −1.1 mm. The year map's grey band is ±10 mm (±1.4 mm/yr over 7 years), while the velocity map's is ±3 mm/yr
(±21 mm), and the year map has no significance filter. So 33 % of the "no significant movement" pixels appear light or medium red
in 2024. Nothing was changed; the student accepted the explanation.

---

## 4s. Portal design file (2026-11-16)

**Student's request:** write a design file like a classmate's `Dashboard_Design.md` (Ernakulam flood project, kept unchanged in
this folder), and show the study area in it.

**Added:**
* `Kochi_Dashboard_Design.md`, which covers the study area, the pages, colours (from the SLDs), fonts, the click and projection
  popups, the map layers, the dashboard layout, the GeoStory sections, the Kobo form, spacing and practical details. Every value
  was taken from the publishing scripts and SLD files.
* `design/study_area.png`, made by `design/make_study_area_fig.py` from the published package only, with no web tiles. It has three
  parts:
  * the location in Ernakulam district;
  * the study area and focus area on the 80 m grid, coloured by movement class only inside the focus area;
  * a key to the 17 named areas.
* Study area in numbers: 76.20–76.43° E, 9.78–10.18° N (about 25 × 44 km); 90,255 measured pixels; focus area about
  14 × 21 km with 19,541 pixels.

**Kobo:** the student reports getting no alert. KoboToolbox has no built-in alert for new submissions (only REST Services webhooks),
and the portal is on localhost, so Kobo cannot push reports to it. The student then asked to see the reported locations, so a local
watcher was built.
* **GeoNode layer:** `kochi_ground_reports` (dataset 43). It is a point layer, empty until real reports arrive. It is styled purple
  by severity (severe `#6A1B9A`, moderate `#AB47BC`, minor `#E1BEE7`), so it never looks like the red and blue subsidence scale.
  * Its popup follows the click-popup design and shows "What the satellite measured here".
  * It is the top layer of map 20, drawn as a single image so new points show at once, with a click radius of 8 px.
  * Script: `publish_scripts/s34_ground_reports_publish.py`. Two seed points set the extent and were deleted straight after the
    upload.
* **`kobo_alerts/`:**
  * `KOBO_SETUP.bat` stores the student's API key, DPAPI-encrypted, in `%APPDATA%\KochiKobo`. It is never shown and never in
    the project.
  * `KOBO_WATCH.bat` polls the Kobo API every 2 minutes and shows a Windows notification for each new report.
  * It pipes `kobo_to_geonode.py` into the Django container, which looks up the 80 m pixel (`kochi_pixel_info`, or the nearest
    pixel within about 160 m) and inserts the report. The insert is skipped if the report is already there.
  * Text typed by residents is HTML-escaped.
* **Tested with two fake reports** (ids 900001 and 900002, in the scratchpad):
  * Satellite values: Edakochi −11.1 ± 0.7 mm/yr and Fort Kochi −2.4.
  * Time converted from UTC to IST; Malayalam kept; `<script>` stored as text.
  * The map popup was checked in the browser, and a second run found nothing new.
  * The test rows were then deleted, leaving 0 rows.
* **Not tested:** the live Kobo API call, because it needs the student's key.
* **Limit:** GeoNode 5.1 ignores `center`/`zoom`/`bbox` in map links (tested), so "Open the map" opens map 20 at its normal view.

**Dashboard 29: year-by-year map added (student chose option 3, 2026-11-16).**
* A dashboard has no Timeline, so a map widget fixed on the 2024 dry season was added: `kochi_focus_yearly_80m` with
  `time=2024-01-26`, the same date map 37 opens on. It is not clickable.
* Beside it is a text widget, "Watch it change year by year". It says what the map shows (fastest tenth about 6 cm; 42% down more
  than 2 cm) and gives a colour key in cm, the caution about acceleration, and a link to map 37 with the Timeline.
* The 2050 chart and the table moved down. All other widgets are unchanged, so there are now 9 widgets.
* Backup of the dashboard before the change: `publish_scripts/backup_dashboard29_before_s35.json`.
* Script: `publish_scripts/s35_dashboard_year_map.py`.
* Checked in the browser; screenshot `report/geonode_screenshots/30_dashboard_with_year_map.png`.

**One result per click, at every zoom (student reported 1, 2 or 4 results on map 37, 2026-11-16).**
* **Cause:** `buffer: 1` (from §4p) searches one screen pixel around the click. Zoomed out (zoom 12 is about 38 m per screen pixel),
  an 80 m pixel is only about 2 screen pixels wide, so a click on a border touched 2 cells and a click on a corner up to 4.
* **Reproduced** at a real pixel corner in Edakochi: 3 results (−12, −10.5 and −15.3 mm/yr). With `feature_count=1` there is 1
  result.
* **Fix:** the click layer `kochi_pixel_info` in maps 20, 36 and 37 now has `params: {buffer: 1, feature_count: 1}`. No data, popup
  or style was changed.
* **Checked in the browser:** map 37 sends `FEATURE_COUNT=1 BUFFER=1` and shows one pixel panel.
* Script: `publish_scripts/s36_click_feature_count.py`.
* On map 20, a click on a resident-report dot still gives 2 results on purpose: the report and the pixel under it.

---

## 4t. Report completed, and the final presentation (2026-11-17)

**Report brought up to date.** The previous version is kept in `report/final_report/older/`.
* **What changed:**
  * the abstract (mobile reporting) and keywords (KoboToolbox);
  * objective 5, now "Web and mobile GIS";
  * a KoboToolbox row in the software table;
  * §3.7, renamed "Validation Design, Web GIS Portal and Mobile Reporting": a new paragraph on the form and the watcher, plus the
    one-result click;
  * §4.7: the dashboard year map and resident reports, with Table 8 shortened to one line per row;
  * Figure 13 is now the upper part of the current dashboard (`build/img/fig_dashboard_top.png`);
  * the limitations and future-work bullets on the mobile form;
  * the key-findings introduction shortened, and two overlapping bullets merged.
* **Unchanged:** every result number.
* **Checks:** still 25 pages, all figure references match their captions, and the table of contents was updated by Word.
* The university logo is now also in `build/img/`, so `build.js` runs from the project folder.

**Final presentation:** `presentation/Kochi_Subsidence_Final_Presentation_253318.pptx`, with a PDF beside it.
* **Size and content:** 13 slides, about 12 minutes, with speaker notes and times on every slide. Slides 3–7 and 10 cover the method:
  * data and network;
  * interferograms (d = λΔφ/4π, HyP3 settings);
  * the SBAS time series and corrections;
  * line of sight to vertical, and significance;
  * validation.
* **Interactive parts:**
  * step cards link to their slides, and a "Workflow" button links back;
  * slide 3 builds in 5 clicks and slide 10 in 3;
  * every slide fades in;
  * an animated GIF of the dry seasons at 80 m;
  * native PowerPoint charts (year-by-year bars, a validation scatter of 15 named areas, r = 0.99);
  * five buttons open the live GeoNode pages.
* **New figures** are made only from the package by `presentation/build/make_ppt_figs.py`:
  * the location map;
  * a focus-area results map with confirmed zones;
  * the GIF;
  * a map silhouette for the title slide.
* **Rebuild:** steps in `presentation/README.md`.
* **Checked:** it passes the pptx validator. All 13 slides were rendered and inspected in PowerPoint, and the transitions, click
  builds and hyperlinks were confirmed through PowerPoint itself.

## 4u. New standalone dashboard "Kochi Ground Watch" and an instant phone report page (2026-11-19)

**Why:** the student wanted a modern, interactive dashboard that does not use GeoNode or GeoServer.

**Where:** `dashboard_v2/`. Start it with `START_DASHBOARD.bat`; details are in `dashboard_v2/README.md`. The GeoNode portal,
the report and the slides are unchanged.

**Data:**
* `build/make_data.py` packs `pixel_info` (85,639 pixels north of 9.86° N; the 4,616 south of it are dropped).
* It adds DeltaDTM heights from notebook 12 (`geonode_package/impact/`) on the same 80 m grid, which gives 19,541
  focus-area pixels with a height.
* The popup texts are carried over verbatim.
* Self-checks:
  * 50 random pixels decode exactly;
  * the dashboard's 2050 maths reproduces notebook 12 (focus area within 1 m of sea level: 11.47 now, 19.40 against 19.42
    km² with sea and sinking).

**Features:**
* **Map:** MapLibre GL with deck.gl 80 m columns; the focus area bright, the rest dimmed, the south not drawn.
* **One timeline:**
  * Measured: dry seasons 2017 → 2024-25, with play;
  * Projection: 2025 → 10,000, as straight-line arithmetic with a sea-rate slider and a switch for the sinking.
* **Hover and click:**
  * the hover tooltip;
  * the click drawer, with a season chart and its trend, and "year this ground reaches the sea level" with sinking and with
    the sea alone.
* **Compare and download:** compare two pixels, and download CSV.
* **Display options:** 3D extrusion, satellite, light/dark, and an offline basemap fallback (tested with the tile servers
  blocked).

**Example (the Edakochi pixel at 9.9127° N, 76.3051° E):**
* −16.6 mm/yr and 1.38 m ground;
* it reaches sea level in about 2100 with sinking, against about 2814 with the sea alone.

**Focus area at today's rates:**
* half of the measured land would be below that year's sea by about 2831 (2985 with the sea alone);
* in 2600: 50.4 km² against 11.7 km².

These are labelled as arithmetic, not a forecast.

**Phone reports:**
* `report.html` has the same questions as the Kobo form, no personal data, and requires consent.
* It is served by `server.py` (standard library only) over HTTPS on the Wi-Fi, using a self-signed certificate made with
  openssl.
* The server stores reports in `reports/reports.json`, attaches the satellite value of the nearest pixel (within 0.0015°), and
  pushes each report to open dashboards through server-sent events: a purple dot, a notice and a desktop alert.
* Only the dashboard's own files are served; certificates, scripts and stored data are not.

**Tested in headless Chrome:**
* load, hover, click, projection, 3D, compare, light theme, satellite;
* the live report path (POST → toast → drawer), the consent refusal, and the phone layouts;
* the HTTPS form sent from a phone-size screen.

The test reports were written to a scratch folder and deleted; the real `reports/` folder is empty.

---

## 5. Problems met and how they were fixed

| # | Where | Problem | Fix | In the notebooks now? |
|---|---|---|---|---|
| 1 | Nb 01 submit | `HyP3Error 400 Bad Request`: 224 jobs in one request; HyP3 accepts at most 200 | Submit in chunks of 100; skip a job name that already exists (no double charging); print the server's reason on failure | ✅ yes |
| 2 | Nb 02 start | `No module named 'osgeo'`: basic Python kernel has no GDAL (MintPy needs it too) | Created conda env `~/.local/envs/kochi` (mintpy, gdal, hyp3_sdk, asf_search, pyproj, rasterio, geopandas, scipy, ipykernel) and kernel "Python (kochi InSAR)" | n/a (one-time setup) |
| 3 | Nb 02 clip | `PROJ: proj_create_from_database … failed`, then `int(None)` for the EPSG code: the kernel starts without activating the env, so PROJ cannot find `proj.db` | New first cell sets `PROJ_DATA`/`PROJ_LIB` and puts the env's `bin` on `PATH`; EPSG read with a UTM-zone fallback | ✅ yes (nb 02 and 03) |
| 4 | MintPy `reference_point` | `input reference point is in masked OUT area defined by maskConnComp.h5`: Kakkanad pixel not unwrapped in every pair | Run MintPy in two parts; in between, pick the most coherent pixel valid in all pairs within 3 km of Kakkanad → (231, 179) | ✅ yes (§4a–4c) |
| 5 | MintPy inversion (prevention) | Failed-unwrapping areas of weaker pairs would be treated as data | `mintpy.networkInversion.maskDataset = connectComponent` (per pixel, use only pairs where it was unwrapped) | ✅ yes |

**Note:** fixes 3–5 were pasted by hand into the running OpenSARLab notebook. The local notebooks and the zip contain the
same fixes in their final form, so a fresh run from the zip needs no manual edits.

---

## 6. Next steps

1. ~~Finish MintPy~~ ✅ done.
2. ~~Notebook 02 §5 quality checks~~ ✅ done (60 % valid, reference +1.2 mm/yr).
   Before notebook 03: add the PROJ/PATH fix cell as its first code cell (the uploaded copy lacks it) or re-upload it.
3. **Notebook 03** (same kernel): vertical velocity, classes, risk zones (below 10 m and sinking > 1.75 mm/yr),
   neighbourhood ranking, validation (Cochin airport vs Pooja et al. 2021: −21.8 to +23.6 mm/yr; upland > 30 m ≈ 0;
   first-half vs second-half correlation), exports and figures.
4. ~~Notebook 03 corrected run~~ ✅ done. **Part 1 complete.**
5. **Part 2 (optional):** upload `kochi_config_part2.py` to `~/kochi-subsidence/` and `05_part2_south.ipynb`
   to `~/kochi-subsidence/notebooks/`; run A → H; compare with Part 1.
6. **Download `outputs/`** (and `outputs_part2/`) from OpenSARLab.
7. **GeoNode/GeoServer:** upload GeoTIFFs and GeoPackages, styles, Map, Dashboard, GeoStory (walkthrough later).
8. **Report and final slides.**

---

## 7. Deferred (add later, only when asked)

* **Getis-Ord Gi\* subsidence hotspots:** statistically significant clusters of fast sinking (90/95/99 %, FDR), hotspot polygons and ranking.
* **Timeline export:** neighbourhood movement per date as a time-enabled layer for the GeoNode timeline.
* **Projection "if current trends continue":** sinking by 2030/2050, relative sea-level rise = 1.75 + local rate, threshold-crossing years.
* **Custom web page and mobile reporting** (`later/web/`, `later/04_citizen_reports.ipynb`): click-for-history charts, "my location", KoboToolbox reports.

---

## 8. Files

| Path | What |
|---|---|
| `kochi_config.py` | all settings (area, dates, pairs, reference, thresholds, places, validation values) |
| `notebooks/01_search_submit.ipynb` | Day 1: search, track, dates, network, submit (chunked) |
| `notebooks/02_download_clip_mintpy.ipynb` | Days 2–3: env fix, download, clip, settings, MintPy in 3 parts, QC |
| `notebooks/03_analysis_export.ipynb` | Day 4: analysis, validation, exports, figures |
| `kochi_config_part2.py` | Part 2 settings (dry months, extended box, DeltaDTM source, 17 places, high-confidence threshold); imports Part 1 |
| `notebooks/05_part2_south.ipynb` | Part 2: coverage, dry-season network, clip, DeltaDTM, MintPy, island check, analysis, Part 1 vs Part 2 |
| `notebooks/06_deramp_test.ipynb` | Part 2 check: is the broad tilt a deramp artefact? Three versions, verdict, optional fix |
| `notebooks/07_geonode_package.ipynb` | GeoNode package (see the list below) → `outputs_part2/kochi_geonode_package.zip` |
| `notebooks/08_report_figures.ipynb` | methodology figures for every stage, island-check CSV, `report_numbers.json` → `outputs_part2/report_package.zip` |

**Notebook 07, the GeoNode package:**
* **Rasters:**
  * `kochi_movement_class` (5 significance classes, ±DL = 2σ grey);
  * velocity, uncertainty, cumulative (nodata −9999);
  * `kochi_land_below_10m` (DeltaDTM).
* **Vectors** (EPSG:4326, GPKG plus a zipped shapefile, field names ≤ 10 characters):
  * high-confidence zones and all zones, with median, p10 and ground height;
  * `kochi_areas` (rank, med_mm, risk_pct, hc_pct, med_p1, cum_end);
  * `kochi_points` (grid sample ≤ 8000, with significance class);
  * study area (Part 1 and Part 2 boxes);
  * Ernakulam district.
* **Time layers** (`obs_date`), enabled through GeoServer → Dimensions → Time:
  * `kochi_areas_time` (17 areas × dates);
  * `kochi_points_time` (≤ 4000 grid points × dates);
  * a wide CSV.
* **Styles:** 14 SLD 1.0 files, checked as valid XML.
* **Kobo:** XLSForm `kochi_ground_report.xlsx`. It collects no personal data, has a consent constraint, and section E2 converts the CSV export into a layer.
* **Docs:** `README.md` (upload, styles, map, time slider, GeoStory text, dashboard, Kobo) and `LAYERS.csv` (titles, abstracts, keywords).

**Notebook 08, the figures:**
* 01 network (bperp vs date, all-season vs dry)
* 02 one interferogram: amp → wrapped phase → coherence → unwrapped (cm) → conncomp
* 03 short vs one-year pair
* 04 coherence vs pair length
* 05 time-series snapshots
* 06 corrections step by step (inversion → tropo → plane → final)
* 07 coherence maps and mask
* 08 LOS → vertical
* 09 surface vs DeltaDTM, below 10 m, plus a spot check at 5 places
* 10 uncertainty, upland noise and airport
* 11 significance map
* 12 the whole chain in one strip
* 13–23: copies of the notebook 05 and 06 figures
| `kochi-subsidence_opensarlab.zip` | upload bundle (config + notebooks + README + plan) |
| `README.md` | OpenSARLab setup and run order |
| `IMPLEMENTATION_PLAN.md` | full plan and week schedule |
| `progress.md` | this log |
| `mockup/dashboard_mockup.png` | concept mockup shown to the professor (illustrative values) |
| `later/` | custom web page and citizen-report notebook (not part of this week) |

## 9. References
* Wu, P.-C., Wei, M., D'Hondt, S. (2022). Subsidence in coastal cities throughout the world observed by InSAR. *GRL* 49, e2022GL098477.
* Pooja et al. (2021). PSInSAR and Settle3 modelling at Cochin International Airport. *Applied Geomatics*.
* Raman & Ojha (2024). Kerala coastline SBAS subsidence. EGU24-1130 (abstract).
* Yunjun, Z., Fattahi, H., Amelung, F. (2019). Small baseline InSAR time series analysis: MintPy. *Computers & Geosciences* 133.
* Pronk, M. et al. (2024). DeltaDTM: A global coastal digital terrain model. *Scientific Data* 11, 273. doi:10.1038/s41597-024-03091-9 (data v1.1: doi:10.4121/21997565, CC BY 4.0)

## 4v · No blue on any movement map (2026-11-19)

**Student's request:** hide all land that is not sinking; no blue anywhere. Threshold chosen: hide ≥ 0 mm/yr.
* **Notebooks** (backup in `backup_before_no_blue_2026-11-19/`):
  * 02, 05, 08: velocity and time-series maps use `SINK`, the red half of RdBu, so 0 and above is left empty;
  * 03, 05: the class maps keep the sinking classes plus "stable" from −1.75 to 0;
  * 08: Fig 11 and Fig 12 step 6 hide ≥ 0. `report_numbers.json` class shares are unchanged.
  * 06, 09 and 10 are kept as they are, because they are validation evidence about the blue pixels.
  * The notebooks must be re-run on OpenSARLab to refresh their images.
* **GeoNode styles:** 15 SLDs no longer draw ≥ 0. The blue classes were removed; "stable" became 0 to −1.75 and "−10 to 10" became −10 to 0.
  * The class rasters drop class 5; the grey class 4 stays.
  * They were uploaded with `publish_scripts/s36_no_blue_styles.py`. All live styles match, and WMS renders have 0 blue pixels.
  * Notebook 07 was updated so it writes the same styles.
* **Not changed:**
  * blue that does not mean rising: land below 10 m, uncertainty, and below-sea in the 2050 projection;
  * charts and histograms;
  * report and slide figures;
  * `dashboard_v2` at first; it was then changed on the student's request. In `model.js` and `panels.js`, pixels above 0 mm (Since 2017) or at 0 mm/yr and above (Rate) are not drawn, and the legend says so. Headless test: 0 blue and 0 non-sinking pixels drawn, and no errors. Projection colours are unchanged.

## 4w · Satellite image check of the "below sea level" pixels (2026-11-19)

* **What was checked:** the 57 pixels whose DeltaDTM ground height is at or below 0 m. These are the blue pixels in the dashboard's Projection view in 2025.
  * 36 are in the focus area and 17 are at Kumbalangi, all north of 9.86° N. Their heights are −0.02 to −0.56 m.
* **Imagery:** Esri World Imagery from Vantor, taken 28 Jan 2026 at 0.34 m resolution.
* **Output:** `validation/below_sea_imagery/` holds the figure, `below_sea_pixels.json` and the script.
* **Result:** the Kumbalangi squares sit on water-filled ponds and bunded fish or prawn farms with trees, at the village's edge on the backwater. This fits ground at about sea level.
* **What it does and does not show:** it supports the height input of the projection. It does not show sinking rates: an optical image cannot see mm/yr.

## 4x · Final deck: no blue, plus a ground-check slide (2026-11-19)

* **Images swapped inside the deck:** the title map, interferogram strip, corrections strip, results map and year-by-year GIF. The new versions are in `figures_no_blue_2026-11-19/ppt/`.
  * The two strips were recoloured: values above 0 are white, and the colour bars run from the minimum to 0.
  * The other 3 maps were redrawn from `geonode_package` with `make_no_blue_figs.py`.
* **New slide 11, "Ground check":** it shows the Kumbalangi imagery of the at-or-below-0 m pixels and says it does not check the sinking rate.
* **Backups:** in `backup_before_no_blue_2026-11-19/`, one from before the swap and one from after it.
* **Not changed:**
  * the report, at the student's request;
  * the redrawn report maps, which are ready in `figures_no_blue_2026-11-19/report/`.
* **Update the same day:** the ground check moved onto slide 10 as card D, and the separate ground-check slide was removed. The deck has 13 slides again.
  * Slide 10 now has four cards, a smaller chart A, the **original** airport map and the Kumbalangi image.
  * The airport map is a crop of `fig_B_airport_final_2016_2017.png` with its colours unchanged, including the blue.
  * Validation figures keep their full range so they can be compared with Pooja et al. (2021), and the slide says so.
  * Script: `figures_no_blue_2026-11-19/update_slide10_validation.py`. Backup: `..._with_slide11.pptx`.
