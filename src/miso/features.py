"""Feature builder for next-day hourly MISO demand.

Contract: every feature for a target hour on Central day D is known at the
forecast origin.

- origin="day_start" (default, decision D1): origin = 00:00 Central on day D
  (end of day D-1). Uses 24 h and 168 h lags and statistics of day D-1.
- origin="strict_10am": origin = 10:00 Central on day D-1 (approximates when
  MISO issues its day-ahead forecast). Uses 48 h and 168 h lags and statistics
  of day D-2.

No same-day temperature, no lags shorter than the origin allows, and no flag or
z-score column is used as a feature (demand_z_rolling_hod looks forward).

The input frame must be a contiguous hourly series (one row per UTC hour), so a
row shift of k equals k hours.
"""
import numpy as np
import pandas as pd
import holidays

from miso.data import STATIONS

CALENDAR_COLS = ["hour_ct", "dow", "month", "is_weekend", "is_holiday"]
BASE_TEMP_F = 65.0

_ORIGINS = {
    # origin: (hour lag, days back for daily stats, suffix for daily stats)
    "day_start": (24, 1, "prev"),
    "strict_10am": (48, 2, "prev2"),
}


def _check_contiguous(df: pd.DataFrame) -> None:
    steps = df["timestamp_utc"].diff().dropna().unique()
    if len(steps) != 1 or steps[0] != np.timedelta64(1, "h"):
        raise ValueError("input must be a contiguous hourly series sorted by timestamp_utc")


def _us_holidays(dates: pd.Series) -> set:
    years = range(int(dates.min().year) - 1, int(dates.max().year) + 2)
    return {pd.Timestamp(d) for d in holidays.US(years=years)}


def build_features(df: pd.DataFrame, origin: str = "day_start"):
    """Return (X, y, meta) for every row of df.

    X: feature frame (see module docstring for the leakage contract).
    y: demand_mw at the target hour.
    meta: timestamp_utc, timestamp_central, date_ct, year_ct, split (if present),
          eia_df (MISO day-ahead forecast, benchmark only), usable (bool).
    """
    if origin not in _ORIGINS:
        raise ValueError(f"unknown origin {origin!r}")
    lag, days_back, dsuf = _ORIGINS[origin]

    df = df.sort_values("timestamp_utc").reset_index(drop=True)
    _check_contiguous(df)

    ts_ct = df["timestamp_central"]
    date_ct = ts_ct.dt.tz_localize(None).dt.normalize()
    demand = df["demand_mw"]
    temp_sys = df[[f"temp_f_{s}" for s in STATIONS]].mean(axis=1, skipna=True)

    X = pd.DataFrame(index=df.index)
    # Calendar (known in advance)
    X["hour_ct"] = ts_ct.dt.hour
    X["dow"] = ts_ct.dt.day_of_week
    X["month"] = ts_ct.dt.month
    X["is_weekend"] = (X["dow"] >= 5).astype(int)
    hol = _us_holidays(date_ct)
    X["is_holiday"] = date_ct.isin(hol).astype(int)

    # Demand lags
    X[f"demand_lag{lag}h"] = demand.shift(lag)
    X["demand_lag168h"] = demand.shift(168)

    # Daily statistics of day D-days_back (Central calendar days, skip NaN)
    daily = pd.DataFrame({"date": date_ct, "demand": demand, "temp": temp_sys}).groupby("date").agg(
        demand_mean=("demand", "mean"),
        temp_mean=("temp", "mean"),
        temp_max=("temp", "max"),
        temp_min=("temp", "min"),
    )
    src_date = date_ct - pd.Timedelta(days=days_back)
    look = daily.reindex(src_date.values)
    look.index = df.index
    dname = "prevday" if dsuf == "prev" else "prev2day"
    X[f"demand_{dname}_mean"] = look["demand_mean"]

    # Weather (prior-day observed only)
    X[f"temp_sys_lag{lag}h"] = temp_sys.shift(lag)
    X[f"temp_{dsuf}_mean"] = look["temp_mean"]
    X[f"temp_{dsuf}_max"] = look["temp_max"]
    X[f"temp_{dsuf}_min"] = look["temp_min"]
    X[f"hdd_{dsuf}"] = (BASE_TEMP_F - X[f"temp_{dsuf}_mean"]).clip(lower=0)
    X[f"cdd_{dsuf}"] = (X[f"temp_{dsuf}_mean"] - BASE_TEMP_F).clip(lower=0)
    X[f"hdd_lag{lag}h"] = (BASE_TEMP_F - X[f"temp_sys_lag{lag}h"]).clip(lower=0)
    X[f"cdd_lag{lag}h"] = (X[f"temp_sys_lag{lag}h"] - BASE_TEMP_F).clip(lower=0)

    y = demand.rename("y")

    meta = pd.DataFrame(
        {
            "timestamp_utc": df["timestamp_utc"],
            "timestamp_central": ts_ct,
            "date_ct": date_ct,
            "year_ct": ts_ct.dt.year,
            "eia_df": df["demand_forecast_eia_mw"],
        }
    )
    if "split" in df.columns:
        meta["split"] = df["split"].values
    imputed = df["eia_demand_imputed_flag"].fillna(0).astype(int)
    meta["usable"] = y.notna() & (imputed == 0) & X.notna().all(axis=1)
    return X, y, meta
