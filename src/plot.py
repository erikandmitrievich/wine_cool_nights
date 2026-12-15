from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
import pandas as pd

FIGURES = Path("figs")
DATA = Path("data/processed")
COLORS = {
    "avignon": "#8f78d6",   # Provence lavender
    "beaune": "#d29a12",    # Burgundy: Dijon mustard / the gold of its tiled roofs
    "bordeaux": "#a3233f",  # bordeaux, the wine red named after the city
}

INK = "#191919"      # title
INK_2 = "#666666"    # ticks, legend
GRID = "#e7e7e7"     # hairline gridlines
BASELINE = "#c2c2c2" # the zero line bars grow from
GRAY = "#a6a6a6"     # an earlier period, drawn as context
LINE = dict(linewidth=2, solid_capstyle="round", solid_joinstyle="round")

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Inter", "Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"],
    "font.size": 10,
    "text.color": INK,
    "axes.edgecolor": BASELINE,
    "xtick.color": INK_2,
    "ytick.color": INK_2,
    "savefig.dpi": 200,
    "savefig.bbox": "tight",
    "savefig.facecolor": "white",
})


def style_axes(ax, title, fontsize=13):
    """Shared look for every figure: left title, faint y-grid, only the baseline kept."""
    ax.set_title(title, loc="left", fontsize=fontsize, fontweight="bold", pad=28)
    ax.grid(axis="y", color=GRID, linewidth=1)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.tick_params(length=0, pad=6)
    ax.set_xlabel("")
    ax.set_ylabel("")


def add_legend(ax, labels):
    """One row of square swatches between the title and the plot."""
    ax.legend(labels, loc="lower left", bbox_to_anchor=(0, 1), ncols=len(labels),
              frameon=False, handlelength=1, handleheight=1, borderaxespad=0.2,
              borderpad=0, labelcolor=INK_2)


def tropical_nights_by_period(periods=((2000, 2005), (2020, 2025))):
    """One panel per period, same y-axis, so the two periods compare bar for bar."""
    df = pd.read_csv(DATA / "tropical_nights.csv")
    counts = df.pivot(index="year", columns="city", values="tropical_nights")

    fig, axes = plt.subplots(1, len(periods), figsize=(11, 4.8), sharey=True,
                             layout="constrained")
    for ax, (start, end) in zip(axes, periods):
        # reindex: a year missing from the data shows up as a visible gap
        part = counts.reindex(range(start, end + 1))
        part.plot.bar(ax=ax, color=COLORS, width=0.8, rot=0, legend=False,
                      edgecolor="white", linewidth=0.8)
        style_axes(ax, f"{start}–{end}", fontsize=11)

    add_legend(axes[0], [city.title() for city in counts.columns])
    axes[0].yaxis.set_major_locator(MaxNLocator(integer=True))
    fig.suptitle("Tropical nights per year", x=0.01, ha="left",
                 fontsize=14, fontweight="bold")
    fig.get_layout_engine().set(wspace=0.08)

    fig.savefig(FIGURES / "tropical_nights_by_period.png")
    plt.show()


def monthly_climatology(periods=((2000, 2005), (2020, 2025)), smooth_days=7):
    """Mean daily minimum temperature, one column of panels per city.

    Top row: the whole year by month. Bottom row: August-September by day,
    smoothed with a running mean of `smooth_days` days (1 = no smoothing).
    The earlier period is gray, the later one in the city's color.
    """
    def load(start, end):
        daily = pd.read_csv(DATA / f"tmin_{start}-{end}.csv", parse_dates=["date"])
        # Map every date onto one leap year (2000), so the same calendar day from
        # different years shares one x position (29 Feb included).
        daily["day"] = pd.to_datetime("2000-" + daily["date"].dt.strftime("%m-%d"))
        return daily

    def by_month(daily):
        month = daily["day"].dt.month.rename("month")
        means = daily.groupby([month, "city"])["tmin_c"].mean().unstack("city")
        return means.reindex(range(1, 13))   # rows: months 1..12, columns: cities

    def aug_sep(daily):
        means = daily.groupby(["day", "city"])["tmin_c"].mean().unstack("city")
        # smooth over the whole year first, so 1 Aug and 30 Sep get full windows
        smooth = means.rolling(smooth_days, center=True, min_periods=1).mean()
        return smooth.loc["2000-08-01":"2000-09-30"]

    (old_start, old_end), (new_start, new_end) = periods
    old, new = load(old_start, old_end), load(new_start, new_end)
    cities = sorted(new["city"].unique())

    fig = plt.figure(figsize=(12, 8.6), layout="constrained")
    top, bottom = fig.subfigures(2, 1, hspace=0.06)
    top_axes = top.subplots(1, len(cities), sharey=True)
    bottom_axes = bottom.subplots(1, len(cities), sharey=True)

    def draw(ax, old_series, new_series, city):
        x = new_series.index
        ax.plot(x, old_series, color=GRAY, **LINE)
        ax.plot(x, new_series, color=COLORS[city], **LINE)
        ax.fill_between(x, old_series, new_series, color=COLORS[city], alpha=0.12,
                        linewidth=0)
        style_axes(ax, city.title(), fontsize=11)
        ax.spines["bottom"].set_visible(False)  # 0 °C is no baseline; gridlines suffice
        ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f} °C")

    old_m, new_m = by_month(old), by_month(new)
    old_d, new_d = aug_sep(old), aug_sep(new)
    for city, ax_m, ax_d in zip(cities, top_axes, bottom_axes):
        draw(ax_m, old_m[city], new_m[city], city)
        ax_m.set_xticks(range(1, 13), "JFMAMJJASOND")
        ax_m.set_xlim(0.6, 12.4)

        draw(ax_d, old_d[city], new_d[city], city)
        # no legend in this row, so the title can sit closer than style_axes puts it
        ax_d.set_title(city.title(), loc="left", fontsize=11, fontweight="bold", pad=10)
        ax_d.xaxis.set_major_locator(mdates.DayLocator(bymonthday=[1, 15]))
        ax_d.xaxis.set_major_formatter(mdates.DateFormatter("%-d %b"))
        ax_d.set_xlim(new_d.index[0], new_d.index[-1])

    add_legend(top_axes[0], [f"{old_start}–{old_end}", f"{new_start}–{new_end}"])
    top.suptitle("Mean minimum temperature by month", x=0.01, ha="left",
                 fontsize=14, fontweight="bold")
    bottom.suptitle(f"August–September by day ({smooth_days}-day running mean)",
                    x=0.01, ha="left", fontsize=14, fontweight="bold")
    fig.get_layout_engine().set(wspace=0.06)

    fig.savefig(FIGURES / "monthly_climatology.png")
    plt.show()


def main():
    FIGURES.mkdir(exist_ok=True)

    tropical_nights_by_period()
    monthly_climatology()


if __name__ == "__main__":
    main()
