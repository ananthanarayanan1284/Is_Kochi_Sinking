# Kochi Land Subsidence Web GIS: design of the portal

This file explains how the web portal looks and why: the study area, the pages, the colours, the fonts, the popups, the dashboard
and the map styling. Everything here comes from the files that built the live portal:

| File | What it controls |
|---|---|
| `../geonode_package/styles/*.sld`, `../geonode_package/focus/styles/*.sld`, `../geonode_package/projection/*.sld` | All map colours, line styles and labels (one SLD style per layer, served by GeoServer) |
| `publish_scripts/gnmap.py` | Shared map settings: layers, backgrounds, map centre and zoom |
| `publish_scripts/s14_focus_maps.py`, `s20_yearly_80m_publish.py`, `s26_pixel_info_publish.py`, `s30_projection_publish.py` | The maps and which layers they show |
| `publish_scripts/s28_popup_design.py`, `s30_projection_publish.py` | The click popups (HTML and CSS templates) |
| `publish_scripts/s31_dashboard_look.py` | The dashboard: widgets, layout and chart colours |
| `publish_scripts/s21_story_80m.py`, `s24_story_cleanup.py`, `s30_projection_publish.py` | The GeoStory chapters |
| `../geonode_package/kobo/kochi_ground_report.xlsx` | The mobile report form (KoboToolbox) |

**No custom web code.** The portal is built on **GeoNode 5.1.0** (with its MapStore map viewer), **GeoServer 2.28.5** and
**PostgreSQL 15 / PostGIS 3.5**, all running in Docker Desktop. Every page is a standard GeoNode resource, so it has a catalogue
entry with a title, abstract and keywords. Each layer is also a standard OGC web service (WMS for maps, WFS for data), so the same
layers open in QGIS without any extra work.

---

## 1. Study area

![Study area of the portal](design/study_area.png)

*Figure: where the study area sits in Ernakulam district (left), the study area and the focus area on the 80 m InSAR grid
(middle) and the named areas used in the portal (right). Drawn from the published layers by `design/make_study_area_fig.py`.*

| Item | Value |
|---|---|
| Location | Kochi (Cochin) coast, Ernakulam district, Kerala |
| Study area (InSAR processing window) | 76.20–76.43° E, 9.78–10.18° N, about 25 × 44 km |
| Focus area (where the portal opens) | 76.20–76.33° E, 9.86–10.05° N, about 14 × 21 km |
| Measured 80 m pixels | 90,255 in the study area, 19,541 in the focus area |
| Satellite data | Sentinel-1, descending track 165, 26 dry-season dates, 2017–2024 |
| Zero reference | Kakkanad: higher, firm laterite ground, treated as stable |

**Why the portal opens on a focus area.** The focus area holds 84 % of the pixels sinking faster than 5 mm/yr north of 9.86° N,
and 23.9 of the 24.5 km² of confirmed risk zones (97 %). Only 0.2 % of its pixels show apparent rising. The whole study area is
still published (map 36), so nothing is hidden. South of 9.86° N, two independent sets of images disagree (r = 0.01), so no claim
is made there.

**The named areas.** The 17 named areas (Fort Kochi, Willingdon Island, Edakochi / Kumbalam, Kumbalangi and others) are the
places people in Kochi know. They are used for the circles, charts, ranking table and projections, so a reader can find their
own neighbourhood without reading coordinates.

---

## 2. The pages

All pages are at `http://localhost/` while GeoNode is running (start it with `START_GEONODE.bat`).

| Page | Address | Who uses it | Layout |
|---|---|---|---|
| **Main map** (focus area) | `/catalogue/#/map/20` | Public | Full-screen map with a layer list. Click any pixel for its details. |
| **Full study area** | `/catalogue/#/map/36` | Public | The same map over the whole study area |
| **Year by year** | `/catalogue/#/map/37` | Public | Full-screen map with a **Timeline** bar at the bottom: one frame per dry season, 2017 to Dec 2024 |
| **Time slider, named areas** | `/catalogue/#/map/21` | Public | Circles for the named areas that change over the 26 image dates |
| **If trends continue** | `/catalogue/#/map/42` | Public | Circles labelled with the relative sea-level rise by 2050 (cm) |
| **GeoStory** "Is Kochi Sinking?" | `/catalogue/#/geostory/28` | Public, non-experts | A scrolling story: text on the left, live maps filling the screen behind it |
| **Dashboard** | `/catalogue/#/dashboard/29` | Planners, faculty | Map, two counters, three charts and a table on one screen |
| **Documents** | ids 22–27 | Public | The six report figures used in the GeoStory |
| **Catalogue** | `/catalogue/#/` | Everyone | Search and browse all datasets, maps, stories and documents |

