"""Shared map helpers for the GeoStory and dashboard."""
import copy, sys, uuid

sys.path.insert(0, "/tmp/gn")
from gnlib import *
from django.conf import settings

OWS = "http://localhost/geoserver/ows"
WMTS = "http://localhost/geoserver/gwc/service/wmts"


def uid():
    return str(uuid.uuid4())


def layer_cfg(name, visible=True, opacity=1.0, time=None):
    ds = api.get(f"/api/v2/datasets?filter{{name}}={name}", **HOST).json()["datasets"][0]
    b = ds["extent"]["coords"]
    st = ds.get("default_style") or {}
    cfg = {
        "id": uid(), "type": "wms", "name": ds["alternate"], "title": ds["title"], "url": OWS, "format": "image/png",
        "visibility": visible, "opacity": opacity, "tileSize": 512, "style": "", "search": {"type": "wfs", "url": OWS},
        "bbox": {"crs": "EPSG:4326", "bounds": {"minx": b[0], "miny": b[1], "maxx": b[2], "maxy": b[3]}},
        "extendedParams": {"pk": ds["pk"], "alternate": ds["alternate"]},
    }
    if st:
        cfg["defaultStyle"] = {"title": st.get("sld_title"), "name": f"{st.get('workspace')}:{st.get('name')}"}
    if ds.get("featureinfo_custom_template"):
        cfg["featureInfo"] = {"format": "TEMPLATE", "template": ds["featureinfo_custom_template"]}
    if time:
        cfg["params"] = {"time": time}
    return cfg


def backgrounds():
    out = copy.deepcopy(settings.MAPSTORE_BASELAYERS)
    for b in out:
        b.setdefault("id", uid())
    return out


def story_map(title, layers, x, y, zoom):
    return {"id": uid(), "type": "map", "data": {
        "title": title, "layers": backgrounds() + layers, "groups": [], "backgrounds": [],
        "center": {"x": x, "y": y, "crs": "EPSG:4326"}, "zoom": zoom, "projection": "EPSG:3857", "units": "m",
        "maxExtent": [-20037508.34, -20037508.34, 20037508.34, 20037508.34], "mapOptions": {},
        "mapInfoControl": True, "zoomControl": True,
    }}
