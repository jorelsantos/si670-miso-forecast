"""Leakage guards for the feature builder.

Planted-future test: change every demand and temperature value at or after the
forecast origin for a target day D, rebuild the features, and require that the
feature rows for day D do not change. A deliberately leaky feature must fail the
same test, which proves the test can catch a leak.
"""
import re

import numpy as np
import pandas as pd
import pytest

from miso.data import STATIONS, add_split_cols, load_main
from miso.features import CALENDAR_COLS, build_features

TEMP_COLS = [f"temp_f_{s}" for s in STATIONS]


@pytest.fixture(scope="module")
def df():
    return add_split_cols(load_main())


@pytest.fixture(scope="module")
def target_days(df):
    rng = np.random.default_rng(670)
    days = pd.date_range("2023-01-15", "2023-12-15", freq="D")
    return list(rng.choice(days, size=5, replace=False))


def _cut(day, origin):
    day = pd.Timestamp(day)
    if origin == "day_start":
        return day
    return day - pd.Timedelta(days=1) + pd.Timedelta(hours=10)


def _features_unchanged(builder, df, day, cut):
    """True if the feature rows for Central day `day` do not change when all
    data at or after `cut` (Central wall time) is perturbed."""
    X0, _, m0 = builder(df)
    ct = df["timestamp_central"].dt.tz_localize(None)
    planted = df.copy()
    after = ct >= cut
    planted.loc[after, "demand_mw"] = planted.loc[after, "demand_mw"] + 50_000
    planted.loc[after, TEMP_COLS] = planted.loc[after, TEMP_COLS] + 40
    X1, _, _ = builder(planted)
    rows = (m0["date_ct"] == pd.Timestamp(day)).values
    assert rows.sum() >= 23
    return X0.loc[rows].equals(X1.loc[rows])


def test_column_names_day_start(df):
    X, _, _ = build_features(df, "day_start")
    for c in X.columns:
        if c in CALENDAR_COLS:
            continue
        assert re.search(r"lag24h|lag168h|prev", c), c
        assert not re.search(r"lag1h|same_day|z_rolling|lag48h|prev2", c), c


def test_column_names_strict(df):
    X, _, _ = build_features(df, "strict_10am")
    for c in X.columns:
        if c in CALENDAR_COLS:
            continue
        assert re.search(r"lag48h|lag168h|prev2", c), c
        assert not re.search(r"lag24h|lag1h|same_day|z_rolling", c), c


@pytest.mark.parametrize("origin", ["day_start", "strict_10am"])
def test_planted_future(df, target_days, origin):
    builder = lambda d: build_features(d, origin)
    for day in target_days:
        assert _features_unchanged(builder, df, day, _cut(day, origin)), (origin, day)


def test_planted_future_catches_a_leak(df, target_days):
    def leaky(d):
        X, y, m = build_features(d, "day_start")
        X["demand_lag1h"] = d.sort_values("timestamp_utc")["demand_mw"].shift(1).values
        return X, y, m

    day = target_days[0]
    assert not _features_unchanged(leaky, df, day, _cut(day, "day_start"))


def test_no_train_row_in_2025(df):
    _, _, m = build_features(df)
    assert not ((m["split"] == "train") & (m["year_ct"] == 2025)).any()
