"""No-blue versions of the report and slide maps: only sinking ground is coloured; 0 mm (or 0 mm/yr) and above is left blank.
Drawn from the published package only (no reprocessing), with the same layout as the originals.
Run with an environment that has rasterio, contextily, geopandas, tifffile and matplotlib:
    python make_no_blue_figs.py <geonode_package> <kochi-subsidence> <out dir>"""
import math, os, sys, textwrap
import numpy as np
import rasterio
from rasterio.warp import calculate_default_transform, reproject, Resampling
import geopandas as gpd
import contextily as ctx
from shapely.geometry import box as sbox
from pyproj import Transformer
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
from PIL import Image

PKG, PRJ, OUT = sys.argv[1:4]
REP, PPT = os.path.join(OUT, "report"), os.path.join(OUT, "ppt")
os.makedirs(REP, exist_ok=True); os.makedirs(PPT, exist_ok=True)
sys.path.insert(0, PRJ)
import kochi_config_part2 as K

NAVY = "#0E2A3B"
BLANK = "#FFFFFF"            # background: not sinking, water or not measured
CLEAR = (0, 0, 0, 0)
halo = [pe.withStroke(linewidth=3, foreground="white")]
DL = 3.0                     # detection limit used in the report (2 sigma, sigma 1.56 mm/yr)


def read(path):
    with rasterio.open(path) as s:
        a = s.read(1).astype("float64")
        if s.nodata is not None:
            a[a == s.nodata] = np.nan
        a[a <= -9998] = np.nan
        return a, s.transform, s.crs, s.bounds


def window(big, bt, small_t, shape):
    """Cut the part of `big` (transform bt) that lies on the grid of a smaller raster (transform small_t, shape)."""
    c0 = int(round((small_t.c - bt.c) / bt.a)); r0 = int(round((small_t.f - bt.f) / bt.e))
    out = np.full(shape, np.nan)
    rs, cs = max(r0, 0), max(c0, 0)
    re_, ce = min(r0 + shape[0], big.shape[0]), min(c0 + shape[1], big.shape[1])
    out[rs - r0:re_ - r0, cs - c0:ce - c0] = big[rs:re_, cs:ce]
    return out


vel, vt, vcrs, vb = read(f"{PKG}/rasters/kochi_velocity_mm_yr.tif")
foc, ft, fcrs, fb = read(f"{PKG}/focus/kochi_focus_movement_class.tif")
foc_vel = window(vel, vt, ft, foc.shape)
fext = [fb.left, fb.right, fb.bottom, fb.top]
made = []

# ---------------------------------------------------------------- report: year by year at 80 m (focus area)
YB = [-200, -60, -40, -20, -10, 0]
YC = ["#67001F", "#B2182B", "#D6604D", "#F4A582", "#CFCFCA"]
ycmap = ListedColormap(YC); ycmap.set_over(CLEAR); ycmap.set_bad(CLEAR); ynorm = BoundaryNorm(YB, len(YC))


def season(yr):
    a, t, _, _ = read(f"{PKG}/focus/yearly_80m/kochi_yearly_80m_{yr}.tif")
    sub = window(a, t, ft, foc.shape)
    sub[~(foc > 0)] = np.nan
    return sub


fig, axes = plt.subplots(1, 4, figsize=(10.5, 4.6))
for ax, (yr, title) in zip(axes, [(2019, "Dry season 2019"), (2021, "Dry season 2021"), (2022, "Dry season 2022"), (2024, "Dry season 2024")]):
    sub = season(yr)
    ax.set_facecolor(BLANK)
    ax.imshow(sub, cmap=ycmap, norm=ynorm, interpolation="nearest")
    v = np.sort(sub[np.isfinite(sub)])
    ax.set_title(f"{title}\nfastest tenth {v[int(0.1 * (len(v) - 1))] / 10:.1f} cm", fontsize=10)
    ax.set_xticks([]); ax.set_yticks([])
fh = foc.shape[0]
axes[0].plot([10, 10 + 2000 / 80], [fh - 10, fh - 10], color="k", lw=3)
axes[0].text(10 + 1000 / 80, fh - 16, "2 km", ha="center", fontsize=9)
fig.legend(handles=[Patch(color=c, label=l) for c, l in zip(YC, ["< -60", "-60 to -40", "-40 to -20", "-20 to -10", "-10 to 0"])],
           loc="lower center", ncol=5, frameon=False, fontsize=9,
           title="Vertical movement since the 2017 dry season (mm); only sinking is shown, white = not sinking, water or not measured",
           title_fontsize=9)
