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

(empty until the targets are locked)

## Frozen hyperparameters

(empty until the parameters are frozen)
