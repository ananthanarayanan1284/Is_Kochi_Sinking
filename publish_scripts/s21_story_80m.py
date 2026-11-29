"""GeoStory on the focus area. Same chapters as before; the cover, 'Where Kochi sinks', 'Watch it happen' (now year by year)
and 'Land at risk' use the focus layers. Numbers come from focus_summary.json and the accepted results."""
import json, sys

sys.path.insert(0, "/tmp/gn")
from gnmap import *
from geonode.documents.models import Document
from geonode.geoapps.models import GeoApp

S = json.load(open("/tmp/y80/yearly_80m_summary.json"))["seasons"]
FIGS = {"fig02_interferogram_stages.png": "One interferogram step by step", "fig06_corrections_step_by_step.png": "Corrections step by step",
        "fig17_area_ranking.png": "Neighbourhood ranking", "fig_A_independent_dates.png": "Independent re-measurement with 56 other images",
        "fig_tide_gauge_validation.png": "Tide gauge check", "fig_B_airport_final_2016_2017.png": "Cochin airport 2016-2017 check"}
docs = {}
for fn, title in FIGS.items():
    d = Document.objects.get(title=title)
    docs[fn] = {"pk": d.pk, "title": title, "href": api.get(f"/api/v2/documents/{d.pk}", **HOST).json()["document"]["href"]}
BG = {"fit": "cover", "size": "full", "align": "center"}


def img(fn):
    d = docs[fn]
    return {"id": d["pk"], "type": "image", "data": {"id": d["pk"], "sourceId": "geonode", "src": d["href"], "title": d["title"],
            "alt": d["title"], "altText": d["title"], "description": "", "credits": "Ananthanarayanan B", "layers": []}}


def text(html):
    return {"id": uid(), "type": "text", "html": html}


def media(fn, size="large"):
    return {"id": uid(), "type": "image", "resourceId": docs[fn]["pk"], "size": size, "align": "center", "showCaption": True,
            "caption": docs[fn]["title"]}


def paragraph(sid, title, items):
    return {"id": sid, "type": "paragraph", "title": title, "contents": [{"id": uid(), "type": "column", "size": "full", "align": "center", "contents": items}]}


def frame(res, html, extra=None):
    return {"id": uid(), "type": "column", "align": "left", "size": "small", "theme": "", "contents": [text(html)] + (extra or []),
            "background": {**BG, "type": "map", "resourceId": res["id"]}}


def immersive(sid, title, frames):
    return {"id": sid, "type": "immersive", "title": title, "contents": frames}


def nc(c):
    c["queryable"] = False
    return c


SEASON_DATE = {2017: "2017-02-09", 2019: "2019-02-02", 2022: "2022-01-20", 2024: "2024-01-26"}
m_where = story_map("Where Kochi sinks", [nc(layer_cfg("kochi_focus_movement_class", True, 0.75)), layer_cfg("kochi_focus_risk_zones"),
                                          nc(layer_cfg("kochi_focus_area"))], 76.265, 9.955, 12)
m_years = {y: story_map(f"Dry season {y}", [nc(layer_cfg("kochi_focus_area")), layer_cfg("kochi_focus_yearly_80m", time=f"{d}T00:00:00.000Z")],
                        76.265, 9.955, 12) for y, d in SEASON_DATE.items()}
m_area = story_map("Neighbourhoods", [layer_cfg("kochi_areas")], 76.285, 9.95, 12)
m_risk = story_map("Land at risk", [layer_cfg("kochi_focus_risk_zones"), nc(layer_cfg("kochi_focus_area"))], 76.265, 9.94, 12)
m_check = story_map("How sure are we", [layer_cfg("kochi_check_independent_mm_yr", True, 0.75), layer_cfg("kochi_uncertain_south"),
                                        layer_cfg("kochi_validation_sites")], 76.315, 9.98, 11)


def yr(y):
    s = S[str(y)]
    return abs(s["focus_p10_mm"]) / 10, s["focus_share_below_-20mm_pct"]


