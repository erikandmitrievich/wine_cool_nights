from pathlib import Path

import pandas as pd
from fastapi import FastAPI, HTTPException

DATA = Path("data/processed")
PERIODS = {"2000-2005": (2000, 2005), "2020-2025": (2020, 2025)}
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

app = FastAPI(title="Wine cool nights")
tropical = pd.read_csv(DATA / "tropical_nights.csv")
daily = {p: pd.read_csv(DATA / f"tmin_{p}.csv", parse_dates=["date"]) for p in PERIODS}


def cool_night_class(tmin):
    """Cool Night Index class (Tonietto & Carbonneau 2004), from mean September Tmin."""
    if tmin <= 12:
        return "very cool nights"
    if tmin <= 14:
        return "cool nights"
    if tmin <= 18:
        return "temperate nights"
    return "warm nights"


def metrics(city, period):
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
    return {"city": city.lower(), "period": period, **metrics(city, period)}


@app.get("/compare")
def compare(city: str):
    old, new = (metrics(city, p) for p in PERIODS)
    numbers = ["tropical_nights_mean", "sept_tmin_c", "sept_nights_above_15c_per_year"]
    return {
        "city": city.lower(),
        "change": {k: round(new[k] - old[k], 1) for k in numbers},
        "monthly_tmin_change_c": {m: round(new["monthly_tmin_c"][m] - old["monthly_tmin_c"][m], 1)
                                  for m in MONTHS},
        "cool_night_class": {"before": old["cool_night_class"], "after": new["cool_night_class"]},
    }
