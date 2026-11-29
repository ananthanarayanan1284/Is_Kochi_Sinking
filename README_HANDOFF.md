# Is Kochi Sinking? · Handoff README

**Start here on any new device.** This file explains the project, where it stands and what to do next, for you or a
fresh Claude session with no memory of earlier work.

*Last updated: 2026-11-03*

**Full title:** Is Kochi Sinking? Mapping Coastal Land Subsidence with Sentinel-1 InSAR and an Open Web GIS Portal
**Student:** Ananthanarayanan B, Reg. no. 253318
**Course:** Web and Mobile GIS (M5221254) · **Professor:** Radhakrishnan T

---

## 1. The project in short

Kochi's ground movement for 2017–2024, measured with Sentinel-1 radar satellite images (InSAR), then published as an
interactive web map on GeoNode with a mobile form for reporting cracks and waterlogging.

**Main finding:** about **25 km²** of land below 10 m is sinking faster than 5 mm/yr, roughly three times local
sea-level rise (1.75 mm/yr). A second, independent set of satellite images confirms it.

---

## 2. Where things stand

| Step | Status |
|---|---|
| Processing (Part 1, then Part 2, the final version) | ✅ Done |
| Validation (notebooks 09 and 10) | ✅ Done, **accepted by the professor** |
| Progress slides and talk script | ✅ Done |
| Project title and description | ✅ Done (section 7) |
| Notebook 07, GeoNode package | ✅ Done. Unpacked in `../geonode_package/` on the GeoNode PC and checked 2026-11-03 |
| GeoNode publishing | ✅ Done 2026-11-03 by Claude at the student's request: 18 layers, 2 maps, GeoStory, dashboard (links in section 6) |
| KoboToolbox mobile form | 🟡 Alerts and map link built 2026-11-16 (`kobo_alerts/`, GeoNode dataset 43 on map 20; see progress.md §4s). The student still has to deploy the form and run `KOBO_SETUP.bat` with their own API key. |
| Final report | ✅ Written 2026-11-16 and updated 2026-11-17 with mobile reporting and the dashboard map: `report/final_report/Kochi_Subsidence_Report_253318.docx` (25 pages; previous version in `older/`); see progress.md §4r and §4t |
| Final presentation | ✅ 2026-11-17: `presentation/Kochi_Subsidence_Final_Presentation_253318.pptx` (13 slides, 12 min, methodology first, with notes); see progress.md §4t |
| New dashboard (no GeoNode) | ✅ 2026-11-19: `dashboard_v2/` "Kochi Ground Watch" (MapLibre + deck.gl), started with `START_DASHBOARD.bat`. It has a timeline 2017 → 2024-25 and a projection to 10,000, pixel details with charts, compare/CSV, 3D, and an instant phone report page with live alerts. See `dashboard_v2/README.md` and progress.md §4u |

**The next action is step 3 in section 6.**

---

## 3. Rules for working on this project

If you are a Claude session, follow these. They come from the student's earlier instructions.

* **All processing happens on OpenSARLab.** Give notebooks or cells to run there. Don't run processing or data queries
  on the local machine. Reading finished outputs and making figures from them locally is fine.
* **Real Kochi data only.** No demo or simulated data in any result.
* **No ERA5.** It was removed on purpose.
* **Accurate results, no gimmicks.** No decorative extras.
* **No new HyP3 jobs** unless the student explicitly asks. The student submits them, and credits and size are stated
  first.
* **Don't reopen validation or reprocess.** The professor accepted it. The student chose to move on to GeoNode.
* **GeoNode publishing:** this used to be the student's job. On 2026-11-03 the student asked Claude to do all of it and to say
  what it was doing, so Claude may change this local GeoNode for this project. Claude worked as the admin user from inside the
  Django container and did not read or use any password.
* **Keep all files.** Don't delete anything or suggest deleting anything.
* **Give the size before any big download** and wait for a yes.
* **Stop adding features** once the student says the work is good.
* **Never print or write credentials** (Earthdata, Copernicus Marine, Kobo), and never put them in this file.
* **Say clearly what is added and what is changed.** The student's pre-validation work is accepted and must not be
  altered without asking.
* **Keep explanations simple.** The student's messages are short and informal, so read the intent.

---

## 4. Where everything is

