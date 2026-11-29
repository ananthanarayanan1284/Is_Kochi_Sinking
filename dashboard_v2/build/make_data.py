"""Pack the published results into data files for the standalone dashboard (dashboard_v2).

Reads only geonode_package (read-only):
  pixel_info/kochi_pixel_info.gpkg          per-pixel values and the approved popup texts
  impact/extracted/kochi_height_now_m.tif   DeltaDTM ground height on the same 80 m grid (notebook 12)
  focus/yearly_80m/yearly_80m_summary.json  season labels
  vectors/*.gpkg                            areas, confirmed risk zones, district, validation sites
Writes data/kochi_data.js (packed typed arrays, gzip+base64) and data/vectors.js (GeoJSON).
Pixels south of 9.86 N are dropped (no claim is made there).

usage: python make_data.py <geonode_package> <dashboard_v2>   (needs numpy, tifffile)
"""
import base64, gzip, json, math, random, re, sqlite3, struct, sys
import numpy as np
import tifffile

PKG, OUT = sys.argv[1], sys.argv[2]
SOUTH = 9.86
FOCUS = (76.20, 9.86, 76.33, 10.05)
DL = 3.0          # detection limit, mm/yr
SEA = 1.75        # local sea-level rise, mm/yr
PIX_KM2 = 0.08 * 0.08


def utm43(lon, lat):  # same as presentation/build/make_ppt_figs.py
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


def gpkg_con(rel):
    return sqlite3.connect(f"file:{PKG}/{rel}?mode=ro&immutable=1", uri=True)


# ---------------------------------------------------------------- pixels
SEASON_COLS = ["y2018", "y2019", "y2020", "y2021", "y2022", "y2023", "y2024", "y2025"]
con = gpkg_con("pixel_info/kochi_pixel_info.gpkg")
rows = con.execute("select lat, lon, vel, unc, cum, cls, verdict, chk, low10, zone, rslr, area, note, "
                   + ", ".join(SEASON_COLS) + " from kochi_pixel_info where lat >= ? order by fid", (SOUTH,)).fetchall()
n_all = con.execute("select count(*) from kochi_pixel_info").fetchone()[0]
n = len(rows)
cls_txt = dict(con.execute("select distinct cls, cls_txt from kochi_pixel_info").fetchall())
print(f"pixels: {n_all:,} in the study area, {n:,} kept (south of {SOUTH} N dropped: {n_all - n:,})")

tables = {k: [] for k in ("verdict", "chk", "rslr", "area", "note")}
index = {k: {} for k in tables}


def tid(k, s):
    d = index[k]
    if s not in d:
        d[s] = len(tables[k]); tables[k].append(s)
    return d[s]


lat = np.array([r[0] for r in rows], "f8"); lon = np.array([r[1] for r in rows], "f8")
vel = np.array([r[2] for r in rows], "f8"); unc = np.array([r[3] for r in rows], "f8"); cum = np.array([r[4] for r in rows], "f8")
cls = np.array([r[5] for r in rows], "u1")
low10 = np.array([r[8] == "yes" for r in rows]); zone = np.array([r[9] == "yes" for r in rows])
infocus = (lon >= FOCUS[0]) & (lon <= FOCUS[2]) & (lat >= FOCUS[1]) & (lat <= FOCUS[3])
seas = np.array([[int(r[13 + j]) for j in range(8)] for r in rows], "i2")
idx = {k: np.array([tid(k, r[c]) for r in rows], "u2") for k, c in (("verdict", 6), ("chk", 7), ("rslr", 10), ("area", 11), ("note", 12))}

# independent-check number for CSV / compare (NaN when "not measured")
chkv = np.array([float(m.group(1)) if (m := re.fullmatch(r"([+-]\d+\.\d) mm/yr", r[7])) else np.nan for r in rows])

# ---------------------------------------------------------------- ground height join (same 80 m UTM grid)
tf = tifffile.TiffFile(f"{PKG}/impact/extracted/kochi_height_now_m.tif")
tags = tf.pages[0].tags
tie, sc = tags["ModelTiepointTag"].value, tags["ModelPixelScaleTag"].value
H = tf.pages[0].asarray().astype("f8")
H[H <= -9998] = np.nan
x, y = utm43(lon, lat)
fc, fr = (x - tie[3]) / sc[0], (tie[4] - y) / sc[1]
col, row = np.floor(fc).astype(int), np.floor(fr).astype(int)
frac_c, frac_r = fc - col, fr - row
print(f"grid fit: column fraction {np.median(frac_c):.2f} (0.5 = pixel centre), row fraction {np.median(frac_r):.2f}")
ok = (row >= 0) & (row < H.shape[0]) & (col >= 0) & (col < H.shape[1])
h = np.full(n, np.nan); h[ok] = H[row[ok], col[ok]]
print(f"ground height found: {np.isfinite(h).sum():,} pixels ({np.isfinite(h[infocus]).sum():,} in the focus area)")

