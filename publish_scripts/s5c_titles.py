"""Replace commas in titles with ' - ' because GeoNode 5.1 turns commas into underscores. Then read the story format."""
import glob, sys

sys.path.insert(0, "/tmp/gn")
from gnlib import *
from geonode.layers.models import Dataset
from geonode.maps.models import Map

for d in Dataset.objects.filter(pk__gte=2):
    if "_ " in d.title:
        t = d.title.replace("_ ", " - ")
        r = api.patch(f"/api/v2/datasets/{d.pk}", {"title": t}, format="json", **HOST)
        print(d.pk, r.status_code, Dataset.objects.get(pk=d.pk).title)
for m in Map.objects.all():
    if "_ " in m.title:
        t = m.title.replace("_ ", " - ")
        r = api.patch(f"/api/v2/maps/{m.pk}", {"title": t}, format="json", **HOST)
        print(m.pk, r.status_code, Map.objects.get(pk=m.pk).title)

ROOT = "/usr/src/venv/lib/python3.12/site-packages/geonode_mapstore_client/static/mapstore/dist/js"
blobs = {f: open(f, encoding="utf-8", errors="ignore").read() for f in glob.glob(ROOT + "/**/*.js", recursive=True)}
for term, a, b, maxhits in [("geostory.builder.defaults.titleTitle", 500, 2600, 1), ("geostory.builder.defaults.titleImmersive", 400, 1400, 1),
                            ("/documents/upload", 500, 700, 1), ("sourceId:\"geonode\"", 500, 800, 1),
                            ('"geonode"===', 300, 300, 1), ("mediaType:", 300, 500, 1)]:
    print(f"\n##### {term}")
    n = 0
    for f, t in blobs.items():
        i = t.find(term)
        if i != -1:
            print(f"--- {f.rsplit('/', 1)[-1]} @{i}\n{t[max(0, i - a):i + b]}")
            n += 1
        if n >= maxhits:
            break
