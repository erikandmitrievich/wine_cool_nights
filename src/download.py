"""
Download ERA5 hourly 2m temperature for 3 cities and 2 periods.
"""
from pathlib import Path

import cdsapi

CITIES = {
    "beaune":   (47.02,  4.84),
    "bordeaux": (44.84, -0.58),
    "avignon":  (43.95,  4.81),
}

PERIODS = {
    "2000-2005": "1999-12-31/2005-12-31",
    "2020-2025": "2019-12-31/2025-12-31",
}

OUT = Path("data/raw")


def main():
    OUT.mkdir(parents=True, exist_ok=True)

    client = cdsapi.Client()

    for city, (lat, lon) in CITIES.items():
        for period, dates in PERIODS.items():
            target = OUT / f"{city}_{period}.zip"

            if target.exists():
                print("already have", target)
                continue

            client.retrieve(
                "reanalysis-era5-single-levels-timeseries",
                {
                    "variable": ["2m_temperature"],
                    "location": {"latitude": lat, "longitude": lon},
                    "date": [dates],
                    "data_format": "csv",
                },
                str(target),
            )


if __name__ == "__main__":
    main()
