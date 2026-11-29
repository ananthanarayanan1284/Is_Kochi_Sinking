"""Publish the click-for-details layer with an invisible style and a readable popup, and make it the clickable layer in maps 20, 36, 37."""
import sys, urllib.request

sys.path.insert(0, "/tmp/gn")
from gnmap import *
from geonode.layers.models import Dataset
from geonode.maps.models import Map

NAME = "kochi_pixel_info"
P = "/tmp/px"
SLD = """<?xml version="1.0" encoding="UTF-8"?>
<StyledLayerDescriptor version="1.0.0" xmlns="http://www.opengis.net/sld" xmlns:ogc="http://www.opengis.net/ogc"
  xmlns:xlink="http://www.w3.org/1999/xlink" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
  xsi:schemaLocation="http://www.opengis.net/sld http://schemas.opengis.net/sld/1.0.0/StyledLayerDescriptor.xsd">
<NamedLayer><Name>kochi_pixel_info</Name><UserStyle><Title>Click any pixel for details</Title><FeatureTypeStyle>
<Rule><Name>pixel</Name><Title>Click any measured pixel for its values</Title><PolygonSymbolizer><Fill>
<CssParameter name="fill">#FFFFFF</CssParameter><CssParameter name="fill-opacity">0.01</CssParameter></Fill></PolygonSymbolizer></Rule>
</FeatureTypeStyle></UserStyle></NamedLayer></StyledLayerDescriptor>
"""
open(f"{P}/{NAME}.sld", "w").write(SLD)

ROW = '<tr><td style="padding:2px 8px 2px 0;color:#666;vertical-align:top">{k}</td><td style="padding:2px 0"><b>{v}</b></td></tr>'
YEARS = range(2018, 2026)
TEMPLATE = (
    '<div style="font-size:13px;line-height:1.35;max-width:340px">'
    '<div style="font-size:16px;font-weight:bold;margin-bottom:2px">${properties.verdict}</div>'
    '<div style="color:#666;margin-bottom:8px">${properties.area} &middot; ${properties.lat} N, ${properties.lon} E</div>'
    '<table style="border-collapse:collapse">'
    + ROW.format(k="Vertical rate", v="${properties.vel} &plusmn; ${properties.unc} mm/yr")
    + ROW.format(k="Class", v="${properties.cls_txt}")
    + ROW.format(k="Total 2017-2024", v="${properties.cum} mm")
    + ROW.format(k="Independent check", v="${properties.chk}")
    + ROW.format(k="Land below 10 m", v="${properties.low10}")
    + ROW.format(k="Confirmed risk zone", v="${properties.zone}")
    + ROW.format(k="Relative sea-level rise", v="${properties.rslr}")
    + '</table>'
    '<div style="margin:10px 0 2px;color:#666">Year by year: dry seasons, mm since 2017 (dashed line = 0)</div>'
    '<svg width="200" height="62" viewBox="0 0 200 62" style="display:block">'
    '<rect x="0" y="0" width="200" height="56" fill="#f6f6f4"/>'
    '<line x1="0" y1="13.6" x2="200" y2="13.6" stroke="#999" stroke-dasharray="3 3"/>'
    '<polyline points="${properties.spark}" fill="none" stroke="#B2182B" stroke-width="2.5"/>'
    '</svg>'
    '<div style="display:flex;justify-content:space-between;width:200px;color:#888;font-size:11px"><span>2017</span><span>Dec 2024</span></div>'
    ''
    '<table style="border-collapse:collapse;margin-top:6px;font-size:12px"><tr>'
    + "".join(f'<td style="padding:1px 5px;color:#666">{y if y < 2025 else "Dec 24"}</td>' for y in YEARS)
    + '</tr><tr>' + "".join(f'<td style="padding:1px 5px"><b>${{properties.y{y}}}</b></td>' for y in YEARS) + '</tr></table>'
    '<div style="margin-top:8px;padding:6px 8px;background:#f3f0e8;border-radius:4px">${properties.note}</div>'
    '<div style="margin-top:6px;color:#888;font-size:11px">80 m pixel, Sentinel-1 2017-2024, vertical, relative to Kakkanad. '
    'Values within +/-3 mm/yr are not significant.</div></div>'
)


def post_style(path, pk):
    b = open(path, "rb").read(); n = os.path.basename(path)
    r = api.post("/api/v2/uploads/upload", {"base_file": SimpleUploadedFile(n, b), "sld_file": SimpleUploadedFile(n, b),
                 "action": "resource_style_upload", "resource_pk": pk, "store_spatial_files": True}, format="multipart", **HOST)
    if r.status_code != 201:
        raise RuntimeError(f"{n}: HTTP {r.status_code} {getattr(r, 'data', r.content)}")
    return r.data["execution_id"]


if not Dataset.objects.filter(name=NAME).exists():
    report(wait([post_file(f"{P}/{NAME}.gpkg")], timeout=1200))
d = Dataset.objects.get(name=NAME)
x = list(wait([post_style(f"{P}/{NAME}.sld", d.pk)], timeout=240).values())[0]
live = urllib.request.urlopen("http://geoserver:8080/geoserver/ows?service=WMS&version=1.1.1&request=GetStyles&layers=geonode:" + NAME,
                              timeout=60).read().decode()
print("style:", x.status, "applied" if "Click any measured pixel" in live else "NOT APPLIED")
r = api.patch(f"/api/v2/datasets/{d.pk}", {
    "title": "Click for details - every measured 80 m pixel",
    "abstract": "One invisible 80 m cell for each of the 90,255 measured pixels of the study area. Click a pixel on a map to see its "
                "vertical rate and uncertainty, significance class, total movement 2017-2024, dry-season values year by year with a small "
                "chart, the independent re-measurement, whether it is land below 10 m or in a confirmed risk zone, the relative "
                "sea-level rise there, and the nearest named area. Made from the published 80 m layers; nothing re-processed.",
    "featureinfo_custom_template": TEMPLATE, "use_featureinfo_custom_template": True}, format="json", **HOST)
d = Dataset.objects.get(pk=d.pk)
d.keywords.add("Kochi", "land subsidence", "InSAR", "Sentinel-1", "pixel values")
Dataset.objects.filter(pk=d.pk).update(use_featureinfo_custom_template=True)
print("metadata:", r.status_code, "| template stored:", bool(d.featureinfo_custom_template), d.use_featureinfo_custom_template, "| pk", d.pk)

for pk in (20, 36, 37):
    m = Map.objects.get(pk=pk)
    blob = m.blob
    layers = [l for l in blob["map"]["layers"] if l.get("group") != "background" and l.get("name") != f"geonode:{NAME}"]
    for l in layers:
        l["queryable"] = False
    info = layer_cfg(NAME)
    info["featureInfo"] = {"format": "TEMPLATE", "template": TEMPLATE}
    layers.append(info)
    blob["map"]["layers"] = [l for l in blob["map"]["layers"] if l.get("group") == "background"] + layers
    ml = [{"extra_params": {"msId": l["id"]}, "current_style": "", "name": l["name"], "order": i, "opacity": l.get("opacity", 1),
           "visibility": l.get("visibility", True)} for i, l in enumerate(layers)]
    r = api.patch(f"/api/v2/maps/{pk}", {"data": blob, "maplayers": ml}, format="json", **HOST)
    print(f"map {pk}: {r.status_code}, clickable layer on top, layers {Map.objects.get(pk=pk).maplayers.count()}")
