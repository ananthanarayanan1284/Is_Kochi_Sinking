"""Study-area figure for Kochi_Dashboard_Design.md, drawn only from the published package (no web tiles, no reprocessing).

Left: where the study area sits in Ernakulam district.
Middle: the study area on the 80 m grid. Measured land is grey; inside the focus area the portal's movement-class colours are used.
Right: key to the numbered named areas.

Run: python make_study_area_fig.py <geonode_package folder> <output png>
"""
import math, sqlite3, struct, sys
import numpy as np
import tifffile
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
import matplotlib.patheffects as pe

PKG, OUT = sys.argv[1], sys.argv[2]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})
FOCUS = (76.20, 9.86, 76.33, 10.05)  # lon min, lat min, lon max, lat max


# ---------- small readers ----------
def wkb_polys(b):
    """Polygon / MultiPolygon WKB (2D or Z) -> list of exterior rings [(x, y), ...]."""
    def read(o):
        bo = "<" if b[o] == 1 else ">"
        t = struct.unpack(bo + "I", b[o + 1:o + 5])[0]
        dim = 3 if t // 1000 in (1, 2) else 2
        base = t % 1000
        o += 5
        if base == 3:
            nr = struct.unpack(bo + "I", b[o:o + 4])[0]; o += 4
            rings = []
            for _ in range(nr):
                n = struct.unpack(bo + "I", b[o:o + 4])[0]; o += 4
                pts = np.frombuffer(b[o:o + 8 * dim * n], dtype=bo + "f8").reshape(n, dim)[:, :2]
                o += 8 * dim * n
                rings.append(pts)
            return rings[:1], o
        if base == 6:
            n = struct.unpack(bo + "I", b[o:o + 4])[0]; o += 4
            out = []
            for _ in range(n):
                r, o = read(o)
                out += r
            return out, o
        raise ValueError(f"geometry type {t}")
    return read(0)[0]


def gpkg(path, table, cols):
    con = sqlite3.connect(f"file:{path}?mode=ro&immutable=1", uri=True)
    rows = []
    for r in con.execute(f"select geom, {', '.join(cols)} from '{table}'"):
        g = r[0]
        env = {0: 0, 1: 32, 2: 48, 3: 48, 4: 64}[(g[3] >> 1) & 7]
        rows.append((wkb_polys(g[8 + env:]), *r[1:]))
    return rows


def raster(path):
    t = tifffile.TiffFile(path)
    tags = t.pages[0].tags
    tie, sc = tags["ModelTiepointTag"].value, tags["ModelPixelScaleTag"].value
    a = t.pages[0].asarray()
    h, w = a.shape
    return a, (tie[3], tie[3] + w * sc[0], tie[4] - h * sc[1], tie[4])  # left, right, bottom, top


def utm43(lon, lat):
    """WGS84 lon/lat -> UTM zone 43N metres (the grid of the published rasters, EPSG:32643)."""
    lon, lat = np.radians(np.asarray(lon, float)), np.radians(np.asarray(lat, float))
    a, f, k0 = 6378137.0, 1 / 298.257223563, 0.9996
    e2 = f * (2 - f); ep2 = e2 / (1 - e2)
    n = a / np.sqrt(1 - e2 * np.sin(lat) ** 2)
    t, c = np.tan(lat) ** 2, ep2 * np.cos(lat) ** 2
    A = np.cos(lat) * (lon - math.radians(75))
    m = a * ((1 - e2 / 4 - 3 * e2 ** 2 / 64 - 5 * e2 ** 3 / 256) * lat - (3 * e2 / 8 + 3 * e2 ** 2 / 32 + 45 * e2 ** 3 / 1024) * np.sin(2 * lat)
             + (15 * e2 ** 2 / 256 + 45 * e2 ** 3 / 1024) * np.sin(4 * lat) - (35 * e2 ** 3 / 3072) * np.sin(6 * lat))
    x = k0 * n * (A + (1 - t + c) * A ** 3 / 6 + (5 - 18 * t + t ** 2 + 72 * c - 58 * ep2) * A ** 5 / 120) + 500000
    y = k0 * (m + n * np.tan(lat) * (A ** 2 / 2 + (5 - t + 9 * c + 4 * c ** 2) * A ** 4 / 24
                                     + (61 - 58 * t + t ** 2 + 600 * c - 330 * ep2) * A ** 6 / 720))
    return x, y


def box(lo0, la0, lo1, la1, steps=20):
    lo = np.r_[np.linspace(lo0, lo1, steps), np.full(steps, lo1), np.linspace(lo1, lo0, steps), np.full(steps, lo0)]
    la = np.r_[np.full(steps, la0), np.linspace(la0, la1, steps), np.full(steps, la1), np.linspace(la1, la0, steps)]
    return lo, la


