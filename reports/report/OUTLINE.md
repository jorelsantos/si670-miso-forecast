# Report support pack (outline, hints, numbers)

- Due: Tue Dec 15, 2026, 11:59 PM ET, PDF in Canvas (the author submits).
- Length: at least 6 pages single-spaced, 12 pt, not counting figures, tables, references; aim for at most 7. Appendices allowed.
- Points: 50 total. Code: zip or staff-viewable URL with README; code is checked against the report (leakage, over/underfitting, metric choice).
- Every number in section 9 is checked against the repo by `tests/test_outline_numbers.py`.

## 1. Introduction (5 points, about 0.5 to 1 page)
- [ ] Problem: next-day hourly MISO demand, forecast at the start of the day from data known then.
- [ ] Why it matters: day-ahead unit commitment; see `reports/poster/QA_PREP.md` B1 to B3 for sourced background.
- [ ] Gap this project fills: compare 3 model families against naive baselines and MISO's own forecast; check 2025 for drift.
- [ ] Contributions as a list: frozen 2025 test, EIA benchmark, leakage tests, drift check, DTE link.
- Files: `reports/poster/QA_PREP.md`, `results/test_2025_scores.csv`.

## 2. Related work (5 points, about 0.5 to 1 page)
- [ ] Load forecasting competitions and reviews (GEFCom2012, GEFCom2014, Hong and Fan tutorial).
- [ ] Operational day-ahead forecasts (EIA-930 publishes each BA's forecast; MISO is one).
- [ ] Data center load growth context (LBNL 2024 report).
- [ ] How this project differs: public data only, system-level, explicit leakage tests, frozen test year.
- Files: section 10 reference candidates; `reports/poster/QA_PREP.md` sources.

## 3. Data (part of Methods)
- [ ] Sources: EIA-930 MISO hourly demand and day-ahead forecast; NOAA ISD for 7 airports (MSP, DTW, IND, STL, LIT, MSY, DSM); IEM after about Aug 25, 2025.
- [ ] Size and span: 43,824 hourly rows 2021 to 2025 (Central time); split train 2021 to 2024, test 2025.
- [ ] Cleaning: gap fill rules, imputed flags, outlier flag; IEM vs ISD difference 0.04 to 0.06 F.
- [ ] Limit: equal-weight station mean; few cities for a large footprint (peer review point).
- [ ] Optional figure: `reports/figures/fig1_demand_vs_temp.png` (U-shape).
- Files: `data/notes/DATA_README.md`, `data/notes/gap_report.csv`, `data/scripts/`.

## 4. Methods (15 points, about 1 to 2 pages; 3-algorithm comparison is 5 of the 15)
- [ ] Forecast origin: 00:00 Central on day D; features known then (lags 24 h and 168 h, day D-1 temperature stats, HDD and CDD, calendar, holidays).
- [ ] Leakage rules and how tests prove them (section 7 checklist).
- [ ] Baselines: same hour last week (proposal), same hour yesterday (better; sets B).
- [ ] Models: ridge (linear), HistGradientBoosting (trees, early stopping off), k-NN (instance-based); why each family.
- [ ] Tuning: time-based CV, 3 expanding yearly folds (validate 2022, 2023, 2024); grid sizes; frozen parameters.
- [ ] Locked targets before the test: S1, S1+, S2; alarm below 1.5% MAPE.
- [ ] Metrics: MAE (MW) and MAPE (%); why both.
- [ ] Fairness variant: 48 h lag, origin 10 AM on D-1.
- [ ] High-level code description: use the code map in section 8.
- Files: `src/miso/features.py`, `src/miso/models.py`, `src/miso/cv.py`, `docs/DECISIONS.md`, `docs/locked_targets.json`, `results/cv_summary.csv`, `results/best_params.json`.

## 5. Evaluation and Analysis (10 points, about 2 pages; at least 1 visualization is 5 of the 10)
- [ ] Main table: 2025 MAE and MAPE for 2 baselines, 3 models, EIA (`reports/figures/tables.md`).
- [ ] Main figure: `reports/figures/fig3_mape_by_model.png`.
- [ ] Targets: all met (S1, S1+, S2); no alarm.
- [ ] EIA comparison: gap 0.258 points; 48 h variant result.
- [ ] Error slices: by hour (`fig5_mape_by_hour.png`), season, top 5% hours, heat-wave days (`fig6_limits_slices.png`); n = 5 heat-wave days.
- [ ] Drift: annual and monthly residuals with intervals (`fig4_drift_monthly.png`); overnight residual; counter-facts.
- [ ] Drivers: HGB permutation importance, ridge coefficients (scaled; correlated temperature terms).
- [ ] Optional: one-week example (`fig2_summer_week.png`), 2026 YTD stress test labeled beyond the proposal.
- Files: `results/test_2025_scores.csv`, `results/targets_check.json`, `results/test_2025_strict_scores.csv`, `results/slices_2025.csv`, `results/drift_facts.md`, `results/drivers_hgb.csv`, `results/drivers_ridge.csv`, `results/stress_2026_scores.csv`.

## 6. Discussion and Conclusion (5 points, about 0.5 to 1 page)
- [ ] What worked: all 3 models beat both baselines; HGB best.
- [ ] What did not: EIA still better; heat-wave and peak hours worse than the yesterday baseline.
- [ ] Drift wording: "consistent with an upward load shift; weather and other loads not ruled out". No causal claim.
- [ ] Limits: prior-day observed weather only, station weights, one test year, IEM source change in 2025.
- [ ] Future work: weather forecasts as inputs, load-zone weights, retraining cadence, EIA forecast as a hybrid input (kept out to protect the benchmark).
- Files: `results/drift_facts.md`, `reports/poster/QA_PREP.md` C1 to C3.

## 7. Leakage checklist (for Methods; what each test proves)
- [ ] `tests/test_leakage.py::test_column_names_day_start` and `::test_column_names_strict`: no same-day or forward-looking column names (no `z_rolling`).
- [ ] `tests/test_leakage.py::test_planted_future`: changing future values does not change any feature at the origin.
- [ ] `tests/test_leakage.py::test_planted_future_catches_a_leak`: a deliberately leaky 1 h lag is caught.
- [ ] `tests/test_leakage.py::test_no_train_row_in_2025`: no 2025 row in training.
- [ ] `tests/test_models.py::test_hgb_early_stopping_off`: no random validation split inside HGB.
- [ ] `tests/test_cv.py::test_folds_are_time_ordered_and_skip_2025`: CV folds are time-ordered and never touch 2025.
- [ ] `tests/test_baselines.py::test_validation_rows_exclude_2025`: baselines tuned without 2025.
- [ ] `tests/test_locked_targets.py`: locked target file matches the decisions log.

## 8. Code map (for the Methods "high-level description of the code" item)

| File | Role |
|---|---|
| `data/scripts/01_get_eia930.py`, `02_get_weather.py` | Download EIA-930 and weather (NOAA ISD, IEM) |
| `data/scripts/03_clean_merge.py`, `04_readme_and_plot.py` | Clean, fill, merge hourly table; data README and plot |
| `src/miso/data.py` | Load clean tables; train/test split columns |
| `src/miso/features.py` | Leak-safe features for both origins |
| `src/miso/baselines.py` | Same hour last week and yesterday |
| `src/miso/models.py` | Ridge, HGB, k-NN pipelines |
| `src/miso/cv.py` | Expanding yearly folds on 2021 to 2024 |
| `src/miso/metrics.py` | MAE, MAPE |
| `src/miso/drift.py` | Residuals, day-level bootstrap intervals |
| `src/miso/slices.py` | Error slices |
| `src/miso/plots.py` | Figure style and save |
| `run/10_baselines.py` | Baselines on validation years |
| `run/20_cv.py`, `run/21_cv_summary.py` | CV runs and frozen parameters |
| `run/30_final.py` | Frozen 2025 test (runs once) |
| `run/31_strict.py` | 48 h lag variant |
| `run/32_score.py` | 2025 scores and target check |
| `run/40_drift.py`, `run/43_drift_facts.py` | Drift tables and facts |
| `run/41_slices.py` | Slices and drivers |
| `run/42_stress2026.py` | 2026 YTD stress test (beyond the proposal) |
| `run/50_figures.py`, `run/51_peak_window.py` | Figures, tables, DTE window share |

## 9. Number sheet (format: label: value (source file))

- HGB 2025 MAPE: 2.639% (results/test_2025_scores.csv)
- EIA day-ahead 2025 MAPE: 2.382% (results/test_2025_scores.csv)
- Gap HGB minus EIA: 0.258 points (results/test_2025_scores.csv)
- HGB error reduction vs same hour yesterday: 36.6% (results/test_2025_scores.csv)
- Ridge 2025 MAPE: 3.009% (results/test_2025_scores.csv)
- k-NN 2025 MAPE: 2.968% (results/test_2025_scores.csv)
- Same hour yesterday 2025 MAPE: 4.163% (results/test_2025_scores.csv)
- Same hour last week 2025 MAPE: 7.474% (results/test_2025_scores.csv)
- HGB 2025 MAE: 2,094 MW (results/test_2025_scores.csv)
- EIA 2025 MAE: 1,790 MW (results/test_2025_scores.csv)
- 2025 test hours: 8,691 (results/test_2025_scores.csv)
- S1 target (must): 3.864% met=True (results/targets_check.json)
- S1+ target (stretch): 3.434% met=True (results/targets_check.json)
- S2 target (within 1 point of EIA): 3.382% met=True (results/targets_check.json)
- HGB strict 48 h lag MAPE: 4.059% (results/test_2025_strict_scores.csv)
- Heat-wave days HGB MAPE: 7.20% (results/slices_2025.csv)
- Heat-wave days yesterday-baseline MAPE: 4.03% (results/slices_2025.csv)
- Heat-wave days EIA MAPE: 2.17% (results/slices_2025.csv)
- Heat-wave days count and threshold: 5 days, 91.37 F (results/slices_meta.json)
- Top 5% demand hours HGB MAPE: 4.32% (results/slices_2025.csv)
- Top 5% demand hours yesterday-baseline MAPE: 3.74% (results/slices_2025.csv)
- HGB 2025 annual mean residual: +699 MW [+450, +948] (results/drift_annual.csv)
- HGB 2022 annual mean residual: +365 MW (results/drift_annual.csv)
- EIA annual mean residual 2022 to 2025: -1,961 / -2,083 / -1,611 / -1,470 MW (results/drift_annual.csv)
- EIA mean residual 2026 YTD: -1,778 MW (results/stress_2026_scores.csv)
- HGB mean residual 2026 YTD: +1,185 MW (results/stress_2026_scores.csv)
- HGB 2025 months above 0 / interval above 0: 12 / 4 of 12 (results/drift_monthly_2025.csv)
- DTE window share of 2025 summer weekday MISO peaks: 86 of 87 (98.9%) (results/dte_peak_window.json)
- Clean hourly rows 2021 to 2025: 43,824 (data/clean/miso_hourly.parquet)
- Training max demand 2021 to 2024: 120,781 MW (data/clean/miso_hourly.parquet)
- 2025 max demand: 118,106 MW (data/clean/miso_hourly.parquet)
- CV mean MAPE ridge (2022 to 2024 folds): 3.171% (results/cv_summary.csv)
- CV mean MAPE HGB (2022 to 2024 folds): 2.907% (results/cv_summary.csv)
- CV mean MAPE k-NN (2022 to 2024 folds): 3.016% (results/cv_summary.csv)
- Validation MAPE same hour yesterday (B): 4.293% (results/cv_summary.csv)
- Validation MAPE same hour last week: 6.933% (results/cv_summary.csv)
- Validation MAPE EIA day-ahead: 2.907% (results/cv_summary.csv)
- Frozen ridge parameters: alpha=10 (results/best_params.json)
- Frozen HGB parameters: l2_regularization=0.0, learning_rate=0.05, max_iter=500, max_leaf_nodes=63 (results/best_params.json)
- Frozen k-NN parameters: n_neighbors=30, weights=distance (results/best_params.json)
- HGB 2025 overnight 01-05 mean residual: +551 MW (results/drift_annual.csv)
- Ridge 2025 annual mean residual: +744 MW (results/drift_annual.csv)
- k-NN 2025 annual mean residual: +1,066 MW (results/drift_annual.csv)
- HGB importance of demand_lag24h: 7,150 MW MAE increase (results/drivers_hgb.csv)
- Ridge 2026 YTD MAPE (beyond the proposal): 3.217% (results/stress_2026_scores.csv)
- HGB 2026 YTD MAPE (beyond the proposal): 2.884% (results/stress_2026_scores.csv)
- EIA 2026 YTD MAPE (beyond the proposal): 2.509% (results/stress_2026_scores.csv)

## 10. Reflection (5 points, about 0.5 page): hint list only
- [ ] What you learned about time-series validation and leakage.
- [ ] What you would change (weather forecasts, earlier figure work, station weights).
- [ ] One surprise from the results (for example the heat-wave slice or the EIA gap).

## 11. References (5 points): candidates, verify before citing
- [ ] Hong, Pinson, Fan, "Global Energy Forecasting Competition 2012," International Journal of Forecasting, 2014.
- [ ] Hong, Pinson, Fan, Zareipour, Troccoli, Hyndman, "Probabilistic energy forecasting: GEFCom2014 and beyond," International Journal of Forecasting, 2016.
- [ ] Hong and Fan, "Probabilistic electric load forecasting: A tutorial review," International Journal of Forecasting, 2016.
- [ ] Pedregosa et al., "Scikit-learn: Machine Learning in Python," JMLR, 2011.
- [ ] U.S. EIA, "About the EIA-930 data," https://www.eia.gov/electricity/930-content/about.html
- [ ] U.S. DOE, "How it Works: The Role of a Balancing Authority," https://www.energy.gov/documents/role-balancing-authority
- [ ] Shehabi et al. (LBNL), 2024 United States Data Center Energy Usage Report; news page https://energyanalysis.lbl.gov/news/berkeley-lab-report-evaluates-increase-electricity-demand-data-centers
- [ ] U.S.-Canada Power System Outage Task Force, Final Report on the August 14, 2003 Blackout, https://www.energy.gov/oe/downloads/blackout-2003-final-report-august-14-2003-blackout-united-states-and-canada-causes-and
- [ ] NOAA NCEI Integrated Surface Database; Iowa Environmental Mesonet ASOS archive (Iowa State University).
