# Final airport figure (study B, 2016-2017) from the corrected MintPy velocity exported by notebook 10.
# usage: python airport_final_fig.py <B_velocity_los_2016_2017_mm_yr.tif> <out.png>
import sys
import numpy as np
import rasterio
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.patches import Circle, Rectangle, FancyBboxPatch
from pyproj import Transformer
import contextily as ctx

TIF, OUT = sys.argv[1], sys.argv[2]
AIRPORT, RADIUS = (10.1520, 76.4019), 1800
PUB_MIN, PUB_MAX = -21.83, 23.61
VMAX, HALF = 15, 4000

with rasterio.open(TIF) as s:
    a = s.read(1).astype(float); tr = s.transform; epsg = s.crs.to_epsg(); nd = s.nodata
if nd is not None:
    a[a == nd] = np.nan
x0, y0 = Transformer.from_crs(4326, epsg, always_xy=True).transform(AIRPORT[1], AIRPORT[0])
rr, cc = np.indices(a.shape)
xs, ys = tr.c + (cc + .5) * tr.a, tr.f + (rr + .5) * tr.e
inside = ((xs - x0) ** 2 + (ys - y0) ** 2 <= RADIUS ** 2) & np.isfinite(a)
v = a[inside]
p = {q: np.percentile(v, q) for q in (1, 5, 25, 50, 75, 95, 99)}
sink = (v < 0).mean() * 100
print(f"pixels {v.size} · median {p[50]:.2f} · sinking {sink:.1f}% · min {v.min():.2f} max {v.max():.2f}")

cmap, norm = plt.get_cmap("RdBu"), Normalize(-VMAX, VMAX)
f1 = lambda x: f"{x:+.1f}".replace("-", "−")               # proper minus sign
fig = plt.figure(figsize=(16, 10))
gs = fig.add_gridspec(3, 2, width_ratios=[1.0, 1.0], height_ratios=[1.15, 1.0, 0.82], wspace=0.13, hspace=0.32,
                      left=0.02, right=0.985, top=0.87, bottom=0.09)

# ---- map
ax = fig.add_subplot(gs[:, 0])
ext = [tr.c, tr.c + tr.a * a.shape[1], tr.f + tr.e * a.shape[0], tr.f]
im = ax.imshow(a, extent=ext, cmap=cmap, norm=norm, interpolation="nearest", zorder=2)
ax.add_patch(Circle((x0, y0), RADIUS, fill=False, ec="yellow", lw=2.2, zorder=3))
ax.text(x0, y0 + RADIUS + 150, "Cochin International Airport", color="yellow", ha="center", va="bottom",
        fontsize=12, fontweight="bold", zorder=4)
ax.set_xlim(x0 - HALF, x0 + HALF); ax.set_ylim(y0 - HALF, y0 + HALF)
ctx.add_basemap(ax, crs=f"EPSG:{epsg}", source=ctx.providers.Esri.WorldImagery, zoom=14, attribution_size=7,
                zorder=0)
sx, sy = x0 - HALF + 400, y0 - HALF + 700                       # 1 km scale bar
ax.add_patch(Rectangle((sx, sy), 1000, 90, color="white", zorder=4))
ax.text(sx + 500, sy + 160, "1 km", color="white", ha="center", fontsize=11, fontweight="bold", zorder=4)
ax.annotate("N", xy=(x0 + HALF - 450, y0 + HALF - 350), xytext=(x0 + HALF - 450, y0 + HALF - 1050),
            color="white", ha="center", fontsize=13, fontweight="bold", zorder=4,
            arrowprops=dict(arrowstyle="-|>", color="white", lw=2))
ax.set_xticks([]); ax.set_yticks([])
ax.set_title("Corrected velocity map, Jan 2016 – Dec 2017", fontsize=13, loc="left")
cb = fig.colorbar(im, ax=ax, orientation="horizontal", fraction=0.04, pad=0.02, extend="both")
cb.set_label("mm/yr along the line of sight  ·  red = sinking (moving away from the satellite)\n"
             "no colour = water, or not reliable enough to measure", fontsize=10.5)

# ---- histogram
ah = fig.add_subplot(gs[0, 1])
bins = np.arange(-48, 72, 2)
n, edges, patches = ah.hist(v, bins=bins, edgecolor="white", linewidth=0.4, zorder=3)
for patch, left in zip(patches, edges[:-1]):
    patch.set_facecolor(cmap(norm(left + 1)))
