"""Shared settings for the Kochi subsidence project. Every notebook imports this file.

Change values here, not inside the notebooks, so all steps stay consistent.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
HYP3_DIR = DATA / "hyp3"            # downloaded and unzipped HyP3 products (clipped files go next to them)
MINTPY_DIR = DATA / "mintpy"        # MintPy working folder
OUT = ROOT / "outputs"              # GeoTIFF / GeoPackage / CSV results
FIGS = OUT / "figures"              # figures for the report and slides
WEB_DATA = OUT / "web"              # time series + velocity overlay for a web map (later)

PROJECT_NAME = "kochi_sbas"         # HyP3 job name (the quick backup run adds "_quick")

# Area of interest (lon_min, lat_min, lon_max, lat_max): Kochi city, Fort Kochi, Mattancherry,
# Willingdon Island, south Vypin, the Ernakulam mainland and Cochin International Airport.
AOI_BBOX = (76.20, 9.90, 76.43, 10.18)

START, END = "2017-01-01", "2024-12-31"
MIN_GAP_DAYS = 36        # keep about one acquisition every 36 days
N_NEIGHBOURS = 2         # pair each date with its next N dates
ANNUAL_PAIRS = True      # add ~1-year pairs (same season) to bridge the monsoon
ANNUAL_TOL_DAYS = 24     # how far from exactly 365 days an annual pair may be
LOOKS = "20x4"           # ~80 m pixels: fast and robust for a one-week project
POLARIZATION = "VV"
APPLY_WATER_MASK = True  # mask the sea and backwaters before unwrapping

# Stable reference: laterite upland at Kakkanad, east of the city, away from the shore
# (the same idea as the paper's 5 km stable circle). Check it in Notebook 2.
REF_LAT, REF_LON = 10.0159, 76.3419

SEA_LEVEL_RISE = 1.75    # mm/yr, Kochi coast (NCCR, as reported in the news) - the risk threshold
LOW_ELEVATION = 10.0     # m, "low-lying" as in Wu et al. (2022)
MIN_TEMP_COH = 0.7       # keep pixels with temporal coherence >= this
UNCERTAIN_BELOW = 2.0    # mm/yr: rates smaller than this are reported as within uncertainty

# Vertical velocity classes (mm/yr; negative = sinking)
VEL_CLASSES = [
    (-1e9, -10.0, "Fast sinking (> 10 mm/yr)"),
    (-10.0, -5.0, "Moderate sinking (5-10 mm/yr)"),
    (-5.0, -2.0, "Slow sinking (2-5 mm/yr)"),
    (-2.0, 2.0, "Stable (within +/- 2 mm/yr)"),
    (2.0, 1e9, "Rising (> 2 mm/yr)"),
]

# Named neighbourhoods for the ranking: (lat, lon, radius in metres). Approximate circles;
# replace with ward boundaries if you can get them (outputs/areas.gpkg is rebuilt from this).
PLACES = {
    "Fort Kochi": (9.9658, 76.2421, 1200),
    "Mattancherry": (9.9580, 76.2595, 900),
    "Willingdon Island": (9.9480, 76.2740, 1300),
    "Marine Drive": (9.9820, 76.2790, 900),
    "Ernakulam South": (9.9690, 76.2900, 1000),
    "Thevara": (9.9400, 76.2960, 1000),
    "Kadavanthra": (9.9660, 76.2990, 900),
    "Vyttila": (9.9667, 76.3200, 1200),
    "Palarivattom": (10.0010, 76.3060, 1000),
    "Edappally": (10.0261, 76.3086, 1200),
    "Bolgatty / Mulavukad": (9.9850, 76.2670, 800),
    "Vypin (south)": (10.0070, 76.2250, 1500),
    "Kakkanad (reference)": (10.0159, 76.3419, 1500),
}

# Validation against published work
AIRPORT = (10.1520, 76.4019)        # Cochin International Airport
AIRPORT_RADIUS_M = 1800
PUBLISHED = {
    "airport_min_mm": -21.83,       # Pooja et al. (2021), PS-InSAR, Applied Geomatics
    "airport_max_mm": 23.61,
    "kerala_coast_note": "most of the Kerala coast > 5 mm/yr (Raman & Ojha, EGU 2024 abstract)",
}

MAX_WEB_POINTS = 8000               # points written for a web map (all points stay in the GeoPackage)
