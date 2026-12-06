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

## Frozen hyperparameters

(empty until the parameters are frozen)
