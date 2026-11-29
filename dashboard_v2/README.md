# Kochi Ground Watch: interactive dashboard and phone report app

A standalone web dashboard for the Kochi InSAR results. It needs no GeoNode and no GeoServer: it uses a MapLibre GL basemap
with a deck.gl layer of 85,639 pixels at 80 m, plus a small Python server for the phone reports. The results are the
same published ones (from `geonode_package/`); nothing is re-processed.

## Start

Double-click **`START_DASHBOARD.bat`**. It starts the server and opens `http://127.0.0.1:8080/` in the browser. Use this address, not `localhost:8080`: while
GeoNode is running, Docker also answers on `localhost:8080`, which would show "404 Not Found". Keep its window
open while presenting; close it to stop. Chrome or Edge is recommended.

The first start creates an HTTPS certificate in `certs/`. If Windows asks about Python and the firewall, allow it on
**Private networks**: phones need this to send reports.

## What the dashboard shows

* **Map:**
  * the focus area is bright and the rest of the study area is dimmed;
  * nothing is drawn south of 9.86° N, where the two independent image sets disagree;
  * confirmed risk zones are outlined.
* **Measured (timeline 2017 → 2024-25):**
  * colours show the movement since the 2017 dry season, one dry season per step. Press ▶ to play;
  * "Rate" switches the colours to the average 2017–2024 rate classes, with ±3 mm/yr counted as no significant movement.
  * Only sinking ground is drawn: pixels above 0 mm (or at 0 mm/yr and above in "Rate") are left empty, so no blue
    "rising" colours appear. Hover and click still show their values.
* **Projection (timeline 2025 → 10,000):**
  * colours show each pixel's ground height above the sea level of that year, if today's rates simply continued;
  * the sea-rise rate can be changed: 1.75 mm/yr for Kochi, 3.3 mm/yr as the global average, or any value up to 10 mm/yr;
  * the sinking can be switched off to see the sea alone;
  * the left panel gives the km² of measured focus-area land below that year's sea, and the year when 10 %, 25 %, half and
    90 % of it would be below.
* **Hover** a pixel to see its area, value and rate.
* **Click a pixel** to see:
  * the same texts as the GeoNode popup;
  * its rate ± σ, the independent check, the total and the ground height;
  * a dry-season chart with the trend;
  * **the year this ground reaches the sea level**, with sinking and with the sea alone, plus a height-against-year chart.
* **Compare and download:**
  * pin two pixels to compare them side by side;
  * **Download CSV** saves the numbers and the season series.
* **3D** tilts the map and raises each pixel by how much it sank (in Projection: by its height above that year's sea),
  greatly exaggerated.
* **Satellite, light/dark, desktop alerts** (bell button).

**The projection is plain arithmetic, not a forecast.** It is a straight line from 2025 at the 2017–2024 rates:
* only significant sinking counts, and apparent rising is treated as zero;
* compaction usually slows over time, while sea-level rise is accelerating;
* DeltaDTM heights are uncertain by a few decimetres;
* sea walls, bunds and tides are not included.

## Phone reports (replaces the KoboToolbox step for live demos)

1. Press **Report from phone** on the dashboard and scan the QR code with a phone on the **same Wi-Fi**.
2. The phone warns that the connection is not private, because the certificate was made on this laptop. Tap **Advanced →
   Proceed** once.
3. Fill in the form: location (GPS, or a tap on the map), what you see, since when, how serious, getting worse, an optional
   photo, notes and consent. These are the same questions as the Kobo form `kochi_ground_report`, and no name or phone
   number is asked.
4. The report appears on the dashboard **at once**, with:
   * a purple dot, by severity;
   * a notice and, if allowed, a desktop alert;
   * a details panel showing **what the satellite measured at that spot**. The phone also shows this after sending.

**Storage:**
* Reports are saved in `reports/reports.json` and photos in `reports/photos/`.
* To see or remove reports: `python server.py --list` and `python server.py --remove <id>`.
* The old Kobo pipeline (`../kobo_alerts/`) is unchanged and still works separately.

**If there's no internet:** the background map is replaced by local outlines and everything else still works. Phones only
need the laptop's Wi-Fi network, not the internet, although the phone's small map needs the internet to show streets.

## Files

| Path | What |
|---|---|
| `index.html`, `css/style.css`, `js/*.js` | dashboard (`model.js` maths and colours, `charts.js` SVG charts, `panels.js` drawer/compare/CSV, `timeline.js`, `live.js` reports, `app.js` map) |
| `report.html`, `css/report.css`, `js/report.js`, `manifest.webmanifest` | phone report page (can be added to the home screen) |
| `server.py` | Python standard-library server: pages, `/api/reports`, `/api/stream` (live), HTTPS for phones |
| `data/kochi_data.js`, `data/vectors.js` | packed results, built by `build/make_data.py` |
| `vendor/` | MapLibre GL 4.7.1, deck.gl 9.1.14, qrcode-generator 1.4.4, Inter font (stored locally so the dashboard works offline) |
| `build/make_data.py` | rebuilds `data/` from `geonode_package/` (needs numpy and tifffile) |

**Rebuild the data:** `python build/make_data.py "<path>/geonode_package" .` The script checks itself:
* every pixel decodes back to the gpkg values and texts;
* the 2050 focus-area figures reproduce notebook 12: below 1 m, 11.47 km² now and 19.40 km² against 19.42 km² in 2050 with
  sea and sinking.

**Basemaps:** Esri World Dark/Light Gray Canvas, World Imagery and World Street Map (free with attribution).