fig.subplots_adjust(left=0.01, right=0.99, top=0.88, bottom=0.17, wspace=0.04)
fig.savefig(f"{REP}/fig_year_by_year_80m.png", dpi=220); plt.close(fig)
made.append("report/fig_year_by_year_80m.png")

# ---------------------------------------------------------------- report: Fig 11 significant movement (whole study area)
CB = [-1e9, -10, -5, -DL, 0]
CC = ["#8E0D1F", "#D6604D", "#F4A582", "#D3D3CE"]
CL = ["sinking > 10 mm/yr", "sinking 5–10 mm/yr", f"sinking {DL:g}–5 mm/yr (likely)", f"no significant sinking (0 to −{DL:g})"]
ccmap = ListedColormap(CC); ccmap.set_over(CLEAR); ccmap.set_bad(CLEAR); cnorm = BoundaryNorm(CB, len(CC))
vext = [vb.left, vb.right, vb.bottom, vb.top]
to_v = Transformer.from_crs(4326, vcrs, always_xy=True)
fig, ax = plt.subplots(figsize=(10, 12))
ax.imshow(vel, extent=vext, interpolation="nearest", cmap=ccmap, norm=cnorm)
ax.set_title("Significant vertical ground movement, Kochi 2017-2024 (only sinking shown)")
ax.set_xticks([]); ax.set_yticks([])
gpd.read_file(f"{PKG}/vectors/kochi_risk_zones_high_conf.gpkg").to_crs(vcrs).boundary.plot(ax=ax, color="black", lw=0.7)
OFFSET = {"Ernakulam South": (-1500, 900), "Kadavanthra": (2200, 300)}
for name in ["Edakochi / Kumbalam", "Kumbalangi", "Thoppumpady / Palluruthy", "Kadavanthra", "Ernakulam South",
             "Fort Kochi", "Willingdon Island", "Vypin (south)", "Edappally", "Kakkanad (reference)"]:
    lat, lon, _ = K.PLACES[name]
    x, y = to_v.transform(lon, lat)
    ox, oy = OFFSET.get(name, (0, 0))
    ax.annotate(name.split(" (")[0], (x, y), xytext=(x + ox, y + oy), fontsize=8, ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.8),
                arrowprops=dict(arrowstyle="-", lw=0.6, color="#333333") if name in OFFSET else None)
ax.set_xlim(vext[0], vext[1]); ax.set_ylim(vext[2], vext[3])
h = [Patch(color=c, label=l) for c, l in zip(CC, CL)]
h.append(Patch(facecolor="none", edgecolor="black", label="below 10 m and sinking > 5 mm/yr"))
h.append(Patch(facecolor="white", edgecolor="#BBBBBB", label="blank: not sinking, water or not measured"))
ax.legend(handles=h, loc="upper left", bbox_to_anchor=(1.01, 1), fontsize=9)
fig.savefig(f"{REP}/fig11_significant_movement.png", dpi=200, bbox_inches="tight"); plt.close(fig)
made.append("report/fig11_significant_movement.png")

# ---------------------------------------------------------------- report: Fig 14 study area on satellite imagery
colors = ["#B2182B", "#D6604D", "#EF8A62", "#FDDBC7", "#F0F0EE"]
mcmap = ListedColormap(colors); mcmap.set_under(colors[0]); mcmap.set_over(CLEAR); mcmap.set_bad(CLEAR)
mnorm = BoundaryNorm([-15, -10, -6, -3, -1.75, 0], len(colors))
dt, w, hh = calculate_default_transform(vcrs, "EPSG:3857", vel.shape[1], vel.shape[0], *vb)
merc = np.full((hh, w), np.nan, dtype="float32")
reproject(vel.astype("float32"), merc, src_transform=vt, src_crs=vcrs, dst_transform=dt, dst_crs="EPSG:3857",
          src_nodata=np.nan, dst_nodata=np.nan, resampling=Resampling.nearest)
west, north = dt * (0, 0); east, south = dt * (w, hh)
to_m = Transformer.from_crs(4326, 3857, always_xy=True)


