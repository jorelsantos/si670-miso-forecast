# Decisions log

Defaults from plan v3 (docs/PLAN.md section 6). Status "default" until changed; any change is logged here with a date.

| ID | Decision | Status |
|---|---|---|
| D1 | Forecast origin = 00:00 Central of the target day (end of day D-1). Lags of 24 h and 168 h are known for every hour of day D. Strict variant: origin 10:00 Central on D-1, lags of 48 h and 168 h only. | default |
| D2 | Target = `demand_mw`. Rows are dropped from training and scoring if the target is NaN, `eia_demand_imputed_flag` is 1, or any feature is NaN. Lags use the filled series. Counts are logged. | default |
| D3 | Weather = prior-day observed temperature only. No same-day actual temperature in any reported result. | default |
| D4 | Three families = Ridge, HistGradientBoostingRegressor, KNeighborsRegressor. Baselines do not count as one of the three. | default |
| D5 | System temperature = mean of available stations (7 stations, equal weights). | default |
| D6 | `timestamp_utc` is the key; hour of day and calendar date use `timestamp_central`; splits use Central calendar years (train 2021 to 2024, test 2025). | default |
| D7 | CV = 3 expanding yearly folds (validate 2022, 2023, 2024). Tuning metric = mean MAPE over folds. | default |
| D8 | Repo = private GitHub `jorelsantos/si670-miso-forecast`; local git on the box is the source of truth; code is submitted as a .zip of the tagged commit. | default |
| D9 | Seed = 670 for every random choice. | default |

## Locked success targets

Locked 2026-12-06 (ET), before any 2025 model score exists. Source: `results/baselines_val.csv`, pooled 2022-2024 validation rows (26,229 hours).

- B = MAPE of the better naive baseline (same hour yesterday) = 4.293%. Same hour last week = 6.932%. EIA day-ahead (reference) = 2.907%.

| Target | Rule | Threshold (2025 MAPE of the best model) |
|---|---|---|
| S1 must | at most 0.90 x B | 3.864% or lower |
| S1 floor | at most 0.95 x B | 4.078% or lower |
| S1+ stretch | at most 0.80 x B | 3.434% or lower |
| S2 stretch | at most EIA 2025 MAPE + 1.0 point, on the same hours | computed at scoring time (DATA_README reference: 2.38% + 1.0 = about 3.38%) |
| S3 story | 2025 monthly mean residual (actual minus predicted) per model and for EIA, with 95% bootstrap interval; state yes or no for a positive drift | no causal claim |
| S4 rubric | 3 model families; at least 1 visualization in the report; pitch under 1 minute; 1 to 2 minute overview ready | checklist |
| Alarm | any model 2025 MAPE below 1.5% | stop and audit for leakage |

Changes after this commit must be logged here with a reason, and reported as changes.

Machine-readable copy (added 2026-12-06 after the frozen test, same values, no change): `docs/locked_targets.json`. `run/32_score.py` reads B and the factors from it.

## Frozen hyperparameters

Frozen 2026-12-06 (ET) from time-based CV on 2021-2024 (3 expanding yearly folds, validate 2022, 2023, 2024; chosen by mean validation MAPE). Source: `results/cv_grid_*.csv`, `results/best_params.json`, `results/cv_summary.csv`. No 2025 data was used.

| Model | Parameters | CV MAE mean (MW) | CV MAPE mean |
|---|---|---|---|
| ridge | alpha = 10 | 2,370 | 3.171% |
| hgb | learning_rate = 0.05, max_leaf_nodes = 63, max_iter = 500, l2_regularization = 0.0, early_stopping = False | 2,226 | 2.907% |
| knn | n_neighbors = 30, weights = distance | 2,300 | 3.016% |

Reference on the same validation hours: same hour last week 6.933%, same hour yesterday 4.293%, EIA day-ahead 2.907%.
Note: the models use the day_start origin (data through the end of D-1). MISO issues its forecast earlier on D-1, so this comparison favors the models. The strict_10am variant (lags of 48 h) measures that gap after the frozen test.

Changes after this commit must be logged here with a reason, and reported as changes.

## Strict-origin variant (pre-planned, not a re-tune)

Decided in plan v3 before the 2025 test. After the frozen test, the best model (hgb) was refit with the same frozen parameters on `strict_10am` features (origin 10:00 Central on D-1; lags of 48 h and 168 h; day D-2 statistics). No new tuning. Scored on the 8,668 hours usable under both origins. Results: `results/test_2025_strict_scores.csv`.

## 2026 stress test (optional, beyond the proposal)

Frozen models (trained 2021-2024, frozen parameters, no tuning) applied to Jan 1 - Dec 4, 2026 (8,047 usable hours with an EIA forecast). No new download. Results: `results/stress_2026_scores.csv`. Not part of the locked targets.

## Public repo history note (Dec 6, 2026)

The repo is public. `docs/REQUIREMENTS.md` (course requirements checklist) was removed from the tree and added to `.gitignore`; a copy is kept off the repo. Personal notes, course links, and local machine paths were replaced in `docs/PLAN.md`. Both remain in git history. They hold no secrets, so history is not rewritten, by choice.

## Figures (U2, Dec 6, 2026)

- `make figures` (run/50_figures.py) reads saved results only; it never refits or rescores.
- fig1 plots same-day daily mean temperature against daily mean demand for 2021 to 2024. It is a descriptive plot, not a model input (models use prior-day temperature only).
- fig2 shows Jul 26 to Jul 30, 2025 (5 days), the longest run of complete days around the July peak. Missing demand on Jul 24 removes Jul 24 to 25 and one Jul 31 hour from the usable rows.
- Figures carry axis labels and units only. Captions and claims are the author's.


