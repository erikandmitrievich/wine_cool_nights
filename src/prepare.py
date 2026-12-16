"""
Turn hourly ERA5 temperature into daily minima and yearly tropical-night counts.

Input:  data/raw/<city>_<period>.zip
Output: data/processed/tmin_<period>.csv     (date, city, tmin_c)
        data/processed/tropical_nights.csv   (city, period, year, tropical_nights)
"""

import zipfile

import pandas as pd

from config import RAW, PROCESSED, CITIES, PERIODS, TROPICAL


KELVIN = 273.15


def read_raw(path):
    """
    Read a downloaded ERA5 file, whether it is zipped or plain CSV.
    """

    return pd.read_csv(path, compression="zip" if zipfile.is_zipfile(path) else None)


def daily_min(city, period, first, last):
    """
    Return the daily minimum temperature in °C (Paris time) for years first to last.

    Fails if any day is missing.
    """

    hourly = read_raw(RAW / f"{city}_{period}.zip")

    temp_c = hourly["t2m"] - KELVIN
    time = pd.to_datetime(hourly["valid_time"], utc=True).dt.tz_convert("Europe/Paris")
    tmin = temp_c.groupby(time.dt.date).min()

    days = pd.DataFrame({
        "date": pd.to_datetime(tmin.index),
        "city": city,
        "tmin_c": tmin.values.round(2),
    })
    days = days[days["date"].dt.year.between(first, last)]

    expected = len(pd.date_range(f"{first}-01-01", f"{last}-12-31"))
    assert len(days) == expected, f"{city} {period}: {len(days)} days, expected {expected}"

    return days


def tropical_nights(tmin, period):
    """
    Count nights per city and year with a minimum above TROPICAL °C.
    """

    tmin = tmin.assign(year=tmin["date"].dt.year, tropical=tmin["tmin_c"] > TROPICAL)
    counts = tmin.groupby(["city", "year"])["tropical"].sum().reset_index(name="tropical_nights")
    counts.insert(1, "period", period)
    return counts


def main():
    """
    Write the daily minima and the tropical-night counts for every period.
    """

    PROCESSED.mkdir(parents=True, exist_ok=True)
    all_counts = []

    for period, (first, last) in PERIODS.items():
        tmin = pd.concat([daily_min(city, period, first, last) for city in CITIES])
        tmin.to_csv(PROCESSED / f"tmin_{period}.csv", index=False, date_format="%Y-%m-%d")
        all_counts.append(tropical_nights(tmin, period))

    counts = pd.concat(all_counts)
    counts.to_csv(PROCESSED / "tropical_nights.csv", index=False)

    print(counts.pivot(index="year", columns="city", values="tropical_nights"))


if __name__ == "__main__":
    main()
