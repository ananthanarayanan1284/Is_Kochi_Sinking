"""Thumbnails for the projection layer, its map and the dashboard map change."""
import sys

sys.path.insert(0, "/tmp/gn")
from gnlib import *
from geonode.layers.models import Dataset
from geonode.maps.models import Map
from geonode.thumbs.thumbnails import create_thumbnail

for obj in (Dataset.objects.get(name="kochi_projection_2050"), Map.objects.get(title="If trends continue - Kochi 2030 and 2050")):
    try:
        create_thumbnail(obj, overwrite=True)
        print("thumbnail ok:", obj.title)
    except Exception as e:
        print("thumbnail failed:", obj.title, str(e)[:120])
