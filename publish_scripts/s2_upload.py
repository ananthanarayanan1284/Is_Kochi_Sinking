"""Stage 2: upload all layers in LAYERS.csv, .tif for rasters and .gpkg for vectors, in groups of 4."""
import csv, sys

sys.path.insert(0, "/tmp/gn")
from gnlib import *
from geonode.layers.models import Dataset

with open(f"{PKG}/LAYERS.csv", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

files = []
for r in rows:
    p = r["file"][:-4] + ".gpkg" if r["file"].endswith(".zip") else r["file"]
    files.append((r["layer"], f"{PKG}/{p}"))

have = set(Dataset.objects.values_list("name", flat=True))
todo = [(n, p) for n, p in files if n not in have]
print(f"layers listed: {len(files)}  already there: {len(files) - len(todo)}  to upload: {len(todo)}")

all_ok = True
for i in range(0, len(todo), 4):
    group = todo[i:i + 4]
    print(f"group {i // 4 + 1}: " + ", ".join(n for n, _ in group), flush=True)
    jobs = [post_file(p) for _, p in group]
    all_ok &= report(wait(jobs, timeout=540))
    sys.stdout.flush()

print("all uploads finished ok:", all_ok)
print("datasets now:", Dataset.objects.count())
missing = [n for n, _ in files if not Dataset.objects.filter(name=n).exists()]
print("missing:", missing)
for d in Dataset.objects.order_by("pk"):
    print(f"  {d.pk:3d} {d.alternate:46s} {d.subtype}")
