"""OPTIONAL, beyond the proposal: apply the frozen models (trained 2021-2024,
frozen parameters, no tuning) to Jan 1 - Dec 4, 2026. Features are built on the
2021-2026 concatenation so January 2026 lags exist. No new data download."""
import json
from pathlib import Path

import pandas as pd

from miso.baselines import same_hour_yesterday
from miso.data import add_split_cols, load_main, load_ytd
from miso.features import build_features
from miso.metrics import score
from miso.models import get_model

RESULTS = Path(__file__).resolve().parents[1] / "results"


def main():
    full = pd.concat([load_main(), load_ytd()], ignore_index=True)
    full = add_split_cols(full)
    params = json.loads((RESULTS / "best_params.json").read_text())
    X, y, meta = build_features(full, "day_start")
    train = meta["usable"] & meta["year_ct"].between(2021, 2024)
    t26 = meta["usable"] & (meta["year_ct"] == 2026) & meta["eia_df"].notna()
    preds = {"baseline_24": same_hour_yesterday(X)[t26], "eia_df": meta.loc[t26, "eia_df"]}
    for m in ["ridge", "hgb", "knn"]:
        preds[m] = pd.Series(get_model(m, X.columns, **params[m]).fit(X[train], y[train]).predict(X[t26]), index=X[t26].index)
    rows = []
    for m, p in preds.items():
        r = {"model": m, **score(y[t26], p), "mean_resid_mw": float((y[t26] - p).mean()), "max_pred_mw": float(p.max())}
        rows.append(r)
    out = pd.DataFrame(rows)
    out["actual_max_mw"] = float(y[t26].max())
    out["hours_above_train_max"] = int((y[t26] > y[train].max()).sum())
    out.to_csv(RESULTS / "stress_2026_scores.csv", index=False)
    return out


if __name__ == "__main__":
    print(main().round(1).to_string(index=False))
