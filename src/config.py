"""
Paths, cities, periods and plot colours shared by every script.
"""

from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
FIGURES = ROOT / "figs"

# Warmest to coolest; plots draw the cities in this order.
CITIES = {
    # "name":   (lat,     lon),
    "avignon":  (43.95,  4.81),
    "bordeaux": (44.84, -0.58),
    "beaune":   (47.02,  4.84),
}

PERIODS = {
    "2000-2005": (2000, 2005),
    "2020-2025": (2020, 2025),
}

KELVIN = 273.15
TROPICAL = 20  # °C: a night with Tmin above this is a tropical night

# Cool Night Index classes (Tonietto & Carbonneau 2004), by mean September Tmin.
# (upper bound in °C, inclusive; class), checked in order.
COOL_NIGHT_CLASSES = [
    (12, "very cool nights"),
    (14, "cool nights"),
    (18, "temperate nights"),
    (float("inf"), "warm nights"),
]

#
# PLOT
#

COLORS = {
    "avignon": "#8f78d6",   # Provence lavender
    "beaune": "#d29a12",    # Burgundy: Dijon mustard / the gold of its tiled roofs
    "bordeaux": "#a3233f",  # bordeaux, the wine red named after the city
}

INK = "#191919"      # title
INK_2 = "#666666"    # ticks, legend
GRID = "#e7e7e7"     # hairline gridlines
BASELINE = "#c2c2c2" # the zero line bars grow from
GRAY = "#a6a6a6"     # an earlier period, drawn as context
LINE = dict(linewidth=2, solid_capstyle="round", solid_joinstyle="round")


MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
