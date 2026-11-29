"""One 80 m cell per measured pixel of the whole study area, carrying every value we have for it, for click-for-details."""
import json, math, os
import numpy as np
from osgeo import gdal, ogr, osr

gdal.UseExceptions(); ogr.UseExceptions()
P = "/tmp/px"
OUT = f"{P}/kochi_pixel_info.gpkg"
SEA = 1.75
LABEL = {1: "sinking faster than 10 mm/yr", 2: "sinking 5-10 mm/yr", 3: "sinking 3-5 mm/yr (likely)",
         4: "no significant movement (within +/-3 mm/yr)", 5: "apparent rising (treated as noise)"}

ref = gdal.Open(f"{P}/kochi_velocity_mm_yr.tif")
gt, H, W = ref.GetGeoTransform(), ref.RasterYSize, ref.RasterXSize
UTM = osr.SpatialReference(); UTM.ImportFromWkt(ref.GetProjection()); UTM.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
WGS = osr.SpatialReference(); WGS.ImportFromEPSG(4326); WGS.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
TO_WGS, TO_UTM = osr.CoordinateTransformation(UTM, WGS), osr.CoordinateTransformation(WGS, UTM)


def read(name, dtype=np.float32):
    d = gdal.Open(f"{P}/{name}.tif")
    assert d.GetGeoTransform() == gt and (d.RasterXSize, d.RasterYSize) == (W, H), f"grid differs: {name}"
    b = d.GetRasterBand(1)
    a = np.frombuffer(b.ReadRaster(), dtype).reshape(H, W).astype(float)
    nd = b.GetNoDataValue()
    if nd is not None and dtype != np.uint8:
        a[a == nd] = np.nan
    return a


vel = read("kochi_velocity_mm_yr"); unc = read("kochi_velocity_uncertainty_mm_yr"); cum = read("kochi_cumulative_2017_2024_mm")
cls = read("kochi_movement_class", np.uint8); low = read("kochi_land_below_10m", np.uint8); chk = read("kochi_check_independent_mm_yr")
YEARS = list(range(2017, 2026))
yr = {y: read(f"kochi_yearly_80m_{y}") for y in YEARS}
measured = np.isfinite(vel) & (cls > 0)
rr, cc = np.nonzero(measured)
print("measured pixels:", len(rr))

# confirmed risk zones (UTM) and named areas
zds = ogr.Open(f"{P}/kochi_risk_zones_confirmed.gpkg")
zone_union = ogr.Geometry(ogr.wkbMultiPolygon)
for f in zds.GetLayer():
    g = ogr.ForceToMultiPolygon(f.GetGeometryRef().Clone()); g.Transform(TO_UTM)
    for i in range(g.GetGeometryCount()):
        zone_union.AddGeometry(g.GetGeometryRef(i))
zone_union = zone_union.UnionCascaded()
areas = []
ads = ogr.Open(f"{P}/kochi_areas.gpkg")
for f in ads.GetLayer():
    g = f.GetGeometryRef().Clone(); g.Transform(TO_UTM)
    c = g.Centroid()
    areas.append((f.GetField("name"), g, c.GetX(), c.GetY()))
ax = np.array([a[2] for a in areas]); ay = np.array([a[3] for a in areas])

if os.path.exists(OUT):
    os.remove(OUT)
ds = ogr.GetDriverByName("GPKG").CreateDataSource(OUT)
lyr = ds.CreateLayer("kochi_pixel_info", WGS, ogr.wkbPolygon)
FIELDS = [("lat", ogr.OFTReal), ("lon", ogr.OFTReal), ("vel", ogr.OFTReal), ("unc", ogr.OFTReal), ("cum", ogr.OFTReal),
          ("cls", ogr.OFTInteger), ("verdict", ogr.OFTString), ("cls_txt", ogr.OFTString), ("chk", ogr.OFTString),
          ("low10", ogr.OFTString), ("zone", ogr.OFTString), ("rslr", ogr.OFTString), ("area", ogr.OFTString),
          ("note", ogr.OFTString), ("spark", ogr.OFTString)] + [(f"y{y}", ogr.OFTString) for y in YEARS[1:]]
for n, t in FIELDS:
    lyr.CreateField(ogr.FieldDefn(n, t))


