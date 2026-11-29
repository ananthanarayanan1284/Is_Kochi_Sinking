"""Regenerate thumbnails now that the real styles are in place; give the story and dashboard an image thumbnail."""
import base64, os, sys

sys.path.insert(0, "/tmp/gn")
from gnlib import *
from geonode.geoapps.models import GeoApp
from geonode.layers.models import Dataset
from geonode.maps.models import Map
from geonode.thumbs.thumbnails import create_thumbnail

ok, bad = 0, []
for d in list(Dataset.objects.filter(pk__gte=2)) + list(Map.objects.all()):
    try:
        create_thumbnail(d, overwrite=True)
        ok += 1
    except Exception as e:
        bad.append((d.pk, str(e)[:120]))
print("thumbnails rebuilt:", ok, "failed:", bad)

for name, png in (("kochi_geostory", "/tmp/gn/thumb_story.png"), ("kochi_dashboard", "/tmp/gn/thumb_dash.png")):
    g = GeoApp.objects.get(name=name)
    if not os.path.exists(png):
        print(name, "no image")
        continue
    data = "data:image/png;base64," + base64.b64encode(open(png, "rb").read()).decode()
    r = api.put(f"/api/v2/resources/{g.pk}/set_thumbnail", {"file": data}, format="json", **HOST)
    print(name, r.status_code, str(getattr(r, "data", r.content))[:120])
