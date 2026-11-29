"""Popup design v2 for the click layer: same fields and wording, clearer layout. Only the template changes; no data is touched."""
import sys

sys.path.insert(0, "/tmp/gn")
from gnlib import *
from geonode.layers.models import Dataset
from geonode.maps.models import Map

YEARS = list(range(2018, 2026))
CSS = """<style>
.kp{font-size:13px;line-height:1.4;color:#222;max-width:380px}
.kp .badge{display:inline-block;padding:2px 10px;border-radius:12px;font-weight:600;font-size:12px;margin-bottom:6px;background:#E3E3E0;color:#222}
.kp .badge[data-c="1"]{background:#8E0D1F;color:#fff}.kp .badge[data-c="2"]{background:#D6604D;color:#fff}
.kp .badge[data-c="3"]{background:#F4A582;color:#222}.kp .badge[data-c="5"]{background:#4393C3;color:#fff}
.kp .verdict{font-size:18px;font-weight:700;margin:0 0 2px}
.kp .where{color:#666;font-size:12px;margin-bottom:10px}
.kp .tiles{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin-bottom:4px}
.kp .tile{background:#f5f4f0;border-radius:6px;padding:6px 8px}
.kp .tile .k{color:#666;font-size:11px;white-space:nowrap}
.kp .tile .v{font-weight:700;font-size:14px;white-space:nowrap}
.kp .h{font-size:11px;letter-spacing:.04em;text-transform:uppercase;color:#888;margin:12px 0 4px;font-weight:600}
.kp .cap{color:#666;font-size:12px;margin-bottom:2px}
.kp .yrs{display:grid;grid-template-columns:repeat(9,1fr);text-align:center;font-size:12px;font-weight:700;margin-top:-2px}
.kp table{border-collapse:collapse;width:100%}
.kp td{padding:3px 0;vertical-align:top}
.kp td.k{color:#666;white-space:nowrap;padding-right:12px;width:1%}
.kp .note{margin-top:12px;padding:7px 9px;background:#f3f0e8;border-left:3px solid #b8a77a;border-radius:4px}
.kp .foot{margin-top:8px;color:#888;font-size:11px}
</style>"""

# chart: same 'spark' points as before (x = 12 + 20*i, y = 4 + (20 - mm) / 100 * 48), drawn larger with dots and labels
y_of = lambda mm: 4 + (20 - mm) / 100 * 48
grid = "".join(f'<line x1="2" y1="{y_of(v):.1f}" x2="198" y2="{y_of(v):.1f}" stroke="#e2e0da" stroke-width="0.6"/>'
               f'<text x="198" y="{y_of(v) - 1.2:.1f}" font-size="5" fill="#999" text-anchor="end">{v}</text>' for v in (-20, -40, -60, -80))
labels = "".join(f'<text x="{12 + 20 * i}" y="64" font-size="6" fill="#777" text-anchor="middle">{t}</text>'
                 for i, t in enumerate(["2017", "2018", "2019", "2020", "2021", "2022", "2023", "2024", "Dec 24"]))
CHART = ('<svg viewBox="0 0 200 68" width="100%" style="display:block">'
         '<defs><marker id="kpdot" viewBox="0 0 6 6" refX="3" refY="3" markerUnits="userSpaceOnUse" markerWidth="4.5" markerHeight="4.5">'
         '<circle cx="3" cy="3" r="2.6" fill="#B2182B"/></marker></defs>'
         '<rect x="0" y="0" width="200" height="56" rx="3" fill="#f7f6f3"/>' + grid +
         f'<line x1="2" y1="{y_of(0):.1f}" x2="198" y2="{y_of(0):.1f}" stroke="#888" stroke-width="0.7" stroke-dasharray="3 2"/>'
         f'<text x="198" y="{y_of(0) - 1.2:.1f}" font-size="5" fill="#777" text-anchor="end">0</text>'
         '<polyline points="${properties.spark}" fill="none" stroke="#B2182B" stroke-width="1.6" stroke-linejoin="round" '
         'marker-start="url(#kpdot)" marker-mid="url(#kpdot)" marker-end="url(#kpdot)"/>' + labels + '</svg>')
ROW = '<tr><td class="k">{k}</td><td><b>{v}</b></td></tr>'
TILE = '<div class="tile"><div class="k">{k}</div><div class="v">{v}</div></div>'
TEMPLATE = (
    CSS + '<div class="kp">'
    '<span class="badge" data-c="${properties.cls}">${properties.cls_txt}</span>'
    '<div class="verdict">${properties.verdict}</div>'
    '<div class="where">${properties.area} &middot; ${properties.lat} N, ${properties.lon} E</div>'
    '<div class="tiles">'
    + TILE.format(k="Vertical rate", v="${properties.vel} &plusmn; ${properties.unc} mm/yr")
    + TILE.format(k="Total 2017-2024", v="${properties.cum} mm")
    + TILE.format(k="Independent check", v="${properties.chk}")
    + '</div>'
    '<div class="h">Year by year</div><div class="cap">Dry seasons, mm since 2017 (dashed line = 0)</div>'
    + CHART +
    '<div class="yrs"><span>0</span>' + "".join(f"<span>${{properties.y{y}}}</span>" for y in YEARS) + '</div>'
    '<div class="h">Risk</div><table>'
    + ROW.format(k="Land below 10 m", v="${properties.low10}")
    + ROW.format(k="Confirmed risk zone", v="${properties.zone}")
    + ROW.format(k="Relative sea-level rise", v="${properties.rslr}")
    + '</table>'
    '<div class="note">${properties.note}</div>'
    '<div class="foot">80 m pixel, Sentinel-1 2017-2024, vertical, relative to Kakkanad. Values within +/-3 mm/yr are not significant.</div>'
    '</div>')

d = Dataset.objects.get(name="kochi_pixel_info")
r = api.patch(f"/api/v2/datasets/{d.pk}", {"featureinfo_custom_template": TEMPLATE}, format="json", **HOST)
Dataset.objects.filter(pk=d.pk).update(use_featureinfo_custom_template=True)
print("dataset template:", r.status_code, len(Dataset.objects.get(pk=d.pk).featureinfo_custom_template))
for pk in (20, 36, 37):
    m = Map.objects.get(pk=pk)
    blob = m.blob
    for l in blob["map"]["layers"]:
        if l.get("name") == "geonode:kochi_pixel_info":
            l["featureInfo"] = {"format": "TEMPLATE", "template": TEMPLATE}
            keep = l.get("params")
    r = api.patch(f"/api/v2/maps/{pk}", {"data": blob}, format="json", **HOST)
    print(f"map {pk}: {r.status_code} | one-pixel click kept: {keep}")