All pages share GeoNode's header: the menu (All resources, Datasets, Documents, Maps, GeoStories, Dashboards) on the left, and
search, language and sign-in on the right. Visitors do not need an account to view anything; only the administrator can edit.

---

## 3. Colours

The colours are set once, in the SLD style of each layer. The same few reds, the same grey and the same blue are used in every
layer, popup and chart, so the reader only has to learn one colour language.

### 3.1 Main scale: significant vertical movement

Used by `kochi_focus_movement_class` (the main layer), `kochi_movement_class` (full area), `kochi_points`, and the class badge in
the click popup:

| Class | Meaning | Colour |
|---|---|---|
| 1 | sinking more than 10 mm/yr | `#8E0D1F` dark red |
| 2 | sinking 5–10 mm/yr | `#D6604D` red |
| 3 | sinking 3–5 mm/yr (likely) | `#F4A582` salmon |
| 4 | no significant movement (within ±3 mm/yr) | `#E3E3E0` light grey |
| 5 | apparent rising more than 3 mm/yr | `#4393C3` blue |

**Why grey and not white or green for "no significant movement":** the measurement noise is about ±1.6 mm/yr, so anything within
±3 mm/yr cannot be told apart from zero. Grey says "measured, nothing proven", while white is kept for "not measured". Green is
not used, because it would suggest the ground is "safe", which the data cannot prove.

**Why only three reds:** red means sinking, and darker means faster. The three steps match the scientific limits (3 mm/yr is the
detection limit, 5 mm/yr is about three times local sea-level rise, 10 mm/yr is the fastest class). The colours are based on the
ColorBrewer RdBu palette, which is readable by people with the common types of colour blindness.

### 3.2 Velocity in mm/yr (finer scale)

Used by `kochi_velocity_mm_yr`, `kochi_focus_velocity_mm_yr`, the independent check `kochi_focus_check_mm_yr` and the named-area
circles `kochi_areas` (75 % opaque, dark grey `#333333` outline 1.2 px):

| mm/yr | Colour |
|---|---|
| sinking more than 10 | `#B2182B` |
| sinking 6–10 | `#D6604D` |
| sinking 3–6 | `#EF8A62` |
| sinking 1.75–3 | `#FDDBC7` |
| stable (±1.75) | `#F0F0EE` |
| rising 1.75–3 | `#D1E5F0` |
| rising 3–6 | `#67A9CF` |
| rising more than 6 | `#2166AC` |

The 1.75 mm/yr step is local sea-level rise at Kochi, so the lightest red means "sinking faster than the sea is rising".

### 3.3 Movement since 2017 (mm)

Used by the year-by-year layer `kochi_focus_yearly_80m`, the time slider layer `kochi_areas_time` and the 2017–2024 total
`kochi_focus_cumulative_mm`:

| mm since the 2017 dry season | Colour |
|---|---|
| below −60 | `#67001F` |
| −60 to −40 | `#B2182B` |
| −40 to −20 | `#D6604D` |
| −20 to −10 | `#F4A582` |
| −10 to +10 | `#F0F0EE` |
| +10 to +20 | `#92C5DE` |
| above +20 | `#4393C3` |

The ±10 mm grey band covers the season-to-season noise of about 1 cm, so single-season wobbles stay grey.

### 3.4 If trends continue: relative sea-level rise by 2050

Used by `kochi_projection_2050` (fill 85 % opaque, `#333333` outline 0.8 px):

| Rise by 2050 | Colour |
|---|---|
| under 6 cm (about the sea alone) | `#F0F0EE` |
| 6–10 cm | `#FDDBC7` |
| 10–15 cm | `#F4A582` |
| 15–25 cm | `#D6604D` |
| 25 cm or more | `#8E0D1F` |

### 3.5 Other map colours

| Item | Style |
|---|---|
| Confirmed risk zones (below 10 m and sinking > 5 mm/yr) | Fill `#8E0D1F` at 55 %, near-black outline `#1A1A1A` 1.2 px |
| Focus area | Dashed navy line `#1F3A5F`, 2.5 px, dashes 8–4, no fill |
| Study area | Dashed line `#0E2A3B`, 2 px, dashes 10–5 (the first, smaller study area: grey `#7F8C8D`, 1.2 px, dashes 4–4) |
| South of 9.86° N, "not claimed" | Grey fill at 25 %, dashed brown-orange outline `#A8471F` |
| Validation sites (airport, tide gauge, Kakkanad) | Orange outline `#F2A65A`, 3 px, with the site name |
| Land below 10 m (DeltaDTM) | Blue `#2C7FB8` at 45 % |
| Ernakulam district | Grey outline `#555555`, 2 px |
| Click layer `kochi_pixel_info` | White at 1 % opacity: invisible, but it answers clicks |

