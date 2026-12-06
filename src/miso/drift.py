"""Residual drift helpers. Residual = actual minus predicted (positive = the
forecast was too low). Intervals: bootstrap over days (resample whole Central
days), seed 670."""
import numpy as np
import pandas as pd

SEED = 670


def to_central(ts_utc: pd.Series) -> pd.Series:
    return pd.to_datetime(ts_utc).dt.tz_localize("UTC").dt.tz_convert("America/Chicago")


def mean_with_ci(resid: pd.Series, day: pd.Series, n_boot: int = 1000, seed: int = SEED):
    """Mean of hourly residuals and a 95% interval from a day-level bootstrap."""
    g = pd.DataFrame({"r": resid.values, "d": day.values}).groupby("d")["r"].agg(["sum", "count"])
    sums, counts = g["sum"].to_numpy(), g["count"].to_numpy()
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(g), size=(n_boot, len(g)))
    boots = sums[idx].sum(axis=1) / counts[idx].sum(axis=1)
    return float(sums.sum() / counts.sum()), float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5)), int(counts.sum())


def table(frame: pd.DataFrame, models, by, n_boot: int = 1000) -> pd.DataFrame:
    """frame has columns y, <models>, ts_ct. Returns mean residual + CI per group and model."""
    rows = []
    day = frame["ts_ct"].dt.date
    for keys, sub in frame.groupby(by):
        keys = keys if isinstance(keys, tuple) else (keys,)
        for m in models:
            mean, lo, hi, n = mean_with_ci(sub["y"] - sub[m], day.loc[sub.index], n_boot)
            rows.append({**dict(zip(by, keys)), "model": m, "mean_resid_mw": mean, "ci_lo": lo, "ci_hi": hi, "n_hours": n})
    return pd.DataFrame(rows)
