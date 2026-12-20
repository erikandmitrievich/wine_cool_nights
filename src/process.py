"""
Compute monthly climatology and cool-night metrics from daily Tmin.

Input:  data/processed/<timeline>/tmin_<period>.csv, data/raw/harvest_dates.csv
Output: data/processed/<timeline>/climatology.csv   (city, period, month, tropical_nights, tmin_tropical)
        data/processed/<timeline>/cool_nights.csv   (city, period, year, window, tmin_mean, kind)
"""

import pandas as pd

from config import PROCESSED, PERIODS, TROPICAL, CITIES, HARVEST


def load_tmin(period):
    """
    Return the daily Tmin of one period.
    """

    return pd.read_csv(PROCESSED / f"tmin_{period}.csv", parse_dates=["date"])


def load_harvest():
    """
    Return the day before each harvest date, with the date's kind.
    """

    h = pd.read_csv(HARVEST, parse_dates=["date"])
    h["end"] = h["date"] - pd.Timedelta(days=1)
    return h[["city", "year", "end", "kind"]]


def climatology(tmin, period, years):
    """
    Return the mean number of tropical nights per month and their mean Tmin.
    """

    df = tmin.assign(month=tmin["date"].dt.month, tropical=tmin["tmin_c"] > TROPICAL)
    df["tmin_tropical"] = df["tmin_c"].where(df["tropical"])

    clim = df.groupby(["city", "month"]).agg(
        tropical_nights=("tropical", "sum"),
        tmin_tropical=("tmin_tropical", "mean"),
    ).reset_index()

    clim["tropical_nights"] = clim["tropical_nights"] / years
    clim.insert(1, "period", period)
    return clim


def cool_nights(tmin, ends, days=30):
    """
    Return the mean Tmin over the `days` days ending on each end date.

    Input:  ends with columns city, year, end
    """

    df = tmin.merge(ends[["city", "year", "end"]], on="city")
    df = df[(df["date"] > df["end"] - pd.Timedelta(days=days)) & (df["date"] <= df["end"])]
    return df.groupby(["city", "year"])["tmin_c"].mean().reset_index(name="tmin_mean")


def main():
    """
    Write the climatology and both cool-night windows for every period.

    The pre-harvest window needs a harvest date for every city and every year
    of both periods; without that (the long timeline) only September is written.
    """

    all_years = [y for first, last in PERIODS.values() for y in range(first, last + 1)]
    harvest = load_harvest()
    harvest = harvest[harvest["year"].isin(all_years)]
    complete = len(harvest) == len(CITIES) * len(all_years)
    if not complete:
        print("harvest dates missing, pre-harvest window skipped")
    clims, cools = [], []

    for period, (first, last) in PERIODS.items():
        tmin = load_tmin(period)
        clims.append(climatology(tmin, period, last - first + 1))
        years = range(first, last + 1)

        september = pd.DataFrame(
            [(city, y, pd.Timestamp(y, 9, 30)) for city in CITIES for y in years],
            columns=["city", "year", "end"],
        )
        cools.append(cool_nights(tmin, september).assign(period=period, window="september"))

        if complete:
            ends = harvest[harvest["year"].isin(years)]
            moving = cool_nights(tmin, ends).merge(ends[["city", "year", "kind"]], on=["city", "year"])
            cools.append(moving.assign(period=period, window="pre_harvest"))

    pd.concat(clims).round(2).to_csv(PROCESSED / "climatology.csv", index=False)
    pd.concat(cools).round(2).to_csv(PROCESSED / "cool_nights.csv", index=False)


if __name__ == "__main__":
    main()
