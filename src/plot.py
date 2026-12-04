from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

FIGURES = Path("figs")
DATA = Path("data/processed")
COLORS = {"beaune": "#257de0", "bordeaux": "#f47230", "avignon": "#00b894"}


def main():
    FIGURES.mkdir(exist_ok=True)

    df = pd.read_csv(DATA / "tropical_nights.csv")
    counts = df.pivot(index="year", columns="city", values="tropical_nights")

    counts.plot.bar(color=COLORS, rot=0, ylabel="Tropical nights")
    plt.tight_layout()
    plt.savefig(FIGURES / "tropical_nights_per_year.png")
    plt.show()


if __name__ == "__main__":
    main()
