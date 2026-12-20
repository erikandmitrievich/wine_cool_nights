"""
Paths and study settings shared by the scripts.
"""

import os
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
FIGURES = ROOT / "figs"
HARVEST = RAW / "harvest_dates.csv"

# Warmest to coolest; plots draw the cities in this order.
CITIES = {
    # "name":   (lat,     lon),
    "avignon":  (43.95,  4.81),
    "bordeaux": (44.84, -0.58),
    "beaune":   (47.02,  4.84),
}

# "main": the periods the assignment asks for.
# "long": 20-year periods (September only: no harvest dates for 2007-2019).
# "harvest": 1981-2000 vs 2020-2025, every year has a harvest date.
# Timelines other than main write to data/processed/<timeline> and figs/<timeline>.
# Set by `just <step> <timeline>`.
TIMELINE = os.environ.get("TIMELINE", "main")

PERIODS = {
    "main": {"2000-2005": (2000, 2005), "2020-2025": (2020, 2025)},
    "long": {"1981-2000": (1981, 2000), "2006-2025": (2006, 2025)},
    "harvest": {"1981-2000": (1981, 2000), "2020-2025": (2020, 2025)},
}[TIMELINE]

if TIMELINE != "main":
    PROCESSED = PROCESSED / TIMELINE
    FIGURES = FIGURES / TIMELINE

TROPICAL = 20  # °C: a night with Tmin above this is a tropical night

# Cool Night Index classes (Tonietto & Carbonneau 2004), by mean September Tmin.
# (upper bound in °C, inclusive; class), checked in order.
COOL_NIGHT_CLASSES = [
    (12, "very cool nights"),
    (14, "cool nights"),
    (18, "temperate nights"),
    (float("inf"), "warm nights"),
]
