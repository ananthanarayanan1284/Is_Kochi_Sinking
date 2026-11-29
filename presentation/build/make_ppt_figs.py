"""Figures for the final presentation, drawn only from the published package and existing report figures (no reprocessing).
Run: python make_ppt_figs.py <geonode_package> <kochi-subsidence> <out dir>"""
import math, os, sqlite3, struct, sys
import numpy as np
import tifffile
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
from PIL import Image

PKG, PRJ, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11})
FOCUS = (76.20, 9.86, 76.33, 10.05)
NAVY, WATER, LAND = "#0E2A3B", "#DCEAF2", "#ECECE8"
CLS = ["#8E0D1F", "#D6604D", "#F4A582", "#E3E3E0", "#4393C3"]
halo = [pe.withStroke(linewidth=3, foreground="white")]


def wkb_polys(b):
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
                rings.append(np.frombuffer(b[o:o + 8 * dim * n], dtype=bo + "f8").reshape(n, dim)[:, :2]); o += 8 * dim * n
            return rings[:1], o
        if base == 6:
            n = struct.unpack(bo + "I", b[o:o + 4])[0]; o += 4
            out = []
            for _ in range(n):
                r, o = read(o); out += r
            return out, o
        raise ValueError(t)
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
    return a, (tie[3], tie[3] + w * sc[0], tie[4] - h * sc[1], tie[4])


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


def box(lo0, la0, lo1, la1, s=20):
    lo = np.r_[np.linspace(lo0, lo1, s), np.full(s, lo1), np.linspace(lo1, lo0, s), np.full(s, lo0)]
    la = np.r_[np.full(s, la0), np.linspace(la0, la1, s), np.full(s, la1), np.linspace(la1, la0, s)]
    return lo, la


full, fext = raster(f"{PKG}/rasters/kochi_movement_class.tif")
foc, cext = raster(f"{PKG}/focus/kochi_focus_movement_class.tif")
district = gpkg(f"{PKG}/vectors/ernakulam_district.gpkg", "ernakulam_district", ["name"])[0][0]
study = {r[1]: r[0][0] for r in gpkg(f"{PKG}/vectors/kochi_study_area.gpkg", "kochi_study_area", ["name"])}["Part 2 study area (final)"]
areas = {r[1]: r[0][0] for r in gpkg(f"{PKG}/vectors/kochi_areas.gpkg", "kochi_areas", ["name"])}
zones = gpkg(f"{PKG}/vectors/kochi_risk_zones_confirmed.gpkg", "kochi_risk_zones_confirmed", ["fid"])
fx0, fy0 = utm43(FOCUS[0], FOCUS[1]); fx1, fy1 = utm43(FOCUS[2], FOCUS[3])


def centre(name):
    r = areas[name]
    return utm43(r[:, 0].mean(), r[:, 1].mean())


# ---------- 1. location: district and study area
fig = plt.figure(figsize=(6.6, 5.0))
gs = fig.add_gridspec(1, 2, width_ratios=[1.25, 1], wspace=0.05, left=0.01, right=0.99, top=0.93, bottom=0.03)
ax = fig.add_subplot(gs[0]); ax.set_facecolor(WATER)
for ring in district:
    ax.fill(ring[:, 0], ring[:, 1], color="#F3EFE6", ec="#1F2D3A", lw=1.2)
ax.plot(study[:, 0], study[:, 1], color=NAVY, lw=1.5, ls=(0, (5, 3)))
lo, la = box(*FOCUS)
ax.fill(lo, la, color="#B2182B", alpha=0.3); ax.plot(lo, la, color="#B2182B", lw=1.8)
xs = np.concatenate([r[:, 0] for r in district]); ys = np.concatenate([r[:, 1] for r in district])
ax.set_xlim(xs.min() - 0.2, xs.max() + 0.03); ax.set_ylim(ys.min() - 0.05, ys.max() + 0.05)
ax.set_aspect(1 / math.cos(math.radians(10))); ax.set_xticks([]); ax.set_yticks([])
ax.text(76.06, 10.02, "Arabian\nSea", ha="center", fontsize=10, style="italic", color="#3B6E8F")
ax.text(76.72, 10.25, "Ernakulam\ndistrict", ha="center", fontsize=10.5, color="#1F2D3A", path_effects=halo)
ax.set_title("Kerala: Ernakulam district", fontsize=11.5, loc="left", fontweight="bold", color=NAVY)
ax2 = fig.add_subplot(gs[1]); ax2.set_facecolor(WATER)
ax2.imshow(np.where(full > 0, 1.0, np.nan), extent=fext, cmap=ListedColormap(["#D9D9D4"]), interpolation="nearest")
x, y = utm43(study[:, 0], study[:, 1]); ax2.plot(x, y, color=NAVY, lw=1.5, ls=(0, (5, 3)))
x, y = utm43(*box(*FOCUS)); ax2.plot(x, y, color="#B2182B", lw=2.2)
for nm, lab in [("Fort Kochi", "Fort Kochi"), ("Edappally", "Edappally"), ("Kakkanad (reference)", "Kakkanad"), ("Kumbalangi", "Kumbalangi")]:
    cx, cy = centre(nm); ax2.plot(cx, cy, "o", color=NAVY, ms=4)
    ax2.text(cx + 500, cy, lab, fontsize=9, va="center", path_effects=halo, color="#1F2D3A")
