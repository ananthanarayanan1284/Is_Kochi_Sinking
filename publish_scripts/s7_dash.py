"""Stage 7: build the dashboard: map, ranking chart, confirmed-area counter and table."""
import sys

sys.path.insert(0, "/tmp/gn")
from gnmap import *
from geonode.geoapps.models import GeoApp

TITLE = "Kochi land subsidence dashboard"
ABSTRACT = ("Neighbourhood ranking and land at risk for Kochi, 2017-2024. About 25 km2 of land below 10 m is sinking faster than "
            "5 mm/yr, confirmed by an independent set of satellite images. Vertical movement relative to Kakkanad; values within "
            "+/-3 mm/yr are not significant. The chart and table follow the map view.")


def wlayer(name):
    c = layer_cfg(name)
    return {k: c[k] for k in ("id", "type", "name", "title", "url", "format", "search", "bbox", "visibility", "tileSize", "style")}


main_layers = [layer_cfg("kochi_movement_class", True, 0.6), layer_cfg("kochi_uncertain_south"), layer_cfg("kochi_risk_zones_confirmed"),
               layer_cfg("kochi_study_area"), layer_cfg("kochi_validation_sites"), layer_cfg("kochi_areas")]
areas = wlayer("kochi_areas")
zones = wlayer("kochi_risk_zones_confirmed")

map_id, ms_id, chart_id, chart_ms, trace_id, count_id, table_id = uid(), uid(), uid(), uid(), uid(), uid(), uid()
deps = {k: f"widgets[{map_id}].maps[{ms_id}].{k}" for k in ("viewport", "center", "zoom")}

w_map = {
    "id": map_id, "widgetType": "map", "title": "Kochi ground movement", "selectedMapId": ms_id,
    "maps": [{"mapId": ms_id, "layers": backgrounds() + main_layers, "groups": [], "center": {"x": 76.3, "y": 9.97, "crs": "EPSG:4326"},
              "zoom": 11, "projection": "EPSG:3857", "units": "m", "mapOptions": {},
              "maxExtent": [-20037508.34, -20037508.34, 20037508.34, 20037508.34]}],
    "dataGrid": {"x": 0, "y": 0, "w": 4, "h": 3},
}
w_chart = {
    "id": chart_id, "widgetType": "chart", "title": "Median vertical movement by neighbourhood (mm/yr)", "selectedChartId": chart_ms,
    "selectedTraceId": trace_id, "mapSync": True, "dependenciesMap": deps,
    "charts": [{"chartId": chart_ms, "name": "Chart-1", "cartesian": True, "legend": False,
                "xAxisOpts": [{"id": 0, "angle": -45, "hide": False, "categoryorder": "total ascending"}], "yAxisOpts": [{"id": 0, "hide": False}],
                "traces": [{"id": trace_id, "name": "Median mm/yr", "type": "bar", "layer": areas, "geomProp": "geom",
                            "options": {"groupByAttributes": "name", "aggregationAttribute": "med_mm", "aggregateFunction": "Average"},
                            "style": {"msMode": "simple", "color": "#D6604D", "line": {"color": "#D6604D", "width": 0}}}]}],
    "dataGrid": {"x": 4, "y": 1, "w": 2, "h": 2},
}
w_count = {
    "id": count_id, "widgetType": "counter", "title": "Confirmed land at risk (below 10 m, sinking > 5 mm/yr)", "layer": zones,
    "options": {"aggregateFunction": "Sum", "aggregationAttribute": "area_km2", "seriesOptions": [{"uom": "km2"}]},
    "series": [{"dataKey": "Sum(area_km2)"}], "counterOpts": {"format": ".1f"}, "mapSync": False,
    "dataGrid": {"x": 4, "y": 0, "w": 2, "h": 1},
}
w_table = {
    "id": table_id, "widgetType": "table", "title": "Neighbourhood ranking. med_mm: median mm/yr. p10_mm: fastest tenth. risk_pct: % of low land above the 1.75 mm/yr threshold (upper bound). hc_pct: % sinking > 5 mm/yr", "layer": areas,
    "geomProp": "geom", "mapSync": True, "dependenciesMap": deps,
    "options": {"propertyName": ["rank", "name", "n_pts", "med_mm", "p10_mm", "low_pct", "risk_pct", "hc_pct"]},
    "fields": [{"name": "rank", "alias": "Rank"}, {"name": "name", "alias": "Area"}, {"name": "n_pts", "alias": "Measured points"},
               {"name": "med_mm", "alias": "Median mm/yr"}, {"name": "p10_mm", "alias": "Fastest tenth mm/yr"},
               {"name": "low_pct", "alias": "% low-lying"}, {"name": "risk_pct", "alias": "% of low land at risk (upper bound)"},
               {"name": "hc_pct", "alias": "% sinking > 5 mm/yr"}],
    "dataGrid": {"x": 0, "y": 3, "w": 6, "h": 2},
}
widgets = [w_map, w_count, w_chart, w_table]
md = [{"i": w["id"], **w["dataGrid"], "moved": False, "static": False} for w in widgets]
blob = {"version": 1, "widgets": widgets, "layouts": {"md": md, "xxs": md}}

g = GeoApp.objects.filter(name="kochi_dashboard").first()
if g:
    r = api.patch(f"/api/v2/geoapps/{g.pk}", {"data": blob}, format="json", **HOST)
    print("updated", g.pk, r.status_code)
else:
    r = api.post("/api/v2/geoapps", {"name": "kochi_dashboard", "title": TITLE, "abstract": ABSTRACT, "resource_type": "dashboard",
                                     "data": blob}, format="json", **HOST)
    print("created", r.status_code, str(getattr(r, "data", ""))[:300] if r.status_code >= 300 else "")
g = GeoApp.objects.get(name="kochi_dashboard")
print("dashboard pk:", g.pk, "| title:", g.title, "| widgets:", len(g.blob["widgets"]))
print("anonymous can view:", api.__class__().get(f"/api/v2/geoapps/{g.pk}", **HOST).status_code)
