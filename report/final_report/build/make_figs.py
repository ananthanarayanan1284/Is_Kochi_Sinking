"""Two new report figures from the published outputs (no reprocessing):
1. year-by-year vertical movement at 80 m in the focus area (4 dry seasons)
2. relative sea-level rise by 2050 if trends continue, per named area."""
import sqlite3, sys
import numpy as np
import tifffile
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.patches import Patch

PKG, OUT = sys.argv[1], sys.argv[2]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})

# ---- 1. year by year, focus area
def geo(path):
    t = tifffile.TiffFile(path)
    tags = t.pages[0].tags
    tie = tags["ModelTiepointTag"].value
    scale = tags["ModelPixelScaleTag"].value
    return t.pages[0].asarray(), tie[3], tie[4], scale[0]

focus, fx, fy, _ = geo(f"{PKG}/focus/kochi_focus_movement_class.tif")
fh, fw = focus.shape
full0 = tifffile.TiffFile(f"{PKG}/focus/yearly_80m/kochi_yearly_80m_2019.tif").pages[0].tags
gx, gy = full0["ModelTiepointTag"].value[3], full0["ModelTiepointTag"].value[4]
c0, r0 = int(round((fx - gx) / 80)), int(round((gy - fy) / 80))
print("focus window in full grid: rows", r0, r0 + fh, "cols", c0, c0 + fw)

bounds = [-200, -60, -40, -20, -10, 10, 20, 200]
colours = ["#67001F", "#B2182B", "#D6604D", "#F4A582", "#E6E6E3", "#92C5DE", "#4393C3"]
cmap, norm = ListedColormap(colours), BoundaryNorm(bounds, 7)
seasons = [(2019, "Dry season 2019"), (2021, "Dry season 2021"), (2022, "Dry season 2022"), (2024, "Dry season 2024")]
fig, axes = plt.subplots(1, 4, figsize=(10.5, 4.6))
for ax, (yr, title) in zip(axes, seasons):
    a = tifffile.imread(f"{PKG}/focus/yearly_80m/kochi_yearly_80m_{yr}.tif").astype(float)
    a[a == -9999] = np.nan
    sub = np.full((fh, fw), np.nan)
    rs, cs = max(r0, 0), max(c0, 0)
    re_, ce = min(r0 + fh, a.shape[0]), min(c0 + fw, a.shape[1])
    sub[rs - r0:re_ - r0, cs - c0:ce - c0] = a[rs:re_, cs:ce]
    sub[focus == 0] = np.nan
    ax.set_facecolor("#DCEAF2")
    ax.imshow(np.ma.masked_invalid(sub), cmap=cmap, norm=norm, interpolation="nearest")
    v = np.sort(sub[np.isfinite(sub)])
    ax.set_title(f"{title}\nfastest tenth {v[int(0.1 * (len(v) - 1))] / 10:.1f} cm", fontsize=10)
    ax.set_xticks([]); ax.set_yticks([])
axes[0].plot([10, 10 + 2000 / 80], [fh - 10, fh - 10], color="k", lw=3)
axes[0].text(10 + 1000 / 80, fh - 16, "2 km", ha="center", fontsize=9)
labels = ["< -60", "-60 to -40", "-40 to -20", "-20 to -10", "-10 to +10", "+10 to +20", "> +20"]
fig.legend(handles=[Patch(color=c, label=l) for c, l in zip(colours, labels)], loc="lower center", ncol=7, frameon=False,
           fontsize=9, title="Vertical movement since the 2017 dry season (mm); light blue background = water or not measured",
           title_fontsize=9)
fig.subplots_adjust(left=0.01, right=0.99, top=0.88, bottom=0.17, wspace=0.04)
fig.savefig(f"{OUT}/fig_year_by_year_80m.png", dpi=220)
plt.close(fig)

# ---- 2. if trends continue
con = sqlite3.connect(f"file:{PKG}/projection/kochi_projection_2050.gpkg?mode=ro&immutable=1", uri=True)
rows = con.execute("select name, land50_cm, sea50_cm, rslr50_cm, x_sea from kochi_projection_2050 order by rank desc").fetchall()
names = [r[0] for r in rows]
land = [-r[1] for r in rows]
sea = [r[2] for r in rows]
fig, ax = plt.subplots(figsize=(8.5, 5.2))
y = np.arange(len(rows))
ax.barh(y, sea, color="#9DB6CC", label="sea-level rise alone (1.75 mm/yr)")
ax.barh(y, land, left=sea, color="#B2182B", label="land sinking (2017-2024 median rate of the area)")
for i, r in enumerate(rows):
    ax.text(r[3] + 0.4, i, f"{r[3]:.1f} cm" + (f"  ({r[4]:.1f}x the sea)" if r[4] >= 2 else ""), va="center", fontsize=9)
ax.set_yticks(y); ax.set_yticklabels(names, fontsize=9)
ax.set_xlabel("Relative sea-level rise from 2025 to 2050 (cm)")
ax.set_xlim(0, 42)
ax.spines[["top", "right"]].set_visible(False)
ax.legend(loc="lower right", frameon=False, fontsize=9)
ax.set_title("If 2017-2024 rates continue: relative sea-level rise by 2050", fontsize=11, loc="left")
fig.tight_layout()
fig.savefig(f"{OUT}/fig_projection_2050.png", dpi=220)
print("figures written")
