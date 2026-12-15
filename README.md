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
- MISO's day-ahead forecast is still more accurate than every model here. One possible reason, not tested here, is that it can use weather forecasts, while these models use prior-day observed temperature only.
- With a 48 h demand lag instead of 24 h, HistGradientBoosting scores 4.06% (`results/test_2025_strict_scores.csv`).
- Weak spots: heat-wave days and the top 5% demand hours (`results/slices_2025.csv`, `reports/figures/fig6_limits_slices.png`).
- 2025 residuals (`results/drift_facts.md`) are consistent with an upward load shift; weather and other loads are not ruled out.
- Figures: `reports/figures/` (PNG at 3600 x 2100 px and vector PDF). Tables: `reports/figures/tables.md`.

## Data sources
- EIA-930 Hourly Electric Grid Monitor, balancing authority MISO (actual demand and MISO's day-ahead demand forecast): https://www.eia.gov/electricity/gridmonitor/ (bulk six-month files).
- NOAA NCEI Integrated Surface Database, Global Hourly, for 7 US airport stations (MSP, DTW, IND, STL, LIT, MSY, DSM): https://www.ncei.noaa.gov/data/global-hourly/
- Iowa Environmental Mesonet (IEM) ASOS archive, Iowa State University: https://mesonet.agron.iastate.edu/request/download.phtml . NOAA Global Hourly ends about Aug 25, 2025 for these stations, so IEM fills the rest of 2025 and all of 2026 (mean difference where both exist: 0.04 to 0.06 F).
- Details, columns, gap report, and cleaning rules: `data/notes/DATA_README.md`.

## How to run

Tested on Python 3.12. The clean tables in `data/clean/` and all results are committed, so nothing below needs the raw downloads. `pytest.ini` adds `src` to the import path.

### Grader steps (safe, change nothing important)

```
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m pytest -q                # 47 tests, under 10 seconds
```

- `make setup` and `make test` do the same with `uv` and `make`. They are optional.
- The tests cover data integrity, leakage, metrics, models, CV folds, locked targets, and that every number in the README and the outline matches the results files.
- The tests also run from a zip of the repo without `.git`.

These steps rebuild derived files from saved results only. They give identical outputs (the PDFs differ only in their creation date, and the CV tables in a timing column). The run scripts import the package from `src`, so set `PYTHONPATH` first (Windows: `set PYTHONPATH=src`):

```
export PYTHONPATH=src
python run/10_baselines.py                          # make baselines
python run/20_cv.py --model ridge --grid default    # make cv-default (also hgb, knn); a few seconds
python run/40_drift.py                              # make drift
python run/43_drift_facts.py                        # make drift-facts
python run/42_stress2026.py                         # make stress2026 (optional, beyond the proposal)
python run/51_peak_window.py                        # make peak-window
python run/50_figures.py                            # make figures
```

- `python -m pytest` does not need `PYTHONPATH`, because `pytest.ini` sets it.
- The whole list above takes under 30 seconds.

### Steps that overwrite frozen results (do not run for grading)

The 2025 test year is frozen: models were fit on 2021 to 2024, parameters were frozen by CV, and 2025 was scored once. These commands rewrite committed result files, so run them only to audit the original work. Results are deterministic (seed 670), so a rerun should give the same files.

| Command | Overwrites |
|---|---|
| `make cv-tuned` (run/20_cv.py --grid tuned, about 90 s) | results/cv_grid_*.csv, results/oof_*.parquet |
| `make cv-summary` (run/21_cv_summary.py) | results/cv_summary.csv, results/best_params.json (the frozen parameters) |
| `make final` (run/30_final.py) | results/preds_2025.parquet. It refuses to run while that file exists. |
| `make score` (run/32_score.py) | results/test_2025_scores.csv, results/targets_check.json |
| `make strict` (run/31_strict.py) | results/preds_2025_strict.parquet, results/test_2025_strict_scores.csv. It refits HGB. |
| `make slices` (run/41_slices.py) | results/slices_2025.csv, results/slices_meta.json, results/drivers_*.csv. It refits ridge and HGB. |

### Optional

- `make poster` rebuilds the poster PPTX and converts it to PDF. It needs LibreOffice (`soffice`) and the Inter font.
- `make figures-poster` (run/52_poster_figures.py) draws the print-size poster figures.
- To rebuild the clean tables from the public sources (about 430 MB download), create `data/raw/` and run the scripts in `data/scripts/` in order (01 to 04). Script 04 also needs `pip install tabulate`. This path is not part of the tests.

## Which script makes what

| Output | Script | Location |
|---|---|---|
| Baseline scores on 2022 to 2024 | run/10_baselines.py | results/baselines_val.csv |
| CV tables and out-of-fold predictions | run/20_cv.py | results/cv_default_*.csv, cv_grid_*.csv, oof_*.parquet |
| CV summary and frozen parameters | run/21_cv_summary.py | results/cv_summary.csv, best_params.json |
| 2025 predictions (runs once) | run/30_final.py | results/preds_2025.parquet |
| 2025 scores and target check | run/32_score.py | results/test_2025_scores.csv, targets_check.json |
| 48 h lag variant | run/31_strict.py | results/preds_2025_strict.parquet, test_2025_strict_scores.csv |
| Monthly and annual drift | run/40_drift.py, run/43_drift_facts.py | results/drift_*.csv, drift_facts.md |
| Error slices and demand drivers | run/41_slices.py | results/slices_2025.csv, slices_meta.json, drivers_*.csv |
| 2026 year-to-date check | run/42_stress2026.py | results/stress_2026_scores.csv |
| Share of daily peaks in DTE's 3 to 7 PM window | run/51_peak_window.py | results/dte_peak_window.json |
| Figures 1 to 6 and result tables | run/50_figures.py | reports/figures/ (fig1 to fig6, tables.md) |
| Print-size poster figures | run/52_poster_figures.py | reports/figures/poster/ |
| Poster | reports/poster/build_poster.py | reports/poster/poster.pptx, poster.pdf |

Figure map: fig1 demand vs temperature, fig2 a summer week, fig3 MAPE by model (the chart above), fig4 monthly drift, fig5 MAPE by hour, fig6 heat-wave and peak-hour slices.

## Leakage rules

- Forecast origin is 00:00 Central on the target day. Features are demand 24 h and 168 h earlier, the previous day's demand mean and temperature statistics, and calendar fields. No same-day temperature and no MISO forecast are used as inputs.
- Tuning uses 3 expanding yearly folds on 2021 to 2024. No 2025 row is used for training or tuning. Scalers and encoders sit inside the model pipelines, so they are fit on training rows only.
- `tests/test_leakage.py` changes future data and checks that no feature changes, catches a planted leak, and checks column names and the 2025 cutoff. `docs/DECISIONS.md` has the full rules and the locked targets.
- Known small exceptions: on the November clock-change day each year, the 24 h lag for the 11 PM hour comes from midnight of the same day (5 hours in 2021 to 2025, 1 of them in the 2025 test). Short temperature gaps are filled by linear interpolation, and 21 filled gaps in 2021 to 2025 run past midnight. Neither was changed after the frozen test.
- The 48 h lag variant is a comparison of an earlier forecast time (10 AM on the day before). It also moves the daily statistics from day D-1 to D-2.

## Repo map
- `data/clean/`: clean hourly table 2021 to 2025 and 2026 year to date (parquet).
- `data/scripts/`: download, clean and merge, and data README scripts.
- `data/notes/`: data README, gap report, stats, daily demand plot.
- `src/miso/`: library code (data, features, baselines, models, CV, metrics, drift, slices, plots, poster layout and style).
- `run/`: pipeline entry scripts (called by the make targets).
- `tests/`: tests run by `make test`.
- `results/`: result tables and saved predictions.
- `reports/figures/`: report figures and tables. `reports/figures/poster/`: print-size poster figures.
- `reports/poster/`: poster (PPTX and PDF), its text, build script, and the Q&A and DTE fact sheets.
- `reports/report/`: report outline and number sheet.
- `docs/`: decisions log (`DECISIONS.md`) and locked targets.

## Code sources
- AI-assisted (Grok 4.7): figure and plot code in `src/miso/plots.py`, `run/50_figures.py` and `data/scripts/04_readme_and_plot.py`. I reviewed and edited this code and checked every figure against the result files.
- Everything else (data cleaning, features, models, evaluation, poster code and tests) is my own work.

## License
- Code: MIT, see `LICENSE`.
- Data: the MIT license does not cover the data. EIA-930 and NOAA data are US government public data. IEM states its materials are in the public domain and asks for attribution to the Iowa Environmental Mesonet of Iowa State University. Please cite EIA, NOAA NCEI, and IEM when you reuse `data/clean/`.