### 3.6 Dashboard chart colours

| Chart | Bar or line colour |
|---|---|
| Median movement by neighbourhood | `#D6604D` |
| Year by year | `#B2182B` |
| Relative sea-level rise by 2050 | `#8E0D1F` |

The charts use the same reds as the map, from lighter to darker as the message gets more serious.

---

## 4. Fonts and text

The portal keeps GeoNode's own interface font, which was not changed. The popups set only sizes and weights, so they always match
the rest of the page.

**Map labels** are drawn by GeoServer inside the map image:

| Label | Font |
|---|---|
| Named areas and validation sites | Arial, 11 pt, bold, near-black `#1A1A1A`, with a 1.5 px white halo |
| Projection circles ("32.2 cm") | Sans-serif, 12 pt, bold, `#111111`, with a 2 px white halo |

The white halo keeps labels readable on both the dark red zones and the light background map.

**Popup text:**

| Element | Size and weight |
|---|---|
| Normal popup text | 13 px, line height 1.4, `#222` |
| Verdict line ("Sinking about … mm/yr", "No significant movement (… mm/yr)") | 18 px, bold |
| Place and coordinates | 12 px, grey `#666` |
| Tile labels | 11 px, grey |
| Tile values | 14 px bold (15 px in the projection popup) |
| Small section headings ("YEAR BY YEAR", "RISK") | 11 px, weight 600, UPPERCASE, letter spacing 0.04em, grey `#888` |
| Footnote | 11 px, grey `#888` |

The small uppercase grey headings separate the parts of the popup without taking space. The large bold verdict gives the answer
first, and the details follow underneath.

**Wording.** All titles, popups and story text use plain words: "sinking", "not significant", "land below 10 m". Each place
where a reader could over-read a result has a short caution. For example, the year-by-year pages say the steeper drop after 2021
is not evidence of acceleration, and the 2050 pages say "a straight-line extension, not a forecast".

---

## 5. Components

### 5.1 Click for details (main popup)

Clicking anywhere on maps 20, 36 or 37 opens one panel for the 80 m pixel under the cursor:

1. **Class badge:** a rounded pill (12 px radius) in the class colour from 3.1. It has white text on the dark classes and dark
   text on the light ones.
2. **Verdict:** one bold line, then the nearest named area with latitude and longitude.
3. **Three tiles** in a row (CSS grid, 6 px gap, light background `#f5f4f0`, 6 px radius): vertical rate ± uncertainty, total
   2017–2024, and the independent check.
4. **Year by year:** a small line chart (SVG), with a red line `#B2182B` and a dot per dry season. It always uses the same scale
   (+20 to −80 mm, gridlines every 20 mm, a dashed zero line), so two pixels can be compared by eye. The values are listed
   underneath.
5. **Risk:** land below 10 m, confirmed risk zone, relative sea-level rise.
6. **Note box:** a reliability note on a light sand background `#f3f0e8` with a 3 px left border `#b8a77a`. It says
   "confirmed" or "not confirmed" by the independent images, "noise" for apparent rising, and "not claimed" south of 9.86° N.
7. **Footnote:** "80 m pixel, Sentinel-1 2017–2024, vertical, relative to Kakkanad. Values within ±3 mm/yr are not
   significant."

![Click popup](report/geonode_screenshots/26_click_details_new_design.png)

**One pixel per click.** Only the invisible click layer answers clicks; all other layers are set to `queryable: false`. Its
search radius is one screen pixel (`buffer: 1`) and it returns at most one feature (`feature_count: 1`). A click therefore gives
exactly one result on land and "no information" on water, at any zoom. Without these settings it returned up to nine neighbouring
pixels. With the radius alone, a click on the border between two pixels still returned 2, and on a corner up to 4, because when
zoomed out an 80 m pixel is only about 2 screen pixels wide.

### 5.2 Projection popup

On map 42 and in the GeoStory, a click on a circle shows the area name, then three tiles: the rise by 2050 (on a light red tile
`#f6e3df`), the sea alone, and "times the sea". Below them are the 2030 and 2050 values, the land movement, a significance note
and the caution text. It uses the same layout and sizes as 5.1, so the two popups look like one family.

