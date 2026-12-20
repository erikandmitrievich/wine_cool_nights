"""
Download hourly ERA5 2 m temperature for each city and period.

Output: data/raw/<city>_<period>.zip
"""

import cdsapi

from config import RAW, CITIES, PERIODS


def main():
    """
    Download one file per city and period, skipping files that already exist.
    """

    RAW.mkdir(parents=True, exist_ok=True)

    client = None  # created on first download, so existing files need no CDS key

    for city, (lat, lon) in CITIES.items():
        for period, (start, end) in PERIODS.items():
            # start a day early: Paris midnight is 23:00 UTC the day before
            date = f"{start - 1}-12-31/{end}-12-31"
            target = RAW / f"{city}_{period}.zip"

            if target.exists():
                print("already have", target)
                continue

            if client is None:
                client = cdsapi.Client()
            client.retrieve(
                "reanalysis-era5-single-levels-timeseries",
                {
                    "variable": ["2m_temperature"],
                    "location": {"latitude": lat, "longitude": lon},
                    "date": [date],
                    "data_format": "csv",
                },
                str(target),
            )


if __name__ == "__main__":
    main()
