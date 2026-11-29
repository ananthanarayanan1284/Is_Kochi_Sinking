"""Publish the 'if trends continue' layer (style verified, popup, metadata), add a map and a GeoStory chapter."""
import copy, sys, urllib.request

sys.path.insert(0, "/tmp/gn")
from gnmap import *
from geonode.geoapps.models import GeoApp
from geonode.layers.models import Dataset
from geonode.maps.models import Map

NAME = "kochi_projection_2050"
P = "/tmp/pj"
CAVEAT = ("A straight-line extension of the 2017-2024 rates from 2025, not a forecast. The zero level is uncertain by about "
          "+/-1.5 mm/yr (about +/-4 cm by 2050), and sea-level rise is speeding up worldwide, so the sea part (1.75 mm/yr) is a low estimate.")

CLASSES = [(None, 6, "#F0F0EE", "under 6 cm (about the sea alone)"), (6, 10, "#FDDBC7", "6-10 cm"), (10, 15, "#F4A582", "10-15 cm"),
           (15, 25, "#D6604D", "15-25 cm"), (25, None, "#8E0D1F", "25 cm or more")]


def flt(lo, hi):
    p = "<ogc:PropertyName>rslr50_cm</ogc:PropertyName>"
    parts = []
    if lo is not None:
        parts.append(f"<ogc:PropertyIsGreaterThanOrEqualTo>{p}<ogc:Literal>{lo}</ogc:Literal></ogc:PropertyIsGreaterThanOrEqualTo>")
    if hi is not None:
        parts.append(f"<ogc:PropertyIsLessThan>{p}<ogc:Literal>{hi}</ogc:Literal></ogc:PropertyIsLessThan>")
    return "<ogc:Filter>" + (parts[0] if len(parts) == 1 else "<ogc:And>" + "".join(parts) + "</ogc:And>") + "</ogc:Filter>"


rules = "".join(
    f'<Rule><Name>{t}</Name><Title>Relative sea-level rise by 2050: {t}</Title>{flt(lo, hi)}<PolygonSymbolizer><Fill>'
    f'<CssParameter name="fill">{c}</CssParameter><CssParameter name="fill-opacity">0.85</CssParameter></Fill><Stroke>'
    f'<CssParameter name="stroke">#333333</CssParameter><CssParameter name="stroke-width">0.8</CssParameter></Stroke></PolygonSymbolizer></Rule>'
    for lo, hi, c, t in CLASSES)
label = ('<Rule><Name>labels</Name><TextSymbolizer><Label><ogc:PropertyName>rslr50_cm</ogc:PropertyName> cm</Label>'
         '<Font><CssParameter name="font-family">SansSerif</CssParameter><CssParameter name="font-size">12</CssParameter>'
         '<CssParameter name="font-weight">bold</CssParameter></Font><LabelPlacement><PointPlacement><AnchorPoint><AnchorPointX>0.5</AnchorPointX>'
         '<AnchorPointY>0.5</AnchorPointY></AnchorPoint></PointPlacement></LabelPlacement><Halo><Radius>2</Radius><Fill>'
         '<CssParameter name="fill">#FFFFFF</CssParameter></Fill></Halo><Fill><CssParameter name="fill">#111111</CssParameter></Fill>'
         '<VendorOption name="maxDisplacement">0</VendorOption><VendorOption name="conflictResolution">false</VendorOption>'
         '</TextSymbolizer></Rule>')
SLD = ('<?xml version="1.0" encoding="UTF-8"?>\n<StyledLayerDescriptor version="1.0.0" xmlns="http://www.opengis.net/sld" '
       'xmlns:ogc="http://www.opengis.net/ogc" xmlns:xlink="http://www.w3.org/1999/xlink" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
       'xsi:schemaLocation="http://www.opengis.net/sld http://schemas.opengis.net/sld/1.0.0/StyledLayerDescriptor.xsd">\n'
       f'<NamedLayer><Name>{NAME}</Name><UserStyle><Title>Relative sea-level rise by 2050 if trends continue</Title><FeatureTypeStyle>'
       + rules + label + '</FeatureTypeStyle></UserStyle></NamedLayer></StyledLayerDescriptor>\n')
