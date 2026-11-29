"""Stage 6b: build the GeoStory. Text follows geonode_package/README.md section 5 and the handoff's 'never claim' list."""
import json, sys

sys.path.insert(0, "/tmp/gn")
from gnmap import *
from geonode.geoapps.models import GeoApp

TITLE = "Is Kochi Sinking? Mapping Coastal Land Subsidence with Sentinel-1 InSAR and an Open Web GIS Portal"
SHORT = ("This project measures how fast the ground in Kochi is sinking, using Sentinel-1 radar satellite images from 2017 "
         "to 2024, and publishes the results as an interactive web map on GeoNode. About 25 km2 of land below 10 m "
         "elevation is sinking faster than 5 mm/yr, roughly three times the local sea-level rise. A second, independent "
         "set of satellite images confirms this.")
docs = json.load(open("/tmp/gn/docs.json"))
BG = {"fit": "cover", "size": "full", "align": "center"}


def img(fn):
    d = docs[fn]
    return {"id": d["pk"], "type": "image", "data": {
        "id": d["pk"], "sourceId": "geonode", "src": d["href"], "title": d["title"], "alt": d["title"], "altText": d["title"],
        "description": "", "credits": "Ananthanarayanan B"}}


def text(html):
    return {"id": uid(), "type": "text", "html": html}


def media(fn, size="large"):
    return {"id": uid(), "type": "image", "resourceId": docs[fn]["pk"], "size": size, "align": "center", "showCaption": True,
            "caption": docs[fn]["title"]}


def paragraph(sid, title, items):
    return {"id": sid, "type": "paragraph", "title": title,
            "contents": [{"id": uid(), "type": "column", "size": "full", "align": "center", "contents": items}]}


def frame(res, html, extra=None):
    return {"id": uid(), "type": "column", "align": "left", "size": "small", "theme": "",
            "contents": [text(html)] + (extra or []), "background": {**BG, "type": "map", "resourceId": res["id"]}}


def immersive(sid, title, frames):
    return {"id": sid, "type": "immersive", "title": title, "contents": frames}


study = layer_cfg("kochi_study_area")
south = layer_cfg("kochi_uncertain_south")
m_where = story_map("Where Kochi sinks", [layer_cfg("kochi_movement_class", True, 0.75), layer_cfg("kochi_uncertain_south"),
                                          layer_cfg("kochi_risk_zones_confirmed"), layer_cfg("kochi_study_area")], 76.315, 9.98, 11)
m_t1 = story_map("January 2017", [layer_cfg("kochi_areas_time", time="2017-01-10T00:00:00.000Z")], 76.285, 9.96, 12)
m_t2 = story_map("January 2021", [layer_cfg("kochi_areas_time", time="2021-01-25T00:00:00.000Z")], 76.285, 9.96, 12)
m_t3 = story_map("December 2024", [layer_cfg("kochi_areas_time", time="2024-12-23T00:00:00.000Z")], 76.285, 9.96, 12)
m_area = story_map("Neighbourhoods", [layer_cfg("kochi_areas")], 76.285, 9.95, 12)
m_risk = story_map("Land at risk", [layer_cfg("kochi_uncertain_south"), layer_cfg("kochi_risk_zones_confirmed")], 76.285, 9.94, 12)
m_check = story_map("How sure are we", [layer_cfg("kochi_check_independent_mm_yr", True, 0.75), layer_cfg("kochi_uncertain_south"),
                                        layer_cfg("kochi_validation_sites")], 76.315, 9.98, 11)

