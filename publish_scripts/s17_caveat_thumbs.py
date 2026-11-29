"""Add the 'not acceleration' caution where the yearly change is shown, and build thumbnails for the new resources."""
import sys

sys.path.insert(0, "/tmp/gn")
from gnlib import *
from geonode.geoapps.models import GeoApp
from geonode.layers.models import Dataset
from geonode.maps.models import Map
from geonode.thumbs.thumbnails import create_thumbnail

CAUTION = ("The drop looks steeper after 2021, but this is not evidence of acceleration: the validation (notebook 09) found that the "
           "zero level of the whole area shifts between the first and second half of 2017-2024 (stable ground went from +1.9 to -2.7 "
           "mm/yr), while the fastest-sinking class stayed steady relative to its surroundings (-10.5 then -11.9 mm/yr).")

d = Dataset.objects.get(name="kochi_focus_yearly")
if "acceleration" not in d.abstract:
    print("layer:", api.patch(f"/api/v2/datasets/{d.pk}", {"abstract": d.abstract + " " + CAUTION}, format="json", **HOST).status_code)
m = Map.objects.get(title="Kochi year by year - focus area 2017-2024")
if "acceleration" not in m.abstract:
    print("year map:", api.patch(f"/api/v2/maps/{m.pk}", {"abstract": m.abstract + "\n\n" + CAUTION}, format="json", **HOST).status_code)
g = GeoApp.objects.get(name="kochi_dashboard")
if "acceleration" not in g.abstract:
    print("dashboard:", api.patch(f"/api/v2/geoapps/{g.pk}", {"abstract": g.abstract + " " + CAUTION}, format="json", **HOST).status_code)

s = GeoApp.objects.get(name="kochi_geostory")
blob = s.blob
for sec in blob["sections"]:
    if sec["id"] == "ch4":
        last = sec["contents"][-1]["contents"][0]
        if "acceleration" not in last["html"]:
            last["html"] = last["html"].replace(
                "so read the trend.", "so read the trend. The drop looks steeper after 2021, but the validation found the zero level "
                "of the whole area shifts between the two halves of the period, so this is not evidence of acceleration.")
print("story:", api.patch(f"/api/v2/geoapps/{s.pk}", {"data": blob}, format="json", **HOST).status_code)

ok, bad = 0, []
for obj in list(Dataset.objects.filter(name__startswith="kochi_focus")) + list(Map.objects.all()):
    try:
        create_thumbnail(obj, overwrite=True)
        ok += 1
    except Exception as e:
        bad.append((obj.pk, str(e)[:100]))
print("thumbnails:", ok, "failed:", bad)
