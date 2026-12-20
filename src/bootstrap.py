"""
Bootstrap 95% intervals: the assignment's change between periods and the Extra's trends.

Input:  data/processed/assignment/cool_nights.csv, data/processed/extra/cool_nights.csv,
        data/raw/harvest_dates.csv
Output: data/processed/assignment/bootstrap.csv   (city, window, delta, low, high)
        data/processed/extra/trends.csv           (city, measure, years, per_decade, low, high)

In trends.csv, "harvest" is the harvest date in days after 31 August (days per decade);
"september" and "pre_harvest" are mean Tmin (°C per decade).
"""

import numpy as np
import pandas as pd

from config import PROCESSED, PERIODS, YEARS, HARVEST

N = 10_000


def bootstrap(p1, p2, n=N, seed=0):
    """
    Return the observed change in mean and its 95% bootstrap interval.
    """

    rng = np.random.default_rng(seed)
    m1 = rng.choice(p1, size=(n, len(p1))).mean(axis=1)
    m2 = rng.choice(p2, size=(n, len(p2))).mean(axis=1)
    low, high = np.percentile(m2 - m1, [2.5, 97.5])
    return p2.mean() - p1.mean(), low, high


def slope(x, y):
    """
    Return the least-squares slope of y on x, along the last axis.
    """

    dx = x - x.mean(axis=-1, keepdims=True)
    dy = y - y.mean(axis=-1, keepdims=True)
    return (dx * dy).sum(axis=-1) / (dx ** 2).sum(axis=-1)


def trend(years, values, n=N, seed=0):
    """
    Return the straight-line trend per decade and its 95% bootstrap interval.

    Each draw picks as many (year, value) pairs as there are, at random with replacement.
    """

    x = np.asarray(years, dtype=float)
    y = np.asarray(values, dtype=float)
    rng = np.random.default_rng(seed)
    pick = rng.integers(len(x), size=(n, len(x)))
    low, high = np.percentile(slope(x[pick], y[pick]), [2.5, 97.5])
    return 10 * slope(x, y), 10 * low, 10 * high


def main():
    """
    Write the change between the assignment's periods and the trends over every year.
    """

    df = pd.read_csv(PROCESSED / "assignment" / "cool_nights.csv")
    first, last = PERIODS
    rows = []

    for (city, window), g in df.groupby(["city", "window"]):
        p1 = g.loc[g["period"] == first, "tmin_mean"].to_numpy()
        p2 = g.loc[g["period"] == last, "tmin_mean"].to_numpy()
        rows.append((city, window, *bootstrap(p1, p2)))

    out = pd.DataFrame(rows, columns=["city", "window", "delta", "low", "high"])
    out.round(2).to_csv(PROCESSED / "assignment" / "bootstrap.csv", index=False)

    df = pd.read_csv(PROCESSED / "extra" / "cool_nights.csv")
    harvest = pd.read_csv(HARVEST, parse_dates=["date"])
    harvest = harvest[harvest["year"].between(*YEARS)]
    aug31 = pd.to_datetime(harvest["year"].astype(str) + "-08-31")
    harvest["days"] = (harvest["date"] - aug31).dt.days
    rows = []

    for city, g in df.groupby("city"):
        h = harvest[harvest["city"] == city]
        measures = {"harvest": (h["year"], h["days"])}
        for window, w in g.groupby("window"):
            measures[window] = (w["year"], w["tmin_mean"])
        for measure, (x, y) in measures.items():
            rows.append((city, measure, len(x), *trend(x, y)))

    out = pd.DataFrame(rows, columns=["city", "measure", "years", "per_decade", "low", "high"])
    out.round(2).to_csv(PROCESSED / "extra" / "trends.csv", index=False)


if __name__ == "__main__":
    main()
