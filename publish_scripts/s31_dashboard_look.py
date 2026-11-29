"""Dashboard look: coloured bars (marker.color), ranking sorted most-sinking first, and a 2050 projection chart."""
import sys

sys.path.insert(0, "/tmp/gn")
from gnmap import *
from geonode.geoapps.models import GeoApp

ABSTRACT = ("Land subsidence in Kochi's focus area (76.20-76.33 E, 9.86-10.05 N), where 84% of the fast-sinking pixels are. About 25 km2 "
            "of land below 10 m is sinking faster than 5 mm/yr across the whole study area (confirmed by an independent set of images); "
            "23.9 km2 of it lies in the focus area. Vertical movement relative to Kakkanad; values within +/-3 mm/yr are not "
            "significant. The charts and table follow the map view. The drop looks steeper after 2021, but this is not evidence of "
            "acceleration: the validation found the zero level of the whole area shifts between the two halves of the period. "
            "The 2050 chart is a straight-line extension of the 2017-2024 rates from 2025, not a forecast.")


def wlayer(name):
    c = layer_cfg(name)
    return {k: c[k] for k in ("id", "type", "name", "title", "url", "format", "search", "bbox", "visibility", "tileSize", "style")}


def nc(c):
    c["queryable"] = False
    return c


map_layers = [nc(layer_cfg("kochi_focus_movement_class", True, 0.7)), layer_cfg("kochi_focus_risk_zones"),
              nc(layer_cfg("kochi_focus_area")), layer_cfg("kochi_validation_sites"), layer_cfg("kochi_areas")]
areas, zones, fzones = wlayer("kochi_areas"), wlayer("kochi_risk_zones_confirmed"), wlayer("kochi_focus_risk_zones")
yearly, proj = wlayer("kochi_focus_yearly_80m"), wlayer("kochi_projection_2050")
map_id, ms_id = uid(), uid()
deps = {k: f"widgets[{map_id}].maps[{ms_id}].{k}" for k in ("viewport", "center", "zoom")}


def counter(title, layer, grid):
    return {"id": uid(), "widgetType": "counter", "title": title, "layer": layer,
            "options": {"aggregateFunction": "Sum", "aggregationAttribute": "area_km2", "seriesOptions": [{"uom": "km2"}]},
            "series": [{"dataKey": "Sum(area_km2)"}], "counterOpts": {"format": ".1f"}, "mapSync": False, "dataGrid": grid}


def chart(title, layer, group, attr, colour, grid, kind="bar", sort="groupBy"):
    cid, tid = uid(), uid()
    style = ({"msMode": "simple", "line": {"color": "rgb(0, 0, 0)", "width": 0}, "marker": {"color": colour}} if kind == "bar"
             else {"line": {"color": colour, "width": 2}, "marker": {"color": colour, "size": 6}})
    return {"id": uid(), "widgetType": "chart", "title": title, "selectedChartId": cid, "selectedTraceId": tid, "mapSync": True,
            "dependenciesMap": deps,
            "charts": [{"chartId": cid, "name": "Chart-1", "cartesian": True, "legend": False,
                        "xAxisOpts": [{"id": 0, "angle": -45, "hide": False, "type": "category"}], "yAxisOpts": [{"id": 0, "hide": False}],
                        "traces": [{"id": tid, "name": title, "type": kind, "layer": layer, "geomProp": "geom", "sortBy": sort,
                                    "style": style,
                                    "options": {"groupByAttributes": group, "aggregationAttribute": attr, "aggregateFunction": "Average"}}]}],
            "dataGrid": grid}


w_map = {"id": map_id, "widgetType": "map", "title": "Focus area: the sinking coast", "selectedMapId": ms_id,
         "maps": [{"mapId": ms_id, "layers": backgrounds() + map_layers, "groups": [], "center": {"x": 76.265, "y": 9.955, "crs": "EPSG:4326"},
                   "zoom": 11, "projection": "EPSG:3857", "units": "m", "mapOptions": {},
                   "maxExtent": [-20037508.34, -20037508.34, 20037508.34, 20037508.34]}],
         "dataGrid": {"x": 0, "y": 0, "w": 4, "h": 3}}
widgets = [
    w_map,
    counter("Confirmed land at risk: whole study area (below 10 m, sinking > 5 mm/yr)", zones, {"x": 4, "y": 0, "w": 2, "h": 1}),
    counter("Confirmed land at risk: inside the focus area", fzones, {"x": 4, "y": 1, "w": 2, "h": 1}),
    chart("Median vertical movement by neighbourhood (mm/yr), most sinking first", proj, "label", "land_mm", "#D6604D",
          {"x": 4, "y": 2, "w": 2, "h": 3}),
    chart("Year by year: average movement since the 2017 dry season, pixels in view (mm)", yearly, "season", "cum_mm", "#B2182B",
          {"x": 0, "y": 3, "w": 4, "h": 2}),
    chart("If trends continue: relative sea-level rise by 2050 (cm); the sea alone gives 4.4 cm", proj, "label", "rslr50_cm", "#8E0D1F",
          {"x": 0, "y": 5, "w": 6, "h": 2}),
    {"id": uid(), "widgetType": "table", "layer": areas, "geomProp": "geom", "mapSync": True, "dependenciesMap": deps,
     "title": "Neighbourhood ranking. med_mm: median mm/yr. p10_mm: fastest tenth. risk_pct: % of low land above the 1.75 mm/yr "
              "threshold (upper bound). hc_pct: % sinking > 5 mm/yr",
     "options": {"propertyName": ["rank", "name", "n_pts", "med_mm", "p10_mm", "low_pct", "risk_pct", "hc_pct"]},
     "dataGrid": {"x": 0, "y": 7, "w": 6, "h": 2}},
]
md = [{"i": w["id"], **w["dataGrid"], "moved": False, "static": False} for w in widgets]
g = GeoApp.objects.get(name="kochi_dashboard")
r = api.patch(f"/api/v2/geoapps/{g.pk}", {"data": {"version": 1, "widgets": widgets, "layouts": {"md": md, "xxs": md}},
                                          "abstract": ABSTRACT}, format="json", **HOST)
print("dashboard", g.pk, r.status_code, "widgets", len(GeoApp.objects.get(pk=g.pk).blob["widgets"]))
