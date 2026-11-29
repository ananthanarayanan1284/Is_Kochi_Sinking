"""Satellite image check of the pixels whose DeltaDTM ground height is at or below 0 m (the blue pixels in the dashboard's
Projection view in 2025). Esri World Imagery (free with attribution) and its capture-date metadata.
Usage: python make_below_sea_imagery.py <below0.json> <outdir>"""
import io, json, math, sys, urllib.parse, urllib.request
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from PIL import Image

pts = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))
out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "student-gis-project/1.0"}


def merc(lon, lat):
    return lon * 20037508.34 / 180, math.log(math.tan((90 + lat) * math.pi / 360)) * 20037508.34 / math.pi


def get(url, params):
    req = urllib.request.Request(url + "?" + urllib.parse.urlencode(params), headers=UA)
    return urllib.request.urlopen(req, timeout=120).read()


META = None


def meta_service():
    """The newest World_Imagery_Metadata_<year>_r<nn> service (the unversioned name no longer exists)."""
    global META
    if META is None:
        names = [s["name"] for s in json.loads(get("https://metadata.maptiles.arcgis.com/arcgis/rest/services", {"f": "json"}))["services"]]
        import re
        cand = [n for n in names if re.fullmatch(r"World_Imagery_Metadata_\d{4}_r\d+", n)]
        META = max(cand, key=lambda n: (int(n.split("_")[3]), int(n.split("_r")[-1])))
    return META


def capture_date(lon, lat):
    p = {"geometry": f"{lon},{lat}", "geometryType": "esriGeometryPoint", "sr": 4326, "layers": "all", "tolerance": 1,
         "mapExtent": f"{lon - 0.01},{lat - 0.01},{lon + 0.01},{lat + 0.01}", "imageDisplay": "400,400,96",
         "returnGeometry": "false", "f": "json"}
    try:
        r = json.loads(get(f"https://metadata.maptiles.arcgis.com/arcgis/rest/services/{meta_service()}/MapServer/identify", p))
        best = None
        for x in r.get("results", []):
            a = x.get("attributes", {})
            d = a.get("SRC_DATE2") or a.get("SRC_DATE") or a.get("Date (YYYYMMDD)")
            if d:
                res = a.get("SRC_RES") or a.get("Resolution (m)")
                src = a.get("NICE_DESC") or a.get("SRC_DESC") or a.get("Source")
                if best is None:
                    best = (str(d), res, src, x.get("layerName"))
        return best or ("unknown", None, None, None)
    except Exception as e:
        return ("unknown", None, str(e)[:80], None)


def panel(name, title, sel, pad_m=450, size=1400):
    xs, ys = zip(*(merc(p["lon"], p["lat"]) for p in sel))
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    half = max(max(xs) - min(xs), max(ys) - min(ys)) / 2 + pad_m
    bbox = (cx - half, cy - half, cx + half, cy + half)
    img = Image.open(io.BytesIO(get("https://services.arcgisonline.com/arcgis/rest/services/World_Imagery/MapServer/export",
                                    {"bbox": ",".join(f"{v:.2f}" for v in bbox), "bboxSR": 3857, "imageSR": 3857,
                                     "size": f"{size},{size}", "format": "jpg", "f": "image"})))
    lon_c = cx / 20037508.34 * 180
    lat_c = math.degrees(2 * math.atan(math.exp(cy / 20037508.34 * math.pi)) - math.pi / 2)
    date = capture_date(lon_c, lat_c)
    k = 1 / math.cos(math.radians(lat_c))                      # 80 m on the ground in Web Mercator metres
    fig, ax = plt.subplots(figsize=(10, 10.6))
    ax.imshow(np.asarray(img), extent=[bbox[0], bbox[2], bbox[1], bbox[3]])
    for p, x, y in zip(sel, xs, ys):
        s = 80 * k
        ax.add_patch(Rectangle((x - s / 2, y - s / 2), s, s, fill=False, ec="#FFD400", lw=1.8))
        ax.annotate(f"{p['h']:+.1f} m", (x, y + s / 2), xytext=(0, 3), textcoords="offset points", ha="center",
                    fontsize=7.5, color="white", fontweight="bold",
                    bbox=dict(boxstyle="round,pad=0.15", fc="black", ec="none", alpha=0.55))
    sb = 500 * k; x0, y0 = bbox[0] + 0.06 * 2 * half, bbox[1] + 0.05 * 2 * half
    ax.plot([x0, x0 + sb], [y0, y0], color="white", lw=4); ax.text(x0 + sb / 2, y0 + 25 * k, "500 m", color="white", ha="center", fontweight="bold")
    ax.set_xlim(bbox[0], bbox[2]); ax.set_ylim(bbox[1], bbox[3]); ax.set_xticks([]); ax.set_yticks([])
    d_txt = f"imagery captured {date[0]}" + (f" · {date[1]} m" if date and date[1] else "") + (f" · {date[2]}" if date and date[2] else "")
    ax.set_title(title, fontsize=13, fontweight="bold", loc="left")
    fig.text(0.125, 0.07, f"Yellow squares: 80 m pixels whose DeltaDTM ground height is at or below 0 m (label = height).\n"
                          f"Esri World Imagery, {d_txt}. Source: Esri, Maxar, Earthstar Geographics.", fontsize=9)
    fig.savefig(out / f"{name}.png", dpi=170, bbox_inches="tight"); plt.close(fig)
    return {"figure": f"{name}.png", "pixels": len(sel), "centre": [round(lon_c, 5), round(lat_c, 5)],
            "imagery_date": date[0] if date else None, "imagery_source": date[2] if date else None,
            "heights_m": sorted(p["h"] for p in sel)}


kumb = [p for p in pts if p["area"] == "Kumbalangi"]
summary = {"all_pixels_at_or_below_0m": len(pts), "in_focus_area": sum(p["focus"] for p in pts)}
summary["kumbalangi"] = panel("kumbalangi_below_sea_imagery", "Kumbalangi: pixels at or below 0 m (DeltaDTM) on current satellite imagery", kumb)
rest = [p for p in pts if p["area"] != "Kumbalangi" and p["focus"]]
summary["other_focus"] = [{**p, "imagery_date": (capture_date(p["lon"], p["lat"]) or ["?"])[0]} for p in rest]
(out / "below_sea_pixels.json").write_text(json.dumps({"summary": summary, "pixels": pts}, indent=1), encoding="utf-8")
print(json.dumps(summary["kumbalangi"], indent=1))
