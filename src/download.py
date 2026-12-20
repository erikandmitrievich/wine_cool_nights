"""
Download hourly ERA5 2 m temperature for each city, for every year of the study.

Output: data/raw/<city>.zip
"""

import cdsapi

from config import RAW, CITIES, YEARS


def main():
    """
    Download one file per city, skipping files that already exist.
    """

    RAW.mkdir(parents=True, exist_ok=True)

    client = None  # created on first download, so existing files need no CDS key
    first, last = YEARS
    # start a day early: Paris midnight is 23:00 UTC the day before
    date = f"{first - 1}-12-31/{last}-12-31"

    for city, (lat, lon) in CITIES.items():
        target = RAW / f"{city}.zip"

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
