"""Kochi Ground Watch: local server for the dashboard and the phone report page.

Python standard library only. Two listeners share one state:
  http://127.0.0.1:8080/          the dashboard, on this laptop
  https://<wifi-ip>:8443/report   the report page, for phones on the same Wi-Fi (self-signed certificate, so GPS works)

Reports are stored in reports/reports.json (photos in reports/photos/). New reports are pushed to every open
dashboard immediately through server-sent events (/api/stream).

usage:
  python server.py                       start (Ctrl+C to stop)
  python server.py --list                list stored reports
  python server.py --remove <id>         remove one report (and its photo)
  python server.py --reports-dir <dir>   use another folder for reports (used for testing)
"""
import argparse, base64, gzip, json, math, os, queue, re, shutil, socket, ssl, subprocess, sys, threading, time, uuid, webbrowser
from array import array
from datetime import datetime, timezone
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
HTTP_PORT, HTTPS_PORT = 8080, 8443
ALLOWED_FILES = {"index.html", "report.html", "manifest.webmanifest"}           # everything else is not served
ALLOWED_DIRS = ("css/", "js/", "vendor/", "data/", "icons/")
PROBLEMS = {"crack_wall": "Crack in a building wall", "crack_floor": "Crack or sinking in a floor",
            "tilt": "Building, wall or post tilting", "door": "Door or window starts to jam",
            "crack_road": "Crack or dip in a road or compound wall", "water_rain": "Waterlogging after rain",
            "water_tide": "Flooding at high tide", "well": "Change in well water (level or salt)", "other": "Other"}
SINCE = {"lt1": "Less than 1 year", "y1_3": "1 to 3 years", "y3_5": "3 to 5 years", "gt5": "More than 5 years", "dk": "Don't know"}
SEVERITY = {"minor": "Minor", "moderate": "Moderate", "severe": "Severe"}
WORSE = {"yes": "Yes", "no": "No", "dk": "Don't know"}
BBOX = (76.15, 9.70, 76.50, 10.25)  # accept reports in and around the study area


# ------------------------------------------------------------------ satellite lookup (from data/kochi_data.js)
class Pixels:
    def __init__(self, path):
        txt = path.read_text(encoding="utf-8")
        self.meta = json.loads(re.search(r"window\.KOCHI_META = (\{.*?\});\n", txt, re.S).group(1))
        raw = gzip.decompress(base64.b64decode(re.search(r'window\.KOCHI_BIN = "([^"]+)"', txt).group(1)))
        codes = {"float32": "f", "int16": "h", "uint8": "B", "uint16": "H"}

        def get(name):
            L = self.meta["layout"][name]
            a = array(codes[L["type"]])
            a.frombytes(raw[L["offset"]:L["offset"] + L["length"] * a.itemsize])
            return a
        self.lon, self.lat = get("lon"), get("lat")
        self.vel10, self.unc10, self.cls, self.flags, self.hcm = get("vel10"), get("unc10"), get("cls"), get("flags"), get("hcm")
        self.iv, self.ia, self.ir = get("i_verdict"), get("i_area"), get("i_rslr")
        # coarse grid index for fast nearest search
        self.cell = 0.002
        self.grid = {}
        for i in range(len(self.lon)):
            self.grid.setdefault((int(self.lon[i] / self.cell), int(self.lat[i] / self.cell)), []).append(i)

    def at(self, lon, lat, max_deg=0.0015):
        cx, cy = int(lon / self.cell), int(lat / self.cell)
        best, bd = None, max_deg * max_deg
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for i in self.grid.get((cx + dx, cy + dy), ()):
                    d = (self.lon[i] - lon) ** 2 + ((self.lat[i] - lat)) ** 2
                    if d <= bd:
                        best, bd = i, d
        if best is None:
            return None
        t = self.meta["tables"]
        return {"vel": self.vel10[best] / 10, "unc": self.unc10[best] / 10, "cls": self.cls[best],
                "cls_txt": self.meta["cls_txt"][str(self.cls[best])], "verdict": t["verdict"][self.iv[best]],
                "area": t["area"][self.ia[best]], "rslr": t["rslr"][self.ir[best]],
                "zone": bool(self.flags[best] & 2), "low10": bool(self.flags[best] & 1),
                "ground_m": None if self.hcm[best] == self.meta["nodata"] else self.hcm[best] / 100,
                "dist_m": round(math.sqrt(bd) * 111000)}


# ------------------------------------------------------------------ report store + live stream
class Store:
    def __init__(self, folder):
        self.dir = Path(folder); (self.dir / "photos").mkdir(parents=True, exist_ok=True)
        self.file = self.dir / "reports.json"
        self.lock = threading.Lock()
        self.reports = json.loads(self.file.read_text(encoding="utf-8")) if self.file.exists() else []
        self.clients = []
        self.last_post = {}

    def save(self):
        tmp = self.file.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.reports, ensure_ascii=False, indent=1), encoding="utf-8")
        os.replace(tmp, self.file)

    def add(self, rep):
        with self.lock:
            self.reports.append(rep); self.save()
            for q in list(self.clients):
                q.put(rep)

    def remove(self, rid):
        with self.lock:
            keep = [r for r in self.reports if r["id"] != rid]
            if len(keep) == len(self.reports):
                return False
            for r in self.reports:
                if r["id"] == rid and r.get("photo"):
                    (self.dir / "photos" / Path(r["photo"]).name).unlink(missing_ok=True)
            self.reports = keep; self.save(); return True