### 5.3 Where things sit on a map

GeoNode's map viewer places the tools as follows:

| Position | Element |
|---|---|
| Top left | Layers button (layer list with on/off, opacity and legend) |
| Top right | "Search by location name" box, settings, menu |
| Right edge | Print, open catalogue, measure |
| Bottom right | Zoom + / −, 3D, more tools |
| Bottom left | Background map switcher |
| Bottom bar | Scale bar, scale selector, coordinate system (EPSG:3857) |
| Bottom (time maps only) | Timeline with play, step and the date |

The legend for each layer comes from its SLD rule titles, so the legend text is the same plain wording as section 3.

### 5.4 Layers in each map

**Main map (20)**, opening at 76.265° E, 9.955° N, zoom 12:

| Layer | On at start | Opacity |
|---|---|---|
| Significant movement, focus area | yes | 70 % |
| Confirmed risk zones, focus area | yes | 100 % |
| Focus area outline | yes | 100 % |
| Validation sites | yes | 100 % |
| Named areas (circles) | yes | 100 % |
| Click for details (invisible) | yes | 100 % |
| Ground reports from residents (purple dots, top layer) | yes | 100 % |
| Full-area layers: movement class, "not claimed" south, confirmed zones, measured points | no (can be switched on) | |

**Year by year (37):** focus area outline, the 80 m year-by-year layer with time, named areas (off) and the click layer. It opens on
the 2024 dry season, because GeoNode keeps Play disabled while the Timeline sits on the first date.

**Time slider (21):** study area outline and the named-area circles over 26 dates. It opens on 23 December 2024.

**If trends continue (42):** significant movement at 45 % (as a faint background), the focus area, and the projection circles. The
circles are drawn as a single image (`singleTile`), because labels were cut where map tiles meet.

**Background maps:** GeoNode's standard list; OpenStreetMap is the default.

### 5.5 Dashboard (29)

One screen, on a 6-column grid:

```
+-------------------------------+---------------------+
|                               | Counter: confirmed  |
|                               | land at risk, whole |
|  Map: focus area              | study area (km2)    |
|  (movement class, risk zones, +---------------------+
|   focus box, validation sites,| Counter: inside the |
|   named areas)                | focus area (km2)    |
|                               +---------------------+
|                               | Bar chart: median   |
+-------------------------------+ movement by         |
|  Bar chart: year by year,     | neighbourhood,      |
|  pixels in view (mm)          | most sinking first  |
+-------------------------------+---------------------+
|  Map: year by year, fixed on  | Text: what the map  |
|  the 2024 dry season (80 m)   | shows, colour key,  |
|                               | link to map 37 with |
|                               | the Timeline        |
+-------------------------------+---------------------+
|  Bar chart: relative sea-level rise by 2050 (cm)    |
+-----------------------------------------------------+
|  Table: neighbourhood ranking                       |
+-----------------------------------------------------+
```

* **Year-by-year map:** a dashboard cannot hold a Timeline, so this map is fixed on the 2024 dry season (the same layer and date
  that map 37 opens on). The text box beside it gives the colour key in centimetres and a link, "Open the year-by-year map with
  the Timeline", to play 2017 to 2024.
* **Counters** show one number with one decimal (24.5 and 23.9 km²). They add up the polygon areas of the confirmed zones.
* **Charts and table follow the map.** When the map is panned or zoomed, the charts and the table recompute for what is in view.
  The counters stay fixed, because they are headline totals.
* **Ranking order:** the bars run from most sinking (01 Edakochi / Kumbalam) to stable (16 Kakkanad). The order is set with
  numbered labels, because GeoNode 5.1 otherwise sorts bars alphabetically.
* **The table** title carries a short key to its column names (`med_mm`, `p10_mm`, `risk_pct`, `hc_pct`), because GeoNode 5.1 does
  not rename table columns.

![Dashboard](report/geonode_screenshots/30_dashboard_with_year_map.png)

### 5.6 GeoStory (28)

The GeoStory is the page for a general reader. It has three kinds of section:
* **Title:** full screen, with a map behind the title.
* **Paragraph:** text and figures on a plain page.
* **Immersive:** a small text column on the left, scrolling over a live map that fills the screen. The map changes with each frame.