ax2.set_xlim(fext[0], fext[1]); ax2.set_ylim(fext[2], fext[3]); ax2.set_aspect("equal"); ax2.set_xticks([]); ax2.set_yticks([])
ax2.plot([fext[0] + 1200, fext[0] + 6200], [fext[2] + 1500] * 2, color="k", lw=3)
ax2.text(fext[0] + 3700, fext[2] + 2300, "5 km", ha="center", fontsize=9, path_effects=halo)
ax2.set_title("Study area, focus area in red", fontsize=11.5, loc="left", fontweight="bold", color=NAVY)
ax.set_anchor("C")
fig.savefig(f"{OUT}/p_location.png", dpi=220); plt.close(fig)

# ---------- 2. results map: focus area classes, confirmed zones, labels
fig, ax = plt.subplots(figsize=(5.0, 6.3))
fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.17)
ax.set_facecolor(WATER)
ax.imshow(np.where(foc > 0, foc.astype(float), np.nan), extent=cext, cmap=ListedColormap(CLS), vmin=0.5, vmax=5.5, interpolation="nearest")
for rings, _ in zones:
    for r in rings:
        if r[:, 0].max() < FOCUS[0] or r[:, 0].min() > FOCUS[2] or r[:, 1].max() < FOCUS[1] or r[:, 1].min() > FOCUS[3]:
            continue
        zx, zy = utm43(r[:, 0], r[:, 1]); ax.plot(zx, zy, color="#111111", lw=0.45)
# (dx, dy) in metres from the marker, and which side the text sits on
labels = {"Edakochi / Kumbalam": ("Edakochi /\nKumbalam", -450, 0, "right"), "Kumbalangi": ("Kumbalangi", -450, 0, "right"),
          "Thoppumpady / Palluruthy": ("Thoppumpady /\nPalluruthy", -450, 0, "right"), "Kadavanthra": ("Kadavanthra", 450, -350, "left"),
          "Ernakulam South": ("Ernakulam\nSouth", -350, 650, "right"), "Fort Kochi": ("Fort Kochi", -450, 0, "right"),
          "Vypin (south)": ("Vypin (south)", 450, 0, "left"), "Edappally": ("Edappally", -450, 0, "right")}
for nm, (lab, dx, dy, ha) in labels.items():
    cx, cy = centre(nm)
    ax.plot(cx, cy, "o", ms=5, mfc="white", mec=NAVY, mew=1.4, zorder=5)
    ax.text(cx + dx, cy + dy, lab, fontsize=9.5, fontweight="bold", color=NAVY, path_effects=halo, ha=ha, va="center",
            linespacing=0.95, zorder=6)
ax.set_xlim(cext[0], cext[1]); ax.set_ylim(cext[2], cext[3]); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
for s in ax.spines.values():
    s.set_color("#9AA5AE")
ax.plot([cext[0] + 900, cext[0] + 3900], [cext[2] + 900] * 2, color="k", lw=3)
ax.text(cext[0] + 2400, cext[2] + 1400, "3 km", ha="center", fontsize=9, path_effects=halo)
h = [Patch(color=CLS[0], label="sinking > 10 mm/yr"), Patch(color=CLS[1], label="sinking 5-10 mm/yr"),
     Patch(color=CLS[2], label="sinking 3-5 mm/yr"), Patch(color=CLS[3], label="no significant movement"),
     Line2D([], [], color="#111111", lw=1.2, label="confirmed risk zone")]
fig.legend(handles=h, loc="lower center", ncol=2, frameon=False, fontsize=9.5)
fig.savefig(f"{OUT}/p_results.png", dpi=220); plt.close(fig)

# ---------- 3. animated year-by-year GIF (focus area, 80 m, movement since the 2017 dry season)
fh, fw = foc.shape
c0, r0 = None, None
bounds = [-200, -60, -40, -20, -10, 10, 20, 200]
ycol = ["#67001F", "#B2182B", "#D6604D", "#F4A582", "#F0F0EE", "#92C5DE", "#4393C3"]
cmap, norm = ListedColormap(ycol), BoundaryNorm(bounds, 7)
frames = []
seasons = [(2017, "2017 dry season (start)"), (2018, "2018"), (2019, "2019"), (2020, "2020"), (2021, "2021"), (2022, "2022"),
           (2023, "2023"), (2024, "2024"), (2025, "December 2024")]
