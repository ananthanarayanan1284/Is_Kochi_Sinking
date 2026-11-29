"""'If trends continue' layer: one circle per named area with projected relative sea-level rise to 2030 and 2050 (from 2025).
Straight-line extension of the published 2017-2024 area medians; nothing re-processed."""
import os
from osgeo import ogr, osr

ogr.UseExceptions()
P = "/tmp/pj"
SEA = 1.75          # mm/yr, local sea-level rise used throughout the project
Y30, Y50 = 5, 25    # years from 2025
OUT = f"{P}/kochi_projection_2050.gpkg"

src = ogr.Open(f"{P}/kochi_areas.gpkg")
rows = []
for f in src.GetLayer():
    if (f.GetField("n_pts") or 0) == 0:
        continue    # Chellanam: no measured points
    rows.append((f.GetField("name"), f.GetField("med_mm"), f.GetGeometryRef().Clone()))
rows.sort(key=lambda r: r[1])   # most sinking first

WGS = osr.SpatialReference(); WGS.ImportFromEPSG(4326); WGS.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
if os.path.exists(OUT):
    os.remove(OUT)
ds = ogr.GetDriverByName("GPKG").CreateDataSource(OUT)
lyr = ds.CreateLayer("kochi_projection_2050", WGS, ogr.wkbPolygon)
for n, t in (("rank", ogr.OFTInteger), ("label", ogr.OFTString), ("name", ogr.OFTString), ("land_mm", ogr.OFTReal),
             ("rslr_mm", ogr.OFTReal), ("x_sea", ogr.OFTReal), ("rslr30_cm", ogr.OFTReal), ("rslr50_cm", ogr.OFTReal),
             ("land30_cm", ogr.OFTReal), ("land50_cm", ogr.OFTReal), ("sea50_cm", ogr.OFTReal), ("signif", ogr.OFTString)):
    lyr.CreateField(ogr.FieldDefn(n, t))
for i, (name, med, geom) in enumerate(rows, 1):
    rslr = SEA - med
    o = ogr.Feature(lyr.GetLayerDefn()); o.SetGeometry(geom)
    vals = {"rank": i, "label": f"{i:02d} {name}", "name": name, "land_mm": round(med, 2), "rslr_mm": round(rslr, 2),
            "x_sea": round(rslr / SEA, 1), "rslr30_cm": round(rslr * Y30 / 10, 1), "rslr50_cm": round(rslr * Y50 / 10, 1),
            "land30_cm": round(med * Y30 / 10, 1), "land50_cm": round(med * Y50 / 10, 1), "sea50_cm": round(SEA * Y50 / 10, 1),
            "signif": ("Land sinking is above the +/-3 mm/yr noise level." if med < -3 else
                       "The land rate here is within the +/-3 mm/yr noise level, so most of this rise is the sea.")}
    for k, v in vals.items():
        o.SetField(k, v)
    lyr.CreateFeature(o)
    print(f"{vals['label']:30s} land {med:6.2f} mm/yr  RSLR 2030 {vals['rslr30_cm']:5.1f} cm  2050 {vals['rslr50_cm']:5.1f} cm  ({vals['x_sea']}x sea)")
ds = None
print("written", OUT)
