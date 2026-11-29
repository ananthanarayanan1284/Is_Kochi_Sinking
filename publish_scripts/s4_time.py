"""Stage 4: enable the time dimension on the two time layers."""
import sys

sys.path.insert(0, "/tmp/gn")
from gnlib import *
from geonode.layers.models import Dataset

for name in ("kochi_areas_time", "kochi_points_time"):
    d = Dataset.objects.get(name=name)
    print(name, "supports_time:", d.supports_time, "choices:", d.get_choices)
    pk = [c[0] for c in d.get_choices if c[1] == "obs_date"][0]
    r = api.put(f"/api/v2/datasets/{d.pk}/timeseries",
                {"has_time": True, "attribute": pk, "presentation": "LIST"}, format="json", **HOST)
    print("  PUT:", r.status_code, getattr(r, "content", b"")[:200])
    r = api.get(f"/api/v2/datasets/{d.pk}/timeseries", **HOST)
    print("  GET:", r.status_code, r.content[:300])
    d = Dataset.objects.get(pk=d.pk)
    print("  has_time:", d.has_time, "subtype:", d.subtype)
