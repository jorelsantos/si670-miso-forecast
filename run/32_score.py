"""Score the frozen 2025 predictions (all methods on identical rows) and check
the locked success targets from docs/DECISIONS.md."""
import json
from pathlib import Path

import pandas as pd

from miso.metrics import score

RESULTS = Path(__file__).resolve().parents[1] / "results"
METHODS = ["baseline_168", "baseline_24", "ridge", "hgb", "knn", "eia_df"]
B = 4.293  # locked: pooled 2022-2024 MAPE of the better naive baseline
ALARM = 1.5


def main():
    p = pd.read_parquet(RESULTS / "preds_2025.parquet")
    assert p[METHODS + ["y"]].notna().all().all()
    rows = [{"model": m, **score(p["y"], p[m])} for m in METHODS]
    s = pd.DataFrame(rows)
    eia = s.loc[s.model == "eia_df", "mape"].item()
    s["gap_to_eia_mape_pts"] = s["mape"] - eia
    s.to_csv(RESULTS / "test_2025_scores.csv", index=False)
    models = s[s.model.isin(["ridge", "hgb", "knn"])]
    best = models.sort_values("mape").iloc[0]
    check = {
        "best_model": best["model"],
        "best_mape": round(best["mape"], 4),
        "eia_mape": round(eia, 4),
        "S1_must_le_0.90B": bool(best["mape"] <= 0.90 * B),
        "S1_floor_le_0.95B": bool(best["mape"] <= 0.95 * B),
        "S1plus_le_0.80B": bool(best["mape"] <= 0.80 * B),
        "S2_le_eia_plus_1pt": bool(best["mape"] <= eia + 1.0),
        "thresholds": {"S1_must": round(0.90 * B, 3), "S1_floor": round(0.95 * B, 3), "S1plus": round(0.80 * B, 3), "S2": round(eia + 1.0, 3)},
        "alarm": bool((models["mape"] < ALARM).any()),
    }
    (RESULTS / "targets_check.json").write_text(json.dumps(check, indent=2) + "\n")
    return s, check


if __name__ == "__main__":
    s, c = main()
    print(s.round(3).to_string(index=False))
    print(json.dumps(c, indent=2))
