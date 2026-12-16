from pathlib import Path


RAW = Path("data/raw")
PROCESSED = Path("data/processed")

CITIES = {
    # "name":   (lat,     lon),
    "beaune":   (47.02,  4.84),
    "bordeaux": (44.84, -0.58),
    "avignon":  (43.95,  4.81),
}

PERIODS = {
    "2000-2005": (2000, 2005),
    "2020-2025": (2020, 2025),
}

KELVIN = 273.15