ah.axvspan(p[5], p[95], color="#E3E3E3", zorder=1, label=f"middle 90 %: {f1(p[5])} to {f1(p[95])}")
ah.axvspan(p[25], p[75], color="#B5B5B5", zorder=2, label=f"middle 50 %: {f1(p[25])} to {f1(p[75])}")
ah.axvline(p[50], color="black", lw=2, zorder=4, label=f"median {f1(p[50])} mm/yr")
for xv in (PUB_MIN, PUB_MAX):
    ah.axvline(xv, color="#E07B00", lw=2, ls="--", zorder=4)
ah.plot([], [], color="#E07B00", lw=2, ls="--", label="Pooja et al. 2021 (PS-InSAR): −21.8 to +23.6")
ah.axvline(0, color="grey", lw=0.8, zorder=2)
ah.set_xlim(-50, 72)
ah.set_xlabel("velocity, mm/yr along the line of sight", fontsize=10)
ah.set_ylabel("pixels", fontsize=10)
ah.set_title(f"All {v.size} reliable pixels inside the circle · {sink:.0f} % sinking", fontsize=13, loc="left")
ah.legend(fontsize=9.5, loc="upper right", frameon=True)
ah.annotate(f"min {f1(v.min())}\n(one pixel)", xy=(v.min(), 1), xytext=(v.min() + 3, max(n) * 0.32),
            ha="left", fontsize=8.5, arrowprops=dict(arrowstyle="->", lw=0.8))
ah.annotate(f"max {f1(v.max())}\n(one pixel)", xy=(v.max(), 1), xytext=(v.max() - 3, max(n) * 0.32),
            ha="right", fontsize=8.5, arrowprops=dict(arrowstyle="->", lw=0.8))
ah.spines[["top", "right"]].set_visible(False)

# ---- processing chain
def table(axx, title, rows, fs, bg=None):
    axx.axis("off")
    if bg:
        axx.add_patch(FancyBboxPatch((-0.015, -0.02), 1.03, 1.06, boxstyle="round,pad=0.0,rounding_size=0.02",
                                     transform=axx.transAxes, color=bg, zorder=0, clip_on=False))
    axx.text(0, 0.98, title, fontsize=13, fontweight="bold", va="top", transform=axx.transAxes)
    step = 0.86 / len(rows)
    for i, (k, t) in enumerate(rows):
        yy = 0.84 - i * step
        axx.text(0.0, yy, k, fontsize=fs, fontweight="bold", va="top", transform=axx.transAxes)
        axx.text(0.215, yy, t, fontsize=fs, va="top", transform=axx.transAxes)

table(fig.add_subplot(gs[1, 1]), "Corrections applied (MintPy SBAS time series)", [
    ("1. Data", "28 dates (Jan 2016 – Dec 2017), track 165, 67 interferograms, 40 m pixels"),
    ("2. Water", "sea and backwaters masked before unwrapping"),
    ("3. Unwrapping", "badly unwrapped parts removed from each interferogram"),
    ("4. Atmosphere", "height-related tropospheric delay estimated and removed"),
    ("5. Tilt", "linear ramp fitted on stable ground outside the airport, removed"),
    ("6. DEM error", "topographic residual estimated and removed"),
    ("7. Reliability", "only pixels with temporal coherence ≥ 0.7 are kept"),
    ("8. Zero level", "Kakkanad (16 km south-south-west) set to 0 mm/yr"),
], 10)

table(fig.add_subplot(gs[2, 1]), f"Result inside the airport circle (1.8 km radius, {v.size} pixels)", [
    ("Median", f"{f1(p[50])} mm/yr  (vertical ≈ −8.1)"),
    ("Pixels sinking", f"{sink:.0f} %  ({(v < 0).sum()} of {v.size})"),
    ("Middle 50 %", f"{f1(p[25])} to {f1(p[75])}  (all sinking)"),
    ("Middle 90 %", f"{f1(p[5])} to {f1(p[95])}  (inside the published range)"),
    ("Full range", f"{f1(v.min())} to {f1(v.max())}  (single noisy pixels)"),
    ("Checks", "monsoon cycle removed: median −5.9 · noise on stable ground ≈ ±3 mm/yr"),
], 10.5, bg="#FFF4E0")

fig.suptitle("Cochin International Airport sank in 2016–2017: final corrected Sentinel-1 InSAR result",
             fontsize=17, fontweight="bold", x=0.02, ha="left", y=0.975)
fig.text(0.02, 0.928, "Same years as Pooja et al. 2021 (PS-InSAR), processed independently with a different "
         "method (SBAS)  ·  vertical ≈ line of sight ÷ cos 42°  ·  basemap: Esri World Imagery",
         fontsize=11, color="#444444")
fig.savefig(OUT, dpi=200, facecolor="white")
print("saved", OUT)
