"""
Turn hourly ERA5 temperature into daily minima and yearly tropical-night counts.

Input:  data/raw/<city>.zip
Output: data/processed/extra/tmin.csv                     (date, city, tmin_c), every year
        data/processed/assignment/tmin_<period>.csv       (date, city, tmin_c)
        data/processed/assignment/tropical_nights.csv     (city, period, year, tropical_nights)
"""

import pandas as pd

from config import RAW, PROCESSED, CITIES, YEARS, PERIODS, TROPICAL


KELVIN = 273.15


def daily_min(city):
    """
    Return one city's daily minimum temperature in °C (Paris time) for every year.

    Fails if any day is missing.
    """

    first, last = YEARS
    hourly = pd.read_csv(RAW / f"{city}.zip")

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
    assert len(days) == expected, f"{city}: {len(days)} days, expected {expected}"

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
    Write the daily minima for every year and for each period, and the tropical-night counts.
    """

    for part in ["assignment", "extra"]:
        (PROCESSED / part).mkdir(parents=True, exist_ok=True)

    tmin = pd.concat([daily_min(city) for city in CITIES])
    tmin.to_csv(PROCESSED / "extra" / "tmin.csv", index=False, date_format="%Y-%m-%d")

    all_counts = []
    for period, (first, last) in PERIODS.items():
        part = tmin[tmin["date"].dt.year.between(first, last)]
        part.to_csv(PROCESSED / "assignment" / f"tmin_{period}.csv", index=False, date_format="%Y-%m-%d")
        all_counts.append(tropical_nights(part, period))

    counts = pd.concat(all_counts)
    counts.to_csv(PROCESSED / "assignment" / "tropical_nights.csv", index=False)

    print(counts.pivot(index="year", columns="city", values="tropical_nights"))


if __name__ == "__main__":
    main()
