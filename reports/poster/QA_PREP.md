# Q&A practice sheet: background facts (speaker-note bullets)

- Use with section 6 of `reports/poster/OUTLINE.md` (project-specific answers and numbers).
- Source check on Sun Dec 6, 2026: all 5 URLs below returned HTTP 200.
- "Source says" = text confirmed in the source. "Chat note" = from the Dec 6 chat, not found in that source; verify before you say it as a cited fact.

## B. Why grids forecast a day ahead

### B1. Supply must match demand all the time
- Source says: a balancing authority keeps demand and supply in balance at all times; if supply falls below demand, frequency drops, risking equipment damage and grid-wide blackouts. DOE, "How it Works: The Role of a Balancing Authority," https://www.energy.gov/documents/role-balancing-authority
- Source says: more than 60 balancing authorities in the US (same DOE document).
- Chat note: the US grid frequency is 60 Hz. (Not in the DOE document; it says "stable system frequency".)
- Chat note: bulk electricity storage is very small compared with demand. (Not in the DOE document; it lists storage as one of the reserve resources.)

### B2. Day-ahead unit commitment
- Source says: each BA makes a day-ahead demand forecast for every hour of the next day; based on it, the BA decides which generating units will be available to run the next day. EIA, "About the EIA-930 data," https://www.eia.gov/electricity/930-content/about.html
- Source says: day-ahead commitment picks units for each hour of the next 24 hours, using forecast load and each unit's limits (ramp speed, minimum output, minimum run time once started). DOE document (B1 link).
- Chat note: large thermal plants can take hours to days to start. (The DOE document names start and run limits but gives no hours.)
- Tie to project: MISO's forecast in EIA-930 is exactly this day-ahead hourly forecast; it is the benchmark (2.382% MAPE in 2025).

### B3. Markets cover most of the country
- Source says: ISOs and RTOs serve about two-thirds of the country; generators there submit offers into the day-ahead energy market. EIA-930 about page (B2 link).
- Source says: MISO reports to EIA-930 in Eastern Standard Time all year (same page). This project uses the UTC timestamps.

### B4. 2003 blackout (local hook)
- Chat note: the Aug 14, 2003 blackout started in Ohio and spread to Michigan, including Detroit. Video: Practical Engineering, "What Really Happened During the 2003 Blackout?" https://www.youtube.com/watch?v=KciAzYfXNwU (title confirmed; video content not text-checked).
- Primary source to cite instead of the video: U.S.-Canada Power System Outage Task Force, Final Report, https://www.energy.gov/oe/downloads/blackout-2003-final-report-august-14-2003-blackout-united-states-and-canada-causes-and
- Source says (DOE B1 document): in the February 2021 cold event, MISO and SPP used brief load shedding. A MISO-specific example.

### B5. Why forecast errors matter
- Source says: actual demand differs from the forecast, so BAs adjust dispatch in real time; reserves cover unexpected demand spikes. DOE document (B1 link).
- Chat note: an under-forecast means fast, costly peaking units are called at the last minute, and reliability risk rises on hot days. (Reasoning, no cost number from a source.)
- Tie to project: models under-forecast on average in 2025 (HGB +699 MW) and are weakest on heat-wave days (HGB 7.20% MAPE). See `reports/poster/OUTLINE.md` section 3.

## C. Data centers and the future

### C1. Data center share of US electricity
- Source says: data centers used about 4.4% of US electricity in 2023 and may use 6.7% to 12% by 2028. LBNL news page, https://energyanalysis.lbl.gov/news/berkeley-lab-report-evaluates-increase-electricity-demand-data-centers
- Source says: data center use rose from 58 TWh (2014) to 176 TWh (2023) (same page).
- Limit: our data has total MISO load only, no data center load. Say "consistent with", never "caused by".

### C2. What the project data shows
- 2025 mean residual positive for all 3 models; overnight residual higher; EIA over-forecast smaller 2023 to 2025. Files: `results/drift_facts.md`, `results/drift_annual.csv`.
- Counter-facts: biggest residuals in weather-extreme months; 2022 also positive; EIA over-forecast larger again in 2026 YTD. Files: same, plus `results/stress_2026_scores.csv`.

### C3. Forward-looking points (opinion, not a sourced fact)
- If demand keeps shifting up, a model trained on past years under-forecasts; evidence in this repo: HGB mean residual +699 MW in 2025 and +1,185 MW in 2026 YTD (`results/drift_annual.csv`, `results/stress_2026_scores.csv`).
- Fixes to name: retrain often, add inputs (weather forecasts, known new large loads), or use recent-data weighting.
- Open policy question, no source: who pays for new capacity built for large new loads.
