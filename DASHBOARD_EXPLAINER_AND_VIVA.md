# How my dashboard works (Kochi Ground Watch) and viva questions

Study notes for explaining `dashboard_v2/`. Nothing in the dashboard was changed to make these notes.

---

## Part 1: The explainer

### 1. The big picture

```
OpenSARLab (MintPy SBAS results)
        │
        ▼
geonode_package/  (pixel_info.gpkg + DeltaDTM height tif + vectors)
        │   build/make_data.py   (run once, offline)
        ▼
data/kochi_data.js + data/vectors.js   (packed data, ~1.9 MB)
        │   loaded by the browser
        ▼
index.html  ── MapLibre (basemap) + deck.gl (85,639 pixels) + SVG charts
        ▲
        │   live push (Server-Sent Events)
server.py  ◄── POST /api/reports ◄── report.html on a phone (same Wi-Fi, HTTPS)
```

There are three parts:
1. **The data step (Python, offline):** turns my published results into one compact file.
2. **The dashboard (browser):** draws the map, the timeline, the charts and the projection.
3. **The server (Python standard library):** serves the pages, receives phone reports and pushes them live to the map.

No GeoNode, GeoServer or database is needed. It runs on one laptop and works without internet.

### 2. The data step: `build/make_data.py`

- It reads `kochi_pixel_info.gpkg`, which has 90,255 pixels of 80 m with:
  - rate and uncertainty;
  - total since 2017;
  - class, verdict and independent check;
  - area name, risk zone, note;
  - the cumulative value for each dry season, 2018–2025.
- It **drops every pixel south of 9.86° N** (4,616 pixels), because my two independent image sets disagree there. 85,639 pixels remain.
- It joins the **ground height now** from `kochi_height_now_m.tif` (DeltaDTM, UTM 43N, 80 m). Each pixel's lat/lon is converted to UTM to find its height cell.
- It packs the numbers as typed arrays (Float32, Int16, Uint8), gzips them and stores them as base64 inside a JS file.
- Repeated popup texts are stored once in a dictionary, and each pixel stores only a small number pointing to its text. The texts are shown **word for word** as in the approved GeoNode popup.
- **It checks itself:**
  - 50 random pixels decode back to exactly the gpkg values;
  - the 2050 numbers reproduce notebook 12: focus area below 1 m is 11.47 km² now and 19.40 km² in 2050, against 19.42 km² in the notebook.

**Why pack it?** 85,000 pixels as GeoJSON would be tens of MB. Packed, it is about 1.9 MB and loads in a second. The browser unpacks it with the built-in `DecompressionStream`.

### 3. The map: MapLibre + deck.gl

- **MapLibre GL JS** draws the background map:
  - Esri dark or light grey, satellite, or streets;
  - **offline fallback:** if the tiles don't load, a local district outline and area outlines are drawn instead, with a badge saying so.
- **deck.gl** draws the 85,639 pixels on the GPU. A `ColumnLayer` makes a 4-sided column turned 45°, which looks like an exact 80 m square from above.
- **Why not Leaflet?** Leaflet draws with the CPU (DOM/canvas). 85,000 squares that recolour on every slider move would lag. deck.gl uses WebGL, so recolouring is instant and 3D is free.
- **Dimming:**
  - pixels inside the focus box have full colour;
  - pixels outside are drawn faded and greyed;
  - nothing is drawn south of 9.86° N, and a dashed limit line is labelled.
- **Hover and click:** on each mouse move, MapLibre gives the screen position and deck.gl's `pickObject` returns which pixel is under it.
  - Hover → small tooltip.
  - Click → detail drawer.

### 4. The timeline

One slider with two parts:

| Part | Years | Colour means |
|---|---|---|
| **Measured** | 2017 → 2024-25 dry seasons | ground movement since the 2017 dry season (mm), from my SBAS time series |
| **Projection** | 2025 → 10,000 (log-like scale) | ground height above the sea level of that year (m); blue = below the sea |

"Rate" mode colours by the 2017–2024 average rate class instead. ±3 mm/yr counts as no significant movement.

### 5. The projection formula (must know)

For each pixel:

