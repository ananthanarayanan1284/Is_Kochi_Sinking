"""Build the focus-area layers and the year-by-year layer from the finished outputs (no reprocessing).

Focus box: 76.20-76.33 E, 9.86-10.05 N. It holds 84 % of the fast-sinking pixels (> 5 mm/yr) north of 9.86 N and only
0.2 % apparent-rising pixels. South of 9.86 N is left out because the two independent runs disagree there (r = 0.01).
"""
import collections, datetime, json, os, subprocess
from osgeo import gdal, ogr, osr

gdal.UseExceptions()
ogr.UseExceptions()
IN, OUT = "/tmp/look", "/tmp/look/out"
os.makedirs(OUT, exist_ok=True)
W, E, S, N = 76.20, 76.33, 9.86, 10.05
WGS = osr.SpatialReference(); WGS.ImportFromEPSG(4326); WGS.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
UTM = osr.SpatialReference(); UTM.ImportFromEPSG(32643); UTM.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
TO_UTM, TO_WGS = osr.CoordinateTransformation(WGS, UTM), osr.CoordinateTransformation(UTM, WGS)
box = ogr.CreateGeometryFromWkt(f"POLYGON(({W} {S},{E} {S},{E} {N},{W} {N},{W} {S}))")
summary = {"box": [W, S, E, N]}


def new_layer(path, name, gtype, fields):
    if os.path.exists(path):
        os.remove(path)
    ds = ogr.GetDriverByName("GPKG").CreateDataSource(path)
    lyr = ds.CreateLayer(name, WGS, gtype)
    for fname, ftype in fields:
        lyr.CreateField(ogr.FieldDefn(fname, ftype))
    return ds, lyr


def area_km2(g):
    u = g.Clone(); u.Transform(TO_UTM)
    return u.GetArea() / 1e6


# 1. focus area polygon
ds, lyr = new_layer(f"{OUT}/kochi_focus_area.gpkg", "kochi_focus_area", ogr.wkbPolygon,
                    [("name", ogr.OFTString), ("note", ogr.OFTString)])
f = ogr.Feature(lyr.GetLayerDefn()); f.SetGeometry(box)
f.SetField("name", "Focus area: the sinking coast")
f.SetField("note", "76.20-76.33 E, 9.86-10.05 N. Holds 84% of the fast-sinking pixels (> 5 mm/yr) north of 9.86 N; "
                   "0.2% apparent rising. South of 9.86 N is not claimed.")
lyr.CreateFeature(f); ds = None

# 2. rasters, cut exactly to the box on the original 80 m grid
for src, dst, nodata in (("kochi_movement_class", "kochi_focus_movement_class", 0),
                         ("kochi_velocity_mm_yr", "kochi_focus_velocity_mm_yr", -9999),
                         ("kochi_cumulative_2017_2024_mm", "kochi_focus_cumulative_mm", -9999)):
    out = f"{OUT}/{dst}.tif"
    if os.path.exists(out):
        os.remove(out)
    subprocess.run(["gdalwarp", "-q", "-cutline", f"{OUT}/kochi_focus_area.gpkg", "-crop_to_cutline", "-tr", "80", "80", "-tap",
                    "-r", "near", "-srcnodata", str(nodata), "-dstnodata", str(nodata), "-co", "COMPRESS=DEFLATE", "-co", "TILED=YES",
                    f"{IN}/{src}.tif", out], check=True)
    d = gdal.Open(out)
    print(f"{dst}: {d.RasterXSize}x{d.RasterYSize} px, nodata {d.GetRasterBand(1).GetNoDataValue()}")

# 3. confirmed risk zones cut to the box, areas recomputed
src = ogr.Open(f"{IN}/kochi_risk_zones_confirmed.gpkg")
sl = src.GetLayer()
ds, lyr = new_layer(f"{OUT}/kochi_focus_risk_zones.gpkg", "kochi_focus_risk_zones", ogr.wkbMultiPolygon,
                    [("zone_id", ogr.OFTInteger), ("area_km2", ogr.OFTReal), ("med_mm", ogr.OFTReal), ("p10_mm", ogr.OFTReal),
                     ("med_chk", ogr.OFTReal), ("ground_m", ogr.OFTReal), ("cut", ogr.OFTInteger)])
total_in, total_all, n_in = 0.0, 0.0, 0
for feat in sl:
    g = feat.GetGeometryRef()
    total_all += area_km2(g)
    if not g.Intersects(box):
        continue
    part = g.Intersection(box)
    if part is None or part.IsEmpty():
        continue
    part = ogr.ForceToMultiPolygon(part)
    a = area_km2(part)
    if a <= 0:
        continue
    o = ogr.Feature(lyr.GetLayerDefn()); o.SetGeometry(part)
    for k in ("zone_id", "med_mm", "p10_mm", "med_chk", "ground_m"):
        o.SetField(k, feat.GetField(k))
    o.SetField("area_km2", round(a, 4))
    o.SetField("cut", 0 if g.Within(box) else 1)
    lyr.CreateFeature(o)
    total_in += a; n_in += 1
