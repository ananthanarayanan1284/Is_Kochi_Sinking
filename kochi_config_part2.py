"""Part 2 settings: dry-season network, box extended south, DeltaDTM ground heights, more named areas.

Everything not changed here is inherited from kochi_config.py (Part 1). Part 2 re-uses the Part 1 HyP3 products
(no new jobs) and writes to its own folders, so the Part 1 results stay untouched.
"""
from kochi_config import *          # noqa: F401,F403  (Part 1 settings)
import kochi_config as _P1

PART = 2
PART1_PROJECT = _P1.PROJECT_NAME    # HyP3 products of Part 1, re-used as they are

# Box extended south to include Thoppumpady, Palluruthy, Edakochi, Kumbalangi and Chellanam.
# The clip stops where the Part 1 products end if they do not reach this far.
AOI_BBOX = (76.20, 9.78, 76.43, 10.18)

# Dry season only: both dates of a pair must fall in these months (December to March, between the
# north-east monsoon and the pre-monsoon storms). Widen to (11, 12, 1, 2, 3, 4) if the network breaks apart.
DRY_MONTHS = (12, 1, 2, 3)

CLIP_DIR = DATA / "clip_p2"         # clipped copies of the dry-season pairs only
MINTPY_DIR = DATA / "mintpy_p2"
MINTPY_RUN = "dry"                  # use a new name if DRY_MONTHS is changed after a run
OUT = ROOT / "outputs_part2"
FIGS = OUT / "figures"
WEB_DATA = OUT / "web"

# Same tropospheric correction as Part 1
TROPO_METHOD = "height_correlation"

# Ground heights: DeltaDTM v1.1 (Pronk et al. 2024), CC BY 4.0, EGM2008 heights (about mean sea level).
# Only the tiles covering the box are read out of the continental archive (byte ranges, no full download).
DELTADTM_DIR = DATA / "deltadtm"
DELTADTM_ZIP_URL = ("https://data.4tu.nl/file/1da2e70f-6c4d-4b03-86bd-b53e789cc629/"
                    "672eba4c-1334-44c6-8119-8879ded25912")   # Asia.zip (17 GB, never downloaded whole)

# High-confidence risk: clearly above the ~3 mm/yr noise level seen in Part 1
HIGH_CONF_SINKING = 5.0             # mm/yr

PLACES = dict(_P1.PLACES)
PLACES.update({
    # the strongest sinking in Part 1 lay here, outside the original named circles
    "Thoppumpady / Palluruthy": (9.9250, 76.2700, 1400),
    "Edakochi / Kumbalam": (9.9080, 76.3040, 1200),
    # inside the box only after the southern extension (if the data reaches them)
    "Kumbalangi": (9.8750, 76.2840, 1300),
    "Chellanam": (9.8000, 76.2700, 1300),
})
