"""Time-based CV for one model.

--grid default : one run with default parameters -> results/cv_default_<model>.csv
--grid tuned   : full grid -> results/cv_grid_<model>.csv and the out-of-fold
                 predictions of the best setting -> results/oof_<model>.parquet
Training years only (2021-2024). No 2025 row is used.
"""
import argparse
import itertools
import json
import time
from pathlib import Path

import pandas as pd

from miso.cv import run_cv
from miso.data import add_split_cols, load_main
from miso.features import build_features
from miso.models import DEFAULT_PARAMS

RESULTS = Path(__file__).resolve().parents[1] / "results"

GRIDS = {
    "ridge": {"alpha": [0.01, 0.1, 1, 10, 100, 1000]},
    "hgb": {
        "learning_rate": [0.05, 0.1],
        "max_leaf_nodes": [15, 31, 63],
        "max_iter": [200, 500],
        "l2_regularization": [0.0, 1.0],
    },
    "knn": {"n_neighbors": [5, 15, 30, 60], "weights": ["uniform", "distance"]},
}


def _combos(grid):
    keys = list(grid)
    for vals in itertools.product(*(grid[k] for k in keys)):
        yield dict(zip(keys, vals))


def _summary_row(params, folds_df, seconds):
    row = {"params": json.dumps(params, sort_keys=True)}
    for _, r in folds_df.iterrows():
        row[f"mae_{int(r['fold'])}"] = r["mae"]
        row[f"mape_{int(r['fold'])}"] = r["mape"]
    row["mae_mean"] = folds_df["mae"].mean()
    row["mape_mean"] = folds_df["mape"].mean()
    row["seconds"] = round(seconds, 1)
    return row


def main(model: str, grid: str) -> pd.DataFrame:
    df = add_split_cols(load_main())
    df_train = df[df["year_ct"] <= 2024]  # never pass 2025 rows into CV
    X, y, meta = build_features(df_train, "day_start")
    RESULTS.mkdir(exist_ok=True)
    if grid == "default":
        t = time.time()
        f, _ = run_cv(model, DEFAULT_PARAMS[model], X, y, meta)
        out = pd.DataFrame([_summary_row(DEFAULT_PARAMS[model], f, time.time() - t)])
        out.to_csv(RESULTS / f"cv_default_{model}.csv", index=False)
        return out
    rows, best = [], None
    for params in _combos(GRIDS[model]):
        t = time.time()
        f, oof = run_cv(model, params, X, y, meta)
        row = _summary_row(params, f, time.time() - t)
        rows.append(row)
        if best is None or row["mape_mean"] < best[0]:
            best = (row["mape_mean"], oof)
        print(row["params"], round(row["mape_mean"], 4), flush=True)
    out = pd.DataFrame(rows).sort_values("mape_mean").reset_index(drop=True)
    out.to_csv(RESULTS / f"cv_grid_{model}.csv", index=False)
    best[1].to_parquet(RESULTS / f"oof_{model}.parquet", index=False)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True, choices=["ridge", "hgb", "knn"])
    ap.add_argument("--grid", default="default", choices=["default", "tuned"])
    a = ap.parse_args()
    print(main(a.model, a.grid).round(4).head(10).to_string(index=False))
