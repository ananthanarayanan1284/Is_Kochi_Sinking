"""Thumbnails for the 80 m layer and the year-by-year map."""
import sys

sys.path.insert(0, "/tmp/gn")
from gnlib import *
from geonode.layers.models import Dataset
from geonode.maps.models import Map
from geonode.thumbs.thumbnails import create_thumbnail

for obj in (Dataset.objects.get(name="kochi_focus_yearly_80m"), Map.objects.get(title="Kochi year by year - focus area 2017-2024")):
    try:
        create_thumbnail(obj, overwrite=True)
        print("thumbnail ok:", obj.title)
    except Exception as e:
        print("thumbnail failed:", obj.title, str(e)[:120])