def scale_bar(ax, km, lat, x0, y0, color="#0E2A3B", outline="white"):
    length = km * 1000 / np.cos(np.deg2rad(lat))
    ax.plot([x0, x0 + length], [y0, y0], color=color, lw=4, solid_capstyle="butt", zorder=10,
            path_effects=[pe.withStroke(linewidth=3, foreground=outline)])
    ax.text(x0 + length / 2, y0, f"{km} km\n", ha="center", va="bottom", fontsize=11, fontweight="bold",
            color=color, path_effects=[pe.withStroke(linewidth=3, foreground=outline)], zorder=10)


def north_arrow(ax, color="#0E2A3B", outline="white"):
    ax.annotate("N", xy=(0.96, 0.96), xytext=(0.96, 0.88), xycoords="axes fraction", ha="center",
                fontsize=16, fontweight="bold", color=color, path_effects=[pe.withStroke(linewidth=3, foreground=outline)],
                arrowprops=dict(arrowstyle="-|>", color=color, lw=2.5), zorder=10)


SITES = [
    (1, 9.9640, 76.2450, "Fort Kochi & Mattancherry", "", "Old port town on a narrow sand spit; low-lying and densely built."),
    (2, 9.9490, 76.2720, "Willingdon Island", "", "Artificial island built in the 1920s-30s from material dredged for Kochi Port."),
    (3, 9.9950, 76.2530, "Vallarpadam ICTT", "", "Container terminal (2011) on reclaimed land in the backwater."),
    (4, 9.9980, 76.2160, "Puthuvype", "", "LNG terminal and port works on reclaimed coast, south end of Vypin."),
    (5, 10.0500, 76.2150, "Vypin island", "", "Narrow, crowded barrier island; coastal erosion and tidal flooding."),
    (6, 9.9820, 76.2775, "Marine Drive", "", "Waterfront built on land reclaimed from the backwater."),
    (7, 9.9660, 76.2960, "Kadavanthra / Ernakulam South / Thevara", "", "Dense, low-lying city centre with canals; monsoon waterlogging."),
    (8, 9.9250, 76.3200, "Maradu / Kundannoor", "", "Lakeshore development; Maradu towers demolished in 2020 (coastal-zone violations)."),
    (9, 10.0159, 76.3419, "Kakkanad (reference)", "ref", "Higher, firmer laterite ground (Infopark): the stable reference."),
    (10, 10.1520, 76.4019, "Cochin International Airport", "", "Built in 1999 on former paddy fields; published InSAR: mostly sinking."),
    (11, 9.8750, 76.2840, "Kumbalangi", "", "Low-lying island village with flooding (in the extended box if the data reaches it)."),
    (12, 9.8000, 76.2700, "Chellanam", "", "Coastal village with sea erosion and flooding (in the extended box if the data reaches it)."),
    (13, 9.9250, 76.2700, "Thoppumpady / Palluruthy", "", "Strongest sinking found in Part 1."),
    (14, 9.9080, 76.3040, "Edakochi / Kumbalam", "", "Backwater-edge area with strong sinking in Part 1."),
]
COLOR = {"ref": "#1b7f6b", "out": "#5C6B77"}
zones = gpd.read_file(f"{PKG}/vectors/kochi_risk_zones_all.gpkg")
aoi = gpd.GeoSeries([sbox(*K.AOI_BBOX)], crs=4326)
fig = plt.figure(figsize=(19, 15))
gs = fig.add_gridspec(1, 2, width_ratios=[2.15, 1], wspace=0.03)
ax = fig.add_subplot(gs[0]); tx = fig.add_subplot(gs[1]); tx.set_axis_off()
mx0, my0 = to_m.transform(76.185, 9.765); mx1, my1 = to_m.transform(76.44, 10.19)
ax.set_xlim(mx0, mx1); ax.set_ylim(my0, my1)
ctx.add_basemap(ax, source=ctx.providers.Esri.WorldImagery, zoom=13, attribution_size=7)
ax.imshow(merc, extent=[west, east, south, north], cmap=mcmap, norm=mnorm, alpha=0.8, interpolation="nearest", zorder=3)
zones.to_crs(3857).boundary.plot(ax=ax, color="#FFD166", lw=0.9, zorder=4)
aoi.to_crs(3857).boundary.plot(ax=ax, color="white", lw=2, linestyle="--", zorder=4)
for n, la, lo, label, kind, desc in SITES:
    x, y = to_m.transform(lo, la)
    ax.text(x, y, str(n), ha="center", va="center", fontsize=11, fontweight="bold", color="white", zorder=6,
            bbox=dict(boxstyle="circle,pad=0.35", fc=COLOR.get(kind, "#B2182B"), ec="white", lw=1.5))
