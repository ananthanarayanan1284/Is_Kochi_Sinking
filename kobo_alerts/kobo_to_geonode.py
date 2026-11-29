"""Runs INSIDE the GeoNode Django container (kobo_watch.ps1 pipes it in with the reports embedded as base64 JSON).
For each report: look up the satellite values of the 80 m pixel at that spot (kochi_pixel_info), then add the report to
kochi_ground_reports unless it is already there. Prints one 'RESULT {json}' line per report. Contains no credentials."""
import base64, html, json, sys, warnings

warnings.filterwarnings("ignore")
sys.path.insert(0, "/usr/src/project")
import django

django.setup()
from django.db import connections

REPORTS = json.loads(base64.b64decode("__DATA__").decode("utf-8"))
COLS = ["submitted", "problem", "severity", "sev", "since", "worse", "notes", "photo", "insar", "insar_cls", "zone", "low10",
        "area", "lat", "lon"]
c = connections["datastore"].cursor()
PT = "ST_SetSRID(ST_Point(%s, %s), 4326)"
Q = "select vel, unc, cls_txt, zone, low10, area from kochi_pixel_info "


def satellite(lon, lat):
    c.execute(Q + f"where ST_Intersects(geom, {PT}) limit 1", [lon, lat])
    row, near = c.fetchone(), False
    if not row:  # on a road, roof edge or water: take the nearest measured pixel within about 160 m
        c.execute(Q + f"where ST_DWithin(geom, {PT}, 0.0015) order by geom <-> {PT} limit 1", [lon, lat, lon, lat])
        row, near = c.fetchone(), True
    if not row:
        return {"insar": "not measured at this spot", "insar_cls": "-", "zone": "-", "low10": "-", "area": "outside the measured area"}
    vel, unc, cls_txt, zone, low10, area = row
    return {"insar": f"{vel:+.1f} +/- {unc:.1f} mm/yr" + (" (nearest pixel)" if near else ""), "insar_cls": cls_txt,
            "zone": zone, "low10": low10, "area": area, "vel": vel}


for r in REPORTS:
    sat = satellite(r["lon"], r["lat"])
    c.execute("select 1 from kochi_ground_reports where kobo_id = %s", [r["kobo_id"]])
    exists = c.fetchone() is not None
    if not exists:
        vals = {**r, **sat, "lat": f"{r['lat']:.5f}", "lon": f"{r['lon']:.5f}"}
        c.execute(f"insert into kochi_ground_reports (kobo_id, {', '.join(COLS)}, geom) values (%s, {', '.join(['%s'] * len(COLS))}, {PT})",
                  # text typed by residents is HTML-escaped, so it shows as plain text in the map popup
                  [r["kobo_id"]] + [html.escape(str(vals.get(k, "-") or "-")) for k in COLS] + [r["lon"], r["lat"]])
    print("RESULT " + json.dumps({"kobo_id": r["kobo_id"], "added": not exists, "area": sat["area"], "insar": sat["insar"],
                                  "insar_cls": sat["insar_cls"], "zone": sat["zone"]}))
