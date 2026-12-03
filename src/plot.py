"""Quick look: daily minimum temperature for one year, all three cities."""
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd

YEAR = 2000                                                             # change to any year 2000-2005 or 2020-2025
DATA = Path("data")
FIGURES = Path("figures")
COLORS = {"beaune": "#257de0", "bordeaux": "#f47230", "avignon": "#00b894"}


def main():
    FIGURES.mkdir(exist_ok=True)
    # read both period files, keep only the chosen year
    tmin = pd.concat(pd.read_csv(f, parse_dates=["date"]) for f in DATA.glob("tmin_*.csv"))
    tmin = tmin[tmin["date"].dt.year == YEAR]

    fig, ax = plt.subplots(figsize=(12, 5))
    for city, color in COLORS.items():
        one = tmin[tmin["city"] == city]
        ax.plot(one["date"], one["tmin_c"], color=color, linewidth=1.2, label=city.capitalize())

    ax.axhline(20, color="#555555", linestyle="--", linewidth=1)       # tropical-night line
    ax.annotate("tropical\nnight", xy=(1, 20), xycoords=("axes fraction", "data"),
                xytext=(6, 0), textcoords="offset points", va="center", color="#555555")

    ax.set_title(f"Daily minimum temperature, {YEAR}")
    ax.set_ylabel("°C")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))           # month names on the x-axis
    ax.grid(axis="y", color="#e5e5e5", linewidth=0.6)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(loc="lower center", ncol=3, frameon=False)              # summer bottom is always empty

    fig.tight_layout()
    fig.savefig(FIGURES / f"tmin_{YEAR}.png", dpi=150)
    plt.show()


if __name__ == "__main__":
    main()
