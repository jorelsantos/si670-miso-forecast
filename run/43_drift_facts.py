"""Write results/drift_facts.md: numbers and yes/no answers only, no story
prose. Uses saved drift tables, saved predictions, and the clean data."""
from pathlib import Path

import pandas as pd

from miso.data import add_split_cols, load_main

RESULTS = Path(__file__).resolve().parents[1] / "results"
MODELS = ["ridge", "hgb", "knn", "eia_df"]


def yn(b: bool) -> str:
    return "yes" if b else "no"


def main() -> str:
    df = add_split_cols(load_main())
    train = df[df["year_ct"].between(2021, 2024)]
    test = df[df["year_ct"] == 2025]
    p = pd.read_parquet(RESULTS / "preds_2025.parquet")
    annual = pd.read_csv(RESULTS / "drift_annual.csv")
    monthly = pd.read_csv(RESULTS / "drift_monthly_2025.csv")

    tmax, t99 = train["demand_mw"].max(), train["demand_mw"].quantile(0.99)
    above99 = int((test["demand_mw"] > t99).sum())
    above_max = int((test["demand_mw"] > tmax).sum())
    mean_by_year = df.groupby("year_ct")["demand_mw"].mean().round(0)
    pred_max = {m: float(p[m].max()) for m in ["ridge", "hgb", "knn"]}

    a_all = annual[annual.hours == "all"].pivot(index="year", columns="model", values="mean_resid_mw")
    a_lo = annual[annual.hours == "all"].pivot(index="year", columns="model", values="ci_lo")
    a_hi = annual[annual.hours == "all"].pivot(index="year", columns="model", values="ci_hi")
    a_night = annual[annual.hours == "01-05"].pivot(index="year", columns="model", values="mean_resid_mw")
    mpos = monthly.assign(pos=monthly.mean_resid_mw > 0, sig=monthly.ci_lo > 0).groupby("model")[["pos", "sig"]].sum()

    L = ["# Drift facts (numbers only)", "", "Residual = actual minus forecast, MW. Positive = the forecast was too low. Intervals: 95%, day-level bootstrap, seed 670.",
         "Models: frozen 2025 predictions (trained 2021-2024) and out-of-fold CV predictions for 2022-2024 (each trained on earlier years only).", ""]
    L += ["## Annual mean residual (all hours)", "", "| Year | ridge | hgb | knn | EIA day-ahead |", "|---|---|---|---|---|"]
    for y in a_all.index:
        L.append(f"| {y} | " + " | ".join(f"{a_all.loc[y, m]:+.0f} [{a_lo.loc[y, m]:+.0f}, {a_hi.loc[y, m]:+.0f}]" for m in MODELS) + " |")
    L += ["", "## Annual mean residual, overnight hours 01-05 Central (base load)", "", "| Year | ridge | hgb | knn | EIA day-ahead |", "|---|---|---|---|---|"]
    for y in a_night.index:
        L.append(f"| {y} | " + " | ".join(f"{a_night.loc[y, m]:+.0f}" for m in MODELS) + " |")
    L += ["", "## 2025 months with a positive mean residual (of 12)", "", "| Model | Months above 0 | Months with interval above 0 |", "|---|---|---|"]
    for m in MODELS:
        L.append(f"| {m} | {int(mpos.loc[m, 'pos'])} | {int(mpos.loc[m, 'sig'])} |")
    L += ["", "## Demand level and range", "", "| Item | Value |", "|---|---|",
          f"| Training max demand (2021-2024) | {tmax:,.0f} MW |", f"| 2025 max demand | {test['demand_mw'].max():,.0f} MW |",
          f"| Training 99th percentile | {t99:,.0f} MW |", f"| 2025 hours above the training 99th percentile | {above99} |",
          f"| 2025 hours above the training max | {above_max} |"]
    for y, v in mean_by_year.items():
        L.append(f"| Mean demand {y} | {v:,.0f} MW |")
    for m, v in pred_max.items():
        L.append(f"| Max 2025 prediction, {m} | {v:,.0f} MW |")
    r25 = a_all.loc[2025]
    L += ["", "## Questions", "",
          f"- Is the 2025 mean residual above zero for each model (interval above 0)? ridge {yn(a_lo.loc[2025,'ridge']>0)}, hgb {yn(a_lo.loc[2025,'hgb']>0)}, knn {yn(a_lo.loc[2025,'knn']>0)}.",
          f"- Is it larger than in 2023 and 2024 for each model? ridge {yn(r25['ridge']>max(a_all.loc[2023,'ridge'],a_all.loc[2024,'ridge']))}, hgb {yn(r25['hgb']>max(a_all.loc[2023,'hgb'],a_all.loc[2024,'hgb']))}, knn {yn(r25['knn']>max(a_all.loc[2023,'knn'],a_all.loc[2024,'knn']))}.",
          f"- Is it larger than in 2022 for each model? ridge {yn(r25['ridge']>a_all.loc[2022,'ridge'])}, hgb {yn(r25['hgb']>a_all.loc[2022,'hgb'])}, knn {yn(r25['knn']>a_all.loc[2022,'knn'])}. (The 2022 fold trained on 2021 only.)",
          f"- Does the EIA day-ahead forecast over-predict less each year from 2023 to 2025? {yn(a_all.loc[2023,'eia_df'] < a_all.loc[2024,'eia_df'] < a_all.loc[2025,'eia_df'])} ({a_all.loc[2023,'eia_df']:+.0f}, {a_all.loc[2024,'eia_df']:+.0f}, {a_all.loc[2025,'eia_df']:+.0f} MW).",
          f"- Did 2025 demand exceed the training max? {yn(above_max>0)}.",
          f"- Is the 2025 overnight (01-05) residual larger than in 2023 and 2024 for each model? ridge {yn(a_night.loc[2025,'ridge']>max(a_night.loc[2023,'ridge'],a_night.loc[2024,'ridge']))}, hgb {yn(a_night.loc[2025,'hgb']>max(a_night.loc[2023,'hgb'],a_night.loc[2024,'hgb']))}, knn {yn(a_night.loc[2025,'knn']>max(a_night.loc[2023,'knn'],a_night.loc[2024,'knn']))}.",
          f"- Is the 2025 overnight residual larger than the all-hours residual? ridge {yn(a_night.loc[2025,'ridge']>r25['ridge'])}, hgb {yn(a_night.loc[2025,'hgb']>r25['hgb'])}, knn {yn(a_night.loc[2025,'knn']>r25['knn'])}.",
          f"- Is the 2025 residual of ridge smaller than hgb and knn (trees and kNN cannot extrapolate)? vs hgb {yn(r25['ridge']<r25['hgb'])}, vs knn {yn(r25['ridge']<r25['knn'])}.",
          "", "Any link to data center growth is consistent with, not proven by, these numbers. Weather and other loads are not ruled out.", ""]
    text = "\n".join(L)
    (RESULTS / "drift_facts.md").write_text(text)
    return text


if __name__ == "__main__":
    print(main())
