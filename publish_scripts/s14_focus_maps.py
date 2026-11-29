"""Keep a full-area copy of the main map, switch the main map to the focus area, and add a year-by-year map."""
import copy, sys

sys.path.insert(0, "/tmp/gn")
from gnmap import *
from geonode.maps.models import Map

FULL_TITLE = "Kochi subsidence - full study area 2017-2024"
YEAR_TITLE = "Kochi year by year - focus area 2017-2024"


def maplayers_for(layers):
    return [{"extra_params": {"msId": l["id"]}, "current_style": "", "name": l["name"], "order": i,
             "opacity": l.get("opacity", 1), "visibility": l.get("visibility", True)} for i, l in enumerate(layers)]


def blob_for(layers, x, y, zoom, extra=None):
    d = {"version": 2, "map": {"center": {"x": x, "y": y, "crs": "EPSG:4326"}, "zoom": zoom, "projection": "EPSG:3857", "units": "m",
                               "maxExtent": [-20037508.34, -20037508.34, 20037508.34, 20037508.34], "mapOptions": {},
                               "layers": backgrounds() + layers, "groups": [], "backgrounds": []}}
    d.update(extra or {})
    return d


def lc(name, visible=True, opacity=1.0, click=True, time=False):
    c = layer_cfg(name, visible, opacity)
    if not click:
        c["queryable"] = False
    if time:
        c["dimensions"] = [{"name": "time", "source": {"type": "multidim-extension", "url": WMTS}}]
    return c


main = Map.objects.get(pk=20)
# 1. full-area copy of the current main map (only once)
full = Map.objects.filter(title=FULL_TITLE).first()
if not full:
    b = copy.deepcopy(main.blob)
    layers = [l for l in b["map"]["layers"] if l.get("group") != "background"]
    r = api.post("/api/v2/maps", {"title": FULL_TITLE, "abstract": main.abstract + "\n\nThis map shows the whole study area. The main map "
                                  "shows the focus area, where the sinking is.", "data": b, "maplayers": maplayers_for(layers)},
                 format="json", **HOST)
    print("full-area copy:", r.status_code, r.data["map"]["pk"] if r.status_code < 300 else r.data)
else:
    print("full-area copy already there:", full.pk)

# 2. main map -> focus area (full-area layers kept but hidden)
focus_layers = [lc("kochi_movement_class", False, 0.6, click=False), lc("kochi_focus_movement_class", True, 0.7, click=False),
                lc("kochi_uncertain_south", False), lc("kochi_risk_zones_confirmed", False), lc("kochi_focus_risk_zones"),
                lc("kochi_focus_area", click=False), lc("kochi_points", False), lc("kochi_validation_sites"), lc("kochi_areas")]
r = api.patch("/api/v2/maps/20", {"data": blob_for(focus_layers, 76.265, 9.955, 12), "maplayers": maplayers_for(focus_layers)},
              format="json", **HOST)
print("main map -> focus:", r.status_code, "layers", Map.objects.get(pk=20).maplayers.count())

# 3. year-by-year map
yl = [lc("kochi_focus_area", click=False), lc("kochi_focus_yearly", time=True), lc("kochi_areas", False)]
ydata = blob_for(yl, 76.265, 9.955, 12, {"timelineData": {"selectedLayer": yl[1]["id"]},
                                          "dimensionData": {"currentTime": "2024-01-26T00:00:00.000Z", "offsetTime": None}})
ym = Map.objects.filter(title=YEAR_TITLE).first()
abstract = ("How the ground in the focus area moved from one dry season to the next, 2017 to 2024. Each 400 m cell shows the "
            "average movement of that season's images, relative to the 2017 dry season. Press play on the Timeline. "
            "Vertical movement relative to Kakkanad; single seasons wobble by about 1 cm, so read the trend.")
if ym:
    r = api.patch(f"/api/v2/maps/{ym.pk}", {"data": ydata, "maplayers": maplayers_for(yl)}, format="json", **HOST)
    print("year map updated:", ym.pk, r.status_code)
else:
    r = api.post("/api/v2/maps", {"title": YEAR_TITLE, "abstract": abstract, "data": ydata, "maplayers": maplayers_for(yl)},
                 format="json", **HOST)
    print("year map:", r.status_code, r.data["map"]["pk"] if r.status_code < 300 else r.data)
for m in Map.objects.order_by("pk"):
    print(f"  map {m.pk}: {m.title} | layers {m.maplayers.count()} | public {api.__class__().get(f'/api/v2/maps/{m.pk}', **HOST).status_code}")