```
sink = (vel < -3) ? -vel : 0            # only significant sinking counts; apparent rising -> 0
rate = sea_rate + (with_sinking ? sink : 0)    # mm/yr
height_in_year_T = h_now - rate × (T - 2025) / 1000     # metres above that year's sea
year_ground_meets_sea = 2025 + h_now × 1000 / rate
```

**Example:** a pixel 0.5 m above the sea, sinking 10 mm/yr, sea rising 1.75 mm/yr:
rate = 11.75 mm/yr → 500 / 11.75 ≈ 43 years → about **2068**.
With the sea alone: 500 / 1.75 ≈ 286 years → about **2311**.

**It is arithmetic, not a forecast, because:**
- it is a straight line at today's rates;
- compaction usually slows over time, while sea-level rise is speeding up;
- DeltaDTM heights are uncertain by a few decimetres;
- sea walls, bunds and tides are not included.

The left panel adds the pixel areas (each 80 × 80 m = 0.0064 km²) below the sea in the chosen year. It also finds the year when 10 %, 25 %, half and 90 % of the measured focus area would be below.

**The sea slider:**
- 1.75 mm/yr is the Kochi tide-gauge value;
- 3.3 mm/yr is the global average;
- higher values are scenarios.

### 6. The pixel drawer, 3D and compare

- **The drawer shows:**
  - the GeoNode popup texts;
  - rate ± σ;
  - the independent check;
  - the total and the height;
  - a season chart with a trend line and ±σ band;
  - the year the ground reaches the sea, plus a height-against-year chart.
- **3D:**
  - in Measured mode, columns rise by how much each pixel sank;
  - in Projection mode, by its height above that year's sea;
  - heights are exaggerated so they can be seen.
- **Compare:** pin two pixels (A and B) to see them side by side.
- **Download CSV:** saves the numbers and the season series.

### 7. Phone reports (instead of the Kobo step for live demos)

1. Press **Report from phone**. A QR code shows the laptop's Wi-Fi address.
2. The phone opens `report.html` over **HTTPS**. Browsers allow GPS only on secure pages, so `server.py` makes a self-signed certificate once with openssl. The phone shows a "not private" warning once.
3. The form has the same questions as the Kobo form `kochi_ground_report`:
   - location (GPS, or tap the map);
   - what you see, since when, how serious, getting worse;
   - optional photo, resized on the phone;
   - notes;
   - consent (required).

   No name or phone number is asked.
4. The phone sends `POST /api/reports`. The server checks the report:
   - consent is given;
   - the location is inside the Kochi box;
   - the answers are valid choices;
   - at most one report per 5 seconds per phone;
   - a photo must be a real JPEG.

   It then saves the report to `reports/reports.json` and **finds the nearest satellite pixel**.
5. The server pushes the report to every open dashboard through **Server-Sent Events** (`/api/stream`): one long-open HTTP connection on which the server can send messages at any time.
6. The dashboard shows a purple dot (darker = more severe), a toast, an optional desktop alert, and "what the satellite measured here". The phone shows the same satellite number after sending.

**Security choices:**
- the server only serves an allowed list of files, so it can't leak `server.py` or the reports file;
- all text is escaped before display, so a report can't inject HTML.

---

## Part 2: Likely viva questions with answers

### About the data and science

**Q1. Where do the numbers on the map come from?**
From my Sentinel-1 SBAS processing with MintPy on OpenSARLab, published as `geonode_package`. The dashboard does no new processing. It only displays those results.

**Q2. Why is the south missing?**
South of 9.86° N my two independent image sets disagree, so I can't trust the result there. I chose to erase it rather than show doubtful values.

**Q3. Why are some pixels faded?**
The focus box is where the analysis is strongest and validated. The rest of the study area is shown faded for context only.

**Q4. What does "±3 mm/yr no significant movement" mean?**
Rates smaller than about ±3 mm/yr are within the noise of the measurement. So I don't call them sinking or rising.

**Q5. Why is rising ground treated as zero in the projection?**
Small positive values are mostly noise, not real uplift. Projecting them would make land seem to "escape" the sea, which isn't supported.

