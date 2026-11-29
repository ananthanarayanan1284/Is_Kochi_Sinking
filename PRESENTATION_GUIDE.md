# Presenting "Is Kochi Sinking?" to the professor

This is a practical guide: what to do the day before, what to do 15 minutes before, the order of the live demo with what to say,
and short answers to the questions you are most likely to get. Every number here comes from your results (progress.md).

---

## 1. The day before (30 minutes)

1. **Run a full dress rehearsal.** Double-click `START_GEONODE.bat`, then open every link in section 3 once and click through the
   demo. Time yourself.
2. **Free up memory.** Close anything heavy (Spark or Jupyter jobs, many browser tabs). GeoNode runs in Docker and gets slow when
   RAM is short. This happened once already.
3. **Use Chrome.** The portal was tested in Chrome.
4. **Kobo (only if you want the live phone demo):** run `kobo_alerts\KOBO_SETUP.bat` once, then send one test report from your
   phone and check that the notification and the purple dot appear (see `kobo_alerts\README.md`). If you skip this, say "designed
   and tested" instead of showing it live.
5. **Charge the laptop and phone.** Bring the charger. Docker uses a lot of power.

## 2. Fifteen minutes before

1. Start Docker and GeoNode: double-click `START_GEONODE.bat` and wait for "GeoNode is ready".
2. If you are doing the Kobo demo, start `kobo_alerts\KOBO_WATCH.bat` and minimise it.
3. **Open the demo tabs in order and let each one load fully**, so nothing has to load in front of the professor:
   1. GeoStory: http://localhost/catalogue/#/geostory/28
   2. Main map: http://localhost/catalogue/#/map/20
   3. Year by year: http://localhost/catalogue/#/map/37
   4. Dashboard: http://localhost/catalogue/#/dashboard/29
   5. If trends continue: http://localhost/catalogue/#/map/42
