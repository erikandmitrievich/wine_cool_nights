"""
Draw the project figures.

Input:  data/processed/tropical_nights.csv
        data/processed/tmin_<period>.csv
Output: figs/tropical_nights_by_period.png
        figs/monthly_climatology.png
"""

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd

from config import FIGURES, PROCESSED, CITIES, PERIODS


COLORS = {"avignon": "#8f78d6", "bordeaux": "#a3233f", "beaune": "#d29a12"}
GREY = "#a6a6a6"

plt.rcParams.update({
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.spines.left": False,
    "axes.edgecolor": "#c2c2c2",
    "axes.axisbelow": True,
    "axes.titlelocation": "left",
    "axes.titleweight": "bold",
    "grid.color": "#e7e7e7",
    "ytick.left": False,
    "savefig.dpi": 200,
})


def tropical_nights_by_period():
    """
    Plot tropical nights per year, one panel per period on the same y-axis.
    """

    df = pd.read_csv(PROCESSED / "tropical_nights.csv")
    counts = df.pivot(index="year", columns="city", values="tropical_nights")[list(CITIES)]

    fig, axes = plt.subplots(1, len(PERIODS), figsize=(11, 4.5), sharey=True, layout="constrained")
    for ax, (first, last) in zip(axes, PERIODS.values()):
        part = counts.reindex(range(first, last + 1))  # a missing year stays a gap
        part.plot.bar(ax=ax, color=COLORS, width=0.8, rot=0, legend=False)
        ax.set_title(f"{first}–{last}")
        ax.set_xlabel("")
        ax.grid(axis="y")

    axes[0].legend([city.title() for city in CITIES], loc="upper left", frameon=False)
    fig.suptitle("Tropical nights per year", x=0.01, ha="left", fontweight="bold")
    fig.savefig(FIGURES / "tropical_nights_by_period.png")
    plt.close(fig)


def climatology(period, smooth_days):
    """
    Return one period's mean Tmin per month and per day of August–September.

    Every date is moved to the year 2000 (a leap year, so 29 February stays),
    and the daily means are smoothed over the whole year before August and
    September are cut out.
    """

    daily = pd.read_csv(PROCESSED / f"tmin_{period}.csv", parse_dates=["date"])
    day = pd.to_datetime("2000-" + daily["date"].dt.strftime("%m-%d"))

    monthly = daily.groupby([day.dt.month, "city"])["tmin_c"].mean().unstack()
    by_day = daily.groupby([day, "city"])["tmin_c"].mean().unstack()
    smooth = by_day.rolling(smooth_days, center=True, min_periods=1).mean()
    return monthly, smooth.loc["2000-08-01":"2000-09-30"]


def monthly_climatology(smooth_days=7):
    """
    Plot mean Tmin per city, the earlier period in grey and the later in colour.

    Top row: by month. Bottom row: August and September by day, smoothed over
    smooth_days days (1 means no smoothing).
    """

    old, new = PERIODS
    old_month, old_day = climatology(old, smooth_days)
    new_month, new_day = climatology(new, smooth_days)

    fig = plt.figure(figsize=(12, 8), layout="constrained")
    top, bottom = fig.subfigures(2, 1, hspace=0.05)
    top.suptitle("Mean minimum temperature by month", x=0.01, ha="left", fontweight="bold")
    bottom.suptitle(f"August–September by day ({smooth_days}-day running mean)",
                    x=0.01, ha="left", fontweight="bold")

    rows = [(top, old_month, new_month), (bottom, old_day, new_day)]
    for subfig, old_data, new_data in rows:
        for ax, city in zip(subfig.subplots(1, len(CITIES), sharey=True), CITIES):
            ax.plot(old_data[city], color=GREY, linewidth=2, label=old.replace("-", "–"))
            ax.plot(new_data[city], color=COLORS[city], linewidth=2, label=new.replace("-", "–"))
            ax.fill_between(new_data.index, old_data[city], new_data[city],
                            color=COLORS[city], alpha=0.12, linewidth=0)
            ax.set_title(city.title())
            ax.grid(axis="y")
            ax.yaxis.set_major_formatter("{x:g} °C")

            if subfig is top:
                ax.set_xticks(range(1, 13), "JFMAMJJASOND")
            else:
                ax.xaxis.set_major_locator(mdates.DayLocator(bymonthday=[1, 15]))
                ax.xaxis.set_major_formatter(mdates.DateFormatter("%-d %b"))
                ax.margins(x=0)

    top.axes[0].legend(loc="upper left", frameon=False)
    fig.savefig(FIGURES / "monthly_climatology.png")
    plt.close(fig)


def main():
    """
    Draw and save every figure.
    """

    FIGURES.mkdir(exist_ok=True)
    tropical_nights_by_period()
    monthly_climatology()


if __name__ == "__main__":
    main()
