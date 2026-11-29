"""Build notebooks/12_impact_2050.ipynb: what 'if trends continue' means on the ground (land dropping close to sea level).
Reuses notebook 07's setup cell, velocity grid, water mask and DeltaDTM averaging exactly. Nothing is re-processed."""
import ast, json, sys

NB_DIR = sys.argv[1]
nb07 = json.load(open(f"{NB_DIR}/07_geonode_package.ipynb", encoding="utf-8"))
setup = "".join(next(c for c in nb07["cells"] if c.get("id") == "c01")["source"])


def md(cid, text):
    return {"cell_type": "markdown", "id": cid, "metadata": {}, "source": text.strip("\n").splitlines(keepends=True)}


def code(cid, text):
    ast.parse(text)
    return {"cell_type": "code", "id": cid, "metadata": {}, "execution_count": None, "outputs": [],
            "source": text.strip("\n").splitlines(keepends=True)}


cells = [
    md("c00", """
# 12 · If trends continue: what it means on the ground (2050)

Run this **after notebook 07**, with the **Python (kochi InSAR)** kernel. It only reads finished results (velocity,
water mask, DeltaDTM tiles already downloaded by notebook 05). **No downloads, no HyP3 jobs.** Takes about a minute.

**Question:** if the 2017-2024 sinking continues from 2025, how much land drops to **within 1 m and 2 m of today's mean
sea level** by 2050, compared with today and with sea-level rise alone?

**Method, per measured 80 m land pixel:**
* height today `h` = DeltaDTM ground height (EGM2008, about mean sea level), averaged on the 80 m grid as in notebook 07;
* sea alone: `h − 1.75 mm/yr × 25 yr` (4.4 cm);
* sea + land: also add the pixel's vertical velocity × 25 yr, **only where sinking is significant** (faster than the detection
  limit); stable and apparent-rising pixels are treated as 0;
* areas are counted per neighbourhood (the named circles) and for the focus area.

**Honest limits (printed again at the end):** DeltaDTM's height error is a few decimetres, larger than the 10-30 cm change,
so this shows how the low-lying area *shifts*, not exactly which plot floods. Only pixels the radar measured are counted
(vegetated land without a velocity is left out), so the areas are lower bounds. Tides and storm surges are not modelled.

**Output:** `outputs_part2/impact_2050/` and one zip `outputs_part2/kochi_impact_2050.zip` (**about 1-3 MB**). Download only
the zip and put it in `geonode_package/impact/` on the GeoNode PC.
"""),
    code("c01", setup),
    code("c02", '''
import sys, json, zipfile
from pathlib import Path
import numpy as np
import rasterio
from rasterio.warp import reproject, Resampling
from pyproj import Transformer
from mintpy.utils import readfile
import matplotlib
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap

sys.path.insert(0, str(Path.cwd().parent))
import kochi_config_part2 as K

OUTDIR = K.OUT / "impact_2050"
OUTDIR.mkdir(parents=True, exist_ok=True)
mdir = K.MINTPY_DIR / K.MINTPY_RUN
summary = json.loads((K.OUT / "summary.json").read_text())

with rasterio.open(K.OUT / "velocity_vertical_mm_yr.tif") as src:
    vel = src.read(1).astype("float32"); prof = src.profile.copy(); transform = src.transform; CRS = src.crs
valid = np.isfinite(vel)
try:
    land = readfile.read(str(mdir / "waterMask.h5"))[0].astype(bool)
except Exception:
    land = np.ones(vel.shape, dtype=bool)
sigma = summary["validation"]["upland"]["iqr_mm"] / 1.349
DL = round(2 * sigma * 2) / 2

# DeltaDTM ground height on the 80 m grid: same code as notebook 07
ground = np.full(vel.shape, np.nan, dtype="float32")
for f in sorted(K.DELTADTM_DIR.glob("*.tif")):
    with rasterio.open(f) as src:
        a = src.read(1).astype("float32")
        if src.nodata is not None:
            a[a == src.nodata] = np.nan
        tile = np.full(vel.shape, np.nan, dtype="float32")
        reproject(a, tile, src_transform=src.transform, src_crs="EPSG:4326", src_nodata=np.nan,
                  dst_transform=transform, dst_crs=CRS, dst_nodata=np.nan, resampling=Resampling.average)
    ground = np.where(np.isfinite(ground), ground, tile)

m = valid & land & np.isfinite(ground)
PIX_KM2 = abs(transform.a * transform.e) / 1e6
print(f"measured land pixels with a ground height: {m.sum():,}  ·  detection limit ±{DL:g} mm/yr  ·  pixel {PIX_KM2:.4f} km²")
'''),
    code("c03", '''
SEA = 1.75          # mm/yr, local sea-level rise used throughout the project
YEARS = 25          # 2025 -> 2050, same as the published projection layer
sink = np.where(vel < -DL, vel, 0.0)                     # only significant sinking counts
h_now = np.where(m, ground, np.nan)
h_sea = h_now - SEA * YEARS / 1000
h_all = h_now + (sink - SEA) * YEARS / 1000

rows_i, cols_i = np.indices(vel.shape)
xs = transform.c + (cols_i + 0.5) * transform.a
ys = transform.f + (rows_i + 0.5) * transform.e
to_wgs = Transformer.from_crs(CRS, 4326, always_xy=True)
lon, lat = to_wgs.transform(xs, ys)
focus = m & (lon >= 76.20) & (lon <= 76.33) & (lat >= 9.86) & (lat <= 10.05)

def km2(mask):
    return round(float(mask.sum() * PIX_KM2), 2)

def block(sel):
    out = {"measured_land_km2": km2(sel)}
    for t in (1.0, 2.0):
        out[f"below_{t:g}m_now_km2"] = km2(sel & (h_now < t))
        out[f"below_{t:g}m_2050_sea_only_km2"] = km2(sel & (h_sea < t))
        out[f"below_{t:g}m_2050_sea_and_land_km2"] = km2(sel & (h_all < t))
        out[f"newly_below_{t:g}m_because_of_sinking_km2"] = km2(sel & (h_all < t) & (h_sea >= t))
    out["median_drop_2050_cm_sinking_pixels"] = (round(float(np.median(-sink[sel & (sink < 0)]) * YEARS / 10), 1)
                                                 if (sel & (sink < 0)).any() else 0.0)
    return out

to_utm = Transformer.from_crs(4326, CRS, always_xy=True)
areas = {}
for name, (la, lo, rad) in K.PLACES.items():
    x0, y0 = to_utm.transform(lo, la)
    sel = m & ((xs - x0) ** 2 + (ys - y0) ** 2 <= rad ** 2)
    if sel.sum() >= 20:
        areas[name] = block(sel)

res = {"years": "2025-2050", "sea_mm_yr": SEA, "detection_limit_mm_yr": DL, "whole_area": block(m), "focus_area": block(focus),
       "areas": areas,
       "limits": ["DeltaDTM height error is a few decimetres, larger than the 10-30 cm change: read as a shift of the low-lying area",
                  "only radar-measured land pixels are counted, so areas are lower bounds",
                  "straight-line extension of 2017-2024 rates, not a forecast; tides and surges not modelled"]}
(OUTDIR / "impact_2050_summary.json").write_text(json.dumps(res, indent=1))
for k in ("whole_area", "focus_area"):
    b = res[k]
    print(f"{k:11s}: below 1 m  now {b['below_1m_now_km2']:6.2f} | 2050 sea only {b['below_1m_2050_sea_only_km2']:6.2f} | "
          f"2050 sea+land {b['below_1m_2050_sea_and_land_km2']:6.2f} km²")
    print(f"{'':11s}  below 2 m  now {b['below_2m_now_km2']:6.2f} | 2050 sea only {b['below_2m_2050_sea_only_km2']:6.2f} | "
          f"2050 sea+land {b['below_2m_2050_sea_and_land_km2']:6.2f} km²")
print()
for n, b in sorted(areas.items(), key=lambda kv: -kv[1]["newly_below_2m_because_of_sinking_km2"]):
    print(f"{n:26s} newly below 2 m because of sinking: {b['newly_below_2m_because_of_sinking_km2']:5.2f} km²  "
          f"(below 2 m now {b['below_2m_now_km2']:5.2f} -> 2050 {b['below_2m_2050_sea_and_land_km2']:5.2f})")
'''),
    code("c04", '''
# Map layer: 1 = already within 1 m of sea level, 2 = drops within 1 m by 2050 because of sinking,
#            3 = already within 2 m, 4 = drops within 2 m by 2050 because of sinking, 5 = other measured land
cls = np.zeros(vel.shape, dtype="uint8")
cls[m] = 5
cls[m & (h_now < 2)] = 3
cls[m & (h_all < 2) & (h_sea >= 2) & (h_now >= 2)] = 4
cls[m & (h_now < 1)] = 1
cls[m & (h_all < 1) & (h_sea >= 1) & (h_now >= 1)] = 2

def write_tif(arr, name, dtype, nodata):
    p = prof.copy()
    p.update(driver="GTiff", dtype=dtype, count=1, nodata=nodata, compress="deflate", tiled=True, blockxsize=256, blockysize=256)
    data = np.where(np.isfinite(arr), arr, nodata).astype(dtype) if np.dtype(dtype).kind == "f" else arr.astype(dtype)
    with rasterio.open(OUTDIR / f"{name}.tif", "w", **p) as dst:
        dst.write(data, 1)

write_tif(cls, "kochi_impact_2050_class", "uint8", 0)
write_tif(h_all, "kochi_height_2050_m", "float32", -9999.0)
write_tif(h_now, "kochi_height_now_m", "float32", -9999.0)

# Figure: focus area, today vs 2050
r_ok, c_ok = np.nonzero(focus)
r0, r1, c0, c1 = r_ok.min(), r_ok.max() + 1, c_ok.min(), c_ok.max() + 1
cmap = ListedColormap(["#08306B", "#B2182B", "#6BAED6", "#F4A582", "#E3E3E0"])
fig, ax = plt.subplots(figsize=(6, 7.5))
ax.set_facecolor("#DCEAF2")
sub = np.where(cls[r0:r1, c0:c1] > 0, cls[r0:r1, c0:c1], np.nan)
ax.imshow(sub, cmap=cmap, vmin=0.5, vmax=5.5, interpolation="nearest")
ax.set_xticks([]); ax.set_yticks([])
from matplotlib.patches import Patch
lab = ["within 1 m of sea level today", "drops within 1 m by 2050 (sinking)", "within 2 m today",
       "drops within 2 m by 2050 (sinking)", "other measured land"]
ax.legend(handles=[Patch(color=c, label=l) for c, l in zip(cmap.colors, lab)], loc="lower left", fontsize=8, framealpha=0.9)
ax.set_title("If 2017-2024 sinking continues: land near sea level, focus area", fontsize=10)
fig.tight_layout(); fig.savefig(OUTDIR / "fig_impact_2050.png", dpi=200); plt.close(fig)

zp = K.OUT / "kochi_impact_2050.zip"
with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(OUTDIR.iterdir()):
        z.write(f, f.name)
print(f"wrote {zp}  ({zp.stat().st_size / 1e6:.1f} MB)  ->  download it and put it in geonode_package/impact/")
'''),
]
nb = {"cells": cells, "metadata": nb07.get("metadata", {}), "nbformat": 4, "nbformat_minor": 5}
json.dump(nb, open(f"{NB_DIR}/12_impact_2050.ipynb", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("written 12_impact_2050.ipynb with", len(cells), "cells")
