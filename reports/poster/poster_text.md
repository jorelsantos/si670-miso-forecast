# Poster text

The title is one string; a line break in the file is a line break on the poster.

## TITLE
Can My Model Match the
Grid's Own Forecast?

## SUBTITLE
Next-day hourly electricity demand for MISO, the grid that runs from Minnesota to Louisiana

## AUTHOR
Jor-El Santos

## AFFILIATION
University of Michigan School of Information · SI 670 Applied Machine Learning · Fall 2026

## HERO
- H1 | 2.64% | My best model's error | Gradient boosting on 8,691 hours of 2025, scored once
- H2 | 2.38% | MISO's own forecast | 0.26 points below my model's error
- H3 | 37% | Less error than "same hour yesterday" | My model 2.64%, same hour yesterday 4.16%
- H4 | +699 MW | Average under-forecast in 2025 | 95% interval +450 to +948 MW, above zero in 12 of 12 months
- H5 | 7.20% | Error on heat-wave days | vs 4.03% for "same hour yesterday", n = 5 days
- H6 | 86 of 87 | Summer weekday peaks inside DTE's 3 to 7 PM window | MISO-wide daily peaks, June to September 2025

## PROBLEM
Every day, the grid operator has to guess tomorrow's demand, hour by hour, before it decides which power plants to turn on. I trained three machine learning models on public data known at midnight and compared them with MISO's own day-ahead forecast.

## WHY_IT_MATTERS
- Grids store almost no electricity, so supply must match demand every second.
- Large plants take hours to start, so operators commit them a day ahead. A forecast that is too low on a hot day forces expensive last-minute power.

## DATA
- Hourly demand and MISO's own day-ahead forecast come from EIA-930, 2021 to 2025. Hourly temperature comes from 7 airports between Minneapolis and New Orleans.
- I trained on 2021 to 2024 and tested on 2025. I scored the test year once.

## METHOD
- Each model sees only what is known at midnight: demand 24 hours and one week earlier, yesterday's temperatures, and the calendar.
- I compared ridge regression, gradient boosting, and k-nearest neighbors with two naive baselines: same hour yesterday and same hour last week.
- I tuned with time-ordered cross-validation, tested for leakage, and locked the success targets before the test.

## RESULTS
- All three models beat both baselines. Gradient boosting was best.
- {miso|MISO's forecast} is still more accurate. It uses weather forecasts, while my models see only yesterday's weather.
- I met every success target I locked in before testing.

## LIMITS
- Gradient boosting cannot predict above the highest demand it saw in training, and it sees only yesterday's temperature.
- 2025 had only **5 heat-wave days**, so this result is a warning sign, not a precise rate.

## DRIFT
- In 2025 {me|my model} forecast too low in every month, even overnight. The other two models forecast too low in most months.
- This is consistent with an upward load shift; weather and other loads not ruled out.
- The data show total load only, so I cannot tie the shift to data centers.

## DTE_CORNER
- DTE's standard Time of Day plan charges more on weekdays from 3 to 7 PM. The summer base rate is 24.13¢ per kWh at peak and 18.44¢ off-peak.
- A dryer load of about 3 kWh costs about 17¢ more at 5 PM than at 10 PM.
- Run heavy loads after 7 PM to pay less and use less power during the grid's peak.

## CONCLUSIONS
- **My best model**, trained on public data, is within **0.26 points** of MISO's forecast. The gap may come from weather forecasts, which my models did not use.
- If demand keeps rising, a model trained on past years will keep forecasting low until I retrain it on recent data.

## CHART_fig1
Demand rises in both cold and heat.
Each dot is one day, 2021 to 2024.

## CHART_fig2
My model was too low at the late-July peaks.
Hourly demand over five days around the July 2025 peak.

## CHART_fig3
{miso|MISO's forecast} has **0.26 points** less error than {me|my model}.
MAPE is the average error as a percent of actual demand.

## CHART_fig4
My model forecast too low in every month of 2025.
Mean of actual minus forecast each month, with 95% intervals.

## QR_CAPTION
Code, data, and every source


## REFERENCES_SHORT
1. Hong, Pinson, Fan. GEFCom2012. Int. J. Forecasting, 2014.
2. Hong, Fan. Probabilistic load forecasting review. Int. J. Forecasting, 2016.
3. Pedregosa et al. Scikit-learn. JMLR, 2011.
4. U.S. EIA-930 Grid Monitor; NOAA ISD; Iowa Environmental Mesonet.
5. Shehabi et al. U.S. Data Center Energy Usage Report. LBNL, 2024.
6. DTE Rate Book and Residential Pricing Options, 2026. All links: QR code.