open(f"{P}/{NAME}.sld", "w").write(SLD)

CSS = """<style>
.kq{font-size:13px;line-height:1.4;color:#222;max-width:380px}
.kq .verdict{font-size:18px;font-weight:700;margin:0 0 2px}.kq .where{color:#666;font-size:12px;margin-bottom:10px}
.kq .tiles{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin-bottom:8px}
.kq .tile{background:#f5f4f0;border-radius:6px;padding:6px 8px}.kq .tile .k{color:#666;font-size:11px}
.kq .tile .v{font-weight:700;font-size:15px;white-space:nowrap}.kq .tile.hi{background:#f6e3df}
.kq table{border-collapse:collapse;width:100%}.kq td{padding:3px 0;vertical-align:top}
.kq td.k{color:#666;white-space:nowrap;padding-right:12px;width:1%}
.kq .note{margin-top:10px;padding:7px 9px;background:#f3f0e8;border-left:3px solid #b8a77a;border-radius:4px}
.kq .foot{margin-top:8px;color:#888;font-size:11px}
</style>"""
ROW = '<tr><td class="k">{k}</td><td><b>{v}</b></td></tr>'
TEMPLATE = (CSS + '<div class="kq"><div class="verdict">${properties.name}</div>'
            '<div class="where">If the 2017-2024 rates continue from 2025</div><div class="tiles">'
            '<div class="tile hi"><div class="k">Relative sea-level rise by 2050</div><div class="v">${properties.rslr50_cm} cm</div></div>'
            '<div class="tile"><div class="k">Sea alone by 2050</div><div class="v">${properties.sea50_cm} cm</div></div>'
            '<div class="tile"><div class="k">Times the sea</div><div class="v">${properties.x_sea}x</div></div></div><table>'
            + ROW.format(k="By 2030", v="${properties.rslr30_cm} cm (land ${properties.land30_cm} cm)")
            + ROW.format(k="By 2050", v="${properties.rslr50_cm} cm (land ${properties.land50_cm} cm)")
            + ROW.format(k="Land movement", v="${properties.land_mm} mm/yr (median of the area)")
            + ROW.format(k="Relative sea-level rise", v="${properties.rslr_mm} mm/yr")
            + '</table><div class="note">${properties.signif}</div><div class="foot">' + CAVEAT + '</div></div>')


def post_style(path, pk):
    b = open(path, "rb").read(); n = os.path.basename(path)
    r = api.post("/api/v2/uploads/upload", {"base_file": SimpleUploadedFile(n, b), "sld_file": SimpleUploadedFile(n, b),
                 "action": "resource_style_upload", "resource_pk": pk, "store_spatial_files": True}, format="multipart", **HOST)
    if r.status_code != 201:
        raise RuntimeError(f"{n}: HTTP {r.status_code} {getattr(r, 'data', r.content)}")
    return r.data["execution_id"]


if not Dataset.objects.filter(name=NAME).exists():
    report(wait([post_file(f"{P}/{NAME}.gpkg")], timeout=300))
d = Dataset.objects.get(name=NAME)
x = list(wait([post_style(f"{P}/{NAME}.sld", d.pk)], timeout=180).values())[0]
live = urllib.request.urlopen("http://geoserver:8080/geoserver/ows?service=WMS&version=1.1.1&request=GetStyles&layers=geonode:" + NAME,
                              timeout=60).read().decode()
print("style:", x.status, "applied" if "if trends continue" in live else "NOT APPLIED")
r = api.patch(f"/api/v2/datasets/{d.pk}", {
    "title": "If trends continue - relative sea-level rise by 2030 and 2050",
    "abstract": "For each named area: the relative sea-level rise (local sea-level rise of 1.75 mm/yr plus the area's median land sinking) "
                "by 2030 and 2050, if the 2017-2024 rates simply continued from 2025. label = rank by sinking. " + CAVEAT,
    "featureinfo_custom_template": TEMPLATE}, format="json", **HOST)
