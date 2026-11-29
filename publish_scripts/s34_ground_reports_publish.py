"""Publish 'Ground reports from residents' (kochi_ground_reports): an empty point layer that kobo_alerts/kobo_watch.ps1 fills with
KoboToolbox reports. Style (purple by severity), popup, and a place on top of main map 20. No InSAR data is changed."""
import sys, urllib.request

sys.path.insert(0, "/tmp/gn")
from gnmap import *
from osgeo import ogr, osr
from django.db import connections
from geonode.layers.models import Dataset
from geonode.maps.models import Map

ogr.UseExceptions()
NAME = "kochi_ground_reports"
P = "/tmp/gr"
os.makedirs(P, exist_ok=True)
FIELDS = ["submitted", "problem", "severity", "sev", "since", "worse", "notes", "photo", "insar", "insar_cls", "zone", "low10",
          "area", "lat", "lon"]

# 1. empty layer with the right fields. Two seed points at the study-area corners give the layer a sensible extent; they are
#    deleted straight after the upload.
gp = f"{P}/{NAME}.gpkg"
if os.path.exists(gp):
    os.remove(gp)
wgs = osr.SpatialReference(); wgs.ImportFromEPSG(4326); wgs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
ds = ogr.GetDriverByName("GPKG").CreateDataSource(gp)
lyr = ds.CreateLayer(NAME, wgs, ogr.wkbPoint)
lyr.CreateField(ogr.FieldDefn("kobo_id", ogr.OFTInteger))
for f in FIELDS:
    lyr.CreateField(ogr.FieldDefn(f, ogr.OFTString))
for i, (x, y) in enumerate([(76.20, 9.78), (76.43, 10.18)]):
    ft = ogr.Feature(lyr.GetLayerDefn())
    ft.SetField("kobo_id", -1 - i)
    for f in FIELDS:
        ft.SetField(f, "seed")
    g = ogr.Geometry(ogr.wkbPoint); g.AddPoint_2D(x, y)
    ft.SetGeometry(g)
    lyr.CreateFeature(ft)
ds = None

SEV = [("severe", "Severe", "#6A1B9A", 16, "#FFFFFF", 2), ("moderate", "Moderate", "#AB47BC", 13, "#FFFFFF", 2),
       ("minor", "Minor", "#E1BEE7", 11, "#6A1B9A", 1.5)]
rules = "".join(
    f'<Rule><Name>{code}</Name><Title>Resident report: {label.lower()}</Title><ogc:Filter><ogc:PropertyIsEqualTo>'
    f'<ogc:PropertyName>sev</ogc:PropertyName><ogc:Literal>{code}</ogc:Literal></ogc:PropertyIsEqualTo></ogc:Filter>'
    f'<PointSymbolizer><Graphic><Mark><WellKnownName>circle</WellKnownName><Fill><CssParameter name="fill">{fill}</CssParameter></Fill>'
    f'<Stroke><CssParameter name="stroke">{stroke}</CssParameter><CssParameter name="stroke-width">{sw}</CssParameter></Stroke>'
    f'</Mark><Size>{size}</Size></Graphic></PointSymbolizer></Rule>' for code, label, fill, size, stroke, sw in SEV)
SLD = ('<?xml version="1.0" encoding="UTF-8"?>\n<StyledLayerDescriptor version="1.0.0" xmlns="http://www.opengis.net/sld" '
       'xmlns:ogc="http://www.opengis.net/ogc" xmlns:xlink="http://www.w3.org/1999/xlink" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
       'xsi:schemaLocation="http://www.opengis.net/sld http://schemas.opengis.net/sld/1.0.0/StyledLayerDescriptor.xsd">\n'
       f'<NamedLayer><Name>{NAME}</Name><UserStyle><Title>Ground reports from residents (KoboToolbox)</Title><FeatureTypeStyle>'
       + rules + '</FeatureTypeStyle></UserStyle></NamedLayer></StyledLayerDescriptor>\n')
open(f"{P}/{NAME}.sld", "w").write(SLD)

