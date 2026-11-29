"""Dashboard 29: add a year-by-year map fixed on the 2024 dry season (80 m) and a text box that explains it and links to map 37
(the map with the Timeline). Existing widgets keep their settings; only their positions move down. A backup of the dashboard
is written first. No data is touched."""
import copy, json, sys

sys.path.insert(0, "/tmp/gn")
from gnmap import *
from geonode.geoapps.models import GeoApp

g = GeoApp.objects.get(name="kochi_dashboard")
blob = copy.deepcopy(g.blob)
if not os.path.exists("/tmp/gn/dashboard29_before.json"):  # keep the first backup (copied to backup_dashboard29_before_s35.json)
    json.dump(g.blob, open("/tmp/gn/dashboard29_before.json", "w"), indent=1)
print("before:", [(w["widgetType"], w.get("title", "")[:40], w.get("dataGrid")) for w in blob["widgets"]])

NEW_TITLE_MAP = "Year by year: dry season 2024, movement since 2017 (80 m)"
NEW_TITLE_TXT = "Watch it change year by year"
blob["widgets"] = [w for w in blob["widgets"] if w.get("title") not in (NEW_TITLE_MAP, NEW_TITLE_TXT)]

# 1. move the 2050 chart and the table down to make room
for w in blob["widgets"]:
    t = w.get("title", "")
    if t.startswith("If trends continue"):
        w["dataGrid"] = {"x": 0, "y": 8, "w": 6, "h": 2}
    elif w["widgetType"] == "table":
        w["dataGrid"] = {"x": 0, "y": 10, "w": 6, "h": 2}


def nc(c):
    c["queryable"] = False
    return c


# 2. map fixed on the 2024 dry season (the same layer and date as map 37 opens on)
ms = uid()
w_map = {"id": uid(), "widgetType": "map", "title": NEW_TITLE_MAP, "selectedMapId": ms, "mapSync": False,
         "maps": [{"mapId": ms, "layers": backgrounds() + [nc(layer_cfg("kochi_focus_area")),
                                                           nc(layer_cfg("kochi_focus_yearly_80m", time="2024-01-26T00:00:00.000Z"))],
                   "groups": [], "center": {"x": 76.265, "y": 9.955, "crs": "EPSG:4326"}, "zoom": 11, "projection": "EPSG:3857",
                   "units": "m", "mapOptions": {}, "maxExtent": [-20037508.34, -20037508.34, 20037508.34, 20037508.34]}],
         "dataGrid": {"x": 0, "y": 5, "w": 4, "h": 3}}

# 3. text box: what the map shows, a colour key and the link to the Timeline map
sq = '<span style="display:inline-block;width:12px;height:12px;background:{c};border:1px solid #bbb;margin-right:6px;vertical-align:middle"></span>'
key = "".join(f'<div style="margin:2px 0">{sq.format(c=c)}{t}</div>' for c, t in [
    ("#67001F", "down more than 6 cm"), ("#B2182B", "down 4-6 cm"), ("#D6604D", "down 2-4 cm"), ("#F4A582", "down 1-2 cm"),
    ("#F0F0EE", "within 1 cm (season-to-season noise)"), ("#92C5DE", "up 1-2 cm"), ("#4393C3", "up more than 2 cm")])
html = ("<p><b>The map on the left</b> shows how far each 80 m pixel moved between the 2017 and 2024 dry seasons, relative to "
        "Kakkanad. By 2024 the fastest-sinking tenth of the focus area was down about <b>6 cm</b>, and <b>42%</b> of the area had "
        "dropped more than 2 cm.</p>"
        f'<div style="margin:6px 0">{key}</div>'
        "<p>Single seasons wobble by about 1 cm, so read the trend. The steeper drop after 2021 is not evidence of acceleration "
        "(see the validation).</p>"
        '<p><a href="/catalogue/#/map/37" target="_blank"><b>Open the year-by-year map with the Timeline</b></a> to play 2017 to '
        "2024 season by season. A dashboard cannot hold a Timeline, so this map stays on 2024.</p>")
w_txt = {"id": uid(), "widgetType": "text", "title": NEW_TITLE_TXT, "text": html, "dataGrid": {"x": 4, "y": 5, "w": 2, "h": 3}}

blob["widgets"] += [w_map, w_txt]
md = [{"i": w["id"], **w["dataGrid"], "moved": False, "static": False} for w in blob["widgets"]]
blob["layouts"] = {"md": md, "xxs": md}
r = api.patch(f"/api/v2/geoapps/{g.pk}", {"data": blob}, format="json", **HOST)
after = GeoApp.objects.get(pk=g.pk).blob
print("dashboard", g.pk, r.status_code, "| widgets", len(after["widgets"]))
for w in after["widgets"]:
    print("  ", w["widgetType"], "|", w.get("title", "")[:60], "|", w.get("dataGrid"))