def spark(vals):
    # fixed scale +20 .. -80 mm so pixels can be compared; 9 points, 20 px apart
    pts = []
    for i, v in enumerate(vals):
        if np.isfinite(v):
            y = 4 + (20 - max(-80, min(20, v))) / 100 * 48
            pts.append(f"{12 + i * 20},{y:.1f}")
    return " ".join(pts)


ds.StartTransaction()
stats = {"zone": 0, "low": 0, "south": 0}
for r, c in zip(rr, cc):
    x0, y1 = gt[0] + c * gt[1], gt[3] + r * gt[5]
    x1, y0 = x0 + gt[1], y1 + gt[5]
    xc, yc = (x0 + x1) / 2, (y0 + y1) / 2
    ring = ogr.Geometry(ogr.wkbLinearRing)
    for px, py in ((x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)):
        lo, la, _ = TO_WGS.TransformPoint(px, py)
        ring.AddPoint_2D(lo, la)
    poly = ogr.Geometry(ogr.wkbPolygon); poly.AddGeometry(ring)
    lon_c, lat_c, _ = TO_WGS.TransformPoint(xc, yc)
    v, k = float(vel[r, c]), int(cls[r, c])
    south = lat_c < 9.86
    pt = ogr.Geometry(ogr.wkbPoint); pt.AddPoint_2D(xc, yc)
    in_zone = (not south) and zone_union.Contains(pt)
    inside = next((a[0] for a in areas if a[1].Contains(pt)), None)
    if inside:
        area = inside
    else:
        i = int(np.argmin((ax - xc) ** 2 + (ay - yc) ** 2))
        area = f"near {areas[i][0]} ({math.hypot(ax[i] - xc, ay[i] - yc) / 1000:.1f} km)"
    ch = chk[r, c]
    if k in (1, 2, 3):
        verdict = f"Sinking about {abs(v):.1f} mm/yr"
    elif k == 5:
        verdict = f"Apparent rising +{v:.1f} mm/yr (not claimed)"
    else:
        verdict = f"No significant movement ({v:+.1f} mm/yr)"
    if south:
        note = "South of 9.86 N: the two independent image sets disagree here, so no claim is made."
        rslr = "not estimated here"
    else:
        if k == 5:
            note = "Apparent rising is not claimed: it does not repeat in the independent images and matches the noise level."
        elif k == 4:
            note = "Within the +/-3 mm/yr noise level: treated as stable."
        elif np.isfinite(ch) and ch < -3:
            note = f"Confirmed: the independent images also show sinking ({ch:.1f} mm/yr)."
        elif np.isfinite(ch):
            note = f"Not confirmed: the independent images give {ch:+.1f} mm/yr here."
        else:
            note = "No independent measurement at this pixel."
        rslr = (f"about {SEA + abs(v):.1f} mm/yr ({(SEA + abs(v)) / SEA:.0f}x the sea alone)" if k in (1, 2, 3)
                else "about 1.75 mm/yr (sea only; no significant land movement)")
    ys = [float(yr[y][r, c]) for y in YEARS]
    o = ogr.Feature(lyr.GetLayerDefn()); o.SetGeometry(poly)
    vals = {"lat": round(lat_c, 5), "lon": round(lon_c, 5), "vel": round(v, 1), "unc": round(float(unc[r, c]), 1),
            "cum": round(float(cum[r, c])), "cls": k, "verdict": verdict, "cls_txt": LABEL.get(k, ""),
            "chk": f"{ch:+.1f} mm/yr" if np.isfinite(ch) else "not measured",
            "low10": "yes" if low[r, c] == 1 else "no", "zone": "yes" if in_zone else "no", "rslr": rslr, "area": area,
            "note": note, "spark": spark(ys)}
    for y, val in zip(YEARS[1:], ys[1:]):
        vals[f"y{y}"] = f"{val:+.0f}" if np.isfinite(val) else "-"
    for kk, vv in vals.items():
        o.SetField(kk, vv)
    lyr.CreateFeature(o)
    stats["zone"] += in_zone; stats["low"] += low[r, c] == 1; stats["south"] += south
ds.CommitTransaction()
ds = None
print(f"written {len(rr)} cells, {os.path.getsize(OUT) / 1e6:.1f} MB | in confirmed zone {stats['zone']}, "
      f"below 10 m {stats['low']}, south strip {stats['south']}")
