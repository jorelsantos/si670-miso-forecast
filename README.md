# si670-miso-forecast

Next-day hourly electricity demand forecasting for the MISO grid (Midwest and South US). Three supervised model families (ridge, gradient boosting, k-NN) are compared against two naive baselines and against MISO's own day-ahead forecast. SI 670 Applied Machine Learning, University of Michigan, Fall 2026. Author: Jor-El Santos.

![2025 MAPE by method](reports/figures/fig3_mape_by_model.png)

## Results

2025 test year (frozen: trained on 2021 to 2024, hyperparameters frozen by time-based CV, scored once), 8,691 hours. Source: `results/test_2025_scores.csv`.

| Method | id | MAE (MW) | MAPE (%) |
|---|---|---|---|
| Same hour last week (naive) | `baseline_168` | 5,805 | 7.47 |
| Same hour yesterday (naive) | `baseline_24` | 3,167 | 4.16 |
| Ridge | `ridge` | 2,327 | 3.01 |
| HistGradientBoosting | `hgb` | 2,094 | 2.64 |
| k-NN | `knn` | 2,359 | 2.97 |
| MISO day-ahead forecast (EIA-930) | `eia_df` | 1,790 | 2.38 |

- All success targets locked before the test are met (`results/targets_check.json`): S1 (at most 3.864%), S1+ (at most 3.434%), S2 (within 1 point of EIA, at most 3.382%).
- MISO's day-ahead forecast is still more accurate than every model here. It uses weather forecasts; these models use prior-day observed temperature only.
- With a 48 h demand lag instead of 24 h, HistGradientBoosting scores 4.06% (`results/test_2025_strict_scores.csv`).
- Weak spots: heat-wave days and the top 5% demand hours (`results/slices_2025.csv`, `reports/figures/fig6_limits_slices.png`).
- 2025 residuals (`results/drift_facts.md`) are consistent with an upward load shift; weather and other loads are not ruled out.
- Figures: `reports/figures/` (PNG at 3600 x 2100 px and vector PDF). Tables: `reports/figures/tables.md`.

## Data sources
- EIA-930 Hourly Electric Grid Monitor, balancing authority MISO (actual demand and MISO's day-ahead demand forecast): https://www.eia.gov/electricity/gridmonitor/ (bulk six-month files).
- NOAA NCEI Integrated Surface Database, Global Hourly, for 7 US airport stations (MSP, DTW, IND, STL, LIT, MSY, DSM): https://www.ncei.noaa.gov/data/global-hourly/
- Iowa Environmental Mesonet (IEM) ASOS archive, Iowa State University: https://mesonet.agron.iastate.edu/request/download.phtml . NOAA Global Hourly ends about Aug 25, 2025 for these stations, so IEM fills the rest of 2025 and all of 2026 (mean difference where both exist: 0.04 to 0.06 F).
- Details, columns, gap report, and cleaning rules: `data/notes/DATA_README.md`.

## How to reproduce
Requires Python 3.11+, `uv`, and `make`. The clean tables in `data/clean/` and all results are committed, so every step below runs without the raw downloads.

```
make setup        # create .venv and install requirements.txt (pinned)
make test         # data integrity, leakage, metrics, model, CV, hygiene, and number-check tests
make baselines    # naive baselines on validation years 2022 to 2024
make cv-default   # time-based CV with default parameters (3 expanding yearly folds)
make cv-tuned     # small grids per model (the slowest step)
make cv-summary   # CV table and frozen parameters (results/best_params.json)
make score        # score the saved 2025 predictions and check the locked targets
make strict       # 48 h lag variant (origin 10 AM the day before)
make drift        # monthly residual drift with bootstrap intervals
make drift-facts  # annual and overnight residuals, results/drift_facts.md
make slices       # error slices and demand drivers
make stress2026   # optional: frozen models on 2026 year to date (beyond the proposal)
make figures      # poster and report figures and tables
make peak-window  # share of 2025 MISO daily peaks in DTE's 3 to 7 PM window
```

- `make final` fits on 2021 to 2024 and predicts 2025. It refuses to run because `results/preds_2025.parquet` exists: the frozen test runs once.
- To rebuild the clean tables from the public sources (about 430 MB download), run the scripts in `data/scripts/` in order (01 to 04).

## Repo map
- `data/clean/`: clean hourly table 2021 to 2025 and 2026 year to date (parquet).
- `data/scripts/`: download, clean and merge, and README/plot scripts.
- `data/notes/`: data README, gap report, stats, daily demand plot.
- `src/miso/`: library code (data, features, baselines, models, CV, metrics, drift, slices, plots).
- `run/`: pipeline entry scripts (called by the make targets).
- `tests/`: tests run by `make test`.
- `results/`: result tables and saved predictions.
- `reports/figures/`: figures and tables. `reports/poster/`: poster outline and DTE fact sheet.
- `docs/`: plan, decisions log (`DECISIONS.md`), locked targets.

- Jor-El Santos reviewed the code and the results. The poster and report text are his own words.

## License
- Code: MIT, see `LICENSE`.
- Data: the MIT license does not cover the data. EIA-930 and NOAA data are US government public data. IEM states its materials are in the public domain and asks for attribution to the Iowa Environmental Mesonet of Iowa State University. Please cite EIA, NOAA NCEI, and IEM when you reuse `data/clean/`.
