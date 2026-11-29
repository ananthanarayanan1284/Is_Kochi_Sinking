"""Upload the focus-area and year-by-year layers, with styles (verified), metadata and time."""
import sys, urllib.request
import xml.etree.ElementTree as ET

sys.path.insert(0, "/tmp/gn")
from gnlib import *
from geonode.layers.models import Dataset

F = "/tmp/focus"
SLD = "{http://www.opengis.net/sld}"
KW = ["Kochi", "land subsidence", "InSAR", "Sentinel-1", "SBAS", "MintPy", "sea-level rise", "WebGIS", "focus area"]
BOX = "the focus area (76.20-76.33 E, 9.86-10.05 N)"
LAYERS = [
    ("kochi_focus_movement_class", "kochi_focus_movement_class.tif", "Significant vertical movement - focus area 2017-2024",
     f"kochi_movement_class cut to {BOX}. The box holds 84% of the fast-sinking pixels (> 5 mm/yr) north of 9.86 N and only 0.2% "
     "apparent-rising pixels. Left out: south of 9.86 N, where two independent image sets disagree (r = 0.01), and the eastern upland, "
     "where 92.5% of pixels show no significant movement. The full-area layer is unchanged. Relative to Kakkanad."),
    ("kochi_focus_velocity_mm_yr", "kochi_focus_velocity_mm_yr.tif", "Vertical velocity (mm/yr) - focus area",
     f"kochi_velocity_mm_yr cut to {BOX}. Negative = sinking. Relative to Kakkanad."),
    ("kochi_focus_cumulative_mm", "kochi_focus_cumulative_mm.tif", "Total vertical movement 2017-2024 (mm) - focus area",
     f"kochi_cumulative_2017_2024_mm cut to {BOX}."),
    ("kochi_focus_risk_zones", "kochi_focus_risk_zones.gpkg", "Confirmed risk zones - focus area",
     f"kochi_risk_zones_confirmed cut to {BOX}: 23.9 of the 24.5 km2 (97%) of confirmed land below 10 m sinking faster than 5 mm/yr "
     "lies inside it. area_km2 is recomputed for zones cut by the box edge (cut = 1)."),
    ("kochi_focus_area", "kochi_focus_area.gpkg", "Focus area - the sinking coast",
     "The box used to cut the focus layers: 76.20-76.33 E, 9.86-10.05 N. Chosen from the data: it holds 84% of the fast-sinking pixels "
     "north of 9.86 N."),
    ("kochi_focus_yearly", "kochi_focus_yearly.gpkg", "Year by year - movement since the 2017 dry season (focus area)",
     "For each dry season (Dec-Mar) from 2017 to 2024, the average vertical movement of that season's 2-4 images, relative to the 2017 "
     "dry season, on the 400 m point grid inside the focus area. Averaging a season reduces the atmospheric jumps of single dates; "
     "about 1 cm of noise remains, so read the trend. The last frame (Dec 2024) is a single image. Time attribute: obs_date "
     "(middle of each season); season = year the season ends."),
]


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


todo = [l for l in LAYERS if not Dataset.objects.filter(name=l[0]).exists()]
print(f"to upload: {[l[0] for l in todo]}")
for i in range(0, len(todo), 4):
    jobs = [post_file(f"{F}/{l[1]}") for l in todo[i:i + 4]]
    report(wait(jobs, timeout=540))

bad = []
for name, fn, title, abstract in LAYERS:
    d = Dataset.objects.get(name=name)
    path = f"{F}/styles/{name}.sld"
    x = list(wait([post_style(path, d.pk)], timeout=180).values())[0]
    live = ET.fromstring(urllib.request.urlopen(
        "http://geoserver:8080/geoserver/ows?service=WMS&version=1.1.1&request=GetStyles&layers=geonode:" + name, timeout=30).read())
    ok = counts(live) == counts(ET.parse(path).getroot()) and x.status == "finished"
    r = api.patch(f"/api/v2/datasets/{d.pk}", {"title": title, "abstract": abstract}, format="json", **HOST)
    d = Dataset.objects.get(pk=d.pk)
    d.keywords.add(*KW)
    print(f"  {d.pk:3d} {name:28s} style {'MATCH' if ok else 'DIFFERENT'} | meta HTTP {r.status_code} | title: {d.title}")
    if not ok or r.status_code != 200:
        bad.append(name)

d = Dataset.objects.get(name="kochi_focus_yearly")
pk_attr = [c[0] for c in d.get_choices if c[1] == "obs_date"][0]
r = api.put(f"/api/v2/datasets/{d.pk}/timeseries", {"has_time": True, "attribute": pk_attr, "presentation": "LIST"}, format="json", **HOST)
print("time on kochi_focus_yearly:", r.status_code, Dataset.objects.get(pk=d.pk).has_time)
print("problems:", bad)
