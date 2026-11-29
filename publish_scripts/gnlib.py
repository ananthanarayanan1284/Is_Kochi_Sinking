"""Shared helper: act as the GeoNode admin from inside the Django container. No passwords involved."""
import json, os, sys, time

sys.path.insert(0, "/usr/src/project")
import django

django.setup()

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework.test import APIClient

from geonode.resource.models import ExecutionRequest

PKG = "/tmp/kochi_pkg"
HOST = {"HTTP_HOST": "localhost"}

admin = get_user_model().objects.filter(is_superuser=True, is_active=True).order_by("pk").first()
api = APIClient()
api.force_authenticate(user=admin)


def post_file(path, **extra):
    with open(path, "rb") as f:
        up = SimpleUploadedFile(os.path.basename(path), f.read())
    data = {"base_file": up, "store_spatial_files": True, **extra}
    r = api.post("/api/v2/uploads/upload", data, format="multipart", **HOST)
    if r.status_code != 201:
        raise RuntimeError(f"{os.path.basename(path)}: HTTP {r.status_code} {getattr(r, 'data', r.content)}")
    return r.data["execution_id"]


def wait(exec_ids, timeout=600):
    """Wait for jobs; return {exec_id: ExecutionRequest}."""
    t0 = time.time()
    pending = {str(e) for e in exec_ids}
    done = {}
    while pending and time.time() - t0 < timeout:
        for e in list(pending):
            x = ExecutionRequest.objects.get(exec_id=e)
            if x.status in ("finished", "failed"):
                done[e] = x
                pending.discard(e)
        if pending:
            time.sleep(3)
    for e in pending:
        done[e] = ExecutionRequest.objects.get(exec_id=e)
    return done


def report(done):
    ok = True
    for e, x in done.items():
        print(f"  {x.name}: {x.status} {x.finished.strftime('%H:%M:%S') if x.finished else ''}")
        if x.status != "finished":
            ok = False
            print(f"    log: {str(x.log)[:600]}")
            print(f"    step: {x.step}")
    return ok
