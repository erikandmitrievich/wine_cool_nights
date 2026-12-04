"""
Monthly climatology: mean tropical-night count and mean Tmin on tropical nights.
"""
from pathlib import Path

import pandas as pd

DATA = Path("data/processed")
PERIODS = {
    "2000-2005": (2000, 2005),
    "2020-2025": (2020, 2025),
}


def main():
    results = []

    for period, (first, last) in PERIODS.items():
        df = pd.read_csv(DATA / f"tmin_{period}.csv", parse_dates=["date"])
        df["month"] = df["date"].dt.month
        df["tropical"] = df["tmin_c"] > 20
        df["tmin_tropical"] = df["tmin_c"].where(df["tropical"])

        clim = df.groupby(["city", "month"]).agg(
            tropical_nights=("tropical", "sum"),
            tmin_tropical=("tmin_tropical", "mean"),
        ).reset_index()

        clim["tropical_nights"] = clim["tropical_nights"] / (last - first + 1)
        clim.insert(1, "period", period)
        results.append(clim)

    climatology = pd.concat(results).round(2)
    climatology.to_csv(DATA / "climatology.csv", index=False)


if __name__ == "__main__":
    main()
