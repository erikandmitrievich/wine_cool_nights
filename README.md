# Wine cool nights

Are France's classic wine regions losing their cool nights before harvest?

**Yes.** From 1981 to 2025, nights in the 30 days before harvest warmed by 0.4–0.7 °C per decade in Beaune (Burgundy), Bordeaux and Avignon (Southern Rhône). September nights, the usual measure, barely changed. The main reason is that harvests now start earlier, so grapes finish ripening in warmer weeks. The full argument and its limits are in the [essay](docs/04_essay/essay.pdf).

![Harvest start and mean night minimum per year, 1981–2025](figs/extra/trends.png)

Project for Tools for Data Science, University of Vienna, WS 2026/27 (Temperature option).

## Run

Needs Python 3 and [just](https://github.com/casey/just).

```sh
just setup   # create .venv and install the requirements
just all     # rebuild data/processed/ and figs/
just api     # serve the API at http://127.0.0.1:8000
```

The raw data is in the repository, so no Copernicus account is needed. To download it again, delete the zips in `data/raw/` and set up a [CDS API key](https://cds.climate.copernicus.eu/how-to-api).

The API covers the assignment's two periods; interactive docs are at `/docs`.

- `/stats?city=beaune&period=2020-2025`: one city in one period
- `/compare?city=beaune`: change from 2000–2005 to 2020–2025

## Structure

| Path | Content |
|---|---|
| `src/` | pipeline scripts and API |
| `data/raw/` | hourly temperatures and harvest dates |
| `data/processed/`, `figs/` | results: `assignment/` compares 2000–2005 with 2020–2025, `extra/` covers every year 1981–2025 |
| `docs/` | assignment, plan, notes and essay |

## Data

- **Temperature:** [ERA5 hourly time series](https://doi.org/10.24381/1cf1ad76), Copernicus Climate Change Service. Contains modified Copernicus Climate Change Service information (2026).
- **Harvest dates:** [Daux et al. (2012)](https://doi.org/10.25921/2xg2-mt70) for 1981–2006, then vintage reports and other web sources. The source of each date is in `data/raw/harvest_dates.csv`.
