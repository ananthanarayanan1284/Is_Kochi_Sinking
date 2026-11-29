"""Build notebooks/11_yearly_80m.ipynb. Reuses notebook 07's setup cell and time-series code exactly."""
import ast, json, sys

NB_DIR = sys.argv[1]
nb07 = json.load(open(f"{NB_DIR}/07_geonode_package.ipynb", encoding="utf-8"))
setup = "".join(next(c for c in nb07["cells"] if c.get("id") == "c01")["source"])


def md(cid, text):
    return {"cell_type": "markdown", "id": cid, "metadata": {}, "source": text.strip("\n").splitlines(keepends=True)}


def code(cid, text):
    ast.parse(text)  # fail early on a syntax error
    return {"cell_type": "code", "id": cid, "metadata": {}, "execution_count": None, "outputs": [],
            "source": text.strip("\n").splitlines(keepends=True)}


cells = [
    md("c00", """
# 11 · Year by year at 80 m

Run this **after notebook 05** (and the notebook 06 fix), with the **Python (kochi InSAR)** kernel. It only reads results;
nothing is re-processed and no HyP3 jobs are used.

**Why:** the year-by-year layer on GeoNode was built from `kochi_points_time`, which notebook 07 made by keeping one pixel
out of every 5 x 5 (400 m) to keep the file small. This notebook exports **every 80 m pixel** instead.

**What it does:** the same time series, the same LOS-to-vertical conversion and the same Kakkanad zero as notebook 07.
For each dry season (Dec-Mar) it averages that season's images at every pixel, relative to the 2017 dry season.

**Output:** `outputs_part2/yearly_80m/` (9 GeoTIFFs and a summary) and one zip, `outputs_part2/kochi_yearly_80m.zip`
(**about 2-5 MB**). Download only the zip and put it in `geonode_package/focus/` on the GeoNode PC.

Run all cells. Takes about a minute.
"""),
    code("c01", setup),
    code("c02", '''
import sys, json, glob, zipfile, warnings
from pathlib import Path
import numpy as np
import pandas as pd
import rasterio
from pyproj import Transformer
from mintpy.utils import readfile
from mintpy.objects import timeseries

sys.path.insert(0, str(Path.cwd().parent))
import kochi_config_part2 as K

OUTDIR = K.OUT / "yearly_80m"
OUTDIR.mkdir(parents=True, exist_ok=True)
mdir = K.MINTPY_DIR / K.MINTPY_RUN

with rasterio.open(K.OUT / "velocity_vertical_mm_yr.tif") as src:
    vel = src.read(1).astype("float32"); prof = src.profile.copy(); transform = src.transform; CRS = src.crs
valid = np.isfinite(vel)
rows_i, cols_i = np.indices(vel.shape)
xs = transform.c + (cols_i + 0.5) * transform.a
ys = transform.f + (rows_i + 0.5) * transform.e
to_utm = Transformer.from_crs(4326, CRS, always_xy=True)
to_wgs = Transformer.from_crs(CRS, 4326, always_xy=True)

# Same time series, same vertical conversion and same Kakkanad zero as notebook 07
cands = [f for f in glob.glob(str(mdir / "timeseries*.h5")) if "Residual" not in f and "Decor" not in f]
ts_file = next((f for f in cands if "demErr" in f), max(cands, key=len))
ts, _ = readfile.read(ts_file)
dates = timeseries(ts_file).get_date_list()
inc, _ = readfile.read(str(mdir / "inputs/geometryGeo.h5"), datasetName="incidenceAngle")
assert ts.shape[1:] == vel.shape, "MintPy grid and GeoTIFF grid differ - re-run notebook 05 section G"
ts_up = ts / np.cos(np.deg2rad(inc))[None] * 1000
ts_up -= ts_up[0]
rlat, rlon, rrad = K.PLACES["Kakkanad (reference)"]
rx, ry = to_utm.transform(rlon, rlat)
ref_area = ((xs - rx) ** 2 + (ys - ry) ** 2 <= rrad ** 2) & valid
ts_up -= np.nanmedian(ts_up[:, ref_area], axis=1)[:, None, None]
obs = pd.to_datetime(dates, format="%Y%m%d")
print("time series:", Path(ts_file).name, f"{len(dates)} dates, {obs[0].date()} to {obs[-1].date()}, grid {vel.shape}")
print(f"measured pixels: {valid.sum():,} (should be 90,255)")
'''),
    md("c03", """
## Dry-season averages at 80 m

`season` = the year the season ends (December belongs to the next year). Each map is the average of that season's images
minus the average of the 2017 season, so 2017 is zero. The check at the end uses the focus area (76.20-76.33 E,
9.86-10.05 N) and should be close to the 400 m numbers already published: fastest tenth about -15 (2018), -20 (2019),
-35 (2022) and -60 mm (2024).
"""),
    code("c04", '''
season = np.array([d.year + (1 if d.month == 12 else 0) for d in obs])
seasons = sorted(set(season.tolist()))
with warnings.catch_warnings():
    warnings.simplefilter("ignore", RuntimeWarning)
    base = np.nanmean(ts_up[season == seasons[0]], axis=0)

lon, lat = to_wgs.transform(xs, ys)
focus = valid & (lon >= 76.20) & (lon <= 76.33) & (lat >= 9.86) & (lat <= 10.05)
print(f"focus-area pixels: {focus.sum():,}")

p = prof.copy()
p.update(driver="GTiff", dtype="float32", count=1, nodata=-9999, compress="deflate", tiled=True, blockxsize=256, blockysize=256)
summary = {"time_series": Path(ts_file).name, "reference": "Kakkanad circle, as notebook 07",
           "base": f"dry season {seasons[0]}", "pixel_m": abs(transform.a), "seasons": {}}
for s in seasons:
    m = season == s
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        arr = np.nanmean(ts_up[m], axis=0) - base
    arr = np.where(valid & np.isfinite(arr), arr, np.nan).astype("float32")
    with rasterio.open(OUTDIR / f"kochi_yearly_80m_{s}.tif", "w", **p) as dst:
        dst.write(np.where(np.isfinite(arr), arr, -9999).astype("float32"), 1)
    v = np.sort(arr[focus & np.isfinite(arr)])
    mid = pd.Timestamp(int(np.mean([d.value for d in obs[m]])))
    summary["seasons"][int(s)] = {
        "dates": [str(d.date()) for d in obs[m]], "mid": str(mid.date()),
        "focus_median_mm": round(float(np.median(v)), 1), "focus_p10_mm": round(float(v[int(0.1 * (len(v) - 1))]), 1),
        "focus_share_below_-20mm_pct": round(float(100 * (v < -20).mean()), 1)}
    r = summary["seasons"][int(s)]
    print(f"{s}: {m.sum()} images (middle {r['mid']}), focus median {r['focus_median_mm']:6.1f} mm, "
          f"fastest tenth {r['focus_p10_mm']:6.1f} mm, below -20 mm {r['focus_share_below_-20mm_pct']:5.1f}%")
(OUTDIR / "yearly_80m_summary.json").write_text(json.dumps(summary, indent=1))
'''),
    code("c05", '''
zp = K.OUT / "kochi_yearly_80m.zip"
with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(OUTDIR.iterdir()):
        z.write(f, f.name)
print(f"{zp}: {zp.stat().st_size / 1e6:.1f} MB")
print("Download this one file and put it in geonode_package/focus/ on the GeoNode PC.")
'''),
]
nb = {"cells": cells, "metadata": nb07["metadata"], "nbformat": 4, "nbformat_minor": 5}
out = f"{NB_DIR}/11_yearly_80m.ipynb"
json.dump(nb, open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
check = json.load(open(out, encoding="utf-8"))
for c in check["cells"]:
    if c["cell_type"] == "code":
        ast.parse("".join(c["source"]))
print("written and parsed:", out, "| cells:", len(check["cells"]))
