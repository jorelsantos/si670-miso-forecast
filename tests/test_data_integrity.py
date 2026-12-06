"""Guards on the clean data: time index, row counts, value ranges, split."""
import numpy as np
import pandas as pd
import pytest

from miso.data import STATIONS, add_split_cols, load_main


@pytest.fixture(scope="module")
def df():
    return add_split_cols(load_main())


def test_hourly_index_unique_and_contiguous(df):
    ts = df["timestamp_utc"]
    assert ts.is_unique
    assert ts.is_monotonic_increasing
    steps = ts.diff().dropna().unique()
    assert len(steps) == 1 and steps[0] == np.timedelta64(1, "h")


def test_row_counts(df):
    assert len(df) == 43824
    counts = df["year_ct"].value_counts().sort_index().to_dict()
    assert counts == {2021: 8760, 2022: 8760, 2023: 8760, 2024: 8784, 2025: 8760}


def test_demand_range(df):
    d = df["demand_mw"].dropna()
    assert d.between(30_000, 140_000).all()


def test_temperature_range(df):
    for st in STATIONS:
        t = df[f"temp_f_{st}"].dropna()
        assert t.between(-40, 120).all(), st


def test_missing_counts(df):
    by = df.groupby("year_ct")
    assert by["demand_forecast_eia_mw"].apply(lambda s: s.isna().sum()).loc[2025] == 0
    nan_d = by["demand_mw"].apply(lambda s: s.isna().sum())
    assert nan_d.loc[2024] <= 24
    assert nan_d.loc[2025] <= 23


def test_split(df):
    assert not (df.loc[df["split"] == "train", "year_ct"] == 2025).any()
    assert (df.loc[df["split"] == "test", "year_ct"] == 2025).all()
    assert set(df["split"]) == {"train", "test"}
