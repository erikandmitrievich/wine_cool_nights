"""
Paths and study settings shared by the scripts.
"""

from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"  # assignment/ (parts 1-3) and extra/
FIGURES = ROOT / "figs"                  # the same two folders
HARVEST = RAW / "harvest_dates.csv"

# Warmest to coolest; plots draw the cities in this order.
CITIES = {
    # "name":   (lat,     lon),
    "avignon":  (43.95,  4.81),
    "bordeaux": (44.84, -0.58),
    "beaune":   (47.02,  4.84),
}

# Every year downloaded. The Extra looks at all of them.
YEARS = (1981, 2025)

# The two periods the assignment compares.
PERIODS = {"2000-2005": (2000, 2005), "2020-2025": (2020, 2025)}

TROPICAL = 20  # °C: a night with Tmin above this is a tropical night

# Cool Night Index classes (Tonietto & Carbonneau 2004), by mean September Tmin.
# (upper bound in °C, inclusive; class), checked in order.
COOL_NIGHT_CLASSES = [
    (12, "very cool nights"),
    (14, "cool nights"),
    (18, "temperate nights"),
    (float("inf"), "warm nights"),
]
