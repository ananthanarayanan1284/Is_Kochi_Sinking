"""Stage 3: upload the SLD as each dataset's style, then set title, abstract and keywords from LAYERS.csv."""
import csv, sys

sys.path.insert(0, "/tmp/gn")
from gnlib import *
from geonode.layers.models import Dataset

with open(f"{PKG}/LAYERS.csv", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

failed = []
for r in rows:
    d = Dataset.objects.get(name=r["layer"])
    try:
        e = post_file(f"{PKG}/{r['style']}", action="resource_style_upload", resource_pk=d.pk)
        done = wait([e], timeout=180)
        x = list(done.values())[0]
        if x.status != "finished":
            failed.append(r["layer"])
            print(f"  STYLE FAILED {r['layer']}: {str(x.log)[:400]}", flush=True)
    except Exception as ex:
        failed.append(r["layer"])
        print(f"  STYLE ERROR {r['layer']}: {ex}", flush=True)
        continue

    resp = api.patch(f"/api/v2/datasets/{d.pk}", {"title": r["title"], "abstract": r["abstract"]}, format="json", **HOST)
    if resp.status_code != 200:
        failed.append(r["layer"])
        print(f"  META FAILED {r['layer']}: {resp.status_code} {getattr(resp, 'data', '')}", flush=True)
    d = Dataset.objects.get(pk=d.pk)
    d.keywords.add(*[k.strip() for k in r["keywords"].split(";") if k.strip()])
    print(f"  ok {r['layer']}: style={d.default_style.name if d.default_style else None}", flush=True)

print("failed:", failed)