halo = [pe.withStroke(linewidth=2.5, foreground="white")]

# ---------- data ----------
district = gpkg(f"{PKG}/vectors/ernakulam_district.gpkg", "ernakulam_district", ["name"])
study = {r[1]: r[0][0] for r in gpkg(f"{PKG}/vectors/kochi_study_area.gpkg", "kochi_study_area", ["name"])}
areas = gpkg(f"{PKG}/vectors/kochi_areas.gpkg", "kochi_areas", ["name", "med_mm", "n_pts"])
proj = {r[1]: r[2] for r in gpkg(f"{PKG}/projection/kochi_projection_2050.gpkg", "kochi_projection_2050", ["name", "rank"])}
full, fext = raster(f"{PKG}/rasters/kochi_movement_class.tif")
foc, cext = raster(f"{PKG}/focus/kochi_focus_movement_class.tif")
part2 = study["Part 2 study area (final)"]

fig = plt.figure(figsize=(12.5, 7.6))
gs = fig.add_gridspec(1, 3, width_ratios=[1.05, 1.25, 0.85], wspace=0.06, left=0.015, right=0.99, top=0.9, bottom=0.13)

# ---------- 1. location in the district ----------
ax = fig.add_subplot(gs[0])
ax.set_facecolor("#DCEAF2")
for ring in district[0][0]:
    ax.fill(ring[:, 0], ring[:, 1], color="#F3EFE6", ec="#1F2D3A", lw=1.4, zorder=2)
p = part2
ax.plot(p[:, 0], p[:, 1], color="#0E2A3B", lw=1.6, ls=(0, (5, 3)), zorder=4)
lo, la = box(*FOCUS)
ax.fill(lo, la, color="#B2182B", alpha=0.25, zorder=3)
ax.plot(lo, la, color="#B2182B", lw=1.8, zorder=4)
ax.text(76.265, 9.80, "Kochi", ha="center", fontsize=10, fontweight="bold", path_effects=halo, zorder=5)
ax.text(76.05, 10.0, "Arabian\nSea", ha="center", fontsize=9, style="italic", color="#3B6E8F")
ax.text(76.75, 10.25, "Ernakulam\ndistrict", ha="center", fontsize=10, color="#1F2D3A", path_effects=halo)
xs = np.concatenate([r[:, 0] for r in district[0][0]]); ys = np.concatenate([r[:, 1] for r in district[0][0]])
ax.set_xlim(xs.min() - 0.18, xs.max() + 0.05); ax.set_ylim(ys.min() - 0.05, ys.max() + 0.05)
ax.set_aspect(1 / math.cos(math.radians(10)))
ax.set_xticks([]); ax.set_yticks([])
ax.set_anchor("N")
x0 = xs.min() - 0.14
ax.plot([x0, x0 + 20 / 109.6], [ys.min() - 0.01] * 2, color="k", lw=3)
ax.text(x0 + 10 / 109.6, ys.min() + 0.01, "20 km", ha="center", fontsize=8)
ax.set_title("Where it is: Ernakulam district, Kerala", fontsize=10.5, loc="left", fontweight="bold")

# ---------- 2. the study area on the 80 m grid ----------
ax = fig.add_subplot(gs[1])
ax.set_facecolor("#DCEAF2")
land = np.where(full > 0, 1.0, np.nan)
ax.imshow(land, extent=fext, cmap=ListedColormap(["#ECECE8"]), interpolation="nearest", zorder=1)
cls_cols = ["#8E0D1F", "#D6604D", "#F4A582", "#E3E3E0", "#4393C3"]
fc = np.where(foc > 0, foc.astype(float), np.nan)
ax.imshow(fc, extent=cext, cmap=ListedColormap(cls_cols), vmin=0.5, vmax=5.5, interpolation="nearest", zorder=2)
x, y = utm43(part2[:, 0], part2[:, 1])
ax.plot(x, y, color="#0E2A3B", lw=1.6, ls=(0, (5, 3)), zorder=4)
x, y = utm43(*box(*FOCUS))
ax.plot(x, y, color="#1F3A5F", lw=2.4, ls=(0, (6, 3)), zorder=4)
order = sorted(areas, key=lambda r: proj.get(r[1], 99))
key = []
for i, (rings, name, med, npts) in enumerate(order, 1):
    r = rings[0]
    cx, cy = utm43(r[:, 0].mean(), r[:, 1].mean())
    ref = name.startswith("Kakkanad")
    col = "#1B7F6B" if ref else ("#7F8C8D" if not npts else "#1F2D3A")
    ax.scatter(cx, cy, s=150, color=col, ec="white", lw=1.2, zorder=6)
    ax.text(cx, cy, str(i), ha="center", va="center", color="white", fontsize=7, fontweight="bold", zorder=7)
    key.append((i, name, med, npts, col))
