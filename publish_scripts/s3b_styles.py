"""Stage 3b: re-send the SLDs with sld_file set, then prove GeoServer holds them (rule counts vs the package files)."""
import csv, sys, urllib.request
import xml.etree.ElementTree as ET

sys.path.insert(0, "/tmp/gn")
from gnlib import *
from geonode.layers.models import Dataset

SLD = "{http://www.opengis.net/sld}"


def post_style(path, pk):
    b = open(path, "rb").read()
    n = os.path.basename(path)
    data = {"base_file": SimpleUploadedFile(n, b), "sld_file": SimpleUploadedFile(n, b),
            "action": "resource_style_upload", "resource_pk": pk, "store_spatial_files": True}
    r = api.post("/api/v2/uploads/upload", data, format="multipart", **HOST)
    if r.status_code != 201:
        raise RuntimeError(f"{n}: HTTP {r.status_code} {getattr(r, 'data', r.content)}")
    return r.data["execution_id"]


def counts(root):
    return len(list(root.iter(SLD + "Rule"))), len(list(root.iter(SLD + "ColorMapEntry")))


with open(f"{PKG}/LAYERS.csv", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

bad = []
for r in rows:
    d = Dataset.objects.get(name=r["layer"])
    path = f"{PKG}/{r['style']}"
    x = list(wait([post_style(path, d.pk)], timeout=180).values())[0]
    url = ("http://geoserver:8080/geoserver/ows?service=WMS&version=1.1.1&request=GetStyles&layers=geonode:" + r["layer"])
    live = ET.fromstring(urllib.request.urlopen(url, timeout=30).read())
    pkg = ET.parse(path).getroot()
    same = counts(live) == counts(pkg)
    title = next((t.text for t in live.iter(SLD + "Title")), None)
    print(f"  {r['layer']:36s} job={x.status:9s} live rules/colours={counts(live)} package={counts(pkg)} {'MATCH' if same else 'DIFFERENT'} title={title}", flush=True)
    if not same or x.status != "finished":
        bad.append(r["layer"])
print("not applied:", bad)