# ---------------------------------------------------------------- check against notebook 12 (impact_2050_summary.json)
imp = json.load(open(f"{PKG}/impact/extracted/impact_2050_summary.json"))["focus_area"]
sink = np.where(vel < -DL, vel, 0.0)
mf = infocus & np.isfinite(h)
h_all = h + (sink - SEA) * 25 / 1000
mine = {"below_1m_now_km2": (mf & (h < 1)).sum() * PIX_KM2, "below_1m_2050_sea_and_land_km2": (mf & (h_all < 1)).sum() * PIX_KM2,
        "below_2m_now_km2": (mf & (h < 2)).sum() * PIX_KM2, "measured_land_km2": mf.sum() * PIX_KM2}
for k, v in mine.items():
    print(f"  check {k:34s} dashboard maths {v:7.2f}  notebook 12 {imp[k]:7.2f}")
    assert abs(v - imp[k]) <= max(0.3, 0.02 * imp[k]), f"projection maths disagrees with notebook 12 for {k}"

# ---------------------------------------------------------------- pack
NODATA = -32768
fields = [
    ("lon", lon.astype("f4")), ("lat", lat.astype("f4")),
    ("vel10", np.round(vel * 10).astype("i2")), ("unc10", np.round(unc * 10).astype("u1")), ("cum", np.round(cum).astype("i2")),
    ("chk10", np.where(np.isfinite(chkv), np.round(chkv * 10), NODATA).astype("i2")),
    ("hcm", np.where(np.isfinite(h), np.round(h * 100), NODATA).astype("i2")),
    ("cls", cls), ("flags", (low10 * 1 | zone * 2 | infocus * 4).astype("u1")),
    ("seasons", seas.T.copy()),  # season-major: 8 x n
    ("i_verdict", idx["verdict"]), ("i_chk", idx["chk"]), ("i_rslr", idx["rslr"]), ("i_area", idx["area"]), ("i_note", idx["note"]),
]
buf, layout, off = bytearray(), {}, 0
for name, arr in fields:
    pad = (-off) % 4
    buf += b"\0" * pad; off += pad
    b = np.ascontiguousarray(arr).tobytes()
    layout[name] = {"offset": off, "type": arr.dtype.name, "length": int(arr.size)}
    buf += b; off += len(b)
raw = bytes(buf)
packed = base64.b64encode(gzip.compress(raw, 9)).decode()

# round-trip check on 50 random pixels
def unpack(name):
    L = layout[name]
    return np.frombuffer(raw, dtype=L["type"], count=L["length"], offset=L["offset"])
random.seed(1)
S = unpack("seasons").reshape(8, n)
for i in random.sample(range(n), 50):
    r = rows[i]
    assert abs(unpack("vel10")[i] / 10 - r[2]) < 1e-6 and abs(unpack("unc10")[i] / 10 - r[3]) < 1e-6 and unpack("cum")[i] == round(r[4])
    assert tables["verdict"][unpack("i_verdict")[i]] == r[6] and tables["note"][unpack("i_note")[i]] == r[12]
    assert tables["area"][unpack("i_area")[i]] == r[11] and tables["rslr"][unpack("i_rslr")[i]] == r[10] and tables["chk"][unpack("i_chk")[i]] == r[7]
    assert [int(v) for v in S[:, i]] == [int(r[13 + j]) for j in range(8)]
print("round trip: 50 random pixels decode exactly to the gpkg values and texts")

ys = json.load(open(f"{PKG}/focus/yearly_80m/yearly_80m_summary.json"))["seasons"]
seasons = []
for k in sorted(ys):
    lab = "2024-25" if k == "2025" else k
    seasons.append({"key": k, "label": lab, "mid": ys[k]["mid"], "images": len(ys[k]["dates"]),
                    "focus_median_mm": ys[k]["focus_median_mm"]})

meta = {"n": n, "layout": layout, "nodata": NODATA, "tables": tables, "cls_txt": {str(k): v for k, v in cls_txt.items()},
        "seasons": seasons, "focus": FOCUS, "south_limit": SOUTH, "detection_limit": DL, "sea_mm_yr": SEA,
        "pixel_km2": PIX_KM2, "check_nb12": {k: round(float(v), 2) for k, v in mine.items()},
        "source": "geonode_package (pixel_info, impact/kochi_height_now_m, yearly_80m summary)"}
js = ("/* generated by build/make_data.py from geonode_package: do not edit */\n"
      f"window.KOCHI_META = {json.dumps(meta, ensure_ascii=False, separators=(',', ':'))};\n"
      f"window.KOCHI_BIN = \"{packed}\";\n")
