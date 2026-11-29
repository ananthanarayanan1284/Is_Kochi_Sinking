"""Make a click return only the pixel under the cursor: GeoServer search radius of 1 screen pixel on the click layer."""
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
            l["params"] = {**(l.get("params") or {}), "buffer": 1}
            n += 1
    r = api.patch(f"/api/v2/maps/{pk}", {"data": blob}, format="json", **HOST)
    print(f"map {pk}: click layer updated {n}, HTTP {r.status_code}, layers {Map.objects.get(pk=pk).maplayers.count()}")
