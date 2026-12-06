"""Combine baseline and tuned CV results into one table and freeze the best
hyperparameters (results/best_params.json). Training years only."""
import json
from pathlib import Path

import pandas as pd

RESULTS = Path(__file__).resolve().parents[1] / "results"


def main() -> pd.DataFrame:
    b = pd.read_csv(RESULTS / "baselines_val.csv")
    rows = []
    for method, name in [("same_hour_last_week", "baseline_last_week"), ("same_hour_yesterday", "baseline_yesterday"), ("eia_day_ahead", "eia_day_ahead_reference")]:
        r = {"model": name, "params": ""}
        for yr in ["2022", "2023", "2024"]:
            s = b[(b.method == method) & (b.period == yr)].iloc[0]
            r[f"mae_{yr}"], r[f"mape_{yr}"] = s["mae"], s["mape"]
        r["mae_mean"] = sum(r[f"mae_{y}"] for y in ["2022", "2023", "2024"]) / 3
        r["mape_mean"] = sum(r[f"mape_{y}"] for y in ["2022", "2023", "2024"]) / 3
        rows.append(r)
    best = {}
    for m in ["ridge", "hgb", "knn"]:
        g = pd.read_csv(RESULTS / f"cv_grid_{m}.csv").sort_values("mape_mean").iloc[0]
        best[m] = json.loads(g["params"])
        rows.append({"model": m, "params": g["params"], **{k: g[k] for k in g.index if k.startswith(("mae_", "mape_"))}})
    out = pd.DataFrame(rows)
    out.to_csv(RESULTS / "cv_summary.csv", index=False)
    (RESULTS / "best_params.json").write_text(json.dumps(best, indent=2, sort_keys=True) + "\n")
    return out


if __name__ == "__main__":
    print(main().round(3).to_string(index=False))
