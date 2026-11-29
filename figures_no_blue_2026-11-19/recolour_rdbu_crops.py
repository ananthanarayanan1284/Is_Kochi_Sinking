"""No-blue versions of the two slide crops made from notebook-08 figures (p_corrections, p_interferogram).
Those maps use the continuous RdBu scale, so every map pixel's value can be read back from its colour: pixels whose colour
is on the blue half (value above 0) are set to white, and the colour bar is redrawn from its minimum to 0.
Only the given x-range of each image is touched, so other panels (amplitude, phase, coherence) stay exactly as they were.
Usage: python recolour_rdbu_crops.py <presentation/build/img> <out dir>"""
import os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from PIL import Image

SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
LUT = (plt.cm.RdBu(np.linspace(0, 1, 256))[:, :3] * 255).astype(np.float32)
SINK = ListedColormap(plt.cm.RdBu(np.linspace(0, 0.5, 128)))


def classify(px):
    """nearest RdBu index and distance for an (N,3) array of pixels, in chunks"""
    idx = np.empty(len(px), np.int16); dist = np.empty(len(px), np.float32)
    for s in range(0, len(px), 100000):
        d = np.linalg.norm(px[s:s + 100000, None, :] - LUT[None], axis=2)
        idx[s:s + 100000] = d.argmin(1); dist[s:s + 100000] = d.min(1)
    return idx, dist


def process(name, x_from, cbar_x_from, vmin, ticks, label, fmt):
    im = np.asarray(Image.open(os.path.join(SRC, name)).convert("RGB")).copy()
    H, W, _ = im.shape
    reg = im[:, x_from:cbar_x_from].reshape(-1, 3).astype(np.float32)
    idx, dist = classify(reg)
    on_scale = dist < 14
    blue = on_scale & (idx >= 129)                      # value above 0
    reg[blue] = 255
    im[:, x_from:cbar_x_from] = reg.reshape(H, cbar_x_from - x_from, 3).astype(np.uint8)
    # find the old colour bar (the strongly coloured strip right of cbar_x_from)
    cb = im[:, cbar_x_from:].reshape(-1, 3).astype(np.float32)
    ci, cd = classify(cb)
    strong = ((cd < 14) & (np.abs(ci - 127.5) > 40)).reshape(H, W - cbar_x_from)
    ys, xs = np.nonzero(strong)
    top, bot, left, right = ys.min(), ys.max(), xs.min() + cbar_x_from, xs.max() + cbar_x_from
    im[max(top - 25, 0):, cbar_x_from:] = 255           # clear the old bar, ticks and label (not the panel titles above)
    dpi = 100
    fig = plt.figure(figsize=(W / dpi, H / dpi), dpi=dpi)
    ax = fig.add_axes([0, 0, 1, 1]); ax.imshow(im); ax.set_axis_off()
    cax = fig.add_axes([left / W, 1 - (bot + 1) / H, (right - left + 1) / W, (bot - top + 1) / H])
    sm = plt.cm.ScalarMappable(cmap=SINK, norm=plt.Normalize(vmin, 0)); sm.set_array([])
    c = fig.colorbar(sm, cax=cax, ticks=ticks)
    c.ax.tick_params(labelsize=16 * W / 2000)
    c.ax.set_yticklabels([fmt(t) for t in ticks])
    if label:
        c.set_label(label, fontsize=16 * W / 2000)
    fig.savefig(os.path.join(OUT, name), dpi=dpi); plt.close(fig)
    print(f"{name}: {blue.sum():,} blue map pixels set to white; colour bar redrawn {vmin} to 0 at x {left}-{right}, y {top}-{bot}")


# corrections strip: four velocity maps (RdBu, -10..10 mm/yr) and one colour bar on the right
process("p_corrections.png", 0, 2560, -10, [-10, -7.5, -5, -2.5, 0], "vertical velocity (mm/yr)", lambda t: f"{t:.1f}")
# interferogram strip: only panel 4 (unwrapped, RdBu, about -2.5..2.5 cm) and its colour bar
process("p_interferogram.png", 2130, 2630, -2.48, [-2, -1, 0], "", lambda t: f"{t:g}")
