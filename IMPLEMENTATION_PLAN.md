# Is Kochi Sinking? Implementation plan

**Goal:** measure ground subsidence across Kochi from 2017 to 2024 with Sentinel‑1 InSAR, find the low-lying areas that sink faster than local sea-level rise (1.75 mm/yr), and publish the results in a web and mobile portal built on GeoServer/GeoNode.

**Reference method:** Wu, Wei & D'Hondt (2022), *GRL*, "Subsidence in coastal cities throughout the world observed by InSAR". This plan simplifies it to SBAS with free cloud processing.

---

## Phase 0 · Setup (week 1)
| Task | Detail |
|---|---|
| Accounts | NASA **Earthdata** login (ASF data and HyP3). Optional: Copernicus CDS key for ERA5 atmospheric correction |
| Where to compute | **Preferred: ASF OpenSARLab** (MintPy preinstalled; data stays in the cloud, so only final maps come to the laptop). Fallback: a local conda/micromamba environment (~1.5 GB) |
| Python packages | asf_search, hyp3_sdk, mintpy, rasterio, geopandas, matplotlib |
| GIS | QGIS for checking and digitising; GeoNode + GeoServer on the Docker PC |
| Project folders | `data/` (raw), `hyp3/` (interferograms), `mintpy/` (time series), `outputs/` (GeoTIFF/GeoPackage), `web/`, `docs/` |

## Phase 1 · Study area and data selection (week 1)
1. **Area of interest:** Kochi Corporation + Fort Kochi/Mattancherry + Willingdon Island + Vypin + Ernakulam mainland, **plus Cochin International Airport** (for validation against Pooja et al. 2021).
2. **Search Sentinel‑1 IW SLC data** with asf_search. Pick **one track** (ascending or descending) with the most acquisitions for 2017–2024.
3. **Find the bursts** covering the area (burst IDs), so later products stay small.
4. **Choose dates:** about one every 24–36 days, with the dry season (Dec–May) favoured. Expect a gap: Sentinel‑1B failed in Dec 2021, so 2022–2024 has only Sentinel‑1A at 12-day revisit.
5. **Record:** a table of dates, track, bursts and perpendicular baselines.

**Output:** `acquisitions.csv` and an AOI polygon (GeoJSON).

## Phase 2 · Interferograms in the cloud (weeks 2–3)
1. **Design an SBAS network:** each date paired with its next 2–3 dates (12–48 days), plus **annual pairs** (same season, one year apart) to bridge the monsoon. That's about **200–250 pairs**.
2. **Submit to ASF HyP3** (`INSAR_ISCE_BURST`, or `INSAR_GAMMA` if bursts are not suitable):
   - multilooking of about 20 × 4 looks (~80 m) for a stable first run, 10 × 2 (~40 m) for a detailed run;
   - include coherence, incidence-angle and DEM layers, and apply the water mask.
3. **Check:** monthly HyP3 credit quota before submitting, then download or clip the products to the area of interest.

**Size:** about **5–10 GB** if downloaded locally. Close to zero on the laptop if the work runs on OpenSARLab.

## Phase 3 · Time series with MintPy (weeks 3–4)
1. `prep_hyp3` → load the stack (`smallbaselineApp.py` configuration file).
2. **Reference point:** a stable area on hard, higher ground away from the shore (east of the city), chosen where coherence is high. The paper used a 5 km circle in the same way when no GNSS station existed.
3. **Network cleanup:** drop pairs with very low average coherence; run unwrapping-error correction (bridging and phase closure).
4. **Corrections:**
   - **Atmosphere:** ERA5 (PyAPS) if a CDS key is available; otherwise the height-correlation method.
   - **Topographic residual** correction.
   - **Deramp:** linear, to remove long-wavelength orbital or atmospheric trends.
5. **Mask:** temporal coherence > 0.7.
6. **Outputs:** velocity (mm/yr) with its uncertainty, cumulative displacement since 2017, and the time series at every pixel.
7. **Line of sight to vertical:** vertical ≈ LOS ÷ cos(incidence), assuming mostly vertical motion, as the paper does.

**Output:** `velocity_vertical.tif`, `velocity_std.tif`, `cumulative_2017_2024.tif`, `timeseries.h5`.

## Phase 4 · Analysis (week 5)
| Step | Method | Output |
|---|---|---|
| Movement classes | Stable (\|v\| < 2), slow (2–5), moderate (5–10), fast (> 10 mm/yr) | Classified map |
| Low-lying land | DEM < 10 m (and < 5 m). Copernicus DEM is a surface model that includes buildings; prefer **FABDEM** (bare-earth) if licensing allows | Elevation mask |
| **Risk zones** | Below 10 m **and** sinking faster than **1.75 mm/yr** | Polygons + km² |
| By area / ward | Share of each ward's low-lying land at risk | Ranking table |
| Reclaimed land | Digitise Willingdon Island, Marine Drive and others from OSM, old maps and imagery; compare their rates with natural ground | Comparison chart |
| Hot spots (optional) | Getis-Ord Gi* on velocity, to show where sinking is significantly clustered | Hot-spot map |
| Groundwater (optional) | CGWB / India-WRIS well levels vs sinking | Correlation check |
| Point time series | Export the curves for points shown in the portal | `timeseries.json` / CSV |