sx, sy = to_m.transform(76.195, 9.775)
scale_bar(ax, 5, 9.9, sx, sy, color="white", outline="#0E2A3B")
north_arrow(ax, color="white", outline="#0E2A3B")
sm = plt.cm.ScalarMappable(cmap=mcmap, norm=mnorm); sm.set_array([])
cb = fig.colorbar(sm, ax=ax, orientation="horizontal", fraction=0.035, pad=0.02, extend="min")
cb.set_label("vertical ground movement 2017-2024 (mm/yr) · only sinking is coloured · yellow outlines = risk zones")
ax.set_axis_off()
ax.set_title("Part 2 study area: the Kochi coast, extended south", fontsize=16, fontweight="bold", loc="left")
y = 0.99
tx.text(0, y, "What is happening at each place", fontsize=14, fontweight="bold", color="#A8471F", va="top", transform=tx.transAxes)
y -= 0.045
for n, la, lo, label, kind, desc in SITES:
    tx.text(0.0, y, str(n), fontsize=10.5, fontweight="bold", color="white", va="top", ha="center", transform=tx.transAxes,
            bbox=dict(boxstyle="circle,pad=0.3", fc=COLOR.get(kind, "#B2182B"), ec="white"))
    tx.text(0.05, y, label, fontsize=11, fontweight="bold", color="#0E2A3B", va="top", transform=tx.transAxes)
    y -= 0.022
    for line in textwrap.wrap(desc, 64):
        tx.text(0.05, y, line, fontsize=10.5, color="#34495A", va="top", transform=tx.transAxes)
        y -= 0.020
    y -= 0.008
tx.text(0, max(y, 0.02), "Imagery © Esri, Maxar, Earthstar Geographics · boundary © OpenStreetMap · positions approximate",
        fontsize=8.5, color="#5C6B77", va="top", transform=tx.transAxes)
fig.savefig(f"{REP}/fig14_study_area.png", dpi=200, bbox_inches="tight"); plt.close(fig)
made.append("report/fig14_study_area.png")

# ---------------------------------------------------------------- slides: results map (focus area)
areas = gpd.read_file(f"{PKG}/vectors/kochi_areas.gpkg").to_crs(fcrs)
cz = gpd.read_file(f"{PKG}/vectors/kochi_risk_zones_confirmed.gpkg").to_crs(fcrs)


def centre(name):
    g = areas[areas["name"] == name].geometry.iloc[0].centroid
    return g.x, g.y


show = np.where((foc >= 1) & (foc <= 4) & (foc_vel < 0), foc, np.nan)     # class 5 and anything at 0 or above: blank
fig, ax = plt.subplots(figsize=(5.0, 6.3))
fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.17)
ax.set_facecolor(BLANK)
ax.imshow(show, extent=fext, cmap=ListedColormap(CC), vmin=0.5, vmax=4.5, interpolation="nearest")
cz.cx[fext[0]:fext[1], fext[2]:fext[3]].boundary.plot(ax=ax, color="#111111", lw=0.45)
labels = {"Edakochi / Kumbalam": ("Edakochi /\nKumbalam", -450, 0, "right"), "Kumbalangi": ("Kumbalangi", -450, 0, "right"),
          "Thoppumpady / Palluruthy": ("Thoppumpady /\nPalluruthy", -450, 0, "right"), "Kadavanthra": ("Kadavanthra", 450, -350, "left"),
          "Ernakulam South": ("Ernakulam\nSouth", -350, 650, "right"), "Fort Kochi": ("Fort Kochi", -450, 0, "right"),
          "Vypin (south)": ("Vypin (south)", 450, 0, "left"), "Edappally": ("Edappally", -450, 0, "right")}
for nm, (lab, dx, dy, ha) in labels.items():
    cx, cy = centre(nm)
    ax.plot(cx, cy, "o", ms=5, mfc="white", mec=NAVY, mew=1.4, zorder=5)
    ax.text(cx + dx, cy + dy, lab, fontsize=9.5, fontweight="bold", color=NAVY, path_effects=halo, ha=ha, va="center",
            linespacing=0.95, zorder=6)
