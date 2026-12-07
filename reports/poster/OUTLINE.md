# Poster support pack (outline, numbers, facts)

- Poster: 48 in wide x 36 in tall. Session Thu Dec 10, 2026, Leinweber Dow room. Arrive 1:30 PM ET; public event 2 to 4 PM ET; business casual.
- Print order target: Tue Dec 8, 2026, 12:00 PM ET, ITS Campus Computing, Fishbowl (Angell Hall) pickup.
- Every number here is checked against `results/` by `tests/test_outline_numbers.py`.

## 1. Rubric checklist (30 points)

### Problem (5)
- [ ] The question is stated: forecast next-day hourly MISO demand from data known at the forecast origin.
- [ ] Why it matters is shown (grid planning, peak cost; DTE corner ties it to a student bill).
- [ ] Scope is clear: MISO system total, 2021 to 2024 train, 2025 test.
- [ ] Prior work is named (GEFCom, EIA/MISO day-ahead forecast as the benchmark).

### Execution (10)
- [ ] 3 supervised families are shown: ridge (linear), gradient boosting (trees), k-NN (instance-based).
- [ ] 2 naive baselines are shown: same hour last week, same hour yesterday.
- [ ] Benchmark vs MISO day-ahead (EIA) on the same 8,691 hours.
- [ ] Time-based CV (3 expanding yearly folds, validate 2022, 2023, 2024) is shown.
- [ ] Leakage rules are shown (lags of 24 h or more, prior-day temperature only, tests catch a planted leak).
- [ ] Targets locked before the test are shown, with met / not met.
- [ ] Limits are shown (heat-wave days, top 5% hours, 48 h lag variant).
- [ ] Conclusions stay inside the evidence ("consistent with", no causal claim).

