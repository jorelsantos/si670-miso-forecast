# si670-miso-forecast

Next-day hourly electricity demand forecasting for the MISO grid (Midwest and South US), with three supervised model families compared against naive baselines and MISO's own day-ahead forecast. SI 670 Applied Machine Learning, University of Michigan, Fall 2026. Author: Jor-El Santos.

## Data sources
- EIA-930 Hourly Electric Grid Monitor, balancing authority MISO: https://www.eia.gov/electricity/gridmonitor/ (bulk six-month files).
- NOAA Integrated Surface Database (Global Hourly): https://www.ncei.noaa.gov/data/global-hourly/
- Iowa Environmental Mesonet ASOS archive (fills NOAA gaps after Aug 2025): https://mesonet.agron.iastate.edu/request/download.phtml
- Details, columns, and cleaning rules: `data/notes/DATA_README.md`.

## How to run
Requires Python 3.11+ and `uv`.

```
make setup    # create .venv and install requirements.txt
make test     # data integrity tests (and later leakage and model tests)
```
More targets are added as the pipeline grows (see docs/PLAN.md section 7).

The clean tables in `data/clean/` are committed, so the pipeline runs without the raw data. To rebuild them from the public sources (about 430 MB download), run the scripts in `data/scripts/` in order (01 to 04).

## Repo map
- `data/clean/`: clean hourly table 2021 to 2025 and 2026 year to date (parquet).
- `data/scripts/`: download, clean and merge, and README/plot scripts.
- `data/notes/`: data README, gap report, stats, daily demand plot.
- `src/miso/`: library code (data loading, features, models, evaluation).
- `run/`: pipeline entry scripts.
- `tests/`: data integrity, leakage, and model tests.
- `results/`: result tables. `reports/`: figures, poster, report.
- `docs/`: plan, decisions log, locked targets.
- `LICENSE`: MIT (code only).

- Jor-El Santos reviewed the code and the results. The poster and report text are his own words.
