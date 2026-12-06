"""Load the clean MISO hourly tables and define the train/test split.

Time convention (see data/notes/DATA_README.md):
- timestamp_utc: START of the hour, UTC (tz-naive). This is the join key.
- timestamp_central: same instant in America/Chicago (DST aware).
Splits use Central calendar years: train = 2021-2024, test = 2025.
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
CLEAN = ROOT / "data" / "clean"

STATIONS = ["MSP", "DTW", "IND", "STL", "LIT", "MSY", "DSM"]
TRAIN_YEARS = (2021, 2022, 2023, 2024)
TEST_YEAR = 2025


def load_main() -> pd.DataFrame:
    """Return the 2021-2025 table sorted by timestamp_utc."""
    df = pd.read_parquet(CLEAN / "miso_hourly.parquet")
    return df.sort_values("timestamp_utc").reset_index(drop=True)


def load_ytd() -> pd.DataFrame:
    """Return the 2026 year-to-date table sorted by timestamp_utc."""
    df = pd.read_parquet(CLEAN / "miso_hourly_2026_ytd.parquet")
    return df.sort_values("timestamp_utc").reset_index(drop=True)


def add_split_cols(df: pd.DataFrame) -> pd.DataFrame:
    """Add year_ct (Central calendar year) and split ('train', 'test', or 'other')."""
    out = df.copy()
    out["year_ct"] = out["timestamp_central"].dt.year
    out["split"] = "other"
    out.loc[out["year_ct"].isin(TRAIN_YEARS), "split"] = "train"
    out.loc[out["year_ct"] == TEST_YEAR, "split"] = "test"
    return out