4. **Backups**, in case something fails:
   * `report\geonode_screenshots\` (screenshots 01–30 of every page), open in a folder window.
   * `report\final_report\Kochi_Subsidence_Report_253318.pdf`
   * Your slides and talk script (links in `README_HANDOFF.md`).
5. Set the browser zoom to 100%, close the other tabs and turn off notifications from other apps. Leave Windows notifications on
   only if you are doing the Kobo demo.

---

## 3. The demo, about 12 minutes (shorten or stretch to fit your slot)

> **Update 2026-11-17:** the final slides are now in
> `presentation\Kochi_Subsidence_Final_Presentation_253318.pptx` (13 slides, methodology first, with a script in the speaker
> notes). Present from the slides. The live portal is optional: open it from the five buttons on slide 11, or after the
> questions, and use the table below as your guide for what to click.

| # | Time | Show | Do | Say (in your own words) |
|---|---|---|---|---|
| 1 | 0:30 | GeoStory cover | Scroll the title | "Kochi is low, partly reclaimed and built on soft ground, and the sea is rising about 1.75 mm/yr. Is the land also sinking?" |
| 2 | 1:00 | GeoStory, "How it was measured" | Scroll | "Sentinel-1 radar, 26 dry-season images from 2017 to 2024, 48 pairs, SBAS time series in MintPy. Corrected for atmosphere, tilt and DEM error. Converted to vertical, with stable Kakkanad as zero. Noise is about ±1.6 mm/yr, so I only call movement beyond ±3 mm/yr significant." |
| 3 | 2:00 | Main map 20 | Click a dark red pixel at **Edakochi**, then a grey pixel at **Edappally** or **Kakkanad** | "Every 80 m pixel has its own record. Edakochi: about −11 mm/yr, about 10 cm since 2017, confirmed by an independent set of images, and the year-by-year line keeps going down. Edappally: no significant movement." |
| 4 | 1:00 | Year by year, map 37 | Use the Timeline step button from 2017 to 2024 | "Each frame is one dry season at 80 m. The red spreads over the western islands. Single seasons wobble by about 1 cm, so read the trend. I do not claim acceleration." |
| 5 | 1:30 | Dashboard 29 | Pan the top map a little and show the charts change; point to the counters | "About 25 km² of land below 10 m is sinking faster than 5 mm/yr, roughly three times sea-level rise, and 23.9 km² of it is in the focus area. The charts and table follow the map view." |
| 6 | 1:00 | If trends continue, map 42 | Click the Edakochi circle | "If the 2017–2024 rates continued, Edakochi would see about 32 cm of relative sea-level rise by 2050, against 4.4 cm from the sea alone. This is a straight-line extension, not a forecast." |
| 7 | 1:30 | GeoStory, "How sure are we" | Scroll the four frames | "Three checks. Re-measured with 56 images never used before: the fast-sinking areas come back (the named areas agree, r = 0.99). The airport for 2016–2017 matches Pooja et al. 2021. The tide gauge gives −1.8 ± 3.6 against −2.0 mm/yr from InSAR: consistent, but a weak test." |
| 8 | 1:00 | Phone and main map 20 | Submit a Kobo report, wait for the notification, refresh the map, click the purple dot | "Residents can report cracks and flooding from a phone. Within 2 minutes the report appears on the map next to what the satellite measured at that spot." |
| 9 | 0:30 | Back to main map | | "Limits: one viewing direction, so I assume no horizontal movement. The zero level is uncertain by about ±1.5 mm/yr. No claim is made south of 9.86° N." |

**Tips:**
* Click slowly and wait for the panel. Do not change settings or edit anything during the demo.
* If a page is slow, say "it is loading the live data from GeoServer" and move on to the next tab.
* If something fails, switch to the screenshots without apologising at length.

---

## 4. Questions you will probably get, with short answers

| Question | Answer |
|---|---|
| Why only this focus area? What about the south? | South of 9.86° N, two independent sets of images disagree (r = 0.01, against 0.82 elsewhere), so I make no claim there. The focus area holds 84 % of the fast-sinking pixels. The full study area is still published (map 36). |
| What are the blue (rising) pixels? | Noise. 2.6 % of pixels show apparent rising, about the 2.8 % expected from noise alone, and only 11 % of them come back in the independent images. |
| How accurate is it? | Noise is about ±1.6 mm/yr per pixel, so the detection limit is ±3 mm/yr. The zero level (Kakkanad) is uncertain by about ±1.5 mm/yr. |
| How did you validate it? | With three independent checks: 56 other images (fast-sinking median −12.2 mm/yr both times, areas r = 0.99), the airport 2016–2017 against Pooja et al. 2021, and the Cochin tide gauge minus satellite altimetry. I do not call it "100 % validated". |
| Why 80 m pixels? | HyP3 multi-looks the interferograms 20 × 4, which gives 80 m. That trades detail for less noise. |
| Why dry season only? | The monsoon destroys coherence. An all-season run was noisier (RMS 5.92 against 4.37 mm). |
| Why not only 12-day pairs? | Short-pair-only networks carry a known "fading signal" bias, cannot bridge the monsoon, and have no closed loops to catch unwrapping errors. It would also need about 244 new jobs. |
| Is the sinking speeding up? | I do not claim that. The zero level of the whole area shifts between the two halves of the period, while the fastest class stays steady relative to its surroundings. |
| Why does the year-by-year map look redder than the velocity map? | Different scales, same data (r = 0.99). The velocity map greys out anything within ±3 mm/yr. The year map's grey band is ±1 cm, so slow sinking shows as pale red. |
| Is it really vertical movement? | It is measured along the line of sight and converted to vertical with the incidence angle (41.6–43.5°). That assumes no horizontal movement, because only one track (descending) is available. |
| What causes it? | Not proven by this data. The pattern fits young reclaimed land and soft sediment compacting, but proving the cause needs ground data. |
| Is this the first InSAR study of Kochi? | No. Pooja et al. 2021 (airport) and recent India-wide studies (Shastri et al. 2025, Zhu et al. 2026) exist. This project adds a recent, independently checked 80 m map and an open web portal. |
| Why GeoNode instead of your own website? | It gives standard OGC services (the same layers open in QGIS), a catalogue with metadata, and built-in maps, GeoStory and dashboard. Everything is open source. |
| Where is the "mobile" part? | The KoboToolbox form (no names or phone numbers, consent required) plus the alert watcher, which puts each report on the GeoNode map next to the satellite value at that spot. |
| Can the public use it? | It runs on localhost now. The same Docker setup can be put on a server with a domain name. |

**Never say:** "100 % validated", "the ground is rising", "116.7 km² at risk" (only as an upper bound), anything about the area
south of 9.86° N, a proven cause, or "the first InSAR study of Kochi".
