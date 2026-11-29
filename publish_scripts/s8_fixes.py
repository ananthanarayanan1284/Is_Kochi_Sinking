"""Stop outlines answering map clicks; give story images an empty layers list to avoid the client bug."""
import sys

sys.path.insert(0, "/tmp/gn")
from gnlib import *
from geonode.geoapps.models import GeoApp
from geonode.maps.models import Map

SKIP = {"geonode:kochi_study_area", "geonode:ernakulam_district"}
for pk in (20, 21):
    m = Map.objects.get(pk=pk)
    blob = m.blob
    n = 0
    for l in blob["map"]["layers"]:
        if l.get("name") in SKIP:
            l["queryable"] = False
            n += 1
    r = api.patch(f"/api/v2/maps/{pk}", {"data": blob}, format="json", **HOST)
    print(f"map {pk}: outlines set not clickable {n}, HTTP {r.status_code}, maplayers {Map.objects.get(pk=pk).maplayers.count()}")

g = GeoApp.objects.get(name="kochi_geostory")
blob = g.blob
n = 0
for res in blob["resources"]:
    if res["type"] == "image":
        res["data"]["layers"] = []
        n += 1
r = api.patch(f"/api/v2/geoapps/{g.pk}", {"data": blob}, format="json", **HOST)
print(f"story: images fixed {n}, HTTP {r.status_code}")