ds = None
summary["confirmed_km2_whole"] = round(total_all, 3)
summary["confirmed_km2_focus"] = round(total_in, 3)
summary["confirmed_zones_focus"] = n_in
print(f"confirmed zones: whole {total_all:.3f} km2, inside focus {total_in:.3f} km2 ({100 * total_in / total_all:.1f}%), {n_in} zones")

# 4. year-by-year layer: dry-season means of the 26-date point series, relative to the 2017 dry season
src = ogr.Open(f"{IN}/kochi_points_time.gpkg")
sl = src.GetLayer()
series, where = collections.defaultdict(dict), {}
for feat in sl:
    pid = feat.GetField("pid")
    d = feat.GetField("obs_date")[:10].replace("/", "-")
    series[pid][d] = feat.GetField("cum_mm")
    if pid not in where:
        where[pid] = feat.GetGeometryRef().Clone()
dates = sorted({d for s in series.values() for d in s})


def season(d):
    y, m = int(d[:4]), int(d[5:7])
    return y + 1 if m == 12 else y


seasons = collections.OrderedDict()
for d in dates:
    seasons.setdefault(season(d), []).append(d)
print("dry seasons:", {k: v for k, v in seasons.items()})

# grid spacing in metres
xs = sorted({round(TO_UTM.TransformPoint(g.GetX(), g.GetY())[0]) for g in where.values()})
steps = collections.Counter(b - a for a, b in zip(xs, xs[1:]) if b - a > 0)
step = steps.most_common(1)[0][0]
print("point grid spacing (m):", step)

ds, lyr = new_layer(f"{OUT}/kochi_focus_yearly.gpkg", "kochi_focus_yearly", ogr.wkbPolygon,
                    [("pid", ogr.OFTInteger), ("season", ogr.OFTInteger), ("obs_date", ogr.OFTDateTime),
                     ("cum_mm", ogr.OFTReal), ("n_img", ogr.OFTInteger)])
kept = 0
frames = collections.defaultdict(list)
base_season = min(seasons)
for pid, s in series.items():
    p = where[pid]
    if not box.Contains(p):
        continue
    kept += 1
    x, y, _ = TO_UTM.TransformPoint(p.GetX(), p.GetY())
    h = step / 2
    ring = ogr.Geometry(ogr.wkbLinearRing)
    for cx, cy in ((x - h, y - h), (x + h, y - h), (x + h, y + h), (x - h, y + h), (x - h, y - h)):
        lo, la, _ = TO_WGS.TransformPoint(cx, cy)
        ring.AddPoint_2D(lo, la)
    cell = ogr.Geometry(ogr.wkbPolygon); cell.AddGeometry(ring)
    base = sum(s[d] for d in seasons[base_season]) / len(seasons[base_season])
    for yr, ds_ in seasons.items():
        mean = sum(s[d] for d in ds_) / len(ds_) - base
        mid = datetime.date.fromordinal(round(sum(datetime.date.fromisoformat(d).toordinal() for d in ds_) / len(ds_)))
        o = ogr.Feature(lyr.GetLayerDefn()); o.SetGeometry(cell)
        o.SetField("pid", pid); o.SetField("season", yr)
        o.SetField("obs_date", mid.year, mid.month, mid.day, 0, 0, 0, 0)
        o.SetField("cum_mm", round(mean, 1)); o.SetField("n_img", len(ds_))
        lyr.CreateFeature(o)
        frames[yr].append(mean)
ds = None
print(f"year-by-year cells: {kept} cells x {len(seasons)} seasons = {kept * len(seasons)} features")
summary["yearly"] = {"cells": kept, "spacing_m": step, "seasons": {}}
for yr, v in frames.items():
    v = sorted(v)
    q = lambda f: v[int(f * (len(v) - 1))]
    summary["yearly"]["seasons"][yr] = {"images": len(seasons[yr]), "median_mm": round(q(0.5), 1), "p10_mm": round(q(0.1), 1),
                                        "share_below_-20mm_pct": round(100 * sum(1 for x in v if x < -20) / len(v), 1)}
    print(f"  {yr}: {len(seasons[yr])} images, median {q(0.5):6.1f} mm, fastest tenth {q(0.1):6.1f} mm, "
          f"cells below -20 mm {100 * sum(1 for x in v if x < -20) / len(v):5.1f}%")
json.dump(summary, open(f"{OUT}/focus_summary.json", "w"), indent=1)
print("written:", sorted(os.listdir(OUT)))