def clean_text(s, n):
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", str(s or "")).strip()
    return s[:n]


def make_handler(store, pixels, info):
    class H(SimpleHTTPRequestHandler):
        def __init__(self, *a, **k):
            super().__init__(*a, directory=str(ROOT), **k)

        def log_message(self, fmt, *args):
            if "/api/" in (self.path or "") and not self.path.startswith("/api/stream"):
                sys.stderr.write("  %s %s\n" % (self.address_string(), fmt % args))

        def end_headers(self):
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            super().end_headers()

        def send_json(self, obj, code=200):
            b = json.dumps(obj, ensure_ascii=False).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(b)))
            self.end_headers(); self.wfile.write(b)

        def do_GET(self):
            p = urlparse(self.path).path
            if p in ("/", "/index.html"):
                self.path = "/index.html"
            elif p in ("/report", "/report/"):
                self.path = "/report.html"
            elif p == "/api/reports":
                return self.send_json(store.reports)
            elif p == "/api/info":
                return self.send_json(info)
            elif p == "/api/stream":
                return self.stream()
            elif p.startswith("/reports/photos/"):
                name = Path(p).name
                f = store.dir / "photos" / name
                if not re.fullmatch(r"[0-9a-f]{12}\.jpg", name) or not f.exists():
                    return self.send_error(404)
                b = f.read_bytes()
                self.send_response(200); self.send_header("Content-Type", "image/jpeg")
                self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b); return
            rel = urlparse(self.path).path.lstrip("/")
            if ".." in rel or not (rel in ALLOWED_FILES or rel.startswith(ALLOWED_DIRS)):
                return self.send_error(404)
            return super().do_GET()

        def stream(self):
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Connection", "keep-alive")
            self.end_headers()
            q = queue.Queue(); store.clients.append(q)
            try:
                self.wfile.write(b": connected\n\n"); self.wfile.flush()
                while True:
                    try:
                        rep = q.get(timeout=15)
                        self.wfile.write(("event: report\ndata: " + json.dumps(rep, ensure_ascii=False) + "\n\n").encode())
                    except queue.Empty:
                        self.wfile.write(b": ping\n\n")
                    self.wfile.flush()
            except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError, OSError):
                pass
            finally:
                if q in store.clients:
                    store.clients.remove(q)

        def do_POST(self):
            if urlparse(self.path).path != "/api/reports":
                return self.send_error(404)
            n = int(self.headers.get("Content-Length") or 0)
            if n <= 0 or n > 6_000_000:
                return self.send_json({"error": "Report too large."}, 413)
            ip = self.client_address[0]
            if time.time() - store.last_post.get(ip, 0) < 5:
                return self.send_json({"error": "Please wait a few seconds before sending another report."}, 429)
            try:
                d = json.loads(self.rfile.read(n))
                lat, lon = float(d["lat"]), float(d["lon"])
            except Exception:
                return self.send_json({"error": "Could not read the report."}, 400)
            if d.get("consent") != "yes":
                return self.send_json({"error": "Reports can only be sent if they may be shown on the map."}, 400)
            if not (BBOX[0] <= lon <= BBOX[2] and BBOX[1] <= lat <= BBOX[3]):
                return self.send_json({"error": "This location is outside the Kochi study area."}, 400)
            if d.get("problem") not in PROBLEMS or d.get("since") not in SINCE or d.get("severity") not in SEVERITY or d.get("worse") not in WORSE:
                return self.send_json({"error": "Please answer every question."}, 400)
            if d["problem"] == "other" and not clean_text(d.get("problem_other"), 200):
                return self.send_json({"error": "Please describe the problem."}, 400)
            rid = uuid.uuid4().hex[:12]
            photo = None
            if d.get("photo"):
                m = re.fullmatch(r"data:image/jpeg;base64,([A-Za-z0-9+/=]+)", d["photo"])
                b = base64.b64decode(m.group(1)) if m else b""
                if b[:3] == b"\xff\xd8\xff" and len(b) < 4_000_000:
                    (store.dir / "photos" / f"{rid}.jpg").write_bytes(b)
                    photo = f"/reports/photos/{rid}.jpg"
            rep = {"id": rid, "time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                   "lat": round(lat, 6), "lon": round(lon, 6), "accuracy_m": d.get("accuracy_m"),
                   "problem": d["problem"], "problem_label": PROBLEMS[d["problem"]],
                   "problem_other": clean_text(d.get("problem_other"), 200), "since": SINCE[d["since"]],
                   "severity": d["severity"], "worse": WORSE[d["worse"]], "notes": clean_text(d.get("notes"), 600),
                   "photo": photo, "location_source": "gps" if d.get("location_source") == "gps" else "map",
                   "satellite": pixels.at(lon, lat) if lat >= 9.86 else None, "south_of_limit": lat < 9.86}
            store.last_post[ip] = time.time()
            store.add(rep)
            print(f"  NEW REPORT {rid}: {SEVERITY[rep['severity']]} - {rep['problem_label']} at {lat:.5f}, {lon:.5f}")
            return self.send_json(rep, 201)
    return H


