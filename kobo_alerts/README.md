# Kobo alerts: see every new ground report on your laptop and on the GeoNode map

KoboToolbox does not send the form owner an alert when a report arrives. This folder adds that:

* **A Windows notification** for each new report: what was seen, how serious, the place, and what the satellite measured there.
* **A purple dot on the GeoNode main map** (`http://localhost/catalogue/#/map/20`, layer "Ground reports from residents"). Click
  it to see the full report next to the satellite value for that 80 m pixel. Dark purple means severe, mid purple moderate, and pale
  purple minor.

| File | What it does |
|---|---|
| `KOBO_SETUP.bat` | One-time setup: asks for your Kobo API key and finds the form |
| `KOBO_WATCH.bat` | Checks Kobo every 2 minutes; keep its window open (minimised is fine) |
| `kobo_watch.ps1`, `kobo_setup.ps1` | The scripts behind the two buttons |
| `kobo_to_geonode.py` | Sent into the GeoNode container to look up the satellite value and add the report to the map |
| `state/progress.json` | Created on the first run; remembers the last report seen (no secrets) |

Your API key is stored **encrypted for your Windows account only**, in `%APPDATA%\KochiKobo\kobo_key.dat`. It is never shown,
never printed, and never saved in this project folder.

---

## Step by step

### 1. Put the form on KoboToolbox (skip if already done)

1. Log in at https://kf.kobotoolbox.org.
2. Click **NEW**, then **Upload an XLSForm**, and choose `geonode_package\kobo\kochi_ground_report.xlsx`.
3. Name the project **Kochi ground sinking report** and click **Create project**.
4. Click **DEPLOY**. The form must be deployed, or nobody can send reports.
5. To fill it on a phone: open the **FORM** tab, then **Collect data**, choose **Online-Offline (multiple submission)**, and
   **Copy** the link. Open that link on the phone and save it to the home screen. The KoboCollect app also works.

### 2. Copy your Kobo API key

1. In KoboToolbox, click your **profile icon** (top right), then **Account Settings**, then **Security**.
2. Next to **API Key**, click **Display** and copy the key.
   (Another way: while logged in, open https://kf.kobotoolbox.org/token/?format=json and copy the text inside the quotes after
   `"token":`.)
3. Do not paste the key into any file, chat or message.

### 3. Run the setup once

1. Double-click **`KOBO_SETUP.bat`**.
2. Press **Enter** for the server (kf.kobotoolbox.org).
3. Paste the key (right-click pastes in this window) and press **Enter**. Nothing shows while you paste; that is normal.
4. It should say **Form found: Kochi ground sinking report**, and either **Deployed** or a warning to deploy it.
5. Answer **y** if you want the alerts to start by themselves whenever Windows starts.

### 4. Start watching

1. Start GeoNode as usual (`START_GEONODE.bat`), so reports can go onto the map.
2. Double-click **`KOBO_WATCH.bat`**. A window opens that says *Watching 'Kochi ground sinking report' every 2 min*. Minimise it
   and leave it open.
3. On the **first run**, every report already sent is put on the map, with one summary notification.

### 5. Test it

1. Fill in the form on your phone (or in the browser) and submit.
2. Within about 2 minutes, a Windows notification appears, for example: *New ground report: Crack in a building wall. Severe, near
   Edakochi / Kumbalam. Satellite here: -11.1 +/- 0.7 mm/yr.*
3. Click **Open the map**. The report is the purple dot; click it for the details.

---

## Good to know

* **No notification?** Check that the `KOBO_WATCH.bat` window is still open. Also check that Windows notifications are allowed:
  Settings, then System, then Notifications, with **Windows PowerShell** turned on. "Do not disturb" also hides them.
* **GeoNode not running:** the notification still appears, and the report is added to the map automatically once GeoNode runs.
* **"Kobo did not accept the API key":** run `KOBO_SETUP.bat` again. Generating a new key in Kobo makes the old one stop working.
* **Watching more or less often:** `KOBO_WATCH.bat -Minutes 5`.
* **Photos stay in KoboToolbox.** The map only says whether a photo exists, because Kobo photos need your login to open.
* **What residents type is shown as plain text** on the map, so it cannot change the page.
* **Stop the automatic start:** press Win+R, type `shell:startup`, and delete **Kochi Kobo alerts**.
* **The map cannot open zoomed in on the report:** GeoNode 5.1's map viewer ignores location settings in a link, so "Open the
  map" opens the main map view. The notification gives the place name and the satellite value.
* **Nothing is ever deleted in Kobo.** The watcher only reads reports.

Tested on 2026-11-16 with two fake reports (Edakochi and Fort Kochi). Both reached the map with the correct satellite values,
times were converted to Indian time, Malayalam text was kept, and typed HTML was shown as plain text. The fake reports were then
deleted. The live Kobo connection itself has not been tested, because that needs your API key.
