# Poster text

## TITLE_OPTIONS
1. How Close Can Machine Learning Get to the Grid's Own Forecast?
2. 2.64% Off: Forecasting Tomorrow's Electricity Demand for the Midwest Grid
3. Three Models vs. the Grid Operator: Forecasting Next-Day Power Demand

## SUBTITLE
Next-day hourly electricity demand for MISO, the grid that runs from Minnesota to Louisiana

## AUTHOR
Jor-El Santos

## AFFILIATION
University of Michigan School of Information · SI 670 Applied Machine Learning · Fall 2026

## HERO
- H1 | 2.64% | My best model's error | Gradient boosting on 8,691 hours of 2025, scored once
- H2 | 2.38% | MISO's own forecast | The professionals still win, by 0.26 points
- H3 | 37% | Less error than "same hour yesterday" | From 4.16% down to 2.64%
- H4 | +699 MW | Average under-forecast in 2025 | 95% interval +450 to +948 MW, above zero in 12 of 12 months
- H5 | 7.20% | Error on heat-wave days | vs 4.03% for "same hour yesterday" (n = 5 days)
- H6 | 86 of 87 | Summer weekday peaks inside DTE's 3 to 7 PM window | MISO-wide daily peaks, June to September 2025

## PROBLEM
Every day, the grid operator has to guess tomorrow's demand, hour by hour, before it decides which power plants to turn on. I asked: with only public data known at midnight, how close can three machine learning models get to MISO's own day-ahead forecast?

## WHY_IT_MATTERS
- Electricity is hard to store, so supply must match demand every second.
- Big plants need time to start, so operators commit them a day ahead.
- Guess too low on a hot day and the grid needs expensive last-minute power.

## DATA
- EIA-930: hourly MISO demand and MISO's day-ahead forecast, 2021 to 2025.
- Hourly temperature from 7 airports, Minneapolis to New Orleans (NOAA, IEM).
- Train on 2021 to 2024. Test on 2025, scored once.

## METHOD
- Inputs known at midnight only: demand 24 h and one week earlier, yesterday's temperatures, and the calendar.
- Three model families: ridge regression, gradient boosting, and k-nearest neighbors.
- Two naive baselines: same hour yesterday and same hour last week.
- Time-ordered cross-validation, leakage tests, and success targets locked before the test.

## RESULTS
- All three models beat both baselines. Gradient boosting was best.
- MISO's forecast still wins. It uses weather forecasts; my models only know yesterday's weather.
- Every success target I locked in before testing was met.

## LIMITS
- On the hottest days, the models do worse than copying yesterday.
- They only see yesterday's temperature, and tree models cannot predict above what they saw in training.
- With only 5 heat-wave days, treat this as a warning sign, not a precise rate.

## DRIFT
- In 2025 my best model guessed too low in every month, even overnight, and the other two models mostly did too.
- This is consistent with an upward load shift; weather and other loads not ruled out.
- The biggest misses came in extreme-weather months, so I do not claim data centers caused it.

## DTE_CORNER
- Most Ann Arbor renters are on DTE's Time of Day plan: peak is 3 to 7 PM on weekdays.
- Summer peak costs 24.13¢ per kWh; off-peak costs 18.44¢.
- A 3 kWh dryer load at 5 PM costs about 17¢ more than at 10 PM.
- Run heavy loads after 7 PM: you save money and ease the grid at its peak.

## CONCLUSIONS
- Simple models on public data get within 0.26 points of the grid operator.
- The remaining gap is weather: weather forecasts are the next input to add.
- If demand keeps rising, models trained on the past will keep guessing low, so retrain often.

## CAPTION_fig1
Demand rises in both cold and heat. Each dot is one day, 2021 to 2024.

## CAPTION_fig2
Five hot July 2025 days around the summer peak, actual vs. my model vs. MISO's forecast.

## CAPTION_fig3
2025 error (MAPE) for each method. Lower is better.

## CAPTION_fig4
Monthly average error in 2025, actual minus forecast, with 95% intervals. Above zero means the forecast was too low.

## CAPTION_fig6
Error on all hours, the top 5% demand hours, and heat-wave days.

## QR_CAPTION
Code, data, and every source

## REFERENCES_SHORT
1. Hong, Pinson, Fan. Global Energy Forecasting Competition 2012. Int. J. Forecasting, 2014.
2. Hong, Fan. Probabilistic electric load forecasting: a tutorial review. Int. J. Forecasting, 2016.
3. Pedregosa et al. Scikit-learn: Machine Learning in Python. JMLR, 2011.
4. U.S. EIA. Hourly Electric Grid Monitor (EIA-930).
5. NOAA NCEI Integrated Surface Database; Iowa Environmental Mesonet ASOS archive.
6. Shehabi et al. 2024 United States Data Center Energy Usage Report. LBNL, 2024.
7. DTE Electric Rate Book and Residential Pricing Options, 2026. Full links: QR code.
