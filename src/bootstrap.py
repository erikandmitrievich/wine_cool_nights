"""
Bootstrap 95% intervals for the P1 -> P2 change in cool-night Tmin.

Input:  data/processed/<timeline>/cool_nights.csv
Output: data/processed/<timeline>/bootstrap.csv   (city, window, delta, low, high)
"""

import numpy as np
import pandas as pd

from config import PROCESSED, PERIODS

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


def main():
    """
    Write the change and its interval for every city and window.
    """

    df = pd.read_csv(PROCESSED / "cool_nights.csv")
    first, last = (f"{a}-{b}" for a, b in PERIODS.values())
    rows = []

    for (city, window), g in df.groupby(["city", "window"]):
        p1 = g.loc[g["period"] == first, "tmin_mean"].to_numpy()
        p2 = g.loc[g["period"] == last, "tmin_mean"].to_numpy()
        rows.append((city, window, *bootstrap(p1, p2)))

    out = pd.DataFrame(rows, columns=["city", "window", "delta", "low", "high"])
    out.round(2).to_csv(PROCESSED / "bootstrap.csv", index=False)


if __name__ == "__main__":
    main()
