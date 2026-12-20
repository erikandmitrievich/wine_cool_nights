"""
Draw the project figures.

Input:  data/processed/assignment/tropical_nights.csv
        data/processed/assignment/tmin_<period>.csv
        data/processed/assignment/cool_nights.csv
        data/processed/extra/cool_nights.csv
        data/processed/extra/trends.csv
        data/raw/harvest_dates.csv
Output: figs/assignment/tropical_nights_by_period.png
        figs/assignment/monthly_climatology.png
        figs/assignment/cool_nights_by_year.png
        figs/extra/trends.png
"""

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import pandas as pd

from config import FIGURES, PROCESSED, HARVEST, CITIES, PERIODS, YEARS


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

    df = pd.read_csv(PROCESSED / "assignment" / "tropical_nights.csv")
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
    fig.savefig(FIGURES / "assignment" / "tropical_nights_by_period.png")
    plt.close(fig)


def climatology(period, smooth_days):
    """
    Return one period's mean Tmin per month and per day of August–September.

    Every date is moved to the year 2000 (a leap year, so 29 February stays),
    and the daily means are smoothed over the whole year before August and
    September are cut out.
    """

    daily = pd.read_csv(PROCESSED / "assignment" / f"tmin_{period}.csv", parse_dates=["date"])
    day = pd.to_datetime("2000-" + daily["date"].dt.strftime("%m-%d"))

    monthly = daily.groupby([day.dt.month, "city"])["tmin_c"].mean().unstack()
    by_day = daily.groupby([day, "city"])["tmin_c"].mean().unstack()
    smooth = by_day.rolling(smooth_days, center=True, min_periods=1).mean()
    return monthly, smooth.loc["2000-08-01":"2000-09-30"]


