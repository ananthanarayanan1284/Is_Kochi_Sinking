"""List GeoNode maps, GeoStories and dashboards whose saved data still mention 'up' classes or blue legend colours."""
import sys, json, re
sys.path.insert(0, "/tmp/gn")
from gnlib import *
from geonode.base.models import ResourceBase
from geonode.geoapps.models import GeoApp
from geonode.maps.models import Map

PAT = re.compile(r"(up 1-2 cm|up more than 2 cm|up 1.2 cm|apparent rising|#2166AC|#4393C3|#67A9CF|#92C5DE|#D1E5F0|rising &gt;|rising >)", re.I)
for obj in list(GeoApp.objects.all()) + list(Map.objects.all()):
    blob = json.dumps(getattr(obj, "blob", None) or getattr(obj, "data", None) or {}, ensure_ascii=False)
    hits = sorted(set(m.group(0) for m in PAT.finditer(blob)))
    if hits:
        print(f"{obj.resource_type} {obj.pk} '{obj.title}': {hits}")
for r in ResourceBase.objects.all():
    txt = " ".join(filter(None, [r.abstract or "", getattr(r, "supplemental_information", "") or ""]))
    hits = sorted(set(m.group(0) for m in PAT.finditer(txt)))
    if hits:
        print(f"abstract {r.pk} '{r.title}': {hits}")
print("done")
