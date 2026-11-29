"""Dashboard 29, 'Watch it change year by year' legend: drop the blue 'up' rows to match the no-blue style
(only sinking is drawn). Keeps a backup of the dashboard data before the change."""
import sys, json, re
sys.path.insert(0, "/tmp/gn")
from gnlib import *
from geonode.geoapps.models import GeoApp

g = GeoApp.objects.get(pk=29)
json.dump(g.blob, open("/tmp/gn/dashboard29_before_no_blue.json", "w"), indent=1)
ROW = re.compile(r'<div style="margin:2px 0"><span[^>]*background:(#92C5DE|#4393C3)[^>]*></span>up (1-2 cm|more than 2 cm)</div>')
changed = 0


def fix(o):
    global changed
    if isinstance(o, dict):
        return {k: fix(v) for k, v in o.items()}
    if isinstance(o, list):
        return [fix(v) for v in o]
    if isinstance(o, str) and "up 1-2 cm" in o:
        n_rows = len(ROW.findall(o))
        assert n_rows == 2, n_rows
        o = ROW.sub("", o)
        assert o.count("within 1 cm (season-to-season noise)") == 1
        o = o.replace("within 1 cm (season-to-season noise)",
                      'down less than 1 cm (season-to-season noise)</div><div style="margin:2px 0;color:#666">Ground that did not sink is not drawn.')
        changed += 1
    return o


blob = fix(g.blob)
assert changed == 1, changed
r = api.patch(f"/api/v2/geoapps/{g.pk}", {"data": blob}, format="json", **HOST)
after = json.dumps(GeoApp.objects.get(pk=29).blob, ensure_ascii=False)
print("patch", r.status_code, "| blue left:", bool(re.search("#92C5DE|#4393C3|up 1-2 cm|up more than 2 cm", after)),
      "| note added:", "Ground that did not sink is not drawn." in after)