## Phase 5 · Validation (week 5)
1. **Cochin airport:** compare our rates with Pooja et al. (2021): −21.8 to +23.6 mm/yr, mostly sinking.
2. **Regional check:** compare ranges with the Kerala-coast SBAS study (> 5 mm/yr; EGU 2024 abstract).
3. **Stable ground:** points on hard ground away from the coast should come out at about 0 ± 2 mm/yr.
4. **Internal checks:** velocity uncertainty map; compare the first and second halves of the period.
5. **Optional:** process a second track (ascending + descending) to separate vertical from east–west motion.
6. **Citizen reports:** do reported cracks and waterlogging fall in the sinking zones?
7. **Reporting rule:** rates under about 2 mm/yr are presented as "within uncertainty".

## Phase 6 · Web portal (weeks 6–7)
**Backend: GeoServer + GeoNode** (the Docker PC)

| Layer | Type | Style |
|---|---|---|
| Vertical velocity | COG raster | Diverging red (sinking) to blue (rising) |
| Measurement points | Points: velocity, cumulative, coherence, elevation, area, ID | Same colours |
| Risk zones | Polygons | Red dashed outline |
| Elevation < 10 m | Raster mask | Light blue |
| Reclaimed land, wards | Polygons | Outlines |
| Citizen reports | Points (from the mobile form) | Icon by problem type |

**Frontend:**
- **GeoNode Map + Dashboard + GeoStory**, for the course's GeoNode requirement.
- **A light custom page** (Leaflet or MapLibre) reading GeoServer **WMS/WFS**. It's needed for the mockup features GeoNode can't do on its own:
  - **click a point → sinking curve** (Chart.js reading `timeseries.json`);
  - **swipe 2017 ↔ 2024**;
  - **"my location"** lookup.

## Phase 7 · Mobile part (week 7)
1. **Reporting form** in **KoboToolbox** (free; Android app and web form): problem type (wall crack, tilting, waterlogging, road sinking), photo, GPS, date, notes.
2. **Sync:** pull reports through the Kobo API into a layer on GeoServer (every few hours, or manually for the demo).
3. **Mobile web map:** the custom page works on a phone. "My location" shows the local sinking rate and whether you're inside a risk zone (WMS GetFeatureInfo).
4. **Field test:** collect a few real reports, for example at Fort Kochi or Willingdon Island.

## Phase 8 · Documentation and presentation (week 8)
- Report: introduction, study area, data, method, results, validation, portal, limitations, references.
- Final slides, a 2–3 minute demo video of the portal, and a GitHub repository with notebooks and README.

---

## Deliverables
1. Jupyter notebooks: search → HyP3 → MintPy → analysis → exports
2. Velocity, cumulative, risk-zone and ranking outputs (GeoTIFF / GeoPackage / CSV)
3. GeoNode Map, Dashboard and GeoStory; GeoServer WMS/WFS services
4. Custom web page (desktop and phone) with click-for-history and "my location"
5. KoboToolbox reporting form, with reports live on the map
6. Report, slides and demo video

## Resources
| Item | Estimate |
|---|---|
| Downloads to the laptop | ~5–10 GB if processed locally; a few hundred MB if run on OpenSARLab |
| Disk space | ~20 GB local, if processed locally |
| Software environment | ~1.5 GB (conda + MintPy) if local |
| Cost | Free (ESA/ASF data, HyP3 credits, KoboToolbox, GeoNode) |

## Risks and fixes
| Risk | Fix |
|---|---|
| Monsoon clouds and humidity add atmospheric noise | ERA5 or height correction; favour dry-season pairs; annual pairs |
| Water and vegetation lose coherence | Mask on temporal coherence; results focus on buildings and roads |
| Sentinel‑1B gap after Dec 2021 | Longer pairs (24–36 days) for 2022–2024 |
| No GNSS station in Kochi | Stable reference area; validate with the airport study |
| Copernicus DEM includes buildings | Use FABDEM, or state the bias |
| HyP3 credit limit | Start with ~80 m looks and fewer pairs; refine later |
| 8 GB RAM laptop | Clip early; run MintPy on OpenSARLab |
| Ward boundary data hard to find | OSM / datameet; or analyse by named areas instead |
| GeoNode can't draw a chart on click | The light custom page handles it, reading GeoServer services |

## Week-by-week
| Week | Work | Milestone |
|---|---|---|
| 1 | Setup, data search, network design | Acquisition list approved |
| 2–3 | HyP3 interferograms | All pairs processed |
| 3–4 | MintPy time series | First velocity map |
| 5 | Analysis + validation | Risk zones and checks done |
| 6–7 | GeoServer/GeoNode, custom page, Kobo form | Working portal |
| 8 | Report, slides, demo | Submission |