sections = [
    {"id": "ch1", "type": "title", "title": "Is Kochi Sinking?", "cover": True, "contents": [{
        "id": uid(), "type": "text", "size": "large", "align": "center", "theme": "", "background": {**BG, "type": "map", "resourceId": m_where["id"]},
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
        "<h2>Where Kochi sinks</h2><p>The sinking is concentrated on the western islands and reclaimed coast. The dashed box is the "
        "focus area: it holds 84% of the fast-sinking pixels (more than 5 mm/yr). Red is sinking, grey is no significant movement, "
        "and dark outlines are the confirmed risk zones.</p><p>South of 9.86&deg; N is left out because two independent image sets "
        "disagree there; the eastern upland is mostly stable. <a href=\"/catalogue/#/map/36\">See the full study area</a>.</p>")]),
    immersive("ch4", "Year by year", [
        frame(m_years[2017], "<h2>Year by year</h2><p><b>2017 dry season.</b> The starting point: every cell is at zero. Each 80 m "
                             "pixel shows the average of that season's images.</p>"),
        frame(m_years[2019], "<p><b>2019.</b> The fastest-sinking tenth of cells is down about %.0f cm; %.0f%% of the focus area has "
                             "dropped more than 2 cm.</p>" % yr(2019)),
        frame(m_years[2022], "<p><b>2022.</b> The fastest tenth is down about %.1f cm; %.0f%% of the area has dropped more than 2 cm."
                             "</p>" % yr(2022)),
        frame(m_years[2024], "<p><b>2024.</b> The fastest tenth is down about %.0f cm and %.0f%% of the area has dropped more than "
                             "2 cm. Edakochi / Kumbalam sank about 9 cm since 2017. Single seasons still wobble by about 1 cm, so "
                             "read the trend. The drop looks steeper after 2021, but the validation found the zero level of the whole area shifts "
                             "between the two halves of the period, so this is not evidence of acceleration. <a href=\"/catalogue/#/map/37\">Open the year-by-year map</a>.</p>" % yr(2024))]),
    immersive("ch5", "Neighbourhoods", [frame(m_area,
        "<h2>Neighbourhoods</h2><p>Median sinking in mm/yr: Edakochi / Kumbalam 11.1, Kumbalangi 7.1, Kadavanthra 4.0, Thoppumpady / "
        "Palluruthy 3.7 (fastest tenth beyond 9), Ernakulam South 3.6. Palarivattom, Edappally and Kakkanad are stable.</p>"
        "<p>The chart shows the share of low-lying land sinking faster than sea-level rise (1.75 mm/yr). That threshold is inside the "
        "noise, so read it as an upper bound.</p>", [media("fig17_area_ranking.png", "full")])]),
    immersive("ch6", "Land at risk", [frame(m_risk,
        "<h2>Land at risk</h2><p>About 25 km&sup2; of land below 10 m is sinking faster than 5 mm/yr, roughly three times local "
        "sea-level rise (1.75 mm/yr). An independent set of images confirms it. 23.9 km&sup2; of it (97%) lies in the focus area. "
        "The main run alone gives 34 km&sup2;.</p>")]),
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
    paragraph("ch7b", "The evidence", [text("<h2>The evidence</h2>"), media("fig_A_independent_dates.png"),
                                       media("fig_tide_gauge_validation.png"), media("fig_B_airport_final_2016_2017.png")]),
    paragraph("ch8", "Report what you see", [
        text("<h2>Report what you see</h2><p>A mobile form for reporting cracks and waterlogging is part of this project. It collects no "
             "names or phone numbers. Its link will be added here when the form goes live.</p><p><a href=\"/catalogue/#/map/20\">Open the "
             "main map</a></p>")]),
]
resources = [img(fn) for fn in docs] + [m_where, *m_years.values(), m_area, m_risk, m_check]
g = GeoApp.objects.get(name="kochi_geostory")
blob = dict(g.blob)
blob["resources"], blob["sections"] = resources, sections
r = api.patch(f"/api/v2/geoapps/{g.pk}", {"data": blob}, format="json", **HOST)
print("geostory", g.pk, r.status_code, "sections", len(GeoApp.objects.get(pk=g.pk).blob["sections"]))
print("year text:", {y: yr(y) for y in (2019, 2022, 2024)})
