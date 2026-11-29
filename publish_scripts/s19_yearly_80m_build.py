"""Turn notebook 11's 80 m season GeoTIFFs into one time-enabled layer for the focus area (one cell per measured pixel),
and check it against the published 400 m layer at the pixels that layer sampled."""
import collections, datetime, json, os
import numpy as np
from osgeo import gdal, ogr, osr

gdal.UseExceptions(); ogr.UseExceptions()
IN, OUT = "/tmp/y80", "/tmp/y80/out"
os.makedirs(OUT, exist_ok=True)
W_, E_, S_, N_ = 76.20, 76.33, 9.86, 10.05
summ = json.load(open(f"{IN}/yearly_80m_summary.json"))
seasons = sorted(int(s) for s in summ["seasons"])

WGS = osr.SpatialReference(); WGS.ImportFromEPSG(4326); WGS.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
ref = gdal.Open(f"{IN}/kochi_yearly_80m_{seasons[0]}.tif")
UTM = osr.SpatialReference(); UTM.ImportFromWkt(ref.GetProjection()); UTM.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
TO_WGS, TO_UTM = osr.CoordinateTransformation(UTM, WGS), osr.CoordinateTransformation(WGS, UTM)
gt, H, W = ref.GetGeoTransform(), ref.RasterYSize, ref.RasterXSize
print(f"grid {W}x{H}, pixel {gt[1]} m, EPSG {UTM.GetAuthorityCode(None)}")


def read(s):
    d = gdal.Open(f"{IN}/kochi_yearly_80m_{s}.tif")
    assert d.GetGeoTransform() == gt and (d.RasterXSize, d.RasterYSize) == (W, H), f"grid differs for {s}"
    a = np.frombuffer(d.GetRasterBand(1).ReadRaster(), np.float32).reshape(H, W).astype(float)
    a[a == -9999] = np.nan
    return a


data = {s: read(s) for s in seasons}
measured = np.isfinite(data[seasons[-1]])
print("measured pixels in the whole window:", int(measured.sum()), "(expected 90,255)")

rows_i, cols_i = np.indices((H, W))
cx = gt[0] + (cols_i + 0.5) * gt[1]; cy = gt[3] + (rows_i + 0.5) * gt[5]
pts = np.array(TO_WGS.TransformPoints(np.c_[cx.ravel(), cy.ravel()]))
lon = pts[:, 0].reshape(H, W); lat = pts[:, 1].reshape(H, W)
focus = measured & (lon >= W_) & (lon <= E_) & (lat >= S_) & (lat <= N_)
rr, cc = np.nonzero(focus)
print("focus-area pixels:", len(rr))

# check against the published 400 m layer at the pixels it sampled
chk = ogr.Open(f"{IN}/kochi_focus_yearly.gpkg")
lyr = chk.GetLayer()
diffs, n = [], 0
for f in lyr:
    g = f.GetGeometryRef().Centroid()
    x, y, _ = TO_UTM.TransformPoint(g.GetX(), g.GetY())
    c = int((x - gt[0]) / gt[1]); r = int((y - gt[3]) / gt[5])
    if 0 <= r < H and 0 <= c < W and np.isfinite(data[f.GetField("season")][r, c]):
        diffs.append(data[f.GetField("season")][r, c] - f.GetField("cum_mm")); n += 1
chk = None
d = np.abs(np.array(diffs))
print(f"check vs 400 m layer: {n} cell-seasons, median |diff| {np.median(d):.2f} mm, 99th pct {np.percentile(d, 99):.2f} mm, max {d.max():.2f} mm")

# one cell per measured pixel per season
path = f"{OUT}/kochi_focus_yearly_80m.gpkg"
if os.path.exists(path):
    os.remove(path)
ds = ogr.GetDriverByName("GPKG").CreateDataSource(path)
out = ds.CreateLayer("kochi_focus_yearly_80m", WGS, ogr.wkbPolygon)
for name, t in (("season", ogr.OFTInteger), ("obs_date", ogr.OFTDateTime), ("cum_mm", ogr.OFTReal)):
    out.CreateField(ogr.FieldDefn(name, t))
cells = []
for r, c in zip(rr, cc):
    x0, y1 = gt[0] + c * gt[1], gt[3] + r * gt[5]
    x1, y0 = x0 + gt[1], y1 + gt[5]
    ring = ogr.Geometry(ogr.wkbLinearRing)
    for px, py in ((x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)):
        lo, la, _ = TO_WGS.TransformPoint(px, py)
        ring.AddPoint_2D(lo, la)
    poly = ogr.Geometry(ogr.wkbPolygon); poly.AddGeometry(ring)
    cells.append(poly)
ds.StartTransaction()
total = 0
for s in seasons:
    mid = datetime.date.fromisoformat(summ["seasons"][str(s)]["mid"])
    a = data[s]
    for (r, c), poly in zip(zip(rr, cc), cells):
        v = a[r, c]
        if not np.isfinite(v):
            continue
        o = ogr.Feature(out.GetLayerDefn()); o.SetGeometry(poly)
        o.SetField("season", s); o.SetField("obs_date", mid.year, mid.month, mid.day, 0, 0, 0, 0)
        o.SetField("cum_mm", round(float(v), 1))
        out.CreateFeature(o); total += 1
ds.CommitTransaction()
ds = None
print(f"written: {total} features ({len(rr)} pixels x {len(seasons)} seasons), {os.path.getsize(path) / 1e6:.1f} MB")
