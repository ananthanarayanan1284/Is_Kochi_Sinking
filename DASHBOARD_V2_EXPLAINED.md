# Kochi Ground Watch: dashboard version 2, fully explained

The standalone interactive dashboard and instant phone-report app in `kochi-subsidence/dashboard_v2/`. It needs **no
GeoNode and no GeoServer**: one folder, one small Python server, a modern browser.

The science behind every number is in `PROJECT_A_TO_Z.md`. Short viva answers are in `DASHBOARD_EXPLAINER_AND_VIVA.md`.

---

## Contents
1. [What it is and why it was made](#1-what-it-is-and-why-it-was-made)
2. [How to run it](#2-how-to-run-it)
3. [Architecture](#3-architecture)
4. [Files](#4-files)
5. [The data step: `make_data.py`](#5-the-data-step-make_datapy)
6. [The packed data format](#6-the-packed-data-format)
7. [The map: MapLibre + deck.gl](#7-the-map-maplibre--decklgl)
8. [Colours and what is drawn](#8-colours-and-what-is-drawn)
9. [The timeline](#9-the-timeline)
10. [Projection maths, with equations](#10-projection-maths-with-equations)
11. [Panels: hover, details, compare, CSV, statistics](#11-panels-hover-details-compare-csv-statistics)
12. [3D, satellite, theme, offline](#12-3d-satellite-theme-offline)
13. [Phone reports, end to end](#13-phone-reports-end-to-end)
14. [The server: `server.py`](#14-the-server-serverpy)
15. [Security and privacy](#15-security-and-privacy)
16. [Testing that was done](#16-testing-that-was-done)
17. [Change history](#17-change-history)
18. [Troubleshooting](#18-troubleshooting)
19. [Limitations](#19-limitations)
20. [Dashboard v1 (GeoNode) vs v2](#20-dashboard-v1-geonode-vs-v2)

---

## 1. What it is and why it was made
* **Why:** the GeoNode dashboard works, but it looks dated and has limited interaction. The student asked for an entirely
  new dashboard that is modern, interactive and dynamic, and does not use GeoNode or GeoServer.
* **Requirements given:**
  * click one pixel to see its analysis and past trend;
  * a slider from old to now;
  * hover information and useful popups;
  * a projection beyond 2050 to any year, shown as **calculation only, not a story**;
  * the whole area shown, with the south erased and the rest dimmed so only the focus area is bright;
  * today's rates with a sea-rise slider;
  * a 3D view, compare + download, and a Kobo-like report app that is "easy and instant";
  * an online basemap with an offline fallback.
* **Data:** the same published results as GeoNode (`geonode_package/`). Nothing is re-processed.
* **Name:** "Kochi Ground Watch". The student approved it on 2026-11-19, and it is otherwise frozen. The only later
  changes were the no-blue rule and the `127.0.0.1` address, both on request.

---

## 2. How to run it
1. Double-click **`dashboard_v2/START_DASHBOARD.bat`**. It runs `python server.py` and opens
   **http://127.0.0.1:8080/** in the browser (Chrome or Edge recommended).
2. Keep the black window open while presenting; close it to stop.
3. **First start:**
   * a self-signed HTTPS certificate is created in `certs/`;
   * if Windows asks about the firewall, allow Python on **Private networks**. Phones need this.

**Command-line options:**

| Command | Effect |
|---|---|
| `python server.py` | normal start |
| `python server.py --port 8090` | use another port (the HTTPS port moves with it: port + 363) |
| `python server.py --no-https` | plain HTTP; phones then get a LAN HTTP page on port + 1, without GPS |
| `python server.py --no-browser` | don't open a browser |
| `python server.py --reports-dir <folder>` | store reports somewhere else (used for tests) |
| `python server.py --list` | list stored reports |
| `python server.py --remove <id>` | delete one report |

**Rebuild the data** (only if the package changes; needs numpy and tifffile):
`python build/make_data.py "<path>/geonode_package" .` (run inside `dashboard_v2`).

---

## 3. Architecture

```
            build time (once)                                   run time
geonode_package/                                     ┌──────────── browser (laptop) ─────────────┐
 ├ pixel_info/kochi_pixel_info.gpkg ─┐               │ index.html                                │
 ├ impact/extracted/                 │ make_data.py  │  ├ model.js   decode, maths, colours       │
 │   kochi_height_now_m.tif ─────────┼──────────────►│  ├ app.js     MapLibre map + deck.gl layers │
 └ vectors/*.gpkg ───────────────────┘ data/*.js     │  ├ timeline.js, panels.js, charts.js        │
                                                     │  └ live.js    SSE live reports, QR code     │
                                                     └──────────────▲────────────────────────────┘
                                                                    │ GET pages + data, /api/stream (SSE)
                                     ┌──────────────────────────────┴───────────────┐
 phone (same Wi-Fi) ── HTTPS 8443 ──►│ server.py (Python standard library only)     │
   report.html: GPS, form, photo     │  static files (allow-list) · /api/reports    │
                                     │  /api/info · /api/stream · nearest pixel      │
                                     │  reports/reports.json + reports/photos/      │
                                     └───────────────────────────────────────────────┘
```

There are three independent parts:
1. **Data step:** Python, run once. It turns the published package into compact JavaScript files.
2. **Dashboard:** runs entirely in the browser. It decodes the data, draws the map and does all the maths.
3. **Server:** Python standard library only. It serves the files, receives reports and pushes them live.

---

## 4. Files

| Path | Purpose |
|---|---|
| `START_DASHBOARD.bat` | double-click starter |
| `server.py` | web server, reports API, live stream, HTTPS certificate |
| `index.html` | dashboard page (top bar, stats panel, drawer, timeline, modals) |
| `css/style.css` | dark/light design tokens, glass panels, Inter font, phone layout (`max-width: 900px`) |
| `js/model.js` | data decoding, projection maths, colour scales, number formatting |
| `js/app.js` | MapLibre basemap, deck.gl layers, hover/click picking, wiring of buttons |
| `js/timeline.js` | the one slider for Measured and Projection, play, keyboard |
| `js/panels.js` | tooltip, legend, statistics, details drawer, compare, CSV |
| `js/charts.js` | hand-made SVG charts (season trend, height vs year, area vs year, bars) |
| `js/live.js` | loads reports, SSE stream, toasts, chime, desktop alerts, QR modal |
| `report.html`, `css/report.css`, `js/report.js` | phone report page |
| `manifest.webmanifest`, `icons/icon.svg` | lets the report page be added to a phone's home screen |
| `data/kochi_data.js` | packed pixel data (about 1.9 MB) |
| `data/vectors.js` | areas (16), confirmed zones (363), district, validation sites, focus box |
| `vendor/` | MapLibre GL 4.7.1, deck.gl 9.1.14, qrcode-generator 1.4.4, Inter font, all stored locally for offline use |
| `build/make_data.py` | rebuilds `data/` from `geonode_package/` |
| `certs/` | generated certificate + `openssl.cnf` (not served) |
| `reports/reports.json`, `reports/photos/` | stored reports (not served directly) |
| `README.md` | user guide |

---

## 5. The data step: `make_data.py`

**Inputs:**
* `geonode_package/pixel_info/kochi_pixel_info.gpkg`: 90,255 pixels, each with its rate, uncertainty, total, class, check,
  texts and dry-season values;
* `impact/extracted/kochi_height_now_m.tif`: DeltaDTM ground height on the same 80 m UTM 43N grid (origin 631680 /
  1125600);
* `vectors/*.gpkg`: areas, zones, district, focus box, validation sites.

**Steps:**
1. **Drop the south:** every pixel with latitude < **9.86° N** is removed (4,616 pixels), because the two independent image
   sets disagree there. **85,639 pixels** remain.
2. **Join the heights:** each pixel's lon/lat is converted to UTM 43N with `utm43()`, the standard transverse-Mercator
   formulas, the same function as the presentation figures. Its 80 m cell is then read:

   $$col = \left\lfloor \frac{x - x_0}{80} \right\rfloor, \qquad row = \left\lfloor \frac{y_0 - y}{80} \right\rfloor$$

   19,541 focus-area pixels get a height.
3. **Flags:** `low10` (land below 10 m), `zone` (in a confirmed risk zone) and `infocus`, packed as bits 1, 2 and 4 of one byte.
4. **Texts:** the popup sentences (verdict, independent check, relative sea-level rise, area name, note) are stored once in
   a **dictionary**. Each pixel keeps only a small number pointing to its sentence, and the sentences are shown **word for
   word** as in the approved GeoNode popup.
5. **Pack:** every column becomes a typed array. They are concatenated, **gzip**-compressed (level 9) and **base64**-encoded
   into `window.KOCHI_BIN`, with `window.KOCHI_META` describing the layout.

**Self-checks (the build stops if one fails):**
* 50 random pixels decode back exactly to the GeoPackage values and texts;
* the dashboard's 2050 maths reproduces notebook 12. Focus-area land within 1 m of the sea is **11.47 km² now** and
  **19.40 km²** in 2050 with sea and sinking, against 19.42 km² in notebook 12.

---

## 6. The packed data format

| Column | Type | Scale | Meaning |
|---|---|---|---|
| `lon`, `lat` | float32 | degrees | pixel centre |
| `vel10` | int16 | ÷ 10 | vertical rate, mm/yr (negative = sinking) |
| `unc10` | uint8 | ÷ 10 | 1σ uncertainty, mm/yr |
| `cum` | int16 | 1 | total 2017–2024, mm |
| `chk10` | int16 | ÷ 10 | independent re-measurement (Study A), mm/yr |
| `hcm` | int16 | ÷ 100 | DeltaDTM ground height, m (nodata where missing) |
| `seasons` | int16 | 1 | mm since the 2017 dry season, one block per season |
| `cls` | uint8 | — | significance class 1–5 |
| `flags` | uint8 | bits | 1 = below 10 m, 2 = confirmed zone, 4 = focus area |
| `i_verdict`, `i_chk`, `i_rslr`, `i_area`, `i_note` | uint16 | — | index into the text tables |

**Why pack it?**
* 85,000 pixels as GeoJSON would be tens of MB and slow to parse.
* Packed, the data is about 1.9 MB and decodes in well under a second with the browser's built-in `DecompressionStream`.
* Integers with a scale factor (×10, ×100) keep 0.1 mm/yr and 1 cm precision at half or a quarter of the size of floats.

**Decoding in the browser** (`KG.load`): base64 → bytes → gunzip → one `ArrayBuffer`. Each column is then a typed-array
**view** on that buffer (no copying), and the scaled columns are converted to real numbers once.

---

## 7. The map: MapLibre + deck.gl
* **MapLibre GL JS 4.7.1** draws the basemap:
  * **Esri raster tiles:** World Dark Gray / Light Gray Canvas (base + reference labels), World Imagery and World Street
    Map, free with attribution;
  * CARTO tiles were dropped because they now need an API key.
* **deck.gl 9.1.14** draws the pixels on the GPU, interleaved with the MapLibre layers (`MapboxOverlay({interleaved: true})`):
  * **`ColumnLayer`:** each pixel is a 4-sided column, radius $40\sqrt2$ m, rotated 45°, which is exactly an
    **80 m square** seen from above;
  * colours and heights are typed arrays refreshed through `updateTriggers` whenever the slider or a setting changes.
* **Why not Leaflet?** Recolouring 85,000 squares on every slider move needs the GPU; Leaflet draws on the CPU and would lag.
* **Layers, bottom to top:**
  * pixels;
  * confirmed risk zones (outlines);
  * focus box (dashed);
  * the 9.86° N south-limit line and label;
  * area labels;
  * validation marks;
  * resident reports (purple dots);
  * the selected report;
  * a pulse animation for new reports.

  Text layers use `depthTest: false` so 3D columns never hide them.
* **Picking:** in interleaved mode deck.gl's own hover and click events don't fire, so the app listens to MapLibre's
  `mousemove` and `click` and asks deck.gl which object is under the cursor:
  `overlay.pickObject({x, y, radius: 2, layerIds: ['reports', 'pixels']})`.
  The hovered pixel is highlighted with `highlightedObjectIndex`.

---

## 8. Colours and what is drawn

### 8.1 Measured, "Since 2017" (movement since the 2017 dry season)

| Class | Colour |
|---|---|
| below −60 mm | `#67001F` |
| −60 to −40 | `#B2182B` |
| −40 to −20 | `#D6604D` |
| −20 to −10 | `#F4A582` |
| −10 to 0 mm (within noise) | neutral grey |
| above 0 mm: not sinking | **not drawn** |

The 2017 start frame (every pixel exactly 0) stays grey, so the map is not empty at the start.

### 8.2 Measured, "Rate" (average 2017–2024)

| Class | Colour |
|---|---|
| sinking > 10 mm/yr | `#8E0D1F` |
| sinking 5–10 | `#D6604D` |
| sinking 3–5 (likely) | `#F4A582` |
| no significant sinking (0 to −3) | neutral grey |
| 0 mm/yr and above | **not drawn** |

### 8.3 Projection (ground height above the sea level of the chosen year)

| Class | Colour |
|---|---|
| more than 1 m below that year's sea | `#0B3C78` |
| below that year's sea | `#2F7CC0` |
| 0 – 0.5 m above | `#E6550D` |
| 0.5 – 1 m above | `#FD8D3C` |
| 1 – 2 m above | `#FDD0A2` |
| more than 2 m above | neutral |
| no ground height | not drawn |

**Blue here means below sea level, not rising ground.** It was kept on purpose.
* About 57 pixels (36 in the focus area) already have DeltaDTM heights at or below 0 m.
* They show blue from 2025, and the drawer says "already at sea level".
* At Kumbalangi, satellite imagery shows these are ponds and bunded fish farms (see `PROJECT_A_TO_Z.md` §13.6).

### 8.4 Focus vs the rest
* **Inside the focus box:** full colour.
* **Outside:** colour mixed 45 % with grey, opacity × 0.3, 3D height × 0.35.
* **South of 9.86° N:** nothing (dropped at build time).

### 8.5 Resident reports
Purple dots by severity: severe `#6A1B9A` (largest), moderate `#AB47BC`, minor `#E1BEE7`. Purple keeps them from ever
looking like the red subsidence scale.

---

## 9. The timeline
**One slider, values 0–1000, in two parts:**

| Part | Slider range | What it shows |
|---|---|---|
| **Measured** | 0–280, steps of 35 = one dry season | 2017, 2018 … 2024, Dec 2024 (9 seasons) |
| **Projection** | 300–1000, log-like scale | years 2025 → 10,000 |

**Log-like year scale** (more slider room for the near future):

$$year(v) = \operatorname{round}\!\left(2024 + 7976^{\,(v-300)/700}\right), \qquad
v(year) = 300 + 700\,\frac{\ln(year - 2024)}{\ln 7976}$$

Here $7976 = 10000 - 2025 + 1$.
* $v = 300$ gives 2025, and $v = 1000$ gives 10,000.
* 2050 sits at about $v = 554$, and 2100 at about $v = 637$.

**Controls:**
* ▶ play;
* a "Go to year" box;
* the **← / →** keys step a season (or a year in Projection);
* **Space** plays or pauses;
* the **Measured / Projection** buttons in the top bar.

**Other notes:**
* The heading names the season, its mid-date and its number of images. "Dec 2024" is a single image.
* Single seasons wobble by about ±1 cm, so read the trend.

---

## 10. Projection maths, with equations
Everything is computed in the browser, per pixel, in `model.js`.

**1. Only significant sinking counts** (apparent rising is noise, treated as 0):

$$\text{sink}_i = \begin{cases} -v_i & v_i < -3 \text{ mm/yr (detection limit)} \\ 0 & \text{otherwise}\end{cases}$$

**2. Rate at which the sea gains on the ground** ($S$ = sea-rise slider, default 1.75 mm/yr):

$$r_i = S + \begin{cases}\text{sink}_i & \text{"include each pixel's measured sinking" on}\\ 0 & \text{off (sea alone)}\end{cases}$$

**3. Ground height above the sea level of year $T$** (start year 2025, $h_i$ = DeltaDTM height in m):

$$h_i(T) = h_i - \frac{r_i\,(T - 2025)}{1000}$$

**4. Year this ground reaches the sea level:**

$$T_{sea,i} = \begin{cases}
2025 & h_i \le 0 \;(\text{"already at or below"})\\
2025 + \dfrac{1000\,h_i}{r_i} & r_i > 0\\
\infty & r_i = 0 \;(\text{"never at these rates"})
\end{cases}$$

**5. Focus-area curve and milestones:**
* every focus pixel with a height gets its $T_{sea}$ (with sinking, and with the sea alone);
* the two lists are **sorted** once;
* the area below the sea by year $T$ is $N(T_{sea} \le T) \times 0.0064$ km², found with a **binary search** on the sorted
  list (fast for any year);
* milestones are the years when 10 %, 25 %, 50 % and 90 % of the measured focus land is below: the quantiles of the sorted
  list, $T_{q} = \text{sorted}[\lceil qN\rceil - 1]$.

**Worked examples:**
* **Edakochi pixel** (9.9127° N, 76.3051° E): $v = -16.6$, $h = 1.38$ m.
  * With sinking: $T_{sea} = 2025 + 1380/18.35 \approx$ **2100**.
  * Sea alone: $2025 + 1380/1.75 \approx$ **2814**.
* **Focus area at 1.75 mm/yr:**
  * half the measured land is below that year's sea by about **2831** with sinking, against **2985** with the sea alone;
  * in the year 2600: **50.4 km²** against **11.7 km²**.

**Sea-rate presets:** 1.75 (Kochi), 3.3 (global average), 6 and 10 mm/yr, or any value from the slider.

**Shown on screen as a caveat, every time:**
* this is straight-line arithmetic at 2017–2024 rates, not a forecast;
* compaction usually slows over time, while sea-level rise is accelerating;
* DeltaDTM heights are uncertain by a few decimetres;
* sea walls, bunds and tides are not included.

---

## 11. Panels: hover, details, compare, CSV, statistics

### 11.1 Hover tooltip
* the area name, with a colour chip;
* **Since 2017:** mm since 2017, the season, and the rate ± σ with its class;
* **Rate:** the rate ± σ and the class sentence;
* **Projection:** metres above or below that year's sea, the sea setting, today's ground height, and the year at sea level;
* "Outside the focus area (shown dimmed)" where it applies.

### 11.2 Details drawer (click a pixel)
* **Header:** the verdict sentence and the class chip, word for word from the GeoNode popup.
* **Tiles:**
  * average rate 2017–2024 ± 1σ;
  * total 2017–2024 (mm);
  * independent check (mm/yr, 56 other images);
  * ground height (m, DeltaDTM).
* **Season chart (SVG):** the dry-season values with a straight-line **trend** and a ± σ band, and the current season marked.
* **Year at sea level:** with sinking and with the sea alone, plus a **height-against-year chart** (clipped, with a tight
  y-range).
* **Text rows:** relative sea-level rise, risk-zone and below-10-m flags, and the reliability note.
* **Buttons:** Pin (for Compare) and Download CSV.
* **Escape** closes it.

### 11.3 Compare
* Pin up to **two** pixels: A (sky blue marker) and B (amber).
* The Compare tab shows them side by side, with both season series in one chart.

### 11.4 CSV download
For the pixel (or both pinned pixels), the CSV contains:
* latitude, longitude and neighbourhood;
* whether it's in the focus area;
* verdict and class;
* `rate_mm_yr` and its 1σ uncertainty;
* the independent check;
* the total 2017–2024;
* the relative sea-level rise;
* the confirmed-zone and below-10-m flags;
* the DeltaDTM height;
* the year at sea level (with sinking and sea only, at the current sea setting);
* the note;
* a table of every dry season: label, mid-date, number of images, and mm since 2017.

### 11.5 Statistics panel (left)
* **Measured mode**, for the **focus-area pixels in the current view:**
  * km² sinking > 5 mm/yr;
  * median rate;
  * the share of pixels down more than 2 cm by the chosen season;
  * the number of measured pixels;
  * a bar chart of the fastest-sinking tenth (p10) per season.

  Everything updates as you pan and zoom.
* **Projection mode:**
  * the big numbers (km² below that year's sea, with sinking against the sea alone);
  * an area-against-year chart (ticks 2050, 2100, 2500, 5000, 10k);
  * the milestone years;
  * the sea slider and presets, the "include sinking" switch, and the caveat.
* **Below both:** the legend, and the list of resident reports.

---

## 12. 3D, satellite, theme, offline
* **3D:** the map tilts, and each column is raised.
  * Measured "Since 2017": pixels down more than 10 mm are raised in proportion to how much they sank (× 6).
  * Rate: by the sinking rate (× 22).
  * Projection: by its height above that year's sea (× 45, capped at 15 m of real height).

  Heights are strongly exaggerated; they show pattern, not true scale.
* **Satellite / Map:** switches between Esri World Imagery and the grey canvas.
* **Light / dark theme:** every colour is a CSS token. The basemap changes too.
* **Desktop alerts (bell):** asks the browser for notification permission.
* **Offline fallback:**
  * if the tiles can't load, a **local district outline and area outlines** are drawn instead, with a badge saying so;
  * all libraries and the Inter font are in `vendor/`, so it works with no internet;
  * MapLibre's `load` event never fires without tiles, so a small repaint "nudge" keeps the map drawing until it does.

---

## 13. Phone reports, end to end

1. **On the laptop:** press **Report from phone**. A QR code shows `https://<laptop-wifi-ip>:8443/report`, with the IP
   found automatically.
2. **On the phone (same Wi-Fi):** scan it. The browser warns "connection not private", because the certificate was made
   on the laptop rather than by an authority. Tap **Advanced → Proceed**, once.
3. **Why HTTPS at all:** browsers only give **GPS** to secure pages.
4. **The form** (`report.html`, about 20 seconds, shows "x of 6" progress). It has the same questions as the Kobo form:
   * **location:** GPS (`watchPosition`), or tap or drag the marker on a small map;
   * **what do you see** (9 choices): crack in a building wall · crack or sinking in a floor · building, wall or post
     tilting · door or window starts to jam · crack or dip in a road or compound wall · waterlogging after rain ·
     flooding at high tide · change in well water (level or salt) · other;
   * **since when:** less than 1 year · 1–3 · 3–5 · more than 5 years · don't know;
   * **how serious:** minor · moderate · severe;
   * **getting worse?:** yes · no · don't know;
   * **photo (optional):** resized on the phone to at most 1280 px, JPEG quality 0.8, with a "no faces" hint;
   * **notes**, and **consent** (required).

   **No name and no phone number are asked.**
5. **Sending:** the phone posts the report to `/api/reports`. The server checks it (§15), saves it, and finds the **nearest
   satellite pixel** within 0.0015° (about 160 m) using a grid index. It attaches that pixel's rate, class and verdict.
6. **Live push:** the server sends the new report through **Server-Sent Events** (`/api/stream`), a connection the dashboard
   keeps open, so there is no refresh and no polling. The dashboard then shows:
   * a purple dot with a pulse;
   * a toast: "Severe: crack in a wall · satellite: −11.2 mm/yr here";
   * a chime (the audio starts on the first click, as browsers require);
   * a desktop notification, if allowed;
   * the report in the list. Clicking it shows the resident's report beside **"What the satellite measured here"**.
7. **Back on the phone:** the done screen shows "Received" plus the satellite measurement at that spot.

**Storage:**
* reports go to `reports/reports.json` and photos to `reports/photos/<id>.jpg`;
* `python server.py --list` lists them, and `--remove <id>` deletes one.

**Kobo:** the old KoboToolbox pipeline (`kobo_alerts/`) still works separately. This page is the instant, local version for
live demos.

---

## 14. The server: `server.py`
* **Python standard library only** (tested on Python 3.14): `ThreadingHTTPServer`, `ssl`, `json`, `subprocess` for openssl.
* **Listeners:**
  * `127.0.0.1:8080`: HTTP, laptop only;
  * `0.0.0.0:8443`: HTTPS, for the Wi-Fi.
  * If a port is busy it tries the next ones.
* **Endpoints:**

| Method | Path | What |
|---|---|---|
| GET | `/`, `/index.html`, allowed static files | dashboard files |
| GET | `/report` | phone page |
| GET | `/api/reports` | all reports (JSON) |
| POST | `/api/reports` | new report, with the optional photo |
| GET | `/api/info` | phone URL, HTTPS on/off (for the QR modal) |
| GET | `/api/stream` | Server-Sent Events: each new report as an event |

* **Certificate:**
  * `ensure_cert()` finds the LAN IP;
  * it writes `certs/openssl.cnf` with subjectAltName = that IP, 127.0.0.1 and localhost;
  * it calls openssl (the miniforge copy) once.

  If openssl fails, the server falls back to HTTP.
* **Satellite lookup:** class `Pixels` decodes the same `data/kochi_data.js` in Python and builds a grid index for fast
  nearest-pixel search.
* **Live clients:** a queue per open dashboard. New reports are put on every queue.

---

## 15. Security and privacy
* **Allow-list:** only `index.html`, `report.html`, `manifest.webmanifest` and the folders `css/ js/ vendor/ data/ icons/`
  are served.
  * The certificates, `server.py`, `reports.json` and the photos folder can't be fetched.
  * An earlier version served `/../server.py`; that is why the block-list was replaced by an allow-list.
* **Validation of every report:**
  * consent must be "yes";
  * the location must be inside 76.15–76.50° E, 9.70–10.25° N;
  * every choice must be one of the fixed codes;
  * notes are at most 600 characters and "other" text at most 200;
  * one report per 5 seconds per device (by IP);
  * a photo must really be a JPEG (magic bytes checked).
* **No injection:** all text is HTML-escaped before display (`KG.esc`). The API sends `X-Content-Type-Options: nosniff`.
* **No personal data:** no name, phone number or account.
* **Local only:** nothing leaves the laptop and Wi-Fi except the basemap tile requests.

---

## 16. Testing that was done
All of this was tested in headless Chrome, driven from Node through the Chrome DevTools Protocol:
* load, hover tooltip, click drawer;
* Projection: the year 2600 gives 50.4 km² against 11.7 km²; half the land is below by 2831 against 2985; the 3.3 mm/yr
  preset works;
* 3D in both modes, compare, light theme with Rate colours, satellite;
* offline badge, with the tile servers blocked;
* the live report path: POST → toast → drawer, with satellite value −16.6 mm/yr 4 m away at Edakochi. A POST without
  consent was refused (400);
* QR modal, phone-width dashboard and drawer, and the HTTPS form at phone size;
* the no-blue rule (2026-11-19): 0 blue pixels and 0 non-sinking pixels drawn in the Since 2017 and Rate views, no errors.

The test reports went to a scratch folder and were deleted; the real `reports/` folder started empty.

**Not tested:** a real phone on the Wi-Fi, and the Windows firewall prompt.

---

## 17. Change history

| Date | Change |
|---|---|
| 2026-11-19 | Built and tested; approved by the student ("Everything is working, I like it. Don't touch this.") |
| 2026-11-19 | **No blue:** in `model.js` / `panels.js`, pixels above 0 mm (Since 2017) or at 0 mm/yr and above (Rate) are not drawn, and the legend says so. Projection unchanged. |
| 2026-11-19 | **Address:** `server.py` opens `http://127.0.0.1:8080/` instead of `localhost:8080`, because GeoNode's Docker also listens on `localhost:8080` (IPv6) and the browser reached it ("404 Not Found"). |

---

## 18. Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| "404 Not Found" at `localhost:8080` | GeoNode (Docker) is running and owns `localhost:8080` | open **http://127.0.0.1:8080/**, or close Docker Desktop |
| Old colours still visible | browser cache | Ctrl + F5 |
| Grey outlines instead of a map | no internet | expected: offline fallback; everything else works |
| Phone can't open the page | not on the same Wi-Fi, or the firewall blocked Python | same network; allow Python on Private networks |
| Phone says "not private" | self-signed certificate | Advanced → Proceed (once) |
| No GPS on the phone | permission refused, or HTTP mode | allow location, or tap the map to place the report |
| No desktop alert | notifications not allowed | press the bell and allow |
| Port in use | another program | `python server.py --port 8090` |

---

## 19. Limitations
* **The numbers are the published results:** relative to Kakkanad, ±1.5 mm/yr zero uncertainty, 80 m pixels, no claims
  south of 9.86° N.
* **The projection** is straight-line arithmetic, not a forecast. DeltaDTM heights have decimetre errors, and sea defences
  and tides are ignored.
* **The phone page only works on the same Wi-Fi** as the laptop, with a one-time certificate warning. It is not a public
  web service.
* **Reports are stored on the laptop.** There are no accounts or moderation; remove bad ones with `--remove`.
* **Basemap tiles need internet.** Without it the map is plain outlines.

---

## 20. Dashboard v1 (GeoNode) vs v2

| | v1: GeoNode dashboard 29 | v2: Kochi Ground Watch |
|---|---|---|
| Stack | GeoNode 5.1 + GeoServer + PostGIS in 9 Docker containers | one folder: Python server + browser |
| Data access | WMS/WFS from GeoServer | packed file, all in the browser |
| Pixels | rendered by GeoServer as images | 85,639 GPU columns, recoloured instantly |
| Time | Timeline on map 37 only; the dashboard is fixed at 2024 | one slider, 2017 → 10,000, with play |
| Click | GetFeatureInfo popup, one pixel | drawer with charts, projection, compare, CSV |
| Projection | 2030 / 2050 per area | any year, per pixel, adjustable sea rate |
| 3D | no | yes |
| Offline | no | yes (fallback basemap) |
| Reports | Kobo → watcher every 2 min → GeoNode layer | phone → server → live in about 1 s |
| Standards (OGC) | yes: WMS, WFS, SLD, catalogue | no (a custom app) |
| Best for | the official, standards-based portal and catalogue | live demos, exploration, presentation |

Both use the same published results, so their numbers agree.