open(f"{OUT}/data/kochi_data.js", "w", encoding="utf-8").write(js)
print(f"wrote data/kochi_data.js  ({len(js) / 1e6:.2f} MB; raw {len(raw) / 1e6:.2f} MB)")


# ---------------------------------------------------------------- vectors -> GeoJSON
def wkb_geom(b):
    def rd(o):
        bo = "<" if b[o] == 1 else ">"
        t = struct.unpack(bo + "I", b[o + 1:o + 5])[0]
        dim = 3 if (t // 1000) in (1, 2) else 2
        base = t % 1000; o += 5
        if base == 1:
            c = struct.unpack(bo + "d" * dim, b[o:o + 8 * dim]); return {"type": "Point", "coordinates": [round(c[0], 6), round(c[1], 6)]}, o + 8 * dim
        if base == 3:
            nr = struct.unpack(bo + "I", b[o:o + 4])[0]; o += 4; rings = []
            for _ in range(nr):
                k = struct.unpack(bo + "I", b[o:o + 4])[0]; o += 4
                a = np.frombuffer(b[o:o + 8 * dim * k], dtype=bo + "f8").reshape(k, dim)[:, :2]; o += 8 * dim * k
                rings.append(np.round(a, 6).tolist())
            return {"type": "Polygon", "coordinates": rings}, o
        if base in (4, 6):
            k = struct.unpack(bo + "I", b[o:o + 4])[0]; o += 4; parts = []
            for _ in range(k):
                g, o = rd(o); parts.append(g["coordinates"])
            return {"type": "MultiPoint" if base == 4 else "MultiPolygon", "coordinates": parts}, o
        raise ValueError(f"geometry type {t}")
    return rd(0)[0]


def layer(rel, table, cols, keep=lambda p, g: True):
    c = gpkg_con(rel)
    feats = []
    for r in c.execute(f"select geom, {', '.join(chr(34) + k + chr(34) for k in cols)} from '{table}'"):
        g = r[0]; env = {0: 0, 1: 32, 2: 48, 3: 48, 4: 64}[(g[3] >> 1) & 7]
        geom = wkb_geom(g[8 + env:]); props = dict(zip(cols, r[1:]))
        if keep(props, geom):
            feats.append({"type": "Feature", "properties": props, "geometry": geom})
    return {"type": "FeatureCollection", "features": feats}


def centroid_lat(g):
    pts = []
    def walk(c):
        if isinstance(c[0], (int, float)): pts.append(c)
        else:
            for cc in c: walk(cc)
    walk(g["coordinates"])
    return sum(p[1] for p in pts) / len(pts)


V = {
    "areas": layer("vectors/kochi_areas.gpkg", "kochi_areas", ["rank", "name", "med_mm", "cum_end"],
                   lambda p, g: centroid_lat(g) >= SOUTH),
    "zones": layer("vectors/kochi_risk_zones_confirmed.gpkg", "kochi_risk_zones_confirmed", ["zone_id", "area_km2", "med_mm", "ground_m"],
                   lambda p, g: centroid_lat(g) >= SOUTH),
    "district": layer("vectors/ernakulam_district.gpkg", "ernakulam_district", ["name"]),
    "validation": layer("vectors/kochi_validation_sites.gpkg", "kochi_validation_sites", ["name", "check", "result"],
                        lambda p, g: centroid_lat(g) >= SOUTH),
}
f0, f1 = FOCUS[:2], FOCUS[2:]
V["focus"] = {"type": "FeatureCollection", "features": [{"type": "Feature", "properties": {"name": "Focus area"}, "geometry": {
    "type": "Polygon", "coordinates": [[[f0[0], f0[1]], [f1[0], f0[1]], [f1[0], f1[1]], [f0[0], f1[1]], [f0[0], f0[1]]]]}}]}
V["shown"] = {"type": "FeatureCollection", "features": [{"type": "Feature", "properties": {"name": "Area shown"}, "geometry": {
    "type": "Polygon", "coordinates": [[[float(lon.min()) - 0.0004, SOUTH], [float(lon.max()) + 0.0004, SOUTH],
                                         [float(lon.max()) + 0.0004, float(lat.max()) + 0.0004], [float(lon.min()) - 0.0004, float(lat.max()) + 0.0004],
                                         [float(lon.min()) - 0.0004, SOUTH]]]}}]}
vj = ("/* generated by build/make_data.py from geonode_package: do not edit */\n"
      f"window.KOCHI_VECTORS = {json.dumps(V, ensure_ascii=False, separators=(',', ':'))};\n")
open(f"{OUT}/data/vectors.js", "w", encoding="utf-8").write(vj)
print(f"wrote data/vectors.js  ({len(vj) / 1e6:.2f} MB): " + ", ".join(f"{k} {len(v['features'])}" for k, v in V.items()))