CSS = """<style>
.kr{font-size:13px;line-height:1.4;color:#222;max-width:380px}
.kr .badge{display:inline-block;padding:2px 10px;border-radius:12px;font-weight:600;font-size:12px;margin-bottom:6px;background:#E1BEE7;color:#222}
.kr .badge[data-s="severe"]{background:#6A1B9A;color:#fff}.kr .badge[data-s="moderate"]{background:#AB47BC;color:#fff}
.kr .verdict{font-size:18px;font-weight:700;margin:0 0 2px}
.kr .where{color:#666;font-size:12px;margin-bottom:10px}
.kr .tiles{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin-bottom:4px}
.kr .tile{background:#f5f4f0;border-radius:6px;padding:6px 8px}
.kr .tile .k{color:#666;font-size:11px;white-space:nowrap}.kr .tile .v{font-weight:700;font-size:13px}
.kr .h{font-size:11px;letter-spacing:.04em;text-transform:uppercase;color:#888;margin:12px 0 4px;font-weight:600}
.kr table{border-collapse:collapse;width:100%}.kr td{padding:3px 0;vertical-align:top}
.kr td.k{color:#666;white-space:nowrap;padding-right:12px;width:1%}
.kr .note{margin-top:10px;padding:7px 9px;background:#f3eef6;border-left:3px solid #AB47BC;border-radius:4px}
.kr .foot{margin-top:8px;color:#888;font-size:11px}
</style>"""
ROW = '<tr><td class="k">{k}</td><td><b>{v}</b></td></tr>'
TILE = '<div class="tile"><div class="k">{k}</div><div class="v">{v}</div></div>'
TEMPLATE = (CSS + '<div class="kr"><span class="badge" data-s="${properties.sev}">${properties.severity}</span>'
            '<div class="verdict">${properties.problem}</div>'
            '<div class="where">Resident report &middot; ${properties.area} &middot; ${properties.lat} N, ${properties.lon} E</div>'
            '<div class="tiles">' + TILE.format(k="Since", v="${properties.since}") + TILE.format(k="Getting worse", v="${properties.worse}")
            + TILE.format(k="Reported", v="${properties.submitted}") + '</div>'
            '<div class="h">What the satellite measured here</div><table>'
            + ROW.format(k="Vertical rate", v="${properties.insar}") + ROW.format(k="Class", v="${properties.insar_cls}")
            + ROW.format(k="Land below 10 m", v="${properties.low10}") + ROW.format(k="Confirmed risk zone", v="${properties.zone}")
            + '</table><div class="note">${properties.notes}</div>'
            '<div class="foot">From the KoboToolbox form "Kochi ground sinking report". Not checked on site. Photo: ${properties.photo} '
            '(kept in KoboToolbox). Satellite values: 80 m pixel, 2017-2024, relative to Kakkanad.</div></div>')


def post_style(path, pk):
    b = open(path, "rb").read(); n = os.path.basename(path)
    r = api.post("/api/v2/uploads/upload", {"base_file": SimpleUploadedFile(n, b), "sld_file": SimpleUploadedFile(n, b),
                 "action": "resource_style_upload", "resource_pk": pk, "store_spatial_files": True}, format="multipart", **HOST)
    if r.status_code != 201:
        raise RuntimeError(f"{n}: HTTP {r.status_code} {getattr(r, 'data', r.content)}")
    return r.data["execution_id"]


if not Dataset.objects.filter(name=NAME).exists():
    report(wait([post_file(gp)], timeout=600))
d = Dataset.objects.get(name=NAME)
x = list(wait([post_style(f"{P}/{NAME}.sld", d.pk)], timeout=240).values())[0]
live = urllib.request.urlopen("http://geoserver:8080/geoserver/ows?service=WMS&version=1.1.1&request=GetStyles&layers=geonode:" + NAME,
                              timeout=60).read().decode()
print("style:", x.status, "applied" if "Resident report: severe" in live else "NOT APPLIED")
r = api.patch(f"/api/v2/datasets/{d.pk}", {
    "title": "Ground reports from residents - KoboToolbox",
    "abstract": "Reports of cracks, tilting and flooding sent by residents with the KoboToolbox form 'Kochi ground sinking report'. "
                "Each point carries what the person reported and, for comparison, what the satellite measured in the 80 m pixel at "
                "that place (2017-2024, vertical, relative to Kakkanad). Reports are added automatically by kobo_alerts/kobo_watch.ps1. "
                "They are not checked on site, and the form collects no names or phone numbers.",
    "featureinfo_custom_template": TEMPLATE, "use_featureinfo_custom_template": True}, format="json", **HOST)
Dataset.objects.filter(pk=d.pk).update(use_featureinfo_custom_template=True)
Dataset.objects.get(pk=d.pk).keywords.add("Kochi", "land subsidence", "citizen reports", "KoboToolbox", "mobile GIS")
print("metadata:", r.status_code, "| pk", d.pk)

# 2. remove the two seed points
c = connections["datastore"].cursor()
c.execute(f"delete from {NAME} where kobo_id < 0")
c.execute(f"select count(*) from {NAME}")
print("rows after removing seeds:", c.fetchone()[0])
c.execute("select column_name from information_schema.columns where table_name=%s order by ordinal_position", [NAME])
print("columns:", [r[0] for r in c.fetchall()])

# 3. on top of main map 20, drawn as one image so new points show at once (no tile cache)
m = Map.objects.get(pk=20)
blob = m.blob
layers = [l for l in blob["map"]["layers"] if l.get("group") != "background" and l.get("name") != f"geonode:{NAME}"]
rep = layer_cfg(NAME)
rep["featureInfo"] = {"format": "TEMPLATE", "template": TEMPLATE}
rep["singleTile"] = True
rep["params"] = {"buffer": 8}
layers.append(rep)
blob["map"]["layers"] = [l for l in blob["map"]["layers"] if l.get("group") == "background"] + layers
ml = [{"extra_params": {"msId": l["id"]}, "current_style": "", "name": l["name"], "order": i, "opacity": l.get("opacity", 1),
       "visibility": l.get("visibility", True)} for i, l in enumerate(layers)]
r = api.patch("/api/v2/maps/20", {"data": blob, "maplayers": ml}, format="json", **HOST)
print("map 20:", r.status_code, "| layers", Map.objects.get(pk=20).maplayers.count(),
      "| top layer", Map.objects.get(pk=20).blob["map"]["layers"][-1]["name"])
