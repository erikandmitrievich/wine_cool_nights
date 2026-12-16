"""
Compute the monthly climatology of tropical nights for each city and period.

Input:  data/processed/tmin_<period>.csv
Output: data/processed/climatology.csv   (city, period, month, tropical_nights, tmin_tropical)
"""

import pandas as pd

from config import PROCESSED, PERIODS, TROPICAL


def main():
    """
    Write the mean number of tropical nights per month and their mean Tmin.
    """

    results = []

    for period, (first, last) in PERIODS.items():
        df = pd.read_csv(PROCESSED / f"tmin_{period}.csv", parse_dates=["date"])
        df["month"] = df["date"].dt.month
        df["tropical"] = df["tmin_c"] > TROPICAL
        df["tmin_tropical"] = df["tmin_c"].where(df["tropical"])

        clim = df.groupby(["city", "month"]).agg(
            tropical_nights=("tropical", "sum"),
            tmin_tropical=("tmin_tropical", "mean"),
        ).reset_index()

        clim["tropical_nights"] = clim["tropical_nights"] / (last - first + 1)
        clim.insert(1, "period", period)
        results.append(clim)

    climatology = pd.concat(results).round(2)
    climatology.to_csv(PROCESSED / "climatology.csv", index=False)


if __name__ == "__main__":
    main()