### Presentation (10)
- [ ] Pitch under 1 minute (practice in HG4).
- [ ] 1 to 2 minute overview ready.
- [ ] Answers ready for 1 to 2 follow-up questions (section 6).
- [ ] Key challenge named (weather extremes, peak hours, MISO's information edge).
- [ ] Figures readable at 3 ft (axis text 20 pt at 12 in wide; body text 24 pt or more).

### Overall (5)
- [ ] One clear story from question to result to limit.
- [ ] Student-bill corner adds a creative, real-world link.
- [ ] References listed and verified.

## 2. Section map (section -> figure -> numbers)

| Section | Figure file | Numbers box lines |
|---|---|---|
| Question | none, or `reports/figures/fig2_summer_week.png` | 2025 test hours |
| Data | `reports/figures/fig1_demand_vs_temp.png` | data facts in section 5 |
| Methods | none (diagram optional) | S1, S1+, S2 targets |
| Results vs EIA | `reports/figures/fig3_mape_by_model.png`, `reports/figures/fig2_summer_week.png` | HGB, EIA, gap, ridge, k-NN, baselines, MAE |
| Limits | `reports/figures/fig6_limits_slices.png`, `reports/figures/fig5_mape_by_hour.png` | heat-wave, top 5%, strict 48 h |
| Drift | `reports/figures/fig4_drift_monthly.png` | annual residuals, months above 0, 2026 YTD |
| Student-bill corner | none (table optional) | `reports/poster/dte_corner_facts.md`, DTE window share |
| References | none | section 8 |

- Tables for any panel: `reports/figures/tables.md`.
- Pick 3 or 4 figures in HG1. Vector PDF copies sit next to each PNG (use the PDF in the poster tool if it accepts PDF).

## 3. Numbers box (format: label: value (source file))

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

## 4. Framing facts (bullets; poster wording lives in poster_text.md)

### F1. EIA beats the models on 2025
- HGB 2.639% MAPE vs EIA 2.382% on the same 8,691 hours; gap 0.258 points.
- All locked targets met: S1 3.864%, S1+ 3.434%, S2 3.382%.
- Best model beats the better naive baseline (4.163%) by 1.52 points.
- MISO's forecast has weather forecasts; the models use prior-day observed temperature only.
- Timing edge: the 24 h lag uses day D-1 demand up to midnight. With a 48 h lag (origin 10 AM on D-1), HGB gets 4.059%.

### F2. Heat-wave days are a limitation
- 5 heat-wave days in 2025 (daily max at or above 91.37 F, the 95th percentile of 2021 to 2024 summer days).
- HGB 7.20% vs same hour yesterday 4.03% vs EIA 2.17% on those days.
- Top 5% demand hours: HGB 4.32% vs yesterday 3.74%.
- No 2025 hour exceeded the training max (118,106 vs 120,781 MW); 174 hours were above the training 99th percentile.
- Small sample: 5 days = 120 hours. Treat as a pattern to report, not a precise rate.
- Likely drivers to mention as hypotheses: prior-day temperature lags a sudden heat jump; trees and k-NN cannot predict above values seen in training.

### F3. Drift: fixed wording
- Required phrase: "consistent with an upward load shift; weather and other loads not ruled out".
- For: HGB 2025 residual +699 MW [+450, +948]; positive in 12 of 12 months (interval above 0 in 4); overnight 01-05 residual +551 MW (2025) vs +59 to +283 (2022 to 2024); EIA over-forecast shrinks 2,083 to 1,611 to 1,470 MW (2023 to 2025).
- Against: largest residuals in weather-extreme months (Jan, Jun, Jul, Dec); 2022 was also positive (+365 MW); EIA over-forecast grows again in 2026 YTD (-1,778 MW).
- 2026 YTD (beyond the proposal): HGB residual +1,185 MW.
- Never say "data centers caused". Say "consistent with".

## 5. Pitch fact list (no sentences; order of the talk)
- Order of figures: fig3 (results), fig2 (one week), fig6 (limits), fig4 (drift), DTE corner.
- Number 1: 2.64% MAPE for HGB.
- Number 2: 2.38% for MISO's own forecast (EIA). 
- Number 3: 4.16% for same hour yesterday.
- Number 4: 7.20% on heat-wave days (limit).
- Number 5: +699 MW average 2025 under-forecast (drift, "consistent with").
- Data facts: EIA-930 hourly MISO demand and MISO day-ahead forecast; 7 airport stations (MSP, DTW, IND, STL, LIT, MSY, DSM); NOAA ISD to about Aug 25, 2025, then IEM.

## 6. Q&A prep (speaker-note bullet facts, with the file that proves each)

- Background facts with sources (why day-ahead, 2003 blackout, data centers): `reports/poster/QA_PREP.md`.

1. How do you know there is no leakage?
   - Every lag is 24 h or more; temperature is prior-day only.
   - Test plants future values and checks the features do not change; a deliberately leaky 1 h lag must fail.
   - HGB early stopping is off (its default random split ignores time).
   - Files: `tests/test_leakage.py`, `src/miso/features.py`.
2. Why these 3 models?
   - Three families: linear (ridge), trees (HistGradientBoosting), instance-based (k-NN).
   - Ridge can extrapolate; trees and k-NN cannot exceed training values.
   - Files: `src/miso/models.py`, `results/cv_summary.csv`.
3. Is EIA a fair benchmark?
   - Same 8,691 hours, same target.
   - MISO uses weather forecasts and its own timing; we use observed prior-day weather.
   - The 48 h lag variant shows our 24 h lag helps (4.059% vs 2.638%).
   - Files: `results/test_2025_scores.csv`, `results/test_2025_strict_scores.csv`.
4. What does "drift" mean here?
   - Mean residual (actual minus forecast) by month and year, with a 95% day-level bootstrap interval.
   - Positive = forecast too low.
   - Files: `results/drift_facts.md`, `results/drift_monthly_2025.csv`.
5. Is it data centers?
   - Not proven. Pattern is consistent with an upward load shift.
   - Weather-extreme months carry the largest residuals; 2022 also positive.
   - File: `results/drift_facts.md`.
6. Why do heat-wave days fail?
   - Only prior-day temperature is known; a sudden heat jump is missed.
   - Trees and k-NN cannot predict above training values.
   - n = 5 days.
   - Files: `results/slices_2025.csv`, `results/slices_meta.json`.
7. Why is 2025 test only?
   - Hyperparameters frozen on 2021 to 2024 CV; 2025 scored once; targets locked before the score.
   - Files: `docs/DECISIONS.md`, `results/best_params.json`, `docs/locked_targets.json`.
8. Why MAPE and MAE?
   - MAPE is scale-free and comparable to published forecast errors; MAE is in MW for grid meaning.
   - File: `src/miso/metrics.py`.
9. What drives the forecast?
   - HGB permutation importance: demand_lag24h adds 7,150 MW MAE when shuffled; day of week 1,133; prior-day max temperature 991.
   - Files: `results/drivers_hgb.csv`, `results/drivers_ridge.csv`.
10. What about the weather data gap?
   - NOAA ISD ends about Aug 25, 2025 for these stations; IEM fills the rest.
   - Mean difference where both exist: 0.04 to 0.06 F.
   - File: `data/notes/DATA_README.md`.

## 7. Print specs (ITS, checked Dec 6, 2026)
- Size 48 in wide x 36 in tall. ITS rule: at least one side 40 in or less; the 36 in side passes.
- File: PDF only, 250 MB max. Embed fonts. Use the vector PDF figures where possible.
- Price: ITS lists $5.40 per linear foot, so 4 ft = $21.60 (Canvas text says $16.80). Students: charged to the student account.
- Pickup: choose Fishbowl (Angell Hall), up to 24 h. Do not choose Pierpont (2 to 3 days, no Tue or Thu delivery).
- Body text 24 pt or more; headings 48 pt or more.
- Template options: PREPSS poster resource (Canvas link) or a UMSI template.
- Order page: https://its.umich.edu/computing/computers-software/campus-computing-sites/printing/poster-printing

## 8. Reference candidates (verify details before citing)
- [ ] Hong, Pinson, Fan, "Global Energy Forecasting Competition 2012," International Journal of Forecasting, 2014. Verify details before citing.
- [ ] Hong, Pinson, Fan, Zareipour, Troccoli, Hyndman, "Probabilistic energy forecasting: Global Energy Forecasting Competition 2014 and beyond," International Journal of Forecasting, 2016. Verify details before citing.
- [ ] Hong and Fan, "Probabilistic electric load forecasting: A tutorial review," International Journal of Forecasting, 2016. Verify details before citing.
- [ ] U.S. EIA, Hourly Electric Grid Monitor (EIA-930), https://www.eia.gov/electricity/gridmonitor/. Verify details before citing.
- [ ] NOAA NCEI, Integrated Surface Database (Global Hourly). Verify details before citing.
- [ ] Iowa Environmental Mesonet, ASOS archive, Iowa State University. Verify details before citing.
- [ ] Pedregosa et al., "Scikit-learn: Machine Learning in Python," JMLR, 2011. Verify details before citing.
