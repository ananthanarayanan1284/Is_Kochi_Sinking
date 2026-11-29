"""Airport validation map (2016-2017, line of sight) for the slides, in the no-blue style: only sinking is coloured,
0 mm/yr and above is left uncoloured. Same data as fig_B_airport_final_2016_2017 (published raster in geonode_package).
Usage: python make_airport_map.py <geonode_package> <kochi-subsidence> <out png>"""
import sys
import numpy as np
import rasterio
from rasterio.warp import calculate_default_transform, reproject, Resampling
import contextily as ctx
from pyproj import Transformer
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Circle
import matplotlib.patheffects as pe

PKG, PRJ, OUT = sys.argv[1:4]
sys.path.insert(0, PRJ)
import kochi_config as K1

with rasterio.open(f"{PKG}/rasters/kochi_airport_2016_2017_los_mm_yr.tif") as s:
    a = s.read(1).astype("float32"); crs, tr, b = s.crs, s.transform, s.bounds
    if s.nodata is not None:
        a[a == s.nodata] = np.nan
a[a <= -9998] = np.nan
dt, w, h = calculate_default_transform(crs, "EPSG:3857", a.shape[1], a.shape[0], *b)
m = np.full((h, w), np.nan, dtype="float32")
reproject(a, m, src_transform=tr, src_crs=crs, dst_transform=dt, dst_crs="EPSG:3857", src_nodata=np.nan, dst_nodata=np.nan,
          resampling=Resampling.nearest)
west, north = dt * (0, 0); east, south = dt * (w, h)
to_m = Transformer.from_crs(4326, 3857, always_xy=True)
x0, y0 = to_m.transform(K1.AIRPORT[1], K1.AIRPORT[0])
k = 1 / np.cos(np.radians(K1.AIRPORT[0]))           # ground metres -> Web Mercator metres
HALF = 4000 * k

SINK = ListedColormap(plt.cm.RdBu(np.linspace(0, 0.5, 128))); SINK.set_over((0, 0, 0, 0)); SINK.set_bad((0, 0, 0, 0))
halo = [pe.withStroke(linewidth=3, foreground="black")]
fig = plt.figure(figsize=(6, 6.9))
ax = fig.add_axes([0.01, 0.15, 0.98, 0.84])
ax.set_xlim(x0 - HALF, x0 + HALF); ax.set_ylim(y0 - HALF, y0 + HALF)
ctx.add_basemap(ax, source=ctx.providers.Esri.WorldImagery, zoom=14, attribution=False)
ax.imshow(m, extent=[west, east, south, north], cmap=SINK, vmin=-15, vmax=0, interpolation="nearest", zorder=3)
ax.add_patch(Circle((x0, y0), K1.AIRPORT_RADIUS_M * k, fill=False, ec="yellow", lw=2.5, zorder=4))
ax.text(x0, y0 + K1.AIRPORT_RADIUS_M * k + 250 * k, "Cochin International Airport", color="yellow", fontsize=15,
        fontweight="bold", ha="center", path_effects=halo, zorder=5)
sx, sy = x0 - HALF + 400 * k, y0 - HALF + 450 * k
ax.plot([sx, sx + 1000 * k], [sy, sy], color="white", lw=5, zorder=5)
ax.text(sx + 500 * k, sy + 180 * k, "1 km", color="white", fontsize=14, fontweight="bold", ha="center", path_effects=halo, zorder=5)
ax.set_xticks([]); ax.set_yticks([])
cax = fig.add_axes([0.08, 0.085, 0.84, 0.03])
cb = fig.colorbar(plt.cm.ScalarMappable(cmap=SINK, norm=plt.Normalize(-15, 0)), cax=cax, orientation="horizontal", ticks=[-15, -10, -5, 0])
cb.ax.tick_params(labelsize=14)
fig.text(0.5, 0.012, "sinking, mm/yr along the line of sight (2016–2017)\nnot sinking, water or unreliable: no colour",
         ha="center", fontsize=13)
fig.savefig(OUT, dpi=200); plt.close(fig)
v = a[np.isfinite(a)]
print("written", OUT, "| pixels in raster", v.size)