# ------------------------------------------------------------------ certificate + addresses
def lan_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1)); return s.getsockname()[0]   # no packet is sent
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


def find_openssl():
    for c in (shutil.which("openssl"), str(Path.home() / "miniforge3/Library/bin/openssl.exe"),
              str(Path.home() / "anaconda/Library/bin/openssl.exe"), r"C:\Program Files\Git\usr\bin\openssl.exe"):
        if c and Path(c).exists():
            return c
    return None


def ensure_cert(ip):
    d = ROOT / "certs"; d.mkdir(exist_ok=True)
    crt, key = d / "cert.pem", d / "key.pem"
    if crt.exists() and key.exists():
        return crt, key
    exe = find_openssl()
    if not exe:
        return None
    cnf = d / "openssl.cnf"   # own config: some openssl builds look for a config file that does not exist
    cnf.write_text("[req]\ndistinguished_name = dn\nx509_extensions = v3\nprompt = no\n[dn]\nCN = Kochi Ground Watch\n"
                   f"[v3]\nsubjectAltName = IP:{ip},IP:127.0.0.1,DNS:localhost\nbasicConstraints = CA:FALSE\n"
                   "keyUsage = digitalSignature, keyEncipherment\nextendedKeyUsage = serverAuth\n", encoding="ascii")
    r = subprocess.run([exe, "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-keyout", str(key), "-out", str(crt), "-days", "825",
                        "-config", str(cnf)], capture_output=True, text=True)
    if r.returncode != 0 or not crt.exists():
        print("  Could not make the HTTPS certificate; phones will use plain HTTP (tap the map to place reports).")
        print("  " + (r.stderr or "").strip().splitlines()[0] if r.stderr else "")
        return None
    return crt, key


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reports-dir", default=str(ROOT / "reports"))
    ap.add_argument("--list", action="store_true"); ap.add_argument("--remove")
    ap.add_argument("--no-https", action="store_true")
    ap.add_argument("--no-browser", action="store_true")
    ap.add_argument("--port", type=int, default=HTTP_PORT)
    a = ap.parse_args()
    store = Store(a.reports_dir)
    if a.list:
        for r in store.reports:
            print(f"{r['id']}  {r['time']}  {r['severity']:8s} {r['problem_label']}  ({r['lat']}, {r['lon']})")
        print(f"{len(store.reports)} report(s) in {store.file}"); return
    if a.remove:
        print("removed" if store.remove(a.remove) else "no report with that id"); return

    pixels = Pixels(ROOT / "data" / "kochi_data.js")
    ip = lan_ip()
    info = {"dashboard": None, "phone_url": None, "https": False}
    handler = make_handler(store, pixels, info)

    def bind(host, port):
        for p in range(port, port + 20):          # use the next free port if another program has this one
            try:
                s = ThreadingHTTPServer((host, p), handler); s.daemon_threads = True; return s, p
            except OSError:
                continue
        raise SystemExit(f"no free port near {port}")

    servers = []
    http, hp = bind("127.0.0.1", a.port)
    # 127.0.0.1, not "localhost": when GeoNode (Docker) runs it also takes localhost:8080 over IPv6, and the browser would reach it
    servers.append(http); info["dashboard"] = f"http://127.0.0.1:{hp}/"
    cert = None if a.no_https else ensure_cert(ip)
    if cert:
        https, sp = bind("0.0.0.0", a.port + 363)   # 8080 -> 8443
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); ctx.load_cert_chain(*map(str, cert))
        https.socket = ctx.wrap_socket(https.socket, server_side=True)
        servers.append(https)
        info.update(phone_url=f"https://{ip}:{sp}/report", https=True)
    else:
        lan, lp = bind("0.0.0.0", a.port + 1)
        servers.append(lan)
        info.update(phone_url=f"http://{ip}:{lp}/report")
    for s in servers:
        threading.Thread(target=s.serve_forever, daemon=True).start()
    print("Kochi Ground Watch is running.")
    print(f"  Dashboard (this laptop): {info['dashboard']}")
    print(f"  Report page (phones on the same Wi-Fi): {info['phone_url']}")
    if info["https"]:
        print("  Phones show a one-time 'not private' warning: tap Advanced -> Proceed. If Windows asks, allow Python on Private networks.")
    print(f"  Reports are saved in {store.file}")
    print("Press Ctrl+C to stop.")
    if not a.no_browser:
        webbrowser.open(info["dashboard"])
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("stopped")


if __name__ == "__main__":
    main()