sections = [
    {"id": "ch1", "type": "title", "title": "Is Kochi Sinking?", "cover": True, "contents": [{
        "id": uid(), "type": "text", "size": "large", "align": "center", "theme": "",
        "background": {**BG, "type": "map", "resourceId": m_where["id"]},
        "html": "<h1 style=\"text-align:center;\">Is Kochi Sinking?</h1><p style=\"text-align:center;\">Coastal cities sink while the "
                "sea rises. Kochi is low, partly reclaimed and built on soft ground. This story maps how its ground moved from "
                "2017 to 2024.</p>"}]},
    paragraph("ch2", "How it was measured", [
        text("<h2>How it was measured</h2><p>Sentinel-1 radar images, compared in pairs (phase difference), give movement to a "
             "few millimetres. 48 dry-season pairs were combined into a time series and corrected for atmosphere, tilt and DEM "
             "errors. All movement is vertical and relative to stable ground at Kakkanad. Noise is about &plusmn;1.6 mm/yr, so "
             "values within &plusmn;3 mm/yr are treated as not significant.</p>"),
        media("fig02_interferogram_stages.png"), media("fig06_corrections_step_by_step.png")]),
    immersive("ch3", "Where Kochi sinks", [frame(m_where,
        "<h2>Where Kochi sinks</h2><p>Most of the city shows no significant movement (grey). The south-west sinks fastest (red). "
        "Dark outlines are the confirmed risk zones. The shaded strip south of 9.86&deg; N is not claimed, because two "
        "independent image sets disagree there.</p>")]),
    immersive("ch4", "Watch it happen", [
        frame(m_t1, "<h2>Watch it happen</h2><p><b>January 2017.</b> The starting point: every circle is at zero.</p>"),
        frame(m_t2, "<p><b>January 2021.</b> Edakochi / Kumbalam has dropped by about 4 cm.</p>"),
        frame(m_t3, "<p><b>December 2024.</b> Edakochi / Kumbalam has sunk about 9 cm since 2017. Dates in between jump by 1-2 cm "
                    "because of the atmosphere, so read the trend. <a href=\"/catalogue/#/map/21\">Open the time slider map</a>.</p>")]),
    immersive("ch5", "Neighbourhoods", [frame(m_area,
        "<h2>Neighbourhoods</h2><p>Median sinking in mm/yr: Edakochi / Kumbalam 11.1, Kumbalangi 7.1, Kadavanthra 4.0, Thoppumpady / "
        "Palluruthy 3.7 (fastest tenth beyond 9), Ernakulam South 3.6. Palarivattom, Edappally and Kakkanad are stable.</p>"
        "<p>The chart shows the share of low-lying land sinking faster than sea-level rise (1.75 mm/yr). That threshold is inside the "
        "noise, so read it as an upper bound.</p>", [media("fig17_area_ranking.png", "full")])]),
    immersive("ch6", "Land at risk", [frame(m_risk,
        "<h2>Land at risk</h2><p>About 25 km&sup2; of land below 10 m is sinking faster than 5 mm/yr, roughly three times local "
        "sea-level rise (1.75 mm/yr). An independent set of images confirms it. The main run alone gives 34 km&sup2;.</p>")]),
    immersive("ch7", "How sure are we", [
        frame(m_check, "<h2>How sure are we</h2><p><b>Re-measured with 56 images never used before.</b> The fastest-sinking pixels come "
                       "back (median -12.2 mm/yr both times) and the 16 named areas agree (r = 0.99). The apparent rising does not "
                       "come back.</p>"),
        frame(m_check, "<p><b>Cochin airport re-processed for 2016-2017</b>, the years of Pooja et al. 2021: median -6.0 mm/yr along the "
                       "line of sight and 80 % of pixels sinking, as published. Since 2017 the airport is close to stable.</p>"),
        frame(m_check, "<p><b>Cochin tide gauge minus satellite sea level</b> (no InSAR): land motion -1.8 &plusmn; 3.6 mm/yr, against "
                       "InSAR -2.0 mm/yr at the gauge. Consistent, but a weak test because the error bar is wide.</p>"),
        frame(m_check, "<p><b>Limits.</b> The zero level is uncertain by about &plusmn;1.5 mm/yr. Vertical movement assumes no horizontal "
                       "movement, because only one viewing direction exists. South of 9.86&deg; N the two image sets disagree, so no "
                       "claim is made there.</p>")]),
    paragraph("ch7b", "The evidence", [
        text("<h2>The evidence</h2>"), media("fig_A_independent_dates.png"), media("fig_tide_gauge_validation.png"),
        media("fig_B_airport_final_2016_2017.png")]),
    paragraph("ch8", "Report what you see", [
        text("<h2>Report what you see</h2><p>A mobile form for reporting cracks and waterlogging is part of this project. It collects no "
             "names or phone numbers. Its link will be added here when the form goes live.</p><p><a href=\"/catalogue/#/map/20\">Open the "
             "main map</a></p>")]),
]

resources = [img(fn) for fn in docs] + [m_where, m_t1, m_t2, m_t3, m_area, m_risk, m_check]
blob = {"type": "cascade", "resources": resources, "settings": {"theme": {
    "general": {"color": "#333333", "backgroundColor": "#ffffff", "borderColor": "#e6e6e6"},
    "overlay": {"backgroundColor": "rgba(255, 255, 255, 0.75)", "borderColor": "#dddddd",
                "boxShadow": "0 14px 28px rgba(0,0,0,0.25), 0 10px 10px rgba(0,0,0,0.22)", "color": "#333333"}}},
    "sections": sections}

g = GeoApp.objects.filter(name="kochi_geostory").first()
body = {"name": "kochi_geostory", "title": TITLE, "abstract": SHORT, "resource_type": "geostory", "data": blob}
if g:
    r = api.patch(f"/api/v2/geoapps/{g.pk}", {"data": blob}, format="json", **HOST)
    print("updated", g.pk, r.status_code)
else:
    r = api.post("/api/v2/geoapps", body, format="json", **HOST)
    print("created", r.status_code, str(getattr(r, "data", ""))[:200] if r.status_code >= 300 else "")
g = GeoApp.objects.get(name="kochi_geostory")
print("geostory pk:", g.pk, "| title:", g.title, "| sections:", len(g.blob.get("sections", [])), "| resources:", len(g.blob.get("resources", [])))
print("anonymous can view:", api.__class__().get(f"/api/v2/geoapps/{g.pk}", **HOST).status_code)