for yr, lab in seasons:
    path = f"{PKG}/focus/yearly_80m/kochi_yearly_80m_{yr}.tif"
    a, gext = raster(path)
    a = a.astype(float); a[a <= -9998] = np.nan
    c0 = int(round((cext[0] - gext[0]) / 80)); r0 = int(round((gext[3] - cext[3]) / 80))
    sub = np.full((fh, fw), np.nan)
    rs, cs = max(r0, 0), max(c0, 0); re_, ce = min(r0 + fh, a.shape[0]), min(c0 + fw, a.shape[1])
    sub[rs - r0:re_ - r0, cs - c0:ce - c0] = a[rs:re_, cs:ce]
    sub[foc == 0] = np.nan
    fig, ax = plt.subplots(figsize=(4.6, 6.0), dpi=110)
    fig.subplots_adjust(left=0.02, right=0.98, top=0.9, bottom=0.16)
    ax.set_facecolor(WATER)
    ax.imshow(np.ma.masked_invalid(sub), cmap=cmap, norm=norm, interpolation="nearest")
    ax.set_xticks([]); ax.set_yticks([])
    v = np.sort(sub[np.isfinite(sub)]); p10 = v[int(0.1 * (len(v) - 1))] / 10
    fig.text(0.03, 0.955, lab, fontsize=15, fontweight="bold", color=NAVY)
    fig.text(0.03, 0.915, f"fastest-sinking tenth: {p10:+.1f} cm since 2017" if yr > 2017 else "every pixel starts at zero",
             fontsize=10.5, color="#444")
    hs = [Patch(color=c, label=l) for c, l in zip(ycol, ["< -6 cm", "-6 to -4", "-4 to -2", "-2 to -1", "within 1 cm", "+1 to +2",
                                                       "> +2 cm"])]
    fig.legend(handles=hs, loc="lower center", ncol=4, frameon=False, fontsize=8.5, title="movement since 2017 (cm)",
               title_fontsize=9, columnspacing=0.8, handlelength=1.2)
    fig.canvas.draw()
    frames.append(Image.frombuffer("RGBA", fig.canvas.get_width_height(), fig.canvas.buffer_rgba()).convert("RGB"))
    plt.close(fig)
pal = [f.quantize(colors=128, method=Image.Quantize.MEDIANCUT) for f in frames]
dur = [1600] + [1000] * (len(pal) - 2) + [2600]
pal[0].save(f"{OUT}/p_yearly.gif", save_all=True, append_images=pal[1:], duration=dur, loop=0, optimize=False)
frames[-2].save(f"{OUT}/p_yearly_2024.png")
print("gif frames", len(pal), frames[0].size)

# ---------- 4. title-slide map silhouette (transparent background)
rgba = np.zeros(foc.shape + (4,), dtype=np.uint8)
pal_t = {1: (178, 24, 43, 255), 2: (214, 96, 77, 255), 3: (244, 165, 130, 255), 4: (60, 88, 110, 255), 5: (60, 88, 110, 255)}
for k, c in pal_t.items():
    rgba[foc == k] = c
Image.fromarray(rgba).resize((foc.shape[1] * 4, foc.shape[0] * 4), Image.NEAREST).save(f"{OUT}/p_title_map.png")

# ---------- 5. crops of existing figures and screenshots
RF = f"{PRJ}/report/package_v2/report_figures"
SS = f"{PRJ}/report/geonode_screenshots"
im = Image.open(f"{RF}/fig02_interferogram_stages.png"); im.crop((0, 150, 2790, im.size[1])).save(f"{OUT}/p_interferogram.png")
im = Image.open(f"{RF}/fig06_corrections_step_by_step.png"); im.crop((0, 255, im.size[0], im.size[1])).save(f"{OUT}/p_corrections.png")
Image.open(f"{RF}/fig01_network.png").save(f"{OUT}/p_network.png")
im = Image.open(f"{SS}/26_click_details_new_design.png"); im.crop((0, 95, im.size[0], im.size[1] - 75)).save(f"{OUT}/p_popup.png")
Image.open(f"{PRJ}/report/final_report/build/img/fig_dashboard_top.png").save(f"{OUT}/p_dashboard.png")
Image.open(f"{PRJ}/report/final_report/build/img/logo.png").save(f"{OUT}/logo.png")
for f in sorted(os.listdir(OUT)):
    print(f, Image.open(f"{OUT}/{f}").size)
