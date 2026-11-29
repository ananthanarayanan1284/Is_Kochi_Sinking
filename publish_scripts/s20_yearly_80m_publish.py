"""Upload the 80 m year-by-year layer (style verified, metadata, time) and put it in the year-by-year map."""
import sys, urllib.request
import xml.etree.ElementTree as ET

sys.path.insert(0, "/tmp/gn")
from gnmap import *
from geonode.layers.models import Dataset
from geonode.maps.models import Map

NAME = "kochi_focus_yearly_80m"
TITLE = "Year by year at 80 m - movement since the 2017 dry season (focus area)"
CAUTION = ("The drop looks steeper after 2021, but this is not evidence of acceleration: the validation (notebook 09) found that the "
           "zero level of the whole area shifts between the first and second half of 2017-2024 (stable ground went from +1.9 to -2.7 "
           "mm/yr), while the fastest-sinking class stayed steady relative to its surroundings (-10.5 then -11.9 mm/yr).")
ABSTRACT = ("Every measured 80 m pixel in the focus area (76.20-76.33 E, 9.86-10.05 N), for each dry season (Dec-Mar) from 2017 to 2024: "
            "the average vertical movement of that season's 2-4 images, relative to the 2017 dry season. Made by notebook 11 from the "
            "same MintPy time series, vertical conversion and Kakkanad zero as the main result. Averaging a season reduces the "
            "atmospheric jumps of single dates; about 1 cm of noise remains, so read the trend. The last frame (Dec 2024) is a single "
            "image. Time attribute: obs_date (middle of each season); season = year the season ends. " + CAUTION)
SLD = "{http://www.opengis.net/sld}"
KW = ["Kochi", "land subsidence", "InSAR", "Sentinel-1", "SBAS", "MintPy", "sea-level rise", "WebGIS", "focus area", "time series"]


def post_style(path, pk):
    b = open(path, "rb").read(); n = os.path.basename(path)
    r = api.post("/api/v2/uploads/upload", {"base_file": SimpleUploadedFile(n, b), "sld_file": SimpleUploadedFile(n, b),
                 "action": "resource_style_upload", "resource_pk": pk, "store_spatial_files": True}, format="multipart", **HOST)
    if r.status_code != 201:
        raise RuntimeError(f"{n}: HTTP {r.status_code} {getattr(r, 'data', r.content)}")
    return r.data["execution_id"]


counts = lambda root: (len(list(root.iter(SLD + "Rule"))), len(list(root.iter(SLD + "ColorMapEntry"))))

if not Dataset.objects.filter(name=NAME).exists():
    report(wait([post_file(f"/tmp/y80/{NAME}.gpkg")], timeout=900))
d = Dataset.objects.get(name=NAME)
x = list(wait([post_style(f"/tmp/y80/{NAME}.sld", d.pk)], timeout=240).values())[0]
live = ET.fromstring(urllib.request.urlopen("http://geoserver:8080/geoserver/ows?service=WMS&version=1.1.1&request=GetStyles&layers=geonode:"
                                            + NAME, timeout=60).read())
print("style:", x.status, "MATCH" if counts(live) == counts(ET.parse(f"/tmp/y80/{NAME}.sld").getroot()) else "DIFFERENT")
r = api.patch(f"/api/v2/datasets/{d.pk}", {"title": TITLE, "abstract": ABSTRACT}, format="json", **HOST)
Dataset.objects.get(pk=d.pk).keywords.add(*KW)
print("metadata:", r.status_code, Dataset.objects.get(pk=d.pk).title)
pk_attr = [c[0] for c in d.get_choices if c[1] == "obs_date"][0]
r = api.put(f"/api/v2/datasets/{d.pk}/timeseries", {"has_time": True, "attribute": pk_attr, "presentation": "LIST"}, format="json", **HOST)
print("time:", r.status_code, Dataset.objects.get(pk=d.pk).has_time, "| dataset pk", d.pk)

# year-by-year map: 80 m layer instead of the 400 m one
m = Map.objects.get(title="Kochi year by year - focus area 2017-2024")
area = layer_cfg("kochi_focus_area"); area["queryable"] = False
yl = layer_cfg(NAME)
yl["dimensions"] = [{"name": "time", "source": {"type": "multidim-extension", "url": WMTS}}]
layers = [area, yl, layer_cfg("kochi_areas", False)]
blob = {"version": 2, "map": {"center": {"x": 76.265, "y": 9.955, "crs": "EPSG:4326"}, "zoom": 12, "projection": "EPSG:3857", "units": "m",
                              "maxExtent": [-20037508.34, -20037508.34, 20037508.34, 20037508.34], "mapOptions": {},
                              "layers": backgrounds() + layers, "groups": [], "backgrounds": []},
        "timelineData": {"selectedLayer": yl["id"]}, "dimensionData": {"currentTime": "2024-01-26T00:00:00.000Z", "offsetTime": None}}
mabs = ("How the ground in the focus area moved from one dry season to the next, 2017 to 2024, at every measured 80 m pixel. "
        "Each pixel shows the average movement of that season's images, relative to the 2017 dry season. Click a year on the "
        "Timeline. Vertical movement relative to Kakkanad; single seasons wobble by about 1 cm, so read the trend.\n\n" + CAUTION)
ml = [{"extra_params": {"msId": l["id"]}, "current_style": "", "name": l["name"], "order": i, "opacity": l.get("opacity", 1),
       "visibility": l.get("visibility", True)} for i, l in enumerate(layers)]
r = api.patch(f"/api/v2/maps/{m.pk}", {"data": blob, "maplayers": ml, "abstract": mabs}, format="json", **HOST)
print("year map", m.pk, r.status_code, "layers", [l.dataset.name for l in Map.objects.get(pk=m.pk).maplayers.order_by("order")])
