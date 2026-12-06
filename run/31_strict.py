"""Pre-planned fairness variant (decided before the 2025 test): the best model
from the frozen test, refit with the SAME frozen parameters on strict_10am
features (origin 10:00 Central on D-1, lags of 48 h and 168 h). No new tuning.
Scored on the hours that are usable under both origins, next to the day_start
model and the EIA forecast."""
import json
from pathlib import Path

import pandas as pd

from miso.data import add_split_cols, load_main
from miso.features import build_features
from miso.metrics import score
from miso.models import get_model

RESULTS = Path(__file__).resolve().parents[1] / "results"


def main():
    scores = pd.read_csv(RESULTS / "test_2025_scores.csv")
    best = scores[scores.model.isin(["ridge", "hgb", "knn"])].sort_values("mape").iloc[0]["model"]
    params = json.loads((RESULTS / "best_params.json").read_text())[best]
    X, y, meta = build_features(add_split_cols(load_main()), "strict_10am")
    train = meta["usable"] & meta["year_ct"].between(2021, 2024)
    test = meta["usable"] & (meta["year_ct"] == 2025)
    model = get_model(best, X.columns, **params)
    model.fit(X[train], y[train])
    strict = pd.DataFrame({"timestamp_utc": meta.loc[test, "timestamp_utc"].values, "pred_strict": model.predict(X[test])})
    day = pd.read_parquet(RESULTS / "preds_2025.parquet")[["timestamp_utc", "y", best, "eia_df"]]
    both = day.merge(strict, on="timestamp_utc", how="inner")
    both = both.rename(columns={best: "pred_day_start"})
    both.to_parquet(RESULTS / "preds_2025_strict.parquet", index=False)
    rows = [
        {"model": f"{best}_strict_10am_lag48", **score(both["y"], both["pred_strict"])},
        {"model": f"{best}_day_start_lag24", **score(both["y"], both["pred_day_start"])},
        {"model": "eia_df", **score(both["y"], both["eia_df"])},
    ]
    out = pd.DataFrame(rows)
    out["gap_to_eia_mape_pts"] = out["mape"] - out.loc[out.model == "eia_df", "mape"].item()
    out.to_csv(RESULTS / "test_2025_strict_scores.csv", index=False)
    return out


if __name__ == "__main__":
    print(main().round(3).to_string(index=False))