Dataset.objects.filter(pk=d.pk).update(use_featureinfo_custom_template=True)
Dataset.objects.get(pk=d.pk).keywords.add("Kochi", "land subsidence", "sea-level rise", "projection", "InSAR")
print("metadata:", r.status_code, "| pk", d.pk)


def nc(c):
    c["queryable"] = False
    return c


def proj_layer():
    c = layer_cfg(NAME)
    c["featureInfo"] = {"format": "TEMPLATE", "template": TEMPLATE}
    return c


# map
TITLE = "If trends continue - Kochi 2030 and 2050"
layers = [nc(layer_cfg("kochi_focus_movement_class", True, 0.45)), nc(layer_cfg("kochi_focus_area")), proj_layer()]
blob = {"version": 2, "map": {"center": {"x": 76.285, "y": 9.96, "crs": "EPSG:4326"}, "zoom": 12, "projection": "EPSG:3857", "units": "m",
                              "maxExtent": [-20037508.34, -20037508.34, 20037508.34, 20037508.34], "mapOptions": {},
                              "layers": backgrounds() + layers, "groups": [], "backgrounds": []}}
ml = [{"extra_params": {"msId": l["id"]}, "current_style": "", "name": l["name"], "order": i, "opacity": l.get("opacity", 1),
       "visibility": l.get("visibility", True)} for i, l in enumerate(layers)]
mabs = ("Relative sea-level rise by 2030 and 2050 for each named area, if the 2017-2024 land movement continued unchanged from 2025. "
        "The number in each circle is the rise by 2050 in cm; the sea alone gives 4.4 cm. Click a circle for details. " + CAVEAT)
m = Map.objects.filter(title=TITLE).first()
if m:
    r = api.patch(f"/api/v2/maps/{m.pk}", {"data": blob, "maplayers": ml, "abstract": mabs}, format="json", **HOST)
    print("map updated", m.pk, r.status_code)
else:
    r = api.post("/api/v2/maps", {"title": TITLE, "abstract": mabs, "data": blob, "maplayers": ml}, format="json", **HOST)
    print("map created", r.status_code, r.data["map"]["pk"] if r.status_code < 300 else r.data)
m = Map.objects.get(title=TITLE)

# GeoStory chapter after 'Land at risk'
g = GeoApp.objects.get(name="kochi_geostory")
sblob = g.blob
res = story_map("If trends continue", [nc(layer_cfg("kochi_focus_area")), proj_layer()], 76.285, 9.95, 12)
sblob["resources"] = [x for x in sblob["resources"] if not (x.get("type") == "map" and x.get("data", {}).get("title") == "If trends continue")]
sblob["resources"].append(res)
html = ("<h2>If trends continue</h2><p>If the 2017-2024 rates simply continued from 2025, the sea would rise relative to the land by "
        "about <b>32 cm by 2050 at Edakochi / Kumbalam</b> and <b>22 cm at Kumbalangi</b>, against <b>4.4 cm</b> from the sea alone. "
        "Kadavanthra, Thoppumpady / Palluruthy, Ernakulam South and Fort Kochi would see 12-14 cm, about three times the sea alone. "
        "The number in each circle is the 2050 rise in cm.</p><p style=\"font-size:0.85em\">" + CAVEAT +
        f" <a href=\"/catalogue/#/map/{m.pk}\">Open the projection map</a>.</p>")
sec = {"id": "ch6b", "type": "immersive", "title": "If trends continue", "contents": [{
    "id": uid(), "type": "column", "align": "left", "size": "small", "theme": "", "contents": [{"id": uid(), "type": "text", "html": html}],
    "background": {"fit": "cover", "size": "full", "align": "center", "type": "map", "resourceId": res["id"]}}]}
secs = [s for s in sblob["sections"] if s["id"] != "ch6b"]
i = next(k for k, s in enumerate(secs) if s["id"] == "ch6") + 1
sblob["sections"] = secs[:i] + [sec] + secs[i:]
r = api.patch(f"/api/v2/geoapps/{g.pk}", {"data": sblob}, format="json", **HOST)
print("story:", r.status_code, [s["id"] for s in GeoApp.objects.get(pk=g.pk).blob["sections"]])