def monthly_climatology(smooth_days=7):
    """
    Plot mean Tmin per city, the earlier period in grey and the later in colour.

    Top row: by month, with August and September shaded. Bottom row: August and
    September by day, smoothed over smooth_days days (1 means no smoothing).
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
                ax.axvspan(7.5, 9.5, color="0.94", linewidth=0, zorder=0)  # the months shown below
            else:
                ax.xaxis.set_major_locator(mdates.DayLocator(bymonthday=[1, 15]))
                ax.xaxis.set_major_formatter(mdates.DateFormatter("%-d %b"))
                ax.margins(x=0)

    top.axes[0].legend(loc="upper left", frameon=False)
    fig.savefig(FIGURES / "assignment" / "monthly_climatology.png")
    plt.close(fig)


def cool_nights_by_year():
    """
    Plot each year's mean Tmin per city for both windows, with each period's mean.

    September is drawn faded, the 30 days before harvest in full colour.
    The periods sit side by side with a small gap, so the years between them
    take no space.
    """

    df = pd.read_csv(PROCESSED / "assignment" / "cool_nights.csv")
    windows = {"pre_harvest": ("30 days before harvest", 1), "september": ("September", 0.4)}

    # x position of each year: periods one after another, two empty slots between them
    x = {}
    for gap, (first, last) in enumerate(PERIODS.values()):
        for year in range(first, last + 1):
            x[year] = len(x) + 2 * gap

    fig, axes = plt.subplots(1, len(CITIES), figsize=(12, 4.5), sharey=True, layout="constrained")
    for ax, city in zip(axes, CITIES):
        for window, (label, alpha) in windows.items():
            for first, last in PERIODS.values():
                part = df[(df["city"] == city) & (df["window"] == window)
                          & df["year"].between(first, last)]
                ax.plot(part["year"].map(x), part["tmin_mean"], "o-", color=COLORS[city],
                        alpha=alpha, linewidth=1.5, markersize=4)
                ax.hlines(part["tmin_mean"].mean(), x[first], x[last], color=COLORS[city],
                          alpha=alpha, linestyle="--", linewidth=1.5)
        ax.set_title(city.title())
        ax.set_xticks([(x[first] + x[last]) / 2 for first, last in PERIODS.values()],
                      [f"{first}–{last}" for first, last in PERIODS.values()])
        ax.set_xticks(list(x.values()), minor=True)  # one small tick per year
        ax.tick_params(axis="x", length=0)
        ax.grid(axis="y")
        ax.yaxis.set_major_formatter("{x:g} °C")

    handles = [Line2D([], [], color="0.3", marker="o", markersize=4, alpha=alpha, label=label)
               for label, alpha in windows.values()]
    handles.append(Line2D([], [], color="0.3", linestyle="--", label="period mean"))
    fig.legend(handles=handles, loc="outside upper right", ncol=len(handles), frameon=False)
    fig.suptitle("Mean minimum temperature per year", x=0.01, ha="left", fontweight="bold")
    fig.savefig(FIGURES / "assignment" / "cool_nights_by_year.png")
    plt.close(fig)


def as_date(days, _=None):
    """
    Return a number of days after 31 August as a date label, such as "15 Sep".
    """

    return (pd.Timestamp("2001-08-31") + pd.Timedelta(days=days)).strftime("%-d %b")


def per_decade(row, unit):
    """
    Return a trend from trends.csv as text, such as "+1.0 °C per decade (0.6 to 1.4)".
    """

    text = f"{row['per_decade']:+.1f} {unit} per decade ({row['low']:.1f} to {row['high']:.1f})"
    return text.replace("-", "−")


def trends():
    """
    Plot each year's harvest date and mean Tmin per city, with straight-line trends.

    Top row: harvest date. Bottom row: mean Tmin in the 30 days before harvest
    (full colour) and in September (faded). Each trend line passes through the
    mean of its points with the slope in trends.csv; the text gives that slope
    and its 95% range.
    """

    df = pd.read_csv(PROCESSED / "extra" / "cool_nights.csv")
    harvest = pd.read_csv(HARVEST, parse_dates=["date"])
    harvest = harvest[harvest["year"].between(*YEARS)]
    harvest["days"] = (harvest["date"] - pd.to_datetime(harvest["year"].astype(str) + "-08-31")).dt.days
    slopes = pd.read_csv(PROCESSED / "extra" / "trends.csv").set_index(["city", "measure"])

    fig, axes = plt.subplots(2, len(CITIES), figsize=(12, 7), sharex=True, sharey="row",
                             layout="constrained")
    for top, bottom, city in zip(axes[0], axes[1], CITIES):
        h = harvest[harvest["city"] == city]
        series = [(top, "harvest", h["year"], h["days"], 1)]
        for window, alpha in [("pre_harvest", 1), ("september", 0.4)]:
            w = df[(df["city"] == city) & (df["window"] == window)]
            series.append((bottom, window, w["year"], w["tmin_mean"], alpha))

        for ax, measure, x, y, alpha in series:
            slope = slopes.loc[(city, measure), "per_decade"] / 10
            ends = pd.Series([x.min(), x.max()])
            ax.plot(x, y, "o", color=COLORS[city], alpha=alpha, markersize=4)
            ax.plot(ends, y.mean() + slope * (ends - x.mean()), "--", color=COLORS[city],
                    alpha=alpha, linewidth=1.5)

        top.set_title(city.title())
        top.text(0.02, 0.04, per_decade(slopes.loc[(city, "harvest")], "days"),
                 transform=top.transAxes, fontsize="small")
        bottom.text(0.02, 0.96, "before harvest " + per_decade(slopes.loc[(city, "pre_harvest")], "°C")
                    + "\nSeptember " + per_decade(slopes.loc[(city, "september")], "°C"),
                    transform=bottom.transAxes, va="top", fontsize="small")
        for ax in (top, bottom):
            ax.grid(axis="y")
        top.yaxis.set_major_locator(plt.FixedLocator([-30, -16, 1, 15, 31, 45]))
        top.yaxis.set_major_formatter(as_date)
        bottom.yaxis.set_major_formatter("{x:g} °C")

    # Room for the trend text: below the dates, above the temperatures.
    low, high = axes[0, 0].get_ylim()
    axes[0, 0].set_ylim(low - 0.15 * (high - low), high)
    low, high = axes[1, 0].get_ylim()
    axes[1, 0].set_ylim(low, high + 0.25 * (high - low))

    axes[0, 0].set_ylabel("Harvest start")
    axes[1, 0].set_ylabel("Mean minimum temperature")
    handles = [
        Line2D([], [], color="0.3", marker="o", markersize=4, linestyle="", label="30 days before harvest"),
        Line2D([], [], color="0.3", marker="o", markersize=4, linestyle="", alpha=0.4, label="September"),
        Line2D([], [], color="0.3", linestyle="--", label="trend"),
    ]
    fig.legend(handles=handles, loc="outside lower center", ncol=len(handles), frameon=False)
    fig.suptitle(f"Harvest start and night minimum per year, {YEARS[0]}–{YEARS[1]}",
                 x=0.01, ha="left", fontweight="bold")
    fig.savefig(FIGURES / "extra" / "trends.png")
    plt.close(fig)


def main():
    """
    Draw and save every figure.
    """

    for part in ["assignment", "extra"]:
        (FIGURES / part).mkdir(parents=True, exist_ok=True)
    tropical_nights_by_period()
    monthly_climatology()
    cool_nights_by_year()
    trends()


if __name__ == "__main__":
    main()