ax.set_xlim(fext[0], fext[1]); ax.set_ylim(fext[2], fext[3]); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
for s in ax.spines.values():
    s.set_color("#9AA5AE")
ax.plot([fext[0] + 900, fext[0] + 3900], [fext[2] + 900] * 2, color="k", lw=3)
ax.text(fext[0] + 2400, fext[2] + 1400, "3 km", ha="center", fontsize=9, path_effects=halo)
h = [Patch(color=CC[0], label="sinking > 10 mm/yr"), Patch(color=CC[1], label="sinking 5-10 mm/yr"),
     Patch(color=CC[2], label="sinking 3-5 mm/yr"), Patch(color=CC[3], label="no significant sinking (0 to -3)"),
     Line2D([], [], color="#111111", lw=1.2, label="confirmed risk zone"),
     Patch(facecolor=BLANK, edgecolor="#AAAAAA", label="not sinking / water / not measured")]
fig.legend(handles=h, loc="lower center", ncol=2, frameon=False, fontsize=9)
fig.savefig(f"{PPT}/p_results.png", dpi=220); plt.close(fig)
made.append("ppt/p_results.png")

# ---------------------------------------------------------------- slides: year-by-year GIF and the 2024 frame
frames = []
seasons = [(2017, "2017 dry season (start)"), (2018, "2018"), (2019, "2019"), (2020, "2020"), (2021, "2021"), (2022, "2022"),
           (2023, "2023"), (2024, "2024"), (2025, "December 2024")]
for yr, lab in seasons:
    sub = season(yr)
    sub = np.where(sub == 0, -1e-6, sub)             # the start frame (all exactly 0) stays grey
    fig, ax = plt.subplots(figsize=(4.6, 6.0), dpi=110)
    fig.subplots_adjust(left=0.02, right=0.98, top=0.9, bottom=0.16)
    ax.set_facecolor(BLANK)
    ax.imshow(sub, cmap=ycmap, norm=ynorm, interpolation="nearest")
    ax.set_xticks([]); ax.set_yticks([])
    v = np.sort(sub[np.isfinite(sub)]); p10 = v[int(0.1 * (len(v) - 1))] / 10
    fig.text(0.03, 0.955, lab, fontsize=15, fontweight="bold", color=NAVY)
    fig.text(0.03, 0.915, f"fastest-sinking tenth: {p10:+.1f} cm since 2017" if yr > 2017 else "every pixel starts at zero",
             fontsize=10.5, color="#444")
    hs = [Patch(color=c, label=l) for c, l in zip(YC, ["< -6 cm", "-6 to -4", "-4 to -2", "-2 to -1", "-1 to 0"])]
    hs.append(Patch(facecolor=BLANK, edgecolor="#AAAAAA", label="not sinking"))
    fig.legend(handles=hs, loc="lower center", ncol=3, frameon=False, fontsize=8.5, title="movement since 2017 (cm)",
               title_fontsize=9, columnspacing=0.8, handlelength=1.2)
    fig.canvas.draw()
    frames.append(Image.frombuffer("RGBA", fig.canvas.get_width_height(), fig.canvas.buffer_rgba()).convert("RGB"))
    plt.close(fig)
pal = [f.quantize(colors=128, method=Image.Quantize.MEDIANCUT) for f in frames]
dur = [1600] + [1000] * (len(pal) - 2) + [2600]
pal[0].save(f"{PPT}/p_yearly.gif", save_all=True, append_images=pal[1:], duration=dur, loop=0, optimize=False)
frames[-2].save(f"{PPT}/p_yearly_2024.png")
made += ["ppt/p_yearly.gif", "ppt/p_yearly_2024.png"]

# ---------------------------------------------------------------- slides: title-slide silhouette (transparent background)
rgba = np.zeros(foc.shape + (4,), dtype=np.uint8)
for k, c in {1: (178, 24, 43, 255), 2: (214, 96, 77, 255), 3: (244, 165, 130, 255), 4: (60, 88, 110, 255)}.items():
    rgba[(foc == k) & (foc_vel < 0)] = c
Image.fromarray(rgba).resize((foc.shape[1] * 4, foc.shape[0] * 4), Image.NEAREST).save(f"{PPT}/p_title_map.png")
made.append("ppt/p_title_map.png")

print("\n".join(made))
