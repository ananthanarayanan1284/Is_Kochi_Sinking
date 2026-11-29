"""Report figure for section 4.6: land near sea level by 2050 if the 2017-2024 sinking continues (focus area).
Reads notebook 12's outputs (geonode_package/impact/extracted) and reuses the deck's map helpers. No re-processing.
usage: python make_impact_fig.py <geonode_package> <out.png>"""
import json, math, sys
import numpy as np
import tifffile
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
import sqlite3, struct

PKG, OUT = sys.argv[1], sys.argv[2]
IMP = f"{PKG}/impact/extracted"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
FOCUS = (76.20, 9.86, 76.33, 10.05)
NAVY, WATER = "#0E2A3B", "#DCEAF2"
halo = [pe.withStroke(linewidth=3, foreground="white")]


def utm43(lon, lat):
    lon, lat = np.radians(np.asarray(lon, float)), np.radians(np.asarray(lat, float))
    a, f, k0 = 6378137.0, 1 / 298.257223563, 0.9996
    e2 = f * (2 - f); ep2 = e2 / (1 - e2)
    n = a / np.sqrt(1 - e2 * np.sin(lat) ** 2)
    t, c = np.tan(lat) ** 2, ep2 * np.cos(lat) ** 2
    A = np.cos(lat) * (lon - math.radians(75))
    m = a * ((1 - e2 / 4 - 3 * e2 ** 2 / 64 - 5 * e2 ** 3 / 256) * lat - (3 * e2 / 8 + 3 * e2 ** 2 / 32 + 45 * e2 ** 3 / 1024) * np.sin(2 * lat)
             + (15 * e2 ** 2 / 256 + 45 * e2 ** 3 / 1024) * np.sin(4 * lat) - (35 * e2 ** 3 / 3072) * np.sin(6 * lat))
    x = k0 * n * (A + (1 - t + c) * A ** 3 / 6 + (5 - 18 * t + t ** 2 + 72 * c - 58 * ep2) * A ** 5 / 120) + 500000
    y = k0 * (m + n * np.tan(lat) * (A ** 2 / 2 + (5 - t + 9 * c + 4 * c ** 2) * A ** 4 / 24 + (61 - 58 * t + t ** 2 + 600 * c - 330 * ep2) * A ** 6 / 720))
    return x, y


def area_centres():
    con = sqlite3.connect(f"file:{PKG}/vectors/kochi_areas.gpkg?mode=ro&immutable=1", uri=True)
    out = {}
    for g, name in con.execute("select geom, name from kochi_areas"):
        env = {0: 0, 1: 32, 2: 48, 3: 48, 4: 64}[(g[3] >> 1) & 7]
        b = g[8 + env:]
        bo = "<" if b[0] == 1 else ">"
        t = struct.unpack(bo + "I", b[1:5])[0] % 1000
        o = 5
        if t == 6:
            o += 4 + 5  # first polygon of the multipolygon
        o += 4  # ring count
        npts = struct.unpack(bo + "I", b[o:o + 4])[0]; o += 4
        pts = np.frombuffer(b[o:o + 16 * npts], dtype=bo + "f8").reshape(npts, 2)
        out[name] = utm43(pts[:, 0].mean(), pts[:, 1].mean())
    return out


