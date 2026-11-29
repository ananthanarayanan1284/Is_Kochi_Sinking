"""Draw the projection layer as one image (no tiles) so circle labels are never cut at tile edges."""
import sys

sys.path.insert(0, "/tmp/gn")
from gnlib import *
from geonode.geoapps.models import GeoApp
from geonode.maps.models import Map

NAME = "geonode:kochi_projection_2050"
m = Map.objects.get(title="If trends continue - Kochi 2030 and 2050")
blob = m.blob
for l in blob["map"]["layers"]:
    if l.get("name") == NAME:
        l["singleTile"] = True
print("map", m.pk, api.patch(f"/api/v2/maps/{m.pk}", {"data": blob}, format="json", **HOST).status_code)
g = GeoApp.objects.get(name="kochi_geostory")
sblob = g.blob
for res in sblob["resources"]:
    for l in res.get("data", {}).get("layers", []) if res.get("type") == "map" else []:
        if l.get("name") == NAME:
            l["singleTile"] = True
print("story", api.patch(f"/api/v2/geoapps/{g.pk}", {"data": sblob}, format="json", **HOST).status_code)