**Q6. How is the ground height known?**
From DeltaDTM, a global coastal terrain model with a few decimetres of uncertainty. It is joined to each pixel by coordinates.

### About the projection

**Q7. Explain the formula.**
Years until the ground meets the sea = height ÷ (sea-rise rate + sinking rate). Add that to 2025.

**Q8. Is this a prediction? Will Kochi really be underwater in year X?**
No. It is plain arithmetic: what happens *if today's rates simply continued*. Compaction usually slows, sea-level rise is accelerating, and defences and tides are ignored. It shows the scale of the problem, not a date.

**Q9. Why does the timeline go to the year 10,000?**
To show where the straight-line calculation ends for every pixel, including slow ones. The scale is log-like, so the near future gets most of the slider.

**Q10. Why 1.75 mm/yr as the default?**
It is the Kochi tide-gauge trend. 3.3 mm/yr (the global average) and higher values are there for comparison.

**Q11. How did you check the projection is correct?**
The same maths reproduces notebook 12's 2050 result: 19.40 km² against 19.42 km² below 1 m.

### About the technology

**Q12. Why MapLibre and deck.gl, not Leaflet or GeoNode?**
- 85,000 pixels must recolour instantly when the slider moves. deck.gl does that on the GPU; Leaflet would lag.
- MapLibre is the open-source vector/raster map engine that deck.gl overlays on.
- GeoNode needs a heavy server stack. This runs from one folder.

**Q13. How does clicking a pixel work?**
MapLibre reports the mouse position. deck.gl's `pickObject` finds the pixel drawn at that spot and gives its index. The drawer reads that index's values from the unpacked arrays.

**Q14. How is the data so small and fast?**
Typed arrays plus gzip plus base64 in one JS file, about 1.9 MB. Repeated texts are stored once in a dictionary.

**Q15. How does it work offline?**
- All libraries and the Inter font are stored in `vendor/`.
- If the basemap tiles fail, local outlines are drawn instead.
- Phones only need the laptop's Wi-Fi.

**Q16. How does a phone report appear instantly?**
The phone POSTs it to `server.py`. The server saves it and pushes it to the dashboard through Server-Sent Events, a connection the browser keeps open. There is no page refresh or polling.

**Q17. Why HTTPS, and why the warning on the phone?**
Browsers only give GPS to secure (HTTPS) pages. The certificate is self-signed on my laptop rather than issued by an authority, so the phone warns once.

**Q18. How do you protect privacy and stop bad input?**
- No name or phone number is collected, and consent is required.
- The location must be inside Kochi and the answers must be valid choices.
- There is a rate limit per phone, and a photo must be a real JPEG.
- Text is escaped before display.
- Only listed files are served.

**Q19. How is a report linked to the satellite data?**
The server finds the nearest 80 m pixel within about 150 m of the report location. It attaches that pixel's rate and verdict.

**Q20. How does this relate to your Kobo form?**
It asks the same questions as `kochi_ground_report`. Kobo is still my main field pipeline. This page is an instant, local version for live demos.

### About your role (answer honestly)

**Q21. Did you write all this code yourself?**
Suggested honest answer: "I designed the dashboard and decided every feature: what to show, erasing the south, the projection approach, the phone reporting. I built it with an AI coding assistant, then tested it and checked its numbers against my own processing results."

**Q22. What would you improve?**
- Use a non-linear (slowing) compaction model and IPCC sea-level scenarios instead of straight lines.
- Add buildings and population exposure.
- Host it online with a proper certificate.
- Add more validation (GNSS or levelling).

---

## Quick numbers to remember

| Item | Value |
|---|---|
| Pixels shown | 85,639 (80 m), after dropping 4,616 south of 9.86° N |
| Pixel area | 0.0064 km² |
| Measured period | dry seasons 2017 → 2024-25 |
| "No significant movement" | within ±3 mm/yr |
| Default sea rise | 1.75 mm/yr (Kochi); 3.3 global |
| Focus area below 1 m | 11.47 km² now → 19.40 km² in 2050 (notebook 12: 19.42) |
| Libraries | MapLibre GL 4.7.1, deck.gl 9.1.14, Python standard library server |
