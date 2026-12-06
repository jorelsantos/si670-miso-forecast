# Drift facts (numbers only)

Residual = actual minus forecast, MW. Positive = the forecast was too low. Intervals: 95%, day-level bootstrap, seed 670.
Models: frozen 2025 predictions (trained 2021-2024) and out-of-fold CV predictions for 2022-2024 (each trained on earlier years only).

## Annual mean residual (all hours)

| Year | ridge | hgb | knn | EIA day-ahead |
|---|---|---|---|---|
| 2022 | +311 [+37, +577] | +365 [+75, +680] | +390 [+113, +699] | -1961 [-2106, -1802] |
| 2023 | -95 [-303, +133] | -210 [-427, +32] | +26 [-204, +288] | -2083 [-2223, -1952] |
| 2024 | +79 [-162, +318] | +40 [-199, +270] | +240 [-12, +489] | -1611 [-1785, -1459] |
| 2025 | +744 [+527, +975] | +699 [+450, +948] | +1066 [+809, +1329] | -1470 [-1601, -1341] |

## Annual mean residual, overnight hours 01-05 Central (base load)

| Year | ridge | hgb | knn | EIA day-ahead |
|---|---|---|---|---|
| 2022 | +417 | +247 | +126 | -1295 |
| 2023 | +106 | +59 | -3 | -1689 |
| 2024 | +402 | +283 | +441 | -1601 |
| 2025 | +559 | +551 | +710 | -1380 |

## 2025 months with a positive mean residual (of 12)

| Model | Months above 0 | Months with interval above 0 |
|---|---|---|
| ridge | 12 | 6 |
| hgb | 12 | 4 |
| knn | 11 | 6 |
| eia_df | 0 | 0 |

## Demand level and range

| Item | Value |
|---|---|
| Training max demand (2021-2024) | 120,781 MW |
| 2025 max demand | 118,106 MW |
| Training 99th percentile | 106,693 MW |
| 2025 hours above the training 99th percentile | 174 |
| 2025 hours above the training max | 0 |
| Mean demand 2021 | 73,319 MW |
| Mean demand 2022 | 74,564 MW |
| Mean demand 2023 | 73,173 MW |
| Mean demand 2024 | 73,585 MW |
| Mean demand 2025 | 75,709 MW |
| Max 2025 prediction, ridge | 117,281 MW |
| Max 2025 prediction, hgb | 113,053 MW |
| Max 2025 prediction, knn | 111,665 MW |

## Questions

- Is the 2025 mean residual above zero for each model (interval above 0)? ridge yes, hgb yes, knn yes.
- Is it larger than in 2023 and 2024 for each model? ridge yes, hgb yes, knn yes.
- Is it larger than in 2022 for each model? ridge yes, hgb yes, knn yes. (The 2022 fold trained on 2021 only.)
- Does the EIA day-ahead forecast over-predict less each year from 2023 to 2025? yes (-2083, -1611, -1470 MW).
- Did 2025 demand exceed the training max? no.
- Is the 2025 overnight (01-05) residual larger than in 2023 and 2024 for each model? ridge yes, hgb yes, knn yes.
- Is the 2025 overnight residual larger than the all-hours residual? ridge no, hgb no, knn no.
- Is the 2025 residual of ridge smaller than hgb and knn (trees and kNN cannot extrapolate)? vs hgb no, vs knn yes.

Any link to data center growth is consistent with, not proven by, these numbers. Weather and other loads are not ruled out.
