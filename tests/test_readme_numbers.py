"""The README results table must match results/test_2025_scores.csv."""
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
ROW = re.compile(r"^\| [^|]+ \| `(?P<id>[a-z0-9_]+)` \| (?P<mae>[\d,]+) \| (?P<mape>\d+\.\d\d) \|$", re.M)


def test_readme_table_matches_scores():
    scores = pd.read_csv(ROOT / "results/test_2025_scores.csv").set_index("model")
    rows = {m["id"]: m for m in ROW.finditer((ROOT / "README.md").read_text())}
    assert set(rows) == set(scores.index)
    for mid, m in rows.items():
        assert m["mape"] == f"{scores.loc[mid, 'mape']:.2f}"
        assert m["mae"] == f"{scores.loc[mid, 'mae']:,.0f}"
