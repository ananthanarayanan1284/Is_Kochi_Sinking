"""Stage 5: build the main map and the time map through GeoNode's maps API."""
import copy, json, sys, uuid

sys.path.insert(0, "/tmp/gn")
from gnlib import *
from django.conf import settings
from geonode.maps.models import Map

OWS = "http://localhost/geoserver/ows"
WMTS = "http://localhost/geoserver/gwc/service/wmts"

MAIN_TITLE = "Is Kochi Sinking? Sentinel-1 InSAR Subsidence Mapping of Kochi, 2017-2024"
TIME_TITLE = "Kochi ground movement over time, 2017-2024"
ABSTRACT = (
    "Coastal cities face two problems at once: the sea is rising and the land can sink. Kochi is low-lying, partly "
    "reclaimed and built on soft sediments. This project measures vertical land movement across Kochi from 2017 to 2024 "
    "using Sentinel-1 radar interferometry (InSAR). Interferograms were generated with ASF HyP3 and combined into a "
    "small-baseline (SBAS) time series with MintPy. The series was corrected for atmosphere, tilt and DEM errors, and "
    "converted to vertical movement relative to stable ground at Kakkanad. Low-lying land was identified with the "
    "DeltaDTM coastal terrain model.\n\n"
    "About 25 km2 of land below 10 m is sinking faster than 5 mm/yr, roughly three times the local sea-level rise of "
    "1.75 mm/yr. Edakochi/Kumbalam (about 11 mm/yr) and Kumbalangi (about 7 mm/yr) are sinking fastest. The result was "
    "validated with four independent checks: a second set of 56 satellite images, the Cochin tide gauge, a re-processing "
    "of the published Cochin airport study (Pooja et al. 2021), and comparison with three other published studies.\n\n"
    "The results are published on GeoNode/GeoServer as an interactive web map with significance classes, a neighbourhood "
    "ranking, a time slider, and a mobile form for citizens to report cracks and waterlogging."
)
TIME_ABSTRACT = ("Median movement since the first date for each named area, 2017-2024. Open the Timeline and drag it to "
                 "watch the movement grow. Vertical, relative to Kakkanad, in mm. " + "26 dry-season dates.")


def layer_cfg(name, visible=True, opacity=1.0):
    ds = api.get(f"/api/v2/datasets?filter{{name}}={name}", **HOST).json()["datasets"][0]
    b = ds["extent"]["coords"]
    st = ds.get("default_style") or {}
    cfg = {
        "id": str(uuid.uuid4()), "type": "wms", "name": ds["alternate"], "title": ds["title"], "url": OWS,
        "format": "image/png", "visibility": visible, "opacity": opacity, "tileSize": 512, "style": "",
        "search": {"type": "wfs", "url": OWS},
        "bbox": {"crs": "EPSG:4326", "bounds": {"minx": b[0], "miny": b[1], "maxx": b[2], "maxy": b[3]}},
        "extendedParams": {"pk": ds["pk"], "alternate": ds["alternate"]},
    }
    if st:
        cfg["defaultStyle"] = {"title": st.get("sld_title"), "name": f"{st.get('workspace')}:{st.get('name')}"}
    if ds.get("featureinfo_custom_template"):
        cfg["featureInfo"] = {"format": "TEMPLATE", "template": ds["featureinfo_custom_template"]}
    if ds.get("has_time"):
        cfg["dimensions"] = [{"name": "time", "source": {"type": "multidim-extension", "url": WMTS}}]
    return cfg


def backgrounds():
    out = copy.deepcopy(settings.MAPSTORE_BASELAYERS)
    for b in out:
        b.setdefault("id", str(uuid.uuid4()))
    return out


def blob(layers, zoom, extra=None):
    d = {
        "version": 2,
        "map": {
            "center": {"x": 76.315, "y": 9.98, "crs": "EPSG:4326"}, "zoom": zoom, "projection": "EPSG:3857", "units": "m",
            "maxExtent": [-20037508.34, -20037508.34, 20037508.34, 20037508.34], "mapOptions": {},
            "layers": backgrounds() + layers, "groups": [], "backgrounds": [],
        },
    }
    d.update(extra or {})
    return d


def save(title, abstract, layers, zoom, extra=None):
    existing = Map.objects.filter(title=title).first()
    if existing:
        print(f"already there: map {existing.pk} {title}")
        return existing.pk
    body = {
        "title": title, "abstract": abstract, "data": blob(layers, zoom, extra),
        "maplayers": [{"extra_params": {"msId": l["id"]}, "current_style": "", "name": l["name"], "order": i,
                       "opacity": l["opacity"], "visibility": l["visibility"]} for i, l in enumerate(layers)],
    }
    r = api.post("/api/v2/maps", body, format="json", **HOST)
    print(title, "->", r.status_code, str(getattr(r, "data", ""))[:300] if r.status_code >= 300 else "")
    return r.data["map"]["pk"] if r.status_code < 300 else None


# first in the list is drawn at the bottom
main = [layer_cfg("kochi_movement_class", True, 0.6), layer_cfg("kochi_uncertain_south"), layer_cfg("kochi_risk_zones_confirmed"),
        layer_cfg("ernakulam_district"), layer_cfg("kochi_study_area"), layer_cfg("kochi_points", False),
        layer_cfg("kochi_validation_sites"), layer_cfg("kochi_areas")]
pk1 = save(MAIN_TITLE, ABSTRACT, main, 11)

timed = [layer_cfg("kochi_study_area"), layer_cfg("kochi_areas_time")]
tid = timed[-1]["id"]
pk2 = save(TIME_TITLE, TIME_ABSTRACT, timed, 12, {
    "timelineData": {"selectedLayer": tid},
    "dimensionData": {"currentTime": "2024-12-23T00:00:00.000Z", "offsetTime": None},
})
print("maps:", pk1, pk2)
for m in Map.objects.order_by("pk"):
    print(f"  map {m.pk}: {m.title} layers={m.maplayers.count()} linked={[l.dataset_id for l in m.maplayers.order_by('order')]}")
print("anonymous can view:", [m.pk for m in Map.objects.all() if api.__class__().get(f"/api/v2/maps/{m.pk}", **HOST).status_code == 200])
