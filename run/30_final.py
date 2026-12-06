"""Frozen 2025 test: fit each model on 2021-2024 with the frozen parameters and
predict every usable 2025 hour. Runs once. Refuses to run if the locked-target
and frozen-parameter tags are missing, or if predictions already exist (use
--rerun only for a logged bug fix).
"""
import argparse
import json
import subprocess
from pathlib import Path

import pandas as pd

from miso.baselines import same_hour_last_week, same_hour_yesterday
from miso.data import add_split_cols, load_main
from miso.features import build_features
from miso.models import get_model

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
OUT = RESULTS / "preds_2025.parquet"


def _require_tags():
    for tag in ["targets-locked", "params-frozen"]:
        r = subprocess.run(["git", "-C", str(ROOT), "merge-base", "--is-ancestor", tag, "HEAD"], capture_output=True)
        if r.returncode != 0:
            raise SystemExit(f"tag {tag} missing or not an ancestor of HEAD; refusing to score 2025")


def main(rerun: bool = False) -> pd.DataFrame:
    _require_tags()
    if OUT.exists() and not rerun:
        raise SystemExit(f"{OUT} exists; the frozen test runs once. Use --rerun only for a logged bug fix.")
    params = json.loads((RESULTS / "best_params.json").read_text())
    X, y, meta = build_features(add_split_cols(load_main()), "day_start")
    train = meta["usable"] & meta["year_ct"].between(2021, 2024)
    test = meta["usable"] & (meta["year_ct"] == 2025)
    out = pd.DataFrame(
        {
            "timestamp_utc": meta.loc[test, "timestamp_utc"].values,
            "y": y[test].values,
            "baseline_168": same_hour_last_week(X)[test].values,
            "baseline_24": same_hour_yesterday(X)[test].values,
        }
    )
    for name in ["ridge", "hgb", "knn"]:
        model = get_model(name, X.columns, **params[name])
        model.fit(X[train], y[train])
        out[name] = model.predict(X[test])
    out["eia_df"] = meta.loc[test, "eia_df"].values
    out.to_parquet(OUT, index=False)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--rerun", action="store_true")
    p = main(ap.parse_args().rerun)
    print(len(p), "rows written to", OUT)