ax.set_xlim(fext[0], fext[1]); ax.set_ylim(fext[2], fext[3])
ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
ax.plot([fext[0] + 1500, fext[0] + 6500], [fext[2] + 1500] * 2, color="k", lw=3, zorder=8)
ax.text(fext[0] + 4000, fext[2] + 2100, "5 km", ha="center", fontsize=8, zorder=8, path_effects=halo)
ax.annotate("N", xy=(fext[1] - 1500, fext[3] - 1200), xytext=(fext[1] - 1500, fext[3] - 4200), ha="center", fontsize=10,
            fontweight="bold", arrowprops=dict(arrowstyle="-|>", color="k", lw=1.5), zorder=8)
ax.set_title("Study area and focus area", fontsize=10.5, loc="left", fontweight="bold")

handles = [Line2D([], [], color="#0E2A3B", lw=1.6, ls=(0, (5, 3)), label="Study area (InSAR processing window)"),
           Line2D([], [], color="#1F3A5F", lw=2.4, ls=(0, (6, 3)), label="Focus area 76.20-76.33 E, 9.86-10.05 N"),
           Patch(color="#ECECE8", label="measured land outside the focus area"),
           Patch(color="#8E0D1F", label="sinking > 10 mm/yr"), Patch(color="#D6604D", label="sinking 5-10 mm/yr"),
           Patch(color="#F4A582", label="sinking 3-5 mm/yr (likely)"), Patch(color="#E3E3E0", label="no significant movement (+/-3)"),
           Patch(color="#4393C3", label="apparent rising > 3 mm/yr"), Patch(color="#DCEAF2", label="water or not measured")]
fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False, fontsize=8.5, bbox_to_anchor=(0.43, 0.018))

# facts under the location map
fx0, fy0 = utm43(FOCUS[0], FOCUS[1]); fx1, fy1 = utm43(FOCUS[2], FOCUS[3])
facts = [
    ("Study area", f"{part2[:, 0].min():.2f}-{part2[:, 0].max():.2f} E, {part2[:, 1].min():.2f}-{part2[:, 1].max():.2f} N "
                   f"(about {(fext[1] - fext[0]) / 1000:.0f} x {(fext[3] - fext[2]) / 1000:.0f} km)"),
    ("Focus area", f"76.20-76.33 E, 9.86-10.05 N (about {(fx1 - fx0) / 1000:.0f} x {(fy1 - fy0) / 1000:.0f} km)"),
    ("Measured 80 m pixels", f"{int((full > 0).sum()):,} in the study area, {int((foc > 0).sum()):,} in the focus area"),
    ("Satellite data", "Sentinel-1, descending track 165, 26 dry-season dates 2017-2024"),
    ("Zero reference", "Kakkanad (16), stable laterite upland"),
]
yy = 0.47
fig.text(0.015, yy, "Study area in numbers", fontsize=10.5, fontweight="bold")
for k, v in facts:
    yy -= 0.045
    fig.text(0.015, yy, k, fontsize=8.5, fontweight="bold", color="#1F2D3A")
    fig.text(0.015, yy - 0.02, v, fontsize=8.3, color="#444")

# ---------- 3. key ----------
ax = fig.add_subplot(gs[2]); ax.axis("off")
ax.set_title("Named areas, most sinking first", fontsize=10.5, loc="left", fontweight="bold")
for j, (i, name, med, npts, col) in enumerate(key):
    yy = 0.975 - j * 0.0575
    ax.scatter(0.04, yy, s=150, color=col, ec="white", lw=1.2, transform=ax.transAxes, clip_on=False)
    ax.text(0.04, yy, str(i), ha="center", va="center", color="white", fontsize=7, fontweight="bold", transform=ax.transAxes)
    txt = "no measured points" if not npts else f"median {med:+.1f} mm/yr"
    if name.startswith("Kakkanad"):
        txt = "zero reference (stable ground)"
    ax.text(0.11, yy + 0.011, name, fontsize=9, fontweight="bold", va="center", transform=ax.transAxes)
    ax.text(0.11, yy - 0.014, txt, fontsize=7.8, color="#555", va="center", transform=ax.transAxes)

fig.suptitle("Kochi land subsidence portal: study area", x=0.015, ha="left", fontsize=13, fontweight="bold")
fig.text(0.015, 0.005, "Data: Sentinel-1 InSAR 2017-2024 (this project); district boundary as published in the portal",
         ha="left", fontsize=7, color="#666")
fig.savefig(OUT, dpi=170)
print("written", OUT, "| areas", len(key), "| full grid", full.shape, "| focus grid", foc.shape)
