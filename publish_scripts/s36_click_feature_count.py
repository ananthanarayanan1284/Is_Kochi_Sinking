"""One result per click, at any zoom. With buffer 1 a click on the border between two 80 m pixels returned 2 results, and on a
corner up to 4 (zoomed out, one pixel is only about 2 screen pixels wide). feature_count 1 makes GeoServer return just one pixel.
Only the click layer's request settings change; no data, popup or style is touched."""
import sys

sys.path.insert(0, "/tmp/gn")
from gnlib import *
from geonode.maps.models import Map

for pk in (20, 36, 37):
    m = Map.objects.get(pk=pk)
    blob = m.blob
    n = 0
    for l in blob["map"]["layers"]:
        if l.get("name") == "geonode:kochi_pixel_info":
            l["params"] = {**(l.get("params") or {}), "buffer": 1, "feature_count": 1}
            n += 1
    r = api.patch(f"/api/v2/maps/{pk}", {"data": blob}, format="json", **HOST)
    check = [l.get("params") for l in Map.objects.get(pk=pk).blob["map"]["layers"] if l.get("name") == "geonode:kochi_pixel_info"]
    print(f"map {pk}: {r.status_code} | click layers changed {n} | now {check}")
