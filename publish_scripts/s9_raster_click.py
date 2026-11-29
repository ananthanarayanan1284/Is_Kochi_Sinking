"""The class raster only returns an internal code when clicked, so keep it out of Identify on the main map."""
import sys

sys.path.insert(0, "/tmp/gn")
from gnlib import *
from geonode.maps.models import Map

m = Map.objects.get(pk=20)
blob = m.blob
for l in blob["map"]["layers"]:
    if l.get("name") == "geonode:kochi_movement_class":
        l["queryable"] = False
r = api.patch("/api/v2/maps/20", {"data": blob}, format="json", **HOST)
print("map 20:", r.status_code, "maplayers", Map.objects.get(pk=20).maplayers.count())
