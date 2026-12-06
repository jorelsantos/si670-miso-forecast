"""Error slices (E3) and demand drivers (E4) for 2025.

Slices use the saved frozen predictions. Drivers refit ridge and hgb on
2021-2024 with the frozen parameters (deterministic, seed 670) only to read
coefficients and permutation importance; the refit predictions must equal the
saved ones. No score in test_2025_scores.csv changes."""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.inspection import permutation_importance

from miso.data import STATIONS, add_split_cols, load_main
from miso.drift import to_central
from miso.features import build_features
from miso.models import CAT_COLS, BIN_COLS, get_model, numeric_cols
from miso.slices import SEASONS, slice_scores

RESULTS = Path(__file__).resolve().parents[1] / "results"
METHODS = ["baseline_24", "ridge", "hgb", "knn", "eia_df"]


def _heatwave_days(df: pd.DataFrame) -> set:
    """Central days with system temperature daily max at or above the 95th
    percentile of summer (Jun-Aug) days in 2021-2024."""
    t = df[[f"temp_f_{s}" for s in STATIONS]].mean(axis=1)
    d = pd.DataFrame({"date": df["timestamp_central"].dt.date, "year": df["year_ct"], "month": df["timestamp_central"].dt.month, "t": t})
    daily = d.groupby("date").agg(tmax=("t", "max"), year=("year", "first"), month=("month", "first"))
    summer = daily[daily["year"].between(2021, 2024) & daily["month"].isin([6, 7, 8])]
    thr = summer["tmax"].quantile(0.95)
    return set(daily[(daily["year"] == 2025) & (daily["tmax"] >= thr)].index), float(thr)


def main():
    df = add_split_cols(load_main())
    p = pd.read_parquet(RESULTS / "preds_2025.parquet")
    ct = to_central(p["timestamp_utc"])
    hw, thr = _heatwave_days(df)
    peak_thr = p["y"].quantile(0.95)
    parts = [
        slice_scores(p, METHODS, "hour", ct.dt.hour),
        slice_scores(p, METHODS, "season", ct.dt.month.map(SEASONS)),
        slice_scores(p, METHODS, "peak5pct", np.where(p["y"] >= peak_thr, "top5pct", "rest")),
        slice_scores(p, METHODS, "heatwave", np.where(ct.dt.date.isin(hw), "heatwave_day", "other_day")),
    ]
    out = pd.concat(parts, ignore_index=True)
    out.to_csv(RESULTS / "slices_2025.csv", index=False)
    (RESULTS / "slices_meta.json").write_text(json.dumps({"heatwave_threshold_f": round(thr, 2), "heatwave_days_2025": len(hw), "peak5pct_threshold_mw": round(float(peak_thr), 0)}, indent=2) + "\n")

    # Drivers
    params = json.loads((RESULTS / "best_params.json").read_text())
    X, y, meta = build_features(df, "day_start")
    train = meta["usable"] & meta["year_ct"].between(2021, 2024)
    test = meta["usable"] & (meta["year_ct"] == 2025)

    ridge = get_model("ridge", X.columns, **params["ridge"]).fit(X[train], y[train])
    assert np.allclose(ridge.predict(X[test]), p["ridge"].values)
    pre = ridge.named_steps["pre"]
    names = list(pre.named_transformers_["cat"].get_feature_names_out(CAT_COLS)) + BIN_COLS + numeric_cols(X.columns)
    names += [f"hour{h}_x_hdd_prev" for h in range(24)] + [f"hour{h}_x_cdd_prev" for h in range(24)]
    coef = ridge.named_steps["model"].coef_
    assert len(names) == len(coef)
    rc = pd.DataFrame({"feature": names, "coef_mw_scaled": coef})
    rc = rc.reindex(rc["coef_mw_scaled"].abs().sort_values(ascending=False).index).head(10)
    # coef_mw_scaled: MW per 1 standard deviation for numeric and interaction
    # columns, MW per one-hot step for hour/dow/month. Temperature columns are
    # correlated, so single coefficients are not stable on their own.
    rc.to_csv(RESULTS / "drivers_ridge.csv", index=False)

    hgb = get_model("hgb", X.columns, **params["hgb"]).fit(X[train], y[train])
    assert np.allclose(hgb.predict(X[test]), p["hgb"].values)
    pi = permutation_importance(hgb, X[test], y[test], n_repeats=5, random_state=670, scoring="neg_mean_absolute_error")
    hi = pd.DataFrame({"feature": X.columns, "mae_increase_mw": pi.importances_mean, "std": pi.importances_std})
    hi.sort_values("mae_increase_mw", ascending=False).head(10).to_csv(RESULTS / "drivers_hgb.csv", index=False)
    return out


if __name__ == "__main__":
    o = main()
    print(o[o.slice_type != "hour"].round(3).to_string(index=False))