| # | Section | Type | What the reader sees |
|---|---|---|---|
| 1 | Is Kochi Sinking? | Title | Cover over the focus-area map |
| 2 | How it was measured | Paragraph | Short method text, interferogram and corrections figures |
| 3 | Where Kochi sinks | Immersive | Movement class, risk zones and focus box |
| 4 | Year by year | Immersive, 4 frames | 2017, 2019, 2022 and 2024 dry seasons at 80 m |
| 5 | Neighbourhoods | Immersive | Named-area circles and the ranking figure |
| 6 | Land at risk | Immersive | Confirmed risk zones (about 25 km²) |
| 6b | If trends continue | Immersive | Projection circles for 2050 |
| 7 | How sure are we | Immersive, 4 frames | Independent re-measurement, airport check, tide gauge check, limits |
| 7b | The evidence | Paragraph | The three validation figures |

Each frame links to the full map (for example "Open the year-by-year map"). A GeoStory cannot hold a Timeline, so "Year by year"
shows four fixed seasons instead.

### 5.7 Mobile report form (KoboToolbox)

The form lets residents report what they see on the ground. It is built as an XLSForm and runs in the KoboCollect app or in a
phone browser.

* The questions, in this order: location (GPS point), what do you see, since when, how serious, is it getting worse, photo
  (optional), anything else, consent.
* The "What do you see?" choices are written in everyday words: crack in a wall, crack or sinking in a floor, tilting, door or
  window starts to jam, crack or dip in a road, waterlogging after rain, flooding at high tide, change in well water, other.
* Severity has three levels with examples ("Minor: hairline crack, small puddles"; "Severe: unsafe, frequent flooding").
* **No personal data:** the form asks for no name or phone number, and the photo hint says not to photograph faces.
* **Consent:** a report can only be sent if the person agrees that it may be shown on a public map. Otherwise the form shows "Reports
  can only be sent if they may be shown on the map."
* **From the phone to the map:** KoboToolbox stores reports in the project's Data page and sends no alert by itself. A small
  watcher on the laptop (`kobo_alerts/KOBO_WATCH.bat`) checks for new reports every 2 minutes and shows a Windows notification
  for each one. It also adds the report to the layer "Ground reports from residents" (dataset 43), the top layer of the main map.
* **Report markers:** circles in purple, by severity (severe `#6A1B9A`, 16 px; moderate `#AB47BC`, 13 px; minor `#E1BEE7`, 11 px),
  with a white or purple edge. Purple is used on purpose: it never looks like the red-to-blue subsidence scale underneath.
* **Report popup:** the same layout as 5.1. It has a severity badge, the problem as the headline, three tiles (since, getting
  worse, reported), and then "What the satellite measured here", which gives the rate, class, land below 10 m and risk zone of the
  80 m pixel at that spot. The resident's notes appear in a light purple note box (`#f3eef6`, left border `#AB47BC`). Text typed by
  residents is shown as plain text.

---

## 6. Layout and spacing

* **Popups:** at most 380 px wide, so they never cover most of the map on a laptop screen.
* **Inside the popups:** small spacing steps between 2 and 12 px. Tiles have a 6 px gap and 6–8 px padding, and each section
  heading has 12 px of space above it.
* **Rounded corners:** 4 px for the note box, 6 px for tiles, 12 px for the class badge.
* **Dashboard:** a 6-column grid. The map takes 4 columns and the counters and ranking chart take 2. The wide charts and the table
  span all 6.
* **GeoStory:** the text column is "small" and sits on the left, so most of the screen shows the map. Map backgrounds fill the
  screen ("cover").
* **Map views:** the main map and the year-by-year map open on the same view (76.265° E, 9.955° N, zoom 12), so moving between
  them does not jump around.

---

## 7. Small practical details

* **Starting the portal:** `START_GEONODE.bat` starts Docker Desktop and the nine containers in order (database, redis, memcached,
  GeoServer config, GeoServer, Django, Celery, nginx, letsencrypt), waits until the site answers and opens the main map. Never
  run `docker compose down -v`, because it deletes all published data.
* **Localhost only:** the portal runs on this laptop at `http://localhost/` and is not on the internet.
* **Styles:** when uploading a style to GeoNode 5.1, the SLD must also be sent as `sld_file`. Otherwise the upload reports
  success but the style is not applied. Each style was checked against what GeoServer actually serves.
* **Titles:** GeoNode 5.1 turns commas in titles into `_`, so titles use " - " instead.
* **Time layers:** the date field must be a real date (`DateTime` in a GeoPackage), not text. Otherwise GeoNode does not offer
  it for the Timeline.
* **Bar colours:** GeoNode 5.1 reads a bar's colour from `style.marker.color`; a colour set anywhere else is ignored.
* **Checked in:** Chrome on a computer. The GeoNode pages have not been tested on a phone.
