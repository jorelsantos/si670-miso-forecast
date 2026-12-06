"""Monthly and annual residual drift. Uses saved predictions only (frozen 2025
predictions and out-of-fold CV predictions for 2022-2024). No model is refit."""
from pathlib import Path

import pandas as pd

from miso.data import load_main
from miso.drift import table, to_central

RESULTS = Path(__file__).resolve().parents[1] / "results"
MODELS = ["ridge", "hgb", "knn", "eia_df"]


def _val_frame() -> pd.DataFrame:
    """2022-2024 out-of-fold predictions for the 3 models plus EIA, same rows."""
    base = None
    for m in ["ridge", "hgb", "knn"]:
        o = pd.read_parquet(RESULTS / f"oof_{m}.parquet")[["timestamp_utc", "y", "pred"]].rename(columns={"pred": m})
        base = o if base is None else base.merge(o.drop(columns="y"), on="timestamp_utc")
    eia = load_main()[["timestamp_utc", "demand_forecast_eia_mw"]].rename(columns={"demand_forecast_eia_mw": "eia_df"})
    base = base.merge(eia, on="timestamp_utc", how="left")
    assert base["eia_df"].notna().all()
    return base


def _prep(f: pd.DataFrame) -> pd.DataFrame:
    f = f.copy()
    f["ts_ct"] = to_central(f["timestamp_utc"])
    f["year"] = f["ts_ct"].dt.year
    f["month"] = f["ts_ct"].dt.month
    f["hour_ct"] = f["ts_ct"].dt.hour
    return f.reset_index(drop=True)


def main():
    test = _prep(pd.read_parquet(RESULTS / "preds_2025.parquet"))
    val = _prep(_val_frame())
    table(test, MODELS, ["year", "month"]).to_csv(RESULTS / "drift_monthly_2025.csv", index=False)
    table(val, MODELS, ["year", "month"]).to_csv(RESULTS / "drift_monthly_val.csv", index=False)
    night = test[test["hour_ct"].between(1, 5)]
    table(night, MODELS, ["year", "month"]).to_csv(RESULTS / "drift_overnight_2025.csv", index=False)
    both = pd.concat([val, test[val.columns]], ignore_index=True)
    annual = table(both, MODELS, ["year"])
    annual_night = table(both[both["hour_ct"].between(1, 5)], MODELS, ["year"]).assign(hours="01-05")
    pd.concat([annual.assign(hours="all"), annual_night], ignore_index=True).to_csv(RESULTS / "drift_annual.csv", index=False)
    return annual


if __name__ == "__main__":
    print(main().round(1).to_string(index=False))
