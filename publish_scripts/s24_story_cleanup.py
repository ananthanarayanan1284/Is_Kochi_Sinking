"""Crop the independent re-measurement to the focus area and use it in 'How sure are we'; remove the mobile-form chapter
from the GeoStory and the mobile-form sentence from the map descriptions."""
import subprocess, sys, urllib.request
import xml.etree.ElementTree as ET

sys.path.insert(0, "/tmp/gn")
from gnmap import *
from geonode.geoapps.models import GeoApp
from geonode.layers.models import Dataset
from geonode.maps.models import Map

V = "/tmp/v"
NAME = "kochi_focus_check_mm_yr"
SLD = "{http://www.opengis.net/sld}"

# 1. crop the study A velocity to the focus box on its own 80 m grid
subprocess.run(["gdalwarp", "-q", "-overwrite", "-cutline", f"{V}/kochi_focus_area.gpkg", "-crop_to_cutline", "-tr", "80", "80", "-tap",
                "-r", "near", "-srcnodata", "-9999", "-dstnodata", "-9999", "-co", "COMPRESS=DEFLATE", "-co", "TILED=YES",
                f"{V}/kochi_check_independent_mm_yr.tif", f"{V}/{NAME}.tif"], check=True)
print("cropped:", subprocess.run(["gdalinfo", "-nomd", f"{V}/{NAME}.tif"], capture_output=True, text=True).stdout.split("\n")[2])


def post_style(path, pk):
    b = open(path, "rb").read(); n = os.path.basename(path)
    r = api.post("/api/v2/uploads/upload", {"base_file": SimpleUploadedFile(n, b), "sld_file": SimpleUploadedFile(n, b),
                 "action": "resource_style_upload", "resource_pk": pk, "store_spatial_files": True}, format="multipart", **HOST)
    if r.status_code != 201:
        raise RuntimeError(f"{n}: HTTP {r.status_code} {getattr(r, 'data', r.content)}")
    return r.data["execution_id"]


if not Dataset.objects.filter(name=NAME).exists():
    report(wait([post_file(f"{V}/{NAME}.tif")], timeout=300))
d = Dataset.objects.get(name=NAME)
x = list(wait([post_style(f"{V}/{NAME}.sld", d.pk)], timeout=180).values())[0]
live = ET.fromstring(urllib.request.urlopen("http://geoserver:8080/geoserver/ows?service=WMS&version=1.1.1&request=GetStyles&layers=geonode:"
                                            + NAME, timeout=60).read())
cnt = lambda r: len(list(r.iter(SLD + "ColorMapEntry")))
print("style:", x.status, "MATCH" if cnt(live) == cnt(ET.parse(f"{V}/{NAME}.sld").getroot()) else "DIFFERENT")
r = api.patch(f"/api/v2/datasets/{d.pk}", {
    "title": "Independent re-measurement (mm/yr) - focus area",
    "abstract": "kochi_check_independent_mm_yr cut to the focus area (76.20-76.33 E, 9.86-10.05 N): vertical velocity from 56 dry-season "
                "images 2017-2024 that the main map never used (same satellite track and processing). Used to confirm the risk zones. "
                "The full-area layer is unchanged."}, format="json", **HOST)
Dataset.objects.get(pk=d.pk).keywords.add("Kochi", "land subsidence", "InSAR", "Sentinel-1", "validation", "focus area")
print("metadata:", r.status_code, "| dataset pk", d.pk)

# 2. GeoStory: 'How sure are we' map on the focus area; remove the mobile-form chapter
g = GeoApp.objects.get(name="kochi_geostory")
blob = g.blob
area = layer_cfg("kochi_focus_area"); area["queryable"] = False
for res in blob["resources"]:
    if res.get("type") == "map" and res.get("data", {}).get("title") == "How sure are we":
        res["data"]["layers"] = backgrounds() + [layer_cfg(NAME, True, 0.75), area, layer_cfg("kochi_validation_sites")]
        print("story map 'How sure are we' ->", [l["name"] for l in res["data"]["layers"] if l.get("group") != "background"])
before = [s["id"] for s in blob["sections"]]
blob["sections"] = [s for s in blob["sections"] if s["id"] != "ch8"]
r = api.patch(f"/api/v2/geoapps/{g.pk}", {"data": blob}, format="json", **HOST)
print("story:", r.status_code, "sections", before, "->", [s["id"] for s in GeoApp.objects.get(pk=g.pk).blob["sections"]])

# 3. map descriptions without the mobile form
OLD = "a neighbourhood ranking, a time slider, and a mobile form for citizens to report cracks and waterlogging."
NEW = "a neighbourhood ranking and a time slider."
for m in Map.objects.filter(pk__in=(20, 36)):
    if OLD in m.abstract:
        r = api.patch(f"/api/v2/maps/{m.pk}", {"abstract": m.abstract.replace(OLD, NEW)}, format="json", **HOST)
        print("map", m.pk, "abstract:", r.status_code)
    else:
        print("map", m.pk, "sentence not found; mobile still mentioned:", "mobile" in m.abstract)