| Place | What is there |
|---|---|
| **Mac:** `kochi-subsidence/` (89 MB, of which 81 MB is `report/`) | Notebooks, configs, `progress.md`, validation results, report figures. The **only copy of the updated notebook 07**. |
| **OpenSARLab:** `~/kochi-subsidence/` | All the heavy data and results: `data/`, `outputs/`, `outputs_part2/` (including `validation/`), `outputs_validation/`. **`outputs_part2/` is not on the Mac.** |
| **Second PC** (Docker) | GeoNode and GeoServer. |
| **claude.ai** (same account needed) | [Slides, v23](https://claude.ai/artifact/NvmCTgmW3xe4WFCndWKah9) · [Talk script and Q&A, v8](https://claude.ai/artifact/2C1THVpVjNHXqgvAadbWeE) |

**Moving to a new device:** copy the whole `kochi-subsidence/` folder (89 MB). If you only need to carry on from there,
this file, `progress.md` and `notebooks/07_geonode_package.ipynb` are under 1 MB together.

**Claude's memory and scratch files stay on the Mac.** This file and `progress.md` replace them.

**Important files:**

| File | Use |
|---|---|
| `progress.md` | Full log of every run, number and decision (section 4k is the latest) |
| `kochi_config.py`, `kochi_config_part2.py` | All settings |
| `notebooks/01`–`03` | Part 1 |
| `notebooks/05`, `06` | Part 2 (the final result) and the tilt test |
| `notebooks/07_geonode_package.ipynb` | **Builds the GeoNode package** |
| `notebooks/08_report_figures.ipynb` | Report figures |
| `notebooks/09`, `10` | Validation |
| `report/package_v2/report_figures/` | Use these report figures. `report/package/` is the older first run. |
| `validation/`, `validation_study_package/` | Validation tables and figures |
| `validation_study_package/fig_B_airport_final_2016_2017.png` | Final airport figure |
| `later/` | Custom web page, not part of the current work |

**Warning:** don't unzip `kochi-subsidence_opensarlab.zip` on OpenSARLab again. It holds old copies from 19 October and
would overwrite the newer `kochi_config.py` and `03_analysis_export.ipynb`.

---

## 5. Final numbers

**Use these numbers everywhere.**

**Main result (Part 2):** Sentinel-1 descending track 165, 2017–2024, 26 dry-season dates (Dec–Mar), 48 interferograms,
80 m pixels, ASF HyP3 + MintPy SBAS, 90,255 measured pixels. Heights from DeltaDTM. All movement is vertical and
relative to Kakkanad. Noise is about ±1.6 mm/yr, so values within **±3 mm/yr** are "not significant".

| Land below 10 m, sinking faster than 5 mm/yr | km² |
|---|---|
| **Confirmed by the independent images (headline)** | **25** (24.5 excluding the southern strip) |
| Main run alone | 34.2 |
| If both runs must exceed 5 mm/yr | 21.2 |
| Contradicted by the second run | 1.5 |

Say: "About 25 km², confirmed by two independent image sets. The main run alone gives 34."

| Share of measured pixels | % |
|---|---|
| Sinking > 10 mm/yr | 1.4 |
| Sinking 5–10 | 4.8 |
| Sinking 3–5 | 6.9 |
| Not significant | 84.3 |
| Apparent rising > 3 (treated as noise, not claimed) | 2.6 |

**Fastest areas (median mm/yr):** Edakochi / Kumbalam −11.1 · Kumbalangi −7.1 · Kadavanthra −4.0 ·
Thoppumpady / Palluruthy −3.7 (fastest tenth beyond −9) · Ernakulam South −3.6

**Validation:**

| Check | Result |
|---|---|
| **Check A:** 56 different dry-season images, 2017–2024 | Fastest sinking comes back: 74 % in the same class (chance 1.3 %), median −12.2 both times, 16 named areas r = 0.99. Blue fades: only 11 % blue again, +3.6 → +1.5 mm/yr. |
| **Check B:** airport, 28 images, 2016–2017 (same years as Pooja et al. 2021) | Median −6.0 mm/yr line of sight, 80 % of 710 pixels sinking, middle 90 % −21.1 to +9.1. Since 2017 the airport is close to stable (−0.7). |
| **Tide gauge** (PSMSL 438 minus satellite sea level) | −1.8 ± 3.6 mm/yr against InSAR −2.0. Consistent, but a weak test because the error bar is wide. |
| **Other studies** | Shastri et al. 2025, Abhijith & Gnanappazham 2026 and Zhu et al. 2026 agree that Kochi is sinking. |

**Never claim:**
* "100 % validated", or GPS validation. Kochi has no open GPS station.
* That any area is rising.
* The 116.7 km² risk area, except as an upper bound. Its 1.75 mm/yr threshold is inside the noise.
* Anything south of 9.86° N (Chellanam). The two runs disagree there (r = 0.01, against 0.82 elsewhere).
* A proven cause. Say "consistent with what published studies suggest".
* That this is the first Kochi InSAR study. It isn't. The novelty is the open interactive map.

**Stated limits:** the zero level is uncertain by about ±1.5 mm/yr, and vertical movement assumes no horizontal
movement because only one viewing direction exists (the ascending track has just 3 dates).

---

## 6. What to do next

### Step 1 · Run the GeoNode package on OpenSARLab
1. Upload `notebooks/07_geonode_package.ipynb` to `~/kochi-subsidence/notebooks/`. Rename the old copy first to keep it.
2. Open it with the **Python (kochi InSAR)** kernel and run all cells.
3. Section B2 should print **"confirmed by the independent images … 24.5 km² (notebook 10: 24.5)"** and a main-run area
   of 34.2 km². If either differs, stop and investigate.
4. Download `outputs_part2/kochi_geonode_package.zip` (about 20–40 MB) and copy it to the GeoNode PC.

The new cells were tested on the Mac with the real validation files and stand-in main-run data. They have not run on
OpenSARLab yet, so an error here is possible. If one appears, fix that cell rather than rerunning any processing.

**The package contains:** `rasters/`, `vectors/`, `time/`, `styles/`, `kobo/`, `LAYERS.csv` and its own `README.md`
with the detailed steps.

### Step 2 · Publish on GeoNode (on the second PC) ✅ Done 2026-11-03, focus area added 2026-11-10
**Published on GeoNode 5.1.0 at http://localhost/:**
* [Main map, focus area](http://localhost/catalogue/#/map/20)
* [Full study area](http://localhost/catalogue/#/map/36)
* [Year by year](http://localhost/catalogue/#/map/37)
* [Time slider map, named areas](http://localhost/catalogue/#/map/21)
* [GeoStory](http://localhost/catalogue/#/geostory/28)
* [Dashboard](http://localhost/catalogue/#/dashboard/29)

**Focus area (2026-11-10):** 76.20–76.33° E, 9.86–10.05° N. The student asked to crop out the blue south and keep the strongest
subsidence.
* **What the box holds:** 84 % of the fast-sinking pixels and 23.9 of the 24.5 km² confirmed zones. The headline stays
  "about 25 km²".
* **Year by year:** the new layer shows dry-season averages from 2017 to 2024. Never call its steeper drop after 2021
  "acceleration" (see section 4n of `progress.md`).
* **Details:** `../geonode_package/focus/README.md`.

**Reopening GeoNode** (after closing Docker or restarting the PC): double-click `START_GEONODE.bat` in this folder. It starts
Docker Desktop and the 9 GeoNode containers in order, waits until the site answers (about 2 minutes), then opens the main map.
The containers do not restart by themselves after Docker closes (checked 2026-11-03). Never run `docker compose down -v`,
because it deletes all the published work.

Report screenshots are in `report/geonode_screenshots/`. The scripts are in `publish_scripts/`. What was learned is at the top
of `../geonode_package/GEONODE_5.1_STEPS.md`. If GeoNode ever has to be rebuilt, use that file, which replaces the list below
where they differ. Most importantly, upload the `.gpkg` files, not the `.zip` files: `obs_date` is plain text in the `.zip`
files, so the time slider would not work.

1. Start the GeoNode Docker stack and log in as admin.
2. Upload every layer in `LAYERS.csv`, pasting in its title and abstract.
3. Upload each `.sld` from `styles/` and make it the layer's default style.
4. Build the main map with these layers: `kochi_movement_class` (60 % opacity), `kochi_risk_zones_confirmed`,
   `kochi_uncertain_south`, `kochi_areas`, `kochi_validation_sites`, `kochi_points` (hidden at first),
   `kochi_study_area`, `ernakulam_district`.
5. In GeoServer, enable the **Time** dimension on `kochi_areas_time` and `kochi_points_time` (attribute `obs_date`).
6. Build the GeoStory and Dashboard from the text in the package `README.md`.
7. Use the title and description from section 7 for the map, GeoStory and dashboard.

Take screenshots as you go. The report needs them.

### Step 3 · Set up the mobile form (KoboToolbox)
1. Upload `kobo/kochi_ground_report.xlsx` at https://kf.kobotoolbox.org (New → Upload an XLSForm), then Deploy.
2. Share the link or QR code. The form collects no names or phone numbers.
3. Add the form's link to the GeoStory, chapter "Report what you see". That chapter currently says the link will be added
   when the form goes live.
4. When reports arrive, download the CSV and run notebook 07 section E2. Then upload `kochi_citizen_reports.zip` with
   its style.
   **Replaced 2026-11-16 by `kobo_alerts/`:** `KOBO_SETUP.bat` (once, with the student's own API key, stored encrypted outside
   the project) and `KOBO_WATCH.bat`. These give a Windows notification for each new report and add it automatically to
   `kochi_ground_reports` (dataset 43, top layer of map 20), together with the satellite value at that spot. Steps are in
   `kobo_alerts/README.md`.

The project description promises this mobile form, so it does need to be deployed.

### Step 4 · Write the final report
Use `report/package_v2/report_figures/`, the figures in `validation/` and `validation_study_package/`, the numbers
in `report/package_v2/report_figures/report_numbers.json` and section 5, and your GeoNode screenshots.

### Optional small jobs
Do these only if the student asks.
* Slide 7's airport card still leads with "94 % inside their range". That is a weak point, because the range is 45 mm/yr
  wide. Lead with "80 % sinking, median −6.0".
* Get the Pooja et al. 2021 PDF from the library. Only the abstract has been read. The 2016–2017 period comes from a
  later paper, and line of sight is our assumption.
* Spot-check DeltaDTM heights at Kakkanad in Google Earth (73 % "below 10 m" looks high).
* Notebook 10, section 8b: the airport comparison map, with their figure added if you have it.

**Deferred until asked:** Getis-Ord Gi* hotspots, projections to 2030/2050, the custom web page in `later/`.

---

## 7. Title and description

**Title:** Is Kochi Sinking? Mapping Coastal Land Subsidence with Sentinel-1 InSAR and an Open Web GIS Portal

**Short version:** Is Kochi Sinking? Sentinel-1 InSAR Subsidence Mapping of Kochi, 2017–2024

**Short description:**
> This project measures how fast the ground in Kochi is sinking, using Sentinel-1 radar satellite images from 2017 to
> 2024, and publishes the results as an interactive web map on GeoNode. About 25 km² of land below 10 m elevation is
> sinking faster than 5 mm/yr, roughly three times the local sea-level rise. A second, independent set of satellite
> images confirms this.

**Full description:**
> Coastal cities face two problems at once: the sea is rising and the land can sink. Kochi is low-lying, partly
> reclaimed and built on soft sediments. This project measures vertical land movement across Kochi from 2017 to 2024
> using Sentinel-1 radar interferometry (InSAR). Interferograms were generated with ASF HyP3 and combined into a
> small-baseline (SBAS) time series with MintPy. The series was corrected for atmosphere, tilt and DEM errors, and
> converted to vertical movement relative to stable ground at Kakkanad. Low-lying land was identified with the DeltaDTM
> coastal terrain model.
>
> About 25 km² of land below 10 m is sinking faster than 5 mm/yr, roughly three times the local sea-level rise of
> 1.75 mm/yr. Edakochi/Kumbalam (about 11 mm/yr) and Kumbalangi (about 7 mm/yr) are sinking fastest. The result was
> validated with four independent checks: a second set of 56 satellite images, the Cochin tide gauge, a re-processing of
> the published Cochin airport study (Pooja et al. 2021), and comparison with three other published studies.
>
> The results are published on GeoNode/GeoServer as an interactive web map with significance classes, a neighbourhood
> ranking, a time slider, and a mobile form for citizens to report cracks and waterlogging.

**Keywords:** Kochi; land subsidence; InSAR; Sentinel-1; SBAS; MintPy; sea-level rise; GeoNode; WebGIS

---

## 8. Starting Claude on the new device

Open the `kochi-subsidence` folder in Claude Code and paste this:

> Read `README_HANDOFF.md` fully, then section 4k of `progress.md`, and follow the rules in section 3 of the README.
> Tell me in a few lines where the project stands and what the next step is, then wait for me. Don't change any files
> yet.

**Things that session should know:**
* The slides and talk script need the same claude.ai account. Read an artifact first, then publish to its same URL.
* The builder scripts for the notebooks were temporary, so edit the `.ipynb` files directly.
* If the student has moved past step 1, ask rather than assume. Update section 2 of this file when a step is finished.
