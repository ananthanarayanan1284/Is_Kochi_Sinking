"""Refresh the layer titles stored inside the two saved maps; report anything still carrying the old underscore."""
import sys

sys.path.insert(0, "/tmp/gn")
from gnlib import *
from geonode.base.models import ResourceBase
from geonode.geoapps.models import GeoApp
from geonode.layers.models import Dataset
from geonode.maps.models import Map

titles = {d.alternate: d.title for d in Dataset.objects.all()}
for pk in (20, 21):
    m = Map.objects.get(pk=pk)
    blob = m.blob
    n = 0
    for l in blob["map"]["layers"]:
        t = titles.get(l.get("name"))
        if t and l.get("title") != t:
            l["title"] = t
            n += 1
    before = m.maplayers.count()
    r = api.patch(f"/api/v2/maps/{pk}", {"data": blob}, format="json", **HOST)
    m = Map.objects.get(pk=pk)
    print(f"map {pk}: titles updated {n}, HTTP {r.status_code}, maplayers {before} -> {m.maplayers.count()}")

print("--- anything still showing '_ ' ---")
left = [r.title for r in ResourceBase.objects.all() if "_ " in r.title]
print(" resource titles:", left)
for m in Map.objects.all():
    print(f" map {m.pk} layers:", [l.get("title") for l in m.blob["map"]["layers"] if "_ " in str(l.get("title"))])
for g in GeoApp.objects.all():
    print(f" geoapp {g.pk}:", "_ " in str(g.blob).replace("kochi_", ""))