tf = tifffile.TiffFile(f"{IMP}/kochi_impact_2050_class.tif")
tags = tf.pages[0].tags
tie, sc = tags["ModelTiepointTag"].value, tags["ModelPixelScaleTag"].value
cls = tf.pages[0].asarray()
h, w = cls.shape
x0, y1 = tie[3], tie[4]
fx0, fy0 = utm43(FOCUS[0], FOCUS[1]); fx1, fy1 = utm43(FOCUS[2], FOCUS[3])
c0, c1 = int((fx0 - x0) // sc[0]), int(math.ceil((fx1 - x0) / sc[0]))
r0, r1 = int((y1 - fy1) // sc[1]), int(math.ceil((y1 - fy0) / sc[1]))
c0, r0, c1, r1 = max(c0, 0), max(r0, 0), min(c1, w), min(r1, h)
sub = cls[r0:r1, c0:c1].astype(float)
ext = (x0 + c0 * sc[0], x0 + c1 * sc[0], y1 - r1 * sc[1], y1 - r0 * sc[1])
S = json.load(open(f"{IMP}/impact_2050_summary.json"))
F = S["focus_area"]

# 1 m-led legend: the 1 m classes are the result; 2 m classes are context
COL = {1: "#08306B", 2: "#C51B2A", 3: "#9ECAE1", 4: "#F4A582", 5: "#E6E6E2"}
fig = plt.figure(figsize=(7.2, 6.0))
gs = fig.add_gridspec(1, 2, width_ratios=[1.0, 0.85], wspace=0.32, left=0.01, right=0.98, top=0.95, bottom=0.2)
ax = fig.add_subplot(gs[0]); ax.set_facecolor(WATER)
ax.imshow(np.where(sub > 0, sub, np.nan), extent=ext, cmap=ListedColormap([COL[i] for i in range(1, 6)]),
          vmin=0.5, vmax=5.5, interpolation="nearest")
cen = area_centres()
labels = {"Edakochi / Kumbalam": ("Edakochi /\nKumbalam", 500, 0, "left"), "Kumbalangi": ("Kumbalangi", -500, 0, "right"),
          "Thoppumpady / Palluruthy": ("Thoppumpady", -500, 300, "right"), "Vypin (south)": ("Vypin", 500, 0, "left"),
          "Fort Kochi": ("Fort Kochi", -400, 0, "right"), "Ernakulam South": ("Ernakulam\nSouth", 500, 0, "left")}
for nm, (lab, dx, dy, ha) in labels.items():
    if nm not in cen:
        continue
    cx, cy = cen[nm]
    ax.plot(cx, cy, "o", ms=4.5, mfc="white", mec=NAVY, mew=1.3, zorder=5)
    ax.text(cx + dx, cy + dy, lab, fontsize=8.5, fontweight="bold", color=NAVY, path_effects=halo, ha=ha, va="center",
            linespacing=0.95, zorder=6)
ax.set_xlim(ext[0], ext[1]); ax.set_ylim(ext[2], ext[3]); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
for s in ax.spines.values():
    s.set_color("#9AA5AE")
ax.plot([ext[0] + 900, ext[0] + 3900], [ext[2] + 900] * 2, color="k", lw=3)
ax.text(ext[0] + 2400, ext[2] + 1400, "3 km", ha="center", fontsize=8.5, path_effects=halo)
ax.annotate("N", xy=(ext[1] - 900, ext[3] - 700), xytext=(ext[1] - 900, ext[3] - 2200), ha="center", fontsize=10,
            fontweight="bold", arrowprops=dict(arrowstyle="-|>", color="k", lw=1.5))
ax.set_title("a) Land near sea level, focus area", fontsize=10.5, loc="left", fontweight="bold", color=NAVY)
lab = ["within 1 m of sea level today", "within 1 m by 2050 because of sinking", "within 2 m today",
       "within 2 m by 2050 because of sinking", "other measured land"]
fig.legend(handles=[Patch(color=COL[i + 1], label=l) for i, l in enumerate(lab)], loc="lower left", ncol=2, frameon=False,
           fontsize=8.5, bbox_to_anchor=(0.01, 0.0))

bx = fig.add_subplot(gs[1])
vals = [F["below_1m_now_km2"], F["below_1m_2050_sea_only_km2"], F["below_1m_2050_sea_and_land_km2"]]
names = ["Today", "2050,\nsea rise only", "2050,\nsea rise + sinking"]
bars = bx.bar(names, vals, color=["#08306B", "#6B8BAE", "#C51B2A"], width=0.62)
for b_, v in zip(bars, vals):
    bx.text(b_.get_x() + b_.get_width() / 2, v + 0.3, f"{v:.1f}", ha="center", fontsize=10, fontweight="bold")
bx.set_ylabel("Land within 1 m of today's sea level (km²)")
bx.set_ylim(0, max(vals) * 1.22)
for s in ("top", "right"):
    bx.spines[s].set_visible(False)
bx.tick_params(axis="x", labelsize=8.5)
bx.set_title("b) Focus area, measured land", fontsize=10.5, loc="left", fontweight="bold", color=NAVY)
fig.savefig(OUT, dpi=220); plt.close(fig)
print("wrote", OUT)
