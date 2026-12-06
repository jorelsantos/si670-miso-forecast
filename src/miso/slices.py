"""Error slices for the 2025 predictions."""
import pandas as pd

from miso.metrics import score

SEASONS = {12: "DJF", 1: "DJF", 2: "DJF", 3: "MAM", 4: "MAM", 5: "MAM", 6: "JJA", 7: "JJA", 8: "JJA", 9: "SON", 10: "SON", 11: "SON"}


def slice_scores(p: pd.DataFrame, models, slice_type: str, key: pd.Series) -> pd.DataFrame:
    rows = []
    for val, sub in p.groupby(key):
        for m in models:
            rows.append({"slice_type": slice_type, "slice": str(val), "model": m, **score(sub["y"], sub[m])})
    return pd.DataFrame(rows)
