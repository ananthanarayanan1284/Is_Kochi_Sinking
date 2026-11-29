"""Stage 6a: upload the six figures as GeoNode documents; print the story numbers from the real data."""
import glob, json, sqlite3, sys

sys.path.insert(0, "/tmp/gn")
from gnlib import *
from django.test import Client
from geonode.documents.models import Document

FIGS = [("fig02_interferogram_stages.png", "One interferogram step by step"),
        ("fig06_corrections_step_by_step.png", "Corrections step by step"),
        ("fig17_area_ranking.png", "Neighbourhood ranking"),
        ("fig_A_independent_dates.png", "Independent re-measurement with 56 other images"),
        ("fig_tide_gauge_validation.png", "Tide gauge check"),
        ("fig_B_airport_final_2016_2017.png", "Cochin airport 2016-2017 check")]

c = Client(HTTP_HOST="localhost")
c.force_login(admin)
out = {}
for fn, title in FIGS:
    d = Document.objects.filter(title=title).first()
    if not d:
        with open(f"/tmp/gn/figs/{fn}", "rb") as f:
            r = c.post("/documents/upload?no__redirect=true", {"title": title, "doc_file": f})
        print(f"  {fn}: HTTP {r.status_code} {r.content[:120]}")
        d = Document.objects.filter(title=title).first()
    if not d:
        print("  NOT CREATED:", title)
        continue
    j = api.get(f"/api/v2/documents/{d.pk}", **HOST).json()["document"]
    out[fn] = {"pk": d.pk, "title": title, "href": j.get("href"), "download": j.get("download_url"), "embed": j.get("embed_url")}
    print(f"  doc {d.pk}: {title} | href={j.get('href')} | download={j.get('download_url')}")
json.dump(out, open("/tmp/gn/docs.json", "w"))

print("--- Edakochi cumulative by date ---")
con = sqlite3.connect(f"{PKG}/time/kochi_areas_time.gpkg")
for row in con.execute("select obs_date, round(cum_mm,1) from kochi_areas_time where name like 'Edakochi%' order by obs_date"):
    print("  ", row)
