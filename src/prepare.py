"""
Hourly ERA5 -> daily minimum in °C (Paris time) -> tropical nights.

Input:  data/raw/<city>_<period>.zip      (from download.py)
Output: data/processed/tmin_2000-2005.csv (date, city, tmin_c)
        data/processed/tmin_2000-2005.csv (date, city, tmin_c)
        data/tropical_nights.csv          (city, period, year, tropical_nights)
"""
import zipfile
from pathlib import Path

import pandas as pd

RAW = Path("data/raw")
OUT = Path("data/processed")
CITIES = ["beaune", "bordeaux", "avignon"]
PERIODS = {
    "2000-2005": (2000, 2005),
    "2020-2025": (2020, 2025)
}
KELVIN = 273.15


def read_raw(path):
    return pd.read_csv(path, compression="zip" if zipfile.is_zipfile(path) else None)


def daily_min(city, period, first, last):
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
    tmin = tmin.assign(year=tmin["date"].dt.year, tropical=tmin["tmin_c"] > 20)
    counts = tmin.groupby(["city", "year"])["tropical"].sum().reset_index(name="tropical_nights")
    counts.insert(1, "period", period)
    return counts


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    all_counts = []

    for period, (first, last) in PERIODS.items():
        tmin = pd.concat([daily_min(city, period, first, last) for city in CITIES])
        tmin.to_csv(OUT / f"tmin_{period}.csv", index=False, date_format="%Y-%m-%d")
        all_counts.append(tropical_nights(tmin, period))

    counts = pd.concat(all_counts)
    counts.to_csv(OUT / "tropical_nights.csv", index=False)

    print(counts.pivot(index="year", columns="city", values="tropical_nights"))


if __name__ == "__main__":
    main()
