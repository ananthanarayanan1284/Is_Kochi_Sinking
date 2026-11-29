"""Re-upload the styles that no longer draw non-sinking ground (0 mm/yr and above): no blue on any movement layer.
Run inside the Django container with the SLDs copied to /tmp/noblue/."""
import sys, glob, os, urllib.request
import xml.etree.ElementTree as ET

sys.path.insert(0, "/tmp/gn")
from gnlib import *
from geonode.layers.models import Dataset

SLD = "{http://www.opengis.net/sld}"
counts = lambda root: (len(list(root.iter(SLD + "Rule"))), len(list(root.iter(SLD + "ColorMapEntry"))))


def post_style(path, pk):
    b = open(path, "rb").read(); n = os.path.basename(path)
    r = api.post("/api/v2/uploads/upload", {"base_file": SimpleUploadedFile(n, b), "sld_file": SimpleUploadedFile(n, b),
                 "action": "resource_style_upload", "resource_pk": pk, "store_spatial_files": True}, format="multipart", **HOST)
    if r.status_code != 201:
        raise RuntimeError(f"{n}: HTTP {r.status_code} {getattr(r, 'data', r.content)}")
    return r.data["execution_id"]


for path in sorted(glob.glob("/tmp/noblue/*.sld")):
    name = os.path.basename(path)[:-4]
    d = Dataset.objects.filter(name=name).first()
    if d is None:
        print(f"{name}: no such layer on GeoNode, skipped")
        continue
    x = list(wait([post_style(path, d.pk)], timeout=240).values())[0]
    live = ET.fromstring(urllib.request.urlopen("http://geoserver:8080/geoserver/ows?service=WMS&version=1.1.1&request=GetStyles&layers=geonode:"
                                                + name, timeout=60).read())
    same = counts(live) == counts(ET.parse(path).getroot())
    blue = any(c in ET.tostring(live, encoding="unicode").upper() for c in ("#2166AC", "#4393C3", "#67A9CF", "#92C5DE", "#D1E5F0"))
    print(f"{name}: upload {x.status} | live style {'MATCH' if same else 'DIFFERENT'} | blue left: {'YES' if blue else 'no'}")
