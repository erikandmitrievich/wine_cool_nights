"""
Download ERA5 hourly 2m temperature for 3 cities and 2 periods.
"""

from config import PROCESSED, CITIES, PERIODS

import cdsapi


def main():
    PROCESSED.mkdir(parents=True, exist_ok=True)

    client = cdsapi.Client()

    for city, (lat, lon) in CITIES.items():
        for period, dates in PERIODS.items():
            target = PROCESSED / f"{city}_{period}.zip"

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
