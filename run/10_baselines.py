"""Score the two naive baselines (and the EIA forecast, reference only) on the
validation years 2022-2024. No 2025 row is scored here."""
from pathlib import Path

import pandas as pd

from miso.baselines import same_hour_last_week, same_hour_yesterday, validation_rows
from miso.data import add_split_cols, load_main
from miso.features import build_features
from miso.metrics import score

OUT = Path(__file__).resolve().parents[1] / "results" / "baselines_val.csv"


def main() -> pd.DataFrame:
    X, y, meta = build_features(add_split_cols(load_main()), "day_start")
    mask = validation_rows(meta)
    preds = {
        "same_hour_last_week": same_hour_last_week(X),
        "same_hour_yesterday": same_hour_yesterday(X),
        "eia_day_ahead": meta["eia_df"],
    }
    rows = []
    for period in [2022, 2023, 2024, "pooled_2022_2024"]:
        m = mask if period == "pooled_2022_2024" else mask & (meta["year_ct"] == period)
        for name, p in preds.items():
            s = score(y[m], p[m])
            rows.append({"period": str(period), "method": name, **s})
    out = pd.DataFrame(rows)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(OUT, index=False)
    return out


if __name__ == "__main__":
    print(main().round(3).to_string(index=False))
