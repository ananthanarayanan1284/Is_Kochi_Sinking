# Is Kochi Sinking?
**Mapping coastal land subsidence with Sentinel-1 InSAR and an open Web GIS portal**

*Ananthanarayanan B, Web and Mobile GIS (M5221254), Digital University Kerala, 2026*

The project measures vertical ground movement in Kochi from 2017 to 2024 with Sentinel-1 InSAR: an SBAS time series made
with ASF HyP3 and MintPy on OpenSARLab, at 80 m. It validates the result four ways and publishes it on GeoNode / GeoServer
and in a standalone interactive dashboard.

**Key results:**
* 90,255 measured pixels, with a detection limit of ±3 mm/yr (σ ≈ 1.56 mm/yr on stable ground).
* 13.1 % of measured pixels sink faster than 3 mm/yr. Edakochi / Kumbalam sinks −11.1 mm/yr and Kumbalangi −7.1 mm/yr.
* About 25 km² of land below 10 m sinks faster than 5 mm/yr, confirmed by an independent image set: about 3× the local
  sea-level rise.
* Validation:
  * an independent re-measurement (named areas r = 0.99);
  * Cochin airport 2016–17 against Pooja et al. 2021;
  * the tide gauge minus altimetry (−1.8 ± 3.6 against −2.0 mm/yr);
  * the literature.

| Start here | |
|---|---|
| [`PROJECT_A_TO_Z.md`](PROJECT_A_TO_Z.md) | the whole project: every step, equation and figure |
| [`DASHBOARD_V2_EXPLAINED.md`](DASHBOARD_V2_EXPLAINED.md) | the standalone dashboard (MapLibre + deck.gl) and phone report app |
| [`report/final_report/`](report/final_report/) | final report (PDF / DOCX) |
| [`presentation/`](presentation/) | final presentation |
| [`notebooks/`](notebooks/) | processing notebooks 01–12 (run on OpenSARLab) |
| [`dashboard_v2/`](dashboard_v2/) | run `START_DASHBOARD.bat`, then open http://127.0.0.1:8080/ |
| [`publish_scripts/`](publish_scripts/) | GeoNode publishing scripts |
| [`progress.md`](progress.md) | full project log with every number |

Large published data layers (the GeoNode package, about 126 MB) are not included in this repository.

---

## OpenSARLab processing kit

Sentinel‑1 InSAR (ASF HyP3 + MintPy SBAS) for ground subsidence in Kochi, 2017–2024.
Everything runs on **OpenSARLab**. At the end you download the `outputs/` folder and add it to GeoNode.

## What to upload to OpenSARLab
```
kochi-subsidence/
  kochi_config.py                    settings used by every notebook (area, dates, thresholds)
  notebooks/
    01_search_submit.ipynb           Day 1  · find Sentinel‑1 bursts, build the pair network, submit HyP3 jobs
    02_download_clip_mintpy.ipynb    Day 2–3 · download, clip, run MintPy, quality checks
    03_analysis_export.ipynb         Day 4  · vertical velocity, risk zones, ranking, validation, exports
  IMPLEMENTATION_PLAN.md             full plan
```
`later/` (custom web page, citizen-report notebook) is for after the course deadline; do not upload it now.

## Setup on OpenSARLab (once)
1. In JupyterLab, **Upload** `kochi-subsidence_opensarlab.zip`, then in a **Terminal**:
   ```bash
   unzip kochi-subsidence_opensarlab.zip -d ~ && cd ~/kochi-subsidence
   df -h ~          # check free space: plan for ~10–15 GB
   ```
2. Open the notebooks with the kernel/environment that has **MintPy, asf_search and hyp3_sdk**
   (on OpenSARLab this is usually the InSAR environment, e.g. `insar_analysis`).
   If one is missing, the first code cell of each notebook installs it.
3. Your **Earthdata login** must work for HyP3. If `HyP3()` fails, the notebook asks for username/password.

## Run order
| Day | Notebook | What you do | Check before moving on |
|---|---|---|---|
| 1 | 01 | Run all cells, look at the track summary and network plot, then set `SUBMIT = True` (and `SUBMIT_QUICK = True` for the ~40-pair backup) | Jobs submitted; `data/network_plan.json` saved |
| 2 | 02 §1 | Re-run the download cell every few hours | All (or most) jobs downloaded |
| 3 | 02 §2–5 | Clip, write `kochi.cfg`, run MintPy, look at the QC plots | Reference area ≈ 0 mm/yr; most pairs coherence > 0.3 |
| 4 | 03 | Run all cells | Airport vs published range; upland ≈ 0; first/second half r > 0.5 |
| 5+ | — | Download `outputs/` → add to GeoNode, write report and slides | — |

**Using the quick backup run:** set `RUN = K.PROJECT_NAME + "_quick"` at the top of notebooks 02 and 03.

## What `outputs/` contains (download this folder at the end)
| File | Use |
|---|---|
| `velocity_vertical_mm_yr.tif` | main map: vertical speed, mm/yr (negative = sinking) |
| `velocity_std_mm_yr.tif` | uncertainty of the speed |
| `cumulative_<period>_mm.tif` | total movement over the period |
| `velocity_class.tif`, `temporal_coherence.tif` | classes and quality |
| `points_all.gpkg` | every measured pixel as a point with speed, uncertainty, total, elevation |
| `risk_zones.gpkg` | land below 10 m sinking faster than 1.75 mm/yr |
| `areas.gpkg`, `area_ranking.csv` | neighbourhood ranking |
| `summary.json`, `validation.json` | key numbers for the report |
| `figures/*.png` | velocity map, histogram, ranking, time series |
| `web/` | time series + velocity image for a web map (later) |

All GeoTIFFs and GeoPackages can be uploaded to GeoNode directly.

## Settings you may want to change (`kochi_config.py`)
* `AOI_BBOX`: area box. Shrink it if notebook 01 warns about more than 15 bursts.
* `MIN_GAP_DAYS`, `N_NEIGHBOURS`: fewer dates or pairs if HyP3 credits are short.
* `REF_LAT`, `REF_LON`: stable reference (Kakkanad). Move it if the QC plot shows it in a low-coherence spot.
* `LOOKS`: `20x4` (~80 m) for speed; `10x2` (~40 m) for detail if time and credits allow.

## References
* Wu, P.-C., Wei, M., D'Hondt, S. (2022). Subsidence in coastal cities throughout the world observed by InSAR. *GRL* 49, e2022GL098477.
* Pooja et al. (2021). PSInSAR and Settle3 modelling at Cochin International Airport. *Applied Geomatics*.
* Raman & Ojha (2024). Kerala coastline SBAS subsidence. EGU24-1130 (abstract).
* Yunjun, Z., Fattahi, H., Amelung, F. (2019). Small baseline InSAR time series analysis: MintPy. *Computers & Geosciences* 133.
