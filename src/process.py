"""
Compute the monthly climatology and the mean night minimum in September and before harvest.

Input:  data/processed/assignment/tmin_<period>.csv, data/processed/extra/tmin.csv,
        data/raw/harvest_dates.csv
Output: data/processed/assignment/climatology.csv   (city, period, month, tropical_nights, tmin_tropical)
        data/processed/assignment/cool_nights.csv   (city, year, tmin_mean, period, window, kind)
        data/processed/extra/cool_nights.csv        (city, year, tmin_mean, period, window, kind)
"""

import pandas as pd

from config import PROCESSED, PERIODS, YEARS, TROPICAL, CITIES, HARVEST


def load_tmin(path):
    """
    Return daily Tmin from a file written by prepare.py.
    """

    return pd.read_csv(path, parse_dates=["date"])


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


def windows(tmin, period, years, harvest):
    """
    Return each city's mean Tmin per year in September and in the 30 days before harvest.

    A year without a harvest date gets only September.
    """

    september = pd.DataFrame(
        [(city, y, pd.Timestamp(y, 9, 30)) for city in CITIES for y in years],
        columns=["city", "year", "end"],
    )
    ends = harvest[harvest["year"].isin(years)]
    before_harvest = cool_nights(tmin, ends).merge(ends[["city", "year", "kind"]], on=["city", "year"])

    return pd.concat([
        cool_nights(tmin, september).assign(period=period, window="september"),
        before_harvest.assign(period=period, window="pre_harvest"),
    ])


def main():
    """
    Write the climatology and both windows for the assignment's periods, and both windows for every year.
    """

    harvest = load_harvest()
    clims, cools = [], []

    for period, (first, last) in PERIODS.items():
        tmin = load_tmin(PROCESSED / "assignment" / f"tmin_{period}.csv")
        clims.append(climatology(tmin, period, last - first + 1))
        cools.append(windows(tmin, period, range(first, last + 1), harvest))

    pd.concat(clims).round(2).to_csv(PROCESSED / "assignment" / "climatology.csv", index=False)
    pd.concat(cools).round(2).to_csv(PROCESSED / "assignment" / "cool_nights.csv", index=False)

    first, last = YEARS
    tmin = load_tmin(PROCESSED / "extra" / "tmin.csv")
    every_year = windows(tmin, f"{first}-{last}", range(first, last + 1), harvest)
    every_year.round(2).to_csv(PROCESSED / "extra" / "cool_nights.csv", index=False)


if __name__ == "__main__":
    main()
