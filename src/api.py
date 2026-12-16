"""
Small web API that serves night-temperature statistics per city and period.
"""

import pandas as pd
from fastapi import FastAPI, HTTPException

from config import PROCESSED, PERIODS, MONTHS


app = FastAPI(title="Wine cool nights")
tropical = pd.read_csv(PROCESSED / "tropical_nights.csv")
daily = {p: pd.read_csv(PROCESSED / f"tmin_{p}.csv", parse_dates=["date"]) for p in PERIODS}


def cool_night_class(tmin):  # TODO: rewrite this to config
    """
    Return the Cool Night Index class for a mean September Tmin in °C.

    Classes from Tonietto & Carbonneau (2004).
    """

    if tmin <= 12:
        return "very cool nights"
    if tmin <= 14:
        return "cool nights"
    if tmin <= 18:
        return "temperate nights"
    return "warm nights"


def metrics(city, period):
    """
    Return the night-temperature statistics of one city for one period.
    """

    if period not in PERIODS:
        raise HTTPException(404, f"period must be one of {list(PERIODS)}")
    city = city.lower()
    start, end = PERIODS[period]

    t = tropical[(tropical["city"] == city) & tropical["year"].between(start, end)]
    d = daily[period][daily[period]["city"] == city]
    if t.empty or d.empty:
        raise HTTPException(404, f"unknown city: {city}")

    monthly = d.groupby(d["date"].dt.month)["tmin_c"].mean()
    sept = d[d["date"].dt.month == 9]
    sept_tmin = sept["tmin_c"].mean()
    years = end - start + 1

    return {
        "tropical_nights_per_year": dict(zip(t["year"].astype(int), t["tropical_nights"].astype(int))),
        "tropical_nights_mean": round(float(t["tropical_nights"].mean()), 1),
        "monthly_tmin_c": {MONTHS[m - 1]: round(float(v), 1) for m, v in monthly.items()},
        "sept_tmin_c": round(float(sept_tmin), 1),
        "cool_night_class": cool_night_class(sept_tmin),
        "sept_nights_above_15c_per_year": round(float((sept["tmin_c"] > 15).sum()) / years, 1),
    }


@app.get("/stats")
def stats(city: str, period: str):
    """
    Return the statistics of a city for one period.
    """

    return {"city": city.lower(), "period": period, **metrics(city, period)}


@app.get("/compare")
def compare(city: str):
    """
    Return how a city's statistics changed from the first period to the second.
    """

    old, new = (metrics(city, p) for p in PERIODS)
    numbers = ["tropical_nights_mean", "sept_tmin_c", "sept_nights_above_15c_per_year"]
    return {
        "city": city.lower(),
        "change": {k: round(new[k] - old[k], 1) for k in numbers},
        "monthly_tmin_change_c": {m: round(new["monthly_tmin_c"][m] - old["monthly_tmin_c"][m], 1)
                                  for m in MONTHS},
        "cool_night_class": {"before": old["cool_night_class"], "after": new["cool_night_class"]},
    }
