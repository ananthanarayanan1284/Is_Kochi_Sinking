"""Read-only look at the finished outputs: where the blue and red classes are, and how dense the time grid is."""
import sqlite3
import numpy as np
from osgeo import gdal
gdal.UseExceptions()


def read(path, dtype):
    d = gdal.Open(path)
    b = d.GetRasterBand(1)
    return np.frombuffer(b.ReadRaster(), dtype=dtype).reshape(d.RasterYSize, d.RasterXSize).copy()

P = "/tmp/look"
ds = gdal.Open(f"{P}/kochi_movement_class.tif")
gt = ds.GetGeoTransform()
cls = read(f"{P}/kochi_movement_class.tif", np.uint8)
vel = read(f"{P}/kochi_velocity_mm_yr.tif", np.float32).astype(float)
vel[vel == -9999] = np.nan
h, w = cls.shape

# pixel centres -> lon/lat
from osgeo import osr
src = osr.SpatialReference(); src.ImportFromWkt(ds.GetProjection())
dst = osr.SpatialReference(); dst.ImportFromEPSG(4326); dst.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
src.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
tr = osr.CoordinateTransformation(src, dst)
cols, rows = np.meshgrid(np.arange(w), np.arange(h))
x = gt[0] + (cols + 0.5) * gt[1]
y = gt[3] + (rows + 0.5) * gt[5]
pts = np.array(tr.TransformPoints(np.c_[x.ravel(), y.ravel()]))
lon = pts[:, 0].reshape(h, w); lat = pts[:, 1].reshape(h, w)

names = {1: "sink>10", 2: "sink5-10", 3: "sink3-5", 4: "not sig", 5: "rise>3"}
print(f"grid {h}x{w}, lon {lon.min():.3f}-{lon.max():.3f}, lat {lat.min():.3f}-{lat.max():.3f}")
print("class counts:", {names[k]: int((cls == k).sum()) for k in names})


def region(mask, label):
    m = mask & (cls > 0)
    n = int(m.sum())
    parts = {names[k]: f"{100 * ((cls == k) & m).sum() / max(n, 1):.1f}%" for k in names}
    print(f"{label:46s} measured={n:6d} {parts}")


region(np.ones_like(cls, bool), "whole window")
region(lat < 9.86, "south strip (<9.86 N)")
region(lat >= 9.86, "north of 9.86 N")
region((lat >= 9.86) & (lon >= 76.33), "north of 9.86, east of 76.33")
region((lat >= 9.86) & (lon < 76.33), "north of 9.86, west of 76.33")

# where is the fast sinking? bounding box of sinking > 5 north of 9.86
s = ((cls == 1) | (cls == 2)) & (lat >= 9.86)
print(f"sinking>5 north of 9.86: n={int(s.sum())}, lon p1-p99 {np.nanpercentile(lon[s],1):.3f}-{np.nanpercentile(lon[s],99):.3f}, "
      f"lat p1-p99 {np.nanpercentile(lat[s],1):.3f}-{np.nanpercentile(lat[s],99):.3f}")
for lo in (76.30, 76.32, 76.33, 76.34, 76.36):
    for la in (10.00, 10.05, 10.10):
        box = (lat >= 9.86) & (lat <= la) & (lon <= lo)
        print(f"  box W..{lo} E, 9.86..{la} N: keeps {100 * (s & box).sum() / s.sum():5.1f}% of sinking>5, "
              f"rise>3 inside {int(((cls == 5) & box).sum())} px ({100 * ((cls == 5) & box).sum() / max(((cls > 0) & box).sum(), 1):.1f}%)")

con = sqlite3.connect(f"{P}/kochi_points_time.gpkg")
n_pts = con.execute("select count(distinct pid) from kochi_points_time").fetchone()[0]
xs = sorted({round(r[0], 5) for r in con.execute("select distinct ST_X(geom) from kochi_points_time limit 1")}) if False else None
print("time grid points:", n_pts)
con2 = sqlite3.connect(f"{P}/kochi_points.gpkg")
print("kochi_points columns:", [c[1] for c in con2.execute("pragma table_info(kochi_points)")])
